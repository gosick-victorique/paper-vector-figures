"""Exact 2D non-convex outline intersection, bounding boxes, and semantic anchors."""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot

Point = tuple[float, float]
Polygon = list[Point]


@dataclass(frozen=True)
class BBox:
    x: float
    y: float
    w: float
    h: float

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    @property
    def center(self) -> Point:
        return (self.x + self.w * 0.5, self.y + self.h * 0.5)

    def to_polygon(self) -> Polygon:
        return [(self.x, self.y), (self.x2, self.y), (self.x2, self.y2), (self.x, self.y2)]

    def expand(self, pad: float) -> BBox:
        return BBox(self.x - pad, self.y - pad, max(0.0, self.w + 2 * pad), max(0.0, self.h + 2 * pad))

    def intersects(self, other: BBox) -> bool:
        return not (self.x2 <= other.x or other.x2 <= self.x or self.y2 <= other.y or other.y2 <= self.y)


@dataclass(frozen=True)
class Anchor:
    node_id: str
    name: str
    point: Point
    side: str = 'center'
    outline: Polygon | None = None
    semantic_ref: str | None = None

    def shifted(self, dx: float = 0.0, dy: float = 0.0) -> Anchor:
        return Anchor(
            node_id=self.node_id,
            name=self.name,
            point=(self.point[0] + dx, self.point[1] + dy),
            side=self.side,
            outline=self.outline,
            semantic_ref=self.semantic_ref,
        )


def point_in_polygon(pt: Point, poly: Polygon) -> bool:
    """Even-odd ray casting test for non-convex simple polygons."""
    if len(poly) < 3:
        return False
    px, py = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > py) != (y2 > py)) and (px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside


def _seg_intersection(a1: Point, a2: Point, b1: Point, b2: Point) -> tuple[float, float, Point] | None:
    """Return (t, u, point) where segment a1->a2 (t in [0,1]) meets b1->b2 (u in [0,1])."""
    dx1, dy1 = a2[0] - a1[0], a2[1] - a1[1]
    dx2, dy2 = b2[0] - b1[0], b2[1] - b1[1]
    denom = dx1 * dy2 - dy1 * dx2
    if abs(denom) < 1e-10:
        return None
    ox, oy = b1[0] - a1[0], b1[1] - a1[1]
    t = (ox * dy2 - oy * dx2) / denom
    u = (ox * dy1 - oy * dx1) / denom
    eps = 1e-7
    if -eps <= t <= 1.0 + eps and -eps <= u <= 1.0 + eps:
        return (t, u, (a1[0] + t * dx1, a1[1] + t * dy1))
    return None


def snap_to_outline(anchor: Anchor, toward: Point, clearance: float = 0.0) -> Point:
    """Project an interior/boundary anchor onto its true polygon outline toward `toward`."""
    p0 = anchor.point
    dx, dy = toward[0] - p0[0], toward[1] - p0[1]
    dist = hypot(dx, dy)
    if dist < 1e-6:
        return p0
    ux, uy = dx / dist, dy / dist
    poly = anchor.outline
    if not poly or len(poly) < 3:
        return (p0[0] + ux * clearance, p0[1] + uy * clearance)

    best_t = None
    best_pt = p0
    n = len(poly)
    for i in range(n):
        hit = _seg_intersection(p0, toward, poly[i], poly[(i + 1) % n])
        if hit is not None:
            t, _, pt = hit
            if 0.0 <= t <= 1.0 and (best_t is None or t > best_t):
                best_t = t
                best_pt = pt

    if best_t is None and not point_in_polygon(p0, poly):
        best_pt = p0
    return (best_pt[0] + ux * clearance, best_pt[1] + uy * clearance)


def segment_penetrates_polygon(p1: Point, p2: Point, poly: Polygon, shrink_eps: float = 1.2) -> bool:
    """Check whether segment p1->p2 strictly penetrates the interior of `poly`."""
    if len(poly) < 3:
        return False
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    seg_len = hypot(dx, dy)
    if seg_len <= 2 * shrink_eps:
        return False
    ux, uy = dx / seg_len, dy / seg_len
    q1 = (p1[0] + ux * shrink_eps, p1[1] + uy * shrink_eps)
    q2 = (p2[0] - ux * shrink_eps, p2[1] - uy * shrink_eps)
    mid = ((q1[0] + q2[0]) * 0.5, (q1[1] + q2[1]) * 0.5)
    if point_in_polygon(q1, poly) or point_in_polygon(q2, poly) or point_in_polygon(mid, poly):
        return True
    hits = []
    n = len(poly)
    for i in range(n):
        hit = _seg_intersection(q1, q2, poly[i], poly[(i + 1) % n])
        if hit is not None and 0.02 < hit[0] < 0.98:
            hits.append(hit[0])
    if len(hits) >= 2:
        hits.sort()
        for k in range(len(hits) - 1):
            tm = (hits[k] + hits[k + 1]) * 0.5
            sample = (q1[0] + tm * (q2[0] - q1[0]), q1[1] + tm * (q2[1] - q1[1]))
            if point_in_polygon(sample, poly):
                return True
    return False
