# 7. AI usage (Session 8)

## 7.1 Policy we followed

| Class | Allowed use in this project |
|---|---|
| GREEN – free | Learning, explaining code or datasheets, brainstorming. Nothing enters the repository. |
| AMBER – controlled | Code, tests and document drafts via `tools/aiw.py` (audit record). |
| AMBER – declared | Code, tests and document drafts with an external tool (record in `ai-log/ext-*.md`). Not for safety mechanisms and their tests. |
| RED – prohibited | AI approving reviews or closing static-analysis findings; AI-written safety-analysis conclusions; undeclared AI code; merges by an agent. |

Both AMBER routes need commit trailers, the CI gates and a review by the other team member.

## 7.2 Toolchain

| Item | Value |
|---|---|
| Model and SHA-256 (`models.lock`) | |
| Inference engine and image digest | |
| Prompt templates used (id@version) | |
| External tools and models, used for | |

## 7.3 Tool classification

| Use | IEC 61508-3 class | ISO 26262-8 TI / TD / TCL | Argument (which gates detect tool errors) |
|---|---|---|---|
| | | | |

## 7.4 AI-assisted contributions

*List every AI-assisted commit (`git log --grep "AI-Assisted: yes" --oneline`): what was kept,
what was changed in review, and which gate found problems.*

| Commit | Route (aiw / external tool) | Artefact | Kept / changed / rejected | Defects found (by which gate) |
|---|---|---|---|---|
| | | | | |

## 7.5 Reflection

*Where did AI help, and where did it cost time? Would you trust it more or less on a safety-relevant
module? How does the mutation score of AI-written tests compare with your own tests? If you used both routes: what evidence does `aiw` give you that the external
tool does not?*
