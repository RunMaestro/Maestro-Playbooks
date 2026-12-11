# Document 2: Plan the Install

## Context

- **Playbook:** Pedsidian
- **Agent:** {{AGENT_NAME}}
- **Auto Run Folder:** {{AUTORUN_FOLDER}}
- **Date:** {{DATE}}

## Purpose

Turn the survey into an exact list of actions, so documents 3 and 4 execute
without deciding anything. Each action is one line with a status, and every
line that touches an existing file says how the existing content is protected.

**This document changes nothing outside the Auto Run folder.** It reads
`PEDSIDIAN_CONFIG.md` and `PEDSIDIAN_DETECT.md` and writes
`{{AUTORUN_FOLDER}}/PEDSIDIAN_PLAN.md`.

## Tasks

### Task 1: Preconditions

- [ ] **Confirm the inputs exist**: If `PEDSIDIAN_DETECT.md` does not end with
      `DETECT: DONE`, write a halt marker below this task (an HTML comment whose
      entire body is
      `maestro:halt: run 1_DETECT.md first; the survey is missing.`), leave
      this task unchecked, and stop. If `{{AUTORUN_FOLDER}}/PEDSIDIAN_PLAN.md`
      already exists and ends with `PLAN: DONE`, mark every remaining task
      complete and stop.

### Task 2: Plan the core

- [ ] **List the core actions**: Start `PEDSIDIAN_PLAN.md` with a
      `## Core` table of `Action | Target | Status`, where Status is `CREATE`,
      `SKIP (exists)`, or `APPEND BLOCK`. Cover, in this order:
      1. Each folder in `LIFE_DOMAINS` that does not exist (case-insensitively)
         at the vault root: `CREATE`. One that exists: `SKIP (exists)` with
         its existing spelling.
      2. `<AGENT_FOLDER>/` and its `Journal/`, `Tasks/`, `Tools/`, `Stats/`,
         `Auto Run Docs/` subfolders.
      3. `<AGENT_FOLDER>/Reminders.md`, `<AGENT_FOLDER>/Open Threads.md`,
         `<AGENT_FOLDER>/Tools/Tool Index.md`, and today's first agent journal
         entry `<AGENT_FOLDER>/Journal/{{DATE}}.md`. Each is `CREATE` only when
         missing; an existing one is `SKIP (exists)` and is never edited.
      4. `CLAUDE.md` at the vault root from `assets/vault-CLAUDE.md`: `CREATE`
         when missing; `APPEND BLOCK` when it exists without a
         `<!-- pedsidian:begin -->` block; `REPLACE BLOCK` when it already has
         one (a re-run). Never a whole-file overwrite.

### Task 3: Plan the components

- [ ] **List each selected component's actions**: For each name in
      `COMPONENTS`, add a `## Component: <name>` section with the same table.
      A component whose survey line is `MISSING` gets one row
      `Skip component | <name> | BLOCKED: <what is missing>` and nothing else.
      Leave every unselected component out of the plan entirely.
      - `dashboards`: `🎛️ Life Dashboard.md` at the vault root from
        `assets/Life-Dashboard.md`, and `Templates/Person.md` from
        `assets/Person-Template.md`. Either one that exists is `SKIP (exists)`.
      - `plugins`: one row per plugin not already installed, with its id and
        repository: `dataview` `blacksmithgu/obsidian-dataview`,
        `templater-obsidian` `SilentVoid13/Templater`, `obsidian-tasks-plugin`
        `obsidian-tasks-group/obsidian-tasks`, `omnisearch`
        `scambier/obsidian-omnisearch`. Then a row
        `Back up | .obsidian/community-plugins.json` and a row
        `Enable DataviewJS | .obsidian/plugins/dataview/data.json` (skipped when
        the survey shows it is already on).
      - `cli`: one row per script, installed without its `.sh` suffix:
        `pedsidian-backup`, `pedsidian-journal-context`, `pedsidian-save`, into
        `INSTALL_DIR`. A script that already exists there and differs from the
        asset is `SKIP (exists, differs)`, never overwritten.
      - `content-farm`: `Content Farm/Inbox/`, `Content Farm/Archive/`, and
        `Fabric/` folders, plus one row per tool (`fabric`, `rssidian`,
        `podsidian`) with `PRESENT` or `NOT INSTALLED (report only)`. This
        component installs none of the three: each needs an API key.
      - `memory-search`: `npm install -g @tobilu/qmd` unless `qmd` is present,
        then `qmd collection add "<vault>" --name <vault folder name>`, then
        `qmd embed`. Skip the collection row when the survey shows the vault is
        already a collection.
      - `lsp`: back up `~/.claude/settings.json`, `npm i -g pyright`,
        `npm i -g typescript-language-server typescript`, merge
        `"env": {"ENABLE_LSP_TOOL": "1"}` into the settings, then
        `claude plugin install pyright-lsp` and
        `claude plugin install typescript-lsp`.

### Task 4: Close the plan

- [ ] **Check the plan for conflicts**: Read the whole plan once. Every row that
      targets an existing path must be `SKIP`, `APPEND BLOCK`, `REPLACE BLOCK`,
      or a backup. If any row would overwrite or delete an existing file,
      change it to `SKIP (exists)` and note why under `## Conflicts`. End the
      file with the line `PLAN: DONE`.
