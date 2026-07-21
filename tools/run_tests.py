#!/usr/bin/env python3
"""Minimal dependency-free runner for this repository's pytest-style tests."""
from __future__ import annotations

import importlib.util
import inspect
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    failures = []
    total = 0
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        for name, fn in inspect.getmembers(module, inspect.isfunction):
            if not name.startswith("test_"):
                continue
            total += 1
            try:
                fn()
            except Exception as exc:  # noqa: BLE001 - show exact failing test.
                failures.append(f"{path.name}::{name}: {exc}")
    if failures:
        raise SystemExit("Test runner failed:\n- " + "\n- ".join(failures))
    print(f"Test runner passed: {total} tests.")


if __name__ == "__main__":
    main()
