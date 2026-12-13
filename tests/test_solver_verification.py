"""Gate V2 (solver verification). Tolerances are fixed in prandtl_prop.verification; see docs/verification.md."""

from __future__ import annotations

import pytest

from prandtl_prop import config, locked_stations, verification
from prandtl_prop.aero.bemt import resample_stations


@pytest.fixture(scope="module")
def cases():
    return [verification.fpv10_case(), verification.thesis22_case()]


def test_legacy_locked_totals_pinned() -> None:
    """J1: the config constants equal the locked CSV sums to 1e-9 relative."""

    for case, thrust, torque in (
        ("MIL", config.LOCKED_MIL_THRUST_N, config.LOCKED_MIL_TORQUE_NM),
        ("GMT", config.LOCKED_GMT_THRUST_N, config.LOCKED_GMT_TORQUE_NM),
    ):
        rows = locked_stations.load_station_data(case)
        assert locked_stations.total_station_load(rows, "dT_N") == pytest.approx(thrust, rel=1.0e-9)
        assert locked_stations.total_station_load(rows, "dQ_Nm") == pytest.approx(torque, rel=1.0e-9)
    reduction = 100.0 * (1.0 - config.LOCKED_GMT_TORQUE_NM / config.LOCKED_MIL_TORQUE_NM)
    assert reduction == pytest.approx(config.LOCKED_TORQUE_REDUCTION_PCT, rel=1.0e-9)


def test_legacy_torque_split_matches_review() -> None:
    """J2 reference values: locked induced/profile split (Dec 11 review) to 1e-5 N m; parts close to the total."""

    expected = {"MIL": (0.709016, 0.150250), "GMT": (0.689542, 0.156862)}
    for case, (induced_ref, profile_ref) in expected.items():
        rows = locked_stations.load_station_data(case)
        induced, profile = locked_stations.torque_split(rows)
        assert induced == pytest.approx(induced_ref, abs=1.0e-5)
        assert profile == pytest.approx(profile_ref, abs=1.0e-5)
        assert induced + profile == pytest.approx(locked_stations.total_station_load(rows, "dQ_Nm"), abs=1.0e-6)


def test_legacy_tip_stations_are_flagged() -> None:
    """J3: the locked tip stations are flagged; the MIL tip sits on the F floor. A re-lock must clear these."""

    mil = locked_stations.station_quality_flags(locked_stations.load_station_data("MIL"))
    gmt = locked_stations.station_quality_flags(locked_stations.load_station_data("GMT"))
    assert (0.9997, "not converged") in mil and (0.9997, "tip-loss factor on the 0.05 floor") in mil
    assert gmt == [(0.9997, "not converged")]


def test_cosine_resampling_covers_the_span(cases) -> None:
    case = cases[0]
    stations = resample_stations(case.stations, case.op.radius_m, 80)
    span = case.op.radius_m - (case.stations.r_m[0] - 0.5 * case.stations.dr_m[0])
    assert stations.dr_m.sum() == pytest.approx(span, rel=1.0e-12)
    assert stations.dr_m[-1] < stations.dr_m[0]


def test_converged_trim_and_split(cases) -> None:
    for case in cases:
        stations = resample_stations(case.stations, case.op.radius_m, 80)
        _, result = verification._design(case, stations, case.polar)
        rows = verification.result_checks(case.name, "GMT", result)
        assert all(row["passed"] for row in rows), rows


def test_ideal_rotor_limit(cases) -> None:
    for case in cases:
        row = verification.ideal_rotor_check(case)
        assert row["passed"], row


def test_betz_optimality(cases) -> None:
    """Gate check: dQ'/dT' = lambda within 1% wherever the Cl cap is inactive (see docs/verification.md)."""

    for case in cases:
        row = verification.betz_marginal_check(case)
        assert row["passed"], row


def test_uniform_vi_departs_only_where_tip_loss_acts(cases) -> None:
    """Diagnostic: the drag-free optimum has uniform vi within 2% where F > 0.99 (from 0.25 R out); it departs near the tip."""

    from dataclasses import replace

    import numpy as np

    for case in cases:
        stations = resample_stations(case.stations, case.op.radius_m, 160)
        _, result = verification._design(case, stations, replace(case.polar, cd0=0.0, k=0.0))
        vi = np.array([s.vi_m_s for s in result.solutions])
        F = np.array([s.tip_loss for s in result.solutions])
        cl = np.array([s.cl for s in result.solutions])
        r_R = stations.r_m / case.op.radius_m
        free = (F > 0.99) & (cl < case.cl_limit - 1.0e-6) & (r_R >= verification.BETZ_SPAN[0])
        assert np.ptp(vi[free]) / vi[free].mean() < 0.02
        assert verification.betz_check(case)["value"] > 0.01


def test_station_count_converged(cases) -> None:
    for case in cases:
        _, checks = verification.station_study(case, counts=(80, 160))
        assert all(row["passed"] for row in checks), checks


def test_twist_grid_converged(cases) -> None:
    for case in cases:
        row = verification.twist_grid_check(case)
        assert row["passed"], row
