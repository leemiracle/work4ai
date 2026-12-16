<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 1 Overview · fetched 2026-11-22 -->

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

