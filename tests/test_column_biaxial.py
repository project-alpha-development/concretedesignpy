"""
Load contour and capacity check of the biaxial column
=====================================================
"""

import math

import pytest

from concretedesignpy.calculators.column_biaxial import (
    _generate_bar_coords_2d,
    check_biaxial_capacity,
    extract_contour_at_pu,
    generate_biaxial_diagram,
)


@pytest.fixture(scope="module", params=[(400, 400, 4, 4), (300, 900, 2, 6)])
def column(request):
    b, h, nx, ny = request.param
    bars = _generate_bar_coords_2d(b, h, 40, 10, 25, nx, ny)
    return generate_biaxial_diagram(
        fc=28, fy=415, b=b, h=h, bar_coords_2d=bars,
        bar_areas=[math.pi * 25 ** 2 / 4] * len(bars),
    )


def test_contour_goes_round_once(column):
    pts = extract_contour_at_pu(column, 1000)
    angles = [p["theta_deg"] for p in pts[:-1]]
    assert angles == sorted(angles)
    steps = [
        math.remainder(
            math.atan2(q["muy"], q["mux"]) - math.atan2(p["muy"], p["mux"]),
            2 * math.pi,
        )
        for p, q in zip(pts, pts[1:])
    ]
    # one full turn, never back
    assert abs(sum(steps)) == pytest.approx(2 * math.pi, abs=1e-6)
    assert sum(map(abs, steps)) == pytest.approx(2 * math.pi, abs=1e-6)


def test_points_of_the_contour_are_their_own_capacity(column):
    for p in extract_contour_at_pu(column, 1000):
        cap = check_biaxial_capacity(column, 1000, p["mux"], p["muy"])
        assert cap["capacity_mn"] == pytest.approx(
            math.hypot(p["mux"], p["muy"]), abs=0.02)


@pytest.mark.parametrize("deg", range(0, 91, 3))
def test_same_capacity_in_all_quadrants(column, deg):
    # b, h and the bars are symmetric, so the signs of Mux and Muy do not matter
    mux = 100 * math.cos(math.radians(deg))
    muy = 100 * math.sin(math.radians(deg))
    caps = [
        check_biaxial_capacity(column, 1000, sx * mux, sy * muy)["capacity_mn"]
        for sx in (1, -1) for sy in (1, -1)
    ]
    assert caps[0] > 50
    assert caps == pytest.approx([caps[0]] * 4, rel=2e-3)
