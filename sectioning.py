"""Ordered rubric segmentation with source offsets and explicit uncertainty."""
import re
import unicodedata

ORDER = ['introduction', 'national', 'international', 'resolutions']
PATTERNS = {
    'introduction': r'introduction|background|overview|issue background|background of (?:the )?(?:issue|topic)',
    'national': r'national (?:position|policy|policies|actions?)|country(?:\x27s)? (?:position|policy)|domestic (?:policy|actions?)',
    'international': r'international (?:position|policy|actions?|efforts)|past international actions?|international community',
    'resolutions': r'(?:proposed |possible |suggested )?(?:solutions|resolutions)|recommendations|proposals|future actions?',
    'references': r'(?:following )?(?:ref(?:e)?r[ae]nces?|sources|resources|citations?)(?: page| list| used)?|'
                  r'bibliography|end ?notes|foot ?notes|works? cited|works consulted(?: and additional sources)?',
}
# A sources label followed on the same line by the first citation, e.g. "Refrences: 1-Barcelona ...".
SOURCES_LABEL = r'(?:Ref(?:e)?r[ae]nces?|Sources|Resources|Citations?|Bibliography|End ?notes|Foot ?notes|Works? Cited)'
# Header fields, also when OCR dropped the spaces ("NameofCommittee:", "DelegateID:").
META = re.compile(r'(?i)\b(?:committee|country(?:\s*name)?|topic(?:\s*and\s*date)?|name\s*of\s*(?:the\s*)?(?:committee|topic)|'
                  r'outlet\W?s\s*official\s*name|case|representation|delegation|delegate\s*(?:name\s*and\s*id|name|id|number)|'
                  r'position paper)\s*[:：]')
NOTE_MARKER = re.compile(r'^\s*(?:\[\d{1,3}\]|\{\d{1,3}\})')
NUMBERED = re.compile(r'^\s*\d{1,3}\s*[-.):]')


def tokens(text):
    return re.findall(r"\b[^\W\d_]+(?:['’-][^\W\d_]+)*\b", text)


def heading(text):
    title = ''.join(c for c in unicodedata.normalize('NFKC', text) if unicodedata.category(c) != 'Cf')
    title = title.strip().strip(':：.-*# \t')
    title = re.sub(r'\s*\([^)]*\bMLA\b[^)]*\)', '', title, flags=re.I)
    title = re.sub(r'^(?:(?:section|part)\s+)?(?:[IVX]+|\d+)[.)\s:-]+', '', title, flags=re.I)
    if len(tokens(title)) > 10:
        return None
    return next((name for name, pattern in PATTERNS.items() if re.fullmatch(pattern, title, flags=re.I)), None)


def mla_signals(text):
    """Citation cues, not an MLA-compliance assessment."""
    return sum(bool(re.search(pattern, text, re.I)) for pattern in [
        r'https?://|www\.', r'\bAccessed\s+\d', r'["“][^"”]+["”].*\b(?:19|20)\d{2}\b',
        r'^[A-Z][\w’\x27-]+,\s+[A-Z][\w’\x27-]+.*\b(?:19|20)\d{2}\b', r'\bpp?\.\s*\d'])


def citation_like(text):
    """A short block that reads as a bibliography or endnote entry, in any common format."""
    if len(tokens(text)) >= 90:
        return False
    if mla_signals(text) or NOTE_MARKER.match(text):
        return True
    if re.search(r'\b(?:Container|URL|Publisher)\s*:', text) or re.search(r'\bdoi\.org/|\bdoi:\s*10\.', text, re.I):
        return True
    # A web address without "http" or "www", e.g. "unctad.org/system/files/wir2025.pdf".
    if re.search(r'\b[a-z0-9-]+\.(?:org|com|gov|int|net|edu|info|io)(?:\.[a-z]{2})?/\S+', text, re.I):
        return True
    # Endnotes such as '(FATF, Italy’s Biennial Update )ii.' or 'ii“Tunisia hosts ...”'.
    if re.fullmatch(r'\s*\(.*\)\s*[ivxlc]{1,7}\.?\s*', text, re.S) or re.match(r'^\s*[ivxlc]{1,7}\s?[“"]', text):
        return True
    # '2 ‘‘Title’’ UN women;' or a short line that is only a quoted title.
    if re.match(r'^\s*\d{1,3}\s?[“"‘\']', text) or (
            len(tokens(text)) < 30 and re.fullmatch(r'\s*[“"].*[”"][\s.,;:]*', text, re.S)):
        return True
    # Numbered entries ("1-Title", "3. Author") need a second cue; numbered proposals are prose.
    short_dated = len(tokens(text)) < 40 and re.search(r'\b(?:19|20)\d{2}\b\)?\.?\s*$', text)
    return bool(short_dated or (NUMBERED.match(text) and len(tokens(text)) < 25 and not re.search(r'[.!?]\s+[A-Z]', text)))


def source_boundary(text):
    offset = 0
    for line in text.splitlines(keepends=True):
        if heading(line) == 'references':
            return offset, offset + len(line), 'heading'
        # Also support an explicit label followed immediately by its first citation.
        match = re.match(r'^\s*' + SOURCES_LABEL + r'\s*[:：]\s*', line, re.I)
        if match:
            return offset, offset + match.end(), 'heading'
        # A repeated paper header may have swallowed a trailing references label.
        match = re.search(r'\b' + SOURCES_LABEL + r'\s*[:：]\s*$', line, re.I)
        if match and META.search(line[:match.start()]):
            return offset + match.start(), offset + match.end(), 'heading'
        offset += len(line)
    # Conservative fallback: a terminal run of citation-like paragraphs, after body text.
    blocks = list(re.finditer(r'\S[\s\S]*?(?=\n\s*\n|\Z)', text))
    for i in range(2, len(blocks)):
        # Page headers repeated between citation pages, and blocks with no words
        # (e.g. a lone zero-width character), neither break nor start the run.
        tail = [b for b in blocks[i:] if tokens(b.group()) and not metadata_block(b.group())]
        if not tail or tail[0] is not blocks[i]:
            continue
        citation = [citation_like(b.group()) for b in tail]
        # The run must open with a short entry, so a long bibliography cannot
        # swallow a body paragraph that merely quotes a dated title.
        if (sum(citation) >= 2 and sum(citation) / len(tail) >= .7 and citation[0] and
                (len(tokens(tail[0].group())) < 40 or NOTE_MARKER.match(tail[0].group()))):
            start = i
            # Citation lists can themselves have rubric subheadings or short author
            # lines. Include these in the inferred bibliography, after four body blocks.
            while start > 2:
                previous = blocks[start - 1].group()
                if heading(previous) not in ORDER and len(tokens(previous)) >= 12:
                    break
                if sum(len(tokens(b.group())) >= 12 for b in blocks[:start - 1]) < 4:
                    break
                start -= 1
            return blocks[start].start(), blocks[start].start(), 'mla_pattern'
    return len(text), len(text), 'missing'


def metadata_block(text):
    fields = len(META.findall(text))
    return ((fields >= 2 and len(tokens(text)) < 100) or
            (fields >= 1 and len(tokens(text)) < 35) or
            bool(re.fullmatch(r'position paper(?:\s+\d+)?', text.strip(), re.I)))


GLOSSARY = re.compile(r'(?i)\s*(?:list of )?(?:abbreviations?|acronyms|glossary)\s*[:：]?\s*')


class Span:
    """A run of paragraphs, quacking like the re.Match objects it replaces."""
    def __init__(self, text, start, end):
        self.string, self._start, self._end = text, start, end

    def group(self):
        return self.string[self._start:self._end]

    def start(self):
        return self._start

    def end(self):
        return self._end


def continued_paragraphs(text):
    """Rejoin paragraphs that Word split mid-sentence, e.g. one paragraph per visual line.

    A paragraph that starts in lowercase or with a digit continues the previous
    one when that one has no closing punctuation, or is a single short line.
    Joining happens before short-line filtering, so author lines are never
    mistaken for header lines.
    """
    spans = []
    for match in re.finditer(r'\S[\s\S]*?(?=\n\s*\n|\Z)', text):
        piece = match.group()
        previous = spans[-1] if spans else None
        if previous and re.match(r'[a-z0-9]', piece) and (
                not re.search(r'[.!?:;”"’)\]]\W*$', previous.group()) or
                (re.match(r'[a-z]', piece) and len(tokens(previous.group())) < 15)):
            spans[-1] = Span(text, previous.start(), match.end())
        else:
            spans.append(Span(text, match.start(), match.end()))
    return spans


def body_blocks(text, end):
    """Keep offsets into original redacted text, with headings as hard anchors."""
    blocks, extras, pending, encountered = [], [], None, []
    glossary = False
    for match in continued_paragraphs(text[:end]):
        raw = match.group().strip()
        # An abbreviations list is reference material, not author prose: keep it out of the body.
        if GLOSSARY.fullmatch(raw.splitlines()[0]):
            glossary = True
            extras.append(raw)
            continue
        if glossary and len(tokens(raw)) < 20 and not heading(raw.splitlines()[0]):
            extras.append(raw)
            continue
        glossary = False
        local = 0
        body_parts = []
        for line in raw.splitlines(keepends=True):
            section = heading(line)
            if section in ORDER:
                encountered.append(section)
                if body_parts:
                    value = ''.join(p[0] for p in body_parts).strip()
                    blocks.append(dict(text=value, start=body_parts[0][1], end=body_parts[-1][2], anchor=pending))
                    body_parts = []
                pending = section
            elif metadata_block(line.strip()):
                extras.append(line.strip())
            else:
                body_parts.append((line, match.start() + local, match.start() + local + len(line)))
            local += len(line)
        if body_parts:
            value = ''.join(p[0] for p in body_parts).strip()
            if value:
                # Short lines are header text, except a quotation, which is the author's epigraph.
                if metadata_block(value) or (len(tokens(value)) < 12 and not pending and
                                             not re.match(r'\s*[“"‘«]', value)):
                    extras.append(value)
                else:
                    blocks.append(dict(text=value, start=body_parts[0][1], end=body_parts[-1][2], anchor=pending))
                    pending = None
    return blocks, extras, encountered


# How a paragraph opens is the strongest structural cue ("Nationally, ...", "To address ...").
OPENINGS = [
    None,
    r'(?:nationally|domestically|within (?:its|our|their) (?:own )?borders|on (?:a|the) (?:national|domestic) (?:level|front|scale|basis|stage)|'
    r'at (?:a|the) (?:national|domestic) level|regarding (?:its )?national)',
    r'(?:internationally|globally|on (?:an?|the) (?:international|global|continental|regional) (?:level|front|scale|basis|stage)|'
    r'at (?:an?|the) (?:international|global|continental|regional) level|regarding international|beyond (?:its|our|their) borders)',
    r'(?:in conclusion|moving forward|looking (?:ahead|forward|to the future)|(?:in order )?to (?:address|tackle|combat|solve|'
    r'resolve|counter|mitigate|end|achieve|ensure|secure|help|move forward)\b)',
]
OPENING_BONUS = 4


def opening(text):
    start = text.lstrip(' “"\'‘(').lower()
    return next((state for state, pattern in enumerate(OPENINGS) if pattern and re.match(pattern, start)), None)


def affinities(text, country):
    patterns = [r'\b(?:issue|problem|challenge|crisis|concern|threat|background)\b',
                r'\b(?:national|domestic|our country|our nation|government|constitution|has implemented|has adopted|'
                r'ratified|our position|our stance)\b',
                r'\b(?:united nations|international community|international cooperation|security council|'
                r'general assembly|treaty|treaties|convention|resolution \d|global efforts)\b',
                r'\b(?:proposes?|recommends?|calls? for|urges?|should|must|solutions?|suggests?|'
                r'we envision|we advocate|we encourage|we believe that)\b']
    score = [min(3, len(re.findall(p, text, flags=re.I))) for p in patterns]
    if country and re.search(r'(?<!\w)' + re.escape(country) + r'(?!\w)', text, re.I):
        score[1] += 1
    cue = opening(text)
    if cue is not None:
        score[cue] += OPENING_BONUS
    return score


def ordered_partitions(blocks, country):
    """Top two contiguous partitions, using cues and hard heading anchors."""
    n = len(blocks)
    evidence = [affinities(b['text'], country) for b in blocks]
    prefix = [[0.0] for _ in ORDER]
    for state in range(4):
        for scores in evidence:
            prefix[state].append(prefix[state][-1] + scores[state])
    # DP keeps two distinct paths, so a close alternative can be flagged.
    dp = {(0, 0): [(0.0, ())]}
    for state in range(4):
        for end in range(state + 1, n - (3 - state) + 1):
            choices = []
            for start in range(state, end):
                previous = dp.get((state, start), [])
                if not previous:
                    continue
                group = blocks[start:end]
                if any(b['anchor'] and b['anchor'] != ORDER[state] for b in group):
                    continue
                # An explicit heading must begin its section, not occur mid-section.
                if any(b['anchor'] for b in group[1:]):
                    continue
                score = prefix[state][end] - prefix[state][start] + evidence[start][state]
                for prior, bounds in previous:
                    choices.append((prior + score, bounds + (end,)))
            choices.sort(key=lambda x: (-x[0], x[1]))
            distinct = []
            for choice in choices:
                if choice[1] not in [x[1] for x in distinct]:
                    distinct.append(choice)
                if len(distinct) == 2:
                    break
            dp[(state + 1, end)] = distinct
    return dp.get((4, n), []), evidence


def split_ordered(text):
    sections = {name: '' for name in ORDER + ['references', 'unassigned']}
    ref_start, ref_content, ref_method = source_boundary(text)
    sections['references'] = text[ref_content:].strip() if ref_method != 'missing' else ''
    blocks, extras, encountered = body_blocks(text, ref_start)
    diagnostics = dict(version='ordered-v1', references_boundary=ref_method,
                       references_offset=ref_start if ref_method != 'missing' else None,
                       mla_signals=mla_signals(sections['references']),
                       substantive_blocks=len(blocks), flags=[], boundaries=[])
    diagnostics['model_text'] = '\n\n'.join(b['text'] for b in blocks)
    if ref_method != 'heading':
        diagnostics['flags'].append('sources_heading_missing')
    if not sections['references']:
        diagnostics['flags'].append('sources_unavailable')
    anchors = [ORDER.index(name) for name in encountered]
    if anchors != sorted(set(anchors)):
        diagnostics['flags'].append('out_of_order_or_repeated_headings')
        sections['unassigned'] = '\n\n'.join(extras + [b['text'] for b in blocks])
        return sections, 'ordered_unresolved', diagnostics
    # OCR and soft-line-break documents may have merged paragraphs. Sentence splits
    # are a fallback and remain flagged; they are never equal-length text chunks.
    if len(blocks) < 4:
        expanded = []
        for block in blocks:
            pieces = list(re.finditer(r'\S[\s\S]*?(?:[.!?](?=\s+[A-Z])|\Z)', block['text']))
            if len(tokens(block['text'])) >= 80 and len(pieces) > 1 and not block['anchor']:
                for piece in pieces:
                    expanded.append(dict(text=piece.group().strip(), start=block['start'] + piece.start(),
                                         end=block['start'] + piece.end(), anchor=None))
            else:
                expanded.append(block)
        if len(expanded) > len(blocks):
            diagnostics['flags'].append('sentence_boundaries_used')
            blocks = expanded
    # A short opening quotation is an epigraph: it belongs with the paragraph that follows it.
    # Never when the next paragraph opens a later section ("On a national level, ...").
    if (len(blocks) > 4 and not blocks[0]['anchor'] and not blocks[1]['anchor'] and opening(blocks[1]['text']) is None and
            len(tokens(blocks[0]['text'])) < 45 and re.match(r'\s*[“"‘«]', blocks[0]['text'])):
        blocks[:2] = [dict(text=blocks[0]['text'] + '\n\n' + blocks[1]['text'], start=blocks[0]['start'],
                           end=blocks[1]['end'], anchor=None)]
        diagnostics['flags'].append('epigraph_merged')
    if len(blocks) < 4:
        diagnostics['flags'].append('insufficient_section_blocks')
        sections['unassigned'] = '\n\n'.join(extras + [b['text'] for b in blocks])
        return sections, 'ordered_unresolved', diagnostics
    country_match = re.search(r'(?im)^\s*(?:country|delegation)\s*:\s*([^\n:]{2,70})', text[:ref_start])
    country = country_match.group(1).strip() if country_match else ''
    paths, evidence = ordered_partitions(blocks, country)
    if not paths:
        diagnostics['flags'].append('heading_constraints_conflict')
        sections['unassigned'] = '\n\n'.join(extras + [b['text'] for b in blocks])
        return sections, 'ordered_unresolved', diagnostics
    score, bounds = paths[0]
    margin = score - paths[1][0] if len(paths) > 1 else None
    diagnostics.update(score=score, alternative_margin=margin, candidate_blocks=len(blocks))
    if margin is not None and margin <= 1:
        diagnostics['flags'].append('ambiguous_section_boundaries')
    start = 0
    for state, end in enumerate(bounds):
        group = blocks[start:end]
        sections[ORDER[state]] = '\n\n'.join(b['text'] for b in group)
        diagnostics['boundaries'].append(dict(section=ORDER[state], start=group[0]['start'],
                                               end=group[-1]['end'], blocks=len(group),
                                               evidence=sum(evidence[j][state] for j in range(start, end))))
        start = end
    # Some authors write the international paragraph first. Follow their explicit openings,
    # also when only one of the two paragraphs is labelled ("On a international level, ...").
    groups = [blocks[a:b] for a, b in zip((0,) + bounds[:-1], bounds)]
    cues = [opening(group[0]['text']) for group in groups]
    both = cues[1] == 2 and cues[2] == 1
    # With one label only, a resolutions paragraph that opens "Internationally" means the
    # author's labels are shifted by one, not swapped (P0402), so keep the order then.
    one = (cues[1], cues[2]) in ((2, None), (None, 1)) and cues[3] not in (1, 2)
    swapped = (both or one) and not groups[1][0]['anchor'] and not groups[2][0]['anchor']
    if swapped:
        sections['national'], sections['international'] = sections['international'], sections['national']
        national, international = diagnostics['boundaries'][1:3]
        national['section'], international['section'] = 'international', 'national'
        diagnostics['flags'].append('national_international_swapped')
        cues[1], cues[2] = cues[2], cues[1]
    # A paragraph whose opening names another section needs a human look.
    if any(cue is not None and cue != state for state, cue in enumerate(cues) if state):
        diagnostics['flags'].append('opening_cue_conflict')
    sections['unassigned'] = '\n\n'.join(extras)
    all_anchored = all(blocks[start]['anchor'] == ORDER[state]
                       for state, start in enumerate((0,) + bounds[:-1]))
    method = 'ordered_headings' if all_anchored else ('ordered_paragraphs' if len(blocks) == 4 else 'ordered_cues')
    if method == 'ordered_cues':
        diagnostics['flags'].append('inferred_multiple_paragraph_boundaries')
    return sections, method, diagnostics
