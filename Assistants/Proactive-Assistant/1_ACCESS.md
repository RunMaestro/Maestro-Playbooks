# Document 1: Check Access

## Context

- **Playbook**: Proactive Assistant
- **Agent**: {{AGENT_NAME}}
- **Project**: {{AGENT_PATH}}
- **Date**: {{DATE}}
- **Working Folder**: {{AUTORUN_FOLDER}}

## Purpose

Find out what this agent can read **in the mode the unattended check uses**, and
prove it. A source that works in a normal chat can still fail here: the check
runs headless and read-only, with no shell.

Nothing is scheduled in this document.

## How to halt

Some tasks tell you to halt. To halt, write an HTML comment directly below the
task whose whole body is `maestro:halt: <reason>`, leave the task unchecked, and
give the user the reason and the fix as your final message.

## Tasks

- [ ] **Read the configuration.** Read the agent prompt for `[WANTS]`,
      `[SOURCES]`, `[QUIET_HOURS]`, `[TIME_ZONE]`, `[MAX_MESSAGES_PER_DAY]`,
      `[CHECK_EVERY_MINUTES]`, `[DELIVERY_TAB]`, and `[ARM_ON_INSTALL]`. If
      `[WANTS]` still starts with `<UNSET`, halt with the reason
      `Tell the playbook what you care about (WANTS)`. If
      `{{AUTORUN_FOLDER}}/assets/` is missing, halt with the reason
      `Install this playbook from the Exchange; the assets folder is missing`.

- [ ] **Place the files and check the agent.** This writes only to the
      assistant's own folder and is safe to repeat. It keeps an existing
      configuration and wants file.

      ```bash
      python3 -c "import sys, zoneinfo; assert sys.version_info >= (3, 9); print(sys.version)"
      python3 "{{AUTORUN_FOLDER}}/assets/proactive_assistant.py" --home "{{AGENT_PATH}}/Proactive-Assistant" \
        init --agent {{AGENT_ID}} --every [CHECK_EVERY_MINUTES] --cli {{MAESTRO_CLI_PATH}}
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" guard
      ```

      If `guard` prints `PROBLEM:`, halt with that text as the reason. It refuses
      an agent whose read-only mode is not enforced. Do not work around it.

- [ ] **Prove each source with one live read.** This spends one model turn:

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" probe "[SOURCES]"
      ```

      It runs the same command as the unattended check. A source counts only if
      the read worked. `"proof": "transcript"` means the script found the
      successful tool call in the session transcript. `"agent report only"`
      means it could not, so the result is the agent's word: say so.

      If the command fails, read the error, fix the cause, and run it once more.

- [ ] **Write `{{AUTORUN_FOLDER}}/ACCESS.md`** from
      `{{AGENT_PATH}}/Proactive-Assistant/access.json`. Use one table row for
      each source you wanted or found: name, `WORKS` or `MISSING`, tool, entries
      read, date of the newest entry, and the kind of proof. Copy no message
      content.

      For each `MISSING` source, say in plain words what is wrong and the one
      thing to do. Check how connectors are added on this computer before you
      write it. The usual causes:

      | Cause | Fix |
      |---|---|
      | No connector for it | Add an MCP connector for the account to this agent's Claude Code (`claude mcp add`, or a connector in the Claude account), sign in, and re-run this document |
      | Sign-in expired | Sign in to that connector again in a normal chat with this agent |
      | "Cannot call ... while in plan mode" | The connector does not mark its read tool as read-only. Use another connector for that account |
      | It works only through a shell command | The check has no shell. Use a connector |

- [ ] **Stop if nothing works.** If no source is `WORKS`, halt with the reason
      `No account can be read yet. See ACCESS.md`. An assistant with nothing to
      read must not be scheduled. If at least one works, continue with those.
