# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Write the synthetic data of AE-404 into labs/data/ (fixed seeds, the same bytes on every run).

    uv run prepare_data.py            # everything
    uv run prepare_data.py --check    # only the self-test of the specifications

Al-Warraq National Library and everything in it is fictional. The personal data planted in the
past sessions (a patron's name and telephone number) is invented and follows no real numbering.
Supplied runs, logs and results are produced by the course's harness with the scripted
stand-in model: they are synthetic, and labs/solutions/answer_key.md says so.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parent
sys.path.insert(0, str(LABS))
import catalogue_specs as CS  # noqa: E402

DATA = LABS / "data"
REF = DATA / "reference"


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def text(path: Path, s: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(s, encoding="utf-8", newline="\n")


TASKS = {
    "build": [{"id": "B1", "title": "Title, identifier and year service",
               "functions": list(CS.SPECS["S1"]["functions"]) + list(CS.SPECS["S2"]["functions"])
               + list(CS.SPECS["S4"]["functions"]),
               "note": "The hour-long build task of Day 1: specifications S1, S2 and S4, twelve functions."}],
    "suite12": [],
}
for i, sid in enumerate(CS.SPECS, 1):
    TASKS["suite12"].append({"id": f"T{i:02d}", "title": CS.SPECS[sid]["title"]["en"],
                             "functions": list(CS.SPECS[sid]["functions"])})
for tid, a, b, n in (("T09", "S1", "S5", 4), ("T10", "S3", "S8", 4), ("T11", "S6", "S7", 4), ("T12", "S4", "S2", 4)):
    fns = list(CS.SPECS[a]["functions"]) + list(CS.SPECS[b]["functions"])[:n]
    TASKS["suite12"].append({"id": tid, "title": f"{CS.SPECS[a]['title']['en']} and {CS.SPECS[b]['title']['en']}", "functions": fns})


def selftest(N) -> list[dict]:
    """Every bug passes the visible examples (or fails them, for a 'visible' bug) and fails at
    least one edge; the hidden tests are computed from the reference implementation."""
    cases = []
    for sid, s in CS.SPECS.items():
        for fn, f in s["functions"].items():
            good = "\n".join(g["good"] for g in s["functions"].values())
            bad = N.upsert_function(good, f["bug"])
            vis = [{"fn": fn, "args": a, "expect": N.expected(fn, a)} for a in f["examples"]]
            edge = [{"fn": fn, "args": e["args"], "expect": N.expected(fn, e["args"])} for e in f["edges"]]
            hid = [{"fn": fn, "args": a, "expect": N.expected(fn, a)} for a in f["hidden"]]
            for c in vis + edge + hid:
                assert N.execute(good, [c])[0]["ok"], (fn, c)
            vis_ok = all(r["ok"] for r in N.execute(bad, vis))
            edge_ok = all(r["ok"] for r in N.execute(bad, edge))
            if f["bug_kind"] == "edge":
                assert vis_ok and not edge_ok, (fn, "edge bug must pass examples and fail an edge", vis_ok, edge_ok)
            else:
                assert not vis_ok, (fn, "visible bug must fail an example")
            for c in vis:
                cases.append({**c, "kind": "example"})
            for c in edge:
                cases.append({**c, "kind": "edge"})
            for c in hid:
                cases.append({**c, "kind": "hidden"})
    return cases


def write_core(N) -> None:
    cases = selftest(N)
    dump(DATA / "hidden_tests.json", cases)
    dump(DATA / "tasks.json", TASKS)
    for sid, s in CS.SPECS.items():
        text(DATA / "specs" / f"{sid}_{s['name']}.md", N.spec_text(list(s["functions"])) + "\n")
    lessons = [CS.SPECS[s]["functions"][fn]["lesson"] for s, fn in (
        ("S1", "strip_diacritics"), ("S1", "normalise_letters"), ("S2", "is_valid_isbn10"),
        ("S2", "to_isbn13"), ("S3", "compare_call_numbers"), ("S4", "to_western_digits"),
        ("S4", "parse_year"), ("S6", "pick_master"), ("S7", "to_arabic"), ("S8", "gaps"))]
    text(DATA / "memory" / "lessons.md",
         "# Lessons from earlier Nassakh runs\n\nConsolidated notes. Each line was confirmed by a failing hidden test.\n\n"
         + "".join(f"- {l}.\n" for l in lessons))
    print(f"core: {len(cases)} acceptance cases, {len(TASKS['suite12'])} suite tasks, 8 specifications")


if __name__ == "__main__":
    import nassakh as N

    write_core(N)
    if "--check" in sys.argv:
        sys.exit(0)
    import prepare_runs

    prepare_runs.main(N)
