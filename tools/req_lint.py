#!/usr/bin/env python3
"""req_lint.py - quality checks for requirement tables (SMRS course, Session 4).

Reads the Markdown requirement tables used by tools/trace.py:
    | ID | Requirement | Derived from | Integrity | Verification |
IDs look like SYS-<AREA>-001 (system) and SWR-<AREA>-001 (software).

Errors (non-zero exit):
  E1  duplicate ID
  E2  not exactly one "shall"
  E3  non-binding word (should, may, might, could, will, can)
  E4  vague or ambiguous wording (quickly, user-friendly, and/or, TBD, ...); precise domain terms such
      as "safe state", "fail-safe", "safe mode", "normal mode" or "normal operation" are allowed
  E5  sentence does not follow an EARS pattern:
        [Where <feature>,] [While <state>,] [When <trigger>, | If <condition>, then] the <system> shall <response>.
  E6  integrity is not QM, SIL 1-4, ASIL A-D, DAL A-E or Class A-C
  E7  verification method is not test, analysis, review, inspection or demonstration
  E8  too few requirements (--min-sys, --min-swr) or an EARS pattern is never used (--patterns)
Warnings (reported, exit code unaffected):
  W1  a number without a unit (e.g. "85" instead of "85.0 °C")

  python3 tools/req_lint.py --file docs/01-requirements.md [--min-sys 6] [--min-swr 10] [--patterns when,while,if]
"""
import argparse
import re
import sys
from pathlib import Path

ID = r"(?:SYS|SWR)-[A-Z0-9]+-\d{3}"
ROW_RE = re.compile(r"^\|\s*\**(" + ID + r")\**\s*\|(.*)$")

NON_BINDING = ["should", "may", "might", "could", "will", "can"]
VAGUE = ["quickly", "fast", "slow", "as fast as possible", "as soon as possible", "user-friendly", "user friendly",
         "easy", "easily", "simple", "appropriate", "appropriately", "adequate", "sufficient", "safe", "safely",
         "clearly", "normal", "normally", "robust", "efficient", "flexible", "several", "some", "etc", "and/or",
         "tbd", "tbc", "approximately", "about", "minimal", "maximal", "optimal", "if possible", "if necessary",
         "as required", "right", "proper", "properly", "reasonable", "good"]
DOMAIN_TERMS = re.compile(r"\bsafe states?\b|\bfail-safe\b|\bsafe modes?\b|\bnormal (?:operating )?modes?\b"
                          r"|\bnormal operation\b")
EARS = re.compile(r"^(?:Where .+?, )?(?:While .+?, )?(?:[Ww]hen .+?, |If .+?, then )?"
                  r"[Tt]he .*?\bshall\b .+\.$")
INTEGRITY = re.compile(r"^(QM|SIL ?[1-4]|ASIL ?[A-D]|DAL ?[A-E]|Class [A-C])$", re.I)
METHODS = {"test", "analysis", "review", "inspection", "demonstration"}
UNITS = (r"(?:°C|K|ms|µs|us|ns|s|min|h|Hz|kHz|MHz|%|V|mV|A|mA|W|Ω|ohm|bit|bits|byte|bytes|B|kB|LSB|"
         r"samples?|steps?|times|cycles?|ppm|m|mm|cm|km/h|bar|Pa|kPa|rpm)(?!\w)")
NUMBER = re.compile(r"(?<![\w.\-])(\d+(?:\.\d+)?)(?![\w.])")


def parse(path: Path):
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = ROW_RE.match(line)
        if m:
            cells = [c.strip() for c in m.group(2).split("|")]
            cells += [""] * (4 - len(cells))
            rows.append({"line": n, "id": m.group(1), "text": cells[0], "derived": cells[1],
                         "integrity": cells[2], "method": cells[3]})
    return rows


def lint(rows, min_sys=0, min_swr=0, patterns=()):
    errors, warnings, seen = [], [], set()
    for r in rows:
        where = f"{r['id']} (line {r['line']})"
        t = re.sub(r"\*\*|`", "", r["text"]).strip()
        low = t.lower()
        if r["id"] in seen:
            errors.append(f"E1 {where}: duplicate ID")
        seen.add(r["id"])
        n_shall = len(re.findall(r"\bshall\b", low))
        if n_shall != 1:
            errors.append(f"E2 {where}: {n_shall} x 'shall' - write exactly one requirement per row")
        for w in NON_BINDING:
            if re.search(rf"\b{w}\b", low):
                errors.append(f"E3 {where}: non-binding word '{w}' - use 'shall'")
        domain_free = DOMAIN_TERMS.sub(" ", low)  # "safe state", "normal mode" are precise terms
        for w in VAGUE:
            if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", domain_free):
                errors.append(f"E4 {where}: vague or ambiguous '{w}' - quantify or split")
        if not EARS.match(t):
            errors.append(f"E5 {where}: not an EARS sentence ([Where ..,] [While ..,] [When .., | If .., then] "
                          f"the <system> shall <response>.)")
        if not INTEGRITY.match(r["integrity"]):
            errors.append(f"E6 {where}: integrity '{r['integrity']}' - use QM or SIL 1-4 (ASIL, DAL, Class also accepted)")
        if r["method"].lower() not in METHODS:
            errors.append(f"E7 {where}: verification '{r['method']}' - use one of {', '.join(sorted(METHODS))}")
        for m in NUMBER.finditer(t):
            if not re.match(r"\s*(?:[a-z]+\s+){0,2}" + UNITS, t[m.end():]) and not re.match(r"\s*[x×*/+−)-]", t[m.end():]):
                warnings.append(f"W1 {where}: number '{m.group(1)}' without a unit")
    n_sys = sum(1 for r in rows if r["id"].startswith("SYS-"))
    n_swr = sum(1 for r in rows if r["id"].startswith("SWR-"))
    if n_sys < min_sys:
        errors.append(f"E8 only {n_sys} system requirements (SYS-...), at least {min_sys} expected")
    if n_swr < min_swr:
        errors.append(f"E8 only {n_swr} software requirements (SWR-...), at least {min_swr} expected")
    swr_text = [re.sub(r"\*\*|`", "", r["text"]) for r in rows if r["id"].startswith("SWR-")]
    for p in patterns:
        if not any(re.search(rf"(?:^|, ){p} ", t, re.I) for t in swr_text):
            errors.append(f"E8 no software requirement uses the EARS '{p.capitalize()}' pattern")
    return errors, warnings, n_sys, n_swr


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", default="docs/01-requirements.md")
    ap.add_argument("--min-sys", type=int, default=0)
    ap.add_argument("--min-swr", type=int, default=0)
    ap.add_argument("--patterns", default="", help="comma-separated EARS keywords that SWRs must use, e.g. when,while,if")
    ap.add_argument("--no-fail", action="store_true", help="report findings but exit 0 (for informational build targets)")
    a = ap.parse_args()
    rows = parse(Path(a.file))
    errors, warnings, n_sys, n_swr = lint(rows, a.min_sys, a.min_swr, [p for p in a.patterns.split(",") if p])
    for e in errors:
        print("REQ-LINT:", e)
    for w in warnings:
        print("REQ-LINT:", w)
    print(f"req-lint: {n_sys} SYS, {n_swr} SWR, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors and not a.no_fail else 0)


if __name__ == "__main__":
    main()
