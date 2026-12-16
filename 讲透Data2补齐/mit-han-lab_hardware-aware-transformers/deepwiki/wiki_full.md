# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/curve.jpg](assets/curve.jpg)
- [assets/overview.jpg](assets/overview.jpg)
- [assets/results.jpg](assets/results.jpg)
- [assets/teaser.jpg](assets/teaser.jpg)

</details>



The **Hardware-Aware Transformer (HAT)** project, developed by the MIT HAN Lab, provides a framework for designing and deploying efficient Transformer models tailored to specific hardware constraints. Standard Transformers often carry redundant parameters that do not contribute equally to performance across different hardware backends (e.g., CPU vs. GPU vs. IoT devices). HAT addresses this by introducing a "train once, search many" paradigm.

## Core Goals and Methodology

The project aims to reduce the computational cost of Neural Architecture Search (NAS) for NLP by over 10,000× while achieving up to 3× speedup on target hardware [README.md:20-27](). Instead of training thousands of individual models, HAT trains a single **SuperTransformer**—a large supernet that contains numerous weight-sharing **SubTransformers**.

### The Three-Stage Pipeline

1.  **SuperTransformer Training**: A large supernet is trained using a weight-sharing strategy. During training, different SubTransformers are sampled and updated, ensuring that any sub-architecture within the search space can perform inference without further training [README.md:20-20]().
2.  **Latency-Aware Search**: Hardware-specific latency predictors are built by profiling the target device. An evolutionary search algorithm then explores the SuperTransformer space to find architectures that maximize performance (BLEU score) within a given latency budget [README.md:20-24]().
3.  **SubTransformer Deployment**: The best-performing SubTransformers are extracted from the SuperTransformer and deployed.

### Hardware Targets and Datasets
HAT supports a variety of translation benchmarks and hardware backends:
*   **Datasets**: WMT'14 (En-De, En-Fr), WMT'19 (En-De), and IWSLT'14 (De-En) [README.md:43-48]().
*   **Hardware Targets**: Raspberry Pi (ARM Cortex-A72), Intel Xeon E5-2640 CPU, and NVIDIA TITAN Xp GPU [README.md:66-68]().

---

## System Architecture

The following diagram illustrates how the natural language processing requirements are mapped to the core code entities within the repository.

### Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Translation Task"] --> B["Hardware Constraints"]
        B --> C["Deployment Model"]
    end

    subgraph "Code Entity Space"
        direction TB
        D["fairseq/tasks/translation.py"] -- "Defines Task" --> E["fairseq/models/transformer_super.py"]
        E -- "SuperTransformer" --> F["fairseq/evolution.py"]
        G["latency_predictor.py"] -- "Latency Feedback" --> F
        F -- "Search Result" --> H["SubTransformer Config"]
        H --> I["train.py --train-subtransformer"]
    end

    A -.-> D
    B -.-> G
    C -.-> I
```
**Sources:** [README.md:20-24](), [fairseq/models/transformer_super.py:1-20](), [evo_search.py:1-30]()

---

## Pipeline Execution Flow

The HAT framework bridges the gap between high-level architectural search and low-level hardware profiling through a structured multi-stage execution.

### Search and Deployment Flow

```mermaid
sequenceDiagram
    participant HW as "Hardware Target"
    participant LP as "latency_predictor.py"
    participant ST as "TransformerSuperModel"
    participant EV as "evo_search.py"
    participant TR as "train.py"

    HW->>LP: Profile Latency (latency_dataset.py)
    ST->>EV: Provide Supernet Weights
    LP->>EV: Provide Latency Constraints
    EV->>EV: Run Evolution (Evolution Class)
    EV->>TR: Output SubTransformer Config
    TR->>HW: Deploy/Fine-tune SubTransformer
```
**Sources:** [README.md:20-24](), [latency_dataset.py:1-15](), [evo_search.py:1-50]()

---

## Repository Organization

The repository is built on top of the `fairseq` framework but extends it with custom modules to support elastic dimensions and evolutionary search.

| Component | Description | Key Files |
| :--- | :--- | :--- |
| **SuperNet Logic** | Modules supporting elastic hidden dims and heads. | `fairseq/modules/linear_super.py`, `fairseq/models/transformer_super.py` |
| **Search Engine** | Evolutionary algorithm and latency predictors. | `evo_search.py`, `latency_predictor.py`, `fairseq/evolution.py` |
| **Configurations** | Shell scripts and YAML for various tasks. | `configs/` |
| **Data Utilities** | Preprocessing and model downloading. | `download_model.py`, `configs/*/preprocess.sh` |

For a detailed breakdown of the file system, see [Repository Structure](#1.2).

---

## Further Exploration

To dive deeper into specific parts of the HAT project, refer to the following pages:

*   **[Getting Started](#1.1)**: Installation steps, environment setup, and running your first model.
*   **[Repository Structure](#1.2)**: A comprehensive map of the codebase and the relationship between HAT and `fairseq`.
*   **Core Architecture**: Understanding the `TransformerSuperModel` and its underlying super-modules.
*   **Training Pipeline**: Details on training supernets and extracting sub-architectures.
*   **Latency Modeling**: How to build hardware-specific latency predictors.
*   **Evolutionary Search**: The mechanics of the search algorithm.
*   **Dataset Support**: Configuration and evaluation for WMT and IWSLT tasks.

**Sources:** [README.md:32-39](), [README.md:50-58](), [README.md:61-68]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/get_preprocessed.sh](configs/iwslt14.de-en/get_preprocessed.sh)
- [configs/iwslt14.de-en/preprocess.sh](configs/iwslt14.de-en/preprocess.sh)
- [configs/wmt14.en-de/get_preprocessed.sh](configs/wmt14.en-de/get_preprocessed.sh)
- [configs/wmt14.en-de/preprocess.sh](configs/wmt14.en-de/preprocess.sh)
- [configs/wmt14.en-fr/get_preprocessed.sh](configs/wmt14.en-fr/get_preprocessed.sh)
- [configs/wmt14.en-fr/preprocess.sh](configs/wmt14.en-fr/preprocess.sh)
- [configs/wmt19.en-de/get_preprocessed.sh](configs/wmt19.en-de/get_preprocessed.sh)
- [configs/wmt19.en-de/preprocess.sh](configs/wmt19.en-de/preprocess.sh)

</details>



This page provides a step-by-step guide for setting up the Hardware-Aware Transformer (HAT) environment. It covers installation, data preparation, model acquisition, and running initial tests to verify the setup.

## 1. Installation

The HAT codebase is built upon the `fairseq` framework. To ensure all dependencies are correctly resolved and the environment is configured for development, it is recommended to install the package in editable mode.

```bash
git clone https://github.com/mit-han-lab/hardware-aware-transformers.git
cd hardware-aware-transformers
pip install --editable .
```

**Sources:**
* [README.md:32-39]()

---

## 2. Data Preparation

HAT supports several Machine Translation benchmarks. For each task, a dedicated configuration directory exists containing shell scripts for data acquisition and preprocessing.

### Supported Tasks and Task Names
| Task | `task_name` |
|:---:|:---:|
| WMT'14 En-De | `wmt14.en-de` |
| WMT'14 En-Fr | `wmt14.en-fr` |
| WMT'19 En-De | `wmt19.en-de` |
| IWSLT'14 De-En | `iwslt14.de-en` |

### Preprocessing Workflow
You can either run the full preprocessing pipeline (which involves tokenization via Moses and BPE encoding) or download pre-binarized data directly.

**Option A: Full Preprocessing**
This script clones external repositories (`mosesdecoder`, `subword-nmt`), downloads raw data, applies BPE, and runs `preprocess.py` to generate binary files in `data/binary/`.
```bash
# Example for IWSLT'14
bash configs/iwslt14.de-en/preprocess.sh
```

**Option B: Direct Download (Recommended)**
Downloads the preprocessed `.tgz` archive and extracts it into the appropriate `data/binary/` subdirectory.
```bash
bash configs/[task_name]/get_preprocessed.sh
```

**Data Flow: From Raw to Binary**
The following diagram illustrates the transformation of data from external sources into the format required by the HAT training and evaluation scripts.

### Data Preparation Pipeline
```mermaid
graph TD
    subgraph "External Resources"
        URL["Dataset URLs"]
        MOSES["Moses GitHub"]
        BPE["Subword-NMT GitHub"]
    end

    subgraph "Preprocessing Scripts"
        PRE["preprocess.sh"]
        GET["get_preprocessed.sh"]
    end

    subgraph "Code Entities"
        PP_PY["preprocess.py"]
        BIN["data/binary/[task_name]"]
    end

    URL --> PRE
    MOSES --> PRE
    BPE --> PRE
    PRE --> PP_PY
    PP_PY --> BIN
    GET --> BIN
```

**Sources:**
* [README.md:41-59]()
* [configs/iwslt14.de-en/preprocess.sh:1-138]()
* [configs/wmt14.en-de/preprocess.sh:1-32]()
* [configs/wmt14.en-fr/get_preprocessed.sh:1-10]()
* [configs/wmt19.en-de/get_preprocessed.sh:1-10]()

---

## 3. Downloading Pre-trained Models

The project provides over 50 pre-trained SubTransformers optimized for different hardware targets (Raspberry Pi, Intel Xeon, Nvidia TITAN Xp). These can be downloaded using the provided URLs in the README or via the `download_model.py` utility.

### Model Naming Convention
Models are named following the pattern: `HAT_[task]_[hardware]@[latency]_bleu@[score].pt`.

Example targets:
* **Raspberry Pi:** Optimized for ARM Cortex-A72 CPU.
* **Intel Xeon:** Optimized for E5-2640 CPU.
* **Nvidia TITAN Xp:** Optimized for GPU execution.

**Sources:**
* [README.md:61-68]()

---

## 4. Running a Quick Test

Once the environment is installed and data is prepared, you can verify the setup by running a test script. The test scripts typically invoke `generate.py` (the fairseq sequence generator) and calculate BLEU scores.

### End-to-End Execution Flow
The following diagram maps the logical "Quick Test" steps to the specific code entities and scripts involved in the process.

### Testing Execution Logic
```mermaid
graph LR
    subgraph "User Input"
        CONFIG["SubTransformer YAML"]
        MODEL["Pre-trained .pt Checkpoint"]
    end

    subgraph "Execution Layer"
        TEST_SH["configs/[task]/test.sh"]
        GEN_PY["generate.py"]
    end

    subgraph "Fairseq Core"
        TRANS_SUPER["TransformerSuperModel"]
        SEQ_GEN["SequenceGenerator"]
    end

    CONFIG --> TEST_SH
    MODEL --> TEST_SH
    TEST_SH --> GEN_PY
    GEN_PY --> TRANS_SUPER
    GEN_PY --> SEQ_GEN
    SEQ_GEN --> BLEU["BLEU Score Output"]
```

**Sources:**
* [README.md:61-68]()
* [configs/wmt14.en-de/preprocess.sh:21-31]() (Reflects usage of `preprocess.py` which shares logic with `generate.py` arguments)

---

## 5. Summary of Dependencies

| Dependency | Purpose | Source |
|:---|:---|:---|
| `torch` | Deep learning framework | [README.md:20]() |
| `fairseq` | Underlying NMT framework | [README.md:38]() |
| `mosesdecoder` | Tokenization and cleaning | [configs/iwslt14.de-en/preprocess.sh:7]() |
| `subword-nmt` | BPE (Byte Pair Encoding) | [configs/iwslt14.de-en/preprocess.sh:12]() |

**Sources:**
* [README.md:38]()
* [configs/iwslt14.de-en/preprocess.sh:1-22]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/code.png](assets/code.png)
- [assets/paper_thumbnail.png](assets/paper_thumbnail.png)
- [assets/slides_thumbnail.png](assets/slides_thumbnail.png)
- [assets/video_thumbnail.png](assets/video_thumbnail.png)

</details>



The Hardware-Aware Transformer (HAT) repository is structured to separate the core neural architecture search (NAS) logic from the underlying modeling framework. It builds upon **fairseq**, extending it with "SuperTransformer" capabilities that allow a single set of weights to support thousands of different architectural configurations (SubTransformers) [README.md:19-21]().

## High-Level Overview

The repository is organized into four primary functional areas:
1.  **Core Framework (`fairseq/`)**: The modified fairseq library containing HAT-specific super-modules and the SuperTransformer model definition.
2.  **Configuration Management (`configs/`)**: A hierarchical collection of shell scripts and YAML files defining search spaces, training hyperparameters, and pre-searched architectures for various hardware targets.
3.  **Latency Modeling (`latency_dataset/`)**: Data and predictors used to estimate the inference speed of a given SubTransformer on specific hardware (e.g., Raspberry Pi, Intel Xeon).
4.  **Execution Scripts (Root Directory)**: Entry points for training, evolutionary search, and latency profiling.

### System Data Flow Diagram
The following diagram illustrates how the repository components interact during the HAT pipeline, from SuperTransformer training to SubTransformer deployment.

"HAT System Data Flow"
```mermaid
graph TD
    subgraph "Root Directory"
        TRAIN["train.py"]
        EVO["evo_search.py"]
        LAT["latency_dataset.py"]
    end

    subgraph "fairseq/models/"
        TSM["transformer_super.py<br/>(TransformerSuperModel)"]
    end

    subgraph "fairseq/modules/"
        SM["Super Modules<br/>(LinearSuper, LayerNormSuper)"]
    end

    subgraph "latency_dataset/"
        CSV["Hardware Latency CSVs"]
        PRED["latency_predictor.py<br/>(MLP Predictor)"]
    end

    subgraph "configs/"
        YML["Search Space YAMLs"]
        SH["preprocess.sh"]
    end

    YML -->|"defines space"| TSM
    TSM -->|"uses"| SM
    TRAIN -->|"samples configs"| TSM
    LAT -->|"profiles hardware"| CSV
    CSV -->|"trains"| PRED
    PRED -->|"filters candidates"| EVO
    TSM -->|"evaluates fitness"| EVO
    EVO -->|"outputs"| SUB["SubTransformer Config"]
```
Sources: [README.md:19-24](), [fairseq/models/transformer_super.py:1-50](), [latency_dataset.py:1-20](), [evo_search.py:1-30]()

---

## Directory Detail

### `fairseq/`
This directory contains the modified fairseq source code. The HAT implementation is largely contained within:
*   **`models/transformer_super.py`**: Defines the `TransformerSuperModel` class, which manages the sampling of SubTransformers via the `set_sample_config()` method.
*   **`modules/`**: Contains "Super" versions of standard layers (e.g., `LinearSuper`, `EmbeddingSuper`). These modules maintain the largest possible weight matrix and slice it dynamically based on the sampled architecture.
*   **`evolution.py`**: Implements the evolutionary search algorithm used to find optimal architectures under latency constraints.

### `configs/`
Organized by dataset (e.g., `wmt14.en-de`, `iwslt14.de-en`), this directory contains the operational logic for the HAT pipeline [README.md:43-48]():
*   **`preprocess.sh` / `get_preprocessed.sh`**: Scripts for data preparation and binarization [README.md:50-58]().
*   **`subtransformer/`**: YAML files defining specific, pre-searched SubTransformer architectures (e.g., `HAT_wmt14ende_raspberrypi@3.5s_bleu@25.8`) [README.md:66]().
*   **`latency_dataset/` & `latency_predictor/`**: YAML configurations for profiling and training the MLP-based latency models.

### `latency_dataset/`
This directory serves as the storage for hardware-specific profiling data:
*   **CSV Files**: Contain (architecture_feature, latency) pairs collected from physical hardware.
*   **`predictors/`**: Stores trained `.pt` files for the `LatencyPredictor` class [latency_predictor.py:1-15]().

---

## Root-Level Scripts

The root directory contains the primary interfaces for interacting with the HAT framework:

| Script | Purpose | Key Functionality |
| :--- | :--- | :--- |
| `train.py` | Training entry point | Supports training the SuperTransformer or a specific SubTransformer via the `--train-subtransformer` flag. |
| `evo_search.py` | Architecture search | Runs evolutionary search using a trained SuperTransformer and a Latency Predictor. |
| `latency_dataset.py`| Hardware profiling | Samples random architectures and measures their execution time on the local device. |
| `latency_predictor.py`| Predictor training | Trains an MLP to predict latency based on the data generated by `latency_dataset.py`. |
| `generate.py` | Inference/Evaluation | Fairseq-based script for generating translations and calculating BLEU scores. |

### Code Entity Mapping
This diagram maps high-level HAT concepts to their specific implementation files and classes within the repository.

"HAT Concept to Code Entity Mapping"
```mermaid
classDiagram
    class SuperTransformer {
        fairseq/models/transformer_super.py
        TransformerSuperModel
        set_sample_config()
    }
    class ElasticLayers {
        fairseq/modules/
        LinearSuper
        MultiheadAttentionSuper
    }
    class SearchAlgorithm {
        evo_search.py
        fairseq/evolution.py
        Evolution Class
    }
    class LatencyModel {
        latency_predictor.py
        LatencyPredictor Class
        Net(nn.Module)
    }
    class Configuration {
        configs/dataset/space.yml
        configs/dataset/subtransformer/
    }

    SuperTransformer "1" *-- "many" ElasticLayers : contains
    SearchAlgorithm --> SuperTransformer : queries fitness
    SearchAlgorithm --> LatencyModel : queries constraint
    Configuration --> SuperTransformer : defines bounds
```
Sources: [fairseq/models/transformer_super.py:1-100](), [latency_predictor.py:1-50](), [README.md:62-68]()

---

## Framework Separation

HAT is designed as a modular extension of fairseq. The core fairseq components (data loading, optimization, task definitions) remain largely intact, while the model architecture is replaced by the SuperTransformer [LICENSE:29-35]().

*   **Standard Fairseq**: `fairseq/tasks/`, `fairseq/data/`, `fairseq/optim/`.
*   **HAT Extensions**: `fairseq/models/transformer_super.py`, `fairseq/modules/*_super.py`, and the evolutionary search logic in `fairseq/evolution.py`.

This separation allows HAT to leverage the robust training utilities of fairseq while providing the flexibility required for hardware-aware architectural optimization.

Sources: [LICENSE:1-50](), [README.md:19-24](), [fairseq/models/transformer_super.py:1-50]()

---

# Page: Core Architecture: SuperTransformer

# Core Architecture: SuperTransformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)
- [configs/wmt14.en-fr/supertransformer/space0.yml](configs/wmt14.en-fr/supertransformer/space0.yml)
- [configs/wmt19.en-de/supertransformer/space0.yml](configs/wmt19.en-de/supertransformer/space0.yml)

</details>



The **SuperTransformer** is the foundational weight-sharing supernet of the Hardware-Aware Transformer (HAT) framework. It is designed to encapsulate a vast search space of potential Transformer architectures within a single set of "super-weights." This design allows for the extraction of thousands of different **SubTransformers**—each with unique dimensions and layer counts—without requiring individual retraining for each configuration [README.md:19-21]().

### Concept: Weight-Sharing Supernet

The SuperTransformer contains the maximum possible dimensions for every component (embeddings, hidden layers, attention heads). During training, different SubTransformers are sampled, and only the relevant "slices" of these super-weights are updated. Once the SuperTransformer is trained, any SubTransformer within the defined search space can be evaluated for performance (e.g., BLEU score) by simply loading the corresponding weights from the supernet.

#### High-Level System Flow
The diagram below illustrates how the SuperTransformer acts as the parent container for the hardware-aware search process.

**SuperTransformer to SubTransformer Extraction**
```mermaid
graph TD
    subgraph "SuperTransformer (Supernet)"
        A["SuperWeights (Max Dimensions)"]
        B["Search Space Config (YAML)"]
    end

    subgraph "Sampling Logic"
        C["set_sample_config()"]
    end

    subgraph "SubTransformer (Sampled)"
        D["Sliced Weights"]
        E["Specific Architecture"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
```
**Sources:** [README.md:23-25](), [configs/wmt14.en-de/supertransformer/space0.yml:35-67]()

---

### TransformerSuper Model
The implementation of the supernet is centered around the `TransformerSuperModel` class. This model extends the standard Transformer architecture to support dynamic resizing. It consists of a `TransformerSuperEncoder` and a `TransformerSuperDecoder`, which are capable of reconfiguring their internal dimensions on-the-fly via a configuration dictionary.

A key feature of this model is the **Arbitrary Encoder-Decoder Attention**, which allows the decoder to attend to a variable number of encoder layers, rather than just the final one [configs/wmt14.en-de/supertransformer/space0.yml:64-66]().

For details, see [TransformerSuper Model](#2.1).

**Sources:** [configs/iwslt14.de-en/supertransformer/space1.yml:1-63]()

---

### Super Modules
To enable weight sharing, standard PyTorch layers are replaced with "Super" variants. These modules (found in `fairseq/modules/`) manage the weight slicing logic:
*   **`EmbeddingSuper`**: Handles elastic embedding dimensions.
*   **`LinearSuper`**: Supports elastic input and output features.
*   **`MultiheadAttentionSuper`**: Supports elastic query/key/value dimensions and a variable number of attention heads.
*   **`LayerNormSuper`**: Adapts to the current embedding dimension.

These modules store the full-sized weight tensors but only use a subset of the indices during the forward pass based on the sampled configuration.

For details, see [Super Modules](#2.2).

**Super Module Weight Slicing**
```mermaid
graph LR
    subgraph "SuperModule Storage"
        W["Full Weight Matrix [Max_Out, Max_In]"]
    end

    subgraph "Runtime Execution"
        S["Slicing Operation"]
        subgraph "SubTransformer View"
            SW["Sub-Weight [Target_Out, Target_In]"]
        end
    end

    W --> S
    S --> SW
```
**Sources:** [README.md:19-21]()

---

### Search Space Configuration
The dimensions of the SuperTransformer and the boundaries of the SubTransformer search space are defined in YAML configuration files (e.g., `space0.yml`, `space1.yml`). These files specify:
*   **Super Dimensions**: The maximum size of the model (e.g., `encoder-embed-dim: 640`) [configs/wmt14.en-de/supertransformer/space0.yml:36-48]().
*   **Choice Sets**: The available options for SubTransformers (e.g., `encoder-ffn-embed-dim-choice: [3072, 2048, 1024]`) [configs/wmt14.en-de/supertransformer/space0.yml:54-62]().

The combination of these choices defines a search space that can contain upwards of $10^{15}$ possible architectures.

For details, see [Search Space Configuration](#2.3).

**Sources:** [configs/wmt14.en-de/supertransformer/space0.yml:1-67](), [configs/iwslt14.de-en/supertransformer/space1.yml:1-63]()

---

# Page: TransformerSuper Model

# TransformerSuper Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)
- [configs/wmt14.en-fr/supertransformer/space0.yml](configs/wmt14.en-fr/supertransformer/space0.yml)
- [configs/wmt19.en-de/supertransformer/space0.yml](configs/wmt19.en-de/supertransformer/space0.yml)

</details>



The `TransformerSuperModel` is the central architectural component of the HAT framework. It implements a **SuperTransformer**: a weight-sharing supernet that encapsulates an entire search space of possible Transformer architectures (SubTransformers). By training this single model, the framework enables the extraction of specialized SubTransformers for different hardware targets without additional training.

## Architectural Overview

The SuperTransformer extends the standard Transformer architecture by replacing static layers with "Super Modules" (e.g., `LinearSuper`, `MultiheadAttentionSuper`). These modules contain the weights for the largest possible configuration and can be dynamically sliced to represent any smaller architecture within the search space defined in the configuration files [configs/wmt14.en-de/supertransformer/space0.yml:50-66]().

### Component Hierarchy
The model is composed of three primary classes:
1.  **`TransformerSuperModel`**: The top-level wrapper that manages the encoder, decoder, and the sampling of configurations [fairseq/models/transformer_super.py:27-33]().
2.  **`TransformerSuperEncoder`**: A stack of encoder layers that support variable embedding dimensions and layer counts [fairseq/models/transformer_super.py:207-213]().
3.  **`TransformerSuperDecoder`**: A stack of decoder layers that support variable dimensions, layer counts, and a unique "Arbitrary Encoder-Decoder Attention" mechanism [fairseq/models/transformer_super.py:448-456]().

### Entity Relationship Diagram
This diagram maps the natural language concepts of the SuperTransformer to their specific code entities and data structures.

Title: TransformerSuper Entity Mapping
```mermaid
graph TD
    subgraph "Model Management"
        A["TransformerSuperModel"] -- "manages" --> B["TransformerSuperEncoder"]
        A -- "manages" --> C["TransformerSuperDecoder"]
        A -- "stores" --> D["sample_config"]
    end

    subgraph "Dynamic Configuration"
        E["set_sample_config()"] -- "updates" --> D
        D -- "propagates to" --> B
        D -- "propagates to" --> C
    end

    subgraph "Super Modules"
        B -- "contains" --> F["TransformerEncoderLayerSuper"]
        C -- "contains" --> G["TransformerDecoderLayerSuper"]
        F -- "uses" --> H["MultiheadAttentionSuper"]
        G -- "uses" --> I["LinearSuper"]
    end

    style A stroke-width:2px
    style E stroke-dasharray: 5 5
```
Sources: [fairseq/models/transformer_super.py:27-33](), [fairseq/models/transformer_super.py:75-101](), [fairseq/models/transformer_super.py:207-213](), [fairseq/models/transformer_super.py:448-456]()

---

## Configuration Propagation: `set_sample_config()`

The core mechanism for weight sharing is the `set_sample_config()` function. This method is called during training (to sample a SubTransformer) or during inference (to deploy a specific architecture). It accepts a dictionary containing architectural choices and recursively pushes these settings down to every super module in the network.

### Propagation Logic
When `set_sample_config(sample_config)` is invoked on the `TransformerSuperModel`:
1.  The model stores the `sample_config` [fairseq/models/transformer_super.py:76]().
2.  It passes the relevant encoder configurations to `self.encoder.set_sample_config()` [fairseq/models/transformer_super.py:80]().
3.  It passes the relevant decoder configurations to `self.decoder.set_sample_config()` [fairseq/models/transformer_super.py:81]().
4.  Each encoder/decoder layer then updates its internal super modules (Attention, FFN, LayerNorm) with specific dimensions like `embed_dim`, `ffn_embed_dim`, and `heads` [fairseq/models/transformer_super.py:339-347]().

### Configuration Parameters
The `sample_config` dictionary typically includes:
| Parameter | Description |
| :--- | :--- |
| `encoder_embed_dim` | The hidden dimension for the encoder. |
| `encoder_ffn_embed_dim` | A list of FFN dimensions for each encoder layer. |
| `encoder_self_attention_heads` | A list of head counts for each encoder layer. |
| `decoder_layer_num` | The number of active decoder layers. |
| `decoder_arbitrary_ende_attn` | Indices of encoder layers each decoder layer attends to. |

Sources: [fairseq/models/transformer_super.py:75-101](), [configs/wmt14.en-de/supertransformer/space0.yml:50-66]()

---

## Arbitrary Encoder-Decoder Attention

A novel feature of the HAT architecture is the **Arbitrary Encoder-Decoder Attention**. Unlike standard Transformers where every decoder layer attends only to the *final* encoder layer, HAT allows each decoder layer to attend to an arbitrary subset of encoder layers.

### Implementation Details
In `TransformerSuperDecoder.forward()`, the model retrieves the `encoder_out` which contains hidden states from all encoder layers [fairseq/models/transformer_super.py:596-601]().
-   The `sample_config['decoder_arbitrary_ende_attn']` defines the mapping.
-   If the config value is `-1`, the decoder layer attends to the last encoder layer (standard behavior) [fairseq/models/transformer_super.py:614]().
-   If the value is `1`, it might attend to the last two layers, and so on, depending on the search space definition [configs/iwslt14.de-en/supertransformer/space1.yml:60-62]().

### Data Flow for Arbitrary Attention
This diagram illustrates how encoder hidden states are selectively routed to decoder layers based on the sampled configuration.

Title: Arbitrary Encoder-Decoder Attention Flow
```mermaid
graph LR
    subgraph "Encoder Layers"
        E1["Encoder Layer 1"]
        E2["Encoder Layer 2"]
        E3["Encoder Layer 3 (Last)"]
    end

    subgraph "Routing Logic"
        R["set_sample_config Logic"]
    end

    subgraph "Decoder Layers"
        D1["Decoder Layer 1"]
        D2["Decoder Layer 2"]
    end

    E1 -.-> R
    E2 --> R
    E3 --> R

    R -- "config: [2]" --> D1
    R -- "config: [-1]" --> D2

    note right of D1["Attends to E2 & E3"]
    note right of D2["Attends to E3 only"]
```
Sources: [fairseq/models/transformer_super.py:603-625](), [configs/wmt14.en-de/supertransformer/space0.yml:64-66]()

---

## Key Class: `TransformerSuperEncoder`

The `TransformerSuperEncoder` handles the source sequence processing. It is responsible for:
-   **Elastic Embeddings**: Using `EmbeddingSuper` to support multiple embedding dimensions [fairseq/models/transformer_super.py:236-242]().
-   **Layer Dropout**: Dynamically reducing the number of active layers based on `encoder_layer_num` in the sampled config [fairseq/models/transformer_super.py:284-288]().
-   **Feature Propagation**: Ensuring that if the `embed_dim` changes, the positional embeddings and layer norms are sliced accordingly [fairseq/models/transformer_super.py:349-355]().

### Critical Methods
-   `forward()`: Iterates through the active layers and collects hidden states from *all* layers to support the arbitrary attention mechanism in the decoder [fairseq/models/transformer_super.py:276-309]().
-   `set_sample_config()`: Updates the `embed_dim` and then iterates through `self.layers` to call their respective `set_sample_config` methods [fairseq/models/transformer_super.py:331-355]().

Sources: [fairseq/models/transformer_super.py:207-213](), [fairseq/models/transformer_super.py:276-309](), [fairseq/models/transformer_super.py:331-355]()

---

# Page: Super Modules

# Super Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)

</details>



The Super Modules located in `fairseq/modules/` are the fundamental building blocks of the Hardware-Aware Transformer (HAT) architecture. Unlike standard neural network modules that have fixed dimensions, Super Modules are designed to be **elastic**. They store the weights of the largest possible architecture (the SuperTransformer) and dynamically slice these weights at runtime to execute a specific SubTransformer configuration without requiring retraining.

## Core Mechanism: Weight Slicing

Every Super Module maintains a full-sized weight matrix defined by the maximum dimensions in the search space. When a SubTransformer is sampled, the module receives a configuration (e.g., `sample_embed_dim`, `sample_ffn_embed_dim`) and performs a slicing operation to extract the necessary sub-matrix.

### Data Flow for Weight Slicing
This diagram illustrates how a `LinearSuper` module transforms the super-weights into active weights for a forward pass.

**Weight Extraction Process**
```mermaid
graph TD
    subgraph "Super Module (e.g., LinearSuper)"
        A["self.weight (Super Matrix)"]
        B["self.bias (Super Vector)"]
        C["set_sample_config(config)"]
        D["Active Weight Slicing"]
        E["Active Bias Slicing"]
    end

    F["Input Tensor"] --> G["F.linear(Input, Active Weight, Active Bias)"]
    C --> D
    C --> E
    A --> D
    B --> E
    D --> G
    E --> G
    G --> H["Output Tensor"]

    style A stroke-width:2px
    style D stroke-width:4px
```
Sources: [fairseq/modules/linear_super.py:44-59](), [fairseq/modules/linear_super.py:72-88]()

---

## LinearSuper

The `LinearSuper` class is the elastic version of `nn.Linear`. It supports variable input and output dimensions, which are essential for the Feed-Forward Network (FFN) layers where the hidden dimension (`ffn-embed-dim`) can vary.

- **Storage**: It initializes a weight matrix of size `(max_out_features, max_in_features)` [fairseq/modules/linear_super.py:27-31]().
- **Sampling**: The `set_sample_config` method updates `self.sample_in_dim` and `self.sample_out_dim` [fairseq/modules/linear_super.py:44-48]().
- **Execution**: During `forward()`, the weight is sliced: `weight = self.weight[:self.sample_out_dim, :self.sample_in_dim]` [fairseq/modules/linear_super.py:73-74]().

Sources: [fairseq/modules/linear_super.py:12-88]()

---

## MultiheadAttentionSuper

The `MultiheadAttentionSuper` module is the most complex super module, managing elasticity across embedding dimensions, the number of attention heads, and the Query/Key/Value (QKV) dimensions.

### Key Features
1.  **Elastic Heads**: It can sample a subset of attention heads from the total `num_heads`.
2.  **QKV Slicing**: The projection matrices for Q, K, and V are sliced based on the `sample_embed_dim` and the `sample_head_dim`.
3.  **Scaling**: The scaling factor (`1 / sqrt(d_k)`) is recomputed based on the sampled head dimension [fairseq/modules/multihead_attention_super.py:215-215]().

### Attention Entity Mapping
This diagram maps the conceptual components of Multi-Head Attention to the specific variables used in the Super Module implementation.

**MHA Super Module Entities**
```mermaid
graph LR
    subgraph "fairseq/modules/multihead_attention_super.py"
        direction TB
        MHA["MultiheadAttentionSuper"]
        QKV["self.q_proj, self.k_proj, self.v_proj"]
        OUT["self.out_proj"]
        S_HEADS["self.sample_num_heads"]
        S_DIM["self.sample_embed_dim"]
        S_K_DIM["self.sample_k_embed_dim"]
    end

    subgraph "Logic"
        SLICE["Slicing Logic"]
        SCALING["Scaling Factor: self.sample_head_dim**-0.5"]
    end

    S_HEADS --> SLICE
    S_DIM --> SLICE
    QKV --> SLICE
    SLICE --> SCALING
```
Sources: [fairseq/modules/multihead_attention_super.py:58-100](), [fairseq/modules/multihead_attention_super.py:199-220]()

---

## EmbeddingSuper and LayerNormSuper

### EmbeddingSuper
The `EmbeddingSuper` module manages the elastic word embeddings.
- **Implementation**: It slices the embedding table based on the sampled embedding dimension: `self.weight[:, :self.sample_embed_dim]` [fairseq/modules/embedding_super.py:43-43]().
- **Padding**: It maintains the standard padding index logic while allowing the width of each vector to shrink.

### LayerNormSuper
`LayerNormSuper` provides elastic normalization.
- **Parameters**: It stores `weight` and `bias` vectors of the maximum embedding dimension [fairseq/modules/layer_norm_super.py:26-30]().
- **Slicing**: During forward, it slices the affine parameters: `F.layer_norm(input, (self.sample_dim,), self.weight[:self.sample_dim], self.bias[:self.sample_dim])` [fairseq/modules/layer_norm_super.py:53-56]().

Sources: [fairseq/modules/embedding_super.py:10-53](), [fairseq/modules/layer_norm_super.py:12-58]()

---

## Summary Table of Elastic Parameters

| Module | Super-Parameters | Sampled Parameters |
| :--- | :--- | :--- |
| `LinearSuper` | `out_features`, `in_features` | `sample_out_dim`, `sample_in_dim` |
| `EmbeddingSuper` | `embedding_dim` | `sample_embed_dim` |
| `LayerNormSuper` | `normalized_shape` | `sample_dim` |
| `MultiheadAttentionSuper` | `embed_dim`, `num_heads` | `sample_embed_dim`, `sample_num_heads` |

## Weight Initialization
Super modules often use custom initialization to ensure stability across different sub-architectures. For instance, `LinearSuper` and `EmbeddingSuper` are initialized using `fairseq/init.py` methods like `uniform_` or `kaiming_uniform_` based on the full super-dimensions to ensure the largest model starts from a valid state.

Sources: [fairseq/modules/linear_super.py:38-42](), [fairseq/modules/embedding_super.py:30-33]()

---

# Page: Search Space Configuration

# Search Space Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/iwslt14.de-en/subtransformer/common.yml](configs/iwslt14.de-en/subtransformer/common.yml)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/wmt14.en-de/subtransformer/common.yml](configs/wmt14.en-de/subtransformer/common.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)
- [configs/wmt14.en-fr/subtransformer/common.yml](configs/wmt14.en-fr/subtransformer/common.yml)
- [configs/wmt14.en-fr/supertransformer/space0.yml](configs/wmt14.en-fr/supertransformer/space0.yml)
- [configs/wmt19.en-de/subtransformer/common.yml](configs/wmt19.en-de/subtransformer/common.yml)
- [configs/wmt19.en-de/supertransformer/space0.yml](configs/wmt19.en-de/supertransformer/space0.yml)

</details>



The Search Space Configuration defines the architectural boundaries of the SuperTransformer and the discrete choices available for SubTransformer sampling. This configuration is managed through YAML files located in the `configs/` directory, specifically categorized by dataset (e.g., WMT14, IWSLT14) and search space versions (`space0.yml`, `space1.yml`).

## Configuration Structure

The configuration files serve two primary roles: defining the **SuperTransformer Dimensions** (the maximum capacity of the supernet) and the **SubTransformer Search Space** (the valid subsets that can be sampled).

### SuperTransformer Dimensions (Fixed)
These parameters define the maximum size of the elastic modules. They represent the upper bound of the weight matrices stored in `LinearSuper`, `EmbeddingSuper`, and `MultiheadAttentionSuper`.

| Parameter | Description | Example (WMT14) |
| :--- | :--- | :--- |
| `encoder-embed-dim` | Maximum embedding dimension for the encoder. | 640 |
| `decoder-embed-dim` | Maximum embedding dimension for the decoder. | 640 |
| `encoder-ffn-embed-dim` | Maximum hidden dimension of the Feed-Forward Network in encoder layers. | 3072 |
| `decoder-ffn-embed-dim` | Maximum hidden dimension of the Feed-Forward Network in decoder layers. | 3072 |
| `encoder-layers` | Total number of available encoder layers in the supernet. | 6 |
| `decoder-layers` | Total number of available decoder layers in the supernet. | 6 |
| `qkv-dim` | The dimension for Query, Key, and Value projections in attention. | 512 |

Sources: [configs/wmt14.en-de/supertransformer/space0.yml:36-48](), [configs/iwslt14.de-en/supertransformer/space1.yml:32-44]()

### SubTransformer Search Space (Variable)
The search space is defined by "choice" lists. During training or evolutionary search, the system samples values from these lists to configure a specific SubTransformer.

*   **Embedding Choices**: `encoder-embed-choice` and `decoder-embed-choice` allow the model to vary the width of the residual stream [configs/wmt14.en-de/supertransformer/space0.yml:51-52]().
*   **FFN Choices**: `encoder-ffn-embed-dim-choice` and `decoder-ffn-embed-dim-choice` control the expansion ratio of the FFN blocks [configs/wmt14.en-de/supertransformer/space0.yml:54-55]().
*   **Layer Choices**: `encoder-layer-num-choice` and `decoder-layer-num-choice` determine the depth of the model. Note that HAT often keeps the encoder depth fixed while allowing the decoder depth to vary [configs/wmt14.en-de/supertransformer/space0.yml:57-58]().
*   **Attention Head Choices**: Separate choices for self-attention and encoder-decoder (ende) attention heads [configs/wmt14.en-de/supertransformer/space0.yml:60-62]().
*   **Arbitrary Encoder-Decoder Attention**: `decoder-arbitrary-ende-attn-choice` defines how many encoder layers the decoder attends to. Values like `-1` (last 1 layer), `1` (last 2 layers), or `2` (last 3 layers) enable flexible connectivity [configs/wmt14.en-de/supertransformer/space0.yml:64-66]().

## Configuration Data Flow

The following diagram illustrates how YAML configurations are ingested by the system and used to instantiate the `TransformerSuperModel`.

### Logic to Code Entity Mapping
"YAML Configuration" -> `fairseq/options.py` (Parsing)
"Super Dimensions" -> `TransformerSuperModel.__init__`
"Choice Lists" -> `Evolution.sample_step` or `train.py` sampling logic

```mermaid
graph TD
    subgraph "Config Files"
        A["space0.yml / space1.yml"]
    end

    subgraph "System Initialization"
        B["fairseq/options.py"]
        C["TransformerSuperModel"]
    end

    subgraph "Sampling Process"
        D["Evolutionary Search (evo_search.py)"]
        E["SuperTransformer Training (train.py)"]
    end

    A -- "Parsed by" --> B
    B -- "Sets super-dims in" --> C
    A -- "Defines choices for" --> D
    A -- "Defines choices for" --> E
    
    D -- "calls set_sample_config()" --> C
    E -- "calls set_sample_config()" --> C
```
Sources: [configs/wmt14.en-de/supertransformer/space0.yml:1-67](), [configs/iwslt14.de-en/subtransformer/common.yml:34-41]()

## Search Space Complexity

The combinatorial search space defined in these files is vast. For instance, in `space0.yml` for WMT14 En-De, the choices result in millions of possible architectures:

*   **Embed Dims**: 2 choices (640, 512)
*   **FFN Dims**: 3 choices (3072, 2048, 1024) per layer
*   **Heads**: 2 choices (8, 4) per layer
*   **Decoder Layers**: 6 choices (1 to 6)

This complexity necessitates the use of the `LatencyPredictor` and `Evolution` algorithm to find the optimal SubTransformer without exhaustive evaluation.

### Architecture Parameter Mapping
The mapping between the YAML keys and the model implementation is strict. The `TransformerSuperModel` expects specific keys to be present in the `sample_config` dictionary.

```mermaid
graph LR
    subgraph "YAML Key"
        Y1["encoder-embed-choice"]
        Y2["encoder-ffn-embed-dim-choice"]
        Y3["decoder-layer-num-choice"]
    end

    subgraph "TransformerSuper Class"
        C1["self.encoder_embed_dim"]
        C2["EncoderLayerSuper.ffn_embed_dim"]
        C3["self.decoder.layers[:n]"]
    end

    Y1 --> C1
    Y2 --> C2
    Y3 --> C3
```
Sources: [configs/wmt14.en-de/supertransformer/space0.yml:51-66](), [configs/iwslt14.de-en/subtransformer/common.yml:43-55]()

## Dataset-Specific Variations

While the structure remains consistent, the search space varies by dataset to account for task difficulty and hardware targets:

1.  **IWSLT14 De-En**: Uses a smaller embedding dimension (640 vs 1024 in standard Transformer) and smaller FFN choices (up to 2048) to suit smaller hardware like Raspberry Pi [configs/iwslt14.de-en/supertransformer/space1.yml:32-58]().
2.  **WMT14 En-De/Fr**: Uses larger FFN dimensions (up to 3072) and more attention heads (8) to capture the complexity of larger translation corpora [configs/wmt14.en-de/supertransformer/space0.yml:39-46]().
3.  **SubTransformer Configs**: When training a specific SubTransformer, the `train-subtransformer: True` flag is used, and the "choice" lists are replaced by single fixed values in the `SuperTransformer configs` section of the YAML [configs/wmt14.en-de/subtransformer/common.yml:1-55]().

Sources: [configs/iwslt14.de-en/supertransformer/space1.yml:1-63](), [configs/wmt14.en-de/subtransformer/common.yml:1-56](), [configs/wmt19.en-de/subtransformer/common.yml:1-56]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [average_checkpoints.py](average_checkpoints.py)
- [configs/iwslt14.de-en/average_checkpoint.sh](configs/iwslt14.de-en/average_checkpoint.sh)

</details>



The training pipeline in the Hardware-Aware Transformer (HAT) project is designed to handle two distinct phases: training the **SuperTransformer** (a supernet containing the entire search space) and training specific **SubTransformers** (individual sampled architectures). This process leverages the `fairseq` framework for robust distributed training, optimization, and data management, while introducing custom logic for weight-sharing and hardware-aware profiling.

### Training Overview

Training is orchestrated primarily through `train.py`, which initializes the `fairseq` environment and the `TransformerSuperModel`. The pipeline supports standard cross-entropy training with label smoothing, typical for Neural Machine Translation (NMT) tasks.

The following diagram illustrates the high-level relationship between the training script, the model architecture, and the underlying framework:

**Training System Architecture**
```mermaid
graph TD
    subgraph "Training Entry Point"
        A["train.py"]
    end

    subgraph "Fairseq Framework"
        B["Trainer"]
        C["Task (translation.py)"]
        D["Optimizer/LR Scheduler"]
    end

    subgraph "HAT Core"
        E["TransformerSuperModel"]
        F["Super Modules (LinearSuper, etc.)"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    E --> F
```
**Sources:** [train.py:1-100](), [fairseq/models/transformer_super.py:22-50](), [fairseq/modules/linear_super.py:1-20]()

---

### 3.1 train.py: SuperTransformer and SubTransformer Training

The `train.py` script is the main driver for all training activities. It supports two primary modes:
1.  **SuperTransformer Training**: The model learns to support various SubTransformer configurations simultaneously using the "Sandwich Rule" and weight-sharing.
2.  **SubTransformer Training**: A specific architecture is trained (often from scratch) using a fixed configuration.

The script also includes specialized flags for profiling, such as `--profile-flops` to calculate computational complexity and `--latgpu`/`--latcpu` to measure real-time latency on hardware during the training loop.

For details, see [train.py: SuperTransformer and SubTransformer Training](#3.1).

**Sources:** [train.py:1-140](), [README.md:100-150]()

---

### 3.2 Fairseq Framework Internals

HAT is built on top of the `fairseq` library, extending its core components to support elastic architectures. The training pipeline relies on several internal `fairseq` entities:
*   **Trainer**: Manages the training loop, gradient accumulation, and distributed data-parallelism.
*   **Tasks**: `tasks/translation.py` handles the data loading and dictionary management for translation benchmarks.
*   **Criterions**: Implements the loss functions (e.g., Label Smoothed Cross Entropy).
*   **Data Pipeline**: Efficiently batches and streams data from binarized datasets.

For details, see [Fairseq Framework Internals](#3.2).

**Sources:** [fairseq/tasks/translation.py:1-50](), [fairseq/checkpoint_utils.py:1-30]()

---

### 3.3 Checkpoint Management

Managing model weights is critical in HAT, especially when dealing with the large weight matrices of the SuperTransformer. The pipeline includes utilities for:
*   **Checkpoint Averaging**: Using `average_checkpoints.py` to combine the last $N$ saved models, which typically results in more stable performance and higher BLEU scores.
*   **Weight Initialization**: Custom initialization logic in `fairseq/init.py` tailored for supernets.
*   **Model Distribution**: The `download_model.py` utility allows users to fetch pre-trained weights for both the SuperTransformer and various hardware-optimized SubTransformers.

For details, see [Checkpoint Management](#3.3).

**Sources:** [average_checkpoints.py:14-67](), [configs/iwslt14.de-en/average_checkpoint.sh:1-11](), [README.md:62-70]()

---

### Training Data Flow

The following diagram bridges the high-level training concepts to the specific code entities responsible for data movement and weight updates:

**Data and Weight Update Flow**
```mermaid
graph LR
    subgraph "Data Space"
        DS["Binarized Dataset (.bin/.idx)"]
    end

    subgraph "Code Entities (Fairseq/HAT)"
        DP["fairseq/data/"]
        TR["Trainer"]
        TSM["TransformerSuperModel"]
        OPT["fairseq/optim/"]
    end

    subgraph "Output Space"
        CP["checkpoint_best.pt"]
        AVG["average_model_n.pt"]
    end

    DS --> DP
    DP -- "Batches" --> TR
    TR -- "Forward/Backward" --> TSM
    TR -- "Step" --> OPT
    OPT -- "Update Weights" --> TSM
    TR -- "Save" --> CP
    CP -- "average_checkpoints.py" --> AVG
```
**Sources:** [average_checkpoints.py:134-136](), [fairseq/checkpoint_utils.py:1-100](), [configs/iwslt14.de-en/average_checkpoint.sh:7-10]()

---

# Page: train.py: SuperTransformer and SubTransformer Training

# train.py: SuperTransformer and SubTransformer Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/wmt14.en-de/subtransformer/common.yml](configs/wmt14.en-de/subtransformer/common.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)

</details>



This page provides a technical deep dive into `train.py`, the primary entry point for training Hardware-Aware Transformer (HAT) models. The script facilitates two distinct training paradigms: the weight-sharing **SuperTransformer** training (stage 1 of the HAT pipeline) and the standalone **SubTransformer** training (stage 3, post-search). It also includes specialized modes for profiling hardware metrics like FLOPs and latency.

## Training Modes Overview

The training behavior is governed primarily by the `--train-subtransformer` flag. While the HAT algorithm allows for standalone SubTransformer training, the implementation uses the SuperTransformer as a container for both modes to maintain a unified codebase.

| Mode | Flag | Description |
| :--- | :--- | :--- |
| **SuperTransformer** | (default) | Trains the entire supernet by sampling different SubTransformers at each iteration using the Sandwich Rule. |
| **SubTransformer** | `--train-subtransformer` | Samples a single, fixed configuration (defined in a YAML file) from the SuperTransformer and trains only those weights. |

### Training Logic Flow

The following diagram illustrates how `train.py` branches based on the training mode and interacts with the `TransformerSuperModel`.

**Diagram: train.py Execution Flow**
```mermaid
graph TD
    START["train.py: main()"] --> PARSE["options.parse_args_and_arch()"]
    PARSE --> BUILD_MODEL["utils.build_model(args, task)"]
    BUILD_MODEL --> TRAINER["Trainer(args, task, model, criterion)"]
    
    TRAINER --> LOOP["Training Loop"]
    
    subgraph "Iteration Logic"
    LOOP --> MODE_CHECK{"is --train-subtransformer?"}
    MODE_CHECK -- "No (SuperTransformer)" --> SANDWICH["Apply Sandwich Rule"]
    SANDWICH --> SAMPLE_MAX["Sample Largest SubTransformer"]
    SAMPLE_MAX --> SAMPLE_MIN["Sample Smallest SubTransformer"]
    SAMPLE_MIN --> SAMPLE_RAND["Sample Random SubTransformers"]
    
    MODE_CHECK -- "Yes (SubTransformer)" --> FIXED["Sample Fixed SubTransformer from --sub-configs"]
    end
    
    FIXED --> FORWARD["model.forward() with sampled config"]
    SAMPLE_RAND --> FORWARD
    FORWARD --> BACKWARD["trainer.train_step()"]
    BACKWARD --> STEP["optimizer.step()"]
```
**Sources:** [train.py:1-100](), [configs/wmt14.en-de/subtransformer/common.yml:1-1](), [configs/wmt14.en-de/subtransformer/common.yml:39-41]()

---

## SuperTransformer Training and the Sandwich Rule

In SuperTransformer training, the goal is to train the supernet such that any sampled SubTransformer is functional. To achieve this, HAT employs the **Sandwich Rule** during the training loop. Instead of sampling just one random architecture per batch, the trainer samples multiple:

1.  **Largest SubTransformer**: Uses the maximum dimensions defined in the search space (e.g., `encoder-embed-dim`).
2.  **Smallest SubTransformer**: Uses the minimum dimensions defined in the search space choices (e.g., `encoder-embed-choice`).
3.  **Random SubTransformers**: Samples $N$ intermediate architectures.

This ensures that the upper and lower bounds of the search space are well-trained, which stabilizes the performance of all architectures in between.

### Search Space Configuration
The search space is defined in YAML files (e.g., `space0.yml` or `space1.yml`). Key parameters include:
- `encoder-embed-choice`: List of available embedding dimensions [configs/iwslt14.de-en/supertransformer/space1.yml:47]().
- `decoder-layer-num-choice`: List of possible decoder depths [configs/iwslt14.de-en/supertransformer/space1.yml:54]().
- `decoder-arbitrary-ende-attn-choice`: Controls how many encoder layers the decoder attends to [configs/iwslt14.de-en/supertransformer/space1.yml:62]().

**Sources:** [configs/wmt14.en-de/supertransformer/space0.yml:50-66](), [configs/iwslt14.de-en/supertransformer/space1.yml:46-62]()

---

## SubTransformer Training Mode

When `--train-subtransformer` is enabled, the script performs "from-scratch" training of a specific architecture discovered during the evolutionary search.

- **Implementation Detail**: Even though a SubTransformer is a standalone model, it is implemented by loading the `TransformerSuperModel` and calling `set_sample_config()` with a fixed configuration [configs/wmt14.en-de/subtransformer/common.yml:39-41]().
- **Weight Inheritance**: This mode can be used to train a SubTransformer from random initialization or to fine-tune weights inherited from a pre-trained SuperTransformer.

**Sources:** [configs/wmt14.en-de/subtransformer/common.yml:1-56]()

---

## Hardware Profiling Modes

`train.py` includes utility modes to measure the cost of architectures. These are often used to generate data for the latency predictors.

### FLOPs Profiling
Triggered by the `--profile-flops` flag. It calculates the Floating Point Operations for a given SubTransformer configuration. This is hardware-independent and provides a theoretical measure of complexity.

### Latency Profiling
Used to measure real-world execution time on specific hardware.
- **GPU Latency**: Enabled via `--latgpu`. It measures the time taken for a forward pass on the active CUDA device.
- **CPU Latency**: Enabled via `--latcpu`. It measures execution time on the host processor.

These profiling modes are essential for the "Hardware-Aware" aspect of HAT, as they allow the evolutionary search to filter candidates based on actual hardware constraints.

**Sources:** [README.md:20-27](), [configs/wmt14.en-de/subtransformer/common.yml:43-55]()

---

## Key Training Parameters

The training behavior is further tuned by standard and custom Fairseq arguments defined in the config files:

| Parameter | Purpose | Source |
| :--- | :--- | :--- |
| `arch` | Specifies the model variant (e.g., `transformersuper_wmt_en_de`) | [configs/wmt14.en-de/supertransformer/space0.yml:2]() |
| `lr-scheduler` | Typically `cosine` or `inverse_sqrt` | [configs/wmt14.en-de/supertransformer/space0.yml:24]() |
| `warmup-updates` | Number of steps to ramp up the learning rate | [configs/wmt14.en-de/supertransformer/space0.yml:23]() |
| `update-freq` | Used for gradient accumulation to simulate larger batch sizes | [configs/wmt14.en-de/supertransformer/space0.yml:21]() |
| `fp16` | Enables half-precision training for faster GPU execution | [configs/wmt14.en-de/supertransformer/space0.yml:18]() |

**Sources:** [configs/wmt14.en-de/supertransformer/space0.yml:1-33](), [configs/iwslt14.de-en/supertransformer/space1.yml:1-30]()

---

# Page: Fairseq Framework Internals

# Fairseq Framework Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [average_checkpoints.py](average_checkpoints.py)

</details>



This page documents the internal components of the `fairseq/` subdirectory as utilized and extended by the Hardware-Aware Transformer (HAT) project. While HAT introduces specialized super-modules and search algorithms, it relies heavily on the core Fairseq architecture for training loops, data management, optimization, and sequence generation.

## Core Training Flow

The HAT training process is orchestrated by the `Trainer` class, which manages the model state, gradient updates, and distributed training logic. In the HAT context, the `Trainer` interacts with the `TransformerSuperModel` to perform either SuperTransformer training (sampling different SubTransformers per iteration) or standard SubTransformer training.

### Data to Gradient Flow
The following diagram illustrates how data moves from the raw binaries into the model and through the optimization step.

**Diagram: HAT Training Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["fairseq/data/"] --> B["fairseq/tasks/translation.py"]
    end

    subgraph "Execution Loop"
        B --> C["fairseq/trainer.py: Trainer"]
        C --> D["fairseq/models/transformer_super.py"]
        D --> E["fairseq/criterions/label_smoothed_cross_entropy.py"]
        E --> F["fairseq/optim/"]
    end

    subgraph "Optimization"
        F --> G["fairseq/optim/lr_scheduler/"]
        G --> H["Checkpoint Management"]
    end

    "C[Trainer]" -- "train_step()" --> "D[TransformerSuper]"
    "D[TransformerSuper]" -- "loss" --> "E[Criterion]"
    "E[Criterion]" -- "backward()" --> "F[Optimizer]"
```
**Sources:** `fairseq/trainer.py`, `fairseq/tasks/translation.py`, `fairseq/models/transformer_super.py`

---

## Task and Data Pipeline

The `TranslationTask` in `fairseq/tasks/translation.py` is the central entry point for neural machine translation in HAT. It handles loading dictionaries, building the model instance, and constructing the iterator for the dataset.

### Key Components:
- **Task Definition:** `TranslationTask` defines the requirements for the translation job, including source and target language dictionaries `[fairseq/tasks/translation.py:53-70]()`.
- **Data Loading:** It utilizes the `fairseq/data/` directory to manage binarized datasets. The `load_dataset` method initializes `LanguagePairDataset` objects which provide the `(src, tgt)` pairs used during training `[fairseq/tasks/translation.py:157-200]()`.
- **Batching:** The data pipeline ensures that sentences are grouped into batches based on token counts (`--max-tokens`) or sentence counts (`--max-sentences`).

**Sources:** `fairseq/tasks/translation.py`, `fairseq/data/`

---

## Optimization and Learning Rate Scheduling

HAT utilizes the standard Fairseq optimizer and LR scheduler abstractions located in `fairseq/optim/`.

- **Optimizers:** Most HAT configurations use the Adam optimizer implemented in `fairseq/optim/adam.py`. The `Trainer` calls `self.optimizer.step()` after the criterion computes the loss and gradients `[fairseq/trainer.py:326-360]()`.
- **LR Schedulers:** HAT typically employs the `InverseSquareRootSchedule` `[fairseq/optim/lr_scheduler/inverse_square_root_schedule.py]()`, which warms up the learning rate linearly for a set number of updates and then decays it proportional to the inverse square root of the update number.

**Sources:** `fairseq/optim/`, `fairseq/trainer.py`

---

## Criterions and Weight Initialization

### Label Smoothed Cross Entropy
For training both SuperTransformers and SubTransformers, HAT uses `LabelSmoothedCrossEntropyCriterion`. This criterion calculates the loss between the model's predicted distribution and the target distribution, applying a "smoothing" factor to prevent the model from becoming overconfident.
- **Implementation:** Found in `fairseq/criterions/label_smoothed_cross_entropy.py`.
- **Integration:** The `Trainer` uses the criterion's `forward` method to get the loss and logging statistics `[fairseq/trainer.py:326-330]()`.

### Custom Weight Initialization
HAT introduces a specialized initialization module in `fairseq/init.py`. This is used to ensure that the weights of the super-modules (which are larger than standard Transformer modules) are initialized in a way that remains stable during the sampling of various SubTransformer architectures.

**Sources:** `fairseq/criterions/label_smoothed_cross_entropy.py`, `fairseq/init.py`

---

## Inference and Sequence Generation

During evaluation (e.g., calculating BLEU scores), HAT uses the `SequenceGenerator` class.

**Diagram: Inference Logic Association**
```mermaid
graph LR
    subgraph "fairseq/sequence_generator.py"
        SG["SequenceGenerator.generate()"]
        BS["BeamSearch"]
    end

    subgraph "fairseq/models/transformer_super.py"
        TM["TransformerSuperModel"]
        DEC["TransformerSuperDecoder"]
    end

    SG -- "calls" --> TM
    TM -- "provides" --> DEC
    BS -- "manages" --> SG
```

- **Beam Search:** The `SequenceGenerator` implements beam search to find the most likely output sequences `[fairseq/sequence_generator.py:33-100]()`.
- **SubTransformer Slicing:** Before generation begins, the `TransformerSuperModel` must be configured into a specific SubTransformer state using `set_sample_config()`. The `SequenceGenerator` then performs forward passes on this specific slice of the SuperTransformer weights.

**Sources:** `fairseq/sequence_generator.py`, `fairseq/models/transformer_super.py`

---

## Checkpoint Management and Averaging

Fairseq provides robust utilities for saving and loading model states. HAT extends this with a post-processing step for weight averaging.

### Checkpoint Utilities
The `fairseq/checkpoint_utils.py` module handles the saving of `.pt` files, including the model weights, optimizer state, and current epoch/update counts.

### Weight Averaging
To improve the robustness and BLEU scores of the final SubTransformer, HAT uses `average_checkpoints.py`.
- **Functionality:** It loads multiple checkpoints (e.g., the last 10 epochs) and computes the mean of all parameters `[average_checkpoints.py:14-67]()`.
- **Selection:** The script can select checkpoints based on epoch numbers or update counts `[average_checkpoints.py:70-88]()`.

**Sources:** `average_checkpoints.py`, `fairseq/checkpoint_utils.py`

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [average_checkpoints.py](average_checkpoints.py)
- [configs/iwslt14.de-en/average_checkpoint.sh](configs/iwslt14.de-en/average_checkpoint.sh)

</details>



This section describes the mechanisms for managing, averaging, and retrieving model weights within the Hardware-Aware Transformer (HAT) framework. Checkpoint management is critical for both the SuperTransformer training stage (where multiple sub-networks share weights) and the final deployment of searched SubTransformers.

## Overview of Checkpoint Utilities

The HAT repository provides three primary layers of checkpoint management:
1.  **Averaging**: Tools to combine the weights of the last $N$ checkpoints to stabilize performance and improve BLEU scores.
2.  **Persistence**: Integration with the `fairseq` checkpointing system for saving and loading model states.
3.  **Distribution**: A utility script for fetching pre-trained SuperTransformers and searched SubTransformers from remote storage.

## Checkpoint Averaging

Averaging multiple checkpoints is a standard practice in Neural Machine Translation (NMT) to smooth out optimization noise. HAT implements this via `average_checkpoints.py`.

### Implementation Details
The script performs a weighted average of the model parameters across a specified set of `.pt` files. 

- **Weight Accumulation**: The function `average_checkpoints(inputs)` loads each checkpoint using `torch.load` [average_checkpoints.py:31-36](). It iterates through the `model` state dictionary, cloning the parameters from the first checkpoint [average_checkpoints.py:57]() and accumulating subsequent ones [average_checkpoints.py:60]().
- **Normalization**: After accumulation, the parameters are divided by the total number of models [average_checkpoints.py:65]().
- **Metadata Preservation**: The script preserves the non-model metadata (like training configurations) from the first checkpoint in the input list [average_checkpoints.py:38-39]().

### Automated Selection
The utility `last_n_checkpoints` uses regular expressions to automatically identify the most recent checkpoints in a directory [average_checkpoints.py:70-88]().
- It supports **epoch-based** naming (e.g., `checkpoint10.pt`) [average_checkpoints.py:76]().
- It supports **update-based** naming (e.g., `checkpoint_1_1000.pt`) [average_checkpoints.py:74]().

### Shell Integration
Task-specific configurations include a wrapper script, such as `configs/iwslt14.de-en/average_checkpoint.sh`, which simplifies the process by taking the checkpoint directory and the number of models to average as arguments [configs/iwslt14.de-en/average_checkpoint.sh:1-2]().

**Sources:**
- [average_checkpoints.py:14-67]() (Core averaging logic)
- [average_checkpoints.py:70-89]() (File selection logic)
- [configs/iwslt14.de-en/average_checkpoint.sh:1-11]() (Shell wrapper)

## Checkpoint Loading and Data Flow

HAT relies on `fairseq/checkpoint_utils.py` (referenced in the framework internals) to handle the mapping of tensors during the `SuperTransformer` sampling process. When a `SubTransformer` is loaded, the `TransformerSuperModel` uses its internal modules (like `LinearSuper` and `MultiheadAttentionSuper`) to slice the stored SuperTransformer weights according to the architecture configuration.

### Data Flow: Checkpoint to SubTransformer

The following diagram illustrates how the `average_checkpoints.py` script interacts with the filesystem and how the resulting weights are structured for the `TransformerSuperModel`.

**Checkpoint Processing Pipeline**
```mermaid
graph TD
    subgraph "Filesystem (Checkpoints)"
        C1["checkpoint_91.pt"]
        C2["checkpoint_92.pt"]
        C3["checkpoint_100.pt"]
    end

    subgraph "average_checkpoints.py"
        LNC["last_n_checkpoints()"]
        AC["average_checkpoints()"]
        Dict["OrderedDict (params_dict)"]
    end

    C1 & C2 & C3 --> LNC
    LNC -->|"Filtered Paths"| AC
    AC -->|"torch.load()"| Dict
    Dict -->|"div_(num_models)"| Final["averaged_model.pt"]

    subgraph "Model Loading"
        TSM["TransformerSuperModel"]
        SU["set_sample_config()"]
    end

    Final -->|"load_state_dict()"| TSM
    SU -->|"Slices Weights"| TSM
```

**Sources:**
- [average_checkpoints.py:25-66]()
- [average_checkpoints.py:73-85]()

## Pre-trained Model Utility (`download_model.py`)

The project provides a `download_model.py` utility to facilitate immediate testing and search without requiring full SuperTransformer training.

### Key Functions
- **Model Mapping**: The script contains a mapping of model names (e.g., `HAT_wmt14ende_raspberrypi@3.5s_bleu@25.8`) to their respective Dropbox URLs [README.md:66-69]().
- **Automated Fetching**: It handles the HTTP requests to download the `.pt` files and saves them to the local `checkpoints/` directory.

### Supported Model Types
1.  **SuperTransformers**: Large models containing the full weight-sharing space for a specific dataset (e.g., WMT'14 En-De).
2.  **SubTransformers**: Optimized models found via Evolutionary Search, specifically tuned for hardware like Raspberry Pi, Intel Xeon CPUs, or NVIDIA TITAN Xp GPUs [README.md:66-68]().

**Sources:**
- [README.md:62-69]() (Model catalog and usage)

## Technical Reference: Code Entities

The following table bridges the conceptual management tasks with the specific code entities responsible for them.

| Task | Code Entity | File Path |
| :--- | :--- | :--- |
| **Averaging Logic** | `average_checkpoints()` | [average_checkpoints.py:14]() |
| **File Discovery** | `last_n_checkpoints()` | [average_checkpoints.py:70]() |
| **Parameter Accumulation** | `params_dict` | [average_checkpoints.py:25]() |
| **CLI Entry Point** | `main()` | [average_checkpoints.py:91]() |
| **Task-Specific Script** | `average_checkpoint.sh` | [configs/iwslt14.de-en/average_checkpoint.sh:1]() |

**System Entity Map**
```mermaid
graph LR
    subgraph "Checkpoint Management Entities"
        direction TB
        A["average_checkpoints.py"]
        B["configs/*/average_checkpoint.sh"]
        C["download_model.py"]
    end

    subgraph "Internal Functions"
        A1["average_checkpoints()"]
        A2["last_n_checkpoints()"]
        A3["torch.save()"]
    end

    A --> A1
    A --> A2
    A1 --> A3
    B -->|"calls"| A
    C -->|"downloads to"| D["/checkpoints"]
```

**Sources:**
- [average_checkpoints.py:14-140]()
- [configs/iwslt14.de-en/average_checkpoint.sh:7-10]()

---

# Page: Latency Modeling

# Latency Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml](configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml)
- [configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml](configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml)
- [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml](configs/wmt14.en-de/latency_dataset/cpu_xeon.yml)

</details>



The Hardware-Aware Transformer (HAT) framework relies on accurate latency feedback to guide the evolutionary search process. Because measuring the latency of every candidate architecture on physical hardware during search is computationally prohibitive, HAT employs a two-step latency modeling pipeline. This pipeline builds a fast, predictive proxy that maps architectural configurations to execution time.

### Pipeline Overview

The latency modeling process consists of two distinct phases:
1.  **Dataset Generation**: Randomly sampling SubTransformer configurations and measuring their actual execution time on the target hardware (e.g., Raspberry Pi, Intel Xeon, or NVIDIA TITAN Xp).
2.  **Predictor Training**: Training a lightweight Multi-Layer Perceptron (MLP) to regress the relationship between an architecture's feature vector and its measured latency.

### Latency Modeling Workflow

The following diagram illustrates how the codebase entities interact to move from a search space definition to a trained predictor.

**Latency Modeling Data Flow**
```mermaid
graph TD
    subgraph "Dataset Generation Space"
        CONFIG["YAML Config (e.g., cpu_xeon.yml)"] -->|defines| SPACE["Search Space"]
        SPACE -->|sampled by| SCRIPT_GEN["latency_dataset.py"]
        SCRIPT_GEN -->|runs| MEASURE["Hardware Latency Measurement"]
        MEASURE -->|outputs| CSV["latency_dataset/*.csv"]
    end

    subgraph "Predictor Training Space"
        CSV -->|input to| SCRIPT_TRAIN["latency_predictor.py"]
        SCRIPT_TRAIN -->|instantiates| MODEL["LatencyPredictor (MLP)"]
        MODEL -->|saves| PT_FILE["latency_dataset/predictors/*.pt"]
    end

    subgraph "Evolutionary Search Space"
        PT_FILE -->|loaded by| EVO["evo_search.py"]
        EVO -->|queries| MODEL
    end
```
Sources: [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml:1-50](), [README.md:19-24]()

---

### 4.1 Latency Dataset Generation
The first step is to collect empirical data on the target device. The script `latency_dataset.py` handles the orchestration of this process. It uses configuration files found in `configs/*/latency_dataset/` to define the bounds of the sampling space, such as `encoder-embed-choice` and `decoder-layer-num-choice`.

Key features of dataset generation:
*   **Hardware Profiling**: Supports profiling on both CPU (`--latcpu`) and GPU (`--latgpu`) targets [configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml:3-4]().
*   **Iterative Measurement**: To reduce noise, the script performs multiple timed forward passes (controlled by `latiter`) and records the average latency [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml:5]().
*   **Feature Extraction**: Each sampled SubTransformer is converted into a feature vector representing its specific dimensions (layers, heads, embedding sizes) before being paired with its measured latency in a CSV file [configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml:1-2]().

For details on sampling strategies and hardware-specific profiling, see [Latency Dataset Generation](#4.1).

Sources: [configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml:1-50](), [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml:1-50](), [configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml:1-50]()

---

### 4.2 Latency Predictor Training
Once a CSV dataset is generated, a regression model is trained to act as a latency proxy. This model is defined in `latency_predictor.py` and is designed to be extremely fast so it can evaluate thousands of candidates during evolutionary search without bottlenecking the process.

Key components of the predictor:
*   **Architecture**: A small MLP (Net) that takes the architecture feature vector as input.
*   **Normalization**: The pipeline implements feature normalization (`feature-norm`) and latency normalization (`lat-norm`) to ensure stable training across different hardware scales (e.g., seconds on Raspberry Pi vs. milliseconds on Xeon).
*   **Artifacts**: Pre-trained predictors are stored as `.pt` files in `latency_dataset/predictors/`. These artifacts allow users to skip the time-consuming data collection phase if they are targeting supported hardware like the TITAN Xp or Raspberry Pi.

For details on the MLP architecture and training hyperparameters, see [Latency Predictor Training](#4.2).

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        L_PRED["latency_predictor.py"]
        L_DATA["latency_dataset.py"]
        NET["class Net(nn.Module)"]
        LP_CLASS["class LatencyPredictor"]
    end

    subgraph "Functionality"
        L_DATA -->|Generates| CSV_DATA["CSV Dataset"]
        L_PRED -->|Contains| LP_CLASS
        LP_CLASS -->|Uses| NET
        LP_CLASS -->|Trains on| CSV_DATA
        LP_CLASS -->|Exports| PT_MODEL[".pt Predictor"]
    end
```
Sources: [README.md:64-70](), [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml:1-6]()

---

# Page: Latency Dataset Generation

# Latency Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml](configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml)
- [configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml](configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml)
- [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml](configs/wmt14.en-de/latency_dataset/cpu_xeon.yml)
- [configs/wmt14.en-de/latency_dataset/gpu_titanxp.yml](configs/wmt14.en-de/latency_dataset/gpu_titanxp.yml)
- [configs/wmt14.en-fr/latency_dataset/cpu_raspberrypi.yml](configs/wmt14.en-fr/latency_dataset/cpu_raspberrypi.yml)
- [configs/wmt14.en-fr/latency_dataset/cpu_xeon.yml](configs/wmt14.en-fr/latency_dataset/cpu_xeon.yml)
- [configs/wmt14.en-fr/latency_dataset/gpu_titanxp.yml](configs/wmt14.en-fr/latency_dataset/gpu_titanxp.yml)
- [configs/wmt19.en-de/latency_dataset/gpu_titanxp.yml](configs/wmt19.en-de/latency_dataset/gpu_titanxp.yml)

</details>



Latency dataset generation is the first step in the HAT latency modeling pipeline. It involves sampling random **SubTransformer** configurations from a defined search space and measuring their actual execution time on target hardware (CPU or GPU). The resulting data—pairs of architecture feature vectors and measured latencies—is stored in CSV files used to train the [Latency Predictor (Page 4.2)](4.2.-Latency-Predictor-Training).

## Overview

The script `latency_dataset.py` automates the collection of hardware-specific performance data. Instead of relying on theoretical FLOPs, HAT measures real-world latency to capture hardware-specific behaviors like memory bandwidth bottlenecks or kernel overheads.

### Data Flow for Dataset Generation

The following diagram illustrates how configurations are sampled and profiled to create the CSV dataset.

**Latency Profiling Pipeline**
```mermaid
graph TD
    "YAML Config"["YAML Config (configs/*/latency_dataset/*.yml)"] --> "latency_dataset.py"["latency_dataset.py"]
    "latency_dataset.py" --> "SampleConfig"["Sample SubTransformer Config"]
    "SampleConfig" --> "FeatureVector"["Convert to Feature Vector"]
    "SampleConfig" --> "HardwareProfile"["Run Forward Pass on Hardware"]
    "HardwareProfile" -- "CPU/GPU Timing" --> "LatencyValue"["Measured Latency (ms)"]
    "FeatureVector" --> "CSVWriter"["Write to latency_dataset/*.csv"]
    "LatencyValue" --> "CSVWriter"
    "CSVWriter" --> "FinalDataset"["Training Data for Predictor"]
```
Sources: [configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml:1-50](), [configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml:1-50]()

## Configuration and Search Space

The generation process is driven by YAML files located in `configs/*/latency_dataset/`. These files define both the hardware profiling parameters and the dimensions of the SubTransformer search space.

### Key Parameters

| Parameter | Description |
| :--- | :--- |
| `lat-dataset-path` | Output path for the generated CSV file. |
| `lat-dataset-size` | Number of unique architectures to sample (typically 2000). |
| `latgpu` / `latcpu` | Boolean flags to enable GPU or CPU profiling. |
| `latiter` | Number of iterations to run for each config to average out measurement noise. |
| `max-tokens` | The batch size (in tokens) used during the timed forward pass. |

### Search Space Definition
The YAML files specify "choices" for every elastic dimension of the SuperTransformer. `latency_dataset.py` samples from these lists to create a SubTransformer:
*   **Embedding Dimensions**: `encoder-embed-choice`, `decoder-embed-choice`.
*   **FFN Dimensions**: `encoder-ffn-embed-dim-choice`, `decoder-ffn-embed-dim-choice`.
*   **Layer Counts**: `encoder-layer-num-choice`, `decoder-layer-num-choice`.
*   **Attention Heads**: `encoder-self-attention-heads-choice`, `decoder-self-attention-heads-choice`, `decoder-ende-attention-heads-choice`.
*   **Arbitrary Attention**: `decoder-arbitrary-ende-attn-choice` (e.g., `-1` for last layer, `1` for last two layers).

Sources: [configs/iwslt14.de-en/latency_dataset/gpu_titanxp.yml:1-50](), [configs/wmt19.en-de/latency_dataset/gpu_titanxp.yml:32-47]()

## Implementation Details

The generation logic bridges the gap between the abstract search space and the concrete `TransformerSuper` model implementation.

**Code Entity Mapping: Configuration to Model**
```mermaid
graph LR
    subgraph "YAML Config Space"
        "arch_name"["arch: transformersuper_wmt_en_de"]
        "embed_choice"["encoder-embed-choice: [640, 512]"]
        "ffn_choice"["encoder-ffn-embed-dim-choice: [3072, 2048]"]
    end

    subgraph "latency_dataset.py Entities"
        "lat_gen"["latency_dataset.py"]
        "profile_func"["profile_gpu_latency() / profile_cpu_latency()"]
    end

    subgraph "fairseq/models/transformer_super.py"
        "TSModel"["TransformerSuperModel"]
        "SetSample"["set_sample_config()"]
    end

    "arch_name" --> "lat_gen"
    "embed_choice" --> "lat_gen"
    "lat_gen" --> "TSModel"
    "lat_gen" --> "profile_func"
    "profile_func" --> "SetSample"
```
Sources: [configs/wmt14.en-de/latency_dataset/gpu_titanxp.yml:11-48](), [configs/wmt14.en-fr/latency_dataset/cpu_xeon.yml:12-49]()

### Execution Flow
1.  **Initialization**: The script loads the SuperTransformer architecture specified in the YAML (e.g., `transformersuper_wmt_en_de`).
2.  **Sampling Loop**: For `lat-dataset-size` iterations:
    *   A random configuration is picked from the `*-choice` lists.
    *   The configuration is converted into a feature vector (a numerical representation of the architecture).
    *   The model's active sub-network is updated using `set_sample_config()`.
3.  **Profiling**: 
    *   **GPU**: Uses `torch.cuda.Event` to measure the time of a forward pass, typically performing `latiter` (e.g., 20) iterations after a warmup.
    *   **CPU**: Uses standard timing utilities, often with fewer iterations (e.g., `latiter: 2` for Raspberry Pi) due to slower execution.
4.  **Storage**: The feature vector and the mean latency are appended to the CSV file.

## Pre-collected Datasets

The repository includes pre-collected CSV files for common hardware targets in the `latency_dataset/` directory. These are used to train the predictors without requiring the actual hardware on hand.

| Hardware Target | Config File | Output CSV |
| :--- | :--- | :--- |
| **NVIDIA TITAN Xp** | `configs/*/latency_dataset/gpu_titanxp.yml` | `latency_dataset/*_gpu_titanxp.csv` |
| **Intel Xeon CPU** | `configs/*/latency_dataset/cpu_xeon.yml` | `latency_dataset/*_cpu_xeon.csv` |
| **Raspberry Pi 3B** | `configs/*/latency_dataset/cpu_raspberrypi.yml` | `latency_dataset/*_cpu_raspberrypi.csv` |

Sources: [configs/wmt14.en-de/latency_dataset/cpu_raspberrypi.yml:1-5](), [configs/wmt14.en-de/latency_dataset/cpu_xeon.yml:1-5](), [configs/wmt14.en-de/latency_dataset/gpu_titanxp.yml:1-4]()

---

# Page: Latency Predictor Training

# Latency Predictor Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml](configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml)
- [configs/wmt14.en-de/latency_predictor/cpu_raspberrypi.yml](configs/wmt14.en-de/latency_predictor/cpu_raspberrypi.yml)
- [configs/wmt14.en-de/latency_predictor/cpu_xeon.yml](configs/wmt14.en-de/latency_predictor/cpu_xeon.yml)
- [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml](configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml)
- [configs/wmt14.en-fr/latency_predictor/cpu_raspberrypi.yml](configs/wmt14.en-fr/latency_predictor/cpu_raspberrypi.yml)
- [configs/wmt14.en-fr/latency_predictor/cpu_xeon.yml](configs/wmt14.en-fr/latency_predictor/cpu_xeon.yml)
- [configs/wmt14.en-fr/latency_predictor/gpu_titanxp.yml](configs/wmt14.en-fr/latency_predictor/gpu_titanxp.yml)
- [configs/wmt19.en-de/latency_predictor/gpu_titanxp.yml](configs/wmt19.en-de/latency_predictor/gpu_titanxp.yml)

</details>



The Latency Predictor is a critical component of the Hardware-Aware Transformer (HAT) pipeline. It enables the evolutionary search algorithm to estimate the inference latency of thousands of candidate SubTransformer architectures on specific hardware targets (e.g., Raspberry Pi, Xeon CPU, TITAN Xp GPU) without performing expensive physical measurements for every candidate.

## Architecture and Data Flow

The predictor is implemented as a Multi-Layer Perceptron (MLP) that performs regression from a 10-dimensional architectural feature vector to a normalized latency value.

### Feature Representation
The input features represent the primary dimensions of a SubTransformer configuration. The normalization values for these features are defined in the YAML configurations as `feature-norm` [configs/wmt14.en-de/latency_predictor/cpu_xeon.yml:2]().

| Index | Feature | Description |
| :--- | :--- | :--- |
| 0 | Encoder Embed Dim | The embedding dimension of the encoder. |
| 1 | Encoder Layer Num | Total number of encoder layers. |
| 2 | Encoder FFN Dim | Feed-forward network hidden dimension in the encoder. |
| 3 | Encoder Head Num | Number of attention heads in the encoder. |
| 4 | Decoder Embed Dim | The embedding dimension of the decoder. |
| 5 | Decoder Layer Num | Total number of decoder layers. |
| 6 | Decoder FFN Dim | Feed-forward network hidden dimension in the decoder. |
| 7 | Decoder Head Num | Number of attention heads in the decoder. |
| 8 | Decoder Cross-Attn | Number of layers with encoder-decoder attention. |
| 9 | Sequence Length | Target sequence length (e.g., for profiling). |

### System Data Flow
The following diagram illustrates how the `LatencyPredictor` is trained and utilized within the HAT framework.

**Latency Predictor Training and Usage Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["latency_dataset.py"] -- "Generates CSV" --> B[("./latency_dataset/*.csv")]
    end

    subgraph "Training Phase (latency_predictor.py)"
        B --> C["LatencyPredictor Class"]
        D["YAML Config"] -- "Provides Hyperparams" --> C
        C -- "Instantiates" --> E["Net (MLP)"]
        C -- "Train Loop" --> F["Trained .pt Model"]
    end

    subgraph "Inference Phase (evo_search.py)"
        F --> G["LatencyPredictor.predict()"]
        H["Candidate Gene"] -- "Convert to Config" --> G
        G -- "Predicted Latency" --> I["Constraint Filtering"]
    end
```
Sources: [latency_predictor.py:1-140](), [configs/wmt14.en-de/latency_predictor/cpu_xeon.yml:1-10]()

## Implementation Details

### The `Net` Class (MLP)
The regression model is a small MLP defined within `latency_predictor.py`. It uses a standard architecture across all hardware targets:
- **Input Dimension**: 10 (architectural features).
- **Hidden Layers**: Typically 3 layers [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:6]().
- **Hidden Dimension**: 400 units per layer [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:5]().
- **Activation**: ReLU.

### Normalization Strategies
To ensure stable training across different hardware with vastly different latency scales (e.g., milliseconds on GPU vs. seconds on Raspberry Pi), the predictor uses two types of normalization:

1.  **Feature Normalization (`feature-norm`)**: Input features are divided by a normalization vector to bring them into a [0, 1] range. The standard vector used is `[640, 6, 2048, 6, 640, 6, 2048, 6, 6, 2]` [configs/wmt14.en-de/latency_predictor/cpu_raspberrypi.yml:2]().
2.  **Latency Normalization (`lat-norm`)**: The target latency is divided by a hardware-specific constant before regression.
    - **TITAN Xp**: 200 [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:3]().
    - **Xeon CPU**: 300 [configs/wmt14.en-de/latency_predictor/cpu_xeon.yml:3]().
    - **Raspberry Pi**: 5000 [configs/wmt14.en-de/latency_predictor/cpu_raspberrypi.yml:3]().

### Predictor Class Entity Map
This diagram maps the natural language concepts of the training process to the specific Python entities in `latency_predictor.py`.

**Code Entity Mapping**
```mermaid
classDiagram
    class LatencyPredictor {
        +__init__(params)
        +train(dataset)
        +predict(config)
        +load_ckpt(path)
    }
    class Net {
        +forward(x)
        -layers: Sequential
    }
    class ConfigFile {
        +lat-dataset-path
        +lat-norm
        +train-steps
    }
    
    LatencyPredictor "1" *-- "1" Net : "uses for regression"
    LatencyPredictor ..> ConfigFile : "reads hyperparams from"
```
Sources: [latency_predictor.py:11-30](), [latency_predictor.py:53-70]()

## Training Procedure

The training process is governed by the parameters defined in the `latency_predictor/` YAML files.

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `bsz` | 128 | Batch size for MLP training [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:9](). |
| `lr` | 1e-5 | Learning rate for the Adam optimizer [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:10](). |
| `train-steps` | 5000 | Number of training iterations [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:8](). |
| `lat-dataset-path` | Path | Path to the CSV generated by `latency_dataset.py` [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:1](). |

### Execution Flow
1.  **Data Loading**: The `LatencyPredictor` reads the CSV file specified in `lat-dataset-path`.
2.  **Preprocessing**: Features and latencies are normalized using the `feature-norm` and `lat-norm` constants.
3.  **Optimization**: The `Net` is trained using Mean Squared Error (MSE) loss to minimize the difference between predicted and actual normalized latency.
4.  **Checkpointing**: The final weights are saved to the `ckpt-path` (e.g., `./latency_dataset/predictors/wmt14ende_gpu_titanxp.pt`) [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:7]().

## Pre-trained Predictors
The repository provides pre-trained `.pt` files for several hardware targets, located in `latency_dataset/predictors/`. These models are ready for use in evolutionary search:
- `iwslt14deen_gpu_titanxp.pt` [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:7]()
- `wmt14ende_cpu_raspberrypi.pt` [configs/wmt14.en-de/latency_predictor/cpu_raspberrypi.yml:7]()
- `wmt14ende_cpu_xeon.pt` [configs/wmt14.en-de/latency_predictor/cpu_xeon.yml:7]()
- `wmt14ende_gpu_titanxp.pt` [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:7]()

Sources:
- [latency_predictor.py:1-140]()
- [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:1-11]()
- [configs/wmt14.en-de/latency_predictor/cpu_raspberrypi.yml:1-11]()
- [configs/wmt14.en-de/latency_predictor/cpu_xeon.yml:1-11]()
- [configs/wmt14.en-de/latency_predictor/gpu_titanxp.yml:1-11]()
- [configs/wmt14.en-fr/latency_predictor/cpu_raspberrypi.yml:1-11]()
- [configs/wmt14.en-fr/latency_predictor/cpu_xeon.yml:1-11]()
- [configs/wmt14.en-fr/latency_predictor/gpu_titanxp.yml:1-11]()
- [configs/wmt19.en-de/latency_predictor/gpu_titanxp.yml:1-11]()

---

# Page: Evolutionary Architecture Search

# Evolutionary Architecture Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml](configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml](configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml](configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml)

</details>



The Evolutionary Architecture Search (EAS) is the second stage of the HAT pipeline. After training a `SuperTransformer`, the search process identifies specialized `SubTransformer` architectures that maximize performance (BLEU) while satisfying strict hardware latency constraints [README.md:19-21](). This approach reduces search costs by over 10,000x compared to traditional methods because it evaluates candidate architectures using the pre-trained weights of the supernet instead of training each candidate from scratch [README.md:20-20]().

### Evolutionary Search Workflow
The search process is driven by an evolution algorithm that operates on a population of architecture configurations. Each configuration is represented as a "gene" that encodes specific architectural choices like embedding dimensions, number of heads, and layer depths.

Architecture Search Pipeline:
```mermaid
graph TD
    subgraph "Evolutionary Loop"
        Init["Population Initialization"] --> Eval["Fitness Evaluation (BLEU Proxy)"]
        Eval --> Select["Selection (Parent Pool)"]
        Select --> Mutate["Mutation & Crossover"]
        Mutate --> Filter["Latency Constraint Filter"]
        Filter --> Eval
    end

    subgraph "Code Entities"
        Predictor["LatencyPredictor"]
        SuperNet["TransformerSuperModel"]
        Conv["Converter"]
    end

    Filter -- "Predict Latency" --> Predictor
    Eval -- "Sample Weights" --> SuperNet
    Mutate -- "Gene <-> Config" --> Conv
```
**Sources:** [README.md:19-24](), [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:1-22]()

---

### Hardware-Aware Fitness Evaluation
The search is "hardware-aware" because it utilizes a pre-trained `LatencyPredictor` to estimate the execution time of every candidate architecture on the target device (e.g., Raspberry Pi, Intel Xeon, or NVIDIA Titan Xp) [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:9-10](). 

Candidates that exceed the `latency-constraint` defined in the search configuration are discarded before evaluation [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:21-22](). For the remaining candidates, the `SuperTransformer` serves as a performance proxy; weights are sampled according to the candidate's architecture, and a validation BLEU score is calculated to determine its fitness.

| Hardware Target | Example Latency Constraint | Config File |
| :--- | :--- | :--- |
| Raspberry Pi (ARM) | 6000ms | `configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml` |
| Intel Xeon (CPU) | 200ms | `configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml` |
| NVIDIA Titan Xp (GPU) | 200ms | `configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml` |

**Sources:** [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:10-22](), [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:10-22](), [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml:10-22]()

---

### Child Pages

#### [evo_search.py and the Evolution Algorithm](#5.1)
This page provides a deep dive into the implementation of the search logic found in `evo_search.py` and the `Evolution` class. It covers:
*   **Gene Encoding:** How the `Converter` translates YAML configurations into genetic representations.
*   **Population Dynamics:** Mechanics of `mutation-size`, `crossover-size`, and `mutation-prob` [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:4-6]().
*   **Predictor Integration:** How the `LatencyPredictor` and `feature-norm` vectors are used to filter the population [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:10-12]().
*   **Search Output:** The process of writing the final Pareto-optimal architecture to `write-config-path` [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:20-20]().

#### [Pre-Searched SubTransformer Configurations](#5.2)
This page catalogs the results of the evolutionary search across various datasets and hardware targets. It includes:
*   **Configuration Library:** An overview of YAML files in `configs/*/subtransformer/` that define specific architectures like `wmt14ende_raspberrypi@6s.yml` [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:20-20]().
*   **Architecture Specs:** Explanation of the parameters encoded in these files, including elastic encoder/decoder layers, varying attention heads, and arbitrary encoder-decoder attention.
*   **Deployment:** How to use these pre-searched configurations for from-scratch training or direct inference using `train.py`.

**Sources:** [README.md:62-69](), [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:1-22]()

---

# Page: evo_search.py and the Evolution Algorithm

# evo_search.py and the Evolution Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/iwslt14.de-en/evo_search/iwslt14deen_titanxp.yml](configs/iwslt14.de-en/evo_search/iwslt14deen_titanxp.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml](configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml](configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml](configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml)
- [configs/wmt14.en-fr/evo_search/wmt14enfr_raspberrypi.yml](configs/wmt14.en-fr/evo_search/wmt14enfr_raspberrypi.yml)
- [configs/wmt14.en-fr/evo_search/wmt14enfr_titanxp.yml](configs/wmt14.en-fr/evo_search/wmt14enfr_titanxp.yml)
- [configs/wmt14.en-fr/evo_search/wmt14enfr_xeon.yml](configs/wmt14.en-fr/evo_search/wmt14enfr_xeon.yml)
- [configs/wmt19.en-de/evo_search/wmt19ende_titanxp.yml](configs/wmt19.en-de/evo_search/wmt19ende_titanxp.yml)

</details>



This page provides a technical deep dive into the evolutionary architecture search (EAS) mechanism within the Hardware-Aware Transformer (HAT) framework. The search process identifies optimal SubTransformer configurations that maximize translation performance (BLEU) while satisfying strict hardware latency constraints. This is achieved through the interaction between `evo_search.py` and the core logic in `fairseq/evolution.py`.

## Overview of the Search Pipeline

The evolutionary search is the second stage of the HAT pipeline. It utilizes a pre-trained **SuperTransformer** as a performance proxy and a pre-trained **LatencyPredictor** as a hardware constraint validator.

### Evolutionary Search Flow
The diagram below illustrates the relationship between the search script, the evolutionary operators, and the evaluation proxies.

**Search Process and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Evolutionary Loop (fairseq/evolution.py)"
        ["Evolution.run_evolution()"] --> ["Evolution.tick()"]
        ["Evolution.tick()"] --> ["Evolution.mutate()"]
        ["Evolution.tick()"] --> ["Evolution.crossover()"]
        ["Evolution.mutate()"] --> ["Evolution.is_legal()"]
        ["Evolution.crossover()"] --> ["Evolution.is_legal()"]
        ["Evolution.is_legal()"] -- "Check Constraint" --> ["LatencyPredictor.predict_lat()"]
    end

    subgraph "Fitness Evaluation"
        ["Evolution.tick()"] -- "Sample SubTransformer" --> ["TransformerSuperModel.set_sample_config()"]
        ["TransformerSuperModel.set_sample_config()"] --> ["SuperTransformer Validation (BLEU)"]
    end

    subgraph "Data Conversion"
        ["Converter.gene2config()"]
        ["Converter.config2gene()"]
    end

    ["evo_search.py"] -- "Initialize" --> ["Evolution.run_evolution()"]
    ["Evolution.tick()"] -- "Save Best" --> ["evo_search.py:write-config-path"]
```
**Sources:** `evo_search.py`, `fairseq/evolution.py`

---

## Core Components

### 1. The Evolution Class
Defined in `fairseq/evolution.py`, the `Evolution` class manages the population, executes the search iterations, and maintains the Pareto front of architectures.

*   **Population Initialization**: The search begins by sampling a random population of configurations that satisfy the `latency-constraint`.
*   **Iteration (`tick`)**: In each iteration (defined by `evo-iter` in configs), the algorithm performs selection, crossover, and mutation to generate a new generation of candidate SubTransformers.
*   **Fitness Function**: The fitness of a candidate is its BLEU score on a validation set. Instead of training from scratch, HAT samples the weights from the SuperTransformer using the candidate's configuration.

### 2. Converter: Config ↔ Gene Encoding
The `Converter` class handles the transformation between human-readable YAML configurations and the "gene" representation (typically a list of integers) used by the evolutionary operators.

*   **Gene Mapping**: Each index in the gene represents a specific architectural choice, such as:
    *   Encoder/Decoder embed dimensions.
    *   Number of layers.
    *   FFN hidden dimensions per layer.
    *   Number of attention heads per layer.
*   **Functions**:
    *   `gene2config()`: Translates a numerical gene into a dictionary compatible with `TransformerSuperModel.set_sample_config()`.
    *   `config2gene()`: Inverse operation to encode an existing config into the population.

### 3. Latency-Constraint Filtering
Every candidate generated via mutation or crossover must pass a "legality" check. The `Evolution.is_legal()` method uses the `LatencyPredictor` to estimate the hardware latency of the gene.

*   **Constraint**: If `LatencyPredictor.predict_lat(gene) > latency-constraint`, the candidate is discarded and a new one is sampled.
*   **Predictor Integration**: The predictor is loaded from the `ckpt-path` specified in the search config [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:10]().

---

## Evolutionary Operators

The algorithm utilizes standard genetic operators tailored for the Transformer search space.

| Operator | Config Parameter | Description |
| :--- | :--- | :--- |
| **Mutation** | `mutation-size` [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml:4]() | Randomly alters a subset of genes in a configuration based on `mutation-prob`. |
| **Crossover** | `crossover-size` [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml:5]() | Combines architectural traits from two parent configurations to create offspring. |
| **Selection** | `parent-size` [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml:3]() | Selects the top-performing individuals from the current population to act as parents for the next generation. |

**Sources:** `fairseq/evolution.py`, `configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml`

---

## Configuration and Output

The search is controlled by YAML files located in `configs/*/evo_search/`. These files define the hardware target and search hyperparameters.

### Example Search Configuration
A typical configuration for WMT14 En-De on a Raspberry Pi target:
*   **Search Iterations**: 30 (`evo-iter`) [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:1]()
*   **Population**: 125 (`population-size`) [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:2]()
*   **Latency Limit**: 6000ms (`latency-constraint`) [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:22]()
*   **Normalization**: Uses `feature-norm` and `lat-norm` to ensure the input to the `LatencyPredictor` matches the distribution it was trained on [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:12-14]().

### Output: write-config-path
Upon completion, the best discovered architecture is saved to the path specified by `write-config-path` [configs/iwslt14.de-en/evo_search/iwslt14deen_titanxp.yml:20](). This output is a YAML file containing the specific dimensions (layers, heads, etc.) of the SubTransformer, which can then be used for final training or deployment.

**Data Flow: From Search to Config**
```mermaid
graph LR
    ["evo_search.py"] -- "Best Gene" --> ["Converter.gene2config()"]
    ["Converter.gene2config()"] -- "Dict" --> ["YAML Dumper"]
    ["YAML Dumper"] -- "Save" --> ["configs/*/subtransformer/*.yml"]
```
**Sources:** `configs/iwslt14.de-en/evo_search/iwslt14deen_titanxp.yml`, `configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml`, `configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml`, `configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml`, `configs/wmt14.en-fr/evo_search/wmt14enfr_raspberrypi.yml`, `configs/wmt14.en-fr/evo_search/wmt14enfr_titanxp.yml`, `configs/wmt14.en-fr/evo_search/wmt14enfr_xeon.yml`, `configs/wmt19.en-de/evo_search/wmt19ende_titanxp.yml`

---

# Page: Pre-Searched SubTransformer Configurations

# Pre-Searched SubTransformer Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml](configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml)
- [configs/iwslt14.de-en/subtransformer/common.yml](configs/iwslt14.de-en/subtransformer/common.yml)
- [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml](configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml)
- [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml](configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml)
- [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_xeon@450.9ms_bleu@28.5.yml](configs/wmt14.en-de/subtransformer/HAT_wmt14ende_xeon@450.9ms_bleu@28.5.yml)
- [configs/wmt14.en-de/subtransformer/common.yml](configs/wmt14.en-de/subtransformer/common.yml)
- [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_raspberrypi@9.1s_bleu@41.8.yml](configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_raspberrypi@9.1s_bleu@41.8.yml)
- [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@208.3ms_bleu@41.7.yml](configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@208.3ms_bleu@41.7.yml)
- [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_xeon@442.0ms_bleu@41.7.yml](configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_xeon@442.0ms_bleu@41.7.yml)
- [configs/wmt14.en-fr/subtransformer/common.yml](configs/wmt14.en-fr/subtransformer/common.yml)
- [configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml](configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml)
- [configs/wmt19.en-de/subtransformer/common.yml](configs/wmt19.en-de/subtransformer/common.yml)

</details>



This page catalogs the pre-searched SubTransformer architectures discovered via the Hardware-Aware Transformer (HAT) evolutionary search process. These configurations represent Pareto-optimal points across various hardware targets (Raspberry Pi, Xeon CPU, TITAN Xp GPU) and datasets.

## Overview and Naming Convention

SubTransformer configurations are stored as YAML files within the `configs/*/subtransformer/` directories. Each filename follows a strict naming convention to describe the performance characteristics of the architecture:

`HAT_[dataset][target_hardware]@[latency]_[metric]@[score].yml`

*   **Dataset**: e.g., `wmt14ende`, `iwslt14deen`.
*   **Target Hardware**: The device for which the latency was optimized (e.g., `raspberrypi`, `xeon`, `titanxp`).
*   **Latency**: The measured or predicted latency on the target hardware.
*   **Metric/Score**: Typically the BLEU score achieved by the SubTransformer.

### Configuration Files Structure

| Dataset | Hardware | Latency | BLEU | Config Path |
| :--- | :--- | :--- | :--- | :--- |
| WMT'14 En-De | Raspberry Pi | 6.9s | 28.4 | `configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml` |
| WMT'14 En-De | Xeon | 450.9ms | 28.5 | `configs/wmt14.en-de/subtransformer/HAT_wmt14ende_xeon@450.9ms_bleu@28.5.yml` |
| WMT'14 En-De | TITAN Xp | 208.1ms | 28.5 | `configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml` |
| WMT'14 En-Fr | Raspberry Pi | 9.1s | 41.8 | `configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_raspberrypi@9.1s_bleu@41.8.yml` |
| WMT'19 En-De | TITAN Xp | 237.8ms | 46.7 | `configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml` |
| IWSLT'14 De-En| TITAN Xp | 168.8ms | 34.8 | `configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml` |

**Sources:** [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml:1-17](), [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_xeon@450.9ms_bleu@28.5.yml:1-17](), [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@208.3ms_bleu@41.7.yml:1-17]()

---

## Architectural Parameters

A SubTransformer YAML encodes specific dimensions sliced from the SuperTransformer. These parameters define the active weights during training or inference.

### Key Configuration Keys
*   `encoder-embed-dim-subtransformer`: The embedding dimension for the encoder.
*   `decoder-embed-dim-subtransformer`: The embedding dimension for the decoder.
*   `encoder-layer-num-subtransformer`: Total number of active encoder layers.
*   `decoder-layer-num-subtransformer`: Total number of active decoder layers.
*   `encoder-ffn-embed-dim-all-subtransformer`: A list of FFN intermediate dimensions for each encoder layer.
*   `encoder-self-attention-heads-all-subtransformer`: A list of attention head counts for each encoder layer.
*   `decoder-arbitrary-ende-attn-all-subtransformer`: Controls which encoder layers the decoder attends to. Values:
    *   `-1`: Attend to the last encoder layer only.
    *   `1`: Attend to the last two encoder layers.
    *   `2`: Attend to the last three encoder layers.

### Example: Raspberry Pi Optimized Architecture (WMT'14 En-De)
[configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml:1-17]()
```yaml
encoder-embed-dim-subtransformer: 512
decoder-embed-dim-subtransformer: 512
encoder-layer-num-subtransformer: 6
decoder-layer-num-subtransformer: 5
encoder-ffn-embed-dim-all-subtransformer: [3072, 3072, 3072, 3072, 3072, 3072]
decoder-ffn-embed-dim-all-subtransformer: [2048, 2048, 3072, 3072, 2048]
decoder-arbitrary-ende-attn-all-subtransformer: [-1, 1, 1, 1, -1]
```

**Sources:** [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml:1-17](), [configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml:14-16]()

---

## Training from Scratch

To train a SubTransformer from scratch (without inheritance from a pre-trained SuperTransformer weight), the `train.py` script is used with the `--train-subtransformer` flag.

### Data Flow: Config to Model
The configuration is loaded into the `TransformerSuperModel`. Even when training a standalone SubTransformer, the implementation samples the fixed SubTransformer architecture from the SuperTransformer container at every iteration.

**SubTransformer Loading Logic**
```mermaid
graph TD
    subgraph "CLI / Config Space"
        A["common.yml"] --> C["train.py"]
        B["SubTransformer.yml"] --> C
    end

    subgraph "Model Initialization"
        C --> D["TransformerSuperModel"]
        D --> E["set_sample_config()"]
    end

    subgraph "Active Modules"
        E --> F["Encoder Layers (N)"]
        E --> G["Decoder Layers (M)"]
        F --> H["LinearSuper / MultiheadAttentionSuper"]
        G --> I["LinearSuper / MultiheadAttentionSuper"]
    end

    H -- "Slices Weights" --> J["Active Sub-Weights"]
    I -- "Slices Weights" --> J
```

### Common Configuration (`common.yml`)
Every dataset has a `common.yml` that defines the SuperTransformer search space and training hyperparameters (LR, optimizer, dropout).
*   `train-subtransformer: True`: Forces the trainer to use the specific SubTransformer config rather than sampling random ones [configs/wmt14.en-de/subtransformer/common.yml:1]().
*   `arch`: Specifies the model architecture, e.g., `transformersuper_wmt_en_de` [configs/wmt14.en-de/subtransformer/common.yml:4]().
*   **SuperTransformer Dims**: Even for SubTransformer training, the `encoder-embed-dim` and `decoder-embed-dim` of the SuperTransformer must be defined to initialize the weight matrices from which the SubTransformer is sliced [configs/wmt14.en-de/subtransformer/common.yml:43-55]().

### Execution Command
To train the Raspberry Pi configuration for WMT'14 En-De:
```bash
python train.py data/binary/wmt16_en_de \
    --configs configs/wmt14.en-de/subtransformer/common.yml \
    configs/wmt14.en-de/subtransformer/HAT_wmt14ende_raspberrypi@6.9s_bleu@28.4.yml
```

**Sources:** [configs/wmt14.en-de/subtransformer/common.yml:1-56](), [configs/iwslt14.de-en/subtransformer/common.yml:1-51]()

---

## Implementation Details

The following diagram maps the YAML configuration keys to the internal Python classes and logic used during training.

**Configuration to Code Entity Mapping**
```mermaid
graph LR
    subgraph "YAML Configuration Keys"
        K1["encoder-embed-dim-subtransformer"]
        K2["encoder-ffn-embed-dim-all-subtransformer"]
        K3["decoder-arbitrary-ende-attn-all-subtransformer"]
    end

    subgraph "Code Entities (fairseq/)"
        E1["TransformerSuperModel"]
        E2["TransformerSuperEncoder"]
        E3["LinearSuper"]
        E4["MultiheadAttentionSuper"]
    end

    K1 --> E1
    K1 --> E2
    K2 --> E3
    K3 --> E4

    E1 -- "invokes" --> E2
    E2 -- "contains" --> E3
    E2 -- "contains" --> E4
```

### Key Logic in `common.yml`
*   **Implementation Note**: While it is theoretically possible to train a standalone SubTransformer, the HAT implementation performs SubTransformer training by "always sampling the same desired SubTransformer from a specified SuperTransformer" [configs/wmt14.en-de/subtransformer/common.yml:35-36]().
*   **Hyperparameters**: SubTransformer training often uses different dropout and label smoothing than SuperTransformer training. For example, IWSLT'14 uses `dropout: 0.375` [configs/iwslt14.de-en/subtransformer/common.yml:14]().

**Sources:** [configs/wmt14.en-de/subtransformer/common.yml:34-41](), [configs/iwslt14.de-en/subtransformer/common.yml:14-16]()

---

# Page: Dataset Configurations and Evaluation

# Dataset Configurations and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/test.sh](configs/iwslt14.de-en/test.sh)
- [configs/wmt14.en-de/test.sh](configs/wmt14.en-de/test.sh)
- [configs/wmt14.en-fr/test.sh](configs/wmt14.en-fr/test.sh)
- [configs/wmt19.en-de/test.sh](configs/wmt19.en-de/test.sh)

</details>



This section provides an overview of the four primary translation benchmarks supported by the Hardware-Aware Transformer (HAT) framework. It covers the data preparation pipelines, evaluation methodologies, and the organizational structure of task-specific configurations.

The HAT framework is designed to be extensible across different scales of translation tasks, ranging from the small-scale IWSLT'14 De-En to the large-scale WMT'14 En-Fr dataset [README.md:43-48](). Each task includes dedicated shell scripts for preprocessing, binarization, and standardized evaluation using BLEU and SacreBLEU metrics.

## Supported Benchmarks

The repository organizes datasets into four main categories based on their scale and linguistic pairs:

| Task | Task Name | Train Set | Validation Set | Test Set |
| :--- | :--- | :--- | :--- | :--- |
| **WMT'14 En-De** | `wmt14.en-de` | WMT'16 | newstest2013 | newstest2014 |
| **WMT'14 En-Fr** | `wmt14.en-fr` | WMT'14 | newstest2012/13 | newstest2014 |
| **WMT'19 En-De** | `wmt19.en-de` | WMT'19 | newstest2017 | newstest2018 |
| **IWSLT'14 De-En** | `iwslt14.de-en` | IWSLT'14 | IWSLT'14 valid | TED tst2010-12 |

Sources: [README.md:43-48]()

## Data Preparation Pipeline

The preparation of datasets follows a two-step process: tokenization/BPE encoding and binarization for efficient loading during training.

1.  **Preprocessing**: Each task directory contains a `preprocess.sh` script that handles downloading raw data, applying Byte Pair Encoding (BPE), and cleaning the corpus [README.md:50-53]().
2.  **Preprocessed Binaries**: For users who wish to skip the time-consuming preprocessing stage, the framework provides `get_preprocessed.sh` scripts to download ready-to-use binary files directly into the `data/binary/` directory [README.md:55-58]().

### Data-to-Code Mapping
The following diagram illustrates how the shell scripts in the `configs/` directory interact with the core execution scripts to prepare and evaluate data.

**Data Pipeline Workflow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["preprocess.sh"] -- "invokes" --> B["fairseq-preprocess"]
        C["get_preprocessed.sh"] -- "downloads" --> D["data/binary/"]
    end

    subgraph "Evaluation Execution"
        E["test.sh"] -- "calls" --> F["generate.py"]
        F -- "outputs" --> G["gen.out"]
        G -- "piped to" --> H["score.py"]
    end

    D --> F
```
Sources: [README.md:50-58](), [configs/wmt14.en-de/test.sh:12-21](), [configs/iwslt14.de-en/test.sh:12-21]()

## Evaluation and Scoring

Evaluation is standardized across all tasks via `test.sh` scripts located in the respective `configs/[task_name]/` directories. These scripts automate the process of model inference and metric calculation.

*   **Inference**: The scripts utilize `generate.py` with task-specific hyperparameters (e.g., beam size of 4 for WMT tasks, 5 for IWSLT) [configs/wmt14.en-de/test.sh:16](), [configs/iwslt14.de-en/test.sh:16]().
*   **Metrics**: Two types of BLEU scores are supported:
    *   **Normal BLEU**: Calculated using internal fairseq-style tokenization [configs/wmt14.en-de/test.sh:31-34]().
    *   **SacreBLEU**: Calculated by detokenizing the output using `sacremoses` and running `score.py --sacrebleu` to ensure reproducibility and comparability with other research [configs/wmt14.en-de/test.sh:35-42]().

**Evaluation Script Logic**
```mermaid
graph TD
    Start["test.sh [checkpoint] [config]"] --> Gen["python generate.py"]
    Gen --> Output["gen.out"]
    Output --> Choice{Metric Type?}
    Choice -- "normal" --> Norm["grep ^H | score.py"]
    Choice -- "sacre" --> Sacre["sacremoses detokenize | score.py --sacrebleu"]
    Norm --> Result["Final BLEU"]
    Sacre --> Result
```
Sources: [configs/wmt14.en-de/test.sh:28-43](), [configs/iwslt14.de-en/test.sh:28-42]()

## Child Pages

For detailed instructions on specific dataset families, including their unique preprocessing requirements, pre-searched SubTransformer configurations for various hardware (Raspberry Pi, Xeon, TITAN Xp), and specific evaluation parameters, refer to the child pages below:

*   **[WMT Datasets (En-De and En-Fr)](#6.1)**: Detailed guide for WMT'14 benchmarks, including hardware-specific configurations for edge and server CPUs.
*   **[WMT'19 En-De and IWSLT'14 De-En Datasets](#6.2)**: Coverage of the high-resource WMT'19 task and the low-resource IWSLT task, focusing on GPU-optimized search results.

Sources: [README.md:66-70](), [configs/wmt19.en-de/test.sh:1-45](), [configs/iwslt14.de-en/test.sh:1-45]()

---

# Page: WMT Datasets (En-De and En-Fr)

# WMT Datasets (En-De and En-Fr)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/wmt14.en-de/get_preprocessed.sh](configs/wmt14.en-de/get_preprocessed.sh)
- [configs/wmt14.en-de/preprocess.sh](configs/wmt14.en-de/preprocess.sh)
- [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml](configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml)
- [configs/wmt14.en-de/test.sh](configs/wmt14.en-de/test.sh)
- [configs/wmt14.en-fr/get_preprocessed.sh](configs/wmt14.en-fr/get_preprocessed.sh)
- [configs/wmt14.en-fr/preprocess.sh](configs/wmt14.en-fr/preprocess.sh)
- [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@69.3ms_bleu@39.1.yml](configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@69.3ms_bleu@39.1.yml)
- [configs/wmt14.en-fr/test.sh](configs/wmt14.en-fr/test.sh)

</details>



This page provides a technical deep dive into the configuration, preprocessing, and evaluation pipelines for the WMT'14 English-German (En-De) and WMT'14 English-French (En-Fr) datasets within the Hardware-Aware Transformer (HAT) framework. These datasets serve as the primary benchmarks for large-scale translation tasks targeting diverse hardware like Raspberry Pi, Intel Xeon CPUs, and NVIDIA TITAN Xp GPUs.

## Data Acquisition and Preprocessing

The repository provides two methods for preparing the WMT datasets: downloading pre-processed binary files or running the full preprocessing pipeline from raw text.

### Pre-processed Binaries
For rapid experimentation, `get_preprocessed.sh` scripts are provided to fetch binarized data directly. This ensures consistency with the vocabularies and BPE splits used in the original HAT paper.

*   **En-De**: Downloads to `data/binary/wmt16_en_de/` [configs/wmt14.en-de/get_preprocessed.sh:3-9]().
*   **En-Fr**: Downloads to `data/binary/wmt14_en_fr/` and includes a specific dictionary file `wmt14enfr_dict.txt` to maintain compatibility [configs/wmt14.en-fr/get_preprocessed.sh:3-9](), [configs/wmt14.en-fr/preprocess.sh:153-166]().

### Manual Preprocessing Pipeline
The `preprocess.sh` scripts automate the transition from raw corpora to BPE-tokenized binary tensors.

**WMT'14 En-De Pipeline:**
1.  **Download**: Fetches the `wmt16_en_de.tar.gz` archive [configs/wmt14.en-de/preprocess.sh:9]().
2.  **Binarization**: Uses `preprocess.py` with a joined dictionary of 32,768 words [configs/wmt14.en-de/preprocess.sh:21-31]().

**WMT'14 En-Fr Pipeline:**
1.  **Dependencies**: Clones `mosesdecoder` for tokenization and `subword-nmt` for BPE [configs/wmt14.en-fr/preprocess.sh:4-12]().
2.  **Cleaning**: Normalizes punctuation, removes non-printing characters, and cleans the corpus with a length ratio of 1.5 [configs/wmt14.en-fr/preprocess.sh:95-100](), [configs/wmt14.en-fr/preprocess.sh:140-141]().
3.  **BPE**: Learns BPE codes (40,000 tokens) on the training set and applies them to train, valid, and test splits [configs/wmt14.en-fr/preprocess.sh:130-138]().

### Data Flow Diagram: Raw Text to Binary
The following diagram illustrates the transformation of natural language data into the binary format consumed by the `TransformerSuperModel`.

**WMT Preprocessing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Corpora (Europarl, CommonCrawl, etc.)"]
        B["mosesdecoder/scripts"]
        C["subword-nmt/learn_bpe.py"]
    end

    subgraph "Code Entity Space"
        D["preprocess.sh"]
        E["preprocess.py (Fairseq)"]
        F["IndexedDataset (data/binary/)"]
    end

    A --> D
    B -- "Tokenization" --> D
    C -- "BPE Encoding" --> D
    D --> E
    E --> F
```
Sources: [configs/wmt14.en-fr/preprocess.sh:4-32](), [configs/wmt14.en-de/preprocess.sh:21-31]()

## Evaluation and Scoring

The `test.sh` script handles the generation of translations and calculation of BLEU scores. It supports both standard Fairseq BLEU and SacreBLEU.

### Execution Logic
The script invokes `generate.py` using a specific SubTransformer configuration file.

1.  **Generation**: Runs `generate.py` with a beam size of 4 and length penalty of 0.6 [configs/wmt14.en-de/test.sh:12-21]().
2.  **Post-processing**: 
    *   **Normal BLEU**: Extracts hypotheses (`^H`) and targets (`^T`), then applies `##AT##` padding for tokenization-aware scoring [configs/wmt14.en-de/test.sh:32-34]().
    *   **SacreBLEU**: Uses `sacremoses` to detokenize the output before running `score.py` with the `--sacrebleu` flag [configs/wmt14.en-de/test.sh:38-42]().

### System Architecture: Evaluation
This diagram bridges the evaluation shell scripts to the underlying Python execution.

**Evaluation Pipeline Architecture**
```mermaid
graph LR
    subgraph "User Interface"
        TS["test.sh"]
    end

    subgraph "Execution Engine"
        GP["generate.py"]
        SP["score.py"]
    end

    subgraph "Model Entities"
        CKP["Checkpoints (.pt)"]
        CFG["SubTransformer Config (.yml)"]
    end

    TS -- "calls" --> GP
    GP -- "loads" --> CKP
    GP -- "configures" --> CFG
    GP -- "outputs" --> GEN_OUT["gen.out"]
    TS -- "parses" --> GEN_OUT
    GEN_OUT -- "feeds" --> SP
```
Sources: [configs/wmt14.en-de/test.sh:12-21](), [configs/wmt14.en-de/test.sh:32-43]()

## Pre-searched SubTransformer Configurations

The repository includes optimized configurations discovered via Evolutionary Search. These configs are tailored for specific hardware targets and latency constraints.

### Configuration Parameters
SubTransformer YAML files define the specific architecture to be sampled from the SuperTransformer. Key parameters include:
*   `encoder-layer-num-subtransformer`: Number of active encoder layers.
*   `decoder-arbitrary-ende-attn-all-subtransformer`: Controls which encoder layers the decoder attends to (e.g., `-1` for the last layer, `1` for the last two) [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml:14-16]().

### Example Configurations

| Target Hardware | Dataset | Latency | BLEU | Encoder Layers | Decoder Layers |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TITAN Xp** | En-De | 57.1ms | 25.8 | 6 [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml:7]() | 1 [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml:8]() |
| **TITAN Xp** | En-Fr | 69.3ms | 39.1 | 6 [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@69.3ms_bleu@39.1.yml:7]() | 1 [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@69.3ms_bleu@39.1.yml:8]() |

### Arbitrary Encoder-Decoder Attention
A unique feature of HAT is the ability for the decoder to attend to a variable number of encoder layers. In the En-De TITAN Xp config, the value `[1]` indicates the decoder attends to the last two encoder layers [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml:16](). In the En-Fr config, `[-1]` indicates it attends only to the final encoder layer [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@69.3ms_bleu@39.1.yml:16]().

Sources: [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@57.1ms_bleu@25.8.yml:1-17](), [configs/wmt14.en-fr/subtransformer/HAT_wmt14enfr_titanxp@69.3ms_bleu@39.1.yml:1-17]()

---

# Page: WMT'19 En-De and IWSLT'14 De-En Datasets

# WMT'19 En-De and IWSLT'14 De-En Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/iwslt14.de-en/get_preprocessed.sh](configs/iwslt14.de-en/get_preprocessed.sh)
- [configs/iwslt14.de-en/preprocess.sh](configs/iwslt14.de-en/preprocess.sh)
- [configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml](configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/iwslt14.de-en/test.sh](configs/iwslt14.de-en/test.sh)
- [configs/wmt19.en-de/get_preprocessed.sh](configs/wmt19.en-de/get_preprocessed.sh)
- [configs/wmt19.en-de/preprocess.sh](configs/wmt19.en-de/preprocess.sh)
- [configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml](configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml)
- [configs/wmt19.en-de/test.sh](configs/wmt19.en-de/test.sh)

</details>



This page provides a technical deep dive into the configuration, preprocessing, and evaluation pipelines for the **WMT'19 English-German (En-De)** and **IWSLT'14 German-English (De-En)** datasets. These datasets are used to validate the Hardware-Aware Transformer (HAT) framework on both large-scale and small-scale translation tasks, specifically targeting GPU latency optimization for NVIDIA TITAN Xp.

## 1. Dataset Preprocessing Pipelines

The preprocessing logic for both datasets is implemented in shell scripts that orchestrate Moses tokenization, Byte Pair Encoding (BPE), and Fairseq binarization.

### 1.1 IWSLT'14 De-En
The IWSLT'14 pipeline is designed for a smaller-scale task with a focus on TED talk translations.

*   **Source Data**: Fetched from WIT3 archives [configs/iwslt14.de-en/preprocess.sh:24-25]().
*   **Tokenization**: Uses `mosesdecoder` for tokenization and lowercasing [configs/iwslt14.de-en/preprocess.sh:70-75]().
*   **BPE**: Learns 10,000 BPE tokens on the training set [configs/iwslt14.de-en/preprocess.sh:22-116]().
*   **Binarization**: Executes `preprocess.py` to convert text into Fairseq-compatible binary format in `data/binary/iwslt14_de_en` [configs/iwslt14.de-en/preprocess.sh:130-137]().

### 1.2 WMT'19 En-De
The WMT'19 pipeline handles a significantly larger corpus, including Europarl v9, ParaCrawl, CommonCrawl, and News Commentary [configs/wmt19.en-de/preprocess.sh:24-57]().

*   **BPE**: Uses a larger vocabulary of 40,000 BPE tokens [configs/wmt19.en-de/preprocess.sh:22]().
*   **Dictionary Consistency**: To ensure reproducibility, it downloads a fixed dictionary (`wmt19ende_dict.txt`) rather than generating one from scratch [configs/wmt19.en-de/preprocess.sh:192-205]().
*   **Cleaning**: Applies a clean-corpus script with a 1.5 ratio and length constraints (1 to 250 tokens) [configs/wmt19.en-de/preprocess.sh:179-180]().

### Data Flow Diagram: Preprocessing to Binarization
The following diagram illustrates the transformation from raw text to the binary format consumed by `TransformerSuperModel`.

**Data Transformation Flow**
```mermaid
graph TD
    subgraph "External Resources"
        A["Raw Corpus (GZ/TGZ)"]
        B["Moses Decoder Repo"]
        C["Subword NMT Repo"]
    end

    subgraph "Preprocessing (preprocess.sh)"
        D["Tokenization (tokenizer.perl)"]
        E["Cleaning (clean-corpus-n.perl)"]
        F["BPE Learning (learn_bpe.py)"]
        G["BPE Application (apply_bpe.py)"]
    end

    subgraph "Binarization"
        H["preprocess.py"]
        I["Binary Dataset (.bin/.idx)"]
    end

    A --> D
    B --> D
    D --> E
    E --> F
    F --> G
    C --> F
    G --> H
    H --> I
```
**Sources:** [configs/iwslt14.de-en/preprocess.sh:1-138](), [configs/wmt19.en-de/preprocess.sh:1-206]()

---

## 2. SuperTransformer Search Space

The search space for these datasets is defined in YAML configurations. The IWSLT'14 `space1.yml` defines the architectural bounds for the `transformersuper_iwslt_de_en` model [configs/iwslt14.de-en/supertransformer/space1.yml:2]().

### Search Space Parameters (IWSLT'14 Example)
| Parameter | SuperTransformer Value | SubTransformer Choices |
| :--- | :--- | :--- |
| **Embedding Dim** | 640 [line 32]() | [640, 512] [line 47]() |
| **FFN Embed Dim** | 2048 [line 35]() | [2048, 1024, 512] [line 50]() |
| **Encoder Layers** | 6 [line 38]() | [6] [line 53]() |
| **Decoder Layers** | 6 [line 39]() | [6, 5, 4, 3, 2, 1] [line 54]() |
| **Attention Heads** | 4 [line 41]() | [4, 2] [line 56]() |
| **Arbitrary Attn** | - | [-1, 1, 2] [line 62]() |

**Sources:** [configs/iwslt14.de-en/supertransformer/space1.yml:31-63]()

---

## 3. Evaluation and Scoring

Evaluation is performed using `test.sh`, which wraps `generate.py` and supports both standard BLEU and SacreBLEU metrics.

### Key Evaluation Functions
*   **Generation**: `generate.py` is called with specific beam sizes (5 for IWSLT, 4 for WMT'19) and batch sizes [configs/iwslt14.de-en/test.sh:12-20](), [configs/wmt19.en-de/test.sh:12-20]().
*   **Normal BLEU**: Greps hypothesis (`^H`) and target (`^T`) lines from the output, applies Moses-style tokenization normalization, and runs `score.py` [configs/iwslt14.de-en/test.sh:31-33]().
*   **SacreBLEU**: Detokenizes the output using `sacremoses` before scoring [configs/iwslt14.de-en/test.sh:39-41]().

**Sources:** [configs/iwslt14.de-en/test.sh:1-43](), [configs/wmt19.en-de/test.sh:1-43]()

---

## 4. Pre-searched SubTransformer Configurations

The repository provides Pareto-optimal configurations optimized for the NVIDIA TITAN Xp GPU. These configs represent the result of the Evolutionary Search stage.

### Config Structure
The SubTransformer YAMLs (e.g., `HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml`) specify exact dimensions for every layer, enabling the `TransformerSuperModel` to slice its weights via `set_sample_config()`.

**System-to-Code Mapping: SubTransformer Config**
```mermaid
graph LR
    subgraph "YAML Config File"
        Y1["encoder-ffn-embed-dim-all-subtransformer"]
        Y2["decoder-arbitrary-ende-attn-all-subtransformer"]
        Y3["encoder-layer-num-subtransformer"]
    end

    subgraph "TransformerSuper Class Entities"
        C1["self.encoder.layers[i].fc1"]
        C2["self.decoder.layers[i].encoder_attn"]
        C3["self.encoder.num_layers"]
    end

    Y1 -- "Controls slice width of LinearSuper" --> C1
    Y2 -- "Determines which encoder layers to attend to" --> C2
    Y3 -- "Sets active depth during forward()" --> C3
```

### Example: WMT'19 Titan Xp Config
*   **Latency**: 237.8ms
*   **BLEU**: 46.7
*   **Encoder FFN Dims**: Fixed at 3072 for all 6 layers [configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml:4-7]().
*   **Arbitrary Attention**: The decoder attends to varying encoder depths (e.g., layer 1 attends to last two encoder layers, while layer 0 attends to only the last) [configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml:16]().

**Sources:** [configs/wmt19.en-de/subtransformer/HAT_wmt19ende_titanxp@237.8ms_bleu@46.7.yml:1-17](), [configs/iwslt14.de-en/subtransformer/HAT_iwslt14deen_titanxp@168.8ms_bleu@34.8.yml:1-17]()

---

## 5. Latency Dataset and Predictor Configs

For these datasets, latency modeling is focused on GPU targets.

*   **WMT'19**: Uses GPU-only predictors due to the large model size and typical deployment on high-end accelerators.
*   **IWSLT**: Although smaller, the provided configurations focus on TITAN Xp latency datasets to demonstrate optimization for high-throughput environments.
*   **Data Flow**: The `latency_dataset.py` script samples from the `encoder-embed-choice` and other parameters defined in `space1.yml` to build the training set for the MLP-based `LatencyPredictor`.

**Sources:** [configs/iwslt14.de-en/supertransformer/space1.yml:46-62](), [configs/wmt19.en-de/test.sh:12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [average_checkpoints.py](average_checkpoints.py)
- [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml](configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml](configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml)
- [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml](configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml)
- [configs/wmt14.en-de/subtransformer/common.yml](configs/wmt14.en-de/subtransformer/common.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Hardware-Aware Transformer (HAT) project. It serves as a reference for onboarding engineers to understand the mapping between the HAT research paper and the actual implementation.

## Core Concepts

### SuperTransformer
The **SuperTransformer** is a weight-sharing supernet that encapsulates the entire architectural search space. It is defined by the maximum possible dimensions for every layer (embedding, FFN, attention). During training, different SubTransformers are sampled from this supernet, and their weights are updated.
*   **Implementation**: Defined in `TransformerSuperModel` [fairseq/models/transformer_super.py:108-112]().
*   **Configuration**: Parameters like `encoder-embed-dim` and `encoder-layers` in YAML files define the supernet boundaries [configs/wmt14.en-de/supertransformer/space0.yml:36-42]().

### SubTransformer
A **SubTransformer** is a specific architectural instance sampled from the SuperTransformer. It is defined by a configuration of active dimensions (e.g., specific number of layers, hidden dims, and heads). 
*   **Implementation**: Sampled via `set_sample_config()` [fairseq/models/transformer_super.py:183-186]().
*   **Deployment**: Final searched models are stored as standalone configurations [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml:1-12]().

### Search Space
The combinatorial set of all possible SubTransformers. The search space is defined in the SuperTransformer YAML by "choice" parameters.
*   **Example**: `encoder-ffn-embed-dim-choice: [3072, 2048, 1024]` defines the allowed widths for the Feed-Forward Network [configs/wmt14.en-de/supertransformer/space0.yml:54-54]().

### Sandwich Rule
A training strategy used to stabilize the SuperTransformer. In each training step, the "Largest" SubTransformer, the "Smallest" SubTransformer, and several "Random" SubTransformers are sampled and trained together to ensure all weights in the supernet are well-optimized.

---

## Technical Terminology

| Term | Definition | Key File/Class |
| :--- | :--- | :--- |
| **Elastic Modules** | Custom layers that support variable input/output dimensions by slicing a large weight matrix. | `fairseq/modules/` |
| **LinearSuper** | An elastic linear layer that can change its `out_features` and `in_features` at runtime. | `LinearSuper` [fairseq/modules/linear_super.py:10-14]() |
| **Arbitrary Encoder-Decoder Attention** | A mechanism where a decoder layer can attend to a variable number of the last encoder layers (e.g., last 1, 2, or 3 layers). | `decoder-arbitrary-ende-attn-choice` [configs/wmt14.en-de/supertransformer/space0.yml:66-66]() |
| **Latency Predictor** | A multi-layer perceptron (MLP) trained to estimate the hardware latency of a SubTransformer config without running it on hardware. | `LatencyPredictor` [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:5-7]() |
| **Evolutionary Search** | The process of finding the best SubTransformer under a latency constraint using genetic algorithms (mutation/crossover). | `Evolution` [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:1-6]() |

**Sources:** [fairseq/models/transformer_super.py:108-186](), [configs/wmt14.en-de/supertransformer/space0.yml:36-66](), [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:1-7]()

---

## System Data Flow

The following diagram illustrates how architectural configurations flow from the search space definition into the code entities that execute training and search.

### Configuration to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language / YAML Space"
        A["Search Space Definition (space0.yml)"]
        B["SubTransformer Config (subtransformer.yml)"]
        C["Latency Constraint (200ms)"]
    end

    subgraph "Code Entity Space"
        D["TransformerSuperModel"]
        E["set_sample_config()"]
        F["LinearSuper / EmbeddingSuper"]
        G["LatencyPredictor (Net)"]
        H["Evolution Search Loop"]
    end

    A -- "Defines choices for" --> D
    B -- "Passed into" --> E
    E -- "Slices weights in" --> F
    C -- "Threshold for" --> H
    H -- "Queries" --> G
    G -- "Estimates for" --> B
```
**Sources:** [fairseq/models/transformer_super.py:183-186](), [configs/wmt14.en-de/supertransformer/space0.yml:50-66](), [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:20-22]()

---

## Codebase Modules

### Elastic Layers (fairseq/modules/)
Unlike standard PyTorch modules, these "Super" modules maintain a `super_weight` and `super_bias`. When a SubTransformer is sampled, the module uses indices to slice these tensors.

*   **MultiheadAttentionSuper**: Supports elastic embedding dimensions and elastic number of heads [configs/wmt14.en-de/supertransformer/space0.yml:60-62]().
*   **LayerNormSuper**: Adjusts to the sampled embedding dimension.

### Checkpoint Averaging
A utility to improve model robustness by averaging the weights of the last $N$ saved checkpoints.
*   **Function**: `average_checkpoints(inputs)` [average_checkpoints.py:14-24]().
*   **Logic**: Iterates through state dicts, sums parameters, and divides by the number of models [average_checkpoints.py:52-65]().

### Latency Modeling Pipeline
1.  **Dataset Generation**: `latency_dataset.py` profiles thousands of random configs on target hardware.
2.  **Feature Normalization**: Architecture parameters are normalized using `feature-norm` constants [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:2-2]().
3.  **Predictor Training**: A small MLP is trained to map these features to a latency value [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:5-10]().

### Evolutionary Search Flow
The evolution process bridges the SuperTransformer weights with the Latency Predictor.

```mermaid
graph LR
    subgraph "Evolutionary Search (evo_search.py)"
        Pop["Population (Configs)"]
        Mut["Mutation / Crossover"]
        Filter["Latency Filter"]
        Eval["Fitness Evaluation"]
    end

    subgraph "Models"
        LP["LatencyPredictor (.pt)"]
        ST["SuperTransformer Weights"]
    end

    Pop --> Mut
    Mut --> Filter
    Filter -- "Query" --> LP
    Filter --> Eval
    Eval -- "Inference with" --> ST
    Eval --> Pop
```
**Sources:** [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:1-16](), [average_checkpoints.py:14-67](), [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:1-10]()