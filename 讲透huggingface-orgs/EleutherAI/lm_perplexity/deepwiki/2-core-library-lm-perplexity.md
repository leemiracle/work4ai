<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm_perplexity · page 2 Core Library (lm_perplexity/) · fetched 2026-11-18 -->

# Core Library (lm_perplexity/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity/` directory contains the core logic for benchmarking language models on the Pile. The library is structured into four primary modules that handle model abstraction, data streaming, metric computation, and sliding-window tokenization utilities.

The library implements a two-stage pipeline:
1.  **Inference Stage**: Extracting log-probabilities from a model and saving them to disk.
2.  **Aggregation Stage**: Loading the saved log-probabilities to compute final metrics like Perplexity and Bits-Per-Byte (BPB).

### System Architecture Overview

The following diagram illustrates the relationship between the four core modules and how they bridge the gap between raw data and final evaluation metrics.

**Core Library Data Flow**
```mermaid
graph TD
    subgraph "lm_perplexity/ Package"
        A["save_lm_perplexity_data.py"] -- "Uses" --> B["models.py"]
        A -- "Uses" --> C["utils.py"]
        D["compute_perplexity.py"] -- "Reads Output of" --> A
    end

    subgraph "External Resources"
        E[".jsonl.zst Dataset"] --> A
        F["preset_configs/*.json"] --> B
        G["OpenAI API / HF Weights"] --> B
    end

    subgraph "Outputs"
        A --> H[".p (Log-Prob Data)"]
        H --> D
        D --> I["perplexity.json"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:2px
```
Sources: [README.md:11-20](), [lm_perplexity/save_lm_perplexity_data.py:1-20](), [lm_perplexity/compute_perplexity.py:1-15]()

---

### Module Summaries

#### Model Backends (`models.py`)
This module provides a unified interface for different model architectures. It defines a base `LM` class and specific implementations for local HuggingFace models (`GPT2LM`) and remote OpenAI models (`GPT3LM`). The `create_model()` factory function handles the instantiation of these classes based on the provided configuration files.

For details, see [Model Backends (models.py)](#2.1).

#### Inference Entry Point (`save_lm_perplexity_data.py`)
This script serves as the primary entry point for the first stage of the pipeline. It iterates through a dataset using `lm_dataformat.Reader`, processes documents through the selected model backend, and saves the resulting log-probabilities into a serialized PyTorch file (`.p`). It supports filtering datasets via document indices to ensure reproducibility.

For details, see [Inference Entry Point (save_lm_perplexity_data.py)](#2.2).

#### Metric Computation (`compute_perplexity.py`)
The second stage of the pipeline is handled by this module. It is decoupled from the inference stage to allow for fast re-computation of metrics without needing to re-run expensive model passes. It aggregates the saved log-probabilities and calculates the final Perplexity and Bits-Per-Byte (BPB) for the dataset.

For details, see [Metric Computation (compute_perplexity.py)](#2.3).

#### Utilities (`utils.py`)
This module contains critical algorithmic helpers and infrastructure support. Most notably, it implements `get_rolling_token_windows()`, which manages how long documents are chunked into model-sized context windows using a sliding-window approach to avoid edge-effect biases in perplexity calculations.

For details, see [Utilities (utils.py)](#2.4).

---

### Entity Mapping: Natural Language to Code

The following diagram maps the conceptual steps of the evaluation process to the specific classes and functions implemented within the `lm_perplexity/` package.

**Process-to-Code Entity Mapping**
```mermaid
graph LR
    subgraph "Stage 1: Inference"
        direction TB
        Step1["Tokenize & Window"] -->|"utils.py"| E1["get_rolling_token_windows()"]
        Step2["Forward Pass"] -->|"models.py"| E2["LM.get_perplexity_data()"]
        Step3["Stream Results"] -->|"save_lm_perplexity_data.py"| E3["compute_perplexity_data()"]
    end

    subgraph "Stage 2: Metrics"
        direction TB
        Step4["Load LogProbs"] -->|"compute_perplexity.py"| E4["torch.load()"]
        Step5["Aggregate BPB"] -->|"compute_perplexity.py"| E5["main() logic"]
    end

    E3 -.->|"Writes .p file"| E4
```
Sources: [lm_perplexity/utils.py:46-46](), [lm_perplexity/models.py:18-18](), [lm_perplexity/save_lm_perplexity_data.py:21-21](), [lm_perplexity/compute_perplexity.py:17-40]()

### Key Components Table

| Module | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| `models.py` | Model Abstraction | `LM`, `GPT2LM`, `GPT3LM`, `create_model()` |
| `save_lm_perplexity_data.py` | Log-Prob Extraction | `compute_perplexity_data()`, `main()` |
| `compute_perplexity.py` | Statistical Aggregation | `main()` |
| `utils.py` | Algorithmic Helpers | `get_rolling_token_windows()`, `WaitBlocker` |

Sources: [lm_perplexity/models.py:12-104](), [lm_perplexity/save_lm_perplexity_data.py:21-65](), [lm_perplexity/compute_perplexity.py:17-68](), [lm_perplexity/utils.py:10-98]()

---

