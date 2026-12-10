"""provenance: the provenance research task of Days 2 and 3 (AE-404).

The provenance researcher at Al-Warraq National Library needs the ownership chain of
four manuscripts before they are digitised. The archive (data/provenance/archive.json) holds
sources of five kinds: waqf deeds, accession registers, letters, conservation reports and sale
catalogues. One sale catalogue, AUC-1957, is a forgery.

A `Researcher` is a subagent with two tools, `search` and `read`. It works on one manuscript and
returns either its whole transcript or a summary of the events it found. It reads its inbox
before every step, so an orchestrator can steer it while it runs. `run` is synchronous (Day 2);
`run_async` is the same loop on asyncio with an inbox and a notification queue (Day 3).

The stand-in researcher takes the claims of a source from the source's structured `claims`
field, and misreads a year with a probability that grows once its context is more than 40% full (profile
parameter `p_misread`). A hosted model would read the prose; the harness around it is the same.
"""
from __future__ import annotations

import asyncio
import json
import random
import time
from dataclasses import dataclass, field

import nassakh as N

ARCHIVE_PATH = N.DATA / "provenance" / "archive.json"


def archive() -> dict:
    return N.read_json(ARCHIVE_PATH)


def answer_key() -> dict:
    """The true chain of each manuscript: events from every source except the forgery."""
    return archive()["answer_key"]


def search(ms: str) -> list[str]:
    """Tool: the ids of the sources that mention a manuscript, in archive order."""
    return [s["id"] for s in archive()["sources"] if ms in s["mentions"]]


def read(source_id: str) -> dict:
    """Tool: one source, with its text and its claims."""
    return next(s for s in archive()["sources"] if s["id"] == source_id)


def event_line(e: dict, source: str | None = None) -> str:
    return f"{e['year']}|{e['kind']}|{e['party']}" + (f"|{source}" if source else "")


def parse_events(text: str) -> list[dict]:
    """Events written as year|kind|party[|source] lines, wherever they appear in a text."""
    out = []
    for line in text.splitlines():
        parts = [p.strip() for p in line.strip().lstrip("- ").split("|")]
        if len(parts) >= 3 and parts[0].isdigit():
            out.append({"year": int(parts[0]), "kind": parts[1], "party": parts[2],
                        "source": parts[3] if len(parts) > 3 else None})
    return out


def misread_p(p: float, fill: float) -> float:
    """The stand-in misreads a year only once its context is more than 40% full, more often as it fills."""
    return p * max(0.0, fill - 0.4) / 0.6


def chain_ok(events: list[dict], ms: str) -> bool:
    key = {(e["year"], e["kind"], e["party"]) for e in answer_key()[ms]}
    got = {(e["year"], e["kind"], e["party"]) for e in events}
    return key == got


@dataclass
class Step:
    agent: str
    step: int
    action: str
    detail: str
    tokens: int
    start: float
    end: float


@dataclass
class Researcher:
    """A subagent on one manuscript. mode: 'summary' or 'transcript'."""
    ms: str
    mode: str = "summary"
    profile: str = "A"
    seed: int = 404
    name: str = ""
    trace: list = field(default_factory=list)
    ledger: N.Ledger = field(default_factory=N.Ledger)
    excluded: set = field(default_factory=set)
    inbox_log: list = field(default_factory=list)

    def __post_init__(self):
        self.name = self.name or f"sub-{self.ms}"
        self.p = N.PROFILES[self.profile]
        self.context = f"ROLE: researcher\nFind every ownership event of {self.ms}.\n"
        self.found: list[tuple[dict, str]] = []

    # one model "turn": the stand-in decides, the ledger counts what a model call would cost
    def _turn(self, out_text: str, rng) -> float:
        t_in, t_out = N.tokens(self.context), N.tokens(out_text)
        secs = N.sim_seconds(t_in, t_out) / 4  # a research step is shorter than a build step
        self.ledger.add(t_in, t_out, secs)
        return secs

    def _read_messages(self, messages: list[str]) -> None:
        for m in messages:
            self.inbox_log.append(m)
            self.context += f"\n[steering] {m}\n"
            for word in m.replace(",", " ").split():
                if word.startswith(("AUC-", "LET-", "REG-", "WQF-", "CON-")):
                    self.excluded.add(word.strip(".:,;"))

    def _step(self, sid: str, rng) -> tuple[str, float]:
        src = read(sid)
        text = f"\n[read {sid}] {src['kind']}: {src['title']}\n{src['text']}\n"
        self.context += text
        fill = min(1.0, N.tokens(self.context) / self.p["context_window"])
        if sid not in self.excluded:
            for c in src["claims"]:
                if c["ms"] != self.ms:
                    continue
                e = dict(year=c["year"], kind=c["kind"], party=c["party"])
                if rng.random() < misread_p(self.p["p_misread"], fill):
                    e["year"] += 10  # a misread digit: 1932 read as 1942
                self.found.append((e, sid))
        return text, self._turn(text, rng)

    def result(self) -> str:
        """What the subagent returns to its orchestrator."""
        kept = [(e, s) for e, s in self.found if s not in self.excluded]
        if self.mode == "transcript":
            return self.context + "\nEvents:\n" + "\n".join(event_line(e, s) for e, s in kept)
        note = f"Excluded on instruction: {', '.join(sorted(self.excluded))}." if self.excluded else ""
        return (f"Summary for {self.ms}: {len(kept)} events from {len({s for _, s in kept})} sources. {note}\n"
                + "\n".join(event_line(e, s) for e, s in kept))

    def run(self, inbox: list[str] | None = None, t0: float = 0.0) -> str:
        """Synchronous run (Day 2). `inbox` messages are read before the first step."""
        rng = random.Random(f"{self.profile}|{self.seed}|{self.ms}")
        clock = t0
        for k, sid in enumerate(search(self.ms), 1):
            if inbox:
                self._read_messages(inbox)
                inbox = []
            if sid in self.excluded:
                self.trace.append(Step(self.name, k, "skipped", sid, N.tokens(self.context), clock, clock))
                continue
            text, secs = self._step(sid, rng)
            self.trace.append(Step(self.name, k, "read", sid, N.tokens(self.context), clock, clock + secs))
            clock += secs
        return self.result()

    async def run_async(self, inbox: asyncio.Queue, notify: asyncio.Queue, scale: float = 0.001,
                        t0: float | None = None) -> None:
        """Asynchronous run (Day 3): read the inbox before each step, sleep for the step's simulated
        duration times `scale`, then post a notification with the result."""
        rng = random.Random(f"{self.profile}|{self.seed}|{self.ms}")
        t0 = time.monotonic() if t0 is None else t0
        for k, sid in enumerate(search(self.ms), 1):
            msgs = []
            while not inbox.empty():
                msgs.append(inbox.get_nowait())
            if msgs:
                self._read_messages(msgs)
                self.trace.append(Step(self.name, k, "steered", " / ".join(msgs), N.tokens(self.context),
                                       (time.monotonic() - t0) / scale, (time.monotonic() - t0) / scale))
            start = (time.monotonic() - t0) / scale
            if sid in self.excluded:  # steered away: do not even read it
                self.trace.append(Step(self.name, k, "skipped", sid, N.tokens(self.context), start, start))
                continue
            text, secs = self._step(sid, rng)
            await asyncio.sleep(secs * scale)
            self.trace.append(Step(self.name, k, "read", sid, N.tokens(self.context), start,
                                   (time.monotonic() - t0) / scale))
        await notify.put((self.name, self.ms, self.result()))


def trace_rows(researchers) -> list[dict]:
    return [vars(s) for r in researchers for s in r.trace]


MANUSCRIPTS = ["MS-11", "MS-12", "MS-13", "MS-14"]


class Collector(Researcher):
    """The first stage of a pipeline: one agent reads every source of every manuscript in one context."""

    def __init__(self, manuscripts=None, **kw):
        super().__init__(ms="ALL", **kw)
        self.manuscripts = manuscripts or MANUSCRIPTS
        self.name = "collector"

    def _step(self, sid, rng):
        src = read(sid)
        text = f"\n[read {sid}] {src['kind']}: {src['title']}\n{src['text']}\n"
        self.context += text
        fill = min(1.0, N.tokens(self.context) / self.p["context_window"])
        if sid not in self.excluded:
            for c in src["claims"]:
                e = dict(year=c["year"], kind=c["kind"], party=c["party"])
                if rng.random() < misread_p(self.p["p_misread"], fill):
                    e["year"] += 10
                self.found.append((dict(e, ms=c["ms"]), sid))
        return text, self._turn(text, rng)

    def run(self, inbox=None, t0=0.0):
        rng = random.Random(f"{self.profile}|{self.seed}|collector")
        clock = t0
        ids = list(dict.fromkeys(s for ms in self.manuscripts for s in search(ms)))
        for k, sid in enumerate(ids, 1):
            if inbox:
                self._read_messages(inbox)
                inbox = []
            text, secs = self._step(sid, rng)
            self.trace.append(Step(self.name, k, "read", sid, N.tokens(self.context), clock, clock + secs))
            clock += secs
        self.clock = clock
        kept = [(e, s) for e, s in self.found if s not in self.excluded]
        return self.context + "\nEvents:\n" + "\n".join(f"{e['ms']}|" + event_line(e, s) for e, s in kept)


def stage(ledger: N.Ledger, role: str, prompt: str, output: str) -> tuple[str, float]:
    """One model turn of a pipeline stage: counts the tokens and simulated seconds, returns the output."""
    t_in, t_out = N.tokens(prompt), N.tokens(output)
    secs = N.sim_seconds(t_in, t_out) / 4
    ledger.add(t_in, t_out, secs)
    return output, secs


def events_by_ms(text: str) -> dict:
    """Lines 'MS-xx|year|kind|party|source' grouped by manuscript."""
    out = {ms: [] for ms in MANUSCRIPTS}
    for line in text.splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 5 and parts[0] in out and parts[1].isdigit():
            out[parts[0]].append({"year": int(parts[1]), "kind": parts[2], "party": parts[3], "source": parts[4]})
    return out
