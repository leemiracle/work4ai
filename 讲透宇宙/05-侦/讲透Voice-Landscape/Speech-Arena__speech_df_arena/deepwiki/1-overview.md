<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)

</details>



Speech DF Arena is a technical framework designed to evaluate the generalizability of State-of-the-Art (SOTA) speech deepfake detection systems. As machine-generated speech evolves rapidly, this toolkit provides a standardized environment to benchmark multiple countermeasure models across diverse datasets using consistent metrics such as Equal Error Rate (EER), F1 score, and accuracy.

The system is built on **PyTorch Lightning** and supports a variety of model architectures, ranging from raw-waveform processing to Self-Supervised Learning (SSL) backbones.

### System Context Diagram
The following diagram illustrates how the toolkit bridges the gap between raw audio datasets and comparative model performance metrics.

**Speech DF Arena Architecture**
```mermaid
graph TD
    subgraph "Input Layer"
        A["Audio Datasets (WAV)"] --> B["Protocol Files (.csv)"]
        B --> C["Dataset_Eval (utils/datamodule.py)"]
    end

    subgraph "Core Execution (Code Entity Space)"
        D["evaluate.py (CLI)"] --> E["evaluate_across_models_across_datasets"]
        E --> F["ModelFactory (Models/model_factory.py)"]
        F --> G["LightningModule (Models/)"]
        E --> H["Trainer (pytorch_lightning)"]
    end

    subgraph "Evaluation & Output"
        H --> I["Score Files (.txt)"]
        I --> J["compute_metrics (utils/metrics.py)"]
        J --> K["Summary JSON (logs/summary_TIMESTAMP.json)"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style J stroke-width:2px
```
**Sources:** [README.md:3-7](), [evaluate.py:12-40](), [utils/evaluation_helper.py:16-105]()

---

## Key Concepts

### 1. Standardized Protocols
To ensure interoperability between different datasets (e.g., ASVSpoof, ADD, FakeOrReal), the system uses a unified CSV format. Each protocol file maps absolute file paths to a binary label (`spoof` or `bonafide`). This abstraction allows the `Dataset_Eval` class to load data regardless of the original dataset's directory structure.
*   **File Path:** `protocol_files/*.csv`
*   **For details, see [Data Layer](#3)**.

### 2. Model Zoo & Factory
The toolkit implements a `ModelFactory` pattern to instantiate various detection architectures. Models are categorized into:
*   **Raw-Waveform Models:** Processes audio directly (e.g., `aasist.py`, `rawnet_2.py`).
*   **SSL-Based Models:** Leverages pre-trained backbones like XLSR-300M (e.g., `xlsr_sls.py`, `tcm_add.py`).
*   **For details, see [Model Zoo](#4)**.

### 3. Orchestration and Metrics
The evaluation is orchestrated by `evaluate_across_models_across_datasets`, which iterates through the cross-product of requested models and datasets. It produces raw score files, which are then processed by the `metrics.py` engine to calculate:
*   **Average Results:** Mean metrics across all datasets for a specific model.
*   **Pooled Results:** Metrics calculated by aggregating scores across all datasets to determine a global threshold.
*   **For details, see [Evaluation Pipeline](#2)**.

---

## High-Level Component Mapping

The following diagram maps high-level system operations to specific code entities within the repository.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Orchestration"
        Entry["evaluate.py"] -- "calls" --> Helper["utils/evaluation_helper.py"]
    end

    subgraph "Data Handling"
        Helper -- "instantiates" --> DM["utils/datamodule.py:DataModule"]
        DM -- "uses" --> DS["utils/datamodule.py:Dataset_Eval"]
    end

    subgraph "Model Logic"
        Helper -- "requests" --> Factory["Models/model_factory.py:ModelFactory"]
        Factory -- "loads" --> M["Models/*.py"]
    end

    subgraph "Analysis"
        Helper -- "invokes" --> Met["utils/metrics.py:compute_metrics"]
        Entry -- "invokes" --> Pool["utils/metrics.py:compute_pooled_eer"]
    end
```
**Sources:** [evaluate.py:28-33](), [utils/evaluation_helper.py:16-20](), [Models/model_factory.py:7-15]()

---

## Child Pages

### [Getting Started](#1.1)
Detailed instructions for setting up the environment. This includes configuring `DF_ARENA_CHECKPOINTS_DIR` and `DF_ARENA_PROTOCOL_FILES_DIR`, and using `download.sh` to fetch datasets and model weights.
*   **Sources:** [README.md:65-82](), [evaluate.py:8-10]()

### [Requirements & Specification](#1.2)
Documentation regarding the `Req.pdf` specification, which serves as the technical source of truth for the system's expected behavior and mathematical definitions for metrics.
*   **Sources:** [Wiki Table of Contents]()

---

## Quick Reference: CLI Usage
The primary entry point is `evaluate.py`. It requires specific environment variables to be exported before execution.

```bash
# Example Execution
python evaluate.py --models aasist wavlm_ecapa \
                   --protocol_files asvspoof_2019 asvspoof_2024 \
                   --batch_size 64 \
                   --fix_length \
                   --num_workers 8
```
**Sources:** [README.md:85-95](), [evaluate.py:12-26]()

---

