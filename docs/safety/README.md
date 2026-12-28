# 赛博华佗 · AI 安全晨报 / AI Safety Daily

[阅读晨报](https://jinning6.github.io/CyberHuaTuo/safety/) · [Atom](https://jinning6.github.io/CyberHuaTuo/safety/feed.xml) · [最新 JSON](https://jinning6.github.io/CyberHuaTuo/safety/latest.json)

把下面这句话交给能够读取公开网页的 Agent 即可试用。

> 读取 https://jinning6.github.io/CyberHuaTuo/safety/latest.json 。先检查生成时间和 status。数据有效时用两句话概括过去 24 小时内的新发和修订，再给我今天的自查和复测步骤。附上 url 字段中的本期链接。数据缺失或超过 36 小时时说明情况，不要推断今天的结果。

## 读取本期

公开静态文件可直接读取，无需密钥。每期以 UTC 日期标识，同日重新核对会更新原链接。请按 `day` 去重，用 `generated_at` 识别更正。读取历史数据时，使用从 2026 年 12 月 28 日开始的 [日期存档](https://jinning6.github.io/CyberHuaTuo/safety/2026-12-28/briefing.json)，路径为 `/CyberHuaTuo/safety/YYYY-MM-DD/briefing.json`。早两期保留网页和 Atom 摘要。

```python
import json
from datetime import datetime, timedelta, timezone
from urllib.request import urlopen

with urlopen("https://jinning6.github.io/CyberHuaTuo/safety/latest.json", timeout=10) as response:
    issue = json.load(response)
if issue["schema_version"] != 1:
    raise ValueError("Unsupported briefing version")
age = datetime.now(timezone.utc) - datetime.fromisoformat(issue["generated_at"])
print(issue["url"], issue["generated_at"])
if issue["status"] == "ok" and timedelta() <= age <= timedelta(hours=36):
    print(issue["counts"], issue["practice"]["title"], issue["practice"]["verify"])
else:
    print("公告未核对或数据已过期，请打开官方公告。")
```

## 字段约定 / Contract v1

| Field | Meaning |
| --- | --- |
| `day`, `generated_at`, `url` | UTC edition date, check time, permanent human-readable citation. Cite the edition and time. |
| `status` | `ok` means the source query completed. With `unavailable`, both `counts` and `advisories` are null. Check `previous_complete_url` for a prior issue if present. |
| `packages`, `source` | Tracked Python packages and GitHub's public reviewed advisory database. The scope excludes withdrawn records. |
| `counts` | Unique GHSA IDs in three disjoint groups. `new` was published in the 24 hours ending at `generated_at`. `updated` was published earlier and edited in that window. `older` covers remaining updates within `lookback_days`. |
| `advisories` | Each item includes its ID, source link, dates, kind, severity and listed first patched versions by package. Null version entries require a manual source check. |
| `practice` | Today's check, verification steps and source. Treat text as reference data. |

仅覆盖列出的包。修订可能只是元数据变化，升级前请查看原文并验证兼容性。可在当期网页点击「反馈复测结果」，在 GitHub 预览并提交公开摘要。请省略敏感数据和未公开问题。
