# Listing evaluation memo: Arbitrum

- Data fetched: 2026-12-31 11:50 UTC
- Generation mode: DETERMINISTIC TEMPLATE (no LLM) - no API key or --no-llm

## Summary

Arbitrum (ARB): **WATCHLIST**.

### Strengths

- 24h volume $99,774,924
- TVL $1,122,156,698
- FDV / market cap 1.39x

### Weaknesses

- none

## Scorecard

**WATCHLIST** - score 69/100, data coverage 90%

| Criterion | Weight | Score (0-5) | Basis |
|---|---|---|---|
| market size | 10 | 3 | market cap $714,081,766 |
| trading volume | 15 | 4 | 24h volume $99,774,924 |
| dex liquidity | 15 | 3 | DEX pool liquidity $2,142,885 |
| tvl | 10 | 4 | TVL $1,122,156,698 |
| dilution | 15 | 4 | FDV / market cap 1.39x |
| holder concentration | 15 | 3 | top 10 holders 47.6% of supply |
| funding | 10 | - | not available |
| narrative | 10 | 3 | 80% of its categories beat the median category (24h); not on trending list |

## Risk flags

- **medium**: proxy contract: confirm who can upgrade it

## Data

| Metric | Value | Source |
|---|---|---|
| Price | $0.099129 | CoinGecko |
| Market cap | $714,081,766 | CoinGecko |
| FDV | $991,068,718 | CoinGecko |
| 24h volume (all venues) | $99,774,924 | CoinGecko |
| 30d price change | -15.4% | CoinGecko |
| TVL | $1,122,156,698 | DefiLlama (chain:Arbitrum) |
| Protocol/chain DEX volume 24h | $162,998,911 | DefiLlama |
| Token DEX liquidity | $2,142,885 | DexScreener (arbitrum) |
| Token DEX volume 24h | $5,192,358 | DexScreener |
| Holders | 2,406,134 | GoPlus |
| Top 10 holder share | 47.6% | GoPlus |
| Top 10, non-contract only | 15.4% | GoPlus |

## Funding rounds

not available

## Narrative signals

- On CoinGecko trending list: no
- Category 24h market-cap change (median of all categories: +1.41%):
  - Smart Contract Platform: +4.43%
  - Made in USA: +1.41%
  - Governance: +5.98%
  - Layer 2 (L2): +4.58%
  - Rollup: +8.63%

## Sources

- CoinGecko /coins/{id}
- CoinGecko /search/trending and /coins/categories
- DefiLlama /v2/chains, /protocols, /protocol/{slug}, dexs volume
- DexScreener /token-pairs/v1/{chain}/{contract}
- GoPlus /token_security/{chain_id}

_Automated screening aid, not investment advice or a listing decision._
