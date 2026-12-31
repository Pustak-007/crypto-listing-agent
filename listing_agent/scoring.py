"""Transparent listing rubric.

Each criterion scores 0-5 from fixed thresholds. The total is the weighted mean
of the criteria that have data, scaled to 100. Missing data is never scored as
zero or guessed: it lowers ``coverage`` instead, and below 60% coverage no
verdict is given. Thresholds are this project's own judgement, not an exchange
standard.
"""
from __future__ import annotations

from .research import Research

WEIGHTS = {
    "market_size": 10,
    "trading_volume": 15,
    "dex_liquidity": 15,
    "tvl": 10,
    "dilution": 15,
    "holder_concentration": 15,
    "funding": 10,
    "narrative": 10,
}
MIN_COVERAGE = 60


def _at_least(value, thresholds) -> int:
    """Score = number of thresholds met (ascending list of five)."""
    return sum(value >= t for t in thresholds)


def _at_most(value, thresholds) -> int:
    """Score = number of thresholds not exceeded (descending list of five)."""
    return sum(value <= t for t in thresholds)


def score(research: Research) -> dict:
    market = research.facts.get("market", {})
    llama = research.facts.get("defillama", {})
    dex = research.facts.get("dex", {})
    story = research.facts.get("narrative", {})
    rows: dict[str, tuple[int | None, str]] = {}

    def put(name, value, fn, thresholds, describe):
        rows[name] = (None, "not available") if value is None else (fn(value, thresholds), describe(value))

    money = lambda v: f"${v:,.0f}"
    put("market_size", market.get("market_cap_usd"), _at_least,
        [10e6, 50e6, 200e6, 1e9, 5e9], lambda v: f"market cap {money(v)}")
    put("trading_volume", market.get("volume_24h_usd"), _at_least,
        [0.5e6, 2e6, 10e6, 50e6, 200e6], lambda v: f"24h volume {money(v)}")
    put("dex_liquidity", dex.get("liquidity_usd"), _at_least,
        [0.1e6, 0.5e6, 2e6, 10e6, 50e6], lambda v: f"DEX pool liquidity {money(v)}")
    put("tvl", llama.get("tvl_usd") or None, _at_least,
        [5e6, 25e6, 100e6, 500e6, 2e9], lambda v: f"TVL {money(v)}")

    mc, fdv = market.get("market_cap_usd"), market.get("fdv_usd")
    put("dilution", fdv / mc if mc and fdv else None, _at_most,
        [10, 5, 3, 2, 1.25], lambda v: f"FDV / market cap {v:.2f}x")
    put("holder_concentration", research.top10_pct()[0], _at_most,
        [90, 75, 60, 40, 25], lambda v: f"top 10 holders {v:.1f}% of supply")

    rounds, _ = research.funding()
    raised = sum(r.get("amount_usd_m") or 0 for r in rounds or [])
    put("funding", raised or None, _at_least,
        [1, 5, 15, 50, 150], lambda v: f"${v:,.1f}M disclosed funding")

    if story and story.get("categories"):
        percentile = sum(c["percentile"] for c in story["categories"]) / len(story["categories"])
        signals = {
            "average category percentile 50+": percentile >= 50,
            "average category percentile 75+": percentile >= 75,
            "beat BTC over 7d": (story.get("vs_btc_7d_pct_points") or 0) > 0,
            "beat BTC over 30d": (story.get("vs_btc_30d_pct_points") or 0) > 0,
            "on a trending list": research.coin_id in story["trending_ids"]
                                  or any(c["trending"] for c in story["categories"]),
        }
        met = [name for name, ok in signals.items() if ok]
        rows["narrative"] = (len(met), "; ".join(met) or "no signal met")
    rows.setdefault("narrative", (None, "not available"))

    scored = {k: v[0] for k, v in rows.items() if v[0] is not None}
    weight = sum(WEIGHTS[k] for k in scored)
    total = round(sum(WEIGHTS[k] * s / 5 for k, s in scored.items()) / weight * 100) if weight else None
    coverage = round(100 * weight / sum(WEIGHTS.values()))

    flags = risk_flags(research)
    if total is None or coverage < MIN_COVERAGE:
        verdict = "INSUFFICIENT DATA"
    elif any(f["severity"] == "high" for f in flags):
        verdict = "ESCALATE: high-severity flag"
    elif total >= 70:
        verdict = "PROCEED to due diligence"
    elif total >= 45:
        verdict = "WATCHLIST"
    else:
        verdict = "DECLINE for now"
    return {
        "criteria": {k: {"score": rows[k][0], "weight": WEIGHTS[k], "basis": rows[k][1]} for k in WEIGHTS},
        "total": total, "coverage_pct": coverage, "verdict": verdict, "flags": flags,
    }


def risk_flags(research: Research) -> list[dict]:
    market = research.facts.get("market", {})
    held = research.facts.get("holders", {})
    dex = research.facts.get("dex", {})
    flags: list[dict] = []
    add = lambda severity, code, text: flags.append({"severity": severity, "code": code, "text": text})

    if held.get("is_honeypot"):
        add("high", "honeypot", "GoPlus reports honeypot behaviour")
    tax = max(held.get("buy_tax_pct") or 0, held.get("sell_tax_pct") or 0)
    if tax > 5:
        add("high", "transfer_tax", f"buy/sell tax up to {tax:.1f}%")
    if held.get("is_open_source") is False:
        add("high", "closed_source", "contract source is not verified")
    if held.get("is_proxy"):
        add("medium", "upgradeable", "proxy contract: confirm who can upgrade it")

    mc, fdv = market.get("market_cap_usd"), market.get("fdv_usd")
    if mc and fdv and fdv / mc >= 3:
        add("high" if fdv / mc >= 5 else "medium", "dilution", f"FDV is {fdv / mc:.1f}x market cap")
    top10 = research.top10_pct()[0]
    if top10 is not None and top10 > 60:
        add("medium", "concentration", f"top 10 addresses hold {top10:.1f}%: identify them")
    whale = held.get("largest_non_contract_pct")
    if whale is not None and whale > 10:
        add("medium", "whale", f"one non-contract address holds {whale:.1f}%")
    insider = max(held.get("creator_pct") or 0, held.get("owner_pct") or 0)
    if insider > 5:
        add("medium", "owner_holding", f"contract creator or owner holds {insider:.1f}%")
    liquidity = dex.get("liquidity_usd")
    if liquidity is not None and liquidity < 500_000:
        add("medium", "thin_liquidity", f"only ${liquidity:,.0f} of DEX liquidity on {dex['chain']}")
    return flags
