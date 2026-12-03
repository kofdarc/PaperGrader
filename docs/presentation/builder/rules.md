# Deck rules

These are the user's rules for every deck. Follow all of them on every slide.
Three rules (19, 23, 24) carry a house-style note at the end of this file,
because the user fixed a palette and two typefaces. Where a note applies, the
note wins.

At the end of each rule, `[auto]` means `build_deck.py` or `lint_deck.py`
checks it, `[auto+eye]` means the script catches part of it and Claude must
check the rest on the rendered page, and `[eye]` means only Claude's review
can check it.

## Brief

Fill in what the user gave; leave the rest blank or ask once.

- Audience
- Objective: the decision or the ask
- Data the user provided (use only this)
- Brand colors, type, template (default: the house style)
- Output format (always PDF)

## Core (always)

- Use only data the user gives. Never invent statistics, quotes, sources or examples. If something is missing, write `[DATA NEEDED: ...]`. [eye; the build lists every placeholder]
- One idea per slide. Every slide has one dominant element (one number, chart or sentence). The title is clearly bigger than the body and everything else is demoted. [eye; type sizes are fixed by the theme]
- Titles are full-sentence takeaways that state the point (e.g. "Q3 revenue grew, but almost all of it came from two accounts"), never labels like "Overview" or "Key Insights". [auto+eye]

## Most diagnostic AI tells: check these first

1. Start every slide with its title. Nothing above it: no kicker line, no small all-caps or letter-spaced eyebrow, no breadcrumb, no pill or tag. [auto; the layouts have nowhere to put such a thing, and lint rejects kicker/eyebrow fields]
2. Before showing a slide, check for production slips: text overlapping other text, a chart or an image; text running out of its box or off the slide; leftover placeholder text ("Click to add", [Detail], xxx, Series 1); words split by wrapping; title numbers that don't match the slide. Render the slides and inspect them. Fix every issue and list any placeholder that couldn't be filled. [auto+eye; overflow, long words, overlapping chart labels and placeholders are caught by the scripts; Claude still views every page]
3. Write in short, plain, active sentences the presenter would say out loud. Vary sentence length. Prefer a direct statement over colon titles ("Growth: The Path Forward") and em-dash pivots. [auto+eye]
4. Put the takeaway in the title. No "Key takeaway", "So what" or "Bottom line" boxes, and no filled banner along the bottom. [auto]
5. No colored strip or bar down the left or right edge. [auto; the layouts never draw one]

## Writing

6. Prefer specific nouns: real names, numbers, dates, places, products. [eye]
7. Never use: unlock, elevate, delve, dive in, leverage, empower, harness, seamless, robust, game-changer, cutting-edge, transformative, synergy, journey. Use the plain verb. [auto]
8. No inflated significance: no "pivotal", "a testament to", "plays a crucial role", "marks a shift", "part of a broader trend". State what happened and how big it was. [auto+eye]
9. Never write "It's not just X, it's Y" or "Not only X, but Y". Just say Y. [auto]
10. No vague attributions like "experts say", "studies show", "many believe". Name the source or cut the claim. [auto+eye]
11. Don't end with a "challenges and future prospects" wrap-up. End on the decision or the ask. [auto+eye]

## Content and structure

12. Don't group in threes by habit ("fast, simple and powerful") and don't pad a list to look balanced. Use as many items as the content needs. If a slide is crowded or carries more than one idea, split it. [auto+eye; lint flags repeated three-item lists and long lists]
13. Left-align body text. Center only a single number, a short quote or a section break. [auto; the layouts do this]
14. On the title slide, keep any subtitle to a few words (audience, meeting, date) or leave it out. Never a full sentence. [auto]
15. Charts: takeaway title, minimal gridlines, gray for context, accent color for the point, and a short annotation on what to notice. [auto+eye; set `highlight` and `annotation` on every chart]
16. Never show numbers as a row of equal stat tiles. Show the number that proves the title large, or as a chart, and put the rest in a table. [auto; no tile layout exists; use `big_number` with a side `table`]

## Layout and design

17. Vary layouts to fit the content. Avoid symmetric three-box grids and identical slide templates. [auto+eye]
18. No emoji, no icons in circles, no decorative icons, no stock 3D shapes or abstract hero images. Only images that show the actual subject. [auto+eye]
19. Restrained palette: one background, one text color, one gray, one accent used only to highlight the key point. No gradients, glows, glassmorphism or gradient text. [auto; see house-style note]
20. Never put content in rounded boxes or cards with a colored accent line on one side or the top. Separate ideas with whitespace and alignment, or a thin gray rule if they really need grouping. [auto]
21. No short, thick accent bar or colored rule above, beside or under the title. [auto]
22. Keep everything flat: no drop shadows, floating cards, cards inside cards, pills, badges, chips or status dots. [auto]
23. One typeface, regular and bold only, in three or four sizes used the same way on every slide. Emphasize with bold or color, never both. No italic or differently colored words inside titles. [auto; see house-style note]
24. If no brand colors are given, choose a palette on purpose and say what was chosen. Don't default to cream with a serif and terracotta, or dark navy/black with one bright accent. [see house-style note]

## Before delivering

List the slide titles in order so the user can check the storyline, then audit
every slide against these rules, starting with the diagnostic tells, and fix
anything that breaks them.

## House-style notes

**Rule 19, palette.** The user's brand palette is Etruscan Red `#C55347`,
Cinnamon Buff `#FDC57E` and Pistachio Green `#648F7B`. Roles:

- Background white, text `#1F2A25`, one gray `#6E7571` (its lighter tint `#C9CDCA` is the same gray, used for context bars and wedges; `#DDE0DE` for gridlines and rules only).
- Etruscan Red is the one accent. It marks only the key point: the number, the bar, slice or line that proves the title, or one phrase in the body.
- Pistachio Green and Cinnamon Buff appear only inside charts, and only when a second or third category or series must be told apart (pie and donut slices, grouped and stacked series). They are never used for text, backgrounds or decoration. In single-series charts, context stays gray.

**Rule 23, typefaces.** The user asked for two families: Plus Jakarta Sans
Bold for titles, the title slide, statements, section breaks and big numbers,
and Urbanist (Regular and Bold) for body text, tables and charts. Everything
else in rule 23 holds: regular and bold only, four sizes (64, 28, 18, 12) used
the same way on every slide, bold or color but never both, nothing colored or
italic inside titles.

**Rule 24, palette choice.** Already satisfied: the palette above is the user's
brand. The background is white, not cream, and the type is sans serif, which
keeps the red from reading as the "cream, serif and terracotta" default.
