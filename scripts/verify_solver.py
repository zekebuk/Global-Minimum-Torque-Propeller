"""Gate V2: run every solver verification check and write outputs/verification/. Exit 1 if the gate fails."""

from __future__ import annotations

import sys

from prandtl_prop import config, verification


def main() -> int:
    checks, study = verification.run_all()
    directory = verification.write_report(checks, study, config.PROJECT_ROOT / "outputs" / "verification")
    for row in checks:
        print(
            f"{'PASS' if row['passed'] else 'FAIL'}  {row['case']:<18} {row['check']:<26} {row['value']:.3e}  (tol {row['tolerance']:g})  {row['quantity']}"
        )
    gate = [row for row in checks if "(diagnostic)" not in row["check"]]
    passed = all(row["passed"] for row in gate)
    print(f"Gate V2: {'PASS' if passed else 'FAIL'} ({sum(r['passed'] for r in gate)}/{len(gate)} approved checks). Report: {directory}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
