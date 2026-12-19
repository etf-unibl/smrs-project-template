# 1. Requirements

Write requirements with EARS patterns (Session 4):

| Pattern | Template |
|---|---|
| Ubiquitous | The \<system\> shall \<response\>. |
| Event-driven | **When** \<trigger\>, the \<system\> shall \<response\>. |
| State-driven | **While** \<state\>, the \<system\> shall \<response\>. |
| Unwanted behaviour | **If** \<condition\>, **then** the \<system\> shall \<response\>. |
| Optional feature | **Where** \<feature is included\>, the \<system\> shall \<response\>. |

Quality checklist for each requirement: one "shall", testable, has units and tolerances, no
"and/or", no design solution unless it is a constraint, unique ID, never renumbered.

The tables below are checked by `tools/req_lint.py` and read by `tools/trace.py` and `tools/aiw.py`. Keep the column order:
**ID | Requirement | Derived from | Integrity | Verification**.
*Integrity* is the SIL (or "QM" for no safety relevance) from `05-safety-analysis.md`.
*Verification* is one of: test, analysis, review, inspection, demonstration.

## 1.1 System requirements

| ID | Requirement | Derived from | Integrity | Verification |
|---|---|---|---|---|
| SYS-HB-001 | The device shall indicate that its control software is running by a visible status LED blinking at 1 Hz ± 5 %. | N-01 | QM | test |
| SYS-LM-001 | If the example sensor value exceeds 800 mV, then the device shall switch the warning LED on within 200 ms. | N-02 | QM | test |

## 1.2 Software requirements

| ID | Requirement | Derived from | Integrity | Verification |
|---|---|---|---|---|
| SWR-HB-001 | When the heartbeat is initialised, the heartbeat module shall switch the status LED on. | SYS-HB-001 | QM | test |
| SWR-HB-002 | While the heartbeat is running, the heartbeat module shall toggle the status LED every 500 ms, measured in 1 ms ticks. | SYS-HB-001 | QM | test |
| SWR-LM-001 | When the limit monitor is initialised, the limit monitor shall switch the warning LED off. | SYS-LM-001 | QM | test |
| SWR-LM-002 | While the limit monitor is running, the limit monitor shall read the example sensor every 100 ms, measured in 1 ms ticks. | SYS-LM-001 | QM | test |
| SWR-LM-003 | When a sensor value above 800 mV is read, the limit monitor shall switch the warning LED on. | SYS-LM-001 | QM | test |
| SWR-LM-004 | When a sensor value of 800 mV or less is read, the limit monitor shall switch the warning LED off. | SYS-LM-001 | QM | test |

## 1.3 Stakeholder needs and assumptions

| ID | Need / assumption |
|---|---|
| N-01 | The operator must be able to see that the device is alive. |
| N-02 | *Example:* the operator must be warned when the sensor value is too high. |
| A-01 | *Example: the 1 ms tick is provided by a hardware timer with ±100 ppm accuracy.* |
