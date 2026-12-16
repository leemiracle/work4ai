<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 2 Benchmark Pipeline · fetched 2026-11-16 -->

# Benchmark Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/evalkit/resolve.py](decbench/evalkit/resolve.py)
- [decbench/metrics/type_match.py](decbench/metrics/type_match.py)
- [decbench/pipeline/executor.py](decbench/pipeline/executor.py)
- [decbench/utils/dwarf_policy.py](decbench/utils/dwarf_policy.py)
- [decbench/utils/langs.py](decbench/utils/langs.py)
- [docs/benchmarking.md](docs/benchmarking.md)
- [scripts/cps_compile_smoke.py](scripts/cps_compile_smoke.py)
- [scripts/run_benchmark.py](scripts/run_benchmark.py)
- [scripts/run_small.py](scripts/run_small.py)
- [tests/test_cpp_support.py](tests/test_cpp_support.py)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the DecBench benchmarking pipeline. DecBench evaluates binary decompilers and LLM coding agents across a corpus of compiled software projects by executing a three-stage workflow: **Compilation**, **Decompilation**, and **Evaluation**. Orchestration and crash-resilient checkpointing are managed by `PipelineExecutor` [decbench/pipeline/executor.py:117-192]() and resilient scripts like `scripts/run_benchmark.py` [scripts/run_benchmark.py:1-16](). 

This is a parent page. Detailed technical specifications for each stage are covered in the respective child pages:
- [Compilation Stage](#2.1)
- [Decompilation Stage](#2.2)
- [Evaluation Stage & Results Store](#2.3)

---

## Pipeline Architecture

The end-to-end benchmark process transforms high-level project recipes into quantified scoring metrics. The architecture bridges conceptual project specifications to concrete execution modules.

```mermaid
graph TD
    ProjectTOML["Project TOML Recipe"] --> CompileStage["Compilation Stage compile_projects() decbench/pipeline/compile.py"]
    CompileStage --> Binaries["Compiled Binaries & .i/.ii Artifacts"]
    Binaries --> DecompileStage["Decompilation Stage decompile_projects() decbench/pipeline/decompile.py"]
    DecompileStage --> DecompResults["DecompilationResult Objects"]
    Binaries --> EvalStage["Evaluation Stage evaluate_projects() decbench/pipeline/evaluate.py"]
    DecompResults --> EvalStage
    EvalStage --> Scoreboard["Scoreboard & Results Store decbench/results_store/__init__.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level pipeline stage progression from project definitions to scoreboard generation.*

Sources: [decbench/pipeline/executor.py:11-15](), [decbench/pipeline/executor.py:117-192]()

---

## Orchestration and Checkpointing Model

The benchmark pipeline can be executed programmatically via `PipelineExecutor` [decbench/pipeline/executor.py:117-192]() or through resilient CLI drivers such as `scripts/run_benchmark.py` [scripts/run_benchmark.py:1-16](). 

To survive multi-hour runs over hundreds of binaries, the pipeline uses project-level serialization. Checkpoints are persisted to `<out>/checkpoints/<project>.pkl` after completing individual project workloads, ensuring runs can resume safely after interruption.

```mermaid
graph TD
    Main["MainProcess scripts/run_benchmark.py"] --> Init["PipelineConfig decbench/pipeline/executor.py"]
    Init --> Compile["PipelineExecutor._compile_projects()"]
    Compile --> CheckpointCheck{"Checkpoint Exists?"}
    CheckpointCheck -- Yes --> LoadPickle["Load <out>/checkpoints/<project>.pkl"]
    CheckpointCheck -- No --> RunStage["Run Decompile & Evaluate Stages"]
    RunStage --> SavePickle["Serialize to <out>/checkpoints/<project>.pkl"]
    LoadPickle --> Aggregator["aggregate_results() decbench/scoring/aggregator.py"]
    SavePickle --> Aggregator

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution control flow and checkpointing architecture managed by PipelineExecutor and runner scripts.*

Sources: [scripts/run_benchmark.py:2-10](), [decbench/pipeline/executor.py:41-101](), [decbench/pipeline/executor.py:117-192]()

---

## Stage-Specific Overview

### 2.1 Compilation Stage
The compilation stage reads project TOML recipes, resolves compiler wrappers, manages optimization presets (`-O0`, `-O2`, `-O2-noinline`), and extracts preprocessed source artifacts (`.i` / `.ii`) alongside DWARF debug symbols using containerized or host toolchains.
* For details, see [Compilation Stage](#2.1).

Sources: [docs/benchmarking.md:112-140](), [decbench/pipeline/executor.py:151-160]()

### 2.2 Decompilation Stage
The decompilation stage invokes native static analysis binaries (such as angr, Ghidra, IDA Pro, Binary Ninja) or containerized adapters, as well as LLM-based coding agents. It handles tool registration, resource limits, process isolation, and provenance tracking.
* For details, see [Decompilation Stage](#2.2).

Sources: [docs/benchmarking.md:22-64](), [decbench/pipeline/executor.py:13-13]()

### 2.3 Evaluation Stage & Results Store
The evaluation stage orchestrates binary format parsing, function matching against DWARF ground truth, metric computation (GED, type correctness, bytematch), and caches intermediate artifacts within the `results_store` framework.
* For details, see [Evaluation Stage & Results Store](#2.3).

Sources: [scripts/run_benchmark.py:2-7](), [decbench/pipeline/executor.py:14-14]()

---

