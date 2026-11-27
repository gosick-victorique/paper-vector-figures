"""Structural and paper-vs-slide density checks for SVG figures."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SLIDE_VERB_RE = re.compile(
    r'\b(?:bypasses|omits|restores|skips|reuses|sent\s+only|kept\s+out|never\s+re-?enters?)\b',
    re.IGNORECASE,
)


def _num(val):
    if val is None:
        return 0.0
    m = re.match(r'^\s*([+-]?\d+(?:\.\d+)?)', str(val))
    return float(m.group(1)) if m else 0.0


def _path_stats(d):
    if not d:
        return 0.0, 0
    tokens = re.findall(r'[MLHVQCZmlhvqcz]|[-+]?\d*\.?\d+', d)
    pts = []
    cx, cy = 0.0, 0.0
    cmd = ''
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if re.match(r'^[A-Za-z]$', t):
            cmd = t
            i += 1
            continue
        try:
            if cmd in ('M', 'L') and i + 1 < len(tokens):
                cx, cy = float(tokens[i]), float(tokens[i + 1])
                pts.append((cx, cy))
                i += 2
            elif cmd in ('m', 'l') and i + 1 < len(tokens):
                cx += float(tokens[i])
                cy += float(tokens[i + 1])
                pts.append((cx, cy))
                i += 2
            elif cmd == 'H':
                cx = float(tokens[i])
                pts.append((cx, cy))
                i += 1
            elif cmd == 'h':
                cx += float(tokens[i])
                pts.append((cx, cy))
                i += 1
            elif cmd == 'V':
                cy = float(tokens[i])
                pts.append((cx, cy))
                i += 1
            elif cmd == 'v':
                cy += float(tokens[i])
                pts.append((cx, cy))
                i += 1
            elif cmd == 'Q' and i + 3 < len(tokens):
                mx, my = float(tokens[i]), float(tokens[i + 1])
                nx, ny = float(tokens[i + 2]), float(tokens[i + 3])
                pts.extend([((cx + mx) * 0.5, (cy + my) * 0.5), (nx, ny)])
                cx, cy = nx, ny
                i += 4
            elif cmd == 'C' and i + 5 < len(tokens):
                nx, ny = float(tokens[i + 4]), float(tokens[i + 5])
                pts.append((nx, ny))
                cx, cy = nx, ny
                i += 6
            else:
                i += 1
        except ValueError:
            i += 1
    segs = [((pts[k][0] - pts[k - 1][0]) ** 2 + (pts[k][1] - pts[k - 1][1]) ** 2) ** 0.5 for k in range(1, len(pts))]
    segs = [s for s in segs if s > 1.0]
    return sum(segs), max(0, len(segs) - 1)


def inspect(
    path,
    require_pure=False,
    max_prose_words=40,
    max_prose_labels=24,
    max_text_nodes=56,
    max_cards=8,
    max_wire_ratio=1.75,
):
    errors, warnings = [], []
    root = ET.parse(path).getroot()
    local = lambda tag: tag.rsplit('}', 1)[-1]
    tags = Counter(local(e.tag) for e in root.iter())
    if local(root.tag) != 'svg':
        errors.append('Root element is not svg')
    ids = Counter(e.get('id') for e in root.iter() if e.get('id'))
    for name, count in ids.items():
        if count > 1:
            errors.append(f'Duplicate ID: {name}')

    prose_words = 0
    prose_labels = 0
    slide_phrases = []
    container_cards = 0
    connector_len = 0.0
    dogleg_wires = []
    vb = [float(x) for x in re.split(r'[\s,]+', (root.get('viewBox') or '').strip()) if x]
    vb_width = vb[2] if len(vb) == 4 and vb[2] > 0 else 880.0
    canvas_area = (vb[2] * vb[3]) if len(vb) == 4 and vb[2] > 0 and vb[3] > 0 else 0.0
    in_defs = set()
    for dnode in root.iter():
        if local(dnode.tag) == 'defs':
            in_defs.update(dnode.iter())

    for e in root.iter():
        tag = local(e.tag)
        for key, value in e.attrib.items():
            if local(key).lower().startswith('on'):
                errors.append('Event-handler attribute found')
            for match in re.findall(r'url\(\s*[\'"]?#([^\s)\'\"]+)', value):
                if match not in ids:
                    errors.append(f'Missing reference: #{match}')
            if local(key) == 'href':
                if value.startswith('#') and value[1:] not in ids:
                    errors.append(f'Missing reference: {value}')
                elif not value.startswith(('#', 'data:')):
                    warnings.append(f'External resource: {value}')
        if tag == 'rect':
            w, h = _num(e.get('width')), _num(e.get('height'))
            # Exclude full-canvas background rect while counting large region/bento cards
            if w >= 150 and h >= 42 and (not canvas_area or w * h < 0.85 * canvas_area):
                container_cards += 1
        elif tag == 'line' and e not in in_defs:
            x1, y1 = _num(e.get('x1')), _num(e.get('y1'))
            x2, y2 = _num(e.get('x2')), _num(e.get('y2'))
            seg_len = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            has_marker = bool(e.get('marker-end') or e.get('marker-start'))
            if has_marker:
                connector_len += seg_len
        elif tag in ('path', 'polyline') and e not in in_defs:
            fill_val = (e.get('fill') or '').strip().lower()
            has_marker = bool(e.get('marker-end') or e.get('marker-start'))
            if fill_val in ('none', '') and (has_marker or tag == 'polyline' or e.get('stroke-dasharray')):
                plen, bends = (
                    _path_stats(e.get('d', ''))
                    if tag == 'path'
                    else _path_stats('M ' + (e.get('points') or '').replace(',', ' '))
                )
                if has_marker or bends >= 1:
                    connector_len += plen
                if (bends >= 2 and plen > 0.16 * vb_width) or (bends >= 1 and plen > 0.22 * vb_width):
                    dogleg_wires.append(f'{(e.get("d") or e.get("points") or "")[:36]} ({round(plen)}px, {bends} bends)')
        elif tag == 'text':
            full_text = ' '.join(''.join(e.itertext()).split())
            if not full_text:
                continue
            words = re.findall(r'[A-Za-z]{2,}', full_text)
            long_words = re.findall(r'[A-Za-z]{3,}', full_text)
            cjk = len(re.findall(r'[\u4e00-\u9fff]', full_text))
            prose_words += len(words) + round(cjk * 0.6)
            if long_words or cjk >= 2:
                prose_labels += 1
            if (len(words) >= 3 and SLIDE_VERB_RE.search(full_text)) or re.search(r'\([A-Za-z0-9\s×+-]{10,}\)', full_text):
                slide_phrases.append(full_text[:60])

    if tags['script']:
        errors.append('Script element found')
    for tag in ('image', 'foreignObject', 'filter'):
        if tags[tag]:
            warnings.append(f'{tags[tag]} {tag} element(s); inspect export behavior')
    if require_pure and (tags['image'] or tags['foreignObject']):
        errors.append('Pure-vector mode forbids image and foreignObject elements')
    if not root.get('viewBox'):
        warnings.append('No viewBox; check scaling')
    if not tags['text']:
        warnings.append('No editable text elements; labels may be outlines or absent')
    if prose_labels > max_prose_labels or tags['text'] > max_text_nodes:
        warnings.append(
            f'High label density ({prose_labels} word labels / {tags["text"]} text nodes; limits {max_prose_labels}/{max_text_nodes}): risk of PPT/slide-deck clutter; offload commentary to caption'
        )
    if prose_words > max_prose_words:
        warnings.append(f'High natural-language word count ({prose_words} > {max_prose_words}): restrict canvas text to 1-2 word nouns, math symbols, and operator glyphs')
    if container_cards > max_cards:
        warnings.append(f'Bento-card container density ({container_cards} large rects > {max_cards}): prefer open white canvas over nested region/banner cards')
    wire_ratio = round(connector_len / vb_width, 2) if vb_width > 0 else 0.0
    if slide_phrases:
        warnings.append(f'Slide-like commentary/disclaimer text detected ({len(slide_phrases)}): e.g. "{slide_phrases[0]}" -> move to caption or operator graph')
    if dogleg_wires:
        warnings.append(
            f'Long multi-bend PCB routing wire(s) detected ({len(dogleg_wires)}): e.g. "{dogleg_wires[0]}" -> replace wrap-around/cross-panel traces with local color-coded port badges and compact inline operators'
        )
    if wire_ratio > max_wire_ratio:
        warnings.append(
            f'High connector wire-to-width ratio ({wire_ratio} > {max_wire_ratio}): risk of wire-heavy circuit-board look; enlarge tensor/spatial bodies and abut operators (gap <= 18px)'
        )

    return dict(
        file=str(path),
        elements=dict(tags),
        density=dict(
            text_nodes=tags['text'],
            prose_labels=prose_labels,
            prose_words=prose_words,
            large_cards=container_cards,
            wire_ratio=wire_ratio,
            dogleg_wires=dogleg_wires[:5],
            slide_phrases=slide_phrases[:5],
        ),
        errors=errors,
        warnings=warnings,
        note='Structural + paper-density check; render and visually inspect at target column width before delivery.',
    )


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('svg', type=Path)
    p.add_argument('--require-pure', action='store_true')
    args = p.parse_args()
    try:
        result = inspect(args.svg, args.require_pure)
    except (OSError, ET.ParseError) as exc:
        result = {'errors': [str(exc)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result['errors'] else 0)
