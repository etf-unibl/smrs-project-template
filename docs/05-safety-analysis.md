# 5. Safety analysis (Session 7)

## 5.1 Item / system definition

*Function, boundaries, operating modes, environment, interfaces. What is in scope?*

## 5.2 Hazard analysis and risk assessment

Use the IEC 61508 risk-graph parameters, or those of your sector standard (name it):
C = consequence, F = frequency of exposure, P = possibility of avoidance, W = probability of the
unwanted occurrence. Derive the required SIL, or "QM" if there is no safety relevance.

| ID | Hazard | Situation / operating mode | Consequence | C | F | P | W | Required integrity | Safety function |
|---|---|---|---|---|---|---|---|---|---|
| H-01 | | | | | | | | | SF-01: |

## 5.3 Safety requirements

*Derive them from the safety functions and add them to `01-requirements.md` with their integrity level.*

## 5.4 FMEA (software and hardware interfaces)

| Item / function | Failure mode | Effect (local → system) | Cause | Detection / safety mechanism | S | O | D | RPN | Action |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

## 5.5 Fault tree for the top hazard

```mermaid
flowchart TB
  TOP["H-01 ..."] --- OR1{{OR}}
  OR1 --- E1["basic event 1"]
  OR1 --- AND1{{AND}}
  AND1 --- E2["basic event 2"]
  AND1 --- E3["basic event 3"]
```

## 5.6 Safety mechanisms

| ID | Mechanism (e.g. watchdog, CRC of configuration, program-flow monitoring, plausibility check, redundant input) | Detects | Reaction / safe state | Requirement | Test |
|---|---|---|---|---|---|
| SM-01 | | | | | |

## 5.7 Reliability estimate

*Optional for QM, required if you claim a SIL. Give the series/parallel block diagram, the component
failure rates with their source, the system failure rate and the MTTF.*
