# Design Notes

These notes explain the skill's design for the person maintaining it. They are not part of the report workflow and should not be shown to report authors during ordinary use.

## Why "did" instead of "got done"

The first version reported only finished, checkable outputs. In December 2026 the supervisor changed the goal: the semester report should show the work people put in, because it is used to tally effort for the semester's performance review. So unfinished, failed and stopped work is included with its true status, and a workload table gives every report the same columns (time, days, amount, status, basis).

Because the numbers may affect reviews, each one carries its basis, days mean dates with a record and never become hours, and overlapping days are not added up. The skill deliberately gives no performance score: how to weigh effort is the supervisor's decision. The radar stays as a playful ending and says it is not a score.

## Why a script reads the history

Each agent stores history differently (zstd JSONL, SQLite with protobuf payloads, plain JSONL), and a semester is hundreds of sessions. A script that only reads, never uses the network, and writes a compact digest lets any host agent work from the same material, and lets the author choose which agents are read. The digest is grouped by project because one piece of work usually spans many sessions and agents. Automated and subagent sessions are excluded by default because they inflate counts without showing the author's own work.

## Why the author picks from a full candidate list

The agent sees only the history it can read, and chat text is not proof. Showing all candidates, numbered, lets the author choose quickly and notice what is missing. The agent proposes; the author decides.

## Why a build script instead of hand-written HTML

The weekly report's layout is written by the agent each time. A 20-minute deck has three times as many pages, a Gantt chart and a radar chart, and must look the same for every labmate. A fixed template plus `report.json` makes the output predictable, lets `--check` catch problems before rendering, and keeps the approved wording untouched. Pagination is estimated in the script and confirmed in the browser with `window.__layoutReport()`.

## Why bigger type and more themes

The supervisor found the weekly report's type size right but the pages a little dense. The semester deck starts at 26 px with line height 1.6 and wider gaps, fits each slide's text to its space, and moves overflow to continuation pages instead of shrinking text. Six themes avoid a room full of identical decks; light themes are the default because reports are projected on a white wall, where dark backgrounds lose contrast.

## Why the keyword wall and radar

A semester is long; ending with something personal makes the talk memorable and gives the group a moment to celebrate. To keep it fair and friendly, the radar scores come from fixed formulas with a visible basis, every number can be changed by the author, playful names carry plain sub-labels, and facts that could invite judgement (late nights, weekends) are opt-in.

## Why images are pushed harder than in the weekly report

A 20-minute talk of text is tiring. Each main piece of work opens with what was done beside an image. The conversations often already contain the best images (screenshots the author shared, result plots the agent produced), so the scanner extracts them; only when none fit does the skill ask the author or offer a labelled 示意图.
