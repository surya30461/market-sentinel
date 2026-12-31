# MS-113 plan: structured visualizations in notebook 03

Approved by the owner on 2026-12-31. Acceptance criteria are in `docs/TASKS.md`.

## Resolved answers

1. Stock selection uses Colab's built-in dropdowns, not `ipywidgets`.
2. Only static checks run on this machine: valid JSON, Python syntax, unchanged cells and
   `verify_setup.py`. The notebook is not executed locally.
3. The main session runs the notebook in Colab first; the owner runs it afterwards.
4. Work is on `feat/phase2-visualizations`, created from `main`. Commit, push and merge each
   need separate approval.

## Constraints

- The new part goes after the run summary and before the closing notes. Existing code cells stay
  byte-identical, nothing is retrained, and notebook 02 and the V1 results stay untouched.
- Text below each graph is built from computed values. Missing data shows "unavailable" (FS-5).
- Section 3 plots scores as percentiles of validation days, because the raw scales differ.
- Section 1 uses V1's saved alert line; Section 3 uses the shared-row line at an equal alert rate.
- Charts state that ablation covers the V2 forest, not the hybrid, and that "severity" means
  made-up shock size. There are no real labels.
- Old test dates are labelled "reference only", and their reuse is logged (ML-5).
- The recommendation restates the existing seven-check decision, about the detector only (FS-1).

## Checklist

- [x] Inspect the notebook
- [x] Owner approves the plan
- [x] Create the branch
- [x] Shared helper: colors, labels, scales, and the as-of, method and disclaimer footer (`ms-ml`)
- [x] Section 1, V1: detector charts (`ms-ml`); risk scores and levels (`ms-risk`)
- [x] Section 1: V1 risk history, calculated with the existing functions, matches the saved values (`ms-risk`)
- [x] Section 2, V2: the same charts, new features, ablation, hybrid and tuning (`ms-ml`, `ms-risk`)
- [x] Section 3, V1 vs V2: paired charts, timeline, improvements and regressions (`ms-ml`, `ms-risk`)
- [x] Section 4, final assessment: table, strengths and weaknesses, recommendation (`ms-ml`)
- [x] Self-tests on made-up data, in their own cell (`ms-tester`)
- [x] Assemble the notebook (main session)
- [x] Static checks pass
- [x] Main session's Colab run finishes; self-tests and fingerprint checked
- [x] Evidence, handoff and test-period reuse recorded in `docs/PHASE2.md`
- [ ] Separate-session `ms-reviewer` review, and findings fixed
- [x] Owner checks the Colab run
- [x] Owner approves the commit
