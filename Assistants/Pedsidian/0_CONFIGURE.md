# Document 0: Resolve the Configuration

## Context

- **Playbook:** Pedsidian
- **Agent:** {{AGENT_NAME}}
- **Agent Path:** {{AGENT_PATH}}
- **Auto Run Folder:** {{AUTORUN_FOLDER}}
- **Date:** {{DATE}}

## Purpose

Fail fast, before anything is written to a vault. This document reads the
configuration from the agent prompt, resolves the vault path, checks every
value, and writes the result to `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md`. Every
later document reads that file and nothing else for its configuration.

This document writes nothing outside the Auto Run folder, except creating the
vault folder itself when `[VAULT_PATH]` names one that does not exist yet.

## Tasks

### Task 1: Resume this run, or set aside an earlier one

- [ ] **Check for a prior run**: The `PEDSIDIAN_*.md` working files stay in
      the Auto Run folder after a run ends, so one that exists may belong to an
      earlier run with different values. If `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md`
      exists, contains the line `STATUS: READY`, and every value under its
      `## As configured` heading equals the value the agent prompt configures
      now, this is the same run resuming: mark every remaining task in this
      document complete without doing anything and stop. Otherwise, if any
      `{{AUTORUN_FOLDER}}/PEDSIDIAN_*.md` file exists that does not end in
      `.prev.md`, rename each one to the same name ending in `.prev.md`
      (replace an older `.prev.md` of the same name). Never delete them. Then
      continue, so every later document starts from this run's values.

### Task 2: Read the configuration

- [ ] **Read the agent prompt** and record the configured values of
      `VAULT_PATH`, `AGENT_FOLDER`, `LIFE_DOMAINS`, `COMPONENTS`, `INSTALL_DIR`,
      and `BACKUP_DIR` verbatim in a new file
      `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md`, under a heading
      `## As configured`. Do not interpret them yet. Add the line
      `STATUS: RESOLVING` at the top.

### Task 3: Resolve the vault path

- [ ] **Find the vault**: Read `VAULT_PATH` from `PEDSIDIAN_CONFIG.md`.

      **If it has a value** (it does not contain `<UNSET` and is not empty),
      expand a leading `~` to `$HOME` and make it absolute. That is the vault.
      Record `VAULT_SOURCE: configured`.

      **If it is still `<UNSET`** and `{{AGENT_PATH}}/.obsidian/` exists, the
      agent already lives in a vault: use `{{AGENT_PATH}}` and record
      `VAULT_SOURCE: detected (agent working directory is a vault)`.
      Otherwise look for the vault Obsidian already knows. Read `~/Library/Application Support/obsidian/obsidian.json` on macOS or
      `~/.config/obsidian/obsidian.json` on Linux, for example:

      ```bash
      python3 -c 'import json,os,sys;d=json.load(open(os.path.expanduser(sys.argv[1])));[print(v.get("open",False),v["path"]) for v in d.get("vaults",{}).values()]' \
        "$HOME/Library/Application Support/obsidian/obsidian.json"
      ```

      Use a vault only when the answer is unambiguous: exactly one vault is
      listed, or exactly one is marked `open`. Record it with
      `VAULT_SOURCE: detected from obsidian.json`. In every other case (no
      Obsidian, no vaults, several vaults and none or several open) the vault is
      unresolved: go to Task 4.

      Write the result as `VAULT: <absolute path>` under a heading
      `## Resolved` in `PEDSIDIAN_CONFIG.md`.

### Task 4: Halt when the vault is unresolved

- [ ] **Refuse to guess**: If Task 3 resolved a vault, mark this task complete
      and continue. Otherwise do **not** proceed.

      Write a **halt marker** into this document, on its own line directly
      below this task: an HTML comment whose entire body is

      ```text
      maestro:halt: VAULT_PATH is unconfigured and no single Obsidian vault was found.
      ```

      The marker is described rather than shown, because a literal one in this
      file would halt the playbook the moment the document is read.

      Leave this task **unchecked**, list the vaults you found (if any) in
      `PEDSIDIAN_CONFIG.md`, and make your final message:

      > **Nothing was installed.** Set `VAULT_PATH` to the vault you want set up
      > (configure the playbook, or edit the Auto Run prompt), then remove the
      > `maestro:halt` marker from `0_CONFIGURE.md` and run it again.

### Task 5: Check the vault folder

- [ ] **Validate the vault**: For the resolved vault:
      - If the path exists and is not a directory, halt the same way as Task 4
        with the reason `VAULT_PATH points at a file, not a folder.`
      - If the path does not exist, create it with `mkdir -p` and record
        `VAULT_STATE: created (new, empty vault)`.
      - If it exists and contains a `.obsidian/` folder, record
        `VAULT_STATE: existing Obsidian vault`.
      - If it exists without `.obsidian/`, record
        `VAULT_STATE: existing folder, never opened in Obsidian`. That is fine:
        Obsidian creates `.obsidian/` the first time it opens the folder.
      - Count the notes already in it
        (`cd "<vault>" && find . -name '*.md' -not -path '*/.*/*' | wc -l`)
        and record `EXISTING_NOTES: <n>`. The count skips every hidden
        folder: `.obsidian/`, `.trash/`, and `.maestro/`, where this
        playbook's own working files land when the agent runs inside the
        vault. Obsidian does not show hidden folders either, so they hold no
        notes.

### Task 6: Check every other value

- [ ] **Validate and normalize**: Record each resolved value under `## Resolved`
      in `PEDSIDIAN_CONFIG.md`, one `NAME: value` line each:
      - `AGENT_FOLDER`: one folder name. If it contains `/`, `..`, or starts with
        `.`, halt as in Task 4 with the reason
        `AGENT_FOLDER must be a single folder name.`
      - `LIFE_DOMAINS`: the comma-separated list, trimmed. Drop any name that is
        not one of Body, Mind, People, Investments, Projects, Journal, Meetings,
        Finances, Family, and list each dropped name under `## Warnings`. Empty
        is valid and means none.
      - `COMPONENTS`: the comma-separated list, trimmed. Drop any name that is
        not one of `dashboards`, `plugins`, `cli`, `content-farm`,
        `memory-search`, `lsp`, with a warning. Empty is valid and means the
        core only.
      - `INSTALL_DIR` and `BACKUP_DIR`: expand `~` to `$HOME`. If `BACKUP_DIR`
        is inside the vault, add a warning (a backup inside the vault backs up
        itself), but keep it.

### Task 7: Mark the configuration ready

- [ ] **Finish**: Replace `STATUS: RESOLVING` with `STATUS: READY` at the top of
      `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md`. Every later document reads its
      values from the `## Resolved` section of that file.
