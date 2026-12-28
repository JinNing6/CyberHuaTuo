"""Coverage and publication behavior under partial availability."""

import json
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from tools import safety_daily as daily

NOW = datetime(2026, 12, 28, 10, 0, tzinfo=timezone.utc)


def test_retry_page_two_retains_page_one_and_respects_cooldown(monkeypatch):
    requests, sleeps = [], []
    monkeypatch.setattr(daily.time, "sleep", sleeps.append)

    def get(request):
        requests.append((request.url.host, request.url.params["page"]))
        if len(requests) == 1:
            return httpx.Response(200, json=[1], headers={"Link": '<https://example.org>; rel="next"'})
        if len(requests) == 2:
            return httpx.Response(429, headers={"Retry-After": "5"})
        if len(requests) == 3:
            raise httpx.ReadTimeout("timeout")
        return httpx.Response(200, json=[2])

    with httpx.Client(transport=httpx.MockTransport(get)) as client:
        assert daily.reviewed(client, NOW) == [1, 2]
    assert requests == [("api.github.com", n) for n in ("1", "2", "2", "2")]
    assert sleeps == [5, 4]


@pytest.mark.parametrize("status,headers", [(422, {}), (429, {"Retry-After": "3600"}), (302, {"Location": "https://example.org/"})])
def test_no_redirect_and_no_early_retry(monkeypatch, status, headers):
    seen = []

    def get(request):
        seen.append(request.url.host)
        return httpx.Response(status, headers=headers)

    with httpx.Client(transport=httpx.MockTransport(get), follow_redirects=True) as client, pytest.raises(httpx.HTTPStatusError):
        daily.reviewed(client, NOW)
    assert seen == ["api.github.com"]


def test_outage_and_recovery_keep_old_edition_and_citation(tmp_path):
    yesterday = NOW - timedelta(days=1)
    daily.render(tmp_path, yesterday, daily.digest(yesterday, []), {})
    archive = tmp_path / "2026-12-27" / "briefing.json"
    saved = archive.read_bytes()
    daily.render(tmp_path, NOW, daily.digest(NOW, None), {})
    live = tmp_path / "latest.json"
    data = json.loads(live.read_bytes())
    assert data["status"] == "unavailable"
    assert data["counts"] is None and data["advisories"] is None
    assert data["previous_complete_url"] == daily.BASE + "2026-12-27/"
    assert data["previous_complete_url"] in (tmp_path / "index.html").read_text(encoding="utf8")
    daily.render(tmp_path, NOW, daily.digest(NOW, []), {})
    recovered = live.read_bytes()
    info = json.loads(recovered)
    assert info["status"] == "ok" and info["counts"] == {"new": 0, "updated": 0, "older": 0}
    assert recovered == (tmp_path / info["day"] / "briefing.json").read_bytes()
    assert archive.read_bytes() == saved
    feed = ET.parse(tmp_path / "feed.xml")
    assert len(feed.findall("{*}entry")) == 2
    assert info["url"] == feed.findtext("{*}entry/{*}id") == data["url"]
    daily.render(tmp_path, NOW, daily.digest(NOW, None), {})
    assert live.read_bytes() == recovered
    query = parse_qs(urlparse(daily.feedback_url(info["day"])).query)
    assert query["edition"] == [info["url"]]


def test_failure_reports_status_without_returning_private_fields(monkeypatch, tmp_path, capsys):
    calls = []
    monkeypatch.setattr(daily.time, "sleep", lambda _: None)

    def unavailable(request):
        calls.append(request.url.host)
        assert request.headers.get("authorization") == "Bearer fake-job-value"
        return httpx.Response(503, text="private-debug-detail")

    client_class = httpx.Client
    monkeypatch.setattr(daily.httpx, "Client", lambda **kwargs: client_class(transport=httpx.MockTransport(unavailable), **kwargs))
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "fake-job-value")
    assert daily.publish({}, tmp_path) is False
    assert calls == ["api.github.com"] * 3
    output = capsys.readouterr().out
    assert "HTTP 503" in output
    public = output + "".join(p.read_text(encoding="utf8") for p in tmp_path.rglob("*") if p.is_file())
    assert "private-debug-detail" not in public and "fake-job-value" not in public
