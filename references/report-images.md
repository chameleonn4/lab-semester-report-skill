# Report Images

A semester talk with only text is tiring to watch. Aim for at least one image for each main achievement. The first image becomes the achievement's opening page: `做成了什么` in large text on the left and the image on the right. Further images get their own pages.

## Where images come from, in order

1. **The conversations.** `scan` copies images from the selected agents into `images/` and lists them in `images.md`, with origin (用户上传, Agent 截图, or a local image file mentioned in a message), size, time, session and the user message just before it. Use the project grouping and the context line to find candidates for each achievement, then open the image files and look at them. Good candidates: a working interface, a result plot or table, an architecture diagram, a photo of the setup, a deployed page.
   Weekly reports are the second place to look: `weekly` saves their pictures to `weekly-images/` and lists them in `weekly.md`. The author already approved those for a report.
2. **The author.** If nothing fits, describe the image that would help and ask the author for it. Be specific: "mi-bench 的结果对比图，横轴是模型、纵轴是准确率" or "GPU 预约页面的截图，最好能看到一周的占用".
3. **A chart from confirmed numbers.** When the achievement has confirmed numbers, offer to draw a chart (SVG or PNG). Plot only the confirmed values and label units.
4. **An AI-generated 示意图.** If there is really nothing, offer to generate an illustrative image with the host's image tool. Base it on confirmed content and set `"schematic": true` so the caption is labelled 示意图. If the host has no image generation, say so and ask the author to provide one or skip.

Collect all choices in one round, for example:

```text
配图建议（每项成果尽量一张）：
① 统一评测流程：对话里有一张流水线图（images/20261021_claude_7f3c9a10_02.png），可以直接用
② 复现基线：没找到合适的图。可以用你确认的三组准确率画一张对比图
③ 时频注意力模型：对话里有一张消融实验的结果截图（images/20261208_codex_9e02b4c1_05.png）
④ GPU 预约工具：没找到截图。你能截一张预约页面吗？不方便的话我生成一张示意图
回复例如「1 用，2 画图，3 用，4 我截图」，或「全部不配图」。
```

Respect the author's choices. An image they decline stays out.

## Screening

- Look at every image before proposing it. Do not propose images you have not opened.
- Leave out images that show keys, tokens, passwords, personal data, other people's chats or unrelated windows. Crop or blur only with the author's approval.
- Agent screenshots of half-finished states can mislead; prefer an image that shows the finished result.
- Images illustrate the report; they are not evidence. Evidence stays in the `证据` field.

## Making images readable on a projector

- The image page shows the image about 650–760 px wide at 1280×720. Text inside an image shrinks with it. For a 1000 px-wide image, text should be at least 30 px tall to stay legible; a 2000 px screenshot needs 60 px text, or a crop.
- Crop screenshots to the part that matters. A full desktop screenshot is unreadable from the back of the room.
- Images are shown on a white panel in every theme, so dark-on-white images look right in both light and dark themes.
- Wide images (aspect ratio above about 2.4) leave empty space on the image page; consider a tighter crop.
- Prefer SVG or PNG for charts and diagrams, JPEG for photos. Keep files under about 1 MB each so the HTML stays light; resize large screenshots.

## In report.json

```json
"images": [
  {"path": "C:/…/scan/images/20261021_claude_7f3c9a10_02.png", "caption": "评测流水线的四个环节", "alt": "原始脑电经过预处理和划分，最后统一评测"},
  {"path": "gpu-tool.png", "caption": "预约页面", "schematic": true}
]
```

`caption` is shown under the image (keep it short); `alt` describes the image for screen readers; `source` adds a short credit; `schematic: true` adds the 示意图 label. Set `"hero": false` on an achievement to keep its first image off the opening page.
