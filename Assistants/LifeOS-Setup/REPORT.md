# LifeOS Setup: Run Report

This document is the playbook's `report` document. Maestro runs it once, after
documents 1 to 5 are done, to write the report the user reads when the install
finishes. It is never run as a task document, and it has no tasks.

The reader may never have used LifeOS. The install put the logistics in place;
the report must make clear that LifeOS becomes theirs only after the Interview.

Read the run's own records before you write anything. They are the evidence;
do not report from memory or from what the documents intended:

- `{{AUTORUN_FOLDER}}/LIFEOS_SETUP.md` (the summary document 5 wrote)
- `{{AUTORUN_FOLDER}}/LIFEOS_INSTALL_LOG.md` (every step and its outcome)
- `{{AUTORUN_FOLDER}}/LIFEOS_VERIFY.md` (each check and the verdict)
- `{{AUTORUN_FOLDER}}/lifeos-bootstrap.out` (the bootstrap output), only for a failure
- `{{AUTORUN_FOLDER}}/LIFEOS_DETECT.md` and `LIFEOS_INSTALL_PLAN.md`, only to fill a gap

Where the plan and the log disagree, the log wins. A record that is missing is
itself a finding: say which one and treat the step that writes it as not done.

You may run read-only commands to confirm the state on disk, for example:

```bash
ls -d "<configRoot>/skills/LifeOS" "<configRoot>/LIFEOS"
grep -n "alias lifeos=" "$HOME/.zshrc" "$HOME/.bashrc" "$HOME/.config/fish/config.fish" 2>/dev/null
ls ~/Library/LaunchAgents/ 2>/dev/null | grep -i lifeos
```

Take `<configRoot>` from the install log. Do not install, load, or edit
anything, and do not start a LifeOS session.

## What the narrative must cover

- **Status, first.** The verdict from `LIFEOS_VERIFY.md` (`INSTALLED-ACTIVE`,
  `INSTALLED-PENDING-INTERVIEW`, `INSTALLED-UNCONSTITUTED`, `INSTALLED-DEGRADED`,
  `INSTALLED-PULSE-PENDING`, `FAILED`, `BLOCKED`, or `SKIPPED`), in plain words,
  and the harness it applies to.
- **Scope.** `[INSTALL_SCOPE]` and the config root it resolved to. In `user`
  scope the skill and any hooks are in the shared `~/.claude`, so every Claude
  Code agent on this machine sees them. In `project` scope they are in
  `{{AGENT_PATH}}/.claude`, for this agent only. Say which one plainly.
- **The files this run created or changed.** Name each with its full path:
  the skill at `<configRoot>/skills/LifeOS`, the `LIFEOS/` runtime and skill
  library, the USER tree, `CLAUDE.md` and `settings.json` (created, or
  merged with a backup), and a prior skill moved to `LifeOS.backup-<TS>` if the
  log shows one. Leave out any file the log does not show was written.
- **Enhancements.** Each one in `[LIFEOS_ENHANCEMENTS]` that the log shows as
  applied, and each one skipped with its reason (non-macOS, non-Claude
  harness). If it was `none`, say that only Core was installed.
- **What was scheduled or wired.** The `lifeos` alias and the shell rc file it
  went into, or, when `[WIRE_LAUNCH_ALIAS]` was `no`, the one-line launch
  command the log recorded. The hook block in `settings.json`, if `hooks` was
  applied. Each launchd job (`pulse`, `worksweep`, `derivedsync`) with its
  label and whether it is loaded. If nothing was scheduled, say so in one line.
- **Challenges.** Every check in `LIFEOS_VERIFY.md` that did not pass, a
  `bun` install that failed, and the honest degrade on a non-Claude harness.
  Use `critical` only for a Core step that failed.

## How to use it

Write this section as a first-day guide. Cover, in order, and skip a step
whose component was not installed:

1. **Open a new terminal.** The alias is read when the shell starts, so a
   terminal that was open during the install does not have it yet.
2. **Launch LifeOS.** Run `lifeos`. It starts Claude Code with the LifeOS
   constitution loaded. A plain `claude` session stays vanilla; LifeOS runs
   only when it is launched this way. If the alias was not wired, give the
   launch command from the install log instead.
3. **Run the Interview.** Inside that session, run `/lifeos-setup`. It finishes
   Setup, then asks for a name for the assistant and the user's TELOS (current
   state to ideal state), and offers to pull in notes or exports. This is what
   seeds Pulse with real data. Until it is done, the install works but is
   empty.
4. **Open the Life Dashboard** (if `pulse` was installed): http://localhost:31337
   after the Interview.
5. **What working looks like.** With `hooks` installed, a new `lifeos` session
   shows the mode banner and carries context from turn to turn. Without hooks,
   say that the banner and the memory and voice loop do not run.

## Next steps

Lead with the one action the verdict calls for (the Interview for an
`INSTALLED-*` verdict, the named fix otherwise), then list these checks for
when it does not work, in this order:

1. **`lifeos: command not found`.** The terminal predates the install: open a
   new one, or `source` the rc file the log names. If the alias is not in any
   rc file, the alias step was skipped or failed: add the line from the
   install log by hand.
2. **LifeOS starts but has no banner or context.** The hooks are not in
   `settings.json`, or the harness is not Claude Code. Check the hook block
   with `grep -c '"hooks"' "<configRoot>/settings.json"`.
3. **The dashboard does not load.** Pulse's launchd service is not bound yet:
   `launchctl load ~/Library/LaunchAgents/*lifeos*pulse*.plist`, or log out and
   back in, then open http://localhost:31337 again.
4. **`bun` is missing.** Install it with `curl -fsSL https://bun.sh/install | bash`,
   open a new terminal, and run this playbook again. The install is additive,
   so a re-run only adds what is missing.
5. **The install failed.** Read `LIFEOS_INSTALL_LOG.md` and
   `lifeos-bootstrap.out` for the failing step. Nothing populated was
   overwritten, and a prior LifeOS skill, if any, is in `LifeOS.backup-<TS>`.
