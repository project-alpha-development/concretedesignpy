# MIT License
# Copyright (c) Albert Pamonag Engineering Consultancy

"""FRP shear strengthening tests -- concretedesignpy.calculators.frp_shear."""

import pytest

from concretedesignpy.calculators.frp_shear import frp_shear_strengthening

BEAM = dict(
    n=1, tf=0.165, wf=100, sf=200, Ef=230000, eps_fu_star=0.015, CE=0.95,
    alpha=90, fc=28, dfv=400, wrap="U",
)


# Le = 23300 / (0.165 * 230000)**0.58 = 51.453 mm, k1 = (28/27)**(2/3) = 1.02454,
# efu = 0.95 * 0.015 = 0.01425, Afv = 2 * 0.165 * 100 = 33 mm2, and then
#   U: k2 = (400 - Le)/400   = 0.8714, eps_fe = k1*k2*Le/11900 = 0.003860
#   S: k2 = (400 - 2*Le)/400 = 0.7427, eps_fe = k1*k2*Le/11900 = 0.003290
#   Vf = 33 * eps_fe * 230000 * 400/200 / 1000 = 58.60 and 49.95 kN
@pytest.mark.parametrize("wrap, Vf, total", [("U", 58.60, 187.36), ("S", 49.95, 181.84)])
def test_capacity_by_hand(wrap, Vf, total):
    """ACI 440.2R-17: phi*Vn = 0.75*(120 + 80 + 0.85*Vf)."""
    r = frp_shear_strengthening(
        **{**BEAM, "wrap": wrap}, shear_demand=150, shear_conc=120, shear_steel=80)
    assert r["Vf"] == pytest.approx(Vf, abs=0.01)
    assert r["total_capacity"] == pytest.approx(total, abs=0.01)
    assert r["ratio"] == pytest.approx(150 / total, abs=1e-4)
    assert r["overall_pass"] is True


def test_demand_above_the_factored_capacity_fails():
    r = frp_shear_strengthening(
        **BEAM, shear_demand=200, shear_conc=100, shear_steel=100)
    assert r["ratio"] > 1.0
    assert r["overall_pass"] is False


def test_no_capacity_fails():
    """Two-sided strips shorter than 2*Le do not bond, and nothing else resists."""
    r = frp_shear_strengthening(**{**BEAM, "wrap": "S", "dfv": 100}, shear_demand=10)
    assert r["Vf"] == 0.0
    assert r["overall_pass"] is False
