# 4. Verification plan

| Level | What | Environment | Tools | Exit criterion |
|---|---|---|---|---|
| Unit | Each module in `src/` | Host (dev container) | Unity, FFF, gcovr, `tools/mutate.py` | All tests pass; line ≥ 80 % (CI gate), branch ≥ 70 %; mutation score reported |
| Static | All of `src/` | Host | gcc `-Werror`, cppcheck + MISRA addon, clang-format | 0 findings or approved deviation |
| Integration | Modules + HAL on target | QEMU mps2-an385 (or hardware) | `run-qemu` target, scripted checks | All integration scenarios pass |
| System | Requirements SYS-* | Target / hardware | Manual or scripted test procedures | Every SYS requirement verified |

## Test case design

*How are test cases derived from requirements (equivalence classes, boundary values, state
transitions, error guessing)? Which requirements need analysis or review instead of test?*

## Coverage targets

| Integrity | Statement | Branch | MC/DC |
|---|---|---|---|
| QM | 80 % (CI gate) | 70 % | – |
| SIL 1–2 (safety mechanisms) | 100 % | 100 % | recommended |

## Regression

Every pull request and every `v*` tag runs the full CI pipeline (`.github/workflows/ci.yml`); run
`bash tools/check.sh` before every push. A red pipeline blocks merging (team rule).

Note on grading: the CI gate is the minimum. For full marks in the project review (rubric, criterion
4 "TDD and unit testing"), core modules need line ≥ 90 % and branch ≥ 80 % and a reported mutation score.

## Integration and system test procedures

| ID | Procedure | Requirement(s) | Result |
|---|---|---|---|
| IT-001 | Run the firmware in QEMU for 3 s and observe "LED on/off" every 500 ms | SYS-HB-001 | |
| IT-002 | Run the firmware in QEMU, type `example 900`: "Warning LED on" follows within 200 ms (time stamps in the output); type `example 800`: "Warning LED off" | SYS-LM-001 | |
