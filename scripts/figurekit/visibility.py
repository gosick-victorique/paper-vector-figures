"""2.5D painter's-order polygon occlusion checker (`Earned Depth` <15% critical visibility)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .geometry import Point, Polygon, point_in_polygon

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = None
    ImageDraw = None


@dataclass(frozen=True)
class OccluderSurface:
    target_id: str
    polygon: Polygon
    z_index: int
    opaque: bool = True
    critical: bool = False
    max_occlusion: float = 0.15


def _polygon_area(poly: Polygon) -> float:
    if len(poly) < 3:
        return 0.0
    acc = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return 0.5 * abs(acc)


def measure_occlusion(
    surfaces: Sequence[OccluderSurface],
    canvas_width: float,
    canvas_height: float,
    scale: int = 2,
) -> dict[str, dict[str, float | bool]]:
    """Measure projected visible ratio `1 - visible/projected` in exact painter's order."""
    ordered = sorted(enumerate(surfaces), key=lambda item: (item[1].z_index, item[0]))
    critical_items = [(order_idx, s) for order_idx, (_, s) in enumerate(ordered) if s.critical]
    if not critical_items:
        return {}

    w_px = max(32, round(canvas_width * scale))
    h_px = max(32, round(canvas_height * scale))
    report: dict[str, dict[str, float | bool]] = {}

    if Image is not None and ImageDraw is not None:
        for pos, surf in critical_items:
            if _polygon_area(surf.polygon) <= 1e-6:
                report[surf.target_id] = {
                    'projected_px': 0,
                    'visible_px': 0,
                    'occlusion_ratio': 1.0,
                    'max_occlusion': surf.max_occlusion,
                    'passed': False,
                }
                continue
            scaled_poly = [(round(x * scale), round(y * scale)) for x, y in surf.polygon]
            base_mask = Image.new('L', (w_px, h_px), 0)
            ImageDraw.Draw(base_mask).polygon(scaled_poly, fill=255)
            projected_px = base_mask.histogram()[255]
            if projected_px <= 0:
                report[surf.target_id] = {
                    'projected_px': 0,
                    'visible_px': 0,
                    'occlusion_ratio': 1.0,
                    'max_occlusion': surf.max_occlusion,
                    'passed': False,
                }
                continue
            vis_mask = base_mask.copy()
            vis_draw = ImageDraw.Draw(vis_mask)
            for later_pos in range(pos + 1, len(ordered)):
                _, later = ordered[later_pos]
                if not later.opaque or later.target_id == surf.target_id or _polygon_area(later.polygon) <= 1e-6:
                    continue
                later_poly = [(round(x * scale), round(y * scale)) for x, y in later.polygon]
                vis_draw.polygon(later_poly, fill=0)
            visible_px = vis_mask.histogram()[255]
            occ = max(0.0, 1.0 - (visible_px / projected_px))
            report[surf.target_id] = {
                'projected_px': projected_px,
                'visible_px': visible_px,
                'occlusion_ratio': round(occ, 4),
                'max_occlusion': surf.max_occlusion,
                'passed': occ <= surf.max_occlusion + 1e-6,
            }
        return report

    # Pure-Python deterministic grid fallback if Pillow is unavailable
    for pos, surf in critical_items:
        if _polygon_area(surf.polygon) <= 1e-6:
            report[surf.target_id] = {
                'projected_px': 0,
                'visible_px': 0,
                'occlusion_ratio': 1.0,
                'max_occlusion': surf.max_occlusion,
                'passed': False,
            }
            continue
        xs = [p[0] for p in surf.polygon]
        ys = [p[1] for p in surf.polygon]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        steps = 20
        dx = max(0.25, (max_x - min_x) / steps)
        dy = max(0.25, (max_y - min_y) / steps)
        proj = 0
        vis = 0
        for ix in range(steps):
            for iy in range(steps):
                pt: Point = (min_x + (ix + 0.5) * dx, min_y + (iy + 0.5) * dy)
                if not point_in_polygon(pt, surf.polygon):
                    continue
                proj += 1
                blocked = any(
                    ordered[later_pos][1].opaque
                    and ordered[later_pos][1].target_id != surf.target_id
                    and point_in_polygon(pt, ordered[later_pos][1].polygon)
                    for later_pos in range(pos + 1, len(ordered))
                )
                if not blocked:
                    vis += 1
        if proj <= 0:
            report[surf.target_id] = {
                'projected_px': 0,
                'visible_px': 0,
                'occlusion_ratio': 1.0,
                'max_occlusion': surf.max_occlusion,
                'passed': False,
            }
            continue
        occ = max(0.0, 1.0 - vis / proj)
        report[surf.target_id] = {
            'projected_px': proj,
            'visible_px': vis,
            'occlusion_ratio': round(occ, 4),
            'max_occlusion': surf.max_occlusion,
            'passed': occ <= surf.max_occlusion + 1e-6,
        }
    return report
