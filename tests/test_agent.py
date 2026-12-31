"""The agent loop, tested against a scripted fake client (no live API calls)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace as NS

import pytest

from listing_agent import agent
from listing_agent.cli import evaluate


class FakeClient:
    def __init__(self, *responses):
        self.responses, self.requests = list(responses), []
        self.messages = self

    def create(self, **kwargs):
        self.requests.append(list(kwargs["messages"]))
        return self.responses.pop(0)


def tool_turn(*names):
    return NS(stop_reason="tool_use",
              content=[NS(type="tool_use", name=n, id=f"id_{n}", input={}) for n in names])


def final_turn(text="## Summary\nFine."):
    return NS(stop_reason="end_turn", content=[NS(type="text", text=text)])


def test_loop_runs_requested_tools(research):
    client = FakeClient(tool_turn("market", "dex"), tool_turn("scorecard"), final_turn())
    text, model, calls = agent.run(research, client=client)
    assert calls == ["market", "dex", "scorecard"] and model == agent.DEFAULT_MODEL
    results = client.requests[1][-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["id_market", "id_dex"]
    assert text.startswith("## Summary")


def test_unknown_tool_is_reported_as_error(research):
    client = FakeClient(tool_turn("nope"), final_turn())
    agent.run(research, client=client)
    assert client.requests[1][-1]["content"][0]["is_error"] is True


def test_bad_stop_reason_raises(research):
    with pytest.raises(agent.AgentError):
        agent.run(research, client=FakeClient(NS(stop_reason="refusal", content=[])))


def test_evaluate_falls_back_and_labels_it(research, tmp_path, monkeypatch):
    monkeypatch.setattr(research, "collect_all", lambda: None)
    evaluate(research, tmp_path, client=FakeClient(NS(stop_reason="max_tokens", content=[])))
    assert "the LLM agent failed" in (tmp_path / "memo.md").read_text()
    assert (tmp_path / "pre_launch_checklist.md").exists()


def test_real_sdk_round_trip_against_local_stub(research, monkeypatch):
    """Drives the real `anthropic` client against a local stub server.

    Checks that requests serialise (including echoed thinking blocks). The
    replies are scripted; this is not a live model test.
    """
    anthropic = pytest.importorskip("anthropic")
    replies = [
        ("tool_use", [{"type": "thinking", "thinking": "", "signature": "sig"},
                      {"type": "tool_use", "id": "toolu_1", "name": "scorecard", "input": {}}]),
        ("end_turn", [{"type": "text", "text": "## Summary\nStub."}]),
    ]
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            stop, content = replies.pop(0)
            body = json.dumps({"id": "msg_1", "type": "message", "role": "assistant", "model": "stub",
                               "content": content, "stop_reason": stop, "stop_sequence": None,
                               "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        client = anthropic.Anthropic(api_key="test-key", max_retries=0,
                                     base_url=f"http://127.0.0.1:{server.server_port}")
        text, _, calls = agent.run(research, client=client)
    finally:
        server.shutdown()
        server.server_close()
    assert calls == ["scorecard"] and text.startswith("## Summary")
    assert [b["type"] for b in seen[1]["messages"][1]["content"]] == ["thinking", "tool_use"]
    assert seen[1]["messages"][2]["content"][0]["tool_use_id"] == "toolu_1"
