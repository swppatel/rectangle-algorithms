# Rectangles

A small, dependency-free Python library that analyzes axis-aligned
rectangles. It implements the three operations from the exercise:

1. **Intersection** — find the points where two rectangles' boundaries cross.
2. **Containment** — decide whether one rectangle lies wholly inside another.
3. **Adjacency** — decide whether two rectangles share a side, and classify
   the share as **proper**, **sub-line**, or **partial**.

## Requirements

- Python 3.8+ (uses only the standard library — `math`, `dataclasses`, `enum`).
- No third-party dependencies. Runs on Linux, macOS, and Windows.

## Layout

```
rectangles/
├── rectangles/
│   ├── __init__.py        # public API
│   └── geometry.py        # Point, Segment, Rectangle, algorithms
├── tests/
│   └── test_geometry.py   # 27 unit tests, grouped by feature
├── demo.py                # runnable walkthrough of every scenario
└── README.md
```

## Running

```bash
# Run the demo
python demo.py

# Run the tests
python -m unittest discover -s tests -v
```

## Quick start

```python
from rectangles import Rectangle, Adjacency

a = Rectangle.from_corners(0, 0, 4, 3)     # bottom-left + top-right corners
b = Rectangle(x=2, y=1, width=4, height=4) # or origin + size

a.intersects(b)            # True
a.intersection_points(b)   # [Point(4, 1), Point(2, 3)]
a.contains(b)              # False
a.adjacency(b)             # Adjacency.NONE
```

## Design decisions

**Rectangle model.** A rectangle is stored as a bottom-left corner plus a
positive `width` and `height`, so every instance is normalized on
construction and the four sides are derived consistently. `from_corners`
accepts any two opposite corners in any order.

**One tolerance, everywhere.** All coordinate comparisons go through a single
`EPS` (1e-9). This keeps integer and floating-point inputs behaving
identically and avoids scattered, inconsistent equality checks. `Point`
equality and hashing are quantized to the same grid so points that compare
equal also de-duplicate correctly in sets.

**Intersection = boundary crossings, not area overlap.** The exercise asks
for *the points of intersection* between rectangles, and the diagrams treat a
wholly-contained rectangle as **not** intersecting. So intersection is defined
as where the two *boundaries* meet. Each of A's four edges is tested against
each of B's four edges (16 O(1) segment tests). The segment routine uses the
standard parametric cross-product method and handles three outcomes: a single
crossing point, a collinear overlap (returns the overlap's endpoints), or no
intersection. Because it is written for arbitrary segments, the intersection
feature already works for rotated rectangles, not just axis-aligned ones.

**Containment is inclusive by default.** `a.contains(b)` is true even when `b`
sits flush against an inside edge of `a`, which matches the everyday meaning of
"wholly contained." `strict=True` requires a gap on all four sides. Identical
rectangles are contained (inclusive) but not strictly contained.

**Adjacency requires a shared side of positive length.** Two rectangles are
adjacent when a vertical side of one is collinear with a vertical side of the
other (their x-coordinates match exactly) and their y-extents overlap along a
positive length — or the same with horizontal sides and x-extents. The 1D
overlap of the two sides is then classified:

| Type       | Condition on the two collinear sides            |
|------------|-------------------------------------------------|
| `PROPER`   | the sides are identical                         |
| `SUB_LINE` | one side lies wholly within the other           |
| `PARTIAL`  | the sides overlap; neither contains the other   |
| `NONE`     | no overlap, or they touch at a single point only |

A single-point (corner) touch is **not** a shared side, so it returns `NONE`.
Overlapping rectangles are not adjacent — overlap is intersection.

## A nuance worth noting

Adjacent rectangles also report `intersects() == True`. That is correct: their
shared collinear edges genuinely touch, so the boundary intersection is the
shared segment's endpoints. The three operations answer different questions and
are meant to be read together — e.g. *adjacent + no area overlap* vs.
*intersecting borders + overlapping area*.

## Complexity

Every operation is **O(1)** — a fixed number of edge or coordinate comparisons
per rectangle pair, independent of coordinate magnitude.

## Possible extensions

- **Rotated rectangles.** The segment-intersection primitive is already
  orientation-agnostic; generalizing containment and adjacency would mean
  working in each rectangle's local frame rather than comparing axis extents.
- **Overlap region & area.** Return the intersection rectangle and its area,
  not just boundary points.
- **Batch queries.** For many rectangles, replace pairwise checks with a sweep
  line or an R-tree spatial index to avoid O(n²) comparisons.
- **Property-based tests.** Use `hypothesis` to assert invariants such as
  symmetry (`a.adjacency(b) == b.adjacency(a)`) over random inputs.
