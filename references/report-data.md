# report.json

`scripts/build_report.py` turns an approved `report.json` into the HTML deck. `examples/sample-report.json` uses every feature; copy its shape. Text values are shown exactly as written: write the approved wording, nothing else. In long text, a blank line (`\n\n`) starts a new paragraph; a list of strings becomes bullet points.

Relative `path` values are resolved from the folder that holds `report.json`; absolute paths work too.

## Top level

| Key | Required | Meaning |
| --- | --- | --- |
| `author` | yes | Author's name, as confirmed. |
| `semester` | yes | For example `2026 秋季学期`. |
| `period` | yes | `{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}`. |
| `report_date` | yes | Date of the talk; also the date in the file name. |
| `minutes` | no | Talk length, default 20. |
| `theme` | no | `paper` (default), `ocean`, `forest`, `amber`, `graphite`, `midnight`. |
| `summary` | no | One sentence on the cover: the semester in a line. |
| `highlights` | no | Extra number tiles on the overview page: `[{"value": "+4.1%", "label": "…"}]`. |
| `achievements` | yes | Main achievements, see below. |
| `other_achievements` | no | `[{"title", "做成了什么", "学到了什么", "证据"}]`, shown as one table. `学到了什么` is optional; its column appears only when at least one item has it. |
| `gantt` | no | Plan versus actual, see below. |
| `next_plan` | no | `[{"title", "目标", "怎样算干成", "时间节点"}]`; `title` and `怎样算干成` are required. |
| `wall` | no | Keyword wall and radar, see [keyword-wall.md](keyword-wall.md). Without it the deck ends with a plain closing slide. |
| `closing` | no | Closing line, for example `谢谢，请老师和同学们指正`. |
| `time_plan` | no | Minutes per section: `opening`, `others`, `gantt`, `next`, `wall`, `closing`. Main achievements share the rest unless they set `minutes`. |
| `notes` | no | Speaker notes by section: `cover`, `overview`, `others`, `gantt`, `next`. Press N in the deck to show them. |

## Main achievement

```json
{
  "title": "统一的运动想象评测流程",
  "project": "EEG 分类",
  "minutes": 4,
  "difficulty": 3,
  "impact": 4,
  "fields": {
    "起点与目标": "…",
    "做成了什么": "…",
    "学到了什么": "…",
    "关键做法": ["…", "…"],
    "效果": "…",
    "证据": "…"
  },
  "milestones": [{"date": "10 月", "text": "v0.1 能跑通 2a 数据集"}],
  "images": [{"path": "pipeline.svg", "caption": "…", "alt": "…", "schematic": true}],
  "attachments": [{"path": "results.csv", "label": "基线结果表", "filename": "mi-bench-baselines.csv"}],
  "notes": "讲稿提示"
}
```

- `fields` accepts only the six names above. `起点与目标`, `做成了什么`, `关键做法` and `证据` are required; the check warns when `学到了什么` is missing.
- With at least one image, the achievement opens with an image page (`做成了什么` beside the first image); `学到了什么` leads the next page and the remaining fields follow. Set `"hero": false` to turn that off.
- `attachments` are embedded and shown as download links under `证据`. Only attach files the author approved.
- `page_breaks_before: ["关键做法"]` forces a field onto a new page; normally pages are balanced automatically.
- `difficulty` and `impact` (1–5) feed the radar suggestions.

## Gantt

```json
"gantt": {
  "source": "甘特图 2026 秋 v2",
  "week1": "2026-09-07",
  "range": {"start": "2026-09-07", "end": "2027-01-10"},
  "tasks": [
    {"group": "阶段 1", "name": "评测流程 v1.0 发布", "plan": ["W10", "W12"], "actual": ["W10", "2026-12-04"],
     "status": "延期完成", "achievement": 1, "note": "等试用反馈，晚了一周"},
    {"group": "其他", "name": "GPU 预约小工具", "actual": ["2026-10-20", "2026-11-02"], "status": "已完成"}
  ],
  "deviations": [{"task": "评测流程 v1.0 发布", "说明": "为了等两位同学试用后的反馈，发布推迟了一周。"}]
}
```

- Dates are `YYYY-MM-DD`, `YYYY-MM`, or week numbers such as `W1` and `W12` counted from `week1` (the Monday of week 1).
- `plan` is `[start, end]`. Leave it out for unplanned work.
- `actual` is `[start, end]`; for work in progress give only the start.
- `status`: 按期完成, 提前完成, 延期完成, 已完成 (unplanned work), 进行中, 未完成, 已取消. The script warns when a status does not match the dates.
- `achievement` is the 1-based number of the main achievement the task produced.
- `deviations` become the 计划调整说明 table; give one for every delayed, unfinished or cancelled task.

## Checking

`python scripts/build_report.py report.json --check` validates the file and prints every slide with its planned end time and how full it is, plus warnings (missing images, placeholders such as `待补充`, minutes that do not add up, status and date mismatches). Resolve warnings with the author before building.
