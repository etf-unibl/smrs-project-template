# SMRS course project – template

Template repository for the course project in **Specialized Microcomputer Systems (II cycle)**,
Faculty of Electrical Engineering, University of Banja Luka, 2026/27.

It provides the complete development infrastructure taught in the course: a reproducible dev
container, CMake presets for host and target, Unity + FFF unit tests, coverage, a MISRA check,
formatting, traceability, mutation testing, a Cortex-M3 firmware that runs in QEMU, a controlled
AI workflow with provenance, and document templates for requirements, architecture, verification
and safety.

> **Start here:** register your team (two GitHub usernames and a team name) in Google Classroom.
> The instructor creates your private team repository `etf-unibl/smrs-project-<team>` from this
> template and GitHub e-mails both of you an invitation. Accept it, then open the repository in the dev container.
> Clone with SSH (`git@github.com:...`, recommended) or HTTPS. For SSH, load your key into the ssh-agent of
> your computer once (Windows, PowerShell as administrator:
> `Get-Service ssh-agent | Set-Service -StartupType Automatic; Start-Service ssh-agent; ssh-add`), so that git
> works inside the container too.

## 1. First steps (week 3)

```bash
# in the dev container (VS Code: "Reopen in Container", or GitHub Codespaces)
cmake --preset host-debug && cmake --build --preset host-debug && ctest --preset host-debug
cmake --build --preset host-debug --target coverage misra format-check trace
bash tools/check.sh                                          # all gates at once, exactly as CI
cmake --preset target-release && cmake --build --preset target-release
cmake --build --preset target-release --target run-qemu      # Ctrl-A X to quit QEMU
```

Then on GitHub:

1. **Team rule for `main`:** change it only through a pull request that your teammate has reviewed and
   whose `ci` check is green. (GitHub Free offers no branch protection for private repositories, and you
   have write – not admin – access; the rule is visible in the history: pull requests, reviews, merge commits.)
2. Edit `.github/CODEOWNERS` with your user names.
3. Fill in `docs/00-project-plan.md` and replace the example *heartbeat* module with your own
   modules as the project grows. Keep it as a liveness indicator if you like.

## 2. How we work (graded)

| Practice | Where it shows | Session |
|---|---|---|
| Requirements in EARS with IDs, derived from system requirements and hazards | `docs/01-requirements.md` | 4, 7 |
| Layered architecture, HAL interfaces, timing and resource budget | `docs/02-architecture.md`, `src/` | 1–4, 6 |
| **Test-first**: test commit (red) before implementation commit (green) | git history | 5 |
| Requirements in EARS form, one *shall*, measurable | `tools/req_lint.py` | 4 |
| Every function `Implements:` and every test `Verifies:` a requirement | `tools/trace.py`, `docs/traceability.md` | 4 |
| Coverage ≥ 80 % lines, MISRA clean or documented deviations | CI | 5, 6 |
| Hazard analysis, FMEA, FTA, safety mechanisms implemented and tested | `docs/05-safety-analysis.md` | 7 |
| AI only through `tools/aiw.py`, with trailers and audit records | `ai-log/`, CI provenance job | 8 |
| Work through issues and pull requests, reviewed by the other member | GitHub | 3 |

### Commit messages

```
<type>(<scope>): <summary>          type: feat | fix | test | refactor | docs | build | ci

<body: what and why>

Refs: SWR-PUMP-004
AI-Assisted: no
```

TDD rhythm: `test(pump): failing test for dose limit (SWR-PUMP-004)` →
`feat(pump): enforce dose limit (SWR-PUMP-004)` → `refactor(pump): ...`

### AI-assisted work

Allowed only in the *controlled* way from Session 8:

```bash
python3 tools/aiw.py model fetch           # once, before the server starts; commit models.lock
docker compose up -d                       # local llama.cpp server (pin the digest)
python3 tools/aiw.py run unit-test-from-req --req SWR-HB-002 \
    --context src/app/heartbeat.h --out test/unit/test_heartbeat__ai.c
```

Review the output, fix it, and commit with the trailers that `aiw` prints. CI rejects AI-assisted
commits whose audit record is missing or modified. Describe every AI contribution in
`docs/07-ai-usage.md`.

## 3. Repository layout

```
src/app/            application modules (platform independent)
src/drivers/        device drivers on top of the HAL
src/hal/            HAL interfaces (headers only)
platform/host/      HAL implementation + main for host simulation
platform/target/    startup, linker script, HAL, main for Cortex-M3 (QEMU mps2-an385)
test/unit/          test_<module>[__<variant>].c - one test executable each (Unity + FFF)
test/support/       shared test helpers
docs/               00–08 project documents, traceability.md (generated)
tools/              aiw.py (AI gateway), req_lint.py, trace.py, mutate.py
prompts/, ai-log/   versioned prompts and AI audit evidence
cmake/              quality gates, toolchain file, Unity runner generator
```

## 4. Deliverables and deadlines

| Tag | When | Content |
|---|---|---|
| – | after session 3 (December 2026) | Team formed, repository created, `docs/00-project-plan.md` with the product idea |
| `v0.1-baseline` | **31 January 2027** | Plan, requirements and architecture baselined; CI green |
| `v0.5-safety` | after session 7 (February 2027) | Core modules developed test-first, safety analysis and mechanisms |
| `v1.0` | before your presentation (exam period) | Final version, `docs/08-final-report.md`, demo in QEMU or on hardware |

Create a milestone with `git tag -a v0.1-baseline -m "..." && git push origin v0.1-baseline`. If you
improve something later, use a new tag (`v0.1-baseline-2`) instead of moving the old one.

Grading: the project is 40 % of the course grade, and the project presentation in the exam period is
another 20 %.

The project is reviewed against the process and practices above (see `docs/` and the PR template),
not only against whether the firmware works.
