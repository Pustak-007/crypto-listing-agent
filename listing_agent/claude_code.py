"""Agent backend that runs the loop through the user's own Claude Code CLI.

``claude -p`` is started unmodified, with every built-in tool disabled and only
this project's MCP tools allowed, so third-party text returned by the APIs
cannot lead to shell or file access. The user signs in with the normal CLI;
this module never reads or handles credentials.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .agent import SYSTEM, TOOLS, AgentError
from .research import Research, check_coin_id

DEFAULT_MODEL = "sonnet"
TIMEOUT_SECONDS = 600
# If set, the CLI would bill an API account instead of using the signed-in plan.
API_VARIABLES = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")
PACKAGE_ROOT = Path(__file__).resolve().parent.parent


def build_command(executable: str, mcp_config: Path, model: str) -> list[str]:
    return [
        executable, "-p",
        "--output-format", "json",
        "--model", model,
        "--system-prompt", SYSTEM,
        "--tools", "",  # no built-in tools at all
        "--mcp-config", str(mcp_config),
        "--strict-mcp-config",
        "--allowedTools", ",".join(f"mcp__listing__{t['name']}" for t in TOOLS),
        "--disallowedTools", "mcp__claude-artifacts",
        "--permission-mode", "dontAsk",  # anything not allowed above is denied
        "--setting-sources", "",  # skip user and project settings, including hooks
        "--disable-slash-commands",
        "--no-session-persistence",
        "--max-turns", "20",
    ]


def _short(text: str) -> str:
    return " ".join(str(text).split())[:300] or "no error message"


def _parse(stdout: str) -> dict | None:
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def run(research: Research, executable: str | None = None, model: str | None = None,
        timeout: float = TIMEOUT_SECONDS, manual: str | Path | None = None) -> tuple[str, str, list[str]]:
    """Return (narrative_markdown, model, tool_call_names) or raise AgentError."""
    coin_id = check_coin_id(research.coin_id)
    executable = executable or shutil.which("claude")
    if not executable:
        raise AgentError("the `claude` command was not found on PATH")
    if research.http is None:
        raise AgentError("this backend collects live data and cannot run from a saved snapshot")
    model = model or os.environ.get("LISTING_AGENT_MODEL") or DEFAULT_MODEL

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)  # empty working directory: no project CLAUDE.md or .mcp.json
        state = work / "state.json"
        arguments = ["-m", "listing_agent.mcp_server", "--coin-id", coin_id, "--state", str(state),
                     "--cache-dir", str(Path(research.http.cache_dir).resolve())]
        if manual:
            arguments += ["--manual", str(Path(manual).resolve())]
        config = work / "mcp.json"
        config.write_text(json.dumps({"mcpServers": {"listing": {
            "command": sys.executable, "args": arguments,
            "env": {"PYTHONPATH": str(PACKAGE_ROOT)}}}}))
        environment = {k: v for k, v in os.environ.items() if k not in API_VARIABLES}
        prompt = f"Evaluate the CoinGecko token id '{coin_id}' for listing."
        try:
            done = subprocess.run(build_command(executable, config, model), input=prompt, cwd=work,
                                  env=environment, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise AgentError(f"Claude Code did not finish within {timeout:.0f}s") from None
        except OSError as exc:
            raise AgentError(f"could not start Claude Code: {exc.strerror}") from None
        finally:
            saved = _parse(state.read_text()) if state.exists() else None
            if saved:  # keep real data already fetched, even if the run failed
                research.facts.update(saved["facts"])
                research.errors.update(saved["errors"])

    reply = _parse(done.stdout)
    if reply is None:
        if done.returncode:
            raise AgentError(f"Claude Code exited with code {done.returncode}: {_short(done.stderr or done.stdout)}")
        raise AgentError("Claude Code did not return valid JSON")
    # A failed sign-in or usage limit is reported with is_error true, subtype "success".
    if reply.get("is_error") or done.returncode:
        reason = _short(reply.get("result") or ", ".join(reply.get("errors") or []) or reply.get("subtype"))
        if "logged in" in reason.lower() or "/login" in reason:
            reason += " (run `claude` in a terminal and sign in, then retry)"
        raise AgentError(f"Claude Code reported an error: {reason}")
    text = str(reply.get("result") or "").strip()
    if not text:
        raise AgentError("Claude Code returned no text")
    calls = saved["calls"] if saved else []
    if "market" not in calls:
        raise AgentError("Claude did not call the market tool (is the MCP server connecting?)")
    usage = reply.get("modelUsage") or {}
    used = max(usage, key=lambda name: usage[name].get("outputTokens", 0), default=f"{model} (requested)")
    return text, used, calls
