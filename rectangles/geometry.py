"""
Geometry primitives and rectangle analysis algorithms.

This module implements three operations over axis-aligned rectangles:

    1. Intersection - find the points where the *boundaries* of two
       rectangles cross.
    2. Containment  - decide whether one rectangle lies wholly inside
       another.
    3. Adjacency    - decide whether two rectangles share a side, and
       classify the share as PROPER, SUB_LINE, or PARTIAL.

Design notes
------------
* Rectangles are axis-aligned. That is the only kind shown in the
  exercise diagrams and it keeps the adjacency classification crisp.
  The segment-intersection routine, however, is written for *arbitrary*
  segments (orientation / cross-product method), so the intersection
  feature already generalizes to rotated rectangles. See README "Extensions".
* All floating-point comparisons go through a single tolerance, EPS,
  so the code behaves the same for integer and float coordinates.
* The three operations are deliberately independent and side-effect free,
  which makes them easy to unit test and easy to reason about out loud.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Union

# Single source of truth for "are these two coordinates the same?".
# 1e-9 is comfortably tighter than any realistic input precision while
# still absorbing binary floating-point round-off.
EPS = 1e-9


def _eq(a: float, b: float) -> bool:
    """Tolerant scalar equality."""
    return abs(a - b) <= EPS


def _leq(a: float, b: float) -> bool:
    """Tolerant a <= b."""
    return a - b <= EPS


# ---------------------------------------------------------------------------
# Point
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Point:
    """A 2D point. Frozen so it is hashable and safe to use in sets."""

    x: float
    y: float

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return _eq(self.x, other.x) and _eq(self.y, other.y)

    def __hash__(self) -> int:
        # Quantize to the tolerance grid so two points that compare equal
        # also hash equal (required for dict/set membership).
        return hash((round(self.x / EPS), round(self.y / EPS)))

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"Point({self.x:g}, {self.y:g})"


# ---------------------------------------------------------------------------
# Segment
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Segment:
    """A line segment defined by two endpoints."""

    p1: Point
    p2: Point

    @property
    def length(self) -> float:
        return math.hypot(self.p2.x - self.p1.x, self.p2.y - self.p1.y)


def _cross(ox: float, oy: float, ax: float, ay: float, bx: float, by: float) -> float:
    """2D cross product of vectors (A-O) x (B-O). Sign gives orientation."""
    return (ax - ox) * (by - oy) - (ay - oy) * (bx - ox)


def segment_intersection(
    s1: Segment, s2: Segment
) -> Optional[Union[Point, Segment]]:
    """Intersect two segments.

    Returns one of:
        * Point   - the segments cross / touch at exactly one point
        * Segment - the segments are collinear and overlap along a length
        * None    - the segments do not intersect

    Method: the standard parametric / cross-product test.
        p + t*r  (segment 1, r = p2 - p1)
        q + u*s  (segment 2, s = p2 - p1)
    With rxs = r x s:
        * rxs != 0           -> single crossing if t,u both in [0, 1]
        * rxs == 0, aligned  -> collinear; intersect the 1D ranges
        * rxs == 0 otherwise -> parallel and disjoint
    This is O(1) and works for segments at any orientation.
    """
    px, py = s1.p1.x, s1.p1.y
    rx, ry = s1.p2.x - px, s1.p2.y - py
    qx, qy = s2.p1.x, s2.p1.y
    sx, sy = s2.p2.x - qx, s2.p2.y - qy

    rxs = rx * sy - ry * sx
    qp_x, qp_y = qx - px, qy - py
    qpxr = qp_x * ry - qp_y * rx  # (q - p) x r

    if _eq(rxs, 0.0):
        if not _eq(qpxr, 0.0):
            return None  # parallel, not collinear -> never meet
        return _collinear_overlap(s1, s2)

    t = (qp_x * sy - qp_y * sx) / rxs
    u = qpxr / rxs
    if _leq(0.0, t) and _leq(t, 1.0) and _leq(0.0, u) and _leq(u, 1.0):
        return Point(px + t * rx, py + t * ry)
    return None


def _collinear_overlap(s1: Segment, s2: Segment) -> Optional[Union[Point, Segment]]:
    """Overlap of two segments already known to be collinear.

    Projects both onto segment 1's direction vector and intersects the
    resulting 1D parameter ranges.
    """
    px, py = s1.p1.x, s1.p1.y
    rx, ry = s1.p2.x - px, s1.p2.y - py
    rr = rx * rx + ry * ry
    if _eq(rr, 0.0):
        # Segment 1 is degenerate (a point); meet only if it lies on s2.
        return s1.p1 if _point_on_segment(s1.p1, s2) else None

    def proj(pt: Point) -> float:
        return ((pt.x - px) * rx + (pt.y - py) * ry) / rr

    t0, t1 = sorted((proj(s2.p1), proj(s2.p2)))
    lo, hi = max(0.0, t0), min(1.0, t1)
    if lo - hi > EPS:
        return None  # ranges do not overlap
    a = Point(px + lo * rx, py + lo * ry)
    if _eq(lo, hi):
        return a  # touch at a single point
    b = Point(px + hi * rx, py + hi * ry)
    return Segment(a, b)


def _point_on_segment(pt: Point, seg: Segment) -> bool:
    cross = _cross(seg.p1.x, seg.p1.y, seg.p2.x, seg.p2.y, pt.x, pt.y)
    if not _eq(cross, 0.0):
        return False
    return (
        _leq(min(seg.p1.x, seg.p2.x), pt.x)
        and _leq(pt.x, max(seg.p1.x, seg.p2.x))
        and _leq(min(seg.p1.y, seg.p2.y), pt.y)
        and _leq(pt.y, max(seg.p1.y, seg.p2.y))
    )


# ---------------------------------------------------------------------------
# Adjacency classification
# ---------------------------------------------------------------------------
class Adjacency(Enum):
    """How two rectangles share a side (or that they do not)."""

    NONE = "none"
    PROPER = "proper"      # the two shared sides are identical
    SUB_LINE = "sub_line"  # one shared side lies wholly within the other
    PARTIAL = "partial"    # the shared sides overlap but neither contains the other

    def __bool__(self) -> bool:
        return self is not Adjacency.NONE


def _classify_interval_overlap(
    a1: float, a2: float, b1: float, b2: float
) -> Adjacency:
    """Classify how two 1D intervals [a1,a2] and [b1,b2] overlap.

    Assumes a1 <= a2 and b1 <= b2. Used for the collinear edges that two
    touching rectangles share. A zero-length (single-point) touch is NOT a
    shared *side*, so it returns NONE.
    """
    lo, hi = max(a1, b1), min(a2, b2)
    if hi - lo <= EPS:
        return Adjacency.NONE  # disjoint or touching at a single point only

    same_low, same_high = _eq(a1, b1), _eq(a2, b2)
    if same_low and same_high:
        return Adjacency.PROPER
    a_in_b = _leq(b1, a1) and _leq(a2, b2)
    b_in_a = _leq(a1, b1) and _leq(b2, a2)
    if a_in_b or b_in_a:
        return Adjacency.SUB_LINE
    return Adjacency.PARTIAL


# ---------------------------------------------------------------------------
# Rectangle
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Rectangle:
    """An axis-aligned rectangle.

    Defined by its bottom-left corner (x, y) plus positive width and height.
    Stored this way (rather than as two arbitrary corners) so the object is
    always normalized and `width`/`height` are guaranteed positive.
    """

    x: float
    y: float
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")

    # -- derived edges -----------------------------------------------------
    @property
    def left(self) -> float:
        return self.x

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y

    @property
    def top(self) -> float:
        return self.y + self.height

    def corners(self) -> List[Point]:
        """Bottom-left, bottom-right, top-right, top-left."""
        return [
            Point(self.left, self.bottom),
            Point(self.right, self.bottom),
            Point(self.right, self.top),
            Point(self.left, self.top),
        ]

    def edges(self) -> List[Segment]:
        """The four sides, as segments, in corner order."""
        c = self.corners()
        return [Segment(c[i], c[(i + 1) % 4]) for i in range(4)]

    @classmethod
    def from_corners(cls, x1: float, y1: float, x2: float, y2: float) -> "Rectangle":
        """Build from any two opposite corners (order-independent)."""
        x, y = min(x1, x2), min(y1, y2)
        return cls(x, y, abs(x2 - x1), abs(y2 - y1))

    # -- 1. Intersection ---------------------------------------------------
    def intersection_points(self, other: "Rectangle") -> List[Point]:
        """Points where this rectangle's boundary meets `other`'s boundary.

        Every edge of A is tested against every edge of B (16 segment
        tests, O(1) overall). Crossing points are collected; where two
        edges overlap collinearly, the overlap's endpoints are included.
        The result is de-duplicated within EPS.

        Note: a rectangle wholly contained in another shares no boundary,
        so this correctly returns [] for containment (see Appendix 2).
        """
        found: List[Point] = []
        for ea in self.edges():
            for eb in other.edges():
                hit = segment_intersection(ea, eb)
                if hit is None:
                    continue
                if isinstance(hit, Point):
                    found.append(hit)
                else:  # collinear overlap segment
                    found.append(hit.p1)
                    found.append(hit.p2)

        unique: List[Point] = []
        for p in found:
            if not any(p == q for q in unique):
                unique.append(p)
        return unique

    def intersects(self, other: "Rectangle") -> bool:
        """True if the two boundaries meet at one or more points."""
        return len(self.intersection_points(other)) > 0

    # -- 2. Containment ----------------------------------------------------
    def contains(self, other: "Rectangle", *, strict: bool = False) -> bool:
        """True if `other` is wholly contained within this rectangle.

        strict=False (default): `other` may touch this rectangle's edges
        from the inside and still count as contained.
        strict=True: `other` must sit strictly inside with a gap on all
        sides (no shared boundary).
        """
        if strict:
            return (
                self.left < other.left - EPS
                and other.right < self.right - EPS
                and self.bottom < other.bottom - EPS
                and other.top < self.top - EPS
            )
        return (
            _leq(self.left, other.left)
            and _leq(other.right, self.right)
            and _leq(self.bottom, other.bottom)
            and _leq(other.top, self.top)
        )

    # -- 3. Adjacency ------------------------------------------------------
    def adjacency(self, other: "Rectangle") -> Adjacency:
        """Classify how this rectangle shares a side with `other`.

        Two rectangles are adjacent when a vertical or horizontal side of
        one is collinear with a side of the other and the two sides overlap
        along a positive length. The overlap relationship gives the type:
        PROPER (identical sides), SUB_LINE (one side wholly inside the
        other), or PARTIAL (sides overlap, neither contains the other).
        Returns Adjacency.NONE when no side is shared.
        """
        # Vertical shared side: A's right touches B's left, or vice versa.
        # The shared coordinate must match exactly; the y-extents are then
        # compared as 1D intervals.
        if _eq(self.right, other.left) or _eq(self.left, other.right):
            vt = _classify_interval_overlap(
                self.bottom, self.top, other.bottom, other.top
            )
            if vt:
                return vt

        # Horizontal shared side: A's top touches B's bottom, or vice versa.
        if _eq(self.top, other.bottom) or _eq(self.bottom, other.top):
            ht = _classify_interval_overlap(
                self.left, self.right, other.left, other.right
            )
            if ht:
                return ht

        return Adjacency.NONE

    def is_adjacent(self, other: "Rectangle") -> bool:
        return bool(self.adjacency(other))

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return (
            f"Rectangle(x={self.x:g}, y={self.y:g}, "
            f"w={self.width:g}, h={self.height:g})"
        )
