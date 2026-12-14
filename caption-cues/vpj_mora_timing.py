"""Generic caption cue helpers extracted as a standalone module.
Fictional / non-personal. No original project paths or identities.
"""
import re

def chunk_text_for_cues(text: str):
    raw_chunks = [c for c in re.split('(\\n|[、。！？\\s]+)', text) if c]
    chunks = []
    for ch in raw_chunks:
        if ch in ('\n',) or not ch.strip():
            if chunks:
                chunks[-1] += ch
        elif re.fullmatch('[、。！？]+', ch) and chunks:
            chunks[-1] += ch
        else:
            chunks.append(ch)
    return chunks

def cues_for_spans(text: str, span_slice: list):
    chunks = chunk_text_for_cues(text)
    if not chunks or not span_slice:
        return []
    weights = [max(1, len(re.sub('[\\s、。！？\\n]', '', c))) for c in chunks]
    total_w = sum(weights)
    n_moras = len(span_slice)
    cues = []
    acc = 0
    for chunk, w in zip(chunks, weights):
        i0 = min(n_moras - 1, int(round(n_moras * acc / total_w)))
        acc += w
        i1 = max(i0, min(n_moras - 1, int(round(n_moras * acc / total_w)) - 1))
        cues.append({'text': chunk, 'start_sec': round(span_slice[i0][0], 3), 'end_sec': round(span_slice[i1][1], 3)})
    return cues
