"""Gate V2: solver verification checks with fixed reference values and tolerances.

Each check returns a row ``{id, case, quantity, value, reference, tolerance, passed}``. The tolerances
were fixed in the pipeline proposal (2026-12-13) before any check was run; change them there, not
here, so a failing check cannot be "fixed" by loosening it.

Checks (proposal table, gate V2):

- ``converged``: every station's momentum residual is below 1e-6 of its own loading.
- ``trim``: trimmed thrust within 0.1% of target.
- ``split``: induced + profile torque equals total torque within 1e-9 relative.
- ``ideal_rotor``: drag-free, no tip loss, minimum-torque twist: P = T^1.5 / sqrt(2 rho A) within 0.5%,
  with A the annulus the blade sweeps (root cut-out excluded). With Cd = 0 the model gives P = sum(dT vi)
  exactly, so this checks that the separable solver finds the uniform-inflow (actuator disk) optimum.
- ``betz``: drag-free with tip loss: at every station from 0.25R to 0.95R whose Cl cap is inactive, the
  marginal torque per thrust dQ'/dT' equals lambda within 1% (the model's exact optimality condition).
  This replaced the original uniform-vi reference on 2026-12-13 (zeke's decision): with F depending on
  phi the optimum is not uniform vi near the tip. Uniform vi is still reported as a diagnostic.
- ``station_count``: GMT torque, and the GMT-minus-Betz torque difference, change by at most 0.05%
  and 0.05 percentage points between 80 and 160 cosine-spaced stations.
- ``twist_grid``: GMT torque changes by at most 0.02% when the fine twist step halves.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from prandtl_prop import config, geometry
from prandtl_prop.aero import gmt
from prandtl_prop.aero.bemt import BemtResult, BladeStations, OperatingPoint, resample_stations
from prandtl_prop.aero.polars import AnalyticPolar

TOL_CONVERGED_REL = 1.0e-6
TOL_TRIM_REL = 1.0e-3
TOL_SPLIT_REL = 1.0e-9
TOL_IDEAL_REL = 5.0e-3
TOL_BETZ_REL = 1.0e-2
BETZ_SPAN = (0.25, 0.95)
TOL_STATION_TORQUE_REL = 5.0e-4
TOL_STATION_DIFF_PP = 0.05
TOL_TWIST_GRID_REL = 2.0e-4
STATION_COUNTS = (20, 40, 80, 160)


@dataclass(frozen=True)
class VerificationCase:
    name: str
    stations: BladeStations
    op: OperatingPoint
    polar: AnalyticPolar
    target_thrust_N: float
    cl_limit: float


def fpv10_case() -> VerificationCase:
    """The 10 in tri-blade FPV design (designs/gmt_fpv10_tri.yaml) with its own analytic polar."""

    from prandtl_prop.design import load_design

    design = load_design(config.PROJECT_ROOT / "designs" / "gmt_fpv10_tri.yaml")
    spec, polar_spec = design.operating_point, design.aero.polar
    op = OperatingPoint(spec.radius_m, spec.blade_count, spec.rpm, spec.rho_kg_m3, spec.mu_air_kg_m_s, spec.v_inf_m_s)
    rows = geometry.load_geometry_csv(config.PROJECT_ROOT / design.geometry.stations_csv)
    polar = AnalyticPolar(
        polar_spec.cl_alpha_per_rad, polar_spec.alpha0_deg, polar_spec.cd0, polar_spec.k, polar_spec.cl_max, polar_spec.cl_min
    )
    return VerificationCase("fpv10_tri", BladeStations.from_rows(rows, op.radius_m), op, polar, spec.target_thrust_N, design.gmt.cl_limit)


def thesis22_case() -> VerificationCase:
    """The 22 in locked planform with an analytic stand-in polar (the MH115 tables are not in the repo)."""

    op = OperatingPoint(radius_m=config.DESIGN_RADIUS_M, blade_count=config.DESIGN_BLADE_COUNT, rpm=config.DESIGN_RPM)
    stations = BladeStations.from_rows(geometry.load_case_geometry("MIL"), op.radius_m)
    polar = AnalyticPolar(cl_alpha_per_rad=5.8, alpha0_deg=-2.5, cd0=0.011, k=0.006)
    return VerificationCase("thesis22_analytic", stations, op, polar, config.TARGET_THRUST_N, 1.2)


def _row(check: str, case: str, quantity: str, value: float, reference: float, tolerance: float, passed: bool) -> dict:
    return {
        "check": check,
        "case": case,
        "quantity": quantity,
        "value": float(value),
        "reference": float(reference),
        "tolerance": float(tolerance),
        "passed": bool(passed),
    }


def _design(case: VerificationCase, stations: BladeStations, polar, *, tip_loss: bool = True, fine_step_deg: float = 0.02):
    solution = gmt.design(
        stations, case.op, polar, case.target_thrust_N, cl_limit=case.cl_limit, tip_loss=tip_loss, fine_step_deg=fine_step_deg
    )
    result = gmt.evaluate(gmt.with_twist(stations, solution.twist_deg), case.op, polar, case.target_thrust_N, tip_loss=tip_loss)
    return solution, result


def result_checks(case_name: str, label: str, result: BemtResult) -> list[dict]:
    """Converged, trim and split checks on one solved rotor."""

    s = result.summary
    relative = [abs(sol.residual_N_m) / max(abs(sol.thrust_per_span_N_m), 1.0e-12) for sol in result.solutions]
    target = float(s.get("target_thrust_N", s["thrust_N"]))
    split_error = abs(s["induced_torque_Nm"] + s["profile_torque_Nm"] - s["torque_Nm"]) / s["torque_Nm"]
    trim_error = abs(s["thrust_N"] - target) / target
    worst = max(relative)
    return [
        _row("converged", case_name, f"{label}: max station residual / loading", worst, 0.0, TOL_CONVERGED_REL, worst <= TOL_CONVERGED_REL),
        _row("trim", case_name, f"{label}: |T - T_target| / T_target", trim_error, 0.0, TOL_TRIM_REL, trim_error <= TOL_TRIM_REL),
        _row("split", case_name, f"{label}: |Qi + Qp - Q| / Q", split_error, 0.0, TOL_SPLIT_REL, split_error <= TOL_SPLIT_REL),
    ]


def ideal_rotor_check(case: VerificationCase, count: int = 160) -> dict:
    stations = resample_stations(case.stations, case.op.radius_m, count)
    inviscid = replace(case.polar, cd0=0.0, k=0.0)
    _, result = _design(case, stations, inviscid, tip_loss=False)
    x0 = (stations.r_m[0] - 0.5 * stations.dr_m[0]) / case.op.radius_m
    area = case.op.disk_area_m2 * (1.0 - x0**2)
    thrust = float(result.summary["thrust_N"])
    ideal = thrust**1.5 / math.sqrt(2.0 * case.op.rho_kg_m3 * area)
    error = float(result.summary["power_W"]) / ideal - 1.0
    return _row("ideal_rotor", case.name, "P / (T^1.5 / sqrt(2 rho A_annulus)) - 1", error, 0.0, TOL_IDEAL_REL, abs(error) <= TOL_IDEAL_REL)


def betz_check(case: VerificationCase, count: int = 160) -> dict:
    stations = resample_stations(case.stations, case.op.radius_m, count)
    inviscid = replace(case.polar, cd0=0.0, k=0.0)
    _, result = _design(case, stations, inviscid, tip_loss=True)
    r_R = stations.r_m / case.op.radius_m
    vi = np.array([sol.vi_m_s for sol in result.solutions])
    band = vi[(r_R >= BETZ_SPAN[0]) & (r_R <= BETZ_SPAN[1])]
    spread = float((band.max() - band.min()) / band.mean())
    return _row(
        "betz_uniform_vi (diagnostic)",
        case.name,
        "(max - min) / mean of vi over 0.25-0.95 R",
        spread,
        0.0,
        TOL_BETZ_REL,
        spread <= TOL_BETZ_REL,
    )


def betz_marginal_check(case: VerificationCase, count: int = 160, step_deg: float = 0.01) -> dict:
    """Betz/optimality: at every station whose Cl cap is not active, dQ'/dT' (central difference in twist) equals lambda."""

    stations = resample_stations(case.stations, case.op.radius_m, count)
    inviscid = replace(case.polar, cd0=0.0, k=0.0)
    solution, _ = _design(case, stations, inviscid, tip_loss=True)
    betas = solution.twist_deg[:, None] + np.array([-step_deg, step_deg])[None, :]
    tables = gmt.station_tables(stations, case.op, inviscid, betas, tip_loss=True)
    marginal = (tables.torque_per_span_N[:, 1] - tables.torque_per_span_N[:, 0]) / (
        tables.thrust_per_span_N_m[:, 1] - tables.thrust_per_span_N_m[:, 0]
    )
    r_R = stations.r_m / case.op.radius_m
    free = (solution.cl < case.cl_limit - 1.0e-6) & (r_R >= BETZ_SPAN[0]) & (r_R <= BETZ_SPAN[1])
    spread = float(np.abs(marginal[free] / solution.lambda_m - 1.0).max())
    return _row(
        "betz",
        case.name,
        "max |dQ'/dT' / lambda - 1| over 0.25-0.95 R, Cl cap inactive",
        spread,
        0.0,
        TOL_BETZ_REL,
        spread <= TOL_BETZ_REL,
    )


def station_study(case: VerificationCase, counts: tuple[int, ...] = STATION_COUNTS) -> tuple[list[dict], list[dict]]:
    """GMT and Betz designs re-solved at each station count. Returns (study rows, checks)."""

    inviscid = replace(case.polar, cd0=0.0, k=0.0)
    study = []
    for count in counts:
        stations = resample_stations(case.stations, case.op.radius_m, count)
        _, gmt_result = _design(case, stations, case.polar)
        betz_solution = gmt.design(stations, case.op, inviscid, case.target_thrust_N, cl_limit=case.cl_limit)
        betz_result = gmt.evaluate(gmt.with_twist(stations, betz_solution.twist_deg), case.op, case.polar, case.target_thrust_N)
        q_gmt, q_betz = float(gmt_result.summary["torque_Nm"]), float(betz_result.summary["torque_Nm"])
        study.append(
            {
                "case": case.name,
                "stations": count,
                "gmt_torque_Nm": q_gmt,
                "gmt_induced_Nm": float(gmt_result.summary["induced_torque_Nm"]),
                "gmt_profile_Nm": float(gmt_result.summary["profile_torque_Nm"]),
                "betz_torque_Nm": q_betz,
                "betz_induced_Nm": float(betz_result.summary["induced_torque_Nm"]),
                "betz_profile_Nm": float(betz_result.summary["profile_torque_Nm"]),
                "gmt_minus_betz_pct": 100.0 * (q_gmt - q_betz) / q_betz,
                "converged": gmt_result.summary["nonconverged_station_count"] == 0
                and betz_result.summary["nonconverged_station_count"] == 0,
            }
        )
    by = {row["stations"]: row for row in study}
    torque_change = abs(by[80]["gmt_torque_Nm"] / by[160]["gmt_torque_Nm"] - 1.0)
    diff_change = abs(by[80]["gmt_minus_betz_pct"] - by[160]["gmt_minus_betz_pct"])
    checks = [
        _row(
            "station_count",
            case.name,
            "GMT torque, |Q80 / Q160 - 1|",
            torque_change,
            0.0,
            TOL_STATION_TORQUE_REL,
            torque_change <= TOL_STATION_TORQUE_REL,
        ),
        _row(
            "station_count",
            case.name,
            "GMT - Betz difference, |d80 - d160| (pp)",
            diff_change,
            0.0,
            TOL_STATION_DIFF_PP,
            diff_change <= TOL_STATION_DIFF_PP,
        ),
    ]
    return study, checks


def twist_grid_check(case: VerificationCase, count: int = 80) -> dict:
    stations = resample_stations(case.stations, case.op.radius_m, count)
    _, coarse = _design(case, stations, case.polar, fine_step_deg=0.02)
    _, fine = _design(case, stations, case.polar, fine_step_deg=0.01)
    change = abs(float(coarse.summary["torque_Nm"]) / float(fine.summary["torque_Nm"]) - 1.0)
    return _row(
        "twist_grid",
        case.name,
        "GMT torque, |Q(0.02 deg) / Q(0.01 deg) - 1|",
        change,
        0.0,
        TOL_TWIST_GRID_REL,
        change <= TOL_TWIST_GRID_REL,
    )


def run_all(cases: list[VerificationCase] | None = None) -> tuple[list[dict], list[dict]]:
    """Every V2 check on every case. Returns (checks, station study rows)."""

    cases = cases if cases is not None else [fpv10_case(), thesis22_case()]
    checks: list[dict] = []
    study: list[dict] = []
    for case in cases:
        stations = resample_stations(case.stations, case.op.radius_m, 80)
        _, gmt_result = _design(case, stations, case.polar)
        checks += result_checks(case.name, "GMT, 80 stations", gmt_result)
        checks.append(ideal_rotor_check(case))
        checks.append(betz_check(case))
        checks.append(betz_marginal_check(case))
        rows, station_checks = station_study(case)
        study += rows
        checks += station_checks
        checks.append(twist_grid_check(case))
    return checks, study


def write_report(checks: list[dict], study: list[dict], directory: Path) -> Path:
    import csv
    import json

    directory.mkdir(parents=True, exist_ok=True)
    for name, rows in (("v2_checks.csv", checks), ("v2_station_study.csv", study)):
        with (directory / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    gate = [row for row in checks if "(diagnostic)" not in row["check"]]
    summary = {
        "gate": "V2",
        "passed": all(row["passed"] for row in gate),
        "failed": [row for row in gate if not row["passed"]],
        "diagnostics": [row for row in checks if "(diagnostic)" in row["check"]],
    }
    (directory / "v2_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return directory
