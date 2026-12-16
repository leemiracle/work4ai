<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 2 Core Systems · fetched 2026-11-19 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/data/core.py](fastai/data/core.py)
- [fastai/learner.py](fastai/learner.py)
- [nbs/03_data.core.ipynb](nbs/03_data.core.ipynb)
- [nbs/13a_learner.ipynb](nbs/13a_learner.ipynb)

</details>



This document provides a high-level overview of the fundamental subsystems that form the foundation of the fastai library. These core systems—including training loop management via `Learner`, the event-driven `Callback` architecture, the data processing pipeline, evaluation metrics, and PyTorch extensions—work together to provide a flexible and modular deep learning framework.

For details on specialized domains, see [Domain-Specific Modules](#3).

## Overview of Core Systems Architecture

The fastai library is built upon a layered architecture where core PyTorch capabilities are extended with data pipelines, training orchestrators, and extensible callback hooks.

```mermaid
flowchart TD
    subgraph "Core Systems"
        DH["Data Handling System\nfastai/data/core.py"]
        LT["Learner & Training Loop\nfastai/learner.py"]
        CS["Callback System\nfastai/callback/core.py"]
        PE["PyTorch Extensions\nfastai/torch_core.py"]
    end

    PE -->|"Extends"| DH
    PE -->|"Provides foundation for"| LT
    DH -->|"Feeds data to"| LT
    CS -->|"Customizes"| LT
```

Sources: [fastai/learner.py:107-136](), [fastai/data/core.py:65-111](), [fastai/callback/core.py:47-77](), [fastai/torch_core.py:33-39]()

---

## 2.1. Learner and Callbacks

The `Learner` class is the central orchestrator in fastai, uniting the model, data (`DataLoaders`), loss function, and optimizer [fastai/learner.py:107-136](). The training loop is structured around a comprehensive set of lifecycle events managed through an extensible `Callback` system [fastai/callback/core.py:47-77]().

For detailed explanations of training loop events, state management, and optimizer integration, see [Learner and Callbacks](#2.1).

### 2.1.1. Optimizers and Schedulers
Fastai refactors standard PyTorch optimizers via `OptimWrapper` and parameter group utilities [fastai/optimizer.py:1-50](), supporting learning-rate scheduling, momentum tuning, and integrated learning rate finders.

### 2.1.2. Training Callbacks and Interpretation
The library provides extensive callbacks for tracking metrics, applying mixup regularization, managing hooks, and generating model interpretation analyses.

Sources: [fastai/learner.py:107-136](), [fastai/callback/core.py:47-77](), [fastai/optimizer.py:1-50]()

---

## 2.2. Data Processing Pipeline

Fastai's data handling subsystem manages raw data loading, transformation pipelines, splitting, and batching through `TfmdDL`, `Datasets`, and the high-level `DataBlock` API [fastai/data/core.py:65-111]().

For detailed guides on how data is transformed, batched, and structured, see [Data Processing Pipeline](#2.2).

### 2.2.1. External Datasets and Downloads
Utilities like `untar_data` and URL management handle external dataset retrieval, integrity checks, and local caching.

Sources: [fastai/data/core.py:65-111]()

---

## 2.3. Metrics and Loss Functions

Evaluation metrics and loss functions provide the objective criteria for training and evaluating models. Fastai wraps standard PyTorch losses and provides averaging wrappers (`AvgMetric`, `AvgLoss`) to track performance across epochs [fastai/learner.py:36-40]().

For detailed documentation on available metrics and custom loss implementations, see [Metrics and Loss Functions](#2.3).

Sources: [fastai/learner.py:36-40]()

---

## 2.4. PyTorch Extensions

The `torch_core` module and layer implementations extend native PyTorch tensors with custom subclasses (e.g., `TensorBase`, `TensorImage`) [fastai/torch_core.py:354-365]() that carry metadata and know how to display or decode themselves.

For deeper technical details on tensor subclasses and utility extensions, see [PyTorch Extensions](#2.4).

Sources: [fastai/torch_core.py:354-365]()

---

