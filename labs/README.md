# Harness Engineering for Long-Running and Multi-Agent Systems: labs

Hands-on notebooks for the SDAIA Academy course **AE-404 Harness Engineering for Long-Running and Multi-Agent Systems**. Every lab works on **Nassakh** (نَسّاخ), the build harness of the Digitisation Unit of **Al-Warraq National Library**, a fictional library whose agents build small catalogue services from specifications checked by hidden acceptance tests. Each lab starts from a supplied reference state, so none depends on another.

## Quick start

**Google Colab.** Open a notebook from the [course page](https://sdaiaacademy.github.io/ae-404/). Its first cell clones this repository; the labs need nothing beyond what Colab already has.

**Local.**

```bash
git clone https://github.com/SDAIAAcademy/ae-404
cd harness-engineering/labs
uv sync                               # creates .venv from pyproject.toml; uv.lock pins every version
uv run python prepare_data.py --check # rebuilds the specifications and hidden tests and checks every planted bug
uv run jupyter lab
```

On Windows, if an import fails with "The filename or extension is too long", set `UV_PROJECT_ENVIRONMENT` to a short folder (for example one at the root of a drive) before `uv sync`.

## Models

| Setting (`.env`) | Default | Notes |
|---|---|---|
| `HE_PROVIDER` | not set: the scripted stand-in | `openrouter` sends the role prompts to a free hosted model |
| `OPENROUTER_API_KEY` | | a free key from <https://openrouter.ai/keys> |
| `HE_MODEL` | `google/gemma-4-31b-it:free` | any free model from <https://openrouter.ai/models?max_price=0&supported_parameters=tools> |
| `HE_MODEL_B` | `nvidia/nemotron-3-ultra-550b-a55b:free` | the second model of Lab 4.3 and the capstone follow-up |
| `HE_QUICK` | `0` | `1` shrinks trials and task lists to save calls |

**Which labs call a model.** Six labs send prompts to the model and run on either path. The calls are what one run of
the solution made against a test endpoint that never failed a check; a weaker model needs more fix rounds.

| Lab | Calls with a hosted model | What the model does |
|---|---|---|
| 1.1 | about 50, and 36 more for the stretch | writes B1 in a single loop, four times |
| 1.2 | about 40 | plans, then writes B1 under criteria, three times |
| 1.3 | 10 | grades five runs under two rubrics |
| 2.1 | 1, and 1 more for the stretch | summarises one long history |
| 4.1 | about 110 | runs a slice of the ablation matrix |
| 4.3 | about 170, and 30 more for the stretch | runs a cut-down retest on two models (two tasks, two trials) |

A free key's daily allowance is smaller than several of these: check the [limits page](https://openrouter.ai/docs/api/reference/limits)
and the call budget the trainer set before running a lab on a hosted model. The provenance labs (2.2, 3.1, 3.2) use
the scripted researcher of `provenance.py` on both paths: it takes each source's events from the archive's structured
claims, and no model reads the prose. The other seven labs (1.4, 2.3, 2.4, 3.3, 3.4, 4.2, 4.4) are plain code on
supplied data or SQLite.

With a hosted model, a check on what the model did (written `N.check(..., model=True)`) prints an ℹ️ line and does
not stop the notebook: a real model need not stop early where the stand-in does. Checks on your own code still raise.

**The stand-in.** Without a key, `nassakh.ScriptedModel` answers every prompt the harness sends (planner, generator, evaluator, summariser, researcher) in the formats a hosted model is asked for, from a fixed seed. Its behaviour is set by the two profiles in `nassakh.PROFILES`: **A**, a weaker model with a 3,000-token window that degrades and tends to stop early as its context fills, and **B**, a stronger model with a large window. The harness, the run directories, the checks and the hidden tests are real code; the stand-in's choices are scripted. Its clock (`nassakh.sim_seconds`) is a modelling choice: two minutes of agent work per call plus a per-token term. Free hosted models change often; check that the default still exists before a cohort.

Code that a hosted model writes is run in a separate Python process with a timeout (`nassakh.execute` does this by itself whenever a hosted model is in use); a container is the production version of that sandbox.

## Notebooks

| Day | Session | Notebook |
|---|---|---|
| 1 | Where long runs fail | [`D1_1_premature_wrapup.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D1_1_premature_wrapup.ipynb) |
| 1 | Planner, generator and evaluator | [`D1_2_planner_criteria.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D1_2_planner_criteria.ipynb) |
| 1 | Evaluators that hold the line | [`D1_3_lenient_evaluator.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D1_3_lenient_evaluator.ipynb) |
| 1 | What an accepted task costs | [`D1_4_cost_per_accepted.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D1_4_cost_per_accepted.ipynb) |
| 2 | Context as a budget | [`D2_1_compaction_vs_reset.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D2_1_compaction_vs_reset.ipynb) |
| 2 | Subagents for isolation | [`D2_2_summary_vs_transcript.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D2_2_summary_vs_transcript.ipynb) |
| 2 | Write, consolidate, retrieve, forget | [`D2_3_dated_notes.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D2_3_dated_notes.ipynb) |
| 2 | When memory goes wrong | [`D2_4_two_writers.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D2_4_two_writers.ipynb) |
| 3 | Steer, queue and notify | [`D3_1_steer_subagents.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D3_1_steer_subagents.ipynb) |
| 3 | Topologies and their costs | [`D3_2_topologies.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D3_2_topologies.ipynb) |
| 3 | Log, harness and sandbox apart | [`D3_3_resume_from_log.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D3_3_resume_from_log.ipynb) |
| 3 | Tools that are safe to retry | [`D3_4_idempotency_keys.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D3_4_idempotency_keys.ipynb) |
| 4 | Ablation with the model held fixed | [`D4_1_ablation_matrix.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D4_1_ablation_matrix.ipynb) |
| 4 | Repeated trials and intervals | [`D4_2_trials_intervals.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D4_2_trials_intervals.ipynb) |
| 4 | Retesting after a model change | [`D4_3_second_model.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D4_3_second_model.ipynb) |
| 4 | Harness design review | [`D4_4_design_review.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-404/blob/main/labs/D4_4_design_review.ipynb) |

Exercises are marked **✏️ Exercise** and raise `NotImplementedError` until you fill them in; the cell after each one supplies a reference result, so the rest of the notebook still runs. Complete versions are in `solutions/`. Cells marked **✱ Stretch** are optional. Labs write their run outputs under `artifacts/`, which git ignores.

The notebooks are generated from the percent-format sources in `_src/` by `_tools/py2nb.py` (`uv run python _tools/py2nb.py`), which also writes `solutions/`. Edit the sources, not the notebooks. Each source carries a PEP 723 header, so `uv run _src/<lab>.py` runs the solution as a script.

## The case study data

Synthetic and deterministic; no real personal data. `prepare_data.py` writes everything under `data/` with fixed seeds.

| Data | File | Used in |
|---|---|---|
| Eight specifications with bilingual metadata | `catalogue_specs.py`, rendered to `data/specs/` | every lab |
| Hidden acceptance tests (127 cases) | `data/hidden_tests.json` | scoring; never in a prompt |
| Tasks: B1 (twelve functions) and the suite T01 to T12 | `data/tasks.json` | Days 1 and 4 |
| Lesson notes from earlier runs | `data/memory/lessons.md` | the `memory` component |
| A criteria file, five graded runs, 72 run logs | `data/runs/`, `data/logs/day1_runs.jsonl` | Labs 1.2 to 1.4 |
| A long session log with ten decisions | `data/sessions/` | Lab 2.1 |
| Provenance archive: four manuscripts, thirteen sources, one forged | `data/provenance/archive.json` | Labs 2.2, 3.1, 3.2 |
| Five scripted past sessions, nine probes, a store for two writers | `data/memory/` | Labs 2.3, 2.4 |
| Ablation pilot and the unit's 300-run ablation on stand-in A | `data/ablation/` | Labs 4.1, 4.2 |
| A peer's design record and its measurements | `data/design/` | Lab 4.4 |
| Reference results (the safety nets) | `data/reference/` | every lab |

## Helpers: `nassakh.py`

| Helper | What it does |
|---|---|
| `task(id)`, `tasks(suite)`, `spec_text(functions)` | tasks and the specification the agent sees |
| `get_model(profile, trial)` | the stand-in (profile A or B) or, with a key, a hosted free model |
| `hosted()`, `check(cond, what, model=False)` | whether a hosted model is in use; a self-check line, which only reports when `model=True` and a hosted model is in use |
| `run_harness(task, model, components, run_dir)` | the reference harness; components `criteria`, `evaluator`, `reset`, `memory` |
| `planner_prompt`, `generator_prompt`, `evaluator_prompt` | the role prompts |
| `run_checks(code, checks)`, `score(code, functions)` | completion criteria and hidden tests |
| `extract_block`, `upsert_function`, `defined_functions` | reading a reply and editing the artefact |
| `run_matrix(variants, tasks, trials)` | every variant on every task, one model seed per trial |
| `pass_hat_k`, `pass_at_k`, `bootstrap_diff` | success in every and in any of k trials; a difference with an interval over tasks |
| `run_coro(coro)` | runs an asyncio coroutine from a script or a notebook |

Two more modules: `provenance.py` (the researcher subagent, synchronous and asynchronous, the collector and the
pipeline stages of Days 2 and 3) and `durable.py` (the durable publishing session of Lab 3.3: the SQLite event log,
the harness as its own process, the idempotent catalogue tools and the fault injection; `uv run durable.py --help`).

The capstone brief and the README template are in [`capstone/`](capstone/README.md).

Planted problems and the expected numbers of every solution run are in `solutions/answer_key.md`, for the trainer.
