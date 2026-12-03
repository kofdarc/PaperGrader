#!/usr/bin/env python3
"""Check a deck spec against the writing and structure rules before building.

Usage: python3 lint_deck.py deck.json
Exit code 1 if there are errors. build_deck.py runs this automatically.

This catches what text can catch. It cannot judge whether a title is a real
takeaway or whether the storyline holds; Claude still audits that by eye.
"""
import json
import re
import sys
from pathlib import Path

BANNED_WORDS = [
    r"unlock\w*", r"elevat\w*", r"delv\w*", r"dive in", r"diving in", r"deep dive", r"leverag\w*",
    r"empower\w*", r"harness\w*", r"seamless\w*", r"robust\w*", r"game[- ]chang\w*",
    r"cutting[- ]edge", r"transformative\w*", r"synerg\w*", r"journey\w*",
]
BANNED_PHRASES = [
    r"pivotal", r"a testament to", r"testament to", r"plays? a (crucial|key|vital|pivotal) role",
    r"marks? a shift", r"broader trend", r"\bnot just\b", r"\bnot only\b", r"experts (say|agree|believe)",
    r"studies (show|suggest)", r"research (shows|suggests)", r"many believe", r"it is widely",
    r"key takeaways?", r"\bso what\b", r"bottom line", r"future prospects", r"in today'?s",
    r"landscape", r"ever[- ]evolving", r"navigat(e|ing) the",
]
LABEL_TITLES = {
    "overview", "agenda", "key insights", "insights", "summary", "executive summary", "introduction",
    "conclusion", "conclusions", "next steps", "background", "results", "findings", "key findings",
    "thank you", "thanks", "questions", "q&a", "appendix", "recommendations", "context", "the problem",
    "the solution", "our approach", "approach", "market overview", "data", "analysis",
}
PLACEHOLDERS = [r"click to add", r"lorem ipsum", r"\bxxx+\b", r"\bseries \d\b", r"\[detail\]",
                r"\btbd\b", r"\btk\b", r"\[insert", r"\[placeholder", r"your text here"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\u2B50\u2B06\u2194-\u21FF]")


def strings(obj, path=""):
    """Yield (path, text) for every string inside a slide."""
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("layout", "image", "type", "colors", "annotation_side", "align", "show"):
                continue
            yield from strings(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, f"{path}[{i}]")


def numbers_in(text):
    return {n.replace(",", "") for n in re.findall(r"(?<![A-Za-z\d])\d[\d,]*(?:\.\d+)?", text)}


def slide_numbers(s):
    out = set()
    for _, t in strings({k: v for k, v in s.items() if k != "title"}):
        out |= numbers_in(t)
    ch = s.get("chart")
    if ch:
        for sr in ch.get("series", []):
            vals = sr.get("values", [])
            for v in vals:
                if isinstance(v, (int, float)):
                    out.add(f"{v:g}")
                    out.add(f"{round(v)}")
            if ch.get("type") in ("pie", "donut") and vals and all(isinstance(v, (int, float)) for v in vals):
                tot = sum(vals)
                if tot:
                    out |= {f"{round(100 * v / tot)}" for v in vals}
    return out


def lint(spec, theme=None):
    limits = (theme or {}).get("limits", {"subtitle_max_words": 8, "max_bullets": 6, "max_pie_slices": 5})
    errors, warnings = [], []
    slides = spec.get("slides", [])
    if not slides:
        return ["spec has no slides"], []
    triads = 0
    prev_layouts = []
    for i, s in enumerate(slides, 1):
        where = f"slide {i}"
        title = s.get("title", "").strip()
        layout = s.get("layout", "")
        if not title:
            errors.append(f"{where}: every slide needs a title.")
            continue
        tl = title.lower().rstrip(".")
        # Titles
        if tl in LABEL_TITLES:
            errors.append(f'{where}: "{title}" is a label. Write the takeaway as a full sentence.')
        elif layout not in ("section", "title") and len(title.split()) < 4:
            warnings.append(f'{where}: "{title}" is very short. Is it a takeaway sentence?')
        if re.search(r"(?<!\d):(?!\d)", title) and layout != "title":
            errors.append(f'{where}: colon in title ("{title}"). State it directly.')
        if layout == "title" and re.search(r"(?<!\d):(?!\d)", title):
            warnings.append(f"{where}: colon in the title slide title. Prefer a direct statement.")
        if title.isupper() and len(title) > 3:
            errors.append(f"{where}: title is in ALL CAPS.")
        if "**" in title or "{{" in title:
            errors.append(f"{where}: no bold or colored words inside titles.")
        if "\u2014" in title or " - " in title or " \u2013 " in title:
            errors.append(f"{where}: dash pivot in title. Use two short sentences or a comma.")
        for k in ("kicker", "eyebrow", "tag", "label_above", "overline", "breadcrumb"):
            if k in s:
                errors.append(f'{where}: "{k}" puts text above the title. Remove it.')
        # Title slide subtitle
        if layout == "title" and s.get("subtitle"):
            sub = s["subtitle"].strip()
            if len(sub.split()) > limits["subtitle_max_words"] or sub.endswith("."):
                errors.append(f'{where}: subtitle "{sub}" reads as a sentence. Keep it to audience, meeting, date.')
        # Word and phrase rules on every string
        for path, text in strings(s):
            low = text.lower()
            for pat in BANNED_WORDS:
                m = re.search(r"\b" + pat + r"\b", low)
                if m:
                    errors.append(f'{where} {path}: banned word "{m.group(0)}". Use the plain verb.')
            for pat in BANNED_PHRASES:
                m = re.search(pat, low)
                if m:
                    errors.append(f'{where} {path}: banned phrase "{m.group(0)}".')
            for pat in PLACEHOLDERS:
                m = re.search(pat, low)
                if m:
                    errors.append(f'{where} {path}: leftover placeholder "{m.group(0)}".')
            if EMOJI.search(text):
                errors.append(f"{where} {path}: emoji or symbol icon. Remove it.")
            if "\u2014" in text:
                warnings.append(f"{where} {path}: em dash. Prefer a full stop or comma.")
            if re.search(r"\*\*\{\{|\{\{\*\*|\}\}\*\*|\*\*\}\}", text):
                errors.append(f"{where} {path}: bold and color on the same words. Pick one.")
            if text.count("{{") > 1:
                warnings.append(f"{where} {path}: more than one accent highlight in one block. The accent marks the single key point.")
        # Lists
        for key in ("bullets",):
            for container in (s, s.get("left", {}), s.get("right", {}), s.get("side", {}) or {}):
                items = container.get(key, []) if isinstance(container, dict) else []
                if len(items) > limits["max_bullets"]:
                    errors.append(f"{where}: {len(items)} bullets. Split the slide or cut to the ones that matter.")
                if len(items) == 3:
                    triads += 1
        # Charts
        ch = s.get("chart")
        if layout == "chart":
            if not ch:
                errors.append(f"{where}: chart layout without a chart.")
            else:
                if ch.get("type") in ("pie", "donut") and len(ch.get("categories", [])) > limits["max_pie_slices"]:
                    errors.append(f"{where}: pie with {len(ch['categories'])} slices. Group into Other or use a bar chart.")
                if ch.get("highlight") is None and not (ch.get("type") == "line" and len(ch.get("series", [])) == 1):
                    warnings.append(f"{where}: chart has no highlight. Color the bar/slice/series that proves the title.")
                if not s.get("annotation"):
                    warnings.append(f"{where}: chart has no annotation saying what to notice.")
                for sr in ch.get("series", []):
                    if re.match(r"series \d", str(sr.get("name", "")).lower()):
                        errors.append(f'{where}: series named "{sr["name"]}". Use the real name.')
        # Numbers in the title must appear on the slide
        if layout not in ("title", "section", "statement"):
            missing = [n for n in numbers_in(title) if n not in slide_numbers(s) and len(n) > 0]
            missing = [n for n in missing if not re.fullmatch(r"(19|20)\d\d", n)]  # years are fine
            if missing:
                warnings.append(f"{where}: title number(s) {', '.join(missing)} do not appear in the slide's data. Check they match.")
        prev_layouts.append(layout)
        if len(prev_layouts) >= 3 and len(set(prev_layouts[-3:])) == 1 and layout not in ("chart",):
            warnings.append(f'{where}: three "{layout}" slides in a row. Vary the layout to fit the content.')
    if triads >= 2:
        warnings.append(f"{triads} slides have exactly three bullets. Check you are not grouping in threes by habit.")
    last = slides[-1].get("title", "").lower()
    if any(w in last for w in ("thank", "question", "challenges", "future", "the road ahead")):
        errors.append("last slide: end on the decision or the ask, not thanks, questions or a future-prospects wrap-up.")
    return errors, warnings


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    spec = json.loads(Path(sys.argv[1]).read_text())
    theme_path = Path(__file__).resolve().parent.parent / "assets" / "theme.json"
    theme = json.loads(theme_path.read_text())
    errors, warnings = lint(spec, theme)
    for w in warnings:
        print("WARN  ", w)
    for e in errors:
        print("ERROR ", e)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
