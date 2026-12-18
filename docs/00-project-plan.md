# 0. Project plan

> Fill in every section. Text in *italics* is guidance – delete it when you are done.

## Team and roles

| Name | Index | Role (e.g. requirements & safety, architecture, firmware, verification) |
|---|---|---|
| | | |

*In a two-person team, the reviewer of a merge request must not be its author (independence, Session 7).*

## Product idea

*Two or three paragraphs. What does the device do, for whom, in which environment? What can go wrong,
and why does the product have safety- or reliability-relevant behaviour? Examples: infusion-pump
controller, battery-management monitor, industrial emergency-stop relay, greenhouse irrigation
controller with overflow protection, e-bike motor controller.*

## Platform selection (Sessions 1–2)

| Criterion | Candidate A | Candidate B | Decision |
|---|---|---|---|
| Core / ISA (e.g. Cortex-M4F, RISC-V RV32IMAC) | | | |
| Memory (flash / RAM) vs. estimated need | | | |
| Peripherals needed | | | |
| Safety/robustness features (MPU, ECC, watchdog, lockstep) | | | |
| Toolchain and debug support, emulation (QEMU/Renode) | | | |

*The template builds for QEMU mps2-an385 (Cortex-M3) out of the box. You may keep it or move to
real hardware or RISC-V – document the reason.*

## Scope and milestones

| When | Milestone | Evidence in the repository |
|---|---|---|
| December 2026 (after session 3) | Team, idea, environment, CI green, platform chosen | CI run, this document |
| 31 January 2027 | `v0.1-baseline`: requirements and architecture baselined | `01-requirements.md`, `02-architecture.md` |
| February 2027 (sessions 5–7) | Core modules developed test-first | commit history (test before code), coverage ≥ 80 % |
| after session 7 | `v0.5-safety`: safety analysis and safety mechanisms | `05-safety-analysis.md`, mechanisms implemented and tested |
| before the presentation | `v1.0`: AI-assisted part with provenance, final report | `07-ai-usage.md`, `08-final-report.md` |

## Risks to the project (not to the product)

| Risk | Mitigation |
|---|---|
| | |
