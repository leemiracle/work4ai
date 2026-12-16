<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 4 Latency Modeling · fetched 2026-11-22 -->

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

