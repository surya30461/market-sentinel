# Inception plan

**Status:** paused by the owner on 2026-12-29, not approved. No activity below has started.

**Goal:** understand what exists, then agree the next units of work. Documents only; no code.

## Checklist

- [ ] 1. Scan the repository: notebook, tests, scripts, agents and documents.
- [ ] 2. Write `aidlc-docs/inception/architecture.md`: what exists, how the notebook
      works, dependencies, and what is planned but not built.
- [ ] 3. Write `aidlc-docs/inception/requirements.md`: requirements, constraints and gaps,
      with links to `docs/REQUIREMENTS.md` IDs.
- [ ] 4. Write `aidlc-docs/inception/user-stories.md`: stories with acceptance criteria
      for the scope chosen in question 1.
- [ ] 5. Write `aidlc-docs/inception/units.md`: small, independent units, each with its
      agent, dependencies, impact and order.
- [ ] 6. Validate: `python3 scripts/verify_setup.py` passes; every story maps to a
      requirement and a unit.
- [ ] 7. Update `aidlc-docs/aidlc-state.md`, report, and stop for approval.

## Agents

- `ms-planner`: activities 2 to 5.
- Main session: activities 1, 6 and 7.
- The other agents join in Construction, one unit at a time.

## Questions

1. **What should Inception cover?**
   A. Phase 2 (data) and the deferred foundation tasks it depends on (recommended).
   B. The whole remaining project, Phases 2 to 8.
   C. Only the small open item MS-109.
2. **Do you approve the Phase 1 exit gate and starting Phase 2?** Needed before any Phase 2
   Construction, not for Inception.
3. **If AI-DLC and an older rule conflict, which wins?** Recommended: AI-DLC decides the
   workflow (plans, checklists, state). The safety, data, ML and security rules and the
   approval gates still apply.

## Assumptions

- The Phase 1 notebook is the existing code to preserve.
- `docs/` stays in place; Inception documents link to it instead of copying it.

## Dependencies

- MS-201 needs MS-105, which needs MS-102 and MS-101. All three are unfinished.
- Uncommitted now: `AGENTS.md`, `docs/TASKS.md`, `docs/reviews/MS-110-claude.md` and this
  folder. The current branch is already merged into `main`, so later work needs a new
  branch, with approval.
