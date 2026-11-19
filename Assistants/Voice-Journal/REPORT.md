# Voice Memo Journal: Run Report

This document is the playbook's `report` document. Maestro runs it once, after
documents 1 to 5 are done, to write the report the user reads when the install
finishes. It is never run as a task document, and it has no tasks.

Read the run's own records before you write anything. They are the evidence;
do not report from memory or from what the documents intended:

- `{{AUTORUN_FOLDER}}/VOICE_JOURNAL_SETUP.md` (the summary document 5 wrote)
- `{{AUTORUN_FOLDER}}/VOICE_INSTALL_LOG.md` (every command document 3 ran)
- `{{AUTORUN_FOLDER}}/VOICE_VERIFY.md` (each check and the verdict)
- `{{AUTORUN_FOLDER}}/voice-dryrun.out` (the dry run), only for a failure
- `{{AUTORUN_FOLDER}}/VOICE_DETECT.md` and `VOICE_INSTALL_PLAN.md`, only to fill a gap

Where the plan and the log disagree, the log wins. A record that is missing is
itself a finding: say which one and treat the step that writes it as not done.

You may run read-only commands to confirm the state on disk, for example:

```bash
ls -la "[INSTALL_DIR]" "[JOURNAL_DIR]"
crontab -l 2>/dev/null | grep -n -B2 -A2 voice_memo || echo "NO CRONTAB ENTRY"
tail -5 "$HOME/Library/Logs/voice_memo_to_journal.log" 2>/dev/null || echo "no log yet"
```

Do not edit the crontab, run the ingest live, or open System Settings. Do not
quote transcript text in the report: name the journal file and its size.

## What the narrative must cover

- **Status, first.** The verdict from `VOICE_VERIFY.md` (`ACTIVE`,
  `ACTIVE-NO-DATA`, `DISARMED`, `PARTIAL`, or `FAILED`) in plain words, and
  whether the schedule is live or commented out, read from the crontab, not
  from the plan.
- **The files this run created.** Name each with its full path: both scripts
  in `[INSTALL_DIR]` (`voice_memos.py` and `voice_memo_to_journal.py`), the
  journal folder `[JOURNAL_DIR]` if this run created it, the crontab backup at
  `{{AUTORUN_FOLDER}}/crontab.backup`, and the setup records in the Auto Run
  folder. Leave out any file the log does not show was written.
- **What was scheduled.** The cron job: the `[SCHEDULE]` choice, its cron
  expression, the literal lines the log shows were written, whether they are
  live or prefixed `# `, and the log file it writes to,
  `~/Library/Logs/voice_memo_to_journal.log`. If `[SCHEDULE]` was `none`, say
  that nothing was scheduled and the ingest runs only by hand.
- **Optional pieces.** Whether the Whisper fallback (`whisperkit-cli`) was
  installed under `[INSTALL_WHISPER_FALLBACK]`, or failed and was skipped. The
  backfill result for `[BACKFILL_DAYS]` days, or that it was skipped at `0`.
- **Challenges.** Every check in `VOICE_VERIFY.md` that did not pass, a
  `TCC_CRON` state other than granted, and a dry run that produced no output.
  Use `critical` only for a step that failed.

## How to use it

Write this section for someone who has never used the pipeline. Cover, in
order, and skip a step that does not apply:

1. **Arm it, if it is disarmed.** cron needs its own Full Disk Access grant,
   and no script can grant it. In System Settings, Privacy and Security, Full
   Disk Access: click **+**, press Cmd-Shift-G, type `/usr/sbin/cron`, press
   Enter, click **Open**, and toggle **cron** on. Then run `crontab -e` and
   delete the leading `# ` from the voice memo lines. Then re-run only
   `4_VERIFY.md`.
2. **Record the first memo.** On the iPhone, add Voice Memos to the lock screen
   or Control Center so capture is one long press. Record ten seconds, stop.
   iCloud syncs it to the Mac.
3. **Wait for one run.** The job runs on the `[SCHEDULE]` interval. Apple's
   on-device transcription is asynchronous, so a new memo may land one run
   later. With the Whisper fallback, it lands on the next run.
4. **What a working result looks like.** A new section with the memo's title
   and transcript in `[JOURNAL_DIR]/<today>.md`. Existing journal text is never
   overwritten; transcripts append.
5. **How to run it by hand.**
   `/usr/bin/python3 "[INSTALL_DIR]/voice_memo_to_journal.py" --journal-dir "[JOURNAL_DIR]"`,
   with `--dry-run` to see what it would write first.
6. **How to stop it.** Run `crontab -e` and delete or comment out the voice
   memo lines. The previous crontab is in `{{AUTORUN_FOLDER}}/crontab.backup`.

## Next steps

Lead with the one action the verdict calls for (the cron grant for
`DISARMED`, a first memo for `ACTIVE-NO-DATA`, the named fix otherwise), then
list these checks for when a memo does not appear, in this order:

1. **Is the job live?** `crontab -l | grep voice_memo` must show lines without
   a leading `#`. Commented lines never run.
2. **Does cron have Full Disk Access?** An `unable to open database file` line
   in `~/Library/Logs/voice_memo_to_journal.log` proves it does not. Grant it
   as in step 1 above. A fresh log line alone proves only that cron fired.
3. **Has Apple transcribed the memo yet?** A dry run that reports
   `skip: no native transcript` is working; the memo lands on a later run, or
   right away with the Whisper fallback installed.
4. **Did the memo sync?** Open Voice Memos on the Mac. A memo that is only on
   the phone cannot be read.
5. **Then re-run only `4_VERIFY.md`** and read the new verdict in
   `VOICE_VERIFY.md`.
