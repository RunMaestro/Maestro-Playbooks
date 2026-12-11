# Pedsidian: Run Report

This document is the playbook's `report` document. Maestro runs it once, after
documents 0 to 5 are done, to write the report the user reads when the install
finishes. It is never run as a task document, and it has no tasks.

The reader may never have seen this setup before. They ran a playbook because
someone told them to, and now they have a vault. The report must tell them
what they have and what to do with it on the first day.

Read the run's own records before you write anything. They are the evidence;
do not report from memory or from what the documents intended:

- `{{AUTORUN_FOLDER}}/PEDSIDIAN_CONFIG.md` (the resolved vault, folder, and components)
- `{{AUTORUN_FOLDER}}/PEDSIDIAN_INSTALL_LOG.md` (every action and its result)
- `{{AUTORUN_FOLDER}}/PEDSIDIAN_VERIFY.md` (each check and the verdict)
- `{{AUTORUN_FOLDER}}/PEDSIDIAN_DETECT.md` and `PEDSIDIAN_PLAN.md`, only to fill a gap

Where the plan and the log disagree, the log wins. A record that is missing is
itself a finding: say which one and treat the step that writes it as not done.

You may run read-only commands to confirm the state on disk, for example
`ls -la "<vault>" "<vault>/<AGENT_FOLDER>"` or
`head -20 "<vault>/CLAUDE.md"`. Do not create, edit, or delete anything, and do
not open Obsidian.

## What the narrative must cover

- **Status, first.** The verdict from `PEDSIDIAN_VERIFY.md` and the vault it
  applies to, with its full path and whether it was an existing vault, a
  folder Obsidian had never opened, or a new one this run created.
- **What was created.** The folders and files the log shows as created, with
  paths relative to the vault. Group them: the life-domain folders, the agent
  folder and its files, `CLAUDE.md` (created, or a block appended to the
  existing one), and each component's files. Leave out anything the log does
  not show was written.
- **What was left alone.** Folders and files that already existed and were
  skipped. A reader with an existing vault wants to know nothing of theirs was
  touched; say so plainly if the note count check passed.
- **What changed outside the vault.** Scripts in `INSTALL_DIR`, qmd's index,
  `~/.claude/settings.json` and its backup. Name each with its full path. If
  nothing outside the vault changed, say that in one line.
- **Challenges.** Every `FAIL` in `PEDSIDIAN_VERIFY.md`, every `BLOCKED`
  component with what it was missing, and `INSTALL_DIR` missing from the PATH.
  Use `critical` only for a core step that failed.

## How to use it

Write this section as a first-day guide. Cover, in order, and skip a step whose
component was not installed:

1. **Open the vault.** In Obsidian, Open folder as vault and choose the vault
   path. If `plugins` was installed: Settings > Community plugins > Turn on
   community plugins, then confirm Dataview, Templater, Tasks, and Omnisearch
   are enabled. Only if the vault was already open in Obsidian during the
   install (`OBSIDIAN_HAS_VAULT_OPEN: yes` in `PEDSIDIAN_DETECT.md`), reload it
   first (Cmd+P, "Reload app without saving"). Do not mention a reload
   otherwise.
2. **Point an agent at it.** Create a Maestro agent (or use this one) whose
   working directory is the vault root. Every session it starts reads
   `CLAUDE.md` and follows the wake-up routine: recent journal, reminders, tool
   index. Say which agent ran this playbook and whether its working directory
   is already the vault.
3. **Have the first conversation.** Ask the agent something that makes it use
   the vault, for example "read CLAUDE.md and your journal, then tell me what
   you know about this vault." Then: "add a reminder to call my sister on
   Friday." It should write a checkbox into `<AGENT_FOLDER>/Reminders.md`.
4. **Write one daily note.** Create `Journal/<today>.md` with a `Summary::`
   line. The dashboard's "last seven days" table reads it.
5. **Add one person** (if `dashboards` was installed). Copy
   `Templates/Person.md` into `People/`, name it, set a ritual cap. Open
   `🎛️ Life Dashboard.md`: with no journal entry tagged for that ritual yet,
   the person shows as "never done". Tag a journal entry with
   `#RitualDinner` and a link to them, and they drop off the list.
6. **Use the scripts** (if `cli` was installed), each with a one-line example:
   `pedsidian-journal-context 3 | pbcopy` to hand recent context to any chat,
   `pedsidian-backup` before a big change, and
   `curl -s <url> | pedsidian-save reading "Title"` to drop something into the
   Content Farm inbox.
7. **Search by meaning** (if `memory-search` was installed):
   `qmd query "<a question>" -c <collection>`, and `qmd update && qmd embed`
   after adding many notes, since the index does not follow the vault on its
   own.

## Next steps

Lead with the one action the verdict calls for (the first item under
`## Needs a human` in `PEDSIDIAN_VERIFY.md`, or the fix for the first `FAIL`).
Then list, in this order, only what applies:

1. **Make the journal a habit.** The setup is only as good as the journal the
   agent writes. Tell the agent to end each session by appending to
   `<AGENT_FOLDER>/Journal/<today>.md`; `CLAUDE.md` already asks it to.
2. **Add `INSTALL_DIR` to the PATH** if the verify said it is missing, with the
   one line for the user's shell profile. Do not claim it was done.
3. **Components not installed.** For each component the user did not select,
   one line on what it adds, and that re-running the playbook with it added to
   `COMPONENTS` installs only what is missing.
4. **The pieces that need an API key**, if `content-farm` was selected: Fabric
   (https://github.com/danielmiessler/fabric), RSSidian
   (https://github.com/pedramamini/RSSidian), Podsidian
   (https://github.com/pedramamini/podsidian). Name which are already present.
5. **Read further.** https://pedsidian.pedramamini.com describes the full
   setup this playbook starts: "How We Obsidian" for the vault, "How I Fake
   Having Memory" for the journal and memory layers, and "How We Claude Code"
   for the harness.
