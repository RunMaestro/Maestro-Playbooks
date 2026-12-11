# Document 1: Survey the Vault and the Machine

## Context

- **Playbook:** Pedsidian
- **Agent:** {{AGENT_NAME}}
- **Auto Run Folder:** {{AUTORUN_FOLDER}}
- **Date:** {{DATE}}

## Purpose

Learn what is already there, read-only. The plan in document 2 decides what to
create from this survey, so a vault that already has a `People/` folder or a
`CLAUDE.md` keeps it untouched.

**This document changes nothing.** Every command here reads. Write all findings
to `{{AUTORUN_FOLDER}}/PEDSIDIAN_DETECT.md`.

Read the vault path and every other value from the `## Resolved` section of
`{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md`. Below, `<vault>` means `VAULT` from
that file.

## Tasks

### Task 1: Preconditions

- [ ] **Confirm the configuration is ready**: If
      `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md` does not exist or does not
      contain `STATUS: READY`, write a halt marker below this task: an HTML
      comment whose entire body is
      `maestro:halt: run 0_CONFIGURE.md first; PEDSIDIAN_CONFIG.md is not ready.`
      Leave this task unchecked and stop. If
      `{{AUTORUN_FOLDER}}/PEDSIDIAN_DETECT.md` already exists and ends with the
      line `DETECT: DONE`, mark every remaining task complete and stop.
      Otherwise start `PEDSIDIAN_DETECT.md` with a `# Pedsidian Detect` heading
      and the date.

### Task 2: The vault as it stands

- [ ] **Survey the vault layout**: Record under `## Vault`:
      - The top-level folders (`ls -1p "<vault>" | grep '/$'`), noting which of
        the configured `LIFE_DOMAINS` already exist (compare case-insensitively
        and record the exact existing spelling: a vault with `people/` must not
        get a second `People/`).
      - Whether `<vault>/<AGENT_FOLDER>/` exists, and if so its subfolders and
        whether `Journal/`, `Reminders.md`, `Open Threads.md`,
        `Tools/Tool Index.md`, `Tasks/`, `Stats/`, and `Auto Run Docs/` exist.
      - Whether `<vault>/CLAUDE.md` exists, its line count, and whether it
        already contains `<!-- pedsidian:begin -->`.
      - Whether a daily-notes convention is in use: count files named
        `YYYY-MM-DD.md` anywhere in the vault and name the folder holding most
        of them.

### Task 3: Obsidian and its plugins

- [ ] **Survey `.obsidian/`**: Record under `## Obsidian`:
      - Whether Obsidian is installed (`/Applications/Obsidian.app` on macOS, or
        `command -v obsidian` on Linux).
      - Whether `<vault>/.obsidian/` exists.
      - The contents of `<vault>/.obsidian/community-plugins.json` (the enabled
        community plugins), or `none` if the file is missing.
      - For each of `dataview`, `templater-obsidian`, `obsidian-tasks-plugin`,
        `omnisearch`: whether `<vault>/.obsidian/plugins/<id>/manifest.json`
        exists, and its `version`.
      - For `dataview`, whether `<vault>/.obsidian/plugins/dataview/data.json`
        sets `enableDataviewJs` to `true`.
      - Whether Obsidian is running right now (`pgrep -x Obsidian`), and
        whether this vault is marked `open` in `obsidian.json`. Record both as
        `OBSIDIAN_HAS_VAULT_OPEN: yes` only when both are true. Only then does
        Obsidian need a reload to see plugin changes, and that goes in the
        report. Obsidian running with other vaults open needs nothing.

### Task 4: Tools on this machine

- [ ] **Survey the tools the components use**: For each command, record under
      `## Tools` whether it is on the PATH and its version line: `python3`,
      `curl`, `zip`, `git`, `node`, `npm`, `claude`, `fabric`, `rssidian`,
      `podsidian`, `qmd`. Also record:
      - Whether the configured `INSTALL_DIR` exists and whether it is on the
        PATH (`echo "$PATH" | tr ':' '\n'`).
      - Whether `BACKUP_DIR` exists and is writable.
      - If `qmd` is present, its collections (`qmd collection list`) and
        whether one of them already points at the vault.
      - Whether `~/.claude/settings.json` exists, and whether its `env` sets
        `ENABLE_LSP_TOOL`, and which of `pyright-lsp`, `typescript-lsp` appear in
        `enabledPlugins`. Read only; do not print any other key of that file.

### Task 5: Finish the survey

- [ ] **Close the record**: Add a `## Summary` section to
      `PEDSIDIAN_DETECT.md` with one line per configured component (from
      `COMPONENTS`) stating whether its prerequisites are present, using
      exactly one of `READY`, `MISSING: <what>`, or `ALREADY DONE`:
      - `dashboards` needs nothing to install, but is only useful with Dataview.
        It is `READY` either way; note when `plugins` is not selected and
        Dataview is absent.
      - `plugins` needs `curl` and `python3`.
      - `cli` needs `zip` and a writable `INSTALL_DIR` (it may be created).
      - `content-farm` needs nothing to install; the three tools are optional.
      - `memory-search` needs `npm` (or `qmd` already installed).
      - `lsp` needs `npm` and `claude`.
      End the file with the line `DETECT: DONE`.
