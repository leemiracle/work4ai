<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 3 Training Pipeline · fetched 2026-11-22 -->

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

