#!/usr/bin/env python3
"""Build a 16:9 PDF slide deck from a JSON spec.

Usage:
    python3 build_deck.py deck.json -o /mnt/user-data/outputs/deck.pdf
    python3 build_deck.py deck.json -o out.pdf --theme my_theme.json --skip-lint

The spec format is documented in references/spec.md.
The build stops with a list of problems (text overflow, words too long for
their box, overlapping chart labels, rule violations from lint_deck.py)
instead of writing a broken deck.
"""
import argparse
import html
import json
import re
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from pypdf import PdfReader, PdfWriter, Transformation  # noqa: E402
from reportlab.lib.colors import HexColor  # noqa: E402
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT  # noqa: E402
from reportlab.lib.fonts import addMapping  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.utils import ImageReader  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.pdfgen import canvas as rl_canvas  # noqa: E402
from reportlab.platypus import Paragraph, Table, TableStyle  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"
sys.path.insert(0, str(Path(__file__).resolve().parent))


class SlideError(Exception):
    """A production slip that must be fixed before the deck ships."""


# --------------------------------------------------------------------------
# Theme, fonts, styles
# --------------------------------------------------------------------------

def load_theme(path=None):
    path = Path(path) if path else ASSETS / "theme.json"
    return json.loads(path.read_text())


def register_fonts(theme):
    fdir = ASSETS / "fonts"
    f = theme["fonts"]
    pdfmetrics.registerFont(TTFont("Title", str(fdir / f["title"])))
    pdfmetrics.registerFont(TTFont("Body", str(fdir / f["body"])))
    pdfmetrics.registerFont(TTFont("BodyBold", str(fdir / f["body_bold"])))
    for bold, italic in [(0, 0), (0, 1)]:
        addMapping("Body", bold, italic, "Body")
    for bold, italic in [(1, 0), (1, 1)]:
        addMapping("Body", bold, italic, "BodyBold")
    for bold in (0, 1):
        for italic in (0, 1):
            addMapping("Title", bold, italic, "Title")
    for path in [f["title"], f["body"], f["body_bold"]]:
        fm.fontManager.addfont(str(fdir / path))


def make_styles(theme):
    c, s, ld = theme["colors"], theme["sizes"], theme["leading"]

    def st(name, font, size, lead, color, align=TA_LEFT, **kw):
        return ParagraphStyle(
            name, fontName=font, fontSize=size, leading=lead,
            textColor=HexColor(color), alignment=align, splitLongWords=0, **kw)

    return {
        "display": st("display", "Title", s["display"], ld["display"], c["text"]),
        "display_center": st("display_center", "Title", s["display"], ld["display"], c["text"], TA_CENTER),
        "number": st("number", "Title", s["display"], ld["display"], c["accent"]),
        "title": st("title", "Title", s["title"], ld["title"], c["text"]),
        "body": st("body", "Body", s["body"], ld["body"], c["text"]),
        "body_gray": st("body_gray", "Body", s["body"], ld["body"], c["gray"]),
        "body_center": st("body_center", "Body", s["body"], ld["body"], c["gray"], TA_CENTER),
        "heading": st("heading", "BodyBold", s["body"], ld["body"], c["text"]),
        "quote": st("quote", "Body", s["title"], ld["title"] + 4, c["text"], TA_CENTER),
        "bullet": st("bullet", "Body", s["body"], ld["body"], c["text"],
                     leftIndent=22, bulletIndent=2, bulletFontName="Body",
                     bulletFontSize=s["body"], bulletColor=HexColor(c["gray"])),
        "small": st("small", "Body", s["small"], ld["small"], c["gray"]),
        "small_right": st("small_right", "Body", s["small"], ld["small"], c["gray"], TA_RIGHT),
        "cell": st("cell", "Body", s["body"], ld["body"], c["text"]),
        "cell_small": st("cell_small", "Body", s["small"], ld["small"], c["text"]),
    }


def markup(text, theme, allow_inline=True):
    """Escape text and convert **bold** and {{accent}} to reportlab markup."""
    s = html.escape(str(text), quote=False)
    if not allow_inline:
        return s.replace("**", "").replace("{{", "").replace("}}", "")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    accent = theme["colors"]["accent"]
    s = re.sub(r"\{\{(.+?)\}\}", lambda m: f'<font color="{accent}">{m.group(1)}</font>', s)
    return s


# --------------------------------------------------------------------------
# Drawing helpers
# --------------------------------------------------------------------------

class Ctx:
    def __init__(self, theme, styles, spec_dir, tmpdir):
        self.theme, self.styles = theme, styles
        self.spec_dir, self.tmpdir = spec_dir, tmpdir
        self.W, self.H = theme["page"]["width"], theme["page"]["height"]
        m = theme["margins"]
        self.L, self.R = m["left"], self.W - m["right"]
        self.CW = self.R - self.L
        self.TOP = self.H - m["top"]
        self.FOOTER_Y = m["bottom"] - 16
        self.BOTTOM = m["bottom"] + 14  # lowest y content may reach
        self.charts = []  # (page_index, pdf_path, x, y)
        self.page = 0


def para(ctx, text, style, width, where, allow_inline=True):
    p = Paragraph(markup(text, ctx.theme, allow_inline), ctx.styles[style] if isinstance(style, str) else style)
    if p.minWidth() > width + 0.5:
        raise SlideError(f"{where}: a single word is wider than its box ({p.minWidth():.0f}pt > {width:.0f}pt). Shorten it.")
    return p


def balanced_width(ctx, text, style, width, allow_inline=True):
    """Narrowest width that keeps the same number of lines, so the last line
    is not a lone orphan word. Used for titles, statements and quotes."""
    st = ctx.styles[style] if isinstance(style, str) else style
    mk = markup(text, ctx.theme, allow_inline)

    def nlines(w):
        p = Paragraph(mk, st)
        p.wrap(w, 10_000)
        return len(p.blPara.lines)

    n = nlines(width)
    if n <= 1:
        return width
    lo, hi = width * 0.55, width
    for _ in range(14):
        mid = (lo + hi) / 2
        if nlines(mid) > n:
            lo = mid
        else:
            hi = mid
    return min(width, hi + 2)


def draw_para(c, ctx, text, style, x, top, width, max_h, where, allow_inline=True, max_lines=None, balance=False):
    if balance:
        width = balanced_width(ctx, text, style, width, allow_inline)
    p = para(ctx, text, style, width, where, allow_inline)
    _, h = p.wrap(width, max_h)
    lines = len(p.blPara.lines)
    if max_lines and lines > max_lines:
        raise SlideError(f"{where}: wraps to {lines} lines (limit {max_lines}). Cut words.")
    if h > max_h + 0.5:
        raise SlideError(f"{where}: needs {h:.0f}pt of height but only {max_h:.0f}pt is free. Cut text or split the slide.")
    p.drawOn(c, x, top - h)
    return h


def measure(ctx, text, style, width, where):
    p = para(ctx, text, style, width, where)
    _, h = p.wrap(width, 10_000)
    return h


def draw_title(c, ctx, s, where):
    lim = ctx.theme["limits"]["title_max_lines"]
    h = draw_para(c, ctx, s["title"], "title", ctx.L, ctx.TOP, ctx.CW, 200, where + " title",
                  allow_inline=False, max_lines=lim, balance=True)
    return ctx.TOP - h - 30  # top of the content area


def draw_text_block(c, ctx, block, x, top, width, bottom, where):
    """block: {heading?, text? | paragraphs? | bullets?}. Returns used height."""
    y = top
    gap = 10
    if block.get("heading"):
        y -= draw_para(c, ctx, block["heading"], "heading", x, y, width, y - bottom, where + " heading") + 8
    paras = []
    if block.get("text"):
        paras.append(("body", block["text"], None))
    for t in block.get("paragraphs", []):
        paras.append(("body", t, None))
    for t in block.get("bullets", []):
        paras.append(("bullet", t, "\u2022"))
    for style, t, bullet in paras:
        p = para(ctx, t, style, width, where)
        if bullet:
            p = Paragraph(markup(t, ctx.theme), ctx.styles["bullet"], bulletText=bullet)
            if p.minWidth() > width:
                raise SlideError(f"{where}: a word in a bullet is wider than its box.")
        _, h = p.wrap(width, 10_000)
        if y - h < bottom - 0.5:
            raise SlideError(f"{where}: text runs past the bottom of the slide. Cut text or split the slide.")
        p.drawOn(c, x, y - h)
        y -= h + gap
    return top - y


def text_block_height(ctx, block, width, where):
    h = 0
    if block.get("heading"):
        h += measure(ctx, block["heading"], "heading", width, where) + 8
    items = [block["text"]] if block.get("text") else []
    items += block.get("paragraphs", [])
    for t in items:
        h += measure(ctx, t, "body", width, where) + 10
    for t in block.get("bullets", []):
        p = Paragraph(markup(t, ctx.theme), ctx.styles["bullet"], bulletText="\u2022")
        h += p.wrap(width, 10_000)[1] + 10
    return h


def draw_footer(c, ctx, s, page_no, show_number=True):
    if s.get("source"):
        draw_para(c, ctx, "Source: " + s["source"] if not s["source"].lower().startswith("source") else s["source"],
                  "small", ctx.L, ctx.FOOTER_Y + 14, ctx.CW - 60, 16, f"slide {page_no} source", max_lines=1)
    if show_number:
        p = Paragraph(str(page_no), ctx.styles["small_right"])
        p.wrap(50, 20)
        p.drawOn(c, ctx.R - 50, ctx.FOOTER_Y)


def make_table(ctx, t, width, where):
    compact = t.get("compact", False)
    cstyle = ctx.styles["cell_small" if compact else "cell"]
    cols = t["columns"]
    align = t.get("align") or (["left"] + ["right"] * (len(cols) - 1))
    amap = {"left": TA_LEFT, "right": TA_RIGHT, "center": TA_CENTER}
    hl = t.get("highlight_row")
    accent = ctx.theme["colors"]["accent"]

    def cell(v, j, header=False, highlight=False):
        stl = ParagraphStyle(f"c{j}{header}{highlight}", parent=cstyle, alignment=amap[align[j]],
                             fontName="BodyBold" if header else "Body",
                             textColor=HexColor(accent) if highlight else cstyle.textColor)
        return Paragraph(markup(v, ctx.theme, allow_inline=not header), stl)

    data = [[cell(v, j, header=True) for j, v in enumerate(cols)]]
    for i, row in enumerate(t["rows"]):
        if len(row) != len(cols):
            raise SlideError(f"{where}: table row {i + 1} has {len(row)} cells, header has {len(cols)}.")
        data.append([cell(v, j, highlight=(i == hl)) for j, v in enumerate(row)])
    widths = t.get("widths")
    col_w = [width * w for w in widths] if widths else None
    tbl = Table(data, colWidths=col_w, hAlign="LEFT")
    rule = HexColor(ctx.theme["colors"]["rule"])
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.9, HexColor(ctx.theme["colors"]["gray"])),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, rule),
        ("TOPPADDING", (0, 0), (-1, -1), 5 if compact else 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5 if compact else 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (-1, 0), (-1, -1), 0),
    ]))
    return tbl


def draw_table(c, ctx, t, x, top, width, bottom, where):
    tbl = make_table(ctx, t, width, where)
    w, h = tbl.wrap(width, top - bottom)
    if w > width + 1:
        raise SlideError(f"{where}: table is {w:.0f}pt wide, box is {width:.0f}pt. Fewer columns or shorter cells.")
    if h > top - bottom + 0.5:
        raise SlideError(f"{where}: table needs {h:.0f}pt, only {top - bottom:.0f}pt free. Fewer rows, compact: true, or split.")
    tbl.drawOn(c, x, top - h)
    return h


# --------------------------------------------------------------------------
# Charts (matplotlib -> vector PDF, merged onto the slide afterwards)
# --------------------------------------------------------------------------

def setup_matplotlib(theme):
    c = theme["colors"]
    fam = theme["font_families_for_charts"]
    rc = plt.rcParams
    rc.update({
        "font.family": fam["body"], "font.size": theme["sizes"]["small"],
        "pdf.fonttype": 42, "text.color": c["text"], "axes.labelcolor": c["gray"],
        "xtick.color": c["gray"], "ytick.color": c["gray"],
        "xtick.labelcolor": c["text"], "ytick.labelcolor": c["text"],
        "axes.edgecolor": c["rule"], "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "xtick.major.size": 0, "ytick.major.size": 0,
        "xtick.major.pad": 6, "ytick.major.pad": 6, "axes.facecolor": "none",
        "figure.facecolor": "none", "legend.frameon": False,
        "legend.fontsize": theme["sizes"]["small"],
    })


def fmt(v, spec):
    f = spec.get("format", {})
    d = f.get("decimals", 0 if float(v).is_integer() else 1)
    return f"{f.get('prefix', '')}{v:,.{d}f}{f.get('suffix', '')}"


def resolve_highlight(h, names):
    if h is None:
        return set()
    hs = h if isinstance(h, list) else [h]
    out = set()
    for x in hs:
        if isinstance(x, int):
            out.add(x)
        elif x in names:
            out.add(names.index(x))
        else:
            raise SlideError(f'chart highlight "{x}" does not match any of: {", ".join(map(str, names))}')
    return out


def series_colors(theme, n, highlight, mode):
    c = theme["colors"]
    others = [c["support_1"], c["support_2"], c["gray_light"], c["gray"]] if mode == "categorical" else [c["gray_light"]] * 8
    out, k = [], 0
    for i in range(n):
        if i in highlight:
            out.append(c["accent"])
        else:
            out.append(others[k % len(others)])
            k += 1
    return out


def check_chart_text(fig, where):
    fig.canvas.draw()
    for a in fig.axes:  # ticks outside the axis range are never drawn; ignore them
        for axis in (a.xaxis, a.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks():
                if not (lo - 1e-9 <= tick.get_loc() <= hi + 1e-9):
                    tick.label1.set_visible(False)
                    tick.label2.set_visible(False)
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    boxes = []
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        bb = t.get_window_extent(r)
        if bb.width < 1:
            continue
        boxes.append((t.get_text().replace("\n", " "), bb))
    issues = []
    for txt, bb in boxes:
        if bb.x0 < -1 or bb.y0 < -1 or bb.x1 > W + 1 or bb.y1 > H + 1:
            issues.append(f'{where}: chart label "{txt}" runs outside the chart area')
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if a.x0 + 1 < b.x1 and b.x0 + 1 < a.x1 and a.y0 + 1 < b.y1 and b.y0 + 1 < a.y1:
                issues.append(f'{where}: chart labels overlap: "{boxes[i][0]}" and "{boxes[j][0]}"')
    if issues:
        raise SlideError("; ".join(issues[:4]))


def cap_thickness(ax, n, length_pt, horizontal, max_unit_pt):
    """Keep bars from turning into slabs when there are only a few categories."""
    units = max(n, length_pt / max_unit_pt)
    if horizontal:
        ax.set_ylim(units - 0.5, -0.5)  # bars stay at the top, in order
    else:
        pad = (units - n) / 2
        ax.set_xlim(-0.5 - pad, n - 0.5 + pad)


def make_chart(ctx, spec, w, h, where):
    theme = ctx.theme
    c = theme["colors"]
    small = theme["sizes"]["small"]
    kind = spec["type"]
    cats = [str(x) for x in spec.get("categories", [])]
    series = spec["series"]
    for sr in series:
        if any(v is None or isinstance(v, str) for v in sr["values"]):
            raise SlideError(f"{where}: chart values must be numbers. Put [DATA NEEDED: ...] in slide text instead.")
        if cats and len(sr["values"]) != len(cats):
            raise SlideError(f'{where}: series "{sr.get("name", "")}" has {len(sr["values"])} values for {len(cats)} categories.')
    mode = spec.get("colors", "focus")

    fig = plt.figure(figsize=(w / 72, h / 72), layout="constrained")
    fig.get_layout_engine().set(w_pad=2 / 72, h_pad=2 / 72, wspace=0, hspace=0)
    ax = fig.add_subplot()

    if kind in ("bar", "column"):
        vals = list(series[0]["values"])
        hl = resolve_highlight(spec.get("highlight"), cats)
        order = list(range(len(vals)))
        if spec.get("sort", kind == "bar"):
            order.sort(key=lambda i: vals[i], reverse=True)
        cats_o = [cats[i] for i in order]
        vals_o = [vals[i] for i in order]
        hl_o = {order.index(i) for i in hl}
        cols = series_colors(theme, len(vals_o), hl_o, mode if mode == "categorical" else "focus")
        vmax = max(max(vals_o), 0)
        vmin = min(min(vals_o), 0)
        span = (vmax - vmin) or 1
        pos = range(len(vals_o))
        if kind == "bar":
            ax.barh(list(pos), vals_o, color=cols, height=0.62)
            cap_thickness(ax, len(vals_o), h * 0.9, True, 64)
            ax.set_yticks(list(pos), labels=cats_o)
            ax.set_xticks([])
            ax.spines["bottom"].set_visible(False)
            ax.set_xlim(vmin - (0.12 * span if vmin < 0 else 0), vmax + 0.16 * span)
            for i, v in enumerate(vals_o):
                ax.text(v + (0.015 * span if v >= 0 else -0.015 * span), i, fmt(v, spec),
                        va="center", ha="left" if v >= 0 else "right",
                        color=c["accent"] if i in hl_o else c["gray"])
            for i, lab in enumerate(ax.get_yticklabels()):
                if i in hl_o:
                    lab.set_color(c["accent"])
        else:
            ax.bar(list(pos), vals_o, color=cols, width=0.62)
            cap_thickness(ax, len(vals_o), w * 0.9, False, 130)
            ax.set_xticks(list(pos), labels=cats_o)
            ax.set_yticks([])
            ax.set_ylim(vmin - (0.1 * span if vmin < 0 else 0), vmax + 0.14 * span)
            for i, v in enumerate(vals_o):
                ax.text(i, v + (0.02 * span if v >= 0 else -0.02 * span), fmt(v, spec),
                        ha="center", va="bottom" if v >= 0 else "top",
                        color=c["accent"] if i in hl_o else c["gray"])
            for i, lab in enumerate(ax.get_xticklabels()):
                if i in hl_o:
                    lab.set_color(c["accent"])
            if vmin < 0:
                ax.axhline(0, color=c["rule"], lw=0.8)

    elif kind == "line":
        names = [sr.get("name", f"Series {i + 1}") for i, sr in enumerate(series)]
        hl = resolve_highlight(spec.get("highlight"), names) if len(series) > 1 else {0}
        cols = series_colors(theme, len(series), hl, mode)
        x = list(range(len(cats)))
        order = [i for i in range(len(series)) if i not in hl] + sorted(hl)
        for i in order:
            sr = series[i]
            ax.plot(x, sr["values"], color=cols[i], lw=2.6 if i in hl else 1.8, solid_capstyle="round", zorder=3 if i in hl else 2)
            if len(series) > 1 or spec.get("end_labels", True):
                label = f'{names[i]}  {fmt(sr["values"][-1], spec)}' if len(series) > 1 else fmt(sr["values"][-1], spec)
                ax.text(x[-1] + 0.12, sr["values"][-1], label, va="center", ha="left", color=cols[i] if i in hl else c["gray"])
        ax.set_xticks(x, labels=cats)
        ax.yaxis.grid(True, color=c["rule"], lw=0.6)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fmt(v, spec)))
        ax.tick_params(axis="y", labelcolor=c["gray"])
        ax.set_xlim(-0.2, len(cats) - 1 + max(0.6, 0.12 * len(cats) + spec.get("label_room", 0.9)))
        if "y_min" in spec or "y_max" in spec:
            ax.set_ylim(spec.get("y_min"), spec.get("y_max"))
        pt = spec.get("highlight_point")
        if pt:
            si = names.index(pt["series"]) if "series" in pt else 0
            yv = series[si]["values"][pt["index"]]
            ax.scatter([pt["index"]], [yv], s=42, color=c["accent"], zorder=4)
            if pt.get("label"):
                ax.annotate(pt["label"], (pt["index"], yv), xytext=tuple(pt.get("offset", (10, 10))),
                            textcoords="offset points", ha="left", va="bottom", color=c["accent"],
                            bbox={"boxstyle": "square,pad=0.15", "fc": c["background"], "ec": "none"}, zorder=5)

    elif kind in ("pie", "donut"):
        vals = list(series[0]["values"])
        if len(vals) > theme["limits"]["max_pie_slices"]:
            raise SlideError(f'{where}: pie has {len(vals)} slices. Keep it to {theme["limits"]["max_pie_slices"]}: group the small ones into "Other", or use a bar chart.')
        if min(vals) < 0:
            raise SlideError(f"{where}: pie values cannot be negative.")
        hl = resolve_highlight(spec.get("highlight"), cats)
        first = min(hl) if hl else 0
        idx = list(range(first, len(vals))) + list(range(0, first))
        vals_o = [vals[i] for i in idx]
        cats_o = [cats[i] for i in idx]
        hl_o = {idx.index(i) for i in hl}
        cols = series_colors(theme, len(vals_o), hl_o, mode)
        total = sum(vals_o)
        start = 90 + (360 * vals_o[0] / total) / 2 if hl_o == {0} else 90
        wp = {"edgecolor": "white", "linewidth": 2.5}
        if kind == "donut":
            wp["width"] = 0.36
        wedges, _ = ax.pie(vals_o, colors=cols, startangle=start, counterclock=False, wedgeprops=wp)
        import math
        show = spec.get("show", "percent")
        for i, wdg in enumerate(wedges):
            ang = math.radians((wdg.theta1 + wdg.theta2) / 2)
            xx, yy = 1.14 * math.cos(ang), 1.14 * math.sin(ang)
            val = f"{100 * vals_o[i] / total:.0f}%" if show == "percent" else fmt(vals_o[i], spec)
            ax.text(xx, yy, f"{cats_o[i]}\n{val}", ha="left" if xx >= 0 else "right",
                    va="center", color=c["accent"] if i in hl_o else c["text"], linespacing=1.3)
        if kind == "donut" and spec.get("center_label"):
            ax.text(0, 0.06 if spec.get("center_sub") else 0, spec["center_label"], ha="center", va="center",
                    fontfamily=theme["font_families_for_charts"]["title"], fontweight="bold",
                    fontsize=theme["sizes"]["title"], color=c["accent"])
            if spec.get("center_sub"):
                ax.text(0, -0.2, spec["center_sub"], ha="center", va="center", color=c["gray"])
        ax.set_aspect("equal")
        lim = spec.get("label_room", 1.75)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-1.3, 1.3)
        ax.axis("off")

    elif kind in ("stacked_column", "grouped_column", "stacked_bar"):
        import numpy as np
        names = [sr.get("name", f"Series {i + 1}") for i, sr in enumerate(series)]
        hl = resolve_highlight(spec.get("highlight"), names)
        cols = series_colors(theme, len(series), hl, spec.get("colors", "categorical"))
        x = np.arange(len(cats))
        horiz = kind == "stacked_bar"
        if kind in ("stacked_column", "stacked_bar"):
            base = np.zeros(len(cats))
            totals = np.sum([np.array(sr["values"], dtype=float) for sr in series], axis=0)
            dark_fill = {c["accent"], c["support_1"], c["gray"]}
            for i, sr in enumerate(series):
                v = np.array(sr["values"], dtype=float)
                if horiz:
                    ax.barh(x, v, left=base, color=cols[i], height=0.6, label=names[i], edgecolor="white", linewidth=1)
                else:
                    ax.bar(x, v, bottom=base, color=cols[i], width=0.6, label=names[i], edgecolor="white", linewidth=1)
                if spec.get("segment_labels", True):
                    for k, val in enumerate(v):
                        if val >= 0.09 * totals.max():  # only where the label fits
                            mid = base[k] + val / 2
                            ax.text(mid if horiz else k, k if horiz else mid, fmt(val, spec), ha="center", va="center",
                                    color="white" if cols[i] in dark_fill else c["text"])
                base += v
            if spec.get("totals", True):
                for k, tot in enumerate(base):
                    if horiz:
                        ax.text(tot + base.max() * 0.015, k, fmt(tot, spec), va="center", ha="left", color=c["gray"])
                    else:
                        ax.text(k, tot + base.max() * 0.02, fmt(tot, spec), ha="center", va="bottom", color=c["gray"])
            cap_thickness(ax, len(cats), (h if horiz else w) * 0.9, horiz, 80 if horiz else 140)
            if horiz:
                ax.set_yticks(x, labels=cats)
                ax.set_xticks([])
                ax.spines["bottom"].set_visible(False)
                ax.set_xlim(0, base.max() * 1.15)
            else:
                ax.set_ylim(0, base.max() * 1.14)
        else:
            n = len(series)
            bw = 0.8 / n
            vmax = max(max(sr["values"]) for sr in series)
            for i, sr in enumerate(series):
                xs = x - 0.4 + bw * (i + 0.5)
                ax.bar(xs, sr["values"], width=bw * 0.92, color=cols[i], label=names[i])
                if spec.get("value_labels", len(cats) * n <= 16):
                    for xx, v in zip(xs, sr["values"]):
                        ax.text(xx, v + vmax * 0.02, fmt(v, spec), ha="center", va="bottom",
                                color=c["accent"] if i in hl else c["gray"])
            ax.set_ylim(0, vmax * 1.15)
            cap_thickness(ax, len(cats), w * 0.9, False, 90 * n)
        if not horiz:
            ax.set_xticks(x, labels=cats)
            ax.set_yticks([])
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(series), handlelength=0.9,
                  handleheight=0.9, borderaxespad=0, columnspacing=1.6, labelcolor=c["text"])
    else:
        raise SlideError(f'{where}: unknown chart type "{kind}". Use bar, column, line, pie, donut, stacked_column, stacked_bar or grouped_column.')

    if spec.get("y_label") and kind not in ("pie", "donut"):
        ax.set_ylabel(spec["y_label"], fontsize=small)
    if spec.get("x_label") and kind not in ("pie", "donut"):
        ax.set_xlabel(spec["x_label"], fontsize=small)

    check_chart_text(fig, where)
    path = Path(ctx.tmpdir) / f"chart_{ctx.page}_{len(ctx.charts)}.pdf"
    fig.savefig(path, format="pdf", transparent=True)
    plt.close(fig)
    return path


def place_chart(c, ctx, spec, x, y_bottom, w, h, where):
    if h < 120 or w < 200:
        raise SlideError(f"{where}: only {w:.0f}x{h:.0f}pt left for the chart. Shorten the title or annotation.")
    path = make_chart(ctx, spec, w, h, where)
    ctx.charts.append((ctx.page, path, x, y_bottom))


# --------------------------------------------------------------------------
# Layouts
# --------------------------------------------------------------------------

def L_title(c, ctx, s, where):
    width = balanced_width(ctx, s["title"], "display", ctx.CW * 0.86, False)
    lim = ctx.theme["limits"]["display_max_lines"]
    p = para(ctx, s["title"], "display", width, where + " title", allow_inline=False)
    _, h = p.wrap(width, 1000)
    if len(p.blPara.lines) > lim:
        raise SlideError(f"{where}: title slide title wraps to {len(p.blPara.lines)} lines (limit {lim}).")
    sub_w = ctx.CW * 0.86
    sub_h = measure(ctx, s["subtitle"], "body_gray", sub_w, where) + 18 if s.get("subtitle") else 0
    top = ctx.H / 2 + (h + sub_h) / 2 + 24
    p.drawOn(c, ctx.L, top - h)
    if s.get("subtitle"):
        draw_para(c, ctx, s["subtitle"], "body_gray", ctx.L, top - h - 22, sub_w, 60, where + " subtitle", max_lines=1)


def L_section(c, ctx, s, where):
    width = balanced_width(ctx, s["title"], "display_center", ctx.CW * 0.8, False)
    p = para(ctx, s["title"], "display_center", width, where + " title", allow_inline=False)
    _, h = p.wrap(width, 1000)
    if len(p.blPara.lines) > 3:
        raise SlideError(f"{where}: section title is {len(p.blPara.lines)} lines. Keep section breaks short.")
    p.drawOn(c, ctx.L + (ctx.CW - width) / 2, ctx.H / 2 + h / 2 - 6)


def L_statement(c, ctx, s, where):
    width = balanced_width(ctx, s["title"], "display", ctx.CW * 0.9, False)
    lim = ctx.theme["limits"]["display_max_lines"]
    p = para(ctx, s["title"], "display", width, where + " title", allow_inline=False)
    _, h = p.wrap(width, 1000)
    if len(p.blPara.lines) > lim:
        raise SlideError(f"{where}: statement wraps to {len(p.blPara.lines)} lines (limit {lim}). Say it in fewer words.")
    body_h = measure(ctx, s["body"], "body", ctx.CW * 0.7, where) + 26 if s.get("body") else 0
    top = min(ctx.TOP, ctx.H / 2 + (h + body_h) / 2 + 20)
    p.drawOn(c, ctx.L, top - h)
    if s.get("body"):
        draw_para(c, ctx, s["body"], "body", ctx.L, top - h - 26, ctx.CW * 0.7, top - h - 26 - ctx.BOTTOM, where + " body")


def L_big_number(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    side = s.get("table") or s.get("side")
    left_w = ctx.CW * 0.42 if side else ctx.CW * 0.7
    avail = top - ctx.BOTTOM
    block_h = measure(ctx, s["number"], "number", left_w, where)
    if s.get("label"):
        block_h += 6 + measure(ctx, s["label"], "body", left_w, where)
    if s.get("body"):
        block_h += 18 + measure(ctx, s["body"], "body_gray", left_w, where)
    if block_h > avail:
        raise SlideError(f"{where}: number block needs {block_h:.0f}pt, {avail:.0f}pt free.")
    y = top if side else top - max(0, (avail - block_h) / 2 - 10)
    y -= draw_para(c, ctx, s["number"], "number", ctx.L, y, left_w, avail, where + " number", allow_inline=False, max_lines=1)
    if s.get("label"):
        y -= 6
        y -= draw_para(c, ctx, s["label"], "body", ctx.L, y, left_w, y - ctx.BOTTOM, where + " label")
    if s.get("body"):
        y -= 18
        draw_para(c, ctx, s["body"], "body_gray", ctx.L, y, left_w, y - ctx.BOTTOM, where + " body")
    if side:
        x = ctx.L + left_w + 56
        w = ctx.R - x
        if s.get("table"):
            draw_table(c, ctx, s["table"], x, top, w, ctx.BOTTOM, where + " table")
        else:
            draw_text_block(c, ctx, s["side"], x, top, w, ctx.BOTTOM, where + " side text")


def L_chart(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    bottom = ctx.BOTTOM + (8 if s.get("source") else 0)
    ann = s.get("annotation")
    side = s.get("annotation_side", "right")
    if ann and side in ("right", "left"):
        aw = s.get("annotation_width", 250)
        cw = ctx.CW - aw - 40
        cx = ctx.L if side == "right" else ctx.L + aw + 40
        ax_ = ctx.L + cw + 40 if side == "right" else ctx.L
        ann_block = ann if isinstance(ann, dict) else {"text": ann}
        draw_text_block(c, ctx, ann_block, ax_, top - 4, aw, bottom, where + " annotation")
        place_chart(c, ctx, s["chart"], cx, bottom, cw, top - bottom, where)
    elif ann and side == "below":
        ah = measure(ctx, ann, "body", ctx.CW, where)
        draw_para(c, ctx, ann, "body", ctx.L, bottom + ah, ctx.CW, ah + 1, where + " annotation")
        place_chart(c, ctx, s["chart"], ctx.L, bottom + ah + 18, ctx.CW, top - bottom - ah - 18, where)
    else:
        place_chart(c, ctx, s["chart"], ctx.L, bottom, ctx.CW, top - bottom, where)


def L_table(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    bottom = ctx.BOTTOM + (8 if s.get("source") else 0)
    width = s["table"].get("width_fraction", 1.0) * ctx.CW
    note_h = measure(ctx, s["note"], "body", ctx.CW, where) + 20 if s.get("note") else 0
    h = draw_table(c, ctx, s["table"], ctx.L, top, width, bottom + note_h, where + " table")
    if s.get("note"):
        draw_para(c, ctx, s["note"], "body", ctx.L, top - h - 20, ctx.CW * 0.8, top - h - 20 - bottom, where + " note")


def L_text(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    width = min(ctx.CW, s.get("width", 760))
    draw_text_block(c, ctx, s, ctx.L, top, width, ctx.BOTTOM + (8 if s.get("source") else 0), where)


def L_two_column(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    gap = 64
    w = (ctx.CW - gap) / 2
    bottom = ctx.BOTTOM + (8 if s.get("source") else 0)
    hl = draw_text_block(c, ctx, s["left"], ctx.L, top, w, bottom, where + " left column")
    hr = draw_text_block(c, ctx, s["right"], ctx.L + w + gap, top, w, bottom, where + " right column")
    if s.get("rule"):
        c.setStrokeColor(HexColor(ctx.theme["colors"]["rule"]))
        c.setLineWidth(0.75)
        x = ctx.L + w + gap / 2
        c.line(x, top, x, top - max(hl, hr))


def L_quote(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    width = balanced_width(ctx, "\u201c" + s["quote"] + "\u201d", "quote", ctx.CW * 0.78)
    x = ctx.L + (ctx.CW - width) / 2
    qh = measure(ctx, "\u201c" + s["quote"] + "\u201d", "quote", width, where)
    ah = measure(ctx, s["attribution"], "body_center", width, where) + 18 if s.get("attribution") else 0
    avail = top - ctx.BOTTOM
    if qh + ah > avail:
        raise SlideError(f"{where}: quote is too long for the slide. Shorten it.")
    y = top - (avail - qh - ah) / 2
    y -= draw_para(c, ctx, "\u201c" + s["quote"] + "\u201d", "quote", x, y, width, avail, where + " quote")
    if s.get("attribution"):
        draw_para(c, ctx, s["attribution"], "body_center", x, y - 18, width, 60, where + " attribution")


def L_image(c, ctx, s, where):
    top = draw_title(c, ctx, s, where)
    path = Path(s["image"])
    if not path.is_absolute():
        path = ctx.spec_dir / path
    if not path.exists():
        raise SlideError(f"{where}: image not found: {path}")
    bottom = ctx.BOTTOM + (8 if s.get("source") else 0)
    cap_w = 260 if s.get("caption") else 0
    w = ctx.CW - (cap_w + 40 if cap_w else 0)
    h = top - bottom
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    c.drawImage(img, ctx.L, top - dh, dw, dh, mask="auto")
    if s.get("caption"):
        draw_para(c, ctx, s["caption"], "body", ctx.L + dw + 40, top - 4, ctx.CW - dw - 40, h, where + " caption")


LAYOUTS = {
    "title": L_title, "section": L_section, "statement": L_statement,
    "big_number": L_big_number, "chart": L_chart, "table": L_table,
    "text": L_text, "two_column": L_two_column, "quote": L_quote, "image": L_image,
}


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

def collect_placeholders(obj, out):
    if isinstance(obj, str):
        out.extend(re.findall(r"\[DATA NEEDED:[^\]]*\]", obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_placeholders(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect_placeholders(v, out)
    return out


def build(spec_path, out_path, theme_path=None, skip_lint=False):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text())
    theme = load_theme(theme_path)

    if not skip_lint:
        import lint_deck
        errors, warnings = lint_deck.lint(spec, theme)
        for w in warnings:
            print("WARN  ", w)
        if errors:
            for e in errors:
                print("ERROR ", e)
            print(f"\nLint found {len(errors)} rule violation(s). Fix the spec and rebuild.")
            return 1

    register_fonts(theme)
    setup_matplotlib(theme)
    styles = make_styles(theme)
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        ctx = Ctx(theme, styles, spec_path.parent, tmp)
        base = Path(tmp) / "base.pdf"
        c = rl_canvas.Canvas(str(base), pagesize=(ctx.W, ctx.H))
        c.setTitle(spec.get("title", spec["slides"][0].get("title", "Deck")))
        c.setAuthor(spec.get("author", ""))
        for i, s in enumerate(spec["slides"]):
            ctx.page = i
            where = f"slide {i + 1} ({s.get('layout', '?')})"
            c.setFillColor(HexColor(theme["colors"]["background"]))
            c.rect(0, 0, ctx.W, ctx.H, stroke=0, fill=1)
            layout = s.get("layout")
            try:
                if layout not in LAYOUTS:
                    raise SlideError(f'{where}: unknown layout "{layout}". Use one of: {", ".join(LAYOUTS)}')
                LAYOUTS[layout](c, ctx, s, where)
                draw_footer(c, ctx, s, i + 1, show_number=layout not in ("title", "section"))
            except SlideError as e:
                errors.append(str(e))
            except KeyError as e:
                errors.append(f"{where}: missing field {e}")
            c.showPage()
        c.save()
        if errors:
            for e in errors:
                print("ERROR ", e)
            print(f"\n{len(errors)} production slip(s). Nothing was written. Fix the spec and rebuild.")
            return 1

        reader = PdfReader(str(base))
        writer = PdfWriter()
        for idx, page in enumerate(reader.pages):
            for (pi, path, x, y) in ctx.charts:
                if pi == idx:
                    chart_page = PdfReader(str(path)).pages[0]
                    page.merge_transformed_page(chart_page, Transformation().translate(tx=x, ty=y))
            writer.add_page(page)
        writer.add_metadata({"/Title": spec.get("title", "Deck")})
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "wb") as f:
            writer.write(f)

    print(f"Built {out_path} ({len(spec['slides'])} slides)\n")
    print("Storyline:")
    for i, s in enumerate(spec["slides"], 1):
        print(f"  {i:>2}. {s.get('title', '')}")
    ph = collect_placeholders(spec, [])
    if ph:
        print("\nUnfilled placeholders (tell the user):")
        for p in ph:
            print("  -", p)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--theme")
    ap.add_argument("--skip-lint", action="store_true")
    a = ap.parse_args()
    sys.exit(build(a.spec, a.out, a.theme, a.skip_lint))


if __name__ == "__main__":
    main()
