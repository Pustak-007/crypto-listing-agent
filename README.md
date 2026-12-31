# Autonomous Crypto Listing Evaluation & Brief-Generation Agent

Give it a CoinGecko token id; it gathers public data and writes a listing
evaluation memo plus pre-launch and post-launch checklists. Claude can drive the
research as a tool-using agent. Without an API key a deterministic template is
used, and the memo says so.

## Features

- **AI agent workflow:** Python API collectors (CoinGecko, DefiLlama,
  DexScreener, GoPlus) plus LLM synthesis with Claude
- **Project research:** TVL, DEX volume, liquidity, funding rounds, holder
  concentration and narrative trends
- **Standardized output:** token-listing evaluation memos and pre-/post-launch
  operational checklists

[What is and is not verified](#what-is-and-is-not-verified) states what has been
run live.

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
automatically, so read it against the tables. As a partial guard, numbers in a
narrative that do not appear in the scorecard or data tables are listed in the
memo and on screen.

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
python -m listing_agent evaluate pendle --from-data examples/pendle/data.json \
    --narrative-file examples/pendle/narrative.md      # re-render a saved sample
python -m listing_agent benchmark pendle --manual-minutes <yours> --review-minutes <yours>
pytest
```

`manual_input.example.yaml` shows the manual file (its values are invented and
the memo labels them so).

## Sample output

Collected from the live APIs on **2026-12-31**:
[Pendle memo](examples/pendle/memo.md),
[Arbitrum memo](examples/arbitrum/memo.md), with checklists and raw `data.json`
beside each.

**The narrative sections in these two samples were written by Claude in an
interactive session from the tool's collected data, NOT by the automated API
loop.** They are stored in `narrative.md` and rendered with `--narrative-file`.
Scores, verdicts and tables come from the code.

| Token | Verdict | Score | Data coverage |
|---|---|---|---|
| Pendle | WATCHLIST | 53 | 100% |
| Arbitrum | WATCHLIST | 69 | 90% (no funding data) |

## Data sources

| Data | Source (all free, no key) |
|---|---|
| Price, market cap, FDV, volume, supply, categories, contract | CoinGecko |
| Narrative signals: trending coins and categories, category momentum percentile, 7d/30d price change against bitcoin | CoinGecko |
| TVL, 30d TVL change, protocol/chain DEX volume | DefiLlama |
| Funding rounds | DefiLlama `/protocol/{slug}` `raises` field (the `/raises` endpoint is paid) |
| Token pool liquidity and 24h volume | DexScreener |
| Top 1/5/10 shares, contract vs non-contract, locked share, HHI, creator/owner holding, labels, contract flags | GoPlus |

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
| Narrative | 10 | one point each: average category percentile ≥50; ≥75; beat BTC 7d; beat BTC 30d; coin or category trending |

Verdict: coverage under 60% is INSUFFICIENT DATA; otherwise any high-severity
flag means ESCALATE; then ≥70 PROCEED to due diligence, ≥45 WATCHLIST, else
DECLINE. The thresholds are my own judgement, not backtested and not any
exchange's criteria.

## What is and is not verified

- **Run live:** all collectors, the template path and `--narrative-file`.
- **Not run live:** the automated Claude API agent loop. No `ANTHROPIC_API_KEY`
  was available. It is tested with a scripted fake client and with the real
  `anthropic` SDK against a local stub server.

## Measuring time saved

No time saving has been measured. `benchmark` times one cold-cache template run,
takes the minutes **you** spent producing the same memo by hand and checking the
tool's output, and appends the result to `benchmarks.csv`:
saving = 1 - (tool time + review time) / manual time. Use several tokens.
It times the template path, not the LLM loop.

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
- Narrative signals are price and category momentum (mostly 24h), not sentiment
  or social analysis.

MIT licence.
