# Listing evaluation memo: Pendle

- Data fetched: 2026-12-31 11:59 UTC
- Generation mode: NARRATIVE FROM FILE (not the automated API loop) - written by Claude in an interactive session from this tool's collected data (data.json), NOT by the automated API loop

## Summary

Pendle screens as **WATCHLIST**. It has measurable usage (TVL $464,250,104) and active trading (24h volume $30,327,353 across venues), with FDV at 1.68x market cap. Against that, TVL changed -39.8% over 30d, on-chain liquidity for the token is modest ($521,396 on Ethereum) and two automated flags concern who holds the supply.

## Narrative and positioning

On the day of collection the token's strongest categories were Derivatives (percentile 89) and Decentralized Exchange (DEX) (percentile 86, on the trending list). Price was ahead of bitcoin by +1.2 points over 7d and roughly level over 30d (+0.1 points), so the category strength has not translated into much outperformance. The momentum figures are a 24h reading and can reverse quickly.

## Key risks

- Usage trend: the -39.8% TVL change needs an explanation before any listing decision.
- Concentration: the top 10 addresses hold 67.6%, but only 12.0% is in non-contract addresses (largest 7.5%). The contracts still need to be identified.
- The contract owner address holds 10.5%.
- Depth: $521,396 of pool liquidity on the chain checked is thin relative to the market cap of $178,235,107.

## Open questions for the project

- What drove the fall in TVL, and is it maturity roll-off or users leaving?
- What are the large contract holders and the owner address, and who controls them?
- Which market maker would support the pair, and with what depth?
- What were the terms and lock-ups of the Binance Labs and Spartan Group rounds, whose amounts are undisclosed? Only a $3.7M seed amount is disclosed.

## Scorecard

**WATCHLIST** - score 53/100, data coverage 100%

| Criterion | Weight | Score (0-5) | Basis |
|---|---|---|---|
| market size | 10 | 2 | market cap $178,235,107 |
| trading volume | 15 | 3 | 24h volume $30,327,353 |
| dex liquidity | 15 | 2 | DEX pool liquidity $521,396 |
| tvl | 10 | 3 | TVL $464,250,104 |
| dilution | 15 | 4 | FDV / market cap 1.68x |
| holder concentration | 15 | 2 | top 10 holders 67.6% of supply |
| funding | 10 | 1 | $3.7M disclosed funding |
| narrative | 10 | 4 | average category percentile 50+; beat BTC over 7d; beat BTC over 30d; on a trending list |

## Risk flags

- **medium**: top 10 addresses hold 67.6%: identify them
- **medium**: contract creator or owner holds 10.5%

## Data

| Metric | Value | Source |
|---|---|---|
| Price | $1.022 | CoinGecko |
| Market cap | $178,235,107 | CoinGecko |
| FDV | $299,123,667 | CoinGecko |
| 24h volume (all venues) | $30,327,353 | CoinGecko |
| 30d price change | -16.6% | CoinGecko |
| TVL | $464,250,104 | DefiLlama (protocol:pendle) |
| TVL change 30d | -39.8% | DefiLlama |
| Protocol/chain DEX volume 24h | $5,092,540 | DefiLlama |
| Token DEX liquidity | $521,396 | DexScreener (ethereum) |
| Token DEX volume 24h | $247,389 | DexScreener |
| Holders | 76,638 | GoPlus |
| Top 1 holder share | 21.5% | GoPlus |
| Top 5 holder share | 55.0% | GoPlus |
| Top 10 holder share | 67.6% | GoPlus |
| Top 10, non-contract only | 12.0% | GoPlus |
| Top 10, contracts only | 55.5% | GoPlus |
| Largest non-contract holder | 7.5% | GoPlus |
| Top 10 locked share | 0.0% | GoPlus |
| Concentration index (HHI, lower bound) | 803 | GoPlus |
| Creator / owner holding | 0.0% / 10.5% | GoPlus |
| Labelled large holders | not available | GoPlus |

## Funding rounds

Source: DefiLlama.

- 2021-05-04: Seed, $3.7M (no lead disclosed)
- 2023-08-23: round unnamed, amount undisclosed (Binance Labs)
- 2023-11-09: OTC, amount undisclosed (The Spartan Group)

## Narrative signals

- On CoinGecko trending coins list: no
- Price change relative to bitcoin: 7d +1.2 points, 30d +0.1 points
- Category momentum (24h market-cap change; percentile among 366 CoinGecko categories):
  - Derivatives: +9.97% (percentile 89)
  - Decentralized Exchange (DEX): +8.18% (percentile 86), trending
  - Decentralized Finance (DeFi): +4.23% (percentile 74)
  - Exchange-based Tokens: +3.91% (percentile 73)
  - Automated Market Maker (AMM): +3.23% (percentile 69)
  - Yield Farming: +2.21% (percentile 61)
  - Yield Tokenization Protocol: +2.17% (percentile 60)
  - LRTfi: +2.00% (percentile 58)
  - Fixed Interest: +1.80% (percentile 56)
  - Restaking: +1.77% (percentile 55)
  - LSDFi: +1.61% (percentile 53)
  - Liquid Restaking Governance Tokens: +1.11% (percentile 46)
  - YZi Labs (Prev. Binance Labs) Portfolio: +0.89% (percentile 44)
  - Base Native: +0.47% (percentile 37)
  - BTCfi Protocol: -0.10% (percentile 24)
  - Liquid Staking: -0.90% (percentile 14)

## Sources

- CoinGecko /coins/{id}
- CoinGecko /search/trending, /coins/categories and /coins/markets
- DefiLlama /v2/chains, TVL history, /protocols, /protocol/{slug}, dexs volume
- DexScreener /token-pairs/v1/{chain}/{contract}
- GoPlus /token_security/{chain_id}

_Automated screening aid, not investment advice or a listing decision._
