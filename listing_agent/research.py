"""Run collectors, keep their results, and merge optional manual input."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import collectors
from .http import FetchError, HttpClient

SOURCES = {
    "market": "CoinGecko /coins/{id}",
    "narrative": "CoinGecko /search/trending, /coins/categories and /coins/markets",
    "defillama": "DefiLlama /v2/chains, TVL history, /protocols, /protocol/{slug}, dexs volume",
    "dex": "DexScreener /token-pairs/v1/{chain}/{contract}",
    "holders": "GoPlus /token_security/{chain_id}",
}


def check_coin_id(coin_id: str) -> str:
    """CoinGecko ids are lower-case slugs; anything else is rejected."""
    coin_id = coin_id.strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,99}", coin_id):
        raise ValueError("coin id must be letters, digits, '-' or '_' and start with a letter or digit")
    return coin_id


class Research:
    """Facts gathered so far for one coin."""

    def __init__(self, coin_id: str, http: HttpClient, manual: str | Path | None = None):
        self.coin_id = coin_id.strip().lower()
        self.http = http
        self.facts: dict[str, dict] = {}
        self.errors: dict[str, str] = {}
        self.fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        self.manual = yaml.safe_load(Path(manual).read_text()) or {} if manual else {}

    def collect(self, name: str) -> dict:
        """Run one collector by name. Failures are recorded, not raised."""
        if name not in SOURCES:
            return {"error": f"unknown collector {name!r}"}
        if name in self.facts:
            return self.facts[name]
        try:
            if name == "market":
                result = collectors.coingecko(self.http, self.coin_id)
            elif name == "defillama":
                result = collectors.defillama(self.http, self.coin_id)
            else:
                market = self.facts.get("market") or self.collect("market")
                if "error" in market:
                    raise FetchError("needs market data, which failed")
                if name == "narrative":
                    result = collectors.narrative(self.http, self.coin_id, market["categories"])
                elif not market.get("contract"):
                    raise FetchError("no token contract on a supported chain (native coin?)")
                else:
                    fn = collectors.dexscreener if name == "dex" else collectors.holders
                    result = fn(self.http, market["platform"], market["contract"])
        except FetchError as exc:
            self.errors[name] = str(exc)
            return {"error": str(exc)}
        self.errors.pop(name, None)
        self.facts[name] = result
        return result

    @classmethod
    def from_snapshot(cls, path: str | Path, manual: str | Path | None = None) -> "Research":
        """Rebuild from a saved data.json so a memo can be re-rendered offline."""
        saved = json.loads(Path(path).read_text())
        research = cls(saved["coin_id"], http=None, manual=manual)
        research.facts, research.errors = saved["facts"], saved["errors"]
        research.fetched_at = saved["fetched_at"]
        return research

    def collect_all(self) -> None:
        for name in SOURCES:
            self.collect(name)

    def funding(self) -> tuple[list | None, str | None]:
        if self.manual.get("funding_rounds"):
            return self.manual["funding_rounds"], "manual input file"
        raises = self.facts.get("defillama", {}).get("raises")
        return raises, "DefiLlama" if raises else None

    def top10_pct(self) -> tuple[float | None, str | None]:
        if self.manual.get("top10_holder_pct") is not None:
            return float(self.manual["top10_holder_pct"]), "manual input file"
        value = self.facts.get("holders", {}).get("top10_pct")
        return value, "GoPlus" if value is not None else None
