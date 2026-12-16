<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/DocRED · page 4 Training and Inference Pipeline · fetched 2026-11-22 -->

# Training and Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/README.md](code/README.md)
- [code/train.py](code/train.py)

</details>



The Training and Inference Pipeline in the DocRED repository provides a structured lifecycle for executing Relation Extraction (RE) and Evidence Extraction (EE) tasks. The pipeline transitions from raw data preprocessing to high-dimensional tensor construction, model optimization, and finally, threshold-based inference.

The execution flow is managed by specialized configuration objects that handle data orchestration, while entry-point scripts provide the command-line interface (CLI) for launching training and evaluation jobs.

### Execution Lifecycle Overview

The following diagram illustrates the high-level flow from data ingestion to the generation of prediction files.

**End-to-End Execution Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw JSON Data"] --> B["gen_data.py"]
        B --> C["prepro_data/ (.npy files)"]
    end

    subgraph "Execution Layer"
        C --> D["Config / EviConfig"]
        D --> E["train.py / train_sp.py"]
        E --> F["Model Checkpoint (.ckpt)"]
        F --> G["test.py / test_sp.py"]
    end

    subgraph "Output & Evaluation"
        G --> H["result.json"]
        H --> I["evaluation.py"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [code/README.md:12-51](), [code/train.py:17-38]()

---

### Configuration and Batching System

The pipeline's core logic resides in the `Config` and `EviConfig` classes. These classes are responsible for more than just hyperparameter storage; they manage the entire data-to-tensor pipeline, including batch generation and the primary training loop.

*   **Data Loading:** Methods like `load_train_data` and `load_test_data` interface with the preprocessed `.npy` files to populate memory-mapped buffers.
*   **Tensor Construction:** During batch generation, the system constructs complex tensors such as `context_idxs` (word indices), `h_mapping`/`t_mapping` (entity position matrices), and `ht_pair_pos` (relative distances).
*   **Optimization:** The `Config` class implements the training loop using `BCEWithLogitsLoss` and handles the selection of the optimal threshold ($\theta$) by evaluating the Precision-Recall curve on the development set.

For details, see [Configuration System (Config and EviConfig)](#4.1).

**Sources:** [code/config.py:1-40](), [code/train.py:33-36]()

---

### Training Workflows

Training is initiated via task-specific scripts that initialize the environment and dispatch the model to the appropriate training routine.

| Task | Script | Primary Model Class |
| :--- | :--- | :--- |
| **Relation Extraction** | `train.py` | `BiLSTM`, `CNN3`, `ContextAware` |
| **Evidence Extraction** | `train_sp.py` | `LSTM_SP` |

The training scripts use an `argparse` interface to define the model architecture and data prefixes. The `model` registry maps string identifiers (e.g., `"BiLSTM"`) to the actual class implementations in `models.py`.

**Training Entry Point Logic**
```mermaid
graph LR
    subgraph "train.py Execution"
        direction TB
        START["CLI Arguments"] --> INIT_CON["Initialize config.Config(args)"]
        INIT_CON --> LOAD["con.load_train_data()"]
        LOAD --> TRAIN["con.train(model_class, save_name)"]
        TRAIN --> LOOP["BCEWithLogitsLoss Optimization"]
    end

    subgraph "Code Entity Space"
        model_class["models.BiLSTM"]
        save_name["checkpoint_name"]
    end

    TRAIN -.-> model_class
```

For details, see [Training Scripts (train.py and train_sp.py)](#4.2).

**Sources:** [code/train.py:17-38](), [code/README.md:22-37]()

---

### Inference and Thresholding

Inference in DocRED is not a simple forward pass; it requires a calibrated threshold ($\theta$) to convert sigmoid probabilities into binary relation labels. 

The inference scripts (`test.py` and `test_sp.py`) load a saved checkpoint and iterate over the test prefix data. The output is a `result.json` file containing the predicted triples and, in the case of `test_sp.py`, the supporting evidence sentences.

*   **Input Theta:** The `--input_theta` parameter is crucial for balancing precision and recall during inference.
*   **Result Generation:** The `testall()` function generates predictions in a format compatible with both the local `evaluation.py` and the Codalab competition server.

For details, see [Testing and Inference Scripts (test.py and test_sp.py)](#4.3).

**Sources:** [code/README.md:27-42](), [code/test.py:1-30]()

---

