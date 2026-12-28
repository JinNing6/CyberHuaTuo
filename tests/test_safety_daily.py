"""Regression tests for the public safety column and dated feed."""

import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import httpx
import pytest

from tools import safety_daily as daily

NOW = datetime(2026, 12, 26, 4, 0, tzinfo=timezone.utc)


def example(code, published=2, updated=1):
    return {
        "ghsa_id": "GHSA-aaaa-bbbb-" + code,
        "type": "reviewed",
        "severity": "high",
        "published_at": (NOW - timedelta(hours=published)).isoformat(),
        "updated_at": (NOW - timedelta(hours=updated)).isoformat(),
        "withdrawn_at": None,
        "vulnerabilities": [
            {"package": {"ecosystem": "pip", "name": "mcp"}, "first_patched_version": "1.30.0"},
            {"package": {"ecosystem": "pip", "name": "mcp"}, "first_patched_version": "2.2.0"},
            {"package": {"ecosystem": "npm", "name": "mcp"}, "first_patched_version": "9"},
        ],
    }


def test_reviewed_windows_are_disjoint_and_keep_both_release_branches():
    new = example("0011")
    records = [
        new,
        new,
        example("0022", 100, 2),
        example("0033", 60, 24),
        example("0044", 1800, 800),
        {**example("0055"), "withdrawn_at": NOW.isoformat()},
        {**example("0066"), "type": "unreviewed"},
        {**example("0077"), "vulnerabilities": []},
    ]
    data = daily.digest(NOW, records)
    assert data["headline"] == "1 条新发，1 条修订"
    assert [n["kind"] for n in data["recent"]] == ["新发", "修订"]
    assert data["recent"][0]["fixes"] == [("mcp", "1.30.0 / 2.2.0")]
    assert len(data["older"]) == 1
    payload = daily.briefing(NOW, data, daily.today_tip(NOW), None)
    assert payload["counts"] == {"new": 1, "updated": 1, "older": 1}
    assert payload["advisories"][0]["fixes"] == [{"package": "mcp", "first_patched": ["1.30.0", "2.2.0"]}]


def test_pages_use_fixed_data_source_and_fail_on_incomplete_search(monkeypatch):
    monkeypatch.setattr(daily.time, "sleep", lambda _: None)
    def fake(request):
        assert request.url.host == "api.github.com"
        assert "authorization" not in request.headers
        page = request.url.params["page"]
        links = {"Link": '<https://example.org/another>; rel="next"'} if page == "1" else {}
        return httpx.Response(200, json=[example("000" + page)], headers=links)

    with httpx.Client(transport=httpx.MockTransport(fake)) as client:
        assert len(daily.reviewed(client, NOW)) == 2
    unavailable = httpx.MockTransport(lambda _: httpx.Response(503))
    with httpx.Client(transport=unavailable) as client, pytest.raises(httpx.HTTPStatusError):
        daily.reviewed(client, NOW)


def test_service_outage_does_not_claim_all_clear_or_erase_valid_edition(tmp_path):
    outage = daily.digest(NOW, None)
    daily.render(tmp_path, NOW, outage, {})
    path = tmp_path / "index.html"
    assert "公告源暂时不可用" in path.read_text("utf8")
    assert "未见新增或修订" not in path.read_text("utf8")
    daily.render(tmp_path, NOW, daily.digest(NOW, []), {})
    content = path.read_bytes()
    assert "未见新增或修订" in content.decode()
    daily.render(tmp_path, NOW, outage, {})
    assert path.read_bytes() == content


def test_permalinks_and_atom_survive_a_new_day_and_same_day_refresh(tmp_path):
    record = example("1337")
    record["html_url"] = "https://example.org/"
    record["summary"] = "PRIVATE_PLACEHOLDER"
    record["vulnerabilities"][0]["first_patched_version"] = "<img src=bad>"
    daily.render(tmp_path, NOW, daily.digest(NOW, [record]), {})
    archive = tmp_path / "2026-12-26" / "index.html"
    original = archive.read_text("utf8")
    assert "待查原文" in original and "2.2.0" in original
    assert all(s not in original for s in ("PRIVATE_PLACEHOLDER", "<img src=bad>", "https://example.org"))
    later = NOW + timedelta(days=1)
    for _ in range(2):
        daily.render(tmp_path, later, daily.digest(later, []), {})
    assert original == archive.read_text("utf8")
    root = ET.parse(tmp_path / "feed.xml").getroot()
    links = root.findall("a:entry/a:id", {"a": daily.ATOM})
    assert [entry.text for entry in links] == [daily.BASE + "2026-12-27/", daily.BASE + "2026-12-26/"]
    assert "2026-12-26/" in (tmp_path / "index.html").read_text("utf8")


def test_activity_omits_failed_frameworks_and_never_counts_labels_as_advisories():
    report = {
        "report_date": "2026-12-25",
        "frameworks": [
            {"scan_error": "no response", "new_issues_7d": 400, "closed_issues_7d": 0},
            {"new_issues_7d": 18, "closed_issues_7d": 2, "critical_issues": [{"title": "private"}]},
        ],
    }
    assert daily.activity(report) == {"count": 1, "day": "2026-12-25", "opened": 18, "closed": 2}
    assert daily.activity({}) is None


def test_daily_scan_keeps_case_statistics_and_writes_an_independent_report(tmp_path, monkeypatch):
    from cyberhuatuo import epidemic_monitor as monitor

    snapshots = tmp_path / "reports" / "epidemic"
    monkeypatch.setattr(monitor.config, "EPIDEMIC_REPORT_DIR", snapshots)
    monkeypatch.setattr(monitor.config, "ROOT_DIR", tmp_path)
    stats = tmp_path / "EPIDEMIC_REPORT.md"
    stats.write_text("existing statistics", encoding="utf-8")
    report = monitor.EpidemicReport(report_date="2026-12-26", generated_at=NOW.isoformat())
    result = monitor.save_report(report, archive_markdown=True)
    assert stats.read_text("utf-8") == "existing statistics"
    assert "2026-12-26" in (snapshots / "latest.md").read_text("utf-8")
    assert result["json_path"] == str(snapshots / "2026-12-26.json")
    assert monitor.load_latest_report()["report_date"] == "2026-12-26"
    assert monitor.save_report(report)["markdown_path"] == str(stats)
