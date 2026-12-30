# 赛博华佗 · AI 安全晨报 / AI Safety Daily

[阅读晨报](https://jinning6.github.io/CyberHuaTuo/safety/) · [Atom](https://jinning6.github.io/CyberHuaTuo/safety/feed.xml) · [最新 JSON](https://jinning6.github.io/CyberHuaTuo/safety/latest.json)

把下面这句话交给能够读取公开网页的 Agent 即可试用。

> 读取 https://jinning6.github.io/CyberHuaTuo/safety/latest.json 。先检查生成时间和 status。列出过去 24 小时的公告变化和稳定版。用同一批项目对比一周前的 Issue 新增量，说明哪个项目变化最大。给出一项可复测的建议，附本期链接和核对时间。数据缺失或超过 36 小时时说明情况，不要推断今天的结果。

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
| `ecosystem` | Optional. Matched GitHub issue snapshots for 10 tracked agent projects. Use `projects` for per-repository changes and `snapshots` for the baseline plus seven chart points. |
| `ecosystem.sample` | Optional. A bounded sample of recent issue titles. Each topic has a count, repository count, public examples and a suggested check. |
| `releases` | Optional. PyPI stable uploads within seven days. `new_24h` is a subset of `total_7d`. See `checked` and `missing` for per-package coverage. |

## 怎样引用七日趋势

将 `url` 和 `generated_at` 一起写在引用末尾。引用趋势时可在永久链接后加 `#ecosystem`，引用版本表可加 `#versions`。旧存档可能没有这些字段。顶层 `status` 仅指公告核对状态。

- 每期按 UTC 日期读取 GitHub 上的非 PR 反馈，统计查询中 `created:>日期` 和 `is:closed closed:>日期` 的结果。日期为扫描日减七天。每天扫描时刻会变化，各点窗口重叠。历史快照可能包含早期采集器将查询失败记作零的情况。
- `snapshots[0]` 是七天前的基线，`snapshots[-1]` 是本期。使用两端都有效的项目，按同一名单回看中间日期。某天缺项目时整点留空。两端没有共同样本时只展示本期项目的快照，基线和变化为空。每个有效点的 `url` 指向原始报告。
- `closed_per_100 = 100 × closed / opened`，保留一位小数。新增为零时结果为空。关闭可以来自以前的反馈，因此可能超过 100。这个数不能当作解决率或安全评分。
- 标题样本独立覆盖本期有效仓库，按创建时间倒序各取至多 50 条。每个编号在每类最多计一次，允许跨类。关键词见[分类规则](../../cyberhuatuo/issue_signals.py)。原帖链接由 `https://github.com/{repo}/issues/{number}` 组成。样本包含建议和求助，仅提示可复测的症状。
- 版本按 [PyPI](https://docs.pypi.org/api/json/) 每版首个未撤回文件的上传时间统计。排除预发布版，明细最多保留最近 40 个。对照更早上传的较低稳定版，补丁版限制在同一主次版本，新次版本限制在同一主版本。只有文件声明一致且两边都可读，才比较 `Requires-Python`。缺少对照时 `requirement_changed` 为空。发布数据全部缺失时，两个计数和明细均为空。

仅覆盖列出的包。修订可能只是元数据变化，升级前请查看原文并验证兼容性。可在当期网页点击「反馈复测结果」，在 GitHub 预览并提交公开摘要。请省略敏感数据和未公开问题。
