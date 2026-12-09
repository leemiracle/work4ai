# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_download.sh](data_download.sh)
- [evaluate.py](evaluate.py)

</details>



The **Speech DF Arena** toolkit is a standardized evaluation framework designed to benchmark state-of-the-art (SOTA) speech deepfake detection models across diverse datasets. It provides a unified interface to compute metrics such as Equal Error Rate (EER), F1-score, and Accuracy, ensuring comparability across different architectures and data distributions [README.md:1-5]().

## Environment Setup

The system relies on two primary environment variables to locate model weights and dataset metadata. These must be exported before running the evaluation scripts.

| Variable | Description | Default Value (Fallback) |
| :--- | :--- | :--- |
| `DF_ARENA_CHECKPOINTS_DIR` | Directory containing `.pt` or `.pth` model weights. | `/data/code/df_arena_stuff/checkpoints/checkpoints` |
| `DF_ARENA_PROTOCOL_FILES_DIR` | Directory containing standardized `.csv` protocol files. | `/data/code/df_arena_stuff/protocol_files` |

### Configuration Commands
```bash
export DF_ARENA_CHECKPOINTS_DIR='path/to/checkpoint/dir'
export DF_ARENA_PROTOCOL_FILES_DIR='path/to/protocol/dir'
```
[README.md:67-71](), [evaluate.py:9-10]()

### Checkpoint Requirements
Model checkpoints must be named to match their respective implementation files in the `./Models` directory (e.g., `xlsr_sls.pt`, `tcm.pth`) [README.md:72](). 
**Note:** Models utilizing Self-Supervised Learning (SSL) backbones, specifically `XLSR-SLS`, `TCM`, and `Wav2Vec2-AASIST`, require the Wav2vec2 XLSR checkpoint to be present in the checkpoints directory named exactly as `xlsr2_300m.pt` [README.md:75-77]().

**Sources:** [README.md:67-77](), [evaluate.py:8-10]()

---

## Data Acquisition & Preparation

The toolkit supports a wide array of datasets including ASVSpoof (2019, 2021, 2024), ADD (2022, 2023), and "In the Wild" [README.md:11-26]().

### 1. Downloading Datasets
Use the provided shell script to fetch the raw data from various repositories (Zenodo, GitHub, etc.):
```bash
bash data_download.sh
```
[data_download.sh:1-14]()

### 2. Standardizing Protocols
To ensure the `evaluate.py` script can process these datasets, you must create protocol files in a standardized CSV format within your `DF_ARENA_PROTOCOL_FILES_DIR`. These files must use absolute paths [README.md:30-42]().

**Protocol Schema (`protocol.csv`):**
| Column | Description |
| :--- | :--- |
| `file_name` | Absolute path to the audio file. |
| `label` | Must be either `spoof` or `bonafide`. |

[README.md:35-41]()

**Sources:** [README.md:11-44](), [data_download.sh:1-14]()

---

## System Architecture: Setup to Execution

The following diagram illustrates the relationship between the environment configuration, the filesystem, and the `evaluate.py` entry point.

### Setup and Configuration Flow
```mermaid
graph TD
    subgraph "Environment_Variables"
        ENV_CP["DF_ARENA_CHECKPOINTS_DIR"]
        ENV_PROTO["DF_ARENA_PROTOCOL_FILES_DIR"]
    end

    subgraph "Filesystem_Storage"
        CKPT_DIR["Checkpoints Directory"]
        PROTO_DIR["Protocol Directory"]
        XLSR_FILE["xlsr2_300m.pt"]
        MODEL_PT["{model_name}.pt"]
        PROTO_CSV["{dataset_name}.csv"]
    end

    subgraph "Execution_Logic"
        EVAL_PY["evaluate.py"]
        EV_HELPER["evaluate_across_models_across_datasets"]
    end

    ENV_CP -->|Resolves to| CKPT_DIR
    ENV_PROTO -->|Resolves to| PROTO_DIR
    
    CKPT_DIR -->|Contains| MODEL_PT
    CKPT_DIR -->|Contains| XLSR_FILE
    PROTO_DIR -->|Contains| PROTO_CSV

    EVAL_PY -->|Reads Vars| ENV_CP
    EVAL_PY -->|Reads Vars| ENV_PROTO
    EVAL_PY -->|Calls| EV_HELPER
```
**Sources:** [evaluate.py:9-30](), [README.md:67-77]()

---

## Running Your First Evaluation

Evaluation is performed via `evaluate.py`. The script orchestrates the loading of models, iteration over protocol files, and metric calculation [evaluate.py:12-30]().

### Basic Usage
```bash
python evaluate.py --models aasist wavlm_ecapa \
                   --protocol_files asvspoof_2019 asvspoof_2024 \
                   --batch_size 64 \
                   --fix_length \
                   --num_workers 8
```
[README.md:89-95]()

### CLI Arguments
| Argument | Type | Description |
| :--- | :--- | :--- |
| `--models` | list | Space-separated list of models or `all`. Valid choices are derived from filenames in `./Models` [evaluate.py:18-20](). |
| `--protocol_files` | list | Space-separated list of protocol names (without `.csv`) or `all` [evaluate.py:14-16](). |
| `--batch_size` | int | Number of samples per forward pass [evaluate.py:17](). |
| `--fix_length` | flag | Trims/pads audio to exactly 4 seconds (16kHz * 4 = 64,000 samples) [evaluate.py:21-22](). |
| `--device` | str | Execution device (default: `cuda`) [evaluate.py:23](). |

### Data Flow: Evaluation Orchestration
This diagram bridges the CLI arguments to the internal processing logic within `evaluate.py` and `utils/evaluation_helper.py`.

```mermaid
graph LR
    subgraph "CLI_Input"
        ARGS["argparse.Namespace"]
        TIMESTAMP["TIMESTAMP (YYYYMMDD_HHMMSS)"]
    end

    subgraph "Orchestration_Logic"
        MAIN["main()"]
        EV_HELPER["evaluate_across_models_across_datasets"]
        POOL_EER["compute_pooled_eer"]
    end

    subgraph "Output_Artifacts"
        LOGS["./logs/"]
        SCORES["./scores/"]
        SUMMARY["summary_{TIMESTAMP}.json"]
    end

    ARGS --> MAIN
    TIMESTAMP --> MAIN
    MAIN -->|args, TIMESTAMP, dirs| EV_HELPER
    EV_HELPER -->|results_avg| POOL_EER
    POOL_EER -->|results_pooled| MAIN
    MAIN -->|Writes JSON| SUMMARY
    EV_HELPER -.->|Generates| LOGS
    EV_HELPER -.->|Generates| SCORES
```
**Sources:** [evaluate.py:1-41](), [README.md:108]()

### Output and Results
Running the evaluation generates two primary outputs:
1.  **Score Files:** Per-model and per-dataset scores saved in `./scores/{TIMESTAMP}/` [README.md:108]().
2.  **Summary JSON:** A comprehensive log at `./logs/summary_{TIMESTAMP}.json` containing both **Average** results (mean metrics across datasets) and **Pooled** results (metrics computed using a global threshold across all involved datasets) [evaluate.py:32-40](), [README.md:108]().

**Sources:** [evaluate.py:28-40](), [README.md:83-108]()

---

# Page: Requirements & Specification

# Requirements & Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Req.pdf](Req.pdf)

</details>



The Speech DF Arena project is governed by a formal specification document, `Req.pdf`, which serves as the technical source-of-truth for system requirements, evaluation protocols, and architectural constraints. This page details the role of this document, the toolchain used for its generation, and how its specifications are translated into the codebase.

## The Specification Document (Req.pdf)

`Req.pdf` is the central design document for the Speech Deepfake Arena. It defines the mathematical foundations of the metrics used (e.g., Equal Error Rate), the exact configuration of the 14 evaluation protocols, and the expected behavior of the augmentation pipelines.

### Role in the Development Lifecycle
1.  **Source of Truth**: Any discrepancy between the implementation in `evaluate.py` or `metrics.py` and the `Req.pdf` is treated as a bug.
2.  **Protocol Definition**: The document specifies the datasets (ASVSpoof, ADD, etc.) and the logic for the CSV files found in the `protocol_files/` directory.
3.  **Metric Standardization**: It provides the formal definitions for pooled EER and DET curve calculations implemented in `utils/metrics.py`.

### Technical Stack & Toolchain
The document is authored in LaTeX and compiled using the `pdfTeX` engine. The binary content of the PDF indicates a linearized structure optimized for fast web viewing.

| Component | Technology |
| :--- | :--- |
| **Authoring** | LaTeX |
| **Compiler** | pdfTeX-1.40.21 |
| **Format** | PDF-1.5 (Linearized) |
| **Objects** | FlateDecode stream compression |

**Sources:**
- [Req.pdf:1-4]() (PDF Header and Linearization)
- [Req.pdf:18-22]() (Object Streams and Compression)

---

## Data Flow: From Specification to Code

The requirements defined in the documentation are mapped to specific Python entities. The following diagram illustrates how "Natural Language Requirements" from the PDF are bridged into the "Code Entity Space."

### System Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (Req.pdf)"
        R1["Protocol Definitions"]
        R2["Metric Formulas (EER/F1)"]
        R3["Augmentation Logic"]
    end

    subgraph "Code Entity Space"
        C1["protocol_files/*.csv"]
        C2["utils/metrics.py"]
        C3["utils/augmentation_utils/"]
        C4["evaluate.py"]
    end

    R1 -.->|Implemented as| C1
    R2 -.->|Calculated in| C2
    R3 -.->|Logic in| C3
    C1 & C2 & C3 -->|Orchestrated by| C4
```

**Sources:**
- [Req.pdf:1-22]() (General Document Structure)

---

## Implementation Details

The codebase translates the PDF's static requirements into a dynamic evaluation pipeline. Key classes and functions are strictly aligned with the document's specifications.

### Metric Alignment
The mathematical requirements for deepfake detection performance are encapsulated in `utils/metrics.py`.

| Req.pdf Concept | Code Implementation | Function/Class |
| :--- | :--- | :--- |
| **Equal Error Rate** | `compute_eer` | `[utils/metrics.py:46-63]()` |
| **DET Curve** | `compute_det_curve` | `[utils/metrics.py:65-80]()` |
| **Pooled Scoring** | `compute_pooled_eer` | `[utils/metrics.py:32-44]()` |
| **F1 & Accuracy** | `compute_f1_accuracy` | `[utils/metrics.py:82-104]()` |

### Protocol Enforcement
The specification defines how audio samples are categorized. This is enforced by the `Dataset_Eval` class which parses the CSV protocols defined in the requirements.

```mermaid
sequenceDiagram
    participant PDF as Req.pdf Specification
    participant CSV as protocol_files/
    participant DS as Dataset_Eval (datamodule.py)
    
    PDF->>CSV: Define schema (file_name, label)
    CSV->>DS: Load paths and ground truth
    DS->>DS: Apply 4s padding (pad function)
```

**Sources:**
- [utils/metrics.py:32-104]() (Metric implementation)
- [utils/datamodule.py:53-115]() (Dataset loading and padding logic)

---

## Toolchain & Metadata

The `Req.pdf` file contains metadata identifying the production environment, ensuring that the documentation can be reproduced or updated consistently with the project's evolution.

### PDF Metadata Analysis
The document uses standard PDF objects to manage cross-references and page resources, ensuring that the technical diagrams and formulas are rendered correctly across different viewers.

| Property | Value |
| :--- | :--- |
| **PDF Version** | 1.5 |
| **Linearized** | Yes (Optimized for web) |
| **Root Object** | `9 0 obj` |
| **Pages Tree** | `39 0 R` |

**Sources:**
- [Req.pdf:4-5]() (Linearization and object counts)
- [Req.pdf:14-16]() (Catalog and Page Mode)
- [Req.pdf:30-32]() (MediaBox and Resource definitions)

---

# Page: Evaluation Pipeline

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)

</details>



The **Evaluation Pipeline** in Speech DF Arena is a standardized workflow designed to benchmark Deepfake Detection (DF) models across multiple datasets consistently. It automates the process from model loading and data streaming to score generation and statistical metric calculation.

The pipeline is structured into three distinct layers:
1.  **CLI Layer**: Handles user configuration and environment setup.
2.  **Orchestration Layer**: Manages the cross-product execution of models against protocol files.
3.  **Metrics Layer**: Processes raw model outputs into standardized performance indicators (EER, F1, Accuracy).

### Pipeline Architecture

The following diagram illustrates the flow of data and control through the system's primary code entities.

**End-to-End Evaluation Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        A["evaluate.py"] -->|"parse_args()"| B["Config & TIMESTAMP"]
    end

    subgraph "Orchestration Layer (evaluation_helper.py)"
        B --> C["evaluate_across_models_across_datasets()"]
        C --> D["ModelFactory.get_model()"]
        C --> E["DataModule (PyTorch Lightning)"]
        D --> F["trainer.test()"]
        E --> F
        F -->|"Write Scores"| G["/scores/scores_TIMESTAMP/"]
    end

    subgraph "Metrics Layer (metrics.py)"
        G --> H["compute_metrics()"]
        H --> I["compute_pooled_eer()"]
        I --> J["summary_TIMESTAMP.json"]
    end
```
**Sources:** [evaluate.py:12-41](), [utils/evaluation_helper.py:19-83](), [utils/metrics.py:7-30]()

---

### 1. CLI Entry Point (`evaluate.py`)

The pipeline begins with `evaluate.py`, which serves as the primary interface for the toolkit. It is responsible for resolving system paths via environment variables (such as `DF_ARENA_CHECKPOINTS_DIR` and `DF_ARENA_PROTOCOL_FILES_DIR`) and generating a unique `TIMESTAMP` for the evaluation session [evaluate.py:8-10]().

Users specify which models and datasets to evaluate using CLI flags. The script aggregates results from the orchestration layer and produces a final `summary_TIMESTAMP.json` file in the `logs/` directory [evaluate.py:36-40]().

For details on arguments and environment variables, see **[CLI Entry Point (evaluate.py)](#2.1)**.

**Sources:** [evaluate.py:1-45]()

---

### 2. Evaluation Orchestrator (`evaluation_helper.py`)

The `evaluate_across_models_across_datasets` function acts as the central controller. It implements a nested loop that iterates through every requested model and every specified protocol file [utils/evaluation_helper.py:43-50]().

Key responsibilities include:
*   **Model Initialization**: Using `ModelFactory` to dynamically load model architectures and their corresponding weights from the checkpoints directory [utils/evaluation_helper.py:46-48]().
*   **Data Handling**: Initializing the `DataModule` for each protocol, which handles 16kHz resampling and optional 4-second fixed-length trimming [utils/evaluation_helper.py:69-71]().
*   **Execution**: Leveraging the `pytorch_lightning.Trainer` to run the inference loop (`trainer.test`), which outputs raw detection scores to disk [utils/evaluation_helper.py:76]().

For details on the execution loop and path management, see **[Evaluation Orchestrator (evaluation_helper.py)](#2.2)**.

**Sources:** [utils/evaluation_helper.py:19-83]()

---

### 3. Metrics Engine (`metrics.py`)

Once a model completes inference on a dataset, the pipeline invokes the Metrics Engine. This component aligns the raw scores generated by the model with the ground-truth labels provided in the protocol CSV files [utils/evaluation_helper.py:78]().

The engine calculates:
*   **Equal Error Rate (EER)**: The primary metric for detection performance.
*   **Pooled EER**: An aggregate metric calculated across all evaluated datasets to provide a "global" performance score [evaluate.py:30]().
*   **F1 & Accuracy**: Computed at the EER threshold.

For details on the statistical calculations and pandas-based data alignment, see **[Metrics Engine (metrics.py)](#2.3)**.

**Sources:** [utils/metrics.py:7-30](), [evaluate.py:30]()

---

### Summary of Component Interactions

| Component | Input | Output | Code Entity |
| :--- | :--- | :--- | :--- |
| **CLI** | User Arguments | Config Object & Timestamp | `evaluate.py` [evaluate.py:12-26]() |
| **Model Loader** | Model Name | LightningModule Instance | `ModelFactory.get_model` [utils/evaluation_helper.py:47]() |
| **Data Loader** | Protocol CSV | PyTorch DataLoader | `DataModule` [utils/evaluation_helper.py:69]() |
| **Inference** | Model & Data | `.txt` Score Files | `trainer.test` [utils/evaluation_helper.py:76]() |
| **Metrics** | Score Files & Protocols | `.json` Summary | `compute_metrics` [utils/metrics.py:7-30]() |

**Sources:** [evaluate.py:1-45](), [utils/evaluation_helper.py:1-83]()

---

# Page: CLI Entry Point (evaluate.py)

# CLI Entry Point (evaluate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)

</details>



The `evaluate.py` script serves as the primary command-line interface (CLI) for the Speech DF Arena toolkit. It orchestrates the evaluation process by parsing user configurations, resolving environment paths, and invoking the core evaluation logic to compute metrics across various models and datasets.

### Purpose and Scope
`evaluate.py` acts as a thin wrapper around the orchestration logic defined in `utils/evaluation_helper.py`. Its primary responsibilities include:
1.  **Argument Parsing**: Validating and collecting user inputs regarding models, protocols, and hardware utilization [evaluate.py:13-26]().
2.  **Environment Resolution**: Determining where model checkpoints and protocol CSV files are located via environment variables [evaluate.py:9-10]().
3.  **Session Management**: Generating a unique `TIMESTAMP` to organize output logs and score files [evaluate.py:8]().
4.  **Result Aggregation**: Triggering the computation of both per-dataset averages and pooled metrics, then persisting them to a summary JSON file [evaluate.py:28-40]().

---

### Argument Parsing and Validation

The script uses `argparse` to define the interface. Several arguments dynamically populate their allowed choices by inspecting the filesystem at runtime.

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--protocol_files` | `str` (nargs+) | **Required** | Space-separated protocol names (e.g., `asvspoof_2019`) or `all`. Choices are derived from `.csv` files in `PROTOCOL_FILES_DIR` [evaluate.py:14-16](). |
| `--models` | `str` (nargs+) | **Required** | Space-separated model names (e.g., `aasist`) or `all`. Choices are derived from `.py` files in `./Models` [evaluate.py:18-20](). |
| `--batch_size` | `int` | `32` | Number of samples per forward pass [evaluate.py:17](). |
| `--fix_length` | `flag` | `False` | If set, trims/pads audio to exactly 4 seconds (16kHz * 4s = 64,000 samples) [evaluate.py:21-22](). |
| `--device` | `str` | `cuda` | Target device for PyTorch (e.g., `cuda`, `cpu`, `mps`) [evaluate.py:23](). |
| `--num_workers` | `int` | `2` | Number of DataLoader worker processes [evaluate.py:24](). |

**Sources:** [evaluate.py:12-26](), [README.md:98-106]()

---

### Environment Variable Resolution

The script relies on two critical environment variables to locate assets. If these are not set in the shell, it defaults to hardcoded paths (likely specific to the development environment).

*   **`DF_ARENA_CHECKPOINTS_DIR`**: Path to the directory containing `.pt` or `.pth` model weights. The filenames must match the model names defined in `./Models/` (e.g., `xlsr_sls.pt`) [evaluate.py:9](), [README.md:72]().
*   **`DF_ARENA_PROTOCOL_FILES_DIR`**: Path to the directory containing standardized protocol CSV files [evaluate.py:10](), [README.md:73]().

**Sources:** [evaluate.py:9-10](), [README.md:67-73]()

---

### Implementation Data Flow

The following diagram illustrates how `evaluate.py` transforms CLI inputs into the final JSON summary, highlighting the interaction between the script and the orchestration modules.

**CLI Execution Flow**
```mermaid
graph TD
    START["evaluate.py (main)"] --> PARSE["argparse.ArgumentParser"]
    PARSE --> ENV["Resolve Environment Variables<br/>(CHECKPOINTS_DIR, PROTOCOL_FILES_DIR)"]
    ENV --> TS["Generate TIMESTAMP<br/>(YYYYMMDD_HHMMSS)"]
    
    TS --> ORCHESTRATE["evaluate_across_models_across_datasets()"]
    subgraph "Orchestration Layer (utils/evaluation_helper.py)"
        ORCHESTRATE --> LOOP["Model x Protocol Loop"]
    end
    
    ORCHESTRATE --> AVG_RES["results_avg (Per-dataset metrics)"]
    AVG_RES --> POOL["compute_pooled_eer()"]
    
    subgraph "Metrics Engine (utils/metrics.py)"
        POOL --> GLOBAL_EER["Compute Global Threshold EER"]
    end
    
    GLOBAL_EER --> FINAL_DICT["Construct Results Dictionary"]
    FINAL_DICT --> SAVE["Save to logs/summary_{TIMESTAMP}.json"]
```
**Sources:** [evaluate.py:8-10](), [evaluate.py:28-40](), [utils/evaluation_helper.py:3-3]()

---

### Output Generation

The script produces a comprehensive summary of the evaluation session.

#### 1. TIMESTAMP Generation
A `TIMESTAMP` is generated at the start of execution using `datetime.now().strftime("%Y%m%d_%H%M%S")` [evaluate.py:8](). This string is used to:
*   Create unique subdirectories in `./logs/` and `./scores/` (via the orchestrator).
*   Name the final summary JSON file [evaluate.py:36]().

#### 2. Summary JSON Format
The final output is saved to `logs/summary_{TIMESTAMP}.json` [evaluate.py:36-40](). It contains two primary keys:
*   `Average`: The raw results returned by the orchestrator, typically structured by model and then by dataset [evaluate.py:32]().
*   `Pooled`: Results calculated by `compute_pooled_eer`, which aggregates scores across all datasets in the run to find a global threshold [evaluate.py:30-33](), [README.md:108]().

**Execution Context to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["CLI Input"]
        B["Execution Session"]
        C["Final Report"]
    end

    subgraph "Code Entity Space"
        A --> ARGS["args (argparse.Namespace)"]
        B --> TS["TIMESTAMP (str)"]
        C --> JSON["summary_{TIMESTAMP}.json"]
    end

    ARGS -- "Passed to" --> EVAL_FUNC["evaluate_across_models_across_datasets"]
    TS -- "Passed to" --> EVAL_FUNC
    EVAL_FUNC -- "Returns" --> AVG_DICT["results_avg"]
    AVG_DICT -- "Inputs to" --> POOL_FUNC["compute_pooled_eer"]
    POOL_FUNC -- "Returns" --> POOLED_DICT["results_pooled"]
```
**Sources:** [evaluate.py:8-8](), [evaluate.py:29-30](), [evaluate.py:36-40]()

---
**Sources:**
* [evaluate.py:1-45]()
* [README.md:67-108]()
* [utils/evaluation_helper.py:3-3]()
* [utils/metrics.py:6-6]()

---

# Page: Evaluation Orchestrator (evaluation_helper.py)

# Evaluation Orchestrator (evaluation_helper.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/model_factory.py](Models/model_factory.py)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)

</details>



The `evaluation_helper.py` module serves as the central orchestration engine for the Speech DF Arena. It manages the execution flow of evaluating multiple DeepFake detection models across various datasets, handling model instantiation, data pipeline setup, and result aggregation.

## The `evaluate_across_models_across_datasets` Function

The primary entry point for orchestration is `evaluate_across_models_across_datasets` [utils/evaluation_helper.py:19-83](). This function implements a nested loop architecture that iterates through a cartesian product of models and protocol files.

### Logic Flow and Data Management
1.  **Dynamic Discovery**: If the user specifies `all` for models or protocols, the function dynamically scans the `./Models` directory and the `protocol_files_dir` to populate the execution list [utils/evaluation_helper.py:32-41]().
2.  **Trainer Configuration**: A single `pytorch_lightning.Trainer` instance is initialized with the hardware device specified in `args.device` [utils/evaluation_helper.py:30-30]().
3.  **Nested Execution**:
    *   **Outer Loop (Models)**: For each model, it discovers the corresponding checkpoint in `checkpoints_dir` based on a prefix match [utils/evaluation_helper.py:46-46]().
    *   **Inner Loop (Protocols)**: For each dataset protocol, it configures a dedicated `DataModule`, output score file, and log file [utils/evaluation_helper.py:50-71]().
4.  **Result Aggregation**: After each inner loop iteration, metrics are computed via `compute_metrics` and stored in a nested dictionary `results_dict[model][protocol]` [utils/evaluation_helper.py:78-81]().

### System Orchestration Diagram
The following diagram illustrates how the orchestrator bridges high-level evaluation requests to specific code entities.

**Orchestration Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Evaluation Request"]
        B["Model Checkpoint"]
        C["Dataset Protocol"]
        D["Performance Metrics"]
    end

    subgraph "Code Entity Space"
        A --> E["evaluate_across_models_across_datasets()"]
        E --> F["ModelFactory.get_model()"]
        F --> B
        E --> G["DataModule"]
        G --> C
        E --> H["trainer.test()"]
        H --> I["compute_metrics()"]
        I --> D
    end

    subgraph "File System"
        B --- J["DF_ARENA_CHECKPOINTS_DIR"]
        C --- K["DF_ARENA_PROTOCOL_FILES_DIR"]
        D --- L["results_dict"]
    end
```
Sources: [utils/evaluation_helper.py:19-83](), [Models/model_factory.py:3-15]()

## Model Discovery and Instantiation

The orchestrator utilizes dynamic checkpoint discovery and the `ModelFactory` pattern to load models without hardcoding paths.

*   **Checkpoint Resolution**: The script assumes checkpoints are named starting with the model name. It uses `os.listdir(checkpoints_dir)` and filters by `i.startswith(model)` to locate the `.pth` or `.ckpt` file [utils/evaluation_helper.py:46-46]().
*   **ModelFactory Integration**: The `ModelFactory.get_model` method uses `importlib` to dynamically load the specific model module from the `Models/` package and calls its `load_model` hook [Models/model_factory.py:5-13]().
*   **Score File Injection**: Because the `test_step` of the models is responsible for writing scores to disk, the orchestrator updates the `_model.out_score_file_name` property dynamically for every protocol iteration [utils/evaluation_helper.py:52-53]().

Sources: [utils/evaluation_helper.py:46-53](), [Models/model_factory.py:1-15]()

## Execution Environment and Logging

The orchestrator manages the execution environment to ensure reproducibility and clean output.

### Trainer and Seed Management
*   **Global Seed**: A fixed seed of `42` is set via `pl.seed_everything` to ensure deterministic behavior across workers [utils/evaluation_helper.py:14-16]().
*   **Output Redirection**: To prevent console clutter during large-scale evaluations, `stdout` is redirected to a protocol-specific `.log` file during the `trainer.test()` call using `contextlib.redirect_stdout` [utils/evaluation_helper.py:74-76]().

### Path Management
The orchestrator automatically generates and maintains a structured directory hierarchy for outputs:
*   **Scores**: `./scores/scores_{timestamp}/{model}/{protocol}.txt` [utils/evaluation_helper.py:52-52]()
*   **Logs**: `./logs/logs_{timestamp}/{model}/{protocol}.log` [utils/evaluation_helper.py:59-59]()

### Evaluation Data Flow
The diagram below shows the movement of data from the protocol CSV through the model to the final metrics dictionary.

**Data Flow: Protocol to Metrics**
```mermaid
sequenceDiagram
    participant H as evaluation_helper.py
    participant D as DataModule
    participant T as pl.Trainer
    participant M as Model Instance
    participant S as Score File (.txt)
    participant E as metrics.py

    H->>D: init(protocol_path, fix_length)
    H->>M: set out_score_file_name
    H->>T: trainer.test(_model, datamodule)
    T->>M: test_step(batch)
    M->>S: write (filename, score)
    H->>E: compute_metrics(out_score_file, protocol_path)
    E-->>H: return metrics_dict
    H->>H: Update results_dict[model][protocol]
```
Sources: [utils/evaluation_helper.py:50-81](), [utils/datamodule.py:5-5]()

## Results Structure

The function returns a nested dictionary containing the evaluation results for all processed pairs.

| Level | Key | Value |
| :--- | :--- | :--- |
| **Top Level** | `model_name` (e.g., "aasist") | A dictionary of protocols |
| **Second Level** | `protocol_name` (e.g., "asv_2019") | A dictionary of metrics |
| **Third Level** | Metric Name (e.g., "EER") | The numerical score (float) |

Example structure:
```json
{
  "aasist": {
    "asv_2019": {
      "EER": 0.025,
      "F1": 0.98,
      "Accuracy": 0.97
    }
  }
}
```
Sources: [utils/evaluation_helper.py:28-83]()

---

# Page: Metrics Engine (metrics.py)

# Metrics Engine (metrics.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/metrics.py](utils/metrics.py)

</details>



The Metrics Engine is responsible for processing the raw Countermeasure (CM) scores generated by models and calculating performance statistics. It handles data alignment between prediction files and ground-truth protocol files, implements the Detection Error Tradeoff (DET) curve logic, and computes the Equal Error Rate (EER), F1-score, and Accuracy.

## Data Alignment and Processing

The engine uses `pandas` to ensure that model outputs are correctly mapped to their ground-truth labels. The primary entry point for single-dataset evaluation is `compute_metrics` [utils/metrics.py:96-106]().

### Score-Protocol Joining
The engine performs a join operation between the protocol CSV and the generated score file:
1.  **Protocol Loading**: Loads the protocol file (columns: `file_name`, `label`) and sets `file_name` as the index [utils/metrics.py:108-113]().
2.  **Score Loading**: Loads the space-separated score file (columns: `file_name`, `cm_score`) and sets `file_name` as the index [utils/metrics.py:115-120]().
3.  **Validation**: Ensures every file in the protocol has a corresponding score [utils/metrics.py:122-123]().
4.  **Merging**: Performs a join to create a unified DataFrame [utils/metrics.py:126]().

### Data Flow Diagram: Alignment to Metrics
This diagram illustrates how raw files are transformed into statistical inputs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P_FILE["Protocol CSV File"]
        S_FILE["Model Score TXT File"]
        STATS["Final Metrics (EER, F1)"]
    end

    subgraph "Code Entity Space (utils/metrics.py)"
        protocol_df["protocol_df (DataFrame)"]
        score_df["score_df (DataFrame)"]
        merged_pd["merged_pd (DataFrame)"]
        bonafide_scores["bonafide_scores (np.array)"]
        spoof_scores["spoof_scores (np.array)"]
        
        compute_metrics["compute_metrics()"]
        compute_eer["compute_eer()"]
    end

    P_FILE -->|pd.read_csv| protocol_df
    S_FILE -->|pd.read_csv| score_df
    protocol_df -->|join| merged_pd
    score_df -->|join| merged_pd
    
    merged_pd -->|query label == bonafide| bonafide_scores
    merged_pd -->|query label == spoof| spoof_scores
    
    bonafide_scores --> compute_eer
    spoof_scores --> compute_eer
    compute_eer --> STATS
```
**Sources:** [utils/metrics.py:96-137]()

---

## Core Metric Calculations

The engine implements a standard pipeline for biometric verification metrics, focusing on the trade-off between False Rejection Rate (FRR) and False Acceptance Rate (FAR).

### DET Curve Pipeline
The `compute_det_curve` function generates the data points for the DET curve [utils/metrics.py:5-20]().
- **Label Assignment**: Assigns `1` to target (bonafide) scores and `0` to non-target (spoof) scores [utils/metrics.py:23-25]().
- **Sorting**: Scores are sorted using `mergesort` to maintain stability [utils/metrics.py:28-29]().
- **Cumulative Sums**: It uses `np.cumsum` on sorted labels to efficiently calculate the number of false rejections and false acceptances at every possible threshold [utils/metrics.py:32-35]().

### Equal Error Rate (EER)
The EER is defined as the point where $FRR = FAR$. 
1.  `compute_eer` calls `compute_det_curve` [utils/metrics.py:64-67]().
2.  It calculates the absolute difference between FRR and FAR vectors [utils/metrics.py:68]().
3.  It identifies the `min_index` where this difference is minimized [utils/metrics.py:69]().
4.  The EER is the mean of FRR and FAR at that index, and the threshold is captured for subsequent F1/Accuracy calculations [utils/metrics.py:70-71]().

### F1 and Accuracy at EER
While EER is threshold-independent, the system also reports F1-score and Accuracy using the EER threshold as the decision boundary [utils/metrics.py:73-85]().
- **Threshold Application**: Scores $\ge$ threshold are predicted as bonafide [utils/metrics.py:88]().
- **Scikit-learn Integration**: Uses `f1_score` and `accuracy_score` from `sklearn.metrics` [utils/metrics.py:91-92]().

**Sources:** [utils/metrics.py:5-48](), [utils/metrics.py:50-71](), [utils/metrics.py:73-94]()

---

## Pooled Score Aggregation

The `compute_pooled_eer` function provides a "global" view of model performance across all evaluated datasets [utils/metrics.py:139]().

### Implementation Logic
For a given model, the function:
1.  Iterates through all datasets (score files) in the results dictionary [utils/metrics.py:151]().
2.  Loads and aligns each individual dataset's scores and metadata [utils/metrics.py:156-162]().
3.  **Concatenation**: Aggregates all aligned DataFrames into a single `pooled_df` [utils/metrics.py:167]().
4.  **Side-Effect (Persistence)**: Saves the aggregated data to temporary files: `pooled_scores.txt` and `pooled_metadata.csv` [utils/metrics.py:170-171]().
5.  **Re-computation**: Invokes `compute_metrics` on these temporary pooled files to get aggregate EER and F1 [utils/metrics.py:174-175]().

### Pooled Metric Data Flow
```mermaid
graph LR
    subgraph "Input Collection"
        DS1["Dataset A Scores"]
        DS2["Dataset B Scores"]
        DS3["Dataset C Scores"]
    end

    subgraph "Aggregation (compute_pooled_eer)"
        concat["pd.concat()"]
        save["Save Temporary Files"]
    end

    subgraph "Final Computation"
        cm["compute_metrics()"]
        out["Global Model Performance"]
    end

    DS1 --> concat
    DS2 --> concat
    DS3 --> concat
    concat --> save
    save --> cm
    cm --> out
```
**Sources:** [utils/metrics.py:139-178]()

---

## Summary of Functions

| Function | Purpose | Key Inputs | Key Outputs |
| :--- | :--- | :--- | :--- |
| `compute_det_curve` | Low-level FRR/FAR calculation | `target_scores`, `nontarget_scores` | `frr`, `far`, `thresholds` |
| `compute_eer` | Finds the EER point | `target_scores`, `nontarget_scores` | `eer`, `eer_threshold` |
| `compute_f1_accuracy`| Calculates metrics at a specific threshold | `target_scores`, `nontarget_scores`, `threshold` | `f1`, `accuracy` |
| `compute_metrics` | High-level file-based entry point | `score_file`, `protocol_file` | Dict (EER, Thr, F1, Acc) |
| `compute_pooled_eer` | Aggregates scores across multiple datasets | `resultds_dict`, `TIMESTAMP` | Dict of pooled results per model |

**Sources:** [utils/metrics.py:5-178]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)

</details>



The **Data Layer** in the Speech DF Arena toolkit is responsible for the ingestion, preprocessing, and batching of audio data for model evaluation. It provides a standardized interface that decouples model architectures from specific dataset directory structures by using absolute-path protocol files and a unified PyTorch Lightning `DataModule`.

### High-Level Architecture

The data flow begins with a CSV protocol file, which is processed by a `Dataset_Eval` instance. This dataset handles the loading of raw audio files via `librosa` and applies optional fixed-length padding or trimming. The `DataModule` then wraps this dataset to provide multi-process data loading to the `pl.Trainer`.

#### Data Flow Overview
"Data Layer Component Relationships"
```mermaid
graph TD
    subgraph "Natural Language Space"
        CSV["Protocol CSV (file_name, label)"]
        Audio["Raw Audio Files (.wav, .flac)"]
    end

    subgraph "Code Entity Space"
        DM["DataModule (utils/datamodule.py)"]
        DS["Dataset_Eval (utils/datamodule.py)"]
        COL["collate_fn (utils/datamodule.py)"]
        PAD["pad (utils/datamodule.py)"]
        LOAD["librosa.load (16kHz)"]
    end

    CSV --> DM
    DM --> DS
    DS --> LOAD
    LOAD --> Audio
    DS --> PAD
    DS --> COL
    COL --> BATCH["PyTorch Batch"]
```
Sources: [utils/datamodule.py:1-118](), [utils/evaluation_helper.py:69-76]()

---

### Key Components

#### 3.1 DataModule & Dataset
The core of the data layer is defined in `utils/datamodule.py`. The `Dataset_Eval` class implements the standard PyTorch `Dataset` interface, ensuring all audio is resampled to **16 kHz** upon loading. A critical feature is the `pad()` function, which can be toggled via the `--fix_length` CLI argument to ensure all audio samples are exactly 4 seconds (64,000 samples) long.

For details, see [DataModule & Dataset](#3.1).

#### 3.2 Protocol Files
The toolkit uses a standardized CSV schema to handle diverse datasets (e.g., ASVSpoof, ADD, LibriSeVoc) without requiring specific directory hierarchies. Each protocol file contains two columns: `file_name` (absolute path to the audio) and `label` (`spoof` or `bonafide`). The toolkit currently supports 14 standardized protocols out-of-the-box.

For details, see [Protocol Files](#3.2).

#### 3.3 Audio Augmentation
To test model robustness, the toolkit includes a suite of augmentation utilities located in `utils/augmentation_utils/`. These modules allow for the simulation of real-world acoustic environments and transmission artifacts, including additive noise, RIR-based reverberation, and VoIP codec effects (G.711, Opus).

For details, see [Audio Augmentation](#3.3).

---

### Data Interaction Map

The following diagram illustrates how the `evaluate_across_models_across_datasets` orchestrator initializes the data components and links them to the evaluation loop.

"Orchestrator to Data Layer Integration"
```mermaid
sequenceDiagram
    participant O as evaluation_helper.py
    participant DM as DataModule
    participant DS as Dataset_Eval
    participant T as pl.Trainer

    O->>DM: "Init with protocol_path & fix_length"
    O->>DM: "prepare_data()"
    O->>DM: "setup('test')"
    DM->>DS: "Instantiate Dataset_Eval"
    O->>T: "test(_model, datamodule=data_module)"
    T->>DM: "test_dataloader()"
    DM->>DS: "__getitem__(index)"
    DS->>DS: "pad() to 4s (if fix_length)"
    DS-->>T: "Yields Batch"
```
Sources: [utils/evaluation_helper.py:43-76](), [utils/datamodule.py:73-118]()

### Summary Table: Data Specifications

| Feature | Specification | Code Reference |
| :--- | :--- | :--- |
| **Sampling Rate** | 16,000 Hz | [utils/datamodule.py:46]() |
| **Fixed Duration** | 4 Seconds (64,000 samples) | [utils/datamodule.py:10]() |
| **Labels** | `spoof`, `bonafide` | [README.md:41]() |
| **Protocol Format** | CSV (comma separated) | [README.md:32-38]() |
| **Loading Library** | `librosa` | [utils/datamodule.py:46]() |

Sources: [utils/datamodule.py:1-118](), [README.md:30-45]()

---

# Page: DataModule & Dataset

# DataModule & Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)

</details>



The data layer of the Speech DF Arena is built upon a standardized PyTorch Lightning interface that handles audio loading, preprocessing, and batching. This system ensures that all 11 supported models receive audio data in a consistent format, primarily targeting a 16 kHz sampling rate and optionally enforcing a fixed 4-second duration.

## Data Loading Architecture

The data flow begins with a protocol CSV file and ends with a batched tensor ready for model inference. The system uses `librosa` for robust audio decoding and `pytorch_lightning` to manage the data lifecycle.

### Natural Language to Code Entity Mapping: Data Flow

The following diagram maps the conceptual stages of audio processing to the specific classes and functions in the codebase.

**Audio Processing Pipeline**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Protocol CSV (file_name, label)"] --> B["DataModule"]
        B --> C["Dataset_Eval"]
    end

    subgraph "Preprocessing (Dataset_Eval)"
        C --> D["librosa.load (sr=16000)"]
        D --> E["pad() function"]
        E --> F["Tensor Conversion"]
    end

    subgraph "Batching (DataModule)"
        F --> G["collate_fn"]
        G --> H["DataLoader (Test Set)"]
    end

    H --> I["Model test_step()"]

    style A stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [utils/datamodule.py:1-125](), [utils/evaluation_helper.py:69-76]()

---

## Dataset_Eval Class

The `Dataset_Eval` class is the core PyTorch `Dataset` implementation. It is responsible for mapping indices to audio samples based on the provided protocol file.

### Key Implementation Details
- **Protocol Parsing**: It reads CSV files containing two columns: `file_name` (path to audio) and `label` (bonafide/spoof) [utils/datamodule.py:12-14]().
- **Audio Loading**: Audio is loaded using `librosa.load` with a forced sampling rate of 16,000 Hz [utils/datamodule.py:27-28]().
- **Fixed-Length Trimming**: If the `fix_length` flag is enabled, the `pad()` function is called to ensure the waveform is exactly 64,000 samples (4 seconds at 16 kHz) [utils/datamodule.py:29-30]().

### The pad() Function
The `pad()` function implements a specific trimming and padding strategy used by most open-source deepfake detection models:
1. **Truncation**: If the audio is longer than 64,000 samples, it is truncated to the first 4 seconds [utils/datamodule.py:44-45]().
2. **Padding**: If the audio is shorter than 64,000 samples, it is padded by repeating the existing audio sequence until the target length is reached [utils/datamodule.py:46-47]().

**Sources:** [utils/datamodule.py:9-50]()

---

## DataModule Interface

The `DataModule` class encapsulates all data-related logic into a PyTorch Lightning compatible structure. It is instantiated within the `evaluate_across_models_across_datasets` function [utils/evaluation_helper.py:69]().

### Component Mapping

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Preparation** | `prepare_data()` | Placeholder for data downloading or initial checks [utils/datamodule.py:107-108](). |
| **Setup** | `setup(stage)` | Instantiates `Dataset_Eval` for the 'test' stage [utils/datamodule.py:110-113](). |
| **Loader** | `test_dataloader()` | Returns a `DataLoader` with `collate_fn` and configured `num_workers` [utils/datamodule.py:115-125](). |
| **Batching** | `collate_fn()` | Handles variable-length tensors by padding them to the max length in the batch [utils/datamodule.py:53-104](). |

### Batching Logic (collate_fn)
When `fix_length` is disabled, the `collate_fn` ensures that different-sized audio files can still be batched together. It identifies the maximum length in a batch and pads all other samples with zeros to match that length [utils/datamodule.py:93-98](). It also handles the conversion of string labels into integer tensors [utils/datamodule.py:84-91]().

**Sources:** [utils/datamodule.py:53-125](), [utils/evaluation_helper.py:69-76]()

---

## Technical Entity Relationship

This diagram illustrates how the Data Layer entities interact with the Evaluation Orchestrator.

**Data Layer Class Relationships**
```mermaid
classDiagram
    class DataModule {
        +int batch_size
        +str protocol_path
        +bool fix_length
        +prepare_data()
        +setup(stage)
        +test_dataloader()
    }
    class Dataset_Eval {
        +list list_IDs
        +dict labels
        +__getitem__(index)
        +pad(x, max_len)
    }
    class evaluation_helper {
        <<module>>
        +evaluate_across_models_across_datasets()
    }

    evaluation_helper ..> DataModule : "instantiates"
    DataModule --> Dataset_Eval : "creates"
    Dataset_Eval ..> librosa : "calls load()"
```
**Sources:** [utils/datamodule.py:9-125](), [utils/evaluation_helper.py:19-83]()

---

# Page: Protocol Files

# Protocol Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_download.sh](data_download.sh)

</details>



The **Protocol Files** serve as the standardized interface between raw audio datasets and the evaluation pipeline in the Speech DF Arena toolkit. By enforcing a uniform two-column schema, the toolkit abstracts away the varying directory structures and metadata formats of original datasets, allowing any model to be evaluated against any supported dataset without code modifications.

## 1. Protocol Specification

The system expects protocol files to be CSV (Comma-Separated Values) files with a strict two-column format. These files are stored in the directory defined by the `DF_ARENA_PROTOCOL_FILES_DIR` environment variable [README.md:70-73]().

### 1.1 Schema Definition
Every protocol file must contain the following header and data structure:

| Column Name | Description | Valid Values |
| :--- | :--- | :--- |
| `file_name` | The absolute path to the audio file on the local filesystem. | String (Absolute Path) |
| `label` | The ground truth classification of the audio sample. | `spoof` or `bonafide` |

### 1.2 Usage Rules
- **Absolute Paths**: The `file_name` column must contain absolute paths to ensure the `Dataset_Eval` class can locate the files regardless of the current working directory [README.md:41-42]().
- **Label Consistency**: Labels are case-sensitive and must strictly be "spoof" for machine-generated/manipulated speech and "bonafide" for real human speech [README.md:41-41]().

**Sources:** [README.md:32-42](), [README.md:70-73]()

---

## 2. Supported Datasets

The toolkit currently supports 14 standardized protocols covering major deepfake detection challenges and research datasets.

### 2.1 Standardized Protocol List
The following identifiers are used when invoking the evaluation via the `--protocol_files` argument in `evaluate.py` [README.md:101-103]():

| Protocol Identifier | Original Dataset Source |
| :--- | :--- |
| `asvspoof_2019` | ASVSpoof 2019 Logical Access [README.md:13]() |
| `asvspoof_2021_la` | ASVSpoof 2021 Logical Access [README.md:14]() |
| `asvspoof_2021_df` | ASVSpoof 2021 Deepfake [README.md:15]() |
| `asvspoof_2024` | ASVSpoof 2024 Eval [README.md:16]() |
| `add_2022_track_1` | ADD 2022 Track 1 (Low-quality) [README.md:19]() |
| `add_2022_track_3` | ADD 2022 Track 3 (Partially Spoofed) [README.md:20]() |
| `add_2023_round_1` | ADD 2023 Round 1 [README.md:21]() |
| `add_2023_round_2` | ADD 2023 Round 2 [README.md:22]() |
| `fake_or_real` | FakeOrReal (FOR) Dataset [README.md:17]() |
| `codecfake` | Codecfake (Version 1) [README.md:18]() |
| `dfadd` | DeepFake Audio Detection Dataset [README.md:23]() |
| `librisevoc` | LibriSeVoc [README.md:24]() |
| `sonar` | SONAR (Archived version) [README.md:25]() |
| `in_the_wild` | In-the-Wild Dataset [README.md:26]() |

**Sources:** [README.md:13-26](), [README.md:103-103](), [data_download.sh:1-14]()

---

## 3. Data Flow and Code Integration

The protocol files act as the primary input for the data loading layer. The diagram below illustrates how a protocol CSV is transformed into tensors for model inference.

### 3.1 Protocol to Tensor Pipeline
"Protocol Loading Logic"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CSV File on Disk"]
        B["Dataset Record"]
    end

    subgraph "Code Entity Space"
        C["evaluate.py --protocol_files"]
        D["evaluation_helper.py"]
        E["utils.datamodule.Dataset_Eval"]
        F["pandas.read_csv"]
        G["librosa.load"]
    end

    C --> D
    D -- "protocol_path" --> E
    E -- "uses" --> F
    F -- "reads" --> A
    A -- "contains" --> B
    E -- "extracts file_name" --> G
    G -- "16kHz Mono" --> H["Torch Tensor"]
```

### 3.2 Implementation Details
The interaction between the protocol files and the codebase is handled through the following components:

1.  **Resolution**: `evaluate.py` parses the `--protocol_files` argument. If `all` is specified, it scans the `DF_ARENA_PROTOCOL_FILES_DIR` for all `.csv` files [README.md:101-103]().
2.  **Orchestration**: `evaluation_helper.py` iterates through the resolved list of protocol names and constructs the absolute path to each CSV [README.md:108-108]().
3.  **Loading**: The `Dataset_Eval` class (defined in `utils/datamodule.py`) utilizes `pandas` to read the protocol. It uses the `file_name` column to load audio via `librosa` and maps the `label` column to numerical values (typically `0` for bonafide and `1` for spoof) for metric calculation [README.md:32-42]().

**Sources:** [README.md:101-108](), [README.md:32-42]()

---

## 4. Creating a New Protocol

To evaluate a model on a custom dataset, users must generate a new protocol file following the standard schema.

### 4.1 Steps for Custom Dataset Integration
1.  **Audio Normalization**: Ensure all audio files are accessible. While `Dataset_Eval` handles resampling to 16kHz, pre-processing to a standard format is recommended.
2.  **Path Generation**: Generate absolute paths for every file in the dataset.
3.  **Label Mapping**: Map custom metadata to the binary `spoof`/`bonafide` labels.
4.  **Deployment**: Place the resulting `.csv` file in the directory pointed to by `DF_ARENA_PROTOCOL_FILES_DIR`.

### 4.2 Code Association Diagram
"Adding New Protocol Flow"
```mermaid
graph LR
    subgraph "User Action"
        U1["Generate CSV"]
        U2["Set ENV Var"]
    end

    subgraph "System Component"
        S1["DF_ARENA_PROTOCOL_FILES_DIR"]
        S2["evaluate.py"]
        S3["Dataset_Eval"]
    end

    U1 --> S1
    U2 --> S1
    S1 --> S2
    S2 -- "instantiates" --> S3
    S3 -- "validates schema" --> U1
```

**Sources:** [README.md:30-44](), [README.md:67-73]()

---

# Page: Audio Augmentation

# Audio Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_augment.sh](eval_augment.sh)
- [utils/augmentation_utils/noise_augmentation.py](utils/augmentation_utils/noise_augmentation.py)
- [utils/augmentation_utils/perturbation.py](utils/augmentation_utils/perturbation.py)
- [utils/augmentation_utils/voip_augmentation.py](utils/augmentation_utils/voip_augmentation.py)

</details>



The Speech DF Arena includes a robust suite of audio augmentation tools designed to evaluate the robustness of deepfake detection models against real-world channel distortions and environmental noise. These augmentations are organized into three primary modules within `utils/augmentation_utils/` and can be systematically applied during evaluation via the `evaluate.py` CLI.

### Core Augmentation Types

The system supports three distinct families of transformations:

| Type | Module | Description |
| :--- | :--- | :--- |
| **Noise** | `noise_augmentation.py` | Environmental noise (MUSAN/ESC-50) and RIR-based reverberation. |
| **Perturbation** | `perturbation.py` | Signal-level filters, pitch shifting, and time/bit masking via `audiomentations`. |
| **VoIP** | `voip_augmentation.py` | Telephony effects including packet loss, jitter, and codec emulation (G.711, Opus). |

The `eval_augment.sh` script demonstrates how to trigger these transformations by passing the `--augment_type` flag to the evaluation entry point [eval_augment.sh:5-13]().

### System Architecture

The following diagram illustrates how the augmentation modules integrate with the evaluation pipeline and their respective dependencies.

**Augmentation Pipeline Overview**
```mermaid
graph TD
    subgraph "CLI Layer"
        EVAL["evaluate.py"]
    end

    subgraph "Augmentation Modules"
        direction TB
        NA["NoiseDataAugmentation (noise_augmentation.py)"]
        PA["perturbation.py"]
        VA["voip_augmentation.py"]
    end

    subgraph "External Dependencies"
        RIR["RIRS_NOISES / MUSAN"]
        AM["audiomentations library"]
        FFMPEG["ffmpeg / torchaudio"]
    end

    EVAL -- "--augment_type noise" --> NA
    EVAL -- "--augment_type perturb" --> PA
    EVAL -- "--augment_type voip" --> VA

    NA --> RIR
    PA --> AM
    VA --> FFMPEG
```
Sources: [utils/augmentation_utils/noise_augmentation.py:19-24](), [utils/augmentation_utils/perturbation.py:8-21](), [utils/augmentation_utils/voip_augmentation.py:7-55](), [eval_augment.sh:1-13]().

---

### 3.3.1 Noise Augmentation
The `NoiseDataAugmentation` class handles environmental realism by mixing clean signals with noise or applying reverberation. It utilizes the MUSAN and ESC-50 datasets for additive noise and the RIRS_NOISES dataset for room impulse responses [utils/augmentation_utils/noise_augmentation.py:22-24]().

*   **Reverberation**: Uses `scipy.signal.convolve` to apply a randomly selected RIR file to the waveform [utils/augmentation_utils/noise_augmentation.py:63-68]().
*   **Additive Noise**: Supports three categories—noise, speech, and music—each with specific SNR ranges (e.g., 0-15 dB for general noise) [utils/augmentation_utils/noise_augmentation.py:26-30]().
*   **Implementation**: The `augment()` method serves as the public interface, randomly selecting between "noise" and "reverb" [utils/augmentation_utils/noise_augmentation.py:88-92]().

For details, see [Noise Augmentation](#3.3.1).

---

### 3.3.2 Perturbation Augmentation
The `perturbation.py` module provides signal processing transformations using the `audiomentations` library. It is designed to test model sensitivity to common digital audio manipulations.

*   **Transformations**: Includes `LowPassFilter`, `HighPassFilter`, `BandPassFilter`, `PitchShift`, `TimeMask`, and `BitCrush` [utils/augmentation_utils/perturbation.py:13-21]().
*   **Selection Strategy**: The `perturb()` function uses a factory pattern via `generate_transformations()` to create a list of available effects and randomly selects one per call [utils/augmentation_utils/perturbation.py:23-30]().

For details, see [Perturbation Augmentation](#3.3.2).

---

### 3.3.3 VoIP Augmentation
The `voip_augmentation.py` module simulates the degradations typical of Voice-over-IP and telephony communications. This is the most complex augmentation pipeline, involving external toolchains for codec emulation.

*   **Network Simulation**: Implements `simulate_packet_loss` (zeroing out frames) and `simulate_jitter` (using `torch.roll` for temporal shifts) [utils/augmentation_utils/voip_augmentation.py:13-45]().
*   **Codec Emulation**: Uses `ffmpeg` to encode and decode audio in-memory, supporting G.711 (µ-law/A-law), G.722, and Opus [utils/augmentation_utils/voip_augmentation.py:47-57]().
*   **Pipeline**: The `voip_augment()` function chains these effects together, applying noise, bandwidth limits, codecs, and network jitter with a 50% probability for each stage [utils/augmentation_utils/voip_augmentation.py:119-156]().

For details, see [VoIP Augmentation](#3.3.3).

---

### Augmentation Mapping

The following diagram maps the logical augmentation types to their specific code entities and processing methods.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Space"
        ENV["Environmental"]
        SIG["Signal Perturbation"]
        NET["Network/Telephony"]
    end

    subgraph "Code Entity Space"
        NDA["NoiseDataAugmentation.augment()"]
        PTB["perturbation.perturb()"]
        VAG["voip_augmentation.voip_augment()"]
        
        CODEC["apply_random_codec_in_memory()"]
        RIR_PROC["add_reverb()"]
        FILT["generate_transformations()"]
    end

    ENV --> NDA
    NDA --> RIR_PROC
    
    SIG --> PTB
    PTB --> FILT
    
    NET --> VAG
    VAG --> CODEC
```
Sources: [utils/augmentation_utils/noise_augmentation.py:63-92](), [utils/augmentation_utils/perturbation.py:13-30](), [utils/augmentation_utils/voip_augmentation.py:47-156]().

---

# Page: Noise Augmentation

# Noise Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/augmentation_utils/noise_augmentation.py](utils/augmentation_utils/noise_augmentation.py)

</details>



The `NoiseDataAugmentation` class provides a robust mechanism for simulating real-world acoustic environments by applying reverberation and additive noise to audio signals. It utilizes Room Impulse Responses (RIR) for reverberation and leverages established datasets like MUSAN and ESC-50 for background noise injection.

## Overview

The noise augmentation system is designed to increase model robustness against environmental interference. It operates primarily through two modes: RIR-based convolution for spatial acoustics and SNR-based additive mixing for background noise [utils/augmentation_utils/noise_augmentation.py:52-61]().

### Data Sources
The class relies on three primary data repositories:
*   **RIRS_NOISES**: A collection of Room Impulse Response files used for reverberation [utils/augmentation_utils/noise_augmentation.py:22]().
*   **MUSAN**: A corpus of music, speech, and noise recordings [utils/augmentation_utils/noise_augmentation.py:23]().
*   **ESC-50**: A dataset of 2,000 environmental audio recordings, which are categorized as "noise" within this implementation [utils/augmentation_utils/noise_augmentation.py:24,50]().

## Implementation Details

### Class Structure: NoiseDataAugmentation
The `NoiseDataAugmentation` class initializes by scanning the local filesystem for available noise and RIR files, categorizing them into speech, music, and general noise groups [utils/augmentation_utils/noise_augmentation.py:38-50]().

#### Configuration Parameters
The augmentation behavior is governed by SNR ranges and noise density settings defined in the constructor:

| Noise Type | SNR Range (dB) | Description |
| :--- | :--- | :--- |
| `noise` | [0, 15] | General environmental sounds (MUSAN + ESC-50) |
| `speech` | [13, 20] | Background babble or secondary speakers |
| `music` | [5, 15] | Background music tracks |

Sources: [utils/augmentation_utils/noise_augmentation.py:26-35]()

### Augmentation Workflow
The primary entry point is the `augment()` method, which randomly selects between applying reverberation or additive noise [utils/augmentation_utils/noise_augmentation.py:88-92]().

#### 1. Reverberation (add_reverb)
Reverberation is implemented via linear convolution between the input signal and a randomly selected RIR file.
*   **Normalization**: The RIR is normalized by its energy (root sum of squares) to prevent significant volume shifts [utils/augmentation_utils/noise_augmentation.py:66]().
*   **Convolution**: `scipy.signal.convolve` is used in `full` mode, and the output is truncated to match the original audio length [utils/augmentation_utils/noise_augmentation.py:67]().

#### 2. Additive Noise (add_noise)
Additive noise involves mixing the original signal with a secondary audio source at a specific Signal-to-Noise Ratio (SNR).
*   **Waveform Wrapping**: If the noise file is shorter than the input audio, it is extended using `numpy.pad` with the `"wrap"` mode [utils/augmentation_utils/noise_augmentation.py:79]().
*   **SNR Scaling**: The noise power is scaled relative to the input signal's power to achieve the target SNR sampled from the `noisesnr` ranges [utils/augmentation_utils/noise_augmentation.py:83-85]().

## System Architecture Diagrams

### Augmentation Logic Flow
The following diagram illustrates the decision logic and data flow within the `NoiseDataAugmentation` class.

**Noise Augmentation Logic**
```mermaid
graph TD
    "Input Waveform" --> "augment()"
    "augment()" --> "Random Choice"
    "Random Choice" -- "reverb" --> "add_reverb()"
    "Random Choice" -- "noise" --> "add_noise()"
    
    subgraph "Reverberation Process"
    "add_reverb()" --> "Select RIR File"
    "Select RIR File" --> "Normalize RIR"
    "Normalize RIR" --> "scipy.signal.convolve"
    end
    
    subgraph "Additive Noise Process"
    "add_noise()" --> "Select Category (speech/music/noise)"
    "Select Category (speech/music/noise)" --> "Load MUSAN/ESC-50"
    "Load MUSAN/ESC-50" --> "Waveform Wrapping/Truncation"
    "Waveform Wrapping/Truncation" --> "Calculate SNR Scaling"
    "Calculate SNR Scaling" --> "Sum(Audio, ScaledNoise)"
    end
    
    "scipy.signal.convolve" --> "Augmented Waveform"
    "Sum(Audio, ScaledNoise)" --> "Augmented Waveform"
```
Sources: [utils/augmentation_utils/noise_augmentation.py:52-92]()

### Entity Mapping: Natural Language to Code
This diagram maps high-level augmentation concepts to the specific code entities responsible for their execution.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
    "Reverb"
    "Background Noise"
    "SNR Control"
    "Dataset Management"
    end

    subgraph "Code Entities"
    "add_reverb()"
    "add_noise()"
    "noisesnr"
    "noiselist"
    "NoiseDataAugmentation"
    end

    "Reverb" <--> "add_reverb()"
    "Background Noise" <--> "add_noise()"
    "SNR Control" <--> "noisesnr"
    "Dataset Management" <--> "noiselist"
    "NoiseDataAugmentation" -- "manages" --> "add_reverb()"
    "NoiseDataAugmentation" -- "manages" --> "add_noise()"
```
Sources: [utils/augmentation_utils/noise_augmentation.py:19-86]()

## Key Functions

### `augment(waveform, sr)`
The public interface for the class. It accepts a raw waveform and sampling rate, returning the processed waveform [utils/augmentation_utils/noise_augmentation.py:88-92]().

### `_augment(waveform, emphasis)`
An internal routing function that directs the waveform to either `add_reverb` or `add_noise` based on the `emphasis` parameter [utils/augmentation_utils/noise_augmentation.py:52-61]().

### `add_noise(audio)`
Calculates the DB levels of both the input and the noise, then performs the additive mixing [utils/augmentation_utils/noise_augmentation.py:70-86]().

Sources: [utils/augmentation_utils/noise_augmentation.py:19-94]()

---

# Page: Perturbation Augmentation

# Perturbation Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/augmentation_utils/perturbation.py](utils/augmentation_utils/perturbation.py)

</details>



The `perturbation.py` module provides a suite of signal processing transformations designed to simulate channel effects, recording artifacts, and temporal distortions. This module leverages the `audiomentations` library to apply stochastic perturbations to audio samples, which is critical for evaluating the robustness of deepfake detection models against non-additive noise distortions.

## Core Transformation Logic

The perturbation system is built around a factory function that defines a set of available transformations and a selection function that applies a single random transformation to an input waveform.

### Transformation Factory: `generate_transformations()`
The `generate_transformations()` function initializes a list of specific `audiomentations` objects, each configured with predefined parameter ranges [utils/augmentation_utils/perturbation.py:13-21]().

| Transformation | Type | Configuration Range | Purpose |
| :--- | :--- | :--- | :--- |
| `lowpass` | `LowPassFilter` | 200 Hz - 4000 Hz | Simulates muffled audio or low-bandwidth sensors. |
| `highpass` | `HighPassFilter` | 200 Hz - 4000 Hz | Simulates thin audio or small speakers. |
| `bandpass` | `BandPassFilter` | 500 Hz - 3000 Hz | Simulates telephonic or restricted band communication. |
| `pitchshift` | `PitchShift` | -4 to +4 semitones | Simulates playback speed variations or vocal tract modification. |
| `timemask` | `TimeMask` | 10% - 30% of band | Simulates packet loss or temporal dropouts. |
| `bitcrush` | `BitCrush` | 4 - 8 bits | Simulates quantization noise and digital degradation. |

**Sources:**
- [utils/augmentation_utils/perturbation.py:13-21]()

### Selection Strategy: `perturb()`
The `perturb()` function serves as the primary entry point for applying transformations. It follows a "pick-one" strategy where a single transformation is randomly selected from the list provided by the factory and applied to the waveform [utils/augmentation_utils/perturbation.py:23-30]().

1. **Initialization**: Calls `generate_transformations(sampling_rate)` to get the available augmenters [utils/augmentation_utils/perturbation.py:25]().
2. **Random Selection**: Uses `random.choice()` to select a single `(aug_name, augmenter)` tuple [utils/augmentation_utils/perturbation.py:26]().
3. **Application**: Executes the `augmenter` on the `samples` array and returns the modified waveform [utils/augmentation_utils/perturbation.py:28-30]().

**Sources:**
- [utils/augmentation_utils/perturbation.py:23-30]()

## Data Flow and Integration

The perturbation module operates on raw NumPy arrays (`samples`) and assumes a consistent sampling rate (typically 16 kHz as defined in the broader system).

### Logic Flow: Waveform Transformation
The following diagram illustrates the flow from a raw audio sample to a perturbed output via the `perturb` function.

**Perturbation Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Audio Waveform"]
        B["Randomly Selected Distortion"]
        C["Transformed Audio"]
    end

    subgraph "Code Entity Space"
        A --> D["perturb(samples, sampling_rate)"]
        D --> E["generate_transformations(sr)"]
        E --> F["random.choice(transforms)"]
        F --> G["audiomentations.augmenter(samples)"]
        G --> C
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
**Sources:**
- [utils/augmentation_utils/perturbation.py:13-30]()

### Code Entity Association
This diagram maps the high-level augmentation concepts to the specific `audiomentations` classes and the factory structure in `perturbation.py`.

**Entity Mapping**
```mermaid
classDiagram
    class PerturbationModule {
        +generate_transformations(sr)
        +perturb(samples, sr)
    }
    class AudiomentationsLibrary {
        <<external>>
        +LowPassFilter
        +HighPassFilter
        +BandPassFilter
        +PitchShift
        +TimeMask
        +BitCrush
    }
    PerturbationModule ..> AudiomentationsLibrary : "instantiates"
    PerturbationModule : "Returns list of (name, object) tuples"
```
**Sources:**
- [utils/augmentation_utils/perturbation.py:8-21]()

## Implementation Details

The module utilizes `Compose` from `audiomentations` conceptually, though in the `perturb()` function, it manually selects from a list to ensure only one transformation is applied per call, rather than a chain [utils/augmentation_utils/perturbation.py:25-26](). 

Key technical constraints:
- **Probability (`p`)**: Every individual augmenter in the factory is initialized with `p=1.0` [utils/augmentation_utils/perturbation.py:15-20](). This is because the randomness is handled at the selection level in `perturb()` rather than within the `audiomentations` internal logic.
- **Sampling Rate**: The sampling rate `sr` is passed through to the filters to ensure cutoff frequencies (in Hz) are correctly mapped to normalized frequencies [utils/augmentation_utils/perturbation.py:28]().

**Sources:**
- [utils/augmentation_utils/perturbation.py:13-30]()

---

# Page: VoIP Augmentation

# VoIP Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/augmentation_utils/voip_augmentation.py](utils/augmentation_utils/voip_augmentation.py)

</details>



The `voip_augmentation.py` module provides a comprehensive pipeline for simulating the degradations typically encountered in Voice over IP (VoIP) communications. This includes packet loss, network jitter, bandwidth constraints, and audio codec compression. The primary entry point is the `voip_augment()` function, which applies a stochastic sequence of transformations to an input waveform.

### VoIP Pipeline Overview

The augmentation pipeline is designed to process 1D audio waveforms and return both the augmented signal and a metadata list describing the transformations applied. Each stage of the pipeline has a 50% probability of being executed, allowing for a diverse range of combined effects.

#### Data Flow and Entity Mapping
The following diagram maps the logical VoIP components to their implementation functions within `voip_augmentation.py`.

**VoIP Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Network Packet Loss"]
        B["Jitter / Buffer Delay"]
        C["Narrowband Filtering"]
        D["Audio Compression"]
    end

    subgraph "Code Entity Space (voip_augmentation.py)"
        A --> F1["simulate_packet_loss()"]
        B --> F2["simulate_jitter()"]
        C --> F3["simulate_bandwidth()"]
        D --> F4["apply_random_codec_in_memory()"]
    end

    F1 & F2 & F3 & F4 --> P["voip_augment()"]
```
Sources: `[utils/augmentation_utils/voip_augmentation.py:119-156]()`

---

### Core Augmentation Functions

#### 1. Packet Loss Simulation
The `simulate_packet_loss` function models network data loss by zeroing out discrete segments of the audio.
*   **Implementation**: It divides the waveform into frames of a specified duration (default 20ms) `[utils/augmentation_utils/voip_augmentation.py:13-16]()`.
*   **Logic**: A mask is generated where frames are randomly selected for "dropping" based on the `loss_rate` `[utils/augmentation_utils/voip_augmentation.py:19-23]()`. Dropped frames are replaced with `torch.zeros_like` to maintain the original signal length `[utils/augmentation_utils/voip_augmentation.py:30-31]()`.

#### 2. Jitter Simulation
Jitter represents the variation in packet arrival time.
*   **Implementation**: This is simulated using `torch.roll` to shift the waveform samples `[utils/augmentation_utils/voip_augmentation.py:40-44]()`.
*   **Logic**: The shift amount is randomly sampled between `-max_shift_ms` and `+max_shift_ms` `[utils/augmentation_utils/voip_augmentation.py:42]()`.

#### 3. Bandwidth Limitation
Simulates the frequency response of traditional telephony networks (e.g., the 300Hz - 3.4kHz range).
*   **Implementation**: Uses `torchaudio.functional.lowpass_biquad` `[utils/augmentation_utils/voip_augmentation.py:102-103]()`.
*   **Parameters**: Typically uses cutoff frequencies of 3000Hz, 3400Hz, or 4000Hz `[utils/augmentation_utils/voip_augmentation.py:131]()`.

#### 4. In-Memory Codec Emulation
This function simulates the artifacts introduced by lossy compression codecs. Unlike standard DSP filters, this uses `ffmpeg` to perform actual encoding and decoding.
*   **Supported Codecs**: G.711 µ-law, G.711 A-law, G.722, and Opus `[utils/augmentation_utils/voip_augmentation.py:50-55]()`.
*   **Process**:
    1.  The waveform is written to an in-memory `io.BytesIO` buffer as a WAV file `[utils/augmentation_utils/voip_augmentation.py:58-60]()`.
    2.  An `ffmpeg` pipeline is constructed to read from `pipe:` and apply the selected codec flags `[utils/augmentation_utils/voip_augmentation.py:63-77]()`.
    3.  The output is captured via `stdout`, read back into a numpy array, and resampled to the target sample rate if necessary `[utils/augmentation_utils/voip_augmentation.py:79-88]()`.

Sources: `[utils/augmentation_utils/voip_augmentation.py:13-113]()`

---

### Execution Pipeline

The `voip_augment` function orchestrates the individual simulations. It maintains the original waveform length `l` and appends metadata for every transformation that successfully passes its probability check.

**Pipeline Sequence and Data Flow**
```mermaid
sequenceDiagram
    participant W as Waveform (torch.Tensor)
    participant N as add_noise()
    participant B as simulate_bandwidth()
    participant C as apply_random_codec_in_memory()
    participant P as simulate_packet_loss()
    participant J as simulate_jitter()

    W->>N: 50% chance
    N-->>W: Updated Waveform + Metadata
    W->>B: 50% chance
    B-->>W: Updated Waveform + Metadata
    W->>C: 50% chance (FFmpeg)
    C-->>W: Updated Waveform + Metadata
    W->>P: 50% chance
    P-->>W: Updated Waveform + Metadata
    W->>J: 50% chance
    J-->>W: Final Augmented Waveform
```

| Step | Transformation | Parameter Range | Code Reference |
| :--- | :--- | :--- | :--- |
| 1 | Add Noise | SNR 10-30 dB | `[utils/augmentation_utils/voip_augmentation.py:123-128]()` |
| 2 | Bandwidth | 3000, 3400, 4000 Hz | `[utils/augmentation_utils/voip_augmentation.py:130-135]()` |
| 3 | Codec | G.711, G.722, Opus | `[utils/augmentation_utils/voip_augmentation.py:137-142]()` |
| 4 | Packet Loss | 1% to 10% rate | `[utils/augmentation_utils/voip_augmentation.py:144-148]()` |
| 5 | Jitter | 5ms to 20ms shift | `[utils/augmentation_utils/voip_augmentation.py:150-154]()` |

Sources: `[utils/augmentation_utils/voip_augmentation.py:119-156]()`

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/model_factory.py](Models/model_factory.py)
- [README.md](README.md)

</details>



The **Model Zoo** in Speech DF Arena comprises 11 state-of-the-art speech deepfake detection models. These models are categorized into two architectural families: those that process **raw-waveforms** using custom front-ends and those that leverage **Self-Supervised Learning (SSL)** backbones. The system uses a unified interface powered by PyTorch Lightning and a factory pattern to ensure consistent evaluation across different architectures.

### Model Architecture Families

The models are broadly divided based on how they extract features from audio input:

| Family | Key Characteristics | Models |
| :--- | :--- | :--- |
| **Raw-Waveform** | Uses sinc-convolutions or graph attention directly on audio. | `aasist`, `rawnet_2`, `rawgat_st` |
| **SSL-Based** | Uses pre-trained backbones (XLSR, WavLM, HuBERT) for feature extraction. | `xlsr_sls`, `wav2vec2_aasist`, `tcm_add`, `nes2net_x`, `wav2vec2_ecapa`, `wavlm_ecapa`, `hubert_ecapa` |

For a deep dive into specific implementations, see:
*   [Raw-Waveform Models](#4.1)
*   [SSL-Based Models](#4.2)

### ModelFactory Pattern

The system employs a `ModelFactory` to dynamically instantiate models at runtime. This allows the evaluation orchestrator to load any supported model using a string identifier provided via the CLI `--model_name` argument [evaluate.py:23-26]().

#### The load_model() Contract
Every model implementation in the `Models/` directory must expose a `load_model` function. This function serves as the entry point for the `ModelFactory` and is responsible for:
1.  Initializing the model architecture with specific hyperparameters.
2.  Loading weights from the provided checkpoint path.
3.  Configuring the output score file path.

```mermaid
graph TD
    subgraph "Model Loading Orchestration"
    A["evaluation_helper.py"] -- "calls" --> B["ModelFactory.get_model()"]
    B -- "importlib.import_module()" --> C["Models/{model_name}.py"]
    C -- "executes" --> D["load_model(checkpoint_path, score_file)"]
    D -- "returns" --> E["LightningModule Instance"]
    E -- "model.eval()" --> B
    B -- "returns" --> A
    end
```

**Sources:**
*   `ModelFactory` definition: [Models/model_factory.py:3-13]()
*   Dynamic import logic: [Models/model_factory.py:7-9]()
*   Supported model identifiers: [README.md:100-100]()

### Integration with PyTorch Lightning

All models in the zoo are implemented as `pytorch_lightning.LightningModule` subclasses. This standardization allows the `evaluation_helper.py` to use a single `Trainer.test()` call to run inference regardless of the underlying model complexity.

*   **`test_step`**: Each model implements this method to process a batch of audio, generate a prediction score, and log the results to a CSV file.
*   **Checkpoint Discovery**: The toolkit expects checkpoints to be named according to the model file name (e.g., `xlsr_sls.pt` for the `xlsr_sls` model) and stored in the directory defined by `DF_ARENA_CHECKPOINTS_DIR` [README.md:72-73]().

### Code Entity Mapping

The following diagram maps the logical components of the Model Zoo to their specific implementations in the codebase.

```mermaid
classDiagram
    class ModelFactory {
        +get_model(model_name, model_path, out_score_file_name)
    }
    class SSLModel {
        <<Abstract>>
        +test_step(batch, batch_idx)
    }
    class RawWaveformModel {
        <<Abstract>>
        +MODEL_CONFIG_ARGS
    }

    ModelFactory ..> SSLModel : creates
    ModelFactory ..> RawWaveformModel : creates

    SSLModel <|-- xlsr_sls
    SSLModel <|-- tcm_add
    SSLModel <|-- nes2net_x
    
    RawWaveformModel <|-- aasist
    RawWaveformModel <|-- rawnet_2
    RawWaveformModel <|-- rawgat_st

    style SSLModel stroke-dasharray: 5 5
    style RawWaveformModel stroke-dasharray: 5 5
```

**Sources:**
*   Model initialization contract: [Models/model_factory.py:9-11]()
*   Environment variable requirements: [README.md:67-73]()
*   Model list and dependencies: [README.md:48-61]()

---

### Child Pages
*   **[Raw-Waveform Models](#4.1)**: Details on `AASIST`, `RawNet2`, and `RawGAT-ST`.
*   **[SSL-Based Models](#4.2)**: Details on models utilizing `Wav2Vec2`, `XLSR`, `WavLM`, and `HuBERT` backbones.

---

# Page: Raw-Waveform Models

# Raw-Waveform Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/aasist.py](Models/aasist.py)
- [Models/rawgat_st.py](Models/rawgat_st.py)
- [Models/rawnet_2.py](Models/rawnet_2.py)

</details>



Raw-waveform models in the Speech DF Arena process digital audio signals directly in the time domain, bypassing traditional hand-crafted features like Mel-spectrograms or MFCCs. These models utilize specialized layers such as Sinc-convolutions and Graph Attention Networks (GAT) to learn spectro-temporal representations from raw samples.

## Overview of Raw-Waveform Architectures

The framework supports three primary raw-waveform architectures. Each model is encapsulated in a PyTorch Lightning module and defines a `MODEL_CONFIG_ARGS` dictionary specifying its default hyperparameters.

| Model | Key Mechanism | Primary Components |
| :--- | :--- | :--- |
| **AASIST** | Spectro-temporal Graph Attention | `GraphAttentionLayer`, `HtrgGraphAttentionLayer`, `RawGraph` |
| **RawNet2** | Sinc-convolutions & Recurrence | `SincConv`, `Residual_block`, `GRU` |
| **RawGAT-ST** | Graph Attention on Sinc Filters | `CONV` (Sinc), `GraphAttentionLayer`, `Pool` |

Sources: [Models/aasist.py:14-22](), [Models/rawnet_2.py:13-21](), [Models/rawgat_st.py:13-21]()

---

## AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention)

AASIST utilizes a graph-based approach to model the relationship between different frequency bands and time segments. It extracts features using a Sinc-convolutional front-end followed by a series of residual blocks, which are then fed into a heterogeneous graph attention network.

### Architecture Internals
The model constructs a graph where nodes represent temporal and spectral information. It employs two types of graph layers:
1.  **`GraphAttentionLayer`**: Standard attention mechanism between nodes [Models/aasist.py:24-66]().
2.  **`HtrgGraphAttentionLayer`**: A heterogeneous layer that handles different types of node interactions and maintains a "master node" for global context [Models/aasist.py:120-192]().

### Data Flow
```mermaid
graph TD
    Input["Raw Waveform (Batch, 1, 64600)"] --> SincConv["SincConv (Front-end)"]
    SincConv --> ResBlocks["Residual Blocks (block0 to block5)"]
    ResBlocks --> GraphConv["Graph Reconstruction (RawGraph)"]
    GraphConv --> GAT["Heterogeneous GAT (HtrgGraphAttentionLayer)"]
    GAT --> Pooling["Readout / Max Pooling"]
    Pooling --> FC["Output Projection (Linear)"]
    FC --> Logits["Softmax (2 Classes)"]
```
Sources: [Models/aasist.py:331-403](), [Models/aasist.py:421-470]()

---

## RawNet2

RawNet2 is designed to process raw audio using a bank of Sinc-convolutions that learn filter parameters (low and high cutoff frequencies) directly.

### Key Components
*   **`SincConv`**: Implements a band-pass filter where the impulse response is a difference of two sinc functions. Filters are initialized using the Mel scale [Models/rawnet_2.py:23-92]().
*   **`Residual_block`**: Standard 1D convolutional residual blocks with Max-Pooling to reduce temporal resolution [Models/rawnet_2.py:96-149]().
*   **`GRU`**: A multi-layer Gated Recurrent Unit processes the high-level features before final classification [Models/rawnet_2.py:193-196]().

### Code Entity Association
```mermaid
graph LR
    subgraph "Code Entities"
        S["SincConv"]
        R["Residual_block"]
        G["GRU"]
        M["Model_RawNet2"]
    end

    subgraph "Logical Stages"
        Stage1["Front-end Feature Extraction"]
        Stage2["Deep Feature Learning"]
        Stage3["Temporal Modeling"]
        Stage4["Classification"]
    end

    S -- "implements" --> Stage1
    R -- "implements" --> Stage2
    G -- "implements" --> Stage3
    M -- "orchestrates" --> Stage4
```
Sources: [Models/rawnet_2.py:155-212](), [Models/rawnet_2.py:231-255]()

---

## RawGAT-ST

RawGAT-ST combines the Sinc-convolutional front-end of RawNet with Graph Attention Networks. It treats the output of the convolutional layers as nodes in a graph, allowing the model to learn complex dependencies between different learned filters.

### Implementation Details
*   **Sinc Filters**: The `CONV` class implements the sinc-based filterbank with optional frequency masking for augmentation [Models/rawgat_st.py:158-237]().
*   **Graph Pooling**: The `Pool` class implements a `top_k_graph` strategy, which reduces the number of nodes by selecting those with the highest attention scores [Models/rawgat_st.py:114-156]().
*   **Classification**: The `Model` class (aliased for RawGAT-ST) calculates logits by passing the pooled graph representation through a final linear layer [Models/rawgat_st.py:425-430]().

### Model Configuration
The default configuration for RawGAT-ST defines the filter counts and graph block structures:
```python
MODEL_CONFIG_ARGS = {
    'nb_samp': 64600,
    'out_channels': 70,
    'first_conv': 128, 
    'in_channels': 1,
    'filts': [32, [32, 32], [32, 64], [64, 64]],
    'blocks': [2, 4],
    'nb_classes': 2
}
```
Sources: [Models/rawgat_st.py:13-21](), [Models/rawgat_st.py:328-360]()

---

## Checkpoint Naming & Loading

These models are loaded via the `ModelFactory` using specific identifiers. The system expects checkpoints to follow a naming convention that includes the architecture name.

| Model Class | Architecture Identifier | Expected Checkpoint Path Pattern |
| :--- | :--- | :--- |
| `Model_AASIST` | `AASIST` | `*AASIST*.pth` or `*AASIST*.ckpt` |
| `Model_RawNet2` | `RawNet2` | `*RawNet2*.pth` |
| `Model` (RawGAT) | `RawGAT_ST` | `*RawGAT_ST*.pth` |

All models inherit from `pl.LightningModule` and implement a `test_step` that computes the `pos_scores` (the logit for the "bonafide" class) used by the `Metrics Engine`.

Sources: [Models/aasist.py:530-534](), [Models/rawnet_2.py:257-261](), [Models/rawgat_st.py:441-445]()

---

# Page: SSL-Based Models

# SSL-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/nes2net_x.py](Models/nes2net_x.py)
- [Models/rawgat_st.py](Models/rawgat_st.py)
- [Models/tcm_add.py](Models/tcm_add.py)
- [Models/wav2vec2_aasist.py](Models/wav2vec2_aasist.py)
- [Models/xlsr_sls.py](Models/xlsr_sls.py)

</details>



SSL-Based models in the Speech DF Arena utilize Self-Supervised Learning (SSL) backbones—primarily the **Wav2Vec 2.0 XLSR-300M**—as feature extractors. These models leverage large-scale pre-training on diverse multilingual speech data to provide robust representations for downstream deepfake detection tasks.

## Overview of SSL Backbones

The majority of SSL-based models in this repository depend on the `xlsr2_300m.pt` checkpoint [Models/xlsr_sls.py:14-15](). This backbone is managed through a common `SSLModel` wrapper class which handles model loading via `fairseq` and feature extraction [Models/nes2net_x.py:16-24]().

### Shared SSLModel Implementation
The `SSLModel` class provides a standardized interface for extracting embeddings from raw audio.

*   **Checkpoint Loading**: It resolves the path using the `DF_ARENA_CHECKPOINTS_DIR` environment variable [Models/tcm_add.py:1-15]().
*   **Feature Extraction**: The `extract_feat` method ensures the backbone is on the correct device and extracts features with `features_only=True`, typically returning a tensor of shape `[batch, length, 1024]` [Models/wav2vec2_aasist.py:28-46]().

Sources: [Models/nes2net_x.py:12-41](), [Models/wav2vec2_aasist.py:15-47](), [Models/xlsr_sls.py:8-39]()

---

## Model Architectures

### 1. XLSR-SLS (Layer Attention)
`XLSR_SLS` implements a "Soft Layer Selection" mechanism. Instead of using only the final layer of the SSL backbone, it extracts outputs from all 24 layers of the XLSR model [Models/xlsr_sls.py:76-77]().

*   **Mechanism**: It applies adaptive average pooling to each layer's output to generate a layer-wise weight via a linear layer and Sigmoid activation [Models/xlsr_sls.py:41-57]().
*   **Aggregation**: The features from all layers are weighted and summed to form a single representation before passing through a classification head [Models/xlsr_sls.py:77-83]().

### 2. Wav2Vec2-AASIST
This model integrates the XLSR backbone with the AASIST (Audio Anti-Spoofing Using Integrated Spectro-Temporal Graph Attention Networks) back-end [Models/wav2vec2_aasist.py:49-52]().

*   **Back-end**: It uses Heterogeneous Graph Attention Layers (`HtrgGraphAttentionLayer`) to model relationships between different temporal and spectral nodes [Models/wav2vec2_aasist.py:151-229]().
*   **Data Flow**: XLSR features are projected and fed into a graph structure where a "master node" aggregates global context [Models/wav2vec2_aasist.py:206-217]().

### 3. TCM-ADD (SSL + Conformer)
The TCM-ADD model combines SSL features with a Conformer-based architecture to capture both local and global dependencies [Models/tcm_add.py:226-231]().

*   **Conformer Block**: Includes multi-head self-attention (MHSA), depth-wise convolution, and feed-forward modules [Models/tcm_add.py:188-223]().
*   **Head Token Attention**: Uses a specialized attention mechanism that merges "head tokens" into the class token for final prediction [Models/tcm_add.py:85-134]().

### 4. NES2Net-X
`NES2Net-X` utilizes a Nested Res2Net structure with Squeeze-and-Excitation (SE) modules [Models/nes2net_x.py:158-160]().

*   **Bottle2neck**: The core building block that implements multi-scale feature extraction within a single residual block [Models/nes2net_x.py:57-108]().
*   **ASTP**: Supports Attentive Statistics Pooling to capture channel- and context-dependent statistics [Models/nes2net_x.py:110-156]().

Sources: [Models/xlsr_sls.py:60-94](), [Models/wav2vec2_aasist.py:49-229](), [Models/tcm_add.py:188-250](), [Models/nes2net_x.py:57-185]()

---

## Data Flow and Integration

The following diagram illustrates the relationship between the SSL Backbone, the specific Model wrappers, and the PyTorch Lightning evaluation logic.

### System Entity Map: SSL Integration
```mermaid
graph TD
    subgraph "SSL Backbone Space"
        XLSR["xlsr2_300m.pt (fairseq)"]
        SSL_CLASS["SSLModel (Class)"]
    end

    subgraph "Model Implementations"
        SLS["XLSR_SLS"]
        W2V_AASIST["Wav2Vec2_AASIST"]
        TCM["TCM_ADD"]
        NES["Nested_Res2Net_TDNN"]
    end

    subgraph "Lightning Wrapper"
        PL_MOD["SSLModel_antispoofing (LightningModule)"]
        TEST_STEP["test_step()"]
    end

    XLSR --> SSL_CLASS
    SSL_CLASS -- "extract_feat()" --> SLS
    SSL_CLASS -- "extract_feat()" --> W2V_AASIST
    SSL_CLASS -- "extract_feat()" --> TCM
    SSL_CLASS -- "extract_feat()" --> NES

    SLS --> PL_MOD
    W2V_AASIST --> PL_MOD
    TCM --> PL_MOD
    NES --> PL_MOD
    
    PL_MOD -- "outputs scores to" --> SCORE_FILE["out_score_file_name"]
```
Sources: [Models/xlsr_sls.py:10-40](), [Models/wav2vec2_aasist.py:17-47](), [Models/xlsr_sls.py:98-126]()

---

## Technical Details: ECAPA-TDNN Integration

Several models (Wav2Vec2-ECAPA, WavLM-ECAPA, HuBERT-ECAPA) utilize the ECAPA-TDNN architecture as a back-end. While specific implementation files for HuBERT/WavLM follow the same pattern as `wav2vec2_aasist.py`, they swap the backbone checkpoint.

### Component Interaction: NES2Net and ASTP
This diagram details the internal data flow of the Res2Net-based SSL models.

```mermaid
graph LR
    INPUT["SSL Features (B, 1024, T)"]
    
    subgraph "Nested_Res2Net_TDNN"
        SPLIT["torch.split()"]
        B2N["Bottle2neck Block"]
        SE["SEModule"]
        POOL["ASTP / Mean Pooling"]
    end
    
    FC["nn.Linear (Classification)"]
    
    INPUT --> SPLIT
    SPLIT --> B2N
    B2N --> SE
    SE --> POOL
    POOL --> FC
```

### Key Function References
| Class/Function | Role | File Reference |
| :--- | :--- | :--- |
| `SSLModel.extract_feat` | Standardized interface for fairseq SSL models | [Models/wav2vec2_aasist.py:28]() |
| `getAttenF` | Aggregates all 24 layers of XLSR for SLS | [Models/xlsr_sls.py:41]() |
| `ASTP` | Attentive Statistics Pooling for ECAPA/NES2Net | [Models/nes2net_x.py:110]() |
| `test_step` | Lightning hook for score generation | [Models/xlsr_sls.py:107]() |

Sources: [Models/nes2net_x.py:110-185](), [Models/xlsr_sls.py:41-57](), [Models/wav2vec2_aasist.py:28-46]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/model_factory.py](Models/model_factory.py)
- [README.md](README.md)
- [utils/augmentation_utils/noise_augmentation.py](utils/augmentation_utils/noise_augmentation.py)
- [utils/augmentation_utils/voip_augmentation.py](utils/augmentation_utils/voip_augmentation.py)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)
- [utils/metrics.py](utils/metrics.py)

</details>



This page provides definitions for codebase-specific terms, acronyms, and domain concepts used throughout the Speech DF Arena toolkit. It serves as a reference for onboarding engineers to understand the relationship between mathematical concepts (like EER) and their implementation in the code.

## Core Concepts & Metrics

### EER (Equal Error Rate)
The primary metric used to evaluate deepfake detection performance. It is the point where the False Acceptance Rate (FAR) and False Rejection Rate (FRR) are equal.
*   **Implementation**: Calculated in `utils/metrics.py` by finding the minimum absolute difference between FRR and FAR arrays [utils/metrics.py:68-71]().
*   **Data Flow**: `compute_metrics` reads a score file and a protocol file, merges them, and passes the resulting arrays to `compute_eer` [utils/metrics.py:126-132]().

### Pooled EER
An aggregate metric calculated by combining scores from multiple datasets for a single model before computing the EER.
*   **Implementation**: `compute_pooled_eer` in `utils/metrics.py` [utils/metrics.py:139-178]().
*   **Process**: It aligns scores and metadata for all protocols evaluated in a run, concatenates them into a single `pooled_df`, and then calls `compute_metrics` on this aggregate [utils/metrics.py:159-175]().

### DET Curve (Detection Error Tradeoff)
A plot of error rates for binary classification systems, showing how FAR and FRR vary with the decision threshold.
*   **Implementation**: `compute_det_curve` in `utils/metrics.py` [utils/metrics.py:5-48]().
*   **Logic**: It sorts all scores, computes cumulative sums of labels to determine trial sums, and returns arrays of FRR, FAR, and corresponding thresholds [utils/metrics.py:28-48]().

### Score File
A text file generated during model evaluation containing the model's prediction for each audio file.
*   **Format**: Space-separated values: `file_name cm_score` [utils/metrics.py:115-120]().
*   **Generation**: Models write these files during the PyTorch Lightning `test_step`. The path is managed by `evaluate_across_models_across_datasets` [utils/evaluation_helper.py:52-53]().

### Protocol File
A CSV file defining the ground truth for a dataset.
*   **Format**: `file_name,label` where label is either `bonafide` or `spoof` [README.md:34-41]().
*   **Usage**: Used by `DataModule` to load audio [utils/evaluation_helper.py:69-71]() and by `compute_metrics` to validate predictions [utils/metrics.py:108-113]().

---

## Code Entity Mapping: Metrics and Evaluation

The following diagram maps the conceptual "Natural Language" requirements of evaluation to the specific functions and files in the codebase.

**Evaluation Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Calculate Model Accuracy"]
        B["Aggregate Multiple Datasets"]
        C["Determine Decision Threshold"]
    end

    subgraph "Code Entity Space"
        A --> D["compute_metrics() in utils/metrics.py"]
        D --> E["compute_f1_accuracy()"]
        B --> F["compute_pooled_eer() in utils/metrics.py"]
        C --> G["compute_eer() in utils/metrics.py"]
        G --> H["compute_det_curve()"]
    end

    subgraph "Data Entities"
        I["protocol.csv"] -- "Merged by pandas" --> D
        J["scores.txt"] -- "Merged by pandas" --> D
    end
```
**Sources:** [utils/metrics.py:5-178](), [utils/evaluation_helper.py:78-81]()

---

## System Components

### ModelFactory
A structural pattern used to dynamically instantiate models based on their name.
*   **Implementation**: `Models/model_factory.py` [Models/model_factory.py:3-15]().
*   **Mechanism**: Uses `importlib.import_module` to load the specific model script from the `Models/` directory and calls its `load_model` function [Models/model_factory.py:7-9]().

### DataModule
A PyTorch Lightning abstraction that encapsulates all data loading logic.
*   **Implementation**: `utils/datamodule.py` (referenced in `evaluation_helper.py` [utils/evaluation_helper.py:5]()).
*   **Responsibility**: Handles audio loading, fixed-length trimming (4 seconds), and batching [README.md:93](), [utils/evaluation_helper.py:69]().

---

## Augmentation Terms

### RIR (Room Impulse Response)
Used in noise augmentation to simulate reverberation.
*   **Implementation**: `NoiseDataAugmentation.add_reverb` [utils/augmentation_utils/noise_augmentation.py:63-68]().
*   **Logic**: Convolves the audio waveform with a randomly selected RIR file using `scipy.signal.convolve` [utils/augmentation_utils/noise_augmentation.py:67]().

### VoIP (Voice over IP)
Simulates the degradations introduced by digital telephony.
*   **Components**:
    *   **Packet Loss**: Zeroes out random frames of audio [utils/augmentation_utils/voip_augmentation.py:13-34]().
    *   **Jitter**: Applies random shifts using `torch.roll` [utils/augmentation_utils/voip_augmentation.py:40-45]().
    *   **Codecs**: Simulates G.711, G.722, and Opus using `ffmpeg` [utils/augmentation_utils/voip_augmentation.py:50-81]().

---

## Code Entity Mapping: Model Orchestration

This diagram illustrates how the CLI arguments translate into model objects and evaluation loops.

**Orchestration Logic Diagram**
```mermaid
graph LR
    subgraph "CLI Space"
        CLI["evaluate.py --models --protocol_files"]
    end

    subgraph "Orchestrator (utils/evaluation_helper.py)"
        EVAL["evaluate_across_models_across_datasets()"]
        M_LOOP["for model in models"]
        P_LOOP["for protocol in protocols"]
    end

    subgraph "Factory & Model Space"
        MF["ModelFactory.get_model()"]
        MOD["Specific Model (e.g., AASIST)"]
        PL["pl.Trainer.test()"]
    end

    CLI --> EVAL
    EVAL --> M_LOOP
    M_LOOP --> MF
    MF --> MOD
    M_LOOP --> P_LOOP
    P_LOOP --> PL
    PL -- "Uses" --> MOD
```
**Sources:** [utils/evaluation_helper.py:19-83](), [Models/model_factory.py:5-15]()

---

## Supported Datasets Reference

| Dataset Name | Code Identifier | Description |
| :--- | :--- | :--- |
| ASVSpoof 2019 | `asvspoof_2019` | Logical Access (LA) and Physical Access (PA) tasks [README.md:13](). |
| ASVSpoof 2021 | `asvspoof_2021_la/df` | Logical Access and Deepfake tasks [README.md:14-15](). |
| ASVSpoof 2024 | `asvspoof_2024` | Latest iteration of the ASVSpoof challenge [README.md:16](). |
| ADD 2022/2023 | `add_2022/2023_...` | Audio Deepfake Detection challenge datasets [README.md:19-22](). |
| In the Wild | `in_the_wild` | Real-world deepfake samples [README.md:26](). |
| Codecfake | `codecfake` | Dataset focused on codec-compressed deepfakes [README.md:18](). |

**Sources:** [README.md:11-26](), [README.md:103]()