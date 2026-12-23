# HTML Output

`scripts/build_report.py` fills `assets/template.html` and writes one self-contained HTML file: styles, script, images and approved downloads are all embedded, and nothing loads from the network. Do not hand-edit the generated HTML; change `report.json` and rebuild.

## Themes

Six colour themes. The author picks one in `report.json` (`theme`), can preview any of them by adding `?theme=ocean` to the file's address, and can switch during the talk with the C key (not saved).

| `theme` | Name | Look | Best for |
| --- | --- | --- | --- |
| `paper` | 宣纸朱砂 | warm paper, vermilion accent | default; white-wall projectors in a lit room |
| `ocean` | 海盐蓝 | pale blue-white, deep blue accent | technical and data-heavy talks |
| `forest` | 松烟绿 | pale green-grey, pine accent | calm, long talks |
| `amber` | 琥珀橙 | cream, amber accent | warm, lively talks |
| `graphite` | 石墨红 | near-black, red accent (the weekly report's style) | dark rooms, bright projectors, screens |
| `midnight` | 夜航蓝 | navy, sky-blue accent | dark rooms, screens |

On a projector shining on a white wall, light themes are safer: a dark background turns grey on the wall and lowers contrast. All six keep body text at a contrast ratio of at least 14:1 and secondary text at least 5:1.

## Layout and type

- 16:9 slides that fill the window; desktop and fullscreen use the full width.
- Body text starts at 26 px at 1280×720 and grows with the screen (each slide fits its text to the space). Tables and the Gantt chart start at about 24 px. Line height is 1.6 with generous gaps between fields, so slides read as a few blocks, not a wall of text.
- Page types: cover; overview (number tiles and section index); workload table (one row per piece of work); image page (`做了什么` beside the first image); field pages (`学到了什么` first, then one block per field, two columns where they fit); extra image pages; tables (other work, plan changes, next semester); Gantt chart; keyword wall.
- Long content continues on a new page marked （续）. Text is never shrunk below the minimum to squeeze it in.
- Every page shows the author, date and page number. The bottom bar has a timer, the planned finish time for the current page, progress, and previous/next buttons.

## Presenting

| Key | Action |
| --- | --- |
| ← → / PageUp PageDown / Space | previous / next page |
| Home / End | first / last page |
| F | fullscreen |
| T | start or pause the timer (Shift+T resets) |
| C | next colour theme |
| N | speaker notes (when the report has notes) |

The 目录 button lists all pages. Clicking an item in the cover or overview index jumps to that section. On phones, slides stack vertically and images can be tapped to zoom.

## Build

```bash
python scripts/build_report.py report.json --check            # validate, list pages and warnings
python scripts/build_report.py report.json --out-dir "D:/学期报"   # write YYYY-MM-DD-姓名-学期报.html
```

The script refuses to overwrite an existing file; use `--name` with a name the author chose.

## Verify in a browser before delivery

Open the file in a browser (with a local static server if the browser tool cannot open `file://` pages) and check every page.

1. At 1280×720, run `window.__layoutReport()` in the page. It returns one entry per slide: `overflowY` and `overflowX` (pixels that do not fit; must be 0), `minFontPx` (smallest text; at least 24 for tables and 22 for captions), `bodyFontPx`, `svgTextPx` (radar labels), `contentWidthPct` and `usedHeightPct` (how full the page is).
2. Look at screenshots of the cover, each image page, a field page, a table, each Gantt page and the keyword wall. Check for clipped or overlapping text, labels colliding in the Gantt chart or radar, images cut off, and large empty bands.
3. Repeat the overflow check at 1920×1080 and at a phone size (about 390×844): no horizontal scrolling, all text present.
4. Switch through a light and a dark theme with C and check the wall and an image page in each.
5. Test the timer (T), notes (N), the 目录 dialog, index links, and every download link.
6. Confirm the file works offline: no requests to other hosts.

Fix problems in `report.json` (shorter text, a page break, a cropped image) and rebuild. Do not deliver until every page passes.
