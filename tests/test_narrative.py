"""All inputs here are synthetic."""
import json

from listing_agent import cli, memo, scoring
from listing_agent.collectors import _change_30d
from listing_agent.research import Research


def test_narrative_score_counts_signals(research):
    assert scoring.score(research)["criteria"]["narrative"]["score"] == 3


def test_tvl_change():
    day = 86400
    series = [{"date": 0, "tvl": 100}, {"date": 30 * day, "tvl": 150}]
    assert _change_30d(series, "tvl") == 50 and _change_30d(series[:1], "tvl") is None


def test_unverified_numbers():
    assert memo.unverified_numbers("TVL $1,200 and 99%", "TVL $1,200 | 12.5%") == ["99"]


def test_snapshot_and_narrative_file_round_trip(research, tmp_path):
    snapshot = tmp_path / "data.json"
    snapshot.write_text(json.dumps({"coin_id": "testcoin", "fetched_at": "then",
                                    "facts": research.facts, "errors": {}}))
    story = tmp_path / "narrative.md"
    story.write_text("<!-- author: a test -->\n## Summary\nRaised 777 million.")
    cli.evaluate(Research.from_snapshot(snapshot), tmp_path / "out", narrative_file=story)
    text = (tmp_path / "out" / "memo.md").read_text()
    assert "NARRATIVE FROM FILE (not the automated API loop) - a test" in text
    assert "not found verbatim in the tables below: 777" in text and "Data fetched: then" in text


def test_benchmark_records_saving(tmp_path):
    log = tmp_path / "b.csv"
    row = cli.benchmark("testcoin", manual_minutes=10, review_minutes=5, log=log, run=lambda: None)
    assert row["saving_pct"] == 50.0 and "testcoin" in log.read_text()
