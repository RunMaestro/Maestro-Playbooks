# Message Bus: Run Report

This document is the playbook's `report` document. Maestro runs it once, after
documents 1 to 5 are done, to write the report the user reads when the install
finishes. It is never run as a task document, and it has no tasks.

Read the run's own records before you write anything. They are the evidence;
do not report from memory or from what the documents intended:

- `{{AUTORUN_FOLDER}}/MESSAGE_BUS_SETUP.md` (the summary document 5 wrote)
- `{{AUTORUN_FOLDER}}/BUS_INSTALL_LOG.md` (every command document 3 ran)
- `{{AUTORUN_FOLDER}}/BUS_VERIFY.md` (each check and the verdict)
- `{{AUTORUN_FOLDER}}/BUS_DETECT.md` and `BUS_INSTALL_PLAN.md`, only to fill a gap

Where the plan and the log disagree, the log wins. A record that is missing is
itself a finding: say which one and treat the step that writes it as not done.

You may run read-only commands to confirm the state on disk, for example:

```bash
ls -la "[INSTALL_DIR]" "[WORK_DIR]/automation" "[WORK_DIR]/automation/state"
maestro-cli cue list --json
grep -n -A8 "maestro-message-bus" "{{AGENT_PATH}}/.maestro/cue.yaml"
```

Do not enable, disable, or edit anything. Do not send a message.

## What the narrative must cover

- **Status, first.** The verdict from `BUS_VERIFY.md` (`VERIFIED-DISARMED`,
  `VERIFIED-ARMED`, `INSTALLED-UNPROVEN`, `PARTIAL`, or `FAILED`) and whether the
  bus is armed, read from the subscription's `enabled` value, not from the plan.
- **The files this run created or replaced.** Name each one with its full path:
  the scanner at `[INSTALL_DIR]/maestro_message_scanner.py`, the handler
  contract at `[WORK_DIR]/automation/Maestro-Message-Channel.md`, the watermark
  at `[WORK_DIR]/automation/state/message_bus_watermark.json`, the `imsg`
  decoder if document 3 installed it, and the setup records in the Auto Run
  folder. Leave out any file the log does not show was written.
- **The Cue subscription.** Its name (`maestro-message-bus`), the agent it
  dispatches to, its interval (every [POLL_MINUTES] minutes), whether it is
  enabled, and the file it lives in (`{{AGENT_PATH}}/.maestro/cue.yaml`). Say
  whether this run turned Maestro Cue on.
- **Who can drive it.** With `[ALLOWED_SENDERS]` set to `self`, only messages
  the user sends can trigger the agent. If it is anything else, name every
  handle that can now drive this agent, as a `warn` item.
- **Challenges.** Anything `BUS_VERIFY.md` did not pass, a missing Full Disk
  Access grant, a seeding run that saw zero messages, or a duplicate
  subscription. Use `critical` only for a step that failed.

## How to use it

Write this section for someone who has never seen the bus. Cover, in order:

1. **How to test it before switching it on.** The verify proved the decode on
   an existing message and did not wait for a live one; this test is the
   user's to run. Text yourself `[TRIGGER_MARKER] test one two`, then run the
   scanner in dry-run, which dispatches nothing:
   `VAULT_DIR="[WORK_DIR]" /usr/bin/python3 "[INSTALL_DIR]/maestro_message_scanner.py"`.
   It must print `WOULD DISPATCH` with the decoded text. If it prints
   `no new @maestro commands`, see check 4 under Next steps. If the verdict was
   `INSTALLED-UNPROVEN`, re-run only `4_VERIFY.md` after this test.
2. **How to switch it on**, if it is disarmed: the one command or the
   `enabled: true` edit in `{{AGENT_PATH}}/.maestro/cue.yaml`, and the reason it
   shipped off ([ARM_ON_INSTALL] was `manual`, or the verify was not clean).
3. **How to send the first message.** From the user's own phone or Mac, text
   any thread (a message to themselves is the simplest):
   `[TRIGGER_MARKER] what time is it`. Within [POLL_MINUTES] minutes the
   scanner sees it, wakes the handler agent, and the agent replies once into
   the same thread, prefixed `🎶 Maestro:`.
4. **What a working result looks like.** One reply per command, in the same
   thread, and a new line in
   `[WORK_DIR]/automation/state/message_bus_dispatch.log`.
5. **How to switch it off.** Disable the `maestro-message-bus` subscription, or
   set `enabled: false` in `{{AGENT_PATH}}/.maestro/cue.yaml`. State this
   plainly; it is the first thing anyone should know about a bus that texts on
   their behalf.
6. **Where the behavior lives.** `[WORK_DIR]/automation/Maestro-Message-Channel.md`
   is the contract the handler reads on every dispatch, and the voice section
   is meant to be rewritten in the user's own texting style.

## Next steps

Lead with the one action the verdict calls for (arm it, send a test message,
or apply the named fix), then list these checks for when the scanner does not
fire, in this order:

1. **Is the subscription enabled?** `maestro-cli cue list --json` must show
   `maestro-message-bus` enabled. A disarmed bus never runs. If the block is
   in `{{AGENT_PATH}}/.maestro/cue.yaml` but missing from `cue list`, it is not
   under the file's top-level `subscriptions:` key, and Maestro ignores it.
2. **Is Maestro Cue on?** The subscription does nothing while the Encore
   Feature is off.
3. **Does Maestro have Full Disk Access?** Without it the scanner cannot read
   the Messages database. Open the pane with
   `open "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles"`,
   add Maestro, then quit and reopen Maestro: the grant only takes effect on
   relaunch.
4. **Does a dry run see the message?** Run
   `VAULT_DIR="[WORK_DIR]" /usr/bin/python3 "[INSTALL_DIR]/maestro_message_scanner.py"`
   with no flags. It reports what it would dispatch and changes nothing. If it
   sees zero messages, the read is failing; if it sees the message but not the
   marker, the marker is not plain ASCII.
5. **Was the message sent by an allowed sender?** With `self`, a message from
   anyone else is never a trigger, even in a group chat.
6. **Then re-run only `4_VERIFY.md`** and read the new verdict in
   `BUS_VERIFY.md`.
