"""Programmable publication Scene Graph with Closed-Port Contract, occlusion audit, and dual SVG/Workbench export."""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
import json
from math import hypot
from pathlib import Path
import sys
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from math_bridge import MathBridge, MathGlyphMetrics
from .geometry import Anchor, BBox, Point, Polygon, segment_penetrates_polygon, snap_to_outline
from .styles import PaperStyle
from .visibility import OccluderSurface, measure_occlusion

ALLOWED_CONNECTION_ROLES = {
    'flow',
    'interaction',
    'control',
    'bypass',
    'correspondence',
    'callout',
    'feedback',
    'annotation',
}

ALLOWED_RELATION_ENCODINGS = {
    'direct-arrow',
    'shared-surface',
    'scope-membership',
    'aligned-correspondence',
    'indexed-selection',
    'equation-operand',
    'equation-result',
    'paired-port',
    'architectural-bypass',
}


@dataclass
class RelationBinding:
    ref: str
    source_id: str
    target_id: str
    encoding: str
    source_anchor: str = 'center'
    target_anchor: str = 'center'
    axis: str | None = None
    tolerance: float = 18.0
    evidence: str | None = None


@dataclass
class SceneNode:
    id: str
    kind: str
    bounds: BBox
    markup: str
    layer: int = 20
    outline: Polygon | None = None
    anchors: dict[str, Anchor] = field(default_factory=dict)
    sub_anchors: dict[str, Anchor] = field(default_factory=dict)
    semantic_ref: str | None = None
    obstacle: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        poly = self.outline or self.bounds.to_polygon()
        self.outline = poly
        b = self.bounds
        cx, cy = b.center
        defaults = {
            'center': ((cx, cy), 'center'),
            'top': ((cx, b.y), 'top'),
            'bottom': ((cx, b.y2), 'bottom'),
            'left': ((b.x, cy), 'left'),
            'right': ((b.x2, cy), 'right'),
            'top_left': ((b.x, b.y), 'top'),
            'top_right': ((b.x2, b.y), 'top'),
            'bottom_left': ((b.x, b.y2), 'bottom'),
            'bottom_right': ((b.x2, b.y2), 'bottom'),
        }
        for name, (pt, side) in defaults.items():
            if name not in self.anchors:
                self.anchors[name] = Anchor(
                    node_id=self.id,
                    name=name,
                    point=pt,
                    side=side,
                    outline=poly,
                    semantic_ref=self.semantic_ref,
                )

    def anchor(self, name: str = 'center', dx: float = 0.0, dy: float = 0.0) -> Anchor:
        if name in self.sub_anchors:
            base = self.sub_anchors[name]
        elif name in self.anchors:
            base = self.anchors[name]
        else:
            raise KeyError(f'Node {self.id!r} has no anchor {name!r}')
        return base.shifted(dx, dy) if (dx or dy) else base


@dataclass
class ConnectionRecord:
    id: str
    source: Anchor
    target: Anchor
    points: list[Point]
    role: str
    color: str
    width: float
    dashed: str | None = None
    arrow: bool = True
    arrow_style: str | None = None
    junction_start: bool = False
    semantic_ref: str | None = None
    layer: int = 30
    allow_traverse: set[str] = field(default_factory=set)


class Scene:
    """Authoritative scene container holding physical geometry, ports, math glyphs, and diagnostics."""

    def __init__(
        self,
        width_mm: float = 177.0,
        height_mm: float = 74.0,
        canvas_width: float = 960.0,
        title: str = 'Research Figure',
        style_path: Path | str | None = None,
        preset: str | None = None,
    ):
        if width_mm <= 0 or height_mm <= 0 or canvas_width <= 0:
            raise ValueError('Physical dimensions and canvas_width must be positive')
        self.width_mm = float(width_mm)
        self.height_mm = float(height_mm)
        self.canvas_width = float(canvas_width)
        self.canvas_height = round(self.canvas_width * (self.height_mm / self.width_mm), 2)
        self.title = title
        self.style = PaperStyle(
            width_mm=self.width_mm,
            canvas_width=self.canvas_width,
            style_path=style_path,
            preset=preset,
        )
        self.math = MathBridge(width_mm=self.width_mm, canvas_width=self.canvas_width)
        self.defs: list[str] = []
        self.nodes: dict[str, SceneNode] = {}
        self._node_order: list[str] = []
        self.connections: list[ConnectionRecord] = []
        self.surfaces: list[OccluderSurface] = []
        self.port_producers: dict[str, list[tuple[str, str]]] = {}
        self.port_consumers: dict[str, list[tuple[str, str]]] = {}
        self.relation_bindings: list[RelationBinding] = []
        self.required_relations: set[str] = set()
        self._text_records: list[dict[str, Any]] = []
        self._conn_seq = 0

    def mm(self, mm_val: float) -> float:
        """Convert physical millimeters on paper into SVG viewBox canvas units."""
        return float(mm_val) * (self.canvas_width / self.width_mm)

    def require_relations(self, relation_refs: set[str] | list[str]) -> None:
        """Register scientific/causal relation IDs that MUST appear in bound connections, relation bindings, or closed ports."""
        self.required_relations.update(str(r) for r in relation_refs if r)

    def bind_relation(
        self,
        ref: str,
        source: SceneNode | Anchor | str,
        target: SceneNode | Anchor | str,
        encoding: str,
        axis: str | None = None,
        tolerance: float = 18.0,
        evidence: str | None = None,
    ) -> RelationBinding:
        """Bind a verifiable scientific dependency carried by geometry (sleeve, alignment, equation, socket) rather than extra wires."""
        if not ref:
            raise ValueError('bind_relation requires a non-empty relation ref')
        if encoding not in ALLOWED_RELATION_ENCODINGS:
            raise ValueError(f'Relation encoding {encoding!r} must be in {sorted(ALLOWED_RELATION_ENCODINGS)}')

        def _unpack(endpoint: SceneNode | Anchor | str) -> tuple[str, str]:
            if isinstance(endpoint, SceneNode):
                return endpoint.id, 'center'
            if isinstance(endpoint, Anchor):
                return endpoint.node_id, endpoint.name
            return str(endpoint), 'center'

        sid, sanc = _unpack(source)
        tid, tanc = _unpack(target)
        rec = RelationBinding(
            ref=ref,
            source_id=sid,
            target_id=tid,
            encoding=encoding,
            source_anchor=sanc,
            target_anchor=tanc,
            axis=axis,
            tolerance=float(tolerance),
            evidence=evidence,
        )
        self.relation_bindings.append(rec)
        return rec

    def add_def(self, svg_def_markup: str) -> None:
        self.defs.append(svg_def_markup)

    def register_node(self, node: SceneNode) -> SceneNode:
        if node.id in self.nodes:
            raise ValueError(f'Duplicate node ID in scene: {node.id}')
        self.nodes[node.id] = node
        self._node_order.append(node.id)
        return node

    def register_surface(
        self,
        target_id: str,
        polygon: Polygon,
        z_index: int = 20,
        opaque: bool = True,
        critical: bool = False,
        max_occlusion: float = 0.15,
    ) -> None:
        self.surfaces.append(
            OccluderSurface(
                target_id=target_id,
                polygon=polygon,
                z_index=z_index,
                opaque=opaque,
                critical=critical,
                max_occlusion=max_occlusion,
            )
        )

    def emit_port(self, port_key: str, node_id: str, semantic_ref: str) -> None:
        if not port_key or not semantic_ref:
            raise ValueError('Closed-Port Contract requires non-empty port_key and semantic_ref')
        self.port_producers.setdefault(port_key, []).append((node_id, semantic_ref))

    def consume_port(self, port_key: str, node_id: str, semantic_ref: str) -> None:
        if not port_key or not semantic_ref:
            raise ValueError('Closed-Port Contract requires non-empty port_key and semantic_ref')
        self.port_consumers.setdefault(port_key, []).append((node_id, semantic_ref))

    def measure_math(
        self,
        tex: str,
        role: str = 'math_primary',
        font_pt: float | None = None,
        color: str | None = None,
        display: bool = False,
        math_role: str = 'inline_symbol',
    ) -> MathGlyphMetrics:
        pt = font_pt if font_pt is not None else self.style.data['typography']['roles'][role]['pt']
        ink = color or self.style.ink('primary')
        return self.math.get(tex, font_pt=pt, color=ink, display=display, role=math_role)

    def add_math(
        self,
        id: str,
        tex: str,
        x: float,
        y: float,
        anchor: str = 'start',
        valign: str = 'baseline',
        role: str = 'math_primary',
        font_pt: float | None = None,
        color: str | None = None,
        display: bool = False,
        math_role: str = 'inline_symbol',
        semantic_ref: str | None = None,
        layer: int = 40,
        critical_visibility: bool = False,
    ) -> SceneNode:
        glyph = self.measure_math(tex, role=role, font_pt=font_pt, color=color, display=display, math_role=math_role)
        placed, (bx, by, bw, bh) = glyph.place(x, y, anchor=anchor, valign=valign, semantic_ref=semantic_ref)
        bounds = BBox(bx, by, bw, bh)
        node = SceneNode(
            id=id,
            kind='math',
            bounds=bounds,
            markup=f'<g data-id="{escape(id)}" data-math-role="{escape(math_role)}">{placed}</g>',
            layer=layer,
            semantic_ref=semantic_ref,
            obstacle=False,
            metadata={'tex': tex, 'font_pt': glyph.font_pt, 'color': glyph.color, 'math_role': math_role, 'display': display},
        )
        if critical_visibility:
            self.register_surface(id, bounds.to_polygon(), z_index=layer, opaque=False, critical=True, max_occlusion=0.0)
        return self.register_node(node)

    def add_text(
        self,
        id: str,
        text: str,
        x: float,
        y: float,
        role: str = 'module_label',
        font_pt: float | None = None,
        weight: int | None = None,
        color: str | None = None,
        anchor: str = 'middle',
        italic: bool = False,
        semantic_ref: str | None = None,
        layer: int = 40,
    ) -> SceneNode:
        fs_units, default_w, default_pt = self.style.font_role(role)
        if font_pt is not None:
            fs_units = self.style.pt_to_units(font_pt)
            actual_pt = float(font_pt)
        else:
            actual_pt = default_pt
        actual_weight = weight if weight is not None else default_w
        fill = color or self.style.ink('primary')
        est_w = max(fs_units * 0.6, len(text) * fs_units * 0.54)
        est_h = fs_units * 1.18
        if anchor == 'middle':
            bx = x - est_w * 0.5
        elif anchor == 'end':
            bx = x - est_w
        else:
            bx = x
        by = y - fs_units * 0.84
        style_attr = ' font-style="italic"' if italic else ''
        sem_attr = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
        markup = (
            f'<text data-id="{escape(id)}"{sem_attr} x="{x:.2f}" y="{y:.2f}" '
            f'font-family="{escape(self.style.font_family)}" font-size="{fs_units:.2f}" '
            f'font-weight="{actual_weight}"{style_attr} fill="{fill}" text-anchor="{anchor}">'
            f'{escape(text)}</text>'
        )
        self._text_records.append({'id': id, 'text': text, 'pt': actual_pt, 'weight': actual_weight})
        node = SceneNode(
            id=id,
            kind='text',
            bounds=BBox(bx, by, est_w, est_h),
            markup=markup,
            layer=layer,
            semantic_ref=semantic_ref,
            obstacle=False,
            metadata={'text': text, 'font_pt': actual_pt, 'weight': actual_weight, 'anchor': anchor},
        )
        return self.register_node(node)

    def add_junction_dot(
        self,
        id: str,
        cx: float,
        cy: float,
        radius_pt: float = 1.65,
        color: str | None = None,
        semantic_ref: str | None = None,
        layer: int = 32,
    ) -> SceneNode:
        """Place a solid branch-junction dot for shared-input forks (non-connecting crossings stay dot-free)."""
        r = max(1.4, self.style.pt_to_units(radius_pt))
        fill = color or self.style.ink('flow', fallback='primary')
        sem = f' data-semantic-ref="{escape(semantic_ref)}"' if semantic_ref else ''
        markup = (
            f'<g data-id="{escape(id)}" data-primitive="junction_dot"{sem}>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="none"/>'
            f'</g>'
        )
        node = SceneNode(
            id=id,
            kind='junction_dot',
            bounds=BBox(cx - r, cy - r, 2.0 * r, 2.0 * r),
            markup=markup,
            layer=layer,
            semantic_ref=semantic_ref,
            obstacle=False,
            metadata={'cx': cx, 'cy': cy, 'r': r},
        )
        return self.register_node(node)

    def connect(
        self,
        source: Anchor,
        target: Anchor,
        id: str | None = None,
        role: str = 'flow',
        via: list[Point] | None = None,
        color: str | None = None,
        stroke_role: str | None = None,
        dashed: str | None = None,
        arrow: bool = True,
        arrow_style: str | None = None,
        junction_start: bool = False,
        clearance: float | None = None,
        semantic_ref: str | None = None,
        layer: int = 30,
        allow_traverse: set[str] | None = None,
    ) -> ConnectionRecord:
        if role not in ALLOWED_CONNECTION_ROLES:
            raise ValueError(f'Connection role {role!r} must be in {sorted(ALLOWED_CONNECTION_ROLES)}')
        self._conn_seq += 1
        cid = id or f'ai-conn-{self._conn_seq}'
        resolved_arrow_style = arrow_style or self.style.arrow_spec()['style']
        eff_clearance = (0.0 if resolved_arrow_style == 'solid_triangle' else 0.8) if clearance is None else float(clearance)
        first_aim = via[0] if via else target.point
        last_from = via[-1] if via else source.point
        src_node = self.nodes.get(source.node_id)
        dst_node = self.nodes.get(target.node_id)
        p_start = source.point if (src_node is not None and src_node.kind == 'junction_dot') else snap_to_outline(source, first_aim, clearance=eff_clearance)
        p_end = target.point if (dst_node is not None and dst_node.kind == 'junction_dot') else snap_to_outline(target, last_from, clearance=eff_clearance)
        pts = [p_start, *(via or []), p_end]

        if stroke_role is None:
            if role in ('flow', 'interaction', 'bypass', 'control', 'feedback'):
                stroke_role = 'primary_flow'
            elif role == 'callout':
                stroke_role = 'callout'
            else:
                stroke_role = 'object_outline'
        width = self.style.stroke(stroke_role)
        if color is not None:
            stroke_color = color
        elif role == 'interaction':
            stroke_color = self.style.role('interaction')['dark']
        elif role == 'feedback':
            stroke_color = self.style.role('feedback')['base']
        elif role == 'control':
            stroke_color = self.style.role('control')['base']
        elif role == 'flow':
            stroke_color = self.style.ink('flow', fallback='secondary')
        else:
            stroke_color = self.style.ink('secondary')

        if dashed is None:
            style_dash = self.style.line_pattern(role)
            if style_dash is not None:
                dashed = style_dash
            elif role == 'bypass':
                dashed = '4.2,2.6'
            elif role == 'feedback':
                dashed = '5.0,2.5'
            elif role in ('callout', 'correspondence'):
                dashed = '2.6,2.2'
        if role == 'callout' and id is None:
            arrow = False

        rec = ConnectionRecord(
            id=cid,
            source=source,
            target=target,
            points=pts,
            role=role,
            color=stroke_color,
            width=width,
            dashed=dashed,
            arrow=arrow,
            arrow_style=resolved_arrow_style,
            junction_start=junction_start,
            semantic_ref=semantic_ref or source.semantic_ref or target.semantic_ref,
            layer=layer,
            allow_traverse=set(allow_traverse or set()),
        )
        self.connections.append(rec)
        return rec

    def connect_orthogonal(
        self,
        source: Anchor,
        target: Anchor,
        *,
        via_x: float | None = None,
        via_y: float | None = None,
        elbow: str = 'hv',
        id: str | None = None,
        role: str = 'flow',
        color: str | None = None,
        stroke_role: str | None = None,
        dashed: str | None = None,
        arrow: bool = True,
        arrow_style: str | None = None,
        junction_start: bool = False,
        clearance: float | None = None,
        semantic_ref: str | None = None,
        layer: int = 30,
        allow_traverse: set[str] | None = None,
    ) -> ConnectionRecord:
        """Route a clean right-angle connector (parallel forward/return lanes or outer-perimeter feedback loop)."""
        sx, sy = source.point
        tx, ty = target.point
        waypoints: list[Point] = []
        if via_x is not None:
            waypoints = [(float(via_x), sy), (float(via_x), ty)]
        elif via_y is not None:
            waypoints = [(sx, float(via_y)), (tx, float(via_y))]
        elif abs(sx - tx) > 0.5 and abs(sy - ty) > 0.5:
            waypoints = [(tx, sy)] if elbow == 'hv' else [(sx, ty)]
        return self.connect(
            source,
            target,
            id=id,
            role=role,
            via=waypoints or None,
            color=color,
            stroke_role=stroke_role,
            dashed=dashed,
            arrow=arrow,
            arrow_style=arrow_style,
            junction_start=junction_start,
            clearance=clearance,
            semantic_ref=semantic_ref,
            layer=layer,
            allow_traverse=allow_traverse,
        )

    def _render_connection_svg(self, conn: ConnectionRecord) -> str:
        pts = list(conn.points)
        if len(pts) < 2:
            return ''
        head_parts: list[str] = []
        if conn.junction_start:
            jr = max(conn.width * 1.45, self.style.pt_to_units(1.5))
            head_parts.append(f'<circle cx="{pts[0][0]:.2f}" cy="{pts[0][1]:.2f}" r="{jr:.2f}" fill="{conn.color}" stroke="none"/>')
        if conn.arrow:
            p_prev, p_tip = pts[-2], pts[-1]
            dx, dy = p_tip[0] - p_prev[0], p_tip[1] - p_prev[1]
            seg_len = hypot(dx, dy)
            if seg_len > 1e-4:
                ux, uy = dx / seg_len, dy / seg_len
                aspec = self.style.arrow_spec()
                astyle = conn.arrow_style or aspec['style']
                if astyle == 'solid_triangle':
                    hl_raw = float(aspec.get('length_units') or max(conn.width * 5.4, self.style.pt_to_units(4.7)))
                    hw_raw = float(aspec.get('width_units') or max(conn.width * 4.8, self.style.pt_to_units(4.1))) * 0.5
                    scale = min(1.0, (seg_len * 0.48) / max(hl_raw, 1e-4))
                    hl = hl_raw * scale
                    hw = hw_raw * scale
                    bx, by = p_tip[0] - ux * hl, p_tip[1] - uy * hl
                    pts[-1] = (p_tip[0] - ux * (hl * 0.90), p_tip[1] - uy * (hl * 0.90))
                    left = (bx - uy * hw, by + ux * hw)
                    right = (bx + uy * hw, by - ux * hw)
                    head_pts = f'{p_tip[0]:.2f},{p_tip[1]:.2f} {left[0]:.2f},{left[1]:.2f} {right[0]:.2f},{right[1]:.2f}'
                    head_parts.append(f'<polygon points="{head_pts}" fill="{conn.color}" stroke="none"/>')
                else:
                    # Slender publication spearhead scaled to physical stroke width
                    hl = min(max(conn.width * 3.2, 4.4), seg_len * 0.48)
                    hw = hl * 0.42
                    bx, by = p_tip[0] - ux * hl, p_tip[1] - uy * hl
                    pts[-1] = (p_tip[0] - ux * (hl * 0.78), p_tip[1] - uy * (hl * 0.78))
                    left = (bx - uy * hw, by + ux * hw)
                    right = (bx + uy * hw, by - ux * hw)
                    notch = (p_tip[0] - ux * (hl * 0.82), p_tip[1] - uy * (hl * 0.82))
                    head_pts = f'{p_tip[0]:.2f},{p_tip[1]:.2f} {left[0]:.2f},{left[1]:.2f} {notch[0]:.2f},{notch[1]:.2f} {right[0]:.2f},{right[1]:.2f}'
                    head_parts.append(f'<polygon points="{head_pts}" fill="{conn.color}" stroke="none"/>')

        d = 'M ' + ' L '.join(f'{x:.2f},{y:.2f}' for x, y in pts)
        dash_attr = f' stroke-dasharray="{conn.dashed}"' if conn.dashed else ''
        sem_attr = f' data-semantic-ref="{escape(conn.semantic_ref)}"' if conn.semantic_ref else ''
        return (
            f'<g data-id="{escape(conn.id)}" data-type="leaf" '
            f'data-connection-from="{escape(conn.source.node_id)}" '
            f'data-connection-to="{escape(conn.target.node_id)}" '
            f'data-connection-role="{escape(conn.role)}"{sem_attr}>'
            f'<path d="{d}" fill="none" stroke="{conn.color}" stroke-width="{conn.width:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash_attr}/>'
            f'{"".join(head_parts)}</g>'
        )

    def validate(self) -> dict[str, Any]:
        errors: list[str] = []
        warnings: list[str] = []

        # 1. Closed-Port Contract check
        all_ports = sorted(set(self.port_producers) | set(self.port_consumers))
        port_report: dict[str, Any] = {}
        for key in all_ports:
            prods = self.port_producers.get(key, [])
            cons = self.port_consumers.get(key, [])
            refs = {ref for _, ref in prods} | {ref for _, ref in cons}
            port_report[key] = {
                'producers': [n for n, _ in prods],
                'consumers': [n for n, _ in cons],
                'semantic_refs': sorted(refs),
            }
            if not prods:
                errors.append(f'Unbound port consumer [{key}]: no emitter found')
            if not cons:
                errors.append(f'Dead-end port emitter [{key}]: no consumer found')
            if len(refs) > 1:
                errors.append(f'Port semantic mismatch [{key}]: incompatible semantic_refs {sorted(refs)}')

        # 2. Canvas bounds check
        pad = 1.0
        for nid in self._node_order:
            b = self.nodes[nid].bounds
            if b.x < -pad or b.y < -pad or b.x2 > self.canvas_width + pad or b.y2 > self.canvas_height + pad:
                errors.append(
                    f'Node {nid} exceeds canvas ({b.x:.1f},{b.y:.1f},{b.x2:.1f},{b.y2:.1f}) vs (0,0,{self.canvas_width},{self.canvas_height})'
                )

        # 3. Connection obstacle & label/math penetration check
        penetrations: list[str] = []
        label_collisions: list[str] = []
        for conn in self.connections:
            exempt = {conn.source.node_id, conn.target.node_id} | conn.allow_traverse
            for k in range(len(conn.points) - 1):
                p1, p2 = conn.points[k], conn.points[k + 1]
                for nid, node in self.nodes.items():
                    if nid in exempt or not node.outline:
                        continue
                    if conn.role not in ('callout', 'annotation') and node.obstacle:
                        if segment_penetrates_polygon(p1, p2, node.outline):
                            msg = f'Connection {conn.id} ({conn.source.node_id}->{conn.target.node_id}) penetrates obstacle {nid}'
                            penetrations.append(msg)
                            errors.append(msg)
                    elif node.kind in ('math', 'text'):
                        # Shrink label box slightly so tight adjacent labels don't false-trigger while real crossings fail
                        lb = node.bounds.expand(-1.6)
                        if lb.w > 1.0 and lb.h > 1.0 and segment_penetrates_polygon(p1, p2, lb.to_polygon(), shrink_eps=0.8):
                            msg = f'Connection {conn.id} intersects label/math glyph {nid}'
                            label_collisions.append(msg)
                            errors.append(msg)

        # Also check callout frustum guide lines against text/math labels!
        for fnid, fnode in self.nodes.items():
            if fnode.kind == 'callout_frustum' and fnode.outline and len(fnode.outline) == 4:
                s1, s2, d2, d1 = fnode.outline
                for seg_a, seg_b in ((s1, d1), (s2, d2)):
                    for nid, node in self.nodes.items():
                        if node.kind in ('math', 'text'):
                            lb = node.bounds.expand(-1.2)
                            if lb.w > 1.0 and lb.h > 1.0 and segment_penetrates_polygon(seg_a, seg_b, lb.to_polygon(), shrink_eps=0.5):
                                msg = f'Callout guide {fnid} intersects label/math glyph {nid}'
                                label_collisions.append(msg)
                                errors.append(msg)

        # Also check text/math vs text/math AND standalone text/math vs non-zone obstacle overlaps!
        label_nodes = [n for n in self.nodes.values() if n.kind in ('math', 'text')]
        obs_nodes = [n for n in self.nodes.values() if n.obstacle and n.kind not in ('math', 'text', 'semantic_zone', 'scope_sleeve')]
        for i_ln in range(len(label_nodes)):
            na = label_nodes[i_ln]
            ba = na.bounds.expand(-1.4)
            if ba.w <= 1.0 or ba.h <= 1.0:
                continue
            for j_ln in range(i_ln + 1, len(label_nodes)):
                nb = label_nodes[j_ln]
                bb = nb.bounds.expand(-1.4)
                if bb.w <= 1.0 or bb.h <= 1.0:
                    continue
                if ba.intersects(bb):
                    msg = f'Label/math overlap between {na.id} and {nb.id}'
                    label_collisions.append(msg)
                    errors.append(msg)
            for onode in obs_nodes:
                # Allow intentional inside-box labels placed deliberately inside soft_block/module/budget_strip
                if onode.kind in ('feature_strip', 'matrix', 'annotated_matrix', 'frosted_photo_grid', 'patch_grid', 'token_sequence'):
                    ob = onode.bounds.expand(-0.6)
                    if ob.w > 1.0 and ob.h > 1.0 and ba.intersects(ob):
                        msg = f'Label/math {na.id} overlaps data object {onode.id}'
                        label_collisions.append(msg)
                        errors.append(msg)

        # 3b. Verify geometric/structural RelationBindings (wirefree top-venue visual grammar!)
        verified_binding_refs: set[str] = set()
        binding_report: list[dict[str, Any]] = []
        for rb in self.relation_bindings:
            snode = self.nodes.get(rb.source_id)
            tnode = self.nodes.get(rb.target_id)
            if snode is None or tnode is None:
                errors.append(f'RelationBinding [{rb.ref}] references missing node ({rb.source_id!r} -> {rb.target_id!r})')
                continue
            try:
                spt = snode.anchor(rb.source_anchor).point
                tpt = tnode.anchor(rb.target_anchor).point
            except KeyError as exc:
                errors.append(f'RelationBinding [{rb.ref}] invalid anchor: {exc}')
                continue

            ok = True
            detail = rb.encoding
            if rb.encoding == 'scope-membership':
                # Source anchor or bounds center must physically lie inside Target container bounds
                tb = tnode.bounds.expand(2.0)
                if not (tb.x <= spt[0] <= tb.x2 and tb.y <= spt[1] <= tb.y2):
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] scope-membership failed: {rb.source_id} not inside {rb.target_id}')
            elif rb.encoding == 'shared-surface':
                if not snode.bounds.expand(3.0).intersects(tnode.bounds.expand(3.0)):
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] shared-surface failed: {rb.source_id} and {rb.target_id} do not touch/overlap')
            elif rb.encoding == 'aligned-correspondence':
                dx_a = abs(spt[0] - tpt[0])
                dy_a = abs(spt[1] - tpt[1])
                if rb.axis == 'x' and dx_a > rb.tolerance:
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] x-alignment drift {dx_a:.1f} > {rb.tolerance:.1f}')
                elif rb.axis == 'y' and dy_a > rb.tolerance:
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] y-alignment drift {dy_a:.1f} > {rb.tolerance:.1f}')
                elif rb.axis is None and min(dx_a, dy_a) > rb.tolerance:
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] not aligned on x or y (dx={dx_a:.1f}, dy={dy_a:.1f} > {rb.tolerance:.1f})')
            elif rb.encoding in ('equation-operand', 'equation-result'):
                eq_node = tnode if rb.encoding == 'equation-operand' else snode
                member_node = snode if rb.encoding == 'equation-operand' else tnode
                members = set(eq_node.metadata.get('equation_members', ()))
                if eq_node.kind != 'visual_equation' or member_node.id not in members:
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] {rb.encoding} failed: {member_node.id} not in equation {eq_node.id}')
            elif rb.encoding == 'direct-arrow':
                if not any(
                    (c.source.node_id == rb.source_id and c.target.node_id == rb.target_id) or c.semantic_ref == rb.ref
                    for c in self.connections
                ):
                    ok = False
                    errors.append(f'RelationBinding [{rb.ref}] direct-arrow missing drawn ConnectionRecord')

            if ok:
                verified_binding_refs.add(rb.ref)
            binding_report.append({
                'ref': rb.ref,
                'source': f'{rb.source_id}:{rb.source_anchor}',
                'target': f'{rb.target_id}:{rb.target_anchor}',
                'encoding': rb.encoding,
                'passed': ok,
            })

        # 3c. Required scientific/causal relation completeness check (prevents counterfactual deletion!)
        present_refs = {c.semantic_ref for c in self.connections if c.semantic_ref} | verified_binding_refs
        for pkey in all_ports:
            if self.port_producers.get(pkey) and self.port_consumers.get(pkey):
                present_refs.update(ref for _, ref in self.port_producers[pkey])
        missing_rels = sorted(self.required_relations - present_refs)
        for mrel in missing_rels:
            errors.append(f'Missing required scientific relation in scene: {mrel}')

        # 4. Critical state occlusion check (<15% / 0% Earned Depth guarantee)
        occlusion = measure_occlusion(self.surfaces, self.canvas_width, self.canvas_height)
        for tid, occ_info in occlusion.items():
            if not occ_info['passed']:
                errors.append(
                    f'Critical state occlusion on {tid}: {occ_info["occlusion_ratio"]:.1%} > {occ_info["max_occlusion"]:.1%}'
                )

        # 5. Typography & weight discipline check
        limits = self.style.data['typography']['hard_limits']
        min_pt = float(limits['min_label_pt'])
        bold700 = sum(1 for r in self._text_records if r['weight'] >= 700)
        bold_ratio = (bold700 / len(self._text_records)) if self._text_records else 0.0
        if bold_ratio > float(limits['max_bold700_ratio']):
            warnings.append(
                f'Bold-700 text ratio {bold_ratio:.1%} exceeds {limits["max_bold700_ratio"]:.0%} guideline'
            )
        for rec in self._text_records:
            if rec['pt'] < min_pt:
                errors.append(f'Text {rec["id"]} ({rec["text"]!r}) is {rec["pt"]:.2f} pt < {min_pt} pt print floor')

        return {
            'passed': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'ports': port_report,
            'occlusion': occlusion,
            'penetrations': penetrations,
            'label_collisions': label_collisions,
            'relation_bindings': binding_report,
            'required_relations_verified': len(self.required_relations) - len(missing_rels),
            'missing_relations': missing_rels,
            'counts': {
                'nodes': len(self.nodes),
                'connections': len(self.connections),
                'relation_bindings': len(self.relation_bindings),
                'texts': len(self._text_records),
                'bold700_ratio': round(bold_ratio, 3),
            },
        }

    def to_svg(self) -> str:
        items: list[tuple[int, int, str]] = []
        seq = 0
        for nid in self._node_order:
            seq += 1
            n = self.nodes[nid]
            items.append((n.layer, seq, n.markup))
        for conn in self.connections:
            seq += 1
            items.append((conn.layer, seq, self._render_connection_svg(conn)))
        items.sort(key=lambda t: (t[0], t[1]))

        defs_block = f'<defs>{"".join(self.defs)}</defs>' if self.defs else ''
        body = '\n  '.join(m for _, _, m in items if m)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width_mm:.2f}mm" height="{self.height_mm:.2f}mm" '
            f'viewBox="0 0 {self.canvas_width:.2f} {self.canvas_height:.2f}" '
            f'data-paper-style="{escape(self.style.data["name"])}" '
            f'data-style-version="{escape(self.style.data["version"])}" '
            f'data-relation-bindings="{len(self.relation_bindings)}">\n'
            f'  <title>{escape(self.title)}</title>\n'
            f'  {defs_block}\n'
            f'  <rect x="0" y="0" width="{self.canvas_width:.2f}" height="{self.canvas_height:.2f}" fill="#FFFFFF"/>\n'
            f'  {body}\n'
            f'</svg>\n'
        )

    def to_workbench_scene(self) -> dict[str, Any]:
        """Export Figure Studio native scene contract (`figure.scene.json`) preserving semantic anchors & TeX."""
        nodes: dict[str, Any] = {
            'root': {
                'id': 'root',
                'parent': None,
                'type': 'section',
                'name': self.title,
                'x': 0,
                'y': 0,
                'w': self.canvas_width,
                'h': self.canvas_height,
                'scale': 1,
                'locked': False,
            }
        }
        for nid in self._node_order:
            n = self.nodes[nid]
            b = n.bounds
            comp_id = nid if nid.startswith('ai-') else f'ai-{nid}'
            kind = 'equation' if n.kind == 'math' else 'network'
            comp: dict[str, Any] = {
                'id': comp_id,
                'parent': 'root',
                'type': 'component',
                'kind': kind,
                'name': n.semantic_ref or nid,
                'x': round(b.x, 3),
                'y': round(b.y, 3),
                'w': round(max(1.0, b.w), 3),
                'h': round(max(1.0, b.h), 3),
                'scale': 1,
                'locked': False,
                'semanticRef': n.semantic_ref,
                'anchors': {
                    k: {'x': round(a.point[0] - b.x, 3), 'y': round(a.point[1] - b.y, 3), 'side': a.side}
                    for k, a in {**n.anchors, **n.sub_anchors}.items()
                },
            }
            if n.kind == 'math':
                comp['equation'] = {
                    'source': n.metadata['tex'],
                    'fontPt': n.metadata['font_pt'],
                    'color': n.metadata['color'],
                    'display': n.metadata['display'],
                    'role': n.metadata['math_role'],
                }
            nodes[comp_id] = comp
            nodes[f'{comp_id}-e0'] = {
                'id': f'{comp_id}-e0',
                'parent': comp_id,
                'type': 'leaf',
                'kind': 'svg' if n.kind != 'text' else 'text',
                'name': nid,
                'x': 0,
                'y': 0,
                'w': round(max(1.0, b.w), 3),
                'h': round(max(1.0, b.h), 3),
                'scale': 1,
                'locked': False,
                'originX': round(b.x, 3),
                'originY': round(b.y, 3),
                'markup': n.markup,
                **({'equationContent': True} if n.kind == 'math' else {}),
            }

        for conn in self.connections:
            cid = conn.id if conn.id.startswith('ai-') else f'ai-{conn.id}'
            src_comp = conn.source.node_id if conn.source.node_id.startswith('ai-') else f'ai-{conn.source.node_id}'
            dst_comp = conn.target.node_id if conn.target.node_id.startswith('ai-') else f'ai-{conn.target.node_id}'
            src_side = conn.source.side if conn.source.side in ('left', 'right', 'top', 'bottom') else 'right'
            dst_side = conn.target.side if conn.target.side in ('left', 'right', 'top', 'bottom') else 'left'
            nodes[f'{cid}-group'] = {
                'id': f'{cid}-group',
                'parent': 'root',
                'type': 'component',
                'kind': 'arrow',
                'name': conn.role,
                'x': 0,
                'y': 0,
                'w': 0,
                'h': 0,
                'scale': 1,
                'locked': False,
            }
            nodes[cid] = {
                'id': cid,
                'parent': f'{cid}-group',
                'type': 'leaf',
                'kind': 'path',
                'name': conn.semantic_ref or conn.role,
                'x': 0,
                'y': 0,
                'w': 1,
                'h': 1,
                'scale': 1,
                'locked': False,
                'markup': self._render_connection_svg(conn),
                'connection': {
                    'role': conn.role,
                    'from': {'node': src_comp, 'anchor': conn.source.name, 'side': src_side, 'offset': 0.5},
                    'to': {'node': dst_comp, 'anchor': conn.target.name, 'side': dst_side, 'offset': 0.5},
                    'route': 'avoid' if len(conn.points) > 2 else 'straight',
                    'color': conn.color,
                    'width': round(conn.width, 3),
                },
            }

        return {
            'schema': 'figure-studio-scene-v1',
            'version': '0.21.0',
            'canvas': {
                'widthMm': self.width_mm,
                'heightMm': self.height_mm,
                'viewBox': [0, 0, self.canvas_width, self.canvas_height],
            },
            'relationBindings': [
                {
                    'ref': rb.ref,
                    'source': {'node': rb.source_id, 'anchor': rb.source_anchor},
                    'target': {'node': rb.target_id, 'anchor': rb.target_anchor},
                    'encoding': rb.encoding,
                    'axis': rb.axis,
                    'evidence': rb.evidence,
                }
                for rb in self.relation_bindings
            ],
            'nodes': nodes,
        }
