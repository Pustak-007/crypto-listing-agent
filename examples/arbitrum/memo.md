# Listing evaluation memo: Arbitrum

- Data fetched: 2026-12-31 11:59 UTC
- Generation mode: NARRATIVE FROM FILE (not the automated API loop) - written by Claude in an interactive session from this tool's collected data (data.json), NOT by the automated API loop

## Summary

Arbitrum screens as **WATCHLIST**, at the upper end of that band. It is large and liquid for this rubric (market cap $714,205,055, 24h volume $98,129,093) with substantial chain TVL ($1,122,156,698) and limited dilution (FDV 1.39x market cap). Funding data was not available, so coverage is 90%.

## Narrative and positioning

The token's categories were strong on the day of collection, led by Rollup (percentile 87, trending) and Governance (percentile 82). The price picture is weaker: -15.4% over 30d, and -17.4 points behind bitcoin over 7d while roughly level with it over 30d (+0.6 points). Chain TVL changed -6.3% over 30d.

## Key risks

- The token contract is a proxy, so it can be upgraded: confirm who controls upgrades.
- The top 10 addresses hold 47.6% (largest 24.6%). Non-contract addresses account for 15.4%, the largest of them 4.7%.
- The recent underperformance against bitcoin may reflect token-specific selling; the data here cannot show the cause. Check the unlock calendar in the tracker.
- DEX pool liquidity found for the token is $2,143,998, well below its all-venue volume, so trading depends mainly on centralised venues.

## Open questions for the project

- What are the large contract holders, and which balances can move to exchanges?
- What explains the 7d underperformance?
- What upgrade or governance changes are pending for the token contract?
- Who provides market-making, and what spread and depth do they commit to?

## Scorecard

**WATCHLIST** - score 69/100, data coverage 90%

| Criterion | Weight | Score (0-5) | Basis |
|---|---|---|---|
| market size | 10 | 3 | market cap $714,205,055 |
| trading volume | 15 | 4 | 24h volume $98,129,093 |
| dex liquidity | 15 | 3 | DEX pool liquidity $2,143,998 |
| tvl | 10 | 4 | TVL $1,122,156,698 |
| dilution | 15 | 4 | FDV / market cap 1.39x |
| holder concentration | 15 | 3 | top 10 holders 47.6% of supply |
| funding | 10 | - | not available |
| narrative | 10 | 3 | average category percentile 50+; beat BTC over 30d; on a trending list |

## Risk flags

- **medium**: proxy contract: confirm who can upgrade it

## Data

| Metric | Value | Source |
|---|---|---|
| Price | $0.099124 | CoinGecko |
| Market cap | $714,205,055 | CoinGecko |
| FDV | $991,239,829 | CoinGecko |
| 24h volume (all venues) | $98,129,093 | CoinGecko |
| 30d price change | -15.4% | CoinGecko |
| TVL | $1,122,156,698 | DefiLlama (chain:Arbitrum) |
| TVL change 30d | -6.3% | DefiLlama |
| Protocol/chain DEX volume 24h | $162,998,911 | DefiLlama |
| Token DEX liquidity | $2,143,998 | DexScreener (arbitrum) |
| Token DEX volume 24h | $5,186,016 | DexScreener |
| Holders | 2,406,134 | GoPlus |
| Top 1 holder share | 24.6% | GoPlus |
| Top 5 holder share | 39.8% | GoPlus |
| Top 10 holder share | 47.6% | GoPlus |
| Top 10, non-contract only | 15.4% | GoPlus |
| Top 10, contracts only | 32.2% | GoPlus |
| Largest non-contract holder | 4.7% | GoPlus |
| Top 10 locked share | 0.0% | GoPlus |
| Concentration index (HHI, lower bound) | 678 | GoPlus |
| Creator / owner holding | 0.0% / not available | GoPlus |
| Labelled large holders | not available | GoPlus |

## Funding rounds

not available

## Narrative signals

- On CoinGecko trending coins list: no
- Price change relative to bitcoin: 7d -17.4 points, 30d +0.6 points
- Category momentum (24h market-cap change; percentile among 366 CoinGecko categories):
  - Rollup: +8.63% (percentile 87), trending
  - Governance: +5.98% (percentile 82)
  - Layer 2 (L2): +4.58% (percentile 77)
  - Smart Contract Platform: +4.43% (percentile 76)
  - Made in USA: +1.41% (percentile 50)

## Sources

- CoinGecko /coins/{id}
- CoinGecko /search/trending, /coins/categories and /coins/markets
- DefiLlama /v2/chains, TVL history, /protocols, /protocol/{slug}, dexs volume
- DexScreener /token-pairs/v1/{chain}/{contract}
- GoPlus /token_security/{chain_id}

_Automated screening aid, not investment advice or a listing decision._
