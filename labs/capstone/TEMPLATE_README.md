# (Your harness's name) · a harness for (the task)

One paragraph: the task from the case, the model, and the decision this repository supports.

## Rerun it

```bash
uv sync
uv run python run_ablation.py --trials 3 --seed 404   # writes results/ablation.csv and the table below
uv run pytest tests/                                   # memory and durability tests
```

## The harness

| Component | What it does | The assumption about the model it encodes |
|---|---|---|
| criteria | | |
| evaluator | | |
| reset | | |
| memory | | |
| (yours) | | |

Where the files are: `runs/<variant>/<task>/trial<k>/` (plan, hand-offs, verdicts, artefact, score), `logs/`
(event logs), `transcripts/` (coding-agent transcripts).

## Results

Model: (name and date). Tasks: (list). Trials: (k). Seed: (n). Calls used: (n) of (budget).

| Variant | Acceptance | pass^k | Change when removed (95% interval over tasks) | Tokens per accepted | Minutes per accepted |
|---|---|---|---|---|---|
| full | | | | | |
| no-... | | | | | |

## Memory and durability

- Personal data planted in session (n): (refused at write / expired after session (m)); test: `tests/...`
- Two forced failures and one approval pause: (event numbers), no lost work, no duplicated writes; test: `tests/...`

## Decisions

| Component | Keep, simplify or remove | The number behind it |
|---|---|---|

Not measured: (claims you make that no run tests).

## Where people must still review

(The approval pause, and any other point where a person checks the harness's work, with the reason.)

## Retest notes

(Dated notes: model, matrix, result with interval, decision, condition to revisit.)
