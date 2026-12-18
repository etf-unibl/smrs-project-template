# 6. Coding standard and deviations (Session 6)

- Language: C99, compiled with `-Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Wshadow -Werror`
- Coding guideline: **MISRA C:2025**, checked with the cppcheck MISRA addon. Note: the open-source
  addon uses the MISRA C:2012 rule numbering. Record any differences you rely on.
- Additional rules: NASA/JPL "Power of 10"; no dynamic memory after initialisation; no recursion;
  every loop has a fixed upper bound; every return value is checked.
- Formatting: `.clang-format`, checked in CI.

## Deviation register

Every suppressed finding needs an entry here **and** a reference in `cmake/misra-deviations.txt`
or an inline `// cppcheck-suppress` comment with the DEV ID.

| ID | Rule | Location | Justification | Risk / compensating measure | Approved by |
|---|---|---|---|---|---|
| DEV-001 | 15.5 (single point of exit) | project-wide | Rule disapplied in MISRA C:2025 | – | course template |
