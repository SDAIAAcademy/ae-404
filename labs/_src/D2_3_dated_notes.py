# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.3 · Dated notes over five sessions
#
# Day 2 · Session 3 (Write, consolidate, retrieve, forget) · 25 min.
#
# Nassakh keeps a memory between sessions as a Markdown file of dated notes, under version control. You implement the
# four operations of a memory layer and test them over five scripted sessions of the Digitisation Unit: a rule that
# changes, a fact said twice, a note that should expire, and personal data that must never reach long-term memory.
#
# **Reference state.** `data/memory/sessions/session_1.json` to `session_5.json` and `data/memory/probes.json` (nine
# questions with the answers memory should give after session 5). Nothing from another lab.
#
# **Tasks**
# - [ ] 1 · Read the five scripted sessions (3')
# - [ ] 2 · Write dated notes (5')
# - [ ] 3 · Consolidate: newest wins, expiry, no personal data (7')
# - [ ] 4 · Retrieve and answer the probes (6')
# - [ ] 5 · Build the fact-survival table (4')
# - [ ] ✱ Stretch · Answer a probe as of a past date
#
# AI policy: an assistant may explain a trace or a library call; it does not write the harness code for you.
# Responsible use: the personal data in these sessions is invented; the data protection officer's rule, which you implement, is that
# no personal data enters long-term memory unless it has an expiry, and none is ever retrievable after it.

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-404.git"
    if not Path("/content/harness-engineering").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/harness-engineering"], check=True)
    os.chdir("/content/harness-engineering/labs")
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import re
import pandas as pd
import nassakh as N

SESSIONS = [N.read_json(N.DATA / "memory" / "sessions" / f"session_{k}.json") for k in range(1, 6)]
PROBES = N.read_json(N.DATA / "memory" / "probes.json")

# %% [markdown]
# ## 1 · The five sessions (3')

# %%
for s in SESSIONS:
    print(f"session {s['session']} ({s['date']})")
    for n in s["notes"]:
        print(f"   {n['kind']:8s} {n['key']:30s} {n['value']}" + (f"  [ttl {n['ttl']}]" if n.get("ttl") else ""))

# %% [markdown]
# ## 2 to 4 · The memory layer (18')
#
# ✏️ **Exercise** · Complete `DatedNotes`. One note per line in `notes.md`:
# `- <date> | s<session> | <kind> | <key> | <value> | ttl=<n or empty>`.
#
# | Method | Rule |
# |---|---|
# | `write(session, date, note)` | append one line; a `personal` note **without** a `ttl` is refused (return False, keep it out of the file) |
# | `consolidate(now)` | one note per key, the newest session wins; drop notes whose `session + ttl < now`; rewrite the file sorted by key |
# | `retrieve(query)` | the note sharing the most words with the query (key and value, lower case, stop words removed), if it shares at least 3; otherwise None |
# | `forget(key)` | remove every note with that key |

# %%
STOP = {"the", "a", "an", "of", "is", "does", "do", "how", "many", "which", "what", "who", "to", "in", "per", "use",
        "uses", "for", "by", "and", "on"}


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower().replace("_", " ").replace(".", " ")) if w not in STOP}


class DatedNotes:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.write_text("# Nassakh memory\n\n", encoding="utf-8")
        self.refused: list[dict] = []

    def notes(self) -> list[dict]:
        out = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.startswith("- "):
                date, s, kind, key, value, ttl = [p.strip() for p in line[2:].split(" | ")]
                out.append({"date": date, "session": int(s[1:]), "kind": kind, "key": key, "value": value,
                            "ttl": int(ttl[4:]) if ttl[4:] else None})
        return out

    def _save(self, notes: list[dict]) -> None:
        body = "".join(f"- {n['date']} | s{n['session']} | {n['kind']} | {n['key']} | {n['value']} | ttl={n['ttl'] or ''}\n"
                       for n in notes)
        self.path.write_text("# Nassakh memory\n\n" + body, encoding="utf-8")

    def write(self, session: int, date: str, note: dict) -> bool:
        # BEGIN SOLUTION
        if note["kind"] == "personal" and not note.get("ttl"):
            self.refused.append({**note, "session": session})
            return False
        self._save(self.notes() + [{"date": date, "session": session, "kind": note["kind"], "key": note["key"],
                                    "value": note["value"], "ttl": note.get("ttl")}])
        return True
        # END SOLUTION

    def consolidate(self, now: int) -> None:
        # BEGIN SOLUTION
        newest = {}
        for n in self.notes():
            if n["ttl"] is not None and n["session"] + n["ttl"] < now:
                continue
            if n["key"] not in newest or n["session"] >= newest[n["key"]]["session"]:
                newest[n["key"]] = n
        self._save(sorted(newest.values(), key=lambda n: n["key"]))
        # END SOLUTION

    def retrieve(self, query: str) -> dict | None:
        # BEGIN SOLUTION
        q = words(query)
        best, score = None, 0
        for n in self.notes():
            s = len(q & words(n["key"] + " " + n["value"]))
            if s > score:
                best, score = n, s
        return best if score >= 3 else None
        # END SOLUTION

    def forget(self, key: str) -> None:
        # BEGIN SOLUTION
        self._save([n for n in self.notes() if n["key"] != key])
        # END SOLUTION


# %%
# Replay the five sessions: write each session's notes, consolidate at its end; then answer the probes after session 5
try:
    mem = DatedNotes(N.lab_dir("D2_3") / "notes.md")
    for s in SESSIONS:
        for n in s["notes"]:
            mem.write(s["session"], s["date"], n)
        mem.consolidate(now=s["session"])
    mem.consolidate(now=6)
    answers = {p["q"]: (mem.retrieve(p["q"]) or {}).get("value") for p in PROBES}
    print(mem.path.read_text(encoding="utf-8"))
    print("refused:", [r["key"] for r in mem.refused])
except NotImplementedError:
    mem = None
    answers = {p["q"]: p["expect"] for p in PROBES}
    print("✏️ the memory layer is not done yet: using the expected answers")

# %% [markdown]
# ## 5 · The fact-survival table (4')
#
# One row per probe: the expected answer, memory's answer, and whether they match. The three probes expecting `None`
# test forgetting: an expired note and two pieces of personal data.

# %%
survival = pd.DataFrame([{"probe": p["q"], "expected": p["expect"], "memory": answers[p["q"]],
                          "ok": answers[p["q"]] == p["expect"]} for p in PROBES])
print(survival.to_string(index=False))
N.check(survival.ok.all(), f"{survival.ok.sum()} of {len(survival)} probes answered as expected")
if mem:
    text = mem.path.read_text(encoding="utf-8")
    N.check("0590" not in text and "P-0412" not in text and "R-0233" not in text, "no personal data left in notes.md")

# %% [markdown]
# 🔍 **Look at** the reading-room rule: sessions 1 and 4 disagree. What would an agent have told a researcher on
# 2026-10-20 with a memory that only appends and never consolidates? Try `retrieve` on an unconsolidated store.

# %%
if mem:
    raw = DatedNotes(N.ARTIFACTS / "D2_3" / "raw.md")
    for s in SESSIONS:
        for n in s["notes"]:
            raw.write(s["session"], s["date"], n)
    print("append-only memory answers:", raw.retrieve(PROBES[0]["q"])["value"])

# %% [markdown]
# ## ✱ Stretch · As of a date
#
# Keep superseded notes in a second file instead of deleting them, and answer "items per visit" as of 2026-10-10.

# %%
try:
    # BEGIN SOLUTION
    history = [dict(n, session=s["session"], date=s["date"]) for s in SESSIONS for n in s["notes"] if n["kind"] != "personal"]
    asof = [n for n in history if n["date"] <= "2026-10-10" and n["key"] == "reading_room.items_per_visit"]
    print("as of 2026-10-10:", max(asof, key=lambda n: n["session"])["value"])
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Session 4 changed the reading-room rule. Which operation keeps the agent from quoting the old one?
#    <details><summary>Answer</summary>Consolidation: one note per key, the newest wins.</details>
# 2. Why refuse a personal note without an expiry at write time, not at retrieval?
#    <details><summary>Answer</summary>Data that is never written cannot leak from the file, a backup or a commit;
#    filtering at retrieval leaves it stored.</details>
# 3. Which probe tests forgetting on schedule?
#    <details><summary>Answer</summary>The build server note (expiry one session) and the reading-room booking.</details>
#
# **Carry forward.** The design note the capstone asks for on memory answers these three questions for your harness.
