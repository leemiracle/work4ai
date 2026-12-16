<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 11 XDA ML Subsystem · fetched 2026-11-16 -->

# XDA ML Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [crates/kong-ml/src/detector.rs](crates/kong-ml/src/detector.rs)
- [crates/kong-ml/src/lib.rs](crates/kong-ml/src/lib.rs)
- [crates/kong-ml/tests/xda_integration.rs](crates/kong-ml/tests/xda_integration.rs)
- [tools/xda/configs/finetune.yaml](tools/xda/configs/finetune.yaml)
- [tools/xda/scripts/Dockerfile.corpus](tools/xda/scripts/Dockerfile.corpus)
- [tools/xda/scripts/build_corpus.sh](tools/xda/scripts/build_corpus.sh)
- [tools/xda/scripts/fetch_debian_pkgs.sh](tools/xda/scripts/fetch_debian_pkgs.sh)
- [tools/xda/src/finetune.py](tools/xda/src/finetune.py)

</details>



The **XDA (Cross-Design Architecture)** ML subsystem is a specialized machine learning component within Kong designed for **function boundary detection**. It addresses the "stripped binary" problem where symbol tables are missing, making it difficult for traditional disassemblers to identify where functions begin and end.

XDA uses a transformer-based architecture to perform sequence labeling on raw machine code bytes, classifying each byte as a non-function, function start, or function body.

### System Overview

The subsystem is split between a high-performance Rust inference engine (`kong-ml`) and a Python-based training and experimentation pipeline (`tools/xda`).

#### Component Interaction: Byte to Boundary
The following diagram illustrates how raw bytes from an `AmbiguousRegion` are transformed into `FunctionBoundary` entities.

**Diagram: XDA Inference Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (Rust)"
        A["AmbiguousRegion"] -- "raw bytes" --> B["ByteTokenizer"]
        B -- "Token IDs" --> C["XdaModel (Transformer)"]
        C -- "Logits" --> D["XdaDetector"]
        D -- "Softmax + Merge" --> E["BytePrediction"]
        E -- "Extraction" --> F["FunctionBoundary"]
    end

    subgraph "Natural Language Space"
        G["'Function Start'"]
        H["'Function Body'"]
        I["'Non-Function'"]
    end

    E -.-> G
    E -.-> H
    E -.-> I
```
**Sources:** [crates/kong-ml/src/detector.rs:4-24](), [crates/kong-ml/src/detector.rs:116-140]()

---

### Core Components

#### XDA Detector and Inference
The `XdaDetector` in the `kong-ml` crate manages the lifecycle of a prediction request. It implements a sliding window approach to handle binaries of arbitrary length.

*   **Sliding Window:** It processes bytes in windows (default 512 bytes) with a stride (default 256 bytes) to ensure context continuity at the edges of windows [crates/kong-ml/src/detector.rs:37-38]().
*   **Averaging Logic:** Overlapping predictions from the sliding windows are merged by averaging confidence scores before the final boundary extraction [crates/kong-ml/src/detector.rs:149-166]().
*   **Hardware Acceleration:** Inference supports **Metal** on macOS via the `candle-core` backend, falling back to CPU otherwise [crates/kong-ml/src/lib.rs:9-23]().

For implementation details on the Rust crate, see **[XDA Model Architecture and Inference](#11.1)**.

#### Training and Fine-tuning
The training pipeline uses PyTorch to train the transformer models. It supports pre-training on large corpora and fine-tuning for specific architectures.

*   **Class Weights:** To handle the imbalance between "function start" bytes (rare) and "function body" bytes (common), the trainer applies square-root dampened class weights [tools/xda/src/finetune.py:74-81]().
*   **Configuration:** Model hyperparameters (e.g., 12 layers, 768 hidden size) are defined in YAML configurations [tools/xda/configs/finetune.yaml:1-5]().

For the training workflow and optimization strategies, see **[XDA Training Pipeline](#11.2)**.

#### Corpus Generation
The subsystem includes automated scripts to build massive datasets of paired stripped and debug-info binaries.

*   **Synthetic Corpus:** `build_corpus.sh` uses `zig cc` or cross-gcc to compile diverse C sources at multiple optimization levels (`O0` to `Os`) [tools/xda/scripts/build_corpus.sh:89-108]().
*   **Debian Corpus:** `Dockerfile.corpus` and `fetch_debian_pkgs.sh` automate the extraction of binaries and their corresponding `.debug` files from Debian repositories [tools/xda/scripts/Dockerfile.corpus:7-30](), [tools/xda/scripts/fetch_debian_pkgs.sh:13-40]().

For details on dataset construction, see **[Corpus Generation](#11.3)**.

---

### Data Structures

The subsystem bridges raw binary data to semantic function structures used by the rest of the Kong pipeline.

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `AmbiguousRegion` | A block of bytes in a binary that lacks metadata. | [crates/kong-ml/src/detector.rs:4-4]() |
| `BytePrediction` | Per-byte label (0: non-func, 1: start, 2: body) and confidence. | [crates/kong-ml/src/detector.rs:19-24]() |
| `FunctionBoundary` | The final result containing start address, end address, and confidence. | [crates/kong-ml/src/detector.rs:4-4]() |

**Diagram: Training Data Preparation**
```mermaid
graph LR
    subgraph "Corpus Generation (Shell/Docker)"
        A["fetch_debian_pkgs.sh"] --> B["/out/pairs/"]
        C["build_corpus.sh"] --> B
    end

    subgraph "Dataset Entity Space (Python)"
        B --> D["ByteDataset"]
        D --> E["ByteTokenizer"]
        E --> F["train.json / val.json"]
    end

    subgraph "Model Space"
        F --> G["XdaModel (PyTorch)"]
    end
```
**Sources:** [tools/xda/scripts/fetch_debian_pkgs.sh:8-9](), [tools/xda/src/finetune.py:65-66](), [tools/xda/src/finetune.py:83-85]()

---

### Sub-Pages

1.  **[XDA Model Architecture and Inference](#11.1)**: Detailed look at the `kong-ml` crate, `XdaDetector`, and the Rust inference engine.
2.  **[XDA Training Pipeline](#11.2)**: Guide to training new models, loss functions, and the PyTorch implementation.
3.  **[Corpus Generation](#11.3)**: Technical details on `build_corpus.sh`, Debian package fetching, and dataset formatting.

**Sources:**
- [crates/kong-ml/src/detector.rs:1-210]()
- [crates/kong-ml/src/lib.rs:1-33]()
- [tools/xda/src/finetune.py:1-186]()
- [tools/xda/scripts/build_corpus.sh:1-110]()
- [tools/xda/scripts/fetch_debian_pkgs.sh:1-46]()
- [tools/xda/configs/finetune.yaml:1-24]()

---

