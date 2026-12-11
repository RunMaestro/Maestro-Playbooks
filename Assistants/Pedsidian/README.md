# Pedsidian

Turns an Obsidian vault into a life operating system with a resident AI agent,
the setup described at https://pedsidian.pedramamini.com. The vault gets
life-domain folders and an agent folder with a journal, reminders, and a tool
index; a vault `CLAUDE.md` tells every future agent session to read them on
wake-up and write to them before it stops. Optional components add a
DataviewJS dashboard, the core community plugins, a few vault scripts, a
Content Farm, local semantic search, and Claude Code LSP.

It never deletes, moves, or rewrites an existing note. It can set up a vault
you already use, a folder you have not opened in Obsidian yet, or a new one.

## Requirements

- macOS or Linux, with `python3` and `curl`.
- Obsidian, to use the result. The install itself only writes files; it never
  opens Obsidian.
- `zip` for the `cli` component, `npm` for `memory-search` and `lsp`, and the
  `claude` CLI for `lsp`.

## Configuration

Set these in the Auto Run prompt (or answer them in the guided interview):

| Value | Default | Meaning |
| --- | --- | --- |
| `VAULT_PATH` | none (required) | The vault to set up. Detected from Obsidian's vault list when exactly one vault is known. |
| `AGENT_FOLDER` | `Claude` | The agent's own folder inside the vault. |
| `LIFE_DOMAINS` | all nine | Top-level folders to create: Body, Mind, People, Investments, Projects, Journal, Meetings, Finances, Family. |
| `COMPONENTS` | `dashboards,plugins,cli` | Optional components: `dashboards`, `plugins`, `cli`, `content-farm`, `memory-search`, `lsp`. |
| `INSTALL_DIR` | `~/bin` | Where the `cli` scripts go. |
| `BACKUP_DIR` | `~/ObsidianBackups` | Where `pedsidian-backup` writes ZIP files. |

### Finding the vault

Obsidian records every vault it has opened in `obsidian.json`
(`~/Library/Application Support/obsidian/obsidian.json` on macOS,
`~/.config/obsidian/obsidian.json` on Linux), under `vaults`, each with a
`path` and an `open` flag. One vault, or exactly one marked `open`, is the
answer. Several, or none, means ask. The agent's own working directory is the
vault when it contains a `.obsidian/` folder.

## Document chain

| Document | Purpose | Writes |
| --- | --- | --- |
| `0_CONFIGURE.md` | Resolve and check the configuration; detect the vault; halt rather than guess. | `PEDSIDIAN_CONFIG.md` |
| `1_DETECT.md` | Read-only survey of the vault, `.obsidian/`, and the tools on the machine. | `PEDSIDIAN_DETECT.md` |
| `2_PLAN.md` | One row per action: create, skip because it exists, or append a marked block. | `PEDSIDIAN_PLAN.md` |
| `3_SCAFFOLD.md` | The core: folders, the agent's files, the vault `CLAUDE.md`. Checks no note was lost. | vault, `PEDSIDIAN_INSTALL_LOG.md` |
| `4_COMPONENTS.md` | One task per optional component; unselected ones are no-ops. | vault, `INSTALL_DIR`, `~/.claude` (lsp only) |
| `5_VERIFY.md` | Check everything from disk and record a verdict. | `PEDSIDIAN_VERIFY.md` |
| `REPORT.md` | The report document: what was built and a first-day guide. Run once at the end. | nothing |

## Assets

| File | Used by | What it is |
| --- | --- | --- |
| `vault-CLAUDE.md` | core | The vault instructions, wrapped in `pedsidian:begin` / `pedsidian:end` markers so a re-run replaces only its own block. |
| `Life-Dashboard.md` | `dashboards` | Overdue rituals, open tasks, and the last seven days of both journals, in Dataview. |
| `Person-Template.md` | `dashboards` | A `People/` note with ritual caps in front matter. |
| `install-obsidian-plugin.sh` | `plugins` | Downloads a plugin's latest GitHub release, checks its id, enables it. |
| `pedsidian-backup.sh` | `cli` | Date-stamped ZIP of the vault. |
| `pedsidian-journal-context.sh` | `cli` | The last N days of both journals, for piping into an agent. |
| `pedsidian-save.sh` | `cli` | Saves piped text as a Content Farm inbox note. |

Assets carry `__AGENT_FOLDER__`, `__VAULT_PATH__`, `__BACKUP_DIR__`, and
`__DATE__` tokens that the install replaces with resolved values.

## How it works

The playbook runs once, with no loop. Documents 0 to 2 decide everything and
write it down; documents 3 and 4 only execute the plan; document 5 checks the
result from disk. Every document starts with a skip check, so a re-run after a
failure resumes instead of repeating work, and a re-run with more components
installs only what is missing.

## Recommended setup

- Loop mode off. Reset on completion off for every document.
- Run it on the agent that will live in the vault (its working directory set to
  the vault root), so its first session already has the new `CLAUDE.md`.

## Tips

- On a vault you already use, keep `LIFE_DOMAINS` to the folders you want. A
  folder that exists under any capitalization is left alone.
- `lsp` edits `~/.claude/settings.json` for every Claude Code session on the
  machine. It backs the file up first, but leave it out if you manage that file
  yourself.
- Fabric, RSSidian, and Podsidian each need an API key, so `content-farm`
  creates the folders and reports which tools are present instead of installing
  them.
