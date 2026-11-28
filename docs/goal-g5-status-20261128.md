# G5 (Code fence rules) status — 2026-11-28

Task `task-20261128173424-c62a44` (Queue Auto-Fill) assigned G5 again with
0% progress reported. Re-verified from scratch before touching any code.

## Verification performed

- `MDF01`/`MDF02`/`MDF03` are implemented in `src/mdlint/rules/` and backed
  by dedicated suites in `tests/rules/` (covering fence-language-required,
  fence-closed, and consistent-fence-marker) plus shared fence-parsing
  cases in `tests/test_fences.py` (`src/mdlint/fences.py`).
- `docs/rules.md` documents all three rules (MDF01 §273, MDF02 §296, MDF03
  §319) with passing/failing examples, matching the goal's success metric
  in `.company/vision.md` (G5 row): "Three rules implemented with tests:
  every fence declares a language, every fence is closed, fence marker
  style is consistent within a file."
- Acceptance corpus fixtures already exist for these rules:
  `tools/acceptance/corpus/unclosed_fence.md`,
  `nested_fence_lengths.md`, `closing_fence_info.md`,
  `mixed_fence_markers.md`.
- Full suite: `pytest` → 488 passed, including 120 fence-focused tests
  across `tests/test_fences.py` and `tests/rules/test_md_f0{1,2,3}_*.py`.
- `ruff check` on the fence module, the three rule modules, and their test
  files: clean.

No code gap was found. Writing additional tests here would be padding,
not coverage of a real gap — see `CLAUDE.md` guidance against unnecessary
churn.

## Why this keeps getting re-assigned

Same root cause already identified for
[[project_g2_structure_rules_already_complete]],
[[project_g6_list_table_rules_already_complete]],
[[project_g7_cli_config_already_complete]], and
[[project_g8_coverage_already_complete]]: the goal scheduler never
credits a completed goal in a product repo, so `goal_priorities` for
G2–G9 stay non-zero on every scan regardless of actual status. That fix
belongs in forge-framework's goal scheduler/tracker, not in this product
repo — goal state lives in `.company/state.nosync`, not synced here, so
it isn't even editable from a product worktree.

A prior attempt to land this exact finding for G5 was dated 2026-11-17,
but per [[project_g5_fence_rules_already_complete]] that write never
reached the main checkout — this doc is the first copy of the finding to
actually land on `main`.

## Recommendation

Route this as a brief to forge-framework for the goal-crediting bug (same
brief already warranted by G2/G6/G7/G8). No further action needed on G5
itself.
