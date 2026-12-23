# What Counts as 干成了

The semester report is about finished outputs. Use this page to turn chat history into a candidate list the author can choose from.

## A candidate is something that got done

Count it when there is a finished output someone else could check:

- Code or a tool that works and is in use: merged, released, deployed, or used by the author or labmates.
- An experiment with a conclusion: results recorded, compared, written up or presented, even if the conclusion is negative ("方法 B 在跨被试设置下无效" is a result).
- A paper, report, patent or proposal that reached a milestone: submitted, accepted, sent to the supervisor for review, presented at group meeting.
- A dataset, benchmark, survey or document that is complete enough for others to use.
- A course, exam, certificate or competition with a result.
- A skill the author can now show with an output (for example "deployed the first model on the lab cluster"), not "learned about X".
- Lab service with an outcome: a setup guide others followed, equipment configured, a server maintained.

Do not count as achievements: attempts without a result, work still in progress, plans, reading without an output, and routine steps (fixing an environment, renaming files) that only served a bigger item. In-progress and unfinished work belongs in the Gantt chart status or the next-semester plan.

## Building candidates from history

1. Go through `overview.md` project by project. For each project, ask: what did the author set out to do here, and what exists now that did not exist before?
2. Merge sessions and agents that served the same goal and output. Split only when there are separate goals, separate outputs, or clearly different methods. Do not split by date, session or tool.
3. Look for completion signals: tests passing, a merged PR or release, "跑通了", results tables, a later session that builds on the output, a group-meeting deck, the user thanking the agent and moving on. Look also for signs it did not finish: the topic stops abruptly, the last messages are errors, a later session restarts the same task.
4. Go through every weekly report as well ([weekly-reports.md](weekly-reports.md)): add completed work the history does not show, and cross-check results. Then check the Gantt chart and files the author points to. Chat statements, weekly reports and plans are leads, not proof.
5. Write each candidate as one line: what got done, in plain words, plus the evidence that points to it. Keep the source session references so you can come back to them.

## Presenting the list

Show every candidate, numbered, grouped by project, so the author can pick quickly. Suggest which ones could be main achievements but let the author decide. Mark uncertain items. Example:

```text
EEG 分类（38 个会话，codex + claude）
 1. ★ 统一评测流程 mi-bench：三套脚本合成一套，12 个单元测试通过　[codex:01a1…, claude:7f3c…]
 2. ★ 复现 EEGNet / ShallowConvNet / FBCSP，差距都在 2 个点以内　[codex:9e02…]
 3. ？ 跨被试迁移实验：12 月还在调参，可能没跑完　[claude:5b7d…]
实验室事务（6 个会话）
 4.   GPU 预约网页，已部署在实验室服务器　[antigravity:c3e1…]
零散
 5.   LeetCode 刷题记录整理　[dsh:44af…]

★ 建议作为主要成果　？ 是否完成需要你确认
请回复：主要成果用哪几个、其他成果用哪几个、哪些删掉或合并，以及还有什么没出现在这里的工作。
```

The author can answer like `主要 1 2 4，其他 5，3 删掉，再加上通过了学位课考试`. If the host has a multiple-choice question tool, use it for short follow-up choices; long candidate lists work better as a numbered list in chat.

## Main versus other achievements

- **Main achievements (主要成果)**: 3–5 items for a 20-minute talk, each with its own pages and image. Prefer work with clear results and evidence, work that took a large share of the semester, and work others use.
- **Other achievements (其他成果)**: smaller finished items in one table, each with `做成了什么` and `证据`, plus an optional one-sentence `学到了什么`.
- More than six main achievements leaves under three minutes each; the build script warns about it.

## Fields for a main achievement

| Field | Required | What to write |
| --- | --- | --- |
| `起点与目标` | yes | Where things stood at the start and what the author wanted to get done. |
| `做成了什么` | yes | The result, first and concrete. Two or three sentences; it is the big text on the image page. |
| `学到了什么` | expected | The author's approved first-person reflection, shown right after `做成了什么`. Leave it out only when the author confirms there is nothing to record. |
| `关键做法` | yes | The two to four decisions or methods that made it work. A list is fine. |
| `效果` | no | What changed because of it: who uses it, what number moved. |
| `证据` | yes | Commit, release, results file, deployed address, meeting notes, paper id. |
| `关键节点` (milestones) | no | 2–5 dated steps when the path matters. |

Ratings for the radar (`difficulty`, `impact`, 1–5) are confirmed per main achievement; see [keyword-wall.md](keyword-wall.md).
