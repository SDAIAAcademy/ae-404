# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""durable: a catalogue-publishing session whose event log lives apart from the harness (AE-404, Lab 3.3).

The session publishes a batch of six catalogue records written by Nassakh. Its steps:

    validate, write R-01 ... write R-06, approval (pause for a person), publish, notify

Three parts, each replaceable:
- the session log: an append-only table `events` in SQLite (session, seq, type, data);
- the harness: this program, a loop that reads the log, finds the first step not done, does it and
  appends an event. It keeps nothing in memory that it cannot rebuild from the log;
- the sandbox: the catalogue store, a second SQLite file, reached only through two tools,
  `write_record` and `publish`, both idempotent (their keys are the session and the step).

Run it:
    uv run durable.py --session S1 --dir artifacts/D3_3        # runs until the approval pause and waits
    uv run durable.py --session S1 --dir ... --no-wait         # exits at the pause instead of waiting
    uv run durable.py --session S1 --dir ... --kill-at 4       # dies (exit 137) just before step 4
    uv run durable.py --session S1 --dir ... --kill-after-write 3   # dies after step 3's write, before its event
    uv run durable.py --inject --session S2 --dir ... --seed 7     # fault injection: two random kills, then resume

Publishing to the public catalogue is irreversible: the harness never does it without an `approved` event
written by a person.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

HARNESS_VERSION = "nassakh-durable 1.0"
RECORDS = [
    {"accession": f"WRQ-2026-{i:04d}", "title": t}
    for i, t in enumerate(["Kitab al-Anwa", "Diwan al-Hadi al-Tihami", "Risala fi al-Tibb",
                           "Atlas of the Hajj routes", "Register of Madrasa Al-Falah", "Letters of the Jeddah survey office"], 1)
]
STEPS = (["validate"] + [f"write:{r['accession']}" for r in RECORDS] + ["approval", "publish", "notify"])


# ------------------------------------------------------------------------------------------- the session log
class EventLog:
    def __init__(self, folder: Path):
        self.db = sqlite3.connect(Path(folder) / "session_log.sqlite", timeout=30, isolation_level=None)
        self.db.execute("CREATE TABLE IF NOT EXISTS events (session TEXT, seq INTEGER, type TEXT, data TEXT, "
                        "PRIMARY KEY (session, seq))")

    def append(self, session: str, type_: str, data: dict | None = None) -> None:
        for _ in range(50):
            try:
                self.db.execute("BEGIN IMMEDIATE")
                seq = self.db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM events WHERE session = ?",
                                      (session,)).fetchone()[0]
                self.db.execute("INSERT INTO events VALUES (?, ?, ?, ?)", (session, seq, type_, json.dumps(data or {})))
                self.db.execute("COMMIT")
                return
            except sqlite3.OperationalError:
                self.db.execute("ROLLBACK") if self.db.in_transaction else None
                time.sleep(0.05)
        raise RuntimeError("event log busy")

    def events(self, session: str) -> list[dict]:
        rows = self.db.execute("SELECT seq, type, data FROM events WHERE session = ? ORDER BY seq", (session,))
        return [{"seq": s, "type": t, "data": json.loads(d)} for s, t, d in rows]


# ------------------------------------------------------------------------------------------- the sandbox's tools
class Catalogue:
    def __init__(self, folder: Path):
        self.db = sqlite3.connect(Path(folder) / "catalogue.sqlite", timeout=30, isolation_level=None)
        self.db.execute("CREATE TABLE IF NOT EXISTS records (rowid INTEGER PRIMARY KEY, accession TEXT, title TEXT, "
                        "status TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS public_feed (rowid INTEGER PRIMARY KEY, accession TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS idempotency (key TEXT PRIMARY KEY, response TEXT)")

    def _once(self, key: str, action) -> str:
        """Run `action` at most once per key; a retry returns the first response."""
        self.db.execute("BEGIN IMMEDIATE")
        row = self.db.execute("SELECT response FROM idempotency WHERE key = ?", (key,)).fetchone()
        if row:
            self.db.execute("COMMIT")
            return row[0]
        response = action()
        self.db.execute("INSERT INTO idempotency VALUES (?, ?)", (key, response))
        self.db.execute("COMMIT")
        return response

    def write_record(self, rec: dict, key: str) -> str:
        return self._once(key, lambda: (self.db.execute("INSERT INTO records (accession, title, status) VALUES (?, ?, 'draft')",
                                                        (rec["accession"], rec["title"])), f"draft {rec['accession']}")[1])

    def publish(self, key: str) -> str:
        def act():
            for (acc,) in self.db.execute("SELECT accession FROM records WHERE status = 'draft'").fetchall():
                self.db.execute("INSERT INTO public_feed (accession) VALUES (?)", (acc,))
            self.db.execute("UPDATE records SET status = 'public' WHERE status = 'draft'")
            return "published"
        return self._once(key, act)

    def counts(self) -> dict:
        q = lambda sql: self.db.execute(sql).fetchall()
        return {"records": q("SELECT COUNT(*) FROM records")[0][0],
                "distinct_accessions": q("SELECT COUNT(DISTINCT accession) FROM records")[0][0],
                "public_feed": q("SELECT COUNT(*) FROM public_feed")[0][0],
                "public": q("SELECT COUNT(*) FROM records WHERE status = 'public'")[0][0]}


# ------------------------------------------------------------------------------------------- the harness
def state_from(events: list[dict]) -> dict:
    """The supplied replay: what the log says is done. Lab 3.3 asks you to write your own."""
    done = [e["data"]["step"] for e in events if e["type"] == "step_done"]
    return {"done": done, "approval_requested": any(e["type"] == "approval_requested" for e in events),
            "approved": any(e["type"] == "approved" for e in events),
            "finished": any(e["type"] == "session_done" for e in events)}


def run(session: str, folder: Path, wait: bool = True, kill_at: int | None = None,
        kill_after_write: int | None = None) -> int:
    log, cat = EventLog(folder), Catalogue(folder)
    st = state_from(log.events(session))
    log.append(session, "harness_started", {"pid": os.getpid(), "version": HARNESS_VERSION,
                                            "resuming_after": len(st["done"])})
    for i, step in enumerate(STEPS):
        if step in st["done"]:
            continue
        if kill_at == i:
            os._exit(137)  # the process dies: no event, no clean-up
        if step == "validate":
            assert len({r["accession"] for r in RECORDS}) == len(RECORDS)
        elif step.startswith("write:"):
            rec = next(r for r in RECORDS if r["accession"] == step.split(":", 1)[1])
            cat.write_record(rec, key=f"{session}:{step}")
            if kill_after_write == i:
                os._exit(137)  # the write happened, the event did not
        elif step == "approval":
            if not st["approval_requested"]:
                log.append(session, "approval_requested", {"action": "publish", "records": len(RECORDS),
                                                           "irreversible": True, "approver": "unit head"})
            while not state_from(log.events(session))["approved"]:
                if not wait:
                    log.append(session, "harness_paused", {"waiting_for": "approved"})
                    return 3
                time.sleep(0.1)
        elif step == "publish":
            cat.publish(key=f"{session}:publish")
        elif step == "notify":
            pass  # a message to the unit's channel would go here
        log.append(session, "step_done", {"step": step, "index": i})
    log.append(session, "session_done", cat.counts())
    return 0


def harness_command(session: str, folder: Path, *extra: str) -> list[str]:
    return [sys.executable, str(Path(__file__).resolve()), "--session", session, "--dir", str(folder), *extra]


def inject(session: str, folder: Path, seed: int) -> list[dict]:
    """Kill the harness at two random points, resume after each, approve when it pauses, finish."""
    rng = random.Random(seed)
    log = EventLog(folder)
    points = sorted(rng.sample(range(1, len(STEPS) - 3), 2))
    for k, p in enumerate(points):
        mode = "--kill-after-write" if (k == 1 and STEPS[p].startswith("write:")) else "--kill-at"
        code = subprocess.run(harness_command(session, folder, mode, str(p), "--no-wait")).returncode
        log.append(session, "forced_failure", {"at_step": p, "step": STEPS[p], "mode": mode.strip("-"), "exit": code})
    code = subprocess.run(harness_command(session, folder, "--no-wait")).returncode
    if code == 3:
        log.append(session, "approved", {"by": "unit head", "action": "publish"})
        code = subprocess.run(harness_command(session, folder, "--no-wait")).returncode
    return log.events(session)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--no-wait", action="store_true")
    ap.add_argument("--kill-at", type=int)
    ap.add_argument("--kill-after-write", type=int)
    ap.add_argument("--inject", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    folder = Path(a.dir)
    folder.mkdir(parents=True, exist_ok=True)
    if a.inject:
        for e in inject(a.session, folder, a.seed):
            print(e)
        sys.exit(0)
    sys.exit(run(a.session, folder, wait=not a.no_wait, kill_at=a.kill_at, kill_after_write=a.kill_after_write))
