# What Counts as Work

The semester report shows the work the author put in. The supervisor uses it to tally effort for the semester's performance review, so the list has to be complete and the numbers have to hold up. Use this page to turn history and weekly reports into a candidate list and a workload table.

## What to include

Success is not required. Include any work on research, study or the lab that took real time:

- Code, tools, experiments, papers, datasets, documents, courses, exams, competitions.
- Attempts that failed or were dropped, and what was tried. A direction ruled out is work.
- Work still in progress, or stopped because plans changed.
- Reading and learning with a trace: notes, a talk, a trial implementation.
- Lab service, maintenance, helping labmates, equipment, data collection.

Steps that only served a bigger item (fixing an environment, renaming files) are counted inside that item, not listed separately. Leave out private matters, and plans nobody started.

## Building candidates from history

1. Go through `overview.md` project by project. For each project, ask: what did the author set out to do here, what did they actually do, and how far did it get?
2. Merge sessions and agents that served the same goal and output. Split only when there are separate goals, separate outputs, or clearly different methods. Do not split by date, session or tool.
3. Work out the status from signals: tests passing, a merged PR, a results table or a later session that builds on the output suggest 已完成; recent sessions still on the topic suggest 进行中; a topic that ends in errors or is replaced by another approach suggests 未完成 or 已停止. The author confirms.
4. Go through every weekly report as well ([weekly-reports.md](weekly-reports.md)): add work the history does not show, including `尝试但未完成 / 失败` items, and cross-check results. Then check the Gantt chart and files the author points to. Chat statements, weekly reports and plans are leads, not proof.
5. Write each candidate as one line: what was done, in plain words, how far it got, and roughly when, plus the evidence that points to it. Keep the source session references so you can come back to them.

## Counting the workload

Every piece of work gets one row in the 工作量统计 table, with the same columns for everyone:

| Field | What to write |
| --- | --- |
| `status` | 已完成, 进行中, 未完成 (planned to be done by now but is not) or 已停止. |
| `time` | Time span, such as `W3–W9` or `10/12 至今`. |
| `days` | Number of dates on which there is a record of work on it. Leave it out when no record supports a number; the table shows —. |
| `amount` | What can be counted: `跑 27 组对照实验`, `写 3 份文档`, `12 个 PR`. |
| `basis` | Where the numbers come from: `周报 W5–W9`, `仓库提交`, `实验记录表`, `本人说明`. |

- **Days** come from agent history (`project_activity` in `stats.json`; for work covering part of a project, count dates in `sessions.jsonl`), commit dates, dated lab notes and weekly reports. Join the sources and count each date once. A weekly report without dates shows that work happened that week, not how many days.
- Days are days with a record, not full days or hours. Do not turn them, message counts or session counts into hours. Give hours only from the author's own time log, and name it in `basis`.
- Agent history misses reading, bench work and handwriting. Ask the author about those; days known only from the author are allowed, with `本人说明` in `basis`.
- Projects overlap, so never add the `days` column up. The semester total (`workload.days` at the top level) counts each date once across all work.
- Do not pad: no splitting one piece of work into several, no counting the same output twice, no counting generated files or automated runs as the author's effort. Do not leave out or play down real work either.
- Show the author the whole table with the basis of each number before building.

## Presenting the list

Show every candidate, numbered, grouped by project, so the author can pick quickly. Suggest which ones could be main work but let the author decide. Mark uncertain items. Example:

```text
EEG 分类（38 个会话，codex + claude）
 1. ★ 统一评测流程 mi-bench：合并三套脚本，写了 12 个单元测试　W1–W13，已完成　[周报 W1–W13；codex:01a1…]
 2. ★ 复现 EEGNet / ShallowConvNet / FBCSP　W5–W9，已完成　[codex:9e02…]
 3.   跨被试迁移实验：2a 跑完 3 个种子，2b 没开始　W14 至今，进行中　[claude:5b7d…]
 4. ？ OpenBMI 数据集：转换完数据后没有下文　W11，已停止？　[周报 W11]
实验室事务（6 个会话）
 5.   GPU 预约网页，已部署在实验室服务器　W7–W8，已完成　[antigravity:c3e1…]

★ 建议作为主要工作　？ 状态或内容需要你确认
请回复：主要工作用哪几个（其余进「其他工作」）、哪些要合并或删掉，以及还有什么没出现在这里的工作，没做成的也算。
```

The author can answer like `主要 1 2 5，其他 3 4，再加上两门学位课`. If the host has a multiple-choice question tool, use it for short follow-up choices; long candidate lists work better as a numbered list in chat.

## Main versus other work

- **Main work (主要工作)**: 3–5 items for a 20-minute talk, each with its own pages and image. Prefer the work that took the largest share of the semester, finished or not.
- **Other work (其他工作)**: everything else, in one table with `做了什么` and `证据`, plus an optional one-sentence `学到了什么`. It appears in the workload table just like main work.
- More than six main items leaves under three minutes each; the build script warns about it.

## Fields for main work

| Field | Required | What to write |
| --- | --- | --- |
| `起点与目标` | yes | Where things stood at the start and what the author wanted to do. |
| `做了什么` | yes | The work itself, concrete. Two or three sentences; it is the big text on the image page. |
| `学到了什么` | expected | The author's approved first-person reflection, shown right after `做了什么`. Leave it out only when the author confirms there is nothing to record. |
| `具体工作` | yes | The main steps, experiments or parts, with counts where they exist. A list is fine. |
| `难点与尝试` | no | What was hard, what was tried and did not work. |
| `进展与结果` | no | How far it got: numbers, users, or what is left. Expected when the status is not 已完成. |
| `证据` | yes | Commit, release, results file, deployed address, meeting notes, paper id, weekly report. If nothing exists, write `本人说明`. |
| `关键节点` (milestones) | no | 2–5 dated steps when the path matters. |

Ratings for the radar (`difficulty`, `impact`, 1–5) are confirmed per main piece of work; see [keyword-wall.md](keyword-wall.md).
