# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides a comprehensive guide for new users to set up the `lm_perplexity` environment and run their first benchmark. The codebase is designed to evaluate language models on the Pile dataset using a two-stage pipeline that separates expensive inference from metric calculation.

## 1. Installation and Environment Setup

The project requires a Python environment with specific libraries for tensor operations, transformer models, and data streaming.

### 1.1 Dependencies
The following packages are required for the library to function:
*   `torch`: Used for local model inference and tensor operations.
*   `transformers`: Provides the backend for GPT-2 model loading and tokenization.
*   `openai`: Required for interacting with GPT-3 via the remote API.
*   `lm_dataformat`: Used for efficient streaming of compressed dataset files (e.g., `.jsonl.zst`).
*   `numpy` & `tqdm`: Used for numerical operations and progress tracking.

**Sources:** [README.md:42-49]()

### 1.2 Environment Variables
If you intend to evaluate OpenAI models (GPT-3), you must export your API key to the environment:
```bash
export OPENAI_API_SECRET_KEY=YOUR_KEY_HERE
```
**Sources:** [README.md:26-26]()

---

## 2. The Two-Stage Pipeline

The evaluation process is split into two distinct steps to ensure reproducibility and allow for re-calculating metrics without re-running expensive inference.

### Data Flow Diagram: Natural Language to Metrics
This diagram maps the high-level data flow to the specific scripts and entities within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW_DATA["Raw Dataset (.jsonl.zst)"]
    end

    subgraph "Code Entity Space: lm_perplexity/"
        S1["save_lm_perplexity_data.py"]
        C1["compute_perplexity_data()"]
        M1["Model Backend (GPT2LM / GPT3LM)"]
        S2["compute_perplexity.py"]
    end

    subgraph "Intermediate Artifacts"
        P_FILE["Perplexity Data (.p)"]
    end

    subgraph "Results"
        FINAL_JSON["perplexity.json"]
    end

    RAW_DATA -->|"Streamed via lm_dataformat""| S1
    S1 --> C1
    C1 --> M1
    M1 -->|"Log-probabilities"| P_FILE
    P_FILE --> S2
    S2 -->|"Aggregated Stats"| FINAL_JSON
```
**Sources:** [README.md:9-20](), [README.md:24-36]()

---

## 3. Running Your First Benchmark

To run a benchmark, you must first generate intermediate log-probability data and then process that data into final metrics.

### Step 1: Compute Intermediate Data
The script `save_lm_perplexity_data.py` (or `run_lm_perplexity.py` for API-based models) performs the model inference. It takes a model configuration and a dataset path, then outputs a `.p` file containing log-probabilities.

**For GPT-2 (Local GPU):**
```bash
python lm_perplexity/save_lm_perplexity_data.py \
    --model_config_path preset_configs/gpt2_medium.json \
    --data_path /path/to/mydata.jsonl.zst \
    --output_path /path/to/perplexity_data.p
```
**Sources:** [README.md:11-14]()

**For GPT-3 (OpenAI API):**
```bash
python lm_perplexity/run_lm_perplexity.py \
    --model_config_path preset_configs/gpt3_curie.json \
    --data_path /path/to/mydata.jsonl.zst \
    --output_path /path/to/perplexity_data.p
```
**Sources:** [README.md:27-30]()

### Step 2: Compute Final Metrics
Once the `.p` file is generated, use `compute_perplexity.py` to calculate the final perplexity and bits-per-byte (BPB) scores.

```bash
python lm_perplexity/compute_perplexity.py \
    --perplexity_data_path /path/to/perplexity_data.p \
    --output_path /path/to/perplexity.json
```
**Sources:** [README.md:17-19](), [README.md:33-35]()

---

## 4. System Architecture Mapping

The following diagram bridges the conceptual "Model Backend" to the specific classes and configurations defined in the `lm_perplexity/` directory.

```mermaid
classDiagram
    class ModelConfig {
        +String model_type
        +String model_name
        +int context_len
        +String device
    }
    
    class BaseLM {
        <<abstract>>
        +get_perplexity_data(text)
    }

    class GPT2LM {
        +model: AutoModelForCausalLM
        +tokenizer: AutoTokenizer
        +get_perplexity_data(text)
    }

    class GPT3LM {
        +engine: String
        +get_perplexity_data(text)
    }

    ModelConfig --> GPT2LM : "Configures via preset_configs/*.json"
    ModelConfig --> GPT3LM : "Configures via preset_configs/*.json"
    BaseLM <|-- GPT2LM
    BaseLM <|-- GPT3LM
    
    note for GPT2LM "Defined in models.py"
    note for GPT3LM "Defined in models.py"
```
**Sources:** [README.md:12](), [README.md:28]()

### Key Components Summary
| Component | Description |
| :--- | :--- |
| `preset_configs/` | Contains JSON files defining model parameters like `context_len` and `model_type`. |
| `assets/` | Contains pre-computed document indices (e.g., `group0.json`) to ensure reproducible splits of the Pile. |
| `.p` Output | A `torch.save` serialized file containing a list of log-probabilities for every token in the evaluated set. |

**Sources:** [README.md:38-40](), [README.md:14]()

---

# Page: Two-Stage Pipeline Architecture

# Two-Stage Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity` library implements a decoupled two-stage pipeline for evaluating language models. Instead of computing final metrics in a single pass, the system separates the computationally expensive inference phase (log-probability extraction) from the metric aggregation phase. This design ensures reproducibility, allows for post-hoc metric adjustments without re-running inference, and provides a unified interface for both local HuggingFace models and remote OpenAI API models.

### Architecture Overview

The pipeline is divided into an **Inference Stage** and a **Computation Stage**. These stages communicate via an intermediate serialized file (typically `.p`), which contains the raw log-probabilities and token counts for every document processed.

#### System Data Flow
The following diagram illustrates the transition from raw dataset to final perplexity scores, mapping the conceptual stages to specific code entities.

**Diagram: Pipeline Data Flow and Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Data (.jsonl.zst)"]
    end

    subgraph "Inference Stage (Code Entity Space)"
        B["save_lm_perplexity_data.py"]
        C["models.py: GPT2LM / GPT3LM"]
        D["utils.py: get_rolling_token_windows"]
        
        B -->|calls| C
        C -->|uses| D
    end

    subgraph "Intermediate Storage"
        E["Perplexity Data (.p)"]
    end

    subgraph "Metric Stage (Code Entity Space)"
        F["compute_perplexity.py"]
        G["perplexity.json"]

        F -->|loads| E
        F -->|outputs| G
    end

    A --> B
    B --> E
```
**Sources:** [README.md:10-20](), [lm_perplexity/save_lm_perplexity_data.py:1-73](), [lm_perplexity/compute_perplexity.py:1-35]()

---

### 1. Inference Stage: Log-Prob Extraction

The first stage is handled by `save_lm_perplexity_data.py` (or `run_lm_perplexity.py` for specific API flows). Its primary responsibility is to iterate through a dataset, pass text through a model backend, and record the resulting log-probabilities.

*   **Tokenization Strategy:** The system uses a "rolling window" approach via `get_rolling_token_windows` in `lm_perplexity/utils.py` [lm_perplexity/utils.py:10-43](). This ensures that even for documents longer than the model's context length, log-probabilities are captured for all tokens by sliding the context window.
*   **Backend Abstraction:** The `compute_perplexity_data` function [lm_perplexity/save_lm_perplexity_data.py:14-51]() utilizes a model factory `create_model` [lm_perplexity/models.py:16-29]() to instantiate either a `GPT2LM` (local) or `GPT3LM` (API) backend.
*   **Data Persistence:** The output is a dictionary containing `logprobs`, `num_tokens`, and `num_utf8_bytes`, saved using `torch.save` [lm_perplexity/save_lm_perplexity_data.py:72-73]().

**Sources:** [lm_perplexity/save_lm_perplexity_data.py:14-73](), [lm_perplexity/models.py:16-29](), [lm_perplexity/utils.py:10-43]()

---

### 2. Metric Stage: Aggregation and Calculation

The second stage, `compute_perplexity.py`, is a lightweight script that processes the intermediate `.p` file. Because the heavy lifting (GPU inference or API calls) is already done, this stage can be re-run instantly to calculate different variations of metrics.

The script aggregates data across all processed documents to produce:
1.  **Perplexity:** The exponential of the negative mean log-probability.
2.  **Bits-Per-Byte (BPB):** A measure of compression efficiency relative to the raw UTF-8 byte count of the input text.

**Diagram: Logic Flow in compute_perplexity.py**
```mermaid
graph LR
    subgraph "Data Loading"
        P_FILE[".p File"]
    end

    subgraph "Aggregation Logic (compute_perplexity.py)"
        L_SUM["Sum(logprobs)"]
        T_SUM["Sum(num_tokens)"]
        B_SUM["Sum(num_utf8_bytes)"]
    end

    subgraph "Final Metrics"
        PPL["Perplexity"]
        BPB["BPB"]
    end

    P_FILE --> L_SUM
    P_FILE --> T_SUM
    P_FILE --> B_SUM

    L_SUM & T_SUM --> PPL
    L_SUM & B_SUM --> BPB
```
**Sources:** [lm_perplexity/compute_perplexity.py:15-35]()

---

### Why a Two-Stage Design?

The separation of inference and computation addresses three critical needs in large-scale language model benchmarking:

| Feature | Description |
| :--- | :--- |
| **Cost Efficiency** | For OpenAI models, inference costs money per token. By saving intermediate `logprobs`, researchers can recalculate metrics or fix bugs in the scoring logic without paying for the same API calls twice [README.md:22-36](). |
| **Reproducibility** | Intermediate files serve as a verifiable record of a model's raw performance on specific document indices [README.md:38-40](). |
| **Hardware Flexibility** | The Inference Stage typically requires a GPU (for GPT-2) or internet access (for GPT-3). The Metric Stage can be run on any machine (e.g., a local laptop) using the exported `.p` file [lm_perplexity/save_lm_perplexity_data.py:65-73](). |

### Script Relationships

The three main scripts interact as follows:

1.  **`save_lm_perplexity_data.py`**: The entry point for local HuggingFace models. It consumes a `preset_config` JSON and a dataset to produce the `.p` file [lm_perplexity/save_lm_perplexity_data.py:53-73]().
2.  **`run_lm_perplexity.py`**: A wrapper or alternative entry point often used for API-based models (GPT-3) that follows the same output contract as the save script [README.md:27-30]().
3.  **`compute_perplexity.py`**: The final step. It is agnostic to which model produced the data, as long as the `.p` file follows the internal dictionary schema [lm_perplexity/compute_perplexity.py:15-20]().

**Sources:** [README.md:9-36](), [lm_perplexity/save_lm_perplexity_data.py:1-73](), [lm_perplexity/compute_perplexity.py:1-35]()

---

# Page: Core Library (lm_perplexity/)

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

# Page: Model Backends (models.py)

# Model Backends (models.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity` library abstracts the complexities of different language model providers (local HuggingFace models vs. remote OpenAI API) through a unified interface defined in `lm_perplexity/models.py`. This abstraction allows the inference pipeline to treat all models as black boxes that consume text and return log-probabilities.

### The LM Base Class

All model backends inherit from the `LM` abstract base class [lm_perplexity/models.py:12-25](). This class defines the interface required by the inference scripts.

| Method | Purpose |
| :--- | :--- |
| `__init__(self, config)` | Initializes the model using a configuration dictionary. |
| `get_perplexity_data(self, text)` | The core execution method. It accepts a string and returns a dictionary containing log-probabilities and token counts. |

**Sources:**
- [lm_perplexity/models.py:12-25]()

---

### Factory Pattern: `create_model()`

To instantiate the correct backend, the library provides a factory function `create_model()` [lm_perplexity/models.py:136-146](). This function reads the `model_type` field from the provided configuration JSON to determine which subclass to initialize.

#### Natural Language to Code Entity Mapping: Model Selection
This diagram illustrates how a user-provided configuration file maps to specific Python classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'gpt2' (Local Torch/HF)"]
        B["'gpt3' (Remote OpenAI)"]
    end

    subgraph "Code Entity Space (models.py)"
        C["create_model()"]
        D["GPT2LM Class"]
        E["GPT3LM Class"]
    end

    A -->|"--model_config_path"| C
    B -->|"--model_config_path"| C
    C -->| "model_type == 'gpt2'" | D
    C -->| "model_type == 'gpt3'" | E
```

**Sources:**
- [lm_perplexity/models.py:136-146]()
- [lm_perplexity/save_lm_perplexity_data.py:53-54]()

---

### GPT2LM: Local HuggingFace Backend

The `GPT2LM` class [lm_perplexity/models.py:28-80]() manages local models using the `transformers` and `torch` libraries. It is designed to handle any model compatible with `AutoModelForCausalLM`.

#### Implementation Details
- **Initialization**: Loads the tokenizer and model onto the specified device (e.g., `cuda` or `cpu`) [lm_perplexity/models.py:30-36]().
- **Tokenization**: Uses `get_rolling_token_windows` from `utils.py` to segment long documents into overlapping windows to handle context length limits [lm_perplexity/models.py:44-50]().
- **Inference**:
    1. Iterates through token windows.
    2. Performs a `torch.no_grad()` forward pass [lm_perplexity/models.py:58-63]().
    3. Extracts log-probabilities using `torch.nn.functional.log_softmax` [lm_perplexity/models.py:65-66]().
    4. Gathers the log-probabilities corresponding to the actual next-tokens in the sequence [lm_perplexity/models.py:68-71]().

**Sources:**
- [lm_perplexity/models.py:28-80]()
- [lm_perplexity/utils.py:11-47]()

---

### GPT3LM: Remote OpenAI Backend

The `GPT3LM` class [lm_perplexity/models.py:83-133]() interfaces with the OpenAI API. Unlike the local backend, it does not perform tensor operations but manages HTTP requests and rate limiting.

#### Implementation Details
- **Authentication**: Requires the `OPENAI_API_SECRET_KEY` environment variable [lm_perplexity/models.py:85-87]().
- **Windowing**: Similar to GPT-2, it segments text into windows based on the `context_len` defined in the config [lm_perplexity/models.py:96-102]().
- **API Interaction**: 
    - Calls `openai.Completion.create` with `logprobs=0` and `echo=True` [lm_perplexity/models.py:112-119]().
    - Uses `WaitBlocker` from `utils.py` to handle `RateLimitError` via exponential backoff [lm_perplexity/models.py:108-121]().
- **Data Extraction**: Parses the `token_logprobs` returned by the API, ensuring that only the relevant portions of the sliding window are kept to avoid double-counting [lm_perplexity/models.py:123-128]().

**Sources:**
- [lm_perplexity/models.py:83-133]()
- [lm_perplexity/utils.py:50-65]()

---

### Data Flow: `get_perplexity_data()`

The following diagram bridges the conceptual "Text to Logprobs" process with the specific methods and data structures used in `models.py`.

```mermaid
sequenceDiagram
    participant CLI as save_lm_perplexity_data.py
    participant M as GPT2LM / GPT3LM
    participant U as utils.get_rolling_token_windows
    participant API as Model / API

    CLI->>M: get_perplexity_data(text)
    M->>U: Request sliding windows
    U-->>M: List[Tuple(tokens, loss_mask)]
    
    loop For each window
        M->>API: Forward Pass / Completion Request
        API-->>M: Raw Logprobs / API Response
        M->>M: Apply loss_mask & filter logprobs
    end
    
    M-->>CLI: Dict(log_probs, num_tokens, num_bytes)
```

#### Return Structure
Both backends return a dictionary with the following keys [lm_perplexity/models.py:78-80, 131-133]():
- `log_probs`: A list of floats representing the log-probability of each token.
- `num_tokens`: The total count of tokens processed.
- `num_bytes`: The length of the original string in bytes (used for Bits-Per-Byte calculation).

**Sources:**
- [lm_perplexity/models.py:41-80]()
- [lm_perplexity/models.py:93-133]()
- [lm_perplexity/utils.py:11-47]()

---

# Page: Inference Entry Point (save_lm_perplexity_data.py)

# Inference Entry Point (save_lm_perplexity_data.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `save_lm_perplexity_data.py` script serves as the primary entry point for the first stage of the evaluation pipeline. Its purpose is to perform model inference on a target dataset and persist the resulting log-probabilities and token counts to disk. By separating inference from metric calculation, the system allows for expensive model outputs to be cached and re-analyzed without re-running the model [README.md:10-14]().

### CLI Arguments and Configuration

The script uses a standard `argparse` interface to define the execution parameters.

| Argument | Type | Description |
| :--- | :--- | :--- |
| `--model_config_path` | `str` | Path to a JSON configuration file (e.g., from `preset_configs/`) defining model type and parameters [lm_perplexity/save_lm_perplexity_data.py:64-65](). |
| `--data_path` | `str` | Path to the input dataset, typically a `.jsonl.zst` file compatible with `lm_dataformat` [lm_perplexity/save_lm_perplexity_data.py:66-67](). |
| `--output_path` | `str` | The destination file path for the intermediate `.p` (torch-serialized) data [lm_perplexity/save_lm_perplexity_data.py:68-69](). |
| `--doc_indices_path` | `str` | (Optional) Path to a JSON list of document indices to process, enabling evaluation on specific subsets like the Pile groups [lm_perplexity/save_lm_perplexity_data.py:70-71](). |
| `--max_docs` | `int` | (Optional) Limit the number of documents processed from the stream [lm_perplexity/save_lm_perplexity_data.py:72-73](). |

**Sources:**
- [lm_perplexity/save_lm_perplexity_data.py:63-74]()
- [README.md:11-14]()

---

### Data Flow: From Stream to Disk

The execution flow bridges the "Natural Language Space" (raw text data) to the "Code Entity Space" (model tensors and serialized log-probs) through a streaming architecture.

#### Logic to Entity Mapping
The following diagram illustrates how the `main` function coordinates the transition from raw data to model-ready inputs and finally to saved perplexity data.

**Diagram: Inference Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DATA["Raw Data (.jsonl.zst)"]
        DOCS["Document Text"]
    end

    subgraph "Code Entity Space"
        READER["lm_dataformat.Reader"]
        CFG["read_json(model_config_path)"]
        MODEL["create_model(config)"]
        COMPUTE["compute_perplexity_data()"]
        OUT["torch.save()"]
    end

    DATA --> READER
    READER -- "stream" --> DOCS
    DOCS --> COMPUTE
    CFG --> MODEL
    MODEL --> COMPUTE
    COMPUTE -- "logprobs & utf8_len" --> OUT
```
**Sources:**
- [lm_perplexity/save_lm_perplexity_data.py:77-106]()
- [lm_perplexity/models.py:22-38]()

---

### Implementation Details

#### 1. Model Initialization
The script reads the model configuration and uses the `create_model` factory function to instantiate either a `GPT2LM` (local HuggingFace) or `GPT3LM` (OpenAI API) backend [lm_perplexity/save_lm_perplexity_data.py:80-82]().

#### 2. Data Streaming with `lm_dataformat`
Input data is handled via the `lm_dataformat.Reader`. This allows the script to handle large-scale datasets (like the Pile) without loading them entirely into memory [lm_perplexity/save_lm_perplexity_data.py:84-85](). If a `doc_indices_path` is provided, the script iterates through the stream and only processes documents whose indices match the provided list [lm_perplexity/save_lm_perplexity_data.py:87-95]().

#### 3. The `compute_perplexity_data()` Function
This function is the core logic loop of the script. It iterates over the documents and calls the model backend's `get_perplexity_data` method [lm_perplexity/save_lm_perplexity_data.py:20-43]().

*   **Input**: A list of document strings and the model object.
*   **Processing**: For each document, it retrieves a list of log-probabilities and the byte-length of the document [lm_perplexity/save_lm_perplexity_data.py:32-34]().
*   **Aggregation**: It accumulates `all_logprobs` (a list of lists) and `all_utf8_lengths` (a list of integers) [lm_perplexity/save_lm_perplexity_data.py:35-36]().

#### 4. Output Format (.p)
The results are stored in a dictionary and serialized using `torch.save` [lm_perplexity/save_lm_perplexity_data.py:105-106](). The resulting `.p` file contains:
*   `logprobs`: A nested list where each sub-list contains the log-probabilities for every token in a document (excluding the very first token which has no context) [lm_perplexity/save_lm_perplexity_data.py:42]().
*   `utf8_lengths`: The length of each document in bytes, used later for Bits-Per-Byte (BPB) calculations [lm_perplexity/save_lm_perplexity_data.py:42]().

**Diagram: Data Structure Transformation**
```mermaid
graph LR
    subgraph "Input"
        T["Text Document"]
    end

    subgraph "Model Processing"
        M["model.get_perplexity_data()"]
    end

    subgraph "Output Dictionary (.p)"
        LP["'logprobs': List[List[float]]"]
        UL["'utf8_lengths': List[int]"]
    end

    T --> M
    M -- "Per-token Log-Probabilities" --> LP
    M -- "len(doc.encode('utf-8'))" --> UL
```

**Sources:**
- [lm_perplexity/save_lm_perplexity_data.py:20-43]()
- [lm_perplexity/save_lm_perplexity_data.py:101-106]()
- [lm_perplexity/models.py:65-67]()

---

# Page: Metric Computation (compute_perplexity.py)

# Metric Computation (compute_perplexity.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `compute_perplexity.py` script represents the final stage of the evaluation pipeline. Its primary purpose is to transform the raw log-probabilities and token counts—generated during the inference stage—into human-readable metrics, specifically Perplexity and Bits-Per-Byte (BPB) [README.md:16-20](). By separating this from the inference stage, the system allows for re-calculating metrics (e.g., across different document subsets) without re-running expensive model forward passes [README.md:10-14]().

### Data Flow and Aggregation

The script operates by loading a serialized dictionary (the `.p` file) produced by `save_lm_perplexity_data.py`. This file contains the accumulated results of the model's predictions across a dataset.

#### System Data Flow: Inference to Metrics
The following diagram illustrates how the `compute_perplexity.py` script consumes the output of the model backends to produce the final JSON report.

**Diagram: Metric Calculation Workflow**
```mermaid
graph TD
    subgraph "Inference Stage (save_lm_perplexity_data.py)"
        A["GPT2LM / GPT3LM"] -- "torch.save()" --> B[".p file (Intermediate Data)"]
    end

    subgraph "Computation Stage (compute_perplexity.py)"
        B -- "torch.load()" --> C["compute_perplexity.py"]
        C --> D["Aggregate logprobs"]
        C --> E["Aggregate token_counts"]
        C --> F["Aggregate byte_counts"]
        
        D & E & F --> G["Calculate Perplexity"]
        D & E & F --> H["Calculate BPB"]
        
        G & H -- "json.dump()" --> I["perplexity.json"]
    end

    style B stroke-dasharray: 5 5
    style I stroke-width:4px
```
**Sources:** [README.md:10-20](), [lm_perplexity/compute_perplexity.py:1-40]()

### Execution and CLI Arguments

The script is invoked via the command line and requires two primary paths: the location of the intermediate data and the destination for the final metrics [README.md:17-20]().

| Argument | Description |
| :--- | :--- |
| `--perplexity_data_path` | Path to the `.p` file generated by the first stage. This file is expected to be a `torch.save` serialized dictionary. |
| `--output_path` | Path where the final `perplexity.json` file will be written. |

**Sources:** [README.md:18-19](), [lm_perplexity/compute_perplexity.py:34-39]()

### Metric Implementation

The script performs three primary mathematical aggregations to arrive at the final evaluation results.

#### 1. Log-Probability Summation
The script iterates through the loaded data to sum the total log-probabilities across all documents. This represents the total negative log-likelihood of the dataset under the model's distribution.

#### 2. Perplexity Calculation
Perplexity is calculated using the aggregated log-probabilities and the total count of tokens that were actually predicted (excluding context-only tokens handled by the sliding window).
*   **Formula:** $PPL = \exp(-\frac{1}{N} \sum \log P(x_i))$
*   Where $N$ is the total number of predicted tokens.

#### 3. Bits-Per-Byte (BPB)
To ensure comparability across different tokenizers, the script computes BPB. This normalizes the model's performance by the raw byte length of the input text rather than the token count.
*   **Formula:** $BPB = -\frac{\sum \log_2 P(x_i)}{\text{Total Bytes}}$
*   The conversion from natural log (base $e$) to base 2 is performed during this step.

**Sources:** [lm_perplexity/compute_perplexity.py:1-40](), [README.md:1-49]()

### Output Format (perplexity.json)

The final output is a JSON file containing the calculated metrics. This file serves as the definitive record for the model's performance on the specified dataset split (e.g., `group0` of a Pile subset) [README.md:38-40]().

**Entity Association: Code to Output**
The following diagram maps the internal variables used during computation to the final keys found in the exported JSON.

**Diagram: Variable to JSON Mapping**
```mermaid
graph LR
    subgraph "Internal Variables (compute_perplexity.py)"
        V1["total_logprobs"]
        V2["total_tokens"]
        V3["total_bytes"]
    end

    subgraph "JSON Output (perplexity.json)"
        J1["'perplexity'"]
        J2["'bits_per_byte'"]
        J3["'total_tokens'"]
    end

    V1 & V2 --> J1
    V1 & V3 --> J2
    V2 --> J3
```
**Sources:** [lm_perplexity/compute_perplexity.py:1-40](), [README.md:16-20]()

---

# Page: Utilities (utils.py)

# Utilities (utils.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity/utils.py` module provides foundational support logic for the library, handling sequence windowing, API rate-limiting, and structured data I/O. Its primary contribution is the sliding-window tokenization algorithm, which ensures that long documents are processed by Transformer models with minimal information loss at sequence boundaries.

## Sliding-Window Tokenization

The core function `get_rolling_token_windows()` implements a sliding-window approach to process documents that exceed a model's maximum context length. Unlike naive chunking, which results in "cold starts" for every segment, this implementation uses a rolling window to provide context for as many tokens as possible.

### Implementation Logic
The algorithm operates by taking a full list of document tokens and slicing them into overlapping windows based on the `context_len`. 

1.  **Initial Window**: The first window starts at the beginning of the document and extends up to `context_len` tokens.
2.  **Subsequent Windows**: Each following window shifts forward. The size of the shift is determined by the number of tokens for which the model needs to calculate log-probabilities in that specific pass.
3.  **Boundary Handling**: The function ensures that the very last tokens of a document are captured, even if the final window is smaller than the maximum context length.

### Window Data Flow
The following diagram illustrates how `get_rolling_token_windows()` transforms a raw token list into the structured windows used by the `LM` backends.

**Natural Language to Code Entity Space: Token Windowing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Document Text"]
    end

    subgraph "Code Entity Space (lm_perplexity/utils.py)"
        B["List[int] (Full Tokenized Doc)"]
        C["get_rolling_token_windows()"]
        D["List[Dict] (Windows)"]
        
        subgraph "Window Dictionary Structure"
            E["'all_tokens'"]
            F["'loss_tokens'"]
        end
    end

    A -->|Tokenized by Model| B
    B --> C
    C --> D
    D --> E
    D --> F
```
**Sources:**
* `get_rolling_token_windows` definition: [lm_perplexity/utils.py:46-92]()
* Logic for calculating window offsets: [lm_perplexity/utils.py:73-86]()

### Function Specification
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `token_list` | `List[int]` | The complete sequence of token IDs for a single document. |
| `context_len` | `int` | The maximum sequence length the model can accept (e.g., 1024 for GPT-2). |
| **Returns** | `List[Dict]` | A list of dictionaries, each containing `all_tokens` (input to model) and `loss_tokens` (subset of tokens to calculate loss/log-probs for). |

**Sources:**
* Function signature and return type: [lm_perplexity/utils.py:46-56]()

## OpenAI API Rate Management

To handle the constraints of remote inference, `utils.py` provides the `WaitBlocker` class. This utility is used by the `GPT3LM` backend to manage request pacing and avoid `RateLimitError` exceptions from the OpenAI API.

### WaitBlocker Class
The `WaitBlocker` implements a simple blocking mechanism that tracks the time elapsed since the last request.

*   **`wait()`**: If the time since the last call is less than the defined `wait_time`, the process sleeps for the remaining duration [lm_perplexity/utils.py:102-108]().
*   **`update()`**: Resets the internal timer to the current timestamp after a successful request [lm_perplexity/utils.py:110-112]().

**Sources:**
* `WaitBlocker` class definition: [lm_perplexity/utils.py:95-112]()
* Usage in GPT3LM: [lm_perplexity/models.py:127-133]()

## JSON I/O Helpers

The module includes standardized wrappers for reading and writing JSON files to ensure consistent formatting (indentation, sorting) across the pipeline's metadata and results.

*   **`read_json(path)`**: Standardizes reading JSON files into Python dictionaries [lm_perplexity/utils.py:32-35]().
*   **`write_json(data, path)`**: Saves data with `indent=4` and `sort_keys=True` to ensure that output files (like `perplexity.json`) are human-readable and deterministic [lm_perplexity/utils.py:38-43]().

**Sources:**
* JSON helper definitions: [lm_perplexity/utils.py:32-43]()

## Summary of Code Entities

The following diagram bridges the utility functions to their specific roles within the broader `lm_perplexity` system.

**System Integration: Utility Roles**
```mermaid
graph LR
    subgraph "lm_perplexity/utils.py"
        U1["get_rolling_token_windows()"]
        U2["WaitBlocker"]
        U3["write_json() / read_json()"]
    end

    subgraph "Execution Flow"
        M1["models.py (LM.get_perplexity_data)"]
        M2["models.py (GPT3LM)"]
        S1["save_lm_perplexity_data.py"]
        C1["compute_perplexity.py"]
    end

    U1 -->|Segmenting| M1
    U2 -->|Throttling| M2
    U3 -->|Config Loading| S1
    U3 -->|Results Export| C1
```

**Sources:**
* Windowing usage in base class: [lm_perplexity/models.py:58-61]()
* JSON usage in CLI: [lm_perplexity/save_lm_perplexity_data.py:53-53]()
* JSON usage in results: [lm_perplexity/compute_perplexity.py:65-65]()

---

# Page: Model Configuration (preset_configs/)

# Model Configuration (preset_configs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity` repository utilizes a JSON-based configuration system to define model parameters and backend behaviors. These configurations are stored in the `preset_configs/` directory and serve as the primary input for the `save_lm_perplexity_data.py` entry point [README.md:10-12](). By decoupling model definitions from the execution logic, the system allows for consistent benchmarking across different architectures and API providers.

### Configuration Architecture

The configuration files act as the blueprint for the `create_model` factory function in the core library [lm_perplexity/models.py:205-217](). Depending on the `model_type` field, the system instantiates either a local HuggingFace model or a remote OpenAI API client.

#### Entity Mapping: Config to Code

The following diagram illustrates how JSON fields in the `preset_configs/` directory map to internal Python classes and execution parameters.

**Model Configuration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSON Config File"]
    end

    subgraph "Code Entity Space"
        B["model_type"]
        C["create_model()"]
        D["GPT2LM Class"]
        E["GPT3LM Class"]
        F["context_len"]
        G["device"]
        H["model_name / engine"]
    end

    A --> B
    B --> C
    C -- "gpt2" --> D
    C -- "gpt3" --> E
    A --> F
    A --> G
    A --> H
    
    D -- "uses" --> F
    D -- "uses" --> G
    D -- "uses" --> H
    
    E -- "uses" --> F
    E -- "uses" --> H
```
Sources: [lm_perplexity/models.py:205-217](), [lm_perplexity/models.py:15-19](), [lm_perplexity/models.py:117-121]()

### Shared Configuration Fields

While specific backends require unique identifiers, all configuration files share a common set of fields that define the scope of the evaluation:

| Field | Description | Supported Values |
| :--- | :--- | :--- |
| `model_type` | Determines the backend class to instantiate. | `"gpt2"`, `"gpt3"` |
| `context_len` | The maximum sequence length (window size) for tokenization. | e.g., `1024`, `2048` |
| `device` | The hardware target for local models (ignored by API models). | `"cuda"`, `"cpu"` |
| `model_name` | The HuggingFace model identifier (GPT-2 only). | e.g., `"gpt2-xl"` |
| `engine` | The OpenAI API engine identifier (GPT-3 only). | e.g., `"davinci"` |

Sources: [lm_perplexity/models.py:205-217](), [lm_perplexity/models.py:17-30](), [lm_perplexity/models.py:119-125]()

### Available Preset Configs

The repository provides eight standard configurations out of the box, divided into two categories based on their backend implementation.

**Preset Configuration Hierarchy**
```mermaid
graph TD
    subgraph "preset_configs/"
        ROOT["Configuration Files"]
        
        subgraph "Local Backends (GPT-2)"
            G2S["gpt2_small.json"]
            G2M["gpt2_medium.json"]
            G2L["gpt2_large.json"]
            G2X["gpt2_xl.json"]
        end
        
        subgraph "API Backends (GPT-3)"
            G3A["gpt3_ada.json"]
            G3B["gpt3_babbage.json"]
            G3C["gpt3_curie.json"]
            G3D["gpt3_davinci.json"]
        end
    end

    ROOT --> G2S
    ROOT --> G3A
```
Sources: [README.md:12](), [README.md:28]()

#### GPT-2 Configs
These configurations target local execution using the `transformers` library and `torch`. They are defined by their `model_name` and require a `device` specification (typically `cuda`).
For details, see [GPT-2 Configs](#3.1).

#### GPT-3 Configs
These configurations interface with the OpenAI API. They utilize the `engine` field to specify the remote model and require the `OPENAI_API_SECRET_KEY` environment variable to be set in the shell.
For details, see [GPT-3 Configs](#3.2).

### Usage in CLI
To use a configuration, pass the file path to the `--model_config_path` argument in the primary scripts:
* `lm_perplexity/save_lm_perplexity_data.py` [README.md:11-12]()
* `lm_perplexity/run_lm_perplexity.py` [README.md:27-28]()

Sources: [README.md:1-49]()

---

# Page: GPT-2 Configs

# GPT-2 Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the configuration system for GPT-2 models within the `lm_perplexity` framework. The codebase uses a JSON-based configuration strategy to instantiate HuggingFace Transformers models via the `GPT2LM` backend. This approach allows for standardized benchmarking across different model sizes while maintaining a consistent interface for the inference pipeline.

## Overview of GPT-2 Configuration Fields

The GPT-2 configurations are stored as JSON files in the `preset_configs/` directory. These files are loaded by `create_model()` in `lm_perplexity/models.py` [lm_perplexity/models.py:160-184]() to initialize the appropriate model class.

For GPT-2 models, the following fields are mandatory:

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `model_type` | Must be set to `"gpt2"` to trigger the `GPT2LM` class instantiation. | [lm_perplexity/models.py:173-174]() |
| `model_name` | The HuggingFace model identifier (e.g., `"gpt2-medium"`). | [lm_perplexity/models.py:23-26]() |
| `context_len` | The maximum sequence length the model can process (typically 1024 for GPT-2). | [lm_perplexity/models.py:27-28]() |
| `device` | The torch device string (e.g., `"cuda"` or `"cpu"`) where the model will be loaded. | [lm_perplexity/models.py:29-30]() |

### Data Flow: Config to Model Instance

The diagram below illustrates how a GPT-2 configuration file is processed by the system to create a functional model backend.

**GPT-2 Configuration Resolution**
```mermaid
graph TD
    subgraph "Filesystem"
        A["preset_configs/gpt2_*.json"]
    end

    subgraph "lm_perplexity/models.py"
        B["load_json_config()"]
        C{"model_type == 'gpt2'?"}
        D["GPT2LM Class"]
        E["AutoModelForCausalLM"]
        F["AutoTokenizer"]
    end

    A -->|Path passed to CLI| B
    B -->|Config Dict| C
    C -->|Yes| D
    D -->|model_name| E
    D -->|model_name| F
    E -->|Initialized Model| G["Model Backend Instance"]
    F -->|Initialized Tokenizer| G
```
**Sources:** [lm_perplexity/models.py:160-184](), [lm_perplexity/models.py:16-52]()

---

## Preset GPT-2 Configurations

The repository provides four preset configurations corresponding to the standard OpenAI GPT-2 releases. All presets utilize `cuda` by default and specify a `context_len` of 1024.

### 1. GPT-2 Small (`gpt2_small.json`)
*   **Model Name:** `gpt2`
*   **Parameters:** ~124M
*   **Implementation:** [preset_configs/gpt2_small.json]()

### 2. GPT-2 Medium (`gpt2_medium.json`)
*   **Model Name:** `gpt2-medium`
*   **Parameters:** ~355M
*   **Implementation:** [preset_configs/gpt2_medium.json]()

### 3. GPT-2 Large (`gpt2_large.json`)
*   **Model Name:** `gpt2-large`
*   **Parameters:** ~774M
*   **Implementation:** [preset_configs/gpt2_large.json]()

### 4. GPT-2 XL (`gpt2_xl.json`)
*   **Model Name:** `gpt2-xl`
*   **Parameters:** ~1.5B
*   **Implementation:** [preset_configs/gpt2_xl.json]()

**Sources:** [preset_configs/gpt2_small.json](), [preset_configs/gpt2_medium.json](), [preset_configs/gpt2_large.json](), [preset_configs/gpt2_xl.json]()

---

## Implementation Details: `GPT2LM` Class

The `GPT2LM` class handles the heavy lifting of interfacing with the `transformers` library. Upon initialization, it loads the model and tokenizer and moves the model to the specified `device` [lm_perplexity/models.py:23-35]().

### Tokenization and Context Handling
The `GPT2LM` class provides a `tokenize()` method that handles the conversion of raw text to input IDs [lm_perplexity/models.py:41-43](). It is designed to work in tandem with `get_rolling_token_windows()` in `lm_perplexity/utils.py` [lm_perplexity/utils.py:11-53]() to ensure that long documents are processed using a sliding window that fits within the `context_len`.

**Code Entity Association: GPT-2 Backend**
```mermaid
graph LR
    subgraph "Natural Language Space"
        TXT["Raw Text Document"]
        PPL["Perplexity Metric"]
    end

    subgraph "Code Entity Space"
        S["save_lm_perplexity_data.py"]
        M["GPT2LM (models.py)"]
        U["get_rolling_token_windows (utils.py)"]
        H["HuggingFace Transformers"]
    end

    TXT --> S
    S --> U
    U -->|Windows| M
    M -->|model_name| H
    H -->|Log-Probabilities| M
    M -->|Logprobs .p file| PPL
```
**Sources:** [lm_perplexity/models.py:16-52](), [lm_perplexity/utils.py:11-53](), [lm_perplexity/save_lm_perplexity_data.py:38-76]()

---

## Adding a Custom Local Model Config

To evaluate a custom local model or a different HuggingFace model using the GPT-2 architecture (e.g., a fine-tuned GPT-2 or a model like `DistilGPT2`), you can create a new JSON configuration file.

### Step-by-Step Instructions

1.  **Create JSON File:** Create a file (e.g., `preset_configs/custom_model.json`).
2.  **Define Fields:**
    *   Set `model_type` to `"gpt2"`.
    *   Set `model_name` to either the HuggingFace Hub ID or a local absolute path to the model weights directory.
    *   Define the `context_len` (ensure this matches the model's `n_ctx` or `max_position_embeddings`).
    *   Set the `device` (e.g., `"cuda:0"`).

### Example Configuration
```json
{
    "model_type": "gpt2",
    "model_name": "/path/to/local/model/weights",
    "context_len": 1024,
    "device": "cuda"
}
```

Once created, the model can be used by passing the path to the `--model_config_path` argument in `save_lm_perplexity_data.py` [lm_perplexity/save_lm_perplexity_data.py:15-16]().

**Sources:** [lm_perplexity/models.py:160-184](), [lm_perplexity/save_lm_perplexity_data.py:15-20]()

---

# Page: GPT-3 Configs

# GPT-3 Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the configuration and implementation for benchmarking OpenAI's GPT-3 models using the `lm_perplexity` pipeline. Unlike local models, these configurations interface with the OpenAI API to retrieve token-level log-probabilities.

### Purpose and Scope
The GPT-3 configurations allow for standardized evaluation of remote models using the same sliding-window perplexity logic applied to local models. The system currently supports four presets corresponding to the legacy InstructGPT/GPT-3 base engines: `ada`, `babbage`, `curie`, and `davinci`.

---

### Preset Configurations
The repository provides four JSON files in the `preset_configs/` directory. Each file defines the necessary parameters for the `GPT3LM` backend to initialize and authenticate.

| Config File | `model_type` | `engine` | `context_len` |
|:---|:---|:---|:---|
| `preset_configs/gpt3_ada.json` | `gpt3` | `ada` | 2048 |
| `preset_configs/gpt3_babbage.json` | `gpt3` | `babbage` | 2048 |
| `preset_configs/gpt3_curie.json` | `gpt3` | `curie` | 2048 |
| `preset_configs/gpt3_davinci.json` | `gpt3` | `davinci` | 2048 |

**Sources:**
- `preset_configs/gpt3_ada.json:1-5`
- `preset_configs/gpt3_babbage.json:1-5`
- `preset_configs/gpt3_curie.json:1-5`
- `preset_configs/gpt3_davinci.json:1-5`

---

### Configuration Fields

#### `model_type`
Must be set to `"gpt3"`. This field is consumed by the factory function `create_model` in `lm_perplexity/models.py` [lm_perplexity/models.py:20-25](), which uses it to route the configuration to the `GPT3LM` class [lm_perplexity/models.py:84-142]().

#### `engine`
Specifies the specific OpenAI model identifier (e.g., `davinci`). This string is passed directly to the `openai.Completion.create` method during inference [lm_perplexity/models.py:125-131]().

#### `context_len`
Defines the maximum sequence length for the model (standardized at 2048 for these presets). This value is used by `get_rolling_token_windows` to segment long documents into overlapping windows to ensure every token (except the first) has sufficient preceding context for a valid log-probability calculation [lm_perplexity/utils.py:6-45]().

---

### Environment Requirements
To use GPT-3 configurations, the user must provide an OpenAI API key via the environment.

*   **Variable Name:** `OPENAI_API_SECRET_KEY`
*   **Usage:** The `GPT3LM` class retrieves this variable during initialization using `os.environ.get("OPENAI_API_SECRET_KEY")` [lm_perplexity/models.py:89]().
*   **CLI Example:** `export OPENAI_API_SECRET_KEY=YOUR_KEY_HERE` [README.md:26]().

**Sources:**
- `README.md:22-30`
- `lm_perplexity/models.py:84-95`

---

### Technical Implementation & Data Flow

The GPT-3 backend differs from local models by incorporating rate-limiting logic and remote API calls.

#### System Entity Mapping: Config to API Call
This diagram illustrates how the JSON configuration fields are mapped to the internal `GPT3LM` state and subsequently to the OpenAI API request.

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        A["preset_configs/gpt3_davinci.json"]
        B["export OPENAI_API_SECRET_KEY=sk-..."]
    end

    subgraph "Code Entity Space (lm_perplexity/models.py)"
        C["create_model()"]
        D["class GPT3LM"]
        E["GPT3LM.engine"]
        F["GPT3LM.tokenizer"]
        G["GPT3LM.get_perplexity_data()"]
    end

    subgraph "External API (OpenAI)"
        H["openai.Completion.create()"]
    end

    A -- "model_type: gpt3" --> C
    C -- "instantiates" --> D
    A -- "engine: davinci" --> E
    B -- "os.environ.get" --> D
    E -- "passed to" --> H
    G -- "calls" --> H
```
**Sources:**
- `lm_perplexity/models.py:20-25`
- `lm_perplexity/models.py:84-142`

#### Inference Logic Flow
The following diagram details the flow of data when `save_lm_perplexity_data.py` uses a GPT-3 config. Note the use of `WaitBlocker` to handle API rate limits.

```mermaid
sequenceDiagram
    participant CLI as save_lm_perplexity_data.py
    participant M as GPT3LM (models.py)
    participant WB as WaitBlocker (utils.py)
    participant API as OpenAI API

    CLI->>M: get_perplexity_data(text)
    M->>M: tokenize text
    M->>M: get_rolling_token_windows()
    loop For each window
        M->>WB: wait()
        Note over WB: Ensures calls stay within<br/>rate limits
        M->>API: openai.Completion.create(engine, prompt, logprobs=0, echo=True)
        API-->>M: return logprobs
    end
    M-->>CLI: return List[logprobs]
```
**Sources:**
- `lm_perplexity/models.py:114-142`
- `lm_perplexity/utils.py:48-60`
- `lm_perplexity/save_lm_perplexity_data.py:27-61`

---

### Implementation Details: `GPT3LM`

*   **Tokenization:** The `GPT3LM` class uses the `transformers.GPT2TokenizerFast` by default, as the GPT-3 family shares the GPT-2 byte-pair encoding (BPE) vocabulary [lm_perplexity/models.py:93]().
*   **Log-Probability Extraction:** The API call sets `logprobs=0` and `echo=True` [lm_perplexity/models.py:129-130](). This configuration forces the API to return the log-probabilities for the tokens provided in the prompt itself.
*   **Rate Limiting:** Because the OpenAI API has strict per-minute limits, the `WaitBlocker` utility [lm_perplexity/utils.py:48-60]() is instantiated within `GPT3LM` to pause execution between window requests [lm_perplexity/models.py:95]().

**Sources:**
- `lm_perplexity/models.py:84-142`
- `lm_perplexity/utils.py:48-60`

---

# Page: Dataset Assets and Subsample Indices (assets/)

# Dataset Assets and Subsample Indices (assets/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_subsample_indices/arxiv/group0.json](assets/test_subsample_indices/arxiv/group0.json)
- [assets/test_subsample_indices/arxiv/group1.json](assets/test_subsample_indices/arxiv/group1.json)
- [assets/test_subsample_indices/arxiv/group2.json](assets/test_subsample_indices/arxiv/group2.json)
- [assets/test_subsample_indices/arxiv/group3.json](assets/test_subsample_indices/arxiv/group3.json)
- [assets/test_subsample_indices/arxiv/group4.json](assets/test_subsample_indices/arxiv/group4.json)
- [assets/test_subsample_indices/arxiv/group5.json](assets/test_subsample_indices/arxiv/group5.json)

</details>



The `assets/` directory serves as the central repository for metadata required to ensure reproducible and standardized benchmarking across the Pile dataset. Its primary function is to store pre-computed document indices that define specific subsamples of the Pile's test sets, allowing for consistent evaluation across different model architectures and runs.

### Overview of Subsample Indices

To avoid the variance associated with runtime random sampling, the codebase utilizes static JSON files containing integer arrays. These arrays represent the specific document offsets within the original Pile test sets that should be evaluated.

The indices are organized by dataset subset (e.g., `arxiv`, `wikipedia`) and further partitioned into ten distinct groups (`group0.json` through `group9.json`). This structure enables parallelized evaluation and facilitates statistical analysis across different slices of the data.

### Reproducibility and Index Design

The index files are designed to be immutable references for benchmarking. Each file, such as [assets/test_subsample_indices/arxiv/group0.json:1-240](), contains a sorted list of integers. These integers correspond to the document indices that the inference engine should process when a specific group is requested via the `--doc_indices_path` argument in `save_lm_perplexity_data.py`.

For details on the generation logic and file schema, see **[Index File Format and Reproducibility Design](#4.1)**.

### Supported Pile Subsets

The repository provides indices for 19 specific components of the Pile. These subsets cover a diverse range of domains, from scientific papers and legal documents to code and conversational data.

| Domain | Subsets |
| :--- | :--- |
| **Academic/Technical** | `arxiv`, `pubmed-abstracts`, `pubmed-central`, `dm-mathematics`, `philpapers`* |
| **Prose/Literature** | `gutenberg`, `bibliotik`, `bookcorpus`* |
| **Web/General** | `commoncrawl`, `openwebtext2`, `wikipedia`, `hackernews` |
| **Legal/Official** | `freelaw`, `uspto`, `europarl`, `nih-exporter` |
| **Miscellaneous** | `enron`, `opensubtitles`, `youtubesubtitles`, `stackexchange`, `github`, `ubuntu-irc`* |

*\*Note: Certain datasets like `ubuntu-irc` are handled differently in the export pipeline.*

For a full enumeration of supported subsets and those excluded from standard splitting, see **[Supported Pile Subsets](#4.2)**.

### Group Partitioning Scheme

The indices for each subset are divided into ten groups (`group0`–`group9`). This partitioning allows users to:
1.  **Parallelize Workloads:** Run different groups on separate GPU instances simultaneously.
2.  **Cross-Validation:** Perform evaluations on different subsets of the test data to ensure result stability.
3.  **Filtered Export:** Use the `scripts/export_test_splits.py` utility to generate smaller, specialized `.jsonl.zst` files for specific benchmark runs.

For details on how these groups are utilized by the export scripts and the inference engine, see **[Group Partitioning Scheme (group0–group9)](#4.3)**.

### Data Flow: From Assets to Inference

The following diagrams illustrate how the static assets in `assets/test_subsample_indices/` bridge the gap between the raw dataset files and the execution of the perplexity measurement code.

#### Mapping Assets to Code Entities
"This diagram shows how the directory structure in `assets/` maps to specific configuration parameters and script logic."

```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["assets/test_subsample_indices/"]
        B["arxiv/group0.json"]
        C["wikipedia/group5.json"]
    end

    subgraph "Code Entity Space"
        D["--doc_indices_path (CLI Argument)"]
        E["compute_perplexity_data() function"]
        F["export_test_splits.py script"]
    end

    B --> D
    C --> D
    D --> E
    A --> F
```
**Sources:** [assets/test_subsample_indices/arxiv/group0.json:1-240](), [assets/test_subsample_indices/arxiv/group5.json:1-225]()

#### Logic Flow of Index Consumption
"This diagram traces how a document index from a JSON asset is used to select data during the inference stage."

```mermaid
graph LR
    subgraph "Asset Space"
        IndexFile["groupN.json [List of Ints]"]
    end

    subgraph "Execution Space (save_lm_perplexity_data.py)"
        Load["json.load(indices)"]
        Stream["lm_dataformat.Reader"]
        Match["if doc_idx in indices:"]
        Model["GPT2LM / GPT3LM .get_perplexity_data()"]
    end

    IndexFile --> Load
    Load --> Match
    Stream --> Match
    Match --> Model
```
**Sources:** [assets/test_subsample_indices/arxiv/group1.json:1-255](), [assets/test_subsample_indices/arxiv/group2.json:1-233]()

---
**Sources:**
- [assets/test_subsample_indices/arxiv/group0.json:1-240]()
- [assets/test_subsample_indices/arxiv/group1.json:1-255]()
- [assets/test_subsample_indices/arxiv/group2.json:1-233]()
- [assets/test_subsample_indices/arxiv/group3.json:1-253]()
- [assets/test_subsample_indices/arxiv/group4.json:1-248]()
- [assets/test_subsample_indices/arxiv/group5.json:1-225]()

---

# Page: Index File Format and Reproducibility Design

# Index File Format and Reproducibility Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_subsample_indices/arxiv/group0.json](assets/test_subsample_indices/arxiv/group0.json)
- [assets/test_subsample_indices/arxiv/group1.json](assets/test_subsample_indices/arxiv/group1.json)
- [assets/test_subsample_indices/arxiv/group2.json](assets/test_subsample_indices/arxiv/group2.json)
- [assets/test_subsample_indices/arxiv/group3.json](assets/test_subsample_indices/arxiv/group3.json)

</details>



This page details the design and implementation of the index files used within the `lm_perplexity` repository to ensure scientific reproducibility across language model benchmarks. By using static, pre-computed index files instead of runtime random sampling, the system guarantees that different models are evaluated on the exact same subsets of the Pile.

## Overview of Indexing Strategy

To facilitate efficient and comparable benchmarking, the `lm_perplexity` pipeline utilizes a set of JSON files located in `assets/test_subsample_indices/` [assets/test_subsample_indices/:1-255](). These files contain integer arrays representing the specific document indices to be extracted from the Pile's test set.

The design serves three primary goals:
1.  **Reproducibility**: Every evaluation of a specific "group" uses the identical set of documents, regardless of when or where the code is run.
2.  **Parallelization**: Large datasets are partitioned into 10 groups (`group0.json` through `group9.json`), allowing users to distribute inference across multiple compute nodes.
3.  **Efficiency**: The `save_lm_perplexity_data.py` script and `export_test_splits.py` utility use these indices to avoid processing entire multi-terabyte datasets when only a subsample is required.

## Index File Format

The index files follow a strict JSON integer-array format. Each file is a single list of non-negative integers.

### Format Characteristics
| Feature | Specification |
| :--- | :--- |
| **File Extension** | `.json` |
| **Data Structure** | Flat Array of Integers |
| **Ordering** | Strictly Ascending (Sorted) |
| **Generation** | Seeded random selection from the original dataset length |

### Example Structure
As seen in `assets/test_subsample_indices/arxiv/group0.json`:
```json
[
  22,
  25,
  60,
  61,
  63,
  64,
  76,
  84,
  95,
  99,
  ...
]
```
[assets/test_subsample_indices/arxiv/group0.json:1-12]()

## Implementation and Data Flow

The indices act as a filter between the raw data source (The Pile) and the inference engine. The following diagram illustrates how these files bridge the gap between dataset assets and the execution logic.

### Logic Flow: From Assets to Inference
The `export_test_splits.py` script and the core inference entry points ingest these JSON files to determine which documents to yield from the `lm_dataformat` stream.

Title: Index-Driven Data Extraction Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Data)"
        RAW["The Pile Test Set (JSONL.ZST)"]
    end

    subgraph "Code Entity Space (Logic)"
        INDEX_FILE["assets/test_subsample_indices/{subset}/group{N}.json"]
        EXPORT_SCRIPT["scripts/export_test_splits.py"]
        INFERENCE_ENTRY["save_lm_perplexity_data.py"]
        
        INDEX_FILE -- "Loaded as list" --> EXPORT_SCRIPT
        INDEX_FILE -- "Passed via --doc_indices_path" --> INFERENCE_ENTRY
        
        EXPORT_SCRIPT -- "Filters" --> RAW
        INFERENCE_ENTRY -- "Filters" --> RAW
    end

    subgraph "Output Space"
        FILTERED_JSONL["Filtered Subsample (JSONL.GZ)"]
        PERPLEXITY_DATA["Perplexity Data (.p)"]
    end

    EXPORT_SCRIPT --> FILTERED_JSONL
    INFERENCE_ENTRY --> PERPLEXITY_DATA
```
**Sources:** [assets/test_subsample_indices/arxiv/group0.json:1-240](), [assets/test_subsample_indices/arxiv/group1.json:1-255]()

## Reproducibility Design

The core of the reproducibility design lies in the **static nature** of these files. Runtime random sampling (e.g., using `random.sample()` without a hardcoded seed) introduces variance that makes it impossible to compare model performance precisely if the document sets differ.

### Comparison: Runtime Sampling vs. Static Indices

| Feature | Runtime Random Sampling | lm_perplexity Static Indices |
| :--- | :--- | :--- |
| **Consistency** | Varies per execution | Identical every time |
| **Auditability** | Difficult to verify which docs were used | Indices are version-controlled in Git |
| **Parallelism** | Requires complex coordination for unique splits | Naturally partitioned via `groupN.json` |
| **Sort Order** | Often unordered | Strictly ascending for optimized streaming I/O |

### Index Generation and Sort Ordering
Indices are generated using a seeded random process to ensure they are representative of the subset. Crucially, they are stored in **ascending order** [assets/test_subsample_indices/arxiv/group2.json:1-233](). This is a technical requirement for high-performance data loading: since `lm_dataformat` and standard JSONL readers stream data linearly, having sorted indices allows the reader to fetch the next required document without ever seeking backward or buffering the entire dataset into memory.

### Association with Code Entities
The following diagram maps the file-based index assets to the specific Python components that consume them.

Title: Index Consumption Architecture
```mermaid
graph LR
    subgraph "Asset Storage"
        G0["group0.json"]
        G1["group1.json"]
        G2["group2.json"]
    end

    subgraph "Execution Logic"
        direction TB
        subgraph "save_lm_perplexity_data.py"
            COMPUTE["compute_perplexity_data()"]
        end
        
        subgraph "utils.py"
            LOAD_JSON["load_json()"]
        end
    end

    G0 & G1 & G2 --> LOAD_JSON
    LOAD_JSON --> COMPUTE
    
    style G0 stroke-dasharray: 5 5
    style G1 stroke-dasharray: 5 5
    style G2 stroke-dasharray: 5 5
```
**Sources:** [assets/test_subsample_indices/arxiv/group3.json:1-253](), [assets/test_subsample_indices/arxiv/group0.json:1-10]()

---

# Page: Supported Pile Subsets

# Supported Pile Subsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_subsample_indices/bibliotik/group0.json](assets/test_subsample_indices/bibliotik/group0.json)
- [assets/test_subsample_indices/commoncrawl/group0.json](assets/test_subsample_indices/commoncrawl/group0.json)
- [assets/test_subsample_indices/dm-mathematics/group0.json](assets/test_subsample_indices/dm-mathematics/group0.json)
- [assets/test_subsample_indices/enron/group0.json](assets/test_subsample_indices/enron/group0.json)
- [assets/test_subsample_indices/europarl/group0.json](assets/test_subsample_indices/europarl/group0.json)
- [assets/test_subsample_indices/freelaw/group0.json](assets/test_subsample_indices/freelaw/group0.json)
- [assets/test_subsample_indices/github/group0.json](assets/test_subsample_indices/github/group0.json)
- [assets/test_subsample_indices/gutenberg/group0.json](assets/test_subsample_indices/gutenberg/group0.json)
- [assets/test_subsample_indices/hackernews/group0.json](assets/test_subsample_indices/hackernews/group0.json)

</details>



This page enumerates the 19 dataset subsets from The Pile supported by the `lm_perplexity` benchmark suite. It details the inclusion criteria, the specific datasets that receive pre-computed subsample indices, and those excluded from the splitting process.

## Purpose and Scope

The benchmark is designed to provide a granular evaluation of language models across the diverse domains present in The Pile. To ensure statistical significance while maintaining computational efficiency, the system uses pre-generated index files to select subsets of the official Pile test set [scripts/export_test_splits.py:1-15]().

The pipeline supports two categories of datasets:
1.  **Splittable Datasets**: 19 subsets where the test set is large enough to be partitioned into ten groups (`group0` through `group9`) for parallel or cross-validated evaluation.
2.  **Excluded Datasets**: 3 subsets that are processed as single units without index-based subsampling due to their smaller size or specific formatting.

---

## Supported Subsets (19 Total)

The following subsets have dedicated directories in `assets/test_subsample_indices/`. Each directory contains JSON files defining document indices for the ten evaluation groups.

| Short Name | Pile Dataset Name | Description / Source |
| :--- | :--- | :--- |
| `arxiv` | ArXiv | Scientific papers from the arXiv repository. |
| `bibliotik` | Bibliotik | A large collection of books. |
| `commoncrawl` | CommonCrawl | General web crawl data. |
| `dm-mathematics` | DeepMind Mathematics | Generated mathematics problems and solutions. |
| `enron` | Enron Emails | The Enron corpus of email communications. |
| `europarl` | Europarl | Proceedings of the European Parliament. |
| `freelaw` | FreeLaw | Legal opinions and court documents. |
| `github` | GitHub | Public code repositories and associated metadata. |
| `gutenberg` | Gutenberg (PG-19) | Public domain books from Project Gutenberg. |
| `hackernews` | Hacker News | Post text and comments from Hacker News. |
| `nih-exporter` | NIH ExPORTER | Research projects funded by the NIH. |
| `opensubtitles` | OpenSubtitles | Movie and television subtitles. |
| `openwebtext2` | OpenWebText2 | Web content from URLs shared on Reddit. |
| `pubmed-abstracts` | PubMed Abstracts | Abstracts from biomedical literature. |
| `pubmed-central` | PubMed Central | Full-text articles from PubMed Central. |
| `stackexchange` | StackExchange | Q&A content from the Stack Exchange network. |
| `uspto` | USPTO Backgrounds | Patent background descriptions. |
| `wikipedia` | Wikipedia (en) | English Wikipedia articles. |
| `youtubesubtitles` | YouTubeSubtitles | Transcripts from YouTube videos. |

**Sources:** `assets/test_subsample_indices/` [directory structure](), [scripts/export_test_splits.py:18-40]()

---

## Implementation and Data Flow

The relationship between the Pile subsets and the code is primarily managed via a mapping dictionary and a set of exclusion constants.

### Dataset Mapping Logic
The script `scripts/export_test_splits.py` defines the `DATASET_NAMES_DICT`, which maps the internal "short names" used for folder structures to the official "Pile names" found in the source data [scripts/export_test_splits.py:18-40]().

### Excluded Datasets
Three datasets are explicitly excluded from the index-based splitting logic and are handled as atomic units:
*   `ubuntu-irc`
*   `bookcorpus`
*   `philpapers`

These are defined in the `DATASETS_WITHOUT_SPLIT` list [scripts/export_test_splits.py:42-42]().

### Entity Association Diagram
This diagram shows how the natural language dataset names are associated with internal code constants and the filesystem structure.

**Dataset Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["ArXiv"]
        P2["CommonCrawl"]
        P3["Ubuntu IRC"]
    end

    subgraph "Code Entity Space (scripts/export_test_splits.py)"
        DICT["DATASET_NAMES_DICT"]
        EXCL["DATASETS_WITHOUT_SPLIT"]
    end

    subgraph "Filesystem Space (assets/)"
        DIR1["/test_subsample_indices/arxiv/"]
        DIR2["/test_subsample_indices/commoncrawl/"]
    end

    P1 -- "Maps to 'arxiv'" --> DICT
    P2 -- "Maps to 'commoncrawl'" --> DICT
    P3 -- "Member of" --> EXCL

    DICT -- "Determines Path" --> DIR1
    DICT -- "Determines Path" --> DIR2
```
**Sources:** [scripts/export_test_splits.py:18-42](), [assets/test_subsample_indices/]()

---

## Index Selection and Filtering Flow

The `export_test_splits.py` script acts as the primary consumer of these subsets. It iterates through the Pile test set and uses the pre-computed indices to filter documents for export.

### Processing Logic
1.  **Load Indices**: For a given subset and group (e.g., `bibliotik`, `group0`), the script loads the corresponding JSON file [scripts/export_test_splits.py:65-68]().
2.  **Stream Data**: The script uses `lm_dataformat.Reader` to stream the Pile test set [scripts/export_test_splits.py:63-63]().
3.  **Filter**: Only documents whose index appears in the loaded `group_indices` are written to the output file [scripts/export_test_splits.py:75-77]().

**Subsample Selection Flow**
```mermaid
sequenceDiagram
    participant CLI as "export_test_splits.py"
    participant IDX as "assets/test_subsample_indices/{subset}/group{n}.json"
    participant DATA as "Pile Test Set (Reader)"
    participant OUT as "Filtered Output (.jsonl.zst)"

    CLI->>IDX: Load indices (json.load)
    Note over IDX: e.g. [6, 9, 11, 17, 24...]
    CLI->>DATA: Initialize stream
    loop For each document in Pile Subset
        CLI->>CLI: Increment doc_idx
        alt doc_idx in group_indices
            CLI->>OUT: add_data(doc_text)
        else doc_idx not in group_indices
            CLI->>CLI: Skip document
        end
    end
    CLI->>OUT: commit()
```
**Sources:** [scripts/export_test_splits.py:65-80](), [assets/test_subsample_indices/bibliotik/group0.json:1-21]()

---

## Group Statistics Example

While most subsets target a specific number of documents per group, the actual count varies by the density and size of the original Pile subset.

| Subset | Example Group 0 Indices | Count (Group 0) |
| :--- | :--- | :--- |
| `bibliotik` | `[6, 9, 11, 17, 24, 59, 62, 67, 69, 80, 99, 105, 136, 154, 156, 189, 190, 200, 233]` | 19 |
| `europarl` | `[31, 46, 54, 55, 61, 64, 80, 84, 89, 93, 97, 112, 120, 135, 153, 155]` | 16 |
| `enron` | `[3, 11, 32, 46, 52, 63, 82, 84, 88, 94, 96, 100, 101, 103, 108, 110, 112, 123, 136, 151, 172, 184, 198, 199, 227, 235, 236, 238, 244, 260, 262, 263, 271, 282, 288, 337, 343, 352, 361, 364, 376, 381, 384, 391, 399, 409, 416, 434, 435, 440, 454, 457, 461, 462, 474, 476, 478, 491, 494, 531, 535, 539, 544, 566, 568, 584, 627, 641, 642, 643, 669, 671, 687, 706, 713, 725, 750, 753, 763, 769, 774, 790, 795, 799, 816, 821, 830, 835, 840, 856, 866, 881, 910, 916, 917, 923, 941, 945, 969, 981, 989, 999]` | 103 |

**Sources:** [assets/test_subsample_indices/bibliotik/group0.json:1-21](), [assets/test_subsample_indices/europarl/group0.json:1-18](), [assets/test_subsample_indices/enron/group0.json:1-104]()

---

# Page: Group Partitioning Scheme (group0–group9)

# Group Partitioning Scheme (group0–group9)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_subsample_indices/arxiv/group4.json](assets/test_subsample_indices/arxiv/group4.json)
- [assets/test_subsample_indices/arxiv/group5.json](assets/test_subsample_indices/arxiv/group5.json)
- [assets/test_subsample_indices/arxiv/group6.json](assets/test_subsample_indices/arxiv/group6.json)
- [assets/test_subsample_indices/arxiv/group7.json](assets/test_subsample_indices/arxiv/group7.json)
- [assets/test_subsample_indices/arxiv/group8.json](assets/test_subsample_indices/arxiv/group8.json)
- [assets/test_subsample_indices/arxiv/group9.json](assets/test_subsample_indices/arxiv/group9.json)

</details>



The **Group Partitioning Scheme** is a structured method for dividing the test sets of various Pile subsets into ten distinct, non-overlapping groups. This mechanism enables parallelized evaluation across multiple compute nodes, facilitates cross-validation, and ensures that benchmarks are reproducible by using static index files rather than dynamic sampling.

### Purpose and Scope
The partitioning scheme serves three primary functions:
1.  **Parallelization**: Large evaluation runs can be split across ten workers, each processing one `groupN.json` file.
2.  **Reproducibility**: By storing the exact document indices in `assets/test_subsample_indices/`, the library guarantees that different researchers evaluate on the exact same data subset [assets/test_subsample_indices/arxiv/group4.json:1-248]().
3.  **Data Filtering**: The `export_test_splits.py` script uses these indices to extract specific subsets from the raw Pile test data for offline storage or specialized testing [scripts/export_test_splits.py:1-123]().

---

### Implementation Details

Each dataset (e.g., `arxiv`, `github`, `wikipedia`) contains ten JSON files named `group0.json` through `group9.json`. Each file contains a sorted list of integers representing the 0-based index of the document within the original Pile test set for that specific category.

#### Data Flow: Index to Exported JSONL
The partitioning scheme is operationalized via the `export_test_splits.py` script. The script iterates through the groups and uses the index files to filter the stream of documents provided by `lm_dataformat`.

**Natural Language Space to Code Entity Space**
The following diagram illustrates how abstract "Groups" map to specific file structures and processing logic in the codebase.

| Logic Step | Code Entity / File Path |
| :--- | :--- |
| **Index Storage** | `assets/test_subsample_indices/{dataset}/group{n}.json` |
| **Index Loading** | `json.load()` in `export_test_splits.py` |
| **Data Stream** | `lm_dataformat.Reader` reading `.jsonl.zst` |
| **Filtering Logic** | `if doc_idx in group_indices:` |
| **Export Output** | `lm_dataformat.Archive` writing to `pile_test_splits/` |

**Sources:** [assets/test_subsample_indices/arxiv/group4.json:1-10](), [scripts/export_test_splits.py:70-95]()

---

### Data Flow Diagram
This diagram shows the relationship between the raw Pile data, the static index groups, and the final filtered exports.

**Partitioning and Export Process**
```mermaid
graph TD
    subgraph "Input Assets"
        A["Pile Test Set (.zst)"]
        B["group0.json"]
        C["group1.json"]
        D["groupN.json"]
    end

    subgraph "scripts/export_test_splits.py"
        E["Reader(dataset_path)"]
        F["Index Filter Logic"]
        G["DATASET_NAMES_DICT"]
    end

    subgraph "Output Exports"
        H["group0.jsonl.zst"]
        I["group1.jsonl.zst"]
        J["groupN.jsonl.zst"]
    end

    A --> E
    B --> F
    C --> F
    D --> F
    E --> F
    G --> E
    F --> H
    F --> I
    F --> J
```
**Sources:** [scripts/export_test_splits.py:20-50](), [scripts/export_test_splits.py:76-105]()

---

### Group Distribution Example
The indices within each group are mutually exclusive and typically sorted in ascending order to optimize streaming reads. For example, in the `arxiv` subset:
*   **Group 4** contains indices like `1, 36, 37, 43...` [assets/test_subsample_indices/arxiv/group4.json:2-6]().
*   **Group 5** contains indices like `6, 20, 34, 40...` [assets/test_subsample_indices/arxiv/group5.json:2-6]().
*   **Group 6** contains indices like `0, 4, 12, 23...` [assets/test_subsample_indices/arxiv/group6.json:2-6]().

This ensures that a union of all 10 groups represents a significant, non-overlapping portion of the test set.

#### Index File Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| **Root** | `Array<int>` | A flat list of document offsets [assets/test_subsample_indices/arxiv/group4.json:1-248](). |
| **Ordering** | `Ascending` | Indices are sorted to allow single-pass filtering of the Pile stream [assets/test_subsample_indices/arxiv/group7.json:1-244](). |

**Sources:** [assets/test_subsample_indices/arxiv/group4.json:1-248](), [assets/test_subsample_indices/arxiv/group8.json:1-248](), [assets/test_subsample_indices/arxiv/group9.json:1-215]()

---

### Usage in Parallel Evaluation
When running `save_lm_perplexity_data.py`, the `--doc_indices_path` argument is used to point to a specific group file. This allows 10 different GPU instances to evaluate the same model on different slices of the data simultaneously.

**Parallel Execution Logic**
```mermaid
sequenceDiagram
    participant CLI as save_lm_perplexity_data.py
    participant Utils as utils.py
    participant Model as models.py
    
    Note over CLI: User provides --doc_indices_path assets/.../group0.json
    CLI->>Utils: load_json(doc_indices_path)
    Utils-->>CLI: List of Indices
    loop For each index in List
        CLI->>Model: get_perplexity_data(doc)
        Model-->>CLI: logprobs, tokens
    end
    CLI->>CLI: torch.save(output_path)
```
**Sources:** [lm_perplexity/save_lm_perplexity_data.py:45-65](), [lm_perplexity/utils.py:10-25]()

---

# Page: Scripts and Testing

# Scripts and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity` repository includes auxiliary tools for data preparation and a validation suite to ensure the correctness of core windowing algorithms. These components are located in the `scripts/` and `tests/` directories, respectively. While the core library handles model inference and metric calculation, these auxiliary files facilitate the creation of reproducible dataset splits from The Pile and verify the mathematical integrity of token processing.

### System Workflow and Auxiliary Components

The following diagram illustrates how the auxiliary scripts and tests interact with the core `lm_perplexity` library and external data sources.

**Auxiliary Tooling Overview**
```mermaid
graph TD
    subgraph "External Data"
        Pile["The Pile (Test Set)"]
    end

    subgraph "scripts/"
        ETS["export_test_splits.py"]
    end

    subgraph "assets/"
        Indices["test_subsample_indices/"]
    end

    subgraph "tests/"
        TUtils["test_utils.py"]
    end

    subgraph "lm_perplexity/"
        Utils["utils.py"]
    end

    Pile -->|"Downloaded by"| ETS
    Indices -->|"Filtered by"| ETS
    ETS -->|"Output"| JSONL["Filtered JSONL.zst"]
    
    TUtils -->|"Unit Tests"| Utils
    Utils -->|"get_rolling_token_windows()"| TUtils
```
**Sources:** [scripts/export_test_splits.py:1-10](), [tests/test_utils.py:1-5](), [lm_perplexity/utils.py:61-61]()

---

### 5.1 Export Test Splits Script
The `scripts/export_test_splits.py` utility is responsible for generating the standardized dataset files used for benchmarking. It automates the process of downloading the Pile test set, applying the canonical document indices stored in `assets/`, and exporting a compressed format compatible with the inference scripts.

Key responsibilities of this script include:
*   **Dataset Mapping:** Translating internal short names to official Pile dataset names using `DATASET_NAMES_DICT` [scripts/export_test_splits.py:16-36]().
*   **Index Application:** Loading specific group files (e.g., `group0.json`) to filter documents, ensuring that only the reproducible subsample is exported [scripts/export_test_splits.py:65-72]().
*   **Exclusion Handling:** Managing datasets that do not support standard splitting, defined in `DATASETS_WITHOUT_SPLIT` [scripts/export_test_splits.py:38-38]().

For detailed documentation on the CLI arguments and dataset handling, see **[Export Test Splits Script (scripts/export_test_splits.py)](#5.1)**.

**Sources:** [scripts/export_test_splits.py:1-85]()

---

### 5.2 Test Suite
The project uses `pytest` to validate the utility functions that underpin perplexity calculation. The primary focus of the test suite is `tests/test_utils.py`, which targets the sliding-window logic used to process long documents.

The test suite ensures that the `get_rolling_token_windows()` function correctly handles:
*   **Boundary Conditions:** Documents shorter than the context length or exactly matching it [tests/test_utils.py:19-35]().
*   **Window Offsets:** The correct calculation of `prev_max_index` and `max_index` to avoid overlapping log-probability counts [tests/test_utils.py:46-60]().
*   **Edge Cases:** Behavior when `context_len` is set to 1 or when the input is empty [tests/test_utils.py:9-17]().

For a breakdown of individual test cases and instructions on running the suite, see **[Test Suite (tests/)](#5.2)**.

**Sources:** [tests/test_utils.py:1-92](), [lm_perplexity/utils.py:61-107]()

---

### Summary of Component Relations

| Component | Path | Purpose | Key Code Entity |
| :--- | :--- | :--- | :--- |
| **Data Exporter** | `scripts/export_test_splits.py` | Creates filtered `.jsonl.zst` files from The Pile. | `DATASET_NAMES_DICT` |
| **Logic Validation** | `tests/test_utils.py` | Unit tests for rolling window tokenization. | `test_get_rolling_token_windows` |
| **Core Utility** | `lm_perplexity/utils.py` | The target of the test suite; handles windowing. | `get_rolling_token_windows` |

**Sources:** [scripts/export_test_splits.py:16-16](), [tests/test_utils.py:6-6](), [lm_perplexity/utils.py:61-61]()

---

# Page: Export Test Splits Script (scripts/export_test_splits.py)

# Export Test Splits Script (scripts/export_test_splits.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_subsample_indices/arxiv/group0.json](assets/test_subsample_indices/arxiv/group0.json)
- [assets/test_subsample_indices/bibliotik/group0.json](assets/test_subsample_indices/bibliotik/group0.json)
- [assets/test_subsample_indices/commoncrawl/group0.json](assets/test_subsample_indices/commoncrawl/group0.json)

</details>



The `scripts/export_test_splits.py` script is a utility designed to prepare the Pile test dataset for benchmarking. It automates the process of downloading raw data, mapping dataset identifiers to standardized names, applying pre-computed subsample index filters, and exporting the results into a compressed format compatible with the `lm_perplexity` inference pipeline.

### Purpose and Scope
The script serves as the bridge between the raw **The Pile** dataset and the reproducible benchmarking environment of `lm_perplexity`. Its primary responsibilities include:
*   **Automated Data Retrieval**: Downloading the Pile test set using `best_download`.
*   **Index Filtering**: Consuming the JSON files in `assets/test_subsample_indices/` to select specific document subsets (groups 0-9).
*   **Normalization**: Mapping long Pile dataset names to the short names used throughout this repository.
*   **Serialization**: Writing the filtered data to `.jsonl.zst` files using `lm_dataformat`.

---

### Implementation Details

The script relies on two primary data structures to manage the mapping and filtering of the Pile dataset:

#### Dataset Mapping (`DATASET_NAMES_DICT`)
This dictionary maps the internal Pile dataset names (keys) to the standardized short names (values) used for directory structures and configuration in `lm_perplexity` [scripts/export_test_splits.py:8-30]().

| Pile Internal Name | Short Name |
| :--- | :--- |
| `ArXiv` | `arxiv` |
| `BookCorpus2` | `bookcorpus` |
| `Books3` | `bibliotik` |
| `DM Mathematics` | `dm-mathematics` |
| `Enron Emails` | `enron` |
| `EuroParl` | `europarl` |
| `FreeLaw` | `freelaw` |
| `GitHub` | `github` |
| `Gutenberg (PG-19)` | `gutenberg` |
| `HackerNews` | `hackernews` |
| `NIH Exporter` | `nih-exporter` |
| `OpenSubtitles` | `opensubtitles` |
| `OpenWebText2` | `openwebtext2` |
| `PhilPapers` | `philpapers` |
| `PubMed Abstracts` | `pubmed-abstracts` |
| `PubMed Central` | `pubmed-central` |
| `StackExchange` | `stackexchange` |
| `USPTO Backgrounds` | `uspto` |
| `Ubuntu IRC` | `ubuntu-irc` |
| `Wikipedia (en)` | `wikipedia` |
| `YoutubeSubtitles` | `youtubesubtitles` |

#### Unsplit Datasets (`DATASETS_WITHOUT_SPLIT`)
A list of datasets that do not utilize the group-based subsampling logic: `ubuntu-irc`, `bookcorpus`, and `philpapers` [scripts/export_test_splits.py:32-32]().

**Sources:**
*   [scripts/export_test_splits.py:8-32]()

---

### Data Flow and Code Entity Space

The following diagrams illustrate how the script transforms raw Pile data into the filtered exports used by the inference engine.

#### Logic Flow: Raw Data to Filtered JSONL
This diagram shows the relationship between the CLI arguments, the index files, and the final output.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs CLI"]
        Pile["The Pile Test Set"]
    end

    subgraph "Code Entity Space"
        CLI["scripts/export_test_splits.py"]
        BD["best_download"]
        IDX["assets/test_subsample_indices/"]
        LMD["lm_dataformat.Archive"]
        DICT["DATASET_NAMES_DICT"]
    end

    User -- "--group_idx 0" --> CLI
    CLI -- "downloads" --> BD
    BD -- "fetches" --> Pile
    CLI -- "lookup short name" --> DICT
    CLI -- "load indices" --> IDX
    CLI -- "filter & write" --> LMD
    LMD -- "output" --> OutFile[".jsonl.zst"]
```
**Sources:**
*   [scripts/export_test_splits.py:46-105]()

#### Implementation Diagram: `export_test_splits.py`
This diagram associates specific code entities with their functional roles during execution.

```mermaid
graph LR
    subgraph "Input Processing"
        Args["argparse.ArgumentParser"]
        Indices["json.load(index_file)"]
    end

    subgraph "Processing Loop"
        Reader["lm_dataformat.Reader"]
        Filter["if doc_idx in group_indices"]
        Mapper["DATASET_NAMES_DICT[pile_set_name]"]
    end

    subgraph "Output Generation"
        Archive["lm_dataformat.Archive"]
        Writer["Archive.add_data(text, meta)"]
    end

    Args --> Reader
    Reader --> Filter
    Filter --> Mapper
    Mapper --> Writer
    Writer --> Archive
```
**Sources:**
*   [scripts/export_test_splits.py:35-105]()

---

### Execution Logic

The script follows a linear execution path within the `if __name__ == "__main__":` block:

1.  **Argument Parsing**: Accepts `--group_idx` (0-9) to determine which subsample group to export and `--out_dir` to specify the destination [scripts/export_test_splits.py:37-43]().
2.  **Data Acquisition**: Uses `best_download.download_file` to retrieve the Pile test set (`test.jsonl.zst`) from the official EleutherAI mirrors [scripts/export_test_splits.py:46-51]().
3.  **Index Loading**: Iterates through all subdirectories in `assets/test_subsample_indices/`, loading the `group{idx}.json` file for each dataset [scripts/export_test_splits.py:61-71]().
4.  **Streaming and Filtering**:
    *   Initializes an `lm_dataformat.Reader` to stream the downloaded test set [scripts/export_test_splits.py:76-76]().
    *   Tracks a `global_idx` for each dataset type encountered in the stream [scripts/export_test_splits.py:73-73]().
    *   If the current `global_idx` exists in the loaded `group_indices` for that specific dataset, the document is added to the output archive [scripts/export_test_splits.py:90-100]().
5.  **Finalization**: The `lm_dataformat.Archive` is committed, resulting in a series of `.jsonl.zst` files organized by short name in the output directory [scripts/export_test_splits.py:105-105]().

### Dependencies
*   `best_download`: Handles robust downloading of the large Pile dataset files.
*   `lm_dataformat`: Used for reading the original Pile format and writing the filtered output shards.
*   `json`: Used to parse the index files located in `assets/test_subsample_indices/`.

**Sources:**
*   [scripts/export_test_splits.py:1-6]()
*   [scripts/export_test_splits.py:46-51]()
*   [scripts/export_test_splits.py:76-105]()

---

# Page: Test Suite (tests/)

# Test Suite (tests/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `tests/` directory contains the automated verification suite for the `lm_perplexity` library. Currently, the test suite focuses on validating the core tokenization logic used to process long documents into overlapping windows for language model inference.

## Overview

The primary goal of the test suite is to ensure the correctness of the `get_rolling_token_windows()` function located in `lm_perplexity/utils.py`. This function is critical to the pipeline as it determines how input text is sliced into segments that fit within a model's `context_len` while maintaining the "rolling" window necessary for accurate perplexity calculation across long sequences.

### Test Execution
The suite is built using the `pytest` framework. To execute all tests, run the following command from the repository root:

```bash
pytest tests/test_utils.py
```

## Logic Verification: get_rolling_token_windows()

The function `get_rolling_token_windows()` [lm_perplexity/utils.py:46-77]() is responsible for taking a list of token IDs and converting them into a list of tuples. Each tuple contains `(input_tokens, target_tokens)`, where `target_tokens` are the labels for which the model will calculate log-probabilities.

### Mapping Natural Language to Code Entities

The following diagram illustrates how the testing suite validates the transformation from raw token sequences to the structured windows required by the inference backends.

**Diagram: Token Windowing Test Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Document Text"]
    end

    subgraph "Code Entity Space (tests/test_utils.py)"
        B["token_ids (List[int])"]
        C["get_rolling_token_windows()"]
        D["Test Cases (7 scenarios)"]
        E["Assertions (Expected Windows)"]
    end

    A -- "Tokenized by HF Tokenizer" --> B
    B -- "Input Argument" --> C
    D -- "Defines context_len & max_seq_len" --> C
    C -- "Returns List[Tuple]" --> E
```
Sources: [lm_perplexity/utils.py:46-77](), [tests/test_utils.py:5-75]()

## Test Cases

The test suite in `tests/test_utils.py` [tests/test_utils.py:1-75]() covers seven distinct scenarios to ensure robustness against edge cases and standard operations.

### 1. Standard Rolling Window
Validates that when a document exceeds the `max_seq_len`, the function correctly creates a subsequent window where the `context_len` from the previous window serves as the prefix for the next set of targets.
*   **Source:** [tests/test_utils.py:5-14]()

### 2. Context Length of 1
Tests the behavior when `context_len` is set to the minimum value. This ensures the model always has at least one token of context for every prediction after the very first token.
*   **Source:** [tests/test_utils.py:17-26]()

### 3. Context Length Equals Max Sequence Length
Tests the edge case where `context_len == max_seq_len`. In this scenario, every window (except the first) uses the entire previous window as context for a single new target token.
*   **Source:** [tests/test_utils.py:29-38]()

### 4. Empty Input
Ensures that providing an empty list of tokens returns an empty list of windows without crashing.
*   **Source:** [tests/test_utils.py:41-45]()

### 5. Input Shorter than Max Sequence Length
Verifies that documents smaller than the model's maximum capacity are processed as a single window with no context (since there is no preceding window to draw from).
*   **Source:** [tests/test_utils.py:48-54]()

### 6. Input Exactly Equal to Max Sequence Length
Verifies the boundary condition where the number of tokens exactly matches the `max_seq_len`.
*   **Source:** [tests/test_utils.py:57-63]()

### 7. Partial Final Window
Validates the logic for the final segment of a document that does not perfectly fill a `max_seq_len` window. It ensures the remaining tokens are captured and prefixed with the appropriate amount of context.
*   **Source:** [tests/test_utils.py:66-75]()

## Data Flow in Windowing

The following diagram demonstrates how `get_rolling_token_windows` partitions data, which is the logic verified by the tests described above.

**Diagram: Windowing Data Flow**
```mermaid
flowchart LR
    subgraph "Input"
        tokens["token_ids"]
    end

    subgraph "lm_perplexity/utils.py"
        direction TB
        proc["get_rolling_token_windows"]
        stride["Stride = max_seq_len - context_len"]
    end

    subgraph "Output (List of Tuples)"
        W1["Window 1: (full_seq, target_seq)"]
        W2["Window 2: (full_seq, target_seq)"]
    end

    tokens --> proc
    stride --> proc
    proc --> W1
    proc --> W2
```
Sources: [lm_perplexity/utils.py:46-77](), [tests/test_utils.py:5-14]()

## Summary Table of Test Scenarios

| Test Function | Logic Covered | Key Parameters |
| :--- | :--- | :--- |
| `test_get_rolling_token_windows` | Standard multi-window overlap | `max_seq_len=10, context_len=5` |
| `test_get_rolling_token_windows_context_1` | Minimal context overlap | `max_seq_len=10, context_len=1` |
| `test_get_rolling_token_windows_context_max` | Maximum context overlap | `max_seq_len=10, context_len=10` |
| `test_get_rolling_token_windows_empty` | Zero-length input handling | `tokens=[]` |
| `test_get_rolling_token_windows_short` | Single window, no context | `len(tokens) < max_seq_len` |
| `test_get_rolling_token_windows_exact` | Boundary check | `len(tokens) == max_seq_len` |
| `test_get_rolling_token_windows_remainder` | Trailing token handling | `len(tokens) % stride != 0` |

Sources: [tests/test_utils.py:5-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/test_subsample_indices/arxiv/group0.json](assets/test_subsample_indices/arxiv/group0.json)
- [assets/test_subsample_indices/arxiv/group1.json](assets/test_subsample_indices/arxiv/group1.json)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical abbreviations used throughout the `lm_perplexity` repository. It serves as a reference for onboarding engineers to understand the implementation details and the mathematical foundations of the benchmarking pipeline.

## 1. Core Domain Concepts

### Perplexity (PPL)
A measurement of how well a probability distribution or probability model predicts a sample. In this codebase, it is calculated as the exponentiated average negative log-likelihood of a sequence. The computation is handled in the second stage of the pipeline [lm_perplexity/compute_perplexity.py:1-55]().

### Bits Per Byte (BPB)
A metric used to evaluate language models, particularly when comparing models with different tokenizers. It represents the average number of bits required to encode each byte of the raw text.
*   **Implementation:** Calculated in `compute_perplexity.py` by dividing the total negative log-likelihood by the total number of bytes in the source text (multiplied by $\log(2)$) [lm_perplexity/compute_perplexity.py:44-45]().

### Rolling Window Tokenization
A method for processing long documents that exceed a model's maximum context length. Instead of truncating, the model slides a window across the text to ensure every token (except the very first few) is predicted using a substantial amount of preceding context.
*   **Key Function:** `get_rolling_token_windows()` [lm_perplexity/utils.py:5-42]().

---

## 2. Codebase Entities and Data Structures

### Perplexity Data (.p file)
An intermediate binary file generated by the first stage of the pipeline. It stores the raw log-probabilities and byte counts for every document processed, allowing for cheap re-computation of metrics without re-running model inference.
*   **Storage Format:** A list of dictionaries, where each dictionary contains `logprobs` (List of floats) and `bytes` (integer) [lm_perplexity/save_lm_perplexity_data.py:57-61]().
*   **Serialization:** Handled via `torch.save` [lm_perplexity/save_lm_perplexity_data.py:65]().

### Model Config
A JSON object defining the parameters for initializing a model backend. 
*   **GPT-2 Fields:** `model_type`, `model_name`, `context_len`, `device` [preset_configs/gpt2_small.json:1-6]().
*   **GPT-3 Fields:** `model_type`, `engine`, `context_len` [preset_configs/gpt3_davinci.json:1-5]().

### Subsample Indices
JSON arrays containing integer offsets used to select specific documents from a larger dataset (like The Pile). These are stored in `assets/test_subsample_indices/` and ensure that benchmarks are performed on identical subsets of data across different runs [assets/test_subsample_indices/arxiv/group0.json:1-240]().

---

## 3. System Architecture Diagrams

### Data Flow: From Text to Metrics
This diagram illustrates the transformation of raw natural language data into final perplexity scores, mapping the process to specific code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Text (JSONL/ZST)"]
        B["Pile Subsets (e.g., ArXiv)"]
    end

    subgraph "Code Entity Space"
        C["Reader: lm_dataformat.Reader"]
        D["Tokenizer: transformers.AutoTokenizer"]
        E["Backend: GPT2LM / GPT3LM"]
        F["Intermediate: .p (torch.save)"]
        G["Metric: compute_perplexity.py"]
        H["Output: perplexity.json"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E -- "get_perplexity_data()" --> F
    F --> G
    G --> H
```
**Sources:** [lm_perplexity/models.py:72-88](), [lm_perplexity/save_lm_perplexity_data.py:38-65](), [lm_perplexity/compute_perplexity.py:27-55]()

### Inference Logic: Windowing and Logprobs
This diagram bridges the conceptual "Rolling Window" to the internal functions and classes that implement it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Full Document Text"]
        Win["Sliding Context Windows"]
    end

    subgraph "Code Entity Space"
        Utils["utils.get_rolling_token_windows()"]
        LM["LM.get_perplexity_data()"]
        Torch["torch.nn.CrossEntropyLoss"]
        OpenAI["openai.Completion.create"]
    end

    Doc --> Utils
    Utils -- "List[Tokens]" --> Win
    Win --> LM
    LM -- "if GPT2LM" --> Torch
    LM -- "if GPT3LM" --> OpenAI
    Torch -- "log_softmax" --> Logprobs["Log Probabilities"]
    OpenAI -- "echo=True" --> Logprobs
```
**Sources:** [lm_perplexity/utils.py:5-42](), [lm_perplexity/models.py:108-129](), [lm_perplexity/models.py:165-188]()

---

## 4. Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **`context_len`** | The maximum number of tokens the model can process in a single forward pass. | [preset_configs/gpt2_small.json:4]() |
| **`model_type`** | Discriminator used in the factory pattern to instantiate either `GPT2LM` or `GPT3LM`. | [lm_perplexity/models.py:20-25]() |
| **`logprobs`** | The logarithm of the probabilities assigned by the model to the actual tokens in the text. | [lm_perplexity/models.py:126-129]() |
| **`WaitBlocker`** | A utility class to manage OpenAI API rate limits by implementing exponential backoff. | [lm_perplexity/utils.py:45-56]() |
| **`groupID`** | An identifier (group0-group9) representing a 10% slice of a dataset for parallelization. | [assets/test_subsample_indices/arxiv/group1.json:1-255]() |

**Sources:** [lm_perplexity/models.py:20-25](), [lm_perplexity/models.py:126-129](), [lm_perplexity/utils.py:45-56](), [preset_configs/gpt2_small.json:1-6]()