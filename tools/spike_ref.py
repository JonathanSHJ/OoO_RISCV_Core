#!/usr/bin/env python3
"""Run an ELF on Spike and save a clean reference log.

Drops Spike's boot ROM lines, and stops at the first nonzero store to tohost.
Usage: spike_ref.py prog.elf out.log
"""
import re
import subprocess
import sys
from commitlog import Commit, write_log

HEAD = re.compile(r"core +0: \d 0x([0-9a-f]{8}) \(0x([0-9a-f]{8})\)(.*)")
REG = re.compile(r"\b(x\d+) +0x([0-9a-f]{8})\b")
STORE = re.compile(r"\bmem 0x([0-9a-f]{8}) 0x([0-9a-f]+)")  # loads have no data


def symbols(elf):
    out = subprocess.run(["riscv64-elf-nm", elf], check=True,
                         capture_output=True, text=True).stdout
    return {f[2]: f[0][-8:] for f in map(str.split, out.splitlines()) if len(f) == 3}


def main(elf, out):
    sym = symbols(elf)
    raw = out + ".spike"
    run = subprocess.run(["spike", "--isa=rv32im", "--log-commits",
                          f"--log={raw}", elf], timeout=60)
    if run.returncode != 0:
        sys.exit(f"spike_ref: {elf} failed on Spike (exit {run.returncode})")

    commits, started = [], False
    with open(raw) as f:
        for line in f:
            m = HEAD.match(line)
            if not m:
                sys.exit(f"spike_ref: cannot parse: {line.strip()!r}")
            pc, inst, rest = m.groups()
            started = started or pc == sym["_start"]
            if not started:
                continue
            reg, store = REG.search(rest), STORE.search(rest)
            commits.append(Commit(pc, inst, *(reg.groups() if reg else (None, None)),
                                  *(store.groups() if store else (None, None))))
            if store and store[1] == sym["tohost"] and int(store[2], 16):
                write_log(out, commits)
                print(f"spike_ref: {len(commits)} commits -> {out}")
                return
    sys.exit("spike_ref: program never wrote tohost")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
