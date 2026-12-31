"""Command line: ``python -m listing_agent evaluate <coingecko-id>``."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from . import checklists, memo, scoring
from .http import HttpClient
from .research import Research


def evaluate(research: Research, out_dir: Path, use_llm: bool = True, client=None) -> dict:
    summary = mode = None
    if use_llm and (client or os.environ.get("ANTHROPIC_API_KEY")):
        from . import agent
        try:
            summary, model, calls = agent.run(research, client=client)
            mode = f"LLM agent ({model}); tool calls: {', '.join(calls)}"
        except Exception as exc:  # fall back, but say so in the memo
            print(f"LLM agent failed ({type(exc).__name__}: {exc}); using template", file=sys.stderr)
            mode = f"DETERMINISTIC TEMPLATE (no LLM) - the LLM agent failed: {type(exc).__name__}"
    research.collect_all()  # fill anything the agent did not request
    if "market" not in research.facts:
        raise SystemExit(f"could not fetch market data: {research.errors.get('market')}")
    result = scoring.score(research)
    if summary is None:
        summary = memo.template_summary(research, result)
        mode = mode or "DETERMINISTIC TEMPLATE (no LLM) - no API key or --no-llm"

    pre, post = checklists.build(result["flags"], memo.missing_items(research))
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "memo.md": memo.assemble(research, result, summary, mode),
        "pre_launch_checklist.md": checklists.render(f"Pre-launch checklist: {research.coin_id}", pre),
        "post_launch_checklist.md": checklists.render(f"Post-launch checklist: {research.coin_id}", post),
        "data.json": json.dumps({"fetched_at": research.fetched_at, "facts": research.facts,
                                 "errors": research.errors, "score": result}, indent=2),
    }
    for name, text in files.items():
        (out_dir / name).write_text(text)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="listing_agent", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    ev = sub.add_parser("evaluate", help="evaluate one token")
    ev.add_argument("coin_id", help="CoinGecko id, e.g. pendle")
    ev.add_argument("--manual", help="YAML with funding_rounds / top10_holder_pct")
    ev.add_argument("--out", default="output", help="output directory (default: output)")
    ev.add_argument("--no-llm", action="store_true", help="force the deterministic template")
    args = parser.parse_args(argv)
    if not args.coin_id.replace("-", "").replace("_", "").isalnum():
        parser.error("coin_id must contain only letters, digits, '-' or '_'")

    start = time.monotonic()
    research = Research(args.coin_id, HttpClient(), manual=args.manual)
    out_dir = Path(args.out) / research.coin_id
    result = evaluate(research, out_dir, use_llm=not args.no_llm)
    print(f"{result['verdict']} (score {result['total']}, coverage {result['coverage_pct']}%)")
    print(f"Wrote {out_dir}/ in {time.monotonic() - start:.1f}s")
    return 0
