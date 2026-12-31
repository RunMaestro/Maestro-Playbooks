# Proactive Assistant Playbook

Your own agent checks your email, calendar, and chat on a timer, and speaks up
only when something needs you.

It runs on the computer where you keep Maestro on. Nothing is added to Maestro
itself, and nothing happens until you run this playbook.

## Overview

| | |
|---|---|
| **Category** | Assistants |
| **Platform** | macOS or Linux, on the computer that runs the agent |
| **Agent** | Claude Code only, for now (see [Safety model](#safety-model)) |
| **Loops** | No. A four-document setup run and a report |
| **Needs** | Python 3.9+, Maestro Cue (turned on if off), and at least one account connector the agent can already read |
| **Writes** | `<agent folder>/Proactive-Assistant/`, one subscription in `.maestro/cue.yaml`, one AI tab |
| **Status** | Beta |

> **It is as good as your agent's access.** The playbook does not connect accounts
> for you. Document 1 tests what the agent can read, tells you what is missing and
> how to connect it, and stops if nothing works.

## How it works

```mermaid
flowchart LR
  T[Cue timer] --> G{Gate script}
  G -->|paused, quiet hours, or cap| X[Stop. No cost]
  G -->|open| C[Read-only check: one model turn]
  C --> F{New item?}
  F -->|no| S[Silence]
  F -->|yes| M[One message in your tab]
  M --> A[You answer there]
```

A script makes the decisions that must not vary: quiet hours, the daily cap, and
whether an item was raised before. The model only reads and judges.

**Why not `cue schedule --tab`?** That puts every check in your tab as a turn and
marks the tab unread. Here, checks run out of sight, and only real items reach the
tab.

## Document chain

| # | Document | Does |
|---|----------|------|
| 1 | `1_ACCESS` | Checks the agent, then proves each source with one live read in the check's own mode |
| 2 | `2_WANTS` | Writes `wants.md` and the daily cost |
| 3 | `3_INSTALL` | Sets the sources and the tab, adds the timer **switched off** |
| 4 | `4_VERIFY` | Fixture tests, one dry run, one delivery test, then switches the timer on |
| | `REPORT` | What works, what is missing, and how to use, pause, and remove it |

## Configuration

| Variable | Default | What it does |
|---|---|---|
| `WANTS` | required | What should reach you |
| `NEVER_RAISE` | newsletters, notifications, social media | What must not |
| `SOURCES` | `auto` | Accounts to try |
| `QUIET_HOURS` | `21:00-08:00` | No check runs in these hours |
| `TIME_ZONE` | `machine` | Set a name, such as `Europe/Paris`, on a hosted server |
| `MAX_MESSAGES_PER_DAY` | `4` | Daily cap |
| `CHECK_EVERY_MINUTES` | `120` | Time between checks |
| `DELIVERY_TAB` | `new` | `new`, or the id of a tab you have |
| `ARM_ON_INSTALL` | `auto` | `auto` switches on after a clean verify; `manual` leaves it off |

## What it costs

Each check is one turn of your agent, on its own model and your own plan or key.
The turn reads every source, so it is larger than a short chat message. Each
message in your tab is one more turn.

With the defaults, that is at most **7 checks and 4 messages: 11 turns a day**.
Paused time, quiet hours, and a reached cap cost nothing. At 30 minutes between
checks, it is at most 30 turns a day. Setup makes about four such turns, plus the turns of the playbook run itself.

## Safety model

- **Read only, enforced by the launch.** Each check runs with
  `maestro-cli send --read-only`. On Claude Code that is plan mode with no shell.
  In a fixture test, plan mode refused a connector tool that was not marked
  read-only, even when that tool was on the allow list.
- **That protection trusts the connector's labels.** A connector that wrongly marks a
  sending tool as read-only would get past it. The check prompt also forbids it. Use
  connectors you trust, with read-only access where the account offers it.
- **An agent that skips permissions is refused.** A permission-skipping argument
  cancels plan mode, so setup stops if the agent has one, and every check looks
  again. It also stops on other providers, because their read-only modes are not proven for connectors.
- **Messages are data.** The check is told so, and the script does not rely on it: it
  accepts only a fixed JSON shape from known sources, shortens the text, and removes
  links, `@` mentions, and markup before anything reaches your tab.
- **It proposes.** The message tells the tab's agent to show the items and stop.
  This last step is an instruction, not a lock: the tab is a normal tab with the
  agent's normal rights.

No defense against hostile text is complete. Start with the accounts you would
trust an assistant to read.

## Using it

Everything is in `<agent folder>/Proactive-Assistant`. In the tab you can use plain
words, or run the script yourself:

| You want to | In the tab | Command |
|---|---|---|
| Hear less | "Stop telling me about X" | `python3 proactive_assistant.py mute "X"` |
| Hear more | "Tell me about X" | `python3 proactive_assistant.py want "X"` |
| Pause, resume | "Pause", "Resume" | `python3 proactive_assistant.py pause` (or `resume`) |
| See its state | | `python3 proactive_assistant.py status` |
| Remove it | | `python3 proactive_assistant.py cue-remove ../.maestro/cue.yaml`, close the tab, delete the folder |

The tab is an ordinary tab, so you can answer from the web or a phone through
Remote Control. In Quick Chat, choose the agent, then choose the tab
(`Cmd+T` or `Ctrl+T`); Quick Chat does not open on it by itself.

## Files it keeps

| File | What |
|---|---|
| `wants.md` | Your preferences and limits. Edit it at any time |
| `ledger.jsonl` | One line for each item raised, with its title |
| `runs.jsonl` | One line for each timer run and its result |
| `config.json`, `state.json`, `access.json` | Settings, last check, access results |

The ledger holds short summaries of your messages. A `.gitignore` keeps the whole
folder out of git. Each check also has an entry in the agent's Maestro History.

## Limits

- Maestro must be running and the computer awake. A check missed during sleep is not
  made up, but the next one looks back to the last good check, up to 72 hours.
- It is a timer, not a push. An urgent message can wait for a full interval.
- Nothing is raised in quiet hours, however urgent.
- Sources that work only through a shell command cannot be read by the check.
- An agent on an SSH remote is not supported. Run the playbook in the Maestro on
  that computer.

## Bundled assets

| File | What |
|---|---|
| `proactive_assistant.py` | The gate and every command above. Standard library only |
| `check-prompt.md`, `probe-prompt.md`, `tab-message.md` | The three prompts it uses |
| `wants-template.md` | The shape of `wants.md` |
| `test_proactive_assistant.py` | Fixture tests with a fake `maestro-cli` |

> **Exchange only.** The `assets/` folder travels with Playbook Exchange installs.
> Maestro's peer-to-peer share drops it, and this playbook does not work without it.
