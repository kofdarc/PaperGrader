"""Ordered rubric segmentation with source offsets and explicit uncertainty."""
import re
import unicodedata

ORDER = ['introduction', 'national', 'international', 'resolutions']
PATTERNS = {
    'introduction': r'introduction|background|overview|issue background|background of (?:the )?(?:issue|topic)',
    'national': r'national (?:position|policy|policies|actions?)|country(?:\x27s)? (?:position|policy)|domestic (?:policy|actions?)',
    'international': r'international (?:position|policy|actions?|efforts)|past international actions?|international community',
    'resolutions': r'(?:proposed |possible |suggested )?(?:solutions|resolutions)|recommendations|proposals|future actions?',
    'references': r'(?:following )?(?:references?|sources|resources)(?: page)?|bibliography|works? cited|works consulted(?: and additional sources)?',
}
META = re.compile(r'(?i)\b(?:committee|country|topic|delegation|delegate\s*(?:id|number)|position paper)\s*[:：]')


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


def source_boundary(text):
    offset = 0
    for line in text.splitlines(keepends=True):
        if heading(line) == 'references':
            return offset, offset + len(line), 'heading'
        # Also support an explicit label followed immediately by its first citation.
        match = re.match(r'^\s*(?:References?|Sources|Resources|Bibliography|Works? Cited)\s*[:：]\s*', line, re.I)
        if match:
            return offset, offset + match.end(), 'heading'
        # A repeated paper header may have swallowed a trailing references label.
        match = re.search(r'\b(?:References|Sources|Bibliography|Works Cited)\s*[:：]\s*$', line, re.I)
        if match and META.search(line[:match.start()]):
            return offset + match.start(), offset + match.end(), 'heading'
        offset += len(line)
    # Conservative fallback: a terminal run of citation-like paragraphs, after body text.
    blocks = list(re.finditer(r'\S[\s\S]*?(?=\n\s*\n|\Z)', text))
    for i in range(2, len(blocks)):
        tail = blocks[i:]
        citation_like = [mla_signals(b.group()) >= 1 and len(tokens(b.group())) < 90 for b in tail]
        if sum(citation_like) >= 2 and sum(citation_like) / len(tail) >= .7 and citation_like[0]:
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


def body_blocks(text, end):
    """Keep offsets into original redacted text, with headings as hard anchors."""
    blocks, extras, pending, encountered = [], [], None, []
    for match in re.finditer(r'\S[\s\S]*?(?=\n\s*\n|\Z)', text[:end]):
        raw = match.group().strip()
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
                if metadata_block(value) or (len(tokens(value)) < 12 and not pending):
                    extras.append(value)
                else:
                    blocks.append(dict(text=value, start=body_parts[0][1], end=body_parts[-1][2], anchor=pending))
                    pending = None
    return blocks, extras, encountered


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
    sections['unassigned'] = '\n\n'.join(extras)
    all_anchored = all(blocks[start]['anchor'] == ORDER[state]
                       for state, start in enumerate((0,) + bounds[:-1]))
    method = 'ordered_headings' if all_anchored else ('ordered_paragraphs' if len(blocks) == 4 else 'ordered_cues')
    if method == 'ordered_cues':
        diagnostics['flags'].append('inferred_multiple_paragraph_boundaries')
    return sections, method, diagnostics
