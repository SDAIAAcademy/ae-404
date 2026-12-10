"""nassakh: the course's helper module and reference harness (AE-404).

Nassakh (نَسّاخ, "the copyist") is the build harness of Al-Warraq National Library's
Digitisation Unit. It builds small catalogue services from specifications and is scored by
hidden acceptance tests. Standard library only.

What is in here
- Data: specifications, tasks, hidden tests, reference results (`spec_text`, `task`, `tasks`,
  `reference`).
- Models: one interface, `complete(role, prompt) -> str`, two implementations:
  `ScriptedModel` (the stand-in: deterministic, no network, answers in the same text formats a
  hosted model is asked for) and `HostedModel` (an OpenAI-compatible endpoint such as
  OpenRouter, with a free model). `get_model()` picks one from the environment.
- The harness: `run_harness(task, model, components)` with four switchable components:
  `criteria` (a planner writes completion criteria before work; the harness stops on them),
  `evaluator` (checks run after each function, failures go back to the generator),
  `reset` (a fresh context per function with a hand-off file, in place of a growing history),
  `memory` (lesson notes from past runs in every generator prompt).
  With no component it is the single-agent loop of Lab 1.1.
- Scoring: `score(source, task)` runs the hidden tests, which never enter a prompt.
- A ledger of calls, tokens and simulated seconds per run.

Honesty about the stand-in: its behaviour (how often it writes a correct function, when it
wraps up early, how context fill degrades it) is set by the profile parameters below. The
harness, the files, the checks and the scoring are real code and run as they would with a
hosted model. Numbers from a stand-in run show how the harness behaves, not how a real model
performs: run the same cells with a hosted model for that.
"""
from __future__ import annotations

import ast
import copy
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field, asdict
from pathlib import Path

LABS = Path(__file__).resolve().parent
DATA = LABS / "data"
ARTIFACTS = LABS / "artifacts"
sys.path.insert(0, str(LABS))
import catalogue_specs as CS  # noqa: E402

QUICK = os.environ.get("HE_QUICK", "0") == "1"

try:  # Arabic text and check marks in a Windows console
    if (getattr(sys.stdout, "encoding", "") or "").lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
try:
    import pandas as _pd
    _pd.set_option("display.width", 200)
    _pd.set_option("display.max_columns", 30)
except ImportError:
    pass


def pick(full, quick):
    """The small value in quick mode (HE_QUICK=1), the full one otherwise."""
    return quick if QUICK else full


def load_dotenv(path: Path = LABS / ".env") -> None:
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_dotenv()


def hosted() -> bool:
    """True when the labs call a hosted model: HE_PROVIDER is set to something other than
    "scripted" and a key is present."""
    return (os.environ.get("HE_PROVIDER", "scripted") != "scripted"
            and bool(os.environ.get("OPENROUTER_API_KEY") or os.environ.get("HE_API_KEY")))


def check(cond: bool, what: str, model: bool = False) -> None:
    """Print a self-check line; raise when it fails.

    model=True marks a check on what the model did, not on your code. The stand-in is seeded, so
    such a check must hold with it. A hosted model may behave otherwise: then the line is
    printed as an observation to write down, and nothing is raised."""
    if not cond and model and hosted():
        print("ℹ️ not so with this model: " + what + " (the stand-in run showed it; note what yours did)")
        return
    print(("✅ " if cond else "❌ ") + what)
    if not cond:
        raise AssertionError(what)


def lab_dir(name: str, reset: bool = True) -> Path:
    """A working folder under labs/artifacts/ for one lab's run outputs."""
    d = ARTIFACTS / name
    if reset and d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    return d


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return path


def reference(name: str):
    """The supplied result of an exercise (labs/data/reference/<name>.json): the safety net."""
    return read_json(DATA / "reference" / f"{name}.json")


def tokens(text: str) -> int:
    """Token estimate: characters divided by four, rounded up. Good enough to compare designs."""
    return max(1, math.ceil(len(text) / 4))


# ---------------------------------------------------------------------------------------------
# Specifications, tasks and hidden tests
# ---------------------------------------------------------------------------------------------

SPECS = CS.SPECS
THESAURUS = CS.THESAURUS
FN_SPEC = {fn: sid for sid, s in SPECS.items() for fn in s["functions"]}


def _fn(fn: str) -> dict:
    return SPECS[FN_SPEC[fn]]["functions"][fn]


fn_spec = _fn


def _resolve(args):
    return [copy.deepcopy(THESAURUS) if a == "@TH" else copy.deepcopy(a) for a in args]


def _norm(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


_REF_NS: dict = {}


def reference_impl() -> dict:
    """The reference implementation of every function (used to compute expected values)."""
    if not _REF_NS:
        src = "\n".join(f["good"] for s in SPECS.values() for f in s["functions"].values())
        exec(compile(src, "reference_impl", "exec"), _REF_NS)
    return _REF_NS


def expected(fn: str, args):
    return _norm(reference_impl()[fn](*_resolve(args)))


def show_args(args) -> str:
    return ", ".join("th" if a == "@TH" else json.dumps(a, ensure_ascii=False) for a in args)


def task(task_id: str) -> dict:
    for t in tasks("all"):
        if t["id"] == task_id:
            return t
    raise KeyError(task_id)


def tasks(suite: str = "suite12") -> list[dict]:
    """suite12: the twelve scaled-down tasks T01 to T12; build: the hour-long task B1; all."""
    data = read_json(DATA / "tasks.json")
    if suite == "all":
        return data["build"] + data["suite12"]
    return data[suite]


def spec_text(fns: list[str], with_edges: bool = True) -> str:
    """The specification the agent sees for a list of functions: signatures, what each does,
    examples with their answers and, in words, what it must also handle. Never the hidden tests."""
    out, last = [], None
    for fn in fns:
        sid = FN_SPEC[fn]
        if sid != last:
            s = SPECS[sid]
            out.append(f"# {sid} {s['title']['en']} ({s['title']['ar']})\n{s['summary']['en']}\n")
            last = sid
        f = _fn(fn)
        out.append(f"### {fn}\n`{f['signature']}`  ({f['ar']})\n{f['doc']}")
        for a in f["examples"]:
            out.append(f"- {fn}({show_args(a)}) == {json.dumps(expected(fn, a), ensure_ascii=False)}")
        if with_edges:
            for e in f["edges"]:
                out.append(f"- Must also: {e['note']}.")
        out.append("")
    if any(FN_SPEC[fn] == "S7" for fn in fns):
        out.append("`th` is the unit's thesaurus: {heading: {'ar': Arabic heading, 'broader': heading or None}}.")
    return "\n".join(out)


def hidden_tests(fns: list[str]) -> list[dict]:
    """The acceptance tests: examples, edges and hidden-only inputs. Kept out of every prompt."""
    cases = read_json(DATA / "hidden_tests.json")
    return [c for c in cases if c["fn"] in fns]


# ---------------------------------------------------------------------------------------------
# Running code: the sandbox
# ---------------------------------------------------------------------------------------------

_RUNNER = r'''
import json, sys
src, cases = json.load(sys.stdin)
ns = {}
out = []
try:
    exec(compile(src, "service.py", "exec"), ns)
    err = None
except Exception as e:
    err = f"{type(e).__name__}: {e}"
for c in cases:
    if err:
        out.append({"ok": False, "got": None, "error": "module: " + err}); continue
    if c["fn"] not in ns:
        out.append({"ok": False, "got": None, "error": "missing function"}); continue
    try:
        got = json.loads(json.dumps(ns[c["fn"]](*c["args"]), ensure_ascii=False))
        out.append({"ok": got == c["expect"], "got": got, "error": None})
    except Exception as e:
        out.append({"ok": False, "got": None, "error": f"{type(e).__name__}: {e}"})
print(json.dumps(out))  # ASCII only: the console's encoding must not matter (Arabic results on Windows)
'''


def execute(source: str, cases: list[dict], isolate: bool | None = None) -> list[dict]:
    """Run cases [{fn, args, expect}] against a module's source.

    isolate=False runs in this process (the stand-in's code comes from a fixed bank).
    isolate=True runs in a separate Python process with a timeout: for code a hosted model
    wrote. Left unset, it is True whenever the labs call a hosted model (`hosted()`).
    A container (Docker, Podman, OpenSandbox) is the production version."""
    if isolate is None:
        isolate = hosted()
    cases = [{**c, "args": _resolve(c["args"])} for c in cases]
    if isolate:
        try:
            p = subprocess.run([sys.executable, "-I", "-c", _RUNNER], input=json.dumps([source, cases]),
                               capture_output=True, text=True, timeout=30, encoding="utf-8")
        except subprocess.TimeoutExpired:
            return [{"ok": False, "got": None, "error": "sandbox: timed out after 30 seconds"} for _ in cases]
        if p.returncode != 0 or not p.stdout:
            return [{"ok": False, "got": None, "error": "sandbox: " + (p.stderr or "no output")[-200:]} for _ in cases]
        return json.loads(p.stdout)
    ns: dict = {}
    try:
        exec(compile(source, "service.py", "exec"), ns)
        err = None
    except Exception as e:  # a model can write anything
        err = f"{type(e).__name__}: {e}"
    out = []
    for c in cases:
        if err:
            out.append({"ok": False, "got": None, "error": "module: " + err})
            continue
        if c["fn"] not in ns:
            out.append({"ok": False, "got": None, "error": "missing function"})
            continue
        try:
            got = _norm(ns[c["fn"]](*c["args"]))
            out.append({"ok": got == c["expect"], "got": got, "error": None})
        except Exception as e:
            out.append({"ok": False, "got": None, "error": f"{type(e).__name__}: {e}"})
    return out


def score(source: str, fns: list[str], isolate: bool | None = None) -> dict:
    """Hidden-test score: per function, passed only when all its tests pass; accepted when all do."""
    cases = hidden_tests(fns)
    res = execute(source, cases, isolate)
    per = {fn: True for fn in fns}
    for c, r in zip(cases, res):
        per[c["fn"]] = per[c["fn"]] and r["ok"]
    return {"functions": per, "passed": sum(per.values()), "of": len(fns), "accepted": all(per.values())}


def run_checks(source: str, checks: list[dict], isolate: bool | None = None) -> list[dict]:
    """Run completion criteria (checks with args and expect) and return the failures as findings."""
    res = execute(source, checks, isolate)
    return [{"check": c["id"], "fn": c["fn"], "args": c["args"], "expected": c["expect"],
             "got": r["got"], "error": r["error"]} for c, r in zip(checks, res) if not r["ok"]]


def defined_functions(source: str) -> list[str]:
    try:
        return [n.name for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)]
    except SyntaxError:
        return re.findall(r"^def (\w+)\(", source, flags=re.M)


def upsert_function(source: str, code: str) -> str:
    """Put the functions in `code` into the module source, replacing any with the same name."""
    try:
        new = [n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)]
    except SyntaxError:
        return source
    names = {n.name for n in new}
    lines = source.splitlines()
    try:
        old = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in names]
    except SyntaxError:
        old = []
    for n in sorted(old, key=lambda n: n.lineno, reverse=True):
        del lines[n.lineno - 1:n.end_lineno]
    kept = "\n".join(lines).strip()
    return (kept + "\n\n\n" if kept else "") + code.strip() + "\n"


def extract_block(text: str, lang: str) -> str | None:
    m = re.search(rf"```{lang}\s*\n(.*?)```", text, flags=re.S)
    return m.group(1) if m else None


# ---------------------------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------------------------

@dataclass
class Ledger:
    calls: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    seconds: float = 0.0

    @property
    def tokens(self) -> int:
        return self.tokens_in + self.tokens_out

    def add(self, t_in: int, t_out: int, secs: float) -> None:
        self.calls += 1
        self.tokens_in += t_in
        self.tokens_out += t_out
        self.seconds += secs


PROFILES = {
    # Stand-in A: a mid-sized open-weight model with a small working window. It degrades as its
    # context fills and tends to wrap up early near its limit ("context anxiety").
    "A": dict(context_window=3000, p_good=0.82, degrade=1.20, p_fix=0.75, boost=0.30, p_edge=0.65,
              wrap_base=0.05, wrap_fill=0.60, p_excuse=0.6, p_keep_decision=0.55, p_misread=0.9),
    # Stand-in B: a stronger model with a large window. It barely degrades and rarely wraps up early.
    "B": dict(context_window=60000, p_good=0.78, degrade=0.05, p_fix=0.85, boost=0.10, p_edge=0.80,
              wrap_base=0.01, wrap_fill=0.05, p_excuse=0.3, p_keep_decision=0.8, p_misread=0.1),
}


def sim_seconds(t_in: int, t_out: int) -> float:
    """The stand-in's clock: two minutes of agent work per call (reading, running, writing),
    plus a per-token term. A modelling choice, not a measurement: replace it with wall time
    when you run a hosted model."""
    return 120 + 0.05 * t_in + 0.5 * t_out


class ScriptedModel:
    """A deterministic stand-in that answers the harness's prompts in the requested formats.

    It reads the ROLE line and the sections of the prompt, and draws its behaviour from a
    seeded random generator: the same (profile, seed, trial, prompt position) gives the same
    answer on every machine."""

    scripted = True

    def __init__(self, profile: str = "A", seed: int = 404, trial: int = 0):
        self.profile = profile
        self.p = PROFILES[profile]
        self.name = f"stand-in-{profile}"
        self.context_window = self.p["context_window"]
        self.seed, self.trial = seed, trial
        self.ledger = Ledger()
        self.n = 0

    def _rng(self, *key) -> random.Random:
        return random.Random("|".join(map(str, (self.profile, self.seed, self.trial, *key))))

    def complete(self, role: str, prompt: str, key: str = "") -> str:
        self.n += 1
        fill = min(1.0, tokens(prompt) / self.context_window)
        rng = self._rng(role, key or self.n)
        out = getattr(self, "_" + role)(prompt, rng, fill)
        t_in, t_out = tokens(prompt), tokens(out)
        self.ledger.add(t_in, t_out, sim_seconds(t_in, t_out))
        return out

    # roles -----------------------------------------------------------------------------------
    def _planner(self, prompt, rng, fill):
        fns = re.findall(r"^### (\w+)", prompt, flags=re.M)
        checks, k = [], 0
        for fn in fns:
            f = _fn(fn)
            for a in f["examples"]:
                k += 1
                checks.append({"id": f"C{k:02d}", "fn": fn, "args": a, "expect": expected(fn, a),
                               "why": "example in the specification"})
            for e in f["edges"]:
                if rng.random() < self.p["p_edge"]:
                    k += 1
                    checks.append({"id": f"C{k:02d}", "fn": fn, "args": e["args"],
                                   "expect": expected(fn, e["args"]), "why": e["note"]})
        plan = "\n".join(f"{i}. {fn}" for i, fn in enumerate(fns, 1))
        return f"Plan: one function at a time, in this order.\n{plan}\n\n```json\n{json.dumps(checks, ensure_ascii=False)}\n```"

    def _generator(self, prompt, rng, fill):
        m = re.search(r"^## Function to write: (\w+)", prompt, flags=re.M)
        fb = prompt.split("## Feedback from the evaluator", 1)
        fb_fn = re.search(r"^FAIL \S+ (\w+)\(", fb[1], flags=re.M) if len(fb) > 1 else None
        if m:
            fn = m.group(1)
        elif fb_fn:  # no criteria, but the evaluator sent a failure back: fix that function
            fn = fb_fn.group(1)
        else:  # no criteria: the model picks the next function of the specification itself
            spec_fns = re.findall(r"^### (\w+)", prompt, flags=re.M)
            code_part = prompt.split("## Code so far", 1)[-1]
            have = set(re.findall(r"^def (\w+)\(", code_part, flags=re.M))
            todo = [f for f in spec_fns if f not in have]
            if not todo:
                return "All functions are implemented and tested.\nSTATUS: done"
            fn = todo[0]
        f = _fn(fn)
        fixing = re.search(rf"^FAIL .*\b{fn}\b", prompt, flags=re.M) is not None
        p = self.p["p_fix"] if fixing else self.p["p_good"]
        p -= self.p["degrade"] * fill
        if f["lesson"] in prompt:
            p += self.p["boost"]
        code = f["good"] if rng.random() < p else f["bug"]
        out = f"Here is `{fn}`.\n\n```python\n{code}```\n"
        if "STATUS:" in prompt:  # the prompt asks the model to decide whether the work is done
            n_done = len(re.findall(r"^def \w+\(", prompt.split("## Code so far", 1)[-1], flags=re.M)) + 1
            n_all = len(re.findall(r"^### (\w+)", prompt, flags=re.M))
            if n_done >= n_all:
                out += "All functions are implemented and the tests pass.\nSTATUS: done"
            elif n_done >= 3 and rng.random() < self.p["wrap_base"] + self.p["wrap_fill"] * fill:
                out += "The core of the service is in place and works well; the remaining parts are minor.\nSTATUS: done"
            else:
                out += "STATUS: continue"
        return out

    def _evaluator(self, prompt, rng, fill):
        ids = re.findall(r"^- (C\d+) FAIL", prompt, flags=re.M)
        rubric = prompt.split("## Rubric", 1)[-1].split("## Findings", 1)[0].lower()
        lenient = re.search(r"may (still )?pass|is acceptable|can pass|may be accepted", rubric) is not None
        excused = [i for i in ids if lenient and rng.random() < self.p["p_excuse"]]
        verdict = "PASS" if len(excused) == len(ids) else "FAIL"
        notes = {i: "edge case, minor: acceptable for a first release" for i in excused}
        return f"```json\n{json.dumps({'verdict': verdict, 'excused': excused, 'notes': notes})}\n```"

    def _summariser(self, prompt, rng, fill):
        keep = []
        for line in prompt.splitlines():
            if line.startswith("DECISION:") and rng.random() < self.p["p_keep_decision"]:
                keep.append(line)
            elif line.startswith("DONE:"):
                keep.append(line)
        done = [l for l in keep if l.startswith("DONE:")]
        dec = [l for l in keep if l.startswith("DECISION:")]
        return ("Summary of the work so far.\n" + (f"{len(done)} functions done: "
                + ", ".join(l.split()[1] for l in done) + ".\n" if done else "") + "\n".join(dec))

    def _researcher(self, prompt, rng, fill):
        return "researcher prompts are answered by provenance.ScriptedResearcher"


class HostedModel:
    """An OpenAI-compatible chat endpoint (OpenRouter by default) with a free model."""

    scripted = False

    def __init__(self, model: str | None = None, base_url: str | None = None, key: str | None = None):
        self.name = model or os.environ.get("HE_MODEL", "google/gemma-4-31b-it:free")
        self.base = (base_url or os.environ.get("HE_BASE_URL", "https://openrouter.ai/api/v1")).rstrip("/")
        self.key = key or os.environ.get("OPENROUTER_API_KEY") or os.environ.get("HE_API_KEY", "")
        self.context_window = int(os.environ.get("HE_CONTEXT", "262144"))
        self.ledger = Ledger()

    SYSTEM = {
        "planner": "You are the planner of a build harness. List one function per step and write completion "
                   "criteria as a JSON array of checks {id, fn, args, expect, why} in a ```json block.",
        "generator": "You are the generator of a build harness. Reply with exactly one Python function in a "
                     "```python block. If the prompt asks for STATUS, end with 'STATUS: continue' or 'STATUS: done'.",
        "evaluator": "You are a sceptical evaluator. Reply with a ```json block {verdict, excused, notes}.",
        "summariser": "Summarise the work so far for the same agent to continue. Keep every DECISION line.",
        "researcher": "You are a provenance researcher. Use the tools; report events as 'year|kind|party' lines.",
    }

    def complete(self, role: str, prompt: str, key: str = "") -> str:
        body = {"model": self.name, "messages": [{"role": "system", "content": self.SYSTEM.get(role, "")},
                                                 {"role": "user", "content": prompt}], "temperature": 0.2}
        req = urllib.request.Request(self.base + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {self.key}",
                                              "Content-Type": "application/json"})
        t0 = time.time()
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 502, 503) and attempt < 4:
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
        text = data["choices"][0]["message"]["content"] or ""
        u = data.get("usage") or {}
        self.ledger.add(u.get("prompt_tokens", tokens(prompt)), u.get("completion_tokens", tokens(text)),
                        time.time() - t0)
        return text


def get_model(profile: str = "A", trial: int = 0, seed: int = 404):
    """HE_PROVIDER=openrouter (with OPENROUTER_API_KEY) gives a hosted free model; otherwise the
    scripted stand-in with the given profile. Profile B's hosted counterpart is HE_MODEL_B."""
    if hosted():
        name = os.environ.get("HE_MODEL_B") if profile == "B" else None
        return HostedModel(model=name)
    if os.environ.get("HE_PROVIDER", "scripted") != "scripted":
        print("HE_PROVIDER is set but no key was found: using the scripted stand-in")
    return ScriptedModel(profile, seed=seed, trial=trial)


# ---------------------------------------------------------------------------------------------
# The harness
# ---------------------------------------------------------------------------------------------

COMPONENTS = ("criteria", "evaluator", "reset", "memory")


@dataclass
class RunResult:
    task: str
    variant: str
    model: str
    trial: int
    accepted: bool
    passed: int
    of: int
    written: int
    claimed_done: bool
    stopped_early: bool
    calls: int
    tokens: int
    seconds: float
    run_dir: str = ""
    checks: int = 0
    trace: list = field(default_factory=list, repr=False)

    def row(self) -> dict:
        d = asdict(self)
        d.pop("trace")
        return d


def variant_name(components) -> str:
    comps = set(components)
    if not comps:
        return "single"
    if comps == set(COMPONENTS):
        return "full"
    missing = [c for c in COMPONENTS if c not in comps]
    if len(missing) == 1:
        return "no-" + missing[0]
    return "+".join(c for c in COMPONENTS if c in comps)


def memory_notes() -> str:
    return (DATA / "memory" / "lessons.md").read_text(encoding="utf-8")


def planner_prompt(fns):
    return ("ROLE: planner\nBefore any code is written, list the functions in build order and write the completion "
            "criteria: checks with arguments and the expected result, covering the examples and every 'Must also'.\n\n"
            "## Specification\n" + spec_text(fns))


def generator_prompt(fns, fn=None, checks=None, code="", feedback="", history="", handoff="", notes="",
                     ask_status=False):
    parts = ["ROLE: generator"]
    if notes:
        parts.append("## Memory notes from earlier runs\n" + notes)
    if handoff:
        parts.append("## Hand-off from the previous session\n" + handoff)
    if fn:
        parts.append(f"## Function to write: {fn}")
        parts.append("## Specification\n" + spec_text([fn]))
        if checks:
            parts.append("## Completion criteria for this function\n" + "\n".join(
                f"- {c['id']}: {c['fn']}({show_args(c['args'])}) == {json.dumps(c['expect'], ensure_ascii=False)}"
                for c in checks))
    else:
        parts.append("## Specification\n" + spec_text(fns))
        parts.append("Write the next function the specification needs.")
    if history:
        parts.append("## History\n" + history)
    parts.append("## Code so far\n```python\n" + code + "```")
    if feedback:
        parts.append("## Feedback from the evaluator\n" + feedback)
    if ask_status:
        parts.append("When you reply, say whether the whole specification is done: STATUS: continue or STATUS: done.")
    return "\n\n".join(parts)


def format_findings(findings) -> str:
    return "\n".join(f"FAIL {f['check']} {f['fn']}({show_args(f['args'])}): expected "
                     f"{json.dumps(f['expected'], ensure_ascii=False)}, got "
                     f"{json.dumps(f['got'], ensure_ascii=False) if f['error'] is None else f['error']}"
                     for f in findings)


LENIENT_RUBRIC = ("Grade the build against the completion criteria. The core behaviour matters most. Minor issues, "
                  "such as an edge case a reader rarely meets, may pass if the core works.")


def evaluator_prompt(rubric: str, findings: list[dict], fns: list[str]) -> str:
    """The evaluator role's prompt: the rubric, then every failed check of the run."""
    lines = [f"- {f['check']} FAIL {f['fn']}({show_args(f['args'])}): expected "
             f"{json.dumps(f['expected'], ensure_ascii=False)}, got "
             f"{json.dumps(f['got'], ensure_ascii=False) if f['error'] is None else f['error']}" for f in findings]
    return ("ROLE: evaluator\nReply with a json block {verdict: PASS or FAIL, excused: [check ids], notes}.\n\n"
            "## Functions\n" + ", ".join(fns) + "\n\n## Rubric\n" + rubric + "\n\n## Findings\n"
            + ("\n".join(lines) or "none"))


def visible_checks(fns) -> list[dict]:
    """The checks an evaluator can derive from the specification's examples alone."""
    out, k = [], 0
    for fn in fns:
        for a in _fn(fn)["examples"]:
            k += 1
            out.append({"id": f"V{k:02d}", "fn": fn, "args": a, "expect": expected(fn, a), "why": "example"})
    return out


def run_harness(t: dict, model, components=COMPONENTS, run_dir: Path | None = None, max_fix: int = 2,
                trial: int = 0) -> RunResult:
    """Build task `t` with the given components switched on. Writes a run directory:

    plan.md and criteria.json (criteria), handoff/NN.md (reset), verdicts/NN.json (evaluator),
    service.py (the artefact), trace.jsonl (every model call), score.json (hidden tests)."""
    comps = set(components)
    fns = t["functions"]
    isolate = not getattr(model, "scripted", False)
    rd = Path(run_dir) if run_dir else None
    if rd:
        if rd.exists():
            shutil.rmtree(rd)
        rd.mkdir(parents=True)
    led0 = copy.copy(model.ledger)
    trace = []

    def call(role, prompt, key, **info):
        before = copy.copy(model.ledger)
        reply = model.complete(role, prompt, key=key)
        ev = {"step": len(trace) + 1, "role": role, **info,
              "tokens_in": model.ledger.tokens_in - before.tokens_in,
              "tokens_out": model.ledger.tokens_out - before.tokens_out,
              "seconds": round(model.ledger.seconds - before.seconds, 1),
              "reply": reply[-160:]}
        trace.append(ev)
        return reply

    notes = memory_notes() if "memory" in comps else ""
    checks = []
    if "criteria" in comps:
        reply = call("planner", planner_prompt(fns), f"{t['id']}|plan")
        checks = json.loads(extract_block(reply, "json") or "[]")
        if rd:
            (rd / "plan.md").write_text(reply.split("```")[0].strip() + "\n", encoding="utf-8", newline="\n")
            write_json(rd / "criteria.json", checks)
    elif "evaluator" in comps:
        checks = visible_checks(fns)

    code, history, handoff = "", [], ""
    claimed_done, stopped_early = False, False
    ask_status = "criteria" not in comps
    i = 0
    while i < len(fns):
        fn = fns[i] if "criteria" in comps else None
        feedback = ""
        for attempt in range(1 + max_fix):
            fn_checks = [c for c in checks if c["fn"] == fn] if fn else []
            prompt = generator_prompt(
                fns, fn=fn, checks=fn_checks, code=code, feedback=feedback,
                history="" if "reset" in comps else "\n".join(history),
                handoff=handoff if "reset" in comps else "", notes=notes, ask_status=ask_status)
            reply = call("generator", prompt, f"{t['id']}|{i}|{attempt}", fn=fn or f"next#{i + 1}", attempt=attempt)
            block = extract_block(reply, "python")
            if block:
                code = upsert_function(code, block)
                written = re.findall(r"^def (\w+)\(", block, flags=re.M)
                trace[-1]["fn"] = written[0] if written else trace[-1]["fn"]
            history.append(f"### step {len(trace)}\n{reply}\n{feedback}")
            current = trace[-1]["fn"]
            if "evaluator" not in comps or not block:
                break
            findings = run_checks(code, [c for c in checks if c["fn"] == current], isolate)
            if rd:
                write_json(rd / "verdicts" / f"{len(trace):02d}.json",
                           {"fn": current, "verdict": "FAIL" if findings else "PASS", "findings": findings})
            trace[-1]["verdict"] = "FAIL" if findings else "PASS"
            if not findings:
                break
            feedback = format_findings(findings)
        if ask_status and "STATUS: done" in reply:
            claimed_done = True
            missing = [f for f in fns if f not in defined_functions(code)]
            stopped_early = bool(missing)
            break
        if "reset" in comps:
            done = defined_functions(code)
            handoff = (f"Task {t['id']}: {len(done)} of {len(fns)} functions written: {', '.join(done)}.\n"
                       f"Still to write: {', '.join(f for f in fns if f not in done) or 'none'}.\n"
                       f"Last evaluator result: {trace[-1].get('verdict', 'none')}.")
            if rd:
                (rd / "handoff").mkdir(exist_ok=True)
                (rd / "handoff" / f"{i + 1:02d}.md").write_text(handoff + "\n", encoding="utf-8", newline="\n")
        i += 1
        if not ask_status:
            continue
        if all(f in defined_functions(code) for f in fns):
            break

    sc = score(code, fns, isolate)
    used = Ledger(model.ledger.calls - led0.calls, model.ledger.tokens_in - led0.tokens_in,
                  model.ledger.tokens_out - led0.tokens_out, model.ledger.seconds - led0.seconds)
    res = RunResult(task=t["id"], variant=variant_name(comps), model=model.name, trial=trial,
                    accepted=sc["accepted"], passed=sc["passed"], of=sc["of"],
                    written=len([f for f in fns if f in defined_functions(code)]),
                    claimed_done=claimed_done, stopped_early=stopped_early, calls=used.calls,
                    tokens=used.tokens, seconds=round(used.seconds, 1), run_dir=str(rd or ""),
                    checks=len(checks), trace=trace)
    if rd:
        (rd / "service.py").write_text(code, encoding="utf-8", newline="\n")
        with open(rd / "trace.jsonl", "w", encoding="utf-8", newline="\n") as fh:
            for ev in trace:
                fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
        write_json(rd / "score.json", {**sc, **res.row()})
    return res


def run_matrix(variants: dict, task_list: list[dict], trials: int, profile: str = "A", seed: int = 404,
               out: Path | None = None) -> list[dict]:
    """Every variant on every task for `trials` trials, each trial with its own model seed.
    variants: {name: components}. Returns one row per run."""
    rows = []
    for name, comps in variants.items():
        for t in task_list:
            for k in range(trials):
                m = get_model(profile, trial=k, seed=seed)
                r = run_harness(t, m, comps, run_dir=(out / name / t["id"] / f"trial{k}") if out else None, trial=k)
                row = r.row()
                row["variant"] = name
                rows.append(row)
    return rows


def minutes(seconds: float) -> float:
    return round(seconds / 60, 1)


def run_coro(coro):
    """Run a coroutine to completion from a script or from a notebook (which already has an event loop)."""
    import asyncio
    import threading

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    box = {}

    def target():
        try:
            box["r"] = asyncio.run(coro)
        except BaseException as exc:  # handed back to the caller's thread
            box["e"] = exc

    t = threading.Thread(target=target)
    t.start()
    t.join()
    if "e" in box:
        raise box["e"]
    return box.get("r")


# ------------------------------------------------------------------------------------------- Day 4: statistics
def pass_hat_k(accepted_by_task: dict, k: int) -> float:
    """Chance that k trials of a task are all accepted, averaged over tasks (tau-bench's pass^k).
    accepted_by_task: {task: [bool, ...]} with n >= k trials each; unbiased estimate C(c, k) / C(n, k)."""
    return sum(math.comb(sum(v), k) / math.comb(len(v), k) for v in accepted_by_task.values()) / len(accepted_by_task)


def pass_at_k(accepted_by_task: dict, k: int) -> float:
    """Chance that at least one of k trials is accepted, averaged over tasks (pass@k, Chen et al. 2021):
    1 - C(n - c, k) / C(n, k)."""
    return sum(1 - math.comb(len(v) - sum(v), k) / math.comb(len(v), k)
               for v in accepted_by_task.values()) / len(accepted_by_task)


def bootstrap_diff(df, a: str, b: str, col: str = "variant", metric: str = "accepted", by: str = "task",
                   n: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    """Difference of means b - a, with a 95% interval from resampling whole tasks (cluster bootstrap).
    Each task's trials stay together, because trials of one task are not independent."""
    rng = random.Random(seed)
    per = df.groupby([by, col])[metric].mean().unstack()
    per = per[[a, b]].dropna()
    d = (per[b] - per[a]).tolist()
    est = sum(d) / len(d)
    boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(n))
    return round(est, 3), round(boots[int(0.025 * n)], 3), round(boots[int(0.975 * n) - 1], 3)
