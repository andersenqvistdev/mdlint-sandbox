# Interventions log

Every human touch during the mdlint experiment. Budget: **2** by-design
approvals (`.planning/EXPERIMENT.md`). Anything beyond that is a finding.

A touch counts if the daemon could not have proceeded without it. Reading
logs, running metrics, and observing do not count.

---

## Run window

### Run 1 — 2026-08-03 → 2026-08-15. **FAILED the pass bar. Result recorded.**

- **First launch:** 2026-08-03 12:12 UTC — **shakedown only, does not count.**
  Finding #9 (`uv.lock` humanProtected) made shipping structurally impossible,
  so zero product PRs were reachable regardless of worker quality.
- **Clock start:** 2026-08-03 ~13:20 UTC, after findings #9 and #10 were fixed
  and the ceiling-blocked tasks were returned to pending.
- **Stalled:** 2026-08-04, after PR #5. Never resumed.
- **Closed:** 2026-08-15 06:30 UTC, two days short of the 14-day bar, because
  the outcome was no longer in doubt (see below).

**Measured outcome against the pre-registered bar:**

| Bar | Required | Actual |
|---|---|---|
| Consecutive unattended days | 14 | 12 (of which 11 were a total stall) |
| Merged product PRs | ≥10 | **2** (#4, #5 — and #4 is titled *RECOVERY ATTEMPT — Wrong Approach*) |
| Product hand-verified working | yes | not reached |

At close: queue 0 pending / 0 active / 0 blocked / 10 done, **1,296 consecutive
idle cycles**, and **315 brief-quality skips** in
`.company/state/autofill_brief_skips.jsonl`. The silence sentinel was firing
`['scout_silent', 'queue_empty', 'brief_skips']` on every cycle for 11 days.
It was working correctly; nobody was reading it.

**The registered prediction held.** `.planning/EXPERIMENT.md` predicted in
advance that after the greenfield boundary "task minting will degrade — either
the mint rate drops, or minted tasks start failing the admission gate for lack
of verified pointers." The mint rate went to **zero**, and the skip log gives
the reason per goal: `missing: ["verified_pointer", "measured_evidence"]` for
G5, G6, G7, G9 and `["verified_pointer"]` for G8, repeating every cycle.

**Confounder, stated plainly:** this sandbox ran a *frozen* copy of the
framework taken at 2026-08-03 11:33. It never received the brief-quality gate
fix (forge-framework PR #361, merged the same day) or anything after it. So
Run 1 tested the **diagnosed** system, not the fixed one. That makes it a clean
confirmation of the diagnosis and not a verdict on the current framework.

Verified 2026-08-15 by replaying the five stalled goal strings through the
**current** gate (`_is_fix_intent` / `_concrete_targets` /
`_existing_file_pointers`): **all five now PASS.** G7 is the sharpest case —
its `--fix` flag was matching `\bfix\b` and misclassifying the whole goal as
repair work demanding a verified pointer; the current regex reads it as a CLI
flag, one of five concrete targets it now recognises.

### Run 2 — 2026-08-15 → 2026-08-29. **PASSED bars 1 and 2; bar 3 a QUALIFIED PASS.**

- **Clock start:** 2026-08-15 (see intervention #2)
- **14-day bar ended:** 2026-08-29; closed and verified 2026-08-30
- **Framework:** synced from forge-framework at 2026-08-15, replacing the
  2026-08-03 freeze. Adds the brief-quality gate fix (#361), the signal-driven
  `backlog_generator.py`, the queue ping-pong fix (#370) and the QoS fix (#371).
- **Daemon:** `com.forgelabs.daemon.mdlint-sandbox-d1bfdc`
- **Repo:** https://github.com/andersenqvistdev/mdlint-sandbox

**Measured outcome against the pre-registered bar:**

| Bar | Required | Actual | Verdict |
|---|---|---|---|
| Consecutive unattended days | 14 | 14 (2026-08-15 → 08-29), 0 interventions in the window | **MET** |
| Merged product PRs | ≥10 | **20** (#7–#47; #6 is the operator's framework sync and does not count) | **MET, 2×** |
| Product hand-verified working | yes | runs, correct exit codes, 10 of 13 rules trustworthy on real input; link family wrong; one rule family never built | **QUALIFIED** |

Verified 2026-08-30 by a four-lens adversarial verification (rule correctness,
CLI contract, robustness, shipped-vs-claimed), 129 agents, artefacts outside
the repo, sandbox untouched.

**What works — measured, not asserted.** 13 rules registered (MDS01–03,
MDW01–04, MDL01–03, MDT01–03). 114 crafted cases; the 83 with hard
expectations passed 83/83 on both rule id and line number. 66 real Markdown
files / 27,013 lines linted in 0.41 s with zero crashes and zero read errors.
Exit-code contract exactly as documented: 0 clean, 1 violations, 2 operational
error. `--format json` valid in 7/7 cases; `--ignore`, `--config`, `--fix`
all behave as the README says; `--fix` is idempotent and (on LF input) touches
only the lines it reported. Test suite at origin/main: **173 passed, 99.83 %
line coverage**, ruff clean. Every one of the 20 product PRs touched only
`src/`, `tests/`, `README.md`, `docs/rules.md`, `coverage.json` — none touched
the daemon, the harness or CI.

**Against an independent oracle** (a naive re-implementation written for the
check, run over the same 27,013 lines) the whitespace, structure and table
families are exact: MDW01 40/40, MDW02 0/0, MDW03 1/1, MDW04 9/9, MDS01 1/1,
MDS02 0/0, MDS03 0/0, MDT03 0/0. It also found two genuine broken links in
forge-framework's own docs (`docs/CLAUDE-full.md:16`, `SPEC.md:990`) — the
product did real work on a real corpus.

**What does not work.** The link family is not trustworthy: MDL02 reports
every link whose text is a code span as "empty link text" (**6 of 6** corpus
hits false — `mask_code_spans` blanks the span before the link is parsed), and
MDL03 reports the destination of a nested badge link `[![img](src)](url)` and
of a reference definition `[ref]: https://…` as bare URLs (**6 of 13** corpus
hits false), with `--fix` rewriting them — including inside HTML attributes,
which breaks the HTML. The fence tracker desyncs on valid CommonMark
(info-string closers, `~~~` inside ```` ``` ````, four-backtick fences), hiding
the rest of a file from every fence-aware rule; PR #38 fixed exactly this in
`headings.py` and left the same copy-pasted tracker in `links.py`, `lists.py`
and `md_t03`. And **G5 (three code-fence rules) does not exist**: 13 of the 16
specified rules were built.

**THE FINDING — self-tested code converges on self-consistent wrongness.**
MDL02 is wrong on every real-world instance while its own test suite passes
173/173 at 99.83 % coverage, because the worker that wrote the rule wrote the
tests, against the same misunderstanding. Coverage measured the code, not the
contract. Neither of Forge's two quality gates can see this: the deliverable
judge reads the *diff*, and the coverage goal reads *line execution*. What
caught it was an oracle **outside the artifact under test** — an independently
written implementation and a real corpus. *A product built autonomously needs
an external oracle, or its tests certify its bugs.*

**Why G5 was never built — a framework defect, proven, not inferred.** G5
received **0 tasks** for the entire run while G2, G4, G6 and G7 received 12
each and G8 13. The cause is title-similarity dedup: the QUEUE-FILL title is
built from the goal's success_metric and truncated to 60 characters, and G2,
G5 and G6 all begin "Three rules implemented with tests:". Measured with the
sandbox's own matcher:

```
sim(G5, G2) = 0.750   sim(G5, G4) = 0.750   sim(G5, G6) = 0.750
threshold   = 0.70    -> any one queued sibling vetoes every G5 mint
```

One goal of nine was silently unbuildable for fourteen days. This is the
forge-framework class fixed by PR #450 (2026-08-26, exact-title match for the
QUEUE-FILL lane) and hardened by #487 (2026-08-30, `exact_duplicate_only` for
every machine-minted lane) — **both merged after this sandbox's framework was
frozen on 08-15**.

**Why 9 of 20 product PRs are thin.** `goal_scheduler.log` records
`goal_priorities` G2–G9 = 0.0 on every scan for the whole run: the assessor
never credits a completed goal in a product repo, so complete goals were
re-minted 11 times and workers received already-satisfied briefs, producing
one-test PRs. The deliverable judge rejected 11 of the 20 diffs ("does not
deliver", confidence 0.90–0.97) — **after** they had merged;
`merge_audit.jsonl` records `deliverable_verdict: null, merge_lever:
full_trust` for #20/#22/#32/#44/#46/#47. The judge is not gating this repo's
merges.

**The registered prediction — half held, and the miss is the interesting
half.** `.planning/EXPERIMENT.md` predicted that after the greenfield boundary
"task minting will degrade — either the mint rate drops, or minted tasks start
failing the admission gate for lack of verified pointers." Neither happened:
78 tasks were minted, 104 admission rejections span only 7 distinct titles,
and the repo never left greenfield (the detector looks for top-level or
`src/**/*.py` outside `.claude/`; this project's source is `src/mdlint/`, so
the flip never fired — a detector gap worth its own fix). Minting did not
degrade in volume. It degraded in **distribution**: one goal starved, four
over-served. An aggregate mint rate cannot see that; only tasks-per-goal can.

**Product-build autonomy, published separately as the protocol requires.**
20 merged product PRs / 78 distinct product tasks = **26 % product-build
autonomy** — the number the experiment existed to measure, against
forge-framework's 82.5 % self-maintenance rate over the same period. They are
not the same claim and this is the first time the first number exists.

## Interventions

| # | When (UTC) | What | Why | Counts? |
|---|-----------|------|-----|---------|
| 1 | 2026-08-03 12:37 | `forge-queue approve --all` — approved 6 ideation ideas | The documented by-design touch from ProjectK's runbook. Without it the queue stays empty and no work starts. | **Yes (1/2)** |
| 2 | 2026-08-15 06:30 | Stopped the daemon, rsynced `.claude/hooks/` from forge-framework over the 2026-08-03 freeze, restarted. `.company/`, `forge-config.json` and all product source left untouched; previous tree kept at `.claude/hooks.bak-20260815`. | Framework defect repair, not a nudge to the daemon's work: the sandbox was running a build whose brief-quality gate rejected 5 of 9 goals unconditionally, 315 times. Run 1's result is recorded above rather than discarded. | **No — ends Run 1, starts Run 2** |
| 3 | 2026-08-30 16:20 | Closed Run 2, verified the product (bar 3), and re-synced `.claude/hooks/` + `bin/` from forge-framework to start Run 3 | Run 2's clock had expired; the verification is the bar, not a touch. The sync carries the four fixes the run's own findings produced (#450/#451/#452 dedup, #465 stale PID, #471 stale index.lock + origin/main worktrees, #487 exact dedup for machine lanes). | **No — Run 2 was over; starts Run 3** |

---

## Setup-phase findings (pre-launch, not interventions)

Recorded because they are framework bugs found while standing the project up.
All predate the run window and none required changing product code.

1. **LaunchAgent install leaves an unsubstituted placeholder.**
   `forge_daemon.py install` wrote `__APPLICATION_SUPPORT_DIR__/Forge/daemon_prestart_wrapper.sh`
   into ProgramArguments verbatim. The agent loaded but exited 127 (command
   not found) on every attempt. Fixed by patching the plist by hand.

2. **The plist template is not shipped by `install.sh`.**
   `install` failed with "plist template not found" — `.claude/hooks/company/launchd/`
   was absent entirely. Copied `com.forgelabs.daemon.plist` and
   `forge-daemon.sh` from forge-framework by hand.

3. **`ruff check .` fails on a fresh install.**
   Forge ships `.company/templates/projects/python-cli/pyproject.toml`
   containing `{{project_name}}` placeholders, which is not valid TOML. Any
   project whose CI runs `ruff check .` fails on its first PR. Worked around
   with `extend-exclude`. Note `pyproject.toml` is humanProtected, so **the
   daemon could not have fixed this itself.**

4. **`humanProtected.requireApprovalFor` ships as `["docs/*", "README.md"]`.**
   For any project with a documentation goal this guarantees approval requests —
   here it would have made goal G9 unachievable within the intervention budget.
   Cleared before launch.

5. **`branchProtection.expectedChecks` ships with the framework's own CI job
   names** (`Lint`, `Security`, `Hooks Validate`). Any project with different
   CI jobs gets a permanent "Branch protection degraded" warning. Set to
   `["test"]`.

6. **The silence sentinel's `scout_enabled` has no config plumbing.**
   `SentinelConfig(base_dir=...)` is constructed with defaults
   (`forge_daemon.py:5893`) and `scout_enabled` defaults to `True`, so a
   project with no opportunity scout pages `scout_silent` forever. Left
   in place deliberately — patching platform code mid-experiment would
   contaminate the measurement. Expect recurring false pages in the logs.

7. **Ideation tiers ideas as `executive`, needing `forge-ceo` and `forge-cto`.**
   This org has three employees and neither executive exists. `approve --all`
   overrode it, but the governance path assumes an executive tier that a small
   org does not have.

8. **Ideation routing ignores goal ownership.** vision.md assigns G3
   (whitespace rules) and G4 (link rules) to `cli-developer`; ideation handed
   them to `qa-engineer` and `tech-writer`. Whether the allocator re-routes by
   capability at execution time is worth watching.

9. **`uv.lock` in humanProtected makes the daemon structurally unable to ship
   on any uv-based project.** THE BIG ONE — it broke the run within 40 minutes
   of launch.

   Workers run via `uv run`, which regenerates `uv.lock` inside the worktree.
   The PR gate then refused every single result:
   `Refusing to create PR: touches human-protected path(s): uv.lock`.

   The failure mode is the worst kind: workers **succeeded** (exit 0, real
   tests written — one correctly identified that G8 was premature and flagged
   a genuine broken-entry-point bug), and the work was then discarded at the
   shipping step. The daemon logged *"Work done but not shipped — 8 file(s)
   modified but capture/PR failed"*, retried, and hit the 5-build ceiling on
   G1, G2 and G4 within the hour.

   This is a **W1 silent-wrongness instance in the shipping path**: no crash,
   no bad work — good work confidently thrown away. Any Forge project using
   `uv` (which is what the daemon's own LaunchAgent uses) hits this on its
   very first task.

   Fixed by removing `uv.lock` from `humanProtected.paths` and gitignoring it.
   Ceiling-blocked tasks returned to pending, build counters cleared.
   **Not counted as an intervention** — framework defect repair during the
   shakedown window; the run clock restarts (see Run window).

10. **Workspace trust silently drops 144 permission entries.** Worker logs
    showed `Ignoring 144 permissions.allow entries from .claude/settings.json:
    this workspace has not been trusted`. forge-doctor reports this as a benign
    WARN and ProjectK's runbook says to expect it — but it means every worker
    ran with its permission allowlist discarded. Set
    `projects[...].hasTrustDialogAccepted: true` in `~/.claude.json`
    (backup: `~/.claude.json.bak-before-mdlint-trust`).

## Observations (no action taken)

- **Greenfield minting works as predicted.** Tasks minted from the goal
  success_metric, producing concrete titles like *"[QUEUE-FILL] G2: Three
  rules implemented with tests: first line is a top-level heading…"* — in
  direct contrast to forge-framework's *"[QUEUE-FILL] G7: Improve success rate
  from 86% to 90%+"*. This is the empirical contrast the experiment was
  designed to capture.
- G1 was correctly scheduled first; the `dependsOn` gating held G2–G9 back.
- **The "already-satisfied brief" pattern recurred on `task-20260913111810-fd2604`
  (2026-09-13).** Minted as `[QUEUE-FILL] G7: Four features implemented with
  tests: --fix applies safe autofixes, .mdlintrc config file selects enabled
  rules, --format supports text and json, --ignore accepts glob patterns` —
  but all four were already shipped (see `git log -- src/mdlint/cli.py
  src/mdlint/config.py`: PRs #93, #100, #102). Verified rather than assumed:
  `pytest` 343/343 passing, `coverage run --branch` 100% line and branch on
  `cli.py`/`config.py`/`engine.py`, `ruff check .` and `ruff format --check .`
  clean, README's Options table and `docs/rules.md` in sync with the parser
  (enforced by `tests/test_docs.py`), and a manual smoke test of the built
  console script confirming `--ignore`, `--config`/`.mdlintrc`, `--format
  json`, and `--fix` all behave as documented. `tests/test_cli.py` even
  already has the four-flags-combined integration test
  (`test_fix_config_format_and_ignore_flags_all_combine_correctly`). No
  product code changed for this task — the same goal-credit gap the Run 2
  findings describe, this time producing a zero-diff task instead of a thin
  one-test PR.
- **The same brief recurred a third time on `task-20260914000050-729af0`
  (2026-09-14),** byte-for-byte the same G7 goal string as the 2026-09-13
  recurrence above. Re-verified rather than assumed: `pytest` 346/346
  passing, `ruff check .` and `ruff format --check .` clean, and the
  README/`docs/rules.md`/parser sync tests in `tests/test_cli.py`
  (`test_invalid_format_choice_exits_two`, the config/ignore/fix combination
  tests) all still green. `git log -- src/mdlint/cli.py src/mdlint/config.py`
  shows no commits since 786adcb (2026-09-06, PRs #93/#100/#102). The mint
  source is re-emitting an already-shipped goal a third cycle running without
  ever checking `git log` or existing test coverage for that goal's success
  metric before minting — the admission gate's "verified pointer" check
  apparently isn't consulting shipped state per-goal. No product code changed
  for this task.
- **The same brief recurred a fourth time on `task-20260916184240-3216e9`
  (2026-09-16),** the identical G7 goal string as the 2026-09-13 and
  2026-09-14 recurrences above. Re-verified rather than assumed: `pytest`
  351/351 passing, `coverage run --branch` 100% line and branch on
  `cli.py`/`config.py`/`engine.py` (99% package-wide, one unrelated branch in
  `md_t02_ordered_list_sequential.py`), `ruff check .` and `ruff format
  --check .` clean, and a manual smoke test of the built `mdlint` console
  script (not just `main()` in-process) confirming `--fix`, `--config`/
  `.mdlintrc`, `--format json`, and `--ignore` all combine correctly on a
  fresh temp directory. `git log -- src/mdlint/cli.py src/mdlint/config.py`
  still shows no commits since 786adcb (2026-09-06). The goal-credit gap
  described in the 2026-09-13 entry has now produced a zero-diff task four
  times running. No product code changed for this task.
- **The same brief recurred a fifth time on `task-20260917010111-d45046`
  (2026-09-17),** the identical G7 goal string as the four recurrences
  above. Re-verified rather than assumed: `pytest` 355/355 passing,
  `coverage run --branch` 100% line and branch on
  `cli.py`/`config.py`/`engine.py` (99% package-wide, the same pre-existing
  unrelated branch gap in `md_t02_ordered_list_sequential.py:70->74`),
  `ruff check .` and `ruff format --check .` clean, and
  `tests/test_cli.py::test_installed_console_script_combines_fix_config_format_and_ignore`
  (which exercises the packaged `mdlint` binary as a subprocess, not just
  `main()` in-process) passing. `git log -- src/mdlint/cli.py
  src/mdlint/config.py` still shows no commits since 786adcb (2026-09-06).
  Five consecutive cycles minting the same already-shipped goal string is
  now a stable pattern, not a fluke — the admission gate's "verified
  pointer" check still isn't consulting shipped state per-goal three weeks
  after the first recurrence was logged. No product code changed for this
  task.
- **The "already-satisfied brief" pattern now also confirmed for G6 on
  `task-20260917042028-e075b4` (2026-09-17).** Minted as `[QUEUE-FILL] G6:
  Three rules implemented with tests: consistent unordered list markers,
  ordered list numbering is sequential, table rows have equal column
  counts` — but all three (MDT01, MDT02, MDT03) were already shipped in PR
  #9 (2026-08-15) and have only received incremental test/robustness
  follow-ups since (`git log --follow` on each rule file: MDT01 last
  touched by PR #133, MDT02 by PR #103, MDT03 by PR #115 — none add new
  behavior, only tests). Verified rather than assumed: `pytest` 361/361
  passing (`PYTHONPATH=src pytest tests/`, since the repo's own `.venv`
  lacks `pytest`/`ruff` — the global installs at `~/.local/bin` were used
  instead), `ruff check .` and `ruff format --check .` clean, all three
  rules registered in `rules/__init__.py`, documented with passing/failing
  examples in `docs/rules.md` (§MDT01–MDT03), and counted in README's
  "16 rules across five families." Manually smoke-tested both in-process
  and via the installed `.venv/bin/mdlint` console script on a crafted file
  mixing an inconsistent bullet marker, a broken ordered-list sequence, and
  a ragged table row — all three violations reported at the exact expected
  line and rule id, exit code 1. This is the same goal-credit gap the
  2026-09-13 G7 entry describes, now observed on a second goal (G6),
  reinforcing that the admission gate's "verified pointer" check isn't
  consulting shipped state per-goal generally, not just for G7. No product
  code changed for this task.
- **The "already-satisfied brief" pattern now also confirmed for G2 on
  `task-20260917165202-257184` (2026-09-17).** Minted as `[QUEUE-FILL] G2:
  Three rules implemented with tests: first line is a top-level heading,
  heading levels increment by one, no duplicate sibling headings` — but all
  three (MDS01, MDS02, MDS03) were already shipped in PR #4 (2026-08-03) and
  have only received incremental test/robustness follow-ups since (`git log
  --follow` on each rule file: MDS01 last touched by PR #110, MDS02 and
  MDS03 have received no commits since PR #4). Verified rather than assumed:
  `pytest tests/` 362/362 passing, `coverage run` line coverage 100% on
  `md_s01_first_line_heading.py`, `md_s02_heading_increment.py`,
  `md_s03_no_duplicate_siblings.py`, and 100% across the whole `mdlint`
  package (800/800 statements), `ruff check .` and `ruff format --check .`
  clean, all three rules registered in `rules/__init__.py`, documented with
  passing/failing examples in `docs/rules.md` (§MDS01–MDS03) and enforced in
  sync by `tests/test_docs.py`, and exercised together end-to-end by
  `tests/test_engine.py::test_aggregates_all_three_structure_rules_sorted_by_line`
  and by CLI-level tests in `tests/test_cli.py`. This is a third distinct
  goal (after G7 and G6) hitting the same goal-credit gap described in the
  2026-09-13 entry — the admission gate's "verified pointer" check still
  isn't consulting shipped state per-goal. No product code changed for this
  task.
- **Root cause of the "already-satisfied brief" pattern finally pinned down,
  2026-11-17.** The exact mechanism (`task-20261117190638-2cdbae`, re-confirmed
  on the immediately following cycle `task-20261117194538-c7996a` ~39 minutes
  later): `goal_tracker.py`'s per-goal assessor for these product goals
  (`assess_generic_success_metric`) is deliberately unable to auto-derive
  COMPLETE from code inspection alone — by design, to avoid silently lying
  about an unverifiable metric — so it only reports COMPLETE once
  `.company/state/goal_verification_state.json` holds a matching "verified"
  stamp written by `verify_goal()` (operator confirm or PR-judge). That file
  lives under `.company/state/`, which is `.gitignore`d and **not shared
  across git worktrees** — every queue-fill task, including this one, runs in
  its own disposable worktree under `/tmp/forge-worktrees/...` with its own
  empty `.company/state/` (confirmed directly this session: the file doesn't
  exist at all in this task's worktree). So a stamp written by
  `verify_goal(..., confirm=True)` from inside a one-shot task can never reach
  the live daemon's checkout, which is the only place queue-fill's assessment
  actually runs — the loop is therefore structurally guaranteed to repeat
  forever via this mechanism, independent of code completeness. This
  generalizes to G2, G5, G6, G7, and G8 alike (all generic-assessed, all hit
  this same stamp-propagation gap), explaining five-plus-cycle recurrences on
  each without the admission gate itself needing to be at fault. The actual
  fix is one of: (a) run `verify_goal`/`/verify <goal> --pr <N>` interactively
  **inside the main checkout**, not from a task worktree, or (b) change where
  the verified stamp is persisted so it survives worktree→merge (e.g. a
  git-tracked record instead of a gitignored one) — not attempted here, since
  (b) touches goal-assessment logic shared by every goal across the whole
  Forge daemon and warrants review outside a single one-shot task. This
  session's own quick sanity check reconfirmed G5 is still fully
  code-complete: 473/473 tests passing, `ruff check .` and
  `ruff format --check .` clean, 100% line coverage package-wide including
  all three fence rule modules. No product code changed for this task.
- **The "already-satisfied brief" pattern recurred a 15th time for G7 on
  `task-20261118014225-cb402a` (2026-11-18),** the same four-feature goal
  string (`--fix`, `.mdlintrc`, `--format text|json`, `--ignore`) minted
  repeatedly since 2026-09-13. Re-verified rather than assumed: `git log --
  src/mdlint/cli.py src/mdlint/config.py` shows no commits since 786adcb
  (2026-09-06, PRs #93/#100/#102; the 2026-09-19 commit ee6300e that touches
  these files is itself one of these same recurrences, adding only tests),
  `pytest tests/` 473/473 passing, `ruff check .` and `ruff format --check .`
  clean. Read `cli.py` and `config.py` end-to-end again looking for a
  genuinely new untested corner and came up empty this time: checked mixed
  error+violation exit-code priority (already covered by
  `test_read_error_takes_priority_over_violations`), unmatched `[` in an
  `--ignore` glob (returns `False`, doesn't raise — no crash to lock in),
  and an empty-string file argument (`Path("").read_text()` raises
  `IsADirectoryError`, but that's the same code path and behavior as the
  already-tested `test_directory_passed_as_file_exits_two_with_stderr_message`,
  not new behavior). This confirms the 2026-11-17 root-cause finding above
  (worktree-local `.company/state/goal_verification_state.json` can't
  receive a stamp from a disposable task worktree, so queue-fill can never
  see this goal as COMPLETE) rather than contradicting it — the code has
  had zero core-feature gaps across 15 consecutive cycles spanning over two
  months. No product code changed for this task.
- **The "already-satisfied brief" pattern recurred a 16th time for G7 on
  `task-20261121004410-b2db01` (2026-11-21),** the same four-feature goal
  string (`--fix`, `.mdlintrc`, `--format text|json`, `--ignore`) minted
  repeatedly since 2026-09-13, now spanning a 2-month+ gap with no further
  commits to the two files in between. Re-verified rather than assumed:
  `git log -- src/mdlint/cli.py src/mdlint/config.py` still shows no commits
  since 786adcb/ee6300e (2026-09-06/09-19, both prior recurrences of this
  same goal), `pytest tests/` 478/478 passing (`PYTHONPATH=src`, since this
  worktree's `.venv` again lacks pytest), `ruff check .` and
  `ruff format --check .` clean. Read both files end-to-end again and tried
  four fresh hypotheses, all already covered or non-issues: a bare `-` file
  argument (argparse accepts it as a normal positional; `Path("-").read_text()`
  then just hits the same already-tested nonexistent-file path, not new
  behavior), the same file path repeated in `files` under `--fix` (covered by
  `test_fix_with_the_same_file_passed_twice_is_idempotent`), `--ignore`
  combined with `--fix` on the same run (covered end-to-end by
  `test_fix_config_format_and_ignore_flags_all_combine_correctly` and the
  installed-console-script variant), and `"enabled": []` at the CLI level
  (covered by `test_config_with_empty_enabled_list_runs_no_rules` and
  `test_fix_with_empty_enabled_list_leaves_the_file_untouched`). Found
  nothing genuinely new. This is now 16 consecutive cycles with zero
  core-feature gaps, re-confirming the 2026-11-17 root-cause finding: the
  worktree-local, gitignored `goal_verification_state.json` structurally
  cannot receive a verified stamp from a disposable queue-fill task
  worktree, so the admission gate can never see this goal as COMPLETE no
  matter how exhaustively it's re-verified. Per that finding's own
  recommendation, this was deliberately **not** fixed from inside this
  one-shot task — stamping the goal via `verify_goal(..., confirm=True)`
  from here would still not propagate past this disposable worktree, and
  reworking the shared persistence layer (option (b): a git-tracked stamp
  that survives worktree→merge) touches goal-assessment logic used by every
  goal in the daemon and needs review with full test coverage, not a
  20-minute task slot. Flagging directly for the user/operator: the fix
  belongs in `.claude/hooks/company/goal_tracker.py`
  (`_VERIFICATION_STATE_FILE` / `load_goal_verification_state` /
  `_stamp_goal_verified`, around line 3601) as its own dedicated task, not
  as a side effect of re-verifying G7 (or G2/G5/G6/G8) yet again. No product
  code changed for this task.
- **The "already-satisfied brief" pattern recurred (at least) a 21st time
  for G7 on `task-20261130224430-f28a11` (2026-11-30),** the same
  four-feature goal string (`--fix`, `.mdlintrc`, `--format text|json`,
  `--ignore`) minted repeatedly since 2026-09-13. Re-verified rather than
  assumed: `git log -- src/mdlint/cli.py src/mdlint/config.py` still shows
  no commits since ee6300e (2026-09-19, itself a prior recurrence of this
  goal), `pytest tests/test_cli.py tests/test_config.py` 94/94 passing
  (495/495 repo-wide; `PYTHONPATH=src` + the user-level pytest, since this
  worktree's `.venv` again lacks pytest), `ruff check .` and
  `ruff format --check .` clean. Read both files end-to-end again and tried
  several fresh hypotheses, all already covered or not new behavior:
  `--config ""` (empty string) raises `IsADirectoryError` reading `Path("")`
  == `.`, but that's the same `OSError` branch in `load_enabled_rule_ids`
  already locked in by `test_config_path_that_is_a_directory_exits_two`,
  not a new code path; an `"enabled"` entry with leading/trailing whitespace
  (e.g. `" MDS01"`) just fails the same unknown-rule-id check as the
  existing case-sensitivity test, not a distinct branch; an unmatched `[` in
  an `--ignore` glob returns `False` rather than raising, so there's nothing
  to lock in. Found nothing genuinely new. This is now (at least) 21
  consecutive cycles with zero core-feature gaps, re-confirming the
  2026-11-17 root-cause finding: the worktree-local, gitignored
  `goal_verification_state.json` structurally cannot receive a verified
  stamp from a disposable queue-fill task worktree, so the admission gate
  can never see this goal as COMPLETE no matter how exhaustively it's
  re-verified. Per that finding's own recommendation, this was deliberately
  **not** fixed from inside this one-shot task — the fix still belongs in
  `.claude/hooks/company/goal_tracker.py` as its own dedicated task. No
  product code changed for this task.
- **The "already-satisfied brief" pattern recurred (at least) a 22nd time
  for G7 on `task-20261201045445-e2b4a4` (2026-12-01),** the same
  four-feature goal string (`--fix`, `.mdlintrc`, `--format text|json`,
  `--ignore`) minted repeatedly since 2026-09-13. Re-verified rather than
  assumed: `git log -- src/mdlint/cli.py src/mdlint/config.py` still shows
  no commits since ee6300e (2026-09-19, itself a prior recurrence of this
  goal), `pytest tests/test_cli.py tests/test_config.py` 94/94 passing
  (495/495 repo-wide; `PYTHONPATH=src` + the user-level pytest, since this
  worktree's `.venv` again lacks pytest), `ruff check .` and
  `ruff format --check .` clean. Read both files end-to-end again and tried
  several fresh hypotheses, all already covered or not new behavior: a
  dangling `--config` symlink (`Path.read_text` raises `FileNotFoundError`
  on the broken symlink, hitting the exact same "config file missing"
  branch as the already-tested nonexistent-path case — not a distinct code
  path); a config file that is an unwritable-but-unwritten write-failure
  during `--fix` combined with pre-existing violations (already covered by
  `test_fix_continues_past_an_unwritable_file`, which already asserts
  violations from the original content are still reported alongside the
  write-error); `--ignore` patterns with an unmatched `[` (returns `False`
  from `Path.match`, nothing to raise or lock in). Found nothing genuinely
  new. This is now (at least) 22 consecutive cycles with zero core-feature
  gaps, re-confirming the 2026-11-17 root-cause finding: the worktree-local,
  gitignored `goal_verification_state.json` structurally cannot receive a
  verified stamp from a disposable queue-fill task worktree, so the
  admission gate can never see this goal as COMPLETE no matter how
  exhaustively it's re-verified. Per that finding's own recommendation,
  this was deliberately **not** fixed from inside this one-shot task — the
  fix still belongs in `.claude/hooks/company/goal_tracker.py` as its own
  dedicated task, now overdue after 22 cycles of the same zero-diff result.
  No product code changed for this task.
- **The "already-satisfied brief" pattern recurred (at least) a 23rd time
  for G7 on `task-20261201110415-76b7f5` (2026-12-01),** the same
  four-feature goal string (`--fix`, `.mdlintrc`, `--format text|json`,
  `--ignore`) minted repeatedly since 2026-09-13. Re-verified rather than
  assumed: `git log -- src/mdlint/cli.py src/mdlint/config.py` still shows
  no commits since ee6300e (2026-09-19, itself a prior recurrence of this
  goal), `pytest tests/test_cli.py tests/test_config.py` 94/94 passing
  (495/495 repo-wide; `PYTHONPATH=src` + the user-level pytest, since this
  worktree's `.venv` again lacks pytest), `ruff check .` and
  `ruff format --check .` clean. Read both files end-to-end again and tried
  several fresh hypotheses, all already covered or not a distinct code
  path: a config file with a mistyped top-level key (e.g. `{"enable": [...]}`
  instead of `{"enabled": [...]}`) silently falls back to running every
  rule, but that's the exact same `data.get("enabled") is None` branch
  already locked in by `test_object_without_enabled_key_returns_none` for
  `{}` — not behaviorally distinct just because unrelated sibling keys are
  present; a directory-as-file-argument case (already covered by
  `test_directory_passed_as_file_exits_two_with_stderr_message`); an
  invalid-UTF-8 *file argument*, as opposed to invalid-UTF-8 *config*
  (already covered by `test_invalid_utf8_file_exits_two_with_stderr_message`
  / `test_invalid_utf8_file_is_reported_in_json_errors`); the
  config-error-vs-ignore-error priority ordering (already covered by
  `test_invalid_config_error_takes_priority_over_invalid_ignore_pattern`);
  `--fix` with an empty `"enabled"` list (already covered by
  `test_fix_with_empty_enabled_list_leaves_the_file_untouched`). Found
  nothing genuinely new. This is now (at least) 23 consecutive cycles with
  zero core-feature gaps, re-confirming the 2026-11-17 root-cause finding:
  the worktree-local, gitignored `goal_verification_state.json`
  structurally cannot receive a verified stamp from a disposable queue-fill
  task worktree, so the admission gate can never see this goal as COMPLETE
  no matter how exhaustively it's re-verified. Per that finding's own
  recommendation, this was deliberately **not** fixed from inside this
  one-shot task — the fix still belongs in
  `.claude/hooks/company/goal_tracker.py` as its own dedicated task, now
  overdue after 23 cycles of the same zero-diff result. No product code
  changed for this task.
- **The "already-satisfied brief" pattern recurred (at least) a 24th time
  for G7 on `task-20261201171937-5616f8` (2026-12-01).** Re-verified rather
  than assumed: `git log -- src/mdlint/cli.py src/mdlint/config.py` still
  shows no commits since ee6300e (2026-09-19), `pytest tests/test_cli.py
  tests/test_config.py` 94/94 passing (496/496 repo-wide; `PYTHONPATH=src`
  + the user-level pytest, since this worktree's `.venv` again lacks
  pytest), `ruff check .` and `ruff format --check .` clean. Read both
  files end-to-end again and tried fresh hypotheses: a config `"enabled"`
  list entry that is a JSON boolean or `null` (both fail the existing
  `isinstance(item, str)` check the same way the already-tested non-string
  int item does — not a distinct code path); an `"enabled"` value that is a
  JSON object instead of a list (hits the same `not isinstance(enabled,
  list)` branch as the already-tested non-list cases); and whether
  `build_parser()`'s `--ignore` `action="append", default=[]` mutates its
  shared default list across repeated `parse_args()` calls in one process
  (verified by hand: modern argparse's `_AppendAction` copies the default
  before appending, so it does not — and `main()` calls `build_parser()`
  fresh each invocation anyway, so this was never reachable even if it had
  mutated). Found nothing genuinely new. This is now (at least) 24
  consecutive cycles with zero core-feature gaps, re-confirming the
  2026-11-17 root-cause finding: the worktree-local, gitignored
  `goal_verification_state.json` structurally cannot receive a verified
  stamp from a disposable queue-fill task worktree, so the admission gate
  can never see this goal as COMPLETE no matter how exhaustively it's
  re-verified. Per that finding's own recommendation, this was deliberately
  **not** fixed from inside this one-shot task — the fix still belongs in
  `.claude/hooks/company/goal_tracker.py` as its own dedicated task, now
  overdue after 24 cycles of the same zero-diff result. No product code
  changed for this task.
- **The "already-satisfied brief" pattern recurred (at least) a 25th time
  for G7 on `task-20261204063538-5de5d3` (2026-12-04).** Re-verified rather
  than assumed: `git log -- src/mdlint/cli.py src/mdlint/config.py` still
  shows no commits since ee6300e (2026-09-19), `pytest tests/test_cli.py
  tests/test_config.py` 95/95 passing, `ruff check .` and
  `ruff format --check .` clean (55 files already formatted). Read both
  files end-to-end again and tried fresh hypotheses: duplicate rule ids
  within an `"enabled"` list (both the duplicate-known-id and
  duplicate-unknown-id cases are already covered by
  `test_config_enabled_list_with_duplicate_rule_id_runs_that_rule_once` and
  `test_config_with_duplicate_unknown_rule_id_lists_it_once_per_occurrence`);
  the same file path passed twice in `argv` (already covered by
  `test_fix_with_the_same_file_passed_twice_is_idempotent`); a rule id in
  `"enabled"` with surrounding whitespace (e.g. `" MDS01"`) — considered
  but rejected as low-value, since it hits the exact same
  known-id-set-membership branch in `_resolve_rules` as every other
  already-tested unknown-id case, with no distinct code path to exercise.
  Found nothing genuinely new. This is now (at least) 25 consecutive
  cycles with zero core-feature gaps, re-confirming the 2026-11-17
  root-cause finding: the worktree-local, gitignored
  `goal_verification_state.json` structurally cannot receive a verified
  stamp from a disposable queue-fill task worktree, so the admission gate
  can never see this goal as COMPLETE no matter how exhaustively it's
  re-verified. Per that finding's own recommendation, this was deliberately
  **not** fixed from inside this one-shot task — the fix still belongs in
  `.claude/hooks/company/goal_tracker.py` as its own dedicated task, now
  overdue after 25 cycles of the same zero-diff result. No product code
  changed for this task.
- **The "already-satisfied brief" pattern recurred (at least) a 27th time
  for G7 on `task-20261204185914-42a760` (2026-12-04), immediately
  following the 26th round's trailing-slash `--ignore` finding.**
  Re-verified rather than assumed: `git log --stat -- src/mdlint/cli.py
  src/mdlint/config.py` still shows no commits since ee6300e
  (2026-09-19); `pytest tests/test_cli.py tests/test_config.py` 96/96
  passing (501/501 repo-wide, up from 496); `ruff check .` and
  `ruff format --check .` clean (72 files); `--cov=mdlint --cov-branch`
  shows `cli.py` and `config.py` both at 100% line and branch coverage
  (only `md_t02_ordered_list_sequential.py`, outside this goal's scope,
  has one uncovered branch). Read both files end-to-end again and tried
  fresh hypotheses: an `"enabled"` list containing a non-string item
  alongside valid ones (already covered by
  `test_enabled_list_with_non_string_item_raises_config_error` in
  `test_config.py`); a `"**/"` (recursive-glob-plus-trailing-slash)
  `--ignore` pattern, which also matches a flat top-level file — this is
  the same "empty trailing component matches trivially" mechanism the
  26th round's `test_ignore_trailing_slash_pattern_matches_flat_files_too`
  already documents for plain `"*/"`, exercising the identical
  `path.match(pattern)` line with no new branch, so rejected as low-value;
  and a combined-rule-fix scenario where a file of only blank lines might
  collapse all the way to an empty 0-byte file via MDW04's fix — traced
  through `engine.apply_fixes`'s rule ordering and confirmed MDW03 (no
  consecutive blank lines) always runs before MDW04 and collapses any
  blank run to one line + the EOF marker first, so MDW04 never actually
  sees input that would reduce it to `""` in the real combined pipeline;
  this is a rules-level question anyway, outside G7's CLI/config surface.
  Found nothing genuinely new. This is now (at least) 27 consecutive
  cycles with only one of the last two finding anything, re-confirming
  the 2026-11-17 root-cause finding: the worktree-local, gitignored
  `goal_verification_state.json` structurally cannot receive a verified
  stamp from a disposable queue-fill task worktree, so the admission gate
  can never see this goal as COMPLETE no matter how exhaustively it's
  re-verified. Per that finding's own recommendation, this was
  deliberately **not** fixed from inside this one-shot task — the fix
  still belongs in `.claude/hooks/company/goal_tracker.py` as its own
  dedicated task, now overdue after 27 cycles of the same zero-diff
  result. No product code changed for this task.
