import pytest

from listing_agent.research import Research


@pytest.fixture
def research():
    """Research object preloaded with SYNTHETIC facts (test data only)."""
    r = Research("testcoin", http=None)
    r.facts = {
        "market": {"name": "Test Coin", "symbol": "TST", "market_cap_usd": 300e6, "fdv_usd": 1800e6,
                   "volume_24h_usd": 20e6, "price_usd": 1.0, "categories": ["DeFi"],
                   "contract": "0xabc", "platform": "ethereum"},
        "defillama": {"match": "protocol:test", "tvl_usd": 150e6, "raises": None},
        "dex": {"chain": "ethereum", "liquidity_usd": 3e6, "volume_24h_usd": 1e6},
        "holders": {"top10_pct": 70.0, "is_honeypot": False, "is_proxy": True, "is_open_source": True},
        "narrative": {"trending_ids": [], "categories_compared": 100,
                      "categories": [{"name": "DeFi", "change_24h_pct": 2.0, "percentile": 80,
                                      "trending": False}],
                      "vs_btc_7d_pct_points": 1.0, "vs_btc_30d_pct_points": -1.0},
    }
    return r
