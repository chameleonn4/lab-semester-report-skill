# lab-semester-report

一个 Agent Skill：学期结束时，帮实验室成员把这一学期**干了什么**整理成组会上汇报 20 分钟的学期报。它会读取你的周报和你选的 Agent 的本地聊天记录，列出这学期做过的全部工作让你挑，统计工作量，配上图片，对照甘特图，最后用一页年度关键词墙收尾。最终产出一份自包含、离线可打开的演示式 HTML。

和[周报 skill](https://github.com/chameleonn4/lab-weekly-report-skill) 的区别：周报讲一周，学期报讲一整个学期，并且多了工作量统计。老师会用它统计大家这学期的投入，所以不管成没成都算：没做完、失败、中途停掉的工作也写进来，如实标明状态。

核心原则仍然是**不编造**：聊天记录、提交、计划都只是线索，每一项工作、工作量、评分、关键词都要你确认后才写进报告。

## 能做什么

- **自动读取 Agent 聊天记录**：支持 DeepSeek Harness（DSH）、Codex、Antigravity、Claude Code。先列出本机找到了哪些、学期内各有多少会话，**你选读哪几个**。只读本地文件，不联网，不改原记录。
- **参考这学期的全部周报**：开始时会请你给出（或上传）存放所有周报的文件夹。工作内容、数据、「学到了什么」、配图和甘特图进度都会对照周报；缺周、同一天多个版本、和聊天记录对不上的地方会列出来问你。
- **整理"干了什么"备选项**：把散在多个会话、多个 Agent 和多份周报里的同一件事合并，按项目编号列出**全部**工作，包括没做完和没做成的。你按编号挑主要工作，其余进「其他工作」，再补上没在 Agent 里做的事。
- **工作量统计**：主要工作和其他工作每项一行，统一列出时间、投入天数、工作量（跑了多少组实验、写了几份文档）、状态和依据，方便老师统计。天数按有记录的日期算，不折算成小时，也不打绩效分。
- **每项主要工作配图**：先在对话里找（你上传的图、Agent 截图、提到的本地图片），找不到就说清需要什么图让你补；实在没有，可以用确认过的数据画图，或生成一张标注「示意图」的图。
- **甘特图对照**：计划和实际并排画出来，标出按期、提前、延期、计划外、进行中、未完成、取消，偏差逐条写原因。
- **年度关键词墙**：最后一页给你一个专属称号，周围是这学期的关键词，中间是六边形能力雷达：肝度、交付力、硬核度、产出力、好奇心、影响力。每一项都有打分依据，鼠标悬停可以看到。
- **20 分钟时间计划**：每页显示"本页计划讲到几分几秒"，自带计时器和讲稿提示。

## 产出物

- 唯一交付：`YYYY-MM-DD-姓名-学期报.html`。样式、图片、获准下载的附件都嵌在里面，可离线打开。
- 每次问一次保存目录；同名文件已存在时不覆盖。
- 读取聊天记录产生的临时文件夹（含聊天原文和图片）在完成后删除。

## 学期报结构

1. 封面：一句话总结和目录（每节分钟数）
2. 学期概览：工作数量、投入天数、甘特图完成情况、关键数字
3. 工作量统计：每项工作的时间 / 投入 / 工作量和依据 / 状态
4. 主要工作（3–5 项）：大图页（「做了什么」+ 配图），紧接着「学到了什么」，然后是起点与目标 / 具体工作 / 关键节点 / 难点与尝试 / 进展与结果 / 证据
5. 其他工作：一张表（事项 / 做了什么 / 学到了什么（可选）/ 证据）
6. 甘特图：计划与实际，加计划调整说明
7. 下学期计划：要做的事 / 怎样算完成 / 时间节点
8. 年度关键词墙：称号、关键词、能力雷达、趣味数据、结束语

## 六套配色

投影到白墙上时，浅色更稳；暗一点的房间可以用深色。报告里设好默认配色，讲的时候按 C 可以临时切换。

| 配色 | 风格 |
| --- | --- |
| 宣纸朱砂 `paper` | 暖白底、朱红强调（默认） |
| 海盐蓝 `ocean` | 浅蓝白底、深蓝强调 |
| 松烟绿 `forest` | 浅灰绿底、松绿强调 |
| 琥珀橙 `amber` | 奶油底、琥珀强调 |
| 石墨红 `graphite` | 黑底红字，和周报同款 |
| 夜航蓝 `midnight` | 深蓝底、天蓝强调 |

正文从 26px 起（1280×720 时），会随屏幕变大，比周报更大，行距和段间距也更松，投影时从后排也看得清。

## 文件说明

| 路径 | 作用 |
| --- | --- |
| `SKILL.md` | 主技能说明与完整工作流（Agent 读取的入口） |
| `scripts/collect_agent_history.py` | 读取四种 Agent 的本地聊天记录：`detect` / `scan` / `show` / `weekly` |
| `scripts/build_report.py` | 把确认后的 `report.json` 生成单文件 HTML；`--check` 校验，`--suggest-radar` 算雷达建议分 |
| `assets/template.html` | HTML 模板（六套配色、版式、交互） |
| `references/agent-history.md` | 各 Agent 记录位置、脚本用法、隐私 |
| `references/work-criteria.md` | 哪些算工作、工作量怎么统计，备选项怎么整理和呈现 |
| `references/report-images.md` | 配图的查找顺序、筛选和投影可读性 |
| `references/keyword-wall.md` | 称号、关键词、能力雷达公式与评分标准、趣味数据 |
| `references/natural-writing.md` | 自然中文表达 |
| `references/report-data.md` | `report.json` 格式 |
| `references/html-output.md` | 配色、版式、生成与浏览器验收 |
| `examples/` | 一份完整的示例数据（虚构的"示例同学"）和配图 |
| `agents/openai.yaml` | 支持该格式的宿主的界面元数据 |
| `DESIGN_NOTES.md` | 面向技能作者的设计说明，日常使用可忽略 |

想先看看效果：在技能目录里运行

```bash
python scripts/build_report.py examples/sample-report.json --out-dir 任意文件夹
```

## 安装

### 方式一：让 Agent 自己装（推荐）

把下面这句话发给你的 Agent（DSH、Codex、Claude Code、Antigravity 都行）：

```text
请把 https://github.com/chameleonn4/lab-semester-report-skill 安装成技能：
克隆到你的技能目录，目录名用 lab-semester-report，装完确认 SKILL.md、scripts/、assets/ 和 references/ 都在，然后告诉我它出现在技能列表里了。
```

装完新开一个对话，问一句「你现在有哪些技能」，能看到 `lab-semester-report` 就成功了。

### 方式二：手动克隆

| Agent | 技能目录 |
| --- | --- |
| DSH | `~/.dsh/skills/lab-semester-report/` |
| Codex | `~/.codex/skills/lab-semester-report/` |
| Claude Code | `~/.claude/skills/lab-semester-report/` |

```bash
git clone https://github.com/chameleonn4/lab-semester-report-skill.git ~/.claude/skills/lab-semester-report
```

Windows PowerShell：

```powershell
git clone https://github.com/chameleonn4/lab-semester-report-skill.git "$env:USERPROFILE\.claude\skills\lab-semester-report"
```

需要 Python 3.9 及以上。Codex 和 DSH 的记录是 zstd 压缩的：Python 3.14 自带解压；更早的版本需要 `pip install zstandard`（或装有 `zstd` 命令）。

## 使用

说「用 lab-semester-report 写学期报」，或者直接说「帮我准备这学期的学期报」。

第一次跑之前最好准备好：学期起止日期、这学期的甘特图、存放这学期所有周报的文件夹，以及 HTML 想存在哪个目录。整个过程中技能会问你几轮：读哪些 Agent → 挑主要工作 → 每项细节、工作量和评分 → 配图 → 甘特图状态 → 关键词墙 → 完整草稿确认，然后才生成。

## 隐私

- 只读你选中的 Agent、只读学期范围内的记录。
- 聊天原文只存在临时文件夹里，用完删除，不放进报告目录，不上传。
- 报告里不出现密钥、账号、他人私信或你标记为隐私的内容；深夜、周末之类的趣味数据只有你同意才放。

## License

[MIT](LICENSE) © 2026 chameleonn4
