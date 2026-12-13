# Gate V2: solver verification

Gate V2 checks that the BEMT and minimum-torque solver computes the model correctly. It does not
check that the model matches the real rotor. That is gates V3 (higher fidelity) and V4 (thrust stand).
The tolerances were set in the pipeline proposal (2026-12-13) before any check was run.

```bash
python scripts/verify_solver.py     # writes outputs/verification/, exits 1 if the gate fails
pytest -q tests/test_solver_verification.py
```

## Result (2026-12-13)

**Gate V2: PASS, 16 of 16 checks.** The Betz check was changed on 2026-12-13 by zeke's decision. The
first reference, uniform induced velocity, failed because it was the wrong reference (see below).

Cases:

- `fpv10_tri`: the 10 in tri-blade design (designs/gmt_fpv10_tri.yaml) with its analytic polar.
- `thesis22_analytic`: the 22 in locked planform with an analytic stand-in polar
  (Cl_alpha = 5.8 /rad, alpha0 = -2.5 deg, cd = 0.011 + 0.006 Cl^2). The MH115 tables are not in the repo.

| Check | Reference | Tolerance | fpv10_tri | thesis22_analytic |
| --- | --- | --- | --- | --- |
| Station residual / loading, max | 0 | 1e-6 | 8.4e-13 | 1.1e-12 |
| Trim error | target thrust | 1e-3 | 1.3e-16 | 0 |
| Induced + profile - total, relative | 0 | 1e-9 | 1.6e-16 | 0 |
| Ideal rotor: P / (T^1.5 / sqrt(2 rho A)) - 1 | 0 | 5e-3 | 2.4e-7 | 3.8e-5 |
| Betz: max dQ'/dT' / lambda - 1 (Cl cap inactive, 0.25-0.95 R) | 0 | 1e-2 | 8.9e-4 | 1.3e-3 |
| GMT torque, 80 vs 160 stations | 0 | 5e-4 | 2.3e-5 | 2.5e-5 |
| GMT - Betz difference, 80 vs 160 stations (pp) | 0 | 0.05 | 9.1e-5 | 1.9e-5 |
| GMT torque, twist step 0.02 vs 0.01 deg | 0 | 2e-4 | 1.1e-7 | 9.2e-7 |
| Diagnostic, not gated: vi spread over 0.25-0.95 R | 0 | (1e-2) | 5.0e-2 | 7.1e-2 |

Full rows: `outputs/verification/v2_checks.csv`; station study: `outputs/verification/v2_station_study.csv`.

## Why the Betz reference changed

The first reference was "induced velocity uniform from 0.25 R to 0.95 R". In this model the drag-free
optimum gives P' = T' vi exactly, and T' = 4 pi rho r F vi^2. If F were constant, the optimum would have
uniform vi. But F depends on the inflow angle, so near the tip the optimum moves away from uniform vi.
The data show this: vi is uniform within 0.7% (fpv10) and 1.6% (22 in) where F > 0.99. It falls to
0.96 and 0.95 of the mean at 0.95 R, where F = 0.85 and 0.70.

The model's own optimality condition is that every station has the same marginal torque per thrust,
dQ'/dT' = lambda, where the Cl cap is not active. That holds within 0.13% on both cases. zeke approved it
as the gate check on 2026-12-13. Uniform vi stays in the report as a diagnostic. A test checks that vi is
uniform within 2% from 0.25 R out, where F > 0.99 and the Cl cap is inactive.

## What the station study shows (model result, not a verification check)

With a quadratic-drag polar, the exact minimum-torque twist beats the Betz (drag-free) twist by only
0.054% (10 in) and 0.0025% (22 in), converged to 1e-4 pp. The locked thesis gain of 1.5% was measured
against a heuristic baseline. Twist shape alone is a small lever under this polar. A real polar with a
laminar drag bucket can change this. Package 2 (committed XFOIL polars at three transition settings)
will measure it.

Uncertainty: numerical error in these torques is below 3e-5 relative (station and twist-grid studies).
The model error is not known until gates V3 and V4.

## Not in this package

- "Search is not stuck" (3 starts agree within 0.1%) needs the outer search (package 3).
- Re-lock of the 22 in pair needs the MH115, A-series and S4310 polars (package 2).
