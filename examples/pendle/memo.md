# Listing evaluation memo: Pendle

- Data fetched: 2026-12-31 12:30 UTC
- Generation mode: LLM agent (backend: claude-code, Claude Code CLI with the user's own sign-in; model: claude-sonnet-5-6); tool calls: market, defillama, dex, holders, narrative, scorecard

## Summary
Pendle (PENDLE, CoinGecko rank 154) is **WATCHLIST** on the scorecard (51, full data coverage). It trades at $1.02, with a market cap of about $177.9M, FDV of $298.6M and 24h volume of $30.2M. Price is up 7.1% over 7 days and down 16.7% over 30 days. Protocol TVL is $464.3M, down 39.7% in 30 days. The contract is open source, not a proxy and not flagged as a honeypot, with 0% buy and sell tax.

## Narrative and positioning
CoinGecko places Pendle in DeFi, yield tokenization, fixed interest, derivatives, DEX/AMM and restaking categories. On 24h category momentum, Derivatives (88th percentile), DEX (87th) and AMM (75th) are relatively strong. Yield Tokenization Protocol (56th) and Fixed Interest (52nd) are middling. None of these categories is trending, and Pendle is not on the trending list. It beat bitcoin by 1.4 points over 7 days and 0.3 points over 30 days.

Disclosed funding is a $3.7M seed round (May 2021, lead not available). Binance Labs (August 2023) and The Spartan Group (November 2023, OTC) led later entries with undisclosed amounts, so the $3.7M may understate total funding.

## Key risks
- **TVL decline:** the 30-day drop is large, and its cause is not available.
- **Concentration:** the top 10 addresses hold 67.6%. Contracts account for 55.5% and non-contracts for 12.0%. The largest single address holds 21.5%, and none are labelled.
- **Owner holding:** GoPlus attributes 10.5% to the owner (the scorecard flag covers creator or owner; the creator holds 0%).
- **Thin on-chain liquidity:** the Ethereum pools returned hold about $516K, mostly in one Uniswap pool ($462K). This does not measure liquidity on other chains.
- **Dilution:** FDV is 1.68x market cap. Maximum supply and the unlock schedule are not available.

## Open questions for the project
1. What are the top 10 addresses, particularly the 21.5% holder and the contracts?
2. What controls does the owner address have over its 10.5%, and is it a multisig or timelock?
3. What drove the 30-day TVL decline, and has it stabilised?
4. What are the emission and unlock schedules, and is there a supply cap?
5. Who are the market makers, and where is the deepest token liquidity?
6. What were the amounts and lock-up terms of the Binance Labs and Spartan transactions?

> Figures in this narrative not found verbatim in the tables below: 154, 177.9, 298.6, 30.2, 462, 464.3, 516, 6, 7.1

## Scorecard

**WATCHLIST** - score 51/100, data coverage 100%

| Criterion | Weight | Score (0-5) | Basis |
|---|---|---|---|
| market size | 10 | 2 | market cap $177,911,923 |
| trading volume | 15 | 3 | 24h volume $30,209,816 |
| dex liquidity | 15 | 2 | DEX pool liquidity $516,027 |
| tvl | 10 | 3 | TVL $464,331,668 |
| dilution | 15 | 4 | FDV / market cap 1.68x |
| holder concentration | 15 | 2 | top 10 holders 67.6% of supply |
| funding | 10 | 1 | $3.7M disclosed funding |
| narrative | 10 | 3 | average category percentile 50+; beat BTC over 7d; beat BTC over 30d |

## Risk flags

- **medium**: top 10 addresses hold 67.6%: identify them
- **medium**: contract creator or owner holds 10.5%

## Data

| Metric | Value | Source |
|---|---|---|
| Price | $1.02 | CoinGecko |
| Market cap | $177,911,923 | CoinGecko |
| FDV | $298,581,281 | CoinGecko |
| 24h volume (all venues) | $30,209,816 | CoinGecko |
| 30d price change | -16.7% | CoinGecko |
| TVL | $464,331,668 | DefiLlama (protocol:pendle) |
| TVL change 30d | -39.7% | DefiLlama |
| Protocol/chain DEX volume 24h | $4,977,698 | DefiLlama |
| Token DEX liquidity | $516,027 | DexScreener (ethereum) |
| Token DEX volume 24h | $241,779 | DexScreener |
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
- Price change relative to bitcoin: 7d +1.4 points, 30d +0.3 points
- Category momentum (24h market-cap change; percentile among 366 CoinGecko categories):
  - Derivatives: +9.14% (percentile 88)
  - Decentralized Exchange (DEX): +7.80% (percentile 87)
  - Automated Market Maker (AMM): +4.25% (percentile 75)
  - Decentralized Finance (DeFi): +3.96% (percentile 73)
  - Exchange-based Tokens: +3.63% (percentile 72)
  - Yield Farming: +1.84% (percentile 57)
  - Yield Tokenization Protocol: +1.79% (percentile 56)
  - Restaking: +1.61% (percentile 55)
  - LRTfi: +1.66% (percentile 55)
  - LSDFi: +1.36% (percentile 52)
  - Fixed Interest: +1.43% (percentile 52)
  - YZi Labs (Prev. Binance Labs) Portfolio: +0.99% (percentile 47)
  - Liquid Restaking Governance Tokens: +1.06% (percentile 47)
  - Base Native: +0.43% (percentile 39)
  - BTCfi Protocol: -0.70% (percentile 17)
  - Liquid Staking: -1.20% (percentile 14)

## Sources

- CoinGecko /coins/{id}
- DefiLlama /v2/chains, TVL history, /protocols, /protocol/{slug}, dexs volume
- DexScreener /token-pairs/v1/{chain}/{contract}
- GoPlus /token_security/{chain_id}
- CoinGecko /search/trending, /coins/categories and /coins/markets

_Automated screening aid, not investment advice or a listing decision._
