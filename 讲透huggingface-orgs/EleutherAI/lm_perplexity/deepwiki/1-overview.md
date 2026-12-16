<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm_perplexity · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODEOWNERS](CODEOWNERS)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



The `lm_perplexity` repository provides a standardized framework for benchmarking Large Language Models (LLMs) using the Pile dataset. It is designed to evaluate both local models (via HuggingFace `transformers`) and remote models (via the OpenAI API) by calculating perplexity and bits-per-byte (BPB) metrics.

The system is built around a **two-stage pipeline** that separates the computationally expensive process of model inference from the final metric calculation. This separation ensures that raw log-probabilities can be cached and re-analyzed without re-running the model.

### System Purpose
- **Standardized Benchmarking**: Provides canonical document indices in `assets/` to ensure reproducible evaluations across different models on the Pile [README.md:38-40]().
- **Multi-Backend Support**: Supports local GPU-based inference for GPT-2 models and API-based inference for GPT-3 models [README.md:7-36]().
- **Efficiency**: Implements a rolling window tokenization strategy to handle long documents within fixed context windows [lm_perplexity/utils.py:12-48]().

### Core Components

The codebase is organized into a library for core logic, a set of configuration presets, and data assets for reproducibility.

| Component | Responsibility |
| :--- | :--- |
| **`lm_perplexity/`** | Core Python package containing model backends, inference logic, and metric computation scripts [README.md:11-35](). |
| **`preset_configs/`** | JSON configurations for specific model versions (e.g., `gpt2_xl`, `gpt3_davinci`) [README.md:12-28](). |
| **`assets/`** | Pre-computed document indices for the Pile's test set splits [README.md:40-40](). |
| **`scripts/`** | Auxiliary utilities for data preparation and exporting test splits. |

### Data Flow: From Text to Metrics

The following diagram illustrates how raw text data is transformed into final perplexity scores through the system's primary entities.

**Entity Mapping: Natural Language to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Text (The Pile)"]
        B["Log-Probabilities"]
        C["Perplexity / BPB"]
    end

    subgraph "Code Entity Space"
        D["lm_dataformat.Reader"]
        E["LM.get_perplexity_data()"]
        F["compute_perplexity.py"]
        G[".p (Intermediate Pickle)"]
        H["perplexity.json"]
    end

    A --> D
    D --> E
    E --> G
    G --> F
    F --> H

    style A fill:none
    style B fill:none
    style C fill:none
```
**Sources:** [lm_perplexity/save_lm_perplexity_data.py:53-102](), [lm_perplexity/compute_perplexity.py:30-61](), [README.md:9-20]()

### Pipeline Architecture

The system enforces a strict separation between data collection and metric aggregation. 

1.  **Inference Stage**: The script `save_lm_perplexity_data.py` (or `run_lm_perplexity.py`) initializes a model backend defined in `models.py`. It streams data using `lm_dataformat`, performs inference, and saves raw log-probabilities to a `.p` file [README.md:10-14]().
2.  **Aggregation Stage**: The script `compute_perplexity.py` reads the `.p` file to calculate the final mathematical results [README.md:17-19]().

**Component Interaction Diagram**
```mermaid
graph LR
    subgraph "Inference Entry Point"
        "save_lm_perplexity_data.py"
    end

    subgraph "Model Backends (models.py)"
        "GPT2LM"
        "GPT3LM"
    end

    subgraph "Metrics"
        "compute_perplexity.py"
    end

    "save_lm_perplexity_data.py" --> "GPT2LM"
    "save_lm_perplexity_data.py" --> "GPT3LM"
    "GPT2LM" --> "Intermediate .p file"
    "GPT3LM" --> "Intermediate .p file"
    "Intermediate .p file" --> "compute_perplexity.py"
```
**Sources:** [lm_perplexity/models.py:34-140](), [lm_perplexity/save_lm_perplexity_data.py:11-47](), [lm_perplexity/compute_perplexity.py:10-28]()

### Further Reading

For more detailed technical information, refer to the following child pages:

- **[Getting Started](#1.1)**: Installation steps and running your first benchmark.
- **[Two-Stage Pipeline Architecture](#1.2)**: Detailed breakdown of the intermediate data format and the rationale behind the split-execution design.
- **Core Library**: Deep dives into [Model Backends (models.py)](#2.1), [Inference Entry Point (save_lm_perplexity_data.py)](#2.2), and [Metric Computation (compute_perplexity.py)](#2.3).
- **[Model Configuration (preset_configs/)](#3)**: How to use and customize `preset_configs/`.
- **[Dataset Assets and Subsample Indices (assets/)](#4)**: Understanding the Pile subsample indices and reproducibility.

---

