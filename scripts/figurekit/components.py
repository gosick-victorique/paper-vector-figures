"""Object-returning publication components built on `figurekit.Scene`."""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from math import cos, hypot, pi, sin
from typing import Sequence

from .geometry import Anchor, BBox, Point, Polygon
from .scene import Scene, SceneNode
from .styles import auto_contrast_ink, lerp_hex


def add_semantic_zone(
    scene: Scene,
    id: str,
    bounds: BBox,
    tint_key: str = 'zone_neutral',
    border_color: str | None = None,
    dashed: bool = False,
    rx: float = 5.0,
    semantic_ref: str | None = None,
) -> SceneNode:
    """Frameless or hairline-bounded pale semantic zone (e.g., Off-backbone Buffer / Zoom Inset)."""
    fill = scene.style.ink(tint_key) if tint_key in scene.style.data['palette']['ink'] else tint_key
    stroke_attr = 'stroke="none"'
    if border_color:
        sw = scene.style.stroke('callout')
        dash = ' stroke-dasharray="3.2,2.4"' if dashed else ''
        stroke_attr = f'stroke="{border_color}" stroke-width="{sw:.2f}"{dash}'
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    markup = (
        f'<rect data-id="{escape(id)}" data-zone="semantic"{sem} '
        f'x="{bounds.x:.2f}" y="{bounds.y:.2f}" width="{bounds.w:.2f}" height="{bounds.h:.2f}" '
        f'rx="{rx:.2f}" fill="{fill}" {stroke_attr}/>'
    )
    node = SceneNode(
        id=id,
        kind='semantic_zone',
        bounds=bounds,
        markup=markup,
        layer=5,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)


def add_callout_frustum(
    scene: Scene,
    id: str,
    src_points: tuple[Point, Point],
    dst_points: tuple[Point, Point],
    color: str | None = None,
    fill_opacity: float = 0.075,
    semantic_ref: str | None = None,
) -> SceneNode:
    """Tetris3D / GaussRender magnifying callout cone visually distinct from dataflow arrows."""
    c = color or scene.style.ink('secondary')
    sw = scene.style.stroke('callout')
    s1, s2 = src_points
    d1, d2 = dst_points
    poly: Polygon = [s1, s2, d2, d1]
    pts_str = ' '.join(f'{x:.2f},{y:.2f}' for x, y in poly)
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    bounds = BBox(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    markup = (
        f'<g data-id="{escape(id)}" data-connection-role="callout"{sem}>'
        f'<polygon points="{pts_str}" fill="{c}" fill-opacity="{fill_opacity:.3f}" stroke="none"/>'
        f'<line x1="{s1[0]:.2f}" y1="{s1[1]:.2f}" x2="{d1[0]:.2f}" y2="{d1[1]:.2f}" '
        f'stroke="{c}" stroke-width="{sw:.2f}" stroke-dasharray="2.8,2.2" stroke-opacity="0.72"/>'
        f'<line x1="{s2[0]:.2f}" y1="{s2[1]:.2f}" x2="{d2[0]:.2f}" y2="{d2[1]:.2f}" '
        f'stroke="{c}" stroke-width="{sw:.2f}" stroke-dasharray="2.8,2.2" stroke-opacity="0.72"/>'
        f'</g>'
    )
    node = SceneNode(
        id=id,
        kind='callout_frustum',
        bounds=bounds,
        markup=markup,
        layer=8,
        outline=poly,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)


def add_patch_grid(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    size: float,
    rows: int,
    cols: int,
    retained: set[int],
    newly_pruned: set[int] | None = None,
    restored: set[int] | None = None,
    image_data_url: str | None = None,
    cell_fills: dict[int, str] | None = None,
    highlights: dict[int, dict[str, str | float | bool]] | None = None,
    badge_indices: dict[int, str] | None = None,
    critical_cells: Sequence[int] = (),
    semantic_prefix: str = 'patch',
    rx: float = 3.2,
    layer: int = 20,
) -> SceneNode:
    """Zero-occlusion front-facing R x C patch state grid with single-pass shared grid dividers."""
    newly_pruned = set(newly_pruned or ())
    restored = set(restored or ())
    highlights = highlights or {}
    badge_indices = badge_indices or {}
    cell_fills = cell_fills or {}

    cw = size / cols
    ch = size / rows
    sw_grid = scene.style.stroke('internal_grid')
    sw_out = scene.style.stroke('object_outline')
    data_role = scene.style.role('data')

    clip_id = f'{id}--outer-clip'
    kept_clip_id = f'{id}--kept-clip'
    rest_clip_id = f'{id}--rest-clip'
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}"/></clipPath>')

    parts: list[str] = [f'<g data-id="{escape(id)}">']
    # Base canvas of the grid (negative space for pruned slots)
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" '
        f'fill="#F8FAFC" stroke="none"/>'
    )

    sub_anchors: dict[str, Anchor] = {}
    kept_rects: list[str] = []
    rest_rects: list[str] = []

    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c + 1
            cx0 = x + c * cw
            cy0 = y + r * ch
            cb = BBox(cx0, cy0, cw, ch)
            cpoly = cb.to_polygon()
            sref = f'{semantic_prefix}:{idx}'
            sub_anchors[f'cell:{idx}.center'] = Anchor(id, f'cell:{idx}.center', cb.center, 'center', cpoly, sref)
            sub_anchors[f'cell:{idx}.top'] = Anchor(id, f'cell:{idx}.top', (cx0 + cw * 0.5, cy0), 'top', cpoly, sref)
            sub_anchors[f'cell:{idx}.bottom'] = Anchor(id, f'cell:{idx}.bottom', (cx0 + cw * 0.5, cy0 + ch), 'bottom', cpoly, sref)
            sub_anchors[f'cell:{idx}.left'] = Anchor(id, f'cell:{idx}.left', (cx0, cy0 + ch * 0.5), 'left', cpoly, sref)
            sub_anchors[f'cell:{idx}.right'] = Anchor(id, f'cell:{idx}.right', (cx0 + cw, cy0 + ch * 0.5), 'right', cpoly, sref)

            if idx in critical_cells:
                scene.register_surface(f'{id}:cell:{idx}', cpoly, z_index=layer, opaque=True, critical=True, max_occlusion=0.15)

            if idx in retained:
                kept_rects.append(f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}"/>')
                if not image_data_url:
                    fill = cell_fills.get(idx, data_role['fill'])
                    parts.append(f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" fill="{fill}"/>')
            elif idx in restored:
                rest_rects.append(f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}"/>')
                if not image_data_url:
                    fill = cell_fills.get(idx, scene.style.role('auxiliary')['fill'])
                    parts.append(f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" fill="{fill}"/>')
            elif idx in newly_pruned:
                parts.append(
                    f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
                    f'fill="{scene.style.role("auxiliary")["ghost"]}"/>'
                )

    if image_data_url:
        # Very faint ghost image across whole patch grid so spatial context remains legible
        parts.append(
            f'<image clip-path="url(#{escape(clip_id)})" x="{x:.2f}" y="{y:.2f}" '
            f'width="{size:.2f}" height="{size:.2f}" href="{image_data_url}" opacity="0.14" preserveAspectRatio="none"/>'
        )
        if kept_rects:
            scene.add_def(f'<clipPath id="{escape(kept_clip_id)}">{"".join(kept_rects)}</clipPath>')
            parts.append(
                f'<image clip-path="url(#{escape(kept_clip_id)})" x="{x:.2f}" y="{y:.2f}" '
                f'width="{size:.2f}" height="{size:.2f}" href="{image_data_url}" opacity="1.0" preserveAspectRatio="none"/>'
            )
        if rest_rects:
            scene.add_def(f'<clipPath id="{escape(rest_clip_id)}">{"".join(rest_rects)}</clipPath>')
            parts.append(
                f'<image clip-path="url(#{escape(rest_clip_id)})" x="{x:.2f}" y="{y:.2f}" '
                f'width="{size:.2f}" height="{size:.2f}" href="{image_data_url}" opacity="0.88" preserveAspectRatio="none"/>'
            )
            for rect_str in rest_rects:
                parts.append(rect_str.replace('/>', f' fill="{scene.style.role("auxiliary")["base"]}" fill-opacity="0.16"/>'))

    # Single-pass shared internal grid lines (drawn ONCE per shared edge!)
    parts.append(f'<g clip-path="url(#{escape(clip_id)})">')
    grid_stroke = '#FFFFFF' if image_data_url else scene.style.ink('grid')
    grid_op = '0.82' if image_data_url else '0.9'
    for c in range(1, cols):
        gx = x + c * cw
        parts.append(
            f'<line x1="{gx:.2f}" y1="{y:.2f}" x2="{gx:.2f}" y2="{y + size:.2f}" '
            f'stroke="{grid_stroke}" stroke-opacity="{grid_op}" stroke-width="{sw_grid:.2f}"/>'
        )
    for r in range(1, rows):
        gy = y + r * ch
        parts.append(
            f'<line x1="{x:.2f}" y1="{gy:.2f}" x2="{x + size:.2f}" y2="{gy:.2f}" '
            f'stroke="{grid_stroke}" stroke-opacity="{grid_op}" stroke-width="{sw_grid:.2f}"/>'
        )
    parts.append('</g>')

    # Subtle X / dashed inset for newly pruned slots
    for idx in sorted(newly_pruned):
        r, c = divmod(idx - 1, cols)
        cx0, cy0 = x + c * cw, y + r * ch
        if idx not in highlights:
            parts.append(
                f'<rect x="{cx0 + 1.1:.2f}" y="{cy0 + 1.1:.2f}" width="{cw - 2.2:.2f}" height="{ch - 2.2:.2f}" '
                f'rx="1.2" fill="none" stroke="{scene.style.ink("muted")}" '
                f'stroke-width="{sw_grid:.2f}" stroke-dasharray="2.0,1.6"/>'
            )

    # Outer grid frame
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" '
        f'fill="none" stroke="{scene.style.ink("primary")}" stroke-width="{sw_out:.2f}"/>'
    )

    # Focal cell highlights & compact corner index pills
    fs_idx, fw_idx, _ = scene.style.font_role('trace_index')
    fs_badge = max(fs_idx * 0.88, scene.style.pt_to_units(6.5))
    sw_flow = scene.style.stroke('primary_flow')
    for idx, spec in highlights.items():
        r, c = divmod(idx - 1, cols)
        cx0, cy0 = x + c * cw, y + r * ch
        h_color = str(spec.get('stroke', scene.style.role('trace')['base']))
        h_fill = spec.get('fill')
        h_dash = ' stroke-dasharray="2.2,1.5"' if spec.get('dashed') else ''
        h_sw = float(spec.get('width', sw_flow))
        if h_fill:
            parts.append(
                f'<rect x="{cx0 + 0.8:.2f}" y="{cy0 + 0.8:.2f}" width="{cw - 1.6:.2f}" height="{ch - 1.6:.2f}" '
                f'rx="1.3" fill="{h_fill}" fill-opacity="{float(spec.get("fill_opacity", 0.28)):.2f}" stroke="none"/>'
            )
        parts.append(
            f'<rect x="{cx0 + 0.8:.2f}" y="{cy0 + 0.8:.2f}" width="{cw - 1.6:.2f}" height="{ch - 1.6:.2f}" '
            f'rx="1.3" fill="none" stroke="{h_color}" stroke-width="{h_sw:.2f}"{h_dash}/>'
        )

    for idx, label_txt in badge_indices.items():
        r, c = divmod(idx - 1, cols)
        cx0, cy0 = x + c * cw, y + r * ch
        spec = highlights.get(idx, {})
        b_col = str(spec.get('stroke', scene.style.ink('primary')))
        pill_w = min(cw - 1.6, max(cw * 0.62, len(label_txt) * fs_badge * 0.56 + 3.0))
        pill_h = min(ch - 1.6, fs_badge * 1.16)
        px0 = cx0 + (cw - pill_w) * 0.5
        py0 = cy0 + (ch - pill_h) * 0.5
        parts.append(
            f'<rect x="{px0:.2f}" y="{py0:.2f}" width="{pill_w:.2f}" height="{pill_h:.2f}" rx="1.8" '
            f'fill="#FFFFFF" fill-opacity="0.90" stroke="{b_col}" stroke-width="{sw_grid:.2f}"/>'
            f'<text x="{cx0 + cw * 0.5:.2f}" y="{cy0 + ch * 0.5 + fs_badge * 0.34:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs_badge:.2f}" '
            f'font-weight="{fw_idx}" fill="{b_col}" text-anchor="middle">{escape(label_txt)}</text>'
        )

    parts.append('</g>')
    bounds = BBox(x, y, size, size)
    node = SceneNode(
        id=id,
        kind='patch_grid',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_prefix,
    )
    return scene.register_node(node)


def add_budget_strip(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    segments: Sequence[dict[str, object]],
    semantic_ref: str = 'exact_budget',
    layer: int = 20,
) -> SceneNode:
    """Data-driven exact-proportion segmented bar (0.0% proportion drift from `instance.json`)."""
    total = sum(float(s['value']) for s in segments)
    if total <= 0:
        raise ValueError('Budget segments must sum to a positive total')
    sw_out = scene.style.stroke('object_outline')
    sw_div = scene.style.stroke('callout')
    rx = 3.0
    clip_id = f'{id}--clip'
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath>')

    parts = [f'<g data-id="{escape(id)}" data-semantic-ref="{escape(semantic_ref)}">', f'<g clip-path="url(#{escape(clip_id)})">']
    sub_anchors: dict[str, Anchor] = {}
    cursor = x
    dividers: list[float] = []
    math_overlays: list[str] = []

    for idx, seg in enumerate(segments):
        val = float(seg['value'])
        seg_w = (w - (cursor - x)) if idx == len(segments) - 1 else (w * val / total)
        fill = str(seg.get('fill', scene.style.role('data')['fill']))
        text_color = str(seg.get('color', scene.style.ink('primary')))
        parts.append(f'<rect x="{cursor:.2f}" y="{y:.2f}" width="{seg_w:.2f}" height="{h:.2f}" fill="{fill}"/>')
        if idx > 0:
            dividers.append(cursor)
        sb = BBox(cursor, y, seg_w, h)
        spoly = sb.to_polygon()
        skey = str(seg.get('key', idx))
        sref = str(seg.get('semantic_ref', f'{semantic_ref}:{skey}'))
        sub_anchors[f'seg:{skey}.top'] = Anchor(id, f'seg:{skey}.top', (cursor + seg_w * 0.5, y), 'top', spoly, sref)
        sub_anchors[f'seg:{skey}.bottom'] = Anchor(id, f'seg:{skey}.bottom', (cursor + seg_w * 0.5, y + h), 'bottom', spoly, sref)
        sub_anchors[f'seg:{skey}.center'] = Anchor(id, f'seg:{skey}.center', sb.center, 'center', spoly, sref)
        if seg.get('tex'):
            glyph = scene.measure_math(str(seg['tex']), font_pt=float(seg.get('font_pt', 7.8)), color=text_color)
            placed, _ = glyph.place(cursor + seg_w * 0.5, y + h * 0.52, anchor='middle', valign='middle', semantic_ref=sref)
            math_overlays.append(placed)
        cursor += seg_w

    for dx in dividers:
        parts.append(
            f'<line x1="{dx:.2f}" y1="{y:.2f}" x2="{dx:.2f}" y2="{y + h:.2f}" '
            f'stroke="{scene.style.ink("primary")}" stroke-width="{sw_div:.2f}"/>'
        )
    parts.append('</g>')
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
        f'fill="none" stroke="{scene.style.ink("primary")}" stroke-width="{sw_out:.2f}"/>'
    )
    parts.extend(math_overlays)
    parts.append('</g>')

    node = SceneNode(
        id=id,
        kind='budget_strip',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_feature_strip(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    values: Sequence[float],
    low_color: str,
    high_color: str,
    border_color: str,
    dashed: bool = False,
    vmin: float | None = None,
    vmax: float | None = None,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """1 x D vector strip driven by real numeric entries with single-pass cell dividers."""
    if not values:
        raise ValueError('Feature strip requires at least one value')
    lo = min(values) if vmin is None else vmin
    hi = max(values) if vmax is None else vmax
    span = max(1e-9, hi - lo)
    cw = w / len(values)
    sw_grid = scene.style.stroke('internal_grid')
    sw_out = scene.style.stroke('object_outline')
    rx = 2.2
    clip_id = f'{id}--clip'
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath>')
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}"{sem}>', f'<g clip-path="url(#{escape(clip_id)})">']
    for k, val in enumerate(values):
        t = round(((float(val) - lo) / span) * 12.0) / 12.0
        fill = lerp_hex(low_color, high_color, 0.20 + 0.72 * t)
        parts.append(f'<rect data-colormap="true" x="{x + k * cw:.2f}" y="{y:.2f}" width="{cw:.2f}" height="{h:.2f}" fill="{fill}"/>')
    for k in range(1, len(values)):
        gx = x + k * cw
        parts.append(
            f'<line x1="{gx:.2f}" y1="{y:.2f}" x2="{gx:.2f}" y2="{y + h:.2f}" '
            f'stroke="#FFFFFF" stroke-opacity="0.88" stroke-width="{sw_grid:.2f}"/>'
        )
    parts.append('</g>')
    dash_attr = ' stroke-dasharray="2.4,1.6"' if dashed else ''
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
        f'fill="none" stroke="{border_color}" stroke-width="{sw_out:.2f}"{dash_attr}/>'
    )
    parts.append('</g>')
    node = SceneNode(id=id, kind='feature_strip', bounds=BBox(x, y, w, h), markup='\n'.join(parts), layer=layer, semantic_ref=semantic_ref)
    return scene.register_node(node)


def add_matrix(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    cell_w: float,
    cell_h: float,
    values: Sequence[Sequence[float]],
    low_color: str = '#F4F7FB',
    high_color: str = '#2C4D72',
    border_color: str | None = None,
    vmin: float | None = None,
    vmax: float | None = None,
    highlights: dict[tuple[int, int], dict[str, str | float]] | None = None,
    row_labels: Sequence[str] | None = None,
    col_labels: Sequence[str] | None = None,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """Numeric-driven R x C heatmap/matrix with single-pass shared grid dividers and cell anchors."""
    rows = len(values)
    cols = len(values[0]) if rows else 0
    if rows == 0 or cols == 0:
        raise ValueError('Matrix must be non-empty')
    flat = [float(v) for row in values for v in row]
    lo = min(flat) if vmin is None else vmin
    hi = max(flat) if vmax is None else vmax
    span = max(1e-9, hi - lo)
    w = cols * cell_w
    h = rows * cell_h
    sw_grid = scene.style.stroke('internal_grid')
    sw_out = scene.style.stroke('object_outline')
    b_col = border_color or scene.style.ink('primary')
    highlights = highlights or {}

    clip_id = f'{id}--clip'
    rx = 2.6
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath>')
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}"{sem}>', f'<g clip-path="url(#{escape(clip_id)})">']
    sub_anchors: dict[str, Anchor] = {}

    for r in range(rows):
        for c in range(cols):
            cx0 = x + c * cell_w
            cy0 = y + r * cell_h
            t = round(((float(values[r][c]) - lo) / span) * 16.0) / 16.0
            fill = lerp_hex(low_color, high_color, 0.10 + 0.84 * t)
            if (r, c) in highlights and 'fill' in highlights[(r, c)]:
                fill = str(highlights[(r, c)]['fill'])
            parts.append(f'<rect data-colormap="true" x="{cx0:.2f}" y="{cy0:.2f}" width="{cell_w:.2f}" height="{cell_h:.2f}" fill="{fill}"/>')
            cb = BBox(cx0, cy0, cell_w, cell_h)
            cp = cb.to_polygon()
            for sname, pt in (
                ('center', cb.center),
                ('top', (cx0 + cell_w * 0.5, cy0)),
                ('bottom', (cx0 + cell_w * 0.5, cy0 + cell_h)),
                ('left', (cx0, cy0 + cell_h * 0.5)),
                ('right', (cx0 + cell_w, cy0 + cell_h * 0.5)),
            ):
                sub_anchors[f'cell:{r},{c}.{sname}'] = Anchor(id, f'cell:{r},{c}.{sname}', pt, sname, cp, semantic_ref)

    for c in range(1, cols):
        gx = x + c * cell_w
        parts.append(f'<line x1="{gx:.2f}" y1="{y:.2f}" x2="{gx:.2f}" y2="{y + h:.2f}" stroke="#FFFFFF" stroke-opacity="0.82" stroke-width="{sw_grid:.2f}"/>')
    for r in range(1, rows):
        gy = y + r * cell_h
        parts.append(f'<line x1="{x:.2f}" y1="{gy:.2f}" x2="{x + w:.2f}" y2="{gy:.2f}" stroke="#FFFFFF" stroke-opacity="0.82" stroke-width="{sw_grid:.2f}"/>')
    parts.append('</g>')
    parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="none" stroke="{b_col}" stroke-width="{sw_out:.2f}"/>')

    sw_flow = scene.style.stroke('primary_flow')
    for (r, c), spec in highlights.items():
        cx0 = x + c * cell_w
        cy0 = y + r * cell_h
        st = str(spec.get('stroke', scene.style.role('trace')['dark']))
        sw_h = float(spec.get('width', sw_flow))
        parts.append(
            f'<rect x="{cx0 + 0.6:.2f}" y="{cy0 + 0.6:.2f}" width="{cell_w - 1.2:.2f}" height="{cell_h - 1.2:.2f}" '
            f'rx="1.2" fill="none" stroke="{st}" stroke-width="{sw_h:.2f}"/>'
        )

    fs_idx, _, _ = scene.style.font_role('secondary_label')
    fs_tick = max(scene.style.pt_to_units(6.5), fs_idx * 0.88)
    if row_labels:
        for r, rlab in enumerate(row_labels):
            parts.append(
                f'<text x="{x - 3.2:.2f}" y="{y + (r + 0.5) * cell_h + fs_tick * 0.34:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_tick:.2f}" '
                f'font-weight="500" fill="{scene.style.ink("secondary")}" text-anchor="end">{escape(rlab)}</text>'
            )
    if col_labels:
        for c, clab in enumerate(col_labels):
            parts.append(
                f'<text x="{x + (c + 0.5) * cell_w:.2f}" y="{y - 3.0:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_tick:.2f}" '
                f'font-weight="500" fill="{scene.style.ink("secondary")}" text-anchor="middle">{escape(clab)}</text>'
            )

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='matrix',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_operator(
    scene: Scene,
    id: str,
    cx: float,
    cy: float,
    op: str,
    radius: float = 8.4,
    stroke_color: str | None = None,
    fill: str = '#FFFFFF',
    semantic_ref: str | None = None,
    layer: int = 25,
) -> SceneNode:
    """Single-ring publication operator node (eliminates double-circled `⊕/⊗` glyph bloat)."""
    st = stroke_color or scene.style.ink('primary')
    sw = scene.style.stroke('object_outline')
    poly: Polygon = [(cx + radius * cos(2 * pi * k / 16), cy + radius * sin(2 * pi * k / 16)) for k in range(16)]
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [
        f'<g data-id="{escape(id)}" data-operator="{escape(op)}"{sem}>',
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{radius:.2f}" fill="{fill}" stroke="{st}" stroke-width="{sw:.2f}"/>',
    ]
    arm = radius * 0.46
    if op == '+':
        parts.append(f'<line x1="{cx - arm:.2f}" y1="{cy:.2f}" x2="{cx + arm:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
        parts.append(f'<line x1="{cx:.2f}" y1="{cy - arm:.2f}" x2="{cx:.2f}" y2="{cy + arm:.2f}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
    elif op == '-':
        parts.append(f'<line x1="{cx - arm:.2f}" y1="{cy:.2f}" x2="{cx + arm:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
    elif op in ('x', '*', 'mul', 'dot'):
        if op == 'dot':
            parts.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{radius * 0.22:.2f}" fill="{st}"/>')
        else:
            d = arm * 0.76
            parts.append(f'<line x1="{cx - d:.2f}" y1="{cy - d:.2f}" x2="{cx + d:.2f}" y2="{cy + d:.2f}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
            parts.append(f'<line x1="{cx - d:.2f}" y1="{cy + d:.2f}" x2="{cx + d:.2f}" y2="{cy - d:.2f}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
    else:
        glyph = scene.measure_math(op, font_pt=7.6, color=st, math_role='operator')
        placed, _ = glyph.place(cx, cy, anchor='middle', valign='middle', semantic_ref=semantic_ref)
        parts.append(placed)
    parts.append('</g>')

    bounds = BBox(cx - radius, cy - radius, 2 * radius, 2 * radius)
    node = SceneNode(
        id=id,
        kind='operator',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        outline=poly,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_module_box(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str | None = None,
    tex: str | None = None,
    split_x: float | None = None,
    left_label: str | None = None,
    right_tex: str | None = None,
    fill: str = '#FFFFFF',
    stroke_color: str | None = None,
    text_color: str | None = None,
    rx: float = 3.5,
    dashed: bool = False,
    font_pt: float = 8.0,
    weight: int = 500,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """Clean module block (e.g., `LN | W_q`, `Cls Head`, `Dense Head`) with exact anchors."""
    st = stroke_color or scene.style.ink('primary')
    tc = text_color or scene.style.ink('primary')
    sw = scene.style.stroke('object_outline')
    dash_attr = ' stroke-dasharray="2.8,2.0"' if dashed else ''
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [
        f'<g data-id="{escape(id)}"{sem}>',
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
        f'fill="{fill}" stroke="{st}" stroke-width="{sw:.2f}"{dash_attr}/>',
    ]
    fs = scene.style.pt_to_units(font_pt)
    if split_x is not None:
        sx = x + split_x
        parts.append(
            f'<line x1="{sx:.2f}" y1="{y + 2.0:.2f}" x2="{sx:.2f}" y2="{y + h - 2.0:.2f}" '
            f'stroke="{st}" stroke-opacity="0.45" stroke-width="{scene.style.stroke("callout"):.2f}"/>'
        )
        if left_label:
            parts.append(
                f'<text x="{x + split_x * 0.5:.2f}" y="{y + h * 0.5 + fs * 0.34:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs * 0.92:.2f}" '
                f'font-weight="{weight}" fill="{tc}" text-anchor="middle">{escape(left_label)}</text>'
            )
            scene._text_records.append({'id': f'{id}:left', 'text': left_label, 'pt': font_pt * 0.92, 'weight': weight})
        if right_tex:
            glyph = scene.measure_math(right_tex, font_pt=font_pt, color=tc, math_role='operator')
            placed, _ = glyph.place(sx + (w - split_x) * 0.5, y + h * 0.52, anchor='middle', valign='middle')
            parts.append(placed)
    elif tex:
        glyph = scene.measure_math(tex, font_pt=font_pt, color=tc, math_role='inline_symbol')
        placed, _ = glyph.place(x + w * 0.5, y + h * 0.52, anchor='middle', valign='middle')
        parts.append(placed)
    elif label:
        parts.append(
            f'<text x="{x + w * 0.5:.2f}" y="{y + h * 0.5 + fs * 0.35:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs:.2f}" '
            f'font-weight="{weight}" fill="{tc}" text-anchor="middle">{escape(label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:label', 'text': label, 'pt': font_pt, 'weight': weight})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='module',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_port_badge(
    scene: Scene,
    id: str,
    cx: float,
    cy: float,
    tex: str,
    role_name: str = 'trace',
    port_key: str | None = None,
    mode: str = 'emit',
    semantic_ref: str | None = None,
    font_pt: float = 7.6,
    pad_x: float = 5.0,
    pad_y: float = 2.6,
    layer: int = 28,
) -> SceneNode:
    """Color-matched semantic port token enforcing `Closed-Port Contract` (`emit` / `consume`)."""
    role = scene.style.role(role_name)
    glyph = scene.measure_math(tex, font_pt=font_pt, color=role['dark'], math_role='inline_symbol')
    w = glyph.w + 2 * pad_x
    h = max(glyph.h + 2 * pad_y, scene.style.pt_to_units(font_pt) * 1.48)
    x = cx - w * 0.5
    y = cy - h * 0.5
    sw = scene.style.stroke('object_outline')
    sref = semantic_ref or port_key or id

    if port_key:
        if mode == 'emit':
            scene.emit_port(port_key, id, sref)
        elif mode == 'consume':
            scene.consume_port(port_key, id, sref)
        else:
            raise ValueError(f'Port mode must be emit or consume, got {mode!r}')

    port_attr = f' data-port-{mode}="{escape(port_key)}"' if port_key else ''
    placed, _ = glyph.place(cx, cy, anchor='middle', valign='middle', semantic_ref=sref)
    markup = (
        f'<g data-id="{escape(id)}" data-semantic-ref="{escape(sref)}"{port_attr}>'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{h * 0.46:.2f}" '
        f'fill="{role["fill"]}" stroke="{role["base"]}" stroke-width="{sw:.2f}"/>'
        f'{placed}</g>'
    )
    node = SceneNode(
        id=id,
        kind='port_badge',
        bounds=BBox(x, y, w, h),
        markup=markup,
        layer=layer,
        semantic_ref=sref,
    )
    return scene.register_node(node)


# =============================================================================
# v0.21.0 TOP-VENUE VISUAL GRAMMAR PRIMITIVES
# =============================================================================

def add_token_sequence(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    token_ids: Sequence[int],
    orientation: str = 'vertical',
    layout: str = 'packed',
    total_slots: int = 16,
    token_w: float = 20.0,
    token_h: float = 7.2,
    gap: float = 2.0,
    special_tokens: Sequence[dict[str, object]] = (),
    special_gap: float = 4.5,
    base_fill: str | None = None,
    tracked_styles: dict[int, dict[str, object]] | None = None,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """VGGT / PyramidDrop / FastV data-driven token sequence whose physical extent steps down as tokens shrink."""
    tracked_styles = tracked_styles or {}
    bfill = base_fill or scene.style.role('data').get('token', scene.style.role('data')['mid'])
    sw_out = scene.style.stroke('object_outline')
    sw_grid = scene.style.stroke('internal_grid')
    fs_id = scene.style.pt_to_units(6.5)

    parts: list[str] = [f'<g data-id="{escape(id)}"' + (f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else '') + '>']
    sub_anchors: dict[str, Anchor] = {}

    is_vert = orientation == 'vertical'
    pitch = (token_h + gap) if is_vert else (token_w + gap)
    cursor = y if is_vert else x

    # 1. Special header tokens (e.g., active task register r_t, class token c) visually distinct & excluded from patch count
    for sp in special_tokens:
        skey = str(sp['key'])
        sfill = str(sp.get('fill', scene.style.role('controller').get('token', '#E59242')))
        sst = sp.get('stroke')
        srx = float(sp.get('rx', 2.2))
        sh = float(sp.get('h', token_h + 1.4)) if is_vert else token_h
        sw = token_w if is_vert else float(sp.get('w', token_w + 2.0))
        sx = x if is_vert else cursor
        sy = cursor if is_vert else y
        st_attr = f'stroke="{sst}" stroke-width="{sw_out:.2f}"' if sst else 'stroke="none"'
        parts.append(f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{sw:.2f}" height="{sh:.2f}" rx="{srx:.2f}" fill="{sfill}" {st_attr}/>')
        if sp.get('label'):
            ink = str(sp.get('text_color', auto_contrast_ink(sfill)))
            parts.append(
                f'<text x="{sx + sw * 0.5:.2f}" y="{sy + sh * 0.5 + fs_id * 0.34:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_id:.2f}" '
                f'font-weight="600" fill="{ink}" text-anchor="middle">{escape(str(sp["label"]))}</text>'
            )
            scene._text_records.append({'id': f'{id}:sp:{skey}', 'text': str(sp['label']), 'pt': 6.5, 'weight': 600})
        sb = BBox(sx, sy, sw, sh)
        spoly = sb.to_polygon()
        sref = str(sp.get('semantic_ref', f'{id}:special:{skey}'))
        for sname, pt in (
            ('center', sb.center),
            ('top', (sx + sw * 0.5, sy)),
            ('bottom', (sx + sw * 0.5, sy + sh)),
            ('left', (sx, sy + sh * 0.5)),
            ('right', (sx + sw, sy + sh * 0.5)),
        ):
            sub_anchors[f'special:{skey}.{sname}'] = Anchor(id, f'special:{skey}.{sname}', pt, sname, spoly, sref)
        cursor += (sh + gap) if is_vert else (sw + gap)

    if special_tokens:
        sep_pos = cursor - gap * 0.5 + special_gap * 0.35
        if is_vert:
            parts.append(
                f'<line x1="{x + 1.0:.2f}" y1="{sep_pos:.2f}" x2="{x + token_w - 1.0:.2f}" y2="{sep_pos:.2f}" '
                f'stroke="{scene.style.ink("grid")}" stroke-width="{sw_grid:.2f}"/>'
            )
        else:
            parts.append(
                f'<line x1="{sep_pos:.2f}" y1="{y + 1.0:.2f}" x2="{sep_pos:.2f}" y2="{y + token_h - 1.0:.2f}" '
                f'stroke="{scene.style.ink("grid")}" stroke-width="{sw_grid:.2f}"/>'
            )
        cursor += special_gap

    active_start = cursor
    retained_set = set(token_ids)
    slots = list(token_ids) if layout == 'packed' else list(range(1, total_slots + 1))

    for idx_pos, tid in enumerate(slots):
        tx = x if is_vert else (active_start + idx_pos * pitch)
        ty = (active_start + idx_pos * pitch) if is_vert else y
        tb = BBox(tx, ty, token_w, token_h)
        tpoly = tb.to_polygon()

        if layout == 'indexed' and tid not in retained_set:
            parts.append(
                f'<rect x="{tx:.2f}" y="{ty:.2f}" width="{token_w:.2f}" height="{token_h:.2f}" rx="1.6" '
                f'fill="#F8FAFC" stroke="{scene.style.ink("grid")}" stroke-width="{sw_grid:.2f}" stroke-dasharray="1.8,1.4"/>'
            )
            continue

        tspec = tracked_styles.get(tid, {})
        tfill = str(tspec.get('fill', bfill))
        tst = tspec.get('stroke')
        st_attr = f'stroke="{tst}" stroke-width="{sw_out:.2f}"' if tst else 'stroke="none"'
        parts.append(
            f'<rect x="{tx:.2f}" y="{ty:.2f}" width="{token_w:.2f}" height="{token_h:.2f}" rx="1.8" '
            f'fill="{tfill}" {st_attr}/>'
        )
        if tspec.get('show_id', tid in tracked_styles):
            lbl = str(tspec.get('label', tid))
            side_mode = str(tspec.get('id_side', 'inside'))
            if side_mode in ('left', 'right'):
                lx = (tx - 3.2) if side_mode == 'left' else (tx + token_w + 3.2)
                lanc = 'end' if side_mode == 'left' else 'start'
                tcol = str(tspec.get('text_color', tfill))
                tick_x1 = tx if side_mode == 'left' else (tx + token_w)
                tick_x2 = (tx - 2.0) if side_mode == 'left' else (tx + token_w + 2.0)
                parts.append(
                    f'<line x1="{tick_x1:.2f}" y1="{ty + token_h * 0.5:.2f}" x2="{tick_x2:.2f}" y2="{ty + token_h * 0.5:.2f}" '
                    f'stroke="{tcol}" stroke-width="{sw_grid:.2f}"/>'
                    f'<text x="{lx:.2f}" y="{ty + token_h * 0.5 + fs_id * 0.35:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs_id:.2f}" '
                    f'font-weight="600" fill="{tcol}" text-anchor="{lanc}">{escape(lbl)}</text>'
                )
            else:
                ink = str(tspec.get('text_color', auto_contrast_ink(tfill)))
                parts.append(
                    f'<text x="{tx + token_w * 0.5:.2f}" y="{ty + token_h * 0.5 + fs_id * 0.35:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs_id:.2f}" '
                    f'font-weight="600" fill="{ink}" text-anchor="middle">{escape(lbl)}</text>'
                )
            scene._text_records.append({'id': f'{id}:tok:{tid}', 'text': lbl, 'pt': 6.5, 'weight': 600})
            scene.register_surface(f'{id}:token:{tid}', tpoly, z_index=layer, opaque=True, critical=True, max_occlusion=0.15)

        tref = f'patch:{tid}'
        for sname, pt in (
            ('center', tb.center),
            ('top', (tx + token_w * 0.5, ty)),
            ('bottom', (tx + token_w * 0.5, ty + token_h)),
            ('left', (tx, ty + token_h * 0.5)),
            ('right', (tx + token_w, ty + token_h * 0.5)),
        ):
            sub_anchors[f'token:{tid}.{sname}'] = Anchor(id, f'token:{tid}.{sname}', pt, sname, tpoly, tref)

    active_extent = max(token_h if is_vert else token_w, len(slots) * pitch - gap)
    total_w = token_w if is_vert else ((active_start - x) + active_extent)
    total_h = ((active_start - y) + active_extent) if is_vert else token_h
    ab = BBox(x, active_start, token_w, active_extent) if is_vert else BBox(active_start, y, active_extent, token_h)
    apoly = ab.to_polygon()
    sub_anchors['active.left'] = Anchor(id, 'active.left', (ab.x, ab.center[1]), 'left', apoly, semantic_ref)
    sub_anchors['active.right'] = Anchor(id, 'active.right', (ab.x2, ab.center[1]), 'right', apoly, semantic_ref)
    sub_anchors['active.bottom'] = Anchor(id, 'active.bottom', (ab.center[0], ab.y2), 'bottom', apoly, semantic_ref)
    sub_anchors['active.top'] = Anchor(id, 'active.top', (ab.center[0], ab.y), 'top', apoly, semantic_ref)

    parts.append('</g>')
    bounds = BBox(x, y, total_w, total_h)
    node = SceneNode(
        id=id,
        kind='token_sequence',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
        metadata={'token_count': len(token_ids), 'layout': layout},
    )
    return scene.register_node(node)


def add_scope_sleeve(
    scene: Scene,
    id: str,
    members: Sequence[SceneNode] = (),
    bounds: BBox | None = None,
    pad_x: float = 7.0,
    pad_y: float = 6.5,
    pad_top: float | None = None,
    pad_bottom: float | None = None,
    fill: str | None = None,
    stroke_color: str | None = None,
    rx: float = 6.5,
    label: str | None = None,
    label_pos: str = 'bottom',
    font_pt: float = 7.2,
    watermark_tex: str | None = None,
    semantic_ref: str | None = None,
    layer: int = 12,
) -> SceneNode:
    """VGGT-style soft pastel operating sleeve encoding computational scope geometrically without wiring."""
    if bounds is None:
        if not members:
            raise ValueError('add_scope_sleeve requires either `members` or explicit `bounds`')
        min_x = min(m.bounds.x for m in members) - pad_x
        max_x = max(m.bounds.x2 for m in members) + pad_x
        pt = pad_y if pad_top is None else pad_top
        pb = pad_y if pad_bottom is None else pad_bottom
        min_y = min(m.bounds.y for m in members) - pt
        max_y = max(m.bounds.y2 for m in members) + pb
        bounds = BBox(min_x, min_y, max_x - min_x, max_y - min_y)

    sfill = fill or scene.style.data['palette'].get('surfaces', {}).get('soft_blue', '#E3EFFA')
    sw = scene.style.stroke('surface_border') if 'surface_border' in scene.style.data['strokes_pt'] else scene.style.stroke('callout')
    st_attr = f'stroke="{stroke_color}" stroke-width="{sw:.2f}"' if stroke_color else 'stroke="none"'
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [
        f'<g data-id="{escape(id)}"{sem}>',
        f'<rect data-zone="sleeve" x="{bounds.x:.2f}" y="{bounds.y:.2f}" width="{bounds.w:.2f}" height="{bounds.h:.2f}" '
        f'rx="{rx:.2f}" fill="{sfill}" {st_attr}/>',
    ]
    if watermark_tex:
        wcol = stroke_color or scene.style.role('data')['base']
        glyph = scene.measure_math(watermark_tex, font_pt=9.6, color=wcol, math_role='inline_symbol')
        placed, _ = glyph.place(bounds.x2 - 3.5, bounds.y2 - 3.0, anchor='end', valign='bottom')
        parts.append(f'<g opacity="0.42">{placed}</g>')
    if label:
        fs = scene.style.pt_to_units(font_pt)
        ly = (bounds.y + fs + 2.5) if label_pos == 'top' else (bounds.y2 - 3.8)
        parts.append(
            f'<text x="{bounds.center[0]:.2f}" y="{ly:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs:.2f}" font-weight="500" fill="{scene.style.ink("secondary")}" text-anchor="middle">{escape(label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:lbl', 'text': label, 'pt': font_pt, 'weight': 500})
    parts.append('</g>')

    node = SceneNode(
        id=id,
        kind='scope_sleeve',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=semantic_ref,
        obstacle=False,
        metadata={'member_ids': [m.id for m in members]},
    )
    return scene.register_node(node)


def add_soft_block(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str | None = None,
    subtitle: str | None = None,
    tex: str | None = None,
    watermark_tex: str | None = None,
    fill: str | None = None,
    stroke_color: str | None = None,
    text_color: str | None = None,
    rx: float = 5.5,
    font_pt: float = 8.0,
    sub_pt: float = 6.8,
    weight: int = 500,
    stack_echoes: int = 0,
    echo_dx: float = -3.8,
    echo_dy: float = -3.4,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """SAM 2 / TRELLIS / pi0 surface-first borderless pastel block with optional two-tier title & watermark."""
    sfill = fill or scene.style.data['palette'].get('surfaces', {}).get('soft_slate', '#EAEFF5')
    tc = text_color or auto_contrast_ink(sfill, dark=scene.style.ink('primary'), light='#FFFFFF')
    sw = scene.style.stroke('surface_border') if 'surface_border' in scene.style.data['strokes_pt'] else scene.style.stroke('callout')
    if stroke_color:
        st_attr = f'stroke="{stroke_color}" stroke-width="{sw:.2f}"'
    elif stack_echoes:
        st_attr = 'stroke="#FFFFFF" stroke-width="1.6"'
    else:
        st_attr = 'stroke="none"'
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''

    parts = [f'<g data-id="{escape(id)}"{sem}>']
    for k in range(stack_echoes, 0, -1):
        op = max(0.18, 0.58 - 0.18 * (k - 1))
        ex, ey = x + k * echo_dx, y + k * echo_dy
        parts.append(
            f'<rect x="{ex:.2f}" y="{ey:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
            f'fill="{sfill}" fill-opacity="{op:.2f}" stroke="#FFFFFF" stroke-width="1.6"/>'
        )
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
        f'fill="{sfill}" {st_attr}/>'
    )

    if watermark_tex:
        glyph_w = scene.measure_math(watermark_tex, font_pt=10.5, color=tc, math_role='inline_symbol')
        pw, _ = glyph_w.place(x + w - 4.5, y + h - 3.5, anchor='end', valign='bottom')
        parts.append(f'<g opacity="0.34">{pw}</g>')

    fs = scene.style.pt_to_units(font_pt)
    if tex and not title:
        glyph = scene.measure_math(tex, font_pt=font_pt, color=tc, math_role='inline_symbol')
        placed, _ = glyph.place(x + w * 0.5, y + h * 0.52, anchor='middle', valign='middle')
        parts.append(placed)
    elif title and subtitle:
        fs_sub = scene.style.pt_to_units(sub_pt)
        parts.append(
            f'<text x="{x + w * 0.5:.2f}" y="{y + h * 0.42:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs:.2f}" font-weight="{weight}" fill="{tc}" text-anchor="middle">{escape(title)}</text>'
            f'<text x="{x + w * 0.5:.2f}" y="{y + h * 0.42 + fs_sub * 1.25:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs_sub:.2f}" font-weight="400" fill="{scene.style.ink("secondary")}" text-anchor="middle">{escape(subtitle)}</text>'
        )
        scene._text_records.append({'id': f'{id}:title', 'text': title, 'pt': font_pt, 'weight': weight})
        scene._text_records.append({'id': f'{id}:sub', 'text': subtitle, 'pt': sub_pt, 'weight': 400})
    elif title:
        lines = title.split('\n')
        line_h = fs * 1.18
        y_start = y + h * 0.5 - (len(lines) - 1) * line_h * 0.5 + fs * 0.34
        for li, line_txt in enumerate(lines):
            parts.append(
                f'<text x="{x + w * 0.5:.2f}" y="{y_start + li * line_h:.2f}" font-family="{escape(scene.style.font_family)}" '
                f'font-size="{fs:.2f}" font-weight="{weight}" fill="{tc}" text-anchor="middle">{escape(line_txt)}</text>'
            )
            scene._text_records.append({'id': f'{id}:L{li}', 'text': line_txt, 'pt': font_pt, 'weight': weight})

    parts.append('</g>')
    node = SceneNode(id=id, kind='soft_block', bounds=BBox(x, y, w, h), markup='\n'.join(parts), layer=layer, semantic_ref=semantic_ref)
    return scene.register_node(node)


def add_tapered_block(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    direction: str = 'compress',
    taper_ratio: float = 0.64,
    orientation: str = 'horizontal',
    title: str | None = None,
    tex: str | None = None,
    fill: str | None = None,
    stroke_color: str | None = None,
    text_color: str | None = None,
    font_pt: float = 7.8,
    weight: int = 500,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """SAM 2 / pi0 / MegaSaM directional trapezoid signaling encoding/compression vs decoding/expansion."""
    sfill = fill or scene.style.data['palette'].get('surfaces', {}).get('soft_mint', '#DCF2E4')
    tc = text_color or scene.style.ink('primary')
    sw = scene.style.stroke('surface_border') if 'surface_border' in scene.style.data['strokes_pt'] else scene.style.stroke('callout')
    st_attr = f'stroke="{stroke_color}" stroke-width="{sw:.2f}" stroke-linejoin="round"' if stroke_color else 'stroke="none"'

    if orientation == 'horizontal':
        h_left = h if direction == 'compress' else h * taper_ratio
        h_right = h * taper_ratio if direction == 'compress' else h
        cy = y + h * 0.5
        poly: Polygon = [
            (x, cy - h_left * 0.5),
            (x + w, cy - h_right * 0.5),
            (x + w, cy + h_right * 0.5),
            (x, cy + h_left * 0.5),
        ]
    else:
        w_bot = w if direction == 'compress' else w * taper_ratio
        w_top = w * taper_ratio if direction == 'compress' else w
        cx = x + w * 0.5
        poly = [
            (cx - w_top * 0.5, y),
            (cx + w_top * 0.5, y),
            (cx + w_bot * 0.5, y + h),
            (cx - w_bot * 0.5, y + h),
        ]

    pts_str = ' '.join(f'{px:.2f},{py:.2f}' for px, py in poly)
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}"{sem}>', f'<polygon points="{pts_str}" fill="{sfill}" {st_attr}/>']
    fs = scene.style.pt_to_units(font_pt)
    if tex:
        glyph = scene.measure_math(tex, font_pt=font_pt, color=tc, math_role='inline_symbol')
        placed, _ = glyph.place(x + w * 0.5, y + h * 0.52, anchor='middle', valign='middle')
        parts.append(placed)
    elif title:
        lines = title.split('\n')
        lh = fs * 1.16
        y0 = y + h * 0.5 - (len(lines) - 1) * lh * 0.5 + fs * 0.34
        for li, ltxt in enumerate(lines):
            parts.append(
                f'<text x="{x + w * 0.5:.2f}" y="{y0 + li * lh:.2f}" font-family="{escape(scene.style.font_family)}" '
                f'font-size="{fs:.2f}" font-weight="{weight}" fill="{tc}" text-anchor="middle">{escape(ltxt)}</text>'
            )
            scene._text_records.append({'id': f'{id}:L{li}', 'text': ltxt, 'pt': font_pt, 'weight': weight})
    parts.append('</g>')
    node = SceneNode(id=id, kind='tapered_block', bounds=BBox(x, y, w, h), markup='\n'.join(parts), layer=layer, outline=poly, semantic_ref=semantic_ref)
    return scene.register_node(node)


def add_annotated_matrix(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    cell_w: float,
    cell_h: float,
    values: Sequence[Sequence[float]],
    row_ids: Sequence[int | str],
    col_ids: Sequence[int | str],
    row_prefix: str = 'p',
    col_prefix: str = 'p',
    precision: int = 2,
    signed: bool = True,
    highlights: dict[tuple[int, int], dict[str, object]] | None = None,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """SparseVLM / Mamba-2 numeric-annotated matrix printing signed values inside cells with outline-only argmax focus."""
    rows = len(values)
    cols = len(values[0]) if rows else 0
    if rows == 0 or cols == 0:
        raise ValueError('AnnotatedMatrix must be non-empty')
    highlights = highlights or {}
    cmap = scene.style.data['palette'].get('colormaps', {}).get('signed_cosine', {'neg': '#D68A74', 'zero': '#F6F8FB', 'pos': '#2E5B88'})

    w = cols * cell_w
    h = rows * cell_h
    sw_grid = scene.style.stroke('internal_grid')
    sw_out = scene.style.stroke('object_outline')
    sw_flow = scene.style.stroke('primary_flow')
    fs_num = scene.style.pt_to_units(6.7)
    fs_hdr = scene.style.pt_to_units(6.8)

    rx = 3.0
    clip_id = f'{id}--clip'
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath>')
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}"{sem}>', f'<g clip-path="url(#{escape(clip_id)})">']
    sub_anchors: dict[str, Anchor] = {}
    num_texts: list[str] = []

    for r in range(rows):
        rid = row_ids[r]
        for c in range(cols):
            cid = col_ids[c]
            val = float(values[r][c])
            cx0 = x + c * cell_w
            cy0 = y + r * cell_h
            if signed:
                clamped = max(-1.0, min(1.0, val))
                if clamped >= 0:
                    t = round(clamped * 16.0) / 16.0
                    fill = lerp_hex(cmap['zero'], cmap['pos'], 0.08 + 0.88 * t)
                else:
                    t = round(abs(clamped) * 16.0) / 16.0
                    fill = lerp_hex(cmap['zero'], cmap['neg'], 0.08 + 0.78 * t)
            else:
                t = round(max(0.0, min(1.0, val)) * 16.0) / 16.0
                fill = lerp_hex('#F5F8FC', cmap['pos'], 0.08 + 0.88 * t)

            parts.append(f'<rect data-colormap="true" x="{cx0:.2f}" y="{cy0:.2f}" width="{cell_w:.2f}" height="{cell_h:.2f}" fill="{fill}"/>')

            # Format compactly like `.96` or `-.41` so numbers breathe cleanly at 177mm print scale
            fmt = f'{val:.{precision}f}'
            if fmt.startswith('0.'):
                fmt = fmt[1:]
            elif fmt.startswith('-0.'):
                fmt = '\u2212' + fmt[2:]
            elif fmt.startswith('-'):
                fmt = '\u2212' + fmt[1:]
            is_hi = (r, c) in highlights
            ink = auto_contrast_ink(fill, dark='#1E293B', light='#FFFFFF')
            fw_cell = 600 if is_hi else 400
            num_texts.append(
                f'<text x="{cx0 + cell_w * 0.5:.2f}" y="{cy0 + cell_h * 0.5 + fs_num * 0.35:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_num:.2f}" '
                f'font-weight="{fw_cell}" fill="{ink}" text-anchor="middle">{escape(fmt)}</text>'
            )
            scene._text_records.append({'id': f'{id}:v:{r},{c}', 'text': fmt, 'pt': 6.7, 'weight': fw_cell})

            cb = BBox(cx0, cy0, cell_w, cell_h)
            cp = cb.to_polygon()
            for sname, pt in (
                ('center', cb.center),
                ('top', (cx0 + cell_w * 0.5, cy0)),
                ('bottom', (cx0 + cell_w * 0.5, cy0 + cell_h)),
                ('left', (cx0, cy0 + cell_h * 0.5)),
                ('right', (cx0 + cell_w, cy0 + cell_h * 0.5)),
            ):
                sub_anchors[f'cell:{r},{c}.{sname}'] = Anchor(id, f'cell:{r},{c}.{sname}', pt, sname, cp, semantic_ref)
                sub_anchors[f'cell:{rid},{cid}.{sname}'] = Anchor(id, f'cell:{rid},{cid}.{sname}', pt, sname, cp, semantic_ref)

        rb = BBox(x, y + r * cell_h, w, cell_h)
        sub_anchors[f'row:{rid}.right'] = Anchor(id, f'row:{rid}.right', (x + w, y + (r + 0.5) * cell_h), 'right', rb.to_polygon(), semantic_ref)
        sub_anchors[f'row:{rid}.left'] = Anchor(id, f'row:{rid}.left', (x, y + (r + 0.5) * cell_h), 'left', rb.to_polygon(), semantic_ref)

    for c in range(cols):
        cid = col_ids[c]
        colb = BBox(x + c * cell_w, y, cell_w, h)
        sub_anchors[f'col:{cid}.bottom'] = Anchor(id, f'col:{cid}.bottom', (x + (c + 0.5) * cell_w, y + h), 'bottom', colb.to_polygon(), semantic_ref)
        sub_anchors[f'col:{cid}.top'] = Anchor(id, f'col:{cid}.top', (x + (c + 0.5) * cell_w, y), 'top', colb.to_polygon(), semantic_ref)

    for c in range(1, cols):
        gx = x + c * cell_w
        parts.append(f'<line x1="{gx:.2f}" y1="{y:.2f}" x2="{gx:.2f}" y2="{y + h:.2f}" stroke="#FFFFFF" stroke-opacity="0.88" stroke-width="{sw_grid:.2f}"/>')
    for r in range(1, rows):
        gy = y + r * cell_h
        parts.append(f'<line x1="{x:.2f}" y1="{gy:.2f}" x2="{x + w:.2f}" y2="{gy:.2f}" stroke="#FFFFFF" stroke-opacity="0.88" stroke-width="{sw_grid:.2f}"/>')
    parts.append('</g>')
    parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="none" stroke="{scene.style.ink("secondary")}" stroke-width="{sw_out:.2f}"/>')
    parts.extend(num_texts)

    # Outline-only highlights (preserve true numerical heatmap fill underneath!)
    for (r, c), spec in highlights.items():
        cx0, cy0 = x + c * cell_w, y + r * cell_h
        st = str(spec.get('stroke', scene.style.role('trace')['base']))
        sw_h = float(spec.get('width', sw_flow * 1.15))
        parts.append(
            f'<rect x="{cx0 + 0.8:.2f}" y="{cy0 + 0.8:.2f}" width="{cell_w - 1.6:.2f}" height="{cell_h - 1.6:.2f}" '
            f'rx="1.6" fill="none" stroke="{st}" stroke-width="{sw_h:.2f}"/>'
        )

    # Row & column ID pills/headers (SparseVLM style)
    r_aux = scene.style.role('auxiliary')
    r_data = scene.style.role('data')
    r_trc = scene.style.role('trace')
    hi_cols = {col_ids[c] for (_, c), sp in highlights.items() if sp.get('primary', True)}
    for r, rid in enumerate(row_ids):
        ry = y + (r + 0.5) * cell_h
        rc = r_aux['dark'] if r == 0 else scene.style.ink('secondary')
        parts.append(
            f'<text x="{x - 4.0:.2f}" y="{ry + fs_hdr * 0.35:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs_hdr:.2f}" font-weight="500" fill="{rc}" text-anchor="end">{escape(f"{row_prefix}{rid}")}</text>'
        )
        scene._text_records.append({'id': f'{id}:rh:{rid}', 'text': f'{row_prefix}{rid}', 'pt': 6.8, 'weight': 500})
    for c, cid in enumerate(col_ids):
        cxm = x + (c + 0.5) * cell_w
        cc = r_trc['dark'] if cid in hi_cols else r_data['dark']
        fw_c = 600 if cid in hi_cols else 500
        parts.append(
            f'<text x="{cxm:.2f}" y="{y - 4.2:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs_hdr:.2f}" font-weight="{fw_c}" fill="{cc}" text-anchor="middle">{escape(f"{col_prefix}{cid}")}</text>'
        )
        scene._text_records.append({'id': f'{id}:ch:{cid}', 'text': f'{col_prefix}{cid}', 'pt': 6.8, 'weight': fw_c})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='annotated_matrix',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_visual_equation(
    scene: Scene,
    id: str,
    terms: Sequence[SceneNode | str],
    operator_font_pt: float = 9.0,
    semantic_ref: str | None = None,
    layer: int = 26,
) -> SceneNode:
    """Mamba-2 / AlphaEdit wirefree visual equation aligning data-driven vector/matrix operands with unboxed TeX operators."""
    node_terms = [t for t in terms if isinstance(t, SceneNode)]
    if len(node_terms) < 2:
        raise ValueError('VisualEquation requires at least two SceneNode operands')

    parts = [f'<g data-id="{escape(id)}"' + (f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else '') + '>']
    min_x = min(n.bounds.x for n in node_terms)
    max_x = max(n.bounds.x2 for n in node_terms)
    min_y = min(n.bounds.y for n in node_terms)
    max_y = max(n.bounds.y2 for n in node_terms)

    for idx, item in enumerate(terms):
        if isinstance(item, str):
            prev_nodes = [t for t in terms[:idx] if isinstance(t, SceneNode)]
            next_nodes = [t for t in terms[idx + 1:] if isinstance(t, SceneNode)]
            if not prev_nodes or not next_nodes:
                continue
            left_n, right_n = prev_nodes[-1], next_nodes[0]
            op_x = (left_n.bounds.x2 + right_n.bounds.x) * 0.5
            op_y = (left_n.bounds.center[1] + right_n.bounds.center[1]) * 0.5
            glyph = scene.measure_math(item, font_pt=operator_font_pt, color=scene.style.ink('primary'), math_role='operator')
            placed, (bx, by, bw, bh) = glyph.place(op_x, op_y, anchor='middle', valign='middle')
            parts.append(placed)
            min_y = min(min_y, by)
            max_y = max(max_y, by + bh)

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='visual_equation',
        bounds=BBox(min_x, min_y, max_x - min_x, max_y - min_y),
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=semantic_ref,
        obstacle=False,
        metadata={'equation_members': [n.id for n in node_terms]},
    )
    return scene.register_node(node)


def add_grouping_bracket(
    scene: Scene,
    id: str,
    side: str,
    span_start: float,
    span_end: float,
    pos: float,
    depth: float = 7.0,
    color: str | None = None,
    semantic_ref: str | None = None,
    layer: int = 24,
) -> SceneNode:
    """pi0 / SparseVLM curly vector grouping brace `{` / `}` replacing messy fan-in/fan-out wire bundles."""
    a, b = min(span_start, span_end), max(span_start, span_end)
    mid = (a + b) * 0.5
    c = color or scene.style.ink('secondary')
    sw = scene.style.stroke('object_outline')
    r = min(depth * 0.65, (b - a) * 0.18)

    if side in ('right', 'left'):
        sgn = 1.0 if side == 'right' else -1.0
        x0 = pos
        xm = pos + sgn * depth * 0.5
        xt = pos + sgn * depth
        d = (
            f'M {x0:.2f},{a:.2f} Q {xm:.2f},{a:.2f} {xm:.2f},{a + r:.2f} '
            f'L {xm:.2f},{mid - r:.2f} Q {xm:.2f},{mid:.2f} {xt:.2f},{mid:.2f} '
            f'Q {xm:.2f},{mid:.2f} {xm:.2f},{mid + r:.2f} '
            f'L {xm:.2f},{b - r:.2f} Q {xm:.2f},{b:.2f} {x0:.2f},{b:.2f}'
        )
        bounds = BBox(min(x0, xt), a, abs(xt - x0), b - a)
        tip_pt: Point = (xt, mid)
        tip_side = side
    else:
        sgn = 1.0 if side == 'bottom' else -1.0
        y0 = pos
        ym = pos + sgn * depth * 0.5
        yt = pos + sgn * depth
        d = (
            f'M {a:.2f},{y0:.2f} Q {a:.2f},{ym:.2f} {a + r:.2f},{ym:.2f} '
            f'L {mid - r:.2f},{ym:.2f} Q {mid:.2f},{ym:.2f} {mid:.2f},{yt:.2f} '
            f'Q {mid:.2f},{ym:.2f} {mid + r:.2f},{ym:.2f} '
            f'L {b - r:.2f},{ym:.2f} Q {b:.2f},{ym:.2f} {b:.2f},{y0:.2f}'
        )
        bounds = BBox(a, min(y0, yt), b - a, abs(yt - y0))
        tip_pt = (mid, yt)
        tip_side = side

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    markup = (
        f'<g data-id="{escape(id)}" data-primitive="bracket"{sem}>'
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g>'
    )
    sub_anchors = {'tip': Anchor(id, 'tip', tip_pt, tip_side, bounds.to_polygon(), semantic_ref)}
    node = SceneNode(
        id=id,
        kind='grouping_bracket',
        bounds=bounds,
        markup=markup,
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)


def add_frosted_photo_grid(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    size: float,
    rows: int,
    cols: int,
    image_data_url: str,
    retained: set[int],
    restored: set[int] | None = None,
    frosted_opacity: float = 0.80,
    highlights: dict[int, dict[str, object]] | None = None,
    corner_labels: dict[int, str] | None = None,
    critical_cells: Sequence[int] = (),
    rx: float = 4.5,
    semantic_prefix: str = 'patch',
    layer: int = 20,
) -> SceneNode:
    """VGGT / SparseVLM / PyramidDrop authentic image patch grid with crisp white hairlines & frosted pruned masks."""
    restored = set(restored or ())
    highlights = highlights or {}
    corner_labels = corner_labels or {}
    cw = size / cols
    ch = size / rows
    sw_grid = scene.style.stroke('internal_grid')
    sw_flow = scene.style.stroke('primary_flow')

    clip_id = f'{id}--photo-clip'
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}"/></clipPath>')
    parts = [
        f'<g data-id="{escape(id)}">',
        f'<g clip-path="url(#{escape(clip_id)})">',
        f'<image x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" href="{image_data_url}" preserveAspectRatio="xMidYMid slice"/>',
    ]
    sub_anchors: dict[str, Anchor] = {}

    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c + 1
            cx0, cy0 = x + c * cw, y + r * ch
            cb = BBox(cx0, cy0, cw, ch)
            cpoly = cb.to_polygon()
            sref = f'{semantic_prefix}:{idx}'
            for sname, pt in (
                ('center', cb.center),
                ('top', (cx0 + cw * 0.5, cy0)),
                ('bottom', (cx0 + cw * 0.5, cy0 + ch)),
                ('left', (cx0, cy0 + ch * 0.5)),
                ('right', (cx0 + cw, cy0 + ch * 0.5)),
            ):
                sub_anchors[f'cell:{idx}.{sname}'] = Anchor(id, f'cell:{idx}.{sname}', pt, sname, cpoly, sref)
            if idx in critical_cells:
                scene.register_surface(f'{id}:cell:{idx}', cpoly, z_index=layer, opaque=True, critical=True, max_occlusion=0.15)

            if idx in restored:
                # Restored feature slot: vivid photo + subtle violet restoration tint
                parts.append(
                    f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
                    f'fill="{scene.style.role("auxiliary")["fill"]}" fill-opacity="0.26"/>'
                )
            elif idx not in retained:
                # Frosted white veil (SparseVLM / PyramidDrop style)
                parts.append(
                    f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
                    f'fill="#FFFFFF" fill-opacity="{frosted_opacity:.2f}"/>'
                )

    # Crisp white hairline patch dividers (VGGT style)
    for c in range(1, cols):
        gx = x + c * cw
        parts.append(f'<line x1="{gx:.2f}" y1="{y:.2f}" x2="{gx:.2f}" y2="{y + size:.2f}" stroke="#FFFFFF" stroke-opacity="0.92" stroke-width="{sw_grid * 1.15:.2f}"/>')
    for r in range(1, rows):
        gy = y + r * ch
        parts.append(f'<line x1="{x:.2f}" y1="{gy:.2f}" x2="{x + size:.2f}" y2="{gy:.2f}" stroke="#FFFFFF" stroke-opacity="0.92" stroke-width="{sw_grid * 1.15:.2f}"/>')
    parts.append('</g>')

    # Subtle neutral outer border
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" '
        f'fill="none" stroke="{scene.style.ink("secondary")}" stroke-width="{scene.style.stroke("callout"):.2f}"/>'
    )

    # Focal patch outlines + compact corner tags leaving >86% of photo texture unobstructed!
    fs_tag = scene.style.pt_to_units(6.5)
    for idx, spec in highlights.items():
        r, c = divmod(idx - 1, cols)
        cx0, cy0 = x + c * cw, y + r * ch
        st = str(spec.get('stroke', scene.style.role('trace')['base']))
        dash = ' stroke-dasharray="2.4,1.6"' if spec.get('dashed') else ''
        sw_h = float(spec.get('width', sw_flow * 1.15))
        parts.append(
            f'<rect x="{cx0 + 0.9:.2f}" y="{cy0 + 0.9:.2f}" width="{cw - 1.8:.2f}" height="{ch - 1.8:.2f}" '
            f'rx="1.8" fill="none" stroke="{st}" stroke-width="{sw_h:.2f}"{dash}/>'
        )

    for idx, ltxt in corner_labels.items():
        r, c = divmod(idx - 1, cols)
        cx0, cy0 = x + c * cw, y + r * ch
        st = str(highlights.get(idx, {}).get('stroke', scene.style.ink('primary')))
        tw = max(fs_tag * 1.05, len(ltxt) * fs_tag * 0.58 + 3.2)
        th = fs_tag * 1.14
        parts.append(
            f'<rect x="{cx0 + 1.2:.2f}" y="{cy0 + 1.2:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="1.6" '
            f'fill="{st}" fill-opacity="0.92"/>'
            f'<text x="{cx0 + 1.2 + tw * 0.5:.2f}" y="{cy0 + 1.2 + th * 0.77:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs_tag:.2f}" '
            f'font-weight="600" fill="#FFFFFF" text-anchor="middle">{escape(ltxt)}</text>'
        )
        scene._text_records.append({'id': f'{id}:tag:{idx}', 'text': ltxt, 'pt': 6.5, 'weight': 600})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='frosted_photo_grid',
        bounds=BBox(x, y, size, size),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_prefix,
    )
    return scene.register_node(node)


def add_micro_chart(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    items: Sequence[dict[str, object]],
    cut_after: int | None = None,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """PyramidDrop-style zero-baseline signed ranking micro-chart with explicit exact-budget cut line."""
    if not items:
        raise ValueError('add_micro_chart requires non-empty items')
    vals = [float(it['score']) for it in items]
    max_abs = max(max(abs(v) for v in vals), 1e-6)
    sw_grid = scene.style.stroke('internal_grid')
    sw_out = scene.style.stroke('callout')
    fs_lbl = scene.style.pt_to_units(6.7)

    label_gutter = 20.0
    plot_x = x + label_gutter
    plot_w = max(24.0, w - label_gutter - 4.0)
    # Place true zero baseline proportionally inside [min_v, max_v] with breathing room
    lo_v = min(0.0, min(vals) * 1.08)
    hi_v = max(0.0, max(vals) * 1.12)
    span_v = max(1e-6, hi_v - lo_v)
    zero_x = plot_x + plot_w * ((0.0 - lo_v) / span_v)

    n = len(items)
    extra_cut_gap = 6.5 if cut_after is not None else 0.0
    row_pitch = (h - extra_cut_gap) / max(1, n)
    bar_h = min(9.2, row_pitch * 0.72)

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [
        f'<g data-id="{escape(id)}"{sem}>',
        f'<line x1="{zero_x:.2f}" y1="{y:.2f}" x2="{zero_x:.2f}" y2="{y + h:.2f}" '
        f'stroke="{scene.style.ink("grid")}" stroke-width="{sw_grid:.2f}"/>',
    ]
    sub_anchors: dict[str, Anchor] = {}
    cut_y: float | None = None

    for idx, it in enumerate(items):
        val = float(it['score'])
        pid = it['id']
        ry = y + idx * row_pitch + (extra_cut_gap if (cut_after is not None and idx >= cut_after) else 0.0)
        by = ry + (row_pitch - bar_h) * 0.5
        end_x = plot_x + plot_w * ((val - lo_v) / span_v)
        bx = min(zero_x, end_x)
        bw = max(2.2, abs(end_x - zero_x))
        fill = str(it.get('fill', scene.style.role('data')['token']))
        dashed = ' stroke-dasharray="2.0,1.4"' if it.get('pruned') else ''
        st = str(it.get('stroke', 'none'))
        st_attr = f'stroke="{st}" stroke-width="{sw_out:.2f}"{dashed}' if st != 'none' else 'stroke="none"'

        parts.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bar_h:.2f}" rx="1.6" fill="{fill}" {st_attr}/>')
        lbl_col = str(it.get('label_color', scene.style.ink('secondary')))
        fw_l = 600 if it.get('highlight') else 500
        parts.append(
            f'<text x="{plot_x - 3.5:.2f}" y="{by + bar_h * 0.78:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs_lbl:.2f}" font-weight="{fw_l}" fill="{lbl_col}" text-anchor="end">{escape(str(pid))}</text>'
        )
        scene._text_records.append({'id': f'{id}:lbl:{pid}', 'text': str(pid), 'pt': 6.7, 'weight': fw_l})

        rb = BBox(x, by, w, bar_h)
        sub_anchors[f'item:{pid}.right'] = Anchor(id, f'item:{pid}.right', (x + w, by + bar_h * 0.5), 'right', rb.to_polygon(), semantic_ref)
        if cut_after is not None and idx == cut_after - 1:
            cut_y = ry + row_pitch + extra_cut_gap * 0.48

    if cut_y is not None:
        r_aux = scene.style.role('auxiliary')
        parts.append(
            f'<line x1="{x + 2.0:.2f}" y1="{cut_y:.2f}" x2="{x + w:.2f}" y2="{cut_y:.2f}" '
            f'stroke="{r_aux["base"]}" stroke-width="{sw_out:.2f}" stroke-dasharray="3.2,2.0"/>'
        )
        cb = BBox(x, cut_y - 2.0, w, 4.0)
        sub_anchors['cut.left'] = Anchor(id, 'cut.left', (x + 2.0, cut_y), 'left', cb.to_polygon(), semantic_ref)
        sub_anchors['cut.right'] = Anchor(id, 'cut.right', (x + w, cut_y), 'right', cb.to_polygon(), semantic_ref)

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='micro_chart',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


# =============================================================================
# v0.22.0 PICTORIAL & ZERO-FORMULA PRIMITIVES (OPEN WHITE-PAPER FIRST)
# =============================================================================

def register_shared_image(
    scene: Scene,
    image_id: str,
    image_data_url: str,
    natural_size: float = 512.0,
) -> str:
    """Register a high-resolution image once in `<defs>` so dozens of spatial patch crops share 1 `<image>` asset."""
    scene.add_def(
        f'<image id="{escape(image_id)}" x="0" y="0" width="{natural_size:.2f}" height="{natural_size:.2f}" '
        f'href="{image_data_url}" preserveAspectRatio="xMidYMid slice"/>'
    )
    return image_id


def _cropped_patch_use_markup(
    clip_id: str,
    shared_image_id: str,
    x: float,
    y: float,
    size: float,
    rows: int,
    cols: int,
    patch_id: int,
    natural_size: float = 512.0,
) -> str:
    r, c = divmod(patch_id - 1, cols)
    tx = x - c * size
    ty = y - r * size
    sx = (cols * size) / natural_size
    sy = (rows * size) / natural_size
    return (
        f'<g clip-path="url(#{escape(clip_id)})">'
        f'<use href="#{escape(shared_image_id)}" transform="translate({tx:.2f},{ty:.2f}) scale({sx:.6f},{sy:.6f})"/>'
        f'</g>'
    )


def add_image_patch_chip(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    size: float,
    shared_image_id: str,
    rows: int,
    cols: int,
    patch_id: int,
    natural_size: float = 512.0,
    state: str = 'active',
    accent_color: str | None = None,
    corner_label: str | None = None,
    rx: float = 1.2,
    critical: bool = False,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Real spatial crop of `patch_id` from the source photograph (replaces generic colored boxes & barcodes)."""
    clip_id = f'{id}--pclip'
    scene.add_def(
        f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}"/></clipPath>'
    )
    sem = f' data-semantic-ref="{escape(semantic_ref or f"patch:{patch_id}")}"'
    parts = [
        f'<g data-id="{escape(id)}" data-primitive="patch_chip"{sem}>',
        _cropped_patch_use_markup(clip_id, shared_image_id, x, y, size, rows, cols, patch_id, natural_size),
    ]
    if state in ('removed', 'frosted', 'faded'):
        op = 0.72 if state == 'faded' else 0.52
        parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" fill="#FFFFFF" fill-opacity="{op:.2f}"/>'
        )
    elif state == 'restored':
        parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" '
            f'fill="{scene.style.role("auxiliary")["fill"]}" fill-opacity="0.22"/>'
        )

    sw = scene.style.stroke('primary_flow') if accent_color else scene.style.stroke('internal_grid')
    st_col = accent_color or scene.style.ink('secondary')
    dash = ' stroke-dasharray="2.4,1.6"' if state in ('removed', 'faded') else ''
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" '
        f'fill="none" stroke="{st_col}" stroke-width="{sw:.2f}"{dash}/>'
    )

    if corner_label:
        fs = scene.style.pt_to_units(6.5)
        tag_col = accent_color or scene.style.ink('primary')
        tw = max(fs * 1.05, len(corner_label) * fs * 0.58 + 3.0)
        th = fs * 1.14
        parts.append(
            f'<rect x="{x + 1.0:.2f}" y="{y + 1.0:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="1.2" fill="{tag_col}" fill-opacity="0.92"/>'
            f'<text x="{x + 1.0 + tw * 0.5:.2f}" y="{y + 1.0 + th * 0.78:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs:.2f}" font-weight="600" fill="#FFFFFF" text-anchor="middle">{escape(corner_label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:lbl', 'text': corner_label, 'pt': 6.5, 'weight': 600})

    parts.append('</g>')
    bounds = BBox(x, y, size, size)
    if critical:
        scene.register_surface(f'{id}:patch:{patch_id}', bounds.to_polygon(), z_index=layer, opaque=True, critical=True, max_occlusion=0.15)
    node = SceneNode(
        id=id,
        kind='patch_chip',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=semantic_ref or f'patch:{patch_id}',
        metadata={'patch_id': patch_id, 'state': state},
    )
    return scene.register_node(node)


def add_patch_token_strip(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    shared_image_id: str,
    rows: int,
    cols: int,
    patch_ids: Sequence[int],
    chip_size: float = 9.2,
    gap: float = 1.4,
    natural_size: float = 512.0,
    orientation: str = 'horizontal',
    register_color: str | None = None,
    cls_color: str | None = None,
    highlights: dict[int, str] | None = None,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Physically contracting sequence of actual photographic patch crops (`16 -> 14 -> 11 -> 7`)."""
    highlights = highlights or {}
    is_horiz = orientation == 'horizontal'
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="patch_strip"{sem}>']
    sub_anchors: dict[str, Anchor] = {}
    cursor = x if is_horiz else y
    sw_grid = scene.style.stroke('internal_grid')
    sw_hi = scene.style.stroke('primary_flow')

    # Optional compact task-register tab & class-token mark at head of strip
    for sp_key, sp_col in (('register', register_color), ('cls', cls_color)):
        if not sp_col:
            continue
        sp_w = (chip_size * 0.62) if is_horiz else chip_size
        sp_h = chip_size if is_horiz else (chip_size * 0.62)
        sx = cursor if is_horiz else x
        sy = y if is_horiz else cursor
        parts.append(f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{sp_w:.2f}" height="{sp_h:.2f}" rx="1.2" fill="{sp_col}"/>')
        sb = BBox(sx, sy, sp_w, sp_h)
        spoly = sb.to_polygon()
        for sname, pt in (('center', sb.center), ('top', (sb.center[0], sy)), ('bottom', (sb.center[0], sy + sp_h)), ('left', (sx, sb.center[1])), ('right', (sx + sp_w, sb.center[1]))):
            sub_anchors[f'{sp_key}.{sname}'] = Anchor(id, f'{sp_key}.{sname}', pt, sname, spoly, f'{id}:{sp_key}')
        cursor += (sp_w + gap * 1.4) if is_horiz else (sp_h + gap * 1.4)

    for idx_p, pid in enumerate(patch_ids):
        px = (cursor + idx_p * (chip_size + gap)) if is_horiz else x
        py = y if is_horiz else (cursor + idx_p * (chip_size + gap))
        cid = f'{id}--c{idx_p}'
        scene.add_def(
            f'<clipPath id="{escape(cid)}"><rect x="{px:.2f}" y="{py:.2f}" width="{chip_size:.2f}" height="{chip_size:.2f}" rx="0.9"/></clipPath>'
        )
        parts.append(_cropped_patch_use_markup(cid, shared_image_id, px, py, chip_size, rows, cols, pid, natural_size))
        hcol = highlights.get(pid)
        st = hcol or '#CBD5E1'
        sw = sw_hi if hcol else sw_grid
        parts.append(f'<rect x="{px:.2f}" y="{py:.2f}" width="{chip_size:.2f}" height="{chip_size:.2f}" rx="0.9" fill="none" stroke="{st}" stroke-width="{sw:.2f}"/>')
        pb = BBox(px, py, chip_size, chip_size)
        ppoly = pb.to_polygon()
        for sname, pt in (('center', pb.center), ('top', (pb.center[0], py)), ('bottom', (pb.center[0], py + chip_size)), ('left', (px, pb.center[1])), ('right', (px + chip_size, pb.center[1]))):
            sub_anchors[f'patch:{pid}.{sname}'] = Anchor(id, f'patch:{pid}.{sname}', pt, sname, ppoly, f'patch:{pid}')
        if hcol:
            scene.register_surface(f'{id}:patch:{pid}', ppoly, z_index=layer, opaque=True, critical=True, max_occlusion=0.15)

    end_pos = cursor + max(0, len(patch_ids)) * (chip_size + gap) - (gap if patch_ids else 0.0)
    tot_w = max(chip_size, end_pos - x) if is_horiz else chip_size
    tot_h = chip_size if is_horiz else max(chip_size, end_pos - y)
    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='patch_strip',
        bounds=BBox(x, y, tot_w, tot_h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_ranked_patch_cut(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    shared_image_id: str,
    rows: int,
    cols: int,
    ranked_ids: Sequence[int],
    keep_count: int,
    scores: Sequence[float] | None = None,
    chip_size: float = 15.5,
    gap: float = 2.0,
    cut_gap: float = 7.0,
    drop_dy: float = 16.0,
    natural_size: float = 512.0,
    register_color: str | None = None,
    highlights: dict[int, str] | None = None,
    corner_labels: dict[int, str] | None = None,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Zero-formula pre-attention ranking: descending relevance bars + kept photographic patches on baseline; discarded patches drop below cut."""
    highlights = highlights or {}
    corner_labels = corner_labels or {}
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="patch_strip"{sem}>']
    sub_anchors: dict[str, Anchor] = {}
    cursor_x = x
    sw_grid = scene.style.stroke('internal_grid')
    sw_hi = scene.style.stroke('primary_flow')
    fs_lbl = scene.style.pt_to_units(6.5)
    bar_max_h = 13.0 if scores else 0.0
    min_y = y - (bar_max_h + 2.5 if scores else 0.0)
    s_min = min(scores) if scores else 0.0
    s_max = max(scores) if scores else 1.0
    s_span = max(1e-6, s_max - s_min)

    if register_color:
        rw = 7.0
        parts.append(f'<rect x="{cursor_x:.2f}" y="{y:.2f}" width="{rw:.2f}" height="{chip_size:.2f}" rx="1.2" fill="{register_color}"/>')
        rb = BBox(cursor_x, y, rw, chip_size)
        sub_anchors['register.top'] = Anchor(id, 'register.top', (rb.center[0], y), 'top', rb.to_polygon(), 'register:active')
        sub_anchors['register.left'] = Anchor(id, 'register.left', (cursor_x, rb.center[1]), 'left', rb.to_polygon(), 'register:active')
        cursor_x += rw + gap * 1.8

    cut_line_x: float | None = None
    kept_mid_x = cursor_x
    max_x = cursor_x
    max_y = y + chip_size

    for idx_r, pid in enumerate(ranked_ids):
        dropped = idx_r >= keep_count
        if idx_r == keep_count:
            kept_mid_x = (x + cursor_x) * 0.5
            cut_line_x = cursor_x + cut_gap * 0.45
            cursor_x += cut_gap
        px = cursor_x
        py = y + (drop_dy if dropped else 0.0)

        # Monotonically descending relevance bar directly above each ranked photographic crop (survives Label-Off Silhouette!)
        if scores and idx_r < len(scores):
            norm_s = (float(scores[idx_r]) - s_min) / s_span
            bh = 1.8 + (bar_max_h - 1.8) * norm_s
            by = py - 2.2 - bh
            bcol = '#CBD5E1' if dropped else (highlights.get(pid) or scene.style.role('data')['mid'])
            bw = chip_size * 0.68
            bx = px + (chip_size - bw) * 0.5
            parts.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="0.8" fill="{bcol}"/>')

        cid = f'{id}--rc{idx_r}'
        scene.add_def(
            f'<clipPath id="{escape(cid)}"><rect x="{px:.2f}" y="{py:.2f}" width="{chip_size:.2f}" height="{chip_size:.2f}" rx="1.1"/></clipPath>'
        )
        parts.append(_cropped_patch_use_markup(cid, shared_image_id, px, py, chip_size, rows, cols, pid, natural_size))
        if dropped:
            parts.append(f'<rect x="{px:.2f}" y="{py:.2f}" width="{chip_size:.2f}" height="{chip_size:.2f}" rx="1.1" fill="#FFFFFF" fill-opacity="0.34"/>')
        hcol = highlights.get(pid)
        st = hcol or ('#94A3B8' if dropped else '#CBD5E1')
        sw = sw_hi if hcol else sw_grid
        dash = ' stroke-dasharray="2.2,1.5"' if dropped else ''
        parts.append(f'<rect x="{px:.2f}" y="{py:.2f}" width="{chip_size:.2f}" height="{chip_size:.2f}" rx="1.1" fill="none" stroke="{st}" stroke-width="{sw:.2f}"{dash}/>')

        if pid in corner_labels:
            ltxt = corner_labels[pid]
            tcol = hcol or scene.style.ink('primary')
            parts.append(
                f'<text x="{px + chip_size * 0.5:.2f}" y="{py + chip_size + fs_lbl + 1.5:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_lbl:.2f}" '
                f'font-weight="600" fill="{tcol}" text-anchor="middle">{escape(ltxt)}</text>'
            )
            scene._text_records.append({'id': f'{id}:id:{pid}', 'text': ltxt, 'pt': 6.5, 'weight': 600})
            max_y = max(max_y, py + chip_size + fs_lbl + 3.0)

        pb = BBox(px, py, chip_size, chip_size)
        ppoly = pb.to_polygon()
        for sname, pt in (('center', pb.center), ('top', (pb.center[0], py)), ('bottom', (pb.center[0], py + chip_size)), ('left', (px, pb.center[1])), ('right', (px + chip_size, pb.center[1]))):
            sub_anchors[f'patch:{pid}.{sname}'] = Anchor(id, f'patch:{pid}.{sname}', pt, sname, ppoly, f'patch:{pid}')
        cursor_x += chip_size + gap
        max_x = max(max_x, px + chip_size)
        max_y = max(max_y, py + chip_size)

    if cut_line_x is not None:
        r_aux = scene.style.role('auxiliary')
        parts.append(
            f'<line x1="{cut_line_x:.2f}" y1="{min_y - 2.0:.2f}" x2="{cut_line_x:.2f}" y2="{y + chip_size + drop_dy + 3.0:.2f}" '
            f'stroke="{r_aux["base"]}" stroke-width="{scene.style.stroke("object_outline"):.2f}" stroke-dasharray="2.8,2.0"/>'
        )
        cb = BBox(cut_line_x - 2.0, min_y - 2.0, 4.0, (y + chip_size + drop_dy + 3.0) - (min_y - 2.0))
        sub_anchors['cut.top'] = Anchor(id, 'cut.top', (cut_line_x, min_y - 2.0), 'top', cb.to_polygon(), semantic_ref)
        sub_anchors['cut.bottom'] = Anchor(id, 'cut.bottom', (cut_line_x, y + chip_size + drop_dy + 3.0), 'bottom', cb.to_polygon(), semantic_ref)
        kb = BBox(x, min_y, cut_line_x - x, chip_size)
        sub_anchors['kept.top'] = Anchor(id, 'kept.top', (kept_mid_x, min_y), 'top', kb.to_polygon(), semantic_ref)

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='ranked_patch_cut',
        bounds=BBox(x, min_y, max_x - x, max_y - min_y),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_saved_offset_tile(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    size: float,
    contour_color: str | None = None,
    strength: float = 1.0,
    semantic_ref: str | None = None,
    layer: int = 24,
) -> SceneNode:
    """Recognizable sail-edge residual detail fragment whose visual strength encodes contribution (0.06 faint vs 0.92 strong)."""
    ccol = contour_color or scene.style.role('auxiliary')['dark']
    vis_op = max(0.13, min(1.0, 0.10 + 0.90 * float(strength)))
    sw_c = scene.style.stroke('primary_flow')
    sw_e = scene.style.stroke('object_outline')
    sw_b = scene.style.stroke('callout')
    sem = f' data-semantic-ref="{escape(semantic_ref or "offset:6")}"'

    # Crisp recognizable diagonal jib + vertical mast-edge detail motif inside square tile (identical motif across save & readout!)
    x0, y0, s = x, y, size
    d_sail = (
        f'M {x0 + s * 0.24:.2f},{y0 + s * 0.84:.2f} '
        f'L {x0 + s * 0.64:.2f},{y0 + s * 0.15:.2f} '
        f'L {x0 + s * 0.74:.2f},{y0 + s * 0.84:.2f} Z'
    )
    d_edge = (
        f'M {x0 + s * 0.18:.2f},{y0 + s * 0.76:.2f} '
        f'Q {x0 + s * 0.44:.2f},{y0 + s * 0.44:.2f} {x0 + s * 0.62:.2f},{y0 + s * 0.16:.2f}'
    )
    markup = (
        f'<g data-id="{escape(id)}" data-primitive="detail_contour"{sem}>'
        f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{s:.2f}" height="{s:.2f}" rx="1.4" fill="#FFFFFF" '
        f'stroke="{ccol}" stroke-opacity="{max(0.32, vis_op):.2f}" stroke-width="{sw_b:.2f}" stroke-dasharray="2.2,1.5"/>'
        f'<path data-primitive="detail_contour" d="{d_sail}" fill="{ccol}" fill-opacity="{0.22 * vis_op:.3f}" '
        f'stroke="{ccol}" stroke-opacity="{vis_op:.3f}" stroke-width="{sw_c:.2f}" stroke-linejoin="round"/>'
        f'<path data-primitive="detail_contour" d="{d_edge}" fill="none" '
        f'stroke="{ccol}" stroke-opacity="{vis_op:.3f}" stroke-width="{sw_e:.2f}" stroke-linecap="round"/>'
        f'</g>'
    )
    node = SceneNode(
        id=id,
        kind='saved_offset_tile',
        bounds=BBox(x, y, size, size),
        markup=markup,
        layer=layer,
        semantic_ref=semantic_ref or 'offset:6',
        metadata={'strength': strength, 'detail_rendering': 'illustrative_metaphor'},
    )
    return scene.register_node(node)


def add_standin_hop_arc(
    scene: Scene,
    id: str,
    src: Anchor,
    dst: Anchor,
    arc_height: float = -16.0,
    color: str | None = None,
    dashed: bool = False,
    semantic_ref: str | None = None,
    layer: int = 28,
) -> SceneNode:
    """Smooth curved correspondence / retargeting arc (`6 -> 7`, then `7 -> 11`) without 90° EDA circuit bends."""
    x1, y1 = src.point
    x2, y2 = dst.point
    mx = (x1 + x2) * 0.5
    my = min(y1, y2) + arc_height if arc_height < 0 else max(y1, y2) + arc_height
    col = color or scene.style.role('trace')['dark']
    sw = scene.style.stroke('primary_flow')
    dash_attr = ' stroke-dasharray="2.6,1.8"' if dashed else ''
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''

    # Slender publication spearhead along quadratic Bézier arrival tangent (x2 - mx, y2 - my)
    tdx, tdy = x2 - mx, y2 - my
    tlen = max(1e-4, hypot(tdx, tdy))
    ux, uy = tdx / tlen, tdy / tlen
    hl = max(sw * 3.1, 4.4)
    hw = hl * 0.42
    end_x, end_y = x2 - ux * (hl * 0.78), y2 - uy * (hl * 0.78)
    bx0, by0 = x2 - ux * hl, y2 - uy * hl
    left = (bx0 - uy * hw, by0 + ux * hw)
    right = (bx0 + uy * hw, by0 - ux * hw)
    notch = (x2 - ux * (hl * 0.82), y2 - uy * (hl * 0.82))
    head_pts = f'{x2:.2f},{y2:.2f} {left[0]:.2f},{left[1]:.2f} {notch[0]:.2f},{notch[1]:.2f} {right[0]:.2f},{right[1]:.2f}'

    d = f'M {x1:.2f},{y1:.2f} Q {mx:.2f},{my:.2f} {end_x:.2f},{end_y:.2f}'
    markup = (
        f'<g data-id="{escape(id)}" data-primitive="hop_arc" '
        f'data-connection-from="{escape(src.node_id)}" data-connection-to="{escape(dst.node_id)}" '
        f'data-connection-role="correspondence"{sem}>'
        f'<path data-primitive="hop_arc" d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round"{dash_attr}/>'
        f'<polygon points="{head_pts}" fill="{col}" stroke="none"/>'
        f'</g>'
    )
    if semantic_ref:
        scene.bind_relation(semantic_ref, src, dst, encoding='aligned-correspondence', axis='y', tolerance=24.0)
    bx = min(x1, x2, mx)
    by = min(y1, y2, my)
    bw = max(1.0, max(x1, x2, mx) - bx)
    bh = max(1.0, max(y1, y2, my) - by)
    node = SceneNode(
        id=id,
        kind='hop_arc',
        bounds=BBox(bx, by, bw, bh),
        markup=markup,
        layer=layer,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)


def add_task_outcome_photo(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    size: float,
    shared_image_id: str,
    mode: str = 'det',
    natural_size: float = 512.0,
    rows: int = 4,
    cols: int = 4,
    restored_cells: set[int] | None = None,
    tracked_cell: int | None = 6,
    box_norm: tuple[float, float, float, float] = (0.17, 0.05, 0.65, 0.83),
    contour_norm: Sequence[tuple[float, float]] | None = None,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Self-explanatory spatial outcome on the 16-patch restored image: Detection bounding box vs. Segmentation fine mask."""
    restored_cells = set(restored_cells or ())
    cw, ch = size / cols, size / rows
    clip_id = f'{id}--oclip'
    sx = size / natural_size
    scene.add_def(f'<clipPath id="{escape(clip_id)}"><rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="2.5"/></clipPath>')
    sem = f' data-semantic-ref="{escape(semantic_ref or f"outcome:{mode}")}"'
    parts = [
        f'<g data-id="{escape(id)}" data-primitive="patch_chip"{sem}>',
        f'<g clip-path="url(#{escape(clip_id)})">',
        f'<use href="#{escape(shared_image_id)}" transform="translate({x:.2f},{y:.2f}) scale({sx:.6f},{sx:.6f})"/>',
    ]
    sub_anchors: dict[str, Anchor] = {}

    # Subtle 4x4 spatial grid + restored cell tint
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c + 1
            cx0, cy0 = x + c * cw, y + r * ch
            cb = BBox(cx0, cy0, cw, ch)
            sub_anchors[f'cell:{idx}.left'] = Anchor(id, f'cell:{idx}.left', (cx0, cb.center[1]), 'left', cb.to_polygon(), f'patch:{idx}')
            sub_anchors[f'cell:{idx}.center'] = Anchor(id, f'cell:{idx}.center', cb.center, 'center', cb.to_polygon(), f'patch:{idx}')
            if idx in restored_cells:
                parts.append(f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" fill="#FFFFFF" fill-opacity="0.14"/>')

    sw_g = scene.style.stroke('internal_grid')
    for k in range(1, cols):
        gx = x + k * cw
        parts.append(f'<line x1="{gx:.2f}" y1="{y:.2f}" x2="{gx:.2f}" y2="{y + size:.2f}" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="{sw_g:.2f}"/>')
    for k in range(1, rows):
        gy = y + k * ch
        parts.append(f'<line x1="{x:.2f}" y1="{gy:.2f}" x2="{x + size:.2f}" y2="{gy:.2f}" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="{sw_g:.2f}"/>')

    if mode == 'det':
        col = scene.style.role('controller')['base']
        bx = x + box_norm[0] * size
        by = y + box_norm[1] * size
        bw = box_norm[2] * size
        bh = box_norm[3] * size
        parts.append(
            f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="1.2" '
            f'fill="none" stroke="{col}" stroke-width="{scene.style.stroke("primary_flow"):.2f}"/>'
        )
    else:
        col = scene.style.role('trace')['base']
        pts_n = contour_norm or (
            (0.45, 0.03), (0.58, 0.35), (0.64, 0.73), (0.85, 0.78),
            (0.82, 0.91), (0.26, 0.91), (0.20, 0.77), (0.31, 0.45),
        )
        pts_str = ' '.join(f'{x + px * size:.2f},{y + py * size:.2f}' for px, py in pts_n)
        parts.append(
            f'<polygon points="{pts_str}" fill="{col}" fill-opacity="0.28" '
            f'stroke="{col}" stroke-width="{scene.style.stroke("primary_flow"):.2f}" stroke-linejoin="round"/>'
        )

    if tracked_cell is not None:
        tr, tc = divmod(tracked_cell - 1, cols)
        tx0, ty0 = x + tc * cw, y + tr * ch
        parts.append(
            f'<rect x="{tx0 + 0.8:.2f}" y="{ty0 + 0.8:.2f}" width="{cw - 1.6:.2f}" height="{ch - 1.6:.2f}" rx="1.0" '
            f'fill="none" stroke="{scene.style.role("auxiliary")["dark"]}" stroke-width="{scene.style.stroke("object_outline"):.2f}"/>'
        )

    parts.append('</g>')
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="2.5" '
        f'fill="none" stroke="{scene.style.ink("secondary")}" stroke-width="{scene.style.stroke("callout"):.2f}"/>'
    )
    parts.append('</g>')
    bounds = BBox(x, y, size, size)
    scene.register_surface(f'{id}:surface', bounds.to_polygon(), z_index=layer, opaque=True, critical=True, max_occlusion=0.15)
    node = SceneNode(
        id=id,
        kind='task_outcome_photo',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref or f'outcome:{mode}',
    )
    return scene.register_node(node)


# ---------------------------------------------------------------------------
# v0.23.0 Zero-Formula Top-Venue Teaser Primitives (T1 - T5)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ContrastPanel:
    """Single registered media panel in a T1 Controlled Same-Input Teaser Contrast."""

    id: str
    bounds: BBox
    retained_cells: frozenset[int] | set[int] | None = None
    outcome: str = 'input'
    media_kind: str = 'illustrative_spatial_overlay'
    evidence_id: str = ''
    crop_norm: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)
    contour_norm: tuple[tuple[float, float], ...] = ()
    box_norm: tuple[float, float, float, float] | None = None
    accent_color: str | None = None


@dataclass(frozen=True)
class MetricObservation:
    """Auditable paper-table observation rendered in a T2/T5 Teaser quantitative strip."""

    id: str
    label: str
    value: float
    metric: str
    unit: str = ''
    reference: str = ''
    evidence_id: str = ''
    color_role: str = 'data'
    precision: int = 1
    display_text: str | None = None


@dataclass(frozen=True)
class ConceptState:
    """Minimalist <=3-surface state specification for a T3 Teaser Concept Switch."""

    id: str
    label: str
    active: bool = False
    color_role: str = 'controller'
    marker_shape: str = 'rect'


def add_controlled_photo_contrast(
    scene: Scene,
    id: str,
    *,
    shared_image_id: str,
    panels: Sequence[ContrastPanel],
    grid_shape: tuple[int, int] = (12, 12),
    expected_keep_count: int | None = None,
    natural_size: float = 512.0,
    frost_opacity: float = 0.66,
    contour_fill_opacity: float = 0.08,
    draw_grid: bool = False,
    rx: float = 1.6,
    require_registered_crop: bool = True,
    evidence_id: str | None = None,
    layer: int = 20,
) -> list[SceneNode]:
    """T1 Controlled Same-Input Contrast: pixel-registered panels sharing one `<defs>` photo with frosted masks & task outcomes."""
    if not panels:
        raise ValueError('add_controlled_photo_contrast requires at least one ContrastPanel')
    rows, cols = grid_shape
    if rows < 1 or cols < 1:
        raise ValueError(f'Invalid grid_shape={grid_shape!r}')
    if require_registered_crop:
        ref_crop = panels[0].crop_norm
        for p in panels[1:]:
            if p.crop_norm != ref_crop:
                raise ValueError(f'Unregistered crop on panel {p.id}: {p.crop_norm} != {ref_crop}')

    sw_outline = scene.style.stroke('object_outline')
    sw_grid = scene.style.stroke('internal_grid')
    created: list[SceneNode] = []

    for p in panels:
        b = p.bounds
        retained = set(p.retained_cells) if p.retained_cells is not None else None
        if retained is not None:
            if expected_keep_count is not None and len(retained) != expected_keep_count:
                raise AssertionError(
                    f'Panel {p.id} keep count {len(retained)} != expected_keep_count {expected_keep_count}'
                )
            if retained and (min(retained) < 1 or max(retained) > rows * cols):
                raise AssertionError(f'Panel {p.id} retained cell index out of 1..{rows * cols}')

        clip_id = f'{id}--{p.id}--clip'
        scene.add_def(
            f'<clipPath id="{escape(clip_id)}">'
            f'<rect x="{b.x:.2f}" y="{b.y:.2f}" width="{b.w:.2f}" height="{b.h:.2f}" rx="{rx:.2f}"/>'
            f'</clipPath>'
        )
        cx0, cy0, cx1, cy1 = p.crop_norm
        crop_w = max(1e-4, (cx1 - cx0) * natural_size)
        crop_h = max(1e-4, (cy1 - cy0) * natural_size)
        sx = b.w / crop_w
        sy = b.h / crop_h
        tx = b.x - cx0 * natural_size * sx
        ty = b.y - cy0 * natural_size * sy

        ev_attr = f' data-evidence-id="{escape(p.evidence_id or evidence_id or "")}"' if (p.evidence_id or evidence_id) else ''
        parts = [
            f'<g data-id="{escape(p.id)}" data-primitive="teaser_contrast_panel" '
            f'data-visual-purpose="phenomenon" data-media-kind="{escape(p.media_kind)}"{ev_attr}>',
            f'<g clip-path="url(#{escape(clip_id)})">',
            f'<use href="#{escape(shared_image_id)}" transform="translate({tx:.2f},{ty:.2f}) scale({sx:.6f},{sy:.6f})"/>',
        ]
        cw, ch = b.w / cols, b.h / rows
        sub_anchors: dict[str, Anchor] = {
            'panel.center': Anchor(p.id, 'panel.center', b.center, 'center', b.to_polygon(), p.id),
            'panel.left': Anchor(p.id, 'panel.left', (b.x, b.center[1]), 'left', b.to_polygon(), p.id),
            'panel.right': Anchor(p.id, 'panel.right', (b.x2, b.center[1]), 'right', b.to_polygon(), p.id),
            'panel.top': Anchor(p.id, 'panel.top', (b.center[0], b.y), 'top', b.to_polygon(), p.id),
            'panel.bottom': Anchor(p.id, 'panel.bottom', (b.center[0], b.y2), 'bottom', b.to_polygon(), p.id),
        }

        if retained is not None:
            frost_subpaths: list[str] = []
            for r in range(rows):
                c_idx = 0
                while c_idx < cols:
                    cell_id = r * cols + c_idx + 1
                    cb = BBox(b.x + c_idx * cw, b.y + r * ch, cw, ch)
                    sub_anchors[f'cell:{cell_id}.center'] = Anchor(
                        p.id, f'cell:{cell_id}.center', cb.center, 'center', cb.to_polygon(), f'cell:{cell_id}'
                    )
                    if cell_id in retained:
                        c_idx += 1
                        continue
                    run_start = c_idx
                    c_idx += 1
                    while c_idx < cols:
                        nxt_id = r * cols + c_idx + 1
                        ncb = BBox(b.x + c_idx * cw, b.y + r * ch, cw, ch)
                        sub_anchors[f'cell:{nxt_id}.center'] = Anchor(
                            p.id, f'cell:{nxt_id}.center', ncb.center, 'center', ncb.to_polygon(), f'cell:{nxt_id}'
                        )
                        if nxt_id in retained:
                            break
                        c_idx += 1
                    fx0 = b.x + run_start * cw
                    fy0 = b.y + r * ch
                    fx1 = b.x + c_idx * cw
                    fy1 = fy0 + ch
                    frost_subpaths.append(f'M{fx0:.2f},{fy0:.2f}H{fx1:.2f}V{fy1:.2f}H{fx0:.2f}Z')
            if frost_subpaths:
                # Single atomic <path> prevents subpixel anti-aliasing seams between adjacent translucent frosted rows!
                parts.append(
                    f'<path data-frost-mask="true" d="{"".join(frost_subpaths)}" '
                    f'fill="#FFFFFF" fill-opacity="{frost_opacity:.3f}"/>'
                )

        if draw_grid:
            for k in range(1, cols):
                gx = b.x + k * cw
                parts.append(
                    f'<line data-grid-line="true" x1="{gx:.2f}" y1="{b.y:.2f}" x2="{gx:.2f}" y2="{b.y2:.2f}" '
                    f'stroke="#FFFFFF" stroke-opacity="0.52" stroke-width="{sw_grid:.2f}"/>'
                )
            for k in range(1, rows):
                gy = b.y + k * ch
                parts.append(
                    f'<line data-grid-line="true" x1="{b.x:.2f}" y1="{gy:.2f}" x2="{b.x2:.2f}" y2="{gy:.2f}" '
                    f'stroke="#FFFFFF" stroke-opacity="0.52" stroke-width="{sw_grid:.2f}"/>'
                )

        if p.outcome == 'detection' and p.box_norm is not None:
            col = p.accent_color or scene.style.role('controller')['base']
            bx = b.x + p.box_norm[0] * b.w
            by = b.y + p.box_norm[1] * b.h
            bw = p.box_norm[2] * b.w
            bh = p.box_norm[3] * b.h
            parts.append(
                f'<rect data-outcome-overlay="box" x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
                f'rx="1.2" fill="none" stroke="{col}" stroke-width="{sw_outline:.2f}"/>'
            )
            bb = BBox(bx, by, bw, bh)
            sub_anchors['outcome.box'] = Anchor(p.id, 'outcome.box', bb.center, 'center', bb.to_polygon(), f'{p.id}:box')
        elif p.outcome == 'segmentation' and p.contour_norm:
            col = p.accent_color or scene.style.role('trace')['base']
            pts_str = ' '.join(f'{b.x + px * b.w:.2f},{b.y + py * b.h:.2f}' for px, py in p.contour_norm)
            parts.append(
                f'<polygon data-outcome-overlay="contour" points="{pts_str}" fill="{col}" fill-opacity="{contour_fill_opacity:.3f}" '
                f'stroke="{col}" stroke-opacity="1" stroke-width="{sw_outline:.2f}" stroke-linejoin="round"/>'
            )
            sub_anchors['outcome.contour'] = Anchor(p.id, 'outcome.contour', b.center, 'center', b.to_polygon(), f'{p.id}:contour')

        parts.append('</g>')
        parts.append('</g>')

        scene.register_surface(f'{p.id}:surface', b.to_polygon(), z_index=layer, opaque=True, critical=True, max_occlusion=0.10)
        node = SceneNode(
            id=p.id,
            kind='teaser_contrast_panel',
            bounds=b,
            markup='\n'.join(parts),
            layer=layer,
            sub_anchors=sub_anchors,
            semantic_ref=p.id,
            metadata={
                'visual_purpose': 'phenomenon',
                'media_kind': p.media_kind,
                'evidence_id': p.evidence_id or evidence_id or '',
                'keep_count': len(retained) if retained is not None else rows * cols,
                'total_cells': rows * cols,
            },
        )
        created.append(scene.register_node(node))

    for i in range(len(created) - 1):
        scene.bind_relation(
            f'{id}:registered:{i}',
            created[i].anchor('panel.center'),
            created[i + 1].anchor('panel.center'),
            encoding='aligned-correspondence',
            axis='y',
            tolerance=2.0,
        )
    return created


def _resolve_role_color(scene: Scene, color_role: str) -> str:
    if color_role.startswith('#'):
        return color_role
    if '.' in color_role:
        role_name, shade = color_role.split('.', 1)
        return str(scene.style.role(role_name)[shade])
    if color_role in scene.style.data.get('palette', {}).get('roles', {}):
        return str(scene.style.role(color_role)['base'])
    if color_role in scene.style.data.get('palette', {}).get('ink', {}):
        return str(scene.style.ink(color_role))
    return '#2C4D72'


def _format_metric_value(obs: MetricObservation) -> str:
    if obs.display_text is not None:
        return obs.display_text
    raw = f'{obs.value:.{obs.precision}f}'
    if raw.startswith('-'):
        raw = '\u2212' + raw[1:]
    return f'{raw}{obs.unit}'


def add_teaser_metric_strip(
    scene: Scene,
    id: str,
    *,
    bounds: BBox,
    observations: Sequence[MetricObservation],
    domain: tuple[float, float],
    mode: str = 'horizontal_bar',
    show_zero_reference: bool = True,
    zero_full_span: bool = False,
    show_row_labels: bool = False,
    direct_labels: bool = True,
    bar_height_ratio: float = 0.42,
    bar_height_mm: float | None = None,
    font_pt: float = 7.4,
    layer: int = 30,
) -> list[SceneNode]:
    """T2 Open-white-paper gridline-free quantitative bar/readout strip with auditable evidence bindings."""
    if not observations:
        raise ValueError('add_teaser_metric_strip requires at least one MetricObservation')
    d_min, d_max = float(domain[0]), float(domain[1])
    if d_max <= d_min:
        raise ValueError(f'Invalid domain {domain!r}: max must exceed min')

    span = d_max - d_min
    n = len(observations)
    row_step = bounds.h / max(1, n)
    bar_h = scene.mm(bar_height_mm) if bar_height_mm is not None else min(row_step * bar_height_ratio, scene.mm(2.6))
    fs = scene.style.pt_to_units(font_pt)
    sw_zero = scene.style.stroke('internal_grid')

    zero_clamped = max(d_min, min(d_max, 0.0))
    zero_x = bounds.x + ((zero_clamped - d_min) / span) * bounds.w

    parts = [
        f'<g data-id="{escape(id)}" data-primitive="teaser_metric_strip" '
        f'data-visual-purpose="quantitative-evidence" data-domain-min="{d_min:.6f}" data-domain-max="{d_max:.6f}" '
        f'data-strip-x="{bounds.x:.2f}" data-strip-w="{bounds.w:.2f}">'
    ]
    sub_anchors: dict[str, Anchor] = {}

    for idx, obs in enumerate(observations):
        val = float(obs.value)
        if val < d_min - 1e-6 or val > d_max + 1e-6:
            raise AssertionError(f'Observation {obs.id} value {val} outside domain {domain!r}')
        cy = bounds.y + (idx + 0.5) * row_step
        col = _resolve_role_color(scene, obs.color_role)
        txt_val = _format_metric_value(obs)

        if mode == 'direct_readout':
            parts.append(
                f'<text data-id="{escape(obs.id)}" data-text-purpose="metric" '
                f'data-evidence-id="{escape(obs.evidence_id)}" data-metric="{escape(obs.metric)}" '
                f'data-value="{val:.6f}" data-unit="{escape(obs.unit)}" data-reference="{escape(obs.reference)}" '
                f'x="{bounds.x2:.2f}" y="{cy + fs * 0.34:.2f}" font-family="{escape(scene.style.font_family)}" '
                f'font-size="{fs:.2f}" font-weight="500" fill="{col}" text-anchor="end">{escape(txt_val)}</text>'
            )
            scene._text_records.append({'id': f'{id}:{obs.id}', 'text': txt_val, 'pt': font_pt, 'weight': 500})
            continue

        val_x = bounds.x + ((val - d_min) / span) * bounds.w
        bx = min(zero_x, val_x)
        bw = abs(val_x - zero_x)
        by = cy - bar_h * 0.5

        parts.append(
            f'<rect data-id="{escape(obs.id)}--bar" data-chart-role="metric-bar" '
            f'data-evidence-id="{escape(obs.evidence_id)}" data-metric="{escape(obs.metric)}" '
            f'data-value="{val:.6f}" data-zero-x="{zero_x:.3f}" data-scale-w="{bounds.w:.3f}" '
            f'data-domain-span="{span:.6f}" data-reference="{escape(obs.reference)}" '
            f'x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bar_h:.2f}" fill="{col}"/>'
        )
        bb = BBox(bx, by, max(0.5, bw), bar_h)
        sub_anchors[f'bar:{obs.id}.left'] = Anchor(id, f'bar:{obs.id}.left', (bx, cy), 'left', bb.to_polygon(), obs.id)
        sub_anchors[f'bar:{obs.id}.right'] = Anchor(id, f'bar:{obs.id}.right', (bx + bw, cy), 'right', bb.to_polygon(), obs.id)

        if show_row_labels and obs.label:
            lx = bounds.x - scene.mm(1.8)
            parts.append(
                f'<text data-text-purpose="label" x="{lx:.2f}" y="{cy + fs * 0.34:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs:.2f}" '
                f'font-weight="400" fill="{scene.style.ink("secondary")}" text-anchor="end">{escape(obs.label)}</text>'
            )
            scene._text_records.append({'id': f'{id}:lbl:{obs.id}', 'text': obs.label, 'pt': font_pt, 'weight': 400})

        if direct_labels:
            gap_px = scene.mm(1.25)
            if val < 0:
                tx = bx - gap_px
                anc = 'end'
            else:
                tx = bx + bw + gap_px
                anc = 'start'
            parts.append(
                f'<text data-id="{escape(obs.id)}" data-text-purpose="metric" '
                f'data-evidence-id="{escape(obs.evidence_id)}" data-metric="{escape(obs.metric)}" '
                f'data-value="{val:.6f}" data-unit="{escape(obs.unit)}" data-reference="{escape(obs.reference)}" '
                f'x="{tx:.2f}" y="{cy + fs * 0.34:.2f}" font-family="{escape(scene.style.font_family)}" '
                f'font-size="{fs:.2f}" font-weight="500" fill="{scene.style.ink("primary")}" text-anchor="{anc}">{escape(txt_val)}</text>'
            )
            scene._text_records.append({'id': f'{id}:val:{obs.id}', 'text': txt_val, 'pt': font_pt, 'weight': 500})

    if show_zero_reference and mode != 'direct_readout' and d_min <= 0.0 <= d_max:
        pad_y = 0.0 if zero_full_span else scene.mm(0.35)
        y0 = bounds.y + pad_y
        y1 = bounds.y2 - pad_y
        parts.append(
            f'<line data-chart-role="zero-axis" x1="{zero_x:.2f}" y1="{y0:.2f}" x2="{zero_x:.2f}" y2="{y1:.2f}" '
            f'stroke="{scene.style.ink("secondary")}" stroke-width="{sw_zero:.2f}"/>'
        )

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='teaser_metric_strip',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=id,
        metadata={
            'visual_purpose': 'quantitative-evidence',
            'domain': [d_min, d_max],
            'observations': [obs.id for obs in observations],
        },
    )
    return [scene.register_node(node)]


def add_concept_switch(
    scene: Scene,
    id: str,
    *,
    bounds: BBox,
    before: ConceptState,
    after: ConceptState,
    transition: str = 'adjacent',
    max_surfaces: int = 3,
    font_pt: float = 7.8,
    layer: int = 25,
) -> list[SceneNode]:
    """T3 Minimalist <=3-surface paradigm switch locus without pipeline routing or UI capsule clutter."""
    if max_surfaces > 3:
        raise ValueError('Teaser ConceptSwitch forbids > 3 concept surfaces')
    fs = scene.style.pt_to_units(font_pt)
    sw_out = scene.style.stroke('object_outline')
    gap = scene.mm(3.0)
    half_w = (bounds.w - gap) * 0.5
    parts = [f'<g data-id="{escape(id)}" data-primitive="teaser_concept_switch" data-visual-purpose="concept">']

    for idx, st in enumerate((before, after)):
        sx = bounds.x + idx * (half_w + gap)
        col = _resolve_role_color(scene, st.color_role)
        fill = col if st.active else '#E2E8F0'
        ink = scene.style.ink('primary') if st.active else scene.style.ink('secondary')
        fw = 600 if st.active else 400
        ms = min(bounds.h * 0.48, scene.mm(3.2))
        my = bounds.center[1] - ms * 0.5
        if st.marker_shape == 'triangle':
            pts = f'{sx + ms * 0.5:.2f},{my:.2f} {sx + ms:.2f},{my + ms:.2f} {sx:.2f},{my + ms:.2f}'
            parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="none"/>')
        elif st.marker_shape == 'box_outline':
            parts.append(f'<rect x="{sx:.2f}" y="{my:.2f}" width="{ms:.2f}" height="{ms:.2f}" fill="none" stroke="{col}" stroke-width="{sw_out:.2f}"/>')
        else:
            parts.append(f'<rect x="{sx:.2f}" y="{my:.2f}" width="{ms:.2f}" height="{ms:.2f}" fill="{fill}"/>')
        tx = sx + ms + scene.mm(1.4)
        parts.append(
            f'<text data-text-purpose="label" x="{tx:.2f}" y="{bounds.center[1] + fs * 0.34:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs:.2f}" font-weight="{fw}" fill="{ink}">{escape(st.label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:{st.id}', 'text': st.label, 'pt': font_pt, 'weight': fw})

    if transition == 'micro_arrow':
        ax0 = bounds.x + half_w + scene.mm(0.4)
        ax1 = ax0 + min(gap - scene.mm(0.8), scene.mm(3.2))
        ay = bounds.center[1]
        hl = scene.mm(1.1)
        parts.append(
            f'<line data-connection-role="flow" x1="{ax0:.2f}" y1="{ay:.2f}" x2="{ax1 - hl * 0.7:.2f}" y2="{ay:.2f}" '
            f'stroke="{scene.style.ink("secondary")}" stroke-width="{sw_out:.2f}"/>'
            f'<polygon points="{ax1:.2f},{ay:.2f} {ax1 - hl:.2f},{ay - hl * 0.45:.2f} {ax1 - hl:.2f},{ay + hl * 0.45:.2f}" '
            f'fill="{scene.style.ink("secondary")}"/>'
        )

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='teaser_concept_switch',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=id,
        metadata={'visual_purpose': 'concept', 'surface_count': 2},
    )
    return [scene.register_node(node)]


def add_preference_reversal(
    scene: Scene,
    id: str,
    *,
    condition_bounds: Sequence[BBox],
    conditions: Sequence[str],
    alternatives: Sequence[str],
    observations_by_condition: Sequence[Sequence[MetricObservation]],
    common_reference: str,
    domain: tuple[float, float],
    higher_is_better: bool = True,
    require_reversal: bool = True,
    label_column_x2: float | None = None,
    reference_label_x: float | None = None,
    show_reference_label: bool = True,
    section_header: str | None = None,
    section_header_x: float | None = None,
    section_header_y: float | None = None,
    section_header_pt: float = 7.6,
    condition_unit_labels: Sequence[str] | None = None,
    show_pictorial_legend_chips: bool = False,
    shared_image_id: str | None = None,
    sample_patch_id: int = 11,
    natural_size: float = 512.0,
    bar_height_mm: float | None = None,
    zero_full_span: bool = False,
    font_pt: float = 7.4,
    row_label_pt: float = 8.0,
    layer: int = 30,
) -> list[SceneNode]:
    """T5 Empirical Reversal: aligned shared-scale strips across conditions asserting opposite winning alternatives."""
    if len(conditions) < 2 or len(condition_bounds) != len(conditions) or len(observations_by_condition) != len(conditions):
        raise ValueError('add_preference_reversal requires >=2 matched conditions, bounds, and observation lists')
    n_alt = len(alternatives)
    if n_alt < 2:
        raise ValueError('add_preference_reversal requires >=2 alternatives')

    winners: list[int] = []
    for c_idx, obs_list in enumerate(observations_by_condition):
        if len(obs_list) != n_alt:
            raise AssertionError(f'Condition {conditions[c_idx]} has {len(obs_list)} observations != {n_alt} alternatives')
        for a_idx, obs in enumerate(obs_list):
            if obs.label != alternatives[a_idx]:
                raise AssertionError(
                    f'Row order mismatch in {conditions[c_idx]}: got {obs.label!r}, expected locked order {alternatives[a_idx]!r}'
                )
            if obs.reference != common_reference:
                raise AssertionError(
                    f'Mixed reference baseline on {obs.id}: {obs.reference!r} != {common_reference!r}'
                )
        best_idx = max(
            range(n_alt),
            key=lambda i: obs_list[i].value if higher_is_better else -obs_list[i].value,
        )
        winners.append(best_idx)

    if require_reversal and len(set(winners)) < 2:
        raise AssertionError(f'Expected empirical preference reversal across {conditions}, but winner index did not flip: {winners}')

    nodes: list[SceneNode] = []
    for c_idx, (cond_name, c_box, obs_list) in enumerate(zip(conditions, condition_bounds, observations_by_condition)):
        strip_nodes = add_teaser_metric_strip(
            scene,
            f'{id}--{cond_name.lower()}',
            bounds=c_box,
            observations=obs_list,
            domain=domain,
            mode='horizontal_bar',
            show_zero_reference=True,
            zero_full_span=zero_full_span,
            show_row_labels=False,
            direct_labels=True,
            bar_height_mm=bar_height_mm,
            font_pt=font_pt,
            layer=layer,
        )
        nodes.extend(strip_nodes)

    if label_column_x2 is not None or section_header or condition_unit_labels:
        b0 = condition_bounds[0]
        row_step = b0.h / n_alt
        fs_row = scene.style.pt_to_units(row_label_pt)
        fs_ref = scene.style.pt_to_units(font_pt)
        fs_hdr = scene.style.pt_to_units(section_header_pt)
        lbl_parts = [f'<g data-id="{escape(id)}--legend" data-primitive="teaser_reversal_legend" data-visual-purpose="annotation">']

        hdr_y = section_header_y if section_header_y is not None else (b0.y - scene.mm(1.4))
        if section_header:
            hx = section_header_x if section_header_x is not None else (reference_label_x if reference_label_x is not None else scene.mm(2.0))
            lbl_parts.append(
                f'<text data-id="{escape(id)}--header" data-text-purpose="label" x="{hx:.2f}" y="{hdr_y:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_hdr:.2f}" '
                f'font-weight="500" fill="{scene.style.ink("primary")}" text-anchor="start">{escape(section_header)}</text>'
            )
            scene._text_records.append({'id': f'{id}:header', 'text': section_header, 'pt': section_header_pt, 'weight': 500})

        if condition_unit_labels:
            if len(condition_unit_labels) != len(condition_bounds):
                raise ValueError('condition_unit_labels must match condition_bounds length')
            for u_idx, (u_txt, c_box) in enumerate(zip(condition_unit_labels, condition_bounds)):
                if not u_txt:
                    continue
                lbl_parts.append(
                    f'<text data-id="{escape(id)}--unit-{u_idx}" data-text-purpose="label" x="{c_box.x2:.2f}" y="{hdr_y:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs_hdr:.2f}" '
                    f'font-weight="500" fill="{scene.style.ink("secondary")}" text-anchor="end">{escape(u_txt)}</text>'
                )
                scene._text_records.append({'id': f'{id}:unit:{u_idx}', 'text': u_txt, 'pt': section_header_pt, 'weight': 500})

        if label_column_x2 is not None and show_reference_label and reference_label_x is not None and common_reference:
            cy_mid = b0.center[1]
            lbl_parts.append(
                f'<text data-text-purpose="label" x="{reference_label_x:.2f}" y="{cy_mid + fs_ref * 0.34:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_ref:.2f}" '
                f'font-weight="400" fill="{scene.style.ink("secondary")}" text-anchor="start">{escape(common_reference)}</text>'
            )
            scene._text_records.append({'id': f'{id}:ref', 'text': common_reference, 'pt': font_pt, 'weight': 400})

        if label_column_x2 is not None:
            chip_s = min(row_step * 0.74, scene.mm(3.4))
            plus_gap = scene.mm(3.4)
            dx_shared = label_column_x2 - chip_s
            cx_shared = dx_shared - plus_gap - chip_s if (show_pictorial_legend_chips and shared_image_id) else label_column_x2
            for a_idx, alt_name in enumerate(alternatives):
                cy = b0.y + (a_idx + 0.5) * row_step
                col_alt = _resolve_role_color(scene, observations_by_condition[0][a_idx].color_role)
                tx_end = label_column_x2
                if show_pictorial_legend_chips and shared_image_id:
                    cy0 = cy - chip_s * 0.5
                    cid = f'{id}--legchip-{a_idx}'
                    scene.add_def(f'<clipPath id="{escape(cid)}"><rect x="{cx_shared:.2f}" y="{cy0:.2f}" width="{chip_s:.2f}" height="{chip_s:.2f}"/></clipPath>')
                    lbl_parts.append(_cropped_patch_use_markup(cid, shared_image_id, cx_shared, cy0, chip_s, 4, 4, sample_patch_id, natural_size))
                    lbl_parts.append(
                        f'<rect x="{cx_shared:.2f}" y="{cy0:.2f}" width="{chip_s:.2f}" height="{chip_s:.2f}" '
                        f'fill="none" stroke="{_resolve_role_color(scene, observations_by_condition[0][0].color_role)}" '
                        f'stroke-width="{scene.style.stroke("internal_grid"):.2f}"/>'
                    )
                    if a_idx > 0:
                        px_mid = (cx_shared + chip_s + dx_shared) * 0.5
                        pr = scene.mm(0.80)
                        sw_leg_strong = scene.style.stroke('object_outline')
                        lbl_parts.append(
                            f'<path data-primitive="detail_contour" d="M{px_mid - pr:.2f},{cy:.2f}H{px_mid + pr:.2f}M{px_mid:.2f},{cy - pr:.2f}V{cy + pr:.2f}" '
                            f'fill="none" stroke="{col_alt}" stroke-width="{sw_leg_strong:.2f}" stroke-linecap="round"/>'
                        )
                        d_sail = (
                            f'M {dx_shared + chip_s * 0.20:.2f},{cy0 + chip_s * 0.85:.2f} '
                            f'L {dx_shared + chip_s * 0.66:.2f},{cy0 + chip_s * 0.13:.2f} '
                            f'L {dx_shared + chip_s * 0.78:.2f},{cy0 + chip_s * 0.85:.2f} Z'
                        )
                        lbl_parts.append(
                            f'<rect x="{dx_shared:.2f}" y="{cy0:.2f}" width="{chip_s:.2f}" height="{chip_s:.2f}" fill="#FFFFFF" '
                            f'stroke="{col_alt}" stroke-width="{sw_leg_strong:.2f}"/>'
                            f'<path data-primitive="detail_contour" d="{d_sail}" fill="{col_alt}" fill-opacity="0.42" stroke="{col_alt}" '
                            f'stroke-width="{sw_leg_strong:.2f}" stroke-linejoin="round"/>'
                        )
                    tx_end = cx_shared - scene.mm(1.8)

                lbl_parts.append(
                    f'<text data-text-purpose="label" x="{tx_end:.2f}" y="{cy + fs_row * 0.34:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs_row:.2f}" '
                    f'font-weight="500" fill="{col_alt}" text-anchor="end">{escape(alt_name)}</text>'
                )
                scene._text_records.append({'id': f'{id}:alt:{a_idx}', 'text': alt_name, 'pt': row_label_pt, 'weight': 500})

        lbl_parts.append('</g>')
        lx0 = section_header_x if section_header_x is not None else (reference_label_x if reference_label_x is not None else scene.mm(2.0))
        rx2 = condition_bounds[-1].x2 if condition_unit_labels else (label_column_x2 if label_column_x2 is not None else b0.x2)
        top_y = min(b0.y, hdr_y - fs_hdr) if (section_header or condition_unit_labels) else b0.y
        lnode = SceneNode(
            id=f'{id}--legend',
            kind='teaser_reversal_legend',
            bounds=BBox(lx0, top_y, max(1.0, rx2 - lx0), max(b0.h, b0.y2 - top_y)),
            markup='\n'.join(lbl_parts),
            layer=layer,
            semantic_ref=f'{id}:legend',
            obstacle=False,
        )
        nodes.append(scene.register_node(lnode))

    return nodes


# ---------------------------------------------------------------------------
# Process-diagram visual-verb primitives (v0.28.0)
# ---------------------------------------------------------------------------


def add_stacked_thumbnails(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    thumb_w: float,
    thumb_h: float,
    *,
    mode: str = 'stack',
    count: int = 3,
    offset_dx: float | None = None,
    offset_dy: float | None = None,
    gap: float | None = None,
    fill: str | None = None,
    stroke_color: str | None = None,
    inner_markups: Sequence[str] | None = None,
    labels: Sequence[str] | None = None,
    caption: str | None = None,
    font_pt: float = 7.6,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """Multiple samples as slightly offset stacked equal-ratio thumbnails, or long sequence with head/ellipsis/tail."""
    if mode not in ('stack', 'sequence'):
        raise ValueError(f'mode must be "stack" or "sequence", got {mode!r}')
    n = max(2, int(count))
    sw = scene.style.stroke('object_outline')
    st = stroke_color or scene.style.ink('primary')
    base_fill = fill or scene.style.role('data')['ghost']
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="stacked_thumbnails"{sem}>']
    sub_anchors: dict[str, Anchor] = {}

    if mode == 'stack':
        dx = offset_dx if offset_dx is not None else max(2.2, min(thumb_w * 0.14, scene.mm(1.8)))
        dy = offset_dy if offset_dy is not None else max(1.8, min(thumb_h * 0.14, scene.mm(1.5)))
        total_w = thumb_w + (n - 1) * dx
        total_h = thumb_h + (n - 1) * dy
        for k in range(n):
            # Back-to-front draw order: k=0 is furthest back (top-right), k=n-1 is front-most (bottom-left)
            fx = x + (n - 1 - k) * dx
            fy = y + k * dy
            layer_fill = '#FFFFFF' if k == n - 1 else lerp_hex(base_fill, '#FFFFFF', 0.25 * (n - 1 - k) / max(1, n - 1))
            parts.append(
                f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{thumb_w:.2f}" height="{thumb_h:.2f}" '
                f'fill="{layer_fill}" stroke="{st}" stroke-width="{sw:.2f}"/>'
            )
            if inner_markups and k < len(inner_markups) and inner_markups[k]:
                parts.append(f'<g transform="translate({fx:.2f},{fy:.2f})">{inner_markups[k]}</g>')
            fb = BBox(fx, fy, thumb_w, thumb_h)
            sub_anchors[f'frame:{k}'] = Anchor(id, f'frame:{k}', fb.center, 'center', fb.to_polygon(), semantic_ref)
        bounds = BBox(x, y, total_w, total_h)
    else:
        g = gap if gap is not None else max(2.5, scene.mm(1.4))
        ellipsis_w = max(thumb_w * 0.65, scene.mm(4.5))
        xs = [x, x + thumb_w + g, x + 2.0 * (thumb_w + g) + ellipsis_w]
        total_w = xs[-1] + thumb_w - x
        total_h = thumb_h
        for idx, fx in enumerate(xs):
            parts.append(
                f'<rect x="{fx:.2f}" y="{y:.2f}" width="{thumb_w:.2f}" height="{thumb_h:.2f}" '
                f'fill="{base_fill if idx < 2 else "#FFFFFF"}" stroke="{st}" stroke-width="{sw:.2f}"/>'
            )
            if inner_markups and idx < len(inner_markups) and inner_markups[idx]:
                parts.append(f'<g transform="translate({fx:.2f},{y:.2f})">{inner_markups[idx]}</g>')
            if labels and idx < len(labels) and labels[idx]:
                fs_l = scene.style.pt_to_units(max(6.5, font_pt - 0.4))
                parts.append(
                    f'<text x="{fx + thumb_w * 0.5:.2f}" y="{y + thumb_h * 0.5 + fs_l * 0.34:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs_l:.2f}" '
                    f'font-weight="500" fill="{st}" text-anchor="middle">{escape(labels[idx])}</text>'
                )
            fb = BBox(fx, y, thumb_w, thumb_h)
            sub_anchors[f'frame:{idx}'] = Anchor(id, f'frame:{idx}', fb.center, 'center', fb.to_polygon(), semantic_ref)
        ex_mid = x + 2.0 * thumb_w + g + 0.5 * (g + ellipsis_w)
        ey_mid = y + thumb_h * 0.5
        dot_r = max(1.0, scene.style.pt_to_units(1.05))
        for d_idx in (-1, 0, 1):
            parts.append(f'<circle cx="{ex_mid + d_idx * dot_r * 3.2:.2f}" cy="{ey_mid:.2f}" r="{dot_r:.2f}" fill="{st}"/>')
        bounds = BBox(x, y, total_w, total_h)

    if caption:
        fs_c = scene.style.pt_to_units(font_pt)
        cy_lbl = bounds.y2 + fs_c * 1.15
        parts.append(
            f'<text x="{bounds.center[0]:.2f}" y="{cy_lbl:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs_c:.2f}" '
            f'font-weight="500" fill="{scene.style.ink("primary")}" text-anchor="middle">{escape(caption)}</text>'
        )
        scene._text_records.append({'id': f'{id}:caption', 'text': caption, 'pt': font_pt, 'weight': 500})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='stacked_thumbnails',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_switch_gate(
    scene: Scene,
    id: str,
    cx: float,
    cy: float,
    *,
    width: float | None = None,
    height: float | None = None,
    closed: bool = False,
    control_side: str = 'top',
    stroke_color: str | None = None,
    control_color: str | None = None,
    label: str | None = None,
    font_pt: float = 7.6,
    semantic_ref: str | None = None,
    layer: int = 25,
) -> SceneNode:
    """Conditional control switch contact on a signal path with perpendicular side control entry."""
    w = width if width is not None else scene.mm(9.0)
    h = height if height is not None else scene.mm(5.4)
    st = stroke_color or scene.style.ink('flow', fallback='primary')
    ctrl_col = control_color or scene.style.role('control')['base']
    sw_flow = scene.style.stroke('primary_flow')
    sw_fine = scene.style.stroke('internal_grid')

    x0, x1 = cx - w * 0.5, cx + w * 0.5
    p_left = (x0 + w * 0.24, cy)
    p_right = (x1 - w * 0.24, cy)
    term_r = max(1.4, scene.style.pt_to_units(1.45))

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="switch_gate"{sem}>']
    # Lead stubs to left/right terminals
    parts.append(f'<line x1="{x0:.2f}" y1="{cy:.2f}" x2="{p_left[0] - term_r:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="{sw_flow:.2f}"/>')
    parts.append(f'<line x1="{p_right[0] + term_r:.2f}" y1="{cy:.2f}" x2="{x1:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="{sw_flow:.2f}"/>')
    # Switch blade (angled open or horizontal closed)
    if closed:
        parts.append(f'<line x1="{p_left[0] + term_r:.2f}" y1="{cy:.2f}" x2="{p_right[0] - term_r:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="{sw_flow:.2f}"/>')
    else:
        blade_lift = h * 0.42 if control_side == 'top' else -h * 0.42
        parts.append(
            f'<line x1="{p_left[0]:.2f}" y1="{cy:.2f}" x2="{p_right[0] - w * 0.04:.2f}" y2="{cy - blade_lift:.2f}" '
            f'stroke="{st}" stroke-width="{sw_flow:.2f}" stroke-linecap="round"/>'
        )
    # Contact terminals
    parts.append(f'<circle cx="{p_left[0]:.2f}" cy="{p_left[1]:.2f}" r="{term_r:.2f}" fill="#FFFFFF" stroke="{st}" stroke-width="{sw_flow:.2f}"/>')
    parts.append(f'<circle cx="{p_right[0]:.2f}" cy="{p_right[1]:.2f}" r="{term_r:.2f}" fill="#FFFFFF" stroke="{st}" stroke-width="{sw_flow:.2f}"/>')
    # Control linkage tick from top or bottom toward the switch blade midpoint
    ctrl_y = (cy - h * 0.5) if control_side == 'top' else (cy + h * 0.5)
    ctrl_mid_y = (cy - h * 0.18) if control_side == 'top' else (cy + h * 0.18)
    ctrl_dash = scene.style.line_pattern('control') or '1.4,1.8'
    parts.append(
        f'<line x1="{cx:.2f}" y1="{ctrl_y:.2f}" x2="{cx:.2f}" y2="{ctrl_mid_y:.2f}" '
        f'stroke="{ctrl_col}" stroke-width="{sw_fine:.2f}" stroke-dasharray="{ctrl_dash}"/>'
    )

    if label:
        fs_l = scene.style.pt_to_units(font_pt)
        ly = (cy + h * 0.5 + fs_l * 1.1) if control_side == 'top' else (cy - h * 0.5 - fs_l * 0.35)
        parts.append(
            f'<text x="{cx:.2f}" y="{ly:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs_l:.2f}" font-weight="500" fill="{scene.style.ink("primary")}" text-anchor="middle">{escape(label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:label', 'text': label, 'pt': font_pt, 'weight': 500})

    parts.append('</g>')
    bounds = BBox(x0, cy - h * 0.5, w, h)
    poly = bounds.to_polygon()
    sub_anchors = {
        'control': Anchor(id, 'control', (cx, ctrl_y), control_side, poly, semantic_ref),
        'control_top': Anchor(id, 'control_top', (cx, cy - h * 0.5), 'top', poly, semantic_ref),
        'control_bottom': Anchor(id, 'control_bottom', (cx, cy + h * 0.5), 'bottom', poly, semantic_ref),
    }
    node = SceneNode(
        id=id,
        kind='switch_gate',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_weighted_sum(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    n_branches: int = 3,
    branch_colors: Sequence[str] | None = None,
    weights: Sequence[str] | None = None,
    sum_fill: str = '#FFFFFF',
    stroke_color: str | None = None,
    label: str | None = None,
    font_pt: float = 7.6,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Explicit weighted-sum verb: short source vectors -> weight dots -> Sigma ring (distinct from concatenation)."""
    n = max(2, int(n_branches))
    st = stroke_color or scene.style.ink('primary')
    sw_fine = scene.style.stroke('internal_grid')
    sw_out = scene.style.stroke('object_outline')
    default_cols = [
        scene.style.role('data')['base'],
        scene.style.role('data')['token'],
        scene.style.role('interaction')['base'],
        scene.style.role('selection')['base'],
    ]
    cols = [branch_colors[k] if (branch_colors and k < len(branch_colors)) else default_cols[k % len(default_cols)] for k in range(n)]

    vec_w = w * 0.34
    vec_h = min(h / (n * 1.55), scene.mm(2.8))
    sigma_r = min(h * 0.24, w * 0.14, scene.mm(4.0))
    sigma_cx = x + w - sigma_r
    sigma_cy = y + h * 0.5
    dot_x = x + vec_w + (sigma_cx - sigma_r - (x + vec_w)) * 0.48
    dot_r = max(1.7, min(vec_h * 0.52, scene.style.pt_to_units(2.5)))

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="weighted_sum"{sem}>']
    sub_anchors: dict[str, Anchor] = {}
    poly = BBox(x, y, w, h).to_polygon()

    for k in range(n):
        cy_k = y + (k + 0.5) * (h / n)
        vy_k = cy_k - vec_h * 0.5
        col_k = cols[k]
        # Short source vector with 3 subtle cells
        parts.append(
            f'<rect x="{x:.2f}" y="{vy_k:.2f}" width="{vec_w:.2f}" height="{vec_h:.2f}" '
            f'fill="{col_k}" fill-opacity="0.88" stroke="{st}" stroke-width="{sw_fine:.2f}"/>'
        )
        for c_idx in (1, 2):
            gx = x + vec_w * (c_idx / 3.0)
            parts.append(
                f'<line x1="{gx:.2f}" y1="{vy_k:.2f}" x2="{gx:.2f}" y2="{vy_k + vec_h:.2f}" '
                f'stroke="#FFFFFF" stroke-opacity="0.78" stroke-width="{sw_fine:.2f}"/>'
            )
        # Line from vector -> weight dot -> Sigma ring boundary
        parts.append(
            f'<line x1="{x + vec_w:.2f}" y1="{cy_k:.2f}" x2="{dot_x - dot_r:.2f}" y2="{cy_k:.2f}" '
            f'stroke="{st}" stroke-width="{sw_fine:.2f}"/>'
        )
        dx_s, dy_s = sigma_cx - dot_x, sigma_cy - cy_k
        dist_s = max(1e-4, hypot(dx_s, dy_s))
        sx_end = sigma_cx - (dx_s / dist_s) * sigma_r
        sy_end = sigma_cy - (dy_s / dist_s) * sigma_r
        parts.append(
            f'<line x1="{dot_x + dot_r:.2f}" y1="{cy_k:.2f}" x2="{sx_end:.2f}" y2="{sy_end:.2f}" '
            f'stroke="{st}" stroke-width="{sw_fine:.2f}"/>'
        )
        # Weight node dot
        parts.append(
            f'<circle cx="{dot_x:.2f}" cy="{cy_k:.2f}" r="{dot_r:.2f}" '
            f'fill="{col_k}" stroke="{st}" stroke-width="{sw_fine:.2f}"/>'
        )
        if weights and k < len(weights) and weights[k]:
            fs_w = scene.style.pt_to_units(max(6.5, font_pt - 0.6))
            parts.append(
                f'<text x="{dot_x:.2f}" y="{cy_k - dot_r - 1.4:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_w:.2f}" '
                f'font-style="italic" font-weight="400" fill="{st}" text-anchor="middle">{escape(weights[k])}</text>'
            )
            scene._text_records.append({'id': f'{id}:w:{k}', 'text': weights[k], 'pt': max(6.5, font_pt - 0.6), 'weight': 400})
        sub_anchors[f'in:{k}'] = Anchor(id, f'in:{k}', (x, cy_k), 'left', poly, semantic_ref)
        sub_anchors[f'weight:{k}'] = Anchor(id, f'weight:{k}', (dot_x, cy_k), 'center', poly, semantic_ref)

    # Sigma summation circle
    parts.append(
        f'<circle cx="{sigma_cx:.2f}" cy="{sigma_cy:.2f}" r="{sigma_r:.2f}" '
        f'fill="{sum_fill}" stroke="{st}" stroke-width="{sw_out:.2f}"/>'
    )
    fs_sig = min(sigma_r * 1.45, scene.style.pt_to_units(9.5))
    parts.append(
        f'<text x="{sigma_cx:.2f}" y="{sigma_cy + fs_sig * 0.36:.2f}" '
        f'font-family="{escape(scene.style.font_family)}" font-size="{fs_sig:.2f}" '
        f'font-weight="600" fill="{st}" text-anchor="middle">&#x03A3;</text>'
    )
    if label:
        fs_l = scene.style.pt_to_units(font_pt)
        parts.append(
            f'<text x="{x + w * 0.5:.2f}" y="{y + h + fs_l * 1.15:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs_l:.2f}" '
            f'font-weight="500" fill="{st}" text-anchor="middle">{escape(label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:label', 'text': label, 'pt': font_pt, 'weight': 500})

    parts.append('</g>')
    sub_anchors['sum'] = Anchor(id, 'sum', (sigma_cx, sigma_cy), 'center', poly, semantic_ref)
    node = SceneNode(
        id=id,
        kind='weighted_sum',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_concat_vector(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    segment_colors: Sequence[str],
    segment_ratios: Sequence[float] | None = None,
    segment_labels: Sequence[str] | None = None,
    orientation: str = 'horizontal',
    stroke_color: str | None = None,
    label: str | None = None,
    font_pt: float = 7.4,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Explicit concatenation verb: distinct source color segments joined end-to-end into one contiguous vector."""
    k = len(segment_colors)
    if k < 2:
        raise ValueError('add_concat_vector requires at least 2 source segments')
    if orientation not in ('horizontal', 'vertical'):
        raise ValueError(f'orientation must be "horizontal" or "vertical", got {orientation!r}')
    ratios = list(segment_ratios) if segment_ratios is not None else [1.0] * k
    if len(ratios) != k or any(r <= 0 for r in ratios):
        raise ValueError('segment_ratios must match segment_colors with positive entries')
    tot = sum(ratios)
    norm = [r / tot for r in ratios]

    st = stroke_color or scene.style.ink('primary')
    sw_out = scene.style.stroke('object_outline')
    sw_div = scene.style.stroke('internal_grid')
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="concat_vector"{sem}>']
    sub_anchors: dict[str, Anchor] = {}
    fs_seg = scene.style.pt_to_units(max(6.5, font_pt - 0.3))

    cursor = 0.0
    for idx, (col, frac) in enumerate(zip(segment_colors, norm)):
        if orientation == 'horizontal':
            sx, sy = x + cursor * w, y
            sw_s, sh_s = frac * w, h
        else:
            sx, sy = x, y + cursor * h
            sw_s, sh_s = w, frac * h
        parts.append(f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{sw_s:.2f}" height="{sh_s:.2f}" fill="{col}" stroke="none"/>')
        if idx > 0:
            if orientation == 'horizontal':
                parts.append(f'<line x1="{sx:.2f}" y1="{y:.2f}" x2="{sx:.2f}" y2="{y + h:.2f}" stroke="#FFFFFF" stroke-width="{sw_div * 1.4:.2f}"/>')
            else:
                parts.append(f'<line x1="{x:.2f}" y1="{sy:.2f}" x2="{x + w:.2f}" y2="{sy:.2f}" stroke="#FFFFFF" stroke-width="{sw_div * 1.4:.2f}"/>')
        if segment_labels and idx < len(segment_labels) and segment_labels[idx]:
            ink_s = auto_contrast_ink(col, dark=scene.style.ink('primary'), light='#FFFFFF')
            parts.append(
                f'<text x="{sx + sw_s * 0.5:.2f}" y="{sy + sh_s * 0.5 + fs_seg * 0.34:.2f}" '
                f'font-family="{escape(scene.style.font_family)}" font-size="{fs_seg:.2f}" '
                f'font-weight="500" fill="{ink_s}" text-anchor="middle">{escape(segment_labels[idx])}</text>'
            )
            scene._text_records.append({'id': f'{id}:seg:{idx}', 'text': segment_labels[idx], 'pt': max(6.5, font_pt - 0.3), 'weight': 500})
        sb = BBox(sx, sy, sw_s, sh_s)
        sub_anchors[f'seg:{idx}'] = Anchor(id, f'seg:{idx}', sb.center, 'center', sb.to_polygon(), semantic_ref)
        cursor += frac

    parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="none" stroke="{st}" stroke-width="{sw_out:.2f}"/>')
    if label:
        fs_l = scene.style.pt_to_units(font_pt)
        parts.append(
            f'<text x="{x + w * 0.5:.2f}" y="{y + h + fs_l * 1.15:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs_l:.2f}" '
            f'font-weight="500" fill="{st}" text-anchor="middle">{escape(label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:label', 'text': label, 'pt': font_pt, 'weight': 500})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='concat_vector',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_ranked_selection(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    mode: str = 'candidate_row',
    scores: Sequence[float] | None = None,
    n_candidates: int = 5,
    selected_indices: Sequence[int] = (1,),
    candidate_labels: Sequence[str] | None = None,
    label: str | None = None,
    font_pt: float = 7.4,
    semantic_ref: str | None = None,
    layer: int = 22,
) -> SceneNode:
    """Sorting (monotonically varying short bars) or filtering (candidate array with only selected items highlighted)."""
    if mode not in ('ranked_bars', 'candidate_row'):
        raise ValueError(f'mode must be "ranked_bars" or "candidate_row", got {mode!r}')
    st = scene.style.ink('primary')
    sw_out = scene.style.stroke('object_outline')
    sw_fine = scene.style.stroke('internal_grid')
    sel_col = scene.style.role('selection')['base']
    sel_fill = scene.style.role('selection')['fill']
    base_col = scene.style.role('data')['base']
    muted_fill = scene.style.ink('zone_neutral', fallback='grid')
    sel_set = set(selected_indices)

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="ranked_selection"{sem}>']
    sub_anchors: dict[str, Anchor] = {}

    if mode == 'ranked_bars':
        vals = list(scores) if scores is not None else [1.0 - 0.16 * i for i in range(max(3, int(n_candidates)))]
        n = len(vals)
        vmax = max(max(vals), 1e-6)
        gap = max(1.6, w * 0.05)
        bw = (w - gap * (n - 1)) / n
        base_y = y + h
        parts.append(f'<line x1="{x:.2f}" y1="{base_y:.2f}" x2="{x + w:.2f}" y2="{base_y:.2f}" stroke="{st}" stroke-width="{sw_fine:.2f}"/>')
        for idx, val in enumerate(vals):
            bh = max(2.0, (max(0.0, float(val)) / vmax) * (h - 1.5))
            bx = x + idx * (bw + gap)
            by = base_y - bh
            is_sel = idx in sel_set
            fill_c = sel_col if is_sel else base_col
            parts.append(
                f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
                f'fill="{fill_c}" fill-opacity="{0.95 if is_sel else 0.72}" '
                f'stroke="{st if is_sel else "none"}" stroke-width="{sw_fine if is_sel else 0:.2f}"/>'
            )
            bb = BBox(bx, by, bw, bh)
            sub_anchors[f'cand:{idx}'] = Anchor(id, f'cand:{idx}', bb.center, 'top', bb.to_polygon(), semantic_ref)
            if is_sel and 'selected' not in sub_anchors:
                sub_anchors['selected'] = Anchor(id, 'selected', (bx + bw * 0.5, by), 'top', bb.to_polygon(), semantic_ref)
    else:
        n = max(2, len(candidate_labels) if candidate_labels else int(n_candidates))
        gap = max(1.8, w * 0.04)
        cw = (w - gap * (n - 1)) / n
        fs_c = scene.style.pt_to_units(max(6.5, font_pt - 0.4))
        for idx in range(n):
            cx0 = x + idx * (cw + gap)
            is_sel = idx in sel_set
            fill_c = sel_fill if is_sel else muted_fill
            stroke_c = sel_col if is_sel else scene.style.ink('muted')
            sw_c = sw_out * 1.15 if is_sel else sw_fine
            parts.append(
                f'<rect x="{cx0:.2f}" y="{y:.2f}" width="{cw:.2f}" height="{h:.2f}" '
                f'fill="{fill_c}" stroke="{stroke_c}" stroke-width="{sw_c:.2f}"/>'
            )
            if is_sel:
                # Top accent bar inside selected candidate for grayscale redundancy
                bar_h = max(1.6, h * 0.18)
                parts.append(f'<rect x="{cx0:.2f}" y="{y:.2f}" width="{cw:.2f}" height="{bar_h:.2f}" fill="{sel_col}" stroke="none"/>')
            if candidate_labels and idx < len(candidate_labels) and candidate_labels[idx]:
                parts.append(
                    f'<text x="{cx0 + cw * 0.5:.2f}" y="{y + h * 0.56 + fs_c * 0.30:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs_c:.2f}" '
                    f'font-weight="{600 if is_sel else 400}" fill="{st}" text-anchor="middle">{escape(candidate_labels[idx])}</text>'
                )
                scene._text_records.append({'id': f'{id}:cand:{idx}', 'text': candidate_labels[idx], 'pt': max(6.5, font_pt - 0.4), 'weight': 600 if is_sel else 400})
            cb = BBox(cx0, y, cw, h)
            sub_anchors[f'cand:{idx}'] = Anchor(id, f'cand:{idx}', cb.center, 'bottom', cb.to_polygon(), semantic_ref)
            if is_sel and 'selected' not in sub_anchors:
                sub_anchors['selected'] = Anchor(id, 'selected', (cx0 + cw * 0.5, y + h), 'bottom', cb.to_polygon(), semantic_ref)

    if label:
        fs_l = scene.style.pt_to_units(font_pt)
        parts.append(
            f'<text x="{x + w * 0.5:.2f}" y="{y + h + fs_l * 1.15:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs_l:.2f}" '
            f'font-weight="500" fill="{st}" text-anchor="middle">{escape(label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:label', 'text': label, 'pt': font_pt, 'weight': 500})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='ranked_selection',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_timeline_bar(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    n_slots: int = 12,
    active_range: tuple[int, int] = (4, 8),
    focus_index: int = 6,
    tick_labels: dict[int, str] | None = None,
    title: str | None = None,
    font_pt: float = 7.2,
    semantic_ref: str | None = None,
    layer: int = 15,
) -> SceneNode:
    """Narrow top temporal-scale strip: past/future pale gray, active span light blue, focused slot deep blue."""
    n = max(3, int(n_slots))
    a0, a1 = active_range
    cw = w / n
    st = scene.style.ink('primary')
    sw_grid = scene.style.stroke('internal_grid')
    past_fill = scene.style.ink('zone_neutral', fallback='grid')
    active_fill = scene.style.role('data')['fill']
    focus_fill = scene.style.role('data')['base']

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="timeline_bar"{sem}>']
    sub_anchors: dict[str, Anchor] = {}

    for idx in range(n):
        sx = x + idx * cw
        if idx == focus_index:
            fcol = focus_fill
        elif a0 <= idx < a1:
            fcol = active_fill
        else:
            fcol = past_fill
        parts.append(f'<rect x="{sx:.2f}" y="{y:.2f}" width="{cw:.2f}" height="{h:.2f}" fill="{fcol}" stroke="none"/>')
        if idx > 0:
            parts.append(f'<line x1="{sx:.2f}" y1="{y:.2f}" x2="{sx:.2f}" y2="{y + h:.2f}" stroke="#FFFFFF" stroke-width="{sw_grid:.2f}"/>')
        sb = BBox(sx, y, cw, h)
        sub_anchors[f'slot:{idx}'] = Anchor(id, f'slot:{idx}', (sx + cw * 0.5, y + h), 'bottom', sb.to_polygon(), semantic_ref)

    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'fill="none" stroke="{scene.style.ink("muted")}" stroke-width="{sw_grid:.2f}"/>'
    )
    if 0 <= focus_index < n:
        sub_anchors['focus'] = sub_anchors[f'slot:{focus_index}']
    fs = scene.style.pt_to_units(font_pt)
    if title:
        parts.append(
            f'<text x="{x - scene.mm(1.5):.2f}" y="{y + h * 0.5 + fs * 0.34:.2f}" '
            f'font-family="{escape(scene.style.font_family)}" font-size="{fs:.2f}" '
            f'font-weight="600" fill="{st}" text-anchor="end">{escape(title)}</text>'
        )
        scene._text_records.append({'id': f'{id}:title', 'text': title, 'pt': font_pt, 'weight': 600})
    if tick_labels:
        for idx, tlab in tick_labels.items():
            if 0 <= idx < n:
                tx = x + (idx + 0.5) * cw
                parts.append(
                    f'<text x="{tx:.2f}" y="{y - 2.0:.2f}" '
                    f'font-family="{escape(scene.style.font_family)}" font-size="{fs:.2f}" '
                    f'font-weight="400" fill="{scene.style.ink("secondary")}" text-anchor="middle">{escape(tlab)}</text>'
                )
                scene._text_records.append({'id': f'{id}:tick:{idx}', 'text': tlab, 'pt': font_pt, 'weight': 400})

    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='timeline_bar',
        bounds=BBox(x, y, w, h),
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)


def add_paired_timeseries(
    scene: Scene,
    id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    top_series: Sequence[float],
    bottom_series: Sequence[float],
    window_range: tuple[float, float] = (0.32, 0.62),
    top_label: str = 'Input',
    bottom_label: str = 'Output',
    axis_label: str | None = 'Time',
    window_color: str | None = None,
    top_color: str | None = None,
    bottom_color: str | None = None,
    font_pt: float = 7.4,
    semantic_ref: str | None = None,
    layer: int = 20,
) -> SceneNode:
    """Shared-time-axis 1D sequence continuity: framed input window on top, color-matched result segment on bottom."""
    if len(top_series) < 2 or len(bottom_series) < 2:
        raise ValueError('add_paired_timeseries requires >= 2 samples per curve')
    t0, t1 = max(0.0, min(1.0, window_range[0])), max(0.0, min(1.0, window_range[1]))
    if t1 <= t0:
        raise ValueError('window_range must satisfy t0 < t1')

    st = scene.style.ink('primary')
    sw_fine = scene.style.stroke('internal_grid')
    sw_curve = scene.style.stroke('primary_flow')
    win_col = window_color or scene.style.role('selection')['base']
    win_tint = scene.style.role('selection')['fill']
    c_top = top_color or scene.style.role('data')['base']
    c_bot = bottom_color or scene.style.role('interaction')['dark']

    gap_y = max(h * 0.16, scene.mm(2.5))
    track_h = (h - gap_y) * 0.5
    top_y = y
    bot_y = y + track_h + gap_y

    def _series_points(vals: Sequence[float], ty: float, th: float) -> list[Point]:
        lo, hi = min(vals), max(vals)
        span = max(1e-9, hi - lo)
        pad = th * 0.14
        usable = th - 2.0 * pad
        pts: list[Point] = []
        m = len(vals)
        for i, v in enumerate(vals):
            px = x + (i / (m - 1)) * w
            py = ty + th - pad - ((float(v) - lo) / span) * usable
            pts.append((px, py))
        return pts

    top_pts = _series_points(top_series, top_y, track_h)
    bot_pts = _series_points(bottom_series, bot_y, track_h)
    wx0, wx1 = x + t0 * w, x + t1 * w

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [f'<g data-id="{escape(id)}" data-primitive="paired_timeseries" data-visual-purpose="phenomenon"{sem}>']

    # Subtle vertical correspondence guides tying input window to bottom highlighted segment
    parts.append(
        f'<line x1="{wx0:.2f}" y1="{top_y + track_h:.2f}" x2="{wx0:.2f}" y2="{bot_y:.2f}" '
        f'stroke="{win_col}" stroke-width="{sw_fine:.2f}" stroke-dasharray="2.0,1.8"/>'
    )
    parts.append(
        f'<line x1="{wx1:.2f}" y1="{top_y + track_h:.2f}" x2="{wx1:.2f}" y2="{bot_y:.2f}" '
        f'stroke="{win_col}" stroke-width="{sw_fine:.2f}" stroke-dasharray="2.0,1.8"/>'
    )

    # Top track: light baseline + curve + framed input window
    parts.append(f'<line x1="{x:.2f}" y1="{top_y + track_h:.2f}" x2="{x + w:.2f}" y2="{top_y + track_h:.2f}" stroke="{scene.style.ink("grid")}" stroke-width="{sw_fine:.2f}"/>')
    parts.append(f'<rect x="{wx0:.2f}" y="{top_y:.2f}" width="{wx1 - wx0:.2f}" height="{track_h:.2f}" fill="{win_tint}" stroke="{win_col}" stroke-width="{sw_fine * 1.4:.2f}"/>')
    d_top = 'M ' + ' L '.join(f'{px:.2f},{py:.2f}' for px, py in top_pts)
    parts.append(f'<path d="{d_top}" fill="none" stroke="{c_top}" stroke-width="{sw_curve:.2f}" stroke-linejoin="round"/>')

    # Bottom track: shared time baseline + muted context curve + highlighted segment in matching window color
    parts.append(f'<line x1="{x:.2f}" y1="{bot_y + track_h:.2f}" x2="{x + w:.2f}" y2="{bot_y + track_h:.2f}" stroke="{st}" stroke-width="{sw_fine:.2f}"/>')
    parts.append(f'<rect x="{wx0:.2f}" y="{bot_y:.2f}" width="{wx1 - wx0:.2f}" height="{track_h:.2f}" fill="{win_tint}" stroke="none"/>')
    d_bot = 'M ' + ' L '.join(f'{px:.2f},{py:.2f}' for px, py in bot_pts)
    parts.append(f'<path d="{d_bot}" fill="none" stroke="{c_bot}" stroke-opacity="0.45" stroke-width="{sw_curve * 0.85:.2f}" stroke-linejoin="round"/>')
    seg_pts = [pt for pt in bot_pts if wx0 - 1e-3 <= pt[0] <= wx1 + 1e-3]
    if len(seg_pts) >= 2:
        d_seg = 'M ' + ' L '.join(f'{px:.2f},{py:.2f}' for px, py in seg_pts)
        parts.append(f'<path d="{d_seg}" fill="none" stroke="{win_col}" stroke-width="{sw_curve * 1.35:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')

    fs = scene.style.pt_to_units(font_pt)
    if top_label:
        parts.append(
            f'<text x="{x:.2f}" y="{top_y - 2.0:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs:.2f}" font-weight="500" fill="{st}" text-anchor="start">{escape(top_label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:top_lbl', 'text': top_label, 'pt': font_pt, 'weight': 500})
    if bottom_label:
        parts.append(
            f'<text x="{x:.2f}" y="{bot_y - 2.0:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs:.2f}" font-weight="500" fill="{st}" text-anchor="start">{escape(bottom_label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:bot_lbl', 'text': bottom_label, 'pt': font_pt, 'weight': 500})
    if axis_label:
        parts.append(
            f'<text x="{x + w:.2f}" y="{bot_y + track_h + fs * 1.05:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs * 0.92:.2f}" font-weight="400" fill="{scene.style.ink("secondary")}" text-anchor="end">{escape(axis_label)}</text>'
        )
        scene._text_records.append({'id': f'{id}:axis', 'text': axis_label, 'pt': font_pt * 0.92, 'weight': 400})

    parts.append('</g>')
    bounds = BBox(x, y, w, h)
    poly = bounds.to_polygon()
    sub_anchors = {
        'window_top': Anchor(id, 'window_top', ((wx0 + wx1) * 0.5, top_y), 'top', poly, semantic_ref),
        'window_right': Anchor(id, 'window_right', (wx1, top_y + track_h * 0.5), 'right', poly, semantic_ref),
        'result_bottom': Anchor(id, 'result_bottom', ((wx0 + wx1) * 0.5, bot_y + track_h), 'bottom', poly, semantic_ref),
        'result_right': Anchor(id, 'result_right', (wx1, bot_y + track_h * 0.5), 'right', poly, semantic_ref),
    }
    node = SceneNode(
        id=id,
        kind='paired_timeseries',
        bounds=bounds,
        markup='\n'.join(parts),
        layer=layer,
        sub_anchors=sub_anchors,
        semantic_ref=semantic_ref,
    )
    return scene.register_node(node)


def add_zoom_inset(
    scene: Scene,
    id: str,
    source_box: BBox,
    target_box: BBox,
    *,
    stroke_color: str | None = None,
    dashed_leaders: bool = False,
    semantic_ref: str | None = None,
    layer: int = 24,
) -> SceneNode:
    """Fine source frame with crisp straight leader lines connecting directly to an enlarged detail frame."""
    st = stroke_color or scene.style.ink('primary')
    sw = scene.style.stroke('callout')
    dash = ' stroke-dasharray="2.4,1.8"' if dashed_leaders else ''

    # Pick natural straight-leader corner pair from relative position of target_box vs source_box
    dx = target_box.center[0] - source_box.center[0]
    dy = target_box.center[1] - source_box.center[1]
    if abs(dx) >= abs(dy):
        if dx >= 0:
            p1, q1 = (source_box.x2, source_box.y), (target_box.x, target_box.y)
            p2, q2 = (source_box.x2, source_box.y2), (target_box.x, target_box.y2)
        else:
            p1, q1 = (source_box.x, source_box.y), (target_box.x2, target_box.y)
            p2, q2 = (source_box.x, source_box.y2), (target_box.x2, target_box.y2)
    else:
        if dy >= 0:
            p1, q1 = (source_box.x, source_box.y2), (target_box.x, target_box.y)
            p2, q2 = (source_box.x2, source_box.y2), (target_box.x2, target_box.y)
        else:
            p1, q1 = (source_box.x, source_box.y), (target_box.x, target_box.y2)
            p2, q2 = (source_box.x2, source_box.y), (target_box.x2, target_box.y2)

    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [
        f'<g data-id="{escape(id)}" data-primitive="zoom_inset" data-connection-role="callout"{sem}>',
        f'<rect x="{source_box.x:.2f}" y="{source_box.y:.2f}" width="{source_box.w:.2f}" height="{source_box.h:.2f}" fill="none" stroke="{st}" stroke-width="{sw * 1.35:.2f}"/>',
        f'<line data-primitive="zoom_inset" x1="{p1[0]:.2f}" y1="{p1[1]:.2f}" x2="{q1[0]:.2f}" y2="{q1[1]:.2f}" stroke="{st}" stroke-width="{sw:.2f}"{dash}/>',
        f'<line data-primitive="zoom_inset" x1="{p2[0]:.2f}" y1="{p2[1]:.2f}" x2="{q2[0]:.2f}" y2="{q2[1]:.2f}" stroke="{st}" stroke-width="{sw:.2f}"{dash}/>',
        f'<rect x="{target_box.x:.2f}" y="{target_box.y:.2f}" width="{target_box.w:.2f}" height="{target_box.h:.2f}" fill="none" stroke="{st}" stroke-width="{sw * 1.35:.2f}"/>',
        '</g>',
    ]
    min_x = min(source_box.x, target_box.x)
    min_y = min(source_box.y, target_box.y)
    max_x = max(source_box.x2, target_box.x2)
    max_y = max(source_box.y2, target_box.y2)
    node = SceneNode(
        id=id,
        kind='zoom_inset',
        bounds=BBox(min_x, min_y, max_x - min_x, max_y - min_y),
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)


def add_auxiliary_divider(
    scene: Scene,
    id: str,
    x: float,
    y0: float,
    y1: float,
    *,
    header: str | None = None,
    header_dx: float | None = None,
    stroke_color: str | None = None,
    font_pt: float | None = None,
    semantic_ref: str | None = None,
    layer: int = 12,
) -> SceneNode:
    """Fine gray dashed vertical divider separating the ~80% main process from a ~20% right-hand auxiliary zone."""
    st = stroke_color or scene.style.ink('muted')
    sw = scene.style.stroke('internal_grid')
    dash = scene.style.line_pattern('auxiliary_divider') or '3.0,2.4'
    sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
    parts = [
        f'<g data-id="{escape(id)}" data-primitive="auxiliary_divider"{sem}>',
        f'<line data-grid-line="true" x1="{x:.2f}" y1="{y0:.2f}" x2="{x:.2f}" y2="{y1:.2f}" '
        f'stroke="{st}" stroke-width="{sw:.2f}" stroke-dasharray="{dash}"/>',
    ]
    if header:
        fs_h, w_h, pt_h = scene.style.font_role('subfigure_heading')
        if font_pt is not None:
            fs_h = scene.style.pt_to_units(font_pt)
            pt_h = float(font_pt)
        hx = x + (header_dx if header_dx is not None else scene.mm(2.8))
        parts.append(
            f'<text x="{hx:.2f}" y="{y0 + fs_h * 0.95:.2f}" font-family="{escape(scene.style.font_family)}" '
            f'font-size="{fs_h:.2f}" font-weight="{w_h}" fill="{scene.style.ink("primary")}" text-anchor="start">{escape(header)}</text>'
        )
        scene._text_records.append({'id': f'{id}:header', 'text': header, 'pt': pt_h, 'weight': w_h})
    parts.append('</g>')
    node = SceneNode(
        id=id,
        kind='auxiliary_divider',
        bounds=BBox(x - 1.0, y0, 2.0, max(1.0, y1 - y0)),
        markup='\n'.join(parts),
        layer=layer,
        semantic_ref=semantic_ref,
        obstacle=False,
    )
    return scene.register_node(node)
