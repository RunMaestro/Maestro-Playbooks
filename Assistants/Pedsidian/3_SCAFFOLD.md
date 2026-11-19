# Document 3: Build the Core

## Context

- **Playbook:** Pedsidian
- **Agent:** {{AGENT_NAME}}
- **Auto Run Folder:** {{AUTORUN_FOLDER}}
- **Date:** {{DATE}}

## Purpose

Execute the `## Core` section of `{{AUTORUN_FOLDER}}/PEDSIDIAN_PLAN.md`: the
life-domain folders, the agent folder, and the vault `CLAUDE.md`. Do exactly
what the plan says, row by row. A row marked `SKIP` is skipped, even if it now
looks safe to do.

Append every command you run and its result to
`{{AUTORUN_FOLDER}}/PEDSIDIAN_INSTALL_LOG.md` under a `## Core` heading, one
bullet per action: the action, the path, and `DONE`, `SKIPPED`, or
`FAILED: <error>`. The report is built from this log, not from the plan.

Read every value from the `## Resolved` section of `PEDSIDIAN_CONFIG.md`.
`<vault>` is `VAULT`; `<agent>` is `<vault>/<AGENT_FOLDER>`.

## Tasks

### Task 1: Preconditions

- [ ] **Confirm the plan exists**: If `PEDSIDIAN_PLAN.md` does not end with
      `PLAN: DONE`, write a halt marker below this task (an HTML comment whose
      entire body is
      `maestro:halt: run 2_PLAN.md first; there is no plan to execute.`),
      leave this task unchecked, and stop. Otherwise create
      `PEDSIDIAN_INSTALL_LOG.md` if it does not exist, with a
      `# Pedsidian Install Log` heading and the date.

### Task 2: Folders

- [ ] **Create the planned folders**: For every `CREATE` row in `## Core` that
      names a folder (life domains, the agent folder, and its five subfolders),
      run `mkdir -p` on it. Log each one. Do not create a folder the plan marks
      `SKIP (exists)`, even under a different case.

### Task 3: The agent's files

- [ ] **Create the agent's working files**, each only if its plan row is
      `CREATE`:
      - `<agent>/Reminders.md`:
        ```markdown
        # Reminders

        Open checkboxes only. An item gets in when it has a date and a reason
        it cannot be done now; anything else goes to Open Threads.

        ```
      - `<agent>/Open Threads.md`:
        ```markdown
        # Open Threads

        Thinking that is not a task: questions, half-ideas, things to revisit.
        The agent reads this; the vault owner is never expected to.

        ```
      - `<agent>/Tools/Tool Index.md`:
        ```markdown
        # 📇 Tool Index

        Every tool the agent has built, one row each. Check this before writing
        a new tool or saying something cannot be done.

        | Tool | Path | What it does | Example |
        | --- | --- | --- | --- |
        ```
        If the `cli` component is in `COMPONENTS`, add one row per script it
        will install (`pedsidian-backup`, `pedsidian-journal-context`,
        `pedsidian-save`) with its `INSTALL_DIR` path.
      - `<agent>/Journal/{{DATE}}.md`, the agent's first journal entry:
        ```markdown
        ---
        date: {{DATE}}
        ---

        Summary:: Installed the Pedsidian setup in this vault with the Pedsidian playbook.

        # {{DATE}}

        - What was set up: (fill in from PEDSIDIAN_PLAN.md: folders, components)
        - What the next session should know: read CLAUDE.md, then this journal.
        ```
        Fill in the bullet from the plan in one or two plain sentences.
      Log each file.

### Task 4: The vault CLAUDE.md

- [ ] **Install the vault instructions**: Copy
      `{{AUTORUN_FOLDER}}/assets/vault-CLAUDE.md` to a temporary file and
      replace every `__AGENT_FOLDER__` with `AGENT_FOLDER` and every
      `__DATE__` with `{{DATE}}`. Confirm with
      `grep -c '__[A-Z_]*__' <temp file>` that no token is left. Then, by the
      plan row:
      - `CREATE`: move the temporary file to `<vault>/CLAUDE.md`.
      - `APPEND BLOCK`: append a blank line and the temporary file's contents
        to `<vault>/CLAUDE.md`. The asset already starts with
        `<!-- pedsidian:begin -->` and ends with `<!-- pedsidian:end -->`.
      - `REPLACE BLOCK`: replace only the text from `<!-- pedsidian:begin -->`
        through `<!-- pedsidian:end -->` with the temporary file's contents.
        Every line outside the block stays byte for byte.
      Log which of the three you did and the file's line count before and after.

### Task 5: Check the core

- [ ] **Confirm nothing existing was lost**: Count the `.md` files in the vault
      again, with the same command as `0_CONFIGURE.md` Task 5 (hidden
      folders skipped, so this playbook's working files never count). The new count
      minus `EXISTING_NOTES` must equal the number of `.md` files this document
      logged as created (at most five: the three agent files, the journal
      entry, and `CLAUDE.md`). A smaller difference means a note went missing:
      say so loudly. Log both counts and, as the last line of the `## Core`
      section, the verdict `CORE: DONE` or `CORE: CHECK FAILED: <reason>`.
