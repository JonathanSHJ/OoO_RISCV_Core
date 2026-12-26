#!/usr/bin/env python3
"""Test the checker: the clean log must pass, and every planted fault must be
caught at the right commit. Usage: selftest.py clean.log [seeds-per-kind]
"""
import random
import sys
from check import first_mismatch
from commitlog import read_log
from corrupt import KINDS, corrupt


def main(path, seeds=200):
    clean = read_log(path)
    failures = 0
    if not clean or first_mismatch(clean, list(clean)) is not None:
        print("FAIL: clean log did not pass")
        failures += 1
    for kind in KINDS:
        wrong = []
        for seed in range(seeds):
            bad, want = corrupt(kind, clean, random.Random(seed))
            got = first_mismatch(clean, bad)
            if got is None or got[0] != want:
                wrong.append(seed)
        failures += len(wrong)
        note = f"  seeds {wrong[:5]}" if wrong else ""
        print(f"{'FAIL' if wrong else 'ok':5}{kind:18}{seeds - len(wrong)}/{seeds} caught{note}")
    print("SELFTEST " + ("FAILED" if failures else "PASSED"))
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], *map(int, sys.argv[2:])))
