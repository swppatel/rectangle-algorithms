"""Unit tests for the rectangle algorithms.

Tests are grouped by feature and named after the scenarios drawn in the
exercise appendices, so each diagram case has an obvious corresponding test.
Run with:  python -m unittest discover -s tests -v
"""

import unittest

from rectangles import Adjacency, Point, Rectangle, Segment, segment_intersection


# ---------------------------------------------------------------------------
# Segment intersection (the primitive the Intersection feature is built on)
# ---------------------------------------------------------------------------
class TestSegmentIntersection(unittest.TestCase):
    def test_proper_cross(self):
        s1 = Segment(Point(0, 0), Point(4, 4))
        s2 = Segment(Point(0, 4), Point(4, 0))
        self.assertEqual(segment_intersection(s1, s2), Point(2, 2))

    def test_touch_at_endpoint(self):
        s1 = Segment(Point(0, 0), Point(2, 0))
        s2 = Segment(Point(2, 0), Point(2, 2))
        self.assertEqual(segment_intersection(s1, s2), Point(2, 0))

    def test_parallel_disjoint(self):
        s1 = Segment(Point(0, 0), Point(4, 0))
        s2 = Segment(Point(0, 1), Point(4, 1))
        self.assertIsNone(segment_intersection(s1, s2))

    def test_collinear_overlap_returns_segment(self):
        s1 = Segment(Point(0, 0), Point(4, 0))
        s2 = Segment(Point(2, 0), Point(6, 0))
        result = segment_intersection(s1, s2)
        self.assertIsInstance(result, Segment)
        self.assertEqual({result.p1, result.p2}, {Point(2, 0), Point(4, 0)})

    def test_collinear_touch_single_point(self):
        s1 = Segment(Point(0, 0), Point(2, 0))
        s2 = Segment(Point(2, 0), Point(5, 0))
        self.assertEqual(segment_intersection(s1, s2), Point(2, 0))

    def test_non_crossing_within_lines(self):
        # Lines would cross if extended, but the segments do not.
        s1 = Segment(Point(0, 0), Point(1, 1))
        s2 = Segment(Point(3, 0), Point(4, -1))
        self.assertIsNone(segment_intersection(s1, s2))


# ---------------------------------------------------------------------------
# 1. Intersection (Appendix 1)
# ---------------------------------------------------------------------------
class TestIntersection(unittest.TestCase):
    def test_overlapping_rectangles_have_two_crossings(self):
        # Appendix 1, top: borders cross at two points.
        a = Rectangle.from_corners(0, 0, 4, 3)
        b = Rectangle.from_corners(2, 1, 6, 5)
        pts = a.intersection_points(b)
        self.assertTrue(a.intersects(b))
        self.assertCountEqual(pts, [Point(4, 1), Point(2, 3)])

    def test_separate_rectangles_no_intersection(self):
        # Appendix 1, bottom: two detached rectangles.
        a = Rectangle.from_corners(0, 0, 2, 2)
        b = Rectangle.from_corners(5, 0, 7, 2)
        self.assertFalse(a.intersects(b))
        self.assertEqual(a.intersection_points(b), [])

    def test_contained_rectangle_has_no_boundary_intersection(self):
        # Appendix 2 "Containment": fully inside -> boundaries never meet.
        outer = Rectangle.from_corners(0, 0, 10, 10)
        inner = Rectangle.from_corners(3, 3, 6, 6)
        self.assertFalse(outer.intersects(inner))

    def test_intersection_is_symmetric(self):
        a = Rectangle.from_corners(0, 0, 4, 3)
        b = Rectangle.from_corners(2, 1, 6, 5)
        self.assertCountEqual(a.intersection_points(b), b.intersection_points(a))

    def test_corner_poke_intersection(self):
        # Appendix 2 bottom: one rectangle pokes through a side.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(3, 1, 6, 2)
        pts = a.intersection_points(b)
        self.assertCountEqual(pts, [Point(4, 1), Point(4, 2)])


# ---------------------------------------------------------------------------
# 2. Containment (Appendix 2)
# ---------------------------------------------------------------------------
class TestContainment(unittest.TestCase):
    def test_wholly_contained(self):
        outer = Rectangle.from_corners(0, 0, 10, 10)
        inner = Rectangle.from_corners(2, 2, 5, 5)
        self.assertTrue(outer.contains(inner))
        self.assertFalse(inner.contains(outer))

    def test_partial_overlap_is_not_containment(self):
        # Appendix 2 bottom: "Intersection - No Containment".
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(3, 1, 6, 2)
        self.assertFalse(a.contains(b))

    def test_detached_is_not_containment(self):
        # Appendix 2 middle: "No Containment".
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(6, 1, 8, 2)
        self.assertFalse(a.contains(b))

    def test_inclusive_vs_strict_on_shared_edge(self):
        outer = Rectangle.from_corners(0, 0, 10, 10)
        flush = Rectangle.from_corners(0, 2, 5, 5)  # touches the left edge
        self.assertTrue(outer.contains(flush))  # inclusive (default)
        self.assertFalse(outer.contains(flush, strict=True))

    def test_identical_rectangles(self):
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(0, 0, 4, 4)
        self.assertTrue(a.contains(b))
        self.assertFalse(a.contains(b, strict=True))


# ---------------------------------------------------------------------------
# 3. Adjacency (Appendix 3)
# ---------------------------------------------------------------------------
class TestAdjacency(unittest.TestCase):
    def test_proper_adjacency(self):
        # Appendix 3 "Proper": shared sides are identical.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(4, 0, 8, 4)
        self.assertEqual(a.adjacency(b), Adjacency.PROPER)
        self.assertTrue(a.is_adjacent(b))

    def test_sub_line_adjacency(self):
        # Appendix 3 "Sub-line": B's shorter side lies wholly on A's side.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(4, 1, 7, 3)
        self.assertEqual(a.adjacency(b), Adjacency.SUB_LINE)

    def test_partial_adjacency(self):
        # Appendix 3 "Partial": sides overlap, neither contains the other.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(4, 2, 7, 6)
        self.assertEqual(a.adjacency(b), Adjacency.PARTIAL)

    def test_not_adjacent_detached(self):
        # Appendix 3 "Not adjacent".
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(5, 1, 7, 3)
        self.assertEqual(a.adjacency(b), Adjacency.NONE)
        self.assertFalse(a.is_adjacent(b))

    def test_corner_touch_is_not_a_shared_side(self):
        # Touching at a single point shares no *side*.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(4, 4, 7, 7)
        self.assertEqual(a.adjacency(b), Adjacency.NONE)

    def test_overlapping_rectangles_are_not_adjacent(self):
        # Overlapping area is intersection, not adjacency.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(2, 0, 6, 4)
        self.assertEqual(a.adjacency(b), Adjacency.NONE)

    def test_horizontal_proper_adjacency(self):
        # Sharing a top/bottom side, not just left/right.
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(0, 4, 4, 7)
        self.assertEqual(a.adjacency(b), Adjacency.PROPER)

    def test_adjacency_is_symmetric(self):
        a = Rectangle.from_corners(0, 0, 4, 4)
        b = Rectangle.from_corners(4, 1, 7, 3)
        self.assertEqual(a.adjacency(b), b.adjacency(a))


# ---------------------------------------------------------------------------
# Construction / validation
# ---------------------------------------------------------------------------
class TestRectangleConstruction(unittest.TestCase):
    def test_from_corners_normalizes_order(self):
        r = Rectangle.from_corners(4, 3, 0, 0)
        self.assertEqual((r.left, r.bottom, r.right, r.top), (0, 0, 4, 3))

    def test_rejects_zero_or_negative_size(self):
        with self.assertRaises(ValueError):
            Rectangle(0, 0, 0, 5)
        with self.assertRaises(ValueError):
            Rectangle(0, 0, 5, -1)

    def test_float_coordinates(self):
        a = Rectangle(0.0, 0.0, 1.5, 1.5)
        b = Rectangle(1.5, 0.0, 1.0, 1.5)
        self.assertEqual(a.adjacency(b), Adjacency.PROPER)


if __name__ == "__main__":
    unittest.main()
