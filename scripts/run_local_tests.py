#!/usr/bin/env python
"""Run unit tests locally without Docker."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], cwd: Path) -> int:
    print(f"\n>>> {' '.join(cmd)}  (cwd={cwd.name})")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    result = subprocess.run(cmd, cwd=cwd, env=env)
    return result.returncode


def main() -> int:
    py = sys.executable
    codes = []

    # Draw algorithm (pure Python)
    codes.append(
        run(
            [py, "-c", """
import uuid, sys
sys.path.insert(0, r'%s')
from events_app.draw import compute_secret_santa_assignments, DrawError
ids = [uuid.uuid4() for _ in range(5)]
m = compute_secret_santa_assignments(ids)
assert all(s != r for s, r in m.items())
try:
    compute_secret_santa_assignments([uuid.uuid4()])
except DrawError:
    pass
else:
    raise SystemExit(1)
print('draw: OK')
""" % (ROOT / "services" / "events")],
            cwd=ROOT / "services" / "events",
        )
    )

    # User service pytest
    codes.append(run([py, "-m", "pytest", "users/tests/", "-v"], cwd=ROOT / "services" / "user"))

    # Events draw pytest
    codes.append(run([py, "-m", "pytest", "events_app/tests/test_draw.py", "-v"], cwd=ROOT / "services" / "events"))

    if any(c != 0 for c in codes):
        print("\nFAILED: some tests did not pass")
        return 1
    print("\nAll local tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
