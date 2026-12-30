"""Count a bounded sample of public support titles without republishing free text."""

from __future__ import annotations

import re
from collections import defaultdict

SAMPLE_LIMIT = 50
PATTERNS = {
    "timeout": r"timeout|timed? out|deadline exceeded|超时",
    "shutdown": r"cancel scope|closedresourceerror|brokenresourceerror|event loop is closed|shutdown error|退出报错",
    "rate_limit": r"rate[ _-]?limit|\b429\b|too many requests|限流",
    "validation": r"validationerror|validation error|invalid (?:json|schema)|schema (?:error|mismatch)|校验失败",
    "dependencies": r"modulenotfounderror|importerror|cannot import|no module named|dependency conflict|依赖冲突",
}


def title_sample(items: list[dict]) -> dict:
    """One vote per issue per topic. A single issue may mention multiple symptoms."""
    seen = set()
    matches = defaultdict(list)
    for row in items[:SAMPLE_LIMIT]:
        if not isinstance(row, dict) or "pull_request" in row:
            continue
        number, title = row.get("number"), row.get("title")
        if type(number) is not int or number <= 0 or number in seen or not isinstance(title, str) or not title.strip():
            continue
        seen.add(number)
        for topic, pattern in PATTERNS.items():
            if re.search(pattern, title[:512], flags=re.IGNORECASE):
                matches[topic].append(number)
    return {"size": len(seen), "matches": dict(matches)}
