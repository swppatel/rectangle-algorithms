#!/usr/bin/env python3
"""Demonstrate the three rectangle operations on the exercise scenarios.

Run:  python demo.py
"""

from rectangles import Rectangle


def show(title: str, a: Rectangle, b: Rectangle) -> None:
    print(f"\n{title}")
    print(f"  A = {a}")
    print(f"  B = {b}")
    pts = a.intersection_points(b)
    print(f"  intersects?  {a.intersects(b)}  points={pts}")
    print(f"  A contains B? {a.contains(b)}   B contains A? {b.contains(a)}")
    print(f"  adjacency:   {a.adjacency(b).value}")


def main() -> None:
    print("=" * 60)
    print("Rectangle analysis demo")
    print("=" * 60)

    # Appendix 1 - Intersection
    show(
        "Intersection (overlapping borders)",
        Rectangle.from_corners(0, 0, 4, 3),
        Rectangle.from_corners(2, 1, 6, 5),
    )
    show(
        "No intersection (detached)",
        Rectangle.from_corners(0, 0, 2, 2),
        Rectangle.from_corners(5, 0, 7, 2),
    )

    # Appendix 2 - Containment
    show(
        "Containment (B wholly inside A)",
        Rectangle.from_corners(0, 0, 10, 10),
        Rectangle.from_corners(3, 3, 6, 6),
    )

    # Appendix 3 - Adjacency
    show(
        "Adjacent - PROPER",
        Rectangle.from_corners(0, 0, 4, 4),
        Rectangle.from_corners(4, 0, 8, 4),
    )
    show(
        "Adjacent - SUB_LINE",
        Rectangle.from_corners(0, 0, 4, 4),
        Rectangle.from_corners(4, 1, 7, 3),
    )
    show(
        "Adjacent - PARTIAL",
        Rectangle.from_corners(0, 0, 4, 4),
        Rectangle.from_corners(4, 2, 7, 6),
    )
    show(
        "Not adjacent",
        Rectangle.from_corners(0, 0, 4, 4),
        Rectangle.from_corners(5, 1, 7, 3),
    )


if __name__ == "__main__":
    main()
