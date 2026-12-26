"""Commit log format shared by all the tools.

One line per committed instruction, oldest first:
    <pc> <inst> [x<rd>=<value>] [mem[<addr>]=<data>]
    80000010 02b50633 x12=0000002a
    80000018 00c6a023 mem[80001048]=0000002a

All numbers are hex except the register number. Store data has 2, 4 or 8
digits for sb, sh, sw. Writes to x0 are not logged, because they change nothing.
"""
import re
from typing import NamedTuple, Optional


class Commit(NamedTuple):
    pc: str
    inst: str
    rd: Optional[str] = None     # "x12"
    value: Optional[str] = None
    addr: Optional[str] = None   # stores only
    data: Optional[str] = None

    def __str__(self):
        s = f"{self.pc} {self.inst}"
        if self.rd is not None:
            s += f" {self.rd}={self.value}"
        if self.addr is not None:
            s += f" mem[{self.addr}]={self.data}"
        return s


LINE = re.compile(
    r"([0-9a-f]{8}) ([0-9a-f]{8})"
    r"(?: (x(?:[1-9]|[12]\d|3[01]))=([0-9a-f]{8}))?"
    r"(?: mem\[([0-9a-f]{8})\]=([0-9a-f]{8}|[0-9a-f]{4}|[0-9a-f]{2}))?")


def read_log(path):
    """Read a log. A malformed line is an error, never silently skipped."""
    commits = []
    with open(path) as f:
        for n, line in enumerate(f, 1):
            m = LINE.fullmatch(line.strip())
            if not m:
                raise ValueError(f"{path}:{n}: malformed line: {line.strip()!r}")
            commits.append(Commit(*m.groups()))
    return commits


def write_log(path, commits):
    with open(path, "w") as f:
        for c in commits:
            f.write(f"{c}\n")
