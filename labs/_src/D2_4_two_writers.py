# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.4 · Two writers, one store
#
# Day 2 · Session 4 (When memory goes wrong) · 25 min.
#
# Two Nassakh agents finish at the same time and both save what they learnt to the unit's shared memory file. Each
# reads the file, adds its facts and writes the file back. You run them at once, count the facts that vanish, then
# replace read-modify-write with an append-only log per writer and a merge that keeps every fact and shows conflicts.
#
# **Reference state.** `data/memory/store.json` (ten facts) and `data/memory/writers.json` (twenty-one facts per
# writer, one key written by both with different values). Nothing from another lab.
#
# **Tasks**
# - [ ] 1 · Run two writers on the shared store (4')
# - [ ] 2 · Count the lost facts (5')
# - [ ] 3 · Write per-writer append logs (6')
# - [ ] 4 · Merge on read and flag conflicts (6')
# - [ ] 5 · Rerun and show nothing lost (4')
# - [ ] ✱ Stretch · Guard the shared file with a lock and say why that fails across two hosts
#
# AI policy: an assistant may explain a trace or a library call; it does not write the harness code for you.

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

import json
import shutil
import threading
import time
import nassakh as N

WRITERS = N.read_json(N.DATA / "memory" / "writers.json")
WORK = N.lab_dir("D2_4")
EXPECTED = set(N.read_json(N.DATA / "memory" / "store.json")["facts"]) | {f["key"] for fs in WRITERS.values() for f in fs}

# %% [markdown]
# ## 1 · Two writers at once (4')
#
# `naive_writer` is how the supplied harness saves memory: read the whole file, add one fact, write the whole file.
# The short pause stands for the agent's work between reading and writing.

# %%
def read_store(path: Path) -> dict:
    while True:  # the other writer may be half-way through writing the file: read again
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, PermissionError):
            time.sleep(0.001)


def naive_writer(name: str, facts: list[dict], path: Path) -> None:
    for f in facts:
        data = read_store(path)
        time.sleep(0.002)
        data["facts"][f["key"]] = f["value"]
        write_store(path, data)


def write_store(path: Path, data: dict) -> None:
    while True:
        try:
            return path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        except PermissionError:  # Windows: the other writer has the file open
            time.sleep(0.001)


def run_both(target, *args) -> None:
    threads = [threading.Thread(target=target, args=(w, WRITERS[w], *args)) for w in WRITERS]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


store = WORK / "store.json"
shutil.copy(N.DATA / "memory" / "store.json", store)
run_both(naive_writer, store)
final = json.loads(store.read_text(encoding="utf-8"))["facts"]
print(len(final), "facts in the store; expected", len(EXPECTED))

# %% [markdown]
# ## 2 · Count the lost facts (5')
#
# ✏️ **Exercise** · `lost_facts(final)` returns the keys that should be in the store and are not. Then look at
# `S6.tie_rule`: both writers set it. Which value survived, and did anyone learn there was a disagreement?

# %%
def lost_facts(final: dict) -> list[str]:
    # BEGIN SOLUTION
    return sorted(EXPECTED - set(final))
    # END SOLUTION


# %%
try:
    lost = lost_facts(final)
except NotImplementedError:
    lost = sorted(EXPECTED - set(final))
print(len(lost), "lost:", lost[:8], "...")
print("S6.tie_rule:", final.get("S6.tie_rule"))
N.check(len(lost) > 0, "read-modify-write lost facts when two writers overlapped")

# %% [markdown]
# ## 3 · An append-only log per writer (6')
#
# ✏️ **Exercise** · `append_writer(name, facts, logdir)` appends each fact as one JSON line to `logdir/<name>.jsonl`,
# with the writer, a sequence number and the time. A writer never reads or rewrites another writer's file, and never
# rewrites its own.

# %%
def append_writer(name: str, facts: list[dict], logdir: Path) -> None:
    # BEGIN SOLUTION
    with open(logdir / f"{name}.jsonl", "a", encoding="utf-8") as fh:
        for seq, f in enumerate(facts, 1):
            time.sleep(0.002)
            fh.write(json.dumps({"key": f["key"], "value": f["value"], "writer": name, "seq": seq,
                                 "at": time.time()}, ensure_ascii=False) + "\n")
            fh.flush()
    # END SOLUTION


# %% [markdown]
# ## 4 · Merge on read (6')
#
# ✏️ **Exercise** · `merge(base, logdir)` starts from the base facts and applies every log line. When two writers gave
# one key different values, keep both in `conflicts` (key, each writer's value) and leave the key out of `facts` until
# a person decides; never pick one silently.

# %%
def merge(base: dict, logdir: Path) -> tuple[dict, list[dict]]:
    # BEGIN SOLUTION
    seen: dict[str, dict] = {}
    for log in sorted(logdir.glob("*.jsonl")):
        for line in log.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            seen.setdefault(e["key"], {})[e["writer"]] = e["value"]
    facts, conflicts = dict(base), []
    for key, by in seen.items():
        if len(set(by.values())) > 1:
            conflicts.append({"key": key, **by})
            facts.pop(key, None)
        else:
            facts[key] = next(iter(by.values()))
    return facts, conflicts
    # END SOLUTION


# %% [markdown]
# ## 5 · Rerun (4')

# %%
logdir = WORK / "logs"
logdir.mkdir(exist_ok=True)
base = N.read_json(N.DATA / "memory" / "store.json")["facts"]
try:
    run_both(append_writer, logdir)
    merged, conflicts = merge(base, logdir)
    missing = sorted(EXPECTED - set(merged) - {c["key"] for c in conflicts})
    print(len(merged), "facts,", len(conflicts), "conflict(s):", conflicts, "| lost:", missing)
    N.check(not missing, "nothing lost with per-writer logs and a merge")
    N.check([c["key"] for c in conflicts] == ["S6.tie_rule"], "the disagreement on S6.tie_rule is shown, not hidden")
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · A lock
#
# Wrap the naive writer's read-modify-write in a `threading.Lock`. Does it lose facts now? Why would the same lock not
# help two agents on two machines writing to a shared folder or a repository?

# %%
try:
    # BEGIN SOLUTION
    lock = threading.Lock()

    def locked_writer(name, facts, path):
        for f in facts:
            with lock:
                data = read_store(path)
                data["facts"][f["key"]] = f["value"]
                write_store(path, data)

    shutil.copy(N.DATA / "memory" / "store.json", store)
    run_both(locked_writer, store)
    print("lost with a lock:", len(EXPECTED - set(json.loads(store.read_text(encoding="utf-8"))["facts"])),
          "| the lock lives in this process; another machine never sees it, and the conflict is still overwritten")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Why do facts vanish with read-modify-write?
#    <details><summary>Answer</summary>Each writer writes back the file it read, without the other's facts added since:
#    the last write wins and the other's work is lost.</details>
# 2. Why one log file per writer?
#    <details><summary>Answer</summary>A writer that only appends to its own file cannot overwrite anyone; the merge
#    sees everything.</details>
# 3. Two agents disagree on one key. What should the merge do?
#    <details><summary>Answer</summary>Keep both values as a conflict and ask a person (here the cataloguing lead) rather than pick one.</details>
#
# **Carry forward.** Day 3 uses the same idea for a session: an append-only event log outside the harness.
