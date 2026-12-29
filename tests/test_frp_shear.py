# MIT License
# Copyright (c) Albert Pamonag Engineering Consultancy

"""FRP shear strengthening tests -- concretedesignpy.calculators.frp_shear."""

import pytest

from concretedesignpy.calculators.frp_shear import frp_shear_strengthening

BEAM = dict(
    n=1, tf=0.165, wf=100, sf=200, Ef=230000, eps_fu_star=0.015, CE=0.95,
    alpha=90, fc=28, dfv=400, wrap="U",
)


def test_phi_applies_to_concrete_and_steel():
    """ACI 440.2R-17: phi*Vn = phi*(Vc + Vs + psi_f*Vf)."""
    r = frp_shear_strengthening(**BEAM, shear_conc=100, shear_steel=100)
    expected = 0.75 * (100 + 100 + r["psi"] * r["Vf"])
    assert r["total_capacity"] == pytest.approx(expected)


def test_demand_above_the_factored_capacity_fails():
    r = frp_shear_strengthening(
        **BEAM, shear_demand=200, shear_conc=100, shear_steel=100)
    assert r["ratio"] > 1.0
    assert r["overall_pass"] is False
