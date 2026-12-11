# Agent Memory: Run Report

This document is the playbook's `report` document. Maestro runs it once, after
documents 1 to 3 are done, to write the report the user reads when the install
finishes. It is never run as a task document, and it has no tasks.

The reader may never have seen this memory system. The report must tell them
what now runs on its own, what they review, and how to switch it off.

Read the run's own records before you write anything. They are the evidence;
do not report from memory or from what the documents intended:

- `{{AUTORUN_FOLDER}}/MEMORY_SETUP.md` (the summary document 3 wrote)
- `{{AUTORUN_FOLDER}}/MEMORY_INSTALL_LOG.md` (everything the installer wrote)
- `{{AUTORUN_FOLDER}}/MEMORY_VERIFY.md` (each check, the verdict, and any owner step)
- `{{AUTORUN_FOLDER}}/MEMORY_PLAN.md`, only to fill a gap

Where the plan and the log disagree, the log wins. A record that is missing is
itself a finding: say which one and treat the step that writes it as not done.

You may run read-only commands to confirm the state on disk, for example:

```bash
maestro-cli cue list --json
grep -n "memory-" "{{AGENT_PATH}}/.maestro/cue.yaml"
ls -la "[VAULT_PATH]/[AGENT_FOLDER]/Memory"
```

Do not run the installer, a memory job, or the smoke test, and do not edit the
agent's nudge, new-session message, or instructions.

## What the narrative must cover

- **Status, first.** The verdict from `MEMORY_VERIFY.md` (`VERIFIED` or
  `PARTIAL`), and whether this was a new install or an update of an earlier
  one.
- **The files this run created or changed.** Group them, with full paths: the
  tools in `[AGENT_FOLDER]/Tools/`, the store, index, and `config.json` in
  `[AGENT_FOLDER]/Memory/`, the rules in `[AGENT_FOLDER]/Rules/`, the journal,
  the instruction block added to the agent's `CLAUDE.md` or `AGENTS.md`, and the
  home page `[AGENT_FOLDER]/Memory/Memory.md`. Leave out any file the log does
  not show was written.
- **What changed outside the vault.** The text appended to this agent's nudge
  and new-session message (the agent's own text was kept), if
  `[UPDATE_AGENT_MESSAGES]` was `yes`. The qmd collections, if `[SEARCH]` was
  `qmd`. Whether this run turned Maestro Cue on.
- **What was scheduled.** Each Cue subscription the log shows, by name, with
  its time, all in `{{AGENT_PATH}}/.maestro/cue.yaml`: the search re-index
  every two hours, the nightly dream at `[NIGHTLY_TIME]` (if the dream is on),
  promotion and lint 30 minutes later, the index check 60 minutes later, and
  the smoke test and instructions audit at `[WEEKLY_SLOT]`. If
  `[REQUIRE_REVIEW]` was `yes`, the one-time review reminder and its date.
- **The review gate.** Promotion only proposes until the gate date the log
  names, `[REVIEW_DAYS]` days after the first install. Until then it writes
  proposals and changes no stored fact.
- **Challenges.** Every `FAIL` and `WARN` row in `MEMORY_VERIFY.md`, each owner
  step it lists, and a layer the plan turned off for a missing tool (no model
  CLI, no Node). A `WARN` row does not fail the install. If `MEMORY_PLAN.md` has
  an **Agent reached over SSH** section, say that the memory lines still have to
  go into the agent's settings in the Maestro the owner chats from. Use
  `critical` only for a step that failed.

## How to use it

Write this section as a first-week guide. Cover, in order, and skip a step
whose layer is off:

1. **Do the owner steps**, if `MEMORY_VERIFY.md` lists any. A command: paste
   it, exactly as printed, into this agent's chat; it is a write outside the
   vault, so the installer leaves it to the owner. The SSH step: append the two
   lines from `MEMORY_MANUAL_STEPS.md` to this agent's nudge and new-session
   message in the Maestro the owner chats from. Until then nothing reminds the
   agent to journal.
2. **Just work.** Capture runs on every turn through the nudge message; there
   is nothing to start. If the nudge was not updated, say what the agent's
   instructions now ask instead. Each turn where something happened adds to today's
   journal entry in `[AGENT_FOLDER]/`.
3. **Read the first proposals the next morning.** After the first night, open
   `[AGENT_FOLDER]/Memory/Promotions/` and read the day's file: these are the
   facts promotion would store. Say what to do with a wrong one (edit or
   delete the journal line it came from, or add the topic to the off-limits
   pattern).
4. **Open the home page.** `[AGENT_FOLDER]/Memory/Memory.md` names every layer,
   its schedule, the review gate, and the off switches. The health page,
   `[AGENT_FOLDER]/Memory/🎛️ Memory Health.md`, is rebuilt nightly.
5. **When the gate opens.** On the gate date promotion starts writing to the
   store. If `[REQUIRE_REVIEW]` was `yes`, it waits until the owner sets
   `promote.reviewed: true` in `[AGENT_FOLDER]/Memory/config.json`; the agent
   never sets it.
6. **How to switch it off.** Any one of: `AGENT_MEMORY=0` in the environment,
   a file named `.disabled` in `[AGENT_FOLDER]/Memory/`, or `enabled: false` in
   `[AGENT_FOLDER]/Memory/config.json`. To stop the schedules too, disable the
   `memory-` subscriptions. State this plainly.

## Next steps

Lead with the one action the verdict calls for (the owner step, the fix for
the first `FAIL` row, or reading tomorrow's proposals), then list these checks
for when a nightly job does not run, in this order:

1. **Are the subscriptions there and enabled?** `maestro-cli cue list --json`
   must show each `memory-` subscription. A block in
   `{{AGENT_PATH}}/.maestro/cue.yaml` that `cue list` does not show is not under
   the file's `subscriptions:` key, and Maestro ignores it.
2. **Is Maestro Cue on?** The subscriptions do nothing while the Encore
   Feature is off.
3. **Was Maestro running at the scheduled time?** A Cue subscription fires
   only while Maestro is open.
4. **Is an off switch set?** A job that prints `skipped` found one of the off
   switches above.
5. **Did the job fail?** The health page and the job logs in
   `[AGENT_FOLDER]/Logs/` (for example `memory_promote.log`) name the error.
   The usual causes are a missing model CLI for promotion and the smoke test,
   or Node missing for qmd.
6. **Then re-run only `2_INSTALL.md`.** The installer is safe to re-run, and
   its verify writes a new verdict to `MEMORY_VERIFY.md`.
