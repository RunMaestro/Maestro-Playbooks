# Document 3: Install, Switched Off

## Context

- **Playbook**: Proactive Assistant
- **Agent**: {{AGENT_NAME}}
- **Project**: {{AGENT_PATH}}
- **Date**: {{DATE}}
- **Working Folder**: {{AUTORUN_FOLDER}}

## Purpose

Connect the parts and leave the timer **off**. Document 4 turns it on after the
checks pass.

Record each command and its result in `{{AUTORUN_FOLDER}}/INSTALL_LOG.md`.

## Tasks

- [ ] **Use the proven sources.** Read `{{AUTORUN_FOLDER}}/ACCESS.md` and pass the
      name of every `WORKS` source. If `[SOURCES]` is a list, pass only names in
      that list. The script refuses a source that was not proven.

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" init --use <name> <name>
      ```

- [ ] **Choose the tab.** If `[DELIVERY_TAB]` is `new` and
      `{{AGENT_PATH}}/Proactive-Assistant/config.json` has no `tab_id`, make one:

      ```bash
      maestro-cli tab new --agent {{AGENT_ID}} --background --json \
        || {{MAESTRO_CLI_PATH}} tab new --agent {{AGENT_ID}} --background --json
      maestro-cli tab rename <tabId> "Assistant" || {{MAESTRO_CLI_PATH}} tab rename <tabId> "Assistant"
      ```

      If a `tab_id` is already set, keep it. If `[DELIVERY_TAB]` is an id, confirm
      that `session show <id> --json` reports success and that the tab belongs to
      this agent. Then save the id:

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" init --tab <tabId>
      ```

- [ ] **Turn on Maestro Cue if it is off.** Read `encoreFeatures.maestroCue`. If it
      is `false`, set it to `true`, read it back, and record that this run turned
      it on. The report must tell the user.

      ```bash
      maestro-cli settings get encoreFeatures.maestroCue || {{MAESTRO_CLI_PATH}} settings get encoreFeatures.maestroCue
      ```

- [ ] **Add the timer, switched off.** The script adds one subscription named
      `proactive-assistant`, replaces an older one, leaves every other line as it
      is, and keeps a backup beside itself as `cue.yaml.backup`.

      ```bash
      python3 "{{AGENT_PATH}}/Proactive-Assistant/proactive_assistant.py" cue-add "{{AGENT_PATH}}/.maestro/cue.yaml"
      maestro-cli cue config validate --agent {{AGENT_ID}} --json || {{MAESTRO_CLI_PATH}} cue config validate --agent {{AGENT_ID}} --json
      ```

      If the file is not valid, copy the backup back, record the error, and stop.
      Do not replace this with `cue schedule --tab`: that puts every check in the
      user's tab as a turn, so there would be no silence.
