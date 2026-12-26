#!/usr/bin/env python3
"""Compare a core's commit log with the Spike reference. Stops at the first
mismatch. Exit code: 0 = match, 1 = mismatch, 2 = unusable log.
Usage: check.py ref.log core.log
"""
import sys
from commitlog import Commit, read_log


def first_mismatch(ref, core):
    """Return (index, reason) for the first difference, or None if identical."""
    for i, (r, c) in enumerate(zip(ref, core)):
        bad = [f"{name}: expected {a}, got {b}"
               for name, a, b in zip(Commit._fields, r, c) if a != b]
        if bad:
            return i, "; ".join(bad)
    if len(core) < len(ref):
        return len(core), "core log ended early (hang, or missing commits)"
    if len(core) > len(ref):
        return len(ref), "core committed extra instructions after the end"
    return None


def main(ref_path, core_path):
    try:
        ref, core = read_log(ref_path), read_log(core_path)
        if not ref:
            raise ValueError(f"{ref_path}: reference log is empty")
    except (OSError, ValueError) as e:
        print(f"ERROR: {e}")
        return 2
    miss = first_mismatch(ref, core)
    if miss is None:
        print(f"PASS: {len(ref)} commits match")
        return 0
    i, why = miss
    print(f"FAIL at commit {i + 1}: {why}")
    for k in range(max(0, i - 3), i):
        print(f"    ok        {ref[k]}")
    print(f"    expected  {ref[i] if i < len(ref) else '(end of program)'}")
    print(f"    got       {core[i] if i < len(core) else '(end of log)'}")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
