# Changelog

Spec versions are release dates, `YYYY-MM-DD`. A second release on the same day adds a suffix: `.2`, `.3`.
Newest first. Each version lists what changed, the new files, and the **breaking** changes an existing install
must apply. Find the version you run in `spec_version` in your configs (see `README.md`, Upgrading).

## 2026-12-08

Fixes from an audit of a real install on a Codex agent that Maestro runs over SSH. Labeled by release date, as the
version scheme above says; it follows `2026-11-11.3`.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| A1 | `install_memory.py` | **Agent reached over SSH.** `plan` detects an install that runs on an SSH host for an agent of another machine's Maestro: `SSH_CONNECTION` is set and Maestro's `MAESTRO_CALLER_AGENT_ID` names an agent this host's Maestro does not know (or `--agent-id` does). It writes a `## Agent reached over SSH` plan section, turns the timeline source off (`promote.sources: ["journal"]`; an update removes `timeline` from an older install), writes no memory line into this host's agents, puts the capture lines in `MEMORY_MANUAL_STEPS.md`, and lists them as an owner step in `MEMORY_VERIFY.md`. Schedules still go to this host's Cue when it has an agent in the vault. New flag `--ssh-agent-id <id>\|none\|auto` (default `auto`). Before, the installer wired this host's own agent: the capture lines never reached the agent the human chats with, and the timeline read an agent with no human turns (0 chars every night, never flagged) | No. An SSH install moves its capture lines to an owner step |
| A2 | `install_memory.py` | `find_agent()` treats `{"success": false}` from `maestro-cli show agent` as "not found". Before, an unknown `--agent-id` became an agent with that id and no name | No |
| A3 | `install_memory.py` | `verify` adds a `timeline source` row: 0 turns in 7 days for the configured agent is `WARN`, which never fails the install. New status `WARN` | No |
| A4 | `memory_lint.py`, `memory_promote.py` | `memory_promote.py` writes per-night source statistics to `<state>/promote_nights.json` in every mode (chars per source, skipped sources, lines, lines redacted, journal files dropped). `memory_lint.py` prints `WARN timeline source` after `lint.timeline_empty_nights` (default 3) nights of a 0-char timeline, and lists warnings on the health page with a "Last promotion sources" row. Exit code unchanged | No |
| A5 | `install_memory.py` | **Codex wake line.** Only Claude Code autoloads `MEMORY.md`. For any other harness the wake line reads `MEMORY.md` unconditionally (no "if your harness has not loaded it"); with the dream on it already runs `memory.py show` unconditionally | No. Re-run to replace the line |
| A6 | `memory_promote.py`, `memory_lint.py` | **Off-limits share.** The promotion log gives the off-limits share of the day's source lines and adds a `[!WARNING]` from `promote.redaction_warn_share` (default `0.25`, from 20 lines up). `memory_lint.py` prints `WARN off_limits` for the newest night. The existing `N off-limits, M secret line(s)` text is unchanged | No |
| A7 | `memory_promote.py` | **Journal sources.** `promote.journal_glob` takes a list of globs, read in list order, so the day file can come first. The log lists every journal file with its size, prints `truncated: N files dropped` (with the dropped and cut files and sources) when `max_source_chars` cuts, and names a `<date>.md` that no glob matched (a glob such as `JOURNAL/{date}-*.md` skips it). `memory_lint.py` prints `WARN source budget` when files were dropped | No. A string glob reads as before |
| A8 | `install_memory.py` | **Full spec set.** Every apply, fresh or update, copies all 14 documents and examples into `Memory/Spec/` (adds `CLAUDE.md.fragment.md`, `rules-example.md`, the config, smoke and schedule examples) and logs the files an update added. `verify` adds a `spec set` row. `memory_lint.py` prints `WARN spec copy` when `Memory/Spec/` lacks `CHANGELOG.md`, `SPEC-README.md` or `ARCHITECTURE.md` | No |
| A9 | `install_memory.py` | After it installs PyYAML with `pip --user`, `apply` adds the user site folder to `sys.path`. Before, a machine without PyYAML crashed in `cue_write()` with `No module named 'yaml'` (found by the new Maestro-stub tests; the earlier tests all ran `--no-maestro`) | No |
| A10 | `rules-example.md` | Journal rule: scheduled jobs journal only on a change or a failure | No |
| A11 | `ARCHITECTURE.md`, `SPEC-README.md`, `memory.py` | **Recall has no search fallback**, and the docs now say so: `memory.py recall` reads the L5 store only and never calls qmd; the agent widens to search, as the instruction block's recall order says. "The agent never has to pick a backend" and "widen to T2" had read as an automatic fallback | No (docs) |
| A12 | `README.md`, `SPEC-README.md`, `Agent-Prompt.md`, `1_PLAN.md`, `3_SUMMARY.md` | New sections "Agent reached over SSH", "Journal files and the source budget", "Tuning `off_limits`", the Codex wake-up paragraph, the harness row, the update note on the spec set, and the SSH owner step in the plan and the summary. The timeline paragraph moved below the config table it had split | No (docs) |

### New tests

`test_memory_jobs.py` grows from 53 to 59: the unmatched day file and list-order globs, the truncation report
(checked against the files that really reached the model), a high and a low off-limits share, the empty-timeline
warning after 3 nights (and not after 2, or with the threshold at 4), and the spec copy warning.
`test_install_memory.py` grows from 9 to 13: the Codex wake line, the spec set on update, an agent reached over SSH
(stub `maestro-cli`: no `update-agent` call, journal-only sources, owner step, the update that drops `timeline`,
`--ssh-agent-id none`), and a local agent with an empty timeline (`WARN`, still `VERIFIED`). Mutation checks: turning
off each of A1, A3, A4, A5, A6, A7 (unmatched file, list order, dropped count) and A8 fails its test.

### Breaking

None. Re-run the installer (update mode) to get the new tools, the full spec set, the Codex wake line and, on an
SSH host, the journal-only sources and the owner step. By hand: copy `install_memory.py`, `memory_promote.py`,
`memory_lint.py`, `memory.py`, `rules-example.md` and both test files, and the whole spec set to `Memory/Spec/`.
Then set `spec_version: "2026-12-08"` after `test_memory_jobs.py` (59), `test_memory.py` (12) and
`test_install_memory.py` (13) pass.

## 2026-11-11.3

One installer fix from the re-review of the same pull request.

| # | File | Change | Breaking? |
|---|---|---|---|
| D10 | `install_memory.py` | An update plan with no `--require-review` flag shows the saved `promote.require_review` in `MEMORY_PLAN.json` and in the plan summary ("and owner review"). Before, it showed `false` while `apply` kept a saved `true`, so the plan described automatic promotion that would not happen. `options.require_review` stays `None` when the flag is omitted | No |

`test_install_memory.py` stays at 9 tests; the update test now also checks the plan. Mutation check: ignoring the
saved value fails it. Copy `install_memory.py` and `test_install_memory.py`; set `spec_version: "2026-11-11.3"`
after `test_memory_jobs.py` (53), `test_memory.py` (12) and `test_install_memory.py` (9) pass.

## 2026-11-11.2

Two installer fixes from an automated review of the playbook pull request for `2026-11-11`.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| D8 | `install_memory.py` | `--require-review` now defaults to "not given". On a fresh install that means `no`. On an update, an explicit `--require-review yes` or `no` overrides the saved `promote.require_review` (and `yes` adds `reviewed: false` if missing); without the flag the saved value stays. Before, the update merge kept a saved `false` even when the user asked for review, so promotion could write with no sign-off | No. It only does what the flag already claimed |
| D9 | `install_memory.py` | The review reminder follows the config written to disk (`wants_review_reminder()`), not the plan's default. Before, an update of an install with `require_review: true` cancelled its reminder and never scheduled a new one | No |

### New tests

`test_install_memory.py` grows from 8 to 9: an update with `--require-review yes` turns review on, a re-run
without the flag keeps it, `--require-review no` turns it off, and the reminder decision follows the config on
disk each time. Mutation checks: removing the explicit-flag override, or making the reminder ignore the config,
fails the new test.

### Breaking

None. Copy `install_memory.py` and `test_install_memory.py`, then set `spec_version: "2026-11-11.2"` in both
configs after `test_memory_jobs.py` (53), `test_memory.py` (12) and `test_install_memory.py` (9) pass.

## 2026-11-11.1

A drift warning, so an install learns that it is behind without anyone telling it. Two implementations of this spec
fell several releases behind on 2026-11-10 and 2026-11-11 because nothing checked.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| D6 | `memory_lint.py` | Nightly spec drift check. Reads the `Spec version:` line from the README of the gist named in `lint.spec_gist` (with `gh api` when `gh` is installed, else the public API) and prints `WARN spec drift: local X, live Y` when `spec_version` in `Memory/config.json` is older. The exit code never changes. A failed fetch, a missing `gh` with no network, or an unset `lint.spec_gist` logs `drift check skipped (...)`. The health page gains a "Spec version" row | No |
| D7 | `memory-config.example.json` | `lint.drift_check: true` (set `false` to turn the check off) and `lint.spec_gist: null`. The gist id is not built into the code: these files are also published in places where the gist link must not appear | No |

Versions compare by date, then suffix, with a bare date sorting before `.1`. So `2026-11-11` is older than
`2026-11-11.1`, and `2026-11-10.9` is older than `2026-11-10.13`.

### New tests

`test_memory_jobs.py` grows from 48 to 53: drift found (one `WARN` line, exit 0), no drift (equal, newer, and
`.13` against `.9`), version ordering, fetch failure (`skipped`, exit 0), and the off switch plus an unset gist
(neither fetches). Mutation check: removing the comparison fails the drift-found test.

### Breaking

None. To use the check, set `"lint": {"spec_gist": "<the gist id you installed from>"}`. Then set
`spec_version: "2026-11-11.1"` in both configs after `test_memory_jobs.py` (53), `test_memory.py` (12) and
`test_install_memory.py` (8) pass.

## 2026-11-11

No review is required by default. The owner of the reference install decided that no implementer needs a human
sign-off before promotion writes; the dry-run window before `promote.apply_after` is the safety period, and a later
spot check of what was written replaces the sign-off.

Label note: `.10` to `.13` were published on 2026-11-11 under `2026-11-10.x` labels, which broke this file's own
rule (a new date starts with no suffix). They keep their labels; this release returns to the rule.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| D1 | `memory_promote.py` | `review_gate()`: a missing `promote.require_review` now means **no review**. Only a truthy `require_review` makes the gate also wait for `promote.reviewed: true`. Before, a missing key meant review required | **Yes.** An adopter who left `require_review` out starts writing once `apply_after` has passed |
| D2 | `memory-config.example.json` | `"require_review": false`, and `reviewed` removed. `apply_after` and `mode: dry-run` unchanged | **Yes, for new installs:** they no longer wait for a sign-off |
| D3 | `install_memory.py` | `--require-review` defaults to `no`. `promote.reviewed` is written only when review is on, and the "review due" reminder is scheduled only when review is on (an existing one is cancelled either way) | **Yes, for re-runs that relied on the old default:** pass `--require-review yes` to keep a sign-off |
| D5 | `install_memory.py` | Default schedule times are now `--nightly 02:30` and `--weekly "sun 10:00"`. The old defaults were the reference install's own job times, which the `2026-11-10.2` scrub (G3) had already removed from the examples | No. A re-run without `--nightly`/`--weekly` moves the jobs to the new defaults; pass your times to keep them |
| D4 | `README.md`, `ARCHITECTURE.md` | The gate paragraph describes the new default. The exit-3 refusal and `--override-gate` rules are unchanged for anyone who turns review on. Test counts in the README corrected (they still said 37 and 11) | No (docs) |

### New tests

`test_memory_jobs.py` grows from 46 to 48: a missing `require_review` leaves the gate open after `apply_after`
(and closed before it), and `require_review: true` still closes it until `reviewed: true`. Two older G7 tests now
set `require_review: true` explicitly, since they test the review path. `test_install_memory.py` (8) asserts a
fresh install has `require_review: false` and no `reviewed` key. Mutation checks: putting back the old gate
default fails the missing-key test; putting back the installer's `yes` default fails the fresh-install test.

### Breaking

1. **Decide your gate before the next nightly run.** If you relied on the old default to keep promotion waiting,
   set `"require_review": true` (and keep `"reviewed": false`) in `Memory/config.json`. Otherwise do nothing:
   once `apply_after` has passed, promotion writes.
2. **If you re-run the installer** and want a sign-off, pass `--require-review yes`.
3. **Set `spec_version: "2026-11-11"`** in both configs after `test_memory_jobs.py` (48), `test_memory.py` (12)
   and `test_install_memory.py` (8) pass.

## 2026-11-10.13

| # | Change | Breaking? |
|---|---|---|
| R14 | `.12`'s collection check reused the variable that held the agent's name, so every `plan` with search on recorded a collection name as the agent name (it reached the config's `agent`, the home page and the seed memories). Renamed | No. Re-run `install_memory.py all` on a `.12` install to correct the name |

`test_install_memory.py` now asserts the planned agent name in the fresh-install and two-vault tests.

**Set `spec_version: "2026-11-10.13"`**; a successful `install_memory.py verify` sets it.

## 2026-11-10.12

Two follow-ups from the same review.

| # | Change | Breaking? |
|---|---|---|
| R12 | `plan` reads each planned qmd collection's folder (`qmd collection show`). A name already indexing another folder BLOCKS the plan instead of being reused, so two vaults with one slug never share a collection | No |
| R13 | A tool's pre-installer backup never overwrites an earlier backup of the same name (a timestamp is added) | No |

Kept on purpose: a tool installed before the installer existed is backed up and then upgraded, not left in place
with the new copy beside it. Leaving the old tool active would keep older installs on code without the G27 and
G29 data-loss fixes until someone moved each `.new` file by hand.

New test files: `test_install_memory.py` grows to 8 (R12, with `qmd_stub_for_tests.py` standing in for qmd). It
fails against the `.11` installer.

**Set `spec_version: "2026-11-10.12"`**; a successful `install_memory.py verify` sets it.

## 2026-11-10.11

Eleven fixes to `install_memory.py` from an automated review of the playbook pull request, plus the guard runner
the spec described but never shipped.

### Changed

| # | Change | Breaking? |
|---|---|---|
| R1 | Every model CLI is probed in turn; one failing probe no longer turns promotion and smoke off when another CLI works | No |
| R2 | The slug is stored in the config and reused on update. On a fresh install, if another vault's qmd collections already use the name, a short hash of the vault path is appended | No |
| R3 | `--agent-folder` and content folders must resolve inside the vault, or the plan is BLOCKED | No |
| R4 | An update keeps the installed `promote.apply_after`, so the plan, the reminder and the config agree | No |
| R5 | Every path and value in a scheduled command is shell-quoted (a vault path with a space broke every job) | **Yes, if your vault path has a space:** re-run `install_memory.py all` |
| R6 | A tool installed before the installer existed is copied to `<tool>.before-<spec>` before it is upgraded | No |
| R7 | A rules file the owner edited is kept; the shipped version lands beside it as `.new` | No |
| R8 | `verify` tests the review gate on a closed-gate copy of the store, never on the live store | No |
| R9 | "schedules live" requires every subscription to be enabled, not only listed | No |
| R10 | "guard holds" requires proof: the job ran, the attempted edit reached the `.rejected` copy, and the guard reported the revert | No |
| R11 | `verify` removes only a `.rejected` file it created itself | No |

### New files

`run_guarded.py`: runs one background job inside the protected-files guard (`protected_files.py`), reading the
protected list from the config. Every scheduled job uses it.

### New tests

`test_install_memory.py` grows from 3 to 7 (R3, R5, R6, R7). Mutation check: all four fail against the `.10`
installer.

### Breaking

R5 only. Then **set `spec_version: "2026-11-10.11"`**; a successful `install_memory.py verify` sets it for you.

## 2026-11-10.10

A one-command installer. The Auto Run playbook that installs this spec took about 55 minutes as 74 agent tasks,
almost all of it per-task session overhead around mechanical steps. The mechanics are now one script.

### New files

| File | What it is |
|---|---|
| `install_memory.py` | `plan` (detect + plan, changes nothing), `apply`, `verify`, or `all`. Installs the tools and spec, the store with three short seed memories, both configs, the instruction block (between `agent-memory` markers) and rules files, the first journal entry, qmd collections (embedding model in the background), the agent's nudge and new-session message (memory lines added or replaced, the rest kept), Maestro Cue subscriptions and the review reminder, and a home page. Safe to re-run. Without Maestro (`--no-maestro`) it writes the capture lines and schedules to `MEMORY_MANUAL_STEPS.md` |
| `test_install_memory.py` | 3 tests: fresh install verifies and keeps the user's instruction text; a re-run changes nothing; a tool the user edited is kept, the new copy lands as `.new` |

### Measured

The playbook rebuilt around it (3 documents, 4 tasks) installed and verified a fresh Claude Code agent in under 3
minutes, all 12 checks passing, including the smoke test with real model calls.

### Breaking

None. Existing installs can re-run `install_memory.py all` with their original options; it keeps every existing
config value, memory, index line and journal entry.

## 2026-11-10.9

Seven fixes from an automated code review of the playbook that packages this spec. Two of them prevented data loss.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G24 | `memory_smoke.py` | `"model": null` in the smoke config means the default model, as G21 does for promotion. Before, the judge crashed and the run recorded nothing | No |
| G25 | `memory_lint.py` | A missing `MEMORY.md` (wrong `store_dir`, deleted file) is reported on the health page and fails `--strict`, instead of crashing the lint | No |
| G26 | `link_store.py` | The project-folder name matches the harness: every character that is not a letter or digit becomes `-`. Before, only `/` and `.` did, so a working directory with a space or `_` pointed at a folder the harness never uses | **Yes, for such paths.** Re-run the dry run; a path with a space now resolves to the real harness folder |
| G27 | `link_store.py` | Refuses when the harness memory folder already is the store. Before, every file counted as a clash and the folder, which was the store, was deleted | No. **Data loss fixed** |
| G28 | `memory_index_check.py` | Shard pointers resolve against the file that holds them, and a shard outside the store (`promote.promoted_shard`) is read. Before, a supported layout failed every daily check | No |
| G29 | `memory.py` | When the call budget stops extraction, the day's sessions stay unreplayed. Before, they were marked replayed and the chunks never sent were lost for good | No. **Data loss fixed** |
| G30 | `README.md` | The transcript step computes the project slug instead of a `<cwd-slug>` placeholder the shell reads as a redirect, and creating the promoted shard no longer overwrites an existing one on a re-run | No (docs) |

### New tests

`test_memory_jobs.py` grows from 40 to 45 (G24 to G28) and `test_memory.py` from 11 to 12 (G29). Mutation check:
all six fail against the `.8` code.

### Breaking

1. **G26:** if the agent's working directory contains a character other than a letter, digit, `/` or `.`, re-run
   `link_store.py` (dry run first). An earlier run may have linked a folder the harness does not read.
2. **Set `spec_version: "2026-11-10.9"`** in both configs after `test_memory_jobs.py` (45) and `test_memory.py`
   (12) pass.

## 2026-11-10.8

One bug found by a live install of the Auto Run playbook on a fresh agent.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G23 | `memory_smoke.py` | The judge sees up to `JUDGE_CHARS` (6000) characters of each recalled memory, not the first 1200. A memory whose answer sat past character 1200 failed its own smoke question even though recall ranked it first. In the reference install 160 of 232 memories are longer than 1200 characters; the longest is 5141 | No. A smoke run can only pass more often for a correct store |

### New tests

`test_memory_jobs.py` grows from 39 to 40: `test_g23_smoke_judge_sees_text_past_1200_chars` (the answer sits after
1700 characters of filler). Mutation check: it fails against the `.7` `memory_smoke.py`.

### Breaking

None. Copy `memory_smoke.py` and `test_memory_jobs.py`, then **set `spec_version: "2026-11-10.8"`** in both configs
after `test_memory_jobs.py` (40) and `test_memory.py` (11) pass.

## 2026-11-10.7

Two bugs found by the agent that packaged this spec as an Auto Run playbook.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G21 | `memory_promote.py` | `"model": null` in the promote config now means the default model. Before, `null` reached the model call as `None` and crashed the extraction step (`replace() argument 2 must be str`), so the night was lost | No |
| G22 | `memory_promote.py` | The Promotions log no longer ends with a hardcoded tag from the reference install's own vault conventions | No (cosmetic) |

### New tests

`test_memory_jobs.py` grows from 37 to 39: `test_g21_null_model_falls_back_to_the_default` and
`test_g22_promotions_log_carries_no_vault_tag`. Mutation check: both fail against the `.6` `memory_promote.py`.

### Breaking

None. Copy `memory_promote.py` and `test_memory_jobs.py`, then **set `spec_version: "2026-11-10.7"`** in both configs
after `test_memory_jobs.py` (39) and `test_memory.py` (11) pass.

## 2026-11-10.6

One secret-filter gap (G19) and one documentation fix (G20), both from an implementer's `.5` run.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G19 | `memstore.py` | New pattern `authorization` in `SECRET_PATTERNS`: an authorization header or assignment, case-insensitive, `:` or `=`, any scheme (`Basic`, `Token`, `Digest`, ...) or none, optional quotes as in JSON. Before, only `Bearer` values were caught, so `Authorization: Basic ...`, `Authorization: Token ...` and bare values reached the model | **Yes, can reduce promotions.** More source lines are redacted before the model, and more candidates are dropped as "contains a secret" |
| G20 | `README.md` | The timeline source needs Maestro CLI `1.1.1-RC` or later. Older versions such as `1.1.0-RC` have no `timeline` command and log `skipped (exit 1: ...)` | No (docs) |

### New tests

`test_memory_jobs.py` grows from 36 to 37: `test_g19_every_authorization_form_is_redacted` covers `Basic`, `Token`,
a bare value with `:`, a bare value with `=` and a quoted JSON header, plus three ordinary sentences that must not
match. The credential-coverage test gains an `authorization` sample. Values are filler assembled at run time.
Mutation check: removing the pattern, or narrowing it to `Bearer` only, fails both tests.

### Breaking

1. **G19:** no config change. Copy `memstore.py` and `test_memory_jobs.py`. Expect a few more
   `[redacted: secret]` lines in the first week's Promotions logs.
2. **Set `spec_version: "2026-11-10.6"`** in both configs after `test_memory_jobs.py` (37) and `test_memory.py`
   (11) pass and one nightly promotion, lint and smoke have run.

## 2026-11-10.5

Three defects (G16 to G18) from an implementer's `.4` run. G16 is a privacy fix and can reduce promotions.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G16 | `memstore.py` | `SECRET_RE` is now built from a named list, `SECRET_PATTERNS`. Added: GitHub fine-grained tokens (`github_pat_`), **secret gist URLs** (`gist.github.com` and `gist.githubusercontent.com` with a 20 to 40 hex id), `ASIA` cloud key ids, chat webhooks, Google API keys, payment keys (`sk_live_`, `rk_test_` style), GitLab tokens (`glpat-`), npm tokens (`npm_`), JWTs, and credentials inside URLs (`scheme://user:pass@`). Kept and now tested one by one: `sk-` (covers `sk-ant-`, `sk-proj-`), `ghp_`/`gho_`/`ghs_`/`ghu_`/`ghr_`, `AKIA`, `xox[abposr]-`, PEM private-key headers, `Bearer` headers, `password=`/`token=` assignments | **Yes, can reduce promotions.** More source lines are redacted before the model, and more candidates are dropped as "contains a secret". A journal line that shares a gist link is now redacted |
| G17 | `memory_promote.py` | The timeline command's exit code is checked before its output is read. Non-zero: the source is logged as `skipped (exit N: <first stderr line>)` and not parsed. Exit 0 with output that is not JSON: `skipped (timeline output is not JSON: ...)`. The README names the command and the CLI version it was built against | No. A broken timeline was already lost; now the log says why |
| G18 | `memstore.py`, `memory_promote.py` | Config `store_dir` (top level): the fact store folder that holds `MEMORY.md`, relative to `Memory/` or absolute, default `Store`, `"."` = flat. Never auto-detected. The default promoted shard follows it (`<store_dir>/index_promoted.md`), so `promote.promoted_shard` is only needed for a shard outside the store folder. A missing store folder or `MEMORY.md` makes apply mode exit 2 with `no core index at ... (check config store_dir)` | **Yes, for a flat layout that relied on a local fallback**: set `store_dir: "."` or the jobs read an empty `Memory/Store/`. Default layouts are unaffected |

### New tests

`test_memory_jobs.py` grows from 28 to 36: 3 for G16 (one assertion per named pattern and every listed prefix,
ordinary text that must not match, and an end-to-end run where a fine-grained token and a secret gist URL never
reach the model), 2 for G17 (a stub CLI that exits 1 with `unknown command 'timeline'`, and one that prints
non-JSON), 3 for G18 (flat layout, no silent fallback, missing store folder). Every credential value in the tests
is synthetic and assembled at run time, so the file holds nothing token-shaped. Each new guard was
mutation-checked: removing a pattern, weakening one, dropping the exit-code check, ignoring `store_dir`, adding a
silent fallback, or pinning the shard default each fails its own test.

### Breaking

1. **G18, flat layout:** set `"store_dir": "."` at the top level of `Memory/config.json`, remove any local
   fallback in `memstore.py`, and remove `promote.promoted_shard` if it only pointed at `Memory/index_promoted.md`
   (the default now resolves there). `MEMORY.md` keeps its `(index_promoted.md)` pointer.
2. **G16:** no config change. Expect more `[redacted: secret]` lines and some "contains a secret" drops; read the
   counts in the first week's Promotions logs.
3. **Set `spec_version: "2026-11-10.5"`** in both configs after `test_memory_jobs.py` (36) and `test_memory.py`
   (11) pass and one nightly promotion, lint and smoke have run.

## 2026-11-10.4

Portability and privacy. Four defects (G12 to G15) found by an implementer running on Linux with Codex and a
different journal layout. G13 is a privacy fix and can reduce promotions.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G12 | `memory_promote.py` | The Maestro CLI is resolved in this order: env `MAESTRO_CLI`, config `promote.maestro_cli`, `maestro-cli` on `PATH`, the macOS app bundle. A `.js` path runs under `node`. When none is found, or the timeline command fails, the source is logged as **skipped** with the reason (Promotions log, "Sources:" line), never reported as an empty source | No. macOS installs resolve as before. A Linux install that silently got 0 chars now sees why |
| G13 | `memory_promote.py`, `memstore.py` | **Every source is redacted before the model call.** A line that matches `promote.off_limits` or a credential pattern (`memstore.SECRET_RE`: API keys, cloud and chat tokens, private-key headers, bearer tokens, `password=`/`token=` style assignments) is replaced by `[redacted: off-limits]` or `[redacted: secret]`. Counts go on the log's "Sources:" line. The candidate filter keeps its off-limits check and gains the secret check. The G10 quote check runs on the redacted text, so a quote of a redacted line is dropped as `unquoted` | **Yes, can reduce promotions.** Memories that used to come from a line naming an off-limits topic, or a line holding a credential, are no longer proposed |
| G14 | `memory_promote.py` | Config `promote.journal_glob`: the journal files of a day, relative to the agent folder (`..` allowed) or absolute, `{date}` = `YYYY-MM-DD`. Default `Journal/{date}.md`, which is the old layout. Several files for one day are read in name order, each under a `### file:` header | No |
| G15 | `memory.py`, `memstore.py`, `memory_promote.py`, `memory_smoke.py` | Config `model_cmd`: the argv of any headless model CLI, prompt on **stdin**, answer on stdout, `{model}` replaced by the job's model. Absent or `null` means `["claude", "-p", "--model", "{model}"]`: the requested `["claude", "-p"]` plus the model name, so the per-job model choice is kept. Used by the L5 dream, promotion and the gist's smoke judge. L5 gains a `model` config key (default `haiku`); `MEMORY_MODEL` still wins. A Codex example is in the README, marked untested by the spec author | **Yes, for code that called the gist's `memstore.run_claude()`**: it is gone; call `memstore.model_call(prompt, model)`. A local patch of `_claude()` or of the `claude -p` line should be replaced by `model_cmd`. The default call now sends the prompt on stdin instead of as an argument (verified with Claude Code; same answers) |

### New tests

`test_memory_jobs.py` grows from 18 to 28 tests (3 for G12, 2 for G13, 2 for G14, 3 for G15). `test_memory.py`
grows from 10 to 11 (G15 for L5). Every new guard was mutation-checked: disabling it fails its own test. Model
stubs print a channel label and a token footer around the answer, the way Codex does.

### Breaking

1. **G15: replace local model patches.** Delete any patch of `memory.py`'s `_claude()` or of the `claude -p` call
   in `memstore.py` or `memory_promote.py`. Set `model_cmd` in BOTH configs instead (the L5 `config.json` and
   `Memory/config.json`). Code that imports `memstore.run_claude` must call `memstore.model_call(prompt, model)`.
2. **G13: expect fewer promotions.** No config change. For the first week, read the "redacted before the model"
   counts and the `(N unquoted)` count in each Promotions log.
3. **G12 / G14: replace local path patches** with `promote.maestro_cli` and `promote.journal_glob`.
4. **Set `spec_version: "2026-11-10.4"`** in both configs after `test_memory_jobs.py` (28) and `test_memory.py`
   (11) pass and one nightly promotion, lint and smoke have run.

## 2026-11-10.3

Seven open defects (G5 to G11) found while implementing `.2`, fixed. Each item says whether it breaks an existing
install. G7, G8 and G10 can change what an existing install promotes.

### Changed

| # | File | Change | Breaking? |
|---|---|---|---|
| G5 | `README.md` | Describes the G4 behavior: apply mode with no shard writes nothing, does not mark the day done, exits 2 | No (docs) |
| G6 | `memory_promote.py`, `README.md`, `ARCHITECTURE.md` | The docstring, README and architecture list the real exit codes: 0 ran or skipped (a transient model failure is logged and retried), 2 setup error (shard or pointer missing; also bad usage), 3 refused by the review gate, 1 crash | No (docs; exit 3 is new with G7) |
| G7 | `memory_promote.py`, `memory-config.example.json` | **Every path to apply obeys the review gate**: `promote.apply_after` reached AND `promote.reviewed: true` (skip the second part with `promote.require_review: false`). The nightly switch from dry-run to apply happens only when the gate is open. An explicit apply (`--apply` or `promote.mode: apply`) against a closed gate is refused: nothing written, day not marked, exit 3. `--override-gate` is the only bypass; no scheduler example uses it | **Yes.** An install past its `apply_after` stops applying until `reviewed: true` is set. `--apply` before the date now exits 3 instead of writing |
| G8 | `memory_promote.py`, `memstore.py` | Apply mode also fails closed (exit 2, nothing written, day not marked) when the shard exists but `MEMORY.md` has no pointer line to it | **Yes**, if your `MEMORY.md` lacks the pointer: apply stops until you add it |
| G9 | `memory_smoke.py` | The judge's reply is read for the first line that is only YES or NO (markdown, quotes and a full stop allowed). Channel labels, preambles and footers are ignored. No such line counts as a miss for answer AND abstain questions. The judge prompt asks for the verdict on its own line | **Yes, for installs that use the gist's judge**: a reply such as "Yes, they do" passed before and is now a miss. A custom `judge()` that returns a float is unaffected; it may now return `None` for "no verdict" |
| G10 | `memory_promote.py`, `memstore.py` | Each proposal's `quote` must appear in that day's captured source text, as the model saw it, normalized with the G1 rules (lowercase, punctuation as spaces, whole words, within one line, at least 3 words or a whole line). Anything else is dropped and counted as `unquoted` on the Promotions log's first line | **Yes.** Paraphrased or invented quotes were accepted before; those proposals are now dropped, so fewer memories are promoted |
| G11 | `memstore.py`, `memory_promote.py`, `memory-config.example.json` | Optional `promote.promoted_shard`: the shard path relative to the `Memory/` folder (or absolute). Default unchanged, `Store/index_promoted.md`. G4 and G8 use the resolved path; the `MEMORY.md` pointer is the shard's path relative to `MEMORY.md` | No. A local patch that moved the shard can be replaced by the key |

### New files

| File | What it is |
|---|---|
| `test_memory_jobs.py` | 18 tests for promotion and smoke, one or more per item above; temp vaults, model stubbed. Each guard was mutation-checked: disabling it fails its own test |

### Breaking

Apply in this order (the README's Upgrading section has the general procedure):

1. **G7, review gate.** Add `"require_review": true` and `"reviewed": false` under `promote` in
   `<AGENT_VAULT>/<AGENT_DIR>/Memory/config.json`. Read the dry-run logs in `Memory/Promotions/`; set
   `"reviewed": true` only when they are right. If your design treats the dry-run period itself as the review, set
   `"require_review": false` instead and say so in your journal. Remove `--apply` from any schedule; the gate now
   decides.
2. **G8, pointer.** Make sure `MEMORY.md` links the shard by its path relative to `MEMORY.md`, for example
   `- [Promoted](index_promoted.md) (0): ...`.
3. **G10, quotes.** No config change. Expect fewer promotions: read the `(N unquoted)` count on each log's first
   line for the first week.
4. **G9, smoke judge.** If you use the gist's `judge()`, take the new one. If your model client wraps answers in
   labels or footers, the new parser handles that; a reply with no YES or NO line is now a miss.
5. **Set `spec_version: "2026-11-10.3"`** in both configs after `test_memory_jobs.py` and `test_memory.py` pass and
   one nightly promotion and lint have run.

## 2026-11-10.2

Four defects reported by an implementer on its first live run, fixed.

### Changed

- **G1, L5 evidence rule (`memory.py`).** The extraction prompt let a fact come from assistant text, and nothing
  checked the quote; on a first live run, assistant context was stored as something the owner said. Now every
  candidate must carry `evidence`: 3 or more words copied from ONE owner turn or ONE task-result turn (or that
  whole turn if it is shorter). Assistant lines never count. A candidate without a matching quote is dropped and
  counted as `unquoted` in the dream log and in `history.jsonl`. The quote, not the model's claim, now sets
  `said_by` (`owner` or `task`). New test: `test_extract_requires_a_quote_from_an_owner_turn`.
- **G2, adapter contract (`SESSION-FORMAT.md`, new).** The session format `memory.py` reads is now a written
  contract: layout, line grammar, labels and what each replays as, what a converter must leave out,
  idempotency, and acceptance checks. A Codex, orchestrator or voice-app converter targets it; `cc_sessions.py`
  is the Claude Code example.
- **G3, placeholders in the schedule examples.** `cue.example.yaml`, the launchd plist and the cron lines carried
  times from a real environment. Every time, ID, cwd slug and time zone is now a `<PLACEHOLDER>`.
  `memstore.py`'s default `AGENT_TZ` is now `UTC`.
- **G4, promotion fails closed (`memory_promote.py`).** Apply mode without `Memory/Store/index_promoted.md` used to
  write memory files it could not index and mark the day done. It now stops before the model call, writes
  nothing, leaves the day unmarked, prints the reason to stderr and exits 2.

### New files

| File | What it is |
|---|---|
| `SESSION-FORMAT.md` | The L5 input contract for converters |

### Breaking

1. **L5: candidates without `evidence` are now dropped.** Stored memories are not touched. But if you replaced
   `_claude()` with your own client, or your test stubs return candidates without `evidence`, every candidate is
   dropped from now on. Return the quote. Check: after one real dream, `unquoted` in `Dreams/<day>.md` must be
   lower than the number of candidates.
2. **L5: speaker values must follow the contract.** A memory can only be supported by a turn whose replayed
   speaker starts with `OWNER` or is exactly `TASK RESULT`. If you changed the right-hand values in `roles`
   (for example to your own name), change them back, or nothing will be extracted.
3. **L5: `said_by` comes from the quote.** A candidate the model labelled `owner` but that quotes a task-result
   turn is stored as `task`, and so ranks lower in contradictions.
4. **`AGENT_TZ` now defaults to `UTC`.** If you relied on the default, "yesterday" for
   promotion shifts. Set `AGENT_TZ` explicitly.
5. **Promotion now exits 2 when the promoted shard is missing.** A scheduler that alerts on a non-zero exit will
   alert. That is the intent: create the shard (see 2026-11-10, item 4).
6. **Schedule examples no longer load as-is.** The plist fails `plutil -lint` until `HOUR` and `MINUTE` are
   replaced. Installed schedules are not affected.
7. **Set `spec_version: "2026-11-10.2"`** in both configs after `test_memory.py` passes (10 tests) and one dream
   has run.

## 2026-11-10

The first versioned release. It covers every gist revision so far (`88396d4` first publish, `7716887`,
`72e02c5`) and this release. An install built from any of those revisions has no `spec_version` field. Treat it
as older than `2026-11-10` and apply the breaking items below.

### Changed

- **The owner's ask: implement the designed memory.** Until now promotion, lint, decisions and the smoke test
  existed only on paper. The items below are that build.
- **Capture no longer depends on hooks.** Not every harness has lifecycle hooks. L6 is now optional. Capture runs on a standing
  journal nudge appended to every user message, the orchestrator's turn history, and scheduled ingests. A
  comparison with a hook-based starter kit showed that its value was promotion, which we lacked, not capture,
  which we had. (`7716887`)
- **Promotion layer built: L3 journal to L2 store, nightly.** One extraction call per night, validated, written
  with `sources:` and `said_by:`, logged to `Memory/Promotions/<day>.md`. Dry-run until `promote.apply_after`.
  (`72e02c5`)
- **Lint, decisions and smoke test built.** `memory_lint.py` (no model): dead paths and `verified:` stamps,
  decision records with machine-checkable `reopen_if`, index integrity, a health page. `memory_smoke.py`: fixed
  questions, at least 3 of which must be refused. Five former known gaps closed. (`72e02c5`)
- **Protected files.** Every background job snapshots the agent's identity files (CLAUDE.md, rules) and restores
  them afterwards, so a job that writes memory cannot also rewrite the agent. (`72e02c5`)
- **Lenient front-matter parsing.** 5 of 230 real memories were invisible to strict YAML parsers because of an
  unquoted colon in `description`. `memstore.py` parses them. (`72e02c5`)
- **Versioning (this release).** `Spec version:` line in `README.md` and `ARCHITECTURE.md`, `spec_version` in
  both example configs, this dated changelog, and an Upgrading section in `README.md`.
- **Docs completed (this release).** `harness-memory-format.md` documents the new L2 metadata fields.
  `CLAUDE.md.fragment.md` names the nightly jobs and the version rule. `README.md` lists the PyYAML dependency and
  the `index_promoted.md` shard that promotion needs.

### New files

| File | Since | What it is |
|---|---|---|
| `CHANGELOG.md` | `7716887` | This file |
| `memstore.py` | `72e02c5` | Shared store access: lenient parse, metadata edits, index pointers, lexical recall, switches, model call |
| `memory_promote.py` | `72e02c5` | Nightly L3 to L2 promotion |
| `memory_lint.py` | `72e02c5` | Nightly lint and health page, no model |
| `memory_smoke.py` | `72e02c5` | Weekly answers-and-refusals test |
| `protected_files.py` | `72e02c5` | Snapshot and restore of identity files around background jobs |
| `memory-config.example.json` | `72e02c5` | Config for the four files above |
| `smoke.example.json` | `72e02c5` | Smoke-test question format |

The original 16 files did not change shape. `cue.example.yaml` gained two jobs. No L5 file changed:
`memory.py`, `test_memory.py`, `memory-record.schema.json` and `config.example.json` work as before
(`config.example.json` gained only `spec_version`).

### Breaking

For an install built from `88396d4` (or a partial build of a later revision):

1. **A second config file.** The new jobs read `<AGENT_VAULT>/<AGENT_DIR>/Memory/config.json`, copied from
   `memory-config.example.json`. It is not the L5 store's `config.json` (`$MEMORY_DIR/config.json`). Keep them
   apart. If the new file is missing or unreadable, the jobs treat memory as off and do nothing.
2. **New environment variables.** `AGENT_VAULT` (default `~/Vault`), `AGENT_DIR` (default `Agent`),
   `AGENT_MEMORY_STATE` (default `~/.config/agent-memory`), `AGENT_TZ` (set yours; the default is `UTC` since 2026-11-10.2).
   `AGENT_MEMORY=0` now stops the new jobs too.
3. **New dependency: PyYAML.** `memstore.py` imports it at load.
4. **Create the promoted shard before apply mode.** `Memory/Store/index_promoted.md`, plus a pointer line for it
   in `MEMORY.md`. Without it, apply mode writes memory files it cannot index.
5. **Wrap every background job with `protected_files` before you schedule promotion.** Order matters: the guard
   must exist before the first job that writes memory.
6. **The first lint run writes to existing memory files.** It adds `verified: <date>` to every memory whose paths
   all resolve. Expect one sync diff across most of the store. Run `memory_lint.py --no-write` first to see the
   report without changes.
7. **Set `spec_version: "2026-11-10"`** in both configs, after the README checks for steps 8 and 9 pass.

## Before versioning

Design history, from before the spec had versions. Kept for the reasons behind the design.

| Date | Change | Why |
|---|---|---|
| 2026-11-06 | L5 dream live in one agent | First production run of `memory.py` |
| 2026-11-05 | Added gaps: no `sources:`/`verified:` fields, no `said_by` on L2, no scheduled abstention test, no `reopen_if` decision records | Comparison with a plain-markdown "second brain" that traces every claim to a dated source |
| 2026-10-15 | L1 index split into domain shards | Index back over the load limit |
| 2026-09-09 | Static weighted recall replaced by lexical + adjacency, R as tie-breaker; abstention made a gate | Backtest: the weighted score lost to plain lexical search |
| 2026-09-04 | One store for every account via symlinks; external memory engine rejected | Account rotation forked memory; the engine wanted to be a second system of record |
| 2026-09-03 | Design written | Built-in index over its load limit and silently truncating |
