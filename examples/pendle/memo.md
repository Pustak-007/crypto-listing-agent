# Listing evaluation memo: Pendle

- Data fetched: 2026-12-31 11:50 UTC
- Generation mode: DETERMINISTIC TEMPLATE (no LLM) - no API key or --no-llm

## Summary

Pendle (PENDLE): **WATCHLIST**.

### Strengths

- FDV / market cap 1.68x

### Weaknesses

- market cap $178,235,107
- DEX pool liquidity $521,396
- top 10 holders 67.6% of supply
- $3.7M disclosed funding

## Scorecard

**WATCHLIST** - score 51/100, data coverage 100%

| Criterion | Weight | Score (0-5) | Basis |
|---|---|---|---|
| market size | 10 | 2 | market cap $178,235,107 |
| trading volume | 15 | 3 | 24h volume $30,327,353 |
| dex liquidity | 15 | 2 | DEX pool liquidity $521,396 |
| tvl | 10 | 3 | TVL $464,250,104 |
| dilution | 15 | 4 | FDV / market cap 1.68x |
| holder concentration | 15 | 2 | top 10 holders 67.6% of supply |
| funding | 10 | 1 | $3.7M disclosed funding |
| narrative | 10 | 3 | 69% of its categories beat the median category (24h); not on trending list |

## Risk flags

- **medium**: top 10 addresses hold 67.6%: identify them

## Data

| Metric | Value | Source |
|---|---|---|
| Price | $1.022 | CoinGecko |
| Market cap | $178,235,107 | CoinGecko |
| FDV | $299,123,667 | CoinGecko |
| 24h volume (all venues) | $30,327,353 | CoinGecko |
| 30d price change | -16.6% | CoinGecko |
| TVL | $464,250,104 | DefiLlama (protocol:pendle) |
| Protocol/chain DEX volume 24h | $5,092,540 | DefiLlama |
| Token DEX liquidity | $521,396 | DexScreener (ethereum) |
| Token DEX volume 24h | $247,389 | DexScreener |
| Holders | 76,638 | GoPlus |
| Top 10 holder share | 67.6% | GoPlus |
| Top 10, non-contract only | 12.0% | GoPlus |

## Funding rounds

Source: DefiLlama.

- 2021-05-04: Seed, $3.7M (no lead disclosed)
- 2023-08-23: round unnamed, amount undisclosed (Binance Labs)
- 2023-11-09: OTC, amount undisclosed (The Spartan Group)

## Narrative signals

- On CoinGecko trending list: no
- Category 24h market-cap change (median of all categories: +1.41%):
  - Exchange-based Tokens: +3.91%
  - Base Native: +0.47%
  - Decentralized Finance (DeFi): +4.23%
  - Decentralized Exchange (DEX): +8.18%
  - Derivatives: +9.97%
  - YZi Labs (Prev. Binance Labs) Portfolio: +0.89%
  - Automated Market Maker (AMM): +3.23%
  - Yield Farming: +2.21%
  - Liquid Staking: -0.90%
  - Restaking: +1.77%
  - Liquid Restaking Governance Tokens: +1.11%
  - BTCfi Protocol: -0.10%
  - LSDFi: +1.61%
  - Fixed Interest: +1.80%
  - LRTfi: +2.00%
  - Yield Tokenization Protocol: +2.17%

## Sources

- CoinGecko /coins/{id}
- CoinGecko /search/trending and /coins/categories
- DefiLlama /v2/chains, /protocols, /protocol/{slug}, dexs volume
- DexScreener /token-pairs/v1/{chain}/{contract}
- GoPlus /token_security/{chain_id}

_Automated screening aid, not investment advice or a listing decision._
