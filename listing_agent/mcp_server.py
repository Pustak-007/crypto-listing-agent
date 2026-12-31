"""Minimal MCP stdio server exposing the collectors and scorecard as tools.

Used by the claude-code backend. It speaks newline-delimited JSON-RPC and
offers only these read-only tools. After every call it saves the collected
facts and the call log to --state, which the parent process reads back.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .agent import TOOLS, _run_tool
from .http import HttpClient
from .research import Research, check_coin_id

PROTOCOL_VERSION = "2025-06-18"
NAMES = {tool["name"] for tool in TOOLS}


def save_state(path: Path, research: Research, calls: list[str]) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps({"facts": research.facts, "errors": research.errors, "calls": calls}))
    os.replace(temporary, path)


def handle(message: dict, research: Research, calls: list[str], state: Path) -> dict | None:
    method, params = message.get("method"), message.get("params") or {}
    if "id" not in message:
        return None  # notifications need no reply
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    if method == "initialize":
        reply["result"] = {"protocolVersion": params.get("protocolVersion") or PROTOCOL_VERSION,
                           "capabilities": {"tools": {}},
                           "serverInfo": {"name": "listing", "version": "1.0"}}
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = {"tools": [{"name": t["name"], "description": t["description"],
                                      "inputSchema": t["input_schema"]} for t in TOOLS]}
    elif method == "tools/call":
        name = params.get("name")
        if name not in NAMES:
            reply["error"] = {"code": -32602, "message": f"unknown tool: {name}"}
            return reply
        calls.append(name)
        try:
            text, is_error = _run_tool(research, name)
        except Exception as exc:  # report to the model instead of killing the server
            text, is_error = f"{type(exc).__name__}: {exc}", True
        save_state(state, research, calls)
        reply["result"] = {"content": [{"type": "text", "text": text}], "isError": is_error}
    else:
        reply["error"] = {"code": -32601, "message": f"method not found: {method}"}
    return reply


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="listing_agent.mcp_server")
    parser.add_argument("--coin-id", required=True)
    parser.add_argument("--state", required=True)
    parser.add_argument("--cache-dir", required=True)
    parser.add_argument("--manual")
    args = parser.parse_args(argv)
    research = Research(check_coin_id(args.coin_id), HttpClient(cache_dir=args.cache_dir), manual=args.manual)
    calls: list[str] = []
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        reply = handle(message, research, calls, Path(args.state))
        if reply:
            print(json.dumps(reply), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
