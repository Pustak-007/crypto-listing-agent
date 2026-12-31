# Listing evaluation memo: Arbitrum

- Data fetched: 2026-12-31 12:31 UTC
- Generation mode: LLM agent (backend: claude-code, Claude Code CLI with the user's own sign-in; model: claude-sonnet-5-6); tool calls: market, defillama, dex, holders, narrative, scorecard

## Summary
Arbitrum (ARB, CoinGecko rank 75) is **WATCHLIST** on the scorecard: 67 total, with 90% coverage. Funding data is not available.

- **Market:** price $0.0986, market cap about $710M, FDV about $986M, 24h volume about $98.7M.
- **Supply:** about 7.21B of a 10B maximum is circulating.
- **On-chain token liquidity:** about $2.14M, with $5.15M in 24h volume, across the 30 Arbitrum pairs returned. The top Uniswap pool holds about $1.15M.
- **Chain activity:** Arbitrum chain TVL is about $1.12B (down 6.2% over 30 days), and chain-wide 30-day DEX volume is about $4.95B. These measure the network, not demand for ARB.

## Narrative and positioning
CoinGecko places ARB in Layer 2, Rollup, Governance and Smart Contract Platform, among other categories. Over 24h, Rollup ranked in the 88th percentile of 366 categories, Governance 81st, Layer 2 77th and Smart Contract Platform 73rd. This is a one-day reading and does not show sustained momentum.

ARB is not on the trending list, and none of the categories checked is trending.

The price fell 11.9% over 7 days and 15.8% over 30 days. Relative to bitcoin, it lagged by 16.9 points over 7 days but led by 1.4 points over 30 days.

## Key risks
- **Recent weakness:** the sharp 7-day underperformance outweighs the slight 30-day lead.
- **Concentration:** the top holder has 24.6% of supply and the top 10 have 47.6%. Contracts account for 32.2 points of the top 10, but the holders are unlabelled, so control of those balances is unknown.
- **Upgradeability:** the token is a proxy contract (medium-severity flag).
- **Liquidity depth:** observed DEX liquidity is small relative to market cap. Centralised exchange order-book depth is not available.
- **Remaining supply:** about 2.79B ARB is not circulating. The unlock schedule is not available.

The holder check reports open-source code, no honeypot and zero buy or sell tax.

## Open questions for the project
1. Who can upgrade the token contract, and what approvals or timelocks apply?
2. Who controls the largest holder address and the other top contract holders?
3. What is the release schedule for the non-circulating supply?
4. What funding rounds and investors can you document?
5. Which market makers support ARB, and what depth do they provide?
6. What explains the recent 7-day underperformance against bitcoin?

> Figures in this narrative not found verbatim in the tables below: 1.12, 1.15, 11.9, 2.14, 2.79, 4.95, 5.15, 6, 7.21, 710, 75, 98.7, 986

## Scorecard

**WATCHLIST** - score 67/100, data coverage 90%

| Criterion | Weight | Score (0-5) | Basis |
|---|---|---|---|
| market size | 10 | 3 | market cap $710,426,344 |
| trading volume | 15 | 4 | 24h volume $98,682,900 |
| dex liquidity | 15 | 3 | DEX pool liquidity $2,135,562 |
| tvl | 10 | 4 | TVL $1,123,100,492 |
| dilution | 15 | 4 | FDV / market cap 1.39x |
| holder concentration | 15 | 3 | top 10 holders 47.6% of supply |
| funding | 10 | - | not available |
| narrative | 10 | 2 | average category percentile 50+; beat BTC over 30d |

## Risk flags

- **medium**: proxy contract: confirm who can upgrade it

## Data

| Metric | Value | Source |
|---|---|---|
| Price | $0.0986 | CoinGecko |
| Market cap | $710,426,344 | CoinGecko |
| FDV | $985,995,384 | CoinGecko |
| 24h volume (all venues) | $98,682,900 | CoinGecko |
| 30d price change | -15.8% | CoinGecko |
| TVL | $1,123,100,492 | DefiLlama (chain:Arbitrum) |
| TVL change 30d | -6.2% | DefiLlama |
| Protocol/chain DEX volume 24h | $162,998,911 | DefiLlama |
| Token DEX liquidity | $2,135,562 | DexScreener (arbitrum) |
| Token DEX volume 24h | $5,150,535 | DexScreener |
| Holders | 2,406,146 | GoPlus |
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
- Price change relative to bitcoin: 7d -16.9 points, 30d +1.4 points
- Category momentum (24h market-cap change; percentile among 366 CoinGecko categories):
  - Rollup: +8.19% (percentile 88)
  - Governance: +5.45% (percentile 81)
  - Layer 2 (L2): +4.45% (percentile 77)
  - Smart Contract Platform: +4.01% (percentile 73)
  - Made in USA: +1.27% (percentile 49)

## Sources

- CoinGecko /coins/{id}
- DefiLlama /v2/chains, TVL history, /protocols, /protocol/{slug}, dexs volume
- DexScreener /token-pairs/v1/{chain}/{contract}
- GoPlus /token_security/{chain_id}
- CoinGecko /search/trending, /coins/categories and /coins/markets

_Automated screening aid, not investment advice or a listing decision._
