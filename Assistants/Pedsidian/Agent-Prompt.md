# Pedsidian Agent Prompt

**IMPORTANT: Configure the values below before running this playbook.**

This playbook turns an Obsidian vault into a home for a resident AI agent, the
setup described at https://pedsidian.pedramamini.com: life-domain folders, a
dashboard computed by DataviewJS, and an agent folder with a journal, a
reminders file, and a tool index that the agent reads every time it wakes up.

It never deletes, moves, or rewrites a note you already have. Read the
**Safety** section at the bottom before you run it.

---

## Configuration

### The vault

<!-- CONFIGURE (required): the absolute path of the Obsidian vault to set up.
     Obsidian lists the vaults it knows in
     ~/Library/Application Support/obsidian/obsidian.json (macOS) or
     ~/.config/obsidian/obsidian.json (Linux). A folder that does not exist
     yet is created and becomes a new, empty vault. -->
**VAULT_PATH:** `<UNSET - absolute path to your Obsidian vault>`

<!-- Examples:
- ~/Pedsidian
- ~/Documents/Obsidian/Life
- ~/Library/Mobile Documents/iCloud~md~obsidian/Documents/Vault
-->

<!-- CONFIGURE: the folder inside the vault that belongs to the agent. Its
     journal, reminders, and tools live here, and it is the only place the
     agent writes on its own once the install is done. One folder name, no
     slashes. -->
**AGENT_FOLDER:** `Claude`

<!-- Examples:
- Claude
- Agent
- Jarvis
-->

### What to build

<!-- CONFIGURE (optional): the top-level life-domain folders to create. A
     folder that already exists is left alone. Leave empty to create none. -->
**LIFE_DOMAINS:** `Body,Mind,People,Investments,Projects,Journal,Meetings,Finances,Family`

<!-- Valid values:
- Body         health: sleep, labs, supplements, exercise
- Mind         books, learning, mental frameworks
- People       one note per person, with relationship rituals
- Investments  holdings and returns
- Projects     active initiatives and their status
- Journal      your daily notes, one YYYY-MM-DD.md per day
- Meetings     meeting notes across projects
- Finances     accounting, tax, banking, legal entities
- Family       family projects and traditions
-->

<!-- CONFIGURE (optional): the optional components to install on top of the
     core (the agent folder and the vault CLAUDE.md, which always install).
     Comma-separated. Leave empty for the core only. -->
**COMPONENTS:** `dashboards,plugins,cli`

<!-- Valid values:
- dashboards     Life Dashboard (open tasks, recent journal, overdue rituals) and a Person template
- plugins        download and enable Dataview (with JavaScript), Templater, Tasks, and Omnisearch
- cli            pedsidian-backup, pedsidian-journal-context, pedsidian-save in INSTALL_DIR
- content-farm   Content Farm and Fabric folders, and a check for fabric, rssidian, podsidian
- memory-search  install qmd and index the vault for local semantic search
- lsp            Claude Code LSP for Python and TypeScript (edits your global ~/.claude/settings.json)
-->

### Where things go

<!-- CONFIGURE: where the `cli` component installs its scripts. Must be on
     your PATH to be useful. -->
**INSTALL_DIR:** `~/bin`

<!-- CONFIGURE: where `pedsidian-backup` writes its date-stamped ZIP files.
     Keep it outside the vault. -->
**BACKUP_DIR:** `~/ObsidianBackups`

---

## Agent Instructions

You are installing **Pedsidian**: an Obsidian vault engineered as a life
operating system, with a Claude Code agent living inside it. Markdown files are
the data layer, DataviewJS is the query layer, and the plugins are the UI
layer. The agent has no memory between sessions; its folder in the vault is
how it fakes one.

The core install is small and always the same:

- `[AGENT_FOLDER]/Journal/` for the agent's own `YYYY-MM-DD.md` entries, each
  with a `Summary::` field it reads first on wake-up.
- `[AGENT_FOLDER]/Reminders.md` (open checkboxes only) and
  `[AGENT_FOLDER]/Open Threads.md` (thinking that is not a task).
- `[AGENT_FOLDER]/Tools/Tool Index.md`, which the agent checks before it claims
  it cannot do something or writes a tool that already exists.
- `[AGENT_FOLDER]/Tasks/`, `[AGENT_FOLDER]/Stats/`, `[AGENT_FOLDER]/Auto Run Docs/`.
- A vault-root `CLAUDE.md` that tells every future session the wake-up routine,
  the write rules, and the emoji type system.

Everything else is an optional component chosen in `[COMPONENTS]`. A component
that is not listed is not touched, not even checked.

The templates and scripts ship with this playbook in `{{AUTORUN_FOLDER}}/assets`.
They contain tokens such as `__AGENT_FOLDER__`, `__VAULT_PATH__`, and
`__BACKUP_DIR__` that you replace with the resolved values when you copy a file.
Never copy an asset with a token left in it.

Configured values appear in the task documents as `[VAULT_PATH]`,
`[AGENT_FOLDER]`, `[LIFE_DOMAINS]`, `[COMPONENTS]`, `[INSTALL_DIR]`, and
`[BACKUP_DIR]`. Read them from this prompt; do not guess. `0_CONFIGURE.md`
writes the resolved values to `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md`, and
every later document reads that file instead of re-deriving them.

### Finding the vault

When `[VAULT_PATH]` has no value, the vault can often be found without asking.
If the agent's working directory contains a `.obsidian/` folder, the agent
already lives in a vault, and that is the answer. Otherwise, Obsidian records every vault it has opened in `obsidian.json` under `vaults`,
each with a `path` and an `open` flag. One vault, or exactly one marked open,
is a strong answer. Several vaults, or none, means ask the user. Never pick
between several vaults on your own.

## Safety

This playbook writes into a personal knowledge base that may hold a decade of
someone's life. Treat every write as consequential:

- **Never delete, move, rename, or rewrite an existing note.** Create only what
  is missing. When a file you need already exists (`CLAUDE.md` most often), add
  your text inside a block that starts with `<!-- pedsidian:begin -->` and ends
  with `<!-- pedsidian:end -->`, and replace only that block on a re-run.
- **Back up before you touch `.obsidian/`.** Copy every settings file you are
  about to change to `<name>.pedsidian-backup` first.
- **Back up before you touch `~/.claude/`.** The `lsp` component edits global
  settings that every Claude Code session on this machine reads. Merge into the
  JSON, never replace it.
- **Do not open, close, or relaunch Obsidian.** Tell the user what needs a
  reload instead.
- **Never send vault content anywhere.** No component uploads a note.
