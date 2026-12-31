"""One collector per data source. Each returns a plain dict of facts.

A value that a source does not provide is ``None``; collectors never estimate.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from .http import FetchError, HttpClient

COINGECKO = "https://api.coingecko.com/api/v3"
LLAMA = "https://api.llama.fi"
DEXSCREENER = "https://api.dexscreener.com"
GOPLUS = "https://api.gopluslabs.io/api/v1"

# CoinGecko platform id -> (DexScreener chain id, GoPlus EVM chain id)
CHAINS = {
    "ethereum": ("ethereum", "1"),
    "arbitrum-one": ("arbitrum", "42161"),
    "binance-smart-chain": ("bsc", "56"),
    "base": ("base", "8453"),
    "optimistic-ethereum": ("optimism", "10"),
    "polygon-pos": ("polygon", "137"),
    "avalanche": ("avalanche", "43114"),
    "solana": ("solana", None),
}
BURN_ADDRESSES = {"0x0000000000000000000000000000000000000000",
                  "0x000000000000000000000000000000000000dead"}


def _coingecko_headers() -> dict:
    key = os.environ.get("COINGECKO_API_KEY")
    return {"x-cg-demo-api-key": key} if key else {}


def coingecko(http: HttpClient, coin_id: str) -> dict:
    d = http.get_json(f"{COINGECKO}/coins/{coin_id}", {
        "localization": "false", "tickers": "false",
        "community_data": "false", "developer_data": "false",
    }, _coingecko_headers())
    m = d.get("market_data") or {}
    usd = lambda key: (m.get(key) or {}).get("usd")

    platforms = {k: v for k, v in (d.get("platforms") or {}).items() if k and v}
    home = d.get("asset_platform_id")
    candidates = ([home] if home in platforms else []) + list(platforms)
    platform = next((p for p in candidates if p in CHAINS), None)

    return {
        "id": d.get("id"),
        "name": d.get("name"),
        "symbol": (d.get("symbol") or "").upper(),
        "rank": d.get("market_cap_rank"),
        "categories": [c for c in d.get("categories") or [] if c],
        "price_usd": usd("current_price"),
        "market_cap_usd": usd("market_cap") or None,
        "fdv_usd": usd("fully_diluted_valuation") or None,
        "volume_24h_usd": usd("total_volume"),
        "price_change_7d_pct": m.get("price_change_percentage_7d"),
        "price_change_30d_pct": m.get("price_change_percentage_30d"),
        "circulating_supply": m.get("circulating_supply"),
        "total_supply": m.get("total_supply"),
        "max_supply": m.get("max_supply"),
        "platform": platform,
        "contract": platforms.get(platform) if platform else None,
    }


def narrative(http: HttpClient, categories: list[str]) -> dict:
    """Narrative signals: CoinGecko trending coins and category 24h change."""
    trending = http.get_json(f"{COINGECKO}/search/trending", headers=_coingecko_headers())
    all_categories = http.get_json(f"{COINGECKO}/coins/categories", headers=_coingecko_headers())
    wanted = {c.lower() for c in categories}
    matched = [{"name": c["name"], "change_24h_pct": c.get("market_cap_change_24h")}
               for c in all_categories
               if c.get("name", "").lower() in wanted and c.get("market_cap_change_24h") is not None]
    changes = sorted(c["market_cap_change_24h"] for c in all_categories
                     if c.get("market_cap_change_24h") is not None)
    return {
        "trending_ids": [c["item"]["id"] for c in trending.get("coins", [])],
        "categories": matched,
        "market_median_category_change_24h_pct": changes[len(changes) // 2] if changes else None,
    }


def defillama(http: HttpClient, coin_id: str) -> dict:
    """TVL, funding rounds and DEX volume for the protocol or chain behind a coin."""
    out = {"match": None, "tvl_usd": None, "raises": None, "dex_volume_24h_usd": None,
           "dex_volume_30d_usd": None}

    for chain in http.get_json(f"{LLAMA}/v2/chains"):
        if chain.get("gecko_id") == coin_id:
            out.update(match=f"chain:{chain['name']}", tvl_usd=chain.get("tvl"))
            try:
                v = http.get_json(f"{LLAMA}/overview/dexs/{chain['name']}", {
                    "excludeTotalDataChart": "true", "excludeTotalDataChartBreakdown": "true"})
                out.update(dex_volume_24h_usd=v.get("total24h"), dex_volume_30d_usd=v.get("total30d"))
            except FetchError:
                pass
            return out

    listed = [p for p in http.get_json(f"{LLAMA}/protocols") if p.get("gecko_id") == coin_id]
    slugs = [coin_id]
    for p in listed:
        parent = p.get("parentProtocol") or ""
        slugs += [parent.removeprefix("parent#"), p.get("slug")]
    for slug in dict.fromkeys(s for s in slugs if s):
        try:
            d = http.get_json(f"{LLAMA}/protocol/{slug}")
        except FetchError:
            continue
        if d.get("gecko_id") != coin_id and not any(p.get("slug") == slug for p in listed):
            continue
        current = d.get("currentChainTvls") or {}
        # keys such as "Ethereum-staking" or "borrowed" are not part of headline TVL
        extra = {"staking", "pool2", "borrowed", "vesting", "offers", "treasury"}
        tvl = sum(v for k, v in current.items() if "-" not in k and k not in extra)
        raises = [{
            "date": datetime.fromtimestamp(r["date"], tz=timezone.utc).date().isoformat(),
            "round": r.get("round"),
            "amount_usd_m": r.get("amount"),
            "lead_investors": r.get("leadInvestors") or [],
        } for r in d.get("raises") or [] if r.get("date")]
        out.update(match=f"protocol:{slug}", tvl_usd=tvl if current else None,
                   raises=raises or None)
        try:
            v = http.get_json(f"{LLAMA}/summary/dexs/{slug}", {"excludeTotalDataChart": "true"})
            out.update(dex_volume_24h_usd=v.get("total24h"), dex_volume_30d_usd=v.get("total30d"))
        except FetchError:
            pass  # not a DEX
        return out
    return out


def dexscreener(http: HttpClient, platform: str, contract: str) -> dict:
    """On-chain pool liquidity and volume on the token's main chain."""
    chain = CHAINS[platform][0]
    pairs = http.get_json(f"{DEXSCREENER}/token-pairs/v1/{chain}/{contract}") or []
    total = lambda *keys: sum((p.get(keys[0]) or {}).get(keys[1]) or 0 for p in pairs)
    top = max(pairs, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0, default=None)
    return {
        "chain": chain,
        "pairs_returned": len(pairs),
        "liquidity_usd": total("liquidity", "usd") if pairs else None,
        "volume_24h_usd": total("volume", "h24") if pairs else None,
        "top_pair": None if not top else {
            "dex": top.get("dexId"), "url": top.get("url"),
            "liquidity_usd": (top.get("liquidity") or {}).get("usd")},
    }


def holders(http: HttpClient, platform: str, contract: str) -> dict:
    """Holder concentration and contract flags from GoPlus (EVM chains only)."""
    chain_id = CHAINS[platform][1]
    if not chain_id:
        raise FetchError(f"holder data is only supported on EVM chains, not {platform}")
    d = http.get_json(f"{GOPLUS}/token_security/{chain_id}", {"contract_addresses": contract.lower()})
    info = next(iter((d.get("result") or {}).values()), None)
    if not info:
        raise FetchError("GoPlus returned no data for this contract")
    top = [h for h in info.get("holders") or [] if h.get("address", "").lower() not in BURN_ADDRESSES][:10]
    pct = lambda rows: 100 * sum(float(h.get("percent") or 0) for h in rows) if top else None
    flag = lambda key: {"1": True, "0": False}.get(info.get(key))
    tax = lambda key: float(info[key]) * 100 if info.get(key) not in (None, "") else None
    count = info.get("holder_count")
    return {
        "chain_id": chain_id,
        "holder_count": int(count) if count else None,
        "top10_pct": pct(top),
        "top10_non_contract_pct": pct([h for h in top if not h.get("is_contract")]),
        "is_honeypot": flag("is_honeypot"),
        "is_open_source": flag("is_open_source"),
        "is_proxy": flag("is_proxy"),
        "buy_tax_pct": tax("buy_tax"),
        "sell_tax_pct": tax("sell_tax"),
    }
