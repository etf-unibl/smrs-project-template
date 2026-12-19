## What and why

<!-- Short description. Link the issue: Closes #NN -->

## Requirements affected

<!-- e.g. SWR-PUMP-004 (new), SWR-PUMP-002 (changed). Update docs/01-requirements.md in the same PR. -->

## Checklist (author)

- [ ] Tests were written **before** the code (red → green → refactor commits visible in history)
- [ ] Every new/changed function in `src/` has `Implements: <ID>`; every test has `Verifies: <ID>`
- [ ] `cmake --build --preset host-debug --target coverage misra format-check trace` passes locally
- [ ] New MISRA deviations are recorded in `docs/06-coding-standard.md` (DEV-xxx)
- [ ] Safety-relevant change? `docs/05-safety-analysis.md` updated (FMEA / safety mechanisms)
- [ ] AI used? Declared with commit trailers and a record in `ai-log/` (aiw or external tool, see README); no external
      tool for safety mechanisms and their tests
- [ ] Design docs (`02`/`03`) still match the code

## Review (reviewer ≠ author)

- [ ] Code matches requirement and detailed design
- [ ] Tests check behaviour incl. boundaries and error cases (not just coverage)
- [ ] AI-generated parts reviewed line by line; defects found are noted below

<!-- Reviewer notes / defects found -->
