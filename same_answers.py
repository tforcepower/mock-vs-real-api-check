#!/usr/bin/env python3
"""same_answers.py - does your fake answer like the real thing?

compare(real, fake, cases) asks both the same questions and gives a table. A case is a name and a function that gets one
client and uses it. What counts is what your program would see: the value that comes back, or the class of the exception.

    python3 demo.py          a small shop server on this computer, its real client and a typical fake

Python 3.10 or newer, no other packages."""


def answer(client, case):
    """What the caller sees: ('gives', value) or ('raises', class name)."""
    try:
        return "gives", case(client)
    except Exception as error:                              # noqa: BLE001 - every exception is an answer here
        return "raises", type(error).__name__


def compare(real, fake, cases):
    """[(name, real answer, fake answer, equal)]. real and fake are functions that make a fresh client for each case."""
    rows = []
    for name, case in cases:
        a, b = answer(real(name), case), answer(fake(name), case)
        rows.append((name, a, b, a == b))
    return rows


def table(rows):
    text = lambda x: f"{x[0]} {x[1]!r}" if x[0] == "gives" else f"{x[0]} {x[1]}"
    lines = [("CASE", "THE REAL CLIENT", "THE FAKE", "")] + [
        (name, text(a), text(b), "same" if equal else "DIFFERENT") for name, a, b, equal in rows]
    width = [max(len(line[i]) for line in lines) for i in range(3)]
    return "\n".join("  ".join(cell.ljust(w) for cell, w in zip(line, width)) + "  " + line[3] for line in lines)
