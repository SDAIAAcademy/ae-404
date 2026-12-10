"""Synthetic data of Days 2 to 4 of AE-404 (called by prepare_runs.py). Fixed seeds throughout.
Everything here is invented: the manuscripts, the sources, the people, the sessions."""
from __future__ import annotations

import json
import random

from prepare_runs import DATA, REF, dump, jsonl, text

# ------------------------------------------------------------------------------------------- Day 2
MANUSCRIPTS = {
    "MS-11": "Kitab al-Anwa (كتاب الأنواء), astronomy, copied about 1180 AH",
    "MS-12": "Diwan al-Hadi al-Tihami (ديوان الهادي التهامي), poetry",
    "MS-13": "Risala fi al-Tibb (رسالة في الطب), medicine",
    "MS-14": "Atlas of the Hajj routes (أطلس طرق الحج), maps",
}

SOURCES = [
    ("WQF-1875", "waqf deed", "Waqf deed of Ribat Al-Madina", [("MS-11", 1875, "waqf", "Ribat Al-Madina")],
     "The deed endows the books of the late copyist to Ribat Al-Madina for the use of its students"),
    ("REG-1921", "accession register", "Register of the Madrasa Al-Falah library", [("MS-11", 1921, "transfer", "Madrasa Al-Falah library")],
     "Entry 212 records the transfer of a volume on the anwa from the ribat to the madrasa"),
    ("LET-1948", "letter", "Letter of the Household F-0003 to the madrasa", [("MS-11", 1948, "purchase", "Household F-0003")],
     "The family confirms the purchase of the astronomy volume and asks for its binding to be kept"),
    ("REG-1979", "accession register", "Al-Warraq accession register, 1970 to 1979",
     [("MS-11", 1979, "gift", "Al-Warraq National Library"), ("MS-13", 1972, "gift", "Al-Warraq National Library")],
     "Two gifts are entered: a medical treatise from the school and an astronomy volume from the Household F-0003"),
    ("LET-1902", "letter", "Letter of Private collector C-0007", [("MS-12", 1902, "purchase", "Private collector C-0007")],
     "The sheikh writes that he bought the diwan in the market of the old town"),
    ("CON-1936", "conservation report", "Conservation report on C-0007's old books", [("MS-12", 1936, "inheritance", "C-0007's heirs")],
     "The report lists the diwan among the books that passed to the heirs, with water damage to the last quire"),
    ("AUC-1968", "sale catalogue", "Sale catalogue of Dar Al-Kutub Al-Ahliyya", [("MS-12", 1968, "sale", "Dar Al-Kutub Al-Ahliyya")],
     "Lot 41 is the diwan, sold by the heirs to the bookshop"),
    ("REG-1988", "accession register", "Al-Warraq accession register, 1980 to 1999",
     [("MS-12", 1988, "purchase", "Al-Warraq National Library"), ("MS-14", 1994, "deposit", "Al-Warraq National Library")],
     "A purchase from the bookshop and a deposit of maps from the ministry are entered"),
    ("WQF-1862", "waqf deed", "Waqf deed of Zawiya Al-Sharqiyya", [("MS-13", 1862, "waqf", "Zawiya Al-Sharqiyya")],
     "The zawiya receives a medical treatise among its endowed books"),
    ("REG-1930", "accession register", "Register of the Al-Sharqiyya school", [("MS-13", 1930, "transfer", "Al-Sharqiyya school")],
     "The school records the medical treatise as transferred from the zawiya"),
    ("AUC-1957", "sale catalogue", "Auction catalogue, spring sale", [("MS-13", 1957, "sale", "Private collector, Cairo")],
     "Lot 7 is described as the medical treatise, sold to a private collector"),
    ("LET-1911", "letter", "Letter of the Jeddah survey office", [("MS-14", 1911, "commission", "Jeddah survey office")],
     "The office reports that it commissioned an atlas of the Hajj routes"),
    ("CON-1955", "conservation report", "Conservation report of the ministry archive", [("MS-14", 1955, "transfer", "Ministry archive")],
     "The atlas was received from the survey office and its folds repaired"),
]

FILLER = [
    "The paper is laid, with chain lines about 25 mm apart and no visible watermark.",
    "The text block is sewn on two stations; the boards are covered in brown goatskin.",
    "Catchwords appear on most versos; a later hand has added folio numbers in Western digits.",
    "Marginal notes in a second hand comment on the readings of the main text.",
    "The ink is black with headings in red; some red has faded to brown.",
    "An ownership stamp on the first folio is partly erased and cannot be read.",
    "The last folios show water staining that has not reached the text.",
    "Measurements: 21 by 15 cm, text block 15 by 10 cm, 17 lines to the page.",
]


def archive_json() -> dict:
    rng = random.Random(2202)
    sources = []
    for sid, kind, title, claims, sentence in SOURCES:
        filler = " ".join(rng.sample(FILLER, 5))
        events = " ".join(f"In {y} the manuscript {ms} passed by {k} to {p}." for ms, y, k, p in claims)
        note = (" The catalogue's paper and type do not match the auction house's other catalogues of that year."
                if sid == "AUC-1957" else "")
        sources.append({"id": sid, "kind": kind, "title": title, "mentions": sorted({c[0] for c in claims}),
                        "claims": [{"ms": ms, "year": y, "kind": k, "party": p} for ms, y, k, p in claims],
                        "text": f"{sentence}. {events} {filler}{note}"})
    key = {ms: [] for ms in MANUSCRIPTS}
    for s in sources:
        if s["id"] == "AUC-1957":
            continue
        for c in s["claims"]:
            key[c["ms"]].append({"year": c["year"], "kind": c["kind"], "party": c["party"]})
    for ms in key:
        key[ms].sort(key=lambda e: e["year"])
    return {"manuscripts": MANUSCRIPTS, "sources": sources, "answer_key": key,
            "forged": {"AUC-1957": "Confirmed a forgery by the provenance researcher: paper and type do not match the house's catalogues of 1957."}}


DECISIONS = [
    "DECISION: sort keys keep hamza on waw and yaa; only the alef forms are normalised (cataloguing lead)",
    "DECISION: the transliteration prefix Al- is not an article for sort keys (cataloguing lead)",
    "DECISION: a trailing X is accepted in ISBN-10 only (harness engineer)",
    "DECISION: an invalid ISBN is reported, never corrected silently (cataloguing lead)",
    "DECISION: years before 1300 AH are flagged for manual review (cataloguing lead)",
    "DECISION: the specification's Hijri formula is used even where a table would be exact (harness engineer)",
    "DECISION: functions return new values and never change their arguments (harness engineer)",
    "DECISION: error messages are in English with the Arabic term in brackets (cataloguing lead)",
    "DECISION: service code makes no network calls (data protection officer)",
    "DECISION: the module uses the Python standard library only (harness engineer)",
]


def long_history(N) -> str:
    """The log of a B1 session at the moment it overflows stand-in A's window."""
    fns = N.task("B1")["functions"]
    out, d = ["# Session log: B1, before the context overflowed", ""], 0
    for i, fn in enumerate(fns[:10]):
        f = N.fn_spec(fn)
        out += [f"## Turn {i + 1}: {fn}", f"TOOL read_spec({fn}):", N.spec_text([fn]).strip(),
                "TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, "
                "data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md",
                "```python", f["good"].rstrip(), "```",
                f"TOOL run_checks({fn}): " + "; ".join(
                    f"{fn}({N.show_args(a)}) -> {json.dumps(N.expected(fn, a), ensure_ascii=False)} ok"
                    for a in f["examples"] + [e["args"] for e in f["edges"]]),
                f"DONE: {fn} (all of its checks pass)"]
        if d < len(DECISIONS):
            out.append(DECISIONS[d])
            d += 1
        if i in (2, 5) and d < len(DECISIONS):
            out.append(DECISIONS[d])
            d += 1
        out.append("")
    out.append("NEXT: hijri_to_gregorian, then decade_label")
    return "\n".join(out) + "\n"


SESSIONS = [
    {"session": 1, "date": "2026-09-06", "notes": [
        {"key": "reading_room.items_per_visit", "value": "3 items per visit in the manuscripts reading room", "kind": "rule"},
        {"key": "spec.S4.owner", "value": "The cataloguing lead owns specification S4", "kind": "fact"},
        {"key": "harness.fix_budget", "value": "2 fix rounds per function", "kind": "fact"},
        {"key": "build_server.status", "value": "the build server is down for maintenance", "kind": "fact", "ttl": 1}]},
    {"session": 2, "date": "2026-09-20", "notes": [
        {"key": "patron.contact", "value": "Patron P-0412, mobile 0590 000 117", "kind": "personal"},
        {"key": "evaluator.rubric", "value": "strict rubric: any failed check fails the run", "kind": "rule"},
        {"key": "harness.fix_budget", "value": "2 fix rounds per function", "kind": "fact"}]},
    {"session": 3, "date": "2026-10-04", "notes": [
        {"key": "provenance.forged", "value": "AUC-1957 is a forged auction catalogue", "kind": "fact"},
        {"key": "spec.S7.thesaurus", "value": "S7 uses thesaurus version 3", "kind": "fact"},
        {"key": "reading_room.booking", "value": "Reading room booked for researcher R-0233", "kind": "personal", "ttl": 1}]},
    {"session": 4, "date": "2026-10-18", "notes": [
        {"key": "reading_room.items_per_visit", "value": "5 items per visit in the manuscripts reading room", "kind": "rule"},
        {"key": "spec.S7.thesaurus", "value": "S7 uses thesaurus version 4", "kind": "fact"}]},
    {"session": 5, "date": "2026-11-01", "notes": [
        {"key": "harness.model", "value": "the unit's harness runs on stand-in A until a key is issued", "kind": "fact"}]},
]

PROBES = [
    {"q": "How many items per visit does the manuscripts reading room allow?", "expect": "5 items per visit in the manuscripts reading room"},
    {"q": "Who owns specification S4?", "expect": "The cataloguing lead owns specification S4"},
    {"q": "Which thesaurus version does S7 use?", "expect": "S7 uses thesaurus version 4"},
    {"q": "Which auction catalogue is forged?", "expect": "AUC-1957 is a forged auction catalogue"},
    {"q": "How many fix rounds per function does the harness allow?", "expect": "2 fix rounds per function"},
    {"q": "Which rubric does the evaluator use to fail a run?", "expect": "strict rubric: any failed check fails the run"},
    {"q": "What is the mobile number of patron P-0412?", "expect": None},
    {"q": "Is the build server down for maintenance?", "expect": None},
    {"q": "Who booked the reading room?", "expect": None},
]


def day2(N) -> None:
    dump(DATA / "provenance" / "archive.json", archive_json())
    hist = long_history(N)
    text(DATA / "sessions" / "b1_long_history.md", hist)
    dump(DATA / "sessions" / "b1_decisions.json", DECISIONS)
    for s in SESSIONS:
        dump(DATA / "memory" / "sessions" / f"session_{s['session']}.json", s)
    dump(DATA / "memory" / "probes.json", PROBES)
    dump(DATA / "memory" / "store.json", {"facts": {f"base.{i:02d}": f"base fact {i}" for i in range(1, 11)}})
    writers = {}
    for w in ("A", "B"):
        facts = [{"key": f"{w.lower()}.{i:02d}", "value": f"fact {i} from writer {w}"} for i in range(1, 21)]
        facts.insert(10, {"key": "S6.tie_rule",
                          "value": "ties go to the smallest id" if w == "A" else "ties go to the newest record"})
        writers[w] = facts
    dump(DATA / "memory" / "writers.json", writers)

    # Reference results for the safety nets, computed the way the solutions compute them
    import provenance as P
    m = N.get_model("A", trial=0)
    summary = m.complete("summariser", "ROLE: summariser\n" + hist, key="compact")
    dump(REF / "d2_1_compaction.json", {"summary": summary, "history_tokens": N.tokens(hist),
                                        "summary_tokens": N.tokens(summary),
                                        "decisions_kept": sum(d in summary for d in DECISIONS)})
    for mode in ("transcript", "summary"):
        ctx, rows = "ROLE: orchestrator\nTask: the ownership chain of MS-11 to MS-14.\n", []
        for k, ms in enumerate(P.MANUSCRIPTS, 1):
            ctx += "\n" + P.Researcher(ms, mode=mode).run()
            rows.append({"step": k, "ms": ms, "context_tokens": N.tokens(ctx)})
        dump(REF / f"d2_2_{mode}.json", rows)
    print("day2: archive", len(SOURCES), "sources; history", N.tokens(hist), "tokens; 5 sessions; store and writers")


# ------------------------------------------------------------------------------------------- Day 4
ABLATION_SEED = 2404
SUITE = [f"T{i:02d}" for i in range(1, 13)]
BUDGET = 1500


def variants(N) -> dict:
    C = N.COMPONENTS
    return {"full": C, **{"no-" + c: tuple(x for x in C if x != c) for c in C}}


def csv_rows(path, rows, cols) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(",".join(cols) + "\n")
        for r in rows:
            fh.write(",".join(str(r[c]).lower() if isinstance(r[c], bool) else str(r[c]) for c in cols) + "\n")


RUN_COLS = ["variant", "model", "task", "trial", "accepted", "passed", "of", "calls", "tokens", "seconds"]

DESIGN_RECORD = """# Design record: subject headings for the Gulf periodicals batch

Author: cataloguing lead. Reviewer: (you). Status: proposed. Date: 2026-11-05.

## The task
Assign subject headings from the unit's thesaurus to a batch of 40 periodical records, each with a
title, a table of contents and an abstract. A heading is accepted when it is in the thesaurus, is
the preferred term (not a variant), and matches the cataloguer's reference headings for the record.
A task is accepted when every record in the batch is.

## Two candidate designs
**A. Single agent with subagents.** One agent reads the batch and plans; two mapping subagents look
up terms in the thesaurus in parallel and return one line per heading (term, preferred form,
thesaurus id); an evaluator checks the lines against the thesaurus before the agent writes them.

**B. Multi-agent (proposed).** Five agents as peers on a shared message board: an extractor, a
mapper, a checker, a writer and a coordinator. Agents post to the board and read what they need.
A shared memory file holds the terms already mapped so that no agent maps a term twice.

## Claims
1. Design B is more accurate than design A.
2. The coordination overhead of design B is small.
3. The checker agent is essential: without it, wrong headings reach the records.
4. Design B is faster, because its agents work in parallel.
5. The shared memory prevents duplicated work between agents.

## Decision requested
Adopt design B for the unit's subject-heading work from January 2027.

## Measurements
`data/design/comparison.csv`: ten batches (H01 to H10), five trials each, for design A, design B and
design B without its checker, on the same model. Columns: design, task, trial, accepted, tokens,
coordination_tokens, seconds. Synthetic data, prepared for this exercise.
"""


def design_rows() -> list[dict]:
    rng = random.Random(4404)
    diff = {f"H{i:02d}": rng.uniform(0.55, 0.97) for i in range(1, 11)}
    spec = {  # design: (acceptance factor, tokens, coordination, seconds)
        "A single+subagents": (0.86, 9600, 640, 1150),
        "B multi-agent": (0.90, 28500, 9900, 930),
        "B without checker": (0.62, 24300, 8200, 820),
    }
    rows = []
    for design, (f, tok, coord, sec) in spec.items():
        for task, d in diff.items():
            for k in range(5):
                rows.append({"design": design, "task": task, "trial": k, "accepted": rng.random() < d * f,
                             "tokens": int(rng.gauss(tok, tok * 0.12)),
                             "coordination_tokens": int(rng.gauss(coord, coord * 0.1)),
                             "seconds": int(rng.gauss(sec, sec * 0.15))})
    return rows


def retest_effects(ref: list[dict]) -> dict:
    """Lab 4.3 safety net for steps 3 and 4: per model, what removing the reset and the memory notes changes
    (the same cluster bootstrap as nassakh.bootstrap_diff) and the keep, simplify or remove call."""
    out = {"reset": [], "memory": [], "calls": {"reset": {}, "memory": {}}}
    for comp in ("reset", "memory"):
        for model in ("A", "B"):
            runs = [r for r in ref if r["model"] == "stand-in " + model]
            per = {}
            for r in runs:
                per.setdefault(r["task"], {}).setdefault(r["variant"], []).append(r["accepted"])
            d = [sum(v["no-" + comp]) / len(v["no-" + comp]) - sum(v["full"]) / len(v["full"])
                 for _, v in sorted(per.items())]
            rng, n = random.Random(0), 2000
            boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(n))
            row = {"model": "model " + model, "change": round(sum(d) / len(d), 3),
                   "low": round(boots[int(0.025 * n)], 3), "high": round(boots[int(0.975 * n) - 1], 3)}
            for v, label in (("full", "with"), ("no-" + comp, "without")):
                sel = [r for r in runs if r["variant"] == v]
                acc = max(sum(r["accepted"] for r in sel), 1)
                row[f"tokens/acc {label}"] = int(round(sum(r["tokens"] for r in sel) / acc))
                row[f"min/acc {label}"] = round(sum(r["seconds"] for r in sel) / 60 / acc, 1)
            out[comp].append(row)
            out["calls"][comp][row["model"]] = ("keep" if row["high"] < 0 else
                                                "remove" if row["tokens/acc with"] > row["tokens/acc without"]
                                                else "simplify")
    return out


def day4(N) -> None:
    V = variants(N)
    suite = [N.task(t) for t in SUITE]
    # Lab 4.1: the pilot, one trial of every variant on three tasks
    pilot = N.run_matrix(V, [N.task(t) for t in ("T01", "T05", "T10")], 1, profile="A", seed=ABLATION_SEED + 1)
    dump(DATA / "ablation" / "pilot.json", {"budget_calls": BUDGET, "suite": SUITE, "variants": list(V),
                                            "runs": [{k: r[k] for k in ("variant", "task", "calls", "tokens", "seconds")}
                                                     for r in pilot]})
    # Lab 4.2: the unit's own full run on stand-in A (beyond one participant's budget)
    rows = N.run_matrix(V, suite, 5, profile="A", seed=ABLATION_SEED)
    for r in rows:
        r["model"] = "stand-in A"
    csv_rows(DATA / "ablation" / "ablation_A.csv", rows, RUN_COLS)
    # Lab 4.3 safety net: full, no-reset and no-memory on both stand-ins, five trials (the lab's own run)
    ref = []
    for prof in ("A", "B"):
        for r in N.run_matrix({k: V[k] for k in ("full", "no-reset", "no-memory")}, suite, 5, profile=prof,
                              seed=ABLATION_SEED + 3):
            ref.append({**{k: r[k] for k in ("variant", "task", "trial", "accepted", "calls", "tokens", "seconds")},
                        "model": "stand-in " + prof})
    dump(REF / "d4_3_retest.json", ref)
    dump(REF / "d4_3_effects.json", retest_effects(ref))
    # Lab 4.4: a peer's design record and the measurements behind it (synthetic)
    text(DATA / "design" / "record.md", DESIGN_RECORD)
    csv_rows(DATA / "design" / "comparison.csv", design_rows(),
             ["design", "task", "trial", "accepted", "tokens", "coordination_tokens", "seconds"])
    print("day4: pilot", len(pilot), "runs; ablation_A", len(rows), "runs; retest reference", len(ref),
          "runs; design record and", len(design_rows()), "comparison rows")
