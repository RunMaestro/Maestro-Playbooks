# Document 4: Install the Optional Components

## Context

- **Playbook:** Pedsidian
- **Agent:** {{AGENT_NAME}}
- **Auto Run Folder:** {{AUTORUN_FOLDER}}
- **Date:** {{DATE}}

## Purpose

Execute each `## Component: <name>` section of
`{{AUTORUN_FOLDER}}/PEDSIDIAN_PLAN.md`. Each task below owns one component.
**A task whose component is not in `COMPONENTS`, or whose plan section is
`BLOCKED`, is marked complete without doing anything**, and logs one line
saying so. A failure in one component never stops the others: log it and move
on.

Append to `{{AUTORUN_FOLDER}}/PEDSIDIAN_INSTALL_LOG.md` under a
`## Component: <name>` heading per component, one bullet per action, with
`DONE`, `SKIPPED`, or `FAILED: <error>`.

Read every value from the `## Resolved` section of `PEDSIDIAN_CONFIG.md`.
`<vault>` is `VAULT`; `<agent>` is `<vault>/<AGENT_FOLDER>`.

When a task copies an asset, replace its `__AGENT_FOLDER__`, `__VAULT_PATH__`,
and `__BACKUP_DIR__` tokens with the resolved values (absolute paths, no `~`),
and confirm with `grep -c '__[A-Z_]*__'` that none is left before the file
lands in its final place.

## Tasks

### Task 1: Preconditions

- [ ] **Confirm the core is in place**: If the `## Core` section of
      `PEDSIDIAN_INSTALL_LOG.md` does not end with `CORE: DONE`, write a halt
      marker below this task (an HTML comment whose entire body is
      `maestro:halt: the core install did not finish; see PEDSIDIAN_INSTALL_LOG.md.`),
      leave this task unchecked, and stop.

### Task 2: dashboards

- [ ] **Install the Life Dashboard and the Person template** (only if
      `dashboards` is selected): For each `CREATE` row, copy the asset with its
      tokens replaced:
      - `{{AUTORUN_FOLDER}}/assets/Life-Dashboard.md` to
        `<vault>/🎛️ Life Dashboard.md`.
      - `{{AUTORUN_FOLDER}}/assets/Person-Template.md` to
        `<vault>/Templates/Person.md` (create `Templates/` if needed).
      The dashboard reads `Journal/`, `People/`, and `<agent>/Journal/`; a
      missing folder only leaves its section empty. Log each file.

### Task 3: plugins

- [ ] **Download and enable the community plugins** (only if `plugins` is
      selected):
      1. Create `<vault>/.obsidian/` if it does not exist. If
         `<vault>/.obsidian/community-plugins.json` exists, copy it to
         `community-plugins.json.pedsidian-backup` first.
      2. For each plugin row that is not `SKIP`, run the bundled installer,
         which downloads the latest release from GitHub, checks the manifest
         id, and adds the id to `community-plugins.json`:
         ```bash
         bash "{{AUTORUN_FOLDER}}/assets/install-obsidian-plugin.sh" "<vault>" <plugin-id> <owner/repo>
         ```
         Run it once per plugin, as a separate command with the id and the
         repository written out. Do not build a shell loop over id/repository
         pairs: zsh does not split words the way bash does, and the installer
         then gets an empty repository. Log its last output line
         (`INSTALLED <id> <version>` or `SKIP <id>: already installed`).
      3. If the `Enable DataviewJS` row is not `SKIP`: back up
         `.obsidian/plugins/dataview/data.json` if it exists, then merge
         `"enableDataviewJs": true` and `"enableInlineDataviewJs": true` into it
         (create the file with just those two keys if it is missing). Merge,
         never replace: every other key stays.
         ```bash
         python3 - "<vault>/.obsidian/plugins/dataview/data.json" <<'PY'
         import json, os, sys
         path = sys.argv[1]
         data = json.load(open(path)) if os.path.exists(path) else {}
         data["enableDataviewJs"] = True
         data["enableInlineDataviewJs"] = True
         json.dump(data, open(path, "w"), indent=2)
         PY
         ```
      4. If `Templates/` exists and `templater-obsidian` was installed by this
         run, write `{"templates_folder": "Templates"}` to
         `.obsidian/plugins/templater-obsidian/data.json` only if that file
         does not exist yet.
      Do not open or reload Obsidian. Log each step.

### Task 4: cli

- [ ] **Install the vault scripts** (only if `cli` is selected): Create
      `INSTALL_DIR` with `mkdir -p` if needed. For each script row that is
      `CREATE`, copy `{{AUTORUN_FOLDER}}/assets/<name>.sh` to
      `INSTALL_DIR/<name>` (no `.sh`), replace its tokens, and `chmod +x` it.
      Then smoke-test each one without side effects:
      - `pedsidian-journal-context 1` prints today's agent journal entry.
      - `pedsidian-backup --dry-run` prints the ZIP path it would write.
      - `printf 'smoke test\n' | pedsidian-save --dry-run smoke` prints the note
        path it would write.
      Log each install and each smoke-test result. If `INSTALL_DIR` is not on
      the PATH (see `PEDSIDIAN_DETECT.md`), log that as a warning; do not edit
      shell profiles.

### Task 5: content-farm

- [ ] **Set up the Content Farm** (only if `content-farm` is selected): Create
      `<vault>/Content Farm/Inbox/`, `<vault>/Content Farm/Archive/`, and
      `<vault>/Fabric/` where the plan says `CREATE`. Install nothing else. For
      each of `fabric`, `rssidian`, `podsidian`, log whether it is present and,
      when present, the version line. Each one needs its own API key, so it is
      a next step for the report, never something this run installs:
      Fabric at https://github.com/danielmiessler/fabric, RSSidian at
      https://github.com/pedramamini/RSSidian, Podsidian at
      https://github.com/pedramamini/podsidian.

### Task 6: memory-search

- [ ] **Index the vault with qmd** (only if `memory-search` is selected): Follow
      the plan rows in order: install with `npm install -g @tobilu/qmd` unless
      `qmd` is present, add the vault as a collection
      (`qmd collection add "<vault>" --name <vault folder name>`), then run
      `qmd embed`. Embedding a large vault can take a long time; that is
      expected. Prove it works with one query against a word you know is in
      the vault, for example the agent folder name:
      `qmd query "<AGENT_FOLDER> journal" -c <vault folder name>`. Log each
      command's last lines. qmd runs entirely on this machine.

### Task 7: lsp

- [ ] **Turn on Claude Code LSP** (only if `lsp` is selected): This edits
      `~/.claude/settings.json`, which every Claude Code session on this machine
      reads, so:
      1. Copy `~/.claude/settings.json` to
         `~/.claude/settings.json.pedsidian-backup` (if the file exists).
      2. Install the language servers:
         `npm i -g pyright typescript-language-server typescript`.
      3. Merge `ENABLE_LSP_TOOL: "1"` into the `env` object of
         `~/.claude/settings.json` with a short Python merge like the one in
         Task 3. Keep every other key exactly as it was.
      4. Install the plugins: `claude plugin install pyright-lsp` and
         `claude plugin install typescript-lsp`. If either fails because the
         official marketplace is missing, run
         `claude plugin marketplace update claude-plugins-official` once and
         retry.
      Log each step. Never print the settings file's other contents into the
      log.

### Task 8: Close the components

- [ ] **Summarize**: Add a `## Components` section to the end of
      `PEDSIDIAN_INSTALL_LOG.md` with one line per selected component:
      `<name>: DONE`, `<name>: PARTIAL: <what failed>`, `<name>: FAILED: <why>`,
      or `<name>: BLOCKED: <what is missing>`. End the log with
      `COMPONENTS: DONE`.
