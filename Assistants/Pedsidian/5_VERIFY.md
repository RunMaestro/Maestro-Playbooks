# Document 5: Verify the Install

## Context

- **Playbook:** Pedsidian
- **Agent:** {{AGENT_NAME}}
- **Auto Run Folder:** {{AUTORUN_FOLDER}}
- **Date:** {{DATE}}

## Purpose

Check the vault against the plan, from disk, and record a verdict. This
document reads and changes nothing; a fix is a next step for the report, not
something to do here.

Write every check to `{{AUTORUN_FOLDER}}/PEDSIDIAN_VERIFY.md`, one line each:
the check, `PASS`, `FAIL: <what is wrong>`, or `N/A: <why>`. Read every value
from the `## Resolved` section of `PEDSIDIAN_CONFIG.md`. `<vault>` is `VAULT`;
`<agent>` is `<vault>/<AGENT_FOLDER>`.

## Tasks

### Task 1: Preconditions

- [ ] **Start the record**: If `PEDSIDIAN_INSTALL_LOG.md` does not exist, write
      `PEDSIDIAN_VERIFY.md` with the single line `VERDICT: FAILED (nothing was installed)`,
      mark every remaining task complete, and stop. Otherwise start
      `PEDSIDIAN_VERIFY.md` with a `# Pedsidian Verify` heading and the date.

### Task 2: Verify the core

- [ ] **Check the core from disk**, under `## Core`:
      - Every folder the plan marked `CREATE` exists.
      - `<agent>/Reminders.md`, `<agent>/Open Threads.md`,
        `<agent>/Tools/Tool Index.md` exist, and a journal file for `{{DATE}}`
        exists in `<agent>/Journal/` with a `Summary::` line.
      - `<vault>/CLAUDE.md` contains exactly one `<!-- pedsidian:begin -->` and
        one `<!-- pedsidian:end -->`, and
        `grep -c '__[A-Z_]*__' "<vault>/CLAUDE.md"` prints `0`.
      - If the plan said `APPEND BLOCK` or `REPLACE BLOCK`: the text outside the
        block is still there (compare the line count before the block with the
        count the install log recorded).
      - The note count check in the install log says `CORE: DONE`.

### Task 3: Verify the components

- [ ] **Check each selected component**, under `## Components`. A component
      that is not in `COMPONENTS` gets no line. A `BLOCKED` one gets
      `N/A: blocked by <what>`.
      - `dashboards`: `<vault>/🎛️ Life Dashboard.md` and
        `<vault>/Templates/Person.md` exist with no `__TOKEN__` left. Each
        ` ```dataviewjs ` block in the dashboard parses as JavaScript: extract
        each block to a temporary `.js` file wrapped in
        `async function f(dv) { ... }` and run `node --check` on it when `node`
        is present (`N/A` otherwise).
      - `plugins`: for each planned plugin,
        `.obsidian/plugins/<id>/main.js` and `manifest.json` exist and the id is
        listed in `.obsidian/community-plugins.json`; `dataview/data.json` has
        `enableDataviewJs: true`; the `.pedsidian-backup` copies exist where
        the plan said to make them.
      - `cli`: each script exists in `INSTALL_DIR`, is executable, contains no
        `__TOKEN__`, and `bash -n` passes on it. `pedsidian-journal-context 1`
        exits 0.
      - `content-farm`: the three folders exist. Tool presence is information,
        not a check.
      - `memory-search`: `qmd collection list` shows the vault, and one
        `qmd query` returns at least one result.
      - `lsp`: `~/.claude/settings.json` parses as JSON
        (`python3 -m json.tool`), its `env.ENABLE_LSP_TOOL` is `"1"`, the
        backup exists, and `claude plugin list` shows both LSP plugins.

### Task 4: Record the verdict

- [ ] **Write the verdict** as the last line of `PEDSIDIAN_VERIFY.md`, exactly
      one of:
      - `VERDICT: VERIFIED` when every check passed.
      - `VERDICT: VERIFIED-WITH-GAPS` when the core passed and only optional
        components failed or were blocked. Name them on the line.
      - `VERDICT: FAILED` when any core check failed.
      Above the verdict, add a `## Needs a human` list of what only the vault
      owner can do, always including, when `plugins` or `dashboards` was
      selected: open the vault in Obsidian, turn off Restricted mode
      (Settings > Community plugins > Turn on community plugins), and reload
      Obsidian only if it had this vault open during the install
      (`OBSIDIAN_HAS_VAULT_OPEN` in `PEDSIDIAN_DETECT.md`).
