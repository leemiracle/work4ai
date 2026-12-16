<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 1 Overview · fetched 2026-11-19 -->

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

