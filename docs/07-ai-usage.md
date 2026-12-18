# 7. AI usage (Session 8)

## 7.1 Policy we followed

| Class | Allowed use in this project |
|---|---|
| GREEN – free | Learning, explaining code or datasheets, brainstorming. Nothing enters the repository. |
| AMBER – controlled | Code, tests and document drafts **only via `tools/aiw.py`**, with audit record, commit trailers, CI gates and review by the other team member. |
| RED – prohibited | AI approving reviews or closing static-analysis findings; AI-written safety-analysis conclusions; unlogged AI code. |

## 7.2 Toolchain

| Item | Value |
|---|---|
| Model and SHA-256 (`models.lock`) | |
| Inference engine and image digest | |
| Prompt templates used (id@version) | |

## 7.3 Tool classification

| Use | IEC 61508-3 class | ISO 26262-8 TI / TD / TCL | Argument (which gates detect tool errors) |
|---|---|---|---|
| | | | |

## 7.4 AI-assisted contributions

*List every AI-assisted commit (`git log --grep "AI-Assisted: yes" --oneline`): what was kept,
what was changed in review, and which gate found problems.*

| Commit | Artefact | Kept / changed / rejected | Defects found (by which gate) |
|---|---|---|---|
| | | | |

## 7.5 Reflection

*Where did AI help, and where did it cost time? Would you trust it more or less on a safety-relevant
module? How does the mutation score of AI-written tests compare with your own tests?*
