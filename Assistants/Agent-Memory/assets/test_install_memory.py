"""Tests for install_memory.py: a full install into a throwaway vault, without Maestro, a model or search.

Run: python3 test_install_memory.py   (needs PyYAML, like the tools it installs)
Spec 2026-11-10.10; 2026-11-10.11 adds the review fixes (R1 to R11).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(tmp: Path, *extra, vault: Path | None = None, cmd: str = "all") -> subprocess.CompletedProcess:
    env = os.environ | {"HOME": str(tmp / "home")}
    return subprocess.run([sys.executable, str(HERE / "install_memory.py"), cmd, "--owner", "Alex",
                           "--vault", str(vault or tmp / "vault"), "--out", str(tmp / "out"), "--agent-name", "Test Bot",
                           "--no-maestro", "--no-model", "--search", "none", *extra],
                          capture_output=True, text=True, env=env, timeout=600)


def test_fresh_install_verifies_and_keeps_user_text():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        (t / "vault" / "CLAUDE.md").write_text("# my own rules\n")
        r = run(t)
        assert r.returncode == 0, r.stdout[-800:] + r.stderr[-400:]
        assert "Memory Verify: VERIFIED" in (t / "out" / "MEMORY_VERIFY.md").read_text()
        assert json.loads((t / "out" / "MEMORY_PLAN.json").read_text())["agent"]["name"] == "Test Bot"
        claude = (t / "vault" / "CLAUDE.md").read_text()
        assert claude.startswith("# my own rules") and claude.count("agent-memory:begin") == 1
        cfg = json.loads((t / "vault" / "Agent" / "Memory" / "config.json").read_text())
        assert cfg["promote"]["mode"] == "dry-run" and cfg["promote"]["require_review"] is False
        assert "reviewed" not in cfg["promote"]                       # spec 2026-11-11: no review by default
        assert (t / "out" / "MEMORY_MANUAL_STEPS.md").exists()          # no Maestro: capture lines handed over


def test_rerun_is_idempotent():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        assert run(t).returncode == 0
        store = t / "vault" / "Agent" / "Memory" / "Store"
        before = (store / "MEMORY.md").read_text()
        assert run(t).returncode == 0
        assert (store / "MEMORY.md").read_text() == before
        assert (t / "vault" / "CLAUDE.md").read_text().count("agent-memory:begin") == 1
        journal = next((t / "vault" / "Agent" / "Journal").glob("*.md")).read_text()
        assert journal.count("## Memory installed") == 1
        assert not list((t / "vault" / "Agent" / "Tools").glob("*.new"))


def test_user_edited_tool_is_kept():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        assert run(t).returncode == 0
        tool = t / "vault" / "Agent" / "Tools" / "memory_lint.py"
        tool.write_text(tool.read_text() + "\n# my local tweak\n")
        assert run(t).returncode == 0
        assert "# my local tweak" in tool.read_text()
        assert (tool.parent / "memory_lint.py.new").exists()



def test_folder_outside_the_vault_blocks():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        r = run(t, "--agent-folder", "../elsewhere", cmd="plan")
        assert r.returncode == 2 and "inside the vault" in r.stdout
        assert not (t / "elsewhere").exists()


def test_vault_path_with_a_space_is_quoted_in_schedules():
    import shlex
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        v = t / "My Vault"
        v.mkdir()
        assert run(t, vault=v, cmd="plan").returncode == 0
        plan = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())
        for sub in plan["cue_subscriptions"]:
            words = shlex.split(sub["command"]["shell"])
            assert f"AGENT_VAULT={v.resolve()}" in words, sub["name"]


def test_tools_from_before_the_installer_are_backed_up():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        tools = t / "vault" / "Agent" / "Tools"
        tools.mkdir(parents=True)
        (tools / "memory_lint.py").write_text("# an older, possibly edited copy\n")
        assert run(t).returncode == 0
        backups = list(tools.glob("memory_lint.py.before-*"))
        assert backups and "older" in backups[0].read_text()


def test_edited_rules_file_is_kept():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        assert run(t).returncode == 0
        rule = t / "vault" / "Agent" / "Rules" / "journal.md"
        rule.write_text(rule.read_text() + "\n- my own journal rule\n")
        assert run(t).returncode == 0
        assert "my own journal rule" in rule.read_text() and (rule.parent / "journal.md.new").exists()


def test_two_vaults_with_one_slug_do_not_share_a_collection():
    """R2: a collection name already used by another vault blocks the plan instead of being reused."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        stub = HERE / "qmd_stub_for_tests.py"
        os.environ["AGENT_MEMORY_QMD"] = f"{sys.executable} {stub}"
        os.environ["QMD_STUB_STATE"] = str(t / "qmd.json")
        try:
            for v in ("a", "b"):
                (t / v).mkdir()
            (t / "qmd.json").write_text(json.dumps({"bot-journal": str(t / "a" / "Agent" / "Journal")}))
            r = run(t, "--slug", "bot", "--search", "qmd", vault=t / "b", cmd="plan")
            assert r.returncode == 2 and "already indexes" in r.stdout, r.stdout[-400:]
            plan = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())
            assert plan["agent"]["name"] == "Test Bot", plan["agent"]          # the collection loop must not rename it
        finally:
            os.environ.pop("AGENT_MEMORY_QMD", None)
            os.environ.pop("QMD_STUB_STATE", None)

def test_update_applies_an_explicit_require_review_flag():
    """2026-11-11.2: on a re-run, --require-review yes|no overrides the saved value; no flag keeps it."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        assert run(t).returncode == 0
        cfgp = t / "vault" / "Agent" / "Memory" / "config.json"
        assert json.loads(cfgp.read_text())["promote"]["require_review"] is False
        assert run(t, "--require-review", "yes").returncode == 0
        pc = json.loads(cfgp.read_text())["promote"]
        assert pc["require_review"] is True and pc["reviewed"] is False
        assert run(t, cmd="plan").returncode == 0                       # 2026-11-11.3: the plan says so too
        plan = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())
        assert plan["memory_config"]["promote"]["require_review"] is True and plan["options"]["require_review"] is None
        assert run(t).returncode == 0                                    # no flag: the saved `true` stays
        assert json.loads(cfgp.read_text())["promote"]["require_review"] is True
        import importlib.util
        spec = importlib.util.spec_from_file_location("im", HERE / "install_memory.py")
        im = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(im)
        assert im.wants_review_reminder(json.loads(cfgp.read_text())) is True   # reminder follows the disk config
        assert run(t, "--require-review", "no").returncode == 0
        assert json.loads(cfgp.read_text())["promote"]["require_review"] is False
        assert im.wants_review_reminder(json.loads(cfgp.read_text())) is False


# ---------- spec 2026-12-08 ----------

def test_codex_wake_line_reads_the_index_unconditionally():
    """Codex has no MEMORY.md autoload and no SessionStart hook: its wake line must not make the read optional."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        for harness, conditional in (("codex", False), ("claude-code", True)):
            assert run(t, "--harness", harness, cmd="plan").returncode == 0
            wake = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())["capture"]["wake_line"]
            assert "MEMORY.md" in wake and ("if your harness has not loaded it" in wake) is conditional, wake


def test_update_completes_the_spec_set():
    """An install made before a spec file existed gains it on update (CHANGELOG.md is what the upgrade steps read)."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        assert run(t).returncode == 0
        spec = t / "vault" / "Agent" / "Memory" / "Spec"
        assert {"CHANGELOG.md", "SPEC-README.md", "rules-example.md", "memory-config.example.json"} <= \
            {p.name for p in spec.iterdir()}
        (spec / "CHANGELOG.md").unlink()                               # an older install's copy
        (spec / "cue.example.yaml").unlink()
        assert run(t).returncode == 0
        assert (spec / "CHANGELOG.md").exists() and (spec / "cue.example.yaml").exists()
        assert "added CHANGELOG.md" in (t / "out" / "MEMORY_INSTALL_LOG.md").read_text()
        assert "| spec set | PASS |" in (t / "out" / "MEMORY_VERIFY.md").read_text()


MAESTRO_STUB = r'''
import json, os, sys
from pathlib import Path
st = Path(os.environ["STUB_STATE"]); s = json.loads(st.read_text())
argv = [a for a in sys.argv[1:] if a != "--json"]
with open(os.environ["STUB_STATE"] + ".calls", "a") as f:
    f.write(json.dumps(argv) + "\n")
host = {"id": "host-1", "name": "Test Bot", "toolType": "codex", "cwd": os.environ["STUB_VAULT"],
        "nudgeMessage": s.get("nudge", "Be brief."), "newSessionMessage": s.get("wake", "")}
if argv[:2] == ["list", "agents"]:
    print(json.dumps([host]))
elif argv[:2] == ["show", "agent"]:
    if argv[2] == "host-1":
        print(json.dumps(host))
    else:
        print(json.dumps({"success": False, "error": "Agent not found: " + argv[2]})); sys.exit(1)
elif argv[:1] == ["update-agent"]:
    s["nudge" if argv[2] == "--nudge" else "wake"] = argv[3]; st.write_text(json.dumps(s))
elif argv[:2] == ["cue", "list"]:
    import yaml                 # here, not at the top: the install puts PyYAML in the temp HOME first
    p = Path(os.environ["STUB_VAULT"]) / ".maestro" / "cue.yaml"
    subs = (yaml.safe_load(p.read_text()) or {}).get("subscriptions", []) if p.exists() else []
    print(json.dumps([{"name": x["name"], "enabled": x.get("enabled", True)} for x in subs]))
elif argv[:2] == ["settings", "get"]:
    print("true")
elif argv[:1] == ["timeline"]:
    print(json.dumps({"events": s.get("events", [])}))
'''


def run_maestro(tmp: Path, env_extra: dict, *extra, cmd: str = "all") -> subprocess.CompletedProcess:
    """An install that finds a stub `maestro-cli` on PATH; returns the result. Stub calls: tmp/stub.json.calls."""
    bin_ = tmp / "bin"
    bin_.mkdir(exist_ok=True)
    stub = bin_ / "maestro-cli"
    stub.write_text(f"#!{sys.executable}\n" + MAESTRO_STUB)
    stub.chmod(0o755)
    if not (tmp / "stub.json").exists():
        (tmp / "stub.json").write_text("{}")
    env = {k: v for k, v in os.environ.items() if k not in ("SSH_CONNECTION", "SSH_CLIENT", "MAESTRO_CALLER_AGENT_ID")}
    env |= {"HOME": str(tmp / "home"), "PATH": f"{bin_}:{os.environ['PATH']}", "STUB_STATE": str(tmp / "stub.json"),
            "STUB_VAULT": str((tmp / "vault").resolve())} | env_extra
    return subprocess.run([sys.executable, str(HERE / "install_memory.py"), cmd, "--owner", "Alex",
                           "--vault", str(tmp / "vault"), "--out", str(tmp / "out"), "--agent-name", "Test Bot",
                           "--no-model", "--search", "none", "--fast", *extra],
                          capture_output=True, text=True, env=env, timeout=600)


def stub_calls(tmp: Path) -> list[list[str]]:
    f = tmp / "stub.json.calls"
    return [json.loads(ln) for ln in f.read_text().splitlines()] if f.exists() else []


SSH_ENV = {"SSH_CONNECTION": "10.0.0.2 50000 10.0.0.3 22", "MAESTRO_CALLER_AGENT_ID": "desk-123"}


def test_agent_reached_over_ssh_is_detected_and_not_rewired_here():
    """The installer runs on the SSH host for agent desk-123 of another machine's Maestro. This host's Maestro has
    its own agent host-1 in the same folder: it runs the schedules, but capture and the timeline are not its."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        r = run_maestro(t, SSH_ENV)
        assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-500:]
        plan = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())
        assert plan["agent"]["ssh_caller"] == "desk-123" and plan["agent"]["id"] == "host-1"
        assert plan["layers"]["capture"] is False
        assert "## Agent reached over SSH" in (t / "out" / "MEMORY_PLAN.md").read_text()
        cfg = json.loads((t / "vault" / "Agent" / "Memory" / "config.json").read_text())
        assert cfg["promote"]["sources"] == ["journal"]
        assert not [c for c in stub_calls(t) if c[:1] == ["update-agent"]]       # host-1 keeps its messages
        steps = (t / "out" / "MEMORY_MANUAL_STEPS.md").read_text()
        assert "desk-123" in steps and plan["capture"]["nudge_line"] in steps and plan["capture"]["wake_line"] in steps
        verify = (t / "out" / "MEMORY_VERIFY.md").read_text()
        assert "Memory Verify: VERIFIED" in verify and "Owner step (agent reached over SSH)" in verify
        assert "| schedules live | PASS |" in verify                   # Cue on this host still runs the jobs
        # an older install of the same topology read host-1's empty timeline: an update drops that source
        cfgp = t / "vault" / "Agent" / "Memory" / "config.json"
        c = json.loads(cfgp.read_text())
        c["promote"]["sources"] = ["journal", "timeline"]
        cfgp.write_text(json.dumps(c))
        assert run_maestro(t, SSH_ENV).returncode == 0
        assert json.loads(cfgp.read_text())["promote"]["sources"] == ["journal"]
        # --ssh-agent-id none: the same host, wired the old way
        assert run_maestro(t, SSH_ENV, "--ssh-agent-id", "none", cmd="plan").returncode == 0
        plan = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())
        assert plan["agent"]["ssh_caller"] is None and plan["layers"]["capture"] is True


def test_local_agent_is_wired_and_an_empty_timeline_warns_without_failing():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "vault").mkdir()
        r = run_maestro(t, {"MAESTRO_CALLER_AGENT_ID": "host-1"})          # same machine: no SSH
        assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-500:]
        plan = json.loads((t / "out" / "MEMORY_PLAN.json").read_text())
        assert plan["agent"]["ssh_caller"] is None and plan["agent"]["id"] == "host-1"
        assert json.loads((t / "vault" / "Agent" / "Memory" / "config.json").read_text())["promote"]["sources"] \
            == ["journal", "timeline"]
        state = json.loads((t / "stub.json").read_text())
        assert state["nudge"].startswith("Be brief.") and "Memory: if something tangible" in state["nudge"]
        assert "if your harness has not loaded it" not in state["wake"]   # host-1 is a Codex agent
        verify = (t / "out" / "MEMORY_VERIFY.md").read_text()
        assert "Memory Verify: VERIFIED" in verify and "| timeline source | WARN | 0 turns in 7 days" in verify
        state["events"] = [{"ts": 1, "text": "hello"}]
        (t / "stub.json").write_text(json.dumps(state))
        assert run_maestro(t, {}, "--plan", str(t / "out" / "MEMORY_PLAN.json"), cmd="verify").returncode == 0
        assert "| timeline source | PASS | 1 turns" in (t / "out" / "MEMORY_VERIFY.md").read_text()


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok  ", name)
            except Exception as e:
                fails += 1
                import traceback
                traceback.print_exc()
                print("FAIL", name, e)
    print(f"{fails} failed" if fails else "all passed")
    sys.exit(1 if fails else 0)
