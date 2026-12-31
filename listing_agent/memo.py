"""Memo rendering. Every number in the tables comes from code, not from the LLM."""
from __future__ import annotations

import re

from .research import SOURCES, Research


def _money(value) -> str:
    return "not available" if value is None else f"${value:,.0f}"


def _num(value, fmt="{:,.0f}") -> str:
    return "not available" if value is None else fmt.format(value)


def missing_items(research: Research) -> list[str]:
    missing = []
    if not research.funding()[0]:
        missing.append("funding rounds and investors")
    if research.top10_pct()[0] is None:
        missing.append("holder distribution")
    if not research.facts.get("defillama", {}).get("tvl_usd"):
        missing.append("TVL or another usage metric")
    return missing


def data_section(research: Research) -> str:
    m = research.facts.get("market", {})
    llama = research.facts.get("defillama", {})
    dex = research.facts.get("dex", {})
    held = research.facts.get("holders", {})
    rounds, funding_source = research.funding()
    top10, top10_source = research.top10_pct()
    rows = [
        ("Price", "not available" if m.get("price_usd") is None else f"${m['price_usd']:,.6g}", "CoinGecko"),
        ("Market cap", _money(m.get("market_cap_usd")), "CoinGecko"),
        ("FDV", _money(m.get("fdv_usd")), "CoinGecko"),
        ("24h volume (all venues)", _money(m.get("volume_24h_usd")), "CoinGecko"),
        ("30d price change", _num(m.get("price_change_30d_pct"), "{:+.1f}%"), "CoinGecko"),
        ("TVL", _money(llama.get("tvl_usd") or None), f"DefiLlama ({llama.get('match') or 'no match'})"),
        ("TVL change 30d", _num(llama.get("tvl_change_30d_pct"), "{:+.1f}%"), "DefiLlama"),
        ("Protocol/chain DEX volume 24h", _money(llama.get("dex_volume_24h_usd")), "DefiLlama"),
        ("Token DEX liquidity", _money(dex.get("liquidity_usd")), f"DexScreener ({dex.get('chain', 'n/a')})"),
        ("Token DEX volume 24h", _money(dex.get("volume_24h_usd")), "DexScreener"),
        ("Holders", _num(held.get("holder_count")), "GoPlus"),
        ("Top 1 holder share", _num(held.get("top1_pct"), "{:.1f}%"), "GoPlus"),
        ("Top 5 holder share", _num(held.get("top5_pct"), "{:.1f}%"), "GoPlus"),
        ("Top 10 holder share", _num(top10, "{:.1f}%"), top10_source or "-"),
        ("Top 10, non-contract only", _num(held.get("top10_non_contract_pct"), "{:.1f}%"), "GoPlus"),
        ("Top 10, contracts only", _num(held.get("top10_contract_pct"), "{:.1f}%"), "GoPlus"),
        ("Largest non-contract holder", _num(held.get("largest_non_contract_pct"), "{:.1f}%"), "GoPlus"),
        ("Top 10 locked share", _num(held.get("top10_locked_pct"), "{:.1f}%"), "GoPlus"),
        ("Concentration index (HHI, lower bound)", _num(held.get("hhi_lower_bound")), "GoPlus"),
        ("Creator / owner holding", f"{_num(held.get('creator_pct'), '{:.1f}%')} / {_num(held.get('owner_pct'), '{:.1f}%')}", "GoPlus"),
        ("Labelled large holders", ", ".join(f"{h['tag']} {h['pct']:.1f}%" for h in held.get("labelled") or []) or "not available", "GoPlus"),
    ]
    out = ["## Data", "", "| Metric | Value | Source |", "|---|---|---|"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in rows]

    out += ["", "## Funding rounds", ""]
    if rounds:
        out.append(f"Source: {funding_source}.")
        out.append("")
        for r in rounds:
            amount = f"${r['amount_usd_m']}M" if r.get("amount_usd_m") else "amount undisclosed"
            leads = ", ".join(r.get("lead_investors") or []) or "no lead disclosed"
            out.append(f"- {r.get('date', 'date unknown')}: {r.get('round') or 'round unnamed'}, {amount} ({leads})")
    else:
        out.append("not available")

    story = research.facts.get("narrative", {})
    out += ["", "## Narrative signals", ""]
    if story:
        trending = "yes" if research.coin_id in story["trending_ids"] else "no"
        out.append(f"- On CoinGecko trending coins list: {trending}")
        out.append(f"- Price change relative to bitcoin: 7d {_num(story.get('vs_btc_7d_pct_points'), '{:+.1f}')} points, "
                   f"30d {_num(story.get('vs_btc_30d_pct_points'), '{:+.1f}')} points")
        out.append(f"- Category momentum (24h market-cap change; percentile among "
                   f"{story.get('categories_compared')} CoinGecko categories):")
        out += [f"  - {c['name']}: {c['change_24h_pct']:+.2f}% (percentile {c['percentile']})"
                + (", trending" if c["trending"] else "")
                for c in sorted(story["categories"], key=lambda c: -c["percentile"])] or ["  - not available"]
    else:
        out.append("not available")
    return "\n".join(out)


def scorecard(result: dict) -> str:
    total = "n/a" if result["total"] is None else f"{result['total']}/100"
    out = ["## Scorecard", "",
           f"**{result['verdict']}** - score {total}, data coverage {result['coverage_pct']}%", "",
           "| Criterion | Weight | Score (0-5) | Basis |", "|---|---|---|---|"]
    out += [f"| {k.replace('_', ' ')} | {v['weight']} | {'-' if v['score'] is None else v['score']} | {v['basis']} |"
            for k, v in result["criteria"].items()]
    out += ["", "## Risk flags", ""]
    out += [f"- **{f['severity']}**: {f['text']}" for f in result["flags"]] or ["- none raised by the automated checks"]
    return "\n".join(out)


def template_summary(research: Research, result: dict) -> str:
    """Deterministic summary used when no LLM is available."""
    m = research.facts.get("market", {})
    scored = {k: v for k, v in result["criteria"].items() if v["score"] is not None}
    strong = [v["basis"] for v in scored.values() if v["score"] >= 4]
    weak = [v["basis"] for v in scored.values() if v["score"] <= 2]
    bullet = lambda items: "\n".join(f"- {i}" for i in items) or "- none"
    return (f"## Summary\n\n{m.get('name', research.coin_id)} ({m.get('symbol', '?')}): "
            f"**{result['verdict']}**.\n\n### Strengths\n\n{bullet(strong)}\n\n"
            f"### Weaknesses\n\n{bullet(weak)}")


def assemble(research: Research, result: dict, summary: str, mode: str) -> str:
    name = research.facts.get("market", {}).get("name") or research.coin_id
    out = [f"# Listing evaluation memo: {name}", "",
           f"- Data fetched: {research.fetched_at}", f"- Generation mode: {mode}", "",
           *(["**SYNTHETIC / ILLUSTRATIVE manual input was used: the figures taken from it are invented.**", ""]
             if research.manual.get("illustrative") else []),
           summary.strip(), "", scorecard(result), "", data_section(research), ""]
    if research.errors:
        out += ["## Collection errors", ""] + [f"- {k}: {v}" for k, v in research.errors.items()] + [""]
    out += ["## Sources", ""] + [f"- {SOURCES[k]}" for k in research.facts]
    if research.manual:
        out.append("- Manual input file supplied by the user (not independently verified)")
    out += ["", "_Automated screening aid, not investment advice or a listing decision._", ""]
    return "\n".join(out)


def unverified_numbers(narrative: str, evidence: str) -> list[str]:
    """Numbers in the narrative that do not appear in the scorecard or data tables.

    A simple guard against invented figures: it cannot tell whether a number is
    used for the right thing, and rounded or derived values are reported too.
    """
    pattern = r"\d[\d,]*(?:\.\d+)?"
    known = {n.replace(",", "").rstrip(".") for n in re.findall(pattern, evidence)}
    found = (n.replace(",", "").rstrip(".") for n in re.findall(pattern, narrative))
    return sorted(set(found) - known)
