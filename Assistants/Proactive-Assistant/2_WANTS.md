# Document 2: Write the Wants File

## Context

- **Playbook**: Proactive Assistant
- **Agent**: {{AGENT_NAME}}
- **Project**: {{AGENT_PATH}}
- **Date**: {{DATE}}
- **Working Folder**: {{AUTORUN_FOLDER}}

## Purpose

Write the one file that decides what reaches the user. The user edits it later,
so it must be short and plain. The script reads the three lines under
**Limits**, and the model reads the whole file.

## Tasks

- [ ] **Write `{{AGENT_PATH}}/Proactive-Assistant/wants.md`.** If the file exists,
      it holds the user's own edits: keep it, and do not change it. If it does
      not exist, copy `{{AUTORUN_FOLDER}}/assets/wants-template.md` there and fill
      it in from the agent prompt:

      - `## What I care about`: one bullet for each part of `[WANTS]`.
      - `## Never raise`: one bullet for each part of `[NEVER_RAISE]`.
      - `## Limits`: `[QUIET_HOURS]`, `[TIME_ZONE]`, and `[MAX_MESSAGES_PER_DAY]`.
        Keep the three labels exactly as they are in the template.

      Use the user's words. Do not add wants they did not give, and do not read
      their accounts to guess some.

- [ ] **Check the file and work out the cost.**

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" status
      ```

      If it prints `PROBLEM:`, fix the line it names. Then write
      `{{AUTORUN_FOLDER}}/COST.md` with the numbers under `cost`: the most checks,
      messages, and model turns in one day. Say that each check is one turn of
      this agent, on its own model, that reads every source, so it costs more
      than a short chat message; that each message is one more turn; and that
      quiet hours, a pause, and a reached cap cost nothing.
