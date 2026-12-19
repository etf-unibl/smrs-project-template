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
3. Fill in `docs/00-project-plan.md` and replace the example modules *heartbeat* and *limit_monitor* with
   your own modules as the project grows. Keep the heartbeat as a liveness indicator if you like. Remove
   the requirements, tests and documentation of an example together with its code.

### Simulated sensors

You need no hardware. The application reads every sensor with `hal_sensor_read()`, and the value comes from:

| Where | Source of the value |
|---|---|
| Unit tests | an FFF fake: `hal_sensor_read_fake.return_val = 900;` (`test/unit/test_limit_monitor.c`) |
| Host simulation | a fixed scenario in `platform/host/main.c` (run `build/host-debug/app-host`) |
| QEMU | commands that you type while `run-qemu` is running |

Try it in QEMU: type `example 900` and Enter. The warning LED goes on at the next reading, at most 100 ms later:

```
[2217 ms] example 900
[2300 ms] Warning LED on
```

To use your own sensors:

1. **Add a sensor:** one line in `src/hal/hal_sensor.h` and its command name in `platform/sim/sim_sensors.c`.
2. **Let a value follow an actuator** (the pump is on, so the level rises): write a small model in
   `platform/sim/`, call it every 1 ms in `main.c`, and set the value with `sim_sensor_set()`.
3. **Inject faults and fast events:** add your own commands in `execute()`. You cannot type two events 20 ms
   apart, so let one command start the sequence, and read the reaction time from the time stamps.

You can also send commands from a script, for example for the demo or an integration test:

```bash
(sleep 2; echo "example 900"; sleep 2; echo "example 500"; sleep 1) | \
  timeout 10 qemu-system-arm -M mps2-an385 -nographic -semihosting -kernel build/target-release/firmware.elf
```

The simulation is test equipment. It is not part of the product, and the modules in `src/` must not
include `sim_sensors.h`. QEMU does not show real execution times: the time stamps show your timing logic,
not the worst-case execution time.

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
| AI use declared: `tools/aiw.py` or an external tool with a record, always with commit trailers | `ai-log/`, CI provenance job | 8 |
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

Using AI for learning, explanations and ideas is free, as long as nothing it wrote enters the repository.
Everything else is AI-assisted work: code, tests and documents, including accepted inline completions
(for example Copilot in VS Code; switch it off if you do not want to declare it). There are two routes:

| | **aiw** (from session 8) | **External tool** (Claude Code, Copilot, Antigravity, ChatGPT, ...) |
|---|---|---|
| Model | local and pinned | chosen by the provider, can change |
| Evidence | audit record written by the tool, output can be replayed | record written by you |
| Safety mechanisms and their tests | allowed | **not allowed** |

Rules for both routes:

- The same gates apply as for your own code, and the other member reviews every line.
- AI never approves a review, closes a finding or writes the conclusions of the safety analysis.
- Commit AI-assisted work separately, with the trailers below. Describe it in `docs/07-ai-usage.md`.
- If you use AI in the project, at least one contribution goes through `aiw`. You may also work without AI.
- If you use an AI agent, let it work on a separate branch. Your teammate reviews the changes, and one of
  you merges them, never the agent. We recommend running agents inside the dev container.
- You do not need a paid AI tool. The grade depends on your process and on how well you can explain your
  work, not on the tool you use.
- Do not give AI tools passwords, keys or personal data.

**aiw:**

```bash
python3 tools/aiw.py model fetch           # once, before the server starts; commit models.lock
docker compose up -d                       # local llama.cpp server (pin the digest)
python3 tools/aiw.py run unit-test-from-req --req SWR-HB-002 \
    --context src/app/heartbeat.h --out test/unit/test_heartbeat__ai.c
```

Review the output, fix it, and commit with the trailers that `aiw` prints.

**External tool:** copy `ai-log/external-record-template.md` to `ai-log/ext-<date>-<topic>.md`, fill in every
line, and commit the record together with the work (or before it):

```
feat(door): debounce the door contact (SWR-DOOR-002)

Refs: SWR-DOOR-002
AI-Assisted: yes
AI-Tool: Claude Code
AI-Model: <name shown by the tool, or "not shown">
AI-Log: ai-log/ext-2027-01-15-door-monitor.md
```

Check it before you push: `python3 tools/aiw.py verify --range origin/main..HEAD`. CI runs the same check on
pull requests and rejects AI-assisted commits whose record is missing, incomplete or modified (`aiw`).

## 3. Repository layout

```
src/app/            application modules (platform independent)
src/drivers/        device drivers on top of the HAL
src/hal/            HAL interfaces (headers only)
platform/sim/       simulated sensors (commands, models), used on the host and in QEMU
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
