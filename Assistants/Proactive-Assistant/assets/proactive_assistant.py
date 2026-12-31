#!/usr/bin/env python3
"""Proactive Assistant: the gate between a timer, a read-only agent turn and one tab.

Maestro Cue runs `tick`. The script, not the model, decides whether a check runs,
whether an item is new, whether the daily cap allows a message, and where it goes.
The model that reads the accounts runs in read-only mode and only returns JSON.

Standard library only, Python 3.9+, macOS or Linux.
"""
import argparse
import datetime as dt
import fcntl
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from zoneinfo import ZoneInfo

SUB = "proactive-assistant"
MAX_ITEMS = 3            # items in one message
FAILS_BEFORE_NOTICE = 3  # consecutive failures before the user is told
LOOKBACK_HOURS = 72      # the oldest a check ever looks back
CHECK_TIMEOUT = 900
LIMITS = {"title": 140, "why": 300, "proposal": 240}


class Problem(Exception):
    """An error with a message written for the user."""


# ---------- files ----------

def read_json(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    os.replace(tmp, path)


def read_lines(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def append_line(path, value):
    with path.open("a") as handle:
        handle.write(json.dumps(value) + "\n")


def config(home):
    value = read_json(home / "config.json", None)
    if value is None:
        raise Problem(f"No config.json in {home}. Run the playbook's install step.")
    return value


def log(home, result, **extra):
    append_line(home / "runs.jsonl", {"at": utcnow().isoformat(), "result": result, **extra})
    print(json.dumps({"result": result, **extra}))


# ---------- the wants file ----------

def setting(text, label):
    found = re.search(rf"^\s*[-*]\s*{label}\s*:\s*(.+?)\s*$", text, re.I | re.M)
    if not found:
        raise Problem(f'wants.md has no "- {label}: ..." line. No check runs until it is back.')
    return found.group(1).strip("`")


def wants(home):
    path = home / "wants.md"
    if not path.exists():
        raise Problem(f"No wants.md in {home}. No check runs without it.")
    text = path.read_text()
    quiet, zone, cap = (setting(text, k) for k in ("Quiet hours", "Time zone", "Messages per day"))
    if quiet.lower() == "none":
        window = None
    else:
        parts = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)\s*-\s*([01]?\d|2[0-3]):([0-5]\d)", quiet)
        if not parts:
            raise Problem(f'Quiet hours must look like 21:00-08:00 or "none", not "{quiet}".')
        a, b, c, d = map(int, parts.groups())
        window = (a * 60 + b, c * 60 + d)
    if not cap.isdigit():
        raise Problem(f'Messages per day must be a whole number, not "{cap}".')
    try:
        tz = None if zone.lower() == "machine" else ZoneInfo(zone)
    except Exception:
        raise Problem(f'Unknown time zone "{zone}". Use "machine" or a name such as Europe/Paris.')
    return {"text": text, "quiet": window, "tz": tz, "cap": int(cap)}


def add_line(home, heading, line):
    """Add one bullet under a heading of wants.md."""
    line = " ".join(line.split())[:200]
    if not line:
        raise Problem("Nothing to add.")
    path = home / "wants.md"
    rows = path.read_text().splitlines()
    try:
        at = next(i for i, row in enumerate(rows) if row.strip().lower() == f"## {heading}".lower())
    except StopIteration:
        raise Problem(f'wants.md has no "## {heading}" heading.')
    end = next((i for i in range(at + 1, len(rows)) if rows[i].startswith("## ")), len(rows))
    if f"- {line}" in rows[at:end]:
        return line
    while end > at + 1 and not rows[end - 1].strip():
        end -= 1
    rows.insert(end, f"- {line}")
    path.write_text("\n".join(rows) + "\n")
    return line


# ---------- time and the gate ----------

def utcnow():
    fixed = os.environ.get("PROACTIVE_NOW")  # tests only
    return dt.datetime.fromisoformat(fixed) if fixed else dt.datetime.now(dt.timezone.utc)


def in_quiet(window, local):
    if not window:
        return False
    start, end = window
    minute = local.hour * 60 + local.minute
    return start <= minute < end if start <= end else minute >= start or minute < end


def sent_today(home, tz, now):
    today = now.astimezone(tz).date()
    return len({row["message"] for row in read_lines(home / "ledger.jsonl")
                if dt.datetime.fromisoformat(row["at"]).astimezone(tz).date() == today})


def gate(home, cfg, want, state, now):
    """The reason not to spend a model turn, or None."""
    if (home / "paused").exists():
        return "paused"
    if in_quiet(want["quiet"], now.astimezone(want["tz"])):
        return "quiet hours"
    if sent_today(home, want["tz"], now) >= want["cap"]:
        return "daily cap reached"
    last = state.get("last_check")
    if last:
        minutes = (now - dt.datetime.fromisoformat(last)).total_seconds() / 60
        # Cue also fires when Maestro starts. This keeps restarts from adding turns.
        if 0 <= minutes < cfg["interval_minutes"] * 0.8:
            return "checked recently"
    return None


def cost(want, interval):
    active = 1440
    if want["quiet"]:
        start, end = want["quiet"]
        active -= (end - start) % 1440
    checks = -(-active // interval)
    return {"checks_per_day_max": checks, "message_turns_per_day_max": want["cap"],
            "model_turns_per_day_max": checks + want["cap"]}


# ---------- talking to Maestro ----------

def cli(cfg, *args, timeout=120):
    """Run maestro-cli and return its JSON object. Never raises on a refusal."""
    try:
        done = subprocess.run([*cfg["cli"], *args], capture_output=True, text=True,
                              timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"success": False, "unknown": True, "error": f"no answer in {timeout} seconds"}
    except OSError as error:
        return {"success": False, "error": f"maestro-cli did not start: {error}"}
    try:
        value = json.loads(done.stdout)
        if isinstance(value, dict):
            return value
    except ValueError:
        pass
    detail = (done.stderr or done.stdout).strip()[-300:] or f"exit {done.returncode}"
    return {"success": False, "error": detail}


def ask_agent(cfg, prompt):
    """One headless turn in read-only mode."""
    reply = cli(cfg, "send", "--read-only", "--no-system-prompt", "--no-synopsis", "--json", "--",
                cfg["agent_id"], prompt, timeout=CHECK_TIMEOUT)
    if not reply.get("success"):
        raise Problem(f"The check did not finish: {reply.get('error') or 'unknown error'}")
    return reply


def last_object(text):
    """The last top-level JSON object in a reply."""
    decoder, at, found = json.JSONDecoder(), 0, None
    while (at := text.find("{", at)) != -1:
        try:
            value, length = decoder.raw_decode(text[at:])
            found, at = value, at + length
        except ValueError:
            at += 1
    if not isinstance(found, dict) or not isinstance(found.get("sources"), list):
        raise Problem("The check did not return the JSON it was asked for.")
    return found


def deliver(home, cfg, text):
    """Put one prompt in the chosen tab. Returns 'sent' or 'unconfirmed'."""
    ident = str(uuid.uuid4())

    def send(*where):
        return cli(cfg, "dispatch", "--background", *where, "--json", "--", cfg["agent_id"], text)

    where = ("--dispatch-id", ident, "--tab", cfg["tab_id"], "--queue")
    reply = send(*where)
    if reply.get("unknown"):
        reply = send(*where)  # the same id, so Maestro cannot deliver it twice
    if reply.get("code") == "TAB_NOT_FOUND":
        reply = send("--new-tab", "--visible")
        if reply.get("success") and reply.get("tabId"):
            cfg["tab_id"] = reply["tabId"]
            write_json(home / "config.json", cfg)
    if reply.get("success"):
        return "sent"
    if reply.get("unknown"):
        return "unconfirmed"
    raise Problem(f"The message was not delivered: {reply.get('error') or reply.get('code')}")


# ---------- text that came from other people ----------

def clean(value, limit):
    """Make account text safe to place in a prompt: one short line, no links, no mentions."""
    text = re.sub(r"[\x00-\x1f\x7f\u200b-\u200f\u2028-\u202e\u2060-\u2069]+", " ", str(value or ""))
    text = re.sub(r"\b(?:https?|file|maestro|data)(?:\+https?)?:\S+|\bwww\.\S+", "[link removed]", text, flags=re.I)
    text = text.replace("@", "(at)")  # Maestro routes an @name in a message to that agent
    text = re.sub(r"[`<>{}\[\]|]", " ", text.replace("[link removed]", "(link removed)"))
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 3].rstrip() + "..."


def new_items(raw, sources, seen):
    """Items that name a known source and were not raised before."""
    items = []
    for row in raw if isinstance(raw, list) else []:
        if not isinstance(row, dict) or row.get("source") not in sources:
            continue
        ident, title = clean(row.get("key"), 200), clean(row.get("title"), LIMITS["title"])
        key = f"{row['source']}:{ident}"
        if not ident or not title or key in seen:
            continue
        seen = seen | {key}
        items.append({"key": key, "source": row["source"], "title": title,
                      "why": clean(row.get("why"), LIMITS["why"]),
                      "proposal": clean(row.get("proposal"), LIMITS["proposal"])})
    return items[:MAX_ITEMS]


def fill(home, name, **values):
    text = (home / name).read_text()
    # One pass, so a value that contains a token is never expanded again.
    return re.sub(r"%%([A-Z_]+)%%", lambda m: str(values[m.group(1)]), text)


def tab_message(home, items, notices):
    rows = [{k: v for k, v in item.items() if k != "key"} for item in items]
    return fill(home, "tab-message.md", ITEMS=json.dumps(rows, indent=1, ensure_ascii=False),
                NOTICES="\n".join(f"- {n}" for n in notices) or "- none", SCRIPT=command(home))


def command(home):
    # On macOS /usr/bin/python3 reports a path inside Xcode, which an update can move.
    python = "/usr/bin/python3" if "/Developer/" in sys.executable else sys.executable
    return f'"{python}" "{home / "proactive_assistant.py"}"'


# ---------- commands ----------

def tick(home, dry_run=False):
    cfg = config(home)
    lock = (home / "lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return log(home, "skipped", reason="another check is running")
    now, state = utcnow(), read_json(home / "state.json", {})
    want = wants(home)
    reason = gate(home, cfg, want, state, now)
    if reason and not (dry_run and reason != "paused"):
        return log(home, "skipped", reason=reason)

    names = [s["name"] for s in cfg["sources"]]
    ledger = read_lines(home / "ledger.jsonl")
    floor = now - dt.timedelta(hours=LOOKBACK_HOURS)
    since = max(dt.datetime.fromisoformat(state.get("since") or cfg["since"]), floor)
    error, items, reported = None, [], {}
    try:
        guard(cfg)  # the agent's settings can change after the install
        reply = ask_agent(cfg, fill(
            home, "check-prompt.md", NOW=now.astimezone(want["tz"]).isoformat(timespec="minutes"),
            SINCE=since.astimezone(want["tz"]).isoformat(timespec="minutes"), WANTS=want["text"],
            SOURCES=json.dumps(cfg["sources"], indent=1),
            RAISED=json.dumps([{"key": r["key"], "title": r["title"]} for r in ledger[-100:]], indent=1)))
        answer = last_object(reply.get("response") or "")
        reported = {r.get("name"): r for r in answer["sources"] if isinstance(r, dict)}
        items = new_items(answer.get("items"), set(names), {r["key"] for r in ledger})
    except Problem as problem:
        error = str(problem)

    if dry_run:
        good = [n for n in names if (reported.get(n) or {}).get("ok") is True]
        return log(home, "failed" if error else "dry run", error=error, sources_ok=good,
                   sources_failed=[n for n in names if n not in good], would_raise=len(items))

    # Silence must mean "nothing for you", never "broken", so failures are counted.
    before = json.loads(json.dumps(state))
    fails, notices = state.setdefault("fails", {}), []
    state["last_check"] = now.isoformat()
    checks = {"the whole check": error} if error else {
        "the whole check": None,
        **{n: None if (reported.get(n) or {}).get("ok") is True
           else clean((reported.get(n) or {}).get("error") or "not reported", 160) for n in names}}
    for name, bad in checks.items():
        fails[name] = fails.get(name, 0) + 1 if bad else 0
        if fails[name] == FAILS_BEFORE_NOTICE:
            notices.append(f"{name} failed {FAILS_BEFORE_NOTICE} times in a row: {clean(bad, 160)}")
    if not any(checks.values()):
        state["since"] = now.isoformat()

    delivery = None
    if items or notices:
        try:
            delivery = deliver(home, cfg, tab_message(home, items, notices))
        except Problem as problem:
            # Nothing goes in the ledger and the window stays open, so the next check finds it again.
            state = {**before, "last_check": now.isoformat()}
            error = str(problem)
        else:
            message = str(uuid.uuid4())
            for row in items or [{"key": f"notice:{message}", "source": "notice", "title": notices[0]}]:
                append_line(home / "ledger.jsonl", {
                    "at": now.isoformat(), "message": message, "key": row["key"],
                    "source": row["source"], "title": row["title"], "delivery": delivery})
    write_json(home / "state.json", state)
    failed = [n for n, bad in checks.items() if bad]
    if error:
        log(home, "failed", error=error)
        return 1
    return log(home, delivery or "silent", items=len(items), sources_failed=failed)


def used_tools(session_id):
    """Tools that returned a result in a Claude Code session, or None with no transcript."""
    if not re.fullmatch(r"[\w-]{8,}", session_id or ""):
        return None
    files = glob.glob(str(Path.home() / f".claude*/projects/*/{session_id}.jsonl"))
    if os.environ.get("CLAUDE_CONFIG_DIR"):
        files += glob.glob(f"{os.environ['CLAUDE_CONFIG_DIR']}/projects/*/{session_id}.jsonl")
    if not files:
        return None
    calls, good = {}, set()
    for line in Path(files[0]).read_text().splitlines():
        content = (json.loads(line).get("message") or {}).get("content")
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "tool_use":
                calls[part["id"]] = part["name"]
            elif part.get("type") == "tool_result" and not part.get("is_error"):
                good.add(calls.get(part.get("tool_use_id")))
    return good


def probe(home, wanted):
    """Prove each source with one live read, on the path the unattended check uses."""
    guard(config(home))
    reply = ask_agent(config(home), fill(home, "probe-prompt.md", WANTED=wanted))
    rows, tools = [], used_tools(reply.get("sessionId"))
    for row in last_object(reply.get("response") or "")["sources"]:
        ok, error = row.get("ok") is True, clean(row.get("error"), 300)
        if ok and tools is not None and row.get("tool") not in tools:
            ok, error = False, "the agent reported a read, but its transcript shows none"
        rows.append({"name": clean(row.get("name"), 40), "ok": ok, "tool": clean(row.get("tool"), 120),
                     "count": row.get("count"), "newest": clean(row.get("newest"), 40), "error": error})
    result = {"proof": "transcript" if tools is not None else "agent report only", "sources": rows}
    write_json(home / "access.json", result)
    print(json.dumps(result, indent=2))


def init(home, args):
    home.mkdir(parents=True, exist_ok=True)
    (home / ".gitignore").write_text("*\n")
    here = Path(__file__).resolve().parent
    for name in ("proactive_assistant.py", "check-prompt.md", "probe-prompt.md", "tab-message.md"):
        if here != home:
            shutil.copy2(here / name, home / name)
    old = read_json(home / "config.json", {})
    value = {"since": (utcnow() - dt.timedelta(hours=24)).isoformat(), "sources": [], "tab_id": None,
             "interval_minutes": 120, **old}
    value.update({k: v for k, v in {"agent_id": args.agent, "tab_id": args.tab, "cli": args.cli,
                                    "interval_minutes": args.every}.items() if v is not None})
    if args.cli:  # Cue runs with a short PATH, so a bare `node` may not be found
        value["cli"][0] = shutil.which(args.cli[0]) or args.cli[0]
    if args.use:
        proven = {r["name"]: r for r in read_json(home / "access.json", {"sources": []})["sources"] if r["ok"]}
        missing = [n for n in args.use if n not in proven]
        if missing:
            raise Problem(f"Not proven by the access check: {', '.join(missing)}")
        value["sources"] = [{"name": n, "tool": proven[n]["tool"]} for n in args.use]
    write_json(home / "config.json", value)
    print(json.dumps(value, indent=2))


def guard(cfg):
    """Refuse an agent whose read-only mode is not enforced. Every check runs this first."""
    agent = cli(cfg, "show", "agent", cfg["agent_id"], "--json")
    agent = agent.get("agent") if isinstance(agent.get("agent"), dict) else agent
    if not agent.get("toolType"):
        raise Problem(f"Could not read the agent's settings: {agent.get('error')}")
    if agent["toolType"] != "claude-code":
        raise Problem(f"This agent runs on {agent['toolType']}. Read-only mode for account connectors is "
                      "proven only on Claude Code. Run the playbook on a Claude Code agent.")
    if re.search(r"skip-permissions|bypassPermissions", str(agent.get("customArgs") or "")):
        raise Problem("This agent's custom arguments skip permission checks, which cancels read-only "
                      "mode. Remove that argument, or use another agent.")
    if (agent.get("sessionSshRemoteConfig") or {}).get("enabled"):
        raise Problem("This agent runs over SSH. Run the playbook in the Maestro on that computer.")


def items_of(rows):
    """(line of `subscriptions:`, [(start, end)] of each list item)."""
    top = next((i for i, r in enumerate(rows) if re.match(r"subscriptions\s*:", r)), None)
    if top is None:
        return None, []
    end = next((i for i in range(top + 1, len(rows)) if re.match(r"[^\s#-]", rows[i])), len(rows))
    first = next((re.match(r"(\s*)- ", r) for r in rows[top + 1:end] if re.match(r"\s*- ", r)), None)
    if not first:
        return top, []
    starts = [i for i in range(top + 1, end) if rows[i].startswith(first.group(1) + "- ")]
    return top, list(zip(starts, starts[1:] + [end]))


def cue(home, path, install):
    """Add or remove our one subscription, and leave every other line as it is."""
    cfg = config(home)
    rows = path.read_text().splitlines() if path.exists() else []
    top, items = items_of(rows)
    if top is not None and not re.fullmatch(r"subscriptions\s*:\s*(\[\s*\])?\s*(#.*)?", rows[top]):
        raise Problem(f"{path} keeps subscriptions on one line. Edit it by hand; nothing was changed.")
    mine = [(a, b) for a, b in items if any(
        re.fullmatch(rf"\s*(- )?\s*name\s*:\s*['\"]?{SUB}['\"]?\s*", r) for r in rows[a:b])]
    if not mine and not install:
        return print(f"No {SUB} subscription in {path}")
    indent = re.match(r"\s*", rows[items[0][0]]).group(0) if items else "  "
    for a, b in reversed(mine):
        while b > a + 1 and (not rows[b - 1].strip() or rows[b - 1].lstrip().startswith("#")):
            b -= 1  # comments and blank lines before the next item belong to it
        del rows[a:b]
    if install:
        if top is None:
            rows.append("subscriptions:")
            top = len(rows) - 1
        rows[top] = "subscriptions:"
        shell = f"{command(home)} tick".replace("'", "''")
        block = [f"- name: {SUB}", "  event: time.heartbeat", f"  agent_id: {cfg['agent_id']}",
                 "  pipeline_name: Proactive Assistant", "  label: 'Proactive Assistant check'",
                 f"  interval_minutes: {cfg['interval_minutes']}", "  enabled: false", "  action: command",
                 "  command:", "    mode: shell", f"    shell: '{shell}'"]
        rows[top + 1:top + 1] = [indent + r for r in block]
    elif len(items) == len(mine):
        rows[top] = "subscriptions: []"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, home / "cue.yaml.backup")
    path.write_text("\n".join(rows) + "\n")
    print(f"{'Added' if install else 'Removed'} {SUB} in {path}")


def status(home):
    cfg, want, now = config(home), wants(home), utcnow()
    state = read_json(home / "state.json", {})
    runs = read_lines(home / "runs.jsonl")
    print(json.dumps({
        "paused": (home / "paused").exists(), "sources": [s["name"] for s in cfg["sources"]],
        "tab_id": cfg["tab_id"], "interval_minutes": cfg["interval_minutes"],
        "last_check": state.get("last_check"), "last_run": runs[-1] if runs else None,
        "messages_today": sent_today(home, want["tz"], now), "messages_per_day": want["cap"],
        "failing": {k: v for k, v in state.get("fails", {}).items() if v},
        "cost": cost(want, cfg["interval_minutes"])}, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Proactive Assistant")
    parser.add_argument("--home", type=Path, default=Path(__file__).resolve().parent)
    sub = parser.add_subparsers(dest="verb", required=True)
    one = sub.add_parser("init")
    one.add_argument("--agent"); one.add_argument("--tab"); one.add_argument("--every", type=int)
    one.add_argument("--cli", nargs="+", help="node and maestro-cli.js, as absolute paths")
    one.add_argument("--use", nargs="+", help="names of proven sources to read")
    sub.add_parser("guard")
    sub.add_parser("probe").add_argument("wanted")
    sub.add_parser("tick").add_argument("--dry-run", action="store_true")
    sub.add_parser("introduce")
    for verb in ("mute", "want"):
        sub.add_parser(verb).add_argument("text")
    for verb in ("cue-add", "cue-remove"):
        sub.add_parser(verb).add_argument("cue_yaml", type=Path)
    for verb in ("pause", "resume", "status"):
        sub.add_parser(verb)
    args = parser.parse_args()
    home = args.home.expanduser().resolve()
    try:
        if args.verb == "init":
            init(home, args)
        elif args.verb == "guard":
            guard(config(home))
            print("GUARD OK: Claude Code, local, read-only mode enforced")
        elif args.verb == "probe":
            probe(home, args.wanted)
        elif args.verb == "tick":
            return tick(home, args.dry_run) or 0
        elif args.verb == "introduce":
            mark = uuid.uuid4().hex[:8]
            text = (f"[Proactive Assistant setup {mark}] This is a one-time delivery test. Do not use tools. "
                    "Tell the user in two sentences that the assistant will raise items in this tab, that it "
                    "only proposes, and that they can say \"stop telling me about X\" here.")
            print(json.dumps({"mark": mark, "delivery": deliver(home, config(home), text),
                              "tab_id": config(home)["tab_id"]}))
        elif args.verb == "mute":
            print("Never raise:", add_line(home, "Never raise", args.text))
        elif args.verb == "want":
            print("Care about:", add_line(home, "What I care about", args.text))
        elif args.verb in ("cue-add", "cue-remove"):
            cue(home, args.cue_yaml.expanduser(), args.verb == "cue-add")
        elif args.verb == "pause":
            (home / "paused").touch()
            print("Paused. No check runs and no model turn is spent until `resume`.")
        elif args.verb == "resume":
            (home / "paused").unlink(missing_ok=True)
            print("Resumed.")
        elif args.verb == "status":
            status(home)
    except Problem as problem:
        if args.verb == "tick":
            log(home, "failed", error=str(problem))
        else:
            print(f"PROBLEM: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
