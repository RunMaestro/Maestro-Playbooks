# Proactive Assistant: Run Report

This is the playbook's `report` document. Maestro runs it once, after documents
1 to 4. It has no tasks.

Read the run's own records first, and report from them, not from what the
documents intended:

- `{{AUTORUN_FOLDER}}/VERIFY.md` (the verdict and each check)
- `{{AUTORUN_FOLDER}}/ACCESS.md` (which sources work)
- `{{AUTORUN_FOLDER}}/INSTALL_LOG.md` and `{{AUTORUN_FOLDER}}/COST.md`

A missing record is a finding: treat its step as not done. You may run
`python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" status`. Change
nothing, and send nothing. Copy no message content into the report.

## What the narrative must cover

- **Status, first.** The verdict, and whether the timer is on now.
- **What it can read, and what it cannot.** For each missing source, the fix.
  If the proof was `agent report only`, say so.
- **What it may raise.** The user's wants, the never list, quiet hours, time zone,
  and daily cap, from `wants.md`.
- **Cost.** The most model turns in one day, from `COST.md`.
- **What changed on this computer.** The folder
  `{{AGENT_PATH}}/Proactive-Assistant`, the `proactive-assistant` subscription in
  `{{AGENT_PATH}}/.maestro/cue.yaml`, the tab, and Maestro Cue if this run turned
  it on.

## How to use it

Cover these, in this order. Write commands in full, with real paths.

1. **Silence is normal.** A message comes only when something matches. If a source
   or the check fails three times in a row, the assistant says so in the tab.
2. **Answer in the tab.** It is an ordinary tab of this agent, so it is also there
   on the web and on a phone through Remote Control. In Quick Chat, pick this agent,
   then pick the tab with `Cmd+T` or `Ctrl+T`.
3. **It proposes and does not act.** Nothing is sent or changed until the user says
   yes in the tab. That later turn is a normal turn with the agent's normal rights.
4. **Teach it.** Say "stop telling me about X" in the tab, or edit `wants.md`.
5. **Pause.** Say "pause" in the tab, or run the script with `pause`. `resume` starts
   it again.
6. **Remove.** Run the script with `cue-remove "{{AGENT_PATH}}/.maestro/cue.yaml"`,
   close the tab, then delete the folder. Other automations are not touched. Maestro
   Cue stays on.

## Next steps

Lead with the one action the verdict calls for. If a check seems missing, look in
this order: is it paused (`status`), is it quiet hours or at the cap (last line of
`runs.jsonl`), is `proactive-assistant` enabled (`maestro-cli cue list --json`), is
Maestro running and the computer awake.
