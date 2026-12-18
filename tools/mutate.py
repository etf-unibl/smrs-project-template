#!/usr/bin/env python3
"""mutate.py - minimal mutation testing for C modules (SMRS course).

Creates one mutant at a time in a production source file (operator / constant
replacement), rebuilds, runs the tests and counts how many mutants the tests
kill. A surviving mutant points to a missing or weak test.

  python tools/mutate.py --source path/to/module.c \
      --build "cmake --build --preset host-debug" \
      --test  "ctest --preset host-debug -R lab08_" \
      [--report mutation-report.md] [--max 200]

The source file is always restored, also on Ctrl-C.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

OPERATORS = [
    (r"<=", "<"), (r">=", ">"), (r"(?<![<>=!])<(?![<=])", "<="), (r"(?<![<>=-])>(?![>=])", ">="),
    (r"==", "!="), (r"!=", "=="), (r"&&", "||"), (r"\|\|", "&&"),
    (r"(?<![+\w])\+(?![+=])", "-"), (r"(?<![-\w>])-(?![->=])", "+"),
    (r"\+\+", "--"), (r"\btrue\b", "false"), (r"\bfalse\b", "true"),
    (r"\b0U\b", "1U"), (r"\b1U\b", "0U"), (r"\b2U\b", "1U"),
    (r"%", "/"),
]


def code_spans(text):
    """Yield (start, end) of code regions, skipping comments, strings and preprocessor lines."""
    pattern = re.compile(
        r"//[^\n]*"                  # line comment
        r"|/\*.*?\*/"                # block comment
        r'|"(?:\\.|[^"\\])*"'        # string literal
        r"|'(?:\\.|[^'\\])*'"        # character literal
        r"|^\s*#[^\n]*",             # preprocessor line
        re.S | re.M,
    )
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            yield pos, m.start()
        pos = m.end()
    if pos < len(text):
        yield pos, len(text)


def mutants(text):
    for a, b in code_spans(text):
        seg = text[a:b]
        for pat, rep in OPERATORS:
            for m in re.finditer(pat, seg):
                s, e = a + m.start(), a + m.end()
                line = text.count("\n", 0, s) + 1
                yield line, m.group(0), rep, text[:s] + rep + text[e:]


def run(cmd, timeout):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--build", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--report")
    ap.add_argument("--max", type=int, default=500)
    ap.add_argument("--timeout", type=int, default=60)
    a = ap.parse_args()

    src = Path(a.source)
    original = src.read_text(encoding="utf-8")
    backup = src.with_suffix(src.suffix + ".mutate-backup")
    if not (run(a.build, a.timeout * 5) and run(a.test, a.timeout)):
        sys.exit("mutate: the unmodified code does not build or its tests fail - fix that first")
    shutil.copyfile(src, backup)  # only after the baseline: nothing to clean up if it fails

    killed, survived, stillborn = 0, [], 0
    try:
        for i, (line, old, new, text) in enumerate(mutants(original)):
            if i >= a.max:
                break
            src.write_text(text, encoding="utf-8")
            if not run(a.build, a.timeout * 5):
                stillborn += 1
                status = "stillborn"
            elif run(a.test, a.timeout):
                survived.append((line, old, new))
                status = "SURVIVED"
            else:
                killed += 1
                status = "killed"
            print(f"{src.name}:{line}: {old!r} -> {new!r}: {status}")
    finally:
        src.write_text(original, encoding="utf-8")
        backup.unlink(missing_ok=True)
        run(a.build, a.timeout * 5)

    total = killed + len(survived)
    score = killed / total if total else 0.0
    summary = f"mutation score: {killed}/{total} = {score:.0%} (stillborn: {stillborn})"
    print("\n" + summary)
    if a.report:
        lines = [f"# Mutation report – {src}", "", f"**{summary}**", "", "| Line | Original | Mutant |", "|---|---|---|"]
        lines += [f"| {l} | `{o}` | `{n}` |" for l, o, n in survived]
        Path(a.report).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
