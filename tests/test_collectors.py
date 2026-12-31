from listing_agent import collectors


class FakeHttp:
    def __init__(self, data):
        self.data = data

    def get_json(self, url, params=None, headers=None):
        return self.data


def test_holders_skips_burn_address_and_converts_units():
    payload = {"result": {"0xabc": {"holder_count": "12", "buy_tax": "0.02", "is_proxy": "1", "holders": [
        {"address": "0x000000000000000000000000000000000000dEaD", "percent": "0.5"},
        {"address": "0x1", "percent": "0.2", "is_contract": 1},
        {"address": "0x2", "percent": "0.1", "is_contract": 0}]}}}
    out = collectors.holders(FakeHttp(payload), "ethereum", "0xABC")
    assert round(out["top10_pct"], 6) == 30 and round(out["top10_non_contract_pct"], 6) == 10
    assert out["buy_tax_pct"] == 2 and out["is_proxy"] is True and out["is_honeypot"] is None
