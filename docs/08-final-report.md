# 8. Final report

## Summary

*What was built, what works, what does not.*

## Metrics (fill in from the CI artefacts at tag v1.0)

| Metric | Value |
|---|---|
| System / software requirements | |
| Requirements verified by test | |
| Unit tests | |
| Line / branch coverage | |
| Mutation score (core modules) | |
| MISRA findings open / deviations | |
| Flash / RAM usage | |
| Commits / AI-assisted commits | |

## How to build, test and run

```bash
cmake --preset host-debug && cmake --build --preset host-debug && ctest --preset host-debug
cmake --preset target-release && cmake --build --preset target-release
cmake --build --preset target-release --target run-qemu
```

## Lessons learned
