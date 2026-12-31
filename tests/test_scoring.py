from listing_agent import checklists, memo, scoring


def test_missing_data_lowers_coverage_not_score(research):
    result = scoring.score(research)
    assert result["criteria"]["funding"]["score"] is None
    assert result["coverage_pct"] == 90
    assert result["criteria"]["dilution"]["score"] == 1  # 6x
    assert result["verdict"].startswith("ESCALATE")


def test_insufficient_data(research):
    research.facts = {"market": {"market_cap_usd": 1e9}}
    assert scoring.score(research)["verdict"] == "INSUFFICIENT DATA"


def test_manual_input_overrides(research):
    research.manual = {"funding_rounds": [{"amount_usd_m": 20}], "top10_holder_pct": 10}
    result = scoring.score(research)
    assert result["criteria"]["funding"]["score"] == 3
    assert result["criteria"]["holder_concentration"]["score"] == 5


def test_memo_marks_missing_and_checklist_follows_flags(research):
    result = scoring.score(research)
    text = memo.assemble(research, result, memo.template_summary(research, result), "test")
    assert "## Funding rounds\n\nnot available" in text
    pre, _ = checklists.build(result["flags"], memo.missing_items(research))
    assert any("proxy" in item for item in pre) and any("funding rounds" in item for item in pre)
