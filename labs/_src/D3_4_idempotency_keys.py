# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 3.4 · Idempotency keys for the record writer
#
# Day 3 · Session 4 (Tools that are safe to retry) · 25 min.
#
# Nassakh's tool `write_record` adds a draft record to the catalogue. The connection to the catalogue sometimes drops
# **after** the write has committed and **before** the answer comes back. The harness sees a timeout and retries, so
# the record is written twice. You reproduce the duplicate, add an idempotency key that makes a retry return the first
# answer, choose where the key comes from, and undo a two-step action that half succeeded.
#
# **Reference state.** An empty SQLite catalogue under `artifacts/` and the six records of `durable.RECORDS`. Nothing
# from Lab 3.3.
#
# **Tasks**
# - [ ] 1 · Reproduce the duplicate after a crash (5')
# - [ ] 2 · Add an idempotency table (7')
# - [ ] 3 · Derive the key from the session and the step (4')
# - [ ] 4 · Crash and retry fifty times, count the rows (5')
# - [ ] 5 · Compensate a half-done action (4')
# - [ ] ✱ Stretch · Show that the key still works after a harness upgrade renames the step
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

import random
import sqlite3
import uuid
import nassakh as N
import durable as D

WORK = N.lab_dir("D3_4")


_OPEN: dict = {}


def catalogue(name: str) -> sqlite3.Connection:
    """An empty catalogue; calling it again (a cell run twice) starts that catalogue afresh."""
    if name in _OPEN:
        _OPEN.pop(name).close()
    (WORK / f"{name}.sqlite").unlink(missing_ok=True)
    db = _OPEN[name] = sqlite3.connect(WORK / f"{name}.sqlite", isolation_level=None)
    db.execute("CREATE TABLE records (rowid INTEGER PRIMARY KEY, accession TEXT, title TEXT, status TEXT)")
    db.execute("CREATE TABLE idempotency (key TEXT PRIMARY KEY, response TEXT)")
    return db


class DroppedConnection(Exception):
    """The answer never came back. Did the write happen? The caller cannot tell."""


def call_with_retries(tool, *args, drop_first: bool = True, retries: int = 3):
    """The harness's retry loop. The first attempt's answer is lost after the tool has run."""
    for attempt in range(retries):
        try:
            result = tool(*args)
            if drop_first and attempt == 0:
                raise DroppedConnection()
            return result
        except DroppedConnection:
            continue
    raise RuntimeError("gave up")


REC = D.RECORDS[0]

# %% [markdown]
# ## 1 · The duplicate (5')

# %%
def write_record(db, rec: dict) -> str:
    db.execute("INSERT INTO records (accession, title, status) VALUES (?, ?, 'draft')", (rec["accession"], rec["title"]))
    return f"draft {rec['accession']}"


db1 = catalogue("plain")
call_with_retries(write_record, db1, REC)
rows = db1.execute("SELECT COUNT(*) FROM records WHERE accession = ?", (REC["accession"],)).fetchone()[0]
print("rows for", REC["accession"], ":", rows)
N.check(rows == 2, "one write, one lost answer, one retry: two records")

# %% [markdown]
# ## 2 · An idempotency table (7')
#
# ✏️ **Exercise** · `write_record_idem(db, rec, key)`: in **one transaction**, look the key up in `idempotency`; if it is
# there, return the saved response and write nothing; otherwise insert the record, save `(key, response)` and return
# the response. One transaction, so that a crash cannot leave a record without its key.

# %%
def write_record_idem(db, rec: dict, key: str) -> str:
    # BEGIN SOLUTION
    db.execute("BEGIN IMMEDIATE")
    row = db.execute("SELECT response FROM idempotency WHERE key = ?", (key,)).fetchone()
    if row:
        db.execute("COMMIT")
        return row[0]
    response = write_record(db, rec)
    db.execute("INSERT INTO idempotency VALUES (?, ?)", (key, response))
    db.execute("COMMIT")
    return response
    # END SOLUTION


# %%
db2 = catalogue("idem")
try:
    call_with_retries(write_record_idem, db2, REC, "S1:write:" + REC["accession"])
    rows = db2.execute("SELECT COUNT(*) FROM records").fetchone()[0]
    N.check(rows == 1, "the retry returned the saved answer: one record")
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")
    def write_record_idem(db, rec: dict, key: str) -> str:  # the supplied version from durable.py
        cat = D.Catalogue.__new__(D.Catalogue)
        cat.db = db
        return cat.write_record(rec, key)

# %% [markdown]
# ## 3 · Where the key comes from (4')
#
# ✏️ **Exercise** · Two candidate keys: a fresh `uuid4()` made at each attempt, and one derived from the session and the
# step. Retry with each and count the rows. Which one makes a retry recognisable as the same request?

# %%
try:
    # BEGIN SOLUTION
    db3 = catalogue("keys")
    call_with_retries(lambda db, rec: write_record_idem(db, rec, str(uuid.uuid4())), db3, D.RECORDS[1])
    random_rows = db3.execute("SELECT COUNT(*) FROM records WHERE accession = ?", (D.RECORDS[1]["accession"],)).fetchone()[0]
    call_with_retries(write_record_idem, db3, D.RECORDS[2], "S1:write:" + D.RECORDS[2]["accession"])
    derived_rows = db3.execute("SELECT COUNT(*) FROM records WHERE accession = ?", (D.RECORDS[2]["accession"],)).fetchone()[0]
    print("uuid per attempt:", random_rows, "rows | session and step:", derived_rows, "row")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## 4 · Fifty crashes (5')
#
# Each round writes all six records; a random attempt's answer is lost after the write, and the harness retries. Count
# the rows with plain writes and with keyed writes.

# %%
rng = random.Random(404)
plain, keyed = catalogue("plain50"), catalogue("keyed50")
rounds = N.pick(50, 20)
for r in range(rounds):
    for rec in D.RECORDS:
        drop = rng.random() < 0.3
        call_with_retries(write_record, plain, {**rec, "accession": f"{rec['accession']}-{r}"}, drop_first=drop)
        call_with_retries(write_record_idem, keyed, {**rec, "accession": f"{rec['accession']}-{r}"},
                          f"S{r}:write:{rec['accession']}", drop_first=drop)
n_plain = plain.execute("SELECT COUNT(*) FROM records").fetchone()[0]
n_keyed = keyed.execute("SELECT COUNT(*) FROM records").fetchone()[0]
print(f"{rounds * len(D.RECORDS)} records meant | plain writes: {n_plain} rows | keyed writes: {n_keyed} rows")
N.check(n_keyed == rounds * len(D.RECORDS) < n_plain, "keys removed every duplicate")

# %% [markdown]
# ## 5 · Compensate a half-done action (4')
#
# Attaching the scan is the second half of "add a digitised item". When it fails for good after the record was
# written, the harness must undo the first half. In a catalogue, undo means **withdraw** with a reason, never delete:
# the record's history stays.
#
# ✏️ **Exercise** · `add_item(db, rec, key)`: write the record (keyed), try `attach_scan`, and on failure set the
# record's status to `withdrawn` and return `"compensated"`.

# %%
def attach_scan(db, accession: str) -> None:
    raise IOError("scan file missing on the digitisation server")


def add_item(db, rec: dict, key: str) -> str:
    # BEGIN SOLUTION
    write_record_idem(db, rec, key)
    try:
        attach_scan(db, rec["accession"])
        return "added"
    except IOError:
        db.execute("UPDATE records SET status = 'withdrawn' WHERE accession = ?", (rec["accession"],))
        return "compensated"
    # END SOLUTION


# %%
db5 = catalogue("compensate")
try:
    print(add_item(db5, D.RECORDS[3], "S5:add:" + D.RECORDS[3]["accession"]))
    print(db5.execute("SELECT accession, status FROM records").fetchall())
    N.check(db5.execute("SELECT status FROM records").fetchone()[0] == "withdrawn", "the half-done item is withdrawn, not left as a draft")
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · A renamed step
#
# Harness version 1.1 renames the step `write:<accession>` to `create-record:<accession>`. A session killed under 1.0
# resumes under 1.1. Does the key still match? Derive it from what does not change: the record's accession number.

# %%
try:
    # BEGIN SOLUTION
    db6 = catalogue("upgrade")
    write_record_idem(db6, D.RECORDS[4], "S6:write:" + D.RECORDS[4]["accession"])
    write_record_idem(db6, D.RECORDS[4], "S6:create-record:" + D.RECORDS[4]["accession"])
    print("step-based keys after a rename:", db6.execute("SELECT COUNT(*) FROM records").fetchone()[0], "rows")
    db7 = catalogue("upgrade2")
    for _ in range(2):
        write_record_idem(db7, D.RECORDS[4], "S6:record:" + D.RECORDS[4]["accession"])
    print("keys from the accession number:", db7.execute("SELECT COUNT(*) FROM records").fetchone()[0], "row")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Why did the plain write create two records?
#    <details><summary>Answer</summary>The write succeeded but its answer was lost; the retry could not know, so it wrote
#    again.</details>
# 2. Why is a fresh random key per attempt no better than no key?
#    <details><summary>Answer</summary>The retry carries a new key, so the tool cannot recognise it as the same request.</details>
# 3. Why withdraw instead of delete when compensating?
#    <details><summary>Answer</summary>The catalogue keeps the record's history and the reason; a delete erases the
#    evidence of what happened.</details>
#
# **Carry forward.** `durable.Catalogue` uses exactly this pattern; the capstone's write tools must too.
