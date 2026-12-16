<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 7 CLI and Run Orchestration · fetched 2026-11-24 -->

# CLI and Run Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/run_scheduler.py](googlehydrology/run_scheduler.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The OpenHydroNet codebase provides two primary entry points for interacting with the hydrological modeling pipeline: `run.py` for individual experiments and `run_scheduler.py` for managing large-scale batches across multiple GPUs. These tools orchestrate the entire lifecycle of an experiment, including configuration parsing, logging setup, data loading, and execution of training or evaluation logic.

### System Entry Points and Orchestration Logic

The orchestration layer bridges high-level user commands with the underlying functional modules like the `BaseTrainer` and `BaseTester`. 

#### Orchestration Flow Diagram
This diagram illustrates how the CLI entry points interact with the core system components to execute an experiment.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        RUN["googlehydrology/run.py"]
        SCHED["googlehydrology/run_scheduler.py"]
    end

    subgraph "Orchestration Layer"
        CONFIG["Config Object (utils/config.py)"]
        LOG["setup_logging (utils/logging_utils.py)"]
        DASK["Dask/PyTorch Runtime Setup"]
    end

    subgraph "Execution Logic"
        TRAIN["start_training (training/train.py)"]
        EVAL["start_evaluation (evaluation/evaluate.py)"]
    end

    SCHED -- "subprocess.Popen" --> RUN
    RUN -- "instantiates" --> CONFIG
    RUN -- "calls" --> LOG
    RUN -- "configures" --> DASK
    RUN -- "mode=train/finetune" --> TRAIN
    RUN -- "mode=evaluate/infer" --> EVAL
```
**Sources:** [googlehydrology/run.py:119-141](), [googlehydrology/run_scheduler.py:107-116]()

---

## run CLI (Single Experiment)

The `run.py` script is the main entry point for executing a single model lifecycle stage. It handles command-line argument parsing, initializes the global `Config` object, and sets up the execution environment (GPU/CPU, Dask threading, and logging).

### Supported Modes
The CLI supports several operational modes defined in `_get_args()` [googlehydrology/run.py:41-43]():
*   **`train`**: Starts a fresh training run using a provided YAML config.
*   **`continue_training`**: Resumes training from a specific run directory, optionally overriding parameters.
*   **`finetune`**: Loads a pre-trained model for fine-tuning on new data or specific model components.
*   **`evaluate`**: Runs inference on a specified period (train, validation, or test) and calculates hydrological metrics.
*   **`infer`**: Similar to evaluate, but optimized for generating predictions where observations might be missing.

### Environment Setup
Before execution, `run.py` configures:
1.  **Logging**: Initializes file and console logging via `setup_logging` [googlehydrology/run.py:87-91]().
2.  **Dask**: Configures the thread-based scheduler and swap memory settings for large dataset handling [googlehydrology/run.py:95-101]().
3.  **Reproducibility**: Captures the current git hash and stores uncommitted changes as a `.diff` file in the run directory [googlehydrology/utils/logging_utils.py:87-160]().

For detailed reference on arguments and wrapper functions, see **[run CLI (Single Experiment)](#7.1)**.

**Sources:** [googlehydrology/run.py:38-75](), [googlehydrology/run.py:78-143](), [googlehydrology/utils/logging_utils.py:43-84]()

---

## schedule-runs CLI (Multi-GPU Scheduler)

The `run_scheduler.py` script is a management utility designed for hyperparameter sweeps, cross-validation folds, or processing large batches of model evaluations. It acts as a wrapper that distributes individual `run.py` tasks across available hardware resources.

### Resource Management Logic
The scheduler maintains a `gpu_counter` to track the number of active processes on each physical GPU [googlehydrology/run_scheduler.py:87-88](). It uses a `while True` loop to:
1.  Identify the GPU with the fewest active runs [googlehydrology/run_scheduler.py:101]().
2.  Launch new `run.py` instances via `subprocess.Popen` until the `runs_per_gpu` limit is reached [googlehydrology/run_scheduler.py:112-116]().
3.  Monitor process completion using `process.poll()` and move completed YAML configs to a `processed/` folder [googlehydrology/run_scheduler.py:123-140]().

### Scheduler Entity Mapping
This diagram maps the scheduler's internal tracking logic to the physical execution of subprocesses.

```mermaid
graph LR
    subgraph "Scheduler State"
        PROC_LIST["processes (List of YAML/Dirs)"]
        GPU_COUNT["gpu_counter (numpy.zeros)"]
        RUNNING["running_processes (Dict)"]
    end

    subgraph "Subprocess Execution"
        CMD["run_command (python run.py ...)"]
        POPEN["subprocess.Popen"]
    end

    PROC_LIST -- "pop next" --> CMD
    GPU_COUNT -- "find min" --> CMD
    CMD -- "execute" --> POPEN
    POPEN -- "track" --> RUNNING
    RUNNING -- "poll() is not None" --> GPU_COUNT
```
**Sources:** [googlehydrology/run_scheduler.py:48-161]()

For details on managing multi-GPU workloads and directory structures, see **[schedule-runs CLI (Multi-GPU Scheduler)](#7.2)**.

**Sources:** [googlehydrology/run_scheduler.py:27-40](), [googlehydrology/run_scheduler.py:48-67]()

---

