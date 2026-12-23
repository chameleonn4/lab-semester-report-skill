#!/usr/bin/env python3
"""Build the single-file semester report HTML from an author-approved report.json.

    python build_report.py report.json --out-dir D:/学期报            # write the HTML
    python build_report.py report.json --check                         # validate and show the slide plan only

The JSON holds the approved wording; this script only lays it out. It never
rewrites report text. See references/report-data.md for the schema.
Python 3.9+ standard library only.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import mimetypes
import os
import re
import struct
import sys
from datetime import date, timedelta
from itertools import combinations

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "template.html")

FIELD_ORDER = ["起点与目标", "做了什么", "学到了什么", "具体工作", "难点与尝试", "进展与结果", "证据"]
REQUIRED_FIELDS = ["起点与目标", "做了什么", "具体工作", "证据"]
WORK_STATUSES = ("已完成", "进行中", "未完成", "已停止")
DONE = ("按期完成", "提前完成", "延期完成", "已完成")
STATUSES = DONE + ("进行中", "未完成", "已取消")
STATUS_ICON = {"按期完成": "✓", "提前完成": "✓", "延期完成": "✓", "已完成": "✓",
               "进行中": "◐", "未完成": "✕", "已取消": "—"}
PLACEHOLDER = re.compile(r"待补充|待确认|TODO|TBD|\?\?\?|XXX")

THEMES = {"paper": "宣纸朱砂", "ocean": "海盐蓝", "forest": "松烟绿", "amber": "琥珀橙",
          "graphite": "石墨红", "midnight": "夜航蓝"}
RADAR_AXES = [("肝度", "投入"), ("交付力", "完成计划"), ("硬核度", "任务难度"),
              ("产出力", "工作数量"), ("好奇心", "涉猎广度"), ("影响力", "被别人用上")]

# Reference geometry: 1280 x 720 projector, body text 26 px, line height 1.6 (see template.html).
FS = 26.0
LINE = FS * 1.6
CONTENT_H = 478.0          # usable content height on a 1280x720 slide, slightly conservative
FULL_W = 1198.0            # content width at 1280 px with 3.2vw gutters
GAP = FS * 0.9
TFS = FS * 0.92            # table text
TLINE = TFS * 1.5

warnings: list = []


def warn(msg):
    warnings.append(msg)


# ---------------------------------------------------------------- text measure

def units(text: str) -> float:
    u = 0.0
    for ch in text:
        o = ord(ch)
        if ch in "\r\n":
            continue
        if o >= 0x2E80 or ch in "，。；：、！？（）《》“”‘’—…":
            u += 1.0
        elif ch.isupper() or ch in "mwMW@%&":
            u += 0.68
        else:
            u += 0.54
    return u


def lines_of(value, cpl: float) -> int:
    paras = value if isinstance(value, list) else str(value).split("\n")
    indent = 1.0 if isinstance(value, list) else 0.0
    n = 0
    for p in paras:
        n += max(1, math.ceil(units(str(p)) / max(4.0, cpl - indent)))
    return n


def cpl_for(width_px: float, font_px: float) -> float:
    return width_px / font_px * 0.96


HALF_CPL = cpl_for((FULL_W - FS * 1.8) / 2, FS)
FULL_CPL = cpl_for(FULL_W, FS)
LEARN_CPL = cpl_for(FULL_W - FS * 1.8 - 6, FS)


def esc(s) -> str:
    return html.escape(str(s), quote=True)


HYPHENATED = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+]*(?:-[A-Za-z0-9.+]+)+")


def tidy(s) -> str:
    """Escape, and keep hyphenated names such as mi-bench or IV-2a on one line."""
    return HYPHENATED.sub(lambda m: '<span class="nw">%s</span>' % m.group(0), esc(s))


def rich(value) -> str:
    """Approved text to HTML: escape, keep line breaks, lists become bullet lists."""
    if isinstance(value, list):
        return "<ul>" + "".join("<li>%s</li>" % tidy(x).replace("\n", "<br>") for x in value) + "</ul>"
    parts = [tidy(p) for p in str(value).split("\n\n")]
    return "".join("<p>%s</p>" % p.replace("\n", "<br>") for p in parts)


def text_of(value) -> str:
    return "\n".join(map(str, value)) if isinstance(value, list) else str(value)


# ---------------------------------------------------------------- dates

def parse_point(s, end=False, week1=None):
    if s is None or s == "":
        return None
    s = str(s).strip()
    m = re.fullmatch(r"[Ww](\d{1,2})", s)
    if m:
        if not week1:
            raise ValueError("用了周次 %s，需要在 gantt.week1 给出第 1 周周一的日期" % s)
        d = week1 + timedelta(days=7 * (int(m.group(1)) - 1))
        return d + timedelta(days=6) if end else d
    m = re.fullmatch(r"(\d{4})-(\d{1,2})", s)
    if m:
        y, mo = int(m.group(1)), int(m.group(2))
        if not end:
            return date(y, mo, 1)
        nxt = date(y + (mo == 12), mo % 12 + 1, 1)
        return nxt - timedelta(days=1)
    return date.fromisoformat(s)


def md(d: date) -> str:
    return "%d/%d" % (d.month, d.day)


# ---------------------------------------------------------------- images and files

def image_size(data: bytes, ext: str):
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", data[6:10])
        if data[:2] == b"\xff\xd8":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
                    i += 2
                    continue
                seg = struct.unpack(">H", data[i + 2:i + 4])[0]
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                i += 2 + seg
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            kind = data[12:16]
            if kind == b"VP8 ":
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if kind == b"VP8L":
                b = data[21:25]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return w, h
            if kind == b"VP8X":
                w = 1 + int.from_bytes(data[24:27], "little")
                h = 1 + int.from_bytes(data[27:30], "little")
                return w, h
        if ext == ".svg":
            t = data[:4000].decode("utf-8", "ignore")
            m = re.search(r'viewBox="\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)', t)
            if m:
                return float(m.group(1)), float(m.group(2))
    except (struct.error, IndexError):
        pass
    return None


def load_file(path: str, base: str):
    p = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.isfile(p):
        raise FileNotFoundError("找不到文件：%s" % p)
    return p, open(p, "rb").read()


def data_url(data: bytes, path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    mime = {".svg": "image/svg+xml", ".webp": "image/webp", ".csv": "text/csv", ".json": "application/json",
            ".md": "text/markdown", ".txt": "text/plain"}.get(ext) or mimetypes.guess_type(path)[0] or "application/octet-stream"
    return "data:%s;base64,%s" % (mime, base64.b64encode(data).decode("ascii"))


# ---------------------------------------------------------------- slide model

class Slide:
    def __init__(self, layout, title, tag, body, section, notes=None, cls=""):
        self.layout, self.title, self.tag, self.body = layout, title, tag, body
        self.section, self.notes, self.cls = section, notes, cls
        self.id = ""
        self.due = 0
        self.fill = None


def field_cost(kind, label, value, extra_px=0.0):
    label_h = FS * 0.92 * 1.6 + FS * 0.1
    if kind == "learn":
        return label_h + lines_of(value, LEARN_CPL) * LINE + FS * 1.1 + extra_px
    cpl = FULL_CPL if kind == "wide" else HALF_CPL
    return label_h + lines_of(value, cpl) * LINE + FS * 0.45 + 2 + extra_px


def miles_cost(miles):
    n = len(miles)
    cpl = FULL_CPL / n - 1.2
    tl = max(lines_of(m.get("text", ""), cpl) for m in miles)
    return FS * 0.92 * 1.6 + FS * 1.3 + FS * 0.85 * 1.4 + tl * FS * 1.4 + FS * 0.45


def page_height(items):
    rows, pending = [], None
    for it in items:
        if it["kind"] == "half":
            if pending is None:
                pending = it["cost"]
            else:
                rows.append(max(pending, it["cost"]))
                pending = None
        else:
            if pending is not None:
                rows.append(pending)
                pending = None
            rows.append(it["cost"])
    if pending is not None:
        rows.append(pending)
    return sum(rows) + GAP * max(0, len(rows) - 1)


def title_penalty(title):
    n = math.ceil(units(title) / cpl_for(FULL_W, 36))
    return max(0, n - 1) * 36 * 1.2


def paginate(items, cap, breaks=()):
    """Fewest pages that fit, then the cut points that make page heights most even."""
    greedy, cur = [], []
    for it in items:
        if cur and (it["label"] in breaks or page_height(cur + [it]) > cap):
            greedy.append(cur)
            cur = []
        cur.append(it)
    if cur:
        greedy.append(cur)
    k = len(greedy)
    if k <= 1 or len(items) > 14:
        return greedy
    forced = {i for i, it in enumerate(items) if i and it["label"] in breaks}
    best, best_score = greedy, None
    for cuts in combinations(range(1, len(items)), k - 1):
        if not forced.issubset(cuts):
            continue
        bounds = (0,) + cuts + (len(items),)
        pages = [items[bounds[j]:bounds[j + 1]] for j in range(k)]
        hs = [page_height(p) for p in pages]
        if max(hs) > cap and any(len(p) > 1 for p, h in zip(pages, hs) if h > cap):
            continue
        score = (max(hs), max(hs) - min(hs))
        if best_score is None or score < best_score:
            best, best_score = pages, score
    return best


def widen_orphans(items):
    """A half-width field left alone in its row takes the full row instead of leaving a blank cell."""
    out, k = [], 0
    while k < len(items):
        it = items[k]
        if it["kind"] == "half":
            nxt = items[k + 1] if k + 1 < len(items) else None
            if nxt is not None and nxt["kind"] == "half":
                out += [it, nxt]
                k += 2
                continue
            it = dict(it, kind="wide")
        out.append(it)
        k += 1
    return out


def render_item(it):
    label, value, kind = it["label"], it["value"], it["kind"]
    if kind == "miles":
        lis = "".join('<li><time>%s</time>%s</li>' % (esc(m.get("date", "")), esc(m.get("text", ""))) for m in value)
        return '<div class="miles wide" style="--n:%d"><strong>%s</strong><ol>%s</ol></div>' % (len(value), esc(label), lis)
    cls = {"learn": "field learn", "wide": "field wide", "half": "field"}[kind]
    return '<div class="%s"><strong>%s</strong>%s%s</div>' % (cls, esc(label), rich(value), it.get("extra_html", ""))


# ---------------------------------------------------------------- sections

def figure_html(im, base, fallback_alt):
    p, raw = load_file(im["path"], base)
    size = image_size(raw, os.path.splitext(p)[1].lower())
    ar = (size[0] / size[1]) if size and size[1] else 16 / 9
    alt = im.get("alt") or im.get("caption") or fallback_alt
    cap_text = esc(im.get("caption", ""))
    if im.get("schematic"):
        cap_text = "<b>示意图</b>" + cap_text
    elif im.get("source"):
        cap_text += "　<span>%s</span>" % esc(im["source"])
    frame = '<div class="frame" style="--ar:%.4f"><img src="%s" alt="%s"></div>' % (ar, data_url(raw, p), esc(alt))
    return frame + ('<p class="cap">%s</p>' % cap_text if cap_text else "")


def build_works(data, base):
    slides, index = [], []
    works = data["works"]
    for k, a in enumerate(works, 1):
        title = a.get("title") or ""
        if not title:
            raise ValueError("第 %d 个主要工作缺少 title" % k)
        fields = a.get("fields") or {}
        unknown = [x for x in fields if x not in FIELD_ORDER]
        if unknown:
            raise ValueError("「%s」有不认识的字段：%s（可用：%s）" % (title, "、".join(unknown), "、".join(FIELD_ORDER)))
        for f in REQUIRED_FIELDS:
            if not text_of(fields.get(f, "")).strip():
                raise ValueError("「%s」缺少必填字段：%s" % (title, f))
        for key in ("difficulty", "impact"):
            if key in a and a[key] not in (1, 2, 3, 4, 5):
                raise ValueError("「%s」的 %s 需要是 1–5 的整数" % (title, key))
        images = a.get("images") or []
        if not images:
            warn("「%s」没有配图：先在 images.md 里找，找不到就请作者补一张，或征得同意后生成示意图" % title)
        hero = bool(images) and a.get("hero", True)
        tag0 = "主要工作 · %d / %d" % (k, len(works)) + "".join(" · " + a[x] for x in ("project", "status") if a.get(x))
        first = None
        if hero:
            done = fields["做了什么"]
            if units(text_of(done)) > 120:
                warn("「%s」的「做了什么」超过 120 字，放在大图页会挤，建议压缩到两三句" % title)
            body = '<div class="hero-text"><strong>做了什么</strong>%s</div><figure class="hero-fig">%s</figure>' % (
                rich(done), figure_html(images[0], base, title))
            first = Slide("hero", title, tag0, body, "work%d" % k, notes=a.get("notes"))
            slides.append(first)
        if not text_of(fields.get("学到了什么", "")).strip():
            warn("「%s」没有「学到了什么」：先起草一段给作者确认；作者确认没有要写的再省略" % title)
        items = []
        # 做了什么 opens the image page, so 学到了什么 leads the next page to stay right behind it.
        order = ["学到了什么"] + [f for f in FIELD_ORDER if f != "学到了什么"] if hero else FIELD_ORDER
        for f in order:
            if f not in fields or not text_of(fields[f]).strip() or (hero and f == "做了什么"):
                continue
            v = fields[f]
            if PLACEHOLDER.search(text_of(v)):
                warn("「%s」的「%s」还有待补充内容，交付前要和作者确认" % (title, f))
            extra_html, extra_px = "", 0.0
            if f == "证据" and a.get("attachments"):
                links = []
                for att in a["attachments"]:
                    p, raw = load_file(att["path"], base)
                    name = att.get("filename") or os.path.basename(p)
                    links.append('<a class="dl" download="%s" href="%s">下载 %s</a>' % (
                        esc(name), data_url(raw, p), esc(att.get("label") or name)))
                extra_html = "<div>%s</div>" % "".join(links)
                extra_px = LINE * 1.2
            if f == "学到了什么":
                kind = "learn"
            else:
                kind = "half" if lines_of(v, HALF_CPL) <= 6 else "wide"
            items.append({"label": f, "value": v, "kind": kind, "extra_html": extra_html,
                          "cost": field_cost(kind, f, v, extra_px)})
            if f == "具体工作" and a.get("milestones"):
                ms = a["milestones"]
                if len(ms) > 5:
                    warn("「%s」的关键节点超过 5 个，投屏会挤，建议精简" % title)
                items.append({"label": "关键节点", "value": ms, "kind": "miles", "cost": miles_cost(ms)})
        cap = CONTENT_H - title_penalty(title)
        pages = paginate(items, cap, set(a.get("page_breaks_before") or []))
        for pi, page in enumerate(pages):
            h = page_height(page)
            if h > cap:
                warn("「%s」的「%s」单独一页也可能放不下，考虑删减或拆成两段" % (title, page[0]["label"]))
            cont = bool(pi or hero)
            s = Slide("grid", title + ("（续）" if cont else ""), tag0 + (" · 续" if cont else ""),
                      "".join(render_item(it) for it in widen_orphans(page)), "work%d" % k,
                      notes=a.get("notes") if first is None else None)
            s.fill = h / cap
            slides.append(s)
            first = first or s
        for im in images[1 if hero else 0:]:
            slides.append(Slide("visual", im.get("title") or (title + "：配图"), tag0 + " · 配图",
                                figure_html(im, base, title), "work%d" % k))
        index.append((first, title, a))
    return slides, index


def table_slides(section, title, tag, head, cols, rows, notes=None):
    """rows: list of lists of (html, plain_text) per column; cols: relative widths."""
    widths = [FULL_W * c for c in cols]
    cap = CONTENT_H - TLINE - FS
    heights = [max(lines_of(txt, cpl_for(w - TFS * 0.8, TFS)) for (_, txt), w in zip(r, widths)) * TLINE + TFS * 1.0 + 1 for r in rows]

    def split(limit):
        pages, cur, used = [], [], 0.0
        for r, h in zip(rows, heights):
            if cur and used + h > limit:
                pages.append((cur, used))
                cur, used = [], 0.0
            cur.append(r)
            used += h
        if cur:
            pages.append((cur, used))
        return pages

    out = split(cap)
    if len(out) > 1:  # spread rows evenly over the same number of slides
        lo, hi = sum(heights) / len(out), cap
        for _ in range(20):
            mid = (lo + hi) / 2
            if len(split(mid)) <= len(out):
                hi = mid
            else:
                lo = mid
        out = split(hi)
    slides = []
    colgroup = "<colgroup>%s</colgroup>" % "".join('<col style="width:%.1f%%">' % (c * 100) for c in cols)
    thead = "<thead><tr>%s</tr></thead>" % "".join("<th>%s</th>" % esc(x) for x in head)
    for pi, (rs, used) in enumerate(out):
        body = '<table class="t">%s%s<tbody>%s</tbody></table>' % (colgroup, thead, "".join(
            "<tr>%s</tr>" % "".join("<td>%s</td>" % h for h, _ in r) for r in rs))
        s = Slide("table", title + ("（续）" if pi else ""), tag + (" · 续" if pi else ""), body, section,
                  notes=notes if pi == 0 else None)
        s.fill = used / cap
        slides.append(s)
    return slides


def build_workload(data):
    """One row per piece of work, main and other, in the same columns for every author."""
    rows = []
    for w in data["works"] + (data.get("other_works") or []):
        t, st, wl = w.get("title", ""), w.get("status"), w.get("workload") or {}
        if st not in WORK_STATUSES:
            raise ValueError("「%s」的 status 需要是：%s" % (t, "、".join(WORK_STATUSES)))
        days = wl.get("days")
        if days is not None and (isinstance(days, bool) or not isinstance(days, (int, float)) or days <= 0):
            raise ValueError("「%s」的 workload.days 需要是大于 0 的数字，不知道就不写" % t)
        missing = [k for k in ("time", "amount", "basis") if not str(wl.get(k) or "").strip()]
        if missing:
            warn("「%s」的 workload 缺少 %s，工作量统计里会显示「—」" % (t, "、".join(missing)))
        for v in wl.values():
            if PLACEHOLDER.search(str(v)):
                warn("「%s」的工作量还有待补充内容" % t)
        amount, basis = str(wl.get("amount") or "—"), "依据：%s" % (wl.get("basis") or "—")
        short = [str(wl.get("time") or "—"), "%g 天" % days if days else "—", st]
        row = [(tidy(t), t)] + [('<span class="nw">%s</span>' % esc(v) if units(v) <= 7 else tidy(v), v) for v in short]
        row.insert(3, (tidy(amount) + '<span class="sub">%s</span>' % tidy(basis), amount + "\n" + basis))
        rows.append(row)
    return table_slides("workload", "工作量统计", "工作量统计 · %d 项工作" % len(rows),
                        ["工作", "时间", "投入", "工作量", "状态"], [0.24, 0.14, 0.10, 0.41, 0.11], rows,
                        notes=(data.get("notes") or {}).get("workload"))


def build_others(data):
    items = data.get("other_works") or []
    if not items:
        return []
    rows = []
    learned = any(text_of(o.get("学到了什么", "")).strip() for o in items)  # the column appears only when used
    for o in items:
        t, r, e = o.get("title", ""), o.get("做了什么", ""), o.get("证据", "")
        l = o.get("学到了什么", "")
        if not (t and r and e):
            raise ValueError("其他工作每项需要 title、做了什么、证据：%s" % (t or r))
        for v in (r, l, e):
            if PLACEHOLDER.search(v):
                warn("其他工作「%s」还有待补充内容" % t)
        rows.append([(esc(v), v) for v in ((t, r, l, e) if learned else (t, r, e))])
    head, cols = ["事项", "做了什么", "证据"], [0.26, 0.44, 0.30]
    if learned:
        head, cols = ["事项", "做了什么", "学到了什么", "证据"], [0.18, 0.30, 0.30, 0.22]
    return table_slides("others", "其他工作", "其他工作 · %d 项" % len(items), head, cols, rows,
                        notes=(data.get("notes") or {}).get("others"))


def build_gantt(data):
    g = data.get("gantt")
    if not g or not g.get("tasks"):
        return [], None
    week1 = date.fromisoformat(g["week1"]) if g.get("week1") else None
    rng = g.get("range") or data["period"]
    r0, r1 = parse_point(rng["start"], False, week1), parse_point(rng["end"], True, week1)
    report_day = date.fromisoformat(data["report_date"])
    span = (r1 - r0).days + 1

    def pct(d):
        return max(0.0, min(100.0, (d - r0).days / span * 100))

    ticks, d = [], date(r0.year, r0.month, 1)
    while d <= r1:
        if d >= r0:
            ticks.append(d)
        d = date(d.year + (d.month == 12), d.month % 12 + 1, 1)

    def month_label(t):
        return "%d月" % t.month

    work_titles = [a.get("title", "") for a in data["works"]]
    stats = {"planned": 0, "planned_done": 0, "unplanned": 0, "cancelled": 0, "ongoing": 0, "undone": 0}
    rows, groups_seen = [], set()
    for t in g["tasks"]:
        name, status = t.get("name", ""), t.get("status", "")
        if status not in STATUSES:
            raise ValueError("甘特图任务「%s」的状态「%s」不在可选范围：%s" % (name, status, "、".join(STATUSES)))
        plan = t.get("plan")
        ps = pe = None
        if plan:
            ps, pe = parse_point(plan[0], False, week1), parse_point(plan[1], True, week1)
            stats["planned"] += 1
            if status in DONE:
                stats["planned_done"] += 1
            if status == "已完成":
                warn("甘特图任务「%s」有计划区间，状态建议写成按期/提前/延期完成" % name)
        else:
            stats["unplanned"] += 1
            if status not in ("已完成", "进行中"):
                warn("计划外任务「%s」的状态应为已完成或进行中" % name)
        stats["cancelled"] += status == "已取消"
        stats["ongoing"] += status == "进行中"
        stats["undone"] += status == "未完成"
        act = t.get("actual") or []
        a0 = parse_point(act[0], False, week1) if len(act) > 0 and act[0] else ps
        a1 = parse_point(act[1], True, week1) if len(act) > 1 and act[1] else None
        if status in DONE and not a1:
            warn("甘特图任务「%s」标为%s，但没有实际完成日期" % (name, status))
            a1 = pe
        if status in DONE and a1 and pe:
            delta = (a1 - pe).days
            if status == "按期完成" and delta > 7:
                warn("甘特图任务「%s」标为按期完成，但实际比计划晚 %d 天，请和作者核对" % (name, delta))
            if status == "提前完成" and delta >= 0:
                warn("甘特图任务「%s」标为提前完成，但实际完成日不早于计划" % name)
            if status == "延期完成" and delta <= 0:
                warn("甘特图任务「%s」标为延期完成，但实际完成日不晚于计划" % name)
        grp = t.get("group")
        if grp and grp not in groups_seen:
            groups_seen.add(grp)
            rows.append(("group", grp))
        bars = "".join('<i class="g-tick" style="left:%.2f%%"></i>' % pct(x) for x in ticks)
        if ps:
            bars += '<i class="g-plan%s" style="left:%.2f%%;width:%.2f%%"></i>' % (
                " cancel" if status == "已取消" else "", pct(ps), max(0.6, pct(pe + timedelta(days=1)) - pct(ps)))
        if status in DONE and a0 and a1:
            bars += '<i class="g-act" style="left:%.2f%%;width:%.2f%%"></i>' % (pct(a0), max(0.8, pct(a1 + timedelta(days=1)) - pct(a0)))
        elif status == "进行中" and a0:
            bars += '<i class="g-act prog" style="left:%.2f%%;width:%.2f%%"></i>' % (pct(a0), max(0.8, pct(report_day) - pct(a0)))
        if r0 <= report_day <= r1:
            bars += '<i class="g-now-line" style="left:%.2f%%"></i>' % pct(report_day)
        st = "%s %s" % (STATUS_ICON[status], status)
        tip = ["计划：%s – %s" % (md(ps), md(pe)) if ps else "计划：无（计划外新增）"]
        if status in DONE and a1:
            tip.append("实际：%s – %s" % (md(a0), md(a1)) if a0 else "实际完成：%s" % md(a1))
        elif status == "进行中" and a0:
            tip.append("实际：%s 开始，进行中" % md(a0))
        tip.append("状态：%s%s" % (status, "" if plan else "（计划外）"))
        ref = t.get("work")
        if isinstance(ref, int) and 1 <= ref <= len(work_titles):
            tip.append("对应工作：%s" % work_titles[ref - 1])
        if t.get("note"):
            tip.append(t["note"])
        rows.append(("task", (name, bars, st, status in ("未完成", "已取消"), tip, t, bool(plan))))

    # month labels sit at the middle of each month's visible span
    # The 汇报日 label is about 10% of the axis wide; a month label too close to it moves to the side of
    # the month that has room, or is dropped when neither side does.
    head_axis = ""
    now = pct(report_day) if r0 <= report_day <= r1 else None
    gap = 10.0
    bounds = [r0] + [x for x in ticks if x > r0] + [r1 + timedelta(days=1)]
    for n in range(len(bounds) - 1):
        a, b = pct(bounds[n]), pct(bounds[n + 1])
        if b - a < 4.5:
            continue
        pos = min(96.5, max(3.5, (a + b) / 2))
        if now is not None and abs(pos - now) < gap:
            left, right = (a + now - gap) / 2, (now + gap + b) / 2
            options = [p for p in (left, right) if p >= a + 3 and p <= b - 3 and abs(p - now) >= gap]
            if not options:
                continue
            pos = max(options, key=lambda p: abs(p - now))
        head_axis += '<span style="left:%.2f%%">%s</span>' % (pos, esc(month_label(bounds[n])))
    if r0 <= report_day <= r1:
        head_axis += '<span class="g-now%s" style="left:%.2f%%">汇报日</span>' % (" g-end" if pct(report_day) > 92 else "", pct(report_day))
    legend = ('<div class="g-legend"><span><i class="k"><i class="k-plan"></i></i>计划区间</span>'
              '<span><i class="k"><i class="k-act"></i></i>实际完成</span>'
              '<span><i class="k"><i class="k-act k-prog"></i></i>进行中</span>'
              # the dashed 汇报日 line is labelled on the axis; repeating it here wraps the legend onto a second line
              + '<span>时间范围 %s – %s</span></div>' % (r0.isoformat(), r1.isoformat()))
    head = '<div class="g-head"><span>任务</span><div class="g-axis">%s</div><span>状态</span></div>' % head_axis

    GF = FS * 0.92
    name_cpl = cpl_for(FULL_W * 0.27, GF)
    cap = CONTENT_H - (GF * 1.4 + GF * 0.45) - (GF * 1.45 + 6)
    heights = []
    for kind, val in rows:
        if kind == "group":
            heights.append(GF * 1.4 + GF * 0.55)
        else:
            heights.append(max(GF * 2.0, max(lines_of(val[0], name_cpl), 1 if val[6] else 2) * GF * 1.3 + GF * 0.5) + 2)

    def split(limit):
        pages, cur, used = [], [], 0.0
        for (kind, val), h in zip(rows, heights):
            nxt_h = GF * 2.1
            # keep a group heading with its first task
            if cur and (used + h > limit or (kind == "group" and used + h + nxt_h > limit)):
                pages.append((cur, used))
                cur, used = [], 0.0
            cur.append((kind, val))
            used += h
        if cur:
            pages.append((cur, used))
        return pages

    pages = split(cap)
    if len(pages) > 1:  # spread rows evenly over the same number of slides
        lo_l, hi_l = sum(heights) / len(pages), cap
        for _ in range(20):
            mid = (lo_l + hi_l) / 2
            if len(split(mid)) <= len(pages):
                hi_l = mid
            else:
                lo_l = mid
        pages = split(hi_l)

    slides = []
    total = len(pages)
    for pi, (rs, used) in enumerate(pages):
        html_rows = []
        for kind, val in rs:
            if kind == "group":
                html_rows.append('<div class="g-group">%s</div>' % esc(val))
            else:
                name, bars, st, dim, tip, t, planned = val
                aria = "；".join([name] + tip)
                html_rows.append('<div class="g-row" data-tip="%s" aria-label="%s"><span class="g-name">%s</span><div class="g-track">%s</div><span class="g-status%s">%s</span></div>' % (
                    esc(json.dumps({"name": name, "lines": tip}, ensure_ascii=False)), esc(aria), esc(name), bars,
                    " dim" if dim else "", esc(st) + ("" if planned else "<small>计划外</small>")))
        body = '<div class="gantt">%s%s%s</div>' % (legend, head, "".join(html_rows))
        title = "甘特图：计划与实际" + ("（%d/%d）" % (pi + 1, total) if total > 1 else "")
        s = Slide("gantt", title, "甘特图对照" + (" · " + g["source"] if g.get("source") else ""), body, "gantt",
                  notes=(data.get("notes") or {}).get("gantt") if pi == 0 else None)
        s.fill = used / cap
        slides.append(s)

    devs = g.get("deviations") or []
    if devs:
        rows2 = [[(esc(d.get("task", "")), d.get("task", "")), (rich(d.get("说明", "")), d.get("说明", ""))] for d in devs]
        for d in devs:
            if PLACEHOLDER.search(d.get("说明", "")):
                warn("计划调整说明「%s」还有待补充内容" % d.get("task", ""))
        slides += table_slides("gantt", "计划调整说明", "甘特图对照", ["任务", "说明"], [0.3, 0.7], rows2)
    return slides, stats


def build_next(data):
    plans = data.get("next_plan") or []
    if not plans:
        return []
    rows = []
    for p in plans:
        t, goal, done, when = p.get("title", ""), p.get("目标", ""), p.get("怎样算完成", ""), p.get("时间节点", "")
        if not (t and done):
            raise ValueError("下学期计划每项需要 title 和 怎样算完成：%s" % t)
        first = esc(t) + ('<span class="sub">%s</span>' % esc(goal) if goal else "")
        rows.append([(first, t + "\n" + goal), (rich(done), done), (esc(when) if when else "—", when or "—")])
    return table_slides("next", "下学期计划", "下学期计划 · %d 项" % len(plans), ["要做的事", "怎样算完成", "时间节点"],
                        [0.38, 0.44, 0.18], rows, notes=(data.get("notes") or {}).get("next"))


# ---------------------------------------------------------------- main build

# ---------------------------------------------------------------- keyword wall + ability radar

def radar_svg(axes):
    """Flat-top hexagon radar, six axes clockwise from the upper left; scores 0-100.
    Labels sit beside the vertices, so the hexagon can use almost the full height."""
    W, H, cx, cy, R = 704, 416, 352, 206, 178
    angs = [math.radians(-120 + 60 * k) for k in range(6)]

    def pt(r, a):
        return cx + r * math.cos(a), cy + r * math.sin(a)

    def poly(r):
        return " ".join("%.1f,%.1f" % pt(r, a) for a in angs)

    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s" style="--cx:%dpx;--cy:%dpx">' % (
        W, H, esc("能力雷达：" + "，".join("%s %d" % (ax["name"], ax["score"]) for ax in axes)), cx, cy)]
    for f in (0.2, 0.4, 0.6, 0.8, 1.0):
        out.append('<polygon class="r-grid%s" points="%s"/>' % (" outer" if f == 1.0 else "", poly(R * f)))
    for a in angs:
        x, y = pt(R, a)
        out.append('<line class="r-axis" x1="%d" y1="%d" x2="%.1f" y2="%.1f"/>' % (cx, cy, x, y))
    data_pts = [pt(R * max(0, min(100, ax["score"])) / 100, a) for ax, a in zip(axes, angs)]
    out.append('<polygon class="r-area" points="%s"/>' % " ".join("%.1f,%.1f" % p for p in data_pts))
    for ax, a, (x, y) in zip(axes, angs, data_pts):
        tip = json.dumps({"name": "%s %d / 100" % (ax["name"], ax["score"]), "lines": [ax.get("sub", ""), ax.get("basis", "")]},
                         ensure_ascii=False)
        vx, vy = pt(R, a)
        c, s_ = math.cos(a), math.sin(a)
        anchor = "start" if c > 0 else "end"
        lx = vx + (22 if c > 0 else -22)
        if s_ < -0.5:                              # upper vertices
            y1, y2 = vy - 8, vy + 22
        elif s_ > 0.5:                             # lower vertices
            y1, y2 = vy + 14, vy + 44
        else:                                      # left / right
            y1, y2 = vy - 4, vy + 26
        out.append('<g class="r-pt" data-tip="%s"><circle class="hit" cx="%.1f" cy="%.1f" r="26"/>'
                   '<circle class="r-dot" cx="%.1f" cy="%.1f" r="7"/>'
                   '<text text-anchor="%s" x="%.1f" y="%.1f"><tspan class="r-name">%s </tspan><tspan class="r-score">%d</tspan></text>'
                   '<text class="r-sub" text-anchor="%s" x="%.1f" y="%.1f">%s</text></g>' % (
                       esc(tip), x, y, x, y, anchor, lx, y1, esc(ax["name"]), ax["score"], anchor, lx, y2, esc(ax.get("sub", ""))))
    out.append("</svg>")
    return "".join(out)


def center_out(items):
    """Order a list so the largest entries sit in the middle of the wrapped cloud."""
    out = []
    for n, it in enumerate(items):
        if n % 2:
            out.insert(0, it)
        else:
            out.append(it)
    return out


def build_wall(data):
    w = data.get("wall")
    if not w:
        warn("没有年度关键词墙（wall），最后一页会用结束语代替")
        return []
    if not w.get("title"):
        raise ValueError("wall.title（专属称号）不能为空")
    if units(w["title"]) > 10:
        warn("专属称号「%s」偏长，6–8 个字读起来更有力" % w["title"])
    kws = w.get("keywords") or []
    if not 10 <= len(kws) <= 24:
        warn("关键词有 %d 个，建议 12–20 个" % len(kws))
    for kw in kws:
        if kw.get("weight") not in (1, 2, 3, 4, 5):
            raise ValueError("关键词「%s」的 weight 需要是 1–5" % kw.get("text"))
    if sum(1 for kw in kws if kw["weight"] == 5) > 3:
        warn("weight 为 5 的关键词超过 3 个，重点会不突出")
    radar = w.get("radar") or []
    if len(radar) != 6:
        raise ValueError("wall.radar 需要正好 6 个维度，现在是 %d 个" % len(radar))
    for ax in radar:
        if not isinstance(ax.get("score"), int) or not 0 <= ax["score"] <= 100:
            raise ValueError("雷达维度「%s」的 score 需要是 0–100 的整数" % ax.get("name"))
        if not ax.get("basis"):
            raise ValueError("雷达维度「%s」缺少 basis（打分依据）" % ax.get("name"))
        if units(ax.get("name", "")) > 4 or units(ax.get("sub", "")) > 6:
            warn("雷达维度名「%s / %s」偏长，可能和图形挤在一起" % (ax.get("name"), ax.get("sub")))
    ordered = sorted(kws, key=lambda x: -x["weight"])
    left, right = center_out(ordered[0::2]), center_out(ordered[1::2])

    def cloud(lst, off):
        return "".join('<span class="kw w%d" style="--d:%d">%s</span>' % (kw["weight"], n + off, esc(kw["text"]))
                       for n, kw in enumerate(lst))
    facts = w.get("facts") or []
    if len(facts) > 4:
        warn("趣味数据超过 4 条，最后一页会挤")
    if len(kws) > 16 or (len(facts) > 3 and data.get("closing")):
        warn("关键词墙偏满（%d 个关键词、%d 条趣味数据）：1280×720 上关键词会自动缩小；想保持大字，可减到 16 个以内、趣味数据 3 条" % (len(kws), len(facts)))
    fact_html = "".join('<span class="fact"><b>%s</b><span>%s</span></span>' % (esc(f.get("value", "")), esc(f.get("label", "")))
                        for f in facts[:4])
    if data.get("closing"):
        fact_html += '<span class="bye">%s</span>' % esc(data["closing"])
    body = ('<div class="cloud">%s</div><figure class="radar">%s</figure><div class="cloud">%s</div>%s' % (
        cloud(left, 0), radar_svg(radar), cloud(right, len(left)),
        '<div class="facts">%s</div>' % fact_html if fact_html else ""))
    s = Slide("wall", "年度关键词", "", body, "wall", notes=w.get("notes"))
    s.head = '<div class="tag">年度关键词 · %s</div><div class="wall-head"><h2>「%s」</h2>%s</div>' % (
        esc(data["semester"]), esc(w["title"]), '<p class="wall-reason">%s</p>' % esc(w["reason"]) if w.get("reason") else "")
    return [s]


def suggest_radar(data, stats):
    """Suggested scores with their basis; the author confirms or adjusts each one."""
    out = []
    total = data.get("workload") or {}
    if total.get("days"):
        d0, d1 = date.fromisoformat(data["period"]["start"]), min(date.fromisoformat(data["period"]["end"]), date.fromisoformat(data["report_date"]))
        wd = (stats or {}).get("workdays") or sum((d0 + timedelta(days=k)).weekday() < 5 for k in range((d1 - d0).days + 1))
        out.append(("肝度", "投入", min(100, round(total["days"] / max(1, wd) * 100)),
                    "有记录的投入 %g 天 / 学期 %d 个工作日%s" % (total["days"], wd, "（%s）" % total["basis"] if total.get("basis") else "")))
    elif stats and stats.get("workdays"):
        a, wd = stats["active_days"], stats["workdays"]
        out.append(("肝度", "投入", min(100, round(a / wd * 100)), "和 Agent 一起干活 %d 天 / 学期 %d 个工作日" % (a, wd)))
    else:
        out.append(("肝度", "投入", None, "需要 workload.days 或 stats.json（scan 生成）"))
    tasks = ((data.get("gantt") or {}).get("tasks")) or []
    planned = [t for t in tasks if t.get("plan") and t.get("status") != "已取消"]
    if planned:
        wts = {"按期完成": 1, "提前完成": 1, "延期完成": 0.8, "已完成": 1, "进行中": 0.4, "未完成": 0}
        cnt = {}
        for t in planned:
            cnt[t["status"]] = cnt.get(t["status"], 0) + 1
        score = round(100 * sum(wts.get(t["status"], 0) for t in planned) / len(planned))
        out.append(("交付力", "完成计划", score, "计划任务 %d 项：%s" % (len(planned), "，".join("%s %d" % kv for kv in cnt.items()))))
    else:
        out.append(("交付力", "完成计划", None, "需要甘特图任务"))
    works = data["works"]
    diffs = [a["difficulty"] for a in works if a.get("difficulty")]
    out.append(("硬核度", "任务难度", round(sum(diffs) / len(diffs) * 20) if diffs else None,
                "主要工作难度 %s（满分 5）" % "、".join(map(str, diffs)) if diffs else "需要每项主要工作的 difficulty"))
    n_other = len(data.get("other_works") or [])
    n_unpl = sum(1 for t in tasks if not t.get("plan") and t.get("status") == "已完成")
    out.append(("产出力", "工作数量", min(100, 15 * len(works) + 6 * n_other + 5 * n_unpl),
                "主要工作 %d 项 ×15，其他工作 %d 项 ×6，计划外完成 %d 项 ×5" % (len(works), n_other, n_unpl)))
    skills = (data.get("wall") or {}).get("new_skills") or []
    proj = stats.get("projects_with_2plus_sessions") if stats else None
    if proj is not None:
        out.append(("好奇心", "涉猎广度", min(100, 10 * proj + 10 * len(skills)),
                    "持续投入的项目 %d 个 ×10，新上手的技术 %d 项 ×10%s" % (proj, len(skills), "（%s）" % "、".join(skills) if skills else "")))
    else:
        out.append(("好奇心", "涉猎广度", min(100, 10 * len(skills)) if skills else None, "需要 stats.json 和 wall.new_skills"))
    imps = [a["impact"] for a in works if a.get("impact")]
    out.append(("影响力", "被别人用上", round(sum(imps) / len(imps) * 20) if imps else None,
                "主要工作影响 %s（满分 5）" % "、".join(map(str, imps)) if imps else "需要每项主要工作的 impact"))
    return out


def validate_top(data):
    for k in ("author", "semester", "period", "report_date", "works"):
        if not data.get(k):
            raise ValueError("report.json 缺少 %s" % k)
    date.fromisoformat(data["period"]["start"])
    date.fromisoformat(data["period"]["end"])
    date.fromisoformat(data["report_date"])
    n = len(data["works"])
    if n > 6:
        warn("主要工作有 %d 项，20 分钟里每项不到 3 分钟，考虑把次要的移到「其他工作」（工作量统计里照样有）" % n)


def build(data, base):
    validate_top(data)
    author, sem = data["author"], data["semester"]
    p0, p1 = data["period"]["start"], data["period"]["end"]
    minutes = float(data.get("minutes") or 20)
    tp = {"opening": 1.5, "workload": 1.5, "others": 1.5, "gantt": 2.5, "next": 2.0, "wall": 1.0, "closing": 0.0}
    tp.update(data.get("time_plan") or {})
    theme = data.get("theme") or "paper"
    if theme not in THEMES:
        raise ValueError("theme 只能是：%s" % "、".join("%s（%s）" % kv for kv in THEMES.items()))

    work_slides, index = build_works(data, base)
    workload_slides = build_workload(data)
    other_slides = build_others(data)
    gantt_slides, gstats = build_gantt(data)
    next_slides = build_next(data)
    wall_slides = build_wall(data)

    # time plan
    sec_min = {"opening": tp["opening"], "workload": tp["workload"]}
    fixed = tp["opening"] + tp["workload"] + (tp["others"] if other_slides else 0) + (tp["gantt"] if gantt_slides else 0) + (tp["next"] if next_slides else 0) + (tp["wall"] if wall_slides else 0)
    given = sum(float(a.get("minutes") or 0) for a in data["works"])
    free = [a for a in data["works"] if not a.get("minutes")]
    left = max(0.0, minutes - fixed - given)
    for k, a in enumerate(data["works"], 1):
        sec_min["work%d" % k] = float(a.get("minutes") or (left / len(free) if free else 0))
    if other_slides:
        sec_min["others"] = tp["others"]
    if gantt_slides:
        sec_min["gantt"] = tp["gantt"]
    if next_slides:
        sec_min["next"] = tp["next"]
    if wall_slides:
        sec_min["wall"] = tp["wall"]
    sec_min["closing"] = tp.get("closing", 0)
    planned_total = sum(sec_min.values())
    if abs(planned_total - minutes) > 0.5:
        warn("时间分配合计 %.1f 分钟，和汇报时长 %.0f 分钟不一致" % (planned_total, minutes))

    # cover + overview
    sections = [("overview", "学期概览", tp["opening"])]
    sections.append(("workload", "工作量统计", tp["workload"]))
    sections.append(("work1", "主要工作（%d 项）" % len(index), sum(sec_min["work%d" % k] for k in range(1, len(index) + 1))))
    if other_slides:
        sections.append(("others", "其他工作", sec_min["others"]))
    if gantt_slides:
        sections.append(("gantt", "甘特图对照", sec_min["gantt"]))
    if next_slides:
        sections.append(("next", "下学期计划", sec_min["next"]))
    if wall_slides:
        sections.append(("wall", "年度关键词", sec_min["wall"]))

    title = "%s %s 学期报" % (data["report_date"], author)
    cover_body = '<p class="period">%s　·　%s 至 %s　·　汇报 %d 分钟</p>' % (esc(sem), esc(p0), esc(p1), round(minutes))
    if data.get("summary"):
        cover_body += '<div class="field learn"><strong>一句话总结</strong>%s</div>' % rich(data["summary"])
    cover_body += '<div class="index" style="--rows:%d">%s</div>' % ((len(sections) + 1) // 2, "".join(
        '<button type="button" data-go="@%s"><i>%02d</i><span>%s</span><em>%s 分钟</em></button>' % (
            sec, n, esc(name), ("%.1f" % m).rstrip("0").rstrip(".")) for n, (sec, name, m) in enumerate(sections, 1)))
    cover = Slide("cover", "封面", "SEMESTER REPORT · " + sem, cover_body, "opening", notes=(data.get("notes") or {}).get("cover"))
    cover.h2 = title

    stat_tiles = [("%d" % len(index), "项主要工作")]
    if data.get("other_works"):
        stat_tiles.append(("%d" % len(data["other_works"]), "项其他工作"))
    if (data.get("workload") or {}).get("days"):
        stat_tiles.append(("%g 天" % data["workload"]["days"], "有记录的投入"))
        if not data["workload"].get("basis"):
            warn("workload.days 没有写 basis：这个数字怎么来的要能说清楚")
    if gstats and gstats["planned"]:
        stat_tiles.append(("%d / %d" % (gstats["planned_done"], gstats["planned"]), "甘特图计划任务完成"))
    if gstats and gstats["unplanned"]:
        stat_tiles.append(("%d" % gstats["unplanned"], "项计划外任务"))
    for h in data.get("highlights") or []:
        stat_tiles.append((h.get("value", ""), h.get("label", "")))
    if len(stat_tiles) > 6:
        warn("概览页数字超过 6 个，建议只留最重要的")
    ov = '<div class="stats" style="--n:%d">%s</div>' % (len(stat_tiles), "".join('<div class="stat"><b>%s</b><span>%s</span></div>' % (esc(v), esc(l)) for v, l in stat_tiles))
    ov += '<div class="index" style="--rows:%d">%s</div>' % ((len(index) + 1) // 2, "".join(
        '<button type="button" data-go="@work%d"><i>%02d</i><span>%s</span><em>%s 分钟</em></button>' % (
            k, k, esc(t), ("%.1f" % sec_min["work%d" % k]).rstrip("0").rstrip(".")) for k, (_, t, a) in enumerate(index, 1)))
    overview = Slide("cover", "学期概览", "学期概览", ov, "overview", notes=(data.get("notes") or {}).get("overview"))
    overview.h2 = "这学期干了什么"

    slides = [cover, overview] + workload_slides + work_slides + other_slides + gantt_slides + next_slides + wall_slides
    if data.get("closing") and not wall_slides:
        c = Slide("cover", "结束", "", '<p class="big">%s</p>' % esc(data["closing"]), "closing", cls="closing")
        c.h2 = ""
        slides.append(c)

    # due times: spread each section's minutes over its slides (cover + overview share "opening")
    groups = []
    for s in slides:
        g = "opening" if s.section in ("opening", "overview") else s.section
        if not groups or groups[-1][0] != g:
            groups.append((g, []))
        groups[-1][1].append(s)
    t = 0.0
    for g, members in groups:
        m = sec_min.get(g, 0.0)
        for j, s in enumerate(members):
            s.due = int(round(t + m * 60 * (j + 1) / len(members)))
        t += m * 60
    first_of = {}
    for n, s in enumerate(slides, 1):
        s.id = "s%d" % n
        first_of.setdefault(s.section, s.id)

    total = len(slides)
    out = []
    for n, s in enumerate(slides, 1):
        h2 = getattr(s, "h2", s.title)
        body = s.body
        for sec, sid in first_of.items():
            body = body.replace('data-go="@%s"' % sec, 'data-go="%s"' % sid)
        note = '<template class="note">%s</template>' % esc(s.notes) if s.notes else ""
        head = getattr(s, "head", None) or (('<div class="tag">%s</div>' % esc(s.tag) if s.tag else "") + ("<h2>%s</h2>" % esc(h2) if h2 else ""))
        out.append('<section class="slide%s" id="%s" data-layout="%s" data-title="%s" data-due="%d">%s%s<div class="content">%s</div><footer><span>%s　·　%s</span><span>%02d / %02d</span></footer></section>' % (
            " " + s.cls if s.cls else "", s.id, s.layout, esc(s.title), s.due, head, note,
            body, esc(author), esc(data["report_date"]), n, total))

    tpl = open(TEMPLATE, encoding="utf-8").read()
    has_notes = any(s.notes for s in slides)
    page = (tpl.replace("__TITLE__", esc(title)).replace("__THEME__", theme)
            .replace("__BRAND__", esc("%s　/　实验室学期报" % author))
            .replace("__PERIOD__", esc("%s — %s" % (p0, p1)))
            .replace("__NOTES_BUTTON__", '<button id="notesBtn" type="button" aria-pressed="false">讲稿</button>' if has_notes else "")
            .replace("__NOTES_KEY__", "N 讲稿" if has_notes else "")
            .replace("/*__CONFIG__*/null", json.dumps({"minutes": minutes}, ensure_ascii=False))
            .replace("<!--SLIDES-->", "\n".join(out)))
    return title, page, slides, sec_min


def main():
    ap = argparse.ArgumentParser(description="把作者确认过的 report.json 生成单文件学期报 HTML。")
    ap.add_argument("json", help="report.json 路径")
    ap.add_argument("--out-dir", help="保存目录（问过作者后传入）")
    ap.add_argument("--name", help="自定义文件名（默认 YYYY-MM-DD-姓名-学期报.html）")
    ap.add_argument("--check", action="store_true", help="只校验并打印分页和时间计划，不写文件")
    ap.add_argument("--suggest-radar", metavar="STATS_JSON", nargs="?", const="",
                    help="按固定公式算能力雷达的建议分（可传 scan 生成的 stats.json），不写文件")
    args = ap.parse_args()

    path = os.path.abspath(args.json)
    data = json.load(open(path, encoding="utf-8-sig"))
    if args.suggest_radar is not None:
        stats = json.load(open(args.suggest_radar, encoding="utf-8")) if args.suggest_radar else None
        print("能力雷达建议分（给作者确认；None 表示缺数据，需要和作者商量）：")
        rows = suggest_radar(data, stats)
        for name, sub, score, basis in rows:
            print("  %-4s（%s）%5s　依据：%s" % (name, sub, score, basis))
        print("\n可直接放进 wall.radar 的 JSON（作者确认后再用；缺数据的维度要先补分数）：")
        print(json.dumps([{"name": n, "sub": s, "score": sc, "basis": b} for n, s, sc, b in rows], ensure_ascii=False, indent=2))
        return
    try:
        title, page, slides, sec_min = build(data, os.path.dirname(path))
    except (ValueError, FileNotFoundError, KeyError) as e:
        sys.exit("无法生成：%s" % e)

    print("《%s》共 %d 页，计划 %.1f 分钟" % (title, len(slides), sum(sec_min.values())))
    for n, s in enumerate(slides, 1):
        fill = "" if s.fill is None else "　估计占满 %d%%" % round(s.fill * 100)
        print("  %02d  %s  [%s]  计划到 %d:%02d%s" % (n, s.title, s.layout, s.due // 60, s.due % 60, fill))
    for w in warnings:
        print("提醒：" + w)

    if args.check:
        return
    if not args.out_dir:
        sys.exit("请用 --out-dir 指定保存目录（先问作者）")
    os.makedirs(args.out_dir, exist_ok=True)
    name = args.name or "%s-%s-学期报.html" % (data["report_date"], data["author"])
    if not name.lower().endswith(".html"):
        name += ".html"
    target = os.path.join(args.out_dir, name)
    if os.path.exists(target):
        sys.exit("已存在同名文件，不覆盖：%s\n请和作者确认后用 --name 换一个文件名。" % target)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("已生成：%s（%.1f KB）" % (target, os.path.getsize(target) / 1024))


if __name__ == "__main__":
    main()
