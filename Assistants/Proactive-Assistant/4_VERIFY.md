# Document 4: Verify, Then Switch On

## Context

- **Playbook**: Proactive Assistant
- **Agent**: {{AGENT_NAME}}
- **Project**: {{AGENT_PATH}}
- **Date**: {{DATE}}
- **Working Folder**: {{AUTORUN_FOLDER}}

## Purpose

Prove each part on this computer, then turn the timer on. You can run this
document again on its own after a fix.

Write each result to `{{AUTORUN_FOLDER}}/VERIFY.md` as you go: the command, the
output, and `PASS` or `FAIL`. If a task fails, record it and go on to the next
one, but do not switch the timer on.

## Tasks

- [ ] **Test the gate with fixture data.** No account is read and no model runs.
      All tests must pass.

      ```bash
      python3 "{{AUTORUN_FOLDER}}/assets/test_proactive_assistant.py"
      ```

- [ ] **Run one real check with delivery off.** This spends one model turn. It
      prints counts, and changes no file except `runs.jsonl`.

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" tick --dry-run
      ```

      `PASS` is `"result": "dry run"` with every source under `sources_ok`.

- [ ] **Prove delivery into the tab.** This sends one setup message, which costs
      one model turn. It prints a `mark` and the `tab_id`.

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" introduce
      maestro-cli session show <tab_id> --tail 5 --json || {{MAESTRO_CLI_PATH}} session show <tab_id> --tail 5 --json
      ```

      `PASS` is a message in that tab that contains the mark. If the tab is still
      busy, wait 30 seconds and read again, up to four times. Do not send twice.

- [ ] **Switch the timer on, and prove that Cue starts the script.** Do this only
      if every task above passed and `[ARM_ON_INSTALL]` is `auto`. If it is
      `manual`, leave the timer off and record `READY, SWITCHED OFF`.

      ```bash
      maestro-cli cue enable proactive-assistant || {{MAESTRO_CLI_PATH}} cue enable proactive-assistant
      maestro-cli cue trigger proactive-assistant || {{MAESTRO_CLI_PATH}} cue trigger proactive-assistant
      tail -n 3 "{{AGENT_PATH}}/Proactive-Assistant/runs.jsonl"
      maestro-cli cue activity --agent {{AGENT_ID}} -n 5 --json || {{MAESTRO_CLI_PATH}} cue activity --agent {{AGENT_ID}} -n 5 --json
      ```

      If another agent has a subscription with this name, pass the full id from
      `cue list --json`. The trigger starts a real check, so a message may appear
      in the tab. Wait for a new line in `runs.jsonl`, up to five minutes.

      | New line says | Verdict |
      |---|---|
      | `silent`, `sent`, or `unconfirmed` | `RUNNING` |
      | `skipped` (quiet hours, daily cap, or checked recently) | `RUNNING, FIRST CHECK PENDING`: Cue starts the script, and the first full check comes after the gate opens |
      | `failed`, or no new line | `FAILED`: run `cue disable proactive-assistant`, and record the error |

- [ ] **Write the verdict** as the first line of `{{AUTORUN_FOLDER}}/VERIFY.md`:
      `RUNNING`, `RUNNING, FIRST CHECK PENDING`, `READY, SWITCHED OFF`, or
      `FAILED`. For `FAILED`, name the one next action.
