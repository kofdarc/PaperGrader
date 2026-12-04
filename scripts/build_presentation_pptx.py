"""Build an editable PowerPoint copy of the final presentation from the same deck.json as the PDF.

    python scripts/build_presentation_pptx.py
    python scripts/build_presentation_pptx.py --deck docs/presentation/deck.json --notes docs/presentation/speaker_notes.md \
        --output docs/presentation/PaperRanker_final_presentation.pptx

The PDF (docs/presentation/PaperRanker_final_presentation.pdf) is built from deck.json with the john-slides skill
and stays the reference. This script mirrors its layouts on the same 960 x 540 pt page, in the same palette and
type sizes, with native PowerPoint text, tables and charts so every number can be edited, and puts each slide's
speaker notes (the "### Slide N." sections of speaker_notes.md) in the notes pane. It reads and writes local files
only, and refuses to overwrite the older instructor deck.

Fonts: the slides name Plus Jakarta Sans and Urbanist, as the PDF does. PowerPoint substitutes a default font on a
machine without them, which changes line breaks but no content.
"""
import argparse
import json
import re
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt

ROOT = Path(__file__).resolve().parent.parent
INSTRUCTOR_DECK = "PaperRanker_instructor_deck.pptx"
W, H, LEFT, RIGHT = 960, 540, 64, 896
TEXT, GRAY, LIGHT, RULE, RED, GREEN, BUFF = "1F2A25", "6E7571", "C9CDCA", "DDE0DE", "C55347", "648F7B", "FDC57E"
TITLE_FONT, BODY_FONT = "Plus Jakarta Sans", "Urbanist"
MARKUP = re.compile(r"(\*\*.+?\*\*|\{\{.+?\}\})")


def rgb(hex_colour):
    return RGBColor.from_string(hex_colour)


# ---------- text ----------

def runs(paragraph, text, size=18, colour=TEXT, font=BODY_FONT, bold=False):
    """Add text with the deck's inline markup: **bold** and {{accent}}."""
    for piece in MARKUP.split(text):
        if not piece:
            continue
        run = paragraph.add_run()
        strong, accent = piece.startswith("**"), piece.startswith("{{")
        run.text = piece[2:-2] if strong or accent else piece
        run.font.size, run.font.name = Pt(size), font
        run.font.bold = bold or strong
        run.font.color.rgb = rgb(RED if accent else colour)


def box(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    frame = shape.text_frame
    frame.word_wrap, frame.vertical_anchor = True, anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    return frame


def write(frame, blocks, size=18, colour=TEXT, font=BODY_FONT, bold=False, gap=10, align=PP_ALIGN.LEFT):
    """blocks: list of strings, one paragraph each."""
    for i, text in enumerate(blocks):
        paragraph = frame.paragraphs[0] if i == 0 and not frame.paragraphs[0].runs else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(gap)
        paragraph.line_spacing = 1.08
        runs(paragraph, text, size, colour, font, bold)


def bullets(frame, items, size=18):
    for i, text in enumerate(items):
        paragraph = frame.paragraphs[0] if i == 0 and not frame.paragraphs[0].runs else frame.add_paragraph()
        paragraph.space_after = Pt(10)
        runs(paragraph, "•  ", size, GRAY)
        runs(paragraph, text, size)


def block(frame, entry):
    """A text block object: heading, text, paragraphs, bullets."""
    if entry.get("heading"):
        write(frame, [entry["heading"]], bold=True, gap=6)
    if entry.get("text"):
        write(frame, [entry["text"]])
    if entry.get("paragraphs"):
        write(frame, entry["paragraphs"])
    if entry.get("bullets"):
        bullets(frame, entry["bullets"])


def title(slide, text):
    write(box(slide, LEFT, 46, RIGHT - LEFT, 80, MSO_ANCHOR.TOP), [text], 28, font=TITLE_FONT, bold=True, gap=0)


def footer(slide, spec, number):
    if spec.get("source"):
        write(box(slide, LEFT, 500, 700, 18), ["Source: " + spec["source"]], 12, GRAY, gap=0)
    if number:
        write(box(slide, RIGHT - 60, 498, 60, 18), [str(number)], 12, GRAY, gap=0, align=PP_ALIGN.RIGHT)


# ---------- tables ----------

def cell_border(cell, colour, width):
    """A bottom rule only, as in the PDF; other borders off."""
    properties = cell._tc.get_or_add_tcPr()
    for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        line = properties.find(qn(side))
        if line is not None:
            properties.remove(line)
    for position, side in enumerate(("a:lnL", "a:lnR", "a:lnT", "a:lnB")):  # borders come before the cell fill
        line = properties.makeelement(qn(side), {"w": str(int(Pt(width if side == "a:lnB" else 0)))})
        if side == "a:lnB":
            fill = line.makeelement(qn("a:solidFill"), {})
            fill.append(fill.makeelement(qn("a:srgbClr"), {"val": colour}))
            line.append(fill)
        else:
            line.append(line.makeelement(qn("a:noFill"), {}))
        properties.insert(position, line)


def table(slide, spec, x=LEFT, y=150, width=RIGHT - LEFT, row_height=39):
    columns, rows = spec["columns"], spec["rows"]
    widths = spec.get("widths") or [1 / len(columns)] * len(columns)
    align = spec.get("align") or ["left"] + ["right"] * (len(columns) - 1)
    highlight = spec.get("highlight_row")
    shape = slide.shapes.add_table(len(rows) + 1, len(columns), Pt(x), Pt(y), Pt(width), Pt(row_height * (len(rows) + 1)))
    grid = shape.table
    grid.first_row = grid.horz_banding = False
    shape._element.graphic.graphicData.tbl.tblPr.set("bandRow", "0")
    for j, share in enumerate(widths):
        grid.columns[j].width = Pt(width * share)
    for i in range(len(rows) + 1):
        grid.rows[i].height = Pt(row_height)
        for j in range(len(columns)):
            cell = grid.cell(i, j)
            cell.fill.background()
            cell.margin_left = cell.margin_right = Pt(0)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            text = columns[j] if i == 0 else rows[i - 1][j]
            colour = RED if i > 0 and highlight == i - 1 else TEXT
            frame = cell.text_frame
            frame.paragraphs[0].alignment = PP_ALIGN.RIGHT if align[j] == "right" else PP_ALIGN.LEFT
            runs(frame.paragraphs[0], text, 18, colour, bold=i == 0)
            cell_border(cell, GRAY if i == 0 else RULE, 0.9 if i == 0 else 0.5)
    return y + row_height * (len(rows) + 1)


# ---------- charts ----------

def number_format(fmt):
    decimals = fmt.get("decimals", 0)
    core = "0" + ("." + "0" * decimals if decimals else "")
    prefix = f'"{fmt["prefix"]}"' if fmt.get("prefix") else ""
    suffix = f'"{fmt["suffix"]}"' if fmt.get("suffix") else ""
    return prefix + core + suffix


def chart(slide, spec, x, y, w, h):
    kind = spec["type"]
    categories, series = list(spec["categories"]), [dict(s) for s in spec["series"]]
    highlight = spec.get("highlight")
    if kind == "bar":
        if spec.get("sort", True):
            order = sorted(range(len(categories)), key=lambda i: -series[0]["values"][i])
            categories = [categories[i] for i in order]
            series[0]["values"] = [series[0]["values"][i] for i in order]
        categories, series[0]["values"] = categories[::-1], series[0]["values"][::-1]  # largest at the top
    data = CategoryChartData()
    data.categories = categories
    for s in series:
        data.add_series(s["name"], s["values"])
    chart_type = XL_CHART_TYPE.BAR_CLUSTERED if kind == "bar" else XL_CHART_TYPE.COLUMN_CLUSTERED
    graphic = slide.shapes.add_chart(chart_type, Pt(x), Pt(y), Pt(w), Pt(h), data).chart
    graphic.font.name, graphic.font.size = BODY_FONT, Pt(12)
    graphic.font.color.rgb = rgb(TEXT)
    plot = graphic.plots[0]
    plot.gap_width, plot.overlap = (60, -8) if len(series) > 1 else (40, 0)
    value_axis, category_axis = graphic.value_axis, graphic.category_axis
    value_axis.visible = False
    value_axis.has_major_gridlines = False
    value_axis.minimum_scale = 0
    category_axis.has_major_gridlines = False
    category_axis.format.line.color.rgb = rgb(RULE)
    category_axis.tick_labels.font.size = Pt(12)
    fmt = number_format(spec.get("format", {}))
    if len(series) > 1:
        graphic.has_legend = True
        graphic.legend.position, graphic.legend.include_in_layout = XL_LEGEND_POSITION.TOP, False
        graphic.legend.font.size = Pt(12)
        support = iter([GREEN, BUFF, LIGHT])
        for s, plotted in zip(series, plot.series):
            colour = RED if s["name"] == highlight else next(support)
            plotted.format.fill.solid()
            plotted.format.fill.fore_color.rgb = rgb(colour)
            labels = plotted.data_labels
            labels.show_value, labels.number_format, labels.number_format_is_linked = True, fmt, False
            labels.position = XL_LABEL_POSITION.OUTSIDE_END
            labels.font.size = Pt(12)
            labels.font.color.rgb = rgb(RED if colour == RED else GRAY)
    else:
        graphic.has_legend = False
        plotted = plot.series[0]
        labels = plotted.data_labels
        labels.show_value, labels.number_format, labels.number_format_is_linked = True, fmt, False
        labels.position = XL_LABEL_POSITION.OUTSIDE_END
        labels.font.size = Pt(12)
        for i, name in enumerate(categories):
            point = plotted.points[i]
            point.format.fill.solid()
            point.format.fill.fore_color.rgb = rgb(RED if name == highlight else LIGHT)
            point.data_label.font.size = Pt(12)
            point.data_label.font.color.rgb = rgb(RED if name == highlight else GRAY)
    if spec.get("y_label"):
        label = slide.shapes.add_textbox(Pt(x - 100), Pt(y + h / 2 - 9), Pt(200), Pt(18))
        label.rotation = 270
        frame = label.text_frame
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        runs(frame.paragraphs[0], spec["y_label"], 12, GRAY)
        label.left = Pt(x - 100 + 9 - 2)


# ---------- layouts ----------

def layout_title(slide, s):
    write(box(slide, LEFT, 70, 700, 300, MSO_ANCHOR.BOTTOM), [s["title"]], 64, font=TITLE_FONT, bold=True, gap=0)
    if s.get("subtitle"):
        write(box(slide, LEFT, 386, 700, 24), [s["subtitle"]], 18, GRAY, gap=0)


def layout_statement(slide, s):
    write(box(slide, LEFT, 60, 760, 260, MSO_ANCHOR.BOTTOM), [s["title"]], 64, font=TITLE_FONT, bold=True, gap=0)
    if s.get("body"):
        write(box(slide, LEFT, 332, 560, 100), [s["body"]], 18, gap=0)


def layout_section(slide, s):
    write(box(slide, LEFT, 200, RIGHT - LEFT, 100, MSO_ANCHOR.MIDDLE), [s["title"]], 64, font=TITLE_FONT, bold=True,
          gap=0, align=PP_ALIGN.CENTER)


def layout_chart(slide, s):
    title(slide, s["title"])
    width = s.get("annotation_width", 250)
    chart(slide, s["chart"], LEFT + 20, 148, RIGHT - LEFT - width - 50, 340)
    frame = box(slide, RIGHT - width, 154, width, 320)
    if isinstance(s.get("annotation"), dict):
        block(frame, s["annotation"])
    elif s.get("annotation"):
        write(frame, [s["annotation"]])


def layout_table(slide, s):
    title(slide, s["title"])
    bottom = table(slide, s["table"])
    if s.get("note"):
        write(box(slide, LEFT, bottom + 14, 720, 60), [s["note"]])


def layout_text(slide, s):
    title(slide, s["title"])
    frame = box(slide, LEFT, 150, min(s.get("width", 760), RIGHT - LEFT), 330)
    block(frame, s)


def layout_two_column(slide, s):
    title(slide, s["title"])
    half = (RIGHT - LEFT - 48) / 2
    block(box(slide, LEFT, 150, half, 330), s["left"])
    block(box(slide, LEFT + half + 48, 150, half, 330), s["right"])


def layout_big_number(slide, s):
    title(slide, s["title"])
    write(box(slide, LEFT, 150, 360, 80), [s["number"]], 64, RED, TITLE_FONT, bold=True, gap=0)
    frame = box(slide, LEFT, 236, 360, 220)
    write(frame, [s["label"]])
    if s.get("body"):
        write(frame, [s["body"]], 18, GRAY)
    if s.get("table"):
        table(slide, s["table"], x=470, y=160, width=RIGHT - 470)


LAYOUTS = dict(title=layout_title, statement=layout_statement, section=layout_section, chart=layout_chart,
               table=layout_table, text=layout_text, two_column=layout_two_column, big_number=layout_big_number)


# ---------- notes ----------

def read_notes(path):
    """{slide number: notes text} from the '### Slide N.' sections of speaker_notes.md."""
    if not path or not Path(path).is_file():
        return {}
    text = Path(path).read_text(encoding="utf-8")
    notes = {}
    for match in re.finditer(r"^### Slide (\d+)\..*?\n(.*?)(?=^### |^## |\Z)", text, re.S | re.M):
        notes[int(match.group(1))] = re.sub(r"\n(?!\n)", " ", match.group(2).strip()).replace("**", "")
    return notes


def build(deck_path, notes_path, output):
    output = Path(output).resolve()
    if output.name == INSTRUCTOR_DECK:
        raise SystemExit(f"Refusing to overwrite {INSTRUCTOR_DECK}: it is a different, older deck.")
    deck = json.loads(Path(deck_path).read_text(encoding="utf-8"))
    notes = read_notes(notes_path)
    presentation = Presentation()
    presentation.slide_width, presentation.slide_height = Pt(W), Pt(H)
    blank = presentation.slide_layouts[6]
    for number, spec in enumerate(deck["slides"], 1):
        slide = presentation.slides.add_slide(blank)
        LAYOUTS[spec["layout"]](slide, spec)
        footer(slide, spec, None if spec["layout"] in ("title", "section") else number)
        if number in notes:
            slide.notes_slide.notes_text_frame.text = notes[number]
    presentation.core_properties.title = deck.get("title", "")
    presentation.core_properties.author = deck.get("author", "")
    output.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(output)
    return len(deck["slides"]), len(notes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deck", default=str(ROOT / "docs/presentation/deck.json"))
    parser.add_argument("--notes", default=str(ROOT / "docs/presentation/speaker_notes.md"))
    parser.add_argument("--output", default=str(ROOT / "docs/presentation/PaperRanker_final_presentation.pptx"))
    args = parser.parse_args()
    slides, notes = build(args.deck, args.notes, args.output)
    print(f"Wrote {args.output}: {slides} slides, speaker notes on {notes}.")


if __name__ == "__main__":
    main()
