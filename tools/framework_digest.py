"""Compare matched public GitHub issue snapshots. Never interpret counts as safety scores."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports" / "epidemic"
ARCHIVE = "https://github.com/JinNing6/CyberHuaTuo/blob/main/reports/epidemic/"
REPOS = {
    "langchain-ai/langchain": "LangChain",
    "crewAIInc/crewAI": "CrewAI",
    "microsoft/autogen": "AutoGen",
    "run-llama/llama_index": "LlamaIndex",
    "openai/openai-python": "OpenAI Python",
    "stanfordnlp/dspy": "DSPy",
    "deepset-ai/haystack": "Haystack",
    "modelcontextprotocol/python-sdk": "MCP Python SDK",
    "pydantic/pydantic-ai": "Pydantic AI",
    "langchain-ai/langgraph": "LangGraph",
}
CLINIC = "https://jinning6.github.io/CyberHuaTuo/clinic/"
TOPICS = {
    "timeout": ("请求超时", "用同一条只读请求分别记录连接、首个响应和结束时间，确认超时发生在哪一步。", CLINIC + "mcp-timeout/"),
    "shutdown": ("会话关闭异常", "在同一个任务内建立并关闭会话，连续运行两次，确认退出时没有残留异常。", CLINIC + "mcp-shutdown/"),
    "rate_limit": ("请求限流", "用本地模拟响应先返回 429 再返回成功，核对等待时间和最大重试次数。", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429"),
    "validation": ("数据校验失败", "用固定样例分别传入完整结果和缺字段结果，确认客户端只接受符合约定的数据。", CLINIC + "tool-results/"),
    "dependencies": ("导入或依赖冲突", "在干净环境按锁文件安装，运行 python -m pip check，再单独导入报错的模块。", "https://pip.pypa.io/en/stable/cli/pip_check/"),
}


def count(value) -> bool:
    return type(value) is int and value >= 0


def rows(report: dict, day: str) -> dict:
    """A missing, failed or duplicated project cannot contribute to a matched comparison."""
    if not isinstance(report, dict) or report.get("report_date") != day or not isinstance(report.get("frameworks"), list):
        return {}
    valid, seen = {}, set()
    for row in report["frameworks"]:
        if not isinstance(row, dict):
            continue
        repo = f"{row.get('owner')}/{row.get('repo')}"
        if repo in seen:
            valid.pop(repo, None)
            continue
        seen.add(repo)
        if repo not in REPOS or row.get("scan_error"):
            continue
        if count(row.get("new_issues_7d")) and count(row.get("closed_issues_7d")):
            valid[repo] = row
    return valid


def snapshot(day: str, projects: dict, cohort: list[str]) -> dict:
    point = {"day": day, "url": ARCHIVE + day + ".json", "opened": None, "closed": None, "closed_per_100": None}
    if all(repo in projects for repo in cohort):
        opened = sum(projects[repo]["new_issues_7d"] for repo in cohort)
        closed = sum(projects[repo]["closed_issues_7d"] for repo in cohort)
        point.update(opened=opened, closed=closed, closed_per_100=round(100 * closed / opened, 1) if opened else None)
    return point


def signals(projects: dict) -> dict | None:
    size, covered = 0, 0
    hits = {key: {} for key in TOPICS}
    for repo, project in projects.items():
        sample = project.get("issue_sample")
        if not isinstance(sample, dict) or not count(sample.get("size")) or not isinstance(sample.get("matches"), dict):
            continue
        n = sample["size"]
        if n > min(50, project["new_issues_7d"]) or (n == 0 and project["new_issues_7d"]):
            continue
        matches = sample["matches"]
        if any(
            key not in TOPICS or not isinstance(ids, list) or len(ids) > n
            or not all(count(i) and i > 0 for i in ids) or len(set(ids)) != len(ids)
            for key, ids in matches.items()
        ):
            continue
        size += n
        covered += 1
        for key, ids in matches.items():
            if ids:
                hits[key][repo] = ids
    if not covered:
        return None
    topics = []
    for key, groups in hits.items():
        if not groups:
            continue
        label, check, guide = TOPICS[key]
        topics.append({
            "key": key, "label": label, "check": check, "guide": guide,
            "count": sum(len(ids) for ids in groups.values()), "repositories": len(groups),
            "examples": [{"repo": repo, "number": ids[0]} for repo, ids in sorted(groups.items())[:3]],
        })
    topics.sort(key=lambda t: (-t["count"], -t["repositories"], t["key"]))
    return {"size": size, "covered": covered, "per_repo_limit": 50, "topics": topics}


def weekly(report: dict, now: datetime, archives: Path = REPORTS) -> dict | None:
    """Seven daily snapshots plus the exact week-ago baseline. Leave mid-week gaps in place."""
    end = now.date()
    current = rows(report, end.isoformat())
    if not current:
        return None
    series = {}
    for offset in range(7, 0, -1):
        day = (end - timedelta(days=offset)).isoformat()
        try:
            past = json.loads((archives / f"{day}.json").read_bytes())
        except (OSError, ValueError):
            past = {}
        series[day] = rows(past, day)
    first = next(iter(series.values()))
    series[end.isoformat()] = current
    cohort = sorted(current.keys() & first.keys()) or sorted(current)
    points = [snapshot(day, projects, cohort) for day, projects in series.items()]
    projects = []
    for repo in cohort:
        opened = current[repo]["new_issues_7d"]
        previous = first.get(repo, {}).get("new_issues_7d")
        projects.append({
            "repo": repo, "name": REPOS[repo], "opened": opened,
            "closed": current[repo]["closed_issues_7d"], "previous_opened": previous,
            "change": opened - previous if previous is not None else None,
        })
    projects.sort(key=lambda p: (-abs(p["change"] or 0), -p["opened"], p["repo"]))
    return {
        "tracked": len(REPOS), "covered": len(current), "projects": projects,
        "snapshots": points, "sample": signals(current),
    }


def change(value: int) -> str:
    return f"增加 {value:,} 条" if value > 0 else f"减少 {-value:,} 条" if value < 0 else "持平"


def analysis(week: dict) -> str:
    start, end = week["snapshots"][0], week["snapshots"][-1]
    cohort = week["projects"]
    sentence = f"{len(cohort)} 个项目近 7 天新增 {end['opened']:,} 条 Issue，关闭 {end['closed']:,} 条。"
    if start["opened"] is None:
        return sentence + "缺少可比的上周快照。"
    delta = end["opened"] - start["opened"]
    sentence += f"与 7 天前的快照相比，新增量{change(delta)}。"
    main = cohort[0]
    if main["change"] and len(cohort) > 1:
        sentence += f"{main['name']} {change(main['change'])}，其余 {len(cohort) - 1} 个项目合计{change(delta - main['change'])}。"
    return sentence


def chart(week: dict) -> dict:
    """Coordinates for an accessible, zero-based chart. Nulls never connect across a gap."""
    points = week["snapshots"][1:]
    maximum = max(1, *(p[key] or 0 for p in points for key in ("opened", "closed")))
    unit = 10 ** max(0, len(str(maximum)) - 2)
    top = ((maximum + 2 * unit - 1) // (2 * unit)) * 2 * unit
    series = {}
    for key in ("opened", "closed"):
        dots, lines, previous = [], [], None
        for i, point in enumerate(points):
            if point[key] is None:
                previous = None
                continue
            dot = (62 + 74 * i, round(184 - 162 * point[key] / top, 1))
            dots.append(dot)
            if previous:
                lines.append((*previous, *dot))
            previous = dot
        series[key] = {"lines": lines, "dots": dots}
    dates = [date.fromisoformat(p["day"]).strftime("%m/%d") for p in points]
    return {"top": top, "series": series, "dates": dates}
