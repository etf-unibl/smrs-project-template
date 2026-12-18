#!/usr/bin/env python3
"""Generate a Unity test runner (main) for a test file.

Finds every `void test_xxx(void)` in the test source and emits RUN_TEST calls.
Replaces Unity's Ruby generator so the toolchain needs only Python.
Usage: gen_runner.py <test.c> <runner.c>
"""
import re
import sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
text = src.read_text(encoding="utf-8")
tests = re.findall(r"^\s*void\s+(test_\w+)\s*\(\s*void\s*\)", text, re.M)
if not tests:
    sys.exit(f"gen_runner: no test functions found in {src}")
lines = ['#include "unity.h"', ""]
lines += [f"extern void {t}(void);" for t in tests]
lines += ["extern void setUp(void);", "extern void tearDown(void);", "", "int main(void)", "{", f"    UnityBegin(\"{src.as_posix()}\");  /* failures are reported in the test file */"]
lines += [f"    RUN_TEST({t});" for t in tests]
lines += ["    return UNITY_END();", "}", ""]
new = "\n".join(lines)
if not out.exists() or out.read_text(encoding="utf-8") != new:
    out.write_text(new, encoding="utf-8")
