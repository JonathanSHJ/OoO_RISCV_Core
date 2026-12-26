#!/usr/bin/env python3
"""Plant one fault in a clean log, imitating a hardware bug.

corrupt() also returns where the checker should stop. That position comes from
how the fault was planted, never from the checker, so the two are independent.
Usage: corrupt.py kind seed clean.log out.log
"""
import random
import sys
from commitlog import read_log, write_log


def flip(rng, h):
    """Flip one random bit of a hex string, keeping its width."""
    return f"{int(h, 16) ^ (1 << rng.randrange(4 * len(h))):0{len(h)}x}"


def other_reg(rng, c):
    return rng.choice([f"x{n}" for n in range(1, 32) if f"x{n}" != c.rd])


# Faults inside one line: (which lines qualify, how to change the line)
EDITS = {
    "wrong_value": (lambda c: c.rd, lambda g, c: c._replace(value=flip(g, c.value))),
    "wrong_rd": (lambda c: c.rd, lambda g, c: c._replace(rd=other_reg(g, c))),
    "lost_write": (lambda c: c.rd, lambda g, c: c._replace(rd=None, value=None)),
    "spurious_write": (lambda c: not c.rd,
                       lambda g, c: c._replace(rd=other_reg(g, c), value="00000000")),
    "wrong_store_addr": (lambda c: c.addr, lambda g, c: c._replace(addr=flip(g, c.addr))),
    "wrong_store_data": (lambda c: c.addr, lambda g, c: c._replace(data=flip(g, c.data))),
    "lost_store": (lambda c: c.addr, lambda g, c: c._replace(addr=None, data=None)),
    "wrong_pc": (lambda c: True, lambda g, c: c._replace(pc=flip(g, c.pc))),
    "wrong_inst": (lambda c: True, lambda g, c: c._replace(inst=flip(g, c.inst))),
}
# Faults that change which lines appear, or their order
MOVES = ["swapped_pair", "missing", "committed_twice", "wrong_path_extra",
         "ended_early", "extra_at_end"]
KINDS = list(EDITS) + MOVES


def corrupt(kind, log, rng):
    """Return (corrupted log, index where the checker should stop)."""
    log, n = list(log), len(log)
    if kind in EDITS:
        ok, edit = EDITS[kind]
        i = rng.choice([k for k in range(n) if ok(log[k])])
        log[i] = edit(rng, log[i])
        return log, i
    if kind == "ended_early":
        i = rng.randrange(n)
        return log[:i], i
    if kind == "extra_at_end":
        return log + [log[-1]], n
    # Skip identical neighbours: swapping or dropping those changes nothing there
    i = rng.choice([k for k in range(n - 1) if log[k] != log[k + 1]])
    if kind == "swapped_pair":
        log[i], log[i + 1] = log[i + 1], log[i]
        return log, i
    if kind == "missing":
        del log[i]
        return log, i
    if kind == "committed_twice":
        log.insert(i + 1, log[i])
        return log, i + 1
    if kind == "wrong_path_extra":
        log.insert(i, log[i]._replace(pc=f"{int(log[i].pc, 16) + 4:08x}"))
        return log, i
    raise ValueError(f"unknown kind {kind!r}, pick from: {', '.join(KINDS)}")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__ + "Kinds: " + ", ".join(KINDS))
    kind, seed, src, dst = sys.argv[1:]
    bad, at = corrupt(kind, read_log(src), random.Random(int(seed)))
    write_log(dst, bad)
    print(f"planted {kind}: checker should stop at commit {at + 1}")
