# Superpowers Setup: Run Report

This document is the playbook's `report` document. Maestro runs it once, after
documents 1 to 5 are done, to write the report the user reads when the install
finishes. It is never run as a task document, and it has no tasks.

Read the run's own records before you write anything. They are the evidence;
do not report from memory or from what the documents intended:

- `{{AUTORUN_FOLDER}}/SUPERPOWERS_SETUP.md` (the summary document 5 wrote)
- `{{AUTORUN_FOLDER}}/INSTALL_LOG.md` (each step document 3 ran and its result)
- `{{AUTORUN_FOLDER}}/VERIFY.md` (each check and the verdict)
- `{{AUTORUN_FOLDER}}/USER_ACTIONS.md` (the steps left for the user; it may not exist)
- `{{AUTORUN_FOLDER}}/PROVIDER.md` and `INSTALL_PLAN.md`, only to fill a gap

Where the plan and the log disagree, the log wins. A record that is missing is
itself a finding: say which one and treat the step that writes it as not done.

You may run read-only commands to confirm the state on disk, for example
`ls -la ~/.config/opencode/` or `cat "{{AUTORUN_FOLDER}}/USER_ACTIONS.md"`.
Do not install, remove, or edit anything, and do not restart the harness.

## What the narrative must cover

- **Status, first.** The verdict from `VERIFY.md` (`INSTALLED-AND-ACTIVE`,
  `INSTALLED-PENDING-RELOAD`, `PENDING-USER-ACTION`, `FAILED`, or `SKIPPED`) in
  plain words, and the provider `PROVIDER.md` detected, with its confidence.
- **What changed on this machine.** Each file, config entry, or plugin the
  log shows this run installed, with its full path or the exact command that
  installed it (for example a plugin marketplace entry, a cloned repository,
  or an edited harness config file). If the run changed nothing on disk
  (every step was left for the user, or the provider is unsupported), say so
  in one line.
- **What was scheduled.** Nothing: this playbook adds no Cue subscription, no
  launchd or cron job, and no shell alias. Say that in one line, so the
  reader does not look for one.
- **What is left for the user.** Each step in `USER_ACTIONS.md`, in order,
  with the literal command to paste. Some harnesses accept a plugin install
  only from an interactive session; that is why these steps were staged and
  not run. If the file says no user actions are required, say that.
- **Challenges.** Every check in `VERIFY.md` that did not pass, a failed step
  from the log with its error, and the skip reason for an unsupported
  harness. Use `critical` only for a step that failed.

## How to use it

Write this section for someone who has never used Superpowers. Cover, in
order, and skip a step that does not apply:

1. **Finish the install**, if `USER_ACTIONS.md` lists steps: do them in order,
   in the harness the playbook detected. They are usually one or two commands
   pasted into that harness's session.
2. **Start a new session.** Skills load when a session starts, so restart the
   harness or open a new session after the install. A session that was open
   during the install does not have them.
3. **Check that it loaded.** In the new session, ask:
   `Tell me about your superpowers`. The agent should name its bundled skills,
   such as brainstorming, writing-plans, and test-driven-development.
4. **Use it for the first time.** Ask the agent to brainstorm a small feature.
   It should walk through design, then a written plan, then execution, using
   the skills on its own.

## Next steps

Lead with the one action the verdict calls for (the first step in
`USER_ACTIONS.md`, a restart, or the named fix), then list these checks for
when the skills do not appear, in this order:

1. **Was the session restarted?** A session that was open during the install
   never loads the new skills.
2. **Were the user steps done?** A `PENDING-USER-ACTION` verdict means the
   install is not complete until every step in `USER_ACTIONS.md` is done.
3. **Did an automated step fail?** `INSTALL_LOG.md` names the failing command
   and its error. The usual causes are a missing harness CLI, a network
   failure while adding the marketplace, or no write access to a config file.
4. **Is the harness supported?** A `SKIPPED` verdict names the reason in
   `INSTALL_PLAN.md`. Check https://github.com/obra/superpowers for the current
   list of supported harnesses.
5. **Then run this playbook again** once the cause is fixed, and read the new
   verdict in `VERIFY.md`.
