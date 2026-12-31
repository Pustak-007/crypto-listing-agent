import pytest

from listing_agent.http import FetchError, HttpClient


class Response:
    def __init__(self, status, payload=None, headers=None):
        self.status_code, self.payload, self.headers = status, payload, headers or {}

    def json(self):
        return self.payload


class Session:
    def __init__(self, *responses):
        self.responses, self.calls = list(responses), 0

    def get(self, *args, **kwargs):
        self.calls += 1
        return self.responses.pop(0)


def test_retries_rate_limit_then_caches(tmp_path):
    waits = []
    session = Session(Response(429, headers={"Retry-After": "7"}), Response(200, {"ok": 1}))
    client = HttpClient(tmp_path, session=session, sleep=waits.append)
    assert client.get_json("https://example.invalid/x") == {"ok": 1}
    assert client.get_json("https://example.invalid/x") == {"ok": 1}
    assert waits == [7] and session.calls == 2


def test_not_found_is_not_retried(tmp_path):
    session = Session(Response(404))
    with pytest.raises(FetchError):
        HttpClient(tmp_path, session=session, sleep=lambda s: None).get_json("https://example.invalid/x")
    assert session.calls == 1
