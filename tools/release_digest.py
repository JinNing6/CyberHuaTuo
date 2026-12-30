"""Stable releases in the public PyPI file index. Never use the GitHub client here."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

import httpx
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

LIMIT = 40


def requirement(files: list[dict]) -> str | None:
    """Use only unambiguous, printable Requires-Python declarations."""
    values = set()
    for file in files:
        value = file.get("requires_python")
        if not isinstance(value, str) or not re.fullmatch(r"[0-9<>=!~.,* ]{1,64}", value):
            return None
        try:
            normalized = sorted((str(s) for s in SpecifierSet(value)), key=lambda s: (not s.startswith(">"), s))
            if not normalized:
                return None
            values.add(",".join(normalized))
        except InvalidSpecifier:
            return None
    return values.pop() if len(values) == 1 else None


def stable_versions(name: str, releases: dict, now: datetime) -> list[dict]:
    """Compare to an earlier upload in the same maintenance line, never a later backport."""
    if not isinstance(releases, dict) or not releases:
        raise ValueError("No release history")
    stable = []
    for version, files in releases.items():
        if not re.fullmatch(r"[0-9][0-9a-zA-Z.+-]{0,39}", version):
            continue
        try:
            parsed = Version(version)
        except InvalidVersion:
            continue
        if parsed.is_prerelease:
            continue
        uploads = []
        for file in files:
            if file["yanked"] is not False:
                continue
            stamp = datetime.fromisoformat(file["upload_time_iso_8601"].replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                raise ValueError("No upload timezone")
            if stamp <= now:
                uploads.append((stamp.astimezone(timezone.utc), file))
        if uploads:
            stable.append((parsed, version, min(t for t, _ in uploads), [f for _, f in uploads]))
    if not stable:
        raise ValueError("No stable releases")
    rows = []
    lower = []
    for current, version, stamp, files in sorted(stable):
        if stamp > now - timedelta(days=7):
            # For a new minor, compare to the prior minor in this major.
            prior = next(
                (row for row in reversed(lower)
                 if row[0] < current and row[2] < stamp and row[0].major == current.major
                 and (row[0].minor == current.minor or current.micro == 0)),
                None,
            )
            python = requirement(files)
            before = requirement(prior[3]) if prior else None
            rows.append({
                "package": name, "version": version, "published_at": stamp.isoformat(),
                "url": f"https://pypi.org/project/{name}/{version}/",
                "requires_python": python, "previous_version": prior[1] if prior else None,
                "previous_requires_python": before,
                "requirement_changed": python != before if python and before else None,
            })
        lower.append((current, version, stamp, files))
    return rows


def collect(packages: tuple[str, ...], now: datetime) -> dict:
    """Independent coverage per project, with a bounded payload and no redirects."""
    rows, checked, missing = [], [], []
    with httpx.Client(timeout=6, headers={"User-Agent": "CyberHuaTuo-safety-daily"}) as client:
        for name in packages:
            try:
                response = client.get(f"https://pypi.org/pypi/{name}/json", follow_redirects=False)
                response.raise_for_status()
                rows.extend(stable_versions(name, response.json()["releases"], now))
            except (httpx.HTTPError, KeyError, AttributeError, TypeError, ValueError, OverflowError):
                missing.append(name)
            else:
                checked.append(name)
    if missing:
        print("::warning::PyPI metadata unavailable for " + ", ".join(missing))
    rows.sort(key=lambda row: (row["published_at"], row["package"], row["version"]), reverse=True)
    recent = sum(datetime.fromisoformat(row["published_at"]) > now - timedelta(days=1) for row in rows)
    return {
        "checked": checked, "missing": missing,
        "new_24h": recent if checked else None, "total_7d": len(rows) if checked else None,
        "versions": rows[:LIMIT] if checked else None,
    }
