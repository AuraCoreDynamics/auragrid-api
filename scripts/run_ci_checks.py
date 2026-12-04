#!/usr/bin/env python3
"""
Local CI verification script for auragrid-api.

Mirrors the exact checks performed by GitHub Actions CI:
  1. Test suite execution (pytest tests/ -v)
  2. Package distribution build (python -m build)
  3. Package metadata check (twine check dist/*)
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_step(name: str, cmd: list[str]) -> bool:
    print(f"\n{'=' * 60}")
    print(f"==> Step: {name}")
    print(f"==> Command: {' '.join(cmd)}")
    print(f"{'=' * 60}\n")
    env = os.environ.copy()
    existing_py_path = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{REPO_ROOT / 'src'}{os.pathsep}{existing_py_path}" if existing_py_path else str(REPO_ROOT / "src")
    existing_addopts = env.get("PYTEST_ADDOPTS", "")
    if "-p no:napari" not in existing_addopts:
        env["PYTEST_ADDOPTS"] = f"{existing_addopts} -p no:napari".strip()
    res = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env)
    if res.returncode != 0:
        print(f"\n[FAILED] Step '{name}' exited with code {res.returncode}")
        return False
    print(f"\n[PASSED] Step '{name}' succeeded.")
    return True


def main() -> int:
    dist_dir = REPO_ROOT / "dist"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)

    steps = [
        ("Ruff Lint", [sys.executable, "-m", "ruff", "check", "src/", "tests/", "scripts/"]),
        ("Unit Tests (Pytest)", [sys.executable, "-m", "pytest", "tests/", "-v"]),
        ("Package Build", [sys.executable, "-m", "build"]),
    ]

    for name, cmd in steps:
        if not run_step(name, cmd):
            print("\n❌ CI pre-push verification failed. Fix errors above before pushing.")
            return 1

    dist_files = [str(p) for p in sorted(dist_dir.glob("*")) if p.is_file()]
    if not dist_files or not run_step("Package Validation (Twine)", [sys.executable, "-m", "twine", "check", *dist_files]):
        print("\n❌ CI pre-push verification failed. Fix errors above before pushing.")
        return 1

    print("\n✅ All CI checks passed successfully! Ready for push.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
