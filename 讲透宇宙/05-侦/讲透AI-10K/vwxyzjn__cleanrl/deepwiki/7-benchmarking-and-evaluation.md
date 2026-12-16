<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 7 Benchmarking and Evaluation · fetched 2026-11-19 -->

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue_template.md](.github/issue_template.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/utils_test.yaml](.github/workflows/utils_test.yaml)
- [benchmark/ppg.sh](benchmark/ppg.sh)
- [cleanrl_utils/benchmark.py](cleanrl_utils/benchmark.py)
- [docs/get-started/benchmark-utility.md](docs/get-started/benchmark-utility.md)

</details>



This page describes CleanRL's infrastructure for benchmarking algorithms, tracking experiments, and evaluating performance. It covers the benchmark orchestration system, experiment tracking integrations, and how results are published to public dashboards.

For information about running individual training scripts, see [Basic Usage](#2.2). For hyperparameter optimization with Optuna, see [Hyperparameter Tuning with Optuna](#7.3). For model evaluation using pre-trained weights, see [Model Zoo and HuggingFace Integration](#2.3).

---

## Benchmarking Philosophy

CleanRL's benchmarking system is designed around **reproducibility**, **transparency**, and **statistical rigor**. All benchmarks:

- Run with **multiple random seeds** (typically 3-10) to capture variance.
- Log to **public tracking services** (Weights & Biases) for full transparency.
- Use **standardized hyperparameters** specified in benchmark scripts.
- Support **distributed execution** via SLURM or AWS Batch for scaling.
- Integrate with **OpenRL Benchmark** (benchmark.cleanrl.dev) for comparison.

The system separates concerns into three layers:

1. **Algorithm implementations**: Single-file scripts (e.g., `cleanrl/ppo.py`).
2. **Benchmark orchestration**: Shell scripts in `benchmark/*.sh` and the `cleanrl_utils.benchmark` module.
3. **Results aggregation**: OpenRL Benchmark dashboards and W&B reports.

**Sources:** [.github/pull_request_template.md:22-32](), [cleanrl_utils/benchmark.py:13-37](), [docs/get-started/benchmark-utility.md:1-5]()

---

## Benchmark Orchestration System

### System Architecture

```mermaid
graph TB
    subgraph "Benchmark Definition"
        SHELL["Benchmark Shell Script<br/>━━━━━━━━<br/>benchmark/ppg.sh<br/>benchmark/ppo.sh"]
        CONFIG["Configuration<br/>━━━━━━━━<br/>--env-ids<br/>--num-seeds<br/>--command"]
    end
    
    subgraph "Orchestration Layer"
        BENCHMARK_MODULE["cleanrl_utils.benchmark<br/>━━━━━━━━<br/>Python module"]
        WORKER_POOL["Worker Pool<br/>━━━━━━━━<br/>concurrent.futures.ThreadPoolExecutor<br/>--workers N"]
    end
    
    subgraph "Execution Backends"
        LOCAL["Local Execution<br/>━━━━━━━━<br/>subprocess.Popen"]
        SLURM["SLURM Cluster<br/>━━━━━━━━<br/>sbatch --parsable<br/>--slurm-template-path"]
    end
    
    subgraph "Individual Runs"
        ALGO1["cleanrl/ppo.py<br/>--seed 1<br/>--env-id CartPole-v1"]
        ALGO2["cleanrl/ppo.py<br/>--seed 2<br/>--env-id CartPole-v1"]
    end
    
    subgraph "Tracking & Storage"
        WANDB["W&B Logging<br/>━━━━━━━━<br/>--track flag<br/>autotag()"]
        TB["TensorBoard<br/>━━━━━━━━<br/>SummaryWriter<br/>local runs/"]
    end
    
    SHELL --> CONFIG
    CONFIG --> BENCHMARK_MODULE
    BENCHMARK_MODULE --> WORKER_POOL
    
    WORKER_POOL --> LOCAL
    WORKER_POOL --> SLURM
    
    LOCAL --> ALGO1 & ALGO2
    SLURM --> ALGO1 & ALGO2
    
    ALGO1 & ALGO2 --> WANDB
    ALGO1 & ALGO2 --> TB
```

**Diagram: Benchmark Orchestration Flow**

The benchmark system uses a three-tier architecture where shell scripts define parameters, the `cleanrl_utils.benchmark` module expands these into individual commands, and the `ThreadPoolExecutor` or SLURM backend handles execution.

**Sources:** [cleanrl_utils/benchmark.py:110-116](), [cleanrl_utils/benchmark.py:150-152](), [docs/get-started/benchmark-utility.md:62-74]()

---

### Benchmark Script Structure

Benchmark scripts in the `benchmark/` directory follow a consistent pattern:

| Script Component | Purpose | Example |
|-----------------|---------|---------|
| **Dependency Installation** | Install optional extras | `uv pip install ".[procgen]"` |
| **Environment IDs** | List of test environments | `--env-ids starpilot bossfight` |
| **Command Template** | Algorithm script with flags | `uv run python cleanrl/ppo.py --track` |
| **Seed Count** | Number of random seeds | `--num-seeds 3` |
| **Parallelism** | Concurrent worker count | `--workers 1` |
| **SLURM Config** | Cluster resource requests | `--slurm-gpus-per-task 1` |

**Sources:** [benchmark/ppg.sh:3-8](), [docs/get-started/benchmark-utility.md:55-60]()

---

## Experiment Tracking Integration

### Dual Tracking System

CleanRL supports both local and cloud-based experiment tracking. The standard implementation uses a `SummaryWriter` for TensorBoard and optionally initializes `wandb` when `--track` is provided.

| Tracking System | Trigger | Storage Location | Use Case |
|----------------|---------|------------------|----------|
| **TensorBoard** | Always enabled | `runs/{run_name}/` | Local visualization, debugging |
| **Weights & Biases** | `--track` flag | W&B cloud servers | Collaboration, public benchmarks |
| **Video Capture** | `--capture-video` flag | `videos/{run_name}/` | Gameplay visualization |

**Sources:** [docs/get-started/benchmark-utility.md:79-82](), [.github/pull_request_template.md:25]()

---

### Standard Metrics Logged

All CleanRL algorithms log a consistent set of metrics to ensure comparability across different experiments.

| Metric Category | Metric Name | Description |
|----------------|-------------|-------------|
| **Performance** | `charts/episodic_return` | Total reward per episode |
| **Throughput** | `charts/SPS` | Steps per second |
| **Diagnostic** | `losses/explained_variance` | Value function fit quality |
| | `losses/approx_kl` | KL divergence approximation |

**Sources:** [.github/pull_request_template.md:19](), [docs/get-started/benchmark-utility.md:90]()

---

## Distributed Execution

### SLURM Cluster Integration

The `cleanrl_utils.benchmark` module automates job submission to SLURM clusters by populating a template file (e.g., `benchmark/cleanrl_1gpu.slurm_template`).

```mermaid
graph LR
    subgraph "cleanrl_utils.benchmark"
        ARGS["Args class<br/>━━━━━━━━<br/>slurm_ntasks<br/>slurm_nodes<br/>slurm_gpus_per_task"]
        PARSE["Template Parser<br/>━━━━━━━━<br/>replaces {{array}}<br/>replaces {{command}}"]
    end
    
    subgraph "Output"
        SLURM_FILE["slurm/*.slurm<br/>━━━━━━━━<br/>Generated job script"]
        SBATCH["sbatch command"]
    end
    
    ARGS --> PARSE
    PARSE --> SLURM_FILE
    SLURM_FILE --> SBATCH
```

**Diagram: SLURM Job Generation**

**Sources:** [cleanrl_utils/benchmark.py:121-148](), [docs/get-started/benchmark-utility.md:103-122]()

---

## Reproducibility and Validation

### Seeding and Auto-tagging

To ensure results can be traced back to specific code versions, the benchmark utility includes an `autotag()` function.

- **Git Integration**: It automatically retrieves the current git tag or commit hash using `git describe` or `git rev-parse`.
- **PR Tracking**: It attempts to query the GitHub API to associate the run with a specific Pull Request number.
- **W&B Tags**: These identifiers are injected into the `WANDB_TAGS` environment variable.

**Sources:** [cleanrl_utils/benchmark.py:54-87](), [cleanrl_utils/benchmark.py:92-99]()

### CI/CD Testing

The project maintains a rigorous testing suite via GitHub Actions to prevent regressions.

- **Environment Matrix**: Tests are run across Python 3.8, 3.9, and 3.10.
- **Scope**: Includes tests for `classic_control`, `atari`, `procgen`, `mujoco`, `envpool`, and `pettingzoo`.
- **Utility Tests**: Specifically validates the tuner and core utilities.

**Sources:** [.github/workflows/tests.yaml:9-13](), [.github/workflows/tests.yaml:41-44](), [.github/workflows/utils_test.yaml:1-33]()

---

## Child Pages

For detailed instructions on specific evaluation topics, refer to the following pages:

*   **[Running Benchmarks](#7.1)**: How to use `benchmark/*.sh` and the benchmark module for multi-seed runs.
*   **[Experiment Tracking](#7.2)**: Detailed setup for TensorBoard, W&B, and the `SummaryWriter` pattern.
*   **[Hyperparameter Tuning with Optuna](#7.3)**: Using the `Tuner` class for automated hyperparameter search.

**Sources:** [cleanrl_utils/tuner.py](), [docs/get-started/benchmark-utility.md:1-100]()

---

