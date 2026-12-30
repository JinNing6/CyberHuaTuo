"""Matched weekly snapshots, bounded support signals and independent PyPI coverage."""

import asyncio
import json
import xml.etree.ElementTree as ET
from contextlib import closing
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import httpx
import pytest

from cyberhuatuo.epidemic_monitor import EpidemicMonitor
from cyberhuatuo.issue_signals import title_sample
from tools import framework_digest as stats
from tools import release_digest as versions
from tools import safety_daily as daily

NOW = datetime(2026, 12, 30, 10, tzinfo=timezone.utc)


def project(n, opened, closed, **extra):
    owner, repo = list(stats.REPOS)[n].split("/")
    return dict(owner=owner, repo=repo, new_issues_7d=opened, closed_issues_7d=closed, **extra)


def report(days, *rows):
    return {"report_date": (NOW.date() - timedelta(days=days)).isoformat(), "frameworks": list(rows)}


def store(folder, data):
    (folder / (data["report_date"] + ".json")).write_text(json.dumps(data), encoding="utf8")


def test_week_matches_repositories_and_keeps_chart_gaps(tmp_path):
    store(tmp_path, report(7, project(0, 20, 10), project(1, 40, 2), project(2, 8, 4)))
    store(tmp_path, report(6, project(0, 9, 7), project(2, 7, 2)))
    store(tmp_path, report(5, project(0, 6, 5)))  # missing the second project
    store(tmp_path, report(4, project(0, 6, 5), project(2, 4, 3)))
    store(tmp_path, report(3, project(0, 6, 5), project(2, 4, 3)))
    (tmp_path / "2026-12-28.json").write_text("{", encoding="utf8")
    today = report(0, project(0, 10, 25), project(1, 1, 1, scan_error="error"), project(2, 10, 5),
                   project(3, 50, 1), project(4, False, 0), project(5, 8, 2), project(5, 8, 2))
    data = stats.weekly(today, NOW, tmp_path)
    assert data["covered"] == 3 and len(data["projects"]) == 2
    points = data["snapshots"]
    assert len(points) == 8
    assert points[0]["opened"] == 28 and points[-1]["opened"] == 20 and points[-1]["closed"] == 30
    assert points[-1]["closed_per_100"] == 150
    assert points[2]["opened"] is None and points[5]["closed"] is None
    assert len(stats.chart(data)["series"]["opened"]["lines"]) == 1
    result = stats.analysis(data)
    assert "减少 8 条" in result and "LangChain 减少 10 条" in result and "合计增加 2 条" in result


def test_missing_baseline_is_not_zero_and_wrong_date_never_looks_current(tmp_path):
    current = report(0, project(0, 0, 12))
    week = stats.weekly(current, NOW, tmp_path)
    assert week["snapshots"][0]["opened"] is None
    assert week["snapshots"][-1]["closed_per_100"] is None
    assert week["projects"][0]["change"] is None and "缺少" in stats.analysis(week)
    assert stats.weekly(report(1, project(0, 1, 2)), NOW, tmp_path) is None
    assert stats.weekly(report(0, project(0, -1, 0)), NOW, tmp_path) is None


@pytest.mark.parametrize("bad", [None, [], {}, {"total_count": 0, "incomplete_results": True},
                                 {"total_count": False, "incomplete_results": False}])
def test_failed_counts_cannot_look_like_quiet_projects(bad):
    monitor = EpidemicMonitor()
    monitor.github._request = AsyncMock(return_value=bad)
    with closing(asyncio.new_event_loop()) as loop, pytest.raises(ValueError):
        loop.run_until_complete(monitor._search_count("org", "name"))


def test_title_sample_reuses_same_search_and_discards_raw_text():
    monitor = EpidemicMonitor()
    items = [
        {"number": 2, "title": "Timeout and 429 PRIVATE_PLACEHOLDER", "body": "PRIVATE_PLACEHOLDER"},
        {"number": 2, "title": "Timeout"},
        {"number": 3, "title": "ImportError", "pull_request": {}},
        {"number": 4, "title": "ValidationError in schema"},
        {"number": 5, "title": "after exit: cancel scope"},
    ]
    monitor.github._request = AsyncMock(return_value={"total_count": 70, "incomplete_results": False, "items": items})
    sample = {}
    with closing(asyncio.new_event_loop()) as loop:
        assert loop.run_until_complete(monitor._search_count("org", "name", ["created:>2026-12-23"], "", sample)) == 70
    monitor.github._request.assert_awaited_once_with(
        "GET", "/search/issues", params={"q": "repo:org/name is:issue created:>2026-12-23",
                                        "per_page": 50, "sort": "created", "order": "desc"}, is_search=True)
    assert sample == {"size": 3, "matches": {"timeout": [2], "rate_limit": [2], "validation": [4], "shutdown": [5]}}
    assert "PRIVATE" not in str(sample)
    assert title_sample([{"title": "unrelated", "number": i} for i in range(1, 80)])["size"] == 50


def test_aggregate_signals_count_matched_repositories_and_ignore_malformed_samples():
    sample = {"size": 2, "matches": {"timeout": [1, 2]}}
    broken = {"size": 3, "matches": {"timeout": [1, 1]}}
    data = stats.signals(stats.rows(report(0, project(0, 6, 1, issue_sample=sample), project(1, 6, 1, issue_sample=sample),
                                          project(2, 6, 1, issue_sample=broken)), "2026-12-30"))
    assert data["size"] == 4 and data["covered"] == 2
    assert data["topics"][0]["count"] == 4 and data["topics"][0]["repositories"] == 2
    assert len(data["topics"][0]["examples"]) == 2


def file(hours, requires=">=3.10", yanked=False):
    return {"upload_time_iso_8601": (NOW - timedelta(hours=hours)).isoformat(),
            "yanked": yanked, "requires_python": requires}


def test_backports_do_not_inherit_newer_branches_or_previews():
    history = {
        "1.1.0": [file(220)], "1.1.1": [file(24), file(22)], "1.1.2": [file(1, ">=3.11")],
        "1.3.0": [file(2, ">=3.12")], "1.1.3rc1": [file(1)], "1.1.4": [file(0, yanked=True)],
        "1.1.5": [file(-2)], "1.0.1": [file(168)], "2.0.0": [file(10, ">=3.11"), file(10, ">=3.12")],
    }
    items = {v["version"]: v for v in versions.stable_versions("mcp", history, NOW)}
    assert set(items) == {"1.1.1", "1.1.2", "1.3.0", "2.0.0"}
    assert items["1.1.2"]["previous_version"] == "1.1.1"
    assert items["1.3.0"]["previous_version"] == "1.1.1"
    assert items["1.1.2"]["requirement_changed"] is True
    assert items["2.0.0"]["requirement_changed"] is None
    assert items["2.0.0"]["requires_python"] is None
    assert versions.requirement([file(1, ">=3.9,<3.12"), file(1, "<3.12, >=3.9")]) == ">=3.9,<3.12"
    assert versions.requirement([file(2, "not a version")]) is None


def test_pypi_coverage_never_shares_credentials_or_follows_redirects(monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "private-placeholder")

    def respond(request):
        assert "authorization" not in request.headers and request.url.host == "pypi.org"
        if request.url.path == "/pypi/mcp/json":
            return httpx.Response(200, json={"releases": {"1.0": [file(24)], "1.1": [file(0)]}})
        return httpx.Response(302, headers={"Location": "https://example.org"})

    cls = httpx.Client
    monkeypatch.setattr(versions.httpx, "Client", lambda **kw: cls(transport=httpx.MockTransport(respond), **kw))
    data = versions.collect(("mcp", "openai"), NOW)
    assert data["checked"] == ["mcp"] and data["missing"] == ["openai"]
    assert data["new_24h"] == 1 and data["total_7d"] == 2
    failed = versions.collect(("openai",), NOW)
    assert failed["versions"] is None and failed["new_24h"] is None and failed["total_7d"] is None


def test_one_citation_for_feed_share_and_machine_data(tmp_path):
    release = versions.stable_versions("mcp", {"1.0": [file(200)], "1.1": [file(1, ">=3.12")]}, NOW)
    releases = {"checked": ["mcp"], "missing": [], "new_24h": 1, "total_7d": 1, "versions": release}
    today = report(0, project(0, 5, 7, issue_sample=title_sample([{"number": 9, "title": "timeout PRIVATE"}])))
    daily.render(tmp_path, NOW, daily.digest(NOW, []), today, releases)
    data = json.loads((tmp_path / "latest.json").read_bytes())
    html = (tmp_path / "index.html").read_text(encoding="utf8")
    item = ET.parse(tmp_path / "feed.xml").find("{*}entry")
    assert "mcp 1.1 发布" in item.findtext("{*}title") and "mcp 1.1 发布" in html
    assert "新增 5 条 Issue" in item.findtext("{*}summary") and "新增 5 条 Issue" in html
    assert item.findtext("{*}id") == data["url"] and data["url"] in html
    assert data["ecosystem"]["sample"]["topics"][0]["key"] == "timeout"
    assert data["releases"]["versions"][0]["requirement_changed"] is True
    assert data["counts"]["new"] == 0 and "PRIVATE" not in html and "PRIVATE" not in str(data)
    info = dict(daily.digest(NOW, []), recent=[{}], headline="1 条新发")
    assert daily.lead_story(info, data["ecosystem"], releases, {})["title"] == "1 条新发"
