"""Pre-launch and post-launch operational checklists, tailored by risk flags."""
from __future__ import annotations

FLAG_ACTIONS = {
    "honeypot": "Block listing until security has reproduced and cleared the honeypot finding",
    "transfer_tax": "Test deposit and withdrawal amounts net of transfer tax",
    "closed_source": "Obtain verified source code and an audit before integration",
    "upgradeable": "Record the proxy admin and upgrade process; monitor upgrade events",
    "dilution": "Get the full unlock schedule from the project and model sell pressure",
    "concentration": "Label the top 10 addresses (treasury, vesting, exchange, team)",
    "whale": "Identify the largest non-contract holder and ask about its lock-up",
    "owner_holding": "Ask why the contract creator or owner holds this balance",
    "thin_liquidity": "Require a market-maker commitment before setting a launch date",
}

PRE_LAUNCH = [
    "Verify the contract address against the project's official channels",
    "Confirm chain, token decimals and deposit/withdrawal support with the wallet team",
    "Collect audit reports, tokenomics document and legal/compliance questionnaire",
    "Run compliance screening (restricted jurisdictions, sanctions, token classification)",
    "Agree trading pair, tick size, minimum order and price protection bands",
    "Confirm market maker, target spread and depth",
    "Schedule announcement, deposit opening and trading opening times",
]
POST_LAUNCH = [
    "First hour: watch spread, depth and price gap against other venues",
    "Day 1: confirm deposits and withdrawals reconcile",
    "Day 1 / 7 / 30: record volume retention, depth and unique traders",
    "Check market-maker obligations are being met",
    "Watch the unlock calendar and large transfers to exchange wallets",
    "Day 30: feedback report to the project and the listing team",
]


def build(flags: list[dict], missing: list[str]) -> tuple[list[str], list[str]]:
    pre = [f"[{f['severity'].upper()}] {FLAG_ACTIONS[f['code']]} ({f['text']})"
           for f in flags if f["code"] in FLAG_ACTIONS]
    pre += [f"Request from the project: {item} (not available from data sources)" for item in missing]
    post = list(POST_LAUNCH)
    if any(f["code"] == "upgradeable" for f in flags):
        post.append("Monitor proxy upgrade events for the token contract")
    return pre + PRE_LAUNCH, post


def render(title: str, items: list[str]) -> str:
    return f"# {title}\n\n" + "\n".join(f"- [ ] {item}" for item in items) + "\n"
