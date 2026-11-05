"""Export the sentence-by-sentence AI judgments recorded during review; no classifier is run."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/sentence_labels'
source = OUT / 'sentences_marc.xlsx'
sheet = load_workbook(source, read_only=True)['Sentences']
values = list(sheet.values)
labels = {}
for line in (OUT / 'ai_labels_rows.txt').read_text().splitlines():
    start, *codes = line.split()
    for offset, code in enumerate(codes):
        row = int(start) + offset
        assert row not in labels, row
        labels[row] = code
assert set(labels) == set(range(2, len(values) + 1))

# A grammatical fragment written as a list item can still express an unambiguous
# action/proposal. Reserve X for broken units, rather than penalising prose quality.
overrides = {
    69:'A',151:'A',165:'E',166:'E',167:'E',180:'E',181:'E',310:'P',
    314:'A',315:'A',316:'A',322:'P',323:'P',339:'C',342:'C',346:'P',
    366:'P',455:'C',463:'E',646:'A',652:'P',655:'P',768:'A',775:'P',
}
labels.update(overrides)
joined = {77,276,307,512,558,577,578,581,731,762,766,769,771,850,999}
notes = {
    22:'Detached citation and speaker attribution; attach to preceding quotation.',
    74:'Quotation cut after "blackmail countries"; review together with next row.',
    75:'Continuation of quotation cut in previous row; restore boundary before labelling.',
    107:'Detached attribution to the quotation in the previous row.',
    132:'Starts mid-clause ("fuel consumption"); misplaced continuation of row 137.',
    137:'Truncated after "minimize"; continuation appears in row 132. Repair reading order.',
    153:'Dangling participial phrase; no independent assertion; inspect preceding row.',
    330:'Detached speaker name for preceding quotation.',
    331:'Attribution/comment fragment without a finite main clause.',
    632:'Detached speaker attribution for preceding quotation.',
    907:'Detached participial fragment; country appears in next row.',
    927:'Detached participial fragment; reconnect to surrounding text.',
    954:'Dependent "Despite" fragment; reconnect to surrounding text.',
    960:'Missing subject after introductory phrase; unclear referent and broken unit.',
    962:'Unclear whether existing UNHCR/ILO employment objective or new proposal; resolutions placement alone does not settle this.',
    966:'Unclear whether existing UNICEF/UNHCR medical-care objective or new proposal.',
    969:'"Considered preparing" may describe earlier deliberation or a proposed education programme; temporal intent is unclear.',
    1106:'Dependent "As well as supplementing" fragment; reconnect to preceding proposal.',
    34:'Describes requirements of existing FATF standards, rather than independently proposing a new rule.',
    132:'Reading-order error: continuation of row 137 starts here, before the proposal it completes.',
    535:'Repeats row 532 verbatim; still a proposal. Flag repetition separately from semantic class.',
}
for row in joined:
    notes[row] = 'Multiple sentence units joined in one row; repair boundaries before assigning semantic labels.'
defaults = {
 'S':'Expresses a position, priority or desired outcome without a sufficiently concrete new measure.',
 'A':'Describes an existing/ongoing or completed measure, participation or implementation.',
 'P':'Proposes a concrete future measure or specifies implementation of the preceding proposal.',
 'E':'Specific fact, figure, legal provision or attributed finding; not itself a concrete action.',
 'C':'Topic-specific explanation, background or claimed consequence; no distinct action or proposal.',
 'G':'Portable rhetoric or vague call lacking topic/country-specific substance.',
}
records = []
for row in range(2, len(values)+1):
    record = dict(zip(values[0], values[row-1]))
    record['label'] = labels[row]
    record['note'] = notes.get(row, defaults.get(labels[row], 'Broken sentence unit; inspect neighbouring rows.'))
    record['source_excel_row'] = row
    record['annotation_id'] = f'ai-excel-{row}'
    record['sentence_sha256'] = hashlib.sha256(record['sentence'].encode()).hexdigest()
    record['reviewer'] = 'Codex (AI semantic review; not human ground truth)'
    records.append(record)
with (OUT / 'sentences_ai_review.csv').open('w', encoding='utf-8-sig', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
counts = dict(Counter(r['label'] for r in records))
report = {
 'review_date':'2026-11-03', 'reviewer':'Codex AI',
 'method':'Sentences read in paper order and classified semantically in conversation; script only exports recorded judgments.',
 'source':'sentences_marc.xlsx', 'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'rows':len(records), 'papers':len({r['paper'] for r in records}), 'counts':counts,
 'source_row_id_warning':'Source row_id has only 912 unique values across 1107 rows. Use annotation_id or source_excel_row plus source hash, not row_id alone, to join labels.',
 'rules':'Workbook definitions; P > A > E > S > C > G. Context used for follow-on sentences. Poor grammar alone is not X.',
 'limitations':'AI labels are not independent human annotations and cannot substitute for Marc/John agreement or human validation. No classifier trained; no review approvals changed.',
 'important_findings':['P0089/Paper at Excel rows 132 and 137: reading-order problem; restore the full proposal before training.', 'Repeated proposal at Excel rows 532 and 535; retain semantic class and flag repetition separately.'],
}
# Derive the paper identifier for the reading-order finding from the source.
report['important_findings'][0] = f"{records[130]['paper']}: Excel rows 132 and 137 contain a displaced continuation; repair before training."
(OUT / 'ai_review_summary.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, indent=2))
