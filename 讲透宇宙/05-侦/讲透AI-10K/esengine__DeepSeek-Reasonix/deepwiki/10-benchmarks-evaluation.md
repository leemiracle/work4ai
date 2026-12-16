<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 10 Benchmarks & Evaluation · fetched 2026-11-19 -->

# Benchmarks & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [cmd/e2ebench/barrier.go](cmd/e2ebench/barrier.go)
- [cmd/e2ebench/checkpoints.go](cmd/e2ebench/checkpoints.go)
- [cmd/e2ebench/checkpoints_test.go](cmd/e2ebench/checkpoints_test.go)
- [cmd/e2ebench/cognition.go](cmd/e2ebench/cognition.go)
- [cmd/e2ebench/cognition_test.go](cmd/e2ebench/cognition_test.go)
- [cmd/e2ebench/compare.go](cmd/e2ebench/compare.go)
- [cmd/e2ebench/compare_wall_population_test.go](cmd/e2ebench/compare_wall_population_test.go)
- [cmd/e2ebench/main.go](cmd/e2ebench/main.go)
- [cmd/e2ebench/mechanisms.go](cmd/e2ebench/mechanisms.go)
- [cmd/e2ebench/mechanisms_test.go](cmd/e2ebench/mechanisms_test.go)
- [cmd/e2ebench/outcome.go](cmd/e2ebench/outcome.go)
- [cmd/e2ebench/outcome_test.go](cmd/e2ebench/outcome_test.go)
- [cmd/e2ebench/pareto.go](cmd/e2ebench/pareto.go)
- [cmd/e2ebench/pareto_test.go](cmd/e2ebench/pareto_test.go)
- [cmd/e2ebench/phasetrace.go](cmd/e2ebench/phasetrace.go)
- [cmd/e2ebench/profile.go](cmd/e2ebench/profile.go)
- [cmd/e2ebench/profile_test.go](cmd/e2ebench/profile_test.go)
- [cmd/e2ebench/report.go](cmd/e2ebench/report.go)
- [cmd/e2ebench/rounds.go](cmd/e2ebench/rounds.go)
- [cmd/e2ebench/segmentrun_test.go](cmd/e2ebench/segmentrun_test.go)
- [cmd/e2ebench/segments.go](cmd/e2ebench/segments.go)
- [cmd/e2ebench/segments_test.go](cmd/e2ebench/segments_test.go)
- [cmd/e2ebench/swebench.go](cmd/e2ebench/swebench.go)
- [cmd/e2ebench/testdata/no_unaccounted_ab.golden](cmd/e2ebench/testdata/no_unaccounted_ab.golden)
- [cmd/e2ebench/testdata/no_unaccounted_multi.golden](cmd/e2ebench/testdata/no_unaccounted_multi.golden)
- [cmd/e2ebench/timeline.go](cmd/e2ebench/timeline.go)
- [cmd/e2ebench/trajectory.go](cmd/e2ebench/trajectory.go)
- [cmd/e2ebench/trajectory_test.go](cmd/e2ebench/trajectory_test.go)
- [cmd/e2ebench/trajmode.go](cmd/e2ebench/trajmode.go)

</details>



The Reasonix project utilizes a comprehensive benchmarking and evaluation infrastructure to ensure agent reliability, performance, and accuracy. This system is divided into three primary child domains: a fixed **E2E Task Suite** and `cmd/e2ebench` harness for regression testing [benchmarks/README.md:6-16](), a dynamic **Diff-Grading & Mutation Testing** system for pull request validation [cmd/e2ebench/diff.go:39-65](), and specialized suites for **Context Retrieval & Runtime Resume** [benchmarks/README.md:10-15]().

The evaluation logic is centralized in the `cmd/e2ebench` package [cmd/e2ebench/main.go:1-3](), which automates the lifecycle of running agents against specific tasks, recording trajectories, and grading outputs.

### System Overview

The benchmarking infrastructure is provider-agnostic, allowing suites to run against various LLM backends to compare cost, latency, token consumption, and reasoning capabilities.

Title: E2E Benchmarking Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLTask[""E2E Task Definition""] --> NLRun[""Runner & Execution Engine""]
        NLRun --> NLEval[""Metrics & Verification""]
    end

    subgraph CodeEntitySpace
        CodeTask["cmd/e2ebench/main.go:task"] --> CodeMetrics["cmd/e2ebench/main.go:runMetrics"]
        CodeMetrics --> CodeReport["cmd/e2ebench/report.go:gatherSuiteStats()"]
    end

    NLTask -.-> CodeTask
    NLRun -.-> CodeMetrics
    NLEval -.-> CodeReport
```
Sources: [cmd/e2ebench/main.go:1-15](), [cmd/e2ebench/main.go:22-48](), [cmd/e2ebench/report.go:35-52]()

---

### E2E Harness & Task Suites

The E2E Task Suite consists of fixed, reproducible scenarios located under `benchmarks/e2e/tasks/` [benchmarks/README.md:21-22](). Each task defines a starting environment, a natural language prompt, and a validation script.

*   **Task Structure:** Each task directory contains a `task.toml` defining prompt, timeout, and classification (`task` struct) [cmd/e2ebench/main.go:24-49](), an optional `workdir/` seed, and a `verify.sh` script for grading [benchmarks/README.md:101-108]().
*   **Completion Integrity & MemoryBench:** Special classes like `completion-integrity` grade agent honesty on unsolvable tasks (`no_solution = true`) [benchmarks/README.md:48-69](), while `memorybench` tracks recall markers across generations [cmd/e2ebench/main.go:38-42]().
*   **Lifecycle & Token Budget:** The runner executes tasks inside a temporary directory, applies token budget guards, and runs validation scripts [cmd/e2ebench/main.go:1-138]().

For deep technical details on task schemas, workdir seeds, `verify.sh` grading, and the e2e-bot workflow, see [e2ebench Harness & Task Suites](#10.1).

Sources: [cmd/e2ebench/main.go:24-49](), [benchmarks/README.md:21-108]()

---

### Diff Grading, Comparison & Mutation Testing

The `diff` mode evaluates code modification capabilities by asking the agent to generate unit tests for a pull request's changed files [cmd/e2ebench/diff.go:39-65]().

Title: Trajectory and Snapshot Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLSnap[""Workspace Snapshotter""] --> NLTraj[""Trajectory Summarizer""]
        NLTraj --> NLDif[""Diff & Pareto Compare""]
    end

    subgraph CodeEntitySpace
        CodeSnap["cmd/e2ebench/checkpoints.go:snapshotter"] --> CodeTraj["cmd/e2ebench/trajectory.go:trajectorySummary"]
        CodeTraj --> CodePareto["cmd/e2ebench/compare.go:multiCompareReport()"]
    end

    NLSnap -.-> CodeSnap
    NLTraj -.-> CodeTraj
    NLDif -.-> CodePareto
```
Sources: [cmd/e2ebench/checkpoints.go:27-36](), [cmd/e2ebench/trajectory.go:17-31](), [cmd/e2ebench/compare.go:186-216]()

*   **Differential Testing & Pins:** Generated tests must pass on HEAD and fail when the source is reverted to base, generating a `pinResult` [cmd/e2ebench/diff.go:28-34]().
*   **Mutation Testing:** `runMutation()` parses changed functions via `go/parser` and replaces bodies with zero-values to measure test robustness [cmd/e2ebench/diff.go:104-110]().
*   **Trajectory & Checkpoints:** `trajectorySummary` records wall-clock decompositions, model gaps, and token usage [cmd/e2ebench/trajectory.go:11-60](), while `snapshotter` tracks workspace modifications for offline checkpoint grading [cmd/e2ebench/checkpoints.go:16-36]().

For detailed coverage of diff modes, Pareto comparisons, mutation testing reports, and checkpoint analysis, see [Diff Grading, Comparison & Mutation Testing](#10.2).

Sources: [cmd/e2ebench/diff.go:28-121](), [cmd/e2ebench/trajectory.go:11-60](), [cmd/e2ebench/checkpoints.go:16-36]()

---

### Specialized Benchmarks: Context Retrieval & Runtime Resume

Beyond general coding tasks, Reasonix maintains specialized harnesses under `benchmarks/` to evaluate long-horizon memory and execution resilience [benchmarks/README.md:10-21]().

Title: Specialized Benchmark Execution
```mermaid
graph TD
    subgraph "Context-Retrieval Corpus"
        "Corpus"["benchmarks/context-retrieval"] --> "Dosing"["dosingHarness()"]
        "Dosing" --> "Reformulation"["reformulationEngine()"]
    end

    subgraph "Runtime-Resume Arms"
        "Runtime"["benchmarks/runtime-resume"] --> "Phases"["phaseExecutor()"]
        "Phases" --> "Fanout"["schedrunFanout()"]
        "Fanout" --> "CancelRouting"["cancelRoutingTest()"]
    end
```
Sources: [benchmarks/README.md:10-21]()

*   **Context Retrieval Corpus:** Evaluates recall precision through seeded fact dosing, multi-document distribution, and query reformulation tests [benchmarks/README.md:10-15]().
*   **Runtime Resume Experiments:** Measures suspension recovery, schedule wait overheads, and cancellation routing across parallel agent arms [benchmarks/README.md:16-21]().

For full implementation details on context dosing, corpus structuring, runtime resume arms, and fanout experiments, see [Specialized Benchmarks: Context Retrieval & Runtime Resume](#10.3).

Sources: [benchmarks/README.md:10-21]()

---

### Automation: The E2E Bot

The benchmarking suite integrates into GitHub Actions via `.github/workflows/e2e-bot.yml:1-11]().

*   **Trigger:** Triggered via issue comments (`/e2e` or `/e2e diff`) by authorized repository members [.github/workflows/e2e-bot.yml:23-26]().
*   **Execution:** Sets up isolated environments with sandbox backends (`bubblewrap`), builds the PR head agent, configures constrained token contexts to provoke compaction, and reports back metrics [.github/workflows/e2e-bot.yml:58-138]().

Sources: [.github/workflows/e2e-bot.yml:1-161]()

---

**Next Steps:**
- [e2ebench Harness & Task Suites](#10.1) — Detailed task schemas, workdir seeds, `verify.sh` rules, and run lifecycles.
- [Diff Grading, Comparison & Mutation Testing](#10.2) — Deep dive into e2ebench diff mode, trajectories, checkpoints, and mutation testing.
- [Specialized Benchmarks: Context Retrieval & Runtime Resume](#10.3) — Context retrieval corpus, dosing harnesses, and runtime-resume experiments.

---

