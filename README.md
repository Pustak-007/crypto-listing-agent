# Crypto listing evaluation and brief-generation agent

Give it a CoinGecko token id; it gathers public data and writes a listing
evaluation memo plus pre-launch and post-launch checklists. Claude can drive the
research as a tool-using agent. Without an API key a deterministic template is
used, and the memo says so.

## Architecture

```
cli.py ──> agent.py      Claude tool loop: picks collectors, writes narrative text
   │          │
   │          v
   ├────> research.py ──> collectors.py ──> http.py (cache, pacing, retry)
   ├────> scoring.py      fixed rubric and risk flags
   ├────> checklists.py   base checklists plus actions per risk flag
   └────> memo.py         tables rendered by code, never by the model
```

The model only writes the summary, narrative, risks and open questions. Scores,
verdict and data tables come from code. The model's prose is not fact-checked
automatically, so read it against the tables.

## Setup

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # optional keys
set -a; . ./.env; set +a          # the program reads environment variables
```

## Usage

```bash
python -m listing_agent evaluate pendle
python -m listing_agent evaluate arbitrum --no-llm
python -m listing_agent evaluate <id> --manual my_inputs.yaml --out output
pytest
```

`manual_input.example.yaml` shows the manual file (its values are invented and
the memo labels them so).

## Sample output

Real API responses fetched **2026-12-31**, template mode (no LLM):
[Pendle memo](examples/pendle/memo.md),
[Arbitrum memo](examples/arbitrum/memo.md), with checklists and raw `data.json`
beside each.

| Token | Verdict | Score | Data coverage |
|---|---|---|---|
| Pendle | WATCHLIST | 51 | 100% |
| Arbitrum | WATCHLIST | 69 | 90% (no funding data) |

## Data sources

| Data | Source (all free, no key) |
|---|---|
| Price, market cap, FDV, volume, supply, categories, contract | CoinGecko |
| Narrative signals: trending list, category 24h change | CoinGecko |
| TVL, protocol/chain DEX volume | DefiLlama |
| Funding rounds | DefiLlama `/protocol/{slug}` `raises` field (the `/raises` endpoint is paid) |
| Token pool liquidity and 24h volume | DexScreener |
| Holder concentration, contract flags | GoPlus |

## Scoring rubric

Each criterion scores 0-5: the number of thresholds passed. Total = weighted
mean of criteria that have data, out of 100.

| Criterion | Weight | Thresholds for 1,2,3,4,5 points |
|---|---|---|
| Market cap | 10 | ≥ $10M, 50M, 200M, 1B, 5B |
| 24h volume | 15 | ≥ $0.5M, 2M, 10M, 50M, 200M |
| DEX liquidity | 15 | ≥ $0.1M, 0.5M, 2M, 10M, 50M |
| TVL | 10 | ≥ $5M, 25M, 100M, 500M, 2B |
| FDV / market cap | 15 | ≤ 10x, 5x, 3x, 2x, 1.25x |
| Top-10 holder share | 15 | ≤ 90%, 75%, 60%, 40%, 25% |
| Disclosed funding | 10 | ≥ $1M, 5M, 15M, 50M, 150M |
| Narrative | 10 | 4 × share of the token's categories beating the median category, +1 if trending |

Verdict: coverage under 60% is INSUFFICIENT DATA; otherwise any high-severity
flag means ESCALATE; then ≥70 PROCEED to due diligence, ≥45 WATCHLIST, else
DECLINE. The thresholds are my own judgement, not backtested and not any
exchange's criteria.

## What is and is not verified

- **Run live:** all collectors and the template path, on the dates above.
- **Not run live:** the Claude agent loop. No `ANTHROPIC_API_KEY` was available.
  It is tested with a scripted fake client and with the real `anthropic` SDK
  against a local stub server.

## Runtime, and measuring time saved

A cold-cache run for Pendle took about 10 seconds in template mode, mostly
CoinGecko rate-limit pacing. No time saving has been measured. To measure one:
pick 3-5 tokens, time yourself producing the same memo by hand, then time the
tool **plus your review and corrections**, and compare.

## Limitations

- Funding data exists only for DefiLlama protocols that list it; not for chains.
- Holder data is EVM only, GoPlus returns only the largest holders, and large
  holders are often exchanges, bridges or vesting contracts.
- DEX liquidity covers one chain and only the pairs DexScreener returns.
- Native coins (no contract) get no DEX or holder data, so a high score can rest
  on fewer criteria: check the coverage figure.
- TVL excludes DefiLlama's staking, pool2 and borrowed buckets.
- Responses are cached for 15 minutes, so data can be that much older than the
  memo's timestamp.
- Narrative signals are a rough 24h proxy, not sentiment analysis.

MIT licence.
