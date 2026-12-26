"""Publication craft, structural, port-closure, Teaser anti-poster, and quantitative evidence checks for SVG figures."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from math import hypot
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SLIDE_VERB_RE = re.compile(
    r'\b(?:bypasses|omits|restores|skips|reuses|sent\s+only|kept\s+out|never\s+re-?enters?)\b',
    re.IGNORECASE,
)

FORMULA_OPERATOR_RE = re.compile(
    r'(?:\\(?:sum|prod|sqrt|sigma|Rightarrow|implies|subset|subseteq|in|notin|circ|argmax|argmin|frac|equiv|approx|leq|geq)\b'
    r'|[=≈≠≤≥∑∏√σ⇒⊂⊆∈∉∘])'
)

PLAIN_TEXT_FORMULA_RE = re.compile(
    r'(?:[αβγδεζηθλμνξπρστφχψωΔΘΛΠΣΦΨΩ]\s*[=≈≠≤≥≡]'
    r'|\b(?:sigmoid|softmax|argmax|argmin|log|exp)\s*\('
    r'|\b[A-Za-z]_[A-Za-z0-9]+\b)'
)

VERDICT_BADGE_RE = re.compile(r'[❌✅✗✓✘✔☑☒]')

HYPE_SLOGAN_RE = re.compile(
    r'(?i)\b(?:sota|breakthrough|revolutionary|amazing|perfect|unbeatable|blazing[- ]fast)\b'
    r'|(?:collapse|fast|better|faster|best|win|shift)\s*[!！]+'
)

EXCLAMATION_RE = re.compile(r'[!！]+')

TERMINAL_ABBR_RE = re.compile(r'(?:\b(?:vs|et\s+al|e\.g|i\.e|etc|cf|fig|tab|sec|eq|alg|no)|\d)\.\s*$', re.IGNORECASE)

ARCHITECTURE_LEAKAGE_RE = re.compile(
    r'(?i)(?:\b(?:image|text|prompt|vision|visual|feature|video|audio)\s+(?:encoder|decoder)\b'
    r'|\b(?:shared\s+)?frozen\s+(?:vit|backbone|encoder|decoder|weights|llm|vlm|model)\b'
    r'|\b(?:backbone|lora|adapter\s+(?:module|layer|block)|transformer\s+(?:block|layer|encoder|decoder)'
    r'|conv(?:olution(?:al)?)?\s+(?:block|layer)|res(?:idual)?\s*block|mlp\s*(?:head|block|layer)'
    r'|ffn|feed[- ]?forward\s+network|layer\s*norm|batch\s*norm'
    r'|cross[- ]attention(?:\s+(?:layer|block|module))?|self[- ]attention(?:\s+(?:layer|block|module))?'
    r'|memory\s+(?:bank|attention|encoder)|(?:detection|segmentation|classification|prediction|projection|dpt|regression)\s+head'
    r'|feature\s+pyramid|fpn|u-?net|token\s+recovery|dense\s+recovery|recovery\s*:\s*(?:once|per\s+read)'
    r'|loss\s+(?:function|term)|backprop(?:agation)?|gradient\s+(?:descent|update|flow)'
    r'|training\s+(?:loop|pipeline|stage)|inference\s+pipeline)\b)'
    r'|(?:图像编码器|文本编码器|视觉编码器|特征编码器|掩码解码器|解码器模块|编码器模块|主干网络|冻结主干|特征提取器|特征金字塔|注意力层|交叉注意力|自注意力|微调模块|适配器模块|投影头|检测头|分割头|分类头|损失函数|反向传播|梯度更新|训练流程|推理流水线)'
)

QUALITATIVE_GALLERY_HEADER_RE = re.compile(
    r'(?i)\b(?:qualitative\s+(?:results?|comparisons?|examples?|evaluation)'
    r'|visual\s+(?:results?|comparisons?)'
    r'|downstream\s+(?:results?|outputs?|predictions?)'
    r'|benchmark\s+(?:results?|comparison)'
    r'|sota\s+comparison)\b'
    r'|(?:定性结果|定性对比|可视化结果|下游任务结果|实验结果对比|效果展示)'
)

DOWNSTREAM_TASK_LABEL_RE = re.compile(
    r'(?i)\b(?:classification|object\s+detection|semantic\s+segmentation|instance\s+segmentation'
    r'|panoptic\s+segmentation|depth\s+estimation|pose\s+estimation|3d\s+reconstruction'
    r'|image\s+captioning|visual\s+grounding|video\s+tracking)\b'
    r'|(?:图像分类|目标检测|语义分割|实例分割|深度估计|姿态估计)'
)

ARCHITECTURE_PRIMITIVES = frozenset({'tapered_block', 'scope_sleeve', 'module_box'})

METHOD_SOLUTION_LEAKAGE_RE = re.compile(
    r'(?i)\b(?:our\s+(?:method|approach|framework|model|paradigm|core\s+idea|idea|solution|mechanism|algorithm|pipeline|system|design)'
    r'|proposed\s+(?:method|approach|framework|model|mechanism|solution|idea)|ours)\b'
    r'|(?:本文方法|我们的方法|本文核心思想|核心思想对比|所提方法|本文方案|本文框架|本文机制|我们提出)'
)

BENCHMARK_RESULTS_LEAKAGE_RE = re.compile(
    r'(?i)(?:\bon\s+(?:celeba(?:-hq)?|imagenet(?:-1k)?|coco|ade20k|magicbrush|cifar(?:-?10|-?100)?|mmmu|textvqa|vqav2|laion|ffhq)\b'
    r'|\b(?:sota\s+baselines?|benchmark\s+(?:table|leaderboard|comparison|results?)|quantitative\s+(?:results?|comparison))\b)'
    r'|(?:定量实验结果|基准数据集对比|跑分对比)'
)

POLICY_PATH = Path(__file__).resolve().parent.parent / 'references' / 'styles' / 'visual-first-v2.json'


def _load_profile(profile_name: str | None, role: str | None = None) -> tuple[str, dict]:
    if not POLICY_PATH.exists():
        raise FileNotFoundError(f'Missing policy file: {POLICY_PATH}')
    data = json.loads(POLICY_PATH.read_text(encoding='utf-8'))
    profiles = data.get('profiles', {})
    default_teaser = str(data.get('default_teaser_profile') or 'problem_motivation_teaser')
    name = profile_name or (default_teaser if role == 'teaser' else 'method_overview')
    if name not in profiles:
        raise ValueError(f'Unknown policy profile {name!r}; valid profiles: {sorted(profiles)}')
    return name, dict(profiles[name])


def _load_evidence_ledger(instance_path: Path | None) -> dict[str, dict]:
    if not instance_path or not instance_path.exists():
        return {}
    raw = json.loads(instance_path.read_text(encoding='utf-8-sig'))
    ledger = raw.get('evidence_ledger') or raw.get('values', {}).get('evidence_ledger')
    if not ledger and isinstance(raw.get('evidence'), list):
        ledger = [it for it in raw['evidence'] if isinstance(it, dict) and 'id' in it and 'value' in it]
    if isinstance(ledger, list):
        return {str(item['id']): item for item in ledger if isinstance(item, dict) and item.get('id')}
    if isinstance(ledger, dict):
        return {str(k): v for k, v in ledger.items() if isinstance(v, dict)}
    return {}


def _compile_quarantine_term(term: str) -> re.Pattern[str]:
    escaped = re.sub(r'\\ ', r'\\s+', re.escape(' '.join(term.split())))
    prefix = r'\b' if re.match(r'^[A-Za-z0-9]', term) else ''
    suffix = r'\b' if re.search(r'[A-Za-z0-9]$', term) else ''
    return re.compile(f'(?i){prefix}{escaped}{suffix}')


def _load_teaser_quarantine(instance_path: Path | None) -> list[tuple[str, re.Pattern[str]]]:
    if not instance_path or not instance_path.exists():
        return []
    raw = json.loads(instance_path.read_text(encoding='utf-8-sig'))
    q_obj = raw.get('teaser_quarantine') or {}
    terms_raw = (
        (q_obj.get('forbidden_terms') if isinstance(q_obj, dict) else None)
        or raw.get('forbidden_method_terms')
        or []
    )
    compiled: list[tuple[str, re.Pattern[str]]] = []
    for t in terms_raw:
        s = str(t or '').strip()
        if len(s) >= 2:
            compiled.append((s, _compile_quarantine_term(s)))
    return compiled


def _load_competitor_names(instance_path: Path | None) -> list[tuple[str, re.Pattern[str]]]:
    if not instance_path or not instance_path.exists():
        return []
    raw = json.loads(instance_path.read_text(encoding='utf-8-sig'))
    q_obj = raw.get('teaser_quarantine') or {}
    names_raw = (
        (q_obj.get('competitor_names') if isinstance(q_obj, dict) else None)
        or raw.get('forbidden_competitor_names')
        or []
    )
    compiled: list[tuple[str, re.Pattern[str]]] = []
    for t in names_raw:
        s = str(t or '').strip()
        if len(s) >= 2:
            compiled.append((s, _compile_quarantine_term(s)))
    return compiled


def _is_nonwhite_pastel(fill_val: str | None) -> bool:
    if not fill_val:
        return False
    s = fill_val.strip().upper()
    if s in ('NONE', 'TRANSPARENT', '#FFFFFF', '#FFF', 'WHITE'):
        return False
    m = re.match(r'^#([0-9A-F]{6})$', s)
    if not m:
        return False
    hx = m.group(1)
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    mx, mn = max(r, g, b), min(r, g, b)
    sat = 0.0 if mx == 0 else (mx - mn) / mx
    return mx >= 0.86 and not (mx >= 0.985 and sat < 0.015)


def _hex_luma(color_val: str | None) -> float | None:
    """Return Rec. 709 sRGB grayscale luma in [0, 1] for a #RRGGBB or #RGB hex string."""
    if not color_val:
        return None
    s = color_val.strip().upper()
    m6 = re.match(r'^#([0-9A-F]{6})$', s)
    if m6:
        hx = m6.group(1)
        r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    m3 = re.match(r'^#([0-9A-F]{3})$', s)
    if m3:
        hx = m3.group(1)
        r, g, b = int(hx[0] * 2, 16) / 255.0, int(hx[1] * 2, 16) / 255.0, int(hx[2] * 2, 16) / 255.0
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    return None


def _dash_signature(dash_val: str | None) -> str:
    """Classify SVG stroke-dasharray into grayscale-separable line pattern buckets."""
    if not dash_val or dash_val.strip().lower() in ('none', ''):
        return 'solid'
    nums = [float(x) for x in re.findall(r'\d*\.?\d+', dash_val)]
    if not nums or nums[0] <= 0:
        return 'solid'
    on_len = nums[0]
    off_len = nums[1] if len(nums) > 1 and nums[1] > 0 else on_len
    if on_len <= off_len * 0.95:
        return 'short_dot'
    if on_len >= off_len * 1.60:
        return 'long_dash'
    return 'medium_dash'


def write_grayscale_svg(src_path: Path, dst_path: Path) -> Path:
    """Write a Rec. 709 grayscale preview copy of an SVG (zero external dependencies)."""
    raw = src_path.read_text(encoding='utf-8')

    def _to_gray(match: re.Match[str]) -> str:
        hx = match.group(1)
        r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
        y = max(0, min(255, round(0.2126 * r + 0.7152 * g + 0.0722 * b)))
        return f'#{y:02X}{y:02X}{y:02X}'

    converted = re.sub(r'#([0-9A-Fa-f]{6})\b', _to_gray, raw)
    converted = re.sub(
        r'<image\b(?![^>]*filter\s*=)',
        '<image style="filter:grayscale(100%)"',
        converted,
    )
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text(converted, encoding='utf-8')
    return dst_path


def _rect_union_area(rects: list[tuple[float, float, float, float]]) -> float:
    if not rects:
        return 0.0
    xs = sorted({x for x1, _, x2, _ in rects for x in (x1, x2)})
    ys = sorted({y for _, y1, _, y2 in rects for y in (y1, y2)})
    area = 0.0
    for ix in range(len(xs) - 1):
        xm = (xs[ix] + xs[ix + 1]) * 0.5
        dx = xs[ix + 1] - xs[ix]
        for iy in range(len(ys) - 1):
            ym = (ys[iy] + ys[iy + 1]) * 0.5
            if any(x1 <= xm <= x2 and y1 <= ym <= y2 for x1, y1, x2, y2 in rects):
                area += dx * (ys[iy + 1] - ys[iy])
    return area


def _num(val, default: float = 0.0) -> float:
    if val is None:
        return default
    m = re.match(r'^\s*([+-]?\d+(?:\.\d+)?)', str(val))
    return float(m.group(1)) if m else default


def _parse_mm(val) -> float | None:
    if not val:
        return None
    m = re.match(r'^\s*([+-]?\d+(?:\.\d+)?)\s*mm\s*$', str(val), re.IGNORECASE)
    return float(m.group(1)) if m else None


def _path_points(d: str) -> list[tuple[float, float]]:
    if not d:
        return []
    tokens = re.findall(r'[MLHVQCSTAZmlhvqcstaz]|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', d)
    pts: list[tuple[float, float]] = []
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0
    cmd = ''
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if re.match(r'^[A-Za-z]$', t):
            cmd = t
            i += 1
            if cmd in ('Z', 'z'):
                cx, cy = sx, sy
                pts.append((cx, cy))
            continue
        try:
            if cmd == 'M' and i + 1 < len(tokens):
                cx, cy = float(tokens[i]), float(tokens[i + 1])
                sx, sy = cx, cy
                pts.append((cx, cy))
                cmd = 'L'
                i += 2
            elif cmd == 'm' and i + 1 < len(tokens):
                cx += float(tokens[i])
                cy += float(tokens[i + 1])
                sx, sy = cx, cy
                pts.append((cx, cy))
                cmd = 'l'
                i += 2
            elif cmd in ('L', 'T') and i + 1 < len(tokens):
                cx, cy = float(tokens[i]), float(tokens[i + 1])
                pts.append((cx, cy))
                i += 2
            elif cmd in ('l', 't') and i + 1 < len(tokens):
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
            elif cmd in ('Q', 'S') and i + 3 < len(tokens):
                mx, my = float(tokens[i]), float(tokens[i + 1])
                nx, ny = float(tokens[i + 2]), float(tokens[i + 3])
                pts.extend([((cx + mx) * 0.5, (cy + my) * 0.5), (nx, ny)])
                cx, cy = nx, ny
                i += 4
            elif cmd in ('q', 's') and i + 3 < len(tokens):
                mx, my = cx + float(tokens[i]), cy + float(tokens[i + 1])
                nx, ny = cx + float(tokens[i + 2]), cy + float(tokens[i + 3])
                pts.extend([((cx + mx) * 0.5, (cy + my) * 0.5), (nx, ny)])
                cx, cy = nx, ny
                i += 4
            elif cmd == 'C' and i + 5 < len(tokens):
                nx, ny = float(tokens[i + 4]), float(tokens[i + 5])
                pts.append((nx, ny))
                cx, cy = nx, ny
                i += 6
            elif cmd == 'c' and i + 5 < len(tokens):
                nx, ny = cx + float(tokens[i + 4]), cy + float(tokens[i + 5])
                pts.append((nx, ny))
                cx, cy = nx, ny
                i += 6
            elif cmd == 'A' and i + 6 < len(tokens):
                nx, ny = float(tokens[i + 5]), float(tokens[i + 6])
                pts.append((nx, ny))
                cx, cy = nx, ny
                i += 7
            elif cmd == 'a' and i + 6 < len(tokens):
                nx, ny = cx + float(tokens[i + 5]), cy + float(tokens[i + 6])
                pts.append((nx, ny))
                cx, cy = nx, ny
                i += 7
            else:
                i += 1
        except ValueError:
            i += 1
    return pts


def _path_stats(d: str) -> tuple[float, int, list[tuple[float, float]]]:
    pts = _path_points(d)
    segs = [hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]) for k in range(1, len(pts))]
    segs = [s for s in segs if s > 1.0]
    return sum(segs), max(0, len(segs) - 1), pts


def _load_algorithm_topology(instance_path: Path | None) -> dict:
    if not instance_path or not Path(instance_path).exists():
        return {}
    try:
        data = json.loads(Path(instance_path).read_text(encoding='utf-8-sig'))
        topo = data.get('algorithm_topology')
        return topo if isinstance(topo, dict) else {}
    except (OSError, ValueError):
        return {}


def inspect(
    path,
    require_pure: bool = False,
    width_mm: float | None = None,
    profile: str | None = None,
    role: str | None = None,
    instance_path: Path | None = None,
    max_prose_words: int = 64,
    max_prose_labels: int = 34,
    max_text_nodes: int = 68,
    max_cards: int = 10,
    max_wire_ratio: float = 1.90,
    min_label_pt: float = 6.2,
    min_script_pt: float = 5.6,
    max_bold700_ratio: float = 0.35,
):
    profile_name, prof = _load_profile(profile, role=role)
    figure_role = str(prof.get('figure_role', 'method_overview'))
    is_teaser = figure_role == 'teaser'
    strict_profile = bool(prof.get('strict_errors', False))
    evidence_ledger = _load_evidence_ledger(instance_path)
    quarantine_patterns = _load_teaser_quarantine(instance_path)
    competitor_patterns = _load_competitor_names(instance_path)
    algorithm_topology = _load_algorithm_topology(instance_path)

    violations: list[dict] = []
    errors: list[str] = []
    warnings: list[str] = []
    root = ET.parse(path).getroot()
    local = lambda tag: tag.rsplit('}', 1)[-1]
    tags = Counter(local(e.tag) for e in root.iter())
    if local(root.tag) != 'svg':
        errors.append('Root element is not svg')

    parent_map = {child: parent for parent in root.iter() for child in parent}
    ids = Counter(e.get('id') for e in root.iter() if e.get('id'))
    for name, count in ids.items():
        if count > 1:
            errors.append(f'Duplicate ID: {name}')

    # Index clipPath rects/paths in <defs> so clipped <use> panels contribute accurate phenomenon area & rounded-clip audits
    clip_rects: dict[str, tuple[float, float, float, float]] = {}
    rounded_clip_ids: set[str] = set()
    vb = [float(x) for x in re.split(r'[\s,]+', (root.get('viewBox') or '').strip()) if x]
    vb_width = vb[2] if len(vb) == 4 and vb[2] > 0 else 880.0
    canvas_area = (vb[2] * vb[3]) if len(vb) == 4 and vb[2] > 0 and vb[3] > 0 else 0.0
    resolved_mm = width_mm or _parse_mm(root.get('width')) or 177.0
    units_to_pt = (resolved_mm / vb_width) * (72.0 / 25.4) if vb_width > 0 else 0.57
    mm_per_unit = (resolved_mm / vb_width) if vb_width > 0 else (177.0 / 960.0)

    in_defs: set[ET.Element] = set()
    defs_image_hashes: dict[str, str] = {}
    math_subtrees: set[ET.Element] = set()
    math_fragment_count = 0
    math_glyph_paths = 0
    script_structure_count = 0
    formula_expression_count = 0
    equation_operator_count = 0
    formula_expression_ids: list[str] = []
    display_equation_count = 0
    min_math_glyph_pt: float | None = None
    small_math_glyphs: list[str] = []

    for dnode in root.iter():
        if local(dnode.tag) == 'clipPath' and dnode.get('id'):
            cid_val = dnode.get('id') or ''
            crects = [ch for ch in dnode if local(ch.tag) == 'rect']
            if crects:
                r0 = crects[0]
                cx, cy, cw, ch = _num(r0.get('x')), _num(r0.get('y')), _num(r0.get('width')), _num(r0.get('height'))
                if cw > 0 and ch > 0:
                    clip_rects[cid_val] = (cx, cy, cx + cw, cy + ch)
                if _num(r0.get('rx')) > 0.01 or _num(r0.get('ry')) > 0.01:
                    rounded_clip_ids.add(cid_val)
            for cpath in (ch for ch in dnode if local(ch.tag) == 'path'):
                if re.search(r'[AaQqCcSsTt]', cpath.get('d') or ''):
                    rounded_clip_ids.add(cid_val)
        if local(dnode.tag) == 'defs':
            in_defs.update(dnode.iter())
            for din in dnode.iter():
                if local(din.tag) == 'image' and din.get('id'):
                    ihref = (din.get('href') or din.get('{http://www.w3.org/1999/xlink}href') or '').strip()
                    iscene = (din.get('data-scene-id') or '').strip()
                    defs_image_hashes[din.get('id') or ''] = iscene or (f'len:{len(ihref)}:{ihref[:64]}:{ihref[-64:]}' if ihref else (din.get('id') or ''))
        elif local(dnode.tag) == 'svg' and dnode is not root and (
            dnode.get('data-math-role') or dnode.get('aria-label') or any(ch.get('data-mml-node') == 'math' for ch in dnode.iter())
        ):
            if dnode in in_defs or dnode in math_subtrees:
                continue
            math_subtrees.update(dnode.iter())
            math_fragment_count += 1
            pnode = parent_map.get(dnode)
            expr_id = dnode.get('data-id') or (pnode.get('data-id') if pnode is not None else None) or f'math-{math_fragment_count}'
            tex_src = dnode.get('aria-label') or ''
            op_hits = FORMULA_OPERATOR_RE.findall(tex_src)
            has_mml_sqrt = False
            for sub in dnode.iter():
                if sub.get('data-c') and local(sub.tag) in ('path', 'use'):
                    math_glyph_paths += 1
                mml = sub.get('data-mml-node') or ''
                if mml in ('msub', 'msup', 'msubsup', 'munder', 'mover', 'munderover'):
                    script_structure_count += 1
                if mml in ('msqrt', 'mroot', 'mfrac'):
                    has_mml_sqrt = True
            expr_ops = len(op_hits) + (1 if (has_mml_sqrt and not op_hits) else 0)
            equation_operator_count += expr_ops
            if expr_ops > 0 or dnode.get('data-math-role') in ('display_equation', 'derivation'):
                formula_expression_count += 1
                formula_expression_ids.append(expr_id)
            if dnode.get('data-math-role') in ('display_equation', 'derivation'):
                display_equation_count += 1
            mvb = [float(x) for x in re.split(r'[\s,]+', (dnode.get('viewBox') or '').strip()) if x]
            mh = _num(dnode.get('height'), 0.0)
            if len(mvb) == 4 and mvb[3] > 0 and mh > 0:
                base_em_units = mh * (1000.0 / mvb[3])
                base_pt = base_em_units * units_to_pt

                def _walk_scale(el: ET.Element, cur_scale: float) -> float:
                    tf = el.get('transform') or ''
                    for sm in re.finditer(r'scale\(\s*([+-]?\d*\.?\d+)(?:\s*,\s*([+-]?\d*\.?\d+))?\s*\)', tf):
                        sx = abs(float(sm.group(1)))
                        sy = abs(float(sm.group(2))) if sm.group(2) is not None else sx
                        s = min(sx, sy)
                        if s > 0:
                            cur_scale *= s
                    deepest = cur_scale if local(el.tag) in ('path', 'rect', 'use') else 1.0
                    for ch in el:
                        deepest = min(deepest, _walk_scale(ch, cur_scale))
                    return deepest

                min_s = _walk_scale(dnode, 1.0)
                eff_pt = round(base_pt * min_s, 2)
                if min_math_glyph_pt is None or eff_pt < min_math_glyph_pt:
                    min_math_glyph_pt = eff_pt
                if eff_pt < 4.2:
                    label_tex = (dnode.get('aria-label') or 'math')[:24]
                    small_math_glyphs.append(f'{label_tex} (min glyph ~{eff_pt:.2f}pt)')

    prose_words = 0
    prose_labels = 0
    total_text_tokens = 0
    visible_text_chars = 0
    slide_phrases: list[str] = []
    container_cards = 0
    semantic_zones = 0
    pastel_zone_rects: list[tuple[float, float, float, float]] = []
    pastel_zone_ids: list[str] = []
    pill_badge_ids: list[str] = []
    cloned_barcode_ids: list[str] = []
    verdict_badge_ids: list[str] = []
    hype_slogan_ids: list[str] = []
    overexplain_label_ids: list[str] = []
    unverified_metric_ids: list[str] = []
    rounded_media_clip_ids: list[str] = []
    coarse_mask_polygon_ids: list[str] = []
    axisless_bar_chart_ids: list[str] = []
    coordinate_plot_ids: list[str] = []
    coordinate_plot_elements: set[ET.Element] = set()
    architecture_leakage_ids: list[str] = []
    method_solution_leakage_ids: list[str] = []
    internal_mechanism_leakage_ids: list[str] = []
    competitor_name_leakage_ids: list[str] = []
    benchmark_result_leakage_ids: list[str] = []
    qualitative_result_ids: list[str] = []
    downstream_task_hits: dict[str, str] = {}
    open_axis_segments: list[tuple[str, float, float, float, float]] = []
    media_panels: list[tuple[str, float, float, float, float]] = []
    fragment_rects: list[tuple[float, float, float, float]] = []
    positioned_texts: list[dict] = []
    phenomenon_rects: list[tuple[float, float, float, float]] = []
    pure_phenomenon_rects: list[tuple[float, float, float, float]] = []
    concept_surface_count = 0
    concept_surface_ids: list[str] = []
    concept_rects: list[tuple[float, float, float, float]] = []
    rounded_concept_ids: list[str] = []
    panel_scene_keys: list[tuple[str, str]] = []
    progressive_steps: set[str] = set()
    composition_mode = (root.get('data-composition-mode') or prof.get('default_composition_mode') or 'narrative_visual').strip()
    visible_connector_count = 0
    connector_len = 0.0
    all_connector_len = 0.0
    dashed_connector_count = 0
    dashed_orthogonal_wires: list[str] = []
    dogleg_wires: list[str] = []
    bound_connections = 0
    connector_role_styles: dict[str, set[tuple[str, str, float]]] = {}
    unchecked_free_paths = 0
    hex_colors: set[str] = set()
    stroke_widths: set[float] = set()
    text_total = 0
    bold700_count = 0
    fake_tspan_math = 0
    small_texts: list[str] = []
    small_scripts: list[str] = []
    port_emits: dict[str, list[tuple[str, str]]] = {}
    port_consumes: dict[str, list[tuple[str, str]]] = {}

    def _ancestor_purpose(el: ET.Element) -> str:
        cur: ET.Element | None = el
        while cur is not None:
            vp = cur.get('data-visual-purpose')
            if vp:
                return vp
            cur = parent_map.get(cur)
        return ''

    def _is_fragment_element(el: ET.Element, w_u: float, h_u: float) -> bool:
        if w_u * mm_per_unit <= 8.5 and h_u * mm_per_unit <= 8.5:
            return True
        cur: ET.Element | None = el
        while cur is not None:
            if cur.get('data-evidence-role') == 'fragment' or cur.get('data-token-fragment') == 'true':
                return True
            cur = parent_map.get(cur)
        return False

    max_concept_rx_lim = (
        float(prof['max_concept_corner_radius_mm'])
        if prof.get('max_concept_corner_radius_mm') is not None
        else 999.0
    )

    def _shape_bbox_and_rounded(shape_el: ET.Element) -> tuple[tuple[float, float, float, float] | None, bool]:
        st = local(shape_el.tag)
        if st == 'rect':
            sx0, sy0, sw0, sh0 = _num(shape_el.get('x')), _num(shape_el.get('y')), _num(shape_el.get('width')), _num(shape_el.get('height'))
            rx_mm = max(_num(shape_el.get('rx')), _num(shape_el.get('ry'))) * mm_per_unit
            is_rnd = rx_mm > (max_concept_rx_lim + 0.01)
            return ((sx0, sy0, sx0 + sw0, sy0 + sh0) if sw0 > 0 and sh0 > 0 else None), is_rnd
        if st == 'polygon':
            nums_p = [float(v) for v in re.findall(r'[-+]?\d*\.?\d+', shape_el.get('points') or '')]
            if len(nums_p) >= 6:
                xs_p, ys_p = nums_p[0::2], nums_p[1::2]
                return (min(xs_p), min(ys_p), max(xs_p), max(ys_p)), False
        if st == 'path':
            d_raw = shape_el.get('d') or ''
            p_pts = _path_points(d_raw)
            is_rnd = bool(re.search(r'[AaQqCcSsTt]', d_raw)) and max_concept_rx_lim <= 0.01
            if len(p_pts) >= 3:
                xs_p = [pt[0] for pt in p_pts]
                ys_p = [pt[1] for pt in p_pts]
                if max(xs_p) > min(xs_p) and max(ys_p) > min(ys_p):
                    return (min(xs_p), min(ys_p), max(xs_p), max(ys_p)), is_rnd
        return None, False

    for e in root.iter():
        if e in in_defs:
            continue
        tag = local(e.tag)

        if e.get('data-port-emit'):
            pkey = e.get('data-port-emit') or ''
            port_emits.setdefault(pkey, []).append((e.get('data-id') or tag, e.get('data-semantic-ref') or pkey))
        if e.get('data-port-consume'):
            pkey = e.get('data-port-consume') or ''
            port_consumes.setdefault(pkey, []).append((e.get('data-id') or tag, e.get('data-semantic-ref') or pkey))
        if e.get('data-connection-from') and e.get('data-connection-to'):
            bound_connections += 1

        if e.get('data-progression-step'):
            progressive_steps.add((e.get('data-progression-step') or '').strip())

        if e.get('data-visual-purpose') == 'concept':
            concept_surface_count += 1
            cs_id = e.get('data-id') or e.get('id') or f'concept-{concept_surface_count}'
            concept_surface_ids.append(cs_id)
            if tag in ('rect', 'polygon', 'path'):
                c_bb, c_rnd = _shape_bbox_and_rounded(e)
                if c_bb is not None:
                    concept_rects.append(c_bb)
                if c_rnd and cs_id not in rounded_concept_ids:
                    rounded_concept_ids.append(cs_id)
            else:
                for sub_r in e.iter():
                    if local(sub_r.tag) in ('rect', 'polygon', 'path'):
                        c_bb, c_rnd = _shape_bbox_and_rounded(sub_r)
                        if c_bb is not None:
                            concept_rects.append(c_bb)
                        if c_rnd and cs_id not in rounded_concept_ids:
                            rounded_concept_ids.append(cs_id)
        e_prim = (e.get('data-primitive') or '').strip()
        e_id_raw = (e.get('id') or '').strip()
        e_did_raw = (e.get('data-id') or e_id_raw or tag).strip()
        if (e_prim in ARCHITECTURE_PRIMITIVES or e.get('data-visual-purpose') == 'architecture') and e_did_raw not in architecture_leakage_ids:
            architecture_leakage_ids.append(e_did_raw)
        if (e_prim == 'teaser_concept_switch' or e.get('data-visual-purpose') == 'method-solution') and e_did_raw not in method_solution_leakage_ids:
            method_solution_leakage_ids.append(e_did_raw)
        if e.get('data-visual-purpose') == 'internal-mechanism' and e_did_raw not in internal_mechanism_leakage_ids:
            internal_mechanism_leakage_ids.append(e_did_raw)
        if e.get('data-visual-purpose') == 'qualitative-result' and e_did_raw not in qualitative_result_ids:
            qualitative_result_ids.append(e_did_raw)
        is_mpl_outer_group = (
            e_prim == 'scientific_plot_group'
            and any(
                ch is not e
                and (
                    (ch.get('data-primitive') or '').strip() == 'scientific_plot'
                    or bool(re.search(r'(?:^|[-_])axes_\d+$', (ch.get('id') or '').strip()))
                )
                for ch in e.iter()
            )
        )
        is_coord_plot_el = (
            not is_mpl_outer_group
            and (
                bool(e.get('data-plot-bbox'))
                or e.get('data-visual-purpose') == 'quantitative-evidence'
                or e_prim in ('scientific_plot', 'scientific_plot_group', 'chart', 'teaser_metric_strip')
                or e.get('data-chart-role') in ('metric-bar', 'zero-axis', 'axis-spine')
                or (tag == 'g' and bool(re.search(r'(?:^|[-_])axes_\d+$', e_id_raw)))
            )
        )
        if is_coord_plot_el:
            has_plot_ancestor = False
            anc_p = parent_map.get(e)
            while anc_p is not None:
                if anc_p in coordinate_plot_elements:
                    has_plot_ancestor = True
                    break
                anc_p = parent_map.get(anc_p)
            coordinate_plot_elements.add(e)
            if not has_plot_ancestor and e_did_raw not in coordinate_plot_ids:
                coordinate_plot_ids.append(e_did_raw)
        if e.get('clip-path') and _ancestor_purpose(e) in ('phenomenon', 'quantitative-evidence'):
            cm = re.search(r'#([^\s)\'\"]+)', e.get('clip-path') or '')
            if cm and cm.group(1) in clip_rects:
                cbox = clip_rects[cm.group(1)]
                phenomenon_rects.append(cbox)
                has_media_child = any(local(ch.tag) in ('image', 'use') for ch in e.iter())
                if _ancestor_purpose(e) == 'phenomenon' and has_media_child:
                    pure_phenomenon_rects.append(cbox)
                    p_el = parent_map.get(e)
                    mp_id = e.get('data-id') or (p_el.get('data-id') if p_el is not None else None) or cm.group(1)
                    c_w_u, c_h_u = cbox[2] - cbox[0], cbox[3] - cbox[1]
                    if _is_fragment_element(e, c_w_u, c_h_u):
                        fragment_rects.append(cbox)
                    else:
                        media_panels.append((mp_id, cbox[0], cbox[1], cbox[2], cbox[3]))
                        scene_key = (e.get('data-scene-id') or (p_el.get('data-scene-id') if p_el is not None else '') or '').strip()
                        if not scene_key:
                            for ch in e.iter():
                                if local(ch.tag) == 'use':
                                    uh = (ch.get('href') or ch.get('{http://www.w3.org/1999/xlink}href') or '').lstrip('#')
                                    if uh in defs_image_hashes:
                                        scene_key = defs_image_hashes[uh]
                                        break
                                elif local(ch.tag) == 'image':
                                    ih = (ch.get('href') or ch.get('{http://www.w3.org/1999/xlink}href') or '').strip()
                                    scene_key = (ch.get('data-scene-id') or '').strip() or (f'len:{len(ih)}:{ih[:64]}:{ih[-64:]}' if ih else mp_id)
                                    break
                        if scene_key:
                            panel_scene_keys.append((mp_id, scene_key))
                    if cm.group(1) in rounded_clip_ids and mp_id not in rounded_media_clip_ids:
                        rounded_media_clip_ids.append(mp_id)
        if e.get('data-plot-bbox') and e.get('data-visual-purpose') == 'quantitative-evidence':
            pb = [float(x) for x in re.split(r'[\s,]+', (e.get('data-plot-bbox') or '').strip()) if x]
            if len(pb) == 4 and pb[2] > 0 and pb[3] > 0:
                phenomenon_rects.append((pb[0], pb[1], pb[0] + pb[2], pb[1] + pb[3]))
        if e.get('data-primitive') == 'teaser_metric_strip':
            strip_id = e.get('data-id') or 'metric-strip'
            bar_children = [ch for ch in e.iter() if local(ch.tag) == 'rect' and ch.get('data-chart-role') == 'metric-bar']
            has_axes = e.get('data-has-axis-spines') == 'true'
            if len(bar_children) >= 2 and not has_axes:
                axisless_bar_chart_ids.append(strip_id)
        if e.get('data-strip-w') and e.get('data-visual-purpose') == 'quantitative-evidence':
            sx0 = _num(e.get('data-strip-x'))
            sw0 = _num(e.get('data-strip-w'))
            # Approximate strip vertical span from child bars/lines
            ys_bar = []
            for ch in e.iter():
                if local(ch.tag) == 'rect' and ch.get('data-chart-role') == 'metric-bar':
                    ys_bar.extend([_num(ch.get('y')), _num(ch.get('y')) + _num(ch.get('height'))])
                elif local(ch.tag) == 'line' and ch.get('data-chart-role') == 'zero-axis':
                    ys_bar.extend([_num(ch.get('y1')), _num(ch.get('y2'))])
            if sw0 > 0 and ys_bar:
                phenomenon_rects.append((sx0, min(ys_bar), sx0 + sw0, max(ys_bar)))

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
            if e not in math_subtrees and e.get('data-colormap') != 'true' and local(key) in ('fill', 'stroke'):
                for hcol in re.findall(r'#[0-9A-Fa-f]{6}\b', value):
                    hex_colors.add(hcol.upper())
            if e not in math_subtrees and local(key) == 'stroke-width':
                sw = round(_num(value), 2)
                if sw > 0:
                    stroke_widths.add(sw)

        if e in math_subtrees:
            continue

        if tag == 'g' and e.get('data-id'):
            gid = e.get('data-id') or ''
            gprim = (e.get('data-primitive') or '').strip()
            direct_rects = [ch for ch in e if local(ch.tag) == 'rect' and ch not in math_subtrees]
            sub_labels = [
                ch for ch in e.iter()
                if (local(ch.tag) == 'text' and ch not in math_subtrees and ''.join(ch.itertext()).strip())
                or (local(ch.tag) == 'svg' and ch is not root and (ch.get('data-math-role') or ch.get('aria-label')))
            ]
            if len(direct_rects) == 1 and len(sub_labels) == 1 and gprim not in (
                'patch_chip', 'patch_strip', 'scope_sleeve', 'teaser_contrast_panel', 'teaser_metric_strip',
                'stacked_thumbnails', 'concat_vector', 'ranked_selection', 'timeline_bar', 'paired_timeseries',
                'switch_gate', 'weighted_sum', 'zoom_inset', 'auxiliary_divider', 'junction_dot',
            ):
                r0 = direct_rects[0]
                rw, rh, rrx = _num(r0.get('width')), _num(r0.get('height')), _num(r0.get('rx'))
                rh_mm = rh * mm_per_unit
                has_box = ((r0.get('fill') or 'none').strip().lower() not in ('none', 'transparent', '#ffffff', '#fff', 'white')
                           or (r0.get('stroke') or 'none').strip().lower() not in ('none', 'transparent'))
                if rh > 0 and 2.2 <= rh_mm <= 5.5 and 0.85 <= (rw / rh) <= 5.5 and (rrx / rh) >= 0.18 and has_box:
                    pill_badge_ids.append(gid)
            all_g_rects = [ch for ch in e.iter() if local(ch.tag) == 'rect' and ch not in math_subtrees and ch not in in_defs]
            has_img = any(local(ch.tag) in ('image', 'use') for ch in e.iter())
            if not has_img and gprim not in (
                'patch_strip', 'annotated_matrix', 'chart', 'teaser_metric_strip', 'teaser_reversal_legend',
                'concat_vector', 'ranked_selection', 'timeline_bar', 'paired_timeseries',
                'stacked_thumbnails', 'weighted_sum', 'zoom_inset',
            ) and 3 <= len(all_g_rects) <= 9:
                cell_rects = [
                    (_num(r.get('x')), _num(r.get('y')), _num(r.get('width')), _num(r.get('height')))
                    for r in all_g_rects
                    if 4.0 <= _num(r.get('width')) <= 22.0 and 6.0 <= _num(r.get('height')) <= 20.0
                ]
                if 3 <= len(cell_rects) <= 8:
                    ys0 = [cy for _, cy, _, _ in cell_rects]
                    hs0 = [ch for _, _, _, ch in cell_rects]
                    ws0 = [cw for _, _, cw, _ in cell_rects]
                    if (max(ys0) - min(ys0)) <= 1.5 and (max(hs0) - min(hs0)) <= 1.5 and (max(ws0) - min(ws0)) <= 2.5 and not sub_labels:
                        cloned_barcode_ids.append(gid)

        if tag == 'rect':
            rx0, ry0 = _num(e.get('x')), _num(e.get('y'))
            w, h = _num(e.get('width')), _num(e.get('height'))
            if e.get('data-chart-role') == 'metric-bar':
                bar_id = e.get('data-id') or f'bar@{round(rx0)},{round(ry0)}'
                ev_id = (e.get('data-evidence-id') or '').strip()
                if not ev_id:
                    unverified_metric_ids.append(bar_id)
                else:
                    val_attr = _num(e.get('data-value'), 0.0)
                    span_attr = _num(e.get('data-domain-span'), 0.0)
                    scale_w = _num(e.get('data-scale-w'), 0.0)
                    if span_attr > 0 and scale_w > 0:
                        expected_w = abs(val_attr / span_attr) * scale_w
                        if abs(w - expected_w) > 0.45:
                            errors.append(
                                f'[Evidence:wrong-bar-length] Bar {bar_id} rendered width {w:.2f} != expected {expected_w:.2f} for value {val_attr}'
                            )
                            unverified_metric_ids.append(bar_id)
                    if evidence_ledger:
                        if ev_id not in evidence_ledger:
                            errors.append(f'[Evidence:missing-ledger-id] Bar {bar_id} references unknown evidence_id={ev_id!r}')
                            unverified_metric_ids.append(bar_id)
                        else:
                            led = evidence_ledger[ev_id]
                            prec = int(led.get('precision', 2))
                            tol = 0.55 * (10 ** (-prec))
                            if abs(val_attr - float(led['value'])) > tol:
                                errors.append(
                                    f'[Evidence:value-mismatch] Bar {bar_id} value {val_attr} != ledger {led["value"]} ({ev_id})'
                                )
                                unverified_metric_ids.append(bar_id)
            if _ancestor_purpose(e) == 'phenomenon' and w > 0 and h > 0 and not e.get('data-outcome-overlay'):
                if (e.get('fill') or '').upper() != '#FFFFFF':
                    phenomenon_rects.append((rx0, ry0, rx0 + w, ry0 + h))
                    if prof.get('max_coordinate_plots') != 0:
                        pure_phenomenon_rects.append((rx0, ry0, rx0 + w, ry0 + h))
            if e.get('data-zone') in ('semantic', 'sleeve'):
                semantic_zones += 1
            elif w >= 150 and h >= 42 and (not canvas_area or w * h < 0.85 * canvas_area) and not e.get('data-outcome-overlay'):
                p_el_card = parent_map.get(e)
                is_media_border = (
                    (e.get('fill') or 'none').strip().lower() in ('none', 'transparent')
                    and _ancestor_purpose(e) == 'phenomenon'
                    and p_el_card is not None
                    and any(local(ch.tag) in ('image', 'use') for ch in p_el_card.iter())
                )
                if not is_media_border and (e.get('stroke') or 'none').strip().lower() != 'none':
                    container_cards += 1
            allowed_c_rx = max(0.01, float(prof.get('max_concept_corner_radius_mm') or 0.0) + 0.02)
            is_atomic_concept_surface = (
                (e.get('data-visual-purpose') == 'concept' or _ancestor_purpose(e) == 'concept')
                and (_num(e.get('rx')) * mm_per_unit) <= allowed_c_rx
                and (_num(e.get('ry')) * mm_per_unit) <= allowed_c_rx
                and canvas_area > 0
                and (w * h) <= 0.12 * canvas_area
            )
            if canvas_area > 0 and (0.03 * canvas_area) <= (w * h) < (0.85 * canvas_area) and e.get('data-zone') != 'sleeve' and not is_atomic_concept_surface:
                if _is_nonwhite_pastel(e.get('fill')) and e.get('data-chart-role') != 'metric-bar':
                    p_el = parent_map.get(e)
                    zid = e.get('data-id') or (p_el.get('data-id') if p_el is not None else None) or f'rect@{round(rx0)},{round(ry0)}'
                    pastel_zone_rects.append((rx0, ry0, rx0 + w, ry0 + h))
                    pastel_zone_ids.append(zid)
        elif tag == 'image':
            ix, iy, iw, ih = _num(e.get('x')), _num(e.get('y')), _num(e.get('width')), _num(e.get('height'))
            if iw > 0 and ih > 0 and _ancestor_purpose(e) in ('phenomenon', ''):
                phenomenon_rects.append((ix, iy, ix + iw, iy + ih))
                pure_phenomenon_rects.append((ix, iy, ix + iw, iy + ih))
                img_id = e.get('data-id') or e.get('id') or f'image@{round(ix)},{round(iy)}'
                if _is_fragment_element(e, iw, ih):
                    fragment_rects.append((ix, iy, ix + iw, iy + ih))
                else:
                    media_panels.append((img_id, ix, iy, ix + iw, iy + ih))
                    ihref = (e.get('href') or e.get('{http://www.w3.org/1999/xlink}href') or '').strip()
                    skey = (e.get('data-scene-id') or '').strip() or (f'len:{len(ihref)}:{ihref[:64]}:{ihref[-64:]}' if ihref else img_id)
                    panel_scene_keys.append((img_id, skey))
                cm_i = re.search(r'#([^\s)\'\"]+)', e.get('clip-path') or '')
                if cm_i and cm_i.group(1) in rounded_clip_ids and img_id not in rounded_media_clip_ids:
                    rounded_media_clip_ids.append(img_id)
        elif tag == 'polygon' and (e.get('data-outcome-overlay') == 'contour' or e.get('data-mask-role') == 'semantic-contour'):
            pts_raw = [float(x) for x in re.findall(r'[-+]?\d*\.?\d+', e.get('points') or '')]
            poly_pts = [(pts_raw[k], pts_raw[k + 1]) for k in range(0, len(pts_raw) - 1, 2)]
            # Collapse collinear vertices so subdividing a 12-point triangle cannot bypass the coarse-mask gate
            non_collinear: list[tuple[float, float]] = []
            for pt in poly_pts:
                if not non_collinear or hypot(pt[0] - non_collinear[-1][0], pt[1] - non_collinear[-1][1]) > 1e-3:
                    non_collinear.append(pt)
            if len(non_collinear) >= 3:
                turns = 0
                m_pts = len(non_collinear)
                for k in range(m_pts):
                    p0 = non_collinear[(k - 1) % m_pts]
                    p1 = non_collinear[k]
                    p2 = non_collinear[(k + 1) % m_pts]
                    v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
                    v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
                    l1, l2 = hypot(v1x, v1y), hypot(v2x, v2y)
                    if l1 > 1e-4 and l2 > 1e-4 and abs(v1x * v2y - v1y * v2x) > 0.015 * l1 * l2:
                        turns += 1
                min_v = int(prof.get('min_mask_contour_vertices', 36))
                if turns < min_v:
                    pid = e.get('data-id') or 'contour-polygon'
                    coarse_mask_polygon_ids.append(f'{pid}({turns}v)')
        elif tag == 'line':
            if e.get('data-chart-role') == 'zero-axis' or e.get('data-grid-line') == 'true' or e.get('data-primitive') == 'zoom_inset':
                continue
            x1, y1 = _num(e.get('x1')), _num(e.get('y1'))
            x2, y2 = _num(e.get('x2')), _num(e.get('y2'))
            if (e.get('stroke') or 'none').strip().lower() != 'none':
                open_axis_segments.append((
                    e.get('data-id') or e.get('id') or 'line',
                    x1 * mm_per_unit,
                    y1 * mm_per_unit,
                    x2 * mm_per_unit,
                    y2 * mm_per_unit,
                ))
            seg_len = hypot(x2 - x1, y2 - y1)
            has_marker = bool(e.get('marker-end') or e.get('marker-start'))
            conn_role = (e.get('data-connection-role') or '').strip()
            is_conn = has_marker or bool(e.get('data-connection-from')) or bool(conn_role)
            if is_conn:
                visible_connector_count += 1
                all_connector_len += seg_len
                if e.get('stroke-dasharray'):
                    dashed_connector_count += 1
                if conn_role in ('flow', 'interaction', 'feedback', 'control', 'bypass'):
                    sc = (e.get('stroke') or '').strip().upper()
                    if _hex_luma(sc) is not None:
                        sw_pt = round(_num(e.get('stroke-width'), 1.0) * units_to_pt, 2)
                        connector_role_styles.setdefault(conn_role, set()).add((sc, _dash_signature(e.get('stroke-dasharray')), sw_pt))
            if has_marker or (is_teaser and is_conn):
                connector_len += seg_len
        elif tag in ('path', 'polyline'):
            if e.get('data-mask-role') == 'semantic-contour':
                p_pts = _path_points(e.get('d', '')) if tag == 'path' else []
                non_c = []
                for pt in p_pts:
                    if not non_c or hypot(pt[0] - non_c[-1][0], pt[1] - non_c[-1][1]) > 1e-3:
                        non_c.append(pt)
                turns = 0
                for k in range(1, max(1, len(non_c) - 1)):
                    p0, p1, p2 = non_c[k - 1], non_c[k], non_c[k + 1]
                    v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
                    v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
                    l1, l2 = hypot(v1x, v1y), hypot(v2x, v2y)
                    if l1 > 1e-4 and l2 > 1e-4 and abs(v1x * v2y - v1y * v2x) > 0.015 * l1 * l2:
                        turns += 1
                if turns < int(prof.get('min_mask_contour_vertices', 36)):
                    coarse_mask_polygon_ids.append(f'{e.get("data-id") or "contour-path"}({turns}v)')
                continue
            if e.get('data-outcome-overlay') or e.get('data-frost-mask') or e.get('data-mask-role') == 'pixel-semantic-boundary':
                continue
            parent = parent_map.get(e)
            prim_tag = e.get('data-primitive') or (parent.get('data-primitive') if parent is not None else '') or ''
            if prim_tag in ('bracket', 'detail_contour'):
                continue
            if prim_tag == 'hop_arc' and not is_teaser:
                continue
            conn_role = (e.get('data-connection-role') or (parent.get('data-connection-role') if parent is not None else '') or '').strip()
            is_bound = bool(
                e.get('data-connection-from')
                or (parent is not None and parent.get('data-connection-from'))
            )
            fill_val = (e.get('fill') or '').strip().lower()
            has_marker = bool(e.get('marker-end') or e.get('marker-start'))
            is_dashed = bool(e.get('stroke-dasharray') or (parent is not None and parent.get('stroke-dasharray')))
            if (
                tag == 'path'
                and fill_val in ('none', '')
                and (e.get('stroke') or 'none').strip().lower() != 'none'
                and not is_bound
                and not has_marker
                and not re.search(r'[zZ]', e.get('d') or '')
            ):
                ax_pts = _path_points(e.get('d') or '')
                if 2 <= len(ax_pts) <= 4:
                    for k_seg in range(1, len(ax_pts)):
                        p_a, p_b = ax_pts[k_seg - 1], ax_pts[k_seg]
                        open_axis_segments.append((
                            e.get('data-id') or e.get('id') or 'path-seg',
                            p_a[0] * mm_per_unit,
                            p_a[1] * mm_per_unit,
                            p_b[0] * mm_per_unit,
                            p_b[1] * mm_per_unit,
                        ))
            in_coord_plot = False
            anc_cp = parent_map.get(e)
            while anc_cp is not None:
                if anc_cp in coordinate_plot_elements:
                    in_coord_plot = True
                    break
                anc_cp = parent_map.get(anc_cp)
            if (
                not (in_coord_plot and not is_bound and not conn_role)
                and fill_val in ('none', '')
                and (is_bound or has_marker or bool(conn_role) or tag == 'polyline' or is_dashed)
            ):
                plen, bends, pts = (
                    _path_stats(e.get('d', ''))
                    if tag == 'path'
                    else _path_stats('M ' + (e.get('points') or '').replace(',', ' '))
                )
                visible_connector_count += 1
                if conn_role in ('flow', 'interaction', 'feedback', 'control', 'bypass'):
                    sc = (e.get('stroke') or '').strip().upper()
                    dash_src = e.get('stroke-dasharray') or (parent.get('stroke-dasharray') if parent is not None else None)
                    if _hex_luma(sc) is not None:
                        sw_pt = round(_num(e.get('stroke-width'), 1.0) * units_to_pt, 2)
                        connector_role_styles.setdefault(conn_role, set()).add((sc, _dash_signature(dash_src), sw_pt))
                if not is_bound and (has_marker or bends >= 1):
                    unchecked_free_paths += 1
                if is_teaser or conn_role not in ('callout', 'annotation'):
                    all_connector_len += plen
                if is_dashed and (is_bound or has_marker or is_teaser) and (is_teaser or conn_role != 'callout'):
                    dashed_connector_count += 1
                    if bends >= 1 and len(pts) >= 3:
                        ortho = all(
                            abs(pts[k][0] - pts[k - 1][0]) < 1.5 or abs(pts[k][1] - pts[k - 1][1]) < 1.5
                            for k in range(1, len(pts))
                        )
                        if ortho:
                            wid = e.get('data-id') or (parent.get('data-id') if parent is not None else '') or 'wire'
                            dashed_orthogonal_wires.append(f'{wid} ({round(plen)}px, {bends} bends)')
                if conn_role not in ('callout', 'annotation'):
                    if conn_role not in ('bypass', 'feedback'):
                        connector_len += plen
                    if conn_role not in ('bypass', 'feedback') and ((bends >= 2 and plen > 0.18 * vb_width) or (bends >= 1 and plen > 0.25 * vb_width)):
                        dogleg_wires.append(f'{(e.get("d") or e.get("points") or "")[:36]} ({round(plen)}px, {bends} bends)')
        elif tag == 'text':
            full_text = ' '.join(''.join(e.itertext()).split())
            if not full_text:
                continue
            text_total += 1
            tid = e.get('data-id') or f'text-{text_total}'
            text_purpose = (e.get('data-text-purpose') or '').strip()
            visible_text_chars += sum(not ch.isspace() for ch in full_text)
            ws_tokens = full_text.split()
            total_text_tokens += len(ws_tokens)
            positioned_texts.append({
                'id': tid,
                'x_mm': _num(e.get('x')) * mm_per_unit,
                'y_mm': _num(e.get('y')) * mm_per_unit,
                'anchor': (e.get('text-anchor') or 'start').strip(),
                'text': full_text,
            })

            # Detector A: Verdict emoji/symbol badges
            if VERDICT_BADGE_RE.search(full_text):
                verdict_badge_ids.append(tid)

            # Detector B: Exclamation & hype slogans + Teaser T-AI-02 sentence/length over-explanation + T29 architecture/qualitative leakage
            if text_purpose != 'research-sample':
                if HYPE_SLOGAN_RE.search(full_text) or (is_teaser and EXCLAMATION_RE.search(full_text)):
                    hype_slogan_ids.append(tid)
                if is_teaser:
                    max_lbl_w = int(prof.get('max_label_words', 11))
                    max_sent_w = int(prof.get('max_sentence_words', 10))
                    is_terminal_sentence = (
                        len(ws_tokens) > max_sent_w
                        and (full_text.endswith('。') or (full_text.endswith('.') and not TERMINAL_ABBR_RE.search(full_text)))
                    )
                    if len(ws_tokens) > max_lbl_w or is_terminal_sentence:
                        overexplain_label_ids.append(tid)
                    if ARCHITECTURE_LEAKAGE_RE.search(full_text):
                        architecture_leakage_ids.append(f'{tid}({full_text[:32]})')
                    if METHOD_SOLUTION_LEAKAGE_RE.search(full_text):
                        method_solution_leakage_ids.append(f'{tid}({full_text[:32]})')
                    for q_term, q_pat in quarantine_patterns:
                        if q_pat.search(full_text):
                            internal_mechanism_leakage_ids.append(f'{tid}({q_term!r} in {full_text[:30]!r})')
                            break
                    for c_name, c_pat in competitor_patterns:
                        if c_pat.search(full_text):
                            competitor_name_leakage_ids.append(f'{tid}({c_name!r} in {full_text[:30]!r})')
                            break
                    if BENCHMARK_RESULTS_LEAKAGE_RE.search(full_text):
                        benchmark_result_leakage_ids.append(f'{tid}({full_text[:32]})')
                    if QUALITATIVE_GALLERY_HEADER_RE.search(full_text):
                        qualitative_result_ids.append(f'{tid}({full_text[:32]})')
                    for dm in DOWNSTREAM_TASK_LABEL_RE.finditer(full_text):
                        downstream_task_hits.setdefault(dm.group(0).strip().lower(), tid)

            # Detector C: Operator equations + plain-text Greek/function formulas
            txt_ops = FORMULA_OPERATOR_RE.findall(full_text)
            plain_formula = PLAIN_TEXT_FORMULA_RE.findall(full_text) if is_teaser and text_purpose != 'research-sample' else []
            if txt_ops or plain_formula:
                equation_operator_count += max(1, len(txt_ops) + len(plain_formula))
                formula_expression_count += 1
                formula_expression_ids.append(tid)

            # Detector E: Quantitative metric text claim binding
            if text_purpose == 'metric':
                ev_id = (e.get('data-evidence-id') or '').strip()
                if not ev_id:
                    unverified_metric_ids.append(tid)
                elif evidence_ledger:
                    if ev_id not in evidence_ledger:
                        errors.append(f'[Evidence:missing-ledger-id] Metric text {tid} references unknown evidence_id={ev_id!r}')
                        unverified_metric_ids.append(tid)
                    else:
                        led = evidence_ledger[ev_id]
                        expected_v = float(led['value'])
                        prec = int(led.get('precision', 2))
                        tol = 0.55 * (10 ** (-prec))
                        if e.get('data-value') is not None and abs(_num(e.get('data-value')) - expected_v) > tol:
                            errors.append(
                                f'[Evidence:value-mismatch] Metric text {tid} data-value={e.get("data-value")} != ledger {expected_v} ({ev_id})'
                            )
                            unverified_metric_ids.append(tid)
                        expected_digits = str(led.get('display_number') or f'{abs(expected_v):.{prec}f}'.rstrip('0').rstrip('.'))
                        norm_txt = full_text.replace(',', '').replace('\u2212', '-')
                        if expected_digits and expected_digits not in norm_txt and f'{abs(expected_v):.{prec}f}' not in norm_txt:
                            errors.append(
                                f'[Evidence:rendered-text-mismatch] Metric text {tid} ({full_text!r}) omits ledger number {expected_v} ({ev_id})'
                            )
                            unverified_metric_ids.append(tid)

            fw = (e.get('font-weight') or '400').strip().lower()
            if fw == 'bold' or (_num(fw, 400) >= 700):
                bold700_count += 1
            fs_units = _num(e.get('font-size'), 12.0)
            pt_val = fs_units * units_to_pt
            if pt_val < min_label_pt:
                small_texts.append(f'{full_text[:28]} ({pt_val:.2f}pt)')
            for child in e.iter():
                if local(child.tag) == 'tspan':
                    if child.get('dy') and _num(child.get('dy')) != 0.0:
                        fake_tspan_math += 1
                    cfs = child.get('font-size')
                    if cfs is not None:
                        cpt = _num(cfs, fs_units) * units_to_pt
                        txt = (child.text or '').strip()
                        if txt and txt != '\u200b' and cpt < min_script_pt:
                            small_scripts.append(f'{txt[:16]} ({cpt:.2f}pt)')

            words = re.findall(r'[A-Za-z]{2,}', full_text)
            long_words = re.findall(r'[A-Za-z]{3,}', full_text)
            cjk = len(re.findall(r'[\u4e00-\u9fff]', full_text))
            prose_words += len(words) + round(cjk * 0.6)
            if long_words or cjk >= 2:
                prose_labels += 1
            if (len(words) >= 3 and SLIDE_VERB_RE.search(full_text)) or re.search(r'\([A-Za-z0-9\s×+-]{10,}\)', full_text):
                slide_phrases.append(full_text[:60])

    # Closed-Port Contract checks
    all_ports = sorted(set(port_emits) | set(port_consumes))
    for pkey in all_ports:
        em = port_emits.get(pkey, [])
        co = port_consumes.get(pkey, [])
        refs = {r for _, r in em} | {r for _, r in co}
        if not em:
            errors.append(f'Closed-Port violation: port "{pkey}" has consumer(s) {[n for n, _ in co]} but no emitter')
        if not co:
            errors.append(f'Closed-Port violation: port "{pkey}" emitted by {[n for n, _ in em]} is a dead end with no consumer')
        if len(refs) > 1:
            errors.append(f'Closed-Port violation: port "{pkey}" has mismatched semantic_ref values {sorted(refs)}')

    if tags['script']:
        errors.append('Script element found')
    for tag in ('image', 'foreignObject', 'filter'):
        if tags[tag]:
            warnings.append(f'{tags[tag]} {tag} element(s); inspect export behavior')
    if require_pure and (tags['image'] or tags['foreignObject']):
        errors.append('Pure-vector mode forbids image and foreignObject elements')
    if not root.get('viewBox'):
        warnings.append('No viewBox; check scaling')
    if not text_total and not math_fragment_count:
        warnings.append('No editable text or MathJax elements; labels may be untagged outlines or absent')

    bold700_ratio = round(bold700_count / text_total, 3) if text_total else 0.0
    eff_max_bold = 0.25 if is_teaser else max_bold700_ratio
    if text_total >= 6 and bold700_ratio > eff_max_bold:
        warnings.append(
            f'Over-bold UI typography ({bold700_count}/{text_total} text nodes = {bold700_ratio:.0%} weight>=700): use 400-500 regular/medium labels'
        )
    if fake_tspan_math >= 4 and math_fragment_count == 0:
        warnings.append(
            f'Simulated <tspan dy> math detected ({fake_tspan_math} shifted tspans, 0 MathJax glyphs): use scripts/math_bridge.py for authentic TeX math'
        )
    if small_texts:
        warnings.append(
            f'Text below {min_label_pt}pt at {resolved_mm:.0f}mm width ({len(small_texts)}): e.g. {small_texts[0]}'
        )
    if small_scripts:
        warnings.append(
            f'Math sub/superscripts below {min_script_pt}pt at {resolved_mm:.0f}mm width ({len(small_scripts)}): e.g. {small_scripts[0]}'
        )
    if small_math_glyphs:
        warnings.append(
            f'Nested MathJax scriptscript glyphs below 4.2pt at {resolved_mm:.0f}mm width ({len(small_math_glyphs)}): e.g. {small_math_glyphs[0]}'
        )
    if len(hex_colors) > 28:
        warnings.append(
            f'High ad-hoc color count ({len(hex_colors)} hex colors): consolidate to 4 semantic color roles (paper-default.json)'
        )
    if len(stroke_widths) > 10:
        warnings.append(
            f'Ad-hoc stroke-width proliferation ({len(stroke_widths)} distinct widths): standardize to 3-tier print strokes (0.35pt / 0.75pt / 1.15pt)'
        )
    if (not is_teaser and prose_labels > max_prose_labels) or text_total > max_text_nodes:
        warnings.append(
            f'High label density ({prose_labels} word labels / {text_total} text nodes; limits {max_prose_labels}/{max_text_nodes}): risk of PPT clutter'
        )
    if not is_teaser and prose_words > max_prose_words:
        warnings.append(f'High natural-language word count ({prose_words} > {max_prose_words}): offload prose clauses to caption')
    if container_cards > max_cards:
        warnings.append(f'Bento-card container density ({container_cards} bordered large rects > {max_cards}): prefer open canvas or frameless pale semantic zones')

    raw_wire_ratio = (connector_len / vb_width) if vb_width > 0 else 0.0
    raw_all_wire_ratio = (all_connector_len / vb_width) if vb_width > 0 else 0.0
    wire_ratio = round(raw_wire_ratio, 2)
    all_wire_ratio = round(raw_all_wire_ratio, 2)

    pastel_union = _rect_union_area(pastel_zone_rects)
    raw_pastel_area_ratio = (pastel_union / canvas_area) if canvas_area > 0 else 0.0
    pastel_zone_area_ratio = round(raw_pastel_area_ratio, 4)

    phenomenon_union = _rect_union_area(phenomenon_rects)
    pure_phenomenon_union = _rect_union_area(pure_phenomenon_rects)
    fragment_union = _rect_union_area(fragment_rects)
    eff_phenomenon_union = pure_phenomenon_union if prof.get('max_coordinate_plots') == 0 else phenomenon_union
    phenomenon_area_ratio = round(eff_phenomenon_union / canvas_area, 4) if canvas_area > 0 else 0.0
    raw_phenomenon_area_ratio = (eff_phenomenon_union / canvas_area) if canvas_area > 0 else 0.0
    visual_evidence_area_ratio = round(pure_phenomenon_union / canvas_area, 4) if canvas_area > 0 else 0.0
    raw_visual_evidence_area_ratio = (pure_phenomenon_union / canvas_area) if canvas_area > 0 else 0.0
    fragment_area_ratio = round(fragment_union / canvas_area, 4) if canvas_area > 0 else 0.0
    if (
        is_teaser
        and prof.get('min_visual_evidence_area_ratio') is None
        and prof.get('default_composition_mode') not in ('problem_motivation', 'problem_idea_contrast', 'domain_blackbox_contrast')
        and phenomenon_rects
        and phenomenon_area_ratio < 0.55
    ):
        warnings.append(
            f'Teaser phenomenon+evidence union area is {phenomenon_area_ratio:.1%} (< 55% advisory floor; target 65%-85%)'
        )

    # T25-03: Geometric stripped-metadata coordinate axis detection (open spine >=8mm + >=3 perpendicular ticks + >=2 numeric labels)
    if not coordinate_plot_ids and open_axis_segments:
        horiz_segs = []
        vert_segs = []
        for sid, ax1, ay1, ax2, ay2 in open_axis_segments:
            dx_m, dy_m = abs(ax2 - ax1), abs(ay2 - ay1)
            if dy_m <= 0.25 and dx_m >= 0.20:
                horiz_segs.append((sid, min(ax1, ax2), max(ax1, ax2), 0.5 * (ay1 + ay2), dx_m))
            elif dx_m <= 0.25 and dy_m >= 0.20:
                vert_segs.append((sid, min(ay1, ay2), max(ay1, ay2), 0.5 * (ax1 + ax2), dy_m))
        num_txts = [
            t for t in positioned_texts
            if re.match(r'^[-+\u2212]?\d+(?:\.\d+)?%?$', t['text'].strip())
        ]
        for sid, hx0, hx1, hy, hlen in horiz_segs:
            if hlen < 8.0:
                continue
            ticks = [
                v for v in vert_segs
                if 0.20 <= v[4] <= 3.20 and (hx0 - 0.6) <= v[3] <= (hx1 + 0.6)
                and (abs(v[1] - hy) <= 0.8 or abs(v[2] - hy) <= 0.8 or (v[1] <= hy <= v[2]))
            ]
            aligned_nums = [
                t for t in num_txts
                if (hx0 - 3.0) <= t['x_mm'] <= (hx1 + 3.0) and abs(t['y_mm'] - hy) <= 6.5
            ]
            if len(ticks) >= 3 and len(aligned_nums) >= 2:
                coordinate_plot_ids.append(f'geometric-x-axis:{sid}')
                break
        if not coordinate_plot_ids:
            for sid, vy0, vy1, vx, vlen in vert_segs:
                if vlen < 8.0:
                    continue
                ticks = [
                    h for h in horiz_segs
                    if 0.20 <= h[4] <= 3.20 and (vy0 - 0.6) <= h[3] <= (vy1 + 0.6)
                    and (abs(h[1] - vx) <= 0.8 or abs(h[2] - vx) <= 0.8 or (h[1] <= vx <= h[2]))
                ]
                aligned_nums = [
                    t for t in num_txts
                    if (vy0 - 3.0) <= t['y_mm'] <= (vy1 + 3.0) and abs(t['x_mm'] - vx) <= 7.5
                ]
                if len(ticks) >= 3 and len(aligned_nums) >= 2:
                    coordinate_plot_ids.append(f'geometric-y-axis:{sid}')
                    break

    visible_char_proxy = visible_text_chars + math_glyph_paths

    # Evaluate visual-first-v2 policy at unrounded precision
    def _check_metric(
        code: str,
        measured: float | int,
        warn_key: str,
        max_key: str,
        obj_ids: list[str] | None = None,
        msg: str = '',
        display_val: float | int | None = None,
    ):
        w_lim = prof.get(warn_key)
        m_lim = prof.get(max_key)
        shown = measured if display_val is None else display_val
        if m_lim is not None and measured > m_lim:
            sev = 'error' if strict_profile else 'warning'
            violations.append({'code': code, 'severity': sev, 'measured': shown, 'limit': m_lim, 'object_ids': (obj_ids or [])[:8]})
            target_list = errors if strict_profile else warnings
            target_list.append(f'[AI-Trace:{code}] {msg or f"{code}={shown} exceeds max {m_lim}"}')
        elif w_lim is not None and measured > w_lim:
            violations.append({'code': code, 'severity': 'warning', 'measured': shown, 'limit': w_lim, 'object_ids': (obj_ids or [])[:8]})
            warnings.append(f'[AI-Trace:{code}] {msg or f"{code}={shown} exceeds warn {w_lim}"}')

    _check_metric('formula-overload', formula_expression_count, 'warn_formula_expressions', 'max_formula_expressions', formula_expression_ids,
                  f'Canvas contains {formula_expression_count} operator-bearing equations (limit {prof.get("max_formula_expressions")}): show discovery/mechanism visually')
    _check_metric('equation-operators', equation_operator_count, 'warn_equation_operators', 'max_equation_operators', formula_expression_ids,
                  f'Canvas contains {equation_operator_count} algebraic operators or parameter assignments')
    _check_metric('math-fragment-overload', math_fragment_count, 'warn_math_fragments', 'max_math_fragments', formula_expression_ids,
                  f'Canvas embeds {math_fragment_count} MathJax fragments ({math_glyph_paths} glyph paths)')
    _check_metric('math-glyph-overload', math_glyph_paths, 'warn_math_glyphs', 'max_math_glyphs', formula_expression_ids,
                  f'Canvas embeds {math_glyph_paths} MathJax glyph paths')
    _check_metric('script-soup', script_structure_count, 'warn_script_structures', 'max_script_structures', None,
                  f'Subscript/superscript soup ({script_structure_count} msub/msup structures)')
    _check_metric('ui-pill-badges', len(pill_badge_ids), 'warn_pill_badges', 'max_pill_badges', pill_badge_ids,
                  f'{len(pill_badge_ids)} UI-like rounded single-label pill badges detected: {pill_badge_ids[:5]}')
    _check_metric('pastel-zone-cards', len(pastel_zone_ids), 'warn_pastel_zone_cards', 'max_pastel_zone_cards', pastel_zone_ids,
                  f'{len(pastel_zone_ids)} pastel background zone card(s) covering {pastel_zone_area_ratio:.1%} of canvas: prefer open white paper')
    _check_metric('pastel-zone-area', raw_pastel_area_ratio, 'warn_pastel_zone_area_ratio', 'max_pastel_zone_area_ratio', pastel_zone_ids,
                  f'Pastel background zone area {pastel_zone_area_ratio:.1%} exceeds open-paper budget', display_val=pastel_zone_area_ratio)
    _check_metric('cloned-barcode-strips', len(cloned_barcode_ids), 'warn_cloned_barcode_strips', 'max_cloned_barcode_strips', cloned_barcode_ids,
                  f'{len(cloned_barcode_ids)} repetitive synthetic barcode feature strips detected: prefer recognizable domain/image objects')
    _check_metric('dashed-connectors', dashed_connector_count, 'warn_dashed_connectors', 'max_dashed_connectors', None,
                  f'{dashed_connector_count} dashed connector(s) detected')
    _check_metric('dashed-orthogonal-wires', len(dashed_orthogonal_wires), 'warn_dashed_orthogonal_wires', 'max_dashed_orthogonal_wires', dashed_orthogonal_wires,
                  f'{len(dashed_orthogonal_wires)} EDA-style dashed orthogonal multi-segment wire(s) detected')
    _check_metric('all-wire-burden', raw_all_wire_ratio, 'warn_all_wire_ratio', 'max_all_wire_ratio', None,
                  f'Total visible wire ratio is {raw_all_wire_ratio:.3f}x canvas width', display_val=round(raw_all_wire_ratio, 4))
    _check_metric('symbol-budget', visible_char_proxy, 'warn_visible_char_proxy', 'max_visible_char_proxy', None,
                  f'Visible char+glyph count {visible_char_proxy} exceeds profile budget')
    _check_metric('visible-connectors', visible_connector_count, 'warn_visible_connectors', 'max_visible_connectors', None,
                  f'Teaser contains {visible_connector_count} visible connector wires: prefer shared-axis spatial alignment')
    _check_metric('teaser-verdict-badge', len(verdict_badge_ids), 'warn_verdict_badges', 'max_verdict_badges', verdict_badge_ids,
                  f'{len(verdict_badge_ids)} SaaS-style verdict badge symbol(s) (❌/✅/✗/✓) detected: show empirical evidence instead')
    _check_metric('teaser-hype-slogan', len(hype_slogan_ids), 'warn_hype_slogans', 'max_hype_slogans', hype_slogan_ids,
                  f'{len(hype_slogan_ids)} promotional exclamation/hype label(s) detected: {hype_slogan_ids[:5]}')
    if is_teaser:
        _check_metric('teaser-word-budget', total_text_tokens, 'warn_total_words', 'max_total_words', None,
                      f'Teaser total visible word tokens ({total_text_tokens}) exceeds editorial micro-copy budget')
        if overexplain_label_ids:
            sev_oe = 'error' if strict_profile else 'warning'
            violations.append({
                'code': 'teaser-over-explanation',
                'severity': sev_oe,
                'measured': len(overexplain_label_ids),
                'limit': 0,
                'object_ids': overexplain_label_ids[:8],
            })
            (errors if strict_profile else warnings).append(
                f'[AI-Trace:teaser-over-explanation] {len(overexplain_label_ids)} Teaser label(s) exceed 11 words or form >10-word narrative sentence(s) (T-AI-02): {overexplain_label_ids[:5]}'
            )
    _check_metric('unverified-metric-marks', len(unverified_metric_ids), 'warn_unverified_metric_marks', 'max_unverified_metric_marks', unverified_metric_ids,
                  f'{len(unverified_metric_ids)} metric mark(s) lack valid evidence binding or proportional geometry: {unverified_metric_ids[:5]}')
    _check_metric('stroke-tier-count', len(stroke_widths), 'warn_stroke_tiers', 'max_stroke_tiers', None,
                  f'{len(stroke_widths)} distinct stroke widths detected ({sorted(stroke_widths)}): Teasers should use 1-2 crisp stroke tiers')
    _check_metric('concept-surfaces', concept_surface_count, 'warn_concept_surfaces', 'max_concept_surfaces', concept_surface_ids,
                  f'{concept_surface_count} concept surfaces detected: avoid turning a Teaser into a miniature pipeline')
    concept_union = _rect_union_area(concept_rects)
    raw_concept_area_ratio = (concept_union / canvas_area) if canvas_area > 0 else 0.0
    concept_area_ratio = round(raw_concept_area_ratio, 4)
    if prof.get('max_concept_area_ratio') is not None and raw_concept_area_ratio > float(prof['max_concept_area_ratio']):
        max_ca = float(prof['max_concept_area_ratio'])
        sev_ca = 'error' if strict_profile else 'warning'
        violations.append({
            'code': 'T26-concept-area-overflow',
            'severity': sev_ca,
            'measured': concept_area_ratio,
            'limit': max_ca,
            'object_ids': concept_surface_ids[:8],
        })
        (errors if strict_profile else warnings).append(
            f'[AI-Trace:T26-concept-area-overflow] Conceptual paradigm surfaces occupy {concept_area_ratio:.1%} > {max_ca:.0%} canvas ceiling'
        )
    if prof.get('max_concept_corner_radius_mm') is not None and rounded_concept_ids:
        sev_rc = 'error' if strict_profile else 'warning'
        violations.append({
            'code': 'T26-rounded-concept-surface',
            'severity': sev_rc,
            'measured': len(rounded_concept_ids),
            'limit': 0,
            'object_ids': rounded_concept_ids[:8],
        })
        (errors if strict_profile else warnings).append(
            f'[AI-Trace:T26-rounded-concept-surface] {len(rounded_concept_ids)} concept surface(s) exceed corner radius limit {prof.get("max_concept_corner_radius_mm")}mm ({rounded_concept_ids[:5]})'
        )
    if prof.get('max_weak_single_scene_repetitions') is not None and panel_scene_keys:
        dedup_scene_panels: dict[str, str] = {}
        for mp_id, skey in panel_scene_keys:
            if mp_id not in dedup_scene_panels:
                dedup_scene_panels[mp_id] = skey
        scene_counts = Counter(dedup_scene_panels.values())
        max_rep = max(scene_counts.values()) if scene_counts else 0
        lim_rep = int(prof['max_weak_single_scene_repetitions'])
        if len(scene_counts) < 2 and max_rep > lim_rep and concept_surface_count == 0:
            sev_sm = 'error' if strict_profile else 'warning'
            rep_ids = list(dedup_scene_panels.keys())[:8]
            violations.append({
                'code': 'T26-single-scene-monotony',
                'severity': sev_sm,
                'measured': max_rep,
                'limit': lim_rep,
                'object_ids': rep_ids,
            })
            (errors if strict_profile else warnings).append(
                f'[AI-Trace:T26-single-scene-monotony] Single photographic scene repeated {max_rep} times (> {lim_rep}) with no multi-scene diversity or conceptual paradigm locus (T26-01)'
            )

    # T24-02: Detect >=3 cloned borderless KPI stat headers above peer media panels
    cloned_kpi_panel_ids: list[str] = []
    dedup_panels: list[tuple[str, float, float, float, float]] = []
    for mp_id, x1, y1, x2, y2 in media_panels:
        x1m, y1m, x2m, y2m = x1 * mm_per_unit, y1 * mm_per_unit, x2 * mm_per_unit, y2 * mm_per_unit
        if not any(abs(x1m - ox1) < 0.5 and abs(y1m - oy1) < 0.5 and abs(x2m - ox2) < 0.5 for _, ox1, oy1, ox2, _ in dedup_panels):
            dedup_panels.append((mp_id, x1m, y1m, x2m, y2m))
    for i_p, (pid_i, x1_i, y1_i, x2_i, _) in enumerate(dedup_panels):
        w_i = x2_i - x1_i
        if w_i <= 5.0:
            continue
        peers = [
            (pid_j, x1_j, y1_j, x2_j)
            for pid_j, x1_j, y1_j, x2_j, _ in dedup_panels
            if abs(y1_j - y1_i) <= 1.0 and abs((x2_j - x1_j) - w_i) <= 0.08 * w_i
        ]
        if len(peers) >= 3:
            matched_peers: list[str] = []
            for pid_j, px1, py1, px2 in peers:
                pw = px2 - px1
                hdr_txts = [
                    t for t in positioned_texts
                    if (py1 - 16.0) <= t['y_mm'] <= (py1 + 0.2) and (px1 - 2.5) <= t['x_mm'] <= (px2 + 2.5)
                ]
                row_ys: list[float] = []
                for t in sorted(hdr_txts, key=lambda item: item['y_mm']):
                    if not row_ys or abs(t['y_mm'] - row_ys[-1]) > 1.0:
                        row_ys.append(t['y_mm'])
                has_justify_kpi = False
                for t_left in hdr_txts:
                    for t_right in hdr_txts:
                        if t_left['id'] == t_right['id']:
                            continue
                        if abs(t_left['y_mm'] - t_right['y_mm']) <= 0.6:
                            near_l = abs(t_left['x_mm'] - px1) <= 4.5 and t_left['anchor'] == 'start'
                            near_r = abs(t_right['x_mm'] - px2) <= 2.5 and t_right['anchor'] == 'end'
                            has_num = bool(re.search(r'\d', t_left['text']) or re.search(r'\d', t_right['text']))
                            if near_l and near_r and (t_right['x_mm'] - t_left['x_mm']) >= 0.12 * pw and has_num:
                                has_justify_kpi = True
                if len(row_ys) >= 2 and has_justify_kpi:
                    matched_peers.append(pid_j)
            if len(matched_peers) >= 3:
                cloned_kpi_panel_ids = matched_peers
                break

    if len(downstream_task_hits) >= 3 and (len(media_panels) + len(fragment_rects)) >= 3:
        qualitative_result_ids.append(f'multi-task-downstream-outputs({",".join(sorted(downstream_task_hits)[:4])})')

    _check_metric('T24-rounded-media-clip', len(rounded_media_clip_ids), '__none__', 'max_rounded_media_clips', rounded_media_clip_ids,
                  f'{len(rounded_media_clip_ids)} rounded-corner experimental media clip(s) detected (rx/ry > 0): academic photos must use sharp 0px corners')
    _check_metric('T24-cloned-kpi-header', len(cloned_kpi_panel_ids), '__none__', 'max_cloned_kpi_headers', cloned_kpi_panel_ids,
                  f'{len(cloned_kpi_panel_ids)} cloned multi-line justify-between SaaS KPI header block(s) above peer panels: prefer bottom-centered (a)/(b) subfigure captions')
    _check_metric('T24-coarse-mask-polygon', len(coarse_mask_polygon_ids), '__none__', 'max_coarse_mask_polygons', coarse_mask_polygon_ids,
                  f'{len(coarse_mask_polygon_ids)} coarse straight-line polygon(s) (<36 non-collinear vertices) impersonating pixel segmentation masks: {coarse_mask_polygon_ids[:5]}')
    _check_metric('T24-axisless-bar-chart', len(axisless_bar_chart_ids), '__none__', 'max_axisless_bar_charts', axisless_bar_chart_ids,
                  f'{len(axisless_bar_chart_ids)} floating axis-less bar strip(s) detected: use authentic scientific coordinate axes with spines and numeric ticks')
    if prof.get('max_coordinate_plots') == 0:
        _check_metric('T25-unexpected-chart-in-pure-teaser', len(coordinate_plot_ids), '__none__', 'max_coordinate_plots', coordinate_plot_ids,
                      f'{len(coordinate_plot_ids)} quantitative chart/axis group(s) detected in pure_visual_teaser ({coordinate_plot_ids[:5]}): default pure visual Teasers must show controlled visual phenomena without experimental charts (use empirical_hybrid_teaser only on explicit opt-in)')
    elif prof.get('max_coordinate_plots') is not None:
        _check_metric('T29-experiment-dashboard-in-teaser', len(coordinate_plot_ids), 'warn_coordinate_plots', 'max_coordinate_plots', coordinate_plot_ids,
                      f'{len(coordinate_plot_ids)} quantitative chart/axis group(s) detected in {profile_name} (limit {prof.get("max_coordinate_plots")}): keep Page-1 Teasers focused on Problem Pain Point + Core Idea Contrast, not multi-chart experiment dashboards')
    if prof.get('forbid_architecture_modules'):
        _check_metric('T29-architecture-leakage', len(architecture_leakage_ids), '__none__', 'max_architecture_leakage', architecture_leakage_ids,
                      f'{len(architecture_leakage_ids)} method-architecture module/stage cue(s) detected in Teaser ({architecture_leakage_ids[:5]}): move backbones, encoders/decoders, adapters/LoRA, and training pipelines to Figure 2/3 (method_overview)')
    if prof.get('forbid_method_solution_claims'):
        _check_metric('T30-method-solution-leakage', len(method_solution_leakage_ids), '__none__', 'max_method_solution_leakage', method_solution_leakage_ids,
                      f'{len(method_solution_leakage_ids)} our-method/core-idea solution cue(s) detected in Problem-Motivation Teaser ({method_solution_leakage_ids[:5]}): keep Figure 1 strictly focused on the problem pain point / phenomenon and move all method/core-idea explanations to Figure 2/3')
    if prof.get('forbid_internal_mechanism_leakage'):
        _check_metric('T31-internal-mechanism-leakage', len(internal_mechanism_leakage_ids), '__none__', 'max_internal_mechanism_leakage', internal_mechanism_leakage_ids,
                      f'{len(internal_mechanism_leakage_ids)} quarantined Figure-2 internal mechanism concept(s) leaked into Figure 1 Teaser ({internal_mechanism_leakage_ids[:5]}): keep our method strictly sealed inside a black box on Page 1 and move internal mathematical spaces/operators to Figure 2/3')
    if prof.get('forbid_competitor_names', is_teaser):
        _check_metric('T31-competitor-name-leakage', len(competitor_name_leakage_ids), '__none__', 'max_competitor_name_leakage', competitor_name_leakage_ids,
                      f'{len(competitor_name_leakage_ids)} specific competing baseline name(s) directly called out on Figure 1 Teaser ({competitor_name_leakage_ids[:5]}): use generic paradigm labels (Prior defenses / Previous works) on Page 1 and leave named baseline comparisons to Experiments')
    if prof.get('forbid_benchmark_results'):
        _check_metric('T31-benchmark-results-leakage', len(benchmark_result_leakage_ids), '__none__', 'max_benchmark_result_leakage', benchmark_result_leakage_ids,
                      f'{len(benchmark_result_leakage_ids)} Section-4/5 experimental dataset benchmark comparison cue(s) leaked into Figure 1 Teaser ({benchmark_result_leakage_ids[:5]}): move quantitative Ours-vs-Baselines dataset tables/charts to the Experiments section')
    if prof.get('forbid_qualitative_results'):
        _check_metric('T29-qualitative-result-leakage', len(qualitative_result_ids), '__none__', 'max_qualitative_result_leakage', qualitative_result_ids,
                      f'{len(qualitative_result_ids)} qualitative-results showcase cue(s) detected in Teaser ({qualitative_result_ids[:5]}): move multi-task downstream outputs and Section-4 visual result comparisons out of Figure 1')
    if prof.get('min_phenomenon_area_ratio') is not None and canvas_area > 0:
        min_pa = float(prof['min_phenomenon_area_ratio'])
        if raw_phenomenon_area_ratio < min_pa:
            sev_pa = 'error' if strict_profile else 'warning'
            violations.append({
                'code': 'T25-insufficient-phenomenon-area',
                'severity': sev_pa,
                'measured': phenomenon_area_ratio,
                'limit': min_pa,
                'object_ids': [mp[0] for mp in media_panels[:8]],
            })
            (errors if strict_profile else warnings).append(
                f'[AI-Trace:T25-insufficient-phenomenon-area] Pure visual phenomenon area ratio {phenomenon_area_ratio:.1%} < required {min_pa:.0%} floor'
            )
    if prof.get('min_visual_evidence_area_ratio') is not None and canvas_area > 0:
        min_ve = float(prof['min_visual_evidence_area_ratio'])
        if raw_visual_evidence_area_ratio < min_ve:
            sev_ve = 'error' if strict_profile else 'warning'
            violations.append({
                'code': 'T27-insufficient-visual-evidence',
                'severity': sev_ve,
                'measured': visual_evidence_area_ratio,
                'limit': min_ve,
                'object_ids': [mp[0] for mp in media_panels[:8]] or ['canvas'],
            })
            (errors if strict_profile else warnings).append(
                f'[AI-Trace:T27-insufficient-visual-evidence] Visible visual evidence union (media panels + source-bound fragments) {visual_evidence_area_ratio:.1%} < required {min_ve:.0%} floor'
            )

    # T27-02: Detect flat homogeneous M x N image-grid walls lacking a >=1.6x visual protagonist or connected transformational locus
    flat_grid_monotony = False
    dominant_panel_area_ratio = 1.0
    largest_uniform_grid_count = 0
    grid_cfg = prof.get('flat_image_grid')
    if len(dedup_panels) >= 2:
        p_areas_sorted = sorted([(x2m - x1m) * (y2m - y1m) for _, x1m, y1m, x2m, y2m in dedup_panels if (x2m - x1m) * (y2m - y1m) > 0], reverse=True)
        if len(p_areas_sorted) >= 2 and p_areas_sorted[1] > 0:
            dominant_panel_area_ratio = round(p_areas_sorted[0] / p_areas_sorted[1], 2)
    if isinstance(grid_cfg, dict) and grid_cfg.get('enabled') and len(dedup_panels) >= int(grid_cfg.get('min_panels', 6)):
        min_g_panels = int(grid_cfg.get('min_panels', 6))
        max_rel_dev = float(grid_cfg.get('max_relative_size_deviation', 0.12))
        max_ar_rat = float(grid_cfg.get('max_panel_area_ratio', 1.35))
        tol_rat = float(grid_cfg.get('center_alignment_tolerance_ratio', 0.08))
        min_occ = float(grid_cfg.get('min_grid_occupancy', 0.80))
        min_g_share = float(grid_cfg.get('min_grid_media_share', 0.75))
        min_hero_rat = float(grid_cfg.get('min_meaningful_hero_ratio', 1.60))
        min_c_rat = float(grid_cfg.get('min_transformational_concept_area_ratio', 0.015))
        min_t_conns = int(grid_cfg.get('min_transformational_connectors', 3))

        p_recs = [
            {'id': pid, 'x1': x1m, 'y1': y1m, 'x2': x2m, 'y2': y2m, 'w': x2m - x1m, 'h': y2m - y1m, 'area': (x2m - x1m) * (y2m - y1m)}
            for pid, x1m, y1m, x2m, y2m in dedup_panels
            if (x2m - x1m) > 0 and (y2m - y1m) > 0
        ]
        best_cluster: list[dict] = []
        for p0 in p_recs:
            cand = [
                p for p in p_recs
                if abs(p['w'] - p0['w']) <= max_rel_dev * p0['w']
                and abs(p['h'] - p0['h']) <= max_rel_dev * p0['h']
            ]
            if len(cand) >= min_g_panels:
                c_areas = [p['area'] for p in cand]
                if min(c_areas) > 0 and (max(c_areas) / min(c_areas)) < max_ar_rat:
                    if len(cand) > len(best_cluster):
                        best_cluster = cand
        if len(best_cluster) >= min_g_panels:
            largest_uniform_grid_count = len(best_cluster)
            ws_s = sorted(p['w'] for p in best_cluster)
            hs_s = sorted(p['h'] for p in best_cluster)
            as_s = sorted(p['area'] for p in best_cluster)
            med_w, med_h, med_a = ws_s[len(ws_s) // 2], hs_s[len(hs_s) // 2], as_s[len(as_s) // 2]

            def _cluster_1d(vals: list[float], tol: float) -> int:
                groups: list[float] = []
                for v in sorted(vals):
                    if not groups or abs(v - groups[-1]) > tol:
                        groups.append(v)
                return len(groups)

            n_cols = _cluster_1d([0.5 * (p['x1'] + p['x2']) for p in best_cluster], tol_rat * med_w)
            n_rows = _cluster_1d([0.5 * (p['y1'] + p['y2']) for p in best_cluster], tol_rat * med_h)
            occ = len(best_cluster) / float(max(1, n_rows * n_cols))
            tot_p_union = _rect_union_area([(p['x1'], p['y1'], p['x2'], p['y2']) for p in p_recs])
            cl_union = _rect_union_area([(p['x1'], p['y1'], p['x2'], p['y2']) for p in best_cluster])
            g_share = cl_union / max(1e-9, tot_p_union)

            if n_rows >= int(grid_cfg.get('min_rows', 2)) and n_cols >= int(grid_cfg.get('min_columns', 2)) and occ >= min_occ and g_share >= min_g_share:
                cl_ids = {p['id'] for p in best_cluster}
                non_grid = [p for p in p_recs if p['id'] not in cl_ids]
                has_hero = any(p['area'] >= min_hero_rat * med_a for p in non_grid)
                allow_locus_excuse = bool(grid_cfg.get('allow_concept_locus_excuse', True))
                max_cs = int(prof.get('max_concept_surfaces', 5))
                has_locus = allow_locus_excuse and (1 <= concept_surface_count <= max_cs) and (raw_concept_area_ratio >= min_c_rat) and (visible_connector_count >= min_t_conns)
                is_prog = (composition_mode == 'progressive_transformation' and len(progressive_steps) >= 3)
                if not (has_hero or has_locus or is_prog):
                    flat_grid_monotony = True
                    sev_fg = 'error' if strict_profile else 'warning'
                    fg_ids = [p['id'] for p in best_cluster[:8]]
                    violations.append({
                        'code': 'T27-flat-image-grid-monotony',
                        'severity': sev_fg,
                        'measured': {
                            'panel_count': len(best_cluster),
                            'grid_rows': n_rows,
                            'grid_columns': n_cols,
                            'grid_occupancy': round(occ, 3),
                            'panel_area_ratio': round(max(as_s) / min(as_s), 3),
                            'grid_media_share': round(g_share, 3),
                            'has_meaningful_hero': has_hero,
                            'has_transformational_locus': has_locus,
                        },
                        'limit': min_g_panels - 1,
                        'object_ids': fg_ids,
                    })
                    (errors if strict_profile else warnings).append(
                        f'[AI-Trace:T27-flat-image-grid-monotony] Dominant {n_rows}x{n_cols} uniform image grid ({len(best_cluster)} equal panels, area ratio {max(as_s)/min(as_s):.2f}x) lacks a >=1.6x visual protagonist or connected transformational paradigm locus (T27-02)'
                    )

    # Diagnostic structural AI-smell proxy (0..100, lower = cleaner human-crafted structural footprint)
    smell_notation = min(1.0, (formula_expression_count / 10.0) * 0.6 + (math_fragment_count / 32.0) * 0.4)
    smell_ui = min(1.0, ((len(pill_badge_ids) + 3 * len(verdict_badge_ids)) / 12.0) * 0.65 + (pastel_zone_area_ratio / 0.40) * 0.35)
    smell_synthetic = min(1.0, len(cloned_barcode_ids) / 8.0)
    wire_floor = 0.15 if is_teaser else 0.55
    smell_routing = min(1.0, (len(dashed_orthogonal_wires) / 4.0) * 0.55 + (max(0.0, raw_all_wire_ratio - wire_floor) / 1.45) * 0.45)
    char_baseline = int(prof.get('warn_visible_char_proxy') or (280 if is_teaser else 115))
    smell_overexplain = min(
        1.0,
        (max(0, visible_char_proxy - char_baseline) / 380.0) * 0.5
        + (script_structure_count / 35.0) * 0.3
        + ((len(hype_slogan_ids) + len(overexplain_label_ids)) / 2.0) * 0.2,
    )
    structural_ai_smell_proxy = round(
        100.0 * (0.24 * smell_notation + 0.22 * smell_ui + 0.20 * smell_synthetic + 0.18 * smell_routing + 0.16 * smell_overexplain),
        1,
    )

    if slide_phrases:
        warnings.append(f'Slide-like commentary/disclaimer text detected ({len(slide_phrases)}): e.g. "{slide_phrases[0]}"')
    if dogleg_wires:
        warnings.append(f'Long multi-bend non-bypass wire(s) detected ({len(dogleg_wires)}): e.g. "{dogleg_wires[0]}"')
    if raw_wire_ratio > max_wire_ratio:
        warnings.append(f'Diagnostic: high non-bypass wire-to-width ratio ({wire_ratio} > {max_wire_ratio})')

    # T32 (v0.33.0): Deterministic Forward-vs-Backward / Iterative-Loop Topology Audit for Method Overviews
    if not is_teaser and algorithm_topology.get('requires_backward_or_feedback_flow') is True:
        has_back_role = any(
            r in connector_role_styles for r in ('feedback', 'gradient', 'backward', 'update')
        ) or any(
            el.get('data-flow-role') in ('feedback', 'gradient', 'backward', 'update') for el in root.iter()
        ) or dashed_connector_count > 0
        if not has_back_role:
            violations.append({
                'code': 'T32-missing-backward-or-feedback-flow',
                'severity': 'error',
                'measured': 0,
                'limit': 1,
                'object_ids': [],
            })
            errors.append(
                '[AI-Trace:T32-missing-backward-or-feedback-flow] Algorithm requires backward gradient / iterative update flow, '
                'but SVG contains only forward connectors (distinguish backward gradient / update loop semantically)'
            )

    # Grayscale luminance + dash-pattern separability audit across semantic connector roles
    grayscale_ambiguous_role_pairs: list[str] = []
    grayscale_connector_roles: dict[str, list[dict]] = {}
    for rname, combos in sorted(connector_role_styles.items()):
        grayscale_connector_roles[rname] = [
            {'color': col, 'luma': round(_hex_luma(col) or 0.0, 3), 'pattern': dsig, 'stroke_pt': sw_pt}
            for col, dsig, sw_pt in sorted(combos)
        ]
    active_roles = sorted(connector_role_styles.keys())
    for i_r in range(len(active_roles)):
        for j_r in range(i_r + 1, len(active_roles)):
            ra, rb = active_roles[i_r], active_roles[j_r]
            pair_flagged = False
            for col_a, dash_a, sw_a in connector_role_styles[ra]:
                luma_a = _hex_luma(col_a)
                if luma_a is None:
                    continue
                for col_b, dash_b, sw_b in connector_role_styles[rb]:
                    luma_b = _hex_luma(col_b)
                    if luma_b is None:
                        continue
                    if col_a != col_b and dash_a == dash_b and abs(sw_a - sw_b) < 0.20 and abs(luma_a - luma_b) < 0.12:
                        grayscale_ambiguous_role_pairs.append(
                            f'{ra}({col_a},Y={luma_a:.2f},{dash_a},{sw_a}pt) vs {rb}({col_b},Y={luma_b:.2f},{dash_b},{sw_b}pt)'
                        )
                        pair_flagged = True
                        break
                if pair_flagged:
                    break
    if grayscale_ambiguous_role_pairs:
        warnings.append(
            f'Grayscale role ambiguity ({len(grayscale_ambiguous_role_pairs)} pair(s)): '
            f'{grayscale_ambiguous_role_pairs[0]} — separate connector roles by luminance (dY>=0.12), dash pattern, or stroke width'
        )

    return dict(
        file=str(path),
        placement_width_mm=resolved_mm,
        figure_role=figure_role,
        profile=profile_name,
        measurement_version='visual-first-v2',
        measurement_complete=True,
        elements=dict(tags),
        craft=dict(
            mathjax_glyphs=math_fragment_count,
            math_glyph_paths=math_glyph_paths,
            display_equations=display_equation_count,
            formula_expressions=formula_expression_count,
            equation_operators=equation_operator_count,
            script_structures=script_structure_count,
            min_math_glyph_pt=min_math_glyph_pt,
            fake_tspan_math=fake_tspan_math,
            bold700_ratio=bold700_ratio,
            semantic_hex_colors=len(hex_colors),
            distinct_hex_colors=len(hex_colors),
            distinct_stroke_widths=len(stroke_widths),
            small_texts=small_texts[:6],
            small_scripts=small_scripts[:6],
            small_math_glyphs=small_math_glyphs[:6],
            grayscale_ok=len(grayscale_ambiguous_role_pairs) == 0,
            grayscale_ambiguous_role_pairs=grayscale_ambiguous_role_pairs[:6],
            grayscale_connector_roles=grayscale_connector_roles,
        ),
        ai_trace=dict(
            figure_role=figure_role,
            profile=profile_name,
            measurement_version='visual-first-v2.3',
            composition_mode=composition_mode,
            structural_ai_smell_proxy=structural_ai_smell_proxy,
            metrics=dict(
                math_fragment_count=math_fragment_count,
                math_glyph_count=math_glyph_paths,
                formula_expression_count=formula_expression_count,
                equation_operator_count=equation_operator_count,
                script_structure_count=script_structure_count,
                visible_char_proxy=visible_char_proxy,
                pill_badge_count=len(pill_badge_ids),
                pill_badge_ids=pill_badge_ids[:12],
                pastel_zone_cards=len(pastel_zone_ids),
                pastel_zone_ids=pastel_zone_ids[:8],
                pastel_zone_area_ratio=pastel_zone_area_ratio,
                cloned_barcode_strips=len(cloned_barcode_ids),
                cloned_barcode_ids=cloned_barcode_ids[:10],
                dashed_connector_count=dashed_connector_count,
                dashed_orthogonal_wires=len(dashed_orthogonal_wires),
                dashed_orthogonal_wire_ids=dashed_orthogonal_wires[:8],
                visible_connectors=visible_connector_count,
                verdict_badge_count=len(verdict_badge_ids),
                hype_slogan_count=len(hype_slogan_ids),
                overexplain_label_count=len(overexplain_label_ids),
                total_text_tokens=total_text_tokens,
                unverified_metric_marks=len(unverified_metric_ids),
                rounded_media_clips=len(rounded_media_clip_ids),
                cloned_kpi_headers=len(cloned_kpi_panel_ids),
                coarse_mask_polygons=len(coarse_mask_polygon_ids),
                axisless_bar_charts=len(axisless_bar_chart_ids),
                coordinate_plots=len(coordinate_plot_ids),
                architecture_leakage_count=len(architecture_leakage_ids),
                architecture_leakage_ids=architecture_leakage_ids[:8],
                method_solution_leakage_count=len(method_solution_leakage_ids),
                method_solution_leakage_ids=method_solution_leakage_ids[:8],
                internal_mechanism_leakage_count=len(internal_mechanism_leakage_ids),
                internal_mechanism_leakage_ids=internal_mechanism_leakage_ids[:8],
                competitor_name_leakage_count=len(competitor_name_leakage_ids),
                competitor_name_leakage_ids=competitor_name_leakage_ids[:8],
                benchmark_result_leakage_count=len(benchmark_result_leakage_ids),
                benchmark_result_leakage_ids=benchmark_result_leakage_ids[:8],
                qualitative_result_leakage_count=len(qualitative_result_ids),
                qualitative_result_leakage_ids=qualitative_result_ids[:8],
                concept_surfaces=concept_surface_count,
                concept_area_ratio=concept_area_ratio,
                independent_media_panel_count=len(dedup_panels),
                fragment_area_ratio=fragment_area_ratio,
                visual_evidence_area_ratio=visual_evidence_area_ratio,
                dominant_panel_area_ratio=dominant_panel_area_ratio,
                largest_uniform_grid_count=largest_uniform_grid_count,
                flat_image_grid_monotony=flat_grid_monotony,
                phenomenon_area_ratio=phenomenon_area_ratio,
                all_wire_ratio=all_wire_ratio,
            ),
            violations=violations,
            passed=not any(v['severity'] == 'error' for v in violations) and not errors,
        ),
        coverage=dict(
            bound_connections=bound_connections,
            relation_bindings=int(_num(root.get('data-relation-bindings'), 0)),
            unchecked_free_paths=unchecked_free_paths,
            closed_ports_verified=len(all_ports),
            semantic_zones=semantic_zones,
            phenomenon_area_ratio=phenomenon_area_ratio,
            evidence_ledger_entries=len(evidence_ledger),
        ),
        density=dict(
            text_nodes=text_total,
            prose_labels=prose_labels,
            prose_words=prose_words,
            total_text_tokens=total_text_tokens,
            visible_char_proxy=visible_char_proxy,
            large_cards=container_cards,
            wire_ratio=wire_ratio,
            all_wire_ratio=all_wire_ratio,
            dogleg_wires=dogleg_wires[:5],
            slide_phrases=slide_phrases[:5],
        ),
        errors=errors,
        warnings=warnings,
        note='Visual-first-v2 craft, AI-trace structural audit, Teaser anti-poster gate, and quantitative evidence diagnostic.',
    )


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('svg', type=Path)
    p.add_argument('--require-pure', action='store_true')
    p.add_argument('--width-mm', type=float, default=None, help='Target paper insertion width in mm')
    p.add_argument(
        '--profile',
        type=str,
        default=None,
        help='Policy profile (problem_motivation_teaser | problem_idea_teaser | pure_visual_teaser | empirical_hybrid_teaser | scientific_teaser | pictorial_teaser | teaser | method_overview | pictorial_method_overview | process_diagram)',
    )
    p.add_argument(
        '--role',
        type=str,
        choices=['method_overview', 'teaser'],
        default=None,
        help='Figure role when --profile is omitted (teaser defaults to problem_motivation_teaser)',
    )
    p.add_argument('--instance', type=Path, default=None, help='Optional instance.json with evidence_ledger for metric verification')
    p.add_argument('--write-grayscale', type=Path, default=None, help='Optional output path to write a Rec. 709 grayscale preview SVG')
    args = p.parse_args()
    try:
        result = inspect(
            args.svg,
            require_pure=args.require_pure,
            width_mm=args.width_mm,
            profile=args.profile,
            role=args.role,
            instance_path=args.instance,
        )
        if args.write_grayscale is not None:
            out_gray = write_grayscale_svg(args.svg, args.write_grayscale)
            result['grayscale_preview_svg'] = str(out_gray)
    except (OSError, ET.ParseError, ValueError, FileNotFoundError) as exc:
        result = {'errors': [str(exc)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result['errors'] else 0)
