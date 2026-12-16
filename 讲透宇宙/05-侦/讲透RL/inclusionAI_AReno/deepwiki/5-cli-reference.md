<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 5 CLI Reference · fetched 2026-11-13 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/cli/__init__.py](areno/cli/__init__.py)
- [areno/cli/diagnostics.py](areno/cli/diagnostics.py)
- [areno/cli/main.py](areno/cli/main.py)
- [areno/cli/serve.py](areno/cli/serve.py)
- [areno/cli/train.py](areno/cli/train.py)
- [docs/cli/diagnostics.rst](docs/cli/diagnostics.rst)
- [docs/cli/inference.rst](docs/cli/inference.rst)
- [tests/test_cli_diagnostics_cpu.py](tests/test_cli_diagnostics_cpu.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_serve_cli_cpu.py](tests/test_serve_cli_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)

</details>



The `areno` command-line interface provides a unified entry point for post-training, inference serving, and environment diagnostics. It is built using `click` and follows a lazy-loading pattern where heavy dependencies (like PyTorch and the Areno engine) are only imported when a specific subcommand is executed [areno/cli/main.py:14-33]().

## Command Overview

The CLI is organized into three primary functional areas:

| Command | Purpose | Primary Dependencies |
| :--- | :--- | :--- |
| `areno train` | Executes SFT, DPO, PPO, GRPO, or GSPO training loops. | `areno.api.Trainer`, `areno.engine` |
| `areno serve` | Starts an OpenAI-compatible FastAPI server. | `FastAPI`, `areno.engine` |
| `areno check` / `env` | Validates environment readiness and CUDA availability. | `subprocess`, `importlib.metadata` |

### Command Architecture

The following diagram illustrates how the CLI subcommands interface with the underlying `ArenoEngine` and the configuration model.

**CLI to Engine Mapping**
```mermaid
graph TD
    subgraph "CLI Layer"
        CLI["areno main"]
        T_CMD["areno train"]
        S_CMD["areno serve"]
        D_CMD["areno check/env"]
    end

    subgraph "Configuration Space"
        T_CFG["TrainerConfig / PolicyTrainerConfig"]
        R_CFG["RuntimeConfig"]
    end

    subgraph "Code Entity Space"
        API["areno.api.Trainer"]
        ENG["areno.engine.ArenoEngine"]
        FAST["FastAPI App"]
    end

    CLI --> T_CMD
    CLI --> S_CMD
    CLI --> D_CMD

    T_CMD --> T_CFG
    T_CFG --> API
    API --> ENG

    S_CMD --> R_CFG
    S_CMD --> FAST
    FAST --> ENG

    D_CMD -->|inspects| EXT["areno.accel._extension"]
```
Sources: [areno/cli/main.py:17-22](), [areno/cli/train.py:160-200](), [areno/cli/serve.py:159-194](), [areno/cli/diagnostics.py:71-107]()

---

## Shared Configuration Model

All CLI commands share a common approach to hardware and runtime configuration, primarily managed through the `RuntimeConfig` [areno/engine/config.py:17-24]().

### Hardware & Backend Selection
The CLI automatically detects hardware capabilities to select the optimal attention backend:
*   **Flash Attention:** Default for Ampere (sm80) and newer GPUs [areno/engine/config.py:121-135]().
*   **Native Attention:** Automatic fallback for older GPUs (e.g., Tesla T4) or models with unsupported dimensions (e.g., head_dim > 256) [areno/engine/config.py:104-120](), [areno/engine/config.py:136-152]().

### Parallelism Strategy
Commands that instantiate the engine require explicit parallelism settings:
*   `--tp-size`: The degree of Tensor Parallelism (sharding weights across GPUs).
*   `--world-size`: Total number of GPU ranks. The Data Parallel (DP) size is inferred as `world_size // tp_size` [areno/engine/config.py:88-94]().

---

## Subcommands

### areno train
The training CLI is the most complex entry point, supporting a wide array of post-training algorithms. It maps CLI flags to a hierarchy of configuration classes: `TrainerConfig` (SFT), `DPOTrainerConfig`, `PolicyTrainerConfig` (GRPO/GSPO), and `PPOTrainerConfig` [areno/cli/train.py:26-32]().

Options are grouped into logical sections for better usability:
*   **Basic:** Algorithm selection, checkpoint paths, and device counts.
*   **Rollout:** Generation parameters (temperature, top_p) and reward function paths.
*   **Train:** Optimizer settings (AdamW 8-bit), learning rates, and loss-specific constants (e.g., KL coefficient).
*   **Checkpoint:** Save intervals and output paths.

For details, see [areno train: Training CLI](#5.1).

### areno serve
This command launches a `FastAPI` application that implements a subset of the OpenAI Chat Completions API [areno/cli/serve.py:50-66](). It is designed for high-performance local inference, utilizing:
*   **Continuous Batching:** Requests with identical sampling parameters (captured in `BatchKey`) are merged into single engine execution steps [areno/cli/serve.py:96-111]().
*   **Persistent Rollout Session:** The engine keeps a rollout session open to reuse KV-cache blocks and CUDA graphs across requests [areno/cli/serve.py:208-216]().

For details, see [areno serve: Inference Server](#5.2).

### areno check / areno env
These diagnostic utilities are used to verify the environment without the overhead of loading heavy libraries.
*   `areno env`: Generates a report of Python, PyTorch, CUDA, and driver versions. It can emit JSON for automated support processing [areno/cli/diagnostics.py:38-45]().
*   `areno check`: Performs readiness validation, checking for the presence of the `areno_accel` CUDA extension and validating writable paths for logs and checkpoints [areno/cli/diagnostics.py:48-68]().

For details, see [areno check / areno env: Diagnostics CLI](#5.3).

---

## Natural Language to Code Mapping

To help developers navigate the CLI implementation, the following diagram maps user-facing concepts to specific code structures.

**CLI Mapping: Logic to Entity**
```mermaid
graph LR
    subgraph "Natural Language"
        ALGO["'--algo gspo'"]
        SERVE["'areno serve'"]
        ENV["'areno env --json'"]
    end

    subgraph "Code Entity"
        REG["Algorithm Registry"]
        FAST["FastAPI Instance"]
        COLL["collect_env()"]
    end

    subgraph "File Path"
        F_TRAIN["areno/cli/train.py"]
        F_SERVE["areno/cli/serve.py"]
        F_DIAG["areno/cli/diagnostics.py"]
    end

    ALGO --> REG
    REG --> F_TRAIN
    
    SERVE --> FAST
    FAST --> F_SERVE

    ENV --> COLL
    COLL --> F_DIAG
```
Sources: [areno/cli/train.py:24](), [areno/cli/serve.py:204](), [areno/cli/diagnostics.py:71]()

---

