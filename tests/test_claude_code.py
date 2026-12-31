"""claude-code backend, tested with a fake `claude` executable. All data is synthetic.

The MCP round-trip is real stdio; the market response is pre-seeded in the HTTP
cache so nothing touches the network. No live Claude call is made.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from listing_agent import claude_code, cli
from listing_agent.collectors import COINGECKO
from listing_agent.http import HttpClient
from listing_agent.research import Research

ROOT = Path(__file__).resolve().parent.parent

FAKE = r'''#!PYTHON
import json, os, subprocess, sys, time
mode = os.environ["FAKE_MODE"]
args = sys.argv[1:]
sys.stdin.read()
json.dump({"args": args, "has_key": "ANTHROPIC_API_KEY" in os.environ}, open(os.environ["FAKE_LOG"], "w"))
if mode == "timeout":
    time.sleep(30)
if mode == "bad_json":
    print("this is not json"); sys.exit(0)
if mode == "not_signed_in":
    print(json.dumps({"subtype": "success", "is_error": True, "result": "Not logged in · Please run /login"}))
    sys.exit(1)
server = json.load(open(args[args.index("--mcp-config") + 1]))["mcpServers"]["listing"]
calls = [("initialize", {}), ("tools/call", {"name": "market"}), ("tools/call", {"name": "scorecard"})]
lines = "".join(json.dumps({"jsonrpc": "2.0", "id": i, "method": m, "params": p}) + "\n"
                for i, (m, p) in enumerate(calls))
subprocess.run([server["command"], *server["args"]], input=lines, text=True, check=True,
               capture_output=True, env={**os.environ, **server["env"]})
print(json.dumps({"is_error": False, "result": "## Summary\nFake narrative.",
                  "modelUsage": {"fake-model": {"outputTokens": 5}}}))
'''


def seed_market(cache: Path) -> HttpClient:
    http = HttpClient(cache_dir=cache)
    url = (f"{COINGECKO}/coins/testcoin?community_data=false&developer_data=false"
           "&localization=false&tickers=false")
    cache.mkdir(parents=True, exist_ok=True)
    http._cache_path(url).write_text(json.dumps(
        {"id": "testcoin", "name": "Test Coin", "symbol": "tst",
         "market_data": {"market_cap": {"usd": 100}}}))
    return http


@pytest.fixture
def fake(tmp_path, monkeypatch):
    executable = tmp_path / "bin" / "claude"
    executable.parent.mkdir()
    executable.write_text(FAKE.replace("PYTHON", sys.executable))
    executable.chmod(0o755)
    monkeypatch.setenv("PATH", f"{executable.parent}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FAKE_LOG", str(tmp_path / "args.json"))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    return lambda mode: monkeypatch.setenv("FAKE_MODE", mode)


def make_research(tmp_path):
    research = Research("testcoin", seed_market(tmp_path / "cache"))
    research.collect("market")
    research.collect_all = lambda: None  # keep the test offline
    return research


def test_success_uses_only_our_tools(fake, tmp_path, monkeypatch):
    fake("success")
    research = make_research(tmp_path)
    cli.evaluate(research, tmp_path / "out")  # auto picks the CLI on PATH
    memo = (tmp_path / "out" / "memo.md").read_text()
    assert "backend: claude-code" in memo and "model: fake-model" in memo
    assert "tool calls: market, scorecard" in memo and research.facts["market"]["name"] == "Test Coin"
    args = json.loads((tmp_path / "args.json").read_text())["args"]
    assert args[args.index("--tools") + 1] == "" and "--strict-mcp-config" in args and "--bare" not in args
    allowed = args[args.index("--allowedTools") + 1].split(",")
    assert all(name.startswith("mcp__listing__") for name in allowed)


def test_api_variables_are_not_passed_to_the_cli(fake, tmp_path, monkeypatch):
    fake("success")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "dummy-test-value")
    cli.evaluate(make_research(tmp_path), tmp_path / "out", backend="claude-code")
    assert json.loads((tmp_path / "args.json").read_text())["has_key"] is False


@pytest.mark.parametrize("mode, reason", [("not_signed_in", "sign in"), ("bad_json", "valid JSON"),
                                          ("timeout", "did not finish")])
def test_failures_fall_back_loudly(fake, tmp_path, monkeypatch, capsys, mode, reason):
    fake(mode)
    if mode == "timeout":
        real = claude_code.run
        monkeypatch.setattr(claude_code, "run", lambda research, **kw: real(research, timeout=1, **kw))
    cli.evaluate(make_research(tmp_path), tmp_path / "out", backend="claude-code")
    memo = (tmp_path / "out" / "memo.md").read_text()
    assert "DETERMINISTIC TEMPLATE" in memo and "backend: claude-code" in memo and reason in memo
    assert reason in capsys.readouterr().err


def test_backend_order(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "dummy-test-value")
    assert cli.resolve_backend("auto") == "api"
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    monkeypatch.setattr(cli.shutil, "which", lambda name: "/x/claude")
    assert cli.resolve_backend("auto") == "claude-code"
    monkeypatch.setattr(cli.shutil, "which", lambda name: None)
    assert cli.resolve_backend("auto") == "template"


@pytest.mark.parametrize("bad", ["--help", "a b", "x;rm", "../etc"])
def test_coin_id_is_validated(bad):
    with pytest.raises(ValueError):
        claude_code.check_coin_id(bad)


def test_mcp_server_stdio_round_trip(tmp_path):
    seed_market(tmp_path / "cache")
    server = subprocess.Popen(
        [sys.executable, "-m", "listing_agent.mcp_server", "--coin-id", "testcoin",
         "--state", str(tmp_path / "state.json"), "--cache-dir", str(tmp_path / "cache")],
        cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def ask(i, method, params=None):
        server.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}}) + "\n")
        server.stdin.flush()
        return json.loads(server.stdout.readline())

    try:
        assert ask(1, "initialize")["result"]["capabilities"] == {"tools": {}}
        server.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
        names = [t["name"] for t in ask(2, "tools/list")["result"]["tools"]]
        assert names == ["market", "narrative", "defillama", "dex", "holders", "scorecard"]
        result = ask(3, "tools/call", {"name": "market"})["result"]
        assert result["isError"] is False and "Test Coin" in result["content"][0]["text"]
        assert "error" in ask(4, "tools/call", {"name": "Bash"})
    finally:
        server.stdin.close()
        server.wait(timeout=10)
    assert json.loads((tmp_path / "state.json").read_text())["calls"] == ["market"]
