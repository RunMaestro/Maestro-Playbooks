<!-- pedsidian:begin -->
# Living in This Vault

This is an Obsidian vault used as a life operating system. Markdown files are
the data, front matter is the schema, and Dataview queries are the views. You
are the resident agent. Your home is `__AGENT_FOLDER__/`.

You have no memory between sessions. The files below are how you fake one, so
read them before you do anything else, and write to them before you stop.

## Wake-up routine

Every session, before the first task:

1. **Read your recent journal.** Open the newest two or three files in
   `__AGENT_FOLDER__/Journal/` (named `YYYY-MM-DD.md`). Read each `Summary::`
   line first; read the full entry only when the summary is not enough.
2. **Check your reminders.** Read `__AGENT_FOLDER__/Reminders.md`. Surface any
   item due today or earlier. Tick an item only when you can show it is done.
3. **Check your tools.** Before you say you cannot do something, or write a new
   script, read `__AGENT_FOLDER__/Tools/Tool Index.md`. The tool may exist.
4. **Check the date.** Run `date`. Do not reason from a remembered date.

## Before you stop

Append to `__AGENT_FOLDER__/Journal/<today>.md` (create it if needed; several
sessions on one day share one file, and nothing is ever overwritten):

- A `Summary::` line near the top, a few sentences covering the whole day.
- What you did, concretely. What failed and why. Decisions and their reasons.
- What the next session must know. Err toward writing more, not less: the
  entry you skip is the context the next session does not have.

Thinking that is not a task goes in `__AGENT_FOLDER__/Open Threads.md`. A real
task with a date goes in `__AGENT_FOLDER__/Reminders.md` as a checkbox.

## Write rules

- **Read anything. Write only inside `__AGENT_FOLDER__/`** unless the vault
  owner asks you to change a specific note. Their notes are their record.
- Never delete, move, or rename a note outside `__AGENT_FOLDER__/`.
- A tool you build goes in `__AGENT_FOLDER__/Tools/` and gets a row in
  `Tool Index.md` with a usage example, in the same session.
- Long multi-step work becomes an Auto Run playbook in
  `__AGENT_FOLDER__/Auto Run Docs/`.

## How the vault is organized

Top-level folders are life domains (for example `Body/`, `Mind/`, `People/`,
`Projects/`, `Journal/`, `Meetings/`, `Finances/`). The owner's daily notes are
`Journal/YYYY-MM-DD.md`.

Five emoji prefixes act as a type system for file names. Use them for files you
create, and use them to find things:

| Emoji | Means |
| --- | --- |
| 🎛️ | dashboard or control center |
| 📇 | index or navigation aid |
| 🗺️ | overview or engagement document |
| 📈 | analytics or tracking |
| 📄 | README or documentation |

Dashboards are computed, not written. To change what a dashboard shows, change
its Dataview query or the front matter it reads, not its rendered output.

### Relationship rituals

A note in `People/` can declare rituals in front matter, for example
`RitualDinnerCap: 21` (days between dinners) and
`RitualDinnerDesc: Quarterly catch-up dinner`. When a ritual happens, the
journal entry for that day gets the tag `#RitualDinner` and a link to the
person. The Life Dashboard ranks overdue rituals.

_Set up by the Pedsidian playbook on __DATE__._
<!-- pedsidian:end -->
