<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · extra page Evaluations and Benchmarks · fetched 2026-11-19 -->

# Evaluations and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/perf-test.yml](.github/workflows/perf-test.yml)
- [hindsight-api-slim/tests/test_extraction_absent_dimensions.py](hindsight-api-slim/tests/test_extraction_absent_dimensions.py)
- [hindsight-api-slim/tests/test_fact_extraction_nullable_dimensions.py](hindsight-api-slim/tests/test_fact_extraction_nullable_dimensions.py)
- [hindsight-api-slim/tests/test_fact_extraction_occurred_schema.py](hindsight-api-slim/tests/test_fact_extraction_occurred_schema.py)
- [hindsight-api-slim/tests/test_observation_expansion_scoring.py](hindsight-api-slim/tests/test_observation_expansion_scoring.py)
- [hindsight-api-slim/tests/test_observation_expansion_single_fetch.py](hindsight-api-slim/tests/test_observation_expansion_single_fetch.py)
- [hindsight-dev/benchmarks/perf/README.md](hindsight-dev/benchmarks/perf/README.md)
- [hindsight-dev/benchmarks/perf/recall_perf.py](hindsight-dev/benchmarks/perf/recall_perf.py)
- [hindsight-dev/benchmarks/perf/system_perf.py](hindsight-dev/benchmarks/perf/system_perf.py)
- [hindsight-system-evals/README.md](hindsight-system-evals/README.md)
- [hindsight-system-evals/evals/conftest.py](hindsight-system-evals/evals/conftest.py)
- [hindsight-system-evals/fixtures/beir-scifact-bank.json](hindsight-system-evals/fixtures/beir-scifact-bank.json)
- [hindsight-system-evals/fixtures/beir-scifact-bank.zip](hindsight-system-evals/fixtures/beir-scifact-bank.zip)
- [hindsight-system-evals/fixtures/beir-scifact-slice.json](hindsight-system-evals/fixtures/beir-scifact-slice.json)
- [hindsight-system-evals/hindsight_system_evals/beir.py](hindsight-system-evals/hindsight_system_evals/beir.py)
- [hindsight-system-evals/hindsight_system_evals/retrieval.py](hindsight-system-evals/hindsight_system_evals/retrieval.py)
- [hindsight-system-evals/hindsight_system_evals/retrieval_metrics.py](hindsight-system-evals/hindsight_system_evals/retrieval_metrics.py)
- [hindsight-system-evals/hindsight_system_evals/server.py](hindsight-system-evals/hindsight_system_evals/server.py)
- [hindsight-system-evals/pyproject.toml](hindsight-system-evals/pyproject.toml)
- [hindsight-system-evals/uv.lock](hindsight-system-evals/uv.lock)
- [scripts/benchmarks/publish-locomo-results.sh](scripts/benchmarks/publish-locomo-results.sh)
- [scripts/benchmarks/publish-perf-results.sh](scripts/benchmarks/publish-perf-results.sh)

</details>



## Purpose and scope

This page documents two complementary validation tracks: `hindsight-system-evals` measures blackbox quality using a real Hindsight server and real model providers, while `hindsight-dev/benchmarks` measures performance using isolated benchmark suites. It also describes the `perf-test` GitHub Actions workflow, which runs performance tests and includes separate AMB and system-evaluation jobs. [hindsight-system-evals/README.md:1-25]() [hindsight-dev/benchmarks/perf/README.md:1-24]() [.github/workflows/perf-test.yml:1-197]()

Sources: `hindsight-system-evals/README.md:1-25`; `hindsight-dev/benchmarks/perf/README.md:1-24`; `.github/workflows/perf-test.yml:1-197`

## 1. `hindsight-system-evals`: quality evaluations

### Purpose and evaluation model

`hindsight-system-evals` runs blackbox quality checks against a real `hindsight-api` process and a real model provider. Tests use the published Python client rather than engine imports or direct SQL. This separates quality measurement from `hindsight-system-tests`, whose stubbed LLM calls make tests deterministic and suitable for runs without provider secrets. [hindsight-system-evals/README.md:1-25]()

| Dimension | `hindsight-system-tests` | `hindsight-system-evals` |
|---|---|---|
| Model | Stubbed LLM | Real provider |
| Secrets | Not required | Required; the README says these evals are not run on PRs |
| Assertion model | Exact equality | Judged outcomes reported as rates |
| Failure interpretation | Mechanism may be broken | Quality regression or sampling noise |

Because real model output can vary between runs, an individual failure is a signal to investigate or rerun, not by itself proof of a regression. [hindsight-system-evals/README.md:7-25]()

Sources: `hindsight-system-evals/README.md:1-25`

### Evaluation suites and data flow

One test file per operation resides under `evals/<operation>/test_<operation>.py`: `retain`, `recall`, `consolidation`, `reflect`, `refresh-pages`, and `misc/` for the coding-agents metric. Every case has a category, with test IDs formatted as `<category>/<case id>` (e.g., `test_retain[temporal/no-event-date]`). [hindsight-system-evals/README.md:27-34]()

| Operation | Category | Cases | What it checks |
|---|---|---|---|
| retain | selectivity | 3 | chatter stores nothing; plans survive among small talk; a fact said three times is stored once [hindsight-system-evals/README.md:50-50]() |
| retain | completeness | 2 | exact figures, never rounded; sensory and emotional detail kept [hindsight-system-evals/README.md:51-51]() |
| retain | attribution | 4 | "my roommate" becomes Tamsin; user's rules are `world`, agent's actions `experience`; speaker named in context/metadata is credited [hindsight-system-evals/README.md:52-52]() |
| retain | temporal | 4 | relative dates resolved; a year spans the year; open-ended and undated facts; no event date, no invented date [hindsight-system-evals/README.md:53-53]() |
| retain | language | 7 | German, Chinese, Spanish keep language and script; English, Italian, Japanese inputs retained 6x never switch [hindsight-system-evals/README.md:54-54]() |
| recall | semantic | 3 | a paraphrase; a query sharing no word with its memory; intent over a shared keyword [hindsight-system-evals/README.md:62-62]() |
| recall | currency | 2 | the newer of two conflicting memories ranks first [hindsight-system-evals/README.md:65-65]() |
| consolidation | merge | 3 | restatements update one observation; one fact told three ways in one batch is one observation [hindsight-system-evals/README.md:71-71]() |
| reflect | precision | 3 | answer differs from near-misses by one attribute: version, service name, number [hindsight-system-evals/README.md:80-80]() |
| refresh_pages | update | 4 | a later wave changes the answer: newer owner, departed on-call, renamed service [hindsight-system-evals/README.md:87-87]() |

Sources: `hindsight-system-evals/README.md:27-92`

### Server lifecycle and provider configuration

`hindsight_system_evals.server` manages the real server process used by these evaluations. `EvalServer` stores the server URL, log path, subprocess, pg0 instance name, and whether `stop()` should delete that instance. Its `stop()` method terminates the subprocess, waits for it, kills it if it remains alive, and then attempts database cleanup when the instance is owned by the evaluation run. [hindsight-system-evals/hindsight_system_evals/server.py:64-100]()

Each default server run receives a fresh pg0 instance name using the `hindsight-system-evals-` prefix. `pg0_instance()` reads `HINDSIGHT_EVAL_PG0_INSTANCE` each time it is called, allowing a caller to supply a named instance; otherwise it generates a fresh identifier. [hindsight-system-evals/hindsight_system_evals/server.py:32-58]()

`provider_environment()` selects settings from `HINDSIGHT_EVAL_*` first and then `HINDSIGHT_API_*`. It builds the child server environment explicitly rather than inheriting arbitrary parent-process variables. For Vertex AI, it passes the service-account key, project ID, and region when present; for other providers, it looks for an API key. Except for the `none` provider path, it raises an error when the provider, model, or required credentials are missing. [hindsight-system-evals/hindsight_system_evals/server.py:111-155]()

Sources: `hindsight-system-evals/hindsight_system_evals/server.py:32-155`; `hindsight-system-evals/README.md:1-5`

## 2. `hindsight-dev/benchmarks`: performance benchmarks

### Purpose and suite organization

The performance benchmark runner is a thin orchestrator over independent suites. `system_perf.py` reuses benchmark building blocks from `recall_perf.py`; the runner’s documented usage supports selecting a suite and a scale, and writing structured JSON output. [hindsight-dev/benchmarks/perf/system_perf.py:1-30]() [hindsight-dev/benchmarks/perf/system_perf.py:51-64]()

`system_perf.py` defines scales for retain, recall, consolidation, graph maintenance, contention, stats, and observation-hub workloads (`tiny`, `small`, `medium`, `large`, and `huge`). Its `large` configuration uses 5,000 retain items and a 5,000-unit recall bank; it also sets graph-maintenance and stats bank sizes to 15,000 to exercise larger-bank paths. [hindsight-dev/benchmarks/perf/system_perf.py:70-159]()

The `huge` scale is intended for the `stats` suite. The README describes a production-simulation bank loaded using `COPY`, rather than through the retain pipeline, and states that other suites fall back to `large` sizing at this scale. [hindsight-dev/benchmarks/perf/README.md:62-68]() [hindsight-dev/benchmarks/perf/system_perf.py:161-168]()

Sources: `hindsight-dev/benchmarks/perf/README.md:15-24`; `hindsight-dev/benchmarks/perf/README.md:62-68`; `hindsight-dev/benchmarks/perf/system_perf.py:1-30`; `hindsight-dev/benchmarks/perf/system_perf.py:51-64`; `hindsight-dev/benchmarks/perf/system_perf.py:70-168`

### Deterministic performance runs and scale selection

| Scale | Retain items | Recall bank size | Recall iterations | Recall concurrency |
|---|---:|---:|---:|---:|
| `tiny` | 20 | 20 | 5 | 1 |
| `small` | 200 | 200 | 20 | 4 |
| `medium` | 1,000 | 1,000 | 50 | 8 |
| `large` | 5,000 | 5,000 | 100 | 16 |
| `huge` | `stats` only | `stats` only | — | — |

The `tiny` through `large` figures are defined in `system_perf.py`; the `huge` limitation is documented in the benchmark README. [hindsight-dev/benchmarks/perf/system_perf.py:70-159]() [hindsight-dev/benchmarks/perf/README.md:52-68]()

Sources: `hindsight-dev/benchmarks/perf/README.md:52-68`; `hindsight-dev/benchmarks/perf/system_perf.py:70-159`

### Recall benchmark design and observation scoring

`recall_perf.py` populates synthetic banks using the real retain pipeline with mocked fact extraction, then measures recall latency without an LLM. It supports in-process measurement and HTTP measurement through `--api-url`. [hindsight-dev/benchmarks/perf/recall_perf.py:1-10]()

Observation-expansion tests pin scoring semantics for candidates returned by `expand_observations`: score is the number of distinct source facts shared with the seed neighborhood, and higher scores rank first. Duplicate source IDs count once, and the seed observation itself must not be returned. [hindsight-api-slim/tests/test_observation_expansion_scoring.py:1-9]() [hindsight-api-slim/tests/test_observation_expansion_scoring.py:86-115]()

Sources: `hindsight-dev/benchmarks/perf/recall_perf.py:1-10`; `hindsight-api-slim/tests/test_observation_expansion_scoring.py:1-9`; `hindsight-api-slim/tests/test_observation_expansion_scoring.py:86-115`

## 3. `perf-test` CI workflow

### Triggers and workflow inputs

The workflow is named `Performance Tests`. It runs daily at 06:00 UTC and supports manual dispatch. Manual inputs select scale (`tiny`, `small`, `medium`, or `large`), a performance suite, whether to skip the AMB benchmark job, AMB arguments, observation parameters, system-eval settings, and a Git ref. [.github/workflows/perf-test.yml:1-64]()

Runs share a concurrency group named `perf-test`, and a newer run cancels an in-progress run in the same group. [.github/workflows/perf-test.yml:66-68]()

Sources: `.github/workflows/perf-test.yml:1-68`

### Jobs and AMB integration

The visible `perf-test` job checks out the selected ref, installs `uv`, configures Python from `.python-version`, caches Hugging Face models, and pre-downloads `BAAI/bge-small-en-v1.5` before installing `hindsight-dev` dependencies. It invokes `scripts/benchmarks/run-perf-test.sh` and uploads results artifacts. [.github/workflows/perf-test.yml:70-139]()

The workflow defines an `amb` job unless `inputs.amb_skip` is true, using a matrix with LoComo (`locomo10`) and LongMemEval (`s`) splits with a 300-minute timeout. [.github/workflows/perf-test.yml:141-159]()

Sources: `.github/workflows/perf-test.yml:70-159`

## 4. Natural-language concepts mapped to code entities

### Diagram: Natural Language Space to Code Entity Space (Quality Evals)

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
  NL_Eval["Quality Evaluation Scenario"]
  NL_Corpus["Benchmark Corpus LoComo/LongMemEval"]
  NL_Judge["Judged Outcome & Traps"]
  end

  subgraph CodeEntitySpace["CodeEntitySpace"]
  EvalServer["hindsight_system_evals.server.EvalServer"]
  ProviderEnv["hindsight_system_evals.server.provider_environment"]
  Pg0Instance["hindsight_system_evals.server.pg0_instance"]
  ReportModule["hindsight_system_evals.report.RunReport"]
  DeltaReplay["hindsight_system_evals.debug.replay_delta_ops.score"]
  end

  NL_Eval --> EvalServer
  NL_Corpus --> ProviderEnv
  NL_Eval --> Pg0Instance
  NL_Judge --> ReportModule
  NL_Eval --> DeltaReplay
```

Sources: `hindsight-system-evals/README.md:1-25`; `hindsight-system-evals/hindsight_system_evals/server.py:32-155`; `hindsight-system-evals/hindsight_system_evals/report.py:14-78`; `hindsight-system-evals/hindsight_system_evals/debug/replay_delta_ops.py:69-93`

### Diagram: Natural Language Space to Code Entity Space (Performance Benchmarks)

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
  PerfLoad["Large Bank Load Test"]
  ScaleConfig["Performance Scale (tiny/small/large/huge)"]
  SuiteOrch["Independent Benchmark Suites"]
  end

  subgraph CodeEntitySpace["CodeEntitySpace"]
  SystemPerf["benchmarks.perf.system_perf"]
  RecallPerf["benchmarks.perf.recall_perf"]
  ExpandObs["hindsight_api.engine.db.ops.expand_observations"]
  WorkflowFile[".github/workflows/perf-test.yml"]
  end

  PerfLoad --> RecallPerf
  ScaleConfig --> SystemPerf
  SuiteOrch --> SystemPerf
  SystemPerf --> ExpandObs
  WorkflowFile --> SystemPerf
```

Sources: `hindsight-dev/benchmarks/perf/system_perf.py:1-168`; `hindsight-dev/benchmarks/perf/recall_perf.py:1-38`; `.github/workflows/perf-test.yml:1-139`

## 5. Component reference

| Component | Role |
|---|---|
| `hindsight_system_evals.server.EvalServer` | Holds server process and pg0 lifecycle state; provides `stop()` and best-effort database cleanup. [hindsight-system-evals/hindsight_system_evals/server.py:64-100]() |
| `pg0_instance()` | Selects an explicit evaluation pg0 instance or creates a fresh name. [hindsight-system-evals/hindsight_system_evals/server.py:32-58]() |
| `provider_environment()` | Builds model environment settings from `HINDSIGHT_EVAL_*` and `HINDSIGHT_API_*`, with provider-specific credential handling. [hindsight-system-evals/hindsight_system_evals/server.py:111-155]() |
| `EvalRecord`, `RunReport`, `summarise()` | Define individual evaluation records, run-level report serialization, and per-kind counts. [hindsight-system-evals/hindsight_system_evals/report.py:14-78]() |
| `CapturedRequest`, `survives()`, `score()` | Load and score captured delta-operation prompts through repeated model replays. [hindsight-system-evals/hindsight_system_evals/debug/replay_delta_ops.py:45-93]() [hindsight-system-evals/hindsight_system_evals/debug/replay_delta_ops.py:116-126]() |
| `system_perf.py` | Orchestrates performance suites, scale selection, and JSON result output. [hindsight-dev/benchmarks/perf/system_perf.py:1-30]() [hindsight-dev/benchmarks/perf/system_perf.py:70-103]() |
| `recall_perf.py` | Creates synthetic recall banks and measures recall in-process or over HTTP. [hindsight-dev/benchmarks/perf/recall_perf.py:1-10]() |
| `perf-test.yml` | Defines scheduled/manual workflow inputs, the performance job, result upload, and the visible AMB matrix job. [.github/workflows/perf-test.yml:1-68]() [.github/workflows/perf-test.yml:70-159]() |

Sources: `hindsight-system-evals/hindsight_system_evals/server.py:32-155`; `hindsight-system-evals/hindsight_system_evals/report.py:14-78`; `hindsight-system-evals/hindsight_system_evals/debug/replay_delta_ops.py:45-126`; `hindsight-dev/benchmarks/perf/system_perf.py:1-103`; `hindsight-dev/benchmarks/perf/recall_perf.py:1-10`; `.github/workflows/perf-test.yml:1-159`

## 6. Practical interpretation

Use system tests when validating deterministic mechanisms without model-provider secrets. Use `hindsight-system-evals` when measuring quality under real model behavior; interpret individual failures in light of sampling variability and use the reported rates and per-kind breakdowns to localize changes. [hindsight-system-evals/README.md:7-25]() [hindsight-system-evals/hindsight_system_evals/report.py:46-62]()

Use `perf-test` to compare system behavior under repeatable mock-LLM workloads, selecting the suite and scale that exercise the path being investigated. For large-bank recall investigations, `recall_perf.py` supports synthetic data generation, repeated queries, and HTTP mode; for observation expansion, the tests provide correctness expectations that complement benchmark timing. [hindsight-dev/benchmarks/perf/README.md:3-12]() [hindsight-dev/benchmarks/perf/recall_perf.py:1-38]() [hindsight-api-slim/tests/test_observation_expansion_scoring.py:50-117]()

Sources: `hindsight-system-evals/README.md:7-25`; `hindsight-system-evals/hindsight_system_evals/report.py:46-62`; `hindsight-dev/benchmarks/perf/README.md:3-12`; `hindsight-dev/benchmarks/perf/recall_perf.py:1-38`; `hindsight-api-slim/tests/test_observation_expansion_scoring.py:50-117`

---

