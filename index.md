---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/index.html"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

هندسة الأُطر للأنظمة الوكيلة طويلة التشغيل ومتعددة الوكلاء

AI Engineering Track · 4 teaching days + capstone day · 26 hours · Level 400

Separate the roles of a long-running agent, give it memory that forgets, steer its subagents, make its sessions survive crashes, and keep only the harness parts that measurably pay

Participants design and measure harnesses for agents that run for an hour or more, hand work between roles and keep memory across sessions. For a fictional national library's digitisation unit, whose agents build small catalogue services from specifications checked by hidden acceptance tests, they separate planner, generator and evaluator roles, design memory that writes, consolidates, retrieves and forgets, steer asynchronous subagents, and make sessions survive crashes and approval pauses. On scaled-down tasks they hold the model fixed and remove harness components one at a time to find which still pay.

**Who it is for:** Specialists. Engineers who have completed the level 300 core or can show equivalent work: a production AI system they built, operated and can defend.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**Al-Warraq National Library, Digitisation Unit.** A fictional national library whose Digitisation Unit runs Nassakh (نَسّاخ), a harness that builds small catalogue services from eight bilingual specifications, scored by hidden acceptance tests. All data is synthetic and generated with fixed seeds: specifications, tasks, past sessions with planted personal data, a provenance archive with a forged source, durable sessions and supplied run logs and results.

## The course

### Day 1: Long runs and role separation

Slides: https://sdaiaacademy.github.io/ae-404/slides/day1.md

- **Session 1: Where long runs fail**
  - Read a run directory and its trace
  - Mark the turn where an agent wrapped up early
  - Compare an agent's claim with a hidden-test score
  - [Lab 1.1: Run the single-agent loop and mark wrap-up (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D1_1_premature_wrapup.ipynb)
- **Session 2: Planner, generator and evaluator**
  - Write completion criteria before any code
  - Exchange work between roles through files
  - Stop a run on criteria, not on the model's word
  - [Lab 1.2: Add a planner and a stop rule on criteria (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D1_2_planner_criteria.ipynb)
- **Session 3: Evaluators that hold the line**
  - Spot a verdict that excuses its own findings
  - Confirm a finding with hidden tests
  - Write a rubric with hard thresholds
  - [Lab 1.3: Find the bugs a rubric excused (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D1_3_lenient_evaluator.ipynb)
- **Session 4: What an accepted task costs**
  - Compute cost and time per accepted task
  - Compare designs per attempt and per acceptance
  - Say on which tasks a separate evaluator pays
  - [Lab 1.4: Price an accepted task (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D1_4_cost_per_accepted.ipynb)

### Day 2: Context and memory across sessions

Slides: https://sdaiaacademy.github.io/ae-404/slides/day2.md

- **Session 1: Context as a budget**
  - Measure a history against the context window
  - Write a hand-off file from the log in code
  - Choose compaction or reset for a given model
  - [Lab 2.1: Compaction or reset with a hand-off (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D2_1_compaction_vs_reset.ipynb)
- **Session 2: Subagents for isolation**
  - Measure orchestrator context per step
  - Write what a subagent's summary must carry
  - Check that a summary lost nothing the answer needs
  - [Lab 2.2: Summaries, not transcripts (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D2_2_summary_vs_transcript.ipynb)
- **Session 3: Write, consolidate, retrieve, forget**
  - Write dated notes with a kind and an expiry
  - Consolidate so the newest note wins
  - Test fact survival over scripted sessions
  - [Lab 2.3: Dated notes over five sessions (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D2_3_dated_notes.ipynb)
- **Session 4: When memory goes wrong**
  - Reproduce a lost update between two writers
  - Write per-writer append logs and a merge
  - Surface a conflict instead of hiding it
  - [Lab 2.4: Two writers, one store (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D2_4_two_writers.ipynb)

### Day 3: Asynchronous, multi-agent and durable

Slides: https://sdaiaacademy.github.io/ae-404/slides/day3.md

- **Session 1: Steer, queue and notify**
  - Run subagents in parallel and show the overlap
  - Send a steering message to a running subagent
  - Receive summaries as notifications
  - [Lab 3.1: Steer four parallel subagents (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D3_1_steer_subagents.ipynb)
- **Session 2: Topologies and their costs**
  - Build a three-stage pipeline
  - Measure coordination cost across topologies
  - Trace an error that cascades down a pipeline
  - [Lab 3.2: Orchestrator-worker or pipeline (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D3_2_topologies.ipynb)
- **Session 3: Log, harness and sandbox apart**
  - Rebuild a session's state from its event log
  - Resume a killed harness without lost work
  - Pause for a human before an irreversible action
  - [Lab 3.3: Kill the harness, resume from the log (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D3_3_resume_from_log.ipynb)
- **Session 4: Tools that are safe to retry**
  - Reproduce a duplicate write after a crash
  - Add idempotency keys to a write tool
  - Compensate an action that half succeeded
  - [Lab 3.4: Idempotency keys for the record writer (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D3_4_idempotency_keys.ipynb)

### Day 4: Measure the harness, then decide

Slides: https://sdaiaacademy.github.io/ae-404/slides/day4.md

- **Session 1: Ablation with the model held fixed**
  - Count the calls an ablation matrix needs
  - Choose variants, tasks and trials under a budget
  - Check a pilot's cost against a real slice
  - [Lab 4.1: An ablation matrix within budget (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D4_1_ablation_matrix.ipynb)
- **Session 2: Repeated trials and intervals**
  - Compute success in every trial and in any trial
  - Bootstrap an interval over tasks
  - Make a keep, simplify or remove call from intervals
  - [Lab 4.2: Trials, intervals and calls (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D4_2_trials_intervals.ipynb)
- **Session 3: Retesting after a model change**
  - Rerun two variants on a second model
  - Compare a component's effect across models
  - Write a retest note for the harness's changelog
  - [Lab 4.3: Rerun on a second model (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D4_3_second_model.ipynb)
- **Session 4: Harness design review**
  - Read a design record against measurements
  - Compare a single agent with subagents and a multi-agent design
  - Recommend keep, simplify or remove per component
  - [Lab 4.4: Review a design record (25 min)](https://sdaiaacademy.github.io/ae-404/labs/D4_4_design_review.ipynb)

### Capstone: Capstone project presentations

Slides: https://sdaiaacademy.github.io/ae-404/slides/capstone.md

## Capstone

A harness for a long-running build task from the case with an ablation of at least four variants over repeated trials, in a public repository whose README reports success, cost and time per accepted task, defended before a panel. The follow-up task repeats the ablation with a second model

**What you submit:** A link to a public GitHub repository with the harness, the run directories of at least three trials per variant, the ablation table with intervals, the design record and a README that reports success, cost and time per accepted task

**Rubric:**

- Harness and hand-offs: 20%
- Memory and durability tests: 20%
- Ablation and statistics: 30%
- Design record: 15%
- Reproducibility: 15%

## Outcomes

- **LO1** Implement planner, generator and evaluator roles that exchange work through files and stop on completion criteria agreed before work, given a build task from a synthetic specification, sized for an hour of agent time (Applied) Evidence: a run directory with plan, hand-offs, evaluator verdicts and an artefact scored by hidden tests
- **LO2** Design a memory layer that writes, consolidates, retrieves and forgets, guarding against stale notes and concurrent overwrites, given synthetic past sessions and two agents writing at once (Performance) Evidence: a design note and fact-survival and retrieval results over scripted sessions
- **LO3** Build an orchestrator that steers asynchronous subagents and receives summaries rather than transcripts, given a provenance research task split into four parallel subtasks (Performance) Evidence: traces showing parallel runs, a mid-run steering message and orchestrator context size per step
- **LO4** Build durable sessions with an event log kept apart from the harness, idempotent tools and a human approval pause before irreversible actions, given a fault-injection script that kills the harness at random points (Performance) Evidence: a log of two forced failures and one approval pause, each resumed with no lost work and no duplicated writes
- **LO5** Evaluate harness components by ablation with the model held fixed, reporting success over repeated trials, cost and time per accepted task, given a 12-task suite of scaled-down build tasks, a call budget and at least four variants (Performance) Evidence: an ablation table over at least three trials, with intervals and a keep, simplify or remove call per component
- **LO6** Review a harness design and decide between a single agent with subagents and a multi-agent design on measured coordination cost, given a peer's design record and both candidate designs for one task (Performance) Evidence: a written review with the measured comparison, defended live

## Tools

- **Language model access:** a hosted open-weight model on a call budget, a locally served open-weight model, any commercial API
- **Harness base:** a hand-written loop in Python, goose, OpenCode
- **Memory store:** Markdown files under version control, SQLite
- **Durable execution and event log:** an append-only log in SQLite, Temporal, LangGraph checkpoints
- **Traces:** OpenTelemetry with Langfuse, Arize Phoenix
- **Evaluation harness:** Inspect, pytest with outcome graders
- **Execution sandbox:** Docker or Podman containers, OpenSandbox

## Prerequisites

- AE-302 Agentic Systems Engineering: Loops, Context and Harnesses
- AE-303 Evaluation-Driven Development for Language Model Applications
- Has written an agent loop with tool calling without a framework
- Computes a bootstrap confidence interval
- Reads and writes Python tests

## Sources

### Long-running harnesses

- [Anthropic: Harness design for long-running application development (March 2026)](https://www.anthropic.com/engineering/harness-design-long-running-apps)
- [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- [Anthropic: Scaling Managed Agents, decoupling the brain from the hands (April 2026)](https://www.anthropic.com/engineering/managed-agents)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### Memory and multi-agent systems

- [Anthropic: How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Cognition: Don't Build Multi-Agents](https://cognition.ai/blog/dont-build-multi-agents)
- [Cemri et al.: Why Do Multi-Agent LLM Systems Fail? (arXiv 2503.13657)](https://arxiv.org/abs/2503.13657)
- [Packer et al.: MemGPT, Towards LLMs as Operating Systems (arXiv 2310.08560)](https://arxiv.org/abs/2310.08560)
- [Claude documentation: the memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

### Durable execution and idempotency

- [LangGraph documentation: persistence and checkpointers](https://docs.langchain.com/oss/python/langgraph/durable-execution)
- [Temporal documentation: workflows and event history](https://docs.temporal.io/workflows)
- [Stripe API reference: idempotent requests](https://docs.stripe.com/api/idempotent_requests)
- [OpenTelemetry: generative AI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

### Evaluation over trials

- [Yao et al.: tau-bench and the pass^k metric (arXiv 2406.12045)](https://arxiv.org/abs/2406.12045)
- [Chen et al.: Evaluating Large Language Models Trained on Code, pass@k (arXiv 2107.03374)](https://arxiv.org/abs/2107.03374)
- [UK AI Security Institute: Inspect](https://inspect.aisi.org.uk/)

### Models and limits

- [OpenRouter: API rate limits and free model variants](https://openrouter.ai/docs/api/reference/limits)
- [OpenRouter: free models with tool support](https://openrouter.ai/models?max_price=0&supported_parameters=tools)

### National references

- [Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Implementing Regulation of the Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf)
- [NDMO Data Classification Policy](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [SDAIA AI Ethics Principles](https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf)
- [SDAIA Generative AI Guidelines for Government](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)

---

SDAIA Academy · AI Engineering Track · Harness Engineering for Long-Running and Multi-Agent Systems

Course version 2027.1.0 · engine 1.0.0 · built 2026-12-09 · commit d34cd28
