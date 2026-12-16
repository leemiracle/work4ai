<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 9 Benchmarking and Observability · fetched 2026-11-19 -->

# Benchmarking and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/METHODOLOGY.md](bench/METHODOLOGY.md)
- [bench/eval_tool_calls.py](bench/eval_tool_calls.py)
- [bench/exo_bench.py](bench/exo_bench.py)
- [bench/exo_eval.py](bench/exo_eval.py)
- [src/exo/utils/power_sampler.py](src/exo/utils/power_sampler.py)
- [src/exo/utils/tests/test_power_sampler.py](src/exo/utils/tests/test_power_sampler.py)

</details>



## Overview and Scope

Performance measurement, logging, and observability in `exo` provide the tooling required to evaluate throughput, resource consumption, debugging fidelity, and tracing across distributed cluster nodes. The observability stack combines the automated benchmarking suite (`bench/`), system-level power and metric samplers (`src/exo/utils/power_sampler.py`), structured logging configurations (`src/exo/shared/logging.py`), and distributed tracing views (`src/exo/shared/tracing.py`).

This page serves as a high-level parent overview of these capabilities. For deeper technical details, consult the child pages:
- For benchmark CLI usage, configuration manifests, and evaluation harnesses, see [exo_bench Benchmarking Tool](#9.1).
- For throughput formulas, `GenerationStats`, warmup logic, and telemetry collection, see [Performance Metrics](#9.2).
- For log rotation, Rust log bridging, and tracing dashboards, see [Logging and Tracing](#9.3).

Sources: [bench/exo_bench.py:1-24](), [src/exo/utils/power_sampler.py:14-40](), [bench/METHODOLOGY.md:1-15]()

---

## Benchmarking Suite and Methodologies

The `bench/` directory contains tools for throughput measurement, tool-calling validation (`bench/exo_bench.py`), and quality evaluation (`bench/exo_eval.py`). Benchmarks interact with specialized FastAPI endpoints like `/bench/chat/completions` which bypass KV prefix caching by default and suppress end-of-sequence tokens to guarantee deterministic generation lengths for fair TPS comparisons [bench/METHODOLOGY.md:27-35]().

The following diagram bridges natural language benchmarking concepts to their underlying code implementations:

### Benchmarking Architecture Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_BENCH[""ExoBench CLI Suite""]
        NL_POWER[""Cluster Power Profiling""]
        NL_EVAL[""Quality and Tool Eval""]
    end

    subgraph "CodeEntitySpace"
        EB[""exo_bench.py<br/>(bench/exo_bench.py)""]
        PS[""PowerSampler<br/>(src/exo/utils/power_sampler.py)""]
        EE[""exo_eval.py<br/>(bench/exo_eval.py)""]
        HC[""ExoClient<br/>(exo_tools.client)""]
        BG[""ExoBatchGenerator<br/>(src/exo/worker/engines/mlx/generator/batch_generate.py)""]
    end

    NL_BENCH --> EB
    EB --> HC
    HC --> BG
    NL_POWER --> PS
    NL_EVAL --> EE
    EE --> HC
```
Sources: [bench/exo_bench.py:1-24](), [src/exo/utils/power_sampler.py:14-40](), [bench/exo_eval.py:1-20]()

For full details on command-line options, scenarios (`bench/scenarios.toml`), and configuration files (`bench/single-m3-ultra.toml`), see [exo_bench Benchmarking Tool](#9.1).

Sources: [bench/exo_bench.py:1-24](), [bench/METHODOLOGY.md:1-35]()

---

## Performance Metrics and Profiling

`exo` tracks granular performance statistics during inference execution, encapsulated within `GenerationStats` [src/exo/api/types.py:1-25]() and system profiling profiles [src/exo/shared/types/profiling.py:1-15](). Key metrics include prompt throughput (`prompt_tps`), generation throughput (`generation_tps`), Time to First Token (TTFT), and peak device memory utilization [bench/METHODOLOGY.md:39-64]().

The `PowerSampler` utility samples node-level performance profiles [src/exo/utils/power_sampler.py:14-40]() and uses trapezoidal integration over time-stamped samples to compute precise energy consumption in Joules separated into prefill and generation phases [src/exo/utils/power_sampler.py:143-161]().

For detailed metric definitions, warmup logic, and telemetry gathering, see [Performance Metrics](#9.2).

Sources: [bench/METHODOLOGY.md:39-64](), [src/exo/utils/power_sampler.py:14-40](), [src/exo/utils/power_sampler.py:143-161]()

---

## Logging, Tracing, and Observability Infrastructure

Observability across distributed runner processes and network swarms is unified through structured logging (`src/exo/shared/logging.py`) and tracing (`src/exo/shared/tracing.py`). `exo` bridges Rust networking and worker logs into standardized outputs, manages log rotation and console verbosity levels, and exposes tracing views via the Svelte dashboard web interface.

The observability flow links runtime diagnostics to tracing collectors:

### Observability and Tracing Flow
```mermaid
sequenceDiagram
    participant Worker as "Worker<br/>(src/exo/worker/worker.py)"
    participant Runner as "Runner Process<br/>(RunnerSupervisor)"
    participant Log as "Logging Setup<br/>(src/exo/shared/logging.py)"
    participant Trace as "Tracing<br/>(src/exo/shared/tracing.py)"
    participant Dash as "Dashboard Traces View<br/>(dashboard/src/routes/traces)"

    Worker->>Runner: Spawn execution & pipe stdout/stderr
    Runner->>Log: Emit structured logs & Rust bridge logs
    Log->>Dash: Stream rotation / console output
    Worker->>Trace: Record spans & request metrics
    Trace->>Dash: Render dashboard trace visualization
```
Sources: [src/exo/shared/logging.py:1-30](), [src/exo/shared/tracing.py:1-25]()

For information on log rotation, Rust log bridging, runner stdout/stderr capture, and tracing view dashboards, see [Logging and Tracing](#9.3).

Sources: [src/exo/shared/logging.py:1-30](), [src/exo/shared/tracing.py:1-25]()

---

