# Document 4: Verify

## Context

- **Playbook**: Message Bus
- **Agent**: {{AGENT_NAME}}
- **Project**: {{AGENT_PATH}}
- **Date**: {{DATE}}
- **Working Folder**: {{AUTORUN_FOLDER}}

## Purpose

Prove the bus works **without sending anything**.

The scanner stays in dry-run whenever `MAESTRO_HANDLER_AGENT_ID` is unset, so
the entire detection path — read the live database, byte-match the marker in the
blob, decode the text, resolve the thread — can be exercised end to end while
dispatch is structurally impossible.

**This document is re-runnable on its own.** After granting a permission or
installing `imsg`, the user should re-run this one document and get a real
verdict, not restart the playbook.

## Tasks

### Task 1: Read the install log

- [ ] **Read `{{AUTORUN_FOLDER}}/BUS_INSTALL_LOG.md` and
      `{{AUTORUN_FOLDER}}/BUS_DETECT.md`** for the resolved paths, the handler
      id, and the intended arming state. If the log is absent, this document is
      running standalone — recover the paths from `BUS_INSTALL_PLAN.md` or from
      the Cue subscription itself.

      Then read the agent prompt and compare its values with the Config echo
      in `BUS_DETECT.md` and the plan. Verify against the **current** values,
      not the recorded ones. If they differ, the records are from a run with
      other settings: say so in `BUS_VERIFY.md`, and expect the checks below to
      fail where the installed state still reflects the old values.

### Task 2: Verify the pieces exist

- [ ] **Check every file and tool**:

      ```bash
      ls -la "<INSTALL_DIR>/maestro_message_scanner.py"
      ls -la "<WORK_DIR>/automation/Maestro-Message-Channel.md"
      ls -la "<WORK_DIR>/automation/state/message_bus_watermark.json"
      command -v imsg || echo "imsg: MISSING"
      /usr/bin/python3 -c "import ast; ast.parse(open('<INSTALL_DIR>/maestro_message_scanner.py').read()); print('SYNTAX OK')"
      ```

      The spec document is the one people forget. If it is missing, the handler
      dispatches without its voice and reply-contract rules — the bus will
      "work" and behave wrongly, which is the worse failure.

### Task 3: Verify the live read

- [ ] **Confirm the database read still works, with the WAL**:

      ```bash
      /usr/bin/python3 -c "
      import sqlite3, pathlib
      db = pathlib.Path.home()/'Library/Messages/chat.db'
      con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
      print('max rowid:', con.execute('select max(rowid) from message').fetchone()[0])
      "
      ```

      Compare the max rowid against the seeded watermark in
      `message_bus_watermark.json`. They should be close. A watermark far below
      the current max means the seed did not take, and the bus would replay a
      backlog the moment it is armed.

### Task 4: The end-to-end dry run

- [ ] **Prove the decode on a message that already exists.** This task never
      asks the user to send anything and never waits. The hard part of the
      design is decoding the user's own messages from the `attributedBody`
      blob, and one of their recent outbound messages proves it:

      ```bash
      CHAT_ID=$(/usr/bin/python3 -c "
      import sqlite3, pathlib
      db = pathlib.Path.home()/'Library/Messages/chat.db'
      con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
      row = con.execute('''select cmj.chat_id from message m
        join chat_message_join cmj on cmj.message_id = m.ROWID
        where m.is_from_me = 1 and m.attributedBody is not null
        order by m.ROWID desc limit 1''').fetchone()
      print(row[0] if row else '')
      ")
      echo "chat_id=${CHAT_ID:-NONE}"
      [ -n "$CHAT_ID" ] && imsg history --chat-id "$CHAT_ID" --limit 5 --json | /usr/bin/python3 -c "
      import json, sys
      blob = sys.stdin.read().strip()
      rows = json.loads(blob) if blob.startswith('[') else [json.loads(l) for l in blob.splitlines() if l.strip()]
      mine = [r for r in rows if r.get('is_from_me')]
      decoded = [r for r in mine if (r.get('text') or '').strip()]
      print(f'DECODE: {len(decoded)} of {len(mine)} outbound messages decoded to text')
      "
      ```

      The check prints counts only, never message text: the verify record must
      not copy the user's messages. `DECODE: N of M` with N above zero is the
      pass. Zero decoded with outbound messages present means `imsg` cannot
      decode this macOS version's blobs. `chat_id=NONE` means there is no
      outbound history to test with: record `NO-OUTBOUND-HISTORY`, and the
      verdict is `INSTALLED-UNPROVEN`.

      The live test, a message with the marker, is the user's first use of the
      bus. The report tells them how to send it; this document does not wait
      for it.

- [ ] **Run the scanner in dry-run and read what it found**:

      ```bash
      VAULT_DIR="<WORK_DIR>" /usr/bin/python3 "<INSTALL_DIR>/maestro_message_scanner.py" 2>&1 \
        | tee "{{AUTORUN_FOLDER}}/bus-verify.out"
      ```

      `MAESTRO_HANDLER_AGENT_ID` is deliberately absent. Dispatch is impossible.

      Classify the output:

      | Output | Means |
      |---|---|
      | `no new @maestro commands` | **Working.** The scanner read the live database above the watermark under this process. This is the usual result, because nobody has sent a command yet. |
      | Found a candidate, decoded the text, reports dry-run | **Working.** A marker message arrived after the seed; the scanner saw it and decoded it. |
      | Database error | The read is failing under this process. TCC, not code. |
      | Found the candidate but could not resolve text | `imsg` is missing or failing. |

      **Decoded text is the evidence.** A scanner that reports "1 candidate"
      without resolving it to readable text has not proven the thing that
      matters: the `attributedBody` decode is the hard part of this whole
      design. The decode check above proves it without a send.

### Task 5: Verify the subscription

- [ ] **Confirm the subscription exists and its state**:

      ```bash
      maestro-cli cue list --json | head -60
      grep -n -A8 "maestro-message-bus" "{{AGENT_PATH}}/.maestro/cue.yaml"
      ```

      Check five things: the file has a top-level `subscriptions:` key
      (`grep -n "^subscriptions:" "{{AGENT_PATH}}/.maestro/cue.yaml"`) and the
      subscription sits in that list, `cue list` shows it, `agent_id` matches the
      resolved handler id, `interval_minutes` matches `[POLL_MINUTES]`, and the
      shell line carries `MAESTRO_HANDLER_AGENT_ID`, `VAULT_DIR`, and an
      absolute interpreter path. Record its `enabled` state. A block that is in
      the file but missing from `cue list` is config Maestro does not read: the
      verdict is `PARTIAL`, and the fix is to move it under `subscriptions:`.

      A subscription whose shell line is missing `MAESTRO_HANDLER_AGENT_ID` will
      run forever in dry-run and never reply. That is a silent failure with every
      light green — call it out specifically if you see it.

### Task 6: Confirm there is exactly one bus

- [ ] **Check for duplicates**: list all subscriptions and confirm exactly one
      scans the message database. Two heartbeats on the same database
      double-dispatch every command the user sends.

### Task 7: Write the verdict

- [ ] **Write `{{AUTORUN_FOLDER}}/BUS_VERIFY.md`** with each check, the evidence
      that produced it, and one verdict:

      | Verdict | Meaning |
      |---|---|
      | `VERIFIED-DISARMED` | Everything installed, `imsg` decoded the user's own outbound messages, the dry run read the live database cleanly, subscription present and disabled. **This is the expected clean result.** |
      | `VERIFIED-ARMED` | As above, and the subscription is enabled |
      | `INSTALLED-UNPROVEN` | Everything installed, but there was no outbound message history to prove the decode on |
      | `PARTIAL` | Something concrete failed — name it and name the fix |
      | `FAILED` | The scanner cannot read the database or cannot decode |

      For anything other than `VERIFIED-*`, state the single next action that
      would change the verdict.
