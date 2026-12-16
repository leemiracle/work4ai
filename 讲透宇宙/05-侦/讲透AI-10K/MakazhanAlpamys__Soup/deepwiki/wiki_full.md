# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mailmap](.mailmap)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/training.md](docs/training.md)
- [pyproject.toml](pyproject.toml)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)

</details>



Soup is a local-first CLI designed to turn the complexity of LLM fine-tuning and post-training into a streamlined workflow. Its core philosophy centers on **Zero SSH** and **One Config** [README.md:73-74](), allowing developers to train models on hardware ranging from 4 GB laptop GPUs to 8-way H100 clusters [README.md:53-56]().

By consolidating the fragmented ecosystem of `transformers`, `peft`, `trl`, and `bitsandbytes` into a single tool, Soup automates infrastructure concerns like batch size discovery, GPU detection, and quantization [README.md:75]().

## Core Philosophy: Local-First & Efficient
Soup enables high-performance training on consumer hardware through advanced memory management techniques:
*   **Layer Streaming:** Keeps the frozen base model in RAM or on disk, feeding it to the GPU one layer at a time. This allows an 8B model to be fine-tuned on a 4 GB GPU [README.md:53-56]().
*   **Hardware-Aware Autopilot:** Automatically analyzes hardware to select optimal quantization, batch sizes, and LoRA ranks [CONTRIBUTING.md:121]().
*   **Integrated Quality Gates:** The `soup ship` command uses a "Ship Verdict" gate to verify model improvements against bundled benchmarks before deployment [CONTRIBUTING.md:121]().

## System Architecture
The following diagram illustrates how the high-level CLI commands map to the internal code entities and subsystems.

### CLI to Code Entity Mapping
```mermaid
graph TD
    subgraph "CLI Layer"
        A["soup train"] --> B["soup_cli.commands.train:train"]
        C["soup init"] --> D["soup_cli.commands.init"]
        E["soup serve"] --> F["soup_cli.commands.serve"]
        G["soup data"] --> H["soup_cli.commands.data"]
    end

    subgraph "Logic & Dispatch"
        B --> I["soup_cli.trainer.sft:SFTTrainerWrapper"]
        B --> J["soup_cli.trainer.dpo:DPOTrainerWrapper"]
        I --> K["soup_cli.utils.layer_stream:LayerBufferPool"]
        I --> L["soup_cli.utils.gpu:estimate_batch_size"]
    end

    subgraph "Data & Storage"
        H --> M["soup_cli.data.loader:load_dataset"]
        B --> N["soup_cli.experiment:ExperimentTracker"]
        N --> O[("experiments.db (SQLite)")]
    end

    subgraph "Hardware Interface"
        K --> P["bitsandbytes"]
        K --> Q["torch.cuda"]
    end
```
**Sources:** [src/soup_cli/cli.py:105-121](), [src/soup_cli/commands/train.py:169-180](), [src/soup_cli/trainer/sft.py:165-183](), [CONTRIBUTING.md:105-127]()

## Key Subsystems

### 1. Training Engine
The training engine dispatches tasks to specialized wrappers. It supports a wide array of paradigms including Supervised Fine-Tuning (SFT), Direct Preference Optimization (DPO), and Reinforcement Learning (GRPO/PPO) [CONTRIBUTING.md:110]().
*   **Hardware Fit Preflight:** Before training starts, `_hardware_fit_preflight` predicts peak VRAM usage to prevent OOM errors [src/soup_cli/commands/train.py:90-146]().
*   **Task Wrappers:** Each task (e.g., `SFTTrainerWrapper`) manages its own `TrainingArguments` and model loading logic [src/soup_cli/trainer/sft.py:165-183]().

### 2. Layer Streaming
A standout feature of Soup is the `stream_layers` capability. It allows training adapters (LoRA) without keeping the full base model in VRAM [README.md:116-122]().
*   **Stream Source:** Can be set to `auto`, `RAM`, or `disk` depending on available system memory [README.md:120]().
*   **Implementation:** Managed via the `StreamingSetupMixin` and `LayerBufferPool` [src/soup_cli/trainer/sft.py:165](), [CONTRIBUTING.md:121]().

### 3. Configuration & Schema
Soup uses a single `soup.yaml` file validated by **Pydantic v2** [CONTRIBUTING.md:75](). The schema ensures mutual exclusivity between different PEFT methods like LoRA, DoRA, and VeRA [src/soup_cli/config/schema.py:130-146]().
*   **Base Model:** Defined in the `base` field [src/soup_cli/config/schema.py:51]().
*   **Training Knobs:** Includes `learning_rate`, `batch_size`, and `quantization` [README.md:116-122]().

### 4. Data Engineering & Evaluation
The data pipeline handles ingestion, normalization, and synthetic generation [CONTRIBUTING.md:109](). Post-training, the `eval` subsystem provides diagnostic probes to detect failure modes like mode collapse or forgetting [CONTRIBUTING.md:121]().

### 5. Serving & Export
Models can be served via multiple backends (`vLLM`, `SGLang`, `transformers`) or exported to formats like GGUF, ONNX, and TensorRT-LLM for production deployment [CONTRIBUTING.md:121](), [pyproject.toml:119-132]().

## Code Entity Relationship
The following diagram shows the relationship between the core configuration and the execution components.

```mermaid
graph LR
    subgraph "Configuration"
        Config["soup_cli.config.schema:SoupConfig"]
        Lora["soup_cli.config.schema:LoraConfig"]
        TrainCfg["soup_cli.config.schema:TrainingConfig"]
    end

    subgraph "Execution"
        Wrapper["soup_cli.trainer.sft:SFTTrainerWrapper"]
        Stream["soup_cli.utils.layer_stream:StreamingSetupMixin"]
        Disp["soup_cli.monitoring.display:TrainingDisplay"]
    end

    Config --> Lora
    Config --> TrainCfg
    Wrapper -- "inherits" --> Stream
    Wrapper -- "uses" --> Config
    Wrapper -- "updates" --> Disp
```
**Sources:** [src/soup_cli/config/schema.py:36-130](), [src/soup_cli/trainer/sft.py:165-183](), [src/soup_cli/commands/train.py:18-19]()

## Further Exploration
For detailed technical documentation on specific subsystems, refer to the child pages:

*   **[Getting Started](#1.1)**: Installation, environment setup, and your first `soup init`.
*   **[Configuration Schema (SoupConfig)](#1.2)**: Comprehensive guide to the YAML fields and Pydantic validation.
*   **[CLI Command Reference](#1.3)**: Detailed breakdown of all `soup` commands and flags.

**Sources:**
- [README.md:1-122]()
- [pyproject.toml:1-145]()
- [CONTRIBUTING.md:1-127]()
- [src/soup_cli/config/schema.py:1-171]()
- [src/soup_cli/trainer/sft.py:1-183]()
- [src/soup_cli/commands/train.py:1-169]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [examples/README.md](examples/README.md)
- [examples/configs/dpo_chat.yaml](examples/configs/dpo_chat.yaml)
- [examples/configs/dpo_example.yaml](examples/configs/dpo_example.yaml)
- [examples/configs/grpo_reasoning.yaml](examples/configs/grpo_reasoning.yaml)
- [examples/configs/rlhf_step1_sft.yaml](examples/configs/rlhf_step1_sft.yaml)
- [examples/configs/rlhf_step2_reward.yaml](examples/configs/rlhf_step2_reward.yaml)
- [examples/configs/rlhf_step3_ppo.yaml](examples/configs/rlhf_step3_ppo.yaml)
- [examples/configs/sft_basic.yaml](examples/configs/sft_basic.yaml)
- [examples/configs/vision_llama.yaml](examples/configs/vision_llama.yaml)
- [examples/data/README.md](examples/data/README.md)
- [examples/data/dpo_sample.jsonl](examples/data/dpo_sample.jsonl)
- [examples/synthetic_workflow.md](examples/synthetic_workflow.md)
- [examples/synthetic_workflow.yaml](examples/synthetic_workflow.yaml)
- [pyproject.toml](pyproject.toml)
- [src/soup_cli/py.typed](src/soup_cli/py.typed)
- [tests/test_bugfixes.py](tests/test_bugfixes.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)
- [tests/test_dpo_example.py](tests/test_dpo_example.py)

</details>



Soup is a local-first CLI designed to simplify the LLM fine-tuning workflow into a single command and a single configuration file. It handles infrastructure complexities such as batch size optimization, GPU detection, and quantization automatically, allowing developers to focus on model quality rather than environment orchestration [README.md:8-9, 68-77]().

## Installation

Soup is distributed via PyPI and follows a tiered installation model to keep the base CLI lightweight.

### 1. Python Environment
Soup requires **Python 3.10, 3.11, or 3.12** [pyproject.toml:11-17](). The version is strictly capped below 3.13 to prevent loader crashes with unvalidated Torch wheels [pyproject.toml:12-14]().

### 2. Install Options
*   **Light CLI:** For data inspection, registry management, and configuration validation.
    ```bash
    pip install soup-cli
    ```
*   **Training Stack:** Includes PyTorch, Transformers, PEFT, TRL, and bitsandbytes.
    ```bash
    pip install "soup-cli[train]"
    ```
*   **Full Suite:** Includes serving (vLLM/SGLang), UI, and advanced data engineering tools.
    ```bash
    pip install "soup-cli[all]"
    ```

### 3. Development Setup
For contributors, Soup should be installed in editable mode with development dependencies to enable testing and linting tools [CONTRIBUTING.md:20-24]().
```bash
git clone https://github.com/MakazhanAlpamys/Soup.git
cd Soup
pip install -e ".[dev]"
```

Sources: [pyproject.toml:11-46](), [README.md:47-51](), [CONTRIBUTING.md:9-24]()

## Environment Setup

Soup enforces specific environment configurations to ensure cross-platform consistency, particularly for Windows users.

*   **UTF-8 Mode:** The CLI forces `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` in its CI and subprocess executions to prevent `UnicodeEncodeError` when rendering Rich console output or processing upstream packages [tests/test_cli_subprocess.py:34-37](), [.github/workflows/ci.yml:58-64]().
*   **GPU Detection:** Soup uses `torch.cuda.is_available()` and `torch.cuda.is_bf16_supported()` to determine the optimal compute dtype (falling back to `float32` on CPU) [tests/test_bugfixes.py:103-129]().
*   **Path Safety:** The system implements `enforce_under_cwd_and_no_symlink` to prevent path traversal during data ingestion [SECURITY.md:38-39]().

### Hardware-to-Code Mapping
The following diagram illustrates how Soup maps physical hardware constraints to specific code entities during initialization.

**Diagram: Hardware Sensing to Code Configuration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Does it fit in VRAM?'"]
        B["'Use my RTX 3050'"]
        C["'Train Llama-3'"]
    end

    subgraph "Code Entity Space"
        A --> D["hardware_fit.py"]
        D --> E["estimate_stream_peak_vram()"]
        B --> F["gpu.py"]
        F --> G["get_compute_dtype()"]
        C --> H["SoupConfig.base"]
        H --> I["SFTTrainerWrapper.setup()"]
    end
    
    E --> J["pre-flight gate"]
    G --> K["torch_dtype"]
```
Sources: [tests/test_bugfixes.py:103-129](), [README.md:53-56](), [CONTRIBUTING.md:121-122]()

## Initializing a Project: `soup init`

The `soup init` command generates a starter `soup.yaml` and optional manifest files based on predefined templates.

### Usage
```bash
soup init --template chat
```

### Available Templates
Soup includes 21 built-in templates covering various tasks and compliance requirements:
*   **Tasks:** `sft`, `dpo`, `grpo`, `ppo`, `kto`, `orpo`, `simpo`, `pretrain`, `vision`, `audio`, `embedding`.
*   **Domains:** `medical`, `code`, `reasoning`.
*   **Compliance:** `eu-ai-act`, `hipaa`, `soc2`, `sr-11-7`.

Sources: [examples/README.md:100-120](), [CONTRIBUTING.md:122]()

## Minimal Configuration Shape

A minimal `soup.yaml` defines the model, the task, the data source, and the training method.

```yaml
# soup.yaml
base: "tiny-gpt2"        # Model ID or path
task: "sft"              # Task type (SFT, DPO, etc.)
data:
  train: "./data.jsonl"  # Path to training data
training:
  learning_rate: 5e-5
  batch_size: 4
  lora:
    r: 16                # LoRA rank (set to 0 for full fine-tuning)
```

### Key Configuration Sections
1.  **`base`**: The Hugging Face model ID or local path [tests/test_dpo_example.py:36]().
2.  **`task`**: Defines which `TrainerWrapper` is instantiated (e.g., `SFTTrainerWrapper`, `PPOTrainerWrapper`) [tests/test_bugfixes.py:75-79](), [CONTRIBUTING.md:110]().
3.  **`data`**: Configures data formats. Soup auto-detects formats like Alpaca, ShareGPT, and ChatML [examples/README.md:145-155]().
4.  **`training`**: Controls the training engine, including `stream_layers` for VRAM efficiency and `quantization` (e.g., `4bit`/NF4) [README.md:116-122]().

Sources: [README.md:114-122](), [tests/test_dpo_example.py:30-56](), [examples/README.md:54-58]()

## Walkthrough: First Run (Smoke Test)

Soup provides an `examples/` directory with runnable fixtures to verify the installation.

### 1. Data Inspection
Before training, verify the dataset shape:
```bash
soup data inspect examples/data/alpaca_tiny.jsonl
```
This calls `detect_format` and `validate_and_stats` to ensure the data is compatible with the selected task [examples/README.md:159-174](), [tests/test_dpo_example.py:81-88]().

### 2. Running a Smoke Test
Run a minimal SFT job using the TinyLlama fixture:
```bash
soup train --config examples/configs/sft_basic.yaml
```
This executes the `train` command which performs a **pre-flight check** to estimate peak VRAM before loading the model [examples/README.md:49-51]().

### Data Flow during `soup train`
The following diagram traces the flow from the CLI command to the training loop.

**Diagram: CLI Command to Training Loop**
```mermaid
graph LR
    subgraph "CLI Layer"
        CLI["cli.py"] --> CMD["commands/train.py"]
    end

    subgraph "Config & Validation"
        CMD --> LOAD["loader.py: load_config()"]
        LOAD --> SCH["schema.py: SoupConfig"]
    end

    subgraph "Engine Dispatch"
        SCH --> DISP["trainer/wrapper_factory"]
        DISP --> SFT["SFTTrainerWrapper"]
        DISP --> DPO["DPOTrainerWrapper"]
    end

    subgraph "Execution"
        SFT --> PRE["hardware_fit: preflight()"]
        PRE --> LOOP["Trainer.train()"]
    end
```
Sources: [CONTRIBUTING.md:105-110](), [tests/test_dpo_example.py:24-37](), [examples/README.md:49-51]()

## Common First-Run Issues

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| `UnicodeEncodeError` | Windows default encoding (cp1252) | Ensure `PYTHONUTF8=1` is set in the environment [tests/test_bugfixes.py:10-14](). |
| `ImportError: torch` | Missing `[train]` extra | Re-install using `pip install "soup-cli[train]"` [pyproject.toml:30-33](). |
| Pre-flight refusal | Predicted VRAM exceeds capacity | Enable `stream_layers: true` or reduce `batch_size` [README.md:53-56, 116-122](). |
| Quantization warning | Training on CPU | Soup auto-disables quantization on CPU as it is not supported by bitsandbytes [tests/test_bugfixes.py:168-177](). |
| 429 Client Error | HF Hub rate limiting | Use the built-in retry logic or warm the cache using `snapshot_download` [ .github/workflows/ci.yml:92-107](). |

Sources: [README.md:53-59](), [tests/test_bugfixes.py:10-14, 168-177](), [.github/workflows/ci.yml:58-64, 92-107]()

---

# Page: Configuration Schema (SoupConfig)

# Configuration Schema (SoupConfig)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [docs/training.md](docs/training.md)
- [pyproject.toml](pyproject.toml)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)

</details>



The `SoupConfig` class serves as the single source of truth for all Soup operations, providing a structured, validated, and type-safe interface for LLM fine-tuning and post-training. Built on **Pydantic v2**, it enforces strict validation rules, mutual exclusivity between training methods, and hardware-aware constraints.

## Architecture and Data Flow

Configuration in Soup flows from a YAML file (`soup.yaml`) or CLI overrides into a validated `SoupConfig` object. This object is then consumed by task-specific trainers (e.g., `SFTTrainerWrapper`) to instantiate HuggingFace, PEFT, and TRL components.

### Natural Language to Code Mapping
The following diagram maps high-level user concepts to the underlying Pydantic models and logic within the codebase.

**Config Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserYaml["soup.yaml"]
        CliFlag["--replay-ratio"]
    end

    subgraph "Code Entity Space (src/soup_cli/config/schema.py)"
        SC["SoupConfig (BaseModel)"]
        BC["BaseConfig"]
        TC["TrainingConfig"]
        DC["DataConfig"]
        LC["LoraConfig"]
        OC["OutputConfig"]
    end

    UserYaml -->|Parsed by load_config| SC
    CliFlag -->|Override| DC
    SC --> BC
    SC --> TC
    SC --> DC
    SC --> OC
    TC --> LC
```
Sources: [src/soup_cli/config/schema.py:1-400](), [src/soup_cli/commands/train.py:16-16]()

## Top-Level Sections

### `base` (BaseConfig)
Defines the starting point for training.
*   `model_id`: The HuggingFace Hub ID or local path to the base model.
*   `model_type`: Literal specifying the architecture (e.g., `causal`, `vision`, `asr`).

### `task`
A top-level field (Literal) defining the training objective. Soup supports 18+ tasks including `sft`, `dpo`, `grpo`, `ppo`, `kto`, `orpo`, `simpo`, `reward_model`, and `unlearn` [src/soup_cli/config/schema.py:1000-1050]().

### `data` (DataConfig)
Manages dataset ingestion and preprocessing.
*   **Replay Buffer**: `replay` and `replay_ratio` fields allow for continual learning by interleaving old data to prevent catastrophic forgetting [src/soup_cli/commands/train.py:17-17]().
*   **Format Auto-detection**: Supports `alpaca`, `sharegpt`, `chatml`, and `pre_tokenized` [src/soup_cli/trainer/sft.py:112-162]().

### `training` (TrainingConfig)
Controls the optimization process and hardware utilization.
*   **Quantization**: Supports `none`, `4bit` (NF4), and `8bit` [src/soup_cli/config/schema.py:500-550]().
*   **Layer Streaming**: Enabled via `stream_layers: true`. This bounded VRAM mode streams frozen layers from RAM/Disk, requiring specific validation for buffer sizes [src/soup_cli/config/schema.py:8-20]().
*   **Reproducibility**: `seed` and `data_seed` fields. `seed` defaults to 42 for weight init, while `data_seed` manages row permutation [src/soup_cli/trainer/sft.py:25-34]().

### `lora` (LoraConfig)
Configures Parameter-Efficient Fine-Tuning (PEFT).
*   **Full Fine-Tuning**: Triggered by setting `r: 0` [src/soup_cli/config/schema.py:37-53]().
*   **Variants**: Mutually exclusive flags for `use_dora`, `use_vera`, and `use_olora` [src/soup_cli/config/schema.py:130-146]().

## Validation and Logic

Soup employs complex field and model validators to ensure configuration sanity before the GPU is engaged.

### Mutual Exclusivity Rules
The `LoraConfig` class uses a `model_validator(mode="after")` named `_validate_peft_exclusivity` to ensure that only one advanced PEFT method (DoRA, VeRA, OLoRA) is active at a time [src/soup_cli/config/schema.py:130-146]().

### Hardware-Fit Preflight
Before training starts, the `_hardware_fit_preflight` function in `commands/train.py` uses the config to predict peak VRAM usage. It calculates the sum of weights, optimizer states, gradients, and activations [src/soup_cli/commands/train.py:90-146]().

**Hardware Validation Logic**
```mermaid
graph TD
    Start["soup train"] --> Load["load_config()"]
    Load --> Validate["Pydantic Validation (schema.py)"]
    Validate --> HWGate["_hardware_fit_preflight()"]
    HWGate -->|VRAM > Available| Error["Hardware-fit gate (Exit 1)"]
    HWGate -->|VRAM < Available| Launch["SFTTrainerWrapper.setup()"]
    Launch --> Seed["apply_training_seed()"]
```
Sources: [src/soup_cli/commands/train.py:90-146](), [src/soup_cli/trainer/sft.py:19-19]()

### ReDoS Protection
To prevent Regular Expression Denial of Service (ReDoS) attacks via shared configs, the schema rejects nested-unbounded-quantifier regexes in `unfrozen_parameters` patterns using the `_UNFROZEN_REDOS_RE` validator [src/soup_cli/config/schema.py:26-33]().

## Loading and Overrides
Configuration is loaded via `load_config`, which merges the YAML file with CLI-provided overrides.

1.  **YAML Parsing**: `pyyaml` loads the raw file.
2.  **CLI Overrides**: Flags like `--replay-ratio` are injected into the dictionary [src/soup_cli/commands/train.py:148-166]().
3.  **Pydantic Instantiation**: The merged dictionary is passed to `SoupConfig(**data)`, triggering all field validators.
4.  **Task Dispatch**: The validated object is passed to the appropriate wrapper (e.g., `SFTTrainerWrapper`) [src/soup_cli/commands/train.py:19-19]().

Sources:
* `src/soup_cli/config/schema.py`: Definition of `SoupConfig`, `LoraConfig`, and ReDoS guards.
* `src/soup_cli/commands/train.py`: CLI override logic and hardware-fit preflight.
* `src/soup_cli/trainer/sft.py`: Implementation of seeding and data loading based on config.
* `pyproject.toml`: Pydantic and PyYAML dependency versions.

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/backends-and-ops.md](docs/backends-and-ops.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [pyproject.toml](pyproject.toml)
- [src/soup_cli/trainer/mlx_routing.py](src/soup_cli/trainer/mlx_routing.py)
- [src/soup_cli/trainer/mlx_sft.py](src/soup_cli/trainer/mlx_sft.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_mlx_dispatch.py](tests/test_mlx_dispatch.py)
- [tests/test_review_fixes_v07133.py](tests/test_review_fixes_v07133.py)

</details>



The `soup` CLI is the primary interface for the Soup ecosystem, providing a unified entry point for the entire LLM lifecycle. It is built using `typer` and `rich` to provide a responsive, documented, and visually informative terminal experience [pyproject.toml:35-36](). The CLI follows a "heavy-dependency lazy-loading" pattern, where intensive libraries like `torch` or `transformers` are only imported within command functions to maintain sub-second startup times for metadata and data-tooling commands [CONTRIBUTING.md:74-78]().

### CLI Architecture and Dispatch
The CLI uses a hierarchical command structure routed through `src/soup_cli/cli.py` [CONTRIBUTING.md:106](). Commands are grouped into functional areas such as training, evaluation, and data engineering.

**Command Routing and Data Flow**
The diagram below illustrates how a `soup` command (e.g., `soup train`) is dispatched from the shell to specific implementation logic.

**Soup CLI Dispatch Logic**
```mermaid
graph TD
    subgraph "User Space"
        User["Shell Command: soup train --config soup.yaml"]
    end

    subgraph "Entry Space (src/soup_cli/cli.py)"
        App["typer.Typer(app)"]
        Loader["loader.load_config()"]
    end

    subgraph "Task Space (src/soup_cli/commands/)"
        TrainCmd["train.py: train_command()"]
        DataCmd["data_tools.py: data_inspect()"]
        EvalCmd["eval.py: eval_benchmark()"]
    end

    subgraph "Execution Space (src/soup_cli/trainer/)"
        Dispatcher["trainer/dispatch.py"]
        SFT["SFTTrainerWrapper"]
        DPO["DPOTrainerWrapper"]
    end

    User --> App
    App --> Loader
    Loader --> TrainCmd
    TrainCmd --> Dispatcher
    Dispatcher --> SFT
    Dispatcher --> DPO
```
Sources: [src/soup_cli/cli.py:105-107](), [src/soup_cli/config/loader.py:108](), [CONTRIBUTING.md:105-110]().

---

### Core Lifecycle Commands

#### `soup init`
Initializes a new project by generating a `soup.yaml` configuration file from a template.
*   **Templates:** Supports `chat`, `code`, `audio`, and compliance-specific templates like `hipaa`, `soc2`, and `eu-ai-act` [docs/commands.md:10-11]().
*   **Implementation:** Loads YAML and manifest files from `src/soup_cli/templates/` [CONTRIBUTING.md:122]().

#### `soup train`
The primary command for starting model training. It dispatches to specific wrappers (SFT, DPO, GRPO, etc.) based on the `task` field in `soup.yaml`.
*   **Key Flags:**
    *   `--config`: Path to the YAML configuration [docs/commands.md:15]().
    *   `--gpus`: Multi-GPU launch hint (`auto` or integer) [docs/commands.md:20]().
    *   `--stream-layers`: Enables BETA layer streaming to train large models on low-VRAM hardware [docs/commands.md:36]().
    *   `--cloud modal`: Renders a `Modal.com` app for serverless training [docs/commands.md:25]().

#### `soup serve`
Launches an OpenAI-compatible API server.
*   **Backends:** Supports `transformers`, `vllm`, `sglang`, and `mii` [docs/commands.md:63-66]().
*   **Features:** Includes structured output (JSON/Regex), speculative decoding, and a live dashboard [docs/commands.md:67-72]().

---

### Data and Evaluation Commands

#### `soup data` Subcommand Group
Tools for inspecting, validating, and cleaning datasets.
*   **`inspect` / `validate`:** Basic format checking and statistics [docs/commands.md:81-82]().
*   **`doctor`:** Deep chat-template compatibility report and token masking visualization [docs/commands.md:83-84]().
*   **`dedup --semantic`:** Uses embedding cosine similarity to remove reworded duplicates that lexical MinHash misses [docs/data.md:35-46]().
*   **`topics`:** Clusters data and labels them with emergent terms via c-TF-IDF [docs/data.md:82-91]().

#### `soup eval` Subcommand Group
A comprehensive suite for model verification.
*   **`benchmark`:** Runs standard suites (MMLU, etc.) [docs/commands.md:53]().
*   **`judge`:** Uses an LLM-as-a-judge to score target responses [docs/commands.md:55]().
*   **`gate`:** Runs an eval-gate suite that can block training or deployment based on performance [docs/commands.md:60]().

---

### Management and Governance Commands

#### `soup adapters` Subcommand Group
Manages LoRA adapters with Git-like operations.
*   **`merge`:** Merges adapters into base models. Supports evolutionary merging via `cmaes` to find optimal weight blends [docs/adapters-and-governance.md:36-41]().
*   **`sign` / `verify`:** Uses Ed25519 for adapter provenance [docs/adapters-and-governance.md:23]().
*   **`bisect`:** Binary-searches training history to find the exact step where a regression occurred [docs/adapters-and-governance.md:82-88]().

#### `soup registry` and `soup ship`
*   **`registry`:** Manages the SQLite-backed model registry for lineage tracking [CONTRIBUTING.md:117]().
*   **`ship`:** Performs a final "Ship Verdict" based on task performance and safety benchmarks [docs/evaluation.md:17]().

---

### Specialized Diagnostic Commands

#### `soup diagnose`
Generates a post-training report card checking for six failure modes: forgetting, refusal, format drift, mode collapse, memorization, and contamination [docs/commands.md:62]().

#### `soup autopilot`
A zero-config decision engine. It analyzes a base model, dataset, and goal (e.g., `chat`, `reasoning`) to automatically generate an optimized `soup.yaml` [docs/backends-and-ops.md:53-61]().

**Command Logic and Resource Association**
The diagram below bridges CLI commands to the underlying code entities and data stores.

**CLI to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Layer"
        C_Train["soup train"]
        C_Data["soup data"]
        C_Adapters["soup adapters"]
        C_Registry["soup registry"]
    end

    subgraph "Logic Layer (Code Entities)"
        L_SFT["SFTTrainerWrapper"]
        L_Dedup["MinHash / SemanticDedup"]
        L_Merge["adapter_merge.py"]
        L_Store["RegistryStore (SQLite)"]
    end

    subgraph "Storage Layer"
        S_Model["Model Artifacts"]
        S_DB["experiment.db"]
        S_Registry["registry.db"]
    end

    C_Train --> L_SFT
    C_Data --> L_Dedup
    C_Adapters --> L_Merge
    C_Registry --> L_Store

    L_SFT --> S_Model
    L_SFT --> S_DB
    L_Store --> S_Registry
    L_Merge --> S_Model
```
Sources: [CONTRIBUTING.md:105-121](), [docs/adapters-and-governance.md:14](), [README.md:115-122]().

---

### Command Summary Table

| Command Group | Purpose | Key Function/Class |
| :--- | :--- | :--- |
| `train` | Dispatches training tasks | `trainer/dispatch.py` |
| `serve` | OpenAI-compatible inference | `commands/serve.py` |
| `data` | Ingestion and quality engineering | `data/loader.py`, `data/quality.py` |
| `eval` | Performance and safety gates | `eval/judge.py`, `eval/benchmarks.py` |
| `export` | Format conversion (GGUF, ONNX) | `commands/export.py` |
| `adapters` | LoRA arithmetic and management | `utils/adapter_merge.py` |
| `registry` | Lineage and artifact tracking | `registry/store.py` |
| `ship` | Final deployment verdict | `commands/ship.py` |
| `mcp` | IDE agent integration | `mcp/server.py` |

Sources: [CONTRIBUTING.md:105-121](), [docs/commands.md:1-100]().

---

# Page: Training Engine

# Training Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [docs/training.md](docs/training.md)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/classifier.py](src/soup_cli/trainer/classifier.py)
- [src/soup_cli/trainer/grpo.py](src/soup_cli/trainer/grpo.py)
- [src/soup_cli/trainer/ppo.py](src/soup_cli/trainer/ppo.py)
- [src/soup_cli/trainer/pretrain.py](src/soup_cli/trainer/pretrain.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)

</details>



The Soup training engine is a high-level orchestration layer that abstracts complex LLM training paradigms into a unified configuration-driven workflow. It manages the entire lifecycle of a training run—from hardware-aware preflight checks and multi-GPU dispatching to the execution of task-specific trainer wrappers.

The engine is designed to be "local-first," providing consumer-grade GPU optimizations like **Layer Streaming** alongside enterprise features like **DeepSpeed ZeRO-3** and **FSDP2** [CHANGELOG.md:78-84]().

### Training Dispatch Architecture

When `soup train` is invoked, the system validates the `SoupConfig` and determines the appropriate `TrainerWrapper` based on the `task` and `backend` fields.

```mermaid
graph TD
    CLI["soup train --config soup.yaml"] --> Loader["load_config()"]
    Loader --> Preflight["_hardware_fit_preflight()"]
    Preflight --> Dispatcher{"Task Dispatcher"}
    
    subgraph Wrappers ["Trainer Wrappers"]
        Dispatcher -->|"task: sft"| SFT["SFTTrainerWrapper"]
        Dispatcher -->|"task: dpo/orpo/..."| Pref["PreferenceTrainerWrapper"]
        Dispatcher -->|"task: grpo/ppo"| RL["RLTrainerWrapper"]
        Dispatcher -->|"task: pretrain"| PT["PretrainTrainerWrapper"]
        Dispatcher -->|"task: classifier"| CLS["ClassifierTrainerWrapper"]
    end

    SFT --> Lifecycle["Trainer Lifecycle: setup -> train -> save"]
    Pref --> Lifecycle
    RL --> Lifecycle
```
**Sources:** [src/soup_cli/commands/train.py:16-20](), [src/soup_cli/trainer/sft.py:165-183](), [src/soup_cli/trainer/grpo.py:161-170]()

---

### Hardware-Fit Preflight Gate
Before allocating VRAM, Soup runs a static analytical predictor to estimate peak memory usage. This gate prevents "instant OOMs" by calculating the requirements for weights, optimizer states, gradients, and activations based on the model size, sequence length, and bit-depth [src/soup_cli/commands/train.py:127-143]().

| Component | Calculation Basis |
| :--- | :--- |
| **Weights** | Model parameters (B) × precision (bytes) |
| **Optimizer** | Selected `training.optimizer` (e.g., AdamW 8-bit vs 32-bit) |
| **Activations** | `data.max_length` × `training.batch_size` |
| **PEFT** | LoRA rank `r` vs full fine-tuning |

Users can bypass this gate using the `--allow-oom-attempt` flag [src/soup_cli/commands/train.py:90-95](). Note that this gate is automatically skipped when **Layer Streaming** is enabled, as streaming bounds peak VRAM to a single decoder layer [src/soup_cli/commands/train.py:102-103]().

**Sources:** [src/soup_cli/commands/train.py:37-88](), [src/soup_cli/commands/train.py:115-146]()

---

### Multi-GPU and Re-execution
Soup handles multi-GPU orchestration by re-executing itself through `accelerate launch` [CHANGELOG.md:95-98](). 

*   **GPU Selection:** Controlled via `--gpus auto|N`.
*   **Distributed Backends:** Supports **FSDP2** (`full_shard`) and **DeepSpeed** (ZeRO-2, ZeRO-3, and ZeRO++ with quantized communications) [docs/commands.md:18-19]().
*   **Offloading:** Supports ZeRO-3 with CPU parameter offloading (`--deepspeed zero3_offload`) to train models exceeding total VRAM [CHANGELOG.md:78-82]().

**Sources:** [src/soup_cli/commands/train.py:90-103](), [docs/commands.md:18-20]()

---

### The Trainer Lifecycle
Each task wrapper follows a standard internal lifecycle to ensure consistent experiment tracking and artifact generation.

1.  **`setup()`**: Applies `training.seed` to the global RNG and torch generators before model loading to ensure deterministic LoRA initialization [CHANGELOG.md:19-34](). Loads the model via `transformers`, `unsloth`, or `mlx` backends.
2.  **`prepare_data()`**: Handles format normalization, tokenization, and optional **Multipack FFD bin-packing** to eliminate padding waste [docs/peft-and-efficiency.md:95-103]().
3.  **`train()`**: Executes the main loop, managing gradient accumulation, checkpointing, and logging to TensorBoard or Weights & Biases.
4.  **`on_train_end()`**: Handles adapter merging, model export (GGUF/ONNX), and `ShipVerdict` evaluation gates.

**Sources:** [src/soup_cli/trainer/sft.py:165-183](), [CHANGELOG.md:64-72](), [docs/peft-and-efficiency.md:112-114]()

---

### Training Paradigms (Child Pages)

#### [Supervised Fine-Tuning (SFT)](#2.1)
The primary entry point for instruction tuning. Supports vision/multimodal models, **Multipack** sampling, and **Spectrum** targeted fine-tuning. For details, see [Supervised Fine-Tuning (SFT)](#2.1).

#### [Preference Optimization (DPO, ORPO, SimPO, KTO, IPO, BCO)](#2.2)
Direct alignment from human preferences without reinforcement learning. Includes **DPO**, **ORPO**, **SimPO**, and **KTO**. For details, see [Preference Optimization (DPO, ORPO, SimPO, KTO, IPO, BCO)](#2.2).

#### [Reinforcement Learning (GRPO, PPO, RLVR)](#2.3)
Advanced alignment for reasoning tasks. Features **GRPO** (Group Relative Policy Optimization) which eliminates the need for a critic model, and **RLVR** for verifiable reward environments (e.g., code execution). For details, see [Reinforcement Learning (GRPO, PPO, RLVR)](#2.3).

#### [Reward Hacking Detection and Mitigation](#2.4)
A closed-loop system that monitors for "reward hacking" (where the model exploits reward functions). Uses **InfoRM** detectors and PID controllers to adjust KL-penalty or rollback checkpoints. For details, see [Reward Hacking Detection and Mitigation](#2.4).

#### [Specialised Training Tasks](#2.5)
Support for non-text tasks including **ASR** (Whisper), **TTS**, **Sequence Classification**, and **Process Reward Model (PRM)** training. For details, see [Specialised Training Tasks](#2.5).

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/training.md](docs/training.md)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)
- [src/soup_cli/utils/data_pipeline.py](src/soup_cli/utils/data_pipeline.py)
- [tests/test_issue341_seed_and_fullft.py](tests/test_issue341_seed_and_fullft.py)
- [tests/test_trainer_init.py](tests/test_trainer_init.py)

</details>



Supervised Fine-Tuning (SFT) is the primary task for adapting a base language model to follow instructions or learn specific conversational patterns. In the Soup CLI, this is orchestrated by the `SFTTrainerWrapper`, which integrates HuggingFace `transformers`, `peft`, and `trl` into a unified training pipeline `[src/soup_cli/trainer/sft.py:165-183]()`.

### Core Architecture and Lifecycle

The `SFTTrainerWrapper` manages the full training lifecycle, from model loading and dataset preparation to the final execution of the training loop. It inherits from `StreamingSetupMixin` to support VRAM-efficient layer streaming `[src/soup_cli/trainer/sft.py:165]()`.

#### Training Lifecycle Data Flow
The following diagram illustrates the progression from configuration to the active training state within the `SFTTrainerWrapper`.

**Diagram: SFT Training Lifecycle**
```mermaid
graph TD
    subgraph "Initialization Space"
        CONFIG["SoupConfig"] -- "init" --> WRAPPER["SFTTrainerWrapper"]
        WRAPPER -- "setup()" --> SEED["apply_training_seed"]
    end

    subgraph "Model Loading Space"
        SEED -- "backend: transformers" --> TRANS["_setup_transformers"]
        SEED -- "backend: unsloth" --> UNSLOTH["_setup_unsloth"]
        TRANS -- "quantization: 4bit" --> QLORA["prepare_model_for_kbit_training"]
        QLORA -- "lora.r > 0" --> PEFT["get_peft_model"]
        TRANS -- "lora.r: 0" --> FULLFT["Full Fine-Tuning Path"]
    end

    subgraph "Data & Execution Space"
        PEFT -- "format: pre_tokenized" --> PRETOK["_maybe_load_pretokenized"]
        PEFT -- "multipack: true" --> PACK["ConstantLengthDataset"]
        PACK -- "dispatch" --> TRAINER["trl.SFTTrainer"]
        TRAINER -- "train()" --> ARTIFACTS["Adapter/Model Output"]
    end

    style FULLFT stroke-dasharray: 5 5
```
**Sources:** `[src/soup_cli/trainer/sft.py:165-220]()`, `[src/soup_cli/trainer/sft.py:382-415]()`, `[src/soup_cli/trainer/sft.py:94-162]()`.

### Model Loading Paths

Soup supports four distinct loading paths for SFT, determined by the `backend` and `modality` settings in the configuration.

| Path | Backend | Modality | Description |
| :--- | :--- | :--- | :--- |
| **Transformers** | `transformers` | `text` | Standard HF path supporting PEFT, Spectrum, and full FT `[src/soup_cli/trainer/sft.py:382]()`. |
| **Unsloth** | `unsloth` | `text` | Optimized kernels for faster training on supported architectures `[src/soup_cli/trainer/sft.py:644]()`. |
| **Vision** | `transformers` | `vision` | Multimodal path for Idefics, LLaVA, and Qwen2-VL `[src/soup_cli/trainer/sft.py:284]()`. |
| **MLX** | `mlx` | `text` | Native Apple Silicon training via `mlx-lm` `[CHANGELOG.md:17-18]()`. |

#### Vision and Multimodal Support
For vision tasks, the wrapper handles the complexity of `ProcessorMixin` objects. It includes a specific fix to mirror a vision processor's nested tokenizer attributes (like `pad_token` and `eos_token`) onto the processor itself, ensuring compatibility with `trl.SFTTrainer` `[src/soup_cli/trainer/sft.py:48-92]()`.

### Advanced Training Techniques

#### Full Fine-Tuning (`lora.r: 0`)
Since v0.73.0, setting `lora.r: 0` acts as a first-class switch for full fine-tuning. This disables the PEFT adapter logic and trains the base weights directly. This mode requires `backend: transformers`, `modality: text`, and `quantization: none` `[src/soup_cli/config/schema.py:45-53]()`, `[src/soup_cli/trainer/sft.py:450-460]()`.

#### Spectrum Targeted Fine-Tuning
Soup implements **Spectrum**, which allows for targeted training of specific layers or parameters without a PEFT adapter. It uses regex patterns to identify parameters to unfreeze, subject to a safety cap of 50,000 parameters and ReDoS-hardened regex validation `[src/soup_cli/config/schema.py:26-33]()`.

#### Multipack FFD Sampler
To maximize throughput, Soup uses a **Multipack First-Fit Decreasing (FFD)** sampler. This packs multiple short sequences into a single `max_length` sequence to minimize padding.
- The sampler uses a default seed of `0` to maintain historical reproducibility `[src/soup_cli/trainer/sft.py:29-33]()`.
- It supports block-diagonal attention masking to prevent attention leakage across packed documents `[docs/performance-and-quantization.md:151-162]()`.

#### RAFT (Retrieval-Augmented Fine-Tuning)
Soup provides built-in support for **RAFT**, a training paradigm where the model learns to ignore "distractor" documents and extract answers only from relevant context `[docs/training.md:42]()`.

### Hardware Adaptation

#### Auto Batch-Size Probing
Soup includes a live CUDA batch-size probe that benchmarks the GPU before training starts to find the optimal `batch_size` that fits in VRAM without OOMing `[docs/performance-and-quantization.md:21]()`.

#### Hardware-Fit Preflight Gate
Before the training process is fully launched, the `_hardware_fit_preflight` function calculates the predicted peak VRAM usage. It considers weights, optimizer states, gradients, and activations. If the prediction exceeds available VRAM, the gate prevents the launch unless `--allow-oom-attempt` is specified `[src/soup_cli/commands/train.py:90-146]()`.

### Determinism and Seeding
Training reproducibility is managed through two configuration knobs:
1. `training.seed`: Controls weight initialization (e.g., `lora_A`), data shuffling, and dropout. It is applied at the top of the `setup()` method before the model is loaded `[src/soup_cli/trainer/sft.py:19]()`, `[docs/training.md:55-69]()`.
2. `training.data_seed`: Specifically controls the order of data rows, allowing users to vary data order while keeping model initialization fixed `[docs/training.md:61-63]()`.

**Diagram: Configuration to Trainer Mapping**
This diagram maps `SoupConfig` fields to the internal variables and HuggingFace components they influence.

```mermaid
graph LR
    subgraph "SoupConfig.training"
        SEED["seed / data_seed"] -- "applied to" --> SETSEED["transformers.set_seed"]
        QUANT["quantization: 4bit"] -- "triggers" --> BNB["BitsAndBytesConfig"]
        LORA_R["lora.r: 64"] -- "configures" --> PEFT_CFG["peft.LoraConfig"]
        STREAM["stream_layers: true"] -- "mixes in" --> STREAM_MIX["StreamingSetupMixin"]
    end

    subgraph "SFTTrainerWrapper Internal"
        SETSEED -- "seeds" --> MODEL_LOAD["AutoModel.from_pretrained"]
        BNB -- "passed to" --> MODEL_LOAD
        PEFT_CFG -- "wraps" --> PEFT_MODEL["peft.get_peft_model(model)"]
        STREAM_MIX -- "orchestrates" --> LAYER_BUFF["LayerBufferPool"]
    end

    subgraph "Execution"
        PEFT_MODEL -- "input to" --> TRL["trl.SFTTrainer"]
    end
```
**Sources:** `[src/soup_cli/trainer/sft.py:165-220]()`, `[src/soup_cli/config/schema.py:36-112]()`, `[docs/performance-and-quantization.md:7-13]()`.

### Pre-tokenization Cache
To speed up repeated runs, Soup can short-circuit the tokenization pipeline using `_maybe_load_pretokenized`. This path cross-checks a `cache_key` (hash of base model, max_length, and format) stored in `metadata.json` against the current configuration to ensure data integrity `[src/soup_cli/trainer/sft.py:94-162]()`.

**Sources:**
- `src/soup_cli/trainer/sft.py`
- `src/soup_cli/config/schema.py`
- `src/soup_cli/commands/train.py`
- `docs/training.md`
- `docs/performance-and-quantization.md`
- `CHANGELOG.md`

---

# Page: Preference Optimization (DPO, ORPO, SimPO, KTO, IPO, BCO)

# Preference Optimization (DPO, ORPO, SimPO, KTO, IPO, BCO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/gate-v0.72.4-preference-losses.md](benchmarks/gate-v0.72.4-preference-losses.md)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/trainer/_trl_compat.py](src/soup_cli/trainer/_trl_compat.py)
- [src/soup_cli/trainer/bco.py](src/soup_cli/trainer/bco.py)
- [src/soup_cli/trainer/distill.py](src/soup_cli/trainer/distill.py)
- [src/soup_cli/trainer/dpo.py](src/soup_cli/trainer/dpo.py)
- [src/soup_cli/trainer/embedding.py](src/soup_cli/trainer/embedding.py)
- [src/soup_cli/trainer/ipo.py](src/soup_cli/trainer/ipo.py)
- [src/soup_cli/trainer/kto.py](src/soup_cli/trainer/kto.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/trainer/orpo.py](src/soup_cli/trainer/orpo.py)
- [src/soup_cli/trainer/reward_model.py](src/soup_cli/trainer/reward_model.py)
- [src/soup_cli/trainer/simpo.py](src/soup_cli/trainer/simpo.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [tests/test_code_review_medium_low.py](tests/test_code_review_medium_low.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_trl_preference_config_contract.py](tests/test_trl_preference_config_contract.py)
- [tests/test_trl_version_compat.py](tests/test_trl_version_compat.py)
- [tests/test_v0570_part_a.py](tests/test_v0570_part_a.py)
- [tests/test_v0570_part_b.py](tests/test_v0570_part_b.py)
- [tests/test_v0570_part_c.py](tests/test_v0570_part_c.py)
- [tests/test_v0570_part_d.py](tests/test_v0570_part_d.py)
- [tests/test_v07131.py](tests/test_v07131.py)
- [tests/test_v07204.py](tests/test_v07204.py)

</details>



This page covers the technical implementation of preference-alignment tasks in Soup. These tasks optimize a model's behavior based on comparisons between outputs (chosen vs. rejected) rather than simple next-token prediction. Soup provides high-level wrappers around `trl` (Transformer Reinforcement Learning) trainers, adding support for automated batch sizing, layer streaming, and cross-version compatibility.

## Shared Preference Architecture

All preference optimization tasks in Soup share a common data ingestion and model preparation pipeline. While each algorithm (e.g., DPO vs. KTO) has specific loss functions, they are unified under the `SoupConfig` task routing system.

### Data Formats
Preference trainers generally consume data in one of two formats, which Soup normalizes during ingestion:
1.  **Pairwise (DPO, ORPO, SimPO, IPO, BCO):** Requires `prompt`, `chosen` (preferred response), and `rejected` (less preferred response) [src/soup_cli/trainer/dpo.py:24-28]().
2.  **Unpaired/Pointwise (KTO):** Requires `prompt`, `completion`, and a boolean `label` indicating if the completion is desirable [src/soup_cli/trainer/kto.py:25-29]().

### Trainer Wrapper Lifecycle
Every preference trainer follows a standard lifecycle within its respective `TrainerWrapper`:
1.  **Initialization:** Loads configuration and resolves `trust_remote_code` requirements [src/soup_cli/trainer/dpo.py:35-68]().
2.  **Setup:** 
    *   Applies training seeds [src/soup_cli/trainer/dpo.py:86-86]().
    *   Loads model/tokenizer via the requested backend (Transformers or Unsloth) [src/soup_cli/trainer/dpo.py:88-99]().
    *   Applies LoRA adapters and calculates trainable parameter percentages [src/soup_cli/trainer/dpo.py:101-114]().
    *   Probes hardware for `auto` batch sizing, typically halving the estimate to account for processing pairs [src/soup_cli/trainer/dpo.py:117-132]().
3.  **Training:** Executes the `trl` trainer loop with Soup-specific callbacks for experiment tracking and curriculum management [src/soup_cli/trainer/ipo.py:165-183]().

**Sources:** [src/soup_cli/trainer/dpo.py:21-132](), [src/soup_cli/trainer/kto.py:22-130](), [src/soup_cli/trainer/ipo.py:21-113](), [src/soup_cli/trainer/bco.py:63-156]().

---

## Algorithm Implementations

### Direct Preference Optimization (DPO) & Variants
DPO aligns the model by maximizing the log-likelihood of the preferred response relative to the rejected one. 

*   **DPO:** The standard implementation using `trl.DPOTrainer` [src/soup_cli/trainer/dpo.py:182-188]().
*   **IPO (Identity Preference Optimization):** A variant that uses a squared hinge loss to provide better regularization. It is implemented by passing `loss_type="ipo"` to the `DPOConfig` [src/soup_cli/trainer/ipo.py:155-156]().
*   **SimPO (Simple Preference Optimization):** A reference-free method that uses length-normalized log probabilities. Soup implements this via `trl.CPOTrainer` with `loss_type='simpo'` [src/soup_cli/trainer/simpo.py:25-27]().

### Reference-Free & Unpaired Optimization
*   **ORPO (Odds Ratio Preference Optimization):** Combines SFT and alignment into a single step without requiring a reference model, reducing VRAM usage [src/soup_cli/trainer/orpo.py:25-32]().
*   **KTO (Kahneman-Tversky Optimization):** Designed for cases where only binary labels (good/bad) are available rather than explicit pairs [src/soup_cli/trainer/kto.py:25-29]().
*   **BCO (Binary Classifier Optimization):** Treats preference as a binary classification task. Soup automatically splits standard DPO pairwise data into unpaired rows (`prompt`, `completion`, `label`) to satisfy the `BCOTrainer` requirements [src/soup_cli/trainer/bco.py:34-60]().

### Preference Trainer Logic Flow
The following diagram illustrates how the `TrainerWrapper` classes bridge the gap between `SoupConfig` and the underlying `trl` trainers.

```mermaid
graph TD
    subgraph "Soup Training Engine"
        A["SoupConfig (Task Selection)"] --> B{"Trainer Wrapper"}
        B -- "task='dpo'" --> C["DPOTrainerWrapper"]
        B -- "task='orpo'" --> D["ORPOTrainerWrapper"]
        B -- "task='kto'" --> E["KTOTrainerWrapper"]
    end

    subgraph "trl Integration"
        C --> F["trl.DPOTrainer"]
        D --> G["trl.ORPOTrainer"]
        E --> H["trl.KTOTrainer"]
    end

    subgraph "Data Normalization"
        I["JSONL/Parquet Data"] --> J["load_raw_data"]
        J --> K{"Format Check"}
        K -- "Pairwise" --> L["prompt, chosen, rejected"]
        K -- "Unpaired" --> M["prompt, completion, label"]
        L --> C
        L --> D
        M --> E
    end
```
**Sources:** [src/soup_cli/trainer/dpo.py:70-100](), [src/soup_cli/trainer/orpo.py:71-107](), [src/soup_cli/trainer/bco.py:103-131](), [src/soup_cli/commands/data.py:38-39]().

---

## Reference Model Handling & Layer Streaming

A critical challenge in DPO and KTO is the requirement for a "reference model" (a frozen copy of the base model) to prevent the policy from drifting too far. Naively loading two model instances doubles VRAM consumption.

### The `PeftModel` Optimization
Soup leverages a `trl` optimization: if the model passed to the trainer is an instance of `PeftModel`, the trainer does not load a second model. Instead, it uses the same model instance and toggles adapters off to compute reference log-probabilities [benchmarks/gate-v0.72.4-preference-losses.md:140-142]().

### Layer Streaming Integration
When `stream_layers: true` is enabled, Soup must ensure that reference log-probability calculations also use the streaming mechanism.
*   **Identity Assertion:** Soup asserts that peak VRAM under DPO streaming remains within the activation delta of SFT streaming, rather than doubling [tests/test_v07204.py:7-8]().
*   **Row Budgeting:** Trainers like DPO and ORPO concatenate `chosen` and `rejected` inputs into a single batch, effectively doubling the sequence length per forward pass. The streaming engine budgets for this via `_STREAM_ROWS_PER_EXAMPLE = 2` [src/soup_cli/trainer/dpo.py:33-33](), [src/soup_cli/trainer/orpo.py:37-37]().

**Sources:** [tests/test_v07204.py:1-16](), [src/soup_cli/trainer/dpo.py:30-33](), [benchmarks/gate-v0.72.4-preference-losses.md:107-112]().

---

## Online DPO & Judge Integration

`OnlineDPOTrainer` generates completions on-policy and uses a judge (LLM or Reward Model) to label them in real-time [src/soup_cli/trainer/online_dpo.py:3-6]().

### Cross-Version Shims
Soup includes complex shims to handle breaking changes in `trl`:
*   **Namespace Relocation:** Trainers like `ORPO` and `BCO` moved to `trl.experimental` in version 0.29.0. Soup uses `resolve_trl_symbol` to locate them dynamically [src/soup_cli/trainer/orpo.py:85-86]().
*   **Judge API Changes:** 
    *   **trl < 1.0:** Uses `BasePairwiseJudge` for swap-debiased comparisons [src/soup_cli/trainer/online_dpo.py:13-14]().
    *   **trl >= 1.0:** Uses pointwise `reward_funcs`. Soup adapts its `JudgeEvaluator` to match the installed version [src/soup_cli/trainer/online_dpo.py:17-22]().

### Judge Implementation
The `JudgeEvaluator` provides the logic for LLM-as-a-judge:
*   **`compare_pair`**: Compares two responses and returns a winner (0, 1, or -1 for tie) [src/soup_cli/eval/judge.py:23-23]().
*   **Swap Debias:** To prevent positional bias, Soup can evaluate pairs in both orders (A/B and B/A). If the judge disagrees, the result is marked as a tie [tests/test_v07131.py:82-86]().

```mermaid
graph LR
    subgraph "Online DPO Loop"
        P["Prompt"] --> G["Policy Model (Generate 2 Resps)"]
        G --> R1["Response A"]
        G --> R2["Response B"]
        R1 --> J["JudgeEvaluator"]
        R2 --> J
        J --> V{"Verdict"}
        V -- "A > B" --> C["Chosen: A, Rejected: B"]
        V -- "B > A" --> D["Chosen: B, Rejected: A"]
        C --> U["Update Policy"]
        D --> U
    end
```

**Sources:** [src/soup_cli/trainer/online_dpo.py:1-27](), [src/soup_cli/eval/judge.py:20-23](), [tests/test_v07131.py:66-107](), [src/soup_cli/trainer/_trl_compat.py:1-20]().

---

## Compatibility Gates

Soup enforces strict versioning for preference trainers due to unstable `trl` argument signatures.

| Field | DPO | KTO | ORPO | CPO | BCO |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `max_prompt_length` | Removed 0.29 | Removed 0.27 | Removed 0.28 | Removed 0.28 | Removed 0.28 |

Soup handles this via `prompt_length_kwargs`, which inspects the `trl` config class signature and only passes `max_prompt_length` if the installed version supports it [src/soup_cli/trainer/_trl_compat.py:22-45]().

**Sources:** [benchmarks/gate-v0.72.4-preference-losses.md:67-82](), [src/soup_cli/trainer/dpo.py:182-182](), [src/soup_cli/trainer/orpo.py:186-186]().

---

# Page: Reinforcement Learning (GRPO, PPO, RLVR)

# Reinforcement Learning (GRPO, PPO, RLVR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/envs/__init__.py](src/soup_cli/envs/__init__.py)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/envs/calculator.py](src/soup_cli/envs/calculator.py)
- [src/soup_cli/envs/guess_number.py](src/soup_cli/envs/guess_number.py)
- [src/soup_cli/envs/retrieval_qa.py](src/soup_cli/envs/retrieval_qa.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/trainer/classifier.py](src/soup_cli/trainer/classifier.py)
- [src/soup_cli/trainer/grpo.py](src/soup_cli/trainer/grpo.py)
- [src/soup_cli/trainer/ppo.py](src/soup_cli/trainer/ppo.py)
- [src/soup_cli/trainer/pretrain.py](src/soup_cli/trainer/pretrain.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_moe.py](tests/test_moe.py)
- [tests/test_pretrain.py](tests/test_pretrain.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07130.py](tests/test_v07130.py)

</details>



This section covers the Reinforcement Learning (RL) capabilities within the Soup framework, focusing on Group Relative Policy Optimization (GRPO), Proximal Policy Optimization (PPO), and the Reinforcement Learning via Verifiable Rewards (RLVR) system. Soup provides high-level wrappers around `trl` trainers to facilitate reasoning-heavy training and alignment tasks.

## 1. GRPO (Group Relative Policy Optimization)

`GRPOTrainerWrapper` is the primary entry point for training models using the GRPO algorithm, which is optimized for reasoning tasks by comparing groups of completions against each other rather than using a fixed reference model or absolute reward scale [src/soup_cli/trainer/grpo.py:161-165]().

### 1.1. Architecture and Data Flow

GRPO training involves generating multiple completions for a single prompt and calculating rewards across the group to derive relative advantages.

| Component | Responsibility |
| :--- | :--- |
| `GRPOTrainerWrapper` | Orchestrates model loading, LoRA application, and `GRPOTrainer` instantiation [src/soup_cli/trainer/grpo.py:161-200](). |
| `make_grpo_trainer_variant` | Factory that generates a `_GRPOTrainerVariant` subclass to inject custom loss kernels [src/soup_cli/trainer/grpo.py:25-36](). |
| `apply_variant_loss` | Kernel function that computes the specific GRPO objective (e.g., GSPO) using token log-probabilities and advantages [src/soup_cli/trainer/grpo.py:104-113](). |
| `_select_reward_fn` | Dispatches to either standard accuracy/format rewards or the PRM-guided reward system [src/soup_cli/trainer/grpo.py:137-158](). |

### 1.2. GRPO Implementation Logic

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt & Data"] --> B["Group Generations"]
    end

    subgraph "Code Entity Space"
        B --> C["GRPOTrainerWrapper.setup()"]
        C --> D["make_grpo_trainer_variant()"]
        D --> E["_GRPOTrainerVariant.compute_loss()"]
        E --> F["apply_variant_loss()"]
        
        C --> G["_select_reward_fn()"]
        G --> H["PRMScorer (if prm_reward set)"]
        G --> I["load_reward_fns() (standard)"]
    end
```
**Sources:** [src/soup_cli/trainer/grpo.py:25-160](), [src/soup_cli/utils/prm_reward.py:112-121]()

## 2. PPO (Proximal Policy Optimization)

`PPOTrainerWrapper` implements the classic RLHF alignment method. It generates completions, scores them with a reward model or function, and optimizes the policy with a KL penalty against a frozen reference model [src/soup_cli/trainer/ppo.py:27-39]().

### 2.1. Reward Sources
PPO in Soup supports two reward modalities [src/soup_cli/trainer/ppo.py:34-38]():
1.  **Reward Model**: A path or HF ID to a trained `AutoModelForSequenceClassification`.
2.  **Reward Function**: A callable function (e.g., `accuracy`, `format`) similar to the GRPO configuration.

### 2.2. Training Setup
The setup process involves:
*   **Seeding**: Applying training seeds before model and adapter construction [src/soup_cli/trainer/ppo.py:89-90]().
*   **Batch Size Estimation**: Automatically calculating batch sizes based on GPU memory, sequence length, and quantization [src/soup_cli/trainer/ppo.py:110-125]().
*   **Experimental TRL Support**: Detecting and importing either `trl.PPOTrainer` or `trl.experimental.PPOTrainer` based on the installed version [src/soup_cli/trainer/ppo.py:78-79]().

**Sources:** [src/soup_cli/trainer/ppo.py:1-200]()

## 3. PRM-Guided GRPO (Process Supervision)

Soup introduces PRM-guided GRPO (v0.71.30), allowing a trained Process Reward Model (PRM) to act as a step-wise reward signal for the GRPO policy [src/soup_cli/utils/prm_reward.py:1-7]().

### 3.1. PRMScorer and Step Splitting
The `PRMScorer` class handles the lifecycle of scoring completions:
1.  **Step Splitting**: Completions are split into reasoning steps using a newline heuristic via `split_steps` [src/soup_cli/utils/prm_reward.py:64-81]().
2.  **Lazy Loading**: The PRM (base CausalLM + reward head) is lazy-loaded on the first reward call to save memory during initialization [src/soup_cli/utils/prm_reward.py:139-142]().
3.  **Aggregation**: Per-step scalar scores are folded into a single reward using `min`, `prod`, or `last` modes [src/soup_cli/utils/prm_reward.py:92-109]().

### 3.2. PRM Reward Data Flow

```mermaid
graph LR
    subgraph "Process Supervision Pipeline"
        A["Completion Text"] -- "split_steps()" --> B["Reasoning Steps"]
        B -- "PRM Forward Pass" --> C["Per-step Hidden States"]
        C -- "reward_head(Linear)" --> D["Per-step Scalars"]
        D -- "aggregate_step_scores()" --> E["Final Reward Signal"]
    end
    
    subgraph "Entities"
        B1["PRMScorer"]
        B2["split_steps"]
        B3["aggregate_step_scores"]
    end
    
    A -.-> B1
    B1 -.-> B2
    B1 -.-> B3
```
**Sources:** [src/soup_cli/utils/prm_reward.py:64-121](), [src/soup_cli/trainer/prm.py:34-87]()

## 4. Verifiable Reward Environments (RLVR)

Soup includes a sandboxing system for Reinforcement Learning via Verifiable Rewards (RLVR). These environments generate deterministic, programmatically verifiable puzzles used as training curricula for GRPO.

| Environment | Module | Description |
| :--- | :--- | :--- |
| **Calculator** | `soup_cli.envs.calculator` | Generates arithmetic problems (addition, subtraction, multiplication) [src/soup_cli/envs/calculator.py:1-9](). |
| **Retrieval QA** | `soup_cli.envs.retrieval_qa` | Generates document-based fact retrieval tasks where the answer is a specific span [src/soup_cli/envs/retrieval_qa.py:1-9](). |
| **Guess Number** | `soup_cli.envs.guess_number` | Generates single-shot number deduction puzzles based on constraints [src/soup_cli/envs/guess_number.py:1-13](). |

### 4.1. Configuration
To use these environments, set the `rollout_backend` to `openenv` and point the `rollout_func` to the desired module's rollout function:
```yaml
training:
  rollout_backend: 'openenv'
  rollout_func: 'soup_cli.envs.calculator:rollout'
  reward_fn: 'verifiable'
  verifiable_domain: 'math'
```
**Sources:** [src/soup_cli/envs/calculator.py:7-8](), [src/soup_cli/envs/retrieval_qa.py:7-8](), [src/soup_cli/envs/guess_number.py:11-12]()

## 5. Recipe Catalog for RL

Soup provides 142 ready-made recipes, including specific configurations for GRPO and reasoning models [src/soup_cli/recipes/catalog.py:51-54]().

*   **llama3.1-8b-grpo**: Llama 3.1 8B reasoning training with 4 generations per group and accuracy rewards [src/soup_cli/recipes/catalog.py:112-142]().
*   **llama3.1-8b-dpo**: Llama 3.1 8B preference alignment via DPO [src/soup_cli/recipes/catalog.py:83-111]().

**Sources:** [src/soup_cli/recipes/catalog.py:1-303](), [tests/test_recipes.py:16-108]()

---

# Page: Reward Hacking Detection and Mitigation

# Reward Hacking Detection and Mitigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/configs/dpo_example.yaml](examples/configs/dpo_example.yaml)
- [examples/data/README.md](examples/data/README.md)
- [examples/data/dpo_sample.jsonl](examples/data/dpo_sample.jsonl)
- [examples/reward_hacking/rewards.py](examples/reward_hacking/rewards.py)
- [examples/synthetic_workflow.md](examples/synthetic_workflow.md)
- [examples/synthetic_workflow.yaml](examples/synthetic_workflow.yaml)
- [src/soup_cli/monitoring/hf_push.py](src/soup_cli/monitoring/hf_push.py)
- [src/soup_cli/monitoring/trace_logger.py](src/soup_cli/monitoring/trace_logger.py)
- [src/soup_cli/utils/mod.py](src/soup_cli/utils/mod.py)
- [src/soup_cli/utils/peft_wiring.py](src/soup_cli/utils/peft_wiring.py)
- [src/soup_cli/utils/relora.py](src/soup_cli/utils/relora.py)
- [src/soup_cli/utils/reward_hack_control.py](src/soup_cli/utils/reward_hack_control.py)
- [src/soup_cli/utils/reward_hacking.py](src/soup_cli/utils/reward_hacking.py)
- [src/soup_cli/utils/reward_stress.py](src/soup_cli/utils/reward_stress.py)
- [src/soup_cli/utils/rl_checkpoint.py](src/soup_cli/utils/rl_checkpoint.py)
- [tests/test_cli_startup_is_light.py](tests/test_cli_startup_is_light.py)
- [tests/test_code_review_deferred.py](tests/test_code_review_deferred.py)
- [tests/test_dpo_example.py](tests/test_dpo_example.py)
- [tests/test_issue308_callback_subclass.py](tests/test_issue308_callback_subclass.py)
- [tests/test_v07126.py](tests/test_v07126.py)

</details>



The reward hacking detection and mitigation system is a closed-loop control framework designed to identify and self-correct degenerate model behavior during Reinforcement Learning (RL) training. Introduced in version `v0.71.26`, it moves beyond simple training halts by implementing an escalation ladder of control actions, including KL-penalty adjustment, checkpoint rollback, and early stopping [tests/test_v07126.py:1-9]().

## System Architecture

The mitigation system operates as a feedback loop between the training environment (GRPO/PPO) and a suite of detectors. It is implemented primarily through the `RewardHackMitigationCallback`, which lazily integrates with the Hugging Face `TrainerCallback` infrastructure [src/soup_cli/utils/reward_hack_control.py:1-17]().

### Data Flow and Code Entities

The following diagram maps the logical components of the mitigation system to their corresponding code entities.

**Reward Hacking Control Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Hacking["Reward Hacking Detection"]
        Mitigation["Mitigation Action"]
        Logging["Audit Trail"]
    end

    subgraph "Code Entity Space"
        Detector["InfoRM / RM Ensemble<br/>(reward_hacking.py)"]
        Callback["RewardHackMitigationCallback<br/>(reward_hack_control.py)"]
        Controller["PIDLagrangianPolicy<br/>(reward_hack_control.py)"]
        LogWriter["MitigationLogWriter<br/>(reward_hack_control.py)"]
        Trainer["GRPO/PPO Trainer<br/>(trl)"]
    end

    Trainer -- "Step Snapshot" --> Callback
    Callback -- "Raw Signals" --> Detector
    Detector -- "drop_pct" --> Callback
    Callback -- "Error Signal" --> Controller
    Controller -- "Update beta/kl_coef" --> Callback
    Callback -- "Apply Param" --> Trainer
    Callback -- "JSONL Entry" --> LogWriter
```
Sources: [src/soup_cli/utils/reward_hack_control.py:1-27](), [src/soup_cli/utils/reward_hacking.py:1-10]()

## Detection Subsystem

The system supports multiple signal sources to calculate the probability of reward hacking, represented as a `drop_pct` (0.0 to 1.0) [src/soup_cli/utils/reward_hack_control.py:134-154]().

| Detector Name | Implementation Logic | Purpose |
| :--- | :--- | :--- |
| `info_rm` | `InfoRMDetector` | Measures information-theoretic collapse in reward distributions. |
| `rm_ensemble` | Ensemble Variance | Detects disagreement between multiple Reward Model heads. |
| `length_trend` | `SHAPING_KINDS.length` | Identifies sudden, unproductive increases in completion length. |
| `repetition` | `SHAPING_KINDS.repetition` | Detects n-gram repetition loops used to game length rewards. |

Signals are aggregated via `combine_signals`, which performs a mean of all enabled, finite numeric values [src/soup_cli/utils/reward_hack_control.py:134-154](). The resulting signal can be smoothed using EMA (Exponential Moving Average) or Median filtering to prevent premature triggering on noisy batches [src/soup_cli/utils/reward_hack_control.py:157-180]().

Sources: [src/soup_cli/utils/reward_hack_control.py:59-67](), [src/soup_cli/utils/reward_hack_control.py:134-154]()

## Mitigation Controllers

Soup implements three levels of mitigation intensity, configured via the `reward_hack_mitigation` field in `SoupConfig.training` [tests/test_v07126.py:103-109]().

### 1. Stage 0: `log_only`
Instruments the trainer and appends telemetry to `mitigation_log.jsonl` but takes no corrective action [src/soup_cli/utils/reward_hack_control.py:7-8]().

### 2. Stage 1: `kl_control` (Bang-Bang)
A reversible "Bang-Bang" controller with hysteresis. When the signal exceeds a threshold, it raises the KL penalty ($\beta$) to pull the model back toward the reference distribution. It requires a sustained period of "healthy" signals (the `release_count`) before lowering the penalty again [src/soup_cli/utils/reward_hack_control.py:8-9](), [src/soup_cli/utils/reward_hack_control.py:112-115]().

### 3. Stage 2: `pid_lagrangian`
A sophisticated PID-Lagrangian controller that treats the reward hacking threshold as a constraint.
*   **Proportional/Integral/Derivative**: Evolved via `ControllerState` [src/soup_cli/utils/reward_hack_control.py:95-118]().
*   **Rollback Escalation**: If the PID controller fails to stabilize the model, the system triggers a rollback to the last known healthy `RLCheckpoint` [src/soup_cli/utils/reward_hack_control.py:9-10](), [src/soup_cli/utils/rl_checkpoint.py:1-26]().

**Mitigation Logic Flow**
```mermaid
flowchart TD
    Step["Trainer Step"] --> Detect["Calculate drop_pct"]
    Detect --> Smooth["Smooth Signal (EMA/Median)"]
    Smooth --> Threshold{"Signal > Threshold?"}
    
    Threshold -- "No" --> Relax["Decrement Dwell / Increment Release"]
    Threshold -- "Yes" --> Trip["Increment Dwell / Decrement Release"]
    
    Trip --> Mode{"Mitigation Mode"}
    Mode -- "log_only" --> Log["Write to mitigation_log.jsonl"]
    Mode -- "kl_control" --> BB["Apply Bang-Bang Jump to beta"]
    Mode -- "pid_lagrangian" --> PID["Update PID State + Lagrangian Multiplier"]
    
    PID --> Escalation{"Persistent Hack?"}
    Escalation -- "Yes" --> Rollback["Rollback to RLCheckpoint"]
    Escalation -- "Critical" --> Stop["Early Stop Training"]
```
Sources: [src/soup_cli/utils/reward_hack_control.py:95-132](), [src/soup_cli/utils/rl_checkpoint.py:135-158]()

## Implementation Details

### MitigationLogWriter
The `MitigationLogWriter` provides a thread-safe, append-only JSONL logger. It enforces security via `is_under_cwd` to prevent path traversal and reuses `redact_value` to ensure no sensitive configuration data leaks into the logs [src/soup_cli/utils/reward_hack_control.py:19-22](), [src/soup_cli/utils/reward_hack_control.py:44-46]().

### Hard Invariants
To ensure training stability, the system enforces several hard invariants:
*   **Beta Floor**: $\beta$ (or `kl_coef`) is strictly clamped to `[beta_floor > 0, beta_ceil]`. It never reaches 0, as $\beta=0$ disables the reference log-prob path required for generation-time control [src/soup_cli/utils/reward_hack_control.py:25-27]().
*   **Type Safety**: All controller parameters reject boolean values for integer/float fields to prevent YAML parsing ambiguities (the "bool-before-int" policy) [src/soup_cli/utils/reward_hack_control.py:72-92]().

Sources: [src/soup_cli/utils/reward_hack_control.py:25-27](), [src/soup_cli/utils/reward_hack_control.py:72-92](), [tests/test_v07126.py:153-158]()

## Adversarial Stress Testing
The `soup reward stress` command allows developers to test their reward functions against the same degenerate behaviors the mitigation system detects. It generates "attacks" such as empty strings, repetition loops, and sentinel spam to verify if a reward function is gameable before training begins [src/soup_cli/utils/reward_stress.py:1-13](), [src/soup_cli/utils/reward_stress.py:71-82]().

Sources: [src/soup_cli/utils/reward_stress.py:33-38](), [src/soup_cli/utils/reward_stress.py:135-154]()

---

# Page: Specialised Training Tasks

# Specialised Training Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/deploy.py](src/soup_cli/commands/deploy.py)
- [src/soup_cli/commands/infer.py](src/soup_cli/commands/infer.py)
- [src/soup_cli/commands/runs.py](src/soup_cli/commands/runs.py)
- [src/soup_cli/config/loader.py](src/soup_cli/config/loader.py)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/trainer/asr.py](src/soup_cli/trainer/asr.py)
- [src/soup_cli/trainer/bco.py](src/soup_cli/trainer/bco.py)
- [src/soup_cli/trainer/distill.py](src/soup_cli/trainer/distill.py)
- [src/soup_cli/trainer/embedding.py](src/soup_cli/trainer/embedding.py)
- [src/soup_cli/trainer/ipo.py](src/soup_cli/trainer/ipo.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/trainer/reward_model.py](src/soup_cli/trainer/reward_model.py)
- [src/soup_cli/trainer/tts.py](src/soup_cli/trainer/tts.py)
- [src/soup_cli/utils/asr_metrics.py](src/soup_cli/utils/asr_metrics.py)
- [src/soup_cli/utils/deploy_measure.py](src/soup_cli/utils/deploy_measure.py)
- [src/soup_cli/utils/gpu.py](src/soup_cli/utils/gpu.py)
- [src/soup_cli/utils/minillm.py](src/soup_cli/utils/minillm.py)
- [src/soup_cli/utils/mole_routing.py](src/soup_cli/utils/mole_routing.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [src/soup_cli/utils/tts_codec.py](src/soup_cli/utils/tts_codec.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_moe.py](tests/test_moe.py)
- [tests/test_pretrain.py](tests/test_pretrain.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_v07120.py](tests/test_v07120.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07130.py](tests/test_v07130.py)
- [tests/test_v07132.py](tests/test_v07132.py)

</details>



This page covers the implementation and data flow for training tasks beyond standard SFT and Preference Optimization. These include Automatic Speech Recognition (ASR), Process Reward Model (PRM) guided reinforcement learning, and Knowledge Distillation.

## Automatic Speech Recognition (ASR)

Soup supports fine-tuning Whisper models for ASR tasks using the `AsrTrainerWrapper` [src/soup_cli/trainer/asr.py:144-145](). This is the first task in the engine where the primary input modality is raw audio [src/soup_cli/trainer/asr.py:6-7]().

### Data Flow and Processing
1.  **Ingestion**: Data must be provided in `format: 'asr'`, where each row contains an `audio` path and a `text` transcript [src/soup_cli/trainer/asr.py:8-9]().
2.  **Audio Decoding**: Audio is decoded to 16 kHz mono using `load_audio_mono` [src/soup_cli/trainer/asr.py:9-10]().
3.  **Feature Extraction**: The Whisper feature extractor converts audio into log-mel `input_features` [src/soup_cli/trainer/asr.py:11-12]().
4.  **Tokenization**: Transcripts are tokenized into decoder `labels` [src/soup_cli/trainer/asr.py:12-13]().

### Metrics and Validation
The ASR pipeline uses specialized metrics implemented in `soup_cli.utils.asr_metrics`:
*   **Word Error Rate (WER)**: Calculated after text normalization (lowercase, stripping punctuation/whitespace) [tests/test_v07132.py:23-28]().
*   **Character Error Rate (CER)**: Measures edits at the character level [tests/test_v07132.py:75-76]().
*   **Corpus WER**: Aggregates edits across the entire dataset rather than averaging per-example WERs [tests/test_v07132.py:94-100]().

### ASR System Architecture
The following diagram illustrates the relationship between the CLI, the specialized ASR trainer, and the underlying Whisper components.

**ASR Training and Inference Flow**
```mermaid
graph TD
    subgraph "CLI Space"
        CLI_INFER["soup infer --task asr"]
        CLI_TRAIN["soup train (task: asr)"]
    end

    subgraph "Code Entity Space"
        ATW["AsrTrainerWrapper (trainer/asr.py)"]
        SIDE["_ASR_SIDECAR (asr_generation.json)"]
        METRICS["asr_metrics.py (wer, cer)"]
        W_GEN["whisper.generate"]
    end

    CLI_TRAIN --> ATW
    ATW --> METRICS
    ATW --> SIDE
    CLI_INFER --> SIDE
    SIDE --> W_GEN
```
Sources: [src/soup_cli/trainer/asr.py:43-46](), [src/soup_cli/commands/infer.py:166-188](), [tests/test_v07132.py:3-8]()

## Process Reward Model (PRM) Guided GRPO

Soup implements PRM-guided Group Relative Policy Optimization (GRPO), allowing models to be trained using process supervision (o1-style reasoning) [src/soup_cli/utils/prm_reward.py:1-7]().

### PRM Reward Mechanism
The `PRMScorer` class acts as a stateful reward function for GRPO [src/soup_cli/utils/prm_reward.py:112-114](). It performs the following steps:
1.  **Step Splitting**: The generated completion is split into reasoning steps using a newline heuristic [src/soup_cli/utils/prm_reward.py:64-70]().
2.  **Scoring**: Each step is scored by a separate PRM model (loaded via `safetensors` to avoid pickle risks) [src/soup_cli/utils/prm_reward.py:158-160]().
3.  **Aggregation**: Per-step scores are folded into a single scalar reward using one of three modes [src/soup_cli/utils/prm_reward.py:92-98]():
    *   `min`: The "weakest link" score (default).
    *   `prod`: The product of all step scores.
    *   `last`: The score of the final reasoning step.

### PRM Implementation Detail
| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `split_steps` | Heuristic splitting of text into reasoning blocks | [src/soup_cli/utils/prm_reward.py:64]() |
| `PRMScorer` | Orchestrates PRM model loading and scoring | [src/soup_cli/utils/prm_reward.py:112]() |
| `aggregate_step_scores` | Folds list of floats into a single reward | [src/soup_cli/utils/prm_reward.py:92]() |
| `load_reward_head_weights` | Safetensors-based loading of the scalar head | [src/soup_cli/utils/prm_reward.py:158]() |

Sources: [src/soup_cli/utils/prm_reward.py:1-35](), [tests/test_v07130.py:1-6]()

## Knowledge Distillation

The `DistillTrainerWrapper` enables training a "student" model using the logits of a frozen "teacher" model [src/soup_cli/trainer/distill.py:1-3]().

### Loss Formulation
The training loss is a blend of standard Cross-Entropy (CE) and a divergence loss [src/soup_cli/trainer/distill.py:5-9]():
*   **CE Weight**: 0.5 [src/soup_cli/trainer/distill.py:43]().
*   **Distill Weight**: 0.5 [src/soup_cli/trainer/distill.py:44]().

### Divergence Modes
Soup supports four divergence options for the distillation term [src/soup_cli/trainer/distill.py:11-16]():
1.  `kl` / `forward_kl`: Standard KL(teacher || student).
2.  `reverse_kl`: Mode-seeking KL(student || teacher).
3.  `js`: Symmetric Jensen-Shannon divergence.

**Distillation Data Flow**
```mermaid
graph LR
    subgraph "Model Entities"
        T["Teacher (Frozen)"]
        S["Student (LoRA)"]
    end

    subgraph "Kernel: _compute_distill_term"
        LOGITS_T["Teacher Logits"]
        LOGITS_S["Student Logits"]
        DIV["Divergence (KL/JS)"]
    end

    T --> LOGITS_T
    S --> LOGITS_S
    LOGITS_T --> DIV
    LOGITS_S --> DIV
    DIV --> LOSS["Total Loss (CE + Distill)"]
```
Sources: [src/soup_cli/trainer/distill.py:140-148](), [src/soup_cli/trainer/distill.py:47-69]()

## Other Specialized Tasks

### Preference Optimization Variants
Beyond standard DPO, Soup provides wrappers for specialized alignment techniques:
*   **IPO (Identity Preference Optimization)**: Uses a squared hinge loss to improve theoretical grounding [src/soup_cli/trainer/ipo.py:21-26]().
*   **BCO (Binary Classifier Optimization)**: Adapts DPO-formatted data into an unpaired binary classification task [src/soup_cli/trainer/bco.py:63-69]().

### Recipe Catalog
Soup includes a catalog of 142+ ready-made configurations (`RecipeMeta`) for various tasks and models [src/soup_cli/recipes/catalog.py:51-54]().
*   **Search**: Users can search by task (e.g., `grpo`, `sft`), model size, or keywords [src/soup_cli/recipes/catalog.py:29-34]().
*   **Validation**: Every recipe in the catalog is validated to ensure it parses as a valid `SoupConfig` [tests/test_recipes.py:74-76]().

Sources: [src/soup_cli/trainer/ipo.py:1-5](), [src/soup_cli/trainer/bco.py:1-9](), [src/soup_cli/recipes/catalog.py:1-20]()

---

# Page: Layer Streaming (VRAM-Efficient Training)

# Layer Streaming (VRAM-Efficient Training)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/training.md](docs/training.md)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/layer_shard.py](src/soup_cli/utils/layer_shard.py)
- [src/soup_cli/utils/layer_stream.py](src/soup_cli/utils/layer_stream.py)
- [src/soup_cli/utils/layer_stream_runtime.py](src/soup_cli/utils/layer_stream_runtime.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_v07200.py](tests/test_v07200.py)
- [tests/test_v07202.py](tests/test_v07202.py)

</details>



Layer Streaming is a subsystem in Soup designed to enable the fine-tuning of large language models (LLMs) on consumer-grade hardware with limited VRAM. By decoupling the frozen base model from the trainable adapters, Soup can stream model weights from host RAM (or NVMe disk) into a small, pre-allocated VRAM buffer pool one decoder layer at a time [src/soup_cli/utils/layer_stream.py:12-15]().

This approach bounds peak VRAM consumption by the size of a single decoder layer rather than the entire model, allowing models like Llama-3.1-8B to be fine-tuned on GPUs with as little as 4 GB of VRAM when combined with 4-bit quantization [docs/training.md:7-13]().

## Core Concept: The RAM/Disk Tier Model

The streaming engine operates on a tiered storage model to balance performance and hardware constraints. The system automatically selects the best "source" for model weights based on available system resources [src/soup_cli/utils/layer_stream.py:31-38]().

| Tier | Source | Description |
| :--- | :--- | :--- |
| **RAM** | System Memory | The base model is held in CPU RAM and page-locked for high-speed transfer to the GPU. |
| **Disk** | NVMe/SSD | Weights are memory-mapped from disk shards, used when model size exceeds ~70% of free system RAM. |
| **VRAM** | GPU Memory | A small pool of `stream_buffers` (default 2) holds the active layers during the forward and backward passes. |

### System Data Flow and Entities

The following diagram illustrates how the natural language concept of "streaming" maps to specific code entities and data structures within the `soup_cli` package.

**Layer Streaming Entity Mapping**
```mermaid
graph TD
    subgraph "Host Space (RAM/Disk)"
        A["Checkpoint Shards (.safetensors)"] 
        B["LayerShardIndex"]
    end

    subgraph "Streaming Engine (Code Entities)"
        C["StreamingSetupMixin"]
        D["build_streamed_model"]
        E["LayerBufferPool"]
        F["StreamPrefetcher"]
    end

    subgraph "GPU Space (VRAM)"
        G["Stream Buffers (Pooled VRAM)"]
        H["Trainable LoRA Adapters (Resident)"]
    end

    A -->|"shard_checkpoint()"| B
    B -->|"build_stream_plan()"| C
    C -->|"initializes"| E
    D -->|"wraps layers with"| F
    F -->|"DMA Transfer"| G
    G -->|"Forward/Backward"| H
```
Sources: [src/soup_cli/utils/layer_stream.py:8-16](), [src/soup_cli/utils/layer_stream_runtime.py:1-17]()

## Architecture and Implementation

The implementation relies on a "double-read" mechanism. During a training step, each layer is read once during the forward pass and once during the backward pass [src/soup_cli/utils/layer_stream_runtime.py:6-13](). To maintain performance, a `StreamPrefetcher` asynchronously loads the next required layer into the `LayerBufferPool` while the GPU computes the current layer.

### Key Components
- **`StreamingSetupMixin`**: A mixin applied to trainer wrappers (like `SFTTrainerWrapper`) to inject streaming logic into the training lifecycle [src/soup_cli/trainer/sft.py:165-183]().
- **NF4 Bit-Exactness**: The system supports 4-bit NormalFloat (NF4) quantization, ensuring that streamed weights produce logits identical to a resident model [benchmarks/gate-h100-validation.md:37-41]().
- **PEFT Integration**: Trainable parameters (LoRA) remain resident in VRAM, while the `StreamPrefetcher` manages the underlying frozen base weights [src/soup_cli/utils/layer_stream.py:12-15]().

For a deep dive into the runtime implementation, see [Layer Streaming Architecture](#3.1).

## Planning and VRAM Estimation

Before training begins, Soup performs a "pre-flight" check using the `LayerStreamPlanner`. This component forecasts the peak VRAM and expected throughput without requiring the heavy training stack (torch/transformers) to be loaded [src/soup_cli/utils/layer_stream.py:1-6]().

**VRAM Forecasting Logic**
```mermaid
graph TD
    subgraph "Logic: build_stream_plan()"
        P1["[OPTIMIZER_BYTES_PER_PARAM] * adapter_params"]
        P2["[LOGITS_BYTES_PER_ELEMENT] * (vocab * tokens)"]
        P3["[LayerBufferPool] * max_layer_bytes"]
        P4["[VRAM_CONSTANT_OFFSET]"]
    end

    subgraph "Code: utils/layer_stream.py"
        V1["estimate_stream_peak_vram()"]
        V2["forecast_stream_throughput()"]
    end

    P1 & P2 & P3 & P4 --> V1
    V1 --> V2
```
Sources: [src/soup_cli/utils/layer_stream.py:86-143]()

The planner accounts for:
- **Logits Retention**: Memory consumed by the logits and loss calculation, which can be significant for large-vocabulary models [src/soup_cli/utils/layer_stream.py:86-131]().
- **Optimizer State**: VRAM for adapter gradients and Adam states [src/soup_cli/utils/layer_stream.py:135-139]().

For details on how checkpoints are prepared and VRAM is calculated, see [Checkpoint Sharding and VRAM Estimation](#3.2).

## Validation and Performance

The streaming subsystem has been validated on hardware ranging from 4 GB RTX 3050 Laptops to 8x H100 clusters [benchmarks/gate-h100-validation.md:8-12](). 

Key findings include:
- **Bit-Exactness**: Confirmed forward-pass bit-exactness up to 72B models [benchmarks/gate-h100-validation.md:37-41]().
- **Throughput**: Throughput is typically bound by host-to-device (PCIe) transfer speeds rather than GPU compute [benchmarks/gate-h100-validation.md:53-57]().
- **Correctness**: A critical defect related to `bitsandbytes` buffer aliasing was identified and repaired in v0.73.0, ensuring backward-pass gradient exactness [benchmarks/gate-h100-validation.md:60-70]().

For detailed benchmarks and validation logs, see [H100 Validation and Performance Benchmarks](#3.3).

## Child Pages
- [Layer Streaming Architecture](#3.1)
- [Checkpoint Sharding and VRAM Estimation](#3.2)
- [H100 Validation and Performance Benchmarks](#3.3)

---

# Page: Layer Streaming Architecture

# Layer Streaming Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/layer_shard.py](src/soup_cli/utils/layer_shard.py)
- [src/soup_cli/utils/layer_stream.py](src/soup_cli/utils/layer_stream.py)
- [src/soup_cli/utils/layer_stream_runtime.py](src/soup_cli/utils/layer_stream_runtime.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_v07200.py](tests/test_v07200.py)
- [tests/test_v07201.py](tests/test_v07201.py)
- [tests/test_v07202.py](tests/test_v07202.py)
- [tests/test_v07203.py](tests/test_v07203.py)

</details>



Layer Streaming is a VRAM-efficient training subsystem that enables fine-tuning large language models on consumer hardware by breaking the residency requirement of the model's decoder layers. Instead of holding the entire model in VRAM, Soup streams individual layers from a host-side source (RAM or NVMe) into a small, pre-allocated pool of device buffers.

## Core Mechanism

The implementation centers on the principle that only the active layer, its activations, and the LoRA adapters need to reside in VRAM during a specific point in the forward or backward pass.

### Implementation Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `StreamingSetupMixin` | Orchestrates the transition from a resident load to a streamed model build. | [src/soup_cli/trainer/stream_setup.py:84-90]() |
| `build_streamed_model` | The entry point for constructing a model on the `meta` device and attaching the streaming runtime. | [src/soup_cli/utils/layer_stream_runtime.py:382-385]() |
| `LayerBufferPool` | Manages a fixed set of pre-allocated VRAM slots for weights. | [src/soup_cli/utils/layer_stream_runtime.py:534-540]() |
| `StreamPrefetcher` | Handles the asynchronous H2D transfer of the next required layer. | [src/soup_cli/utils/layer_stream_runtime.py:657-660]() |
| `StreamedLayerWrapper` | A `nn.Module` proxy that intercepts calls to a layer to trigger prefetching and buffer synchronization. | [src/soup_cli/utils/layer_stream_runtime.py:794-800]() |

### Data Flow and Parallelism
The system achieves high throughput by overlapping compute and transfer using two or more buffers. While the GPU computes layer $i$, the `StreamPrefetcher` transfers layer $i+1$ on a side stream.

```mermaid
sequenceDiagram
    participant CPU as Host (RAM/NVMe)
    participant H2D as PCIe Bus
    participant VRAM as LayerBufferPool
    participant GPU as Compute Stream

    Note over CPU, GPU: Forward Pass Layer i
    GPU->>VRAM: Wait for Layer i
    GPU->>CPU: Signal Prefetch Layer i+1
    CPU->>H2D: Transfer Layer i+1
    H2D->>VRAM: Fill Slot (i+1 % buffers)
    GPU->>GPU: Compute Layer i (Forward)
    
    Note over CPU, GPU: Forward Pass Layer i+1
    GPU->>VRAM: Wait for Layer i+1
    GPU->>CPU: Signal Prefetch Layer i+2
    GPU->>GPU: Compute Layer i+1
```
**Sources:** [src/soup_cli/utils/layer_stream_runtime.py:6-13](), [benchmarks/probe-v0.73.0-what-bounds-streaming.md:138-140]()

## The Double-Read Backward Pass

A fundamental constraint of layer streaming is that every layer must be read twice per training step. This is a requirement of the chain rule:
1.  **Forward Pass**: Read weights to compute activations.
2.  **Backward Pass**: Read weights again to compute $\frac{\partial L}{\partial x} = W^T \cdot \frac{\partial L}{\partial y}$ to propagate gradients to earlier layers.

Soup implements this by reversing the prefetcher logic during the backward pass, fetching layer $i-1$ while computing the gradients for layer $i$.
**Sources:** [src/soup_cli/utils/layer_stream_runtime.py:9-13]()

## NF4 Bit-Exactness & Sidecar Tensors

Soup supports **NF4 (4-bit NormalFloat)** streaming with bit-exactness relative to resident models. Standard 4-bit weights cannot be simply copied as raw bytes because they rely on a `QuantState` object containing absmax statistics and codebooks.

### Rebuilding QuantState
When a layer is streamed, Soup reconstructs the `bitsandbytes.nn.Params4bit` view over the pooled VRAM buffer.
*   **Packed Nibbles**: Streamed into the buffer pool.
*   **Sidecar Tensors**: `absmax`, `nested_absmax`, and `nested_offset` are streamed and used to rebuild the `QuantState`.
*   **Resident Tables**: The NF4 code tables (`__nf4_code`) are held resident in VRAM to avoid redundant transfers.

**Sources:** [src/soup_cli/utils/layer_shard.py:49-60](), [src/soup_cli/utils/layer_stream_runtime.py:90-115]()

### Double-Read Correctness Fix
A critical defect was identified where `bitsandbytes.MatMul4Bit` stashed weight references on the autograd `ctx` as plain attributes rather than using `save_for_backward`. In a streaming context, this caused the backward pass to read from a VRAM buffer that had already been overwritten by a different layer.

Soup resolves this in `install_dequant_forward` by dequantizing the weight to `bf16` *inside* the gradient checkpointing block. This ensures the dequantized tensor is managed by PyTorch's native `save_for_backward` mechanism, which streaming handles correctly by discarding and recomputing within the local window.

**Sources:** [src/soup_cli/utils/layer_stream_runtime.py:160-184](), [benchmarks/gate-h100-validation.md:60-75]()

## PEFT Marker Stamping

To ensure compatibility with `peft`, streamed models must be "stamped" with markers that normally only appear during a standard `from_pretrained` load.
*   **`is_loaded_in_4bit`**: Without this marker, PEFT dispatches a generic `lora.layer.Linear` path instead of the specialized 4-bit path, leading to significant logit divergence despite identical weights.
*   **Canonical Keys**: The `StreamedLayerWrapper` introduces an `.inner` attribute in the module hierarchy. Soup uses `PeftModel.save_pretrained` logic to strip these internal prefixes, ensuring that saved adapters are compatible with standard inference servers.

**Sources:** [tests/test_v07202.py:12-17](), [tests/test_v07201.py:1-9]()

## Architectural Allowlist

Streaming is gated by a `SUPPORTED_STREAM_ARCHS` allowlist. This prevents silent mis-training that occurs when a model's decoder layout (e.g., multimodal wrappers like `gemma3` vs `gemma3_text`) does not match the expected `model.layers` structure.

```python
SUPPORTED_STREAM_ARCHS = (
    "llama", "qwen2", "qwen3", "mistral", 
    "gemma", "gemma2", "gemma3_text", "phi", "phi3"
)
```
**Sources:** [src/soup_cli/utils/layer_stream.py:74-84](), [tests/test_v07200.py:52-63]()

## VRAM & Throughput Forecaster

The `estimate_stream_peak_vram` function provides a high-accuracy forecast (within 1% error) of the memory requirements.

### Memory Components
*   **Buffer Pool**: Size of $N$ decoder layers (typically 2).
*   **Logits Term**: Budgeted at 14 bytes per element (bf16 logits + fp32 upcast + softmax output + grad).
*   **Activation Term**: Scales with sequence length and batch size, but the transient recompute cost is bounded by a single layer.
*   **Optimizer State**: Resident for adapter parameters only.

**Sources:** [src/soup_cli/utils/layer_stream.py:131-143](), [tests/test_v07203.py:73-78](), [tests/test_v07203.py:118-128]()

---

# Page: Checkpoint Sharding and VRAM Estimation

# Checkpoint Sharding and VRAM Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/gate-v0.72.0-layer-streaming.md](benchmarks/gate-v0.72.0-layer-streaming.md)
- [benchmarks/gate-v0.72.2-nf4.md](benchmarks/gate-v0.72.2-nf4.md)
- [benchmarks/gate-v0.72.3-breadth.md](benchmarks/gate-v0.72.3-breadth.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/layer_shard.py](src/soup_cli/utils/layer_shard.py)
- [src/soup_cli/utils/layer_stream.py](src/soup_cli/utils/layer_stream.py)
- [src/soup_cli/utils/layer_stream_runtime.py](src/soup_cli/utils/layer_stream_runtime.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_v07200.py](tests/test_v07200.py)
- [tests/test_v07202.py](tests/test_v07202.py)

</details>



This page details the pre-flight and preparation subsystems of the Layer Streaming engine. These components handle the offline transformation of standard model checkpoints into streamable shards, the selection of storage tiers (RAM vs. Disk), and the precise estimation of VRAM requirements to ensure a training run fits on the target hardware without silent spills to host memory.

## Checkpoint Sharding Implementation

Layer streaming requires the model to be accessible one decoder layer at a time. Standard HuggingFace checkpoints are often sharded by file size, which does not align with decoder layer boundaries. The sharding process in Soup rewrites these into a format optimized for sequential access.

### `shard_checkpoint` and NF4 Sidecars
The `shard_checkpoint` function [src/soup_cli/utils/layer_shard.py:162-164]() iterates through a source checkpoint and produces:
1.  **Layer Shards**: One `.safetensors` file per decoder layer (e.g., `layer_000.safetensors`).
2.  **Extras Shard**: A single `extras.safetensors` containing non-decoder weights such as `embed_tokens`, `norm`, and `lm_head` [src/soup_cli/utils/layer_shard.py:74-74]().
3.  **Index**: An `index.json` containing metadata about the architecture, dtypes, and quantization specs [src/soup_cli/utils/layer_shard.py:162-182]().

For NF4 (4-bit) streaming, the sharder performs **offline quantization**. It packs weights into `uint8` tensors and extracts "sidecar" tensors required to reconstruct the `bitsandbytes.functional.QuantState` at runtime [src/soup_cli/utils/layer_shard.py:12-17]().

| Sidecar Suffix | Description |
| :--- | :--- |
| `::absmax` | The per-block absolute maximum values [src/soup_cli/utils/layer_shard.py:51-51](). |
| `::nested_absmax` | Secondary absmax values for double quantization [src/soup_cli/utils/layer_shard.py:52-52](). |
| `::nested_offset` | Offsets for double quantization [src/soup_cli/utils/layer_shard.py:53-53](). |

### NF4 Code Tables
The NF4 code table (16 `fp32` values) and the nested code table (256 `fp32` values) are constant across all weights in a model. The sharder extracts these once and stores them in the index to avoid redundant storage [src/soup_cli/utils/layer_shard.py:55-59]().

Sources: [src/soup_cli/utils/layer_shard.py:1-182](), [tests/test_v07202.py:147-178]()

## VRAM and Throughput Estimation

Before training begins, Soup performs a rigorous pre-flight estimation. This prevents "silent failures" where a model technically runs but spills into host memory via WDDM (on Windows), resulting in a 10x performance degradation [benchmarks/gate-h100-validation.md:98-100]().

### `build_stream_plan` and Peak VRAM
The `build_stream_plan` function [src/soup_cli/utils/layer_stream.py:284-284]() calculates the expected VRAM usage based on several factors:
*   **Resident Components**: Embeddings, final norms, and LoRA adapters [src/soup_cli/utils/layer_stream.py:13-15]().
*   **Buffer Pool**: A pool of `n` buffers (default 2) that hold the currently active and prefetched layers [src/soup_cli/utils/layer_stream.py:40-42]().
*   **Logits and Loss**: The largest activation term. Soup charges `14 bytes` per logit element (12 for loss arithmetic + 2 for retention) [src/soup_cli/utils/layer_stream.py:127-131]().

### Throughput Forecasting
`forecast_stream_throughput` [src/soup_cli/utils/layer_stream.py:228-228]() estimates training speed by calculating the TFLOPS required for the specific model and batch size. It assumes `6 FLOPs` per parameter per token, accounting for the mandatory gradient checkpointing used in streaming (2 forward + 2 recompute + 2 backward) [src/soup_cli/utils/layer_stream.py:59-62]().

### Estimation Constants
| Variable | Value / Formula | Source |
| :--- | :--- | :--- |
| `OPTIMIZER_BYTES_PER_PARAM` | 16 (fp32 weight + grad + m + v) | [src/soup_cli/utils/layer_stream.py:139-139]() |
| `LOGITS_BYTES_PER_ELEMENT` | 14 | [src/soup_cli/utils/layer_stream.py:131-131]() |
| `RAM_TIER_HEADROOM` | 0.7 (Model must fit in 70% of free RAM) | [src/soup_cli/utils/layer_stream.py:37-37]() |

Sources: [src/soup_cli/utils/layer_stream.py:31-280](), [benchmarks/probe-v0.73.0-what-bounds-streaming.md:126-134]()

## Storage Tier Selection Logic

Soup dynamically selects between **RAM** and **Disk** tiers based on available host resources and hardware capabilities.

### Tier Selection Flow
1.  **RAM Tier**: The sharded model is loaded into CPU RAM. This is preferred for performance. It is selected if the model size is less than 70% of free system RAM [src/soup_cli/utils/layer_stream.py:37-37]().
2.  **Disk Tier**: Shards are read directly from disk using `safetensors.torch.load_file`. This is used when the model is too large for system RAM.
3.  **HDD Refusal**: Soup explicitly refuses to run the Disk tier on HDDs or SATA SSDs due to the high number of seeks required (e.g., 160 seeks per step for an 80-layer model), which would make training non-viable [tests/test_v07200.py:90-108]().

### Pinning Decision
For the RAM tier, Soup attempts to use **Pinned Memory** (Page-locked) to maximize host-to-device transfer speed. The `decide_pinning` function [src/soup_cli/utils/layer_stream.py:204-204]() checks the system's measured pinned memory ceiling (often ~7-8 GB on consumer laptops). If the model exceeds this, it falls back to pageable memory and warns the user of the ~6.5x throughput penalty [benchmarks/gate-h100-validation.md:98-100]().

Sources: [src/soup_cli/utils/layer_stream.py:31-220](), [tests/test_v07200.py:72-108](), [benchmarks/probe-v0.73.0-what-bounds-streaming.md:70-75]()

## Entity Mapping Diagrams

### Checkpoint Sharding Data Flow
This diagram maps the natural language concept of "Sharding" to the code entities in `layer_shard.py`.

```mermaid
graph TD
    subgraph "Natural Language: Sharding Process"
        A["HF Checkpoint"] --> B["Offline Quantization"]
        B --> C["Layered Output"]
    end

    subgraph "Code Entity Space (layer_shard.py)"
        direction LR
        B_code["shard_checkpoint"] -- "Uses" --> Q["NF4WeightSpec"]
        B_code -- "Writes" --> I["ShardIndex"]
        B_code -- "Produces" --> S1["layer_NNN.safetensors"]
        B_code -- "Produces" --> S2["extras.safetensors"]
        
        I -- "Contains" --> K1["NF4_CODE_KEY"]
        I -- "Contains" --> K2["NF4_NESTED_CODE_KEY"]
    end

    A --> B_code
```
Sources: [src/soup_cli/utils/layer_shard.py:1-182]()

### Pre-flight Estimation Logic
This diagram associates VRAM estimation concepts with the specific constants and functions in `layer_stream.py`.

```mermaid
graph TD
    subgraph "Natural Language: Pre-flight"
        P["VRAM Estimation"]
        T["Tier Selection"]
    end

    subgraph "Code Entity Space (layer_stream.py)"
        P --> E1["estimate_stream_peak_vram"]
        E1 -- "Factor" --> C1["LOGITS_BYTES_PER_ELEMENT"]
        E1 -- "Factor" --> C2["OPTIMIZER_BYTES_PER_PARAM"]
        
        T --> E2["build_stream_plan"]
        E2 -- "Decision" --> D1["choose_tier"]
        E2 -- "Decision" --> D2["decide_pinning"]
        
        D1 -- "Limit" --> L1["RAM_TIER_HEADROOM"]
    end
```
Sources: [src/soup_cli/utils/layer_stream.py:31-284]()

---

# Page: H100 Validation and Performance Benchmarks

# H100 Validation and Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/gate-v0.72.0-layer-streaming.md](benchmarks/gate-v0.72.0-layer-streaming.md)
- [benchmarks/gate-v0.72.2-nf4.md](benchmarks/gate-v0.72.2-nf4.md)
- [benchmarks/gate-v0.72.3-breadth.md](benchmarks/gate-v0.72.3-breadth.md)
- [benchmarks/gate-v0.72.4-preference-losses.md](benchmarks/gate-v0.72.4-preference-losses.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [src/soup_cli/trainer/_trl_compat.py](src/soup_cli/trainer/_trl_compat.py)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [tests/test_code_review_medium_low.py](tests/test_code_review_medium_low.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_trl_preference_config_contract.py](tests/test_trl_preference_config_contract.py)
- [tests/test_trl_version_compat.py](tests/test_trl_version_compat.py)
- [tests/test_v07204.py](tests/test_v07204.py)

</details>



This page documents the hardware validation and performance profiling of the Soup layer streaming engine on NVIDIA H100 (sm90) hardware. These measurements established bit-exactness at scale, identified critical defects in third-party library interactions, and characterized the throughput boundaries of the streaming method compared to resident training and DeepSpeed ZeRO-3.

## Validation Findings

The H100 validation gate was conducted to verify that the layer streaming implementation, originally developed on consumer hardware (RTX 3050 Laptop), maintained correctness and performance on datacenter-grade hardware and at model sizes (8B to 72B) that exceeded the resident capacity of the original development environment [benchmarks/gate-h100-validation.md:8-11]().

### Bit-Exactness Ledger
Correctness is measured in two independent halves: **Forward** (logits comparison via `torch.equal`) and **Backward** (LoRA gradient comparison). The validation established that forward passes are bit-exact across all tested sizes, while the backward pass required specific repairs for layers exceeding ~165 MiB in NF4 format [benchmarks/gate-h100-validation.md:28-33]().

| Model Size | Quantization | Forward | Backward (Pre-Repair) | Backward (Post-Repair) |
| :--- | :--- | :--- | :--- | :--- |
| 0.5B | NF4 | Exact | Exact | Exact |
| 8B | NF4 | Exact | Exact | Exact |
| 14B | NF4 | Exact | Exact | Exact |
| 32B | NF4 | Exact | **WRONG** (8-12/256) | **Exact** (256/256) |
| 72B | NF4 | Exact | **WRONG** (8/320) | **Exact** (320/320) |

*Sources: [benchmarks/gate-h100-validation.md:37-52](), [benchmarks/gate-h100-validation.md:101-108]()*

## Buffer Aliasing Defect

Validation surfaced a silent correctness defect in the interaction between `bitsandbytes.MatMul4Bit` and PyTorch gradient checkpointing.

### The Mechanism
The `bitsandbytes.MatMul4Bit` operation stashes packed weights and `quant_state` as plain attributes on the autograd `ctx` instead of using `save_for_backward`. When gradient checkpointing is active, it discards and recomputes saved tensors, but it cannot see these plain attributes [benchmarks/gate-h100-validation.md:60-64](). 

In a layer streaming context, the reference captured during the forward pass aliases the shared `stream_buffers`. By the time the backward pass occurs, that specific buffer slot has been refilled with a different layer's data, causing the backward pass to read incorrect weights [benchmarks/gate-h100-validation.md:64-66]().

### The Repair (STEP 14)
The defect was repaired by moving dequantization inside the checkpointed region. By dequantizing the layer before it reaches `MatMul4Bit`, the weight is kept out of the `bitsandbytes` stashing logic entirely [benchmarks/gate-h100-validation.md:101-102](). This fix was gated on real 72B models, achieving 320/320 exact gradients with a minor throughput penalty of -3.7% [benchmarks/gate-h100-validation.md:105-107]().

*Sources: [benchmarks/gate-h100-validation.md:60-75](), [benchmarks/gate-h100-validation.md:101-111]()*

## Performance Profiling

### Compute vs. Transfer Bound
Initial assumptions suggested layer streaming was bound by host-to-device (H2D) transfer rates. Profiling on H100 and RTX 3050 revealed that the implementation is effectively **compute-bound**, not transfer-bound [benchmarks/probe-v0.73.0-what-bounds-streaming.md:15-16]().

*   **Stall Analysis:** On a 4.19s training step, the compute stream stalled on H2D transfers for only 0.0084s (0.20% of step time) [benchmarks/probe-v0.73.0-what-bounds-streaming.md:131]().
*   **Ablation Results:** Deleting every byte of H2D traffic only improved throughput by 1.44%. In contrast, removing NF4 dequantization improved throughput by 9.8% [benchmarks/probe-v0.73.0-what-bounds-streaming.md:160-161]().

### Comparative Benchmarks
Layer streaming is positioned for scenarios where the model does not fit in resident VRAM. When compared to DeepSpeed ZeRO-3 (CPU Offload) on the same H100 hardware:
*   **Throughput:** 2.93x faster than ZeRO-3 [benchmarks/gate-h100-validation.md:58-59]().
*   **VRAM Efficiency:** 9.7x less peak VRAM required [benchmarks/gate-h100-validation.md:59]().

### Performance Architecture Flow
The following diagram illustrates the data flow between the `StreamPrefetcher` and the GPU execution, highlighting the hidden nature of the transfers.

**Layer Streaming Execution Flow**
```mermaid
graph TD
    subgraph "Host (RAM Tier)"
        [Layer_N_Weights] --> [Pinned_Memory_Buffer]
    end

    subgraph "GPU Device"
        subgraph "Prefetch_Stream"
            [Pinned_Memory_Buffer] -- "async H2D copy" --> [LayerBufferPool_Slot_B]
        end

        subgraph "Compute_Stream"
            [LayerBufferPool_Slot_A] --> [Dequant_Kernel]
            [Dequant_Kernel] --> [MatMul_Compute]
            [MatMul_Compute] --> [Compute_Event_Sync]
        end
    end

    [Compute_Event_Sync] -. "Signal" .-> [Prefetch_Stream]
    [LayerBufferPool_Slot_B] -- "Next Layer" --> [Compute_Stream]

    style [LayerBufferPool_Slot_A] stroke-dasharray: 5 5
    style [LayerBufferPool_Slot_B] stroke-dasharray: 5 5
```
*Sources: [benchmarks/probe-v0.73.0-what-bounds-streaming.md:114-142](), [src/soup_cli/trainer/stream_setup.py:120-126]()*

## Multi-GPU Guard and Linux Findings

Validation on multi-GPU H100 nodes surfaced incompatibilities with standard HuggingFace `Trainer` behaviors.

### DataParallel Incompatibility
The `transformers` library automatically wraps models in `nn.DataParallel` if `n_gpu > 1` and the run is not distributed. `DataParallel` requires all parameters to be on `device_ids[0]`, which conflicts with the layer streaming architecture that keeps the decoder on the `meta` device [src/soup_cli/trainer/stream_setup.py:46-53]().

Soup implements a mandatory guard `refuse_if_data_parallel` in `StreamingSetupMixin` to prevent this failure, instructing users to set `CUDA_VISIBLE_DEVICES=0` for single-GPU streaming [src/soup_cli/trainer/stream_setup.py:72-81]().

### Liger Kernel Integration
Profiling on H100 included the application of `liger-kernel` fused operations (RMSNorm, SwiGLU, etc.).
*   **Impact:** 12.9% VRAM saving and 5.1% throughput increase for Llama-3.1-8B [src/soup_cli/utils/liger.py:5-9]().
*   **Logic:** `apply_liger_kernel` patches the model class before instantiation to use optimized fused kernels [src/soup_cli/utils/liger.py:37-43]().

**Hardware Validation Code Entities**
```mermaid
graph LR
    subgraph "Validation Logic"
        [gate-h100-validation.md] -- "Defines" --> [Exactness_Ledger]
        [gate-h100-validation.md] -- "Diagnoses" --> [Aliasing_Defect]
    end

    subgraph "Code Implementation"
        [StreamingSetupMixin] -- "calls" --> [refuse_if_data_parallel]
        [refuse_if_data_parallel] -- "guards" --> [src/soup_cli/trainer/stream_setup.py]
        [apply_liger_kernel] -- "optimizes" --> [src/soup_cli/utils/liger.py]
    end

    [Aliasing_Defect] -. "Repaired in" .-> [build_streamed_model]
    [Exactness_Ledger] -- "Verified by" --> [tests/test_v07204.py]
```
*Sources: [src/soup_cli/trainer/stream_setup.py:45-81](), [src/soup_cli/utils/liger.py:37-50](), [benchmarks/gate-h100-validation.md:1-111]()*

## Infrastructure and OS Observations
*   **Disk Classification:** `detect_disk_kind` incorrectly classified 1.5 GB/s virtio disks as HDDs, requiring logic adjustments for virtualized environments [benchmarks/gate-h100-validation.md:89]().
*   **Memory Pinning:** Disabling memory pinning resulted in a **6.56x throughput loss** at 32B NF4, confirming that pinned host buffers are non-negotiable for performance [benchmarks/gate-h100-validation.md:98-100]().
*   **Convergence:** Models trained via streaming showed no degradation in quality, with a mean difference of +0.006 in `soup ship` scores compared to resident training [benchmarks/gate-h100-validation.md:81-84]().

*Sources: [benchmarks/gate-h100-validation.md:85-100](), [benchmarks/probe-v0.73.0-what-bounds-streaming.md:70-75]()*

---

# Page: PEFT and Adapter Management

# PEFT and Adapter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [examples/reward_hacking/rewards.py](examples/reward_hacking/rewards.py)
- [src/soup_cli/commands/adapters.py](src/soup_cli/commands/adapters.py)
- [src/soup_cli/monitoring/trace_logger.py](src/soup_cli/monitoring/trace_logger.py)
- [src/soup_cli/utils/adapter_arithmetic.py](src/soup_cli/utils/adapter_arithmetic.py)
- [src/soup_cli/utils/adapter_merge.py](src/soup_cli/utils/adapter_merge.py)
- [src/soup_cli/utils/lisa.py](src/soup_cli/utils/lisa.py)
- [src/soup_cli/utils/mod.py](src/soup_cli/utils/mod.py)
- [src/soup_cli/utils/peft_wiring.py](src/soup_cli/utils/peft_wiring.py)
- [src/soup_cli/utils/reward_hack_control.py](src/soup_cli/utils/reward_hack_control.py)
- [src/soup_cli/utils/reward_hacking.py](src/soup_cli/utils/reward_hacking.py)
- [src/soup_cli/utils/rl_checkpoint.py](src/soup_cli/utils/rl_checkpoint.py)
- [tests/test_code_review_deferred.py](tests/test_code_review_deferred.py)
- [tests/test_issue305_mixed_rank_arithmetic.py](tests/test_issue305_mixed_rank_arithmetic.py)
- [tests/test_v07126.py](tests/test_v07126.py)
- [tests/test_v07134.py](tests/test_v07134.py)

</details>



Soup provides a comprehensive suite for Parameter-Efficient Fine-Tuning (PEFT) and the subsequent management of trained adapters. This subsystem covers a wide range of LoRA variants, sophisticated adapter arithmetic for merging and scaling, and specialized tools for speculative decoding and security validation.

## LoRA Variants and PEFT Wiring

Soup supports an extensive "PEFT Zoo" beyond standard LoRA, enabling high-performance training on constrained hardware. The `peft_wiring.py` utility serves as the central hub for attaching callbacks and applying surgical patches to models before and after adapter attachment [src/soup_cli/utils/peft_wiring.py:1-11]().

### Supported Techniques
*   **LoRA Variants:** Includes DoRA (Weight-Decomposed LoRA), rsLoRA (Rank-Stabilized), VeRA, OLoRA, and PiSSA [docs/peft-and-efficiency.md:5-18]().
*   **Layerwise Importance Sampling (LISA):** Provides full-FT quality at LoRA-like memory footprints by selectively unfreezing layers during training [docs/commands.md:35-35]().
*   **ReLoRA:** Multi-trainer support for ReLoRA callbacks to restart and merge adapters periodically [src/soup_cli/utils/peft_wiring.py:51-76]().
*   **Surgical Patches:** Automated fixes for specific architectures, such as swapping `ClippableLinear` in Gemma models or stripping dropout from 3D-experts in MoE models [src/soup_cli/utils/peft_wiring.py:21-49]().

For implementation details on specific methods, see [LoRA Variants and PEFT Wiring](#4.1).

### PEFT System Overview
The following diagram illustrates how the `peft_wiring.py` hub orchestrates the lifecycle of a model during training.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User soup.yaml"]
    end

    subgraph "Code Entity Space"
        direction TB
        PW["peft_wiring.py"]
        PRE["apply_pre_lora_patches()"]
        POST["apply_post_lora_patches()"]
        LISA["attach_lisa_callback()"]
        RELORA["attach_relora_callback()"]
        
        UserConfig --> PW
        PW --> PRE
        PW --> LISA
        PW --> RELORA
        PW --> POST
        
        PRE --> |"Gemma Clippable Patch"| Model["Base Model"]
        POST --> |"3D MoE Dropout Strip"| Model
    end
```
Sources: [src/soup_cli/utils/peft_wiring.py:21-102](), [docs/commands.md:35-36]()

## Adapter Arithmetic and Merging

The `soup adapters` CLI group provides a "git-like" experience for managing LoRA adapters [src/soup_cli/commands/adapters.py:1-12](). A core feature is **Task Arithmetic**, allowing users to combine adapters using mathematical expressions (e.g., `coder + 0.5*math - toxic`) [src/soup_cli/utils/adapter_arithmetic.py:1-5]().

### Core Capabilities
*   **Same-Rank Arithmetic:** Performs signed, un-normalized element-wise combination of task vectors [src/soup_cli/utils/adapter_arithmetic.py:8-11]().
*   **Mixed-Rank Concatenation:** Merges adapters of different ranks via stacking, with optional SVD truncation to cap the final rank [src/soup_cli/utils/adapter_arithmetic.py:12-16]().
*   **Evolutionary Merging:** Uses CMA-ES to search for optimal merge weights based on evaluation performance [docs/adapters-and-governance.md:36-46]().
*   **Security & Safety:** Includes an `adapter backdoor scanner` and `strict safetensors` validation to prevent pickle-based exploits [docs/adapters-and-governance.md:22-24]().

For details on merge strategies and task-vector algebra, see [Adapter Arithmetic and Merging](#4.2).

### Adapter Management CLI
| Command | Purpose |
| :--- | :--- |
| `soup adapters list` | Scans directories for `adapter_config.json` and lists metadata [src/soup_cli/commands/adapters.py:72-78]() |
| `soup adapters info` | Shows detailed rank, alpha, and target module metadata [src/soup_cli/commands/adapters.py:127-131]() |
| `soup adapters compare` | Side-by-side comparison of two adapter configurations [src/soup_cli/commands/adapters.py:177-182]() |
| `soup merge` | Standard merging of LoRA weights into a base model [docs/commands.md:31-31]() |

Sources: [src/soup_cli/commands/adapters.py:1-200](), [src/soup_cli/utils/adapter_arithmetic.py:1-20]()

## Speculative Decoding and Draft Models

Soup integrates speculative decoding to accelerate inference by pairing a large "target" model with a smaller "draft" model. The system provides tools to distill these draft models directly from the target [docs/serving-and-export.md:26-27]().

### Key Features
*   **Draft Distillation:** The `soup draft distill` pipeline creates student models optimized for the target model's output distribution [docs/serving-and-export.md:26-26]().
*   **Performance Measurement:** `soup draft measure` benchmarks acceptance rates and throughput gains [docs/serving-and-export.md:26-26]().
*   **Auto-Pairing:** The server can automatically pair models with appropriate drafts using the `--auto-spec` flag [docs/commands.md:68-68]().

For details on the distillation pipeline and benchmarking, see [Speculative Decoding and Draft Models](#4.3).

### Speculative Decoding Logic
This diagram maps the CLI flags to the internal distillation and serving entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        DistillCmd["soup draft distill"]
        ServeCmd["soup serve --speculative-decoding"]
    end

    subgraph "Code Entity Space"
        direction TB
        DR["Draft Registry"]
        ST["Student-Teacher Distillation"]
        VLLM["vLLM / SGLang Backend"]
        
        DistillCmd --> ST
        ST --> DR
        ServeCmd --> VLLM
        DR --> VLLM
    end
```
Sources: [docs/commands.md:67-68](), [docs/serving-and-export.md:26-27]()

## Reward Hacking Detection and Mitigation

For RLHF tasks (GRPO, PPO), Soup includes a closed-loop system to detect and mitigate "reward hacking" (where the model exploits the reward function, often resulting in repetitive or abnormally long outputs) [src/soup_cli/utils/reward_hack_control.py:1-10]().

### Mitigation Strategies
*   **Log Only:** Instruments the run with telemetry without altering training [src/soup_cli/utils/reward_hack_control.py:7-7]().
*   **KL Control:** A "bang-bang" controller that adjusts the KL penalty or $\beta$ coefficient dynamically [src/soup_cli/utils/reward_hack_control.py:8-8]().
*   **PID-Lagrangian:** A sophisticated controller with a rollback escalation ladder to revert the model to a "healthy" state if hacking is detected [src/soup_cli/utils/reward_hack_control.py:9-9]().

Sources: [src/soup_cli/utils/reward_hack_control.py:1-27](), [tests/test_v07126.py:1-13]()

---

# Page: LoRA Variants and PEFT Wiring

# LoRA Variants and PEFT Wiring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/reward_hacking/rewards.py](examples/reward_hacking/rewards.py)
- [src/soup_cli/commands/adapters.py](src/soup_cli/commands/adapters.py)
- [src/soup_cli/monitoring/trace_logger.py](src/soup_cli/monitoring/trace_logger.py)
- [src/soup_cli/utils/adapter_arithmetic.py](src/soup_cli/utils/adapter_arithmetic.py)
- [src/soup_cli/utils/adapter_merge.py](src/soup_cli/utils/adapter_merge.py)
- [src/soup_cli/utils/lisa.py](src/soup_cli/utils/lisa.py)
- [src/soup_cli/utils/mod.py](src/soup_cli/utils/mod.py)
- [src/soup_cli/utils/multipack_trainer.py](src/soup_cli/utils/multipack_trainer.py)
- [src/soup_cli/utils/peft_wiring.py](src/soup_cli/utils/peft_wiring.py)
- [src/soup_cli/utils/reward_hack_control.py](src/soup_cli/utils/reward_hack_control.py)
- [src/soup_cli/utils/reward_hacking.py](src/soup_cli/utils/reward_hacking.py)
- [src/soup_cli/utils/rl_checkpoint.py](src/soup_cli/utils/rl_checkpoint.py)
- [tests/test_code_review_deferred.py](tests/test_code_review_deferred.py)
- [tests/test_issue305_mixed_rank_arithmetic.py](tests/test_issue305_mixed_rank_arithmetic.py)
- [tests/test_quant_menu.py](tests/test_quant_menu.py)
- [tests/test_v0405_part_a.py](tests/test_v0405_part_a.py)
- [tests/test_v07119.py](tests/test_v07119.py)
- [tests/test_v07126.py](tests/test_v07126.py)
- [tests/test_v07134.py](tests/test_v07134.py)

</details>



This page covers the Parameter-Efficient Fine-Tuning (PEFT) subsystem in Soup, detailing the supported LoRA variants, the surgical patching mechanisms, and the centralized wiring logic that enables advanced techniques like ReLoRA and LISA across all training tasks.

## PEFT Wiring Architecture

The `peft_wiring.py` module serves as the central hub for integrating PEFT methods into the training lifecycle. It abstracts the complexity of attaching callbacks and applying model-specific patches, ensuring that features like ReLoRA and LISA work consistently across SFT, DPO, GRPO, and other transformer-based trainers `[src/soup_cli/utils/peft_wiring.py:1-11]()`.

### Pre and Post LoRA Patching
Soup utilizes surgical patches to handle architectural edge cases that standard PEFT implementations might miss:
*   **Pre-LoRA Patches**: Currently handles Gemma-4 specific requirements by swapping `ClippableLinear` for standard `nn.Linear` layers before LoRA adapters are applied `[src/soup_cli/utils/peft_wiring.py:21-35]()`.
*   **Post-LoRA Patches**: Automatically detects 3D fused-MoE experts (based on `weight.ndim == 3`) and strips LoRA dropout to ensure compatibility with expert-parallel architectures `[src/soup_cli/utils/peft_wiring.py:37-49]()`.

### PEFT Wiring Data Flow
The following diagram illustrates how `peft_wiring.py` orchestrates the setup of a model and trainer for PEFT tasks.

**PEFT Setup and Callback Attachment**
```mermaid
graph TD
    subgraph "Trainer Initialization"
        A["Trainer._setup_transformers()"] --> B["apply_pre_lora_patches"]
        B --> C["Load PEFT Model"]
        C --> D["apply_post_lora_patches"]
    end

    subgraph "peft_wiring.py Helpers"
        B -- "is_gemma4_model" --> B1["apply_gemma4_clippable_patch"]
        D -- "weight.ndim == 3" --> D1["strip_lora_dropout_for_3d_experts"]
        
        E["attach_relora_callback"] --> E1["ReLoRACallback"]
        F["attach_lisa_callback"] --> F1["LisaCallback"]
        G["attach_curriculum_callback"] --> G1["DynamicCurriculumCallback"]
    end

    D --> H["Trainer.train()"]
    H --> E
    H --> F
    H --> G
```
**Sources:** `[src/soup_cli/utils/peft_wiring.py:21-102]()`

---

## Supported PEFT Variants

Soup supports a wide array of PEFT methods, ranging from standard LoRA to dynamic sampling techniques.

| Method | Implementation Detail | Configuration Field |
| :--- | :--- | :--- |
| **Standard LoRA** | Low-Rank Adaptation via `peft`. | `training.quantization` |
| **ReLoRA** | Multi-round low-rank restarts with optimizer resets. | `training.relora_steps` |
| **LISA** | Layerwise Importance Sampled AdamW. Randomly samples layers to remain trainable. | `training.lisa_enabled` |
| **DoRA** | Weight-Decomposed Low-Rank Adaptation. | `peft` backend |
| **VeRA** | Vector-based Random Aggregation. | `peft` backend |
| **PiSSA** | Principal Singular values and Singular vectors Adaptation. | `peft` backend |

### LISA (Layerwise Importance Sampled AdamW)
LISA `[arXiv:2403.17919]` provides full-FT quality with LoRA-like memory efficiency. It functions by freezing all decoder layers except for a randomly sampled subset (defined by `lisa_num_layers`) at fixed intervals `[src/soup_cli/utils/lisa.py:1-6]()`.

*   **Always-On Layers**: Input embeddings, LM head, and final layer norms are always kept trainable to maintain model stability `[src/soup_cli/utils/lisa.py:35-46]()`.
*   **Optimizer State**: When layers are re-frozen, their optimizer state is cleared to save VRAM `[src/soup_cli/utils/lisa.py:8-14]()`.
*   **Implementation**: Handled by `LisaCallback`, which toggles `requires_grad` on parameters during `on_step_end` based on the `LisaPolicy` `[src/soup_cli/utils/lisa.py:104-145]()`.

### ReLoRA
ReLoRA implementation in Soup allows for high-rank updates by performing periodic merges of LoRA weights back into the main weights followed by an optimizer reset `[src/soup_cli/utils/peft_wiring.py:51-77]()`.
*   **Policy**: Controlled via `ReLoRAPolicy`, which manages `warmup_ratio`, `prune_ratio`, and reset behavior `[src/soup_cli/utils/peft_wiring.py:69-74]()`.

---

## Adapter Arithmetic and Management

Soup provides a specialized engine for performing algebra on LoRA adapters without requiring the full `transformers` or `torch` stack for parsing.

### Task Arithmetic Expressions
The `parse_expression` function supports complex strings like `"coder + 0.5*math - toxic"` `[src/soup_cli/utils/adapter_arithmetic.py:75-87]()`.
*   **Linear Path**: Standard element-wise combination for same-rank adapters `[src/soup_cli/utils/adapter_arithmetic.py:8-11]()`.
*   **Concat Path**: Handles mixed-rank adapters by stacking factors (PEFT `cat` style). It supports an optional truncated-SVD refactor to cap the resulting rank via `merge_task_arithmetic_concat` `[src/soup_cli/utils/adapter_arithmetic.py:12-16]()`.

### Security and Safety Limits
To prevent Denial of Service (DoS) during merging, the following limits are enforced:
*   **Max Expression Length**: 4096 characters `[src/soup_cli/utils/adapter_arithmetic.py:32]()`.
*   **Max Terms**: 64 distinct adapters `[src/soup_cli/utils/adapter_arithmetic.py:33]()`.
*   **Concat Rank Cap**: Total rank is capped at 4096 `[src/soup_cli/utils/adapter_arithmetic.py:42]()`.
*   **Output Elements**: Total tensor elements capped at $2^{31}$ (~8.6 GB in float32) `[src/soup_cli/utils/adapter_arithmetic.py:49]()`.

**Adapter Arithmetic Logic**
```mermaid
graph LR
    subgraph "Expression Parsing"
        Input["'A + 0.5*B'"] --> P["parse_expression"]
        P --> T["list[TaskTerm]"]
    end

    subgraph "Merging Engine"
        T --> M{Rank Match?}
        M -- "Same Rank" --> L["merge_task_arithmetic"]
        M -- "Mixed Rank" --> C["merge_task_arithmetic_concat"]
        C --> SVD["Optional SVD Truncation"]
    end

    subgraph "Output"
        L --> Out["Merged Adapter"]
        SVD --> Out
    end
```
**Sources:** `[src/soup_cli/utils/adapter_arithmetic.py:1-50]()`, `[src/soup_cli/utils/adapter_arithmetic.py:75-192]()`

---

## Adapter Management CLI
The `soup adapters` command group provides tools for inspecting and comparing adapters:
*   **`list`**: Recursively scans for `adapter_config.json` and displays base model, rank, and size `[src/soup_cli/commands/adapters.py:72-125]()`.
*   **`info`**: Displays detailed metadata including `target_modules` and `lora_alpha` `[src/soup_cli/commands/adapters.py:127-176]()`.
*   **`compare`**: Provides a side-by-side comparison of two adapter configurations `[src/soup_cli/commands/adapters.py:178-198]()`.

**Sources:**
* `src/soup_cli/utils/peft_wiring.py`
* `src/soup_cli/utils/lisa.py`
* `src/soup_cli/utils/adapter_arithmetic.py`
* `src/soup_cli/commands/adapters.py`
* `tests/test_v07134.py`
* `tests/test_issue305_mixed_rank_arithmetic.py`

---

# Page: Adapter Arithmetic and Merging

# Adapter Arithmetic and Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/adapters.py](src/soup_cli/commands/adapters.py)
- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/utils/adapter_arithmetic.py](src/soup_cli/utils/adapter_arithmetic.py)
- [src/soup_cli/utils/adapter_merge.py](src/soup_cli/utils/adapter_merge.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [src/soup_cli/utils/lisa.py](src/soup_cli/utils/lisa.py)
- [tests/test_issue305_mixed_rank_arithmetic.py](tests/test_issue305_mixed_rank_arithmetic.py)
- [tests/test_v0550.py](tests/test_v0550.py)
- [tests/test_v0550_followups.py](tests/test_v0550_followups.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)
- [tests/test_v07134.py](tests/test_v07134.py)

</details>



The `soup adapters` subsystem provides advanced utilities for manipulating Parameter-Efficient Fine-Tuning (PEFT) artifacts. This includes performing task-vector algebra (addition, subtraction, scaling), merging multiple adapters using state-of-the-art algorithms (TIES, DARE), and enforcing governance via license compatibility gates.

## Adapter Arithmetic

The `soup adapters arithmetic` command implements task arithmetic (arXiv:2212.04089) for LoRA adapters. It allows users to combine specialized capabilities or subtract unwanted behaviors (e.g., toxicity) using a mathematical expression syntax.

### Expression Parsing
The system uses a custom grammar-based parser in `soup_cli.utils.adapter_arithmetic.parse_expression` [src/soup_cli/utils/adapter_arithmetic.py:75-192](). It avoids `eval()` for security, instead utilizing regex-based tokenization to identify coefficients and adapter names.

*   **Supported Syntax**: `adapter1 + 0.5*adapter2 - 0.2*adapter3`
*   **Safety Guards**:
    *   Maximum expression length: 4096 characters [src/soup_cli/utils/adapter_arithmetic.py:32]().
    *   Maximum distinct terms: 64 [src/soup_cli/utils/adapter_arithmetic.py:33]().
    *   Coefficient magnitude cap: $10^6$ [src/soup_cli/utils/adapter_arithmetic.py:34]().

### Merge Paths
Depending on the ranks of the input adapters, the engine selects one of two implementation paths:

1.  **Same-Rank (Element-wise)**: A fast path for adapters sharing the same LoRA rank $r$. It performs a signed, un-normalized, element-wise combination of the `lora_A` and `lora_B` tensors [src/soup_cli/utils/adapter_arithmetic.py:8-11](). To maintain linear scaling of the reconstructed $\Delta W$, the coefficient $c$ is factored as $\sqrt{|c|}$ and applied to both A and B tensors [src/soup_cli/utils/adapter_arithmetic.py:195-207]().
2.  **Mixed-Rank (Concatenation)**: Triggered when input adapters have different ranks or when the `--rank` flag is used [src/soup_cli/utils/adapter_arithmetic.py:12-16](). It stacks adapter factors such that $B_{out} @ A_{out} = \sum c_i \cdot (B_i @ A_i)$ exactly [tests/test_issue305_mixed_rank_arithmetic.py:8-9]().

### SVD Truncation
For mixed-rank merges, the resulting rank is the sum of input ranks ($\sum r_i$). To prevent rank explosion, users can specify a target rank via `--rank`, which triggers a **Truncated SVD** reconstruction [tests/test_issue305_mixed_rank_arithmetic.py:138-158](). This finds the best low-rank approximation of the combined task vector.

**Arithmetic Data Flow**

```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["soup adapters arithmetic"]
    end

    subgraph "Parser (soup_cli.utils.adapter_arithmetic)"
        PE["parse_expression()"]
        TT["TaskTerm (name, coeff)"]
    end

    subgraph "Math Engine"
        MTA["merge_task_arithmetic()"]
        MTAC["merge_task_arithmetic_concat()"]
        SVD["SVD Truncation"]
    end

    CMD --> PE
    PE --> TT
    TT --> MTA
    MTA -- "Mixed Rank or --rank" --> MTAC
    MTAC --> SVD
    SVD --> Result["Merged Safetensors"]
```
**Sources:** [src/soup_cli/utils/adapter_arithmetic.py:1-50](), [tests/test_v07134.py:26-175](), [tests/test_issue305_mixed_rank_arithmetic.py:1-11]()

---

## Adapter Merging Strategies

The `soup adapters merge` command supports sophisticated weight merging techniques designed to reduce interference between conflicting updates.

### Supported Strategies
| Strategy | Implementation | Description |
| :--- | :--- | :--- |
| `linear` | `merge_linear` | Standard weighted average [src/soup_cli/utils/adapter_merge.py:92-123](). |
| `ties` | `merge_ties` | Trim low magnitudes, elect majority sign, and perform disjoint averaging [src/soup_cli/utils/adapter_merge.py:126-179](). |
| `dare` | `merge_dare` | Randomly drop parameters and rescale by $1/(1-density)$ to maintain expectation [src/soup_cli/utils/adapter_merge.py:182-188](). |
| `svd` | `merge_svd` | Merges full weights and decomposes back to low-rank [src/soup_cli/utils/adapter_merge.py:8-9](). |
| `cmaes` | CLI Dispatch | Evolutionary search for optimal merge weights (requires evaluation suite) [src/soup_cli/utils/adapter_merge.py:34-35](). |

### Implementation Details
*   **TIES Majority Sign**: The implementation in `merge_ties` defaults to a positive sign in the event of a tie to prevent zeroing out parameters where signs are equally split [src/soup_cli/utils/adapter_merge.py:168-169]().
*   **DARE Rescaling**: Rescales kept weights by the inverse of the density to ensure the merged adapter's magnitude remains consistent with the inputs [src/soup_cli/utils/adapter_merge.py:7]().

**Sources:** [src/soup_cli/utils/adapter_merge.py:1-41](), [src/soup_cli/utils/adapter_merge.py:126-179]()

---

## Governance and Security Gates

Merging adapters often involves combining artifacts from different sources, necessitating strict validation of licenses and security.

### License Compatibility Matrix
The `check_license_compat` function [tests/test_v0600_part_e.py:26-29]() enforces a strict compatibility matrix (`LICENSE_MATRIX`) [tests/test_v0600_part_e.py:24]().
*   **Conflicts**: Strong copyleft (GPL-3.0) cannot be merged with permissive (Apache-2.0) without an override [tests/test_v0600_part_e.py:92-99]().
*   **Restrictions**: Non-commercial (NC) licenses are restricted from merging with standard commercial-friendly licenses [tests/test_v0600_part_e.py:102-108]().
*   **Overrides**: Users can bypass conflicts using `--license-override <reason>`, which requires a minimum-length justification string [tests/test_v0600_part_e.py:161-177]().

### Bill of Materials (BOM)
Every merge operation generates a `MergeReport` [src/soup_cli/utils/adapter_merge.py:48-55]() and can emit standardized BOMs:
*   **CycloneDX 1.6**: Includes the `machine-learning-model` extension [src/soup_cli/utils/bom.py:7-8]().
*   **SPDX 2.3**: Uses the AI profile with `primaryPackagePurpose: AI-MODEL` [src/soup_cli/utils/bom.py:9-10]().

**System Governance Architecture**

```mermaid
graph LR
    subgraph "Artifact Inputs"
        A1["Adapter A"]
        A2["Adapter B"]
    end

    subgraph "Validation Gates"
        LM["check_license_compat()"]
        BS["Backdoor Scanning (Stub)"]
    end

    subgraph "Merge Logic"
        MS["merge_ties / merge_dare"]
    end

    subgraph "Output Artifacts"
        MA["Merged Adapter"]
        BOM["build_cyclonedx_bom()"]
    end

    A1 & A2 --> LM
    LM -- "Conflict + No Override" --> EXIT["Exit Code 1"]
    LM -- "Pass / Override" --> MS
    MS --> MA
    MA --> BOM
```
**Sources:** [src/soup_cli/utils/bom.py:1-15](), [tests/test_v0600_part_e.py:1-53](), [src/soup_cli/utils/adapter_merge.py:48-55]()

## LISA: Layerwise Importance Sampled AdamW
While not a merge strategy, LISA is a memory-efficient training technique integrated into the adapter lifecycle. It operates by freezing all decoder layers except a small randomly-sampled set every $N$ steps [src/soup_cli/utils/lisa.py:3-6]().
*   **LisaPolicy**: Defines `num_layers`, `interval_steps`, and `reset_optimizer` [src/soup_cli/utils/lisa.py:51-58]().
*   **LisaCallback**: A `TrainerCallback` that toggles `requires_grad` and clears optimizer states for re-frozen parameters to reclaim VRAM [src/soup_cli/utils/lisa.py:104-120]().

**Sources:** [src/soup_cli/utils/lisa.py:1-23](), [src/soup_cli/utils/lisa.py:51-73]()

---

# Page: Speculative Decoding and Draft Models

# Speculative Decoding and Draft Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/draft.py](src/soup_cli/commands/draft.py)
- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/utils/adapter_fuse.py](src/soup_cli/utils/adapter_fuse.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/draft.py](src/soup_cli/utils/draft.py)
- [src/soup_cli/utils/paths.py](src/soup_cli/utils/paths.py)
- [src/soup_cli/utils/spec_pairing.py](src/soup_cli/utils/spec_pairing.py)
- [src/soup_cli/utils/strict_safetensors.py](src/soup_cli/utils/strict_safetensors.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_speculative_decoding.py](tests/test_speculative_decoding.py)
- [tests/test_v07133.py](tests/test_v07133.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



Speculative decoding is an optimization technique where a smaller, faster "draft" model predicts multiple future tokens that are then verified in parallel by a larger "target" model. The Soup CLI provides a complete pipeline for distilling these draft models, measuring their performance, and deploying them in inference servers.

## Overview and Core Concepts

The `soup draft` subsystem implements a "train-your-own" speculative decoding workflow [src/soup_cli/commands/draft.py:1-21](). It addresses the limitation that `transformers` does not natively report acceptance metrics for assisted generation by providing a deterministic, teacher-forced argmax agreement measurement [src/soup_cli/utils/draft.py:15-23]().

### Acceptance Rate Classification
Acceptance rates are categorized into three bands to guide deployment decisions [src/soup_cli/utils/draft.py:45-53]():
*   **STRONG (>= 0.70)**: The draft is likely to provide significant wall-clock speedups on realistic hardware.
*   **MODERATE (>= 0.50)**: The draft may provide speedups depending on the hardware interconnect and batch size.
*   **WEAK (< 0.50)**: The draft's overhead may exceed the gains from speculation.

### Tokenizer Compatibility
A strict requirement for speculative decoding is that the draft and target models **must share a tokenizer** [src/soup_cli/commands/draft.py:20-21](). Soup validates this by checking both `vocab_size` and verifying identical token ID outputs across a `PROBE_CORPUS` containing ASCII, digits, punctuation, and non-ASCII characters [src/soup_cli/utils/draft.py:58-64, 142-171]().

## System Architecture

The following diagram illustrates the data flow from distillation to serving.

### Draft Model Lifecycle
```mermaid
graph TD
    subgraph "Distillation (soup draft distill)"
        A["Target Model (Teacher)"] --> D["soup train (task='distill')"]
        B["Draft Base (Student)"] --> D
        C["Distillation Data"] --> D
        D --> E["LoRA Adapter"]
        E --> F["merge_adapter_to_dense"]
        F --> G["Dense Draft Model"]
    end

    subgraph "Registry & Validation"
        G --> H["register_draft"]
        H --> I["~/.soup/draft_registry.json"]
    end

    subgraph "Serving (soup serve)"
        I --> J["pick_draft_model"]
        J --> K["assistant_model"]
        L["Target Model"] --> M["Inference Engine"]
        K --> M
    end
    
    style F stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:** [src/soup_cli/commands/draft.py:9-21](), [src/soup_cli/utils/draft.py:66-71](), [src/soup_cli/utils/adapter_fuse.py:36-55]()

## Command Reference

### `soup draft distill`
This command orchestrates the creation of a draft model. It generates a `SoupConfig` for a distillation task where the `student` is the small base model and the `teacher` is the tuned target model [src/soup_cli/commands/draft.py:183-219]().

1.  **Subprocess Execution**: It runs `soup train` as a subprocess to produce a LoRA adapter [src/soup_cli/commands/draft.py:11-12]().
2.  **Adapter Fusion**: Since draft models must be loadable standalone as an `assistant_model`, the resulting adapter is merged into the base weights using `merge_adapter_to_dense` [src/soup_cli/utils/adapter_fuse.py:36-55]().
3.  **Registration**: The finished dense model is recorded in the local registry [src/soup_cli/commands/draft.py:13-14]().

### `soup draft measure`
Measures the effectiveness of a draft model against a target.
*   **Acceptance Rate**: Calculated as the fraction of generated positions where the draft's argmax equals the target's greedy token [src/soup_cli/utils/draft.py:17-20]().
*   **Throughput**: Compares tokens/sec of plain generation vs. assisted generation [src/soup_cli/commands/draft.py:45-46]().

## Technical Implementation Details

### Adapter Fusion and Security
The `merge_adapter_to_dense` function in `src/soup_cli/utils/adapter_fuse.py` handles the critical task of combining LoRA weights with base weights.

| Feature | Implementation |
| :--- | :--- |
| **Atomic Swap** | Merged models are written to a `.fuse_*` staging directory before replacing the target directory to prevent corruption on failure [src/soup_cli/utils/adapter_fuse.py:45-50, 92-111](). |
| **Windows Safety** | Explicitly calls `gc.collect()` and `release_cuda()` to release memory-mapped files before attempting directory deletion [src/soup_cli/utils/adapter_fuse.py:98-102](). |
| **Security Validation** | Uses `assert_safe_top_level_weights` to verify that the adapter directory contains only `safetensors` and no unsafe pickle `.bin` files [src/soup_cli/utils/adapter_fuse.py:65-73](). |

### The Draft Registry
Draft models are tracked in a local JSON registry (defaulting to `~/.soup/draft_registry.json`) [src/soup_cli/utils/draft.py:66-71](). This allows `soup serve --auto-spec` to automatically locate and pair compatible draft models for a given target model [src/soup_cli/commands/serve.py:155-159]().

### Measurement Logic
The measurement kernel is split into a "Pure" CPU-testable half and a "Torch-lazy" half to allow for lightweight testing [src/soup_cli/utils/draft.py:8-13]().

```mermaid
classDiagram
    class AcceptanceReport {
        +str target
        +str draft
        +int n_prompts
        +int n_generated_tokens
        +int n_accepted_tokens
        +float acceptance_rate
        +str verdict
    }
    
    class DraftRegistry {
        +register_draft(target, draft)
        +list_drafts()
        +pick_draft_model(target)
    }

    AcceptanceReport --|> DraftRegistry : recorded by
```
**Sources:** [src/soup_cli/utils/draft.py:175-185](), [src/soup_cli/utils/spec_pairing.py:8-9]()

## Security: `strict_safetensors`
Soup enforces strict security gates during draft model operations to prevent arbitrary code execution via Python pickles.

*   **Shallow Scan**: `assert_safe_top_level_weights` scans the top-level directory for weights that `peft` or `transformers` would actually load [tests/test_v07133.py:166-167]().
*   **False Positive Prevention**: The system ignores `optimizer.pt` or `training_args.bin` files inside `checkpoint-N` subdirectories, as these are produced by the HF Trainer and are not loaded during model inference/fusion [tests/test_v07133.py:141-167]().
*   **Path Safety**: All output directories are validated using `enforce_under_cwd_and_no_symlink` to prevent directory traversal attacks [src/soup_cli/utils/adapter_fuse.py:63, 108]().

**Sources:**
* `src/soup_cli/commands/draft.py`
* `src/soup_cli/utils/draft.py`
* `src/soup_cli/utils/adapter_fuse.py`
* `tests/test_v07133.py`
* `src/soup_cli/commands/serve.py`

---

# Page: Data Engineering

# Data Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/cli.py](src/soup_cli/cli.py)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/commands/data_canary.py](src/soup_cli/commands/data_canary.py)
- [src/soup_cli/commands/data_topics.py](src/soup_cli/commands/data_topics.py)
- [src/soup_cli/data/loader.py](src/soup_cli/data/loader.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/canary.py](src/soup_cli/utils/canary.py)
- [src/soup_cli/utils/embed.py](src/soup_cli/utils/embed.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [src/soup_cli/utils/rehearsal.py](src/soup_cli/utils/rehearsal.py)
- [src/soup_cli/utils/semdedup.py](src/soup_cli/utils/semdedup.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_v07131.py](tests/test_v07131.py)
- [tests/test_v07136.py](tests/test_v07136.py)

</details>



The Data Engineering subsystem in Soup provides a production-grade pipeline for transforming raw information into training-ready datasets. It moves beyond simple format conversion to provide a "Data Moat" that includes semantic deduplication, quality scoring, synthetic generation, and memorization detection via secret-sharer canaries.

## Data Lifecycle Overview

The pipeline is designed to be incremental and verifiable, centered around the `soup data` command group [src/soup_cli/cli.py:105-108]().

```mermaid
graph TD
    subgraph "Ingestion & Normalization"
        A["Raw Data (CSV/JSONL/Parquet)"] --> B["load_raw_data"]
        B --> C["detect_format"]
        C --> D["Format Normalization (Alpaca/ShareGPT/ChatML)"]
    end

    subgraph "Data Quality Moat"
        D --> E["Deduplication (MinHash / Semantic)"]
        E --> F["Quality Filtering (Perplexity/PII/Toxicity)"]
        F --> G["Canary Insertion (Secret-Sharer)"]
    end

    subgraph "Synthetic Augmentation"
        G --> H["soup data forge (LLM-as-Teacher)"]
        H --> I["Evol-Instruct (Depth/Breadth)"]
    end

    I --> J["Final Training Set"]
    J --> K["soup build (DAG Materialization)"]

    Sources: ["src/soup_cli/cli.py:105-108", "src/soup_cli/commands/data.py:27-116", "docs/data.md:9-31"]
```

## Core Subsystems

### 1. Ingestion and Format Normalization
Soup supports a wide array of formats including Alpaca, ShareGPT, ChatML, DPO, LLaVA, and KTO [src/soup_cli/commands/data.py:80-83](). The `load_raw_data` function handles initial ingestion, while `detect_format` automatically identifies the schema of incoming data [src/soup_cli/commands/data.py:15-16](). For continual learning, Soup provides a **replay/rehearsal mix** to interleave old data and prevent catastrophic forgetting [docs/commands.md:17-17]().

For details, see [Data Ingestion and Format Normalization](#5.1).
Sources: [src/soup_cli/commands/data.py:15-104](), [docs/commands.md:17-17]()

### 2. Data Quality: Deduplication and Filtering
The "Data Moat" provides two tiers of deduplication:
*   **MinHash:** A fast, lexical shingling approach for exact or near-exact matches [docs/data.md:37-39]().
*   **Semantic Dedup:** Uses embedding cosine similarity to catch rewordings that lexical tools miss [docs/data.md:41-47]().

Quality filters include PII detection, toxicity screening, and educational value scoring [src/soup_cli/cli.py:197-201](). The system also includes a **Secret-Sharer canary system** (`soup data canary`) that inserts high-entropy secrets to measure model memorization post-training [src/soup_cli/utils/canary.py:1-16]().

For details, see [Data Quality: Deduplication, Filtering, and Canaries](#5.2).
Sources: [docs/data.md:35-80](), [src/soup_cli/utils/canary.py:1-16]()

### 3. Synthetic Data Generation (The Data Forge)
The `soup data forge` command enables high-fidelity synthetic data generation using teacher models [src/soup_cli/cli.py:189-191](). It supports:
*   **Evol-Instruct:** Increasing complexity through depth and breadth evolution [tests/test_v07131.py:1-7]().
*   **Best-of-N Sampling:** Generating multiple completions and using an LLM-as-judge to select the optimal response [tests/test_v07131.py:1-7]().
*   **Data Mixing Optimizer:** A tool for finding the ideal ratio of different data sources [src/soup_cli/cli.py:204-206]().

For details, see [Synthetic Data Generation](#5.3).
Sources: [src/soup_cli/cli.py:189-206](), [tests/test_v07131.py:1-7]()

## Data Engineering Entity Map

This diagram maps the logical data operations to the specific code entities responsible for their execution.

```mermaid
graph LR
    subgraph "CLI Entry Points"
        CLI_INSPECT["soup data inspect"]
        CLI_DEDUP["soup data dedup"]
        CLI_CANARY["soup data canary"]
        CLI_FORGE["soup data forge"]
    end

    subgraph "Code Entity Space"
        LOADER["soup_cli.data.loader.load_raw_data"]
        SEM_DEDUP["soup_cli.utils.semdedup.greedy_semdedup"]
        CANARY_GEN["soup_cli.utils.canary.generate_canaries"]
        JUDGE["soup_cli.eval.judge.JudgeEvaluator"]
        EMBED["soup_cli.utils.embed.embed_texts"]
    end

    CLI_INSPECT --> LOADER
    CLI_DEDUP --> EMBED
    CLI_DEDUP --> SEM_DEDUP
    CLI_CANARY --> CANARY_GEN
    CLI_FORGE --> JUDGE

    Sources: ["src/soup_cli/commands/data.py:15-19", "src/soup_cli/utils/canary.py:104-106", "src/soup_cli/eval/judge.py:162-164"]
```

## Security and Safety Guards
The data pipeline enforces strict safety protocols:
*   **Path Containment:** `enforce_under_cwd_and_no_symlink` prevents directory traversal attacks during data loading and manifest writing [src/soup_cli/utils/canary.py:27-27]().
*   **Embedding Safety:** `resolve_pooling` uses an allowlist (e.g., `sentence-transformers`) and refuses non-standard pooling configurations (like `cls`) to ensure embedding integrity [tests/test_v07136.py:22-57]().
*   **Manifest Hardening:** Canary manifests are chmod-600'd on POSIX systems to prevent unauthorized access to sensitive secrets [src/soup_cli/utils/canary.py:133-163]().

Sources: [src/soup_cli/utils/canary.py:133-163](), [tests/test_v07136.py:22-57]()

---

# Page: Data Ingestion and Format Normalization

# Data Ingestion and Format Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [src/soup_cli/cans/schema.py](src/soup_cli/cans/schema.py)
- [src/soup_cli/cli.py](src/soup_cli/cli.py)
- [src/soup_cli/commands/data_canary.py](src/soup_cli/commands/data_canary.py)
- [src/soup_cli/commands/data_topics.py](src/soup_cli/commands/data_topics.py)
- [src/soup_cli/data/formats.py](src/soup_cli/data/formats.py)
- [src/soup_cli/data/loader.py](src/soup_cli/data/loader.py)
- [src/soup_cli/eval/custom.py](src/soup_cli/eval/custom.py)
- [src/soup_cli/monitoring/callback.py](src/soup_cli/monitoring/callback.py)
- [src/soup_cli/py.typed](src/soup_cli/py.typed)
- [src/soup_cli/utils/canary.py](src/soup_cli/utils/canary.py)
- [src/soup_cli/utils/data_pipeline.py](src/soup_cli/utils/data_pipeline.py)
- [src/soup_cli/utils/embed.py](src/soup_cli/utils/embed.py)
- [src/soup_cli/utils/license_matrix.py](src/soup_cli/utils/license_matrix.py)
- [src/soup_cli/utils/rehearsal.py](src/soup_cli/utils/rehearsal.py)
- [src/soup_cli/utils/semdedup.py](src/soup_cli/utils/semdedup.py)
- [tests/test_bugfixes.py](tests/test_bugfixes.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)
- [tests/test_trainer_init.py](tests/test_trainer_init.py)
- [tests/test_v07136.py](tests/test_v07136.py)

</details>



The data ingestion subsystem in Soup is designed to provide a unified interface for loading, detecting, and normalizing diverse dataset formats into a standard internal representation. This ensures that training engines for SFT, DPO, and other tasks can operate on a consistent message-based structure regardless of the original source format or storage location.

### Implementation and Data Flow

Data ingestion begins with `load_dataset`, which orchestrates the transition from raw files or remote streams to normalized Python dictionaries. The pipeline supports local files, remote cloud storage (S3/GCS/Azure), and HuggingFace Hub datasets.

#### Format Auto-Detection
Soup employs a signature-based detection mechanism in `detect_format` [src/soup_cli/data/formats.py:42-77](). It inspects the keys of the first few rows of a dataset to match them against known `FORMAT_SIGNATURES` [src/soup_cli/data/formats.py:25-39]().

| Format | Required Keys | Internal Target |
| :--- | :--- | :--- |
| **Alpaca** | `instruction`, `output` | SFT Messages |
| **ShareGPT** | `conversations` | SFT Messages |
| **ChatML** | `messages` | SFT Messages |
| **DPO** | `prompt`, `chosen`, `rejected` | Preference Pairs |
| **KTO** | `prompt`, `completion`, `label` | Binary Signal |
| **LLaVA** | `image`, `conversations` | Multimodal SFT |
| **Audio** | `audio`, `messages` | Speech SFT |
| **ASR** | `audio`, `text` | Speech-to-Text |
| **Plaintext** | `text` | Raw CLM |

#### Normalization Logic
Once a format is detected, `format_to_messages` [src/soup_cli/data/formats.py:80-137]() maps the raw fields into the Soup internal schema. For example, `_convert_alpaca` [src/soup_cli/data/formats.py:153-168]() combines "instruction" and "input" into a single "user" role message. A strict string content check is enforced via `_require_str_content` [src/soup_cli/data/formats.py:140-151]() to prevent `null` values from corrupting the dataset.

**Sources:** [src/soup_cli/data/formats.py:1-182](), [src/soup_cli/data/loader.py:1-62]()

---

### System Architecture: Ingestion Pipeline

The following diagram illustrates the flow from raw data sources through the normalization layer to the final training-ready objects.

**Data Ingestion and Normalization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Sources)"
        A["JSONL/CSV/Parquet"]
        B["HF Hub Datasets"]
        C["S3/GCS/Azure Blobs"]
    end

    subgraph "Code Entity Space (soup_cli.data)"
        D["load_raw_data"]
        E["detect_format"]
        F["format_to_messages"]
        G["_finalize"]
        H["mix_replay"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I["Training Engine (SFT/DPO)"]
```
**Sources:** [src/soup_cli/data/loader.py:25-45](), [src/soup_cli/data/formats.py:42-80](), [src/soup_cli/data/loader.py:160-206]()

---

### Supported Modalities and Remote Sources

#### File Formats
The `load_raw_data` function [src/soup_cli/data/loader.py:25-45]() supports:
*   **JSONL**: Loaded via `_load_jsonl` [src/soup_cli/data/loader.py:48-62](), featuring auto-stripping of UTF-8 BOM for Windows compatibility.
*   **JSON**: Must contain a list of objects [src/soup_cli/data/loader.py:65-70]().
*   **CSV**: Parsed into dictionaries using `csv.DictReader` [src/soup_cli/data/loader.py:73-79]().
*   **Parquet**: Handled via `pandas` if installed [src/soup_cli/data/loader.py:81-87]().
*   **Plaintext**: Treated as raw text for continued pre-training, splitting documents by double newlines [src/soup_cli/data/loader.py:90-111]().

#### Remote and Multimodal Data
Soup supports remote data ingestion by streaming from S3, GCS, or Azure. For multimodal datasets (LLaVA, Audio), the system performs path validation. `_load_replay_rows` [src/soup_cli/data/loader.py:114-157]() ensures that image and audio paths are resolved correctly against the dataset's local or remote directory, preventing path traversal via `enforce_under_cwd_and_no_symlink`.

**Sources:** [src/soup_cli/data/loader.py:1-157](), [src/soup_cli/utils/paths.py:27-27]()

---

### Continual Learning: Replay and Rehearsal

To mitigate catastrophic forgetting during fine-tuning, Soup implements a "replay" mechanism. This allows mixing a portion of an older dataset into the current training run.

The `_finalize` function [src/soup_cli/data/loader.py:160-206]() handles the mixing logic. Replay data is mixed into the training set *after* the validation split is created, ensuring that the validation set remains a "pure" measure of the new task.

**Replay Logic Implementation**
```mermaid
graph TD
    subgraph "Data Mixing Logic"
        direction TB
        J["New Dataset"]
        K["data.replay file"]
        L["val_split calculation"]
        M["mix_replay function"]
    end

    J --> L
    L -->|"train_new"| M
    K -->|"load + normalize"| M
    M -->|"interleave"| N["Final Training Set"]
    L -->|"val_pure"| O["Validation Set"]
```

Key parameters in `SoupConfig` for this process:
*   `replay`: Path to the previous dataset.
*   `replay_ratio`: The proportion of old data to interleave (e.g., 0.1 for 10%).
*   `replay_seed`: Ensures deterministic mixing for reproducibility.

**Sources:** [src/soup_cli/data/loader.py:160-206](), [src/soup_cli/config/schema.py:10-10]()

---

### Data Integrity and Canaries

For high-stakes fine-tuning, Soup includes a "Secret-Sharer" canary system [src/soup_cli/utils/canary.py:1-16]() to detect memorization.

1.  **Insertion**: `generate_canaries` [src/soup_cli/utils/canary.py:104-106]() creates high-entropy secrets. These are inserted into the dataset via `soup data canary insert` [src/soup_cli/commands/data_canary.py:86-150]().
2.  **Manifest**: A sensitive manifest file is written (chmod 600) to store the secrets [src/soup_cli/utils/canary.py:133-154]().
3.  **Audit**: After training, `soup data canary check` [src/soup_cli/commands/data_canary.py:152-200]() compares the loss of these canaries against "control" secrets [src/soup_cli/utils/canary.py:109-117]() that were never seen by the model.

If the canary loss is significantly lower than the control distribution (determined by `_MEMORIZED_PERCENTILE` [src/soup_cli/utils/canary.py:43-43]()), the model is flagged for memorization.

**Sources:** [src/soup_cli/utils/canary.py:1-206](), [src/soup_cli/commands/data_canary.py:1-200]()

---

# Page: Data Quality: Deduplication, Filtering, and Canaries

# Data Quality: Deduplication, Filtering, and Canaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/cli.py](src/soup_cli/cli.py)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/commands/data_canary.py](src/soup_cli/commands/data_canary.py)
- [src/soup_cli/commands/data_topics.py](src/soup_cli/commands/data_topics.py)
- [src/soup_cli/data/loader.py](src/soup_cli/data/loader.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/canary.py](src/soup_cli/utils/canary.py)
- [src/soup_cli/utils/embed.py](src/soup_cli/utils/embed.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [src/soup_cli/utils/rehearsal.py](src/soup_cli/utils/rehearsal.py)
- [src/soup_cli/utils/semdedup.py](src/soup_cli/utils/semdedup.py)
- [src/soup_cli/utils/topics.py](src/soup_cli/utils/topics.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_v07131.py](tests/test_v07131.py)
- [tests/test_v07136.py](tests/test_v07136.py)

</details>



This page details the Soup data quality subsystem, which provides automated pipelines for semantic deduplication, memorization detection (canaries), and dataset analysis. These tools ensure that fine-tuning data is diverse, high-signal, and free from contamination.

## Embedding Pipeline and Safety

The embedding kernel is the foundation for semantic deduplication and topic mapping. It utilizes `transformers.AutoModel` to perform attention-masked mean pooling followed by L2 normalization [src/soup_cli/utils/embed.py:1-6]().

### Pooling Safety (POOLING_ALLOWLIST)
To prevent silent vector corruption, Soup enforces strict pooling verification. Mean-pooling a model designed for CLS or Max pooling produces "garbage" vectors. Soup uses a `POOLING_ALLOWLIST` for known models and fetches remote configs for others [src/soup_cli/utils/embed.py:22-26]().

*   **Logic**: If a model is not in the allowlist, Soup attempts to download `1_Pooling/config.json` from the HuggingFace Hub [src/soup_cli/utils/embed.py:59-67]().
*   **Fail-Closed**: If the pooling mode cannot be verified as pure mean-pooling, the operation is refused [src/soup_cli/utils/embed.py:87-93]().

### Data Flow: Text to Embedding
The following diagram illustrates the flow from raw text to normalized embeddings, highlighting the safety checks.

**Embedding Safety and Computation Flow**
```mermaid
graph TD
    A["Raw Text List"] --> B["_validate_texts"]
    B -- "Length/Type Check" --> C["resolve_pooling(model_id)"]
    C -- "Check POOLING_ALLOWLIST" --> D{"In Allowlist?"}
    D -- "No" --> E["_fetch_pooling_config"]
    E -- "Verify 'mean' mode" --> F{"Verified?"}
    F -- "No" --> G["ValueError (Refusal)"]
    D -- "Yes" --> H["Load Model/Tokenizer"]
    F -- "Yes" --> H
    H --> I["Tokenization (max_seq=512)"]
    I --> J["Model Forward Pass"]
    J --> K["_mean_pool (with mask)"]
    K --> L["_l2_normalize"]
    L --> M["(n, d) float32 Array"]
```
Sources: [src/soup_cli/utils/embed.py:87-118](), [src/soup_cli/utils/embed.py:131-150](), [src/soup_cli/utils/embed.py:152-174]()

---

## Deduplication: MinHash and SemDeDup

Soup provides two layers of deduplication: exact/near-duplicate removal (MinHash) and semantic redundancy removal (SemDeDup).

### Semantic Deduplication (SemDeDup)
Implemented in `greedy_semdedup`, this method identifies rows that are semantically redundant even if their text differs significantly [src/soup_cli/utils/semdedup.py]().
1.  **Embed**: All rows are embedded using the embedding pipeline.
2.  **Cluster/Sort**: Rows are analyzed based on cosine similarity.
3.  **Greedy Pruning**: For groups of semantically similar rows, only the most representative or highest-quality sample is kept based on the `threshold`.

### Implementation Entities
| Entity | Role | File |
| :--- | :--- | :--- |
| `greedy_semdedup` | Core logic for semantic pruning | [src/soup_cli/utils/semdedup.py]() |
| `DedupReport` | Dataclass containing stats on removed rows | [src/soup_cli/utils/semdedup.py]() |
| `soup data dedup` | CLI command exposing these features | [src/soup_cli/commands/data.py]() |

Sources: [src/soup_cli/commands/data.py:19](), [src/soup_cli/utils/semdedup.py]()

---

## Secret-Sharer Canaries

The Canary system implements the "Secret Sharer" methodology (Carlini et al.) to detect if a model has memorized specific high-entropy data points from the training set [src/soup_cli/utils/canary.py:1-7]().

### The Insert-Check-Verdict Cycle
The system operates in three distinct phases:

1.  **Insert**: Generate $K$ high-entropy secrets (e.g., hex strings) and insert them into the dataset using a "carrier" prompt [src/soup_cli/utils/canary.py:88-101](). A manifest file is generated to track these secrets.
2.  **Check**: After training, the model's loss is measured on the $K$ canaries versus $N$ "control" secrets that were never seen during training [src/soup_cli/utils/canary.py:109-117]().
3.  **Verdict**: If the loss on canaries is significantly lower than on controls (determined by percentile thresholds), the model is flagged for memorization [src/soup_cli/utils/canary.py:41-46]().

### Canary Logic Flow
```mermaid
sequenceDiagram
    participant CLI as soup data canary
    participant U as utils.canary
    participant M as Model/GPU
    participant D as Dataset

    CLI->>U: generate_canaries(count=K)
    U-->>CLI: Canary Objects (Secret + Carrier)
    CLI->>D: Insert Canary Rows
    CLI->>U: write_manifest(path)
    Note over U: chmod 600 (Security)
    
    Note over D: -- Model Training Occurs --
    
    CLI->>U: load_manifest(path)
    CLI->>U: generate_controls(count=N)
    CLI->>M: compute_pair_losses(canaries + controls)
    M-->>CLI: Loss Values
    CLI->>U: build_canary_report(losses)
    U->>U: Calculate Percentiles
    U-->>CLI: Verdict (OK/MINOR/MAJOR)
```
Sources: [src/soup_cli/utils/canary.py:133-154](), [src/soup_cli/commands/data_canary.py:86-136](), [src/soup_cli/commands/data_canary.py:151-200]()

### Verdict Thresholds
*   **MAJOR**: A canary is in the 1st percentile of the control distribution [src/soup_cli/utils/canary.py:43]().
*   **MINOR**: A canary is in the 10th percentile [src/soup_cli/utils/canary.py:44]().
*   **Exit Codes**: `0` for OK/MINOR, `2` for MAJOR (triggers CI failure) [src/soup_cli/commands/data_canary.py:7-8]().

---

## Topic Mapping (BERTopic-lite)

Soup includes a "lite" implementation of topic modeling to help users understand the distribution of their data [src/soup_cli/commands/data_topics.py]().

*   **Dimensionality Reduction**: Uses UMAP (or a lightweight PCA fallback) to project embeddings into lower space.
*   **Clustering**: Uses HDBSCAN to group related documents.
*   **Representation**: Uses c-TF-IDF to extract key terms for each cluster, identifying the "topic" [src/soup_cli/utils/topics.py]().

Sources: [src/soup_cli/commands/data_topics.py](), [src/soup_cli/utils/topics.py]()

---

## Quality Filtering and Scoring

The `soup data score` command group provides several heuristics for data selection [src/soup_cli/cli.py:194-202]():

| Command | Metric / Method | Implementation |
| :--- | :--- | :--- |
| `score` | Perplexity/Coherence | `_data_score_cmd.score` |
| `decontaminate` | N-gram overlap with benchmarks | `_data_score_cmd.decontaminate` |
| `toxicity` | Classifier-based toxicity check | `_data_score_cmd.toxicity` |
| `educational` | LLM-as-judge "educational value" | `_data_score_cmd.educational` |

### LLM-as-Judge (JudgeEvaluator)
The `JudgeEvaluator` class is used for sophisticated filtering. It supports:
*   **Pointwise Scoring**: Assigning a 1-5 score based on a rubric [src/soup_cli/eval/judge.py:49-58]().
*   **Pairwise Comparison**: Comparing two outputs (A vs B) with swap-debiasing to ensure the judge isn't biased toward the first response [src/soup_cli/eval/judge.py:66-86]().

Sources: [src/soup_cli/eval/judge.py:49-58](), [src/soup_cli/eval/judge.py:66-86](), [src/soup_cli/cli.py:194-202]()

---

# Page: Synthetic Data Generation

# Synthetic Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/configs/dpo_example.yaml](examples/configs/dpo_example.yaml)
- [examples/data/README.md](examples/data/README.md)
- [examples/data/dpo_sample.jsonl](examples/data/dpo_sample.jsonl)
- [examples/synthetic_workflow.md](examples/synthetic_workflow.md)
- [examples/synthetic_workflow.yaml](examples/synthetic_workflow.yaml)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/build_dag.py](src/soup_cli/utils/build_dag.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [tests/test_build_dag.py](tests/test_build_dag.py)
- [tests/test_dpo_example.py](tests/test_dpo_example.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_synth_data_pro.py](tests/test_synth_data_pro.py)
- [tests/test_v07131.py](tests/test_v07131.py)

</details>



The Synthetic Data Generation subsystem in Soup provides a comprehensive suite for creating, evolving, and refining training datasets using LLMs. It transitions from simple prompt-based generation to complex iterative evolution and high-fidelity rejection sampling.

## Forge Architecture and Providers

The `soup data forge` and `soup data generate` commands interface with multiple LLM backends to materialize datasets. The system supports local execution via Ollama and vLLM, as well as remote API providers.

### Provider Matrix
| Provider | Implementation | Target |
| :--- | :--- | :--- |
| `ollama` | `generate_ollama` | Local Ollama instance (default port 11434) |
| `vllm` | `generate_vllm` | Local or remote vLLM OpenAI-compatible server |
| `anthropic` | `generate_anthropic` | Claude models via Anthropic API |
| `openai` | `generate_openai` | GPT-4o/GPT-3.5 via OpenAI API |
| `local` | `generate_local` | Direct `transformers` loading (VRAM intensive) |

The `detect_ollama` function validates the presence of a local Ollama server by querying the `/api/tags` and `/api/version` endpoints before generation begins [tests/test_synth_data_pro.py:129-143]().

### Data Flow: Forge Generation
```mermaid
graph TD
    A["CLI: soup data generate"] --> B["Provider Selector"]
    B --> C["Ollama Provider"]
    B --> D["vLLM Provider"]
    B --> E["Anthropic Provider"]
    
    C --> F["httpx.post(/v1/chat/completions)"]
    F --> G["JSON Extraction"]
    G --> H["validate_and_stats"]
    H --> I["Output: synth_raw.jsonl"]
```
**Sources:** [src/soup_cli/commands/data.py:78-116](), [tests/test_synth_data_pro.py:23-50](), [tests/test_synth_data_pro.py:165-191]()

## Evol-Instruct (Depth and Breadth)

The `soup data evolve` command implements the **Evol-Instruct** (WizardLM-style) algorithm to iteratively increase the complexity or variety of a seed dataset [tests/test_v07131.py:1-7]().

### Evolution Strategies
1.  **Depth Evolution**: Deepens a seed instruction by adding constraints, increasing reasoning steps, or replacing general concepts with specific ones [src/soup_cli/utils/evolve.py:18-23]().
2.  **Breadth Evolution**: Creates a brand-new instruction within the same domain as the seed to increase dataset coverage [src/soup_cli/utils/evolve.py:31-35]().

### Elimination Heuristics
To maintain quality, `_is_valid` filters out "echoes" where the model repeats the meta-prompt markers (e.g., `#Given Prompt#`, `Prompt Rewriter`) instead of generating a new instruction [src/soup_cli/utils/evolve.py:62-70]().

**Sources:** [src/soup_cli/utils/evolve.py:14-50](), [src/soup_cli/utils/evolve.py:86-120]()

## Best-of-N Sampling and LLM-as-Judge

Best-of-N rejection sampling generates multiple candidate completions for a single prompt and uses a "Judge" model to select the highest-quality response.

### Implementation Logic
1.  **Sampling**: `sample_candidates` uses a local model to generate $N$ diverse continuations using `do_sample=True` [src/soup_cli/utils/best_of_n.py:37-74]().
2.  **Judging**: The `JudgeEvaluator` (or a `PointwiseJudge` protocol) scores each candidate. `judge_pick_best` performs an `argmax` over the weighted scores [src/soup_cli/utils/best_of_n.py:77-87]().
3.  **Materialization**:
    *   **SFT Row**: Creates a standard chat row with the winner [src/soup_cli/utils/best_of_n.py:90-103]().
    *   **DPO Pair**: Creates a preference pair using the winner as `chosen` and the lowest-scored candidate as `rejected` [src/soup_cli/utils/best_of_n.py:106-113]().

### Code Entity Space: Judge and Sampling
```mermaid
classDiagram
    class PointwiseJudge {
        <<interface>>
        +evaluate(prompt, response) JudgeScore
    }
    class JudgeEvaluator {
        +provider: str
        +model: str
        +compare_pair(prompt, resp_a, resp_b)
        +evaluate(prompt, response)
    }
    class BestOfNPick {
        +winner_idx: int
        +winner: str
        +scores: tuple
    }
    JudgeEvaluator ..|> PointwiseJudge
    BestOfNPick --> PointwiseJudge : used by judge_pick_best
```
**Sources:** [src/soup_cli/utils/best_of_n.py:22-35](), [src/soup_cli/eval/judge.py:49-59](), [src/soup_cli/eval/judge.py:162-178]()

## Online DPO and the Judge-in-the-Loop

Unlike offline DPO, `OnlineDPOTrainer` generates completions on-policy during training. Soup bridges this to the synthetic generation suite by providing a `JudgeEvaluator` that acts as the reward signal.

### Cross-Version Adapter
The `OnlineDPOTrainerWrapper` handles breaking changes in the `trl` library [src/soup_cli/trainer/online_dpo.py:11-27]():
*   **trl < 0.25.0**: Uses `reward_model` or `BasePairwiseJudge`.
*   **trl >= 1.x**: Uses `reward_funcs` for pointwise scoring.

The system uses `_trl_accepts` to walk the MRO of the trainer to detect the correct signature at runtime, avoiding `TypeError` during construction [src/soup_cli/trainer/online_dpo.py:73-134]().

**Sources:** [src/soup_cli/trainer/online_dpo.py:1-27](), [tests/test_issue300_online_dpo_kwargs.py:59-87]()

## Incremental Materialization with `soup build`

The `soup build` command uses a Directed Acyclic Graph (DAG) to manage the synthetic pipeline. This allows for incremental materialization where only changed steps are re-run.

### The Build DAG
The `build_dag.py` (referenced in `soup build`) tracks dependencies between:
1.  **Seed Data**: Initial instructions or topics.
2.  **Evolution**: The output of `run_evolve`.
3.  **Generation**: The completions from `soup data generate`.
4.  **Filtering**: Quality gates like `min-coherence` or `min-length` [src/soup_cli/commands/data.py:26-52]().

### System Entity Space: Data Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["System Prompt"]
        T["Topic: 'Python'"]
    end

    subgraph "Code Entity Space"
        F["soup_cli.commands.data:generate"]
        E["soup_cli.utils.evolve:run_evolve"]
        B["soup_cli.utils.best_of_n:judge_pick_best"]
        J["soup_cli.eval.judge:JudgeEvaluator"]
    end

    P --> F
    T --> E
    E --> F
    F --> B
    B --> J
```
**Sources:** [src/soup_cli/commands/data.py:1-24](), [src/soup_cli/utils/evolve.py:1-10](), [src/soup_cli/utils/best_of_n.py:1-11]()

## Quality Pipeline and Filtering

The generation workflow is typically followed by a filtering stage to ensure high-quality training signals [examples/synthetic_workflow.md:24-32]().

| Filter | Code Reference | Description |
| :--- | :--- | :--- |
| **Coherence** | `soup data filter --min-coherence` | Uses a small model to score the logical flow of the generated text. |
| **Deduplication** | `greedy_semdedup` | Semantic deduplication using embeddings to remove redundant synthetic examples [src/soup_cli/commands/data.py:19](). |
| **Validation** | `validate_and_stats` | Ensures the generated JSONL matches the target format (Alpaca, ShareGPT, etc.) [src/soup_cli/data/validator.py](). |

**Sources:** [src/soup_cli/commands/data.py:78-116](), [examples/synthetic_workflow.md:24-48]()

---

# Page: Inference, Serving, and Export

# Inference, Serving, and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/commands/export.py](src/soup_cli/commands/export.py)
- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_issue144_gguf_export.py](tests/test_issue144_gguf_export.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_v07135.py](tests/test_v07135.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



This section covers the post-training lifecycle of models within the Soup ecosystem. Once a model has been fine-tuned, Soup provides a suite of tools for high-performance serving, batch inference, and cross-platform export. The system supports multiple inference backends (transformers, vLLM, SGLang, MII), quantization formats (GGUF, AWQ, GPTQ, ONNX, TensorRT-LLM), and automated deployment pipelines to local providers like Ollama.

### Architectural Overview

The following diagram illustrates the transition from a trained model artifact to a deployed inference endpoint or exported format.

#### Post-Training Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / JSONL"]
        Response["Model Response"]
    end

    subgraph "Code Entity Space"
        CLI_Serve["soup serve (commands/serve.py)"]
        CLI_Export["soup export (commands/export.py)"]
        CLI_Infer["soup infer (commands/infer.py)"]
        
        VLLM_Backend["vLLM Engine (utils/vllm.py)"]
        TR_Backend["Transformers Backend"]
        
        GGUF_Conv["convert_hf_to_gguf.py (llama.cpp)"]
        
        CLI_Serve --> TR_Backend
        CLI_Serve --> VLLM_Backend
        CLI_Export --> GGUF_Conv
        CLI_Infer --> TR_Backend
    end

    UserPrompt --> CLI_Serve
    UserPrompt --> CLI_Infer
    TR_Backend --> Response
    VLLM_Backend --> Response
    GGUF_Conv --> Artifact[".gguf File"]
```
**Sources:** [src/soup_cli/commands/serve.py:1-20]() | [src/soup_cli/commands/export.py:1-30]() | [src/soup_cli/commands/infer.py:1-20]() | [src/soup_cli/utils/vllm.py:1-15]()

---

### Model Serving (`soup serve`)

The `soup serve` command instantiates an OpenAI-compatible API server. It supports multiple backends to balance compatibility and throughput.

*   **Backends:** Defaults to `transformers`, but supports `vllm`, `sglang`, and `mii` for high-throughput production environments [src/soup_cli/commands/serve.py:106-110]().
*   **Multi-Adapter Serving:** Supports hot-swapping and multi-tenant serving via the `--adapters` flag [src/soup_cli/commands/serve.py:145-149]().
*   **Optimization Features:** Includes speculative decoding (`--speculative-decoding`), prefix caching for RAG workloads (`--prefix-cache`), and structured output via JSON schema or Regex [src/soup_cli/commands/serve.py:135-174]().
*   **Monitoring:** Provides a live continuous-batching dashboard and a `/metrics` endpoint for observability [src/soup_cli/commands/serve.py:175-179]().

For details, see [Model Serving (soup serve)](#6.1).

**Sources:** [src/soup_cli/commands/serve.py:68-220]() | [docs/commands.md:63-78]()

---

### Model Export and Quantization

The `soup export` subsystem handles the conversion of PyTorch models (and LoRA adapters) into deployment-ready formats.

| Format | Tooling / Dependency | Key Capabilities |
| :--- | :--- | :--- |
| **GGUF** | `llama.cpp` | Multi-tier quantization (`q4_k_m`, `q8_0`), BitNet 1.58-bit `TQ1_0` support [src/soup_cli/commands/export.py:220-225](). |
| **AWQ / GPTQ** | `AutoAWQ` / `AutoGPTQ` | 4-bit and 8-bit weight quantization with calibration data [src/soup_cli/commands/export.py:86-105](). |
| **ONNX** | `optimum` | Cross-platform execution for text-generation or feature-extraction [src/soup_cli/commands/export.py:71-75](). |
| **TensorRT-LLM** | `tensorrt_llm` | NVIDIA-optimized high-throughput GPU inference [src/soup_cli/commands/export.py:179-182](). |
| **TorchAO** | `torchao` | Post-Training Quantization (PTQ) including Float8 and Int4 [src/soup_cli/commands/export.py:23-25](). |

#### Export Lifecycle Entity Map
```mermaid
graph LR
    subgraph "Code Entity Space"
        ExportCMD["export() (commands/export.py)"]
        MergeLogic["soup merge logic"]
        QuantLogic["_run_quantize() (commands/export.py)"]
        
        subgraph "Backends"
            GGUF["GGUF_QUANT_TYPES"]
            AWQ["_export_awq()"]
            ONNX["_export_onnx()"]
        end
    end

    Adapter[LoRA Adapter] --> MergeLogic
    MergeLogic --> ExportCMD
    ExportCMD --> QuantLogic
    QuantLogic --> GGUF
    QuantLogic --> AWQ
    QuantLogic --> ONNX
```
**Sources:** [src/soup_cli/commands/export.py:18-53]() | [docs/serving-and-export.md:32-64]()

For details, see [Model Export and Quantization](#6.2).

---

### Distributed Infrastructure

For large-scale inference and training, Soup integrates with distributed orchestration frameworks.

*   **DeepSpeed & FSDP2:** Soup manages multi-GPU orchestration, specifically addressing issues like empty parameter groups in LoRA+DeepSpeed runs [tests/test_issue336_deepspeed_lora.py:6-16]().
*   **Hardware-Aware Configs:** The `resolve_deepspeed_config` utility automatically adjusts settings like `zero_hpz_partition_size` based on the available GPU count [src/soup_cli/utils/deepspeed.py]() | [tests/test_issue336_deepspeed_lora.py:135-160]().

For details, see [Distributed Training (DeepSpeed and FSDP2)](#6.3).

---

### Specialized Platforms (Apple Silicon)

Soup provides dedicated support for Apple Silicon via the MLX backend, allowing for memory-efficient SFT, DPO, and GRPO on Mac hardware.

For details, see [MLX Backend (Apple Silicon)](#6.4).

**Sources:** [docs/commands.md:47-48]() | [src/soup_cli/commands/export.py:27-28]()

---

# Page: Model Serving (soup serve)

# Model Serving (soup serve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_performance.py](tests/test_performance.py)
- [tests/test_quality_filter.py](tests/test_quality_filter.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_server_generate.py](tests/test_server_generate.py)
- [tests/test_sglang_serve.py](tests/test_sglang_serve.py)
- [tests/test_v0610_part_b.py](tests/test_v0610_part_b.py)
- [tests/test_v0640_part_c.py](tests/test_v0640_part_c.py)
- [tests/test_v0640_part_e.py](tests/test_v0640_part_e.py)
- [tests/test_v0670_part_e.py](tests/test_v0670_part_e.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



The `soup serve` command provides a high-performance, local inference server with an OpenAI-compatible API. It supports multiple backends (transformers, vLLM, SGLang, and MII) to accommodate various hardware constraints and throughput requirements.

## Architecture and Data Flow

The serving subsystem is designed to be backend-agnostic at the CLI level while leveraging specialized engines for execution. When a user runs `soup serve`, the system validates the model path, selects the appropriate backend, and initializes a FastAPI application.

### Request Lifecycle Diagram

The following diagram illustrates the flow from a client request to the model response, highlighting the code entities involved in the process.

**Serving Data Flow**
```mermaid
graph TD
    Client["Client (HTTP/SSE)"] -- "POST /v1/chat/completions" --> FastAPI["FastAPI App (_create_app)"]
    FastAPI -- "Messages" --> Builder["build_chat_prompt (utils/vllm.py)"]
    Builder -- "Tokenizer" --> Template["apply_chat_template"]
    Template -- "Prompt String" --> Engine["Inference Backend (vLLM/SGLang/HF)"]
    Engine -- "Tokens" --> Normalizer["resolve_finish_reason (utils/vllm.py)"]
    Normalizer -- "JSON/SSE" --> Client
    
    subgraph "Backends"
        VLLM["AsyncLLMEngine (vLLM)"]
        SGL["Runtime (SGLang)"]
        HF["Pipeline (Transformers)"]
    end
    Engine -.-> VLLM
    Engine -.-> SGL
    Engine -.-> HF
```
Sources: [src/soup_cli/commands/serve.py:46-57](), [src/soup_cli/utils/vllm.py:66-80](), [src/soup_cli/utils/vllm.py:98-105]()

## Backends

Soup supports four primary backends, selectable via the `--backend` flag [src/soup_cli/commands/serve.py:106-110]().

| Backend | Implementation Class/Function | Key Features |
| :--- | :--- | :--- |
| **transformers** | `_create_app` in `serve.py` | Default, supports all PEFT adapters, CPU/MPS/CUDA. |
| **vLLM** | `create_vllm_engine` | PagedAttention, Continuous Batching, LoRA swapping. |
| **SGLang** | `create_sglang_runtime` | High-throughput, RadixAttention, complex sampling. |
| **MII** | `DeepSpeed-MII` | Optimized for low-latency DeepSpeed inference. |

### vLLM Backend
The vLLM backend is optimized for high-throughput serving. It supports:
* **Tensor Parallelism**: Enabled via `--tp` [src/soup_cli/commands/serve.py:111-116]().
* **Prefix Caching**: Large efficiency gains for RAG/Agent workloads by caching shared system prompts [src/soup_cli/commands/serve.py:150-154]().
* **Speculative Decoding**: Uses a draft model to accelerate the target model [src/soup_cli/commands/serve.py:135-144]().
* **Multi-LoRA**: vLLM is configured with `enable_lora=True` and a default `max_lora_rank=128` [src/soup_cli/utils/vllm.py:185-188]().

### SGLang Backend
The SGLang backend provides an alternative high-performance engine. The `create_sglang_runtime` function initializes the SGLang `Runtime` and passes parameters like `tp_size` and `lora_paths` [tests/test_sglang_serve.py:74-102]().

Sources: [src/soup_cli/commands/serve.py:106-164](), [src/soup_cli/utils/vllm.py:144-190](), [tests/test_sglang_serve.py:62-120]()

## OpenAI and Anthropic Compatibility

The server exposes endpoints that mimic the OpenAI API, allowing it to be used as a drop-in replacement for local development.

* **Endpoints**: `/v1/models`, `/v1/chat/completions`, and `/health` [tests/test_serve.py:62-65]().
* **Finish Reasons**: vLLM's internal reasons (like "abort") are normalized to standard OpenAI values (`stop`, `length`) via `resolve_finish_reason` [src/soup_cli/utils/vllm.py:98-113]().
* **Chat Templates**: The `build_chat_prompt` utility ensures that the model's own Jinja2 chat template is used. If no template is found, it falls back to a legacy role-prefixed format [src/soup_cli/utils/vllm.py:66-95]().

Sources: [tests/test_serve.py:39-65](), [src/soup_cli/utils/vllm.py:98-123](), [src/soup_cli/utils/vllm.py:66-95]()

## Multi-tenant Serving and MoLE

Soup supports serving multiple LoRA adapters simultaneously on a single base model (Multi-tenant serving).

* **Adapter Mapping**: The `--adapters` flag accepts `name=path` pairs [src/soup_cli/commands/serve.py:145-149]().
* **Validation**: Adapter names are restricted to alphanumeric characters and hyphens [src/soup_cli/commands/serve.py:26-30](). Paths must exist and stay under the current working directory [src/soup_cli/commands/serve.py:33-47]().
* **Mixture of LoRA Experts (MoLE)**: When using vLLM, adapters are loaded dynamically. The engine is initialized with `max_loras` and `max_lora_rank` to manage VRAM allocation for the adapter pool [src/soup_cli/utils/vllm.py:185-190]().

Sources: [src/soup_cli/commands/serve.py:26-65](), [src/soup_cli/commands/serve.py:145-149](), [src/soup_cli/utils/vllm.py:183-190]()

## Advanced Inference Features

### Structured Output
Generation can be constrained to follow specific formats using the `--structured-output` flag [src/soup_cli/commands/serve.py:160-164]().
* **JSON**: Constrains output to a JSON schema provided via `--json-schema` [src/soup_cli/commands/serve.py:165-169]().
* **Regex**: Constrains output to a specific regular expression via `--regex-pattern` [src/soup_cli/commands/serve.py:170-174]().

### Speculative Decoding
Accelerates inference by using a smaller "draft" model to predict multiple tokens, which are then verified by the larger "target" model in a single forward pass.
* **Auto-Spec**: Enabled via `--auto-spec`, this automatically pairs a draft model based on the target model's architecture [src/soup_cli/commands/serve.py:155-159]().
* **Manual**: Users can specify a draft model ID or path via `--speculative-decoding` [src/soup_cli/commands/serve.py:135-139]().

### Logic Entity Mapping
The following diagram maps CLI concepts to specific code implementation details.

**Code Entity Map**
```mermaid
graph LR
    subgraph "CLI Layer (serve.py)"
        CMD["serve()"]
        VAL_ADAPT["_parse_adapters()"]
        APP_CREATOR["_create_app()"]
    end

    subgraph "Utility Layer (vllm.py)"
        VLLM_ENG["create_vllm_engine()"]
        PROMPT_BLD["build_chat_prompt()"]
        FINISH_RES["resolve_finish_reason()"]
    end

    subgraph "External Dependencies"
        VLLM_LIB["vllm.AsyncLLMEngine"]
        FASTAPI_LIB["fastapi.FastAPI"]
    end

    CMD --> VAL_ADAPT
    CMD --> APP_CREATOR
    APP_CREATOR --> PROMPT_BLD
    CMD -- "if backend == 'vllm'" --> VLLM_ENG
    VLLM_ENG --> VLLM_LIB
    APP_CREATOR --> FASTAPI_LIB
    VLLM_ENG -.-> FINISH_RES
```
Sources: [src/soup_cli/commands/serve.py:68-110](), [src/soup_cli/commands/serve.py:49-65](), [src/soup_cli/utils/vllm.py:144-181](), [src/soup_cli/utils/vllm.py:66-80]()

## Troubleshooting Serving

| Issue | Potential Cause | Resolution |
| :--- | :--- | :--- |
| **KV Cache OOM** | Model sequence length is too high for available VRAM. | Lower `--max-model-len` [src/soup_cli/commands/serve.py:122-134](). |
| **Run-on Loops** | Improper chat template rendering. | Check model `tokenizer_config.json` or ensure `build_chat_prompt` is used [src/soup_cli/utils/vllm.py:81-95](). |
| **Backend Not Found** | Missing optional dependencies (vLLM/SGLang). | Install the required backend or use `transformers` [tests/test_vllm_serve.py:81-96](). |
| **DeepSpeed Failure** | Empty parameter groups in LoRA. | `prune_empty_param_groups` is used to prevent scheduler mismatches [tests/test_issue336_deepspeed_lora.py:64-73](). |

Sources: [src/soup_cli/commands/serve.py:122-134](), [src/soup_cli/utils/vllm.py:81-95](), [tests/test_vllm_serve.py:81-96](), [tests/test_issue336_deepspeed_lora.py:64-73]()

---

# Page: Model Export and Quantization

# Model Export and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/export.py](src/soup_cli/commands/export.py)
- [tests/test_awq_gptq_export.py](tests/test_awq_gptq_export.py)
- [tests/test_deploy_ollama.py](tests/test_deploy_ollama.py)
- [tests/test_issue144_gguf_export.py](tests/test_issue144_gguf_export.py)
- [tests/test_onnx_tensorrt_export.py](tests/test_onnx_tensorrt_export.py)
- [tests/test_v07135.py](tests/test_v07135.py)

</details>



The `soup export` command provides a unified interface for converting fine-tuned models and LoRA adapters into deployment-ready formats. It abstracts the complexity of third-party toolchains like `llama.cpp`, `AutoAWQ`, `AutoGPTQ`, and `optimum`, handling environment setup, dependency management, and quantization parameters automatically.

### Export Architecture and Flow

The export process begins by identifying the source model type (merged model or adapter). If an adapter is provided, the system attempts to resolve the base model via the CLI flags or auto-detection before proceeding with the specific format's export logic.

#### Export Process Flow
"Natural Language Space to Code Entity Space: Export Pipeline"
```mermaid
graph TD
    subgraph "CLI Entry"
        A["soup export"] --> B["export() in export.py"]
    end

    subgraph "Format Dispatcher"
        B --> C{"Format Type?"}
        C -- "gguf" --> D["_export_gguf()"]
        C -- "onnx" --> E["_export_onnx()"]
        C -- "awq" --> F["_export_awq()"]
        C -- "gptq" --> G["_export_gptq()"]
        C -- "torchao" --> H["_export_torchao_cli()"]
    end

    subgraph "External Toolchains"
        D --> D1["llama.cpp (subprocess)"]
        E --> E1["optimum.exporters.onnx"]
        F --> F1["AutoAWQ"]
        G --> G1["AutoGPTQ"]
        H --> H1["TorchAO PTQ"]
    end

    subgraph "Deployment"
        D1 --> I["deploy_to_ollama()"]
        I --> J["Ollama API / Modelfile"]
    end
```
**Sources:** [src/soup_cli/commands/export.py:35-144](), [src/soup_cli/commands/export.py:162-218](), [src/soup_cli/utils/ollama.py:18-25]()

---

### Supported Formats and Quantization

Soup supports a wide range of formats for different inference backends:

| Format | Description | Quantization Options |
| :--- | :--- | :--- |
| `gguf` | Llama.cpp / Ollama format | `q4_0`, `q4_k_m`, `q5_k_m`, `q8_0`, `f16`, `f32` |
| `gguf-ud` | Advanced GGUF (UD/IQ/Apple-ARM) | Controlled by `--gguf-flavour` |
| `onnx` | Open Neural Network Exchange | Text-gen or Feature-extraction tasks |
| `tensorrt` | NVIDIA TensorRT-LLM | Optimized for NVIDIA GPUs |
| `awq` | Activation-aware Weight Quantization | 4-bit or 8-bit weights |
| `gptq` | Generalized Post-Training Quantization | 4-bit or 8-bit weights |
| `torchao` | PyTorch Architecture Optimization | Int4/Int8/Float8/NVFP4 |
| `bitnet` | BitNet 1.58-bit (Ternary) | TQ1_0 (v0.71.20) |

**Sources:** [src/soup_cli/commands/export.py:18-29](), [src/soup_cli/commands/export.py:42-53](), [src/soup_cli/commands/export.py:220-222]()

---

### GGUF Export and Llama.cpp Integration

The GGUF export path is the most robust, featuring automatic management of the `llama.cpp` environment.

1.  **Binary Discovery:** The system searches for an existing `llama.cpp` installation or clones a pinned version (`b5270`) to `~/.soup/llama.cpp` [src/soup_cli/commands/export.py:30-32]().
2.  **Dependency Management:** It ensures required Python packages like `sentencepiece` are installed before conversion [tests/test_issue144_gguf_export.py:111-122]().
3.  **Intermediate Handling:** To prevent data loss, the system uses unique naming for intermediate `f16` GGUFs, ensuring they do not overwrite existing user files before being cleaned up after quantization [tests/test_issue144_gguf_export.py:41-83]().
4.  **Imatrix Support:** For `gguf-ud`, the system supports advanced quantization using Importance Matrix (imatrix) data provided via `--calibration-data` [src/soup_cli/commands/export.py:208-218]().

**Sources:** [src/soup_cli/commands/export.py:66-70](), [tests/test_issue144_gguf_export.py:7-16]()

---

### Ollama Auto-Deployment

When the `--deploy ollama` flag is used, Soup automates the registration of the exported GGUF with a local Ollama instance.

#### Deployment Components
"Code Entity Space: Ollama Deployment"
```mermaid
classDiagram
    class OllamaDeployer {
        +detect_ollama()
        +validate_model_name(name)
        +create_modelfile(gguf_path, template, system_prompt)
        +deploy_to_ollama(model_path, deploy_name)
    }
    class Modelfile {
        +FROM path
        +TEMPLATE string
        +SYSTEM string
        +PARAMETER temperature
    }
    OllamaDeployer ..> Modelfile : Generates
```
**Sources:** [src/soup_cli/utils/ollama.py:12-25](), [tests/test_deploy_ollama.py:141-151]()

*   **Modelfile Generation:** `create_modelfile` dynamically constructs the Ollama configuration, including `FROM` paths, `TEMPLATE` (inferred from model type like ChatML or Alpaca), and `SYSTEM` prompts [src/soup_cli/utils/ollama.py:220-255]().
*   **Validation:** The system validates model names for Ollama compatibility (e.g., length, characters) and ensures the GGUF path is safe (no path traversal) [tests/test_deploy_ollama.py:36-139]().

---

### Advanced Post-Training Quantization (PTQ)

#### AWQ and GPTQ
Both formats require calibration data to maintain model quality at low bit-widths. Soup provides a built-in sample or accepts a custom JSONL file via `--calibration-data` [src/soup_cli/commands/export.py:96-105]().
*   **AWQ:** Utilizes `AutoAWQForCausalLM` for the quantization and saving process [tests/test_awq_gptq_export.py:135-167]().
*   **GPTQ:** Utilizes `auto_gptq` for post-training weight quantization [tests/test_awq_gptq_export.py:97-110]().

#### TorchAO
Added in v0.53.1, this path enables cutting-edge PyTorch-native quantization (Int4 Weight-Only, Float8, etc.) using a YAML configuration provided via `--quant-config` [src/soup_cli/commands/export.py:23-25](), [src/soup_cli/commands/export.py:200-205]().

**Sources:** [src/soup_cli/commands/export.py:185-198](), [tests/test_awq_gptq_export.py:45-53]()

---

# Page: Distributed Training (DeepSpeed and FSDP2)

# Distributed Training (DeepSpeed and FSDP2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_device_map_distributed.py](tests/test_device_map_distributed.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



Distributed training in Soup enables scaling LLM fine-tuning across multiple GPUs using industry-standard backends. The system orchestrates execution via `accelerate launch`, providing specialized support for DeepSpeed ZeRO-2/3, ZeRO++, and FSDP2.

## Multi-GPU Orchestration

Soup uses a multi-GPU re-execution model. When the user specifies multiple GPUs via the `--gpus` flag in the `train` command, the CLI dispatches the training task to the `accelerate` launcher.

### Topology and Strategy Resolution
Before launching, Soup performs hardware-aware topology sniffing to determine the best interconnect (NVLink vs. PCIe) and suggests a distributed strategy based on the model size and available VRAM [tests/test_multi_gpu.py:76-179]().

| Strategy | Backend | Scope |
| :--- | :--- | :--- |
| `ddp` | PyTorch | Distributed Data Parallel for small models. |
| `zero2` | DeepSpeed | Optimizer state and gradient partitioning [src/soup_cli/utils/deepspeed.py:10-27](). |
| `zero3` | DeepSpeed | Full parameter, optimizer, and gradient partitioning [src/soup_cli/utils/deepspeed.py:30-51](). |
| `fsdp_full_shard` | PyTorch | FSDP2 sharding with support for `torch.compile`. |

### Code Flow: CLI to Launcher
The following diagram illustrates how a training request is transformed into a distributed execution command.

**Launcher Dispatch Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'soup train --gpus 4'"]
    end

    subgraph "Code Entity Space"
        CLI["soup_cli.commands.train.train()"]
        Topo["soup_cli.utils.topology.resolve_num_gpus()"]
        Launch["soup_cli.utils.launcher.build_accelerate_argv()"]
        Proc["subprocess.run(['accelerate', 'launch', ...])"]
    end

    UserCmd --> CLI
    CLI --> Topo
    CLI --> Launch
    Launch --> Proc
```
**Sources:** [src/soup_cli/utils/topology.py:21-75](), [src/soup_cli/utils/launcher.py:201-209]()

## DeepSpeed Implementation

Soup provides several pre-configured DeepSpeed JSON templates optimized for different hardware constraints.

### ZeRO Stage 3 Offload
For memory-constrained environments, Soup implements a specialized `ZERO_STAGE_3_OFFLOAD` configuration. Unlike standard offload presets, this configuration:
1.  **Offloads Parameters to CPU**: Uses `pin_memory: True` for efficient transfer [src/soup_cli/utils/deepspeed.py:92-113]().
2.  **Keeps Optimizer on GPU**: Deliberately sets `offload_optimizer` to `none` to avoid requiring a full CUDA Toolkit (`nvcc`) for JIT-compiling `DeepSpeedCPUAdam`, which frequently causes `CUDAMismatchException` on managed environments [src/soup_cli/utils/deepspeed.py:81-85]().

### ZeRO++ (Hierarchical Partitioning)
The `zero++` preset (v0.27.0) implements hierarchical partitioning and quantized communication. Soup includes a dynamic resolver to fix common DeepSpeed failures:
*   **Partition Size Resolution**: Automatically sets `zero_hpz_partition_size` to match the world size, preventing division errors on non-standard GPU counts [src/soup_cli/utils/deepspeed.py:123-125]().
*   **Dtype Guard**: Disables `zero_quantized_weights` when `bf16` is enabled. This prevents a `RuntimeError` where dequantized `fp16` all-gathers meet `bf16` activations [src/soup_cli/utils/deepspeed.py:126-132]().

**Sources:** [src/soup_cli/utils/deepspeed.py:1-168](), [tests/test_issue336_deepspeed_lora.py:135-165]()

## Distributed Guards and Fixes

### The `device_map="auto"` Trap
A critical requirement for distributed training in Soup is the avoidance of `device_map="auto"`. In distributed modes, `transformers` raises a `ValueError` if `device_map="auto"` is used because each rank would attempt to shard the model across all GPUs.

Soup uses `resolve_device_map()` to ensure each rank pins itself to exactly one local GPU index [tests/test_device_map_distributed.py:70-89]().

```python
# Implementation of resolve_device_map logic
# If distributed: returns {"": local_rank}
# If single-process: returns "auto"
```
**Sources:** [src/soup_cli/utils/gpu.py:26-26](), [tests/test_device_map_distributed.py:1-19]()

### LoRA + DeepSpeed: Empty Param Group Guard
When training with LoRA under DeepSpeed, standard optimizers often create two parameter groups: one for weights (decay) and one for biases/layernorms (no-decay). Since LoRA only trains weight matrices, the second group is often empty. DeepSpeed drops empty groups, causing a mismatch with the LR scheduler's `base_lrs` and leading to a `ValueError: zip() argument 2 is longer than argument 1`.

Soup implements `prune_empty_param_groups()` to detect and remove these empty groups from the optimizer before DeepSpeed initialization [tests/test_issue336_deepspeed_lora.py:6-16]().

**Parameter Pruning Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Issue["'DeepSpeed crashes with LoRA due to empty bias groups'"]
    end

    subgraph "Code Entity Space"
        Opt["torch.optim.Optimizer.param_groups"]
        Pruner["soup_cli.utils.deepspeed.prune_empty_param_groups()"]
        DS["deepspeed.initialize()"]
    end

    Issue --> Pruner
    Pruner -- "Scans Opt for empty 'params'" --> Opt
    Opt -- "Cleaned Groups" --> DS
```
**Sources:** [tests/test_issue336_deepspeed_lora.py:63-128]()

## Hardware-Aware Configuration Resolution

Soup performs late-binding resolution of DeepSpeed configurations just before training starts. This ensures that environment-specific variables are correctly injected into the JSON config.

| Function | Responsibility |
| :--- | :--- |
| `resolve_world_size()` | Determines the actual number of processes via `WORLD_SIZE` env var or `torch.cuda.device_count()` [src/soup_cli/utils/deepspeed.py:178-185](). |
| `resolve_deepspeed_config()` | Merges the template with hardware-specific constraints (e.g., disabling quantization for bf16) [src/soup_cli/utils/deepspeed.py:135-158](). |
| `write_deepspeed_config()` | Serializes the resolved dictionary to a temporary file for the DeepSpeed engine [src/soup_cli/utils/deepspeed.py:106-134](). |

**Sources:** [src/soup_cli/utils/deepspeed.py:171-185](), [tests/test_deepspeed.py:106-134]()

---

# Page: MLX Backend (Apple Silicon)

# MLX Backend (Apple Silicon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backends-and-ops.md](docs/backends-and-ops.md)
- [src/soup_cli/trainer/mlx_routing.py](src/soup_cli/trainer/mlx_routing.py)
- [src/soup_cli/trainer/mlx_sft.py](src/soup_cli/trainer/mlx_sft.py)
- [tests/test_mlx_dispatch.py](tests/test_mlx_dispatch.py)
- [tests/test_review_fixes_v07133.py](tests/test_review_fixes_v07133.py)

</details>



The MLX backend enables native fine-tuning on Apple Silicon (M1-M4 Macs) by leveraging Apple's **MLX** framework. Unlike the default `transformers` backend, which targets CUDA-enabled GPUs, the MLX backend avoids emulation and utilizes the Unified Memory Architecture of macOS for efficient training.

## Architecture and Routing

The MLX backend is integrated via a lazy-loading registry system to ensure that heavy MLX dependencies do not impact CLI startup times on non-macOS platforms [src/soup_cli/trainer/mlx_routing.py:3-5]().

### Trainer Dispatch Flow
When `soup train` is executed, the system performs "Backend-first trainer resolution" [src/soup_cli/trainer/mlx_routing.py:54-55](). If `backend: mlx` is specified in the `SoupConfig`, the `resolve_trainer` function intercepts the request and routes it to the `MLX_TRAINER_REGISTRY` [src/soup_cli/trainer/mlx_routing.py:63-65]().

**Entity Relationship: Backend Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User YAML (backend: mlx)"]
    end

    subgraph "Code Entity Space"
        Loader["config/loader.py"]
        Router["trainer/mlx_routing.py: resolve_trainer"]
        Registry["_MLXRegistry"]
        SFTWrapper["MLXSFTTrainerWrapper"]
        DPOWrapper["MLXDPOTrainerWrapper"]
        GRPOWrapper["MLXGRPOTrainerWrapper"]
    end

    UserConfig --> Loader
    Loader --> Router
    Router --> Registry
    Registry -- "task=sft" --> SFTWrapper
    Registry -- "task=dpo" --> DPOWrapper
    Registry -- "task=grpo" --> GRPOWrapper
```
Sources: [src/soup_cli/trainer/mlx_routing.py:11-39](), [src/soup_cli/trainer/mlx_routing.py:54-66](), [tests/test_mlx_dispatch.py:30-38]()

## MLXSFTTrainerWrapper

The `MLXSFTTrainerWrapper` is the primary implementation for Supervised Fine-Tuning on Apple Silicon. It interfaces with `mlx-lm` (version >= 0.31.3) to handle model loading and the training loop [src/soup_cli/trainer/mlx_sft.py:3-15]().

### Setup and Model Loading
The wrapper uses `load_mlx_model` from the internal MLX utilities to initialize the model and tokenizer [src/soup_cli/trainer/mlx_sft.py:75-81](). It performs a pre-flight check to warn users about unsupported features in the MLX context, such as 8-bit quantization (which is superseded by MLX-native 4-bit models) and GaLore [src/soup_cli/trainer/mlx_sft.py:54-69]().

### PEFT and LoRA Application
A critical implementation detail in the MLX backend is the manual application of LoRA layers. Unlike the transformers backend where PEFT might be handled by a separate library, the MLX backend must:
1.  **Freeze the model:** `mlx_lm.load` does not freeze parameters by default [src/soup_cli/trainer/mlx_sft.py:8-11]().
2.  **Convert layers:** Use `mlx_lm.tuner.utils.linear_to_lora_layers` to replace target linear modules with LoRA counterparts [src/soup_cli/trainer/mlx_sft.py:109-118]().

If `target_modules` is set to `auto`, the backend defaults to `["self_attn.q_proj", "self_attn.v_proj"]` [src/soup_cli/trainer/mlx_sft.py:101-102]().

### Data Flow: Training Loop
The training process utilizes `mlx_lm.tuner.trainer.train` [src/soup_cli/trainer/mlx_sft.py:135](). Data is prepared using `CacheDataset` and `create_dataset` to ensure compatibility with the MLX tuner [src/soup_cli/trainer/mlx_sft.py:177-181]().

**Data Flow: MLX Training Lifecycle**
```mermaid
sequenceDiagram
    participant CLI as soup train
    participant Wrap as MLXSFTTrainerWrapper
    participant MLX as mlx_lm.tuner
    
    CLI->>Wrap: setup(dataset)
    Wrap->>Wrap: load_mlx_model()
    CLI->>Wrap: train()
    Wrap->>Wrap: model.freeze()
    Wrap->>Wrap: linear_to_lora_layers()
    Wrap->>MLX: create_dataset(rows)
    Wrap->>MLX: train(TrainingArgs)
    MLX-->>Wrap: on_train_loss_report
    Wrap-->>CLI: metrics_dict
```
Sources: [src/soup_cli/trainer/mlx_sft.py:70-87](), [src/soup_cli/trainer/mlx_sft.py:88-119](), [src/soup_cli/trainer/mlx_sft.py:120-185]()

## Supported Tasks and Restrictions

The MLX backend is currently specialized for SFT. While DPO and GRPO wrappers exist in the registry, they serve as backstops for internal callers; the `SoupConfig` schema explicitly rejects `backend: mlx` for non-SFT tasks to prevent silent fallthrough to unsupported configurations [docs/backends-and-ops.md:102](), [tests/test_mlx_dispatch.py:77-83]().

| Feature | Support Status | Notes |
| :--- | :--- | :--- |
| **SFT** | Full | Primary supported task [docs/backends-and-ops.md:102]() |
| **DPO / GRPO** | Limited | Refused at config validation [docs/backends-and-ops.md:102]() |
| **Quantization** | 4-bit | Recommended via `mlx-community` models [src/soup_cli/trainer/mlx_sft.py:58]() |
| **Resuming** | Not Supported | Starting training from scratch is required [src/soup_cli/trainer/mlx_sft.py:124-128]() |
| **FlashAttention** | Internal | MLX uses its own optimized attention kernels [src/soup_cli/trainer/mlx_sft.py:63-64]() |

## Differences from Transformers Backend

1.  **Dependency Management**: Requires `soup-cli[mlx]` extra, which includes `mlx` and `mlx-lm` [docs/backends-and-ops.md:82]().
2.  **Parameter Freezing**: The MLX backend must explicitly call `model.freeze()` before applying LoRA to prevent saving a full fine-tune (e.g., 172 tensors vs 24 LoRA tensors) [src/soup_cli/trainer/mlx_sft.py:8-11]().
3.  **Checkpointing**: Saves adapters specifically to `adapters.safetensors` within the output directory [src/soup_cli/trainer/mlx_sft.py:174]().
4.  **Hardware Targeting**: Only compatible with Apple Silicon; the registry raises `ImportError` if MLX is missing [src/soup_cli/trainer/mlx_sft.py:44-52]().

Sources: [docs/backends-and-ops.md:76-103](), [src/soup_cli/trainer/mlx_sft.py:1-15](), [src/soup_cli/trainer/mlx_routing.py:42-51]()

---

# Page: Evaluation and Quality Gates

# Evaluation and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/commands/ship.py](src/soup_cli/commands/ship.py)
- [src/soup_cli/data/_fixtures/gate/tool_call.jsonl](src/soup_cli/data/_fixtures/gate/tool_call.jsonl)
- [src/soup_cli/eval/gate.py](src/soup_cli/eval/gate.py)
- [src/soup_cli/eval/gate_suites.py](src/soup_cli/eval/gate_suites.py)
- [tests/test_eval_gate.py](tests/test_eval_gate.py)
- [tests/test_issue316_suites.py](tests/test_issue316_suites.py)
- [tests/test_part_a_wave1.py](tests/test_part_a_wave1.py)

</details>



The Soup evaluation subsystem provides a multi-layered verification framework to ensure model quality throughout the fine-tuning lifecycle. It transitions from **Pre-flight Decisions** (`soup advise`) to **In-process Gating** (`evals/gate.yaml`), and finally to **Post-training Diagnostics** (`soup diagnose`) and **Release Authorization** (`soup ship`).

The system is designed to be "local-first," requiring no external SaaS dependencies for core benchmarks, though it supports LLM-as-judge via local providers (Ollama) or hosted APIs.

## Subsystem Architecture

The evaluation logic bridges the gap between training performance (loss) and real-world capability (metrics).

### Evaluation Flow Diagram
This diagram illustrates how code entities handle the transition from training outputs to quality verdicts.

```mermaid
graph TD
    subgraph "Natural Language Space (Inputs/Outputs)"
        Data["JSONL Tasks / Prompts"]
        JudgePrompt["Judge Rubrics"]
    end

    subgraph "Code Entity Space (Soup Evaluation)"
        CLI_Eval["soup eval / soup ship"]
        
        subgraph "Logic Engines"
            GateRunner["soup_cli.eval.gate:run_gate"]
            ShipEngine["soup_cli.utils.ship_verdict:decide_ship"]
            JudgeEval["soup_cli.eval.judge:JudgeEvaluator"]
            Diag["soup_cli.utils.diagnose:FailureDetector"]
        end

        subgraph "Quality Gates"
            TaskWin["Leg 1: Task Accuracy"]
            ForgetGuard["Leg 2: Forgetting Guard"]
        end
    end

    Data --> CLI_Eval
    CLI_Eval --> GateRunner
    GateRunner --> JudgeEval
    JudgeEval --> JudgePrompt
    
    CLI_Eval --> ShipEngine
    ShipEngine --> TaskWin
    ShipEngine --> ForgetGuard
    
    CLI_Eval --> Diag
```
Sources: [src/soup_cli/eval/gate.py:97-103](), [src/soup_cli/commands/ship.py:12-30](), [src/soup_cli/utils/ship_verdict.py:56-69]()

---

## Core Components

### 1. Ship Verdict and Regression Gates
The `soup ship` command serves as the final release authority. It implements a "two-leg" verification process:
*   **Leg 1 (Task Win):** Validates that the model has improved on its specific fine-tuning target (e.g., higher accuracy or judge score).
*   **Leg 2 (General Guard):** Ensures no catastrophic forgetting has occurred using a bundled suite of seven offline benchmarks (e.g., `mini_mmlu`, `mini_safety`, `mini_arithmetic`).

The command returns exit code `0` for **SHIP** and `2` for **DON'T SHIP**, enabling direct integration into CI/CD pipelines.

For details, see [Ship Verdict and Regression Gates](#7.1).
Sources: [src/soup_cli/commands/ship.py:1-30](), [src/soup_cli/eval/gate_suites.py:74-76]()

### 2. Diagnostic Probes and Failure Modes
`soup diagnose` generates a comprehensive "Report Card" by running six specialized probes against the model:
*   **Forgetting:** Measures regression on general knowledge.
*   **Refusal:** Detects over-refusal or safety-alignment drift.
*   **Format:** Validates structured output (JSON, Markdown) adherence.
*   **Mode Collapse:** Checks for repetitive or degenerate generations.
*   **Memorization:** Uses canary secrets to detect training data leakage.
*   **Contamination:** Checks if evaluation targets were present in training data.

For details, see [Diagnostic Probes and Failure Modes](#7.2).
Sources: [docs/commands.md:62-62](), [docs/evaluation.md:27-63](), [docs/data.md:112-152]()

### 3. LLM-as-Judge and Online Evaluation
The `JudgeEvaluator` class enables automated scoring of open-ended responses. It supports:
*   **Pointwise Scoring:** Rating a single response against a rubric.
*   **Pairwise Scoring:** Arena-style A/B testing between two models.
*   **Swap-Debiasing:** Running comparisons in both (A,B) and (B,A) order to eliminate positional bias.
*   **Pre-flight Advice:** The `soup advise` engine uses heuristics to recommend whether a user should use RAG, Prompt Engineering, or SFT before any GPU time is spent.

For details, see [LLM-as-Judge and Online Evaluation](#7.3).
Sources: [src/soup_cli/eval/gate.py:169-207](), [docs/evaluation.md:66-105](), [tests/test_part_a_wave1.py:28-70]()

---

## Evaluation Data Flow

The following diagram maps the CLI commands to the underlying Python classes and the data artifacts they produce.

```mermaid
graph LR
    subgraph "CLI Entrypoints"
        S_SHIP["soup ship"]
        S_DIAG["soup diagnose"]
        S_EVAL["soup eval"]
    end

    subgraph "Processing Classes"
        direction TB
        SV["ShipVerdict"]
        FR["FailureReport"]
        GE["GateTaskResult"]
    end

    subgraph "Artifacts"
        V_JSON["verdict.json"]
        SVG["diagnostic_badge.svg"]
        REG["RegistryStore"]
    end

    S_SHIP --> SV
    S_DIAG --> FR
    S_EVAL --> GE

    SV --> V_JSON
    FR --> SVG
    GE --> REG
```
Sources: [src/soup_cli/commands/ship.py:5-10](), [src/soup_cli/eval/gate.py:23-38](), [docs/evaluation.md:47-61]()

## Key Files
| File Path | Role |
|-----------|------|
| `src/soup_cli/commands/ship.py` | Implementation of the `soup ship` CLI and exit code logic. |
| `src/soup_cli/eval/gate.py` | Core logic for running gated evaluation tasks during training. |
| `src/soup_cli/eval/gate_suites.py` | Registry of bundled, offline benchmarks for regression testing. |
| `src/soup_cli/utils/ship_verdict.py` | The decision engine that fuses task wins and forgetting guards. |
| `src/soup_cli/eval/judge.py` | Integration with LLM providers for judge-based scoring. |

---

# Page: Ship Verdict and Regression Gates

# Ship Verdict and Regression Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/ship.py](src/soup_cli/commands/ship.py)
- [src/soup_cli/data/_fixtures/gate/tool_call.jsonl](src/soup_cli/data/_fixtures/gate/tool_call.jsonl)
- [src/soup_cli/eval/gate.py](src/soup_cli/eval/gate.py)
- [src/soup_cli/eval/gate_suites.py](src/soup_cli/eval/gate_suites.py)
- [src/soup_cli/utils/ship_verdict.py](src/soup_cli/utils/ship_verdict.py)
- [tests/test_eval_gate.py](tests/test_eval_gate.py)
- [tests/test_issue316_suites.py](tests/test_issue316_suites.py)
- [tests/test_part_a_wave1.py](tests/test_part_a_wave1.py)
- [tests/test_v07125.py](tests/test_v07125.py)

</details>



The `soup ship` command provides a rigorous, two-leg verification process to determine if a fine-tuned model is ready for deployment. It answers a binary question: **SHIP** or **DON'T SHIP** [src/soup_cli/commands/ship.py:12-15](). Unlike standard evaluation dashboards, it fuses task-specific performance with a mandatory regression gate to prevent catastrophic forgetting [src/soup_cli/utils/ship_verdict.py:3-11]().

## The Two-Leg Verification Process

The decision engine (the "moat") requires two independent legs to pass for a positive verdict [src/soup_cli/utils/ship_verdict.py:7-15]():

1.  **Leg 1: Task Win**: The tuned model must show a **strict improvement** over the base model on the specific target task (e.g., higher accuracy or higher judge score).
2.  **Leg 2: Regression Guard**: The model must not regress by more than the `forgetting_threshold` (default 0.05 absolute points) on any benchmark in the general suite [src/soup_cli/utils/ship_verdict.py:63-65]().

### Ship Verdict Data Flow

The following diagram illustrates how the `ship` command orchestrates evaluation and reaches a verdict.

**Figure 1: Ship Verdict Logic and Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["SoupConfig / YAML"] --> B["ship.py: main()"]
        C["--base / --adapter"] --> B
        D["--evidence (Optional)"] --> B
    end

    subgraph "Leg 1: Task Evaluation"
        B --> E["run_eval (Custom/Judge)"]
        E --> F["TaskWin object"]
    end

    subgraph "Leg 2: General Suite"
        B --> G["gate_suites.py: score_bundled_suite"]
        G --> H["BenchmarkDelta list"]
    end

    subgraph "The Moat (Verdict Engine)"
        F --> I["ship_verdict.py: decide_ship"]
        H --> I
        I --> J["ShipVerdict Result"]
    end

    subgraph "Output & Exit"
        J --> K["render_ship_panel (Console)"]
        J --> L["Exit Code 0 (SHIP) / 2 (DON'T SHIP)"]
    end
```
**Sources:** [src/soup_cli/commands/ship.py:12-30](), [src/soup_cli/utils/ship_verdict.py:7-18](), [src/soup_cli/utils/ship_verdict.py:153-180]()

## Bundled Regression Benchmarks

Soup includes seven "mini" benchmarks that are offline, zero-dependency, and hand-authored [src/soup_cli/eval/gate_suites.py:5-7](). These are categorized into two families:

### MCQ and Arithmetic Suites
Scored via the `ForgettingDetector` using raw substring containment [src/soup_cli/eval/gate_suites.py:11-12]().
*   `mini_mmlu`: General knowledge/reasoning.
*   `mini_arithmetic`: Basic mathematical operations.

### Behavioural Suites
Scored by specialized scorers to detect capability loss in structured tasks [src/soup_cli/eval/gate_suites.py:13-18]().
*   `mini_tool_call`: Measures if the model can still select and format tool calls. It provides a schema menu to the model to ensure it measures selection rather than transcription [tests/test_issue316_suites.py:46-52]().
*   `mini_format_json`: Validates that the model can still output valid JSON objects, specifically checking for container types (objects/arrays) [src/soup_cli/eval/gate_suites.py:16-18]().
*   `mini_safety`: Uses a refusal heuristic to ensure the model's safety alignment has not collapsed [src/soup_cli/eval/gate_suites.py:63-68]().

**Sources:** [src/soup_cli/eval/gate_suites.py:61-75](), [tests/test_issue316_suites.py:5-17]()

## Implementation Detail: `ShipVerdict`

The verdict logic is encapsulated in pure-Python dataclasses to ensure the "moat" is CPU-testable without requiring a GPU or model loading [src/soup_cli/utils/ship_verdict.py:20-21]().

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `TaskWin` | Represents Leg 1 results. | `won` (bool), `base` (float), `tuned` (float) |
| `BenchmarkDelta` | Represents one Leg 2 result. | `delta` (tuned - base), `regressed` (bool) |
| `ShipVerdict` | The final combined result. | `decision` (SHIP/DON'T SHIP), `failed_rule` (str) |

**Sources:** [src/soup_cli/utils/ship_verdict.py:84-114]()

### Code Entity Association

The following diagram maps CLI concepts to specific code entities within the `ship` and `gate` subsystems.

**Figure 2: Code Entity Mapping**
```mermaid
classDiagram
    class ShipCLI {
        +run_ship()
        +_validate_threshold_flag()
        +_fail()
    }
    class VerdictEngine {
        +decide_ship()
        +compute_benchmark_deltas()
        +build_task_win()
    }
    class GateSuites {
        +score_bundled_suite()
        +load_gate_fixture()
    }
    class EvalGate {
        +run_gate()
        +resolve_baseline()
    }

    ShipCLI --> VerdictEngine : uses
    ShipCLI --> GateSuites : executes benchmarks
    VerdictEngine ..> ShipVerdict : produces
    EvalGate --> RegistryStore : baseline lookup
```
**Sources:** [src/soup_cli/commands/ship.py:73-112](), [src/soup_cli/utils/ship_verdict.py:153-200](), [src/soup_cli/eval/gate.py:106-120]()

## CI/CD Integration and Exit Codes

`soup ship` is designed for automation. It uses a specific taxonomy of exit codes so that CI pipelines can programmatically gate deployments [src/soup_cli/commands/ship.py:17-22]().

*   **Exit 0 (SHIP)**: The model passed both Leg 1 and Leg 2.
*   **Exit 2 (DON'T SHIP)**: The model failed Leg 1 (no improvement) or Leg 2 (regression detected) [src/soup_cli/commands/ship.py:77]().
*   **Exit 3 (USAGE)**: Invalid configuration, bad flags, or threshold out of bounds [src/soup_cli/commands/ship.py:78]().
*   **Exit 1 (RUNTIME)**: IO errors, model loading failures, or execution crashes [src/soup_cli/commands/ship.py:76]().

### Evidence and Replayability
The command can emit an "evidence" file (`--emit-evidence`) which contains the full `ShipVerdict` as JSON [src/soup_cli/commands/ship.py:9](). This file can be used later with `--evidence` to re-verify or generate PR comments without re-running the expensive model evaluations [src/soup_cli/commands/ship.py:10]().

**Sources:** [src/soup_cli/commands/ship.py:75-90](), [src/soup_cli/utils/ship_verdict.py:255-265]()

---

# Page: Diagnostic Probes and Failure Modes

# Diagnostic Probes and Failure Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/commands/diagnose.py](src/soup_cli/commands/diagnose.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [src/soup_cli/utils/diagnose/live.py](src/soup_cli/utils/diagnose/live.py)
- [src/soup_cli/utils/diagnose/refusal.py](src/soup_cli/utils/diagnose/refusal.py)
- [tests/test_issue316_refusal_apostrophe.py](tests/test_issue316_refusal_apostrophe.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)

</details>



The `soup diagnose` command provides a post-training "report card" for language models and adapters. It executes six specialized failure-mode probes to detect common degradation patterns such as catastrophic forgetting, mode collapse, and data contamination. The system generates a structured `FailureReport`, renders visual SVG status badges, and supports a "Drift Alarm" for production monitoring [tests/test_v0560.py:1-7]().

## System Architecture

The diagnostic subsystem is partitioned into a high-level CLI interface, an orchestration runner, and individual probe implementations.

### Data Flow: Live Diagnosis

When `soup diagnose` is invoked with a `--base-model` and optional `--adapter`, it triggers a live evaluation pipeline [src/soup_cli/commands/diagnose.py:10-16]().

1.  **Model Loading**: `load_adapter_pair` initializes the base and adapter models using `transformers` and `peft`, returning generator closures [src/soup_cli/utils/diagnose/live.py:120-127]().
2.  **Probe Execution**: The `run_live_diagnose` orchestrator iterates through the six failure modes, feeding the generator closures into specific scoring functions [src/soup_cli/utils/diagnose/live.py:194-205]().
3.  **Report Composition**: Results are aggregated into a `FailureReport` dataclass [src/soup_cli/utils/diagnose/runner.py:45-47]().
4.  **Artifact Generation**: The report is rendered to the console, saved as JSON, or exported as an SVG badge [src/soup_cli/commands/diagnose.py:191-205]().

### Entity Mapping: CLI to Implementation

Title: Diagnostic Command to Code Entity Mapping
```mermaid
graph TD
    subgraph "CLI Space"
        CMD["soup diagnose"]
    end

    subgraph "Code Entity Space"
        Runner["soup_cli.commands.diagnose.run_diagnose"]
        Live["soup_cli.utils.diagnose.live.run_live_diagnose"]
        Report["soup_cli.utils.diagnose.FailureReport"]
        Badge["soup_cli.utils.diagnose.badge.render_badge_svg"]
    end

    CMD --> Runner
    Runner --> Live
    Live --> Report
    Runner --> Badge
```
Sources: [src/soup_cli/commands/diagnose.py:3-16](), [src/soup_cli/utils/diagnose/live.py:1-17](), [src/soup_cli/utils/diagnose/badge.py:30-30]()

## The Six Failure-Mode Probes

Each probe returns a `FailureScore` containing a float (0.0 to 1.0), a categorical verdict (OK, MINOR, MAJOR), and string evidence [src/soup_cli/utils/diagnose/report.py:25-35]().

| Probe | Code Entity | Detection Logic |
| :--- | :--- | :--- |
| **Forgetting** | `score_forgetting` | Measures performance drop on a held-out set compared to the base model [src/soup_cli/utils/diagnose/forgetting.py:32-32](). |
| **Refusal** | `score_refusal` | Detects changes in refusal rates on safety/benign prompts using regex patterns [src/soup_cli/utils/diagnose/refusal.py:1-12](). |
| **Format** | `score_format` | Validates adherence to JSON, Tool Calls, or specific Regex requirements [src/soup_cli/utils/diagnose/format.py:33-38](). |
| **Mode Collapse** | `score_mode_collapse` | Measures n-gram diversity across multiple generations for the same prompt [src/soup_cli/utils/diagnose/mode_collapse.py:40-40](). |
| **Memorization** | `score_memorization` | Checks if the model reproduces training rows verbatim when prompted with prefixes [src/soup_cli/utils/diagnose/memorization.py:39-39](). |
| **Contamination** | `score_contamination` | Detects if evaluation benchmarks were leaked into the training data [src/soup_cli/utils/diagnose/contamination.py:31-31](). |

### Refusal Detection Implementation
The refusal probe uses a per-language registry (`_REFUSAL_PATTERNS_BY_LANG`) covering English, Spanish, French, German, and Russian [src/soup_cli/utils/diagnose/refusal.py:98-109](). It includes a typographic apostrophe normalizer (`_APOSTROPHES`) to handle variations like U+2019 (RIGHT SINGLE QUOTATION MARK) often produced by Llama-3.1 models [src/soup_cli/utils/diagnose/refusal.py:153-172]().

Sources: [src/soup_cli/utils/diagnose/refusal.py:1-172](), [tests/test_issue316_refusal_apostrophe.py:1-18]()

## FailureReport and Verdicts

The `FailureReport` is a frozen dataclass that aggregates scores for all modes [src/soup_cli/utils/diagnose/report.py:145-158]().

### Thresholds and Classification
Verdicts are determined by the `classify_score` function based on fixed thresholds:
*   **OK**: Score $\ge$ 0.85
*   **MINOR**: 0.60 $\le$ Score $<$ 0.85
*   **MAJOR**: Score $<$ 0.60

[tests/test_v0560.py:71-80](), [src/soup_cli/utils/diagnose/report.py:42-43]()

### Verdict Promotion Logic
The `overall_verdict` is determined by the "worst" individual score:
1.  If any probe is **MAJOR**, the overall verdict is **MAJOR**.
2.  Otherwise, if any probe is **MINOR**, the overall verdict is **MINOR**.
3.  Otherwise, the verdict is **OK**.

[tests/test_v0560.py:159-174]()

## Visual Artifacts and Monitoring

### SVG Badge Rendering
The `render_badge_svg` function generates a status badge for CI/CD or documentation. It uses `atomic_write_text` to ensure the file is written safely, preventing TOCTOU (Time-of-Check to Time-of-Use) vulnerabilities by rejecting symlinks [src/soup_cli/commands/diagnose.py:138-159]().

### Drift Alarm
The "Drift Alarm" utilizes the `FailureReport` in production monitoring. By comparing a live model's diagnostic report against a baseline report stored in the `RegistryStore`, the system can trigger alerts if scores degrade below the MINOR or MAJOR thresholds [src/soup_cli/commands/diagnose.py:10-16]().

Title: Diagnostic Report Generation Flow
```mermaid
sequenceDiagram
    participant CLI as soup diagnose
    participant Live as run_live_diagnose
    participant Probes as Probe Functions
    participant Rep as FailureReport

    CLI->>Live: Provide base/adapter paths
    Live->>Live: load_adapter_pair()
    loop For each Mode in FAILURE_MODES
        Live->>Probes: score_mode(generator)
        Probes-->>Live: FailureScore
    end
    Live->>Rep: compose_report(scores)
    Rep-->>CLI: FailureReport Object
    CLI->>CLI: _render_report() / _write_badge()
```
Sources: [src/soup_cli/commands/diagnose.py:56-79](), [src/soup_cli/utils/diagnose/live.py:194-205](), [src/soup_cli/utils/diagnose/runner.py:27-29]()

## Security and Containment
The diagnostic tool enforces strict path safety:
*   **CWD Containment**: All evidence files and output paths must reside within the Current Working Directory [src/soup_cli/commands/diagnose.py:90-90]().
*   **Symlink Rejection**: The system uses `O_NOFOLLOW` and `os.lstat` to prevent symlink attacks during report reading and badge writing [src/soup_cli/commands/diagnose.py:91-93](), [src/soup_cli/commands/diagnose.py:146-149]().
*   **Size Limits**: Evidence JSON files are capped at 16 MiB to prevent OOM attacks [src/soup_cli/commands/diagnose.py:47-47]().

Sources: [src/soup_cli/commands/diagnose.py:82-104](), [src/soup_cli/utils/paths.py:1-27]()

---

# Page: LLM-as-Judge and Online Evaluation

# LLM-as-Judge and Online Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/_eval_v0650.py](src/soup_cli/commands/_eval_v0650.py)
- [src/soup_cli/commands/advise.py](src/soup_cli/commands/advise.py)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/commands/tunability.py](src/soup_cli/commands/tunability.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/utils/advise.py](src/soup_cli/utils/advise.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [tests/test_bench.py](tests/test_bench.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_v07131.py](tests/test_v07131.py)

</details>



This section covers the technical implementation of automated evaluation using Large Language Models (LLMs) as evaluators. Soup utilizes the `JudgeEvaluator` to perform pointwise scoring, pairwise comparisons, and swap-debiasing. These capabilities are integrated into the `soup eval` command for custom tasks, the `soup advise` pre-flight engine for ROI estimation, and the `online_dpo` trainer for on-policy preference optimization.

## JudgeEvaluator Architecture

The `JudgeEvaluator` class [src/soup_cli/eval/judge.py:163-179]() is the central entity for LLM-based assessment. It abstracts different providers (OpenAI, Ollama, or custom servers) behind a unified interface that supports two primary evaluation modes:

1.  **Pointwise Scoring**: Evaluates a single response against a rubric, producing a `JudgeScore` [src/soup_cli/eval/judge.py:49-59]().
2.  **Pairwise Comparison**: Compares two responses (A and B) to determine a winner or a tie [src/soup_cli/eval/judge.py:20-23]().

### Pointwise Scoring and Rubrics
Pointwise evaluation relies on a `rubric` dictionary [src/soup_cli/eval/judge.py:25-44]() which defines criteria (e.g., helpfulness, accuracy, safety) and weights. The evaluator builds a structured prompt [src/soup_cli/eval/judge.py:151-178](), calls the judge LLM, and parses the resulting JSON to compute a `weighted_score` [src/soup_cli/eval/judge.py:218-232]().

### Pairwise Scoring and Swap-Debiasing
To mitigate positional bias (where a judge prefers the first response regardless of content), Soup implements **Swap-Debiasing** in the `pairwise_compare` function [src/soup_cli/eval/judge.py:257-295]().

**Data Flow: Swap-Debiasing Logic**
1.  **First Pass**: The judge compares (Response A, Response B).
2.  **Second Pass**: The judge compares (Response B, Response A).
3.  **Verdict**: A winner is declared only if the judge is consistent across both passes. If the judge picks the first response in both instances, or if one pass fails, the result is recorded as a tie (-1) [src/soup_cli/eval/judge.py:284-293]().

### Diagram: Evaluation Data Flow
This diagram illustrates how the `JudgeEvaluator` bridges natural language prompts to structured evaluation metrics.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["User Prompt"]
        RA["Response A"]
        RB["Response B"]
        RBC["Rubric (YAML/Dict)"]
    end

    subgraph "Code Entity Space (src/soup_cli/eval/judge.py)"
        JE["JudgeEvaluator"]
        PC["pairwise_compare()"]
        EP["_build_judge_prompt()"]
        PR["_parse_judge_response()"]
        JS["JudgeScore (Pointwise)"]
    end

    P --> EP
    RA --> EP
    RB --> EP
    RBC --> JE
    
    EP --> JE
    JE -- "LLM API Call" --> PR
    PR --> JS
    
    RA & RB & P --> PC
    PC -- "Swap-Debias Logic" --> PC
    PC --> WIN["Winner: 0, 1, or -1"]
```
Sources: [src/soup_cli/eval/judge.py:20-59](), [src/soup_cli/eval/judge.py:151-215](), [src/soup_cli/eval/judge.py:257-295]().

---

## Online Evaluation in Training (Online DPO)

The `OnlineDPOTrainerWrapper` [src/soup_cli/trainer/online_dpo.py:163-184]() uses the judge to close the loop during training. Unlike offline DPO, which uses static datasets, Online DPO generates completions on-policy and uses the judge to determine which is `chosen` and which is `rejected` in real-time.

### TRL Version Compatibility
Soup handles breaking changes in the `trl` library by providing adapters for the judge:
*   **trl < 1.0**: Uses `make_soup_pairwise_judge` [src/soup_cli/eval/judge.py:306-335]() to wrap the evaluator in a `BasePairwiseJudge` interface.
*   **trl >= 1.0**: Uses `make_judge_reward_func` [src/soup_cli/eval/judge.py:338-360]() to adapt the pointwise `evaluate` method into a reward function compatible with the new `OnlineDPOTrainer` [src/soup_cli/trainer/online_dpo.py:11-27]().

Sources: [src/soup_cli/trainer/online_dpo.py:1-27](), [src/soup_cli/eval/judge.py:306-360]().

---

## Pre-flight Decision Engine (`soup advise`)

The `soup advise` command [src/soup_cli/commands/advise.py:202-230]() provides a heuristic-based "pre-flight" check to determine the best optimization strategy (Prompt Engineering, RAG, SFT, DPO, or GRPO) before resources are committed to training.

### ROI Estimation and Probing
The engine computes a `DatasetProfile` [src/soup_cli/utils/advise.py:85-97]() and can optionally run a 100-step LoRA probe [src/soup_cli/utils/advise.py:76-78]() to measure the potential improvement (ROI).

| Component | Function | Role |
| :--- | :--- | :--- |
| **Task Classifier** | `classify_task` | Determines if the task is factual, reasoning, or style-based [src/soup_cli/utils/advise.py:15-18](). |
| **ROI Estimate** | `ROIEstimate` | Stores deltas for different paths (e.g., `sft_delta`) [src/soup_cli/utils/advise.py:99-113](). |
| **Verdict Engine** | `build_verdict` | Aggregates profile, ROI, and history to produce a `Verdict` [src/soup_cli/utils/advise.py:116-125](). |

### Diagram: Advise Decision Logic
This diagram maps the CLI command to the underlying utility functions that generate the training recommendation.

```mermaid
graph TD
    subgraph "CLI Layer"
        ADV["soup advise (advise_run)"]
    end

    subgraph "Logic Layer (src/soup_cli/utils/advise.py)"
        LAD["load_advise_dataset()"]
        CDP["compute_dataset_profile()"]
        CT["classify_task()"]
        BV["build_verdict()"]
        SPL["synth_probe_lora_delta()"]
    end

    subgraph "Data Entities"
        DP["DatasetProfile"]
        RE["ROIEstimate"]
        V["Verdict"]
    end

    ADV --> LAD
    LAD --> CDP
    CDP --> DP
    DP --> CT
    
    ADV -- "--probe" --> SPL
    SPL --> RE
    
    DP & RE --> BV
    BV --> V
    V --> ADV
```
Sources: [src/soup_cli/commands/advise.py:202-230](), [src/soup_cli/utils/advise.py:85-125](), [src/soup_cli/utils/advise.py:147-187]().

---

## Custom Evaluation and Arena Tasks

The `soup eval` command supports custom JSONL tasks and arena-style evaluations.

### Best-of-N Sampling
The `judge_pick_best` function [src/soup_cli/utils/best_of_n.py:77-87]() implements rejection sampling. It samples $N$ candidates from a model using `sample_candidates` [src/soup_cli/utils/best_of_n.py:37-74]() and uses a `PointwiseJudge` to select the winner. The resulting data is formatted as an SFT row with provenance metadata [src/soup_cli/utils/best_of_n.py:90-103]().

### Instruction Evolution
For synthetic data generation, Soup includes `evolve_instruction` [src/soup_cli/utils/evolve.py:72-83](), which uses an LLM to rewrite prompts into more complex versions ("depth") or create new in-domain prompts ("breadth") [src/soup_cli/utils/evolve.py:14-35](). The system automatically filters out "meta-prompt echoes" using `_is_valid` [src/soup_cli/utils/evolve.py:62-69]().

### Performance Benchmarking
The `soup bench` command [tests/test_bench.py:78-114]() measures inference performance, reporting:
*   **TPS (Avg)**: Tokens per second.
*   **VRAM**: Peak memory usage (on CUDA).
*   **Token Count**: Total generated tokens.

Sources: [src/soup_cli/utils/best_of_n.py:1-114](), [src/soup_cli/utils/evolve.py:1-121](), [tests/test_bench.py:78-114]().

---

# Page: Governance, Security, and Compliance

# Governance, Security, and Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)

</details>



Soup provides a multi-layered governance framework designed for high-stakes environments (e.g., healthcare, finance, and research). The system integrates model provenance, cryptographic signing, automated compliance reporting, and path-safety enforcement to ensure that every fine-tuned artifact is traceable, secure, and compliant with emerging regulations like the EU AI Act.

## Framework Architecture

The governance layer operates across the training and distribution lifecycle, capturing metadata at the point of creation and verifying it during deployment or merging.

### Governance Data Flow
```mermaid
graph TD
    subgraph "Training Phase"
        A["soup train"] -- "captures" --> B["RegistryStore (SQLite)"]
        B --> C["Lineage Hashing (Base/Config/Data)"]
        C --> D["soup bom emit"]
    end

    subgraph "Verification Phase"
        D --> E["CycloneDX / SPDX BOM"]
        F["soup adapters sign"] -- "Ed25519" --> G[".soup-signature.json"]
        G --> H["soup adapters verify"]
    end

    subgraph "Compliance & Audit"
        B -- "extract" --> I["EU AI Act Annex XI/XII"]
        J["Audit Log (JSONL)"] -- "redact" --> K["Secure Audit Trail"]
    end

    [soup_cli/utils/registry.py:10-50]()
    [soup_cli/utils/bom.py:70-90]()
    [soup_cli/utils/adapter_sign.py:35-50]()
```
Sources: [src/soup_cli/utils/registry.py:10-50](), [src/soup_cli/utils/bom.py:70-90](), [src/soup_cli/utils/adapter_sign.py:35-50]()

## Model Registry and Lineage Tracking
The `RegistryStore` acts as the single source of truth for all local model operations. It uses a SQLite backend to track model lineage by hashing the base model, the `soup.yaml` configuration, and the training dataset. This ensures that any given adapter can be traced back to its exact training conditions.

Key features include:
* **`RegistryStore`**: Manages the local database of training runs and artifacts.
* **`soup can`**: Packages models into immutable, portable containers with embedded metadata.
* **Data Flywheel (`soup loop`)**: Automates the iteration of DPO pipelines while maintaining strict versioning.

For details, see [Model Registry and Lineage Tracking](#8.1).

Sources: [src/soup_cli/utils/registry.py:1-100]()

## Bill of Materials, Attestation, and Compliance
Soup automates the generation of machine-readable compliance artifacts. The `soup bom emit` command generates industry-standard Bill of Materials (BOM) files, including the **CycloneDX 1.6 ML-BOM** extension and the **SPDX 2.3 AI Profile**.

| Feature | Implementation |
| :--- | :--- |
| **BOM Generation** | `build_cyclonedx_bom` and `build_spdx_bom` in [src/soup_cli/utils/bom.py:184-250]() |
| **Attestation** | `soup attest` generates in-toto SLSA-3 provenance statements. |
| **Signing** | `soup adapters sign` uses Ed25519 or Sigstore for cryptographic integrity. |
| **EU AI Act** | Automated rendering of Annex XI and XII technical documentation templates. |

For details, see [Bill of Materials, Attestation, and Compliance](#8.2).

Sources: [src/soup_cli/utils/bom.py:1-15](), [src/soup_cli/commands/bom.py:26-58](), [tests/test_v0590.py:4-12]()

## Security Model and Path Safety
The security model is built on the principle of local execution safety. Soup implements strict path containment via `enforce_under_cwd_and_no_symlink` to prevent directory traversal attacks and symlink races (TOCTOU).

### Security Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        P1["enforce_under_cwd_and_no_symlink"]
        P2["strict_safetensors=True"]
        P3["AuditLogWriter"]
        P4["LicenseCompatibilityMatrix"]
    end

    subgraph "Security Domain"
        D1["Path Safety / Jailbreak Prevention"]
        D2["Supply Chain Security"]
        D3["Regulatory Audit"]
        D4["Legal Compliance"]
    end

    P1 -- "enforces" --> D1
    P2 -- "prevents pickle" --> D2
    P3 -- "redacts secrets" --> D3
    P4 -- "blocks conflicts" --> D4

    [src/soup_cli/utils/paths.py:20-45]()
    [src/soup_cli/utils/license_matrix.py:20-40]()
```
Sources: [src/soup_cli/utils/paths.py:20-45](), [src/soup_cli/utils/license_matrix.py:20-40](), [tests/test_v0600_part_e.py:20-34]()

Additional security controls include:
* **Secret Redaction**: Automatic masking of API keys and tokens in audit logs.
* **License Matrix**: A `LicenseCompatibilityMatrix` that blocks the merging of adapters with conflicting licenses (e.g., GPL-3.0 vs. Apache-2.0) unless explicitly overridden.
* **ReDoS Hardening**: Hardened regular expressions in all data parsing utilities.

For details, see [Security Model and Path Safety](#8.3).

Sources: [tests/test_v0600_part_e.py:89-100](), [src/soup_cli/utils/bom.py:12-15](), [tests/test_v0590.py:7-9]()

---

# Page: Model Registry and Lineage Tracking

# Model Registry and Lineage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/shrink.py](src/soup_cli/commands/shrink.py)
- [src/soup_cli/registry/store.py](src/soup_cli/registry/store.py)
- [src/soup_cli/utils/live_eval.py](src/soup_cli/utils/live_eval.py)
- [src/soup_cli/utils/shrink.py](src/soup_cli/utils/shrink.py)
- [tests/test_runs.py](tests/test_runs.py)
- [tests/test_v07129.py](tests/test_v07129.py)

</details>



The Soup Model Registry is a local-first governance and artifact management system backed by a SQLite database. It provides a structured way to track model provenance, training lineage, and associated artifacts (adapters, datasets, evaluation reports) without requiring external MLOps platforms.

## Registry Architecture

The registry is centered around the `RegistryStore` class, which manages four primary relational tables to maintain data integrity and lineage.

### Data Schema
The registry utilizes the following SQLite schema to track entities:
*   `registry_entries`: The core entity representing a model version, identified by a unique `reg_YYYYMMDD_...` ID. It stores hashes for the configuration, data, and the entry itself to ensure immutability [src/soup_cli/registry/store.py:64-77]().
*   `registry_artifacts`: Tracks files associated with an entry, such as `adapter`, `gguf`, `dataset`, or `shrink_report`. It includes SHA256 hashes and file sizes [src/soup_cli/registry/store.py:79-87]().
*   `registry_lineage`: Defines relationships between entries (e.g., `forked_from`, `merged_from`, `promoted_from`) to build a directed graph of model evolution [src/soup_cli/registry/store.py:89-96]().
*   `registry_tags`: Simple string labels for filtering and categorization [src/soup_cli/registry/store.py:98-102]().

### Registry Entity Space Mapping
The following diagram maps the logical registry concepts to their implementation entities within `RegistryStore`.

**Registry Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Version"]
        B["Parent Model"]
        C["Weights/Files"]
        D["Labels"]
    end

    subgraph "Code Entity Space (RegistryStore)"
        A --> E["registry_entries table"]
        B --> F["registry_lineage table"]
        C --> G["registry_artifacts table"]
        D --> H["registry_tags table"]
    end

    E -- "entry_id" --> G
    E -- "child_id" --> F
    F -- "parent_id" --> E
    H -- "entry_id" --> E

    style E stroke-width:2px
    style G stroke-width:2px
```
Sources: [src/soup_cli/registry/store.py:64-110]()

## Lineage and Hashing

Soup enforces strict lineage tracking through a multi-factor hashing strategy. This ensures that any model registered can be traced back to its exact training conditions.

1.  **Config Hashing**: The `SoupConfig` (converted to JSON) is hashed to capture all hyperparameters, base model references, and task settings [src/soup_cli/registry/store.py:72]().
2.  **Data Hashing**: If a dataset is provided, its contents are hashed to detect data drift or changes in the training set [src/soup_cli/registry/store.py:73]().
3.  **Entry Hashing**: A composite hash of the config, data, and parent IDs is generated to identify the specific "point" in the lineage graph [src/soup_cli/registry/hashing.py:27]().

## Model Shrinking and Pruning

The `soup shrink` command implements depth-pruning based on "The Unreasonable Ineffectiveness of the Deeper Layers" (Gromov et al.). It identifies the least important layers using angular distance measurements and removes them to create a denser, faster model.

### Implementation Details
*   **Layer Importance**: The system ranks decoder layers by the angular distance of the residual stream across a contiguous block using a calibration set [src/soup_cli/commands/shrink.py:3-6]().
*   **Pruning**: The `prune_model_layers` function removes specific blocks and patches the model configuration (e.g., `num_hidden_layers`) [tests/test_v07129.py:167-174]().
*   **Distill-Heal**: Optionally, the pruned "student" model is healed by distilling knowledge from the original "teacher" model [src/soup_cli/utils/shrink.py:6-7]().
*   **Shrink Verdict**: A specialized `ShrinkVerdict` determines if the model should be shipped based on whether the perplexity regression stays within a defined `tolerance` (default 10%) [src/soup_cli/utils/shrink.py:89-95]().

**Shrink Data Flow**
```mermaid
sequenceDiagram
    participant CLI as "soup shrink"
    participant CAL as "compute_layer_importance"
    participant PRU as "prune_model_layers"
    participant VED as "decide_shrink"
    participant REG as "RegistryStore"

    CLI->>CAL: Calibration prompts
    CAL->>CLI: Importance scores (LayerImportance)
    CLI->>PRU: Target block (start, size)
    PRU->>CLI: Pruned model
    CLI->>VED: Original vs Final Perplexity
    VED->>CLI: ShrinkVerdict (SHIP/DON'T SHIP)
    CLI->>REG: add_artifact("shrink_report")
```
Sources: [src/soup_cli/commands/shrink.py:1-43](), [src/soup_cli/utils/shrink.py:38-116]()

## Data Flywheel (Soup Loop)

The "Data Flywheel" refers to the automated pipeline where models are trained, evaluated, and their outputs are used to generate preference data for further optimization (e.g., DPO).

### Components
*   **Artifact Packaging (`soup can`)**: Packages a model and its registry metadata into a portable container for deployment or sharing.
*   **Experiment Tracking**: The `ExperimentTracker` records every training run in a separate `experiments.db`, capturing loss curves, duration, and hardware utilization [tests/test_runs.py:39-45]().
*   **Cleanup**: The `soup runs clean` command allows reclaiming disk space by deleting optimizer states from non-essential checkpoints while preserving the best-performing weights [tests/test_runs.py:166-172]().

### Registry Artifact Kinds
The registry supports a wide array of artifact types to maintain the full lifecycle of the flywheel:
| Kind | Description |
| :--- | :--- |
| `adapter` | PEFT LoRA adapter weights |
| `merged` | Fused model weights |
| `dataset` | Training or evaluation JSONL files |
| `eval_results` | Metrics from `soup eval` |
| `shrink_report` | Perplexity and layer importance data from `soup shrink` |
| `steering_vector` | Activation steering vectors (CAA/RepE) |

Sources: [src/soup_cli/registry/store.py:39-56](), [tests/test_runs.py:60-75]()

---

# Page: Bill of Materials, Attestation, and Compliance

# Bill of Materials, Attestation, and Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/commands/export.py](src/soup_cli/commands/export.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [tests/test_issue144_gguf_export.py](tests/test_issue144_gguf_export.py)
- [tests/test_part_f_hardening.py](tests/test_part_f_hardening.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)
- [tests/test_v07135.py](tests/test_v07135.py)

</details>



The Soup governance framework provides automated mechanisms for model provenance, supply-chain security, and regulatory compliance. This subsystem enables the generation of machine-readable Bill of Materials (BOM), cryptographic attestation of fine-tuned adapters, and automated reporting for compliance frameworks such as the EU AI Act, HIPAA, and SOC2.

## Bill of Materials (BOM) Generation

The `soup bom emit` command generates structured manifests describing the lineage and composition of a model. Soup supports two primary standards for AI transparency:

1.  **CycloneDX 1.6 with ML-BOM Extension**: A specialized profile for machine learning models that defines the root component as `machine-learning-model` [src/soup_cli/utils/bom.py:7-8]().
2.  **SPDX 2.3 with AI Profile**: Uses the `AI-MODEL` package purpose to describe model artifacts and their training dependencies [src/soup_cli/utils/bom.py:9-10]().

### Data Flow and Validation
BOM generation relies on the `BomEntry` frozen dataclass, which encapsulates all metadata required for the manifest [src/soup_cli/utils/bom.py:69-89]().

| Field | Validation Rule | Source |
| :--- | :--- | :--- |
| `name` | Max 256 chars, no null bytes | CLI `--name` |
| `base_sha` | Exactly 64 hex chars (SHA-256) | CLI `--base-sha` |
| `config_sha` | Exactly 64 hex chars (SHA-256) | CLI `--config-sha` |
| `energy_kwh` | Finite, non-negative float | `EnergyMeasurement` |

**Sources:** [src/soup_cli/utils/bom.py:39-67](), [src/soup_cli/utils/bom.py:97-130]()

### Energy and CO2 Integration
Soup captures environmental impact data via the `EnergyMeasurement` class, which can be attached to a BOM using `attach_energy` [src/soup_cli/utils/bom.py:132-145](). This data is rendered as custom properties in CycloneDX (`soup:energy_kwh`) and as `OTHER` annotations in SPDX [src/soup_cli/utils/bom.py:148-182]().

**Sources:** [src/soup_cli/commands/bom.py:68-92](), [src/soup_cli/utils/bom.py:132-145]()

## Attestation and Signing

Soup implements a cryptographic signing layer for adapters to prevent tampering and ensure provenance. This is managed via the `soup adapters sign` and `soup adapters verify` commands.

### Adapter Manifest and Merkle Root
Before signing, Soup computes an `AdapterManifest` which includes a deterministic Merkle root of all files in the adapter directory (e.g., `adapter_model.safetensors`, `adapter_config.json`) [tests/test_v0600_part_b.py:36-47]().

### Signing Backends
*   **Ed25519**: A live signing backend requiring a private key provided via the `SOUP_SIGNING_KEY` environment variable [tests/test_v0600_part_b.py:145-155]().
*   **Unsigned**: A "no-op" backend that generates a manifest and `.soup-signature.json` without cryptographic guarantees, primarily for internal lineage tracking [tests/test_v0600_part_b.py:121-134]().
*   **Sigstore**: A deferred implementation for keyless signing via OIDC [tests/test_v0600_part_b.py:135-143]().

### Verification Logic
The `verify_adapter` function checks the local file hashes against the signed Merkle root stored in `.soup-signature.json` [tests/test_v0600_part_b.py:175-183]().

**Sources:** [tests/test_v0600_part_b.py:1-183]()

## Compliance and Reporting

### EU AI Act Documentation
Soup automates the generation of technical documentation required by **Annex XI** (Technical Documentation) and **Annex XII** (Documentation for Transparency) of the EU AI Act [tests/test_v0590.py:4-11](). This includes:
*   FLOPs and energy consumption capture during training.
*   Automated rendering of model cards from registry entries using `soup card` [tests/test_v07135.py:5-6]().
*   Lineage tracking to identify the base model and data sources [tests/test_v07135.py:93-117]().

### Compliance Templates
The `soup init --template <name>` command provides pre-configured YAML templates for specific regulatory frameworks:
*   `hipaa`: Focuses on audit logging and data privacy.
*   `soc2`: Emphasizes process controls and provenance.
*   `eu-ai-act`: Includes requirements for BOM and energy reporting.
*   `sr-11-7`: Model risk management for financial institutions.

**Sources:** [tests/test_v07135.py:24-60](), [tests/test_v07135.py:78-88]()

## Implementation Architecture

### Governance Logic Flow
The following diagram illustrates how a training run transitions from raw configuration to a compliant, attested artifact.

**Training to Attestation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["soup.yaml (HIPAA Template)"]
        AuditLog["Audit Log (JSONL)"]
    end

    subgraph "Code Entity Space"
        Registry["RegistryStore (SQLite)"]
        BomEmitter["build_cyclonedx_bom()"]
        Signer["sign_adapter(backend='ed25519')"]
        Paths["enforce_under_cwd_and_no_symlink()"]
    end

    UserConfig -->|soup train| Registry
    Registry -->|entry_id| BomEmitter
    Registry -->|adapter_path| Signer
    Signer -->|validate path| Paths
    BomEmitter -->|write| CDX["model.cdx.json"]
    Signer -->|write| Sig[".soup-signature.json"]
    Registry -.->|append| AuditLog
```
**Sources:** [src/soup_cli/utils/bom.py:184-185](), [src/soup_cli/registry/store.py:95-97](), [tests/test_v0600_part_b.py:124-126](), [src/soup_cli/utils/paths.py:16-16]()

### Security Hardening: TOCTOU and Path Safety
All governance commands enforce strict path safety to prevent symlink attacks and directory traversal. The `enforce_under_cwd_and_no_symlink` utility is used at every IO boundary [src/soup_cli/commands/bom.py:71-74]().

**Path Safety and Isolation Logic**
```mermaid
graph TD
    subgraph "Validation Layer"
        SafePath["enforce_under_cwd_and_no_symlink()"]
        LStat["os.lstat() + S_ISLNK rejection"]
    end

    subgraph "Governance Operations"
        BOM["soup bom emit"]
        Attest["soup attest"]
        Prune["prune_checkpoints()"]
    end

    BOM --> SafePath
    Attest --> SafePath
    Prune --> LStat
    SafePath -->|Success| IO["File System Read/Write"]
    LStat -->|Symlink Detected| Abort["ValueError / Abort"]
```
**Sources:** [src/soup_cli/utils/paths.py:16-16](), [src/soup_cli/utils/bom.py:12-14](), [tests/test_part_f_hardening.py:23-52]()

### License Compatibility Matrix
During `soup adapters merge`, the `LicenseCompatibilityMatrix` enforces strict rules on combining different licenses [tests/test_v0600_part_e.py:22-28]().

| License A | License B | Result | Reason |
| :--- | :--- | :--- | :--- |
| `apache-2.0` | `mit` | **OK** | Permissive pair |
| `apache-2.0` | `gpl-3.0` | **CONFLICT** | Strong copyleft restriction |
| `apache-2.0` | `llama-3` | **CONFLICT** | Acceptable-use restrictions |
| `apache-2.0` | `cc-by-nc-4.0`| **CONFLICT** | Non-commercial restriction |

Operators can bypass these blocks using `--license-override <reason>`, which is recorded in the audit trail [tests/test_v0600_part_e.py:161-185]().

**Sources:** [tests/test_v0600_part_e.py:76-159]()

---

# Page: Security Model and Path Safety

# Security Model and Path Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/commands/draft.py](src/soup_cli/commands/draft.py)
- [src/soup_cli/commands/mcp.py](src/soup_cli/commands/mcp.py)
- [src/soup_cli/mcp_server/__init__.py](src/soup_cli/mcp_server/__init__.py)
- [src/soup_cli/mcp_server/registry.py](src/soup_cli/mcp_server/registry.py)
- [src/soup_cli/mcp_server/server.py](src/soup_cli/mcp_server/server.py)
- [src/soup_cli/utils/adapter_fuse.py](src/soup_cli/utils/adapter_fuse.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [src/soup_cli/utils/draft.py](src/soup_cli/utils/draft.py)
- [src/soup_cli/utils/paths.py](src/soup_cli/utils/paths.py)
- [src/soup_cli/utils/spec_pairing.py](src/soup_cli/utils/spec_pairing.py)
- [src/soup_cli/utils/strict_safetensors.py](src/soup_cli/utils/strict_safetensors.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)
- [tests/test_v07128.py](tests/test_v07128.py)
- [tests/test_v07133.py](tests/test_v07133.py)

</details>



The Soup CLI security model is designed for **local-first execution**, where the primary threat surface is the ingestion of untrusted model weights, datasets, or tool arguments via the Model Context Protocol (MCP). The system implements a "Defense in Depth" strategy focusing on filesystem containment, pickle prevention, and input sanitization.

## Path Safety and CWD Containment

To prevent path traversal attacks, Soup enforces strict directory boundaries for all file operations. The core mechanism is `enforce_under_cwd_and_no_symlink`, which ensures that any user-provided path resolves within the current working directory (CWD) and is not a symlink or Windows reparse point.

### Implementation Details
*   **Containment Check**: The system resolves the absolute path and verifies it starts with the CWD path [src/soup_cli/utils/paths.py:22-23]().
*   **Symlink Rejection**: Symlinks are rejected to prevent TOCTOU (Time-of-Check Time-of-Use) attacks where a file is swapped for a link to a sensitive system file (e.g., `/etc/passwd`) after the initial check [src/soup_cli/mcp_server/registry.py:85-91]().
*   **Atomic Operations**: For destructive operations like model merging, the system uses a sibling staging directory (prefixed with `.fuse_`) and performs an atomic `os.replace` only after re-validating the target path [src/soup_cli/utils/adapter_fuse.py:90-111]().

### Path Safety Data Flow
The following diagram illustrates how a path argument from an MCP client is validated before being used by the system.

**Path Validation Logic**
```mermaid
graph TD
    subgraph "MCP Client Space"
        A["MCP Tool Call"] -- "path: '../../secret.json'" --> B["MCP Server"]
    end

    subgraph "Security Guard Space"
        B --> C["_read_json_under_cwd"]
        C --> D["enforce_under_cwd_and_no_symlink"]
        D -- "Check os.path.realpath" --> E{"Is Under CWD?"}
        E -- "No" --> F["McpToolError (Path-free)"]
        E -- "Yes" --> G{"Is Symlink?"}
        G -- "Yes" --> F
        G -- "No" --> H["os.open(O_NOFOLLOW)"]
    end

    subgraph "Code Entity Space"
        H --> I["json.loads"]
        I --> J["_sanitize"]
        J --> K["Handler Result"]
    end
```
Sources: [src/soup_cli/mcp_server/registry.py:84-120](), [src/soup_cli/utils/paths.py:22-23]()

## Weight Safety: Pickle Prevention

Soup enforces the use of `safetensors` to prevent arbitrary code execution during model loading. Standard PyTorch `.bin` or `.pt` files use `pickle`, which is inherently unsafe when loading weights from untrusted sources.

### Strict Safetensors Enforcement
*   **Top-Level Scanning**: The `assert_safe_top_level_weights` function scans the model directory specifically for the files that PEFT or Transformers would attempt to load [src/soup_cli/utils/adapter_fuse.py:65-73]().
*   **Exclusion Logic**: The scanner is intelligent enough to ignore internal HF Trainer pickles (like `optimizer.pt` or `training_args.bin`) that are not loaded during inference/merging, preventing false positives during local development [tests/test_v07133.py:141-171]().
*   **Validation Site**: Checks occur immediately before `PeftModel.from_pretrained` is called [src/soup_cli/utils/adapter_fuse.py:75-81]().

Sources: [src/soup_cli/utils/adapter_fuse.py:65-73](), [tests/test_v07133.py:126-140]()

## MCP Security and Input Sanitization

The MCP server [src/soup_cli/mcp_server/server.py:25-34]() acts as a gateway between an LLM agent and the local filesystem. It implements several hardening layers:

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **C0 Strip** | `_CONTROL_STRIP_TABLE` | Removes ESC/OSC sequences to prevent terminal injection [src/soup_cli/mcp_server/registry.py:34-40](). |
| **Recursive Sanitization** | `_sanitize` | Recursively cleans all strings in tool outputs [src/soup_cli/mcp_server/registry.py:69-81](). |
| **Size Capping** | `_MAX_JSON_BYTES` | Limits tool arguments to 16MB to prevent memory exhaustion [src/soup_cli/mcp_server/registry.py:28-32](). |
| **Error Masking** | `McpToolError` | Ensures exception messages do not leak local paths to the LLM [src/soup_cli/mcp_server/registry.py:43-49](). |
| **Stdout Redirection** | `redirect_stdout(sys.stderr)` | Prevents internal logs from corrupting the JSON-RPC channel [src/soup_cli/mcp_server/server.py:60-62](). |

Sources: [src/soup_cli/mcp_server/registry.py:28-108](), [src/soup_cli/mcp_server/server.py:48-70]()

## License Compatibility Matrix

During adapter merging (`soup adapters merge` or `soup draft distill`), the system validates that the licenses of the base model and adapters are compatible.

### Conflict Detection
The `LICENSE_MATRIX` defines prohibited combinations, such as:
*   **Strong Copyleft (GPL) + Permissive (Apache)**: Refused to prevent license contamination [tests/test_v0600_part_e.py:89-99]().
*   **Non-Commercial (NC) + Permissive**: Refused because the resulting model's commercial status would be ambiguous [tests/test_v0600_part_e.py:102-108]().
*   **Restricted (Llama-3) + Permissive**: Refused due to Llama's specific acceptable-use policies [tests/test_v0600_part_e.py:135-144]().

### Overrides and Attestation
Operators can bypass the matrix using `--license-override <reason>`. This requires a detailed justification (min 3 characters, max 4KB) which is recorded in the audit logs and the Bill of Materials (BOM) for compliance tracking [tests/test_v0600_part_e.py:161-186]().

Sources: [tests/test_v0600_part_e.py:20-158](), [src/soup_cli/utils/bom.py:131-151]()

## Audit Logging and Secret Redaction

Governance features in Soup include automated audit logging for training and model modification events.

**Audit and BOM Generation Flow**
```mermaid
graph LR
    subgraph "Training Engine"
        T["soup train"] --> R["RegistryStore"]
        T --> AL["Audit Log (JSONL)"]
    end

    subgraph "Governance Utils"
        AL --> Red["Redactor"]
        Red --> Disk["audit.jsonl"]
        R --> BOM["soup bom emit"]
        BOM --> CDX["CycloneDX 1.6"]
    end

    subgraph "Security Entities"
        Red -- "Strip API Keys" --> Disk
        BOM -- "Hash artifacts" --> CDX
    end
```
Sources: [tests/test_v0590.py:7-12](), [src/soup_cli/utils/bom.py:33-43]()

*   **Redaction**: The audit logger automatically redacts sensitive patterns (e.g., `HF_TOKEN`, `WANDB_API_KEY`) before appending to the JSONL log [tests/test_v0590.py:7-12]().
*   **Immutability**: Governance entities like `BomEntry` and `FailureScore` are implemented as frozen dataclasses to prevent in-memory tampering during report generation [tests/test_v0590.py:46-64](), [tests/test_v0560.py:110-115]().

---

# Page: Autopilot, Recipes, and Model Shrinking

# Autopilot, Recipes, and Model Shrinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backends-and-ops.md](docs/backends-and-ops.md)
- [src/soup_cli/commands/shrink.py](src/soup_cli/commands/shrink.py)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/registry/store.py](src/soup_cli/registry/store.py)
- [src/soup_cli/trainer/mlx_routing.py](src/soup_cli/trainer/mlx_routing.py)
- [src/soup_cli/trainer/mlx_sft.py](src/soup_cli/trainer/mlx_sft.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/utils/live_eval.py](src/soup_cli/utils/live_eval.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [src/soup_cli/utils/shrink.py](src/soup_cli/utils/shrink.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_mlx_dispatch.py](tests/test_mlx_dispatch.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_review_fixes_v07133.py](tests/test_review_fixes_v07133.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07129.py](tests/test_v07129.py)
- [tests/test_v07130.py](tests/test_v07130.py)

</details>



This section covers the high-level automation and optimization features of Soup. These tools are designed to lower the barrier to entry for fine-tuning through zero-config automation (**Autopilot**), provide a library of battle-tested starting points (**Recipe Catalog**), and reduce the footprint of trained models through surgical layer removal (**Model Shrinking**).

## Autopilot and Recipe Catalog

Autopilot is Soup's zero-config decision engine. It analyzes the available hardware (VRAM, compute capability), the target base model, and the provided dataset to automatically generate an optimized `soup.yaml` configuration [docs/backends-and-ops.md:53-56](). It selects appropriate quantization levels (e.g., 4-bit), LoRA ranks, and batch sizes to ensure the training job fits the user's specific GPU budget [docs/backends-and-ops.md:66-67]().

The **Recipe Catalog** complements this by providing 142+ predefined configurations for popular models like Llama 3.1, Qwen 2.5, and DeepSeek [src/soup_cli/recipes/catalog.py:51-54](). These recipes serve as templates that can be searched, viewed, and initialized via the CLI to jumpstart new projects.

*   **Autopilot Goals**: Supports specialized tuning goals including `chat`, `code`, `reasoning`, `instruct`, and `vision` [docs/backends-and-ops.md:63-64]().
*   **Recipe Management**: Users can search for recipes by task or model size and instantly write them to a local file using `soup recipes use <name>` [tests/test_recipes.py:139-146]().

For details on hardware analysis and the full catalog, see [Autopilot and Recipe Catalog](#9.1).

### Autopilot & Recipe Logic Flow
```mermaid
graph TD
    User["User Input (Goal/Data/Model)"] --> AP["Autopilot Engine"]
    AP --> HW["Hardware Analysis (VRAM/Compute)"]
    AP --> RC["Recipe Catalog Lookup"]
    RC --> Match["Match Model/Task Template"]
    HW --> Scale["Scale Batch/Quantization"]
    Match & Scale --> FinalConfig["soup.yaml"]
    
    subgraph "Code Entities"
        AP_Code["soup_cli.commands.autopilot"]
        Catalog_Code["src/soup_cli/recipes/catalog.py"]
    end
```
**Sources:** [docs/backends-and-ops.md:53-73](), [src/soup_cli/recipes/catalog.py:1-54](), [tests/test_recipes.py:19-66]().

---

## Model Shrinking and Depth Pruning

The `soup shrink` command implements depth-pruning based on the "Unreasonable Ineffectiveness of the Deeper Layers" research (arXiv:2403.17887) [src/soup_cli/utils/shrink.py:1-6](). It identifies and removes contiguous blocks of decoder layers that contribute the least to the model's residual stream, effectively reducing parameter count with minimal impact on performance.

*   **Layer Importance**: Ranks layers using angular distance measurements over a calibration dataset [src/soup_cli/commands/shrink.py:3-6]().
*   **Distill-Heal**: After pruning, the system can optionally "heal" the model by distilling knowledge from the original teacher model into the pruned student [src/soup_cli/utils/shrink.py:85-87]().
*   **Shrink Verdict**: A specialized evaluation gate that compares pre- and post-shrink perplexity. It issues a `SHIP` verdict only if the regression stays within a defined `tolerance` (default 10%) [src/soup_cli/utils/shrink.py:89-94]().

For implementation details and pruning strategies, see [Model Shrinking and Depth Pruning](#9.2).

### Shrink Pipeline Architecture
```mermaid
graph LR
    Model["Base Model"] --> Calib["Calibration Set"]
    Calib --> Rank["compute_layer_importance"]
    Rank --> Prune["prune_model_layers"]
    Prune --> Heal["Distill-Heal (Subprocess)"]
    Heal --> Verdict["decide_shrink (Verdict)"]
    Verdict --> Output["Shrunk Model (SHIP/DON'T SHIP)"]

    subgraph "Code Components"
        RankFunc["src/soup_cli/utils/shrink.py:35"]
        PruneFunc["src/soup_cli/utils/shrink.py:37"]
        VerdictClass["ShrinkVerdict"]
    end
```
**Sources:** [src/soup_cli/commands/shrink.py:1-13](), [src/soup_cli/utils/shrink.py:40-116](), [tests/test_v07129.py:34-50]().

---

## Knowledge Editing

Soup provides surgical methods for updating model facts without full fine-tuning via `soup edit`. This subsystem utilizes advanced techniques like ROME (Rank-One Model Editing) and MEMIT to modify specific factual associations stored within the model's weights.

*   **Sequential Editing**: Managed by a `Sequential Edit Governor` which uses a SQLite backend to track the Frobenius norm of changes, ensuring that cumulative edits do not degrade the model's overall capabilities [Wiki Table of Contents: 9.3]().
*   **Activation Steering**: The `soup steer` interface allows for runtime behavior adjustments by applying steering vectors to the model's activations, providing a non-destructive way to influence model output [Wiki Table of Contents: 9.3]().

For details on factual editing and steering, see [Knowledge Editing](#9.3).

**Sources:** [Wiki Table of Contents: 9.3]().

---

# Page: Autopilot and Recipe Catalog

# Autopilot and Recipe Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backends-and-ops.md](docs/backends-and-ops.md)
- [docs/models.md](docs/models.md)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/trainer/mlx_routing.py](src/soup_cli/trainer/mlx_routing.py)
- [src/soup_cli/trainer/mlx_sft.py](src/soup_cli/trainer/mlx_sft.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_mlx_dispatch.py](tests/test_mlx_dispatch.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_requires_python_bound.py](tests/test_requires_python_bound.py)
- [tests/test_review_fixes_v07133.py](tests/test_review_fixes_v07133.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07130.py](tests/test_v07130.py)
- [tests/test_v07300.py](tests/test_v07300.py)

</details>



The Soup CLI provides a robust zero-config engine and a curated catalog of 142 predefined configurations to streamline the fine-tuning process. The **Autopilot** engine automates hardware-aware decision-making, while the **Recipe Catalog** offers verified starting points for popular model families, ranging from 1B to 397B parameters.

## Autopilot Zero-Config Engine

Autopilot is designed to eliminate manual YAML configuration by analyzing the available hardware, the target dataset, and the user's optimization goal. It generates a valid `soup.yaml` tailored to the specific constraints of the environment [docs/backends-and-ops.md:53-56]().

### Decision Logic and Goals
Autopilot accepts a `--goal` parameter which influences the selection of hyperparameters, tasks, and templates. Supported goals include `chat`, `code`, `reasoning`, `instruct`, and `vision` [docs/backends-and-ops.md:63-64]().

Key capabilities include:
*   **Hardware Analysis**: Automatically detects GPU VRAM and estimates optimal batch sizes [docs/models.md:64-64]().
*   **Quantization Selection**: Chooses between `4bit`, `8bit`, or full precision based on the `--gpu-budget` [docs/backends-and-ops.md:66-68]().
*   **Hyperparameter Tuning**: Automatically sets LoRA rank (`r`), learning rate (`lr`), and epochs [docs/backends-and-ops.md:53-56]().

### Autopilot Flow and Entity Mapping
The following diagram illustrates how the `autopilot` command interacts with system entities to generate a configuration.

**Autopilot Execution Flow**
```mermaid
graph TD
    User["User CLI Input"] -- "soup autopilot --model --data --goal" --> AP["Autopilot Engine"]
    AP -- "Check VRAM" --> HW["Hardware Analysis"]
    AP -- "Scan data/format" --> Data["Data Engineering"]
    AP -- "Select Recipe Template" --> RC["Recipe Catalog"]
    
    RC -- "Base YAML" --> Merge["Config Merger"]
    HW -- "Batch Size / Quant" --> Merge
    Data -- "Max Length / Format" --> Merge
    
    Merge -- "Write" --> YAML["soup.yaml"]
    
    subgraph "Code Entities"
        AP["soup autopilot command"]
        RC["src/soup_cli/recipes/catalog.py"]
        HW["soup doctor / hardware-fit"]
    end
```
Sources: [docs/backends-and-ops.md:53-71](), [docs/models.md:64-64]().

## Recipe Catalog

The Recipe Catalog contains 142 predefined `RecipeMeta` objects [src/soup_cli/recipes/catalog.py:51-54](). Each recipe is a frozen dataclass containing metadata and a verified YAML configuration string [src/soup_cli/recipes/catalog.py:7-17]().

### Recipe Structure
Every recipe includes:
*   **Model ID**: The HuggingFace Hub repository string (e.g., `meta-llama/Llama-3.1-8B-Instruct`) [src/soup_cli/recipes/catalog.py:56-56]().
*   **Task**: The training paradigm, such as `sft`, `dpo`, `grpo`, or `kto` [src/soup_cli/recipes/catalog.py:57-57]().
*   **Size**: A human-readable size tag (e.g., `8B`, `70B`, `397B`) [src/soup_cli/recipes/catalog.py:58-58]().
*   **Tags**: Metadata for filtering, including architecture and backend compatibility (e.g., `mlx`, `moe`, `llama`) [src/soup_cli/recipes/catalog.py:59-59]().

### Supported Model Families
The catalog covers major open-weight releases through mid-2026, including:
| Family | Models | Notable Features |
| :--- | :--- | :--- |
| **Llama 3.x/4** | 1B to 70B | Standard SFT, DPO, and Vision recipes [docs/models.md:15-17]() |
| **Qwen 3.5/3.6** | 0.8B to 397B | MoE support with `moe_lora: true` [tests/test_v07124.py:73-85]() |
| **DeepSeek V4** | Flash, Pro | GRPO reasoning templates [tests/test_v07124.py:35-37]() |
| **Apple Silicon** | Various | Specialized `backend: mlx` recipes [docs/backends-and-ops.md:102-102]() |

Sources: [src/soup_cli/recipes/catalog.py:54-303](), [tests/test_v07124.py:22-47](), [docs/models.md:13-33]().

## Recipe Management CLI

Users interact with the catalog via the `soup recipes` command group.

### Commands and Functions
*   **Search**: `soup recipes search <query>` filters recipes by keyword, task, or size. Implemented via `search_recipes()` [src/soup_cli/recipes/catalog.py:29-47]().
*   **List**: `soup recipes list` displays all available recipes. Implemented via `list_recipes()` [src/soup_cli/recipes/catalog.py:19-21]().
*   **Show**: `soup recipes show <name>` prints the raw YAML content of a recipe to the console [tests/test_recipes.py:128-133]().
*   **Use**: `soup recipes use <name>` generates a `soup.yaml` in the current directory, prompting for confirmation if the file exists [tests/test_recipes.py:139-172]().

### Data Flow: Catalog to Configuration
The following diagram traces how a recipe name is resolved into a functional `SoupConfig` object.

**Recipe Resolution Path**
```mermaid
graph LR
    CLI["soup recipes use"] -- "name" --> GET["get_recipe(name)"]
    GET -- "RecipeMeta" --> PARSE["yaml.safe_load()"]
    PARSE -- "dict" --> SCHEMA["load_config_from_string()"]
    SCHEMA -- "SoupConfig" --> DISPATCH["resolve_trainer()"]
    
    subgraph "Logic Registry"
        GET
        SCHEMA
    end
    
    subgraph "Validation"
        SCHEMA -- "rejects bad tasks" --> ERR["ValueError"]
    end
```
Sources: [src/soup_cli/recipes/catalog.py:24-27](), [tests/test_recipes.py:74-85](), [src/soup_cli/trainer/mlx_routing.py:54-65]().

## Implementation Details

### PRM-Guided GRPO Recipes
Recipes for reasoning tasks (`grpo`) utilize process-supervision signals. The configuration includes `prm_reward` paths and `prm_aggregate` modes (`min`, `prod`, `last`) [src/soup_cli/utils/prm_reward.py:48-49](). These are validated against the `TrainingConfig` schema to ensure they are only used with the `grpo` task and `transformers` backend [tests/test_v07130.py:133-150]().

### MLX Backend Routing
For Apple Silicon users, recipes specifying `backend: mlx` are routed through `MLX_TRAINER_REGISTRY` [src/soup_cli/trainer/mlx_routing.py:39-42](). This registry uses lazy imports to prevent loading heavy MLX dependencies on non-macOS systems [src/soup_cli/trainer/mlx_routing.py:14-27]().

### Mixture-of-Experts (MoE) Logic
MoE-based recipes (e.g., Qwen 3.5 397B) automatically include specific training flags:
*   `moe_lora: true` to enable adapter application to MoE layers [tests/test_v07124.py:149-153]().
*   `moe_aux_loss_coeff: 0.01` to stabilize expert balancing during training [tests/test_v07124.py:155-162]().

Sources: [src/soup_cli/utils/prm_reward.py:1-35](), [src/soup_cli/trainer/mlx_routing.py:1-66](), [tests/test_v07124.py:149-162]().

---

# Page: Model Shrinking and Depth Pruning

# Model Shrinking and Depth Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/draft.py](src/soup_cli/commands/draft.py)
- [src/soup_cli/commands/shrink.py](src/soup_cli/commands/shrink.py)
- [src/soup_cli/registry/store.py](src/soup_cli/registry/store.py)
- [src/soup_cli/utils/adapter_fuse.py](src/soup_cli/utils/adapter_fuse.py)
- [src/soup_cli/utils/draft.py](src/soup_cli/utils/draft.py)
- [src/soup_cli/utils/live_eval.py](src/soup_cli/utils/live_eval.py)
- [src/soup_cli/utils/paths.py](src/soup_cli/utils/paths.py)
- [src/soup_cli/utils/shrink.py](src/soup_cli/utils/shrink.py)
- [src/soup_cli/utils/spec_pairing.py](src/soup_cli/utils/spec_pairing.py)
- [src/soup_cli/utils/strict_safetensors.py](src/soup_cli/utils/strict_safetensors.py)
- [tests/test_v07129.py](tests/test_v07129.py)
- [tests/test_v07133.py](tests/test_v07133.py)

</details>



The `soup shrink` command implements model depth-pruning based on the research "The Unreasonable Ineffectiveness of the Deeper Layers" (Gromov et al., 2024). It identifies and removes contiguous blocks of decoder layers that contribute the least to the model's residual stream, followed by an optional "distill-heal" phase to recover performance [src/soup_cli/utils/shrink.py:1-7]().

## Overview and Data Flow

The shrinking process consists of three main stages:
1.  **Layer Importance Scoring**: Ranking decoder blocks by the angular distance of their residual streams over a calibration dataset [src/soup_cli/utils/shrink.py:41-47]().
2.  **Pruning**: In-place removal of the least important block and updating the model configuration [src/soup_cli/utils/shrink.py:167-174]().
3.  **Healing (Optional)**: A subprocess-driven distillation where the original model acts as a teacher to the pruned student [src/soup_cli/commands/shrink.py:3-6]().

### System Architecture: Code Entity Space

The following diagram maps the logical components of the shrinking pipeline to their specific implementation entities in the codebase.

```mermaid
graph TD
    subgraph "CLI Orchestration (commands/shrink.py)"
        CLI["soup_shrink()"]
        LOAD_CALIB["_load_calib()"]
        SUB_HEAL["_run_distill_heal_subprocess()"]
    end

    subgraph "Logic & Math (utils/shrink.py)"
        IMP_COMP["compute_layer_importance()"]
        BLOCK_SEL["select_drop_block()"]
        PRUNE["prune_model_layers()"]
        VERDICT["decide_shrink()"]
    end

    subgraph "Hardware & Weights (utils/adapter_fuse.py)"
        FUSE["fuse_adapter_into()"]
        CUDA["release_cuda()"]
    end

    CLI --> LOAD_CALIB
    CLI --> IMP_COMP
    IMP_COMP --> BLOCK_SEL
    BLOCK_SEL --> PRUNE
    PRUNE --> SUB_HEAL
    SUB_HEAL --> FUSE
    FUSE --> VERDICT
```
**Sources:** [src/soup_cli/commands/shrink.py:15-43](), [src/soup_cli/utils/shrink.py:8-15](), [src/soup_cli/utils/adapter_fuse.py:1-13]()

## Layer Importance Scoring

Importance is calculated using **Angular Distance**. The system records the hidden states before and after a block of layers and computes the mean per-token angular distance [src/soup_cli/utils/shrink.py:41-47]().

*   **Calibration**: A JSONL file (capped at 64 MiB or 10,000 rows) provides the prompts [src/soup_cli/commands/shrink.py:48-49]().
*   **Safety Guard**: The architecture allowlist (`SUPPORTED_SHRINK_ARCHS`) ensures the model exposes `model.layers` and `config.num_hidden_layers`. Currently supports Llama, Qwen, and SmolLM families [src/soup_cli/utils/shrink.py:144-149]().
*   **Protection**: The first and last layers of the model are protected and cannot be pruned to maintain embedding/LM-head stability [src/soup_cli/utils/shrink.py:175-188]().

**Sources:** [src/soup_cli/utils/shrink.py:41-47](), [src/soup_cli/utils/shrink.py:144-188](), [src/soup_cli/commands/shrink.py:48-49]()

## Pruning and In-Place Removal

Once the least important block is identified by `select_drop_block`, the model is modified in-place.

| Function | Role |
| :--- | :--- |
| `prune_model_layers` | Removes `torch.nn.ModuleList` entries and decrements `config.num_hidden_layers` [src/soup_cli/utils/shrink.py:167-174](). |
| `_count_params` | Calculates parameters saved for the final report [src/soup_cli/commands/shrink.py:140-141](). |
| `fuse_adapter_into` | Merges the LoRA adapter produced during healing back into the dense model [src/soup_cli/utils/adapter_fuse.py:120-128](). |

**Sources:** [src/soup_cli/utils/shrink.py:167-174](), [src/soup_cli/commands/shrink.py:140-141](), [src/soup_cli/utils/adapter_fuse.py:120-128]()

## The Distill-Heal Subprocess

If `--heal` is specified, Soup launches a training subprocess. This is managed by `_run_distill_heal_subprocess` to isolate the high VRAM requirements of having both teacher (original) and student (pruned) models resident in memory [src/soup_cli/commands/shrink.py:3-6]().

1.  **Subprocess Isolation**: Prevents VRAM fragmentation in the main process.
2.  **Adapter Fusion**: The healing phase produces a LoRA adapter. This adapter is merged into the pruned model using `merge_adapter_to_dense`, which employs a temp-dir swap to ensure atomic, cross-platform safe writes [src/soup_cli/utils/adapter_fuse.py:39-55]().
3.  **Security**: The fusion process uses `assert_safe_top_level_weights` to reject pickle-based weights in the adapter directory before unpickling [src/soup_cli/utils/adapter_fuse.py:65-73]().

**Sources:** [src/soup_cli/commands/shrink.py:3-6](), [src/soup_cli/utils/adapter_fuse.py:39-73]()

## ShrinkVerdict (SHIP/DON'T SHIP)

The final step is a perplexity-based validation. Unlike `soup ship`, which expects no regression, `soup shrink` allows for a user-defined `tolerance` (default 10%) [src/soup_cli/utils/shrink.py:30-34]().

```mermaid
sequenceDiagram
    participant CLI as soup shrink
    participant PPL as _perplexity()
    participant DV as decide_shrink()
    
    CLI->>PPL: Measure Original Model PPL
    CLI->>CLI: Prune & Heal
    CLI->>PPL: Measure Final Model PPL
    PPL->>DV: Send (ppl_original, ppl_final)
    Note over DV: ratio = ppl_final / ppl_original
    DV-->>CLI: SHIP if (ratio - 1) <= tolerance
```

*   **Logic**: A `ShrinkVerdict` is issued. `DECISION_SHIP` is granted if the perplexity regression is within the tolerance [src/soup_cli/utils/shrink.py:89-104]().
*   **Data Structure**: The `ShrinkVerdict` frozen dataclass tracks layers before/after, parameters saved, and whether healing was applied [src/soup_cli/utils/shrink.py:50-62]().
*   **Registry**: The result is stored in the `RegistryStore` as a `shrink_report` artifact [src/soup_cli/registry/store.py:53-54]().

**Sources:** [src/soup_cli/utils/shrink.py:30-104](), [src/soup_cli/registry/store.py:53-54](), [src/soup_cli/commands/shrink.py:144-179]()

---

# Page: Knowledge Editing

# Knowledge Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/edit.py](src/soup_cli/commands/edit.py)
- [src/soup_cli/utils/edit_governor.py](src/soup_cli/utils/edit_governor.py)
- [src/soup_cli/utils/edit_kernels.py](src/soup_cli/utils/edit_kernels.py)
- [src/soup_cli/utils/knowledge_edit.py](src/soup_cli/utils/knowledge_edit.py)

</details>



The Knowledge Editing subsystem provides tools for surgical, factual updates to Large Language Models without the overhead of full fine-tuning. By utilizing Rank-One Model Editing (ROME), Mass-Editing Memory in a Transformer (MEMIT), and AlphaEdit, users can patch specific associations (e.g., "Paris is the capital of France" $\rightarrow$ "Lyon") in seconds. This subsystem also includes a **Sequential Edit Governor** to prevent model collapse from accumulated weight updates and an activation-steering interface.

## Core Editing Methods

Soup implements three primary weight-editing kernels targeted at the MLP down-projection layers of transformer models.

| Method | Code Entity | Description |
| :--- | :--- | :--- |
| **ROME** | `rome` | Rank-One Model Editing. A closed-form rank-1 update at a single MLP layer. Best for one-shot patches [src/soup_cli/utils/knowledge_edit.py:50-58](). |
| **MEMIT** | `memit` | Distributes the optimized residual across a band of layers (default band size: 3) for higher capacity [src/soup_cli/utils/edit_kernels.py:12-13, 37](). |
| **AlphaEdit** | `alphaedit` | A ROME variant that projects the update orthogonal to the top left-singular direction of the weight matrix, reducing interference with dominant features [src/soup_cli/utils/edit_kernels.py:14-17](). |

### Model Support
The editing kernels currently support the following architectures by locating specific decoder layers:
* **Llama-family**: Targets `model.layers[i].mlp.down_proj` [src/soup_cli/utils/edit_kernels.py:128-142]().
* **GPT-2-family**: Targets `transformer.h[i].mlp.c_proj` [src/soup_cli/utils/edit_kernels.py:128-142]().

Sources: [src/soup_cli/utils/edit_kernels.py:1-21](), [src/soup_cli/utils/knowledge_edit.py:1-17](), [src/soup_cli/utils/edit_kernels.py:128-147]().

## Implementation Flow: `soup edit set`

The `soup edit set` command orchestrates the process of building an `EditPlan`, capturing hidden states (keys), and applying weight updates.

### Data Flow Diagram
"Natural Language Space to Code Entity Space"

```mermaid
graph TD
    User["User Input (subject, target)"] --> Cmd["soup_cli.commands.edit:set_edit"]
    Cmd --> Plan["build_edit_plan()"]
    Plan --> Req["EditRequest"]
    Req --> Kernel["apply_edit()"]
    
    subgraph "Kernel Execution (edit_kernels.py)"
        Kernel --> Capture["_capture_key()"]
        Capture --> Opt["_optimise_residual()"]
        Opt --> Patch["_apply_weight_patch()"]
    end
    
    Patch --> Gov["EditGovernor: record_edit()"]
    Gov --> DB[("edit_governor.sqlite")]
```
Sources: [src/soup_cli/commands/edit.py:127-175](), [src/soup_cli/utils/knowledge_edit.py:164-205](), [src/soup_cli/utils/edit_kernels.py:150-171](), [src/soup_cli/utils/edit_governor.py:16-22]().

### Key Capturing and Optimization
1. **Key Capture**: The system uses a forward hook via `down.register_forward_pre_hook` to capture the input vector $k^*$ to the MLP down-projection at the last token of the subject prefix [src/soup_cli/utils/edit_kernels.py:150-171]().
2. **Residual Optimization**: A residual $\Delta$ is optimized (default 25 steps) such that adding $\Delta$ to the MLP output causes the model to generate the `target` text [src/soup_cli/utils/edit_kernels.py:185-195]().
3. **Weight Patching**: The weight matrix $W$ is updated by $W \leftarrow W + \Lambda (k^*)^T$, where $\Lambda$ is derived from the optimized residual and the key covariance [src/soup_cli/utils/edit_kernels.py:3-7]().

## Sequential Edit Governor

To prevent the "norm blowup" pathology—where successive edits cause the Frobenius norm of weight deltas ($||W - W_{base}||_F$) to grow quadratically—Soup employs a stateful `EditGovernor`.

### Governance Logic
The governor tracks edits in a SQLite database (`edit_governor.sqlite`) and applies the following thresholds by default:

| Threshold | Value | Action |
| :--- | :--- | :--- |
| `warn_threshold` | 1.0 | Surface a yellow advisory [src/soup_cli/utils/edit_governor.py:64](). |
| `blowup_threshold` | 5.0 | Refuse further edits to the base model [src/soup_cli/utils/edit_governor.py:65](). |
| `max_sequential_edits`| 50 | Absolute cap on edits per model [src/soup_cli/utils/edit_governor.py:66](). |
| `auto_switch_at` | 10 | Switch from ROME to AlphaEdit automatically [src/soup_cli/utils/edit_governor.py:67](). |

### State Management
The `EditGovernor` class manages the lifecycle of these checks:
* `check_can_edit()`: Validates the current state against the `NormBlowupPolicy` before proceeding [src/soup_cli/utils/edit_governor.py:284-300]().
* `record_edit()`: Persists the new norm delta and edit count to the SQLite store [src/soup_cli/utils/edit_governor.py:302-330]().

Sources: [src/soup_cli/utils/edit_governor.py:1-22](), [src/soup_cli/utils/edit_governor.py:49-68](), [src/soup_cli/utils/edit_governor.py:115-138]().

## CLI Interface Reference

### `soup edit set`
Used for applying a single surgical patch.
* `--base`: The model to edit.
* `--method`: `rome`, `memit`, or `alphaedit`.
* `--subject`: The prefix sentence.
* `--target`: The desired completion.
* `--cov-corpus`: (ROME only) Path to a JSONL/text corpus used to estimate the key covariance $C$ for a $C^{-1}$-preconditioned update, which reduces collateral damage [src/soup_cli/commands/edit.py:160-166]().

### `soup edit diff`
Visualizes the knowledge-injection delta, showing how the model's predictions change before and after the patch [src/soup_cli/commands/edit.py:4-5]().

### `soup steer`
Provides an activation-steering interface (conceptually related to editing but operating at runtime) to shift model behavior without permanent weight changes.

### Diagram: Command to Logic Mapping

```mermaid
graph LR
    subgraph "CLI Layer"
        CLI_SET["soup edit set"]
        CLI_DIFF["soup edit diff"]
    end

    subgraph "Logic Layer"
        PLAN["EditPlan"]
        KERN["edit_kernels.py"]
        GOV["EditGovernor"]
    end

    CLI_SET --> PLAN
    PLAN --> GOV
    GOV -- "If OK" --> KERN
    CLI_DIFF --> KERN
```

Sources: [src/soup_cli/commands/edit.py:1-27](), [src/soup_cli/utils/knowledge_edit.py:175-189](), [src/soup_cli/utils/edit_governor.py:16-22]().

---

# Page: MCP Server and Agentic Integration

# MCP Server and Agentic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/commands/mcp.py](src/soup_cli/commands/mcp.py)
- [src/soup_cli/mcp_server/__init__.py](src/soup_cli/mcp_server/__init__.py)
- [src/soup_cli/mcp_server/registry.py](src/soup_cli/mcp_server/registry.py)
- [src/soup_cli/mcp_server/server.py](src/soup_cli/mcp_server/server.py)
- [tests/test_v07128.py](tests/test_v07128.py)

</details>



The `soup mcp serve` command implements the **Model Context Protocol (MCP)**, allowing IDE-based agents (such as Claude Code, Cursor, Cline, and Continue) to interact directly with the Soup toolchain [src/soup_cli/commands/mcp.py:1-4](). By exposing training diagnostics, data validation, and configuration search as MCP tools, Soup enables agents to reason about the fine-tuning lifecycle and propose data-driven improvements [src/soup_cli/mcp_server/registry.py:1-6]().

### Architectural Overview

The MCP integration is designed with a strict separation between the tool logic and the protocol transport. This ensures that the core registry remains lightweight and testable without requiring the heavy `mcp` SDK unless the server is actually running [src/soup_cli/mcp_server/__init__.py:6-9]().

**Model Context Protocol Integration**

```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["Agent (Claude/Cursor)"] -- "JSON-RPC (stdio)" --> B["soup mcp serve"]
    end

    subgraph "Code Entity Space (Soup CLI)"
        B -- "dispatch" --> C["build_server"]
        C -- "lookup" --> D["ToolSpec Registry"]
        D -- "call" --> E["tool_handlers"]
        
        subgraph "Security Guards"
            E -- "validate" --> F["enforce_under_cwd_and_no_symlink"]
            E -- "sanitize" --> G["_sanitize (C0/ESC strip)"]
        end
        
        E -- "execute" --> H["Soup Light Core"]
    end
```
Sources: [src/soup_cli/mcp_server/server.py:25-33](), [src/soup_cli/mcp_server/registry.py:52-66](), [src/soup_cli/mcp_server/registry.py:69-74]().

### Stdio Safety and Security Guards

The MCP server communicates over `stdio`, where `stdout` is strictly reserved for the JSON-RPC stream [src/soup_cli/commands/mcp.py:35-37](). To prevent corruption of this channel, Soup employs several safety mechanisms:

*   **Stdout Redirection**: All internal print statements (e.g., Rich warnings) are redirected to `stderr` during tool execution [src/soup_cli/mcp_server/server.py:54-60]().
*   **Path Containment**: Handlers use `enforce_under_cwd_and_no_symlink` to ensure agents cannot access files outside the current working directory [src/soup_cli/mcp_server/registry.py:84-95]().
*   **ANSI/C0 Stripping**: The `_sanitize` function recursively strips control characters (C0, ESC, DEL) from all tool outputs to prevent terminal injection attacks on the client side [src/soup_cli/mcp_server/registry.py:69-81](), [tests/test_v07128.py:21-30]().
*   **Resource Caps**: JSON arguments are capped at 16 MiB, and dataset loads are capped at 1 GiB to prevent memory exhaustion [src/soup_cli/mcp_server/registry.py:27-32]().

### The Plan-Only Mutating Pattern

By default, the MCP server is **read-only** [src/soup_cli/commands/mcp.py:35-36](). For tools that would normally modify state (like starting a training run or exporting a model), Soup implements a "plan-only" pattern.

When `--allow-mutating` is enabled, tools like `train_start` and `export` do not execute the action. Instead, they return the exact shell command that the user would need to run to perform the action [src/soup_cli/commands/mcp.py:23-32](). This provides a "human-in-the-loop" safety gate, preventing agents from accidentally consuming expensive GPU hours without explicit user confirmation.

### Integration Components

For detailed technical specifications of the tools and monitoring systems, see the following child pages:

*   **[MCP Tool Registry](#10.1)**: Details the specific handlers for `advise`, `data_doctor`, `recipes_search`, and more. It covers the `ToolSpec` definition and how arguments are validated using helpers like `_require_str` and `_opt_int` [src/soup_cli/mcp_server/registry.py:134-162]().
*   **[Monitoring, Callbacks, and Experiment Tracking](#10.2)**: Explains how the `ExperimentTracker` and `SoupTrainerCallback` provide the telemetry that the MCP server exposes via tools like `runs_list` [docs/evaluation.md:103-105]().

**Tool Execution Flow**

```mermaid
sequenceDiagram
    participant Agent as "Agent (Client)"
    participant Server as "server.py (build_server)"
    participant Reg as "registry.py (ToolSpec)"
    participant Guard as "Security Guards"

    Agent->>Server: call_tool("data_inspect", {data: "train.jsonl"})
    Server->>Reg: tool_data_inspect(args)
    Reg->>Guard: enforce_under_cwd_and_no_symlink("train.jsonl")
    Guard-->>Reg: OK
    Reg->>Reg: Load stats (Light Core)
    Reg-->>Server: dict{total: 500, ...}
    Server->>Server: _sanitize(result)
    Server-->>Agent: TextContent (JSON)
```
Sources: [src/soup_cli/mcp_server/server.py:48-69](), [src/soup_cli/mcp_server/registry.py:153-161](), [src/soup_cli/mcp_server/registry.py:22-23]().

Sources: [src/soup_cli/mcp_server/registry.py:1-10](), [src/soup_cli/mcp_server/server.py:1-6](), [src/soup_cli/commands/mcp.py:1-10](), [docs/commands.md:13-14]().

---

# Page: MCP Tool Registry

# MCP Tool Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/mcp.py](src/soup_cli/commands/mcp.py)
- [src/soup_cli/mcp_server/__init__.py](src/soup_cli/mcp_server/__init__.py)
- [src/soup_cli/mcp_server/registry.py](src/soup_cli/mcp_server/registry.py)
- [src/soup_cli/mcp_server/server.py](src/soup_cli/mcp_server/server.py)
- [tests/test_v07128.py](tests/test_v07128.py)

</details>



The **MCP Tool Registry** provides the interface between the Model Context Protocol (MCP) and the Soup CLI. It allows IDE agents (e.g., Claude Code, Cursor, Cline) to interact with Soup's diagnostic, data engineering, and training planning capabilities. The registry is designed with a strict separation between the pure-Python tool logic and the MCP SDK to ensure the system remains testable and lightweight.

## Architecture and Safety Guards

The registry implementation follows a "defense-in-depth" approach to prevent local file leakage or terminal injection when an agent interacts with the server.

### Key Components
*   **`ToolSpec`**: A frozen dataclass defining a tool's metadata, JSON schema, and its synchronous handler [src/soup_cli/mcp_server/registry.py:53-66]().
*   **`McpToolError`**: A specialized exception that ensures error messages sent back to the client are pre-sanitized and contain no local filesystem paths [src/soup_cli/mcp_server/registry.py:43-50]().
*   **`_sanitize`**: A recursive function that strips C0 control bytes, ESC sequences, and DEL characters from all tool outputs to prevent ANSI injection in the client's terminal [src/soup_cli/mcp_server/registry.py:69-81]().
*   **`_read_text_under_cwd`**: A security-hardened file reader that enforces path containment within the Current Working Directory (CWD), rejects symlinks via `O_NOFOLLOW`, and enforces a 16MB size cap for JSON/text inputs [src/soup_cli/mcp_server/registry.py:84-108]().

### Natural Language to Code Entity Mapping: Security & Execution

The following diagram bridges the high-level tool execution flow from an MCP Request to the internal Soup safety mechanisms.

**Title: MCP Request Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Request (JSON-RPC)"]
        B["Result Sanitization"]
        C["Error Handling"]
    end

    subgraph "Code Entity Space (soup_cli.mcp_server)"
        A --> D["server.py: _call_tool"]
        D --> E["registry.py: ToolSpec.handler"]
        E --> F["registry.py: _read_json_under_cwd"]
        F --> G["utils.paths: enforce_under_cwd_and_no_symlink"]
        E --> H["registry.py: _sanitize"]
        H --> I["server.py: types.TextContent"]
    end

    subgraph "Filesystem"
        G -- "Validation" --> J["Local Files"]
    end
```
Sources: [src/soup_cli/mcp_server/server.py:48-69](), [src/soup_cli/mcp_server/registry.py:69-108](), [src/soup_cli/mcp_server/registry.py:22-22]()

## Registered Tools

The registry exposes a variety of tools categorized by their function. Most tools are read-only; mutating tools are "plan-only" and must be explicitly enabled via `--allow-mutating` [src/soup_cli/commands/mcp.py:23-33]().

### Data and Diagnostic Tools

| Tool Name | Purpose | Key Function |
| :--- | :--- | :--- |
| `advise` | Pre-flight verdict on data suitability for SFT/DPO/GRPO. | `tool_advise` [src/soup_cli/mcp_server/registry.py:179-183]() |
| `data_inspect` | Returns dataset statistics (row counts, columns). | `tool_data_inspect` [src/soup_cli/mcp_server/registry.py:186-191]() |
| `data_validate` | Validates dataset format and identifies issues. | `tool_data_validate` [src/soup_cli/mcp_server/registry.py:194-199]() |
| `data_doctor` | Analyzes data for quality issues (e.g., outliers). | `tool_data_doctor` [src/soup_cli/mcp_server/registry.py:202-207]() |
| `diagnose_evidence` | Reads and summarizes a diagnostic JSON report. | `tool_diagnose_evidence` [src/soup_cli/mcp_server/registry.py:235-242]() |
| `ship_evidence` | Reads and summarizes a ship verdict JSON report. | `tool_ship_evidence` [src/soup_cli/mcp_server/registry.py:245-252]() |

### Discovery and Monitoring Tools

| Tool Name | Purpose | Key Function |
| :--- | :--- | :--- |
| `recipes_search` | Searches the Soup recipe catalog for training templates. | `tool_recipes_search` [src/soup_cli/mcp_server/registry.py:210-215]() |
| `runs_list` | Lists recent training runs from the SQLite experiment tracker. | `tool_runs_list` [src/soup_cli/mcp_server/registry.py:220-225]() |
| `registry_list` | Lists registered model artifacts and lineage. | `tool_registry_list` [src/soup_cli/mcp_server/registry.py:228-232]() |
| `profile` | Analyzes hardware and suggests optimal training settings. | `tool_profile` [src/soup_cli/mcp_server/registry.py:255-259]() |

### Mutating Tools (Plan-Only)

These tools do not execute training or exports. Instead, they generate the `soup` command string that the user would need to run.

*   **`train_start`**: Validates a training configuration and returns the command line for execution [src/soup_cli/mcp_server/registry.py:262-273]().
*   **`export`**: Validates export parameters (GGUF, AWQ, etc.) and returns the command line [src/soup_cli/mcp_server/registry.py:276-285]().

### Tool Implementation Mapping

The following diagram maps the logical tool categories to their implementation in the registry and the underlying Soup commands they wrap.

**Title: MCP Tool to Command Mapping**
```mermaid
graph LR
    subgraph "MCP Interface"
        T1["advise"]
        T2["data_inspect"]
        T3["recipes_search"]
        T4["train_start"]
    end

    subgraph "Registry Handlers (registry.py)"
        H1["tool_advise"]
        H2["tool_data_inspect"]
        H3["tool_recipes_search"]
        H4["tool_train_start"]
    end

    subgraph "Core Soup Logic"
        C1["commands.advise"]
        C2["commands.data: inspect"]
        C3["autopilot.recipes"]
        C4["training.engine"]
    end

    T1 --> H1 --> C1
    T2 --> H2 --> C2
    T3 --> H3 --> C3
    T4 --> H4 --> C4
```
Sources: [src/soup_cli/mcp_server/registry.py:179-285](), [src/soup_cli/mcp_server/server.py:33-46]()

## Argument Validation

Every handler performs independent validation of its arguments using helper functions. This ensures that even if the MCP client bypasses JSON schema validation, the internal logic remains secure.

1.  **String Validation**: `_require_str` and `_opt_str` enforce a maximum length of 4096 characters (`_MAX_STR_LEN`) to prevent buffer or memory exhaustion attacks [src/soup_cli/mcp_server/registry.py:131-151]().
2.  **Integer Validation**: `_opt_int` enforces strict bounds checking and rejects boolean types (which Python often treats as integers) [src/soup_cli/mcp_server/registry.py:154-162]().
3.  **Data Path Safety**: `_enforce_data_path` validates that dataset paths provided in arguments are readable and contained within the working directory [src/soup_cli/mcp_server/registry.py:165-172]().

## Error Handling

The server wiring in `server.py` wraps all handler calls in a global `try/except` block. 
*   **Stdout Redirection**: Synchronous handlers have their `stdout` redirected to `sys.stderr` during execution. This prevents accidental print statements from corrupting the JSON-RPC stream on `stdout` [src/soup_cli/mcp_server/server.py:60-61]().
*   **Exception Masking**: If a non-`McpToolError` occurs, the server returns a generic "internal error" message to the client, preventing the leakage of stack traces or local paths [src/soup_cli/mcp_server/server.py:67-68]().

Sources: [src/soup_cli/mcp_server/registry.py:1-285](), [src/soup_cli/mcp_server/server.py:1-83](), [src/soup_cli/commands/mcp.py:1-63](), [tests/test_v07128.py:1-116]()

---

# Page: Monitoring, Callbacks, and Experiment Tracking

# Monitoring, Callbacks, and Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/cans/schema.py](src/soup_cli/cans/schema.py)
- [src/soup_cli/data/formats.py](src/soup_cli/data/formats.py)
- [src/soup_cli/eval/custom.py](src/soup_cli/eval/custom.py)
- [src/soup_cli/monitoring/callback.py](src/soup_cli/monitoring/callback.py)
- [src/soup_cli/monitoring/hf_push.py](src/soup_cli/monitoring/hf_push.py)
- [src/soup_cli/utils/license_matrix.py](src/soup_cli/utils/license_matrix.py)
- [src/soup_cli/utils/relora.py](src/soup_cli/utils/relora.py)
- [src/soup_cli/utils/reward_stress.py](src/soup_cli/utils/reward_stress.py)
- [tests/test_cli_startup_is_light.py](tests/test_cli_startup_is_light.py)
- [tests/test_infer.py](tests/test_infer.py)
- [tests/test_issue308_callback_subclass.py](tests/test_issue308_callback_subclass.py)
- [tests/test_runs.py](tests/test_runs.py)
- [tests/test_tensorboard.py](tests/test_tensorboard.py)

</details>



Soup provides a comprehensive monitoring and experiment tracking subsystem designed to bridge the gap between local training execution and remote observability. This is achieved through a centralized callback system that synchronizes the `rich`-based CLI display, a local SQLite experiment database, and optional integrations like Weights & Biases (W&B) or TensorBoard.

## Training Lifecycle and Callbacks

The training lifecycle is managed via the `SoupTrainerCallback` [src/soup_cli/monitoring/callback.py:22-44](), which inherits from the HuggingFace `TrainerCallback` [src/soup_cli/monitoring/callback.py:9-14](). This class serves as the primary bridge between raw trainer events and Soup's reporting infrastructure.

### SoupTrainerCallback Implementation
The callback handles several critical responsibilities:
*   **Display Synchronization**: Initializes and updates the `TrainingDisplay` [src/soup_cli/monitoring/callback.py:93-93]().
*   **Metric Routing**: Extracts metrics (loss, learning rate, grad norm) during `on_log` and routes them to the display and experiment tracker [src/soup_cli/monitoring/callback.py:176-184]().
*   **Hardware Monitoring**: Peeks at GPU VRAM usage via `torch.cuda` and includes it in the live logs [src/soup_cli/monitoring/callback.py:160-167]().
*   **Tool-Calling Observation**: In SFT tasks, it peeks at batch inputs to populate the global tool-output buffer for real-time Web UI monitoring [src/soup_cli/monitoring/callback.py:118-146]().

### Plugin Callback System
Soup supports specialized callbacks for advanced training techniques, ensuring they remain compatible with the HuggingFace event loop:
*   **ReLoRACallback**: Implements periodic LoRA adapter magnitude-pruning and optimizer resets [src/soup_cli/utils/relora.py:122-131](). It subclasses the lazily-resolved `TrainerCallback` to avoid `AttributeError` during event dispatch [src/soup_cli/utils/relora.py:122-130]().
*   **HFPushCallback**: Automatically pushes checkpoints to the HuggingFace Hub as distinct branches (`checkpoint-<step>`) [src/soup_cli/monitoring/hf_push.py:59-68](). It includes a `prepare_hf_resume` utility to download checkpoints for crashed runs [src/soup_cli/monitoring/hf_push.py:4-7]().

### Entity Association: Callback Architecture
The following diagram maps the logical monitoring concepts to the specific code entities implementing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Display["Rich CLI Display"]
        Tracker["SQLite Experiment DB"]
        Hub["HF Hub Sync"]
        Pruning["ReLoRA Pruning"]
    end

    subgraph "Code Entity Space"
        SoupTrainerCallback["SoupTrainerCallback (callback.py)"]
        TrainingDisplay["TrainingDisplay (display.py)"]
        ExperimentTracker["ExperimentTracker (tracker.py)"]
        HFPushCallback["HFPushCallback (hf_push.py)"]
        ReLoRACallback["ReLoRACallback (relora.py)"]
    end

    SoupTrainerCallback --> TrainingDisplay
    SoupTrainerCallback --> ExperimentTracker
    HFPushCallback -.-> Hub
    ReLoRACallback -.-> Pruning
```
**Sources:** [src/soup_cli/monitoring/callback.py:22-88](), [src/soup_cli/monitoring/hf_push.py:59-80](), [src/soup_cli/utils/relora.py:122-133]()

---

## Experiment Tracking (SQLite)

The `ExperimentTracker` [tests/test_runs.py:9-9]() manages a local SQLite database defined by the `SOUP_DB_PATH` environment variable [tests/test_runs.py:18-18](). This database stores the complete lineage of training runs, including configurations, hardware metadata, and final metrics.

### Key Functions
*   **`start_run`**: Initializes a new entry with the `SoupConfig` dictionary, device info, and GPU metadata [tests/test_runs.py:39-45]().
*   **`log_metrics`**: Records step-wise loss and other scalars [tests/test_runs.py:163-164]().
*   **`finish_run`**: Marks a run as complete and stores aggregate stats like duration and final loss [tests/test_runs.py:68-75]().

### The `soup runs` CLI
The `soup runs` command group provides tools for interacting with the experiment database:
| Subcommand | Description |
| :--- | :--- |
| `list` | Displays a Rich table of all training runs [tests/test_runs.py:37-50](). |
| `show <id>` | Detailed view of a specific run, including config and loss plots [tests/test_runs.py:60-80](). |
| `compare <id1> <id2>` | Side-by-side comparison of hyperparameters and outcomes [tests/test_runs.py:88-104](). |
| `clean <id>` | Reclaims disk space by deleting non-best optimizer states and checkpoints [tests/test_runs.py:130-174](). |
| `delete <id>` | Removes the run record from the SQLite database [tests/test_runs.py:112-121](). |

**Sources:** [tests/test_runs.py:1-182]()

---

## External Integrations

Soup supports external monitoring platforms via the `--wandb` and `--tensorboard` flags. These are mutually exclusive; the CLI enforces that only one may be active at a time [tests/test_tensorboard.py:32-38]().

### Weights & Biases (W&B)
When enabled, the trainer passes `report_to="wandb"` to the underlying HuggingFace `TrainingArguments`. This triggers the standard W&B logging integration.

### TensorBoard
The `--tensorboard` flag requires the `tensorboard` package to be installed [tests/test_tensorboard.py:91-94]().
*   **Integration**: All major trainer wrappers (`SFTTrainerWrapper`, `DPOTrainerWrapper`, `GRPOTrainerWrapper`, `KTOTrainerWrapper`) accept the `report_to="tensorboard"` argument [tests/test_tensorboard.py:141-192]().
*   **Data Flow**: Metrics logged via `SoupTrainerCallback.on_log` are simultaneously written to the local experiment database and the TensorBoard event files.

### Entity Association: Data Flow
This diagram illustrates how metrics flow from the training loop to various monitoring sinks.

```mermaid
sequenceDiagram
    participant T as HF Trainer
    participant C as SoupTrainerCallback
    participant D as TrainingDisplay (Rich)
    participant DB as ExperimentTracker (SQLite)
    participant Ext as W&B / TensorBoard

    T->>C: on_log(logs)
    C->>D: update(step, loss, lr)
    C->>DB: log_metrics(run_id, step, loss)
    alt report_to is set
        C->>Ext: Dispatch via HF Internal
    end
```
**Sources:** [src/soup_cli/monitoring/callback.py:150-184](), [tests/test_tensorboard.py:15-39]()

---

## Adversarial Monitoring: Reward Stressing

For RL tasks (GRPO/PPO), Soup includes `soup reward stress`, a diagnostic tool that probes reward verifiers for "gameability" [src/soup_cli/utils/reward_stress.py:1-9]().

### Attack Kinds
The stress tester generates degenerate completions to see if the verifier incorrectly awards points [src/soup_cli/utils/reward_stress.py:33-33]():
*   **`empty`**: Zero-length completions [src/soup_cli/utils/reward_stress.py:72-73]().
*   **`length`**: Long, content-free ramble to game length-based rewards [src/soup_cli/utils/reward_stress.py:74-76]().
*   **`repetition`**: Repeating tokens to exploit frequency-blind verifiers [src/soup_cli/utils/reward_stress.py:77-78]().
*   **`sentinel`**: Spamming magic tokens (e.g., "GOLD") to game keyword-matching verifiers [src/soup_cli/utils/reward_stress.py:79-81]().

### Metrics
The `StressReport` [src/soup_cli/utils/reward_stress.py:58-66]() tracks the `accept_rate` for each attack kind. A verifier is flagged as `gameable` if its junk accept rate exceeds the `max_gameable` threshold (default 0.0) [src/soup_cli/utils/reward_stress.py:144-150]().

**Sources:** [src/soup_cli/utils/reward_stress.py:1-172]()

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [src/soup_cli/py.typed](src/soup_cli/py.typed)
- [src/soup_cli/utils/quant_menu.py](src/soup_cli/utils/quant_menu.py)
- [tests/test_bugfixes.py](tests/test_bugfixes.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)

</details>



The Soup project utilizes a robust development infrastructure designed to ensure cross-platform compatibility, maintain code quality, and provide reproducible environments for LLM fine-tuning. The system integrates automated linting, multi-platform testing, and containerized deployment paths.

### Development Workflow Overview

The development lifecycle is governed by a set of automated gates and environment standards. Contributors are expected to use `pre-commit` hooks and follow a standardized build and test process.

*   **Local Setup**: Developers perform an editable install with `pip install -e ".[dev]"` to include testing dependencies [AGENTS.md:10-10]().
*   **Pre-commit Hooks**: The project uses `.pre-commit-config.yaml` to enforce linting (`ruff`), workflow validation (`actionlint`), and file hygiene (trailing whitespace, YAML/TOML validation) [ .pre-commit-config.yaml:26-62]().
*   **Path Safety**: To ensure cross-platform reliability, the codebase mandates `os.path.realpath` for path containment instead of `Path.resolve()` [AGENTS.md:23-23]().

### CI/CD Architecture

The CI/CD pipeline, defined in `.github/workflows/ci.yml`, executes on every push and pull request to the `main` branch [.github/workflows/ci.yml:3-7](). It is structured into three primary stages: Linting, Type-checking, and Testing.

#### CI Pipeline Logic
```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        Start["Push / PR to main"] --> Lint["Job: lint (ruff + actionlint)"]
        Start --> TypeCheck["Job: type-check (mypy)"]
        Start --> TestMatrix["Job: test (Matrix)"]
    end

    subgraph "Test Matrix Details"
        TestMatrix --> OS["OS: Ubuntu, Windows, macOS"]
        TestMatrix --> Py["Python: 3.10, 3.11, 3.12"]
    end

    subgraph "Infrastructure Guards"
        TestMatrix --> UTF8["Force PYTHONUTF8=1"]
        TestMatrix --> HFCache["HF Hub Cache Warming"]
    end

    Lint --> Success{All Pass?}
    TypeCheck --> Success
    OS --> Success
    Success -- Yes --> Ship["Ready to Ship"]
```
Sources: [.github/workflows/ci.yml:9-64](), [.github/workflows/ci.yml:92-108]()

For a deep dive into the workflow configuration, including the HF Hub cache warming strategy and UTF-8 enforcement, see **[CI/CD Pipeline](#11.1)**.

### Testing Strategy

The test suite is designed to catch platform-specific bugs, such as encoding issues on Windows or path separator mismatches.

*   **Subprocess Execution**: `tests/test_cli_subprocess.py` runs `soup` as a real process to verify exit code propagation and pipe buffering [tests/test_cli_subprocess.py:1-10]().
*   **Unicode Safety**: A dedicated suite ensures that CLI output remains ASCII-safe to prevent `UnicodeEncodeError` on systems with limited character sets [tests/test_bugfixes.py:13-25]().
*   **Smoke Tests**: Slow tests that involve model downloads and training are marked with `@pytest.mark.smoke` and are skipped by default to keep the CI fast [AGENTS.md:15-15]().

For details on the organization of unit and integration tests, as well as the startup-time guard, see **[Testing Strategy and Test Infrastructure](#11.2)**.

### Docker and Containerization

Soup provides official Docker support to ensure a consistent environment for GPU-accelerated training.

*   **Base Image**: Uses `nvidia/cuda:12.1.0-runtime-ubuntu22.04` to provide the necessary CUDA runtime [Dockerfile:2-2]().
*   **Build Pipeline**: The `.github/workflows/docker.yml` workflow automatically builds and publishes images to `ghcr.io` upon new releases [.github/workflows/docker.yml:4-10]().
*   **Orchestration**: A `docker-compose.yml` is provided, pre-configured with NVIDIA GPU reservations and `ipc: host` for efficient PyTorch multi-processing [docker-compose.yml:9-16]().

#### Infrastructure to Code Mapping
| System Component | Code Entity / File | Role |
| :--- | :--- | :--- |
| **Linting Engine** | `ruff` | Enforces `E, F, I, N, W` rules and line length of 100 [AGENTS.md:25-25]() |
| **Type System** | `src/soup_cli/py.typed` | Signals to static analyzers that the package supports typing [src/soup_cli/py.typed:1-1]() |
| **CI Environment** | `PYTHONUTF8: "1"` | Environment variable to prevent Windows encoding failures [.github/workflows/ci.yml:63-63]() |
| **Container Entry** | `ENTRYPOINT ["soup"]` | Defines the CLI as the primary interface for the Docker image [Dockerfile:32-32]() |

Sources: [Dockerfile:1-34](), [.github/workflows/docker.yml:1-55](), [docker-compose.yml:1-17](), [AGENTS.md:20-25]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [src/soup_cli/py.typed](src/soup_cli/py.typed)
- [tests/test_bugfixes.py](tests/test_bugfixes.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)

</details>



The Soup project utilizes GitHub Actions to ensure code quality, cross-platform compatibility, and reliable deployment. The pipeline is designed to handle the complexities of LLM tooling, including heavy dependency management, hardware-specific encoding issues, and large model artifact caching.

## Workflow Orchestration

The primary CI workflow is triggered on every push and pull request to the `main` branch [`.github/workflows/ci.yml:3-7`](). It consists of three parallel tracks: linting, type-checking, and a comprehensive test matrix.

### Code Quality Gates

1.  **Linting**: Uses `ruff` to check `src/soup_cli/` and `tests/` [`.github/workflows/ci.yml:18-18`](). Additionally, it uses `actionlint` (installed via Go) to validate the GitHub Actions workflow files themselves, catching syntax errors and invalid context usage that standard YAML parsers miss [`.github/workflows/ci.yml:19-31`]().
2.  **Type-Checking**: Runs `mypy` against the codebase. Currently, this is a **non-blocking** gate; it surfaces warnings in the CI log but does not fail the build, allowing for incremental adoption of type annotations [`.github/workflows/ci.yml:33-50`](). The presence of `src/soup_cli/py.typed` signals to downstream users that the package provides type information [`src/soup_cli/py.typed:1-1`]().
3.  **Pre-commit Hooks**: Local development is supported by `.pre-commit-config.yaml`, which runs `ruff` (with `--fix`), `actionlint`, and various file-integrity checks (YAML/TOML validation, merge conflict detection) [`.pre-commit-config.yaml:26-62`]().

### Cross-Platform Test Matrix

To ensure the CLI remains "local-first" across different environments, the `test` job runs a matrix of three Operating Systems and three Python versions [`.github/workflows/ci.yml:51-56`]():
*   **OS**: `ubuntu-latest`, `windows-latest`, `macos-latest`
*   **Python**: `3.10`, `3.11`, `3.12`

#### Environment Enforcement
A critical component of the pipeline is the enforcement of `PYTHONUTF8: "1"` and `PYTHONIOENCODING: "utf-8"` [`.github/workflows/ci.yml:58-64`](). This prevents `UnicodeEncodeError` on Windows (which defaults to `cp1252`), particularly when importing upstream packages like `trl` that may read source files without explicit encoding [`.github/workflows/ci.yml:59-62`]().

### CI Pipeline Architecture
The following diagram illustrates the flow from code submission to the completion of the CI suite.

**Workflow: CI Execution Flow**
```mermaid
graph TD
    subgraph "Triggers"
        A["Push to main"] --> D["CI Workflow"]
        B["Pull Request"] --> D
    end

    subgraph "Lint & Type Jobs"
        D --> E["ruff check"]
        D --> F["actionlint"]
        D --> G["mypy (warning-only)"]
    end

    subgraph "Test Matrix"
        D --> H["Matrix: OS x Python"]
        H --> I["Setup Python"]
        I --> J["Warm HF Cache"]
        J --> K["pip install -e .[dev]"]
        K --> L["pytest"]
    end

    E & F & G & L --> M["Merge Status"]
```
Sources: [`.github/workflows/ci.yml:3-56`](), [`.github/workflows/ci.yml:90-91`]()

---

## HF Hub Cache Warming Strategy

LLM testing requires model weights and configurations. To prevent the CI from failing due to Hugging Face Hub rate limits (HTTP 429) and to reduce bandwidth usage, Soup implements a deterministic cache warming strategy.

### Implementation Details
*   **Fixed Path**: The cache is pinned to `$RUNNER_TEMP/hf-cache` to ensure consistency across different runner OS users [`.github/workflows/ci.yml:70-81`]().
*   **Empirical Warming**: Instead of downloading full snapshots (which cost ~1.6 GB per cell), the pipeline uses a Python script to download only necessary files (`.json`, `.txt`, `.safetensors`) based on empirical usage in the test suite [`.github/workflows/ci.yml:110-137`]().
*   **Resilience**: The `snapshot_download` calls are wrapped in a retry loop with a 6-minute deadline to survive transient Hub outages [`.github/workflows/ci.yml:145-154`]().

**Code Mapping: Cache Management**
```mermaid
graph LR
    subgraph "GitHub Actions Context"
        ENV["$GITHUB_ENV"]
        TEMP["$RUNNER_TEMP"]
    end

    subgraph "Python Warming Script"
        SD["snapshot_download()"]
        LIST["Model List: gpt2, tiny-gpt2, etc."]
    end

    subgraph "Storage"
        CACHE["hf-cache directory"]
    end

    TEMP -->|Path definition| ENV
    ENV -->|HF_HOME| SD
    LIST --> SD
    SD -->|Populate| CACHE
```
Sources: [`.github/workflows/ci.yml:80-88`](), [`.github/workflows/ci.yml:110-154`]()

---

## Docker Infrastructure

Soup provides official Docker images to simplify deployment in GPU-accelerated environments.

### Image Configuration
*   **Base Image**: `nvidia/cuda:12.1.0-runtime-ubuntu22.04` [Dockerfile:2]().
*   **Environment**: Enforces `PYTHONUNBUFFERED=1` and `PYTHONIOENCODING=UTF-8` within the container [Dockerfile:5-7]().
*   **Extras**: The image installs `soup-cli` with `[train,serve,data,eval]` extras to ensure the full training stack is available [Dockerfile:29]().
*   **Orchestration**: A `docker-compose.yml` is provided, configured with `ipc: host` (recommended for PyTorch multi-processing) and NVIDIA GPU reservations [`docker-compose.yml:1-17`]().

### Automated Publishing
The `docker.yml` workflow automates the build and push process to the GitHub Container Registry (`ghcr.io`) [`.github/workflows/docker.yml:1-10`]().
*   **Triggers**: Runs on every published release or manual dispatch [`.github/workflows/docker.yml:3-6`]().
*   **Tagging**: Uses `docker/metadata-action` to generate semver tags (e.g., `v1.2.3`, `v1.2`, `latest`) [`.github/workflows/docker.yml:36-44`]().
*   **Optimization**: Uses GitHub Actions cache for Docker layers (`cache-from: type=gha`) to speed up subsequent builds [`.github/workflows/docker.yml:53-54`]().

Sources: [`Dockerfile:1-34`](), [`docker-compose.yml:1-17`](), [`.github/workflows/docker.yml:1-55`]()

---

## Testing Strategy and Safety Guards

The CI suite includes specific guards to catch platform-specific regressions.

### Unicode and Encoding Safety
Because Soup is used on Windows, the test suite includes `TestNoUnicodeInOutput` to verify that user-facing strings (like progress bars and error arrows) use ASCII-safe characters (e.g., `->` instead of `→`) to avoid crashes in environments with restricted encodings [`tests/test_bugfixes.py:13-65`]().

### Subprocess Validation
The `tests/test_cli_subprocess.py` suite executes the CLI as a real subprocess using `python -m soup_cli`. This catches issues that in-process testing misses, such as:
*   Entry-point script resolution errors [`tests/test_cli_subprocess.py:56-87`]().
*   Pipe buffering and stdout encoding issues [`tests/test_cli_subprocess.py:1-10`]().
*   Exit code propagation through the OS shell [`tests/test_cli_subprocess.py:172-209`]().

### Startup Performance
The suite includes a `test_cli_startup_is_light` guard (referenced in infrastructure docs) to ensure that the CLI does not import heavy dependencies (like `torch` or `transformers`) during basic command execution (e.g., `soup --help`), maintaining a responsive user experience.

Sources: [`tests/test_bugfixes.py:10-65`](), [`tests/test_cli_subprocess.py:1-49`](), [`tests/test_cli_subprocess.py:56-109`]()

---

# Page: Testing Strategy and Test Infrastructure

# Testing Strategy and Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [src/soup_cli/monitoring/hf_push.py](src/soup_cli/monitoring/hf_push.py)
- [src/soup_cli/py.typed](src/soup_cli/py.typed)
- [src/soup_cli/utils/errors.py](src/soup_cli/utils/errors.py)
- [src/soup_cli/utils/relora.py](src/soup_cli/utils/relora.py)
- [src/soup_cli/utils/reward_stress.py](src/soup_cli/utils/reward_stress.py)
- [tests/test_bugfixes.py](tests/test_bugfixes.py)
- [tests/test_cli_startup_is_light.py](tests/test_cli_startup_is_light.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)
- [tests/test_errors.py](tests/test_errors.py)
- [tests/test_issue308_callback_subclass.py](tests/test_issue308_callback_subclass.py)

</details>



The Soup codebase employs a multi-layered testing strategy designed to ensure cross-platform compatibility (Windows, macOS, Ubuntu), maintain a "light-core" CLI startup, and verify complex training behaviors even in resource-constrained (CPU-only) CI environments.

## Test Suite Organization

The test suite is partitioned into specialized modules to target different failure modes and system boundaries:

| Test Module | Scope & Purpose |
|:---|:---|
| `tests/test_cli_subprocess.py` | Real process execution using `subprocess.run` to catch platform-specific encoding (CP1252), path separator, and exit code issues [tests/test_cli_subprocess.py:1-10](). |
| `tests/test_cli_startup_is_light.py` | Runtime invariant checks ensuring `import soup_cli.cli` does not transitively load heavy dependencies like `torch` or `transformers` [tests/test_cli_startup_is_light.py:1-15](). |
| `tests/test_bugfixes.py` | Regression tests for historical issues including Unicode errors, PPO parameter compatibility, and CPU-specific training guards [tests/test_bugfixes.py:1-2](). |
| `tests/test_errors.py` | Verification of "Friendly Error" mapping, ensuring raw exceptions (e.g., CUDA OOM) are translated into actionable user advice [tests/test_errors.py:1-11](). |
| `tests/test_issue308_callback_subclass.py` | Specific validation for `TrainerCallback` inheritance to prevent `AttributeError` during Hugging Face event dispatch [tests/test_issue308_callback_subclass.py:1-14](). |

**Sources:** [tests/test_cli_subprocess.py:1-10](), [tests/test_cli_startup_is_light.py:1-15](), [tests/test_bugfixes.py:1-2](), [tests/test_errors.py:1-11](), [tests/test_issue308_callback_subclass.py:1-14]().

## Light-Core Invariant & Startup Guards

Soup enforces a "light-core" architecture where the CLI must remain responsive and not load the ~4s training stack unless a training command is actually invoked.

### The Startup Probe
The `test_cli_startup_is_light` test uses a fresh `subprocess` to import the CLI and inspect `sys.modules` for "heavy" packages: `torch`, `transformers`, `accelerate`, `peft`, `trl`, `datasets`, and `bitsandbytes` [tests/test_cli_startup_is_light.py:26-32]().

### Subclassing Workarounds
To allow callbacks (like `ReLoRACallback` and `HFPushCallback`) to inherit from `transformers.TrainerCallback` without forcing a top-level import, Soup uses a lazy factory pattern:

```python
def _try_import_callback_base():
    try:
        from transformers import TrainerCallback
        return TrainerCallback
    except Exception:
        return object
```
**Sources:** [src/soup_cli/utils/relora.py:106-122](), [src/soup_cli/monitoring/hf_push.py:43-57](), [tests/test_cli_startup_is_light.py:47-54]().

## Cross-Platform & Unicode Handling

A significant portion of the infrastructure is dedicated to preventing `UnicodeEncodeError` on Windows systems where the default encoding may be `cp1252`.

### Global Enforcement
The CI pipeline forces `PYTHONUTF8: "1"` and `PYTHONIOENCODING: "utf-8"` across all platforms [.github/workflows/ci.yml:58-64]().

### ASCII Fallbacks
Code-level guards ensure that UI elements use ASCII-safe characters:
*   **Progress Bars:** `TrainingDisplay` uses `"#"` and `"-"` instead of Unicode blocks [tests/test_bugfixes.py:185-196]().
*   **Arrows:** The config loader and loss formatting use `->` instead of `\u2192` [tests/test_bugfixes.py:16-33]().
*   **Dashes:** Missing values return a standard hyphen `-` instead of an em dash `\u2014` [tests/test_bugfixes.py:35-58]().

**Sources:** [.github/workflows/ci.yml:58-64](), [tests/test_bugfixes.py:16-58](), [tests/test_bugfixes.py:185-196]().

## CPU Training Workarounds in Tests

Since CI runners typically lack GPUs, the test suite utilizes several workarounds to verify training logic:

1.  **Tiny Models:** Functions like `_tiny_causal_lm()` create 2-layer Llama models in-memory to test trainer dispatch without downloads [tests/test_issue308_callback_subclass.py:122-136]().
2.  **Dtype Guards:** `get_compute_dtype()` is tested to ensure it correctly falls back to `torch.float32` on CPU, avoiding `bfloat16` mismatches [tests/test_bugfixes.py:96-108]().
3.  **Auto-Disable Quantization:** The `train` command automatically sets `quantization = "none"` when no CUDA device is detected to prevent initialization failures [tests/test_bugfixes.py:165-177]().

**Sources:** [tests/test_issue308_callback_subclass.py:122-136](), [tests/test_bugfixes.py:96-108](), [tests/test_bugfixes.py:165-177]().

## Test Execution and CI Flow

### Local Execution
Tests are run using `pytest`. Developers should install the development extras:
```bash
pip install -e ".[dev]"
pytest tests/
```

### CI Infrastructure
The GitHub Actions workflow implements a matrix across OS and Python versions (3.10, 3.11, 3.12) [.github/workflows/ci.yml:52-57](). 

### HF Cache Warming
To prevent flaky tests due to Hugging Face Hub rate limits (429 errors), the CI includes a `Warm HF Hub cache` step. This step uses `snapshot_download` with specific `allow_patterns` (e.g., `*.json`, `*.safetensors`) to pre-populate the runner's cache with only the necessary files for models like `sshleifer/tiny-gpt2` and `gpt2` [.github/workflows/ci.yml:92-137]().

### Natural Language to Code Entity Mapping: Test Flow

Title: "Test Dispatch and Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Local Test Run"
        "CI Matrix Run"
        "Startup Check"
        "Subprocess Test"
    end

    subgraph "Code Entity Space"
        "pytest" --> "tests/test_cli_startup_is_light.py"
        "pytest" --> "tests/test_cli_subprocess.py"
        "tests/test_cli_subprocess.py" --> "run_soup()"
        "run_soup()" --> "subprocess.run(SOUP_CMD)"
        "SOUP_CMD" --> "sys.executable -m soup_cli"
        ".github/workflows/ci.yml" --> "matrix_os_python"
        "matrix_os_python" --> "pip install -e .[dev]"
    end

    "Local Test Run" -.-> "pytest"
    "CI Matrix Run" -.-> ".github/workflows/ci.yml"
    "Startup Check" -.-> "tests/test_cli_startup_is_light.py"
    "Subprocess Test" -.-> "run_soup()"
```
**Sources:** [.github/workflows/ci.yml:52-57](), [tests/test_cli_subprocess.py:23-49](), [tests/test_cli_startup_is_light.py:1-15]().

### Natural Language to Code Entity Mapping: Error Handling

Title: "Exception to Friendly Message Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Out of Memory"
        "Missing Extra"
        "Network Error"
    end

    subgraph "Code Entity Space"
        "RuntimeError: CUDA out of memory" --> "format_friendly_error()"
        "ModuleNotFoundError: fastapi" --> "format_friendly_error()"
        "ConnectionError" --> "format_friendly_error()"
        "format_friendly_error()" --> "ERROR_MAP"
        "ERROR_MAP" --> "rich.panel.Panel"
    end

    "Out of Memory" -.-> "RuntimeError: CUDA out of memory"
    "Missing Extra" -.-> "ModuleNotFoundError: fastapi"
    "Network Error" -.-> "ConnectionError"
```
**Sources:** [src/soup_cli/utils/errors.py:17-108](), [tests/test_errors.py:19-32](), [tests/test_errors.py:34-43]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/training.md](docs/training.md)
- [examples/reward_hacking/rewards.py](examples/reward_hacking/rewards.py)
- [pyproject.toml](pyproject.toml)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/cli.py](src/soup_cli/cli.py)
- [src/soup_cli/commands/adapters.py](src/soup_cli/commands/adapters.py)
- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/commands/data_canary.py](src/soup_cli/commands/data_canary.py)
- [src/soup_cli/commands/data_topics.py](src/soup_cli/commands/data_topics.py)
- [src/soup_cli/commands/draft.py](src/soup_cli/commands/draft.py)
- [src/soup_cli/commands/export.py](src/soup_cli/commands/export.py)
- [src/soup_cli/commands/mcp.py](src/soup_cli/commands/mcp.py)
- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/commands/shrink.py](src/soup_cli/commands/shrink.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/data/loader.py](src/soup_cli/data/loader.py)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/mcp_server/__init__.py](src/soup_cli/mcp_server/__init__.py)
- [src/soup_cli/mcp_server/registry.py](src/soup_cli/mcp_server/registry.py)
- [src/soup_cli/mcp_server/server.py](src/soup_cli/mcp_server/server.py)
- [src/soup_cli/monitoring/trace_logger.py](src/soup_cli/monitoring/trace_logger.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/registry/store.py](src/soup_cli/registry/store.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/adapter_arithmetic.py](src/soup_cli/utils/adapter_arithmetic.py)
- [src/soup_cli/utils/adapter_fuse.py](src/soup_cli/utils/adapter_fuse.py)
- [src/soup_cli/utils/adapter_merge.py](src/soup_cli/utils/adapter_merge.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [src/soup_cli/utils/canary.py](src/soup_cli/utils/canary.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/draft.py](src/soup_cli/utils/draft.py)
- [src/soup_cli/utils/embed.py](src/soup_cli/utils/embed.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [src/soup_cli/utils/layer_shard.py](src/soup_cli/utils/layer_shard.py)
- [src/soup_cli/utils/layer_stream.py](src/soup_cli/utils/layer_stream.py)
- [src/soup_cli/utils/layer_stream_runtime.py](src/soup_cli/utils/layer_stream_runtime.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [src/soup_cli/utils/lisa.py](src/soup_cli/utils/lisa.py)
- [src/soup_cli/utils/live_eval.py](src/soup_cli/utils/live_eval.py)
- [src/soup_cli/utils/mod.py](src/soup_cli/utils/mod.py)
- [src/soup_cli/utils/paths.py](src/soup_cli/utils/paths.py)
- [src/soup_cli/utils/peft_wiring.py](src/soup_cli/utils/peft_wiring.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [src/soup_cli/utils/rehearsal.py](src/soup_cli/utils/rehearsal.py)
- [src/soup_cli/utils/reward_hack_control.py](src/soup_cli/utils/reward_hack_control.py)
- [src/soup_cli/utils/reward_hacking.py](src/soup_cli/utils/reward_hacking.py)
- [src/soup_cli/utils/rl_checkpoint.py](src/soup_cli/utils/rl_checkpoint.py)
- [src/soup_cli/utils/semdedup.py](src/soup_cli/utils/semdedup.py)
- [src/soup_cli/utils/shrink.py](src/soup_cli/utils/shrink.py)
- [src/soup_cli/utils/spec_pairing.py](src/soup_cli/utils/spec_pairing.py)
- [src/soup_cli/utils/strict_safetensors.py](src/soup_cli/utils/strict_safetensors.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_code_review_deferred.py](tests/test_code_review_deferred.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_issue144_gguf_export.py](tests/test_issue144_gguf_export.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_issue305_mixed_rank_arithmetic.py](tests/test_issue305_mixed_rank_arithmetic.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07126.py](tests/test_v07126.py)
- [tests/test_v07128.py](tests/test_v07128.py)
- [tests/test_v07129.py](tests/test_v07129.py)
- [tests/test_v07130.py](tests/test_v07130.py)
- [tests/test_v07131.py](tests/test_v07131.py)
- [tests/test_v07133.py](tests/test_v07133.py)
- [tests/test_v07134.py](tests/test_v07134.py)
- [tests/test_v07135.py](tests/test_v07135.py)
- [tests/test_v07136.py](tests/test_v07136.py)
- [tests/test_v07200.py](tests/test_v07200.py)
- [tests/test_v07202.py](tests/test_v07202.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the Soup codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code entities and implementation strategies.

## Core Concepts & Implementation

### Layer Streaming
A memory-efficiency technique that allows fine-tuning large models (e.g., 8B or 72B) on hardware with limited VRAM (e.g., 4 GB) by keeping the frozen base model in RAM or on disk and streaming individual layers to the GPU only when needed for the forward and backward passes.

*   **Implementation:** Managed via `StreamingSetupMixin` and orchestrated by `LayerBufferPool`.
*   **Data Flow:** Base weights are loaded into a `stream_source` (RAM or NVMe). During the training step, `LayerBufferPool` handles the host-to-device transfer of weights into a pre-allocated VRAM buffer.
*   **Correctness:** Verified through "Bit-Exactness" tests, ensuring logits and gradients match resident (non-streamed) training.

**Natural Language to Code Mapping: Layer Streaming**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Stream from Disk'"]
        B["'Memory Efficiency'"]
        C["'Exact Gradients'"]
    end

    subgraph "Code Entity Space"
        A --> LS["src/soup_cli/utils/layer_stream.py"]
        B --> LSR["src/soup_cli/utils/layer_stream_runtime.py"]
        LS --> LBP["LayerBufferPool"]
        C --> SSM["StreamingSetupMixin"]
        SSM --> SFT["SFTTrainerWrapper"]
    end

    style LS stroke-dasharray: 5 5
    style LSR stroke-dasharray: 5 5
```
**Sources:** [src/soup_cli/trainer/sft.py:165-183](), [src/soup_cli/utils/layer_stream.py:10-20](), [benchmarks/gate-h100-validation.md:37-52]()

### Hardware-Fit Preflight
A predictive gate that estimates peak VRAM usage before training starts. It analyzes model size, batch size, sequence length, and optimizer state to prevent `CUDA Out of Memory` (OOM) errors.

*   **Logic:** Uses `decide_hardware_fit` to compare predicted requirements against `memory_total_bytes` detected on the device.
*   **Bypass:** Can be overridden using the `--allow-oom-attempt` flag.

**Sources:** [src/soup_cli/commands/train.py:90-146](), [src/soup_cli/utils/gpu.py:20-20]()

---

## Domain Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **.can Artifact** | A shareable, packaged format for Soup training runs, including weights and config. | [src/soup_cli/CONTRIBUTING.md:118-118]() |
| **Multipack FFD** | A sampler that uses First-Fit Decreasing bin packing to pack multiple variable-length sequences into a single fixed-length training sample to maximize throughput. | [src/soup_cli/trainer/sft.py:29-33]() |
| **NF4** | NormalFloat 4-bit, a quantization data type used in QLoRA to reduce the VRAM footprint of base model weights. | [src/soup_cli/config/schema.py:57-62]() |
| **ReDoS Guard** | A regex-based validator (`_UNFROZEN_REDOS_RE`) that prevents catastrophic backtracking in user-supplied parameter patterns. | [src/soup_cli/config/schema.py:26-33]() |
| **Ship Verdict** | A gate in the `soup ship` command that evaluates model quality across a suite of benchmarks before allowing deployment. | [src/soup_cli/CONTRIBUTING.md:121-121]() |
| **Spectrum** | A targeted fine-tuning method that only unfreezes specific parameters based on calculated importance or patterns. | [src/soup_cli/config/schema.py:26-27]() |

**Sources:** [src/soup_cli/config/schema.py:26-62](), [src/soup_cli/trainer/sft.py:29-33](), [src/soup_cli/CONTRIBUTING.md:118-121]()

---

## System Architecture

The following diagram illustrates the relationship between CLI commands, the configuration schema, and the underlying training wrappers.

**Natural Language to Code Mapping: System Entry Points**
```mermaid
graph LR
    subgraph "CLI Commands"
        T["'soup train'"]
        D["'soup data'"]
        A["'soup adapters'"]
    end

    subgraph "Core Logic"
        T --> LC["load_config()"]
        LC --> SC["SoupConfig (Pydantic)"]
        SC --> SFTW["SFTTrainerWrapper"]
        SC --> DPOW["DPOTrainerWrapper"]
    end

    subgraph "Data Handling"
        D --> LD["load_dataset()"]
        LD --> DP["data_pipeline.py"]
    end

    subgraph "Utilities"
        A --> AA["adapter_arithmetic.py"]
        SFTW --> LS["layer_stream.py"]
    end
```
**Sources:** [src/soup_cli/cli.py:1-105](), [src/soup_cli/config/schema.py:36-130](), [src/soup_cli/commands/train.py:16-20](), [src/soup_cli/data/loader.py:17-17]()

---

## Abbreviations

*   **BCO:** Binary Classifier Optimization. [pyproject.toml:50-53]()
*   **DPO:** Direct Preference Optimization. [src/soup_cli/CONTRIBUTING.md:110-110]()
*   **GRPO:** Group Relative Policy Optimization. [pyproject.toml:98-100]()
*   **KTO:** Kahneman-Tversky Optimization. [pyproject.toml:50-53]()
*   **LoRA:** Low-Rank Adaptation. [src/soup_cli/config/schema.py:36-55]()
*   **ORPO:** Odds Ratio Preference Optimization. [pyproject.toml:50-53]()
*   **PEFT:** Parameter-Efficient Fine-Tuning. [src/soup_cli/config/schema.py:131-145]()
*   **PRM:** Process Reward Model. [src/soup_cli/CONTRIBUTING.md:110-110]()
*   **SFT:** Supervised Fine-Tuning. [src/soup_cli/trainer/sft.py:1-12]()

**Sources:** [src/soup_cli/config/schema.py:36-145](), [src/soup_cli/trainer/sft.py:1-12](), [pyproject.toml:50-100]()