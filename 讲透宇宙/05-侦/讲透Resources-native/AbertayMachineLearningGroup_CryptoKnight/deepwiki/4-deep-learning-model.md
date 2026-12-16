<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · page 4 Deep Learning Model · fetched 2026-11-16 -->

# Deep Learning Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Model/dcnn.py](src/Model/dcnn.py)
- [src/Model/plot.py](src/Model/plot.py)

</details>



## Purpose and Scope

The deep learning subsystem of CryptoKnight employs a PyTorch-based Dynamic Convolutional Neural Network (DCNN) [src/Model/dcnn.py:168-173]() designed to process and classify variable-length execution traces gathered from compiled cryptographic primitives. This parent page provides a high-level architectural overview of the model, its training and evaluation pipelines, and its plotting mechanisms. 

For granular technical specifications, consult the child pages:
- [DCNN Architecture and Features](#4.1)
- [Training, Tuning, Prediction and Evaluation](#4.2)
- [Metrics Plotting and Model Artifacts](#4.3)

### Subsystem Mapping: Natural Language to Code Entity Space

The following diagram bridges high-level architectural concepts with their concrete implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Dataset Loader"]
        NC2["Dynamic Convolutional Network"]
        NC3["Pooling and Folding Operations"]
        NC4["Metrics Tracker"]
    end
    
    subgraph "Code Entity Space"
        NC1 --> CE1["Features class in src/Model/dcnn.py"]
        NC2 --> CE2["Net class in src/Model/dcnn.py"]
        NC3 --> CE3["k_max_pool & fold functions in src/Model/dcnn.py"]
        NC4 --> CE4["Plot class in src/Model/plot.py"]
    end
```
Sources: [src/Model/dcnn.py:61-166](), [src/Model/dcnn.py:168-191](), [src/Model/plot.py:5-48]()

---

## 4.1 DCNN Architecture and Features

The neural network is inspired by research on Dynamic Convolutional Neural Networks for semantic sentence classification [src/Model/dcnn.py:168-173](). It ingests structured feature distributions via the `Features` class [src/Model/dcnn.py:61-92](), parses custom execution samples using `buildCustomSample` [src/Model/dcnn.py:95-106](), and processes feature matrices through specialized structural transformations including `k_max_pool` [src/Model/dcnn.py:116-137] and `fold` [src/Model/dcnn.py:139-166]. The core architecture is governed by network hyperparameters `hyperparams` [src/Model/dcnn.py:28-28] and mapped against primitive labels loaded from configuration paths [src/Model/dcnn.py:16-18], [src/Model/dcnn.py:50-55].

For detailed information on layer configurations, dataset loaders, tensor dimensions, and pooling behavior, see [DCNN Architecture and Features](#4.1).

Sources: [src/Model/dcnn.py:16-55](), [src/Model/dcnn.py:61-191]()

---

## 4.2 Training, Tuning, Prediction and Evaluation

Execution of the machine learning lifecycle is coordinated through `src/Model/dcnn.py` via an argument parser supporting flags such as `--train`, `--test`, `--tune`, `--epochs`, `--predict`, `--evaluate`, `--no-cuda`, and `--seed` [src/Model/dcnn.py:30-46]. High-level orchestrators (`crypto.py` and `knight.py`) invoke these execution routines to train models on generated trace distributions, tune hyperparameters, generate single-sample predictions, and evaluate performance using confusion matrices.

For details on command-line flags, execution flows, checkpointing, and evaluation logic, see [Training, Tuning, Prediction and Evaluation](#4.2).

Sources: [src/Model/dcnn.py:30-48]()

---

## 4.3 Metrics Plotting and Model Artifacts

Model training progress is monitored and visualized using the `Plot` class defined in `src/Model/plot.py` [src/Model/plot.py:5-48]. It instantiates figures for loss and accuracy curves [src/Model/dcnn.py:56-58], tracks data points across training epochs [src/Model/plot.py:30-32], and serializes raw metric data points to output files under `src/Model/data` [src/Model/plot.py:38-45].

For further details regarding matplotlib curve generation, figure management, and model output artifacts, see [Metrics Plotting and Model Artifacts](#4.3).

Sources: [src/Model/dcnn.py:56-58](), [src/Model/plot.py:5-48]()

---

### Pipeline Execution Flow

```mermaid
graph TD
    CLI["dcnn.py CLI Parser"] -->|"--train / --test"| Dataset["Features class"]
    Dataset -->|"(x_plane, y_onehot)"| Forward["Net Module Forward Pass"]
    Forward -->|Width / Channel transforms| Pooling["k_max_pool & fold"]
    Forward -->|Epoch metrics| Plotter["Plot class in src/Model/plot.py"]
    Plotter -->|Loss & Accuracy coords| Artifacts["src/Model/data outputs"]
```
Sources: [src/Model/dcnn.py:30-92](), [src/Model/dcnn.py:116-191](), [src/Model/plot.py:30-45]()

---

