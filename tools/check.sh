#!/usr/bin/env bash
# check.sh - all project quality gates, exactly as CI runs them. Run in the dev container
# before you push:   bash tools/check.sh
set -euo pipefail
cd "$(dirname "$0")/.."
step() { printf '\n\033[1;34m== %s\033[0m\n' "$*"; }

step "Host build and unit tests"
cmake --preset host-debug >/dev/null
cmake --build --preset host-debug
ctest --preset host-debug

step "Coverage (gate: 80 % lines)"
cmake --build --preset host-debug --target coverage

step "MISRA C / static analysis"
cmake --build --preset host-debug --target misra

step "Formatting"
cmake --build --preset host-debug --target format-check

step "Requirements (EARS lint) and traceability"
cmake --build --preset host-debug --target trace

step "Target firmware + QEMU smoke test"
cmake --preset target-release >/dev/null
cmake --build --preset target-release
timeout 5 qemu-system-arm -M mps2-an385 -nographic -semihosting \
  -kernel build/target-release/firmware.elf > build/qemu.log 2>&1 || true
# QEMU's own messages ("terminating on signal 15") do not count as firmware output
grep -qv '^qemu-system-arm:' build/qemu.log || { echo "firmware produced no output in QEMU"; cat build/qemu.log; exit 1; }
# fault markers, but not e.g. "no fault detected" or "assertions enabled"
if grep -iE "hardfault|assert(ion)? failed|fault detected" build/qemu.log | grep -qviE "\bno (hard)?fault"; then
  echo "firmware reported a fault in QEMU:"; cat build/qemu.log; exit 1
fi

printf '\n\033[1;32mAll gates passed.\033[0m\n'
