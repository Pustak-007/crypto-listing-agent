"""Command line: ``python -m listing_agent evaluate <coingecko-id>``."""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from . import checklists, memo, scoring
from .http import HttpClient
from .research import Research, check_coin_id


def read_narrative(path: str | Path) -> tuple[str, str]:
    """Return (markdown, mode label). An `<!-- author: ... -->` line states who wrote it."""
    text = Path(path).read_text()
    author = re.search(r"<!--\s*author:\s*(.*?)\s*-->", text)
    label = author.group(1) if author else "author not stated"
    mode = f"NARRATIVE FROM FILE (not the automated API loop) - {label}"
    return re.sub(r"<!--.*?-->", "", text, flags=re.S).strip(), mode


BACKENDS = ("auto", "api", "claude-code", "template")


def resolve_backend(requested: str) -> str:
    if requested != "auto":
        return requested
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "api"
    return "claude-code" if shutil.which("claude") else "template"


def run_llm(research: Research, backend: str, client=None, manual=None) -> tuple[str | None, str]:
    """Return (narrative or None, mode label). Failures are printed and labelled."""
    try:
        if backend == "api":
            if not (client or os.environ.get("ANTHROPIC_API_KEY")):
                raise RuntimeError("ANTHROPIC_API_KEY is not set")
            from . import agent
            summary, model, calls = agent.run(research, client=client)
            via = "Anthropic API"
        else:
            from . import claude_code
            summary, model, calls = claude_code.run(research, manual=manual)
            via = "Claude Code CLI with the user's own sign-in"
    except Exception as exc:
        reason = " ".join(f"{type(exc).__name__}: {exc}".split())[:400]
        print(f"LLM agent failed (backend {backend}): {reason}\nUsing the deterministic template.",
              file=sys.stderr)
        return None, (f"DETERMINISTIC TEMPLATE (no LLM) - the LLM agent failed (backend: {backend}): {reason}")
    return summary, f"LLM agent (backend: {backend}, {via}; model: {model}); tool calls: {', '.join(calls)}"


def evaluate(research: Research, out_dir: Path, use_llm: bool = True, client=None,
             narrative_file: str | Path | None = None, backend: str = "auto", manual=None) -> dict:
    summary = mode = None
    if narrative_file:
        summary, mode = read_narrative(narrative_file)
    else:
        chosen = "template" if not use_llm else "api" if client else resolve_backend(backend)
        if chosen == "template":
            why = ("--no-llm or --backend template" if not use_llm or backend == "template"
                   else "no ANTHROPIC_API_KEY and no `claude` command")
            mode = f"DETERMINISTIC TEMPLATE (no LLM) - {why}"
        else:
            summary, mode = run_llm(research, chosen, client=client, manual=manual)
    if research.http:  # a snapshot has no client and is used as saved
        research.collect_all()  # fill anything the agent did not request
    if "market" not in research.facts:
        raise SystemExit(f"could not fetch market data: {research.errors.get('market')}")
    result = scoring.score(research)
    unchecked = []
    if summary is not None:
        evidence = memo.scorecard(result) + memo.data_section(research)
        unchecked = memo.unverified_numbers(summary, evidence)
        if unchecked:
            print(f"Check these narrative numbers against the tables: {', '.join(unchecked)}", file=sys.stderr)
            summary += ("\n\n> Figures in this narrative not found verbatim in the tables below: "
                        f"{', '.join(unchecked)}")
    else:
        summary = memo.template_summary(research, result)

    pre, post = checklists.build(result["flags"], memo.missing_items(research))
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "memo.md": memo.assemble(research, result, summary, mode),
        "pre_launch_checklist.md": checklists.render(f"Pre-launch checklist: {research.coin_id}", pre),
        "post_launch_checklist.md": checklists.render(f"Post-launch checklist: {research.coin_id}", post),
        "data.json": json.dumps({"coin_id": research.coin_id, "fetched_at": research.fetched_at, "facts": research.facts,
                                 "errors": research.errors, "score": result}, indent=2),
    }
    for name, text in files.items():
        (out_dir / name).write_text(text)
    return result


def benchmark(coin_id: str, manual_minutes: float, review_minutes: float, log: Path,
              run=None) -> dict:
    """Time one cold-cache template run and compare it with user-measured minutes."""
    def cold_run():
        with tempfile.TemporaryDirectory() as tmp:
            research = Research(coin_id, HttpClient(cache_dir=Path(tmp) / "cache"))
            evaluate(research, Path(tmp) / "out", use_llm=False)

    start = time.monotonic()
    (run or cold_run)()
    seconds = time.monotonic() - start
    with_tool = seconds / 60 + review_minutes
    row = {"recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "coin_id": coin_id,
           "tool_seconds": round(seconds, 1), "manual_minutes": manual_minutes,
           "review_minutes": review_minutes,
           "saving_pct": round(100 * (1 - with_tool / manual_minutes), 1)}
    new = not log.exists()
    with log.open("a", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row))
        if new:
            writer.writeheader()
        writer.writerow(row)
    return row


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="listing_agent", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    ev = sub.add_parser("evaluate", help="evaluate one token")
    ev.add_argument("coin_id", help="CoinGecko id, e.g. pendle")
    ev.add_argument("--manual", help="YAML with funding_rounds / top10_holder_pct")
    ev.add_argument("--out", default="output", help="output directory (default: output)")
    ev.add_argument("--no-llm", action="store_true", help="force the deterministic template")
    ev.add_argument("--backend", choices=BACKENDS, default="auto",
                    help="auto: API key if set, else the claude CLI, else template")
    ev.add_argument("--narrative-file", help="Markdown narrative to use instead of the LLM or template")
    ev.add_argument("--from-data", help="re-render from a saved data.json without fetching")
    bm = sub.add_parser("benchmark", help="record tool runtime against your own manual timing")
    bm.add_argument("coin_id")
    bm.add_argument("--manual-minutes", type=float, required=True, help="time you took by hand")
    bm.add_argument("--review-minutes", type=float, required=True,
                    help="time you spend checking and correcting the tool's output")
    bm.add_argument("--log", default="benchmarks.csv")
    args = parser.parse_args(argv)
    if args.command == "evaluate" and args.no_llm and args.backend not in ("auto", "template"):
        parser.error("--no-llm cannot be combined with --backend " + args.backend)
    try:
        args.coin_id = check_coin_id(args.coin_id)
    except ValueError as exc:
        parser.error(str(exc))

    if args.command == "benchmark":
        if args.manual_minutes <= 0 or args.review_minutes < 0:
            parser.error("manual minutes must be positive and review minutes not negative")
        row = benchmark(args.coin_id, args.manual_minutes, args.review_minutes, Path(args.log))
        print(", ".join(f"{k}={v}" for k, v in row.items()))
        return 0

    start = time.monotonic()
    if args.from_data:
        research = Research.from_snapshot(args.from_data, manual=args.manual)
        if research.coin_id != args.coin_id:
            parser.error(f"{args.from_data} holds data for {research.coin_id}")
    else:
        research = Research(args.coin_id, HttpClient(), manual=args.manual)
    out_dir = Path(args.out) / research.coin_id
    result = evaluate(research, out_dir, use_llm=not args.no_llm, narrative_file=args.narrative_file,
                      backend=args.backend, manual=args.manual)
    print(f"{result['verdict']} (score {result['total']}, coverage {result['coverage_pct']}%)")
    print(f"Wrote {out_dir}/ in {time.monotonic() - start:.1f}s")
    return 0
