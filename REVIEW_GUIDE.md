# Reviewing extracted papers

Start `review_app.py` and open http://127.0.0.1:8766. Start with **Needs manual
check**: pending papers that the automatic checks could not settle, such as a
paragraph labelled for another section, two near-equal splits, a boundary inside
a paragraph, a PDF without readable text, or Gemini moving text between body
sections. The reason is shown above the section text. Then use **Specific issues
first** and **All papers** for the rest. Flags prioritize attention; an
unflagged paper still needs review, at least for privacy.

Compare the PDF on the left with each tab on the right. Use **Enlarge** and the
page selector when needed. For a Word/PDF mismatch, open the Word file too.

| Tab | Check exactly this |
| --- | --- |
| Introduction | Starts with the opening explanation of the issue. Ends before the country's stance or domestic actions begin. |
| National | Contains the country's position and domestic policies/actions. Ends before international efforts begin. |
| International | Contains UN work, treaties, cooperation, and previous international responses. Ends before proposed solutions begin. |
| Resolutions | Contains proposed future actions. Includes the final proposal sentence; excludes the bibliography. |
| Sources | Starts after Sources, References, Bibliography, or Works Cited. Compare the first citation with the original. MLA-like formatting alone does not establish the boundary. |

Open **Check the section transitions**. For each transition, compare the last
sentence of one section and the first of the next with the original. Check that
no paragraph is missing, repeated, or assigned to the wrong section.

Before saving, check each approval separately:

1. **No identifying details remain in model text:** read all four body tabs for
   delegate names, IDs, schools, emails, and phone numbers. Country names and
   public figures discussed in the paper are usually substantive content.
   The original PDF can still contain personal details; inspect the extracted
   text that will be used for modeling.
2. **Sections and sources cutoff match the original:** verify all four transitions,
   including the resolutions-to-sources cutoff. If there is no sources label,
   identify the first actual bibliography entry and note the missing label.
   If the boundary is uncertain, leave this approval empty.
3. **Text is complete and readable:** compare every paragraph against the original,
   including the last page. Look for missing lines, garbled characters, changed
   numbers, or footnotes mixed into sentences. OCR needs especially close checking.

To fix OCR, click **Edit section text** and type the correct wording from the PDF.
If a Gemini review includes corrected text, expand its panel and click
**Apply Gemini text** to fill all five section editors at once. Use
**Undo application** to restore your previous draft and checks. Applying is a
draft change; it does not save the paper or approve it. Compare the suggested
changes with the original, then save when ready.
You can switch tabs while editing. To fix a boundary, cut the misplaced paragraph
from one tab and paste it into the correct tab. Sources are explicitly labeled
as excluded from model input. Use **Preview section** to read your corrections.

Editing clears this paper's approval boxes. Once you have checked the final
version, tick them and click **Save & next pending**. This saves corrections and
approvals together and skips completed papers. You do not have to review that
saved version again. Other papers' approvals are preserved. Browser drafts restore
unfinished text, checks, and notes after a reload; use Save to persist them to disk.

If you cannot fix something yet, leave the affected check empty and write a precise note,
for example: `National ends too early: move the paragraph starting "The government"
from International to National.` Then click **Save**. Notes are a correction
queue; they do not change the text or section boundaries automatically.

The software checks structure, known identifiers, extraction differences, and
stale approvals. Human judgment is still needed for section meaning, uncertain
source boundaries, unknown personal details, and the intended Word/PDF version.
