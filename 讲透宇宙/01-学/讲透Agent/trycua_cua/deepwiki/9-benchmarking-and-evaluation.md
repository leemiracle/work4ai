<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 9 Benchmarking and Evaluation · fetched 2026-11-13 -->

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cua-bench/cua_bench/agents/base.py](libs/cua-bench/cua_bench/agents/base.py)
- [libs/cua-bench/cua_bench/cli/commands/run.py](libs/cua-bench/cua_bench/cli/commands/run.py)
- [libs/cua-bench/cua_bench/cli/main.py](libs/cua-bench/cua_bench/cli/main.py)
- [libs/cua-bench/cua_bench/environment.py](libs/cua-bench/cua_bench/environment.py)
- [libs/cua-bench/cua_bench/telemetry/README.md](libs/cua-bench/cua_bench/telemetry/README.md)
- [libs/cua-bench/cua_bench/telemetry/__init__.py](libs/cua-bench/cua_bench/telemetry/__init__.py)
- [libs/cua-bench/cua_bench/telemetry/events.py](libs/cua-bench/cua_bench/telemetry/events.py)
- [libs/cua-bench/pyproject.toml](libs/cua-bench/pyproject.toml)

</details>



This parent page covers the benchmarking and evaluation architecture for Computer-Use Agents (CUAs), focusing on the `cua-bench` framework, standardized benchmarks (such as OSWorld), reinforcement learning training, the `cua-bench-s1` GUI decision benchmark, and the `cua-driver-bench` evaluation harness.

For details on sandbox management and ephemeral/persistent patterns, see [Sandbox SDK](#3.1). For details on agent intelligence and model loops, see [Agent Loop Architecture](#7.1).

## Overview

The Cua benchmarking infrastructure centers around the `cua-bench` package and its specialized sub-frameworks, providing verifiable cross-platform testing environments for local containers, QEMU VMs, and Lume macOS spaces [libs/cua-bench/pyproject.toml:1-53]().

**Core Sub-Topics**:
- **cua-bench Framework**: Environment class, gym interface, `cb` CLI, task lifecycle, and dataset structures [libs/cua-bench/pyproject.toml:1-157](), [libs/cua-bench/cua_bench/environment.py:44-197]().
- **OSWorld, HUD and External Benchmarks**: OSWorld-Verified dataset, osworld bench image, HUD integration (`MCPComputerAgent`, proxy) [libs/cua-bench/pyproject.toml:98-134]().
- **RL Training with `cua-bench`**: libs/cua-bench-rl GRPO loop, off-policy tinker training, rollout workers, and dataloaders [libs/cua-bench/pyproject.toml:88-146]().
- **`cua-bench-s1`**: Closed-option GUI decision benchmark, `CuaTask` schema, datagen, evaluation runs, scoring, and baselines [libs/cua-bench/pyproject.toml:10-17]().
- **`cua-driver-bench`**: Automated evaluation harness for background computer-use drivers, arms, runners, and taskpacks.

Sources: [libs/cua-bench/pyproject.toml:1-157](), [libs/cua-bench/cua_bench/environment.py:44-197]()

## Sub-Topics and Child Pages

### 1. cua-bench Framework
The `cua-bench` package supplies the foundational execution harness, `cb` command-line interface, and environment abstraction. It manages container/VM sandboxes, parallel dataset execution, and telemetry emission.
- For details, see [cua-bench Framework](#9.1).

Sources: [libs/cua-bench/pyproject.toml:1-157](), [libs/cua-bench/cua_bench/cli/main.py:1-196](), [libs/cua-bench/cua_bench/environment.py:44-197]()

### 2. OSWorld, HUD and External Benchmarks
Bridges external task distributions (like OSWorld-Verified, WinArena, and KiCad) into Cua sandboxes. It coordinates proxy layers, `MCPComputerAgent` integrations, and task-specific evaluation metrics.
- For details, see [OSWorld, HUD and External Benchmarks](#9.2).

Sources: [libs/cua-bench/pyproject.toml:98-134]()

### 3. RL Training with cua-bench
Implemented in `libs/cua-bench-rl`, this module drives reinforcement learning pipelines. It features a Group Relative Policy Optimization (GRPO) training loop, off-policy tinker training, rollout collection, and dedicated worker servers.
- For details, see [RL Training with cua-bench](#9.3).

Sources: [libs/cua-bench/pyproject.toml:88-146]()

### 4. cua-bench-s1: GUI Decision Benchmark
A specialized benchmark evaluating closed-option GUI decisions. It relies on the `CuaTask` schema, synthetic datagen pipelines, multi-option scoring mechanics, and specialized baselines.
- For details, see [cua-bench-s1: GUI Decision Benchmark](#9.4).

Sources: [libs/cua-bench/pyproject.toml:10-17]()

### 5. cua-driver-bench
An automated evaluation harness (`libs/cua-driver-bench`) that tests background computer-use drivers across various platforms. It orchestrates test arms, taskpacks, fairness methodology, and CI integration.
- For details, see [cua-driver-bench](#9.5).

Sources: [libs/cua-bench/pyproject.toml:1-53]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Control Plane"
        CLI["cb CLI / cua-bench"]
        Run["cb run dataset / task"]
    end

    subgraph "Evaluation Modules"
        Framework["cua-bench Framework (#9.1)"]
        External["OSWorld & External Adapters (#9.2)"]
        RL["cua-bench-rl Training Loop (#9.3)"]
        S1["cua-bench-s1 GUI Benchmark (#9.4)"]
        DriverBench["cua-driver-bench Harness (#9.5)"]
    end

    CLI --> Run
    Run --> Framework
    Framework --> External
    Framework --> RL
    Framework --> S1
    Framework --> DriverBench

    subgraph "Sandbox Environments"
        Container["Container Runtimes (gVisor/runc)"]
        VM["VM Runtimes (QEMU/Lume)"]
    end

    Framework --> Container
    Framework --> VM
```

Sources: [libs/cua-bench/pyproject.toml:1-157](), [libs/cua-bench/cua_bench/cli/main.py:1-196]()

---

