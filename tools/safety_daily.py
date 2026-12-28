"""Render the public safety column alongside the existing ecosystem report."""

from __future__ import annotations

import json
import os
import re
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode

import httpx
from jinja2 import Environment, FileSystemLoader, StrictUndefined

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "https://jinning6.github.io/CyberHuaTuo/safety/"
DB = "https://api.github.com/advisories"
ATOM = "http://www.w3.org/2005/Atom"
PACKAGES = (
    "mcp",
    "fastmcp",
    "openai",
    "openai-agents",
    "anthropic",
    "langchain",
    "langchain-core",
    "langgraph",
    "langgraph-checkpoint",
    "pydantic-ai-slim",
    "crewai",
    "llama-index-core",
    "transformers",
    "gradio",
    "litellm",
    "haystack-ai",
)
LEVELS = {"critical": "严重", "high": "高", "medium": "中", "low": "低"}
LOOKBACK = 30
FEED_LIMIT = 30


def utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a time zone")
    return parsed.astimezone(timezone.utc)


def get_page(client: httpx.Client, url: str) -> httpx.Response:
    """Retry transient failures, respecting GitHub's cooldown without blocking publication."""
    for attempt in range(3):
        delay = 2 ** (attempt + 1)
        try:
            response = client.get(url, follow_redirects=False)
            response.raise_for_status()
            return response
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            headers = exc.response.headers
            retry = headers.get("retry-after")
            limited = headers.get("x-ratelimit-remaining") == "0"
            if attempt == 2 or not (
                status in {408, 429, 500, 502, 503, 504} or (status == 403 and (retry or limited))
            ):
                raise
            if retry is not None:
                if not retry.isdigit() or len(retry) > 4:
                    raise
                delay = max(delay, int(retry))
            if limited:
                reset = headers.get("x-ratelimit-reset", "")
                if not reset.isdigit() or len(reset) > 12:
                    raise
                delay = max(delay, int(reset) - int(time.time()) + 1)
            if delay > 30:
                raise
            reason = f"HTTP {status}"
        except httpx.TransportError as exc:
            if attempt == 2:
                raise
            reason = type(exc).__name__
        print(f"Retrying public advisories in {delay}s ({reason})")
        time.sleep(delay)
    raise RuntimeError("Advisory retries exhausted")


def reviewed(client: httpx.Client, now: datetime) -> list[dict]:
    """Only request public, reviewed notices from the fixed GitHub API."""
    query = {
        "affects": ",".join(PACKAGES),
        "type": "reviewed",
        "ecosystem": "pip",
        "modified": ">=" + (now - timedelta(days=LOOKBACK)).date().isoformat(),
        "sort": "updated",
        "direction": "desc",
        "per_page": 100,
    }
    rows = []
    for page in range(1, 6):
        response = get_page(client, DB + "?" + urlencode(dict(query, page=page)))
        batch = response.json()
        if not isinstance(batch, list):
            raise ValueError("Expected an advisory list")
        rows.extend(batch)
        if "next" not in response.links:
            return rows
    raise ValueError("Advisory response incomplete")


def notices(rows: list[dict], now: datetime) -> list[dict]:
    """Only expose labels, release metadata and canonical links for the selected packages."""
    found = {}
    for row in rows:
        if row["withdrawn_at"] or row["type"] != "reviewed":
            continue
        key = row["ghsa_id"]
        if not re.fullmatch(r"GHSA-(?:[a-z0-9]{4}-){2}[a-z0-9]{4}", key):
            raise ValueError("Unexpected advisory identifier")
        published = utc(row["published_at"])
        updated = utc(row["updated_at"])
        if published > now or updated < now - timedelta(days=LOOKBACK):
            continue
        if updated > now or updated < published:
            raise ValueError("Inconsistent advisory timestamps")
        fixes = {}
        for affected in row["vulnerabilities"]:
            package = affected["package"]
            name = package["name"].lower().replace("_", "-")
            if package["ecosystem"] != "pip" or name not in PACKAGES:
                continue
            version = affected.get("first_patched_version")
            if not version or not re.fullmatch(r"[0-9][a-zA-Z0-9.+-]{0,39}", version):
                version = "待查原文"
            fixes.setdefault(name, set()).add(version)
        if not fixes:
            continue
        if key in found and found[key]["updated"] >= updated:
            continue
        found[key] = {
            "id": key,
            "link": f"https://github.com/advisories/{key}",
            "published": published,
            "updated": updated,
            "level": LEVELS.get(row["severity"], "待确认"),
            "fixes": [(name, " / ".join(sorted(fixes[name]))) for name in sorted(fixes)],
        }
    return sorted(found.values(), key=lambda n: (n["updated"], n["id"]), reverse=True)


def digest(now: datetime, rows: list[dict] | None) -> dict:
    """Count each record once. Publication takes precedence over a same-day edit."""
    since = now - timedelta(hours=24)
    selected = notices(rows or [], now)
    for row in selected:
        row["kind"] = "新发" if row["published"] > since else "修订" if row["updated"] > since else "回看"
    changes = Counter(item["kind"] for item in selected)
    new, changed = changes["新发"], changes["修订"]
    if rows is None:
        headline = "公告源暂时不可用"
        details = "本期未能完成公告核对。请查看官方公告或上一期记录。"
    elif new + changed:
        headline = f"{new} 条新发，{changed} 条修订"
        names = sorted({name for row in selected if row["kind"] != "回看" for name, _ in row["fixes"]})
        details = "涉及 " + "、".join(names) + "。先对照项目锁文件，再按公告核对所属版本分支。"
    else:
        headline = "过去 24 小时未见新增或修订"
        details = f"已核对 {len(PACKAGES)} 个 AI 相关 Python 包。" + (
            f"近 {LOOKBACK} 天有 {len(selected)} 条公告发布或更新，旧项目仍值得复查。"
            if selected
            else f"近 {LOOKBACK} 天也未查到这些包的公告变动。"
        )
    return {
        "available": rows is not None,
        "headline": headline,
        "details": details,
        "recent": [r for r in selected if r["kind"] != "回看"],
        "older": [r for r in selected if r["kind"] == "回看"],
        "checked": len(PACKAGES),
        "since": since,
    }


def activity(report: dict) -> dict | None:
    """Give context about support demand only. Never treat bug labels as advisories."""
    valid = [
        row
        for row in report.get("frameworks", [])
        if not row.get("scan_error")
        and type(row.get("new_issues_7d")) is int
        and type(row.get("closed_issues_7d")) is int
        and row["new_issues_7d"] >= 0
        and row["closed_issues_7d"] >= 0
    ]
    if not valid:
        return None
    return {
        "count": len(valid),
        "day": report["report_date"],
        "opened": sum(row["new_issues_7d"] for row in valid),
        "closed": sum(row["closed_issues_7d"] for row in valid),
    }


def today_tip(now: datetime) -> dict:
    tips = json.loads((HERE / "safety" / "practice.json").read_text(encoding="utf-8"))
    start = datetime(2026, 12, 26, tzinfo=timezone.utc).date()
    return tips[(now.date() - start).days % len(tips)]


def prior_issues(folder: Path, day: str) -> list[dict]:
    previous = []
    for path in sorted(folder.glob("????-??-??/entry.json"), reverse=True):
        date = path.parent.name
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", date) or date >= day:
            continue
        item = json.loads(path.read_text(encoding="utf-8"))
        if item["day"] != date:
            raise ValueError("Archive date mismatch")
        previous.append(item)
        if len(previous) == FEED_LIMIT - 1:
            break
    return previous


def atom(entries: list[dict]) -> str:
    feed = ET.Element("feed", xmlns=ATOM)
    ET.SubElement(feed, "title").text = "赛博华佗 · AI 安全晨报"
    ET.SubElement(feed, "id").text = BASE
    ET.SubElement(feed, "link", rel="self", href=BASE + "feed.xml")
    ET.SubElement(feed, "link", rel="alternate", href=BASE)
    ET.SubElement(feed, "updated").text = entries[0]["stamp"]
    author = ET.SubElement(feed, "author")
    ET.SubElement(author, "name").text = "CyberHuaTuo"
    for item in entries:
        post = ET.SubElement(feed, "entry")
        url = BASE + item["day"] + "/"
        ET.SubElement(post, "id").text = url
        ET.SubElement(post, "title").text = item["day"] + " · " + item["title"]
        ET.SubElement(post, "link", href=url)
        ET.SubElement(post, "updated").text = item["stamp"]
        ET.SubElement(post, "summary").text = item["summary"]
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True).decode() + "\n"


def last_complete(folder: Path, history: list[dict]) -> str | None:
    for item in history:
        path = folder / item["day"] / "briefing.json"
        if path.is_file():
            past = json.loads(path.read_text(encoding="utf-8"))
            if past.get("status") == "ok" and past.get("day") == item["day"]:
                return BASE + item["day"] + "/"
    return None


def briefing(now: datetime, info: dict, tip: dict, previous: str | None) -> dict:
    """Use stable, language-independent fields for consumers. Unknown counts stay null."""
    day = now.date().isoformat()
    kinds = {"新发": "new", "修订": "updated", "回看": "older"}
    levels = {label: key for key, label in LEVELS.items()}
    items = [
        {
            "id": row["id"],
            "url": row["link"],
            "kind": kinds[row["kind"]],
            "severity": levels.get(row["level"], "unknown"),
            "published_at": row["published"].isoformat(),
            "updated_at": row["updated"].isoformat(),
            "fixes": [
                {"package": name, "first_patched": [None if v == "待查原文" else v for v in versions.split(" / ")]}
                for name, versions in row["fixes"]
            ],
        }
        for row in info["recent"] + info["older"]
    ]
    counts = Counter(item["kind"] for item in items)
    return {
        "schema_version": 1,
        "status": "ok" if info["available"] else "unavailable",
        "day": day,
        "generated_at": now.isoformat(timespec="seconds"),
        "window_start": info["since"].isoformat(timespec="seconds"),
        "lookback_days": LOOKBACK,
        "url": BASE + day + "/",
        "source": "https://github.com/advisories",
        "packages": list(PACKAGES),
        "counts": {key: counts[key] for key in kinds.values()} if info["available"] else None,
        "advisories": items if info["available"] else None,
        "previous_complete_url": previous,
        "practice": tip,
    }


def feedback_url(day: str) -> str:
    query = urlencode({
        "template": "safety-check.yml",
        "title": f"[Safety check] {day}",
        "edition": BASE + day + "/",
    })
    return "https://github.com/JinNing6/CyberHuaTuo/issues/new?" + query


def render(folder: Path, now: datetime, info: dict, report: dict) -> None:
    day = now.date().isoformat()
    tip = today_tip(now)
    url = BASE + day + "/"
    history = prior_issues(folder, day)
    previous = last_complete(folder, history) if not info["available"] else None
    payload = briefing(now, info, tip, previous)
    issue = {
        "stamp": now.isoformat(timespec="seconds"),
        "day": day,
        "title": info["headline"] if info["recent"] else tip["title"],
        "summary": f"{info['headline']}。{info['details']} 每日自查 · {tip['title']} {tip['step']}",
    }
    folder.mkdir(exist_ok=True, parents=True)
    dated = folder / day
    dated.mkdir(exist_ok=True)
    page = Environment(
        loader=FileSystemLoader(HERE / "safety"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    ).get_template("issue.html")
    context = {
        "info": info,
        "tip": tip,
        "day": day,
        "time": now,
        "history": history,
        "activity": activity(report),
        "packages": PACKAGES,
        "url": url,
        "base": BASE,
        "summary": issue["summary"],
        "days": LOOKBACK,
        "previous": previous,
        "feedback": feedback_url(day),
    }
    current = page.render(**context, root="./", fixed=False)
    permalink = page.render(**context, root="../", fixed=True)
    feed = atom([issue, *history])
    ET.fromstring(feed)
    if not info["available"] and (dated / "entry.json").exists():
        print("::warning::Preserved the available edition for today")
        return
    (dated / "entry.json").write_text(json.dumps(issue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    machine = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (dated / "briefing.json").write_text(machine, encoding="utf-8")
    (folder / "latest.json").write_text(machine, encoding="utf-8")
    (dated / "index.html").write_text(permalink, encoding="utf-8")
    (folder / "index.html").write_text(current, encoding="utf-8")
    (folder / "feed.xml").write_text(feed, encoding="utf-8")


def publish(report: dict, folder: Path = ROOT / "docs" / "safety") -> bool:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    headers = {"User-Agent": "CyberHuaTuo-safety-daily", "Accept": "application/vnd.github+json"}
    # Reuse Actions' per-job GitHub quota for this same-host request only.
    if os.getenv("GITHUB_ACTIONS") == "true" and os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    try:
        with httpx.Client(timeout=12, headers=headers) as client:
            data = reviewed(client, now)
        info = digest(now, data)
    except (httpx.HTTPError, KeyError, AttributeError, TypeError, ValueError) as error:
        reason = type(error).__name__
        if isinstance(error, httpx.HTTPStatusError):
            reason = f"HTTP {error.response.status_code}"
        print(f"::warning::Advisories unavailable ({reason})")
        info = digest(now, None)
    render(folder, now, info, report)
    print(f"Safety edition {now.date()} / {info['headline']}")
    return info["available"]


if __name__ == "__main__":
    latest = max((ROOT / "reports" / "epidemic").glob("????-??-??.json"), default=None)
    if not publish(json.loads(latest.read_text(encoding="utf-8")) if latest else {}):
        raise SystemExit(1)
