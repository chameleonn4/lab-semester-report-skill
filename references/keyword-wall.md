# Keyword Wall, Title and Ability Radar

The last slide is a light, personal ending: a title for the author, a wall of the semester's keywords, and a six-axis ability radar in the centre, with up to four fun facts and the closing line underneath. It should feel like a small celebration of the semester, warm and a little playful, never a ranking of people.

Everything on this slide is a proposal until the author approves it.

## Title (专属称号)

- 6–8 Chinese characters, built from the strongest theme of the semester: what the author is now known for in the lab.
- Kind and playful. Never mocking, never comparing with labmates ("最强", "第一").
- Add a one-sentence reason (about 30 characters) that says why, in plain words.
- Offer two or three options and let the author pick or rewrite.

Examples: `评测流程布道者`, `基线复现专业户`, `GPU 调度管家`, `论文冲刺选手`, `数据清洗匠人`, `从零搭平台的人`. Night-themed titles (`深夜调参侠`) only if the author opted in to late-night facts.

## Keywords

- 12–20 keywords from confirmed content: project and tool names, methods, key numbers (`+4.1%`), milestones, things the author learned.
- Short: up to about 8 characters each, so they stay on one line.
- Weight 1–5 sets the size. Use 5 for at most three keywords that define the semester; most should be 2–3.
- No private details, and no other people's names unless the author agrees.

## Ability radar

Exactly six axes. Each has a short playful name (up to 4 characters), a plain sub-label (up to 6 characters) that tells the audience what it means, a score from 0 to 100, and a `basis` that says where the score came from. Hovering a point on the radar shows the basis, so a teacher who asks "why 72?" gets an answer.

Run `python scripts/build_report.py report.json --suggest-radar <scan>/stats.json` to compute suggestions. It prints a table and JSON you can paste into `wall.radar` after the author agrees. Scores the formula cannot compute are `null`; discuss them with the author.

| Axis | Sub-label | Suggested score | Source |
| --- | --- | --- | --- |
| 肝度 | 投入 | days with recorded work ÷ workdays × 100 (max 100) | top-level `workload.days` in `report.json`; without it, active days in `stats.json` |
| 交付力 | 完成计划 | average over planned Gantt tasks except cancelled ones: 按期/提前/已完成 = 1, 延期完成 = 0.8, 进行中 = 0.4, 未完成 = 0; × 100 | Gantt statuses |
| 硬核度 | 任务难度 | average `difficulty` of main work × 20 | ratings below |
| 产出力 | 工作数量 | 15 × main + 6 × other work + 5 × finished unplanned tasks (max 100) | report content |
| 好奇心 | 涉猎广度 | 10 × projects with two or more sessions + 10 × `wall.new_skills` (max 100) | `stats.json` and new skills |
| 影响力 | 被别人用上 | average `impact` of main work × 20 | ratings below |

The radar is for fun. It is not a performance score, and the supervisor's tally should use the 工作量统计 table instead. The formulas give a reasonable starting point, not a verdict. Agent activity misses work done without agents (lab bench, reading, writing by hand), so 肝度 may be too low for some authors. Adjust with the author and update `basis` to say why, for example `和 Agent 一起干活 41 天，另有约 20 天在实验室采数据`.

The author may rename axes to fit their semester (for example 动手力 / 实验次数) if each still has a clear basis. Keep six.

### Difficulty rubric (`difficulty`, per main piece of work)

| Score | Meaning |
| --- | --- |
| 1 | Routine: done something similar before, followed a known recipe. |
| 2 | Needed a new tool or library, but the path was clear. |
| 3 | Several parts to fit together or unknown problems to debug; reproducing someone else's work. |
| 4 | No ready recipe: own design or method, several failed attempts before it worked. |
| 5 | Research-level: a new method or result, or a system others had not managed to build. |

### Impact rubric (`impact`, per main piece of work)

| Score | Meaning |
| --- | --- |
| 1 | Only the author uses it so far. |
| 2 | The supervisor reviewed it, or it is the basis of the author's next step. |
| 3 | A labmate has used it at least once. |
| 4 | The group uses it regularly. |
| 5 | Used outside the lab: published, accepted, or adopted by outside users. |

Show the proposed rating with a one-line reason for each one and let the author confirm.

## Fun facts

Up to four short facts from `stats.json`, each a value and a label: `61 天 / 和 Agent 一起干活`, `14 天 / 最长连续打卡`, `11 月 3 日 / 最忙的一天`, `2410 条 / 发给 Agent 的消息`. A fact from the report itself also works (`5 个 / 每个结论至少重复的种子数`).

Late-night and weekend facts (`latest_message`, `weekend_active_days`) can invite worry or jokes about overwork. Use them only if the author explicitly chooses them.

## In report.json

```json
"wall": {
  "title": "评测流程布道者",
  "reason": "一学期把三套脚本拧成一套，组里的结果终于能放在一起比了。",
  "keywords": [{"text": "mi-bench", "weight": 5}, {"text": "消融实验", "weight": 3}],
  "new_skills": ["PyTorch 单元测试", "短时傅里叶特征"],
  "radar": [
    {"name": "肝度", "sub": "投入", "score": 72, "basis": "和 Agent 一起干活 61 天 / 学期 85 个工作日"}
  ],
  "facts": [{"value": "61 天", "label": "和 Agent 一起干活"}],
  "notes": "讲稿提示"
}
```

`radar` must have six entries. The closing line (`closing` at the top level of `report.json`) is shown under the facts.
