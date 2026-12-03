# Deck spec format

A deck is one JSON file. `assets/examples/example_deck.json` shows every
layout in use; copy its shape.

```json
{
  "title": "PDF document title (metadata only)",
  "author": "optional",
  "slides": [ { "layout": "...", "title": "...", ... } ]
}
```

Every slide has `layout` and `title`. Any slide except `title` and `section`
can also take `source` (shown small and gray at the bottom left, prefixed with
"Source:"). Page numbers are added automatically, except on title and section
slides.

## Text markup

Body text (not titles) accepts `**bold**` and `{{accent-colored}}`. Use one or
the other on the same words, never both, and use the accent at most once per
slide. Plain characters like `&`, `<`, `%` and `$` are safe; the build escapes
them.

## Layouts

### `title`
```json
{"layout": "title", "title": "Takeaway sentence for the whole deck", "subtitle": "Board meeting, 12 Nov 2026"}
```
Title at 64 pt, up to 4 lines. `subtitle` is optional, at most 8 words, no full stop.

### `statement`
```json
{"layout": "statement", "title": "Approve the six-week trial starting 1 December", "body": "Optional one or two short sentences."}
```
The title is the slide. Use it for the ask, the decision, or one strong claim. Up to 4 lines at 64 pt.

### `section`
```json
{"layout": "section", "title": "Weekday mornings"}
```
Centered, a few words. Only for long decks.

### `big_number`
```json
{
  "layout": "big_number",
  "title": "Weekend orders were 41% of Q3 revenue, up from 29%",
  "number": "41%",
  "label": "of Q3 revenue came from Saturday and Sunday orders",
  "body": "Optional gray supporting line.",
  "table": {"columns": ["Day group", "Q3 2025", "Q3 2026"], "rows": [["Weekdays", "71%", "59%"], ["Weekend", "29%", "41%"]], "highlight_row": 1}
}
```
`number` is drawn in the accent color at 64 pt. Give either `table` (preferred
for the supporting numbers) or `side` (a text block, see below), or neither.

### `chart`
```json
{
  "layout": "chart",
  "title": "...",
  "chart": { ...see Charts... },
  "annotation": "What to notice, one or two sentences.",
  "annotation_side": "right",
  "annotation_width": 250,
  "source": "Till exports, Q3 2026"
}
```
- `annotation`: a string, or a text block object (`{"heading": ..., "text": ..., "bullets": [...]}`).
- `annotation_side`: `right` (default), `left` or `below`.
- `annotation_width`: points, default 250. Narrow it if the chart needs room.

### `table`
```json
{
  "layout": "table",
  "title": "...",
  "table": {
    "columns": ["Shop", "Orders", "Revenue"],
    "rows": [["Main Street", "1,960", "$41,200"], ["Elm Street", "1,340", "$27,900"]],
    "align": ["left", "right", "right"],
    "highlight_row": 0,
    "widths": [0.5, 0.25, 0.25],
    "compact": false,
    "width_fraction": 0.8
  },
  "note": "Optional sentence under the table."
}
```
- Cells are strings. Format numbers yourself, consistently.
- `align` defaults to first column left, the rest right.
- `highlight_row` (0-based, body rows) turns that row's text accent red.
- `compact: true` drops to 12 pt for dense reference tables. Use it rarely: if a table needs it, ask whether it belongs in an appendix.
- 18 pt fits about 7 rows; the build stops if it doesn't fit.

### `text`
```json
{"layout": "text", "title": "...", "paragraphs": ["...", "..."]}
{"layout": "text", "title": "...", "bullets": ["...", "..."]}
```
Also accepts `heading` and `text`. Line length is capped at 760 pt for
readability (`width` to change). At most 6 bullets.

### `two_column`
```json
{
  "layout": "two_column",
  "title": "...",
  "left":  {"heading": "Option A: open at 6:30", "paragraphs": ["..."]},
  "right": {"heading": "Option B: pre-order online", "bullets": ["...", "..."]},
  "rule": false
}
```
Columns are separated by whitespace. `rule: true` adds a thin gray vertical line, only if the grouping really needs it.

### `quote`
```json
{"layout": "quote", "title": "Takeaway the quote supports", "quote": "Exact words, as given by the user.", "attribution": "Customer survey, October 2026"}
```
Only quotes the user supplied, word for word. Curly quotes are added automatically.

### `image`
```json
{"layout": "image", "title": "...", "image": "path/to/photo.png", "caption": "Optional caption beside the image."}
```
Relative paths resolve against the spec file's folder. Only images of the real subject.

### Text block objects

Used by `side`, `left`, `right` and object-style `annotation`:
`{"heading": "...", "text": "...", "paragraphs": ["..."], "bullets": ["..."]}`. All keys optional.

## Charts

```json
"chart": {
  "type": "bar",
  "categories": ["Sourdough", "Croissant", "Rye loaf"],
  "series": [{"name": "Revenue", "values": [48200, 21900, 17400]}],
  "highlight": "Sourdough",
  "format": {"prefix": "$", "suffix": "", "decimals": 0},
  "colors": "focus"
}
```

Common options:
- `categories`: x labels (or slice labels for pies).
- `series`: list of `{name, values}`. Values must be numbers; every series has one value per category. Never name a series "Series 1".
- `highlight`: what proves the title. A category name (single-series charts) or a series name (multi-series charts), or an index, or a list of either.
- `format`: number formatting for labels and axis: `prefix`, `suffix`, `decimals`.
- `colors`: `focus` (highlight red, everything else gray; default for single-series charts) or `categorical` (highlight red, then Pistachio Green, Cinnamon Buff, gray; default for grouped and stacked charts). Use `categorical` for pies only when the slices must be told apart.
- `x_label`, `y_label`: only if the units aren't obvious from the title or labels.

By type:

| type | Use for | Extra options |
| --- | --- | --- |
| `bar` | Ranking. Horizontal, sorted largest first, values at bar ends. | `sort` (default true) |
| `column` | Few categories or periods, one series. | `sort` (default false) |
| `line` | Change over time; 1 to 4 series, direct end labels, no legend. | `highlight_point: {"series", "index", "label", "offset": [x, y]}`, `y_min`, `y_max`, `end_labels`, `label_room` |
| `pie` | Part of a whole, 2 to 5 slices. Highlighted slice starts at 12 o'clock. | `show`: `percent` (default) or `value`; `label_room` |
| `donut` | Same as pie, with the key number in the middle. | `center_label`, `center_sub`, `show`, `label_room` |
| `grouped_column` | Two or three series compared across a few categories. | `value_labels` |
| `stacked_column` | Composition across categories or periods. | `totals` (default true) |
| `stacked_bar` | Same, horizontal, for long category names. | `totals` |

The build checks every chart label for overlap and for running outside the
chart. If it reports an overlap, shorten labels, reduce categories, widen the
chart (narrower annotation or `annotation_side: "below"`), or for pies raise
`label_room` or merge small slices into "Other".
