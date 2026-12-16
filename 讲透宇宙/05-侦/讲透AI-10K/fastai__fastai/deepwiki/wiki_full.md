# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [fastai/__init__.py](fastai/__init__.py)
- [nbs/index.ipynb](nbs/index.ipynb)

</details>



This document provides a comprehensive introduction to the fastai library, its architecture, core components, and design philosophy. Fastai is a deep learning library that simplifies training fast and accurate neural networks using modern best practices while building on the PyTorch ecosystem [README.md:60-65]().

## Purpose and Scope

The fastai library is designed with two primary goals:

1. Provide practitioners with high-level components that can quickly and easily achieve state-of-the-art results in standard deep learning domains [README.md:60-62]().
2. Provide researchers with low-level components that can be mixed and matched to build new approaches [README.md:62-64]().

Fastai achieves these goals without compromising ease of use, flexibility, or performance through a carefully layered architecture of decoupled abstractions [README.md:64-70](). 

For complete guidance on environment configuration, package dependencies, and installation options, see [Installation and Setup](#1.2).

Sources: [README.md:60-70](), [settings.ini:7-8]()

## Core Architecture

Fastai is built with a layered architecture where each layer builds upon the functionality provided by lower layers [README.md:85-92]().

### Layered Architecture Diagram

```mermaid
graph TD
    subgraph "High-Level APIs"
        vision_learner["vision_learner"]
        text_classifier_learner["text_classifier_learner"]
        tabular_learner["tabular_learner"]
        unet_learner["unet_learner"]
    end
    
    subgraph "Mid-Level API"
        Learner["Learner"]
        DataLoaders["DataLoaders"]
        Callbacks["Callback"]
    end
    
    subgraph "Low-Level API"
        DataBlock["DataBlock"]
        OptimWrapper["OptimWrapper"]
        Transform["Transform"]
        Metrics["Metric"]
    end
    
    subgraph "Foundation"
        TensorBase["TensorBase"]
        torch_core["torch_core"]
        fastcore["fastcore"]
    end
    
    vision_learner --> Learner
    text_classifier_learner --> Learner
    tabular_learner --> Learner
    unet_learner --> Learner
    
    Learner --> DataBlock
    Learner --> OptimWrapper
    Learner --> Metrics
    Learner --> Callbacks
    
    DataLoaders --> DataBlock
    DataLoaders --> Transform
    
    DataBlock --> TensorBase
    Transform --> TensorBase
    OptimWrapper --> torch_core
    Metrics --> torch_core
    
    TensorBase --> torch_core
    torch_core --> fastcore
```

This architecture allows users to operate at different levels of abstraction depending on their needs. For a detailed breakdown of the overall layered architecture, type dispatch system, and component relationships, see [Architecture and Design](#1.1).

Sources: [README.md:85-92](), [settings.ini:16-21]()

## Data Processing Pipeline

Fastai features a flexible data pipeline that transforms raw data into training-ready batches [README.md:73-82]().

### Data Pipeline Diagram

```mermaid
flowchart TD
    raw["Raw Data"] --> source["Source Functions"]
    source --> items["Items Collection"]
    
    items --> splitter["Splitters"]
    splitter --> train_items["Training Items"]
    splitter --> valid_items["Validation Items"]
    
    train_items --> item_tfms["Item Transforms"]
    item_tfms --> batch_tfms["Batch Transforms"]
    batch_tfms --> train_dl["Training DataLoader"]
    
    valid_items --> valid_item_tfms["Item Transforms"]
    valid_item_tfms --> valid_batch_tfms["Batch Transforms"]
    valid_batch_tfms --> valid_dl["Validation DataLoader"]
    
    train_dl --> dataloaders["DataLoaders"]
    valid_dl --> dataloaders
    
    subgraph "High-Level APIs"
        DataBlock["DataBlock"]
        domain_dls["Domain DataLoaders"]
    end
    
    DataBlock --> dataloaders
    domain_dls --> dataloaders
```

The pipeline consists of source extractors, splitters, item-level transforms, batch-level transforms, and `DataLoaders` containers. This system configures easily via the `DataBlock` API or specialized domain loader helpers [README.md:81-82]().

Sources: [README.md:81-82](), [settings.ini:17]()

## Learner and Training System

The `Learner` class acts as the central component orchestrating models, data, optimizers, and metrics during training cycles [README.md:80-81]().

### Learner System Diagram

```mermaid
graph TD
    subgraph "Learner Components"
        model["model"]
        dls["dls"]
        loss_fn["loss_func"]
        opt["opt"]
        metrics["metrics"]
        cbs["callbacks"]
    end

    learn["Learner"] --> model
    learn --> dls
    learn --> loss_fn
    learn --> opt
    learn --> metrics
    learn --> cbs

    learn --> fit["fit"]
    fit --> one_epoch["_do_epoch"]
    one_epoch --> one_batch["_do_one_batch"]
    
    one_batch --> event["_call_event"]
    event --> cb_handler["CallbackHandler"]
    
    cb_handler --> train_eval["TrainEvalCallback"]
    cb_handler --> recorder["Recorder"]
    cb_handler --> progress["ProgressCallback"]
    cb_handler --> fp16["MixedPrecision"]
    cb_handler --> custom["CustomCallbacks"]
```

Training methods like `fit()` and `fine_tune()` manage the optimization trajectory using wrapped optimizers and integrated callbacks.

Sources: [README.md:80-81](), [CHANGELOG.md:205-212]()

## Callback System

Fastai includes a two-way callback system capable of inspecting and mutating any component of data, model, or optimizer states during execution [README.md:80-81]().

```mermaid
flowchart TD
    subgraph "Training Events"
        begin_fit["begin_fit"]
        begin_epoch["begin_epoch"]
        begin_batch["begin_batch"]
        after_pred["after_pred"]
        after_loss["after_loss"]
        after_backward["after_backward"]
        after_step["after_step"]
        after_batch["after_batch"]
        after_epoch["after_epoch"]
        after_fit["after_fit"]
    end
    
    begin_fit --> begin_epoch
    begin_epoch --> begin_batch
    begin_batch --> after_pred
    after_pred --> after_loss
    after_loss --> after_backward
    after_backward --> after_step
    after_step --> after_batch
    after_batch --> |"next batch"| begin_batch
    after_batch --> |"end of epoch"| after_epoch
    after_epoch --> |"next epoch"| begin_epoch
    after_epoch --> |"end of training"| after_fit
    
    subgraph "Callback Types"
        TrainEvalCallback["TrainEvalCallback"]
        Recorder["Recorder"]
        ProgressCallback["ProgressCallback"]
        SaveModelCallback["SaveModelCallback"]
        MixedPrecision["MixedPrecision"]
        GradientClip["GradientClip"]
    end
    
    after_loss --> |"record metrics"| Recorder
    after_batch --> |"update progress"| ProgressCallback
    after_epoch --> |"save model"| SaveModelCallback
    after_backward --> |"clip grads"| GradientClip
    begin_batch --> |"precision conversion"| MixedPrecision
```

Callbacks respond to defined events along the training loop timeline, supporting modular training features such as mixed precision, gradient clipping, metrics tracking, and checkpoint saving [README.md:80-81]().

Sources: [README.md:80-81](), [CHANGELOG.md:467-473]()

## Domain-Specific Modules

Fastai provides specialized modules for different structured and unstructured data modalities:

- **Computer Vision**: Tools for image classification, segmentation, and object detection (`vision_learner`, `unet_learner`, augmentation transforms) [README.md:75-76]().
- **Natural Language Processing**: Utilities for tokenization, numericalization, language modeling, and text classification (`text_classifier_learner`, `language_model_learner`).
- **Tabular Data**: Automated handling of categorical and continuous tabular datasets via `TabularPandas` and `tabular_learner`.
- **Collaborative Filtering & Medical**: Submodules for recommendation systems and medical imaging tasks (such as DICOM handling).

Sources: [README.md:60-80]()

## Advanced Features

Advanced optimization and production capabilities are built directly into the core workflows:

| Feature | Description | Key Components |
|---------|-------------|----------------|
| Mixed Precision | Train using lower precision formats for speed and memory efficiency | `to_fp16()`, `MixedPrecision` |
| Distributed Training | Scale training across multi-GPU and multi-node hardware | `accelerate`, `DistributedTrainer` |
| Experiment Tracking | Monitor runs with third-party logging platforms | `WandbCallback`, TensorBoard integration |
| Model Export & Serving | Serialize models and pipelines for deployment | `Learner.export()`, `load_learner()` |
| Interpretation | Inspect prediction errors and analyze outputs | `ClassificationInterpretation` |

Sources: [settings.ini:21-22](), [CHANGELOG.md:196-212]()

## Development and Extension

Fastai is designed to be hackable and extensible [README.md:85-90](). Developers can easily add custom transforms, callbacks, loss functions, and architectures. The repository relies on `nbdev` for literate programming, test execution, and documentation generation [README.md:136-144]().

Sources: [README.md:136-144](), [settings.ini:23-43]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastai/torch_basics.py](fastai/torch_basics.py)
- [fastai/torch_core.py](fastai/torch_core.py)
- [fastai/torch_imports.py](fastai/torch_imports.py)
- [nbs/00_torch_core.ipynb](nbs/00_torch_core.ipynb)
- [nbs/index.ipynb](nbs/index.ipynb)

</details>



This document describes the overall architecture and design philosophy of the fastai library. It explains how the core components are organized, the design patterns used, type dispatch mechanisms, and how these components interact to provide both high-level simplicity for practitioners and low-level flexibility for researchers.

For installation and setup instructions, see [Installation and Setup](#1.2).

## High-Level Architecture

Fastai is built with a carefully layered architecture that expresses common patterns of deep learning in terms of decoupled abstractions. This architecture enables the library to be both approachable for beginners and hackable for experts [README.md:60-91]().

```mermaid
graph TD
    subgraph "High-Level APIs"
        vision_api["fastai.vision"]
        text_api["fastai.text"]
        tabular_api["fastai.tabular"]
        collab_api["fastai.collab"]
    end

    subgraph "Mid-Level Components"
        learner["Learner (fastai.learner)"]
        data_block["DataBlock (fastai.data.block)"]
        callbacks["Callbacks (fastai.callback.core)"]
    end

    subgraph "Low-Level Building Blocks"
        data_core["Data Core (fastai.data.core)"]
        optimizer["Optimizer (fastai.optimizer)"]
        torch_ext["PyTorch Extensions (fastai.torch_core)"]
        type_dispatch["Type Dispatch (fastcore.dispatch)"]
    end

    vision_api --> learner
    text_api --> learner
    tabular_api --> learner
    collab_api --> learner

    vision_api --> data_block
    text_api --> data_block
    tabular_api --> data_block
    collab_api --> data_block

    learner --> data_core
    learner --> optimizer
    learner --> callbacks
    learner --> torch_ext

    data_block --> data_core
    data_block --> type_dispatch

    callbacks --> type_dispatch
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class vision_api,text_api,tabular_api,collab_api,learner,data_block,callbacks,data_core,optimizer,torch_ext,type_dispatch component;
```

Sources: [README.md:60-91](), [nbs/index.ipynb:85-102]()

The architecture consists of three primary layers:
1. **High-Level APIs**: Domain-specific modules (`fastai.vision`, `fastai.text`, `fastai.tabular`, `fastai.collab`) that provide concise, task-specific abstractions.
2. **Mid-Level Components**: Core orchestrators and abstractions like `Learner`, `DataBlock`, and the 2-way `Callback` system.
3. **Low-Level Building Blocks**: Foundational elements such as `TensorBase` and utility functions in `fastai.torch_core`, `Optimizer`, `TfmdDL`, and fastcore's type dispatch engine.

## Core Systems and Their Interactions

The fastai library coordinates training via the `Learner` class, interacting with domain dataloaders, loss functions, optimizers, and event-driven callbacks.

```mermaid
graph TD
    subgraph "Training Loop Management"
        learner["Learner (fastai.learner)"]
        train_loop["_do_one_batch() / _do_epoch()"]
    end

    subgraph "Data Pipeline"
        dataloaders["DataLoaders (fastai.data.core)"]
        tfms["Transforms (fastcore.transform)"]
        datasets["Datasets (fastai.data.core)"]
        dl["TfmdDL"]
    end

    subgraph "Extension Systems"
        callbacks["Callback (fastai.callback.core)"]
        metrics["Metric"]
    end
    
    subgraph "Model & Optimization"
        model["Module (fastai.torch_core)"]
        loss["Loss Function"]
        opt["Optimizer (fastai.optimizer)"]
    end

    learner --> model
    learner --> dataloaders
    learner --> loss
    learner --> opt
    learner --> callbacks
    learner --> metrics
    
    dataloaders --> dl
    dl --> datasets
    dl --> tfms
    
    callbacks --> train_loop
    
    train_loop --> model
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class learner,train_loop,dataloaders,tfms,datasets,dl,callbacks,metrics,model,loss,opt component;
```

Sources: [fastai/torch_core.py:1-21](), [README.md:60-91]()

### Learner System and Training Flow

The `Learner` class coordinates models, data (`DataLoaders`), loss functions, and optimizers. It executes training loops via methods like `fit()`, `validate()`, and `get_preds()` [README.md:73-82]().

The training step loop proceeds through precise event phases:
1. Fetch a batch from `DataLoaders`.
2. Move data to the target execution device via `to_device()` [fastai/torch_core.py:10-16]().
3. Run model forward pass to compute predictions.
4. Compute loss against target labels.
5. Execute backpropagation and parameter updates via the optimizer (`Optimizer`).

### Callback System and Control Flow Exceptions

Fastai uses a two-way callback system that can read or mutate any state across the data, model, optimizer, or training attributes [README.md:80-81](). Control flow within training is managed via lightweight exceptions defined in callbacks and learner execution:

| Exception | Purpose |
|-----------|---------|
| `CancelFitException` | Terminate or skip the entire `fit()` loop |
| `CancelEpochException` | Skip the remainder of the current epoch |
| `CancelTrainException` | Skip the training phase of the epoch |
| `CancelValidException` | Skip the validation phase of the epoch |
| `CancelBatchException` | Skip the remainder of the current batch processing |
| `CancelStepException` | Skip the optimizer step for the current batch |

Sources: [README.md:80-81]()

## Type Dispatch and Semantic Tensor Hierarchy

Fastai uses type dispatch (provided by `fastcore`) to dynamically choose function implementations based on runtime argument types. Alongside this, it implements a semantic type hierarchy for tensors in `fastai.torch_core`:

```mermaid
classDiagram
    class Tensor {
        +TensorBase
    }
    class TensorBase {
        +TensorBase create()
    }
    class TensorImageBase {
        +show()
    }
    class TensorImage {
        +TensorImage()
    }
    class TensorImageBW {
        +TensorImageBW()
    }
    class TensorMask {
        +TensorMask()
    }
    class TensorCategory {
        +TensorCategory()
    }
    class TensorMultiCategory {
        +TensorMultiCategory()
    }

    Tensor <|-- TensorBase
    TensorBase <|-- TensorImageBase
    TensorImageBase <|-- TensorImage
    TensorImageBase <|-- TensorImageBW
    TensorImageBase <|-- TensorMask
    TensorBase <|-- TensorCategory
    TensorBase <|-- TensorMultiCategory

    class ArrayBase {
        +ndarray
    }
    class ArrayImageBase {
        +show()
    }
    class ArrayImage {
        +ArrayImage()
    }
    class ArrayImageBW {
        +ArrayImageBW()
    }
    class ArrayMask {
        +ArrayMask()
    }

    ArrayBase <|-- ArrayImageBase
    ArrayImageBase <|-- ArrayImage
    ArrayImageBW --|> ArrayImage
    ArrayImageBase <|-- ArrayMask
```

Sources: [fastai/torch_core.py:8-14]()

The base tensor classes (`TensorBase`, `TensorImage`, `TensorMask`, `TensorCategory`, etc.) allow transforms and visualization functions (like `show_image`) to automatically adapt their behavior based on the specific subclass type.

Sources: [fastai/torch_core.py:1-21]()

## Design Patterns and Principles

1. **Callback-Driven Extensibility**: Side-functionality (logging, scheduling, mixed precision) is decoupled from the core training loop into event-listening callbacks [README.md:80-81]().
2. **Type Dispatch**: Functions handle multiple tensor and data types safely without complex conditional branching.
3. **Progressive Disclosure**: High-level abstractions (`vision_learner`, `DataBlock`) shield users from low-level implementation details while exposing fully hackable underlying objects [README.md:85-90]().

Sources: [README.md:60-91]()

---
Sources: [README.md:60-91](), [fastai/torch_core.py:1-21](), [nbs/index.ipynb:85-102]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/help-wanted.md](.github/ISSUE_TEMPLATE/help-wanted.md)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [environment.yml](environment.yml)
- [nbs/index.ipynb](nbs/index.ipynb)

</details>



This page provides detailed instructions for installing and configuring the fastai library on various platforms, managing dependencies, setting up containerized or virtual environments, and configuring development tools. For an overview of fastai's overall architecture, see [Architecture and Design](#1.1).

## System Requirements

Before installing fastai, verify that your environment meets the core dependency requirements:

- **Python**: 3.10 or higher
- **PyTorch**: `>= 1.10.0` (as specified in configuration environments)
- **Operating Systems**:
  - Linux (fully supported)
  - Windows (supported with multiprocessing limitations in Jupyter)
  - macOS (supported, including MPS support in modern PyTorch/fastai versions)

Sources: [environment.yml:1-19](), [README.md:11-35]()

## Installation Methods

fastai offers several installation paths depending on whether you are using a cloud environment, a local conda/pip setup, or contributing to the codebase.

### Installation Methods Overview

```mermaid
flowchart LR
    start["Choose Installation Method"]
    
    subgraph "Cloud Execution"
        cloud["Cloud Platform"]
        google["Google Colab<br>!pip install -Uqq fastai"]
    end
    
    subgraph "Local Environments"
        conda["Conda Environment<br>environment.yml"]
        pip["Pip Installation<br>pip install fastai"]
        dev["Development Setup<br>pip install -e fastai[dev]"]
        
        envyml["conda env create -f environment.yml"]
        clone["git clone fastai"]
        edit["pip install -e .[dev]"]
    end
    
    start --> cloud
    start --> conda
    start --> pip
    start --> dev
    
    cloud --> google
    
    conda --> envyml
    
    dev --> clone
    clone --> edit
```

Sources: [README.md:11-35](), [environment.yml:1-19](), [nbs/index.ipynb:42-58]()

### Using Google Colab (No Installation Required)

Google Colab comes pre-installed with many data science packages. To ensure you have the latest version of fastai and a GPU runtime:

1. Open a notebook in [Google Colab](https://colab.research.google.com/)
2. Switch the hardware accelerator to GPU via *Runtime > Change runtime type*
3. Run the update/installation command in a cell:

```python
!pip install -Uqq fastai
```

Sources: [README.md:13-19](), [nbs/index.ipynb:10-13]()

### Conda Installation via environment.yml

To set up a complete reproducible conda environment for fastai, you can use the provided `environment.yml` file:

```bash
git clone https://github.com/fastai/fastai
cd fastai
conda env create -f environment.yml
conda activate fastai
```

Sources: [environment.yml:1-19]()

### Standard Pip Installation

For local standard usage without developer tooling:

```bash
pip install fastai
```

Sources: [README.md:21-22](), [nbs/index.ipynb:49]()

## Dependencies

fastai relies on core ecosystem libraries managed by fastai and PyTorch. The primary dependency specifications include:

```mermaid
graph TD
    subgraph "fastai Package Ecosystem"
        fastai["fastai"]
        
        torch["pytorch >= 1.10.0"]
        torchvision["torchvision >= 0.11"]
        fastcore["fastcore >= 1.5.29"]
        fastdownload["fastdownload"]
        fastprogress["fastprogress >= 0.2.4"]
        
        subgraph "Data and Utils"
            pandas["pandas >= 1.0.0"]
            pillow["pillow >= 9.0.0"]
            matplotlib["matplotlib"]
            sklearn["scikit-learn"]
            scipy["scipy"]
            spacy["spacy"]
            yaml["pyyaml"]
            requests["requests"]
        end
    end
    
    fastai --> torch
    fastai --> torchvision
    fastai --> fastcore
    fastai --> fastdownload
    fastai --> fastprogress
    fastai --> pandas
    fastai --> pillow
    fastai --> matplotlib
    fastai --> sklearn
    fastai --> scipy
    fastai --> spacy
    fastai --> yaml
    fastai --> requests
```

Sources: [environment.yml:1-19]()

## Platform-Specific Considerations

### Windows Multiprocessing

Due to Python multiprocessing limitations on Windows and Jupyter notebooks, `num_workers` for `DataLoader` instances is automatically reset to `0` to prevent deadlocks and hanging. This impacts data loading speed for computer vision tasks in Jupyter.

- **Recommendation**: Use Windows Subsystem for Linux (WSL) for full performance and normal `num_workers` behavior, or run training tasks from standalone Python scripts [README.md:109-124]().

Sources: [README.md:109-124]()

## Verifying Installation

To verify your installation and check library versions:

```python
import fastai
print(fastai.__version__)
```

Sources: [README.md:1-55]()

## Docker Containers and Development Environments

fastai provides official container orchestration setups via `docker-compose.yml` and `.devcontainer.json` for reproducible development and server execution.

```mermaid
flowchart TD
    subgraph "Docker Compose Services"
        dc["docker-compose.yml"]
        fastai_service["fastai base service\nimage: fastai/codespaces"]
        notebook["notebook service\nPort 8080"]
        watcher["watcher service\nnbdev-build-docs"]
        jekyll["jekyll service\nPort 4000"]
    end
    
    subgraph "Devcontainer Config"
        devcont[".devcontainer.json"]
        post["postStartCommand\npip install -e ."]
    end
    
    dc --> fastai_service
    fastai_service --> notebook
    fastai_service --> watcher
    fastai_service --> jekyll
    
    devcont --> dc
    devcont --> post
```

Sources: [docker-compose.yml:1-39](), [.devcontainer.json:1-14]()

## Developer Setup and Nbdev Workflow

If you are modifying fastai or working directly from the source repository:

1. Clone the repository and install with development extras:
   ```bash
   git clone https://github.com/fastai/fastai
   cd fastai
   pip install -e ".[dev]"
   ```
2. Initialize `nbdev` git hooks to automatically clean, test, and synchronize Jupyter notebooks:
   ```bash
   nbdev_install_hooks
   ```
3. Run test suites in parallel using `nbdev`:
   ```bash
   nbdev_test
   ```

Sources: [README.md:27-34](), [README.md:125-148]()

---

# Page: Core Systems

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

# Page: Learner and Callbacks

# Learner and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/all.py](fastai/callback/all.py)
- [fastai/callback/core.py](fastai/callback/core.py)
- [fastai/callback/hook.py](fastai/callback/hook.py)
- [fastai/callback/progress.py](fastai/callback/progress.py)
- [fastai/callback/tracker.py](fastai/callback/tracker.py)
- [fastai/learner.py](fastai/learner.py)
- [nbs/13_callback.core.ipynb](nbs/13_callback.core.ipynb)
- [nbs/13a_learner.ipynb](nbs/13a_learner.ipynb)
- [nbs/15_callback.hook.ipynb](nbs/15_callback.hook.ipynb)
- [nbs/16_callback.progress.ipynb](nbs/16_callback.progress.ipynb)
- [nbs/17_callback.tracker.ipynb](nbs/17_callback.tracker.ipynb)
- [nbs/18c_callback.channelslast.ipynb](nbs/18c_callback.channelslast.ipynb)

</details>



The Learner and Callbacks system forms the core of fastai's training infrastructure. This page documents how the `Learner` class coordinates model training and how the callback system provides a flexible way to customize the training process. 

For details on optimizers, parameter groups, and learning-rate scheduling/LR finder callbacks, see [Optimizers and Schedulers](#2.1.1). For tracker, hook, mixup, and training callbacks as well as the Interpretation API, see [Training Callbacks and Interpretation](#2.1.2). For information about data processing pipelines, see [Data Processing Pipeline](#2.2), and for metrics implementation details, see [Metrics and Loss Functions](#2.3).

## Overview

The `Learner` class is the central coordinator that brings together a model, data, optimizer, loss function, and callbacks to handle the complete training workflow. The callback system allows customizing virtually every aspect of the training process without modifying the core training loop.

```mermaid
flowchart TB
    subgraph "Learner Components"
        model["PyTorch Model"]
        data["DataLoaders"]
        opt["Optimizer"]
        loss_func["Loss Function"]
        cbs["Callbacks"]
        metrics["Metrics"]
    end

    subgraph "Training Process"
        fit["fit()"]
        one_batch["one_batch()"]
        validate["validate()"]
        get_preds["get_preds()"]
    end

    Learner --> model
    Learner --> data
    Learner --> opt
    Learner --> loss_func
    Learner --> cbs
    Learner --> metrics
    
    Learner --> fit
    Learner --> one_batch
    Learner --> validate
    Learner --> get_preds
```

Sources: [fastai/learner.py:106-369](), [nbs/13a_learner.ipynb:332-596]()

## Learner Class

The `Learner` class manages the entire training process by coordinating the model, data, optimizer, and callbacks.

### Initialization

The Learner initializes with several key components:

```mermaid
classDiagram
    class Learner {
        +DataLoaders dls
        +Callable model
        +Callable loss_func
        +Optimizer opt_func
        +float lr
        +Callable splitter
        +List[Callback] cbs
        +List[Metric] metrics
        +Path path
        +Path model_dir
        +float wd
        +bool wd_bn_bias
        +bool train_bn
        +tuple moms
        +__init__(dls, model, loss_func, etc)
        +fit(n_epoch, lr, etc)
        +validate(ds_idx, dl, cbs)
        +get_preds(ds_idx, dl, etc)
    }
```

Key parameters include:
- `dls`: DataLoaders containing the training and validation data [fastai/learner.py:110]()
- `model`: PyTorch model to train [fastai/learner.py:111]()
- `loss_func`: Loss function (defaults to the one in the dataset if available) [fastai/learner.py:112]()
- `opt_func`: Optimizer function (default is Adam) [fastai/learner.py:113]()
- `cbs`: Additional callbacks to customize training [fastai/learner.py:116]()
- `metrics`: Metrics to track during training [fastai/learner.py:117]()

Sources: [fastai/learner.py:106-135](), [nbs/13a_learner.ipynb:332-369]()

### Core Methods

The `Learner` class provides several key methods for training and evaluation:

- `fit(n_epoch, lr=None, wd=None, cbs=None)`: Main method to train for `n_epoch` epochs [fastai/learner.py:239-243]()
- `validate(ds_idx=1, dl=None)`: Validate on a specific dataset or dataloader [fastai/learner.py:263-272]()
- `get_preds(ds_idx=1, dl=None, with_input=False, ...)`: Get model predictions [fastai/learner.py:289-325]()
- `one_batch(i, b)`: Process a single batch (internal method) [fastai/learner.py:284-287]()

Sources: [fastai/learner.py:214-325](), [nbs/13a_learner.ipynb:420-530]()

## The Callback System

The callback system is the primary mechanism for customizing the training process in fastai.

### Callback Class

The `Callback` base class provides the foundation for all callbacks:

```mermaid
classDiagram
    class Callback {
        +int order
        +Learner learn
        +bool run
        +bool run_train
        +bool run_valid
        +str name
        +__call__(event_name)
        +before_fit()
        +after_batch()
        +etc...
    }
```

Sources: [fastai/callback/core.py:47-77](), [nbs/13_callback.core.ipynb:190-220]()

### Event System

Callbacks respond to events that occur during the training process. The events follow a specific sequence during training:

```mermaid
flowchart TB
    subgraph "Training Loop Events"
        direction TB
        bf["before_fit"]
        be["before_epoch"]
        bt["before_train"]
        bb["before_batch"]
        ap["after_pred"]
        al["after_loss"]
        bwd["before_backward"]
        awd["after_backward"]
        bs["before_step"]
        as["after_step"]
        aba["after_batch"]
        at["after_train"]
        bv["before_validate"]
        av["after_validate"]
        ae["after_epoch"]
        af["after_fit"]
    end

    bf --> be --> bt --> bb --> ap --> al
    al --> bwd --> awd --> bs --> as --> aba
    aba --> bt
    aba --> at --> bv --> av --> ae --> af
```

The event names are defined as attributes of the `event` class to provide tab completion and typo-proofing [fastai/callback/core.py:20-27]().

Sources: [fastai/callback/core.py:20-34](), [nbs/13_callback.core.ipynb:86-102]()

### Flow Control with Exceptions

The callback system uses exceptions to control the flow of the training loop [fastai/callback/core.py:35-45]():

| Exception | Purpose |
| --- | --- |
| `CancelBatchException` | Skip the rest of this batch and go to `after_batch` [fastai/callback/core.py:37]() |
| `CancelTrainException` | Skip the rest of the training part of the epoch and go to `after_train` [fastai/callback/core.py:38]() |
| `CancelValidException` | Skip the rest of the validation part of the epoch and go to `after_validate` [fastai/callback/core.py:39]() |
| `CancelEpochException` | Skip the rest of this epoch and go to `after_epoch` [fastai/callback/core.py:40]() |
| `CancelStepException` | Skip stepping the optimizer [fastai/callback/core.py:41]() |
| `CancelBackwardException` | Skip the backward pass and go to `after_backward` [fastai/callback/core.py:42]() |
| `CancelFitException` | Interrupts training and go to `after_fit` [fastai/callback/core.py:43]() |

Sources: [fastai/callback/core.py:35-45](), [nbs/13_callback.core.ipynb:171-196]()

## Training Loop Mechanics

The training loop is a hierarchical structure of method calls that emit events at defined points.

```mermaid
flowchart TD
    fit["fit()"] --> do_fit["_do_fit()"]
    do_fit --> do_epoch["_do_epoch()"]
    do_epoch --> do_train["_do_epoch_train()"]
    do_epoch --> do_validate["_do_epoch_validate()"]
    do_train --> all_batches1["all_batches()"]
    do_validate --> all_batches2["all_batches()"]
    all_batches1 --> one_batch1["one_batch()"]
    all_batches2 --> one_batch2["one_batch()"]
    one_batch1 --> do_one_batch1["_do_one_batch()"]
    one_batch2 --> do_one_batch2["_do_one_batch()"]
    do_one_batch1 --> do_grad_opt["_do_grad_opt()"]
    do_grad_opt --> _backward["_backward()"]
    do_grad_opt --> _step["_step()"]
```

At each level, events are emitted that can be intercepted by callbacks [fastai/learner.py:214-272]():

1. `fit()` triggers `before_fit` and `after_fit` events [fastai/learner.py:239-256]()
2. `_do_epoch()` triggers `before_epoch` and `after_epoch` events [fastai/learner.py:258-261]()
3. `_do_epoch_train()` triggers `before_train` and `after_train` events [fastai/learner.py:231-237]()
4. `_do_epoch_validate()` triggers `before_validate` and `after_validate` events [fastai/learner.py:263-272]()
5. `one_batch()` triggers `before_batch` and `after_batch` events [fastai/learner.py:284-287]()
6. Within each batch, additional events like `after_pred`, `after_loss`, `before_backward`, etc. are triggered [fastai/learner.py:274-282]()

Sources: [fastai/learner.py:214-325](), [nbs/13a_learner.ipynb:420-530]()

## Core Callbacks

### TrainEvalCallback

The `TrainEvalCallback` is a foundational callback defined in `fastai.callback.core` that [fastai/callback/core.py:80-110]():
- Tracks training iterations
- Sets model to training/evaluation mode
- Places model on the correct device
- Maintains counters and state variables

```mermaid
classDiagram
    class TrainEvalCallback {
        +int order: -10
        +bool run_valid: False
        +after_create()
        +before_fit()
        +after_batch()
        +before_train()
        +before_validate()
    }
    Callback <|-- TrainEvalCallback
```

This callback is automatically added to every `Learner` at initialization [fastai/callback/core.py:112]().

Sources: [fastai/callback/core.py:80-112](), [nbs/13_callback.core.ipynb:479-513]()

### Recorder

The `Recorder` callback logs training statistics including learning rates, losses, metric values, and training times. It also provides methods to plot learning curves and manages the final training records. For more details on tracking and interpreting metrics, see [Training Callbacks and Interpretation](#2.1.2).

Sources: [fastai/learner.py:548-615](), [nbs/13a_learner.ipynb:548-599]()

### GatherPredsCallback

The `GatherPredsCallback` collects model predictions and targets during validation [fastai/callback/core.py:115-167](). It's used internally by `get_preds()` to gather inputs, predictions, targets, and losses, optionally save predictions to disk, and concatenate results into tensors.

Sources: [fastai/callback/core.py:114-167](), [nbs/13_callback.core.ipynb:829-882]()

## Callback Management

The `Learner` class provides several methods to manage callbacks [fastai/learner.py:143-177]():

- `add_cb(cb)`: Add a single callback [fastai/learner.py:145]()
- `add_cbs(cbs)`: Add multiple callbacks [fastai/learner.py:145]()
- `remove_cb(cb)`: Remove a single callback [fastai/learner.py:149]()
- `remove_cbs(cbs)`: Remove multiple callbacks [fastai/learner.py:149]()
- `added_cbs(cbs)`: Context manager to temporarily add callbacks [fastai/learner.py:171]()
- `removed_cbs(cbs)`: Context manager to temporarily remove callbacks [fastai/learner.py:175]()

```mermaid
flowchart LR
    add_cb["add_cb()"] --> Learner
    add_cbs["add_cbs()"] --> Learner
    Learner --> remove_cb["remove_cb()"]
    Learner --> remove_cbs["remove_cbs()"]
    Learner --> added_cbs["added_cbs() <context>"]
    Learner --> removed_cbs["removed_cbs() <context>"]
```

Sources: [fastai/learner.py:143-177](), [nbs/13a_learner.ipynb:144-178]()

## Metrics System

Metrics in fastai are integrated with the callback system through the `Metric` base class [fastai/learner.py:472-514]():

```mermaid
classDiagram
    class Metric {
        +reset()
        +accumulate(learn)
        +value
        +name
    }
    
    class AvgMetric {
        +Callable func
        +float total
        +int count
        +reset()
        +accumulate(learn)
        +value
        +name
    }
    
    class AvgLoss {
        +float total
        +int count
        +reset()
        +accumulate(learn)
        +value
        +name
    }
    
    Metric <|-- AvgMetric
    Metric <|-- AvgLoss
```

Metrics are calculated during validation (and optionally during training) and logged by the `Recorder` callback. Metrics can be standard functions wrapped via `mk_metric` into `AvgMetric` or custom subclasses of `Metric`.

Sources: [fastai/learner.py:36-39](), [fastai/learner.py:472-514](), [nbs/13a_learner.ipynb:185-189]()

## Saving and Loading Models

The `Learner` class provides functions and methods to save and load models:

- `save_model(file, model, opt)` / `learn.save(file)`: Save model and optimizer state [fastai/learner.py:42-48](), [fastai/learner.py:191-199]()
- `load_model(file, model, opt)` / `learn.load(file)`: Load model and optimizer state [fastai/learner.py:51-69](), [fastai/learner.py:215-232]()
- `learn.export(fname='export.pkl')`: Export model without data for inference [fastai/learner.py:432-447]()

Sources: [fastai/learner.py:42-69](), [fastai/learner.py:191-232](), [nbs/13a_learner.ipynb:206-250]()

## Creating Custom Callbacks

To create a custom callback, you can either subclass `Callback` and implement event methods or use functional callback kwargs [fastai/callback/core.py:47-68]():

```python
class MyCallback(Callback):
    def before_fit(self):
        # Do something before training
        pass
    
    def after_batch(self):
        # Do something after each batch
        pass

def my_before_fit(self):
    pass

cb = Callback(before_fit=my_before_fit)
```

Callbacks access `Learner` attributes through `self.learn` or directly as attributes.

Sources: [fastai/callback/core.py:47-78](), [nbs/13_callback.core.ipynb:206-220]()

## Attributes Available to Callbacks

When writing callbacks, you have access to various `Learner` attributes:

| Attribute | Description |
| --- | --- |
| `model` | The PyTorch model [fastai/learner.py:130]() |
| `dls` | DataLoaders object [fastai/learner.py:130]() |
| `dl` | Current DataLoader |
| `loss_func` | Loss function [fastai/learner.py:127]() |
| `opt` | Current optimizer [fastai/learner.py:132]() |
| `xb`/`x` | Current input batch |
| `yb`/`y` | Current target batch |
| `pred` | Current predictions |
| `loss` | Current loss value [fastai/callback/core.py:88]() |
| `n_epoch` | Total epochs [fastai/callback/core.py:84]() |
| `epoch` | Current epoch index [fastai/callback/core.py:88]() |
| `n_iter` | Iterations in current dataloader |
| `iter` | Current iteration index |
| `training` | Whether in training mode [fastai/callback/core.py:104]() |
| `pct_train` | Training progress percentage [fastai/callback/core.py:89]() |

Sources: [fastai/learner.py:106-135](), [fastai/callback/core.py:80-110](), [nbs/13_callback.core.ipynb:574-601]()

## Training Loop Visualization

The `Learner` provides a method to visualize the training loop and the callbacks triggered at each point:

```python
learn.show_training_loop()
```

This displays each event in the training loop and lists the callbacks that respond to each event.

Sources: [fastai/learner.py:344-349](), [nbs/13a_learner.ipynb:575-577]()

---

# Page: Optimizers and Schedulers

# Optimizers and Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/schedule.py](fastai/callback/schedule.py)
- [fastai/optimizer.py](fastai/optimizer.py)
- [nbs/12_optimizer.ipynb](nbs/12_optimizer.ipynb)
- [nbs/14_callback.schedule.ipynb](nbs/14_callback.schedule.ipynb)

</details>



## Purpose and Scope
This document covers the technical architecture of fastai's optimizer subsystem, parameter group management, step callbacks, hyperparameter scheduling, and the Learning Rate Finder. It details how `Optimizer`, `OptimWrapper`, and `_BaseOptimizer` manage model parameters and state, how step functions are composed modularly, and how `ParamScheduler` and `LRFinder` coordinate training dynamics.

---

## 1. Optimizer Architecture: `Optimizer` and `OptimWrapper`

fastai decouples optimization logic from parameter management using a refactored architecture built around `_BaseOptimizer`, `Optimizer`, and `OptimWrapper`. 

`_BaseOptimizer` provides shared utility methods for parameter group manipulation, freezing, unfreezing, and hyperparameter setting (`[fastai/optimizer.py:17-76]()`).

`Optimizer` is fastai's native optimizer implementation (`[fastai/optimizer.py:87-132]()`). Instead of hardcoding specific algorithms like SGD or Adam into an optimizer class, `Optimizer` takes an iterable of parameter lists (`params`) and a sequence of step callbacks (`cbs`). During each optimization step, it iterates over all parameters with gradients, executes each step callback in `cbs` sequentially, and updates the local parameter state dictionary (`self.state`).

`OptimWrapper` wraps standard PyTorch optimizers (`torch.optim.Optimizer`) to expose the same interface (`_BaseOptimizer` API) for freezing, unfreezing, and hyperparameter manipulation within fastai's `Learner` training loop.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        _BaseOptimizer["_BaseOptimizer"]
        Optimizer["Optimizer"]
        OptimWrapper["OptimWrapper"]
        sgd_step["sgd_step"]
        adam_step["adam_step"]
        weight_decay["weight_decay"]
    end

    _BaseOptimizer -->|"inherits"| Optimizer
    _BaseOptimizer -->|"inherits"| OptimWrapper
    Optimizer -->|"executes cbs"| sgd_step
    Optimizer -->|"executes cbs"| adam_step
    Optimizer -->|"executes cbs"| weight_decay
```

*Sources: [fastai/optimizer.py:17-132]()*

---

## 2. Parameter Groups and Freezing Strategies

Parameter management in fastai relies on dividing model parameters into distinct parameter groups (`param_lists`) coupled with dictionaries of hyperparameters (`hypers`). 

The `_BaseOptimizer` class implements properties and methods to manipulate these groups:
- `param_groups`: A property getter and setter that exposes a list of dictionaries matching PyTorch's parameter group format (`[fastai/optimizer.py:67-75]()`).
- `all_params(n, with_grad)`: Generates tuples of `(param, param_group, state, hyper)` across specified extended slices `n` of parameter lists (`[fastai/optimizer.py:19-24]()`).
- `freeze_to(n)`: Freezes parameter groups up index `n` by setting `requires_grad=False`, and unfreezes subsequent groups (`[fastai/optimizer.py:34-41]()`).
- `freeze()`: Asserts multiple parameter groups exist and freezes all groups except the final one (`[fastai/optimizer.py:43-45]()`).
- `unfreeze()`: Calls `freeze_to(0)` to enable gradients across all parameter groups (`[fastai/optimizer.py:65]()*).
- `set_hyper(k, v)`: Sets hyperparameter `k` to value `v` across all parameter groups, supporting slices and geometric progression utilities like `even_mults` (`[fastai/optimizer.py:53-63]()*).

```mermaid
graph TD
    subgraph ParameterManagement["Parameter Group Management Entities"]
        _BaseOptimizer["_BaseOptimizer"]
        all_params["all_params"]
        freeze_to["freeze_to"]
        set_hyper["set_hyper"]
    end

    _BaseOptimizer -->|"defines"| all_params
    _BaseOptimizer -->|"defines"| freeze_to
    _BaseOptimizer -->|"defines"| set_hyper
```

*Sources: [fastai/optimizer.py:17-76]()*

---

## 3. Hyperparameter Schedulers and Callbacks

Hyperparameter scheduling in fastai is managed by `ParamScheduler`, a `Callback` subclass that updates optimizer hyperparameters at each training batch based on progress percentage (`pct_train`) (`[fastai/callback/schedule.py:90-111]()`).

### Annealing Functions and Decorators
Base annealing functions (`sched_lin`, `sched_cos`, `sched_no`, `sched_exp`) compute interpolation values given `(start, end, pos)` (`[fastai/callback/schedule.py:48-51]()*). These are wrapped by factory functions (`SchedLin`, `SchedCos`, `SchedNo`, `SchedExp`) returning an `_Annealer` callable instance (`[fastai/callback/schedule.py:20-29, 53-56]()`).

Polynomial scheduling is provided by `SchedPoly` (`[fastai/callback/schedule.py:64-67]()*). Multiple schedulers can be concatenated over training phases using `combine_scheds` (`[fastai/callback/schedule.py:70-81]()*), or constructed via `combined_cos` (`[fastai/callback/schedule.py:84-86]()*).

### High-Level Fitting Policies
`Learner` methods such as `fit_one_cycle` and `fit_flat_cos` instantiate a `ParamScheduler` with predefined cosine-annealing schedules for learning rate, momentum, and other hyperparameters (`[fastai/callback/schedule.py:113-123, 137-145]()`).

```mermaid
graph TD
    subgraph SchedulerCodeSpace["Scheduler Code Entity Space"]
        ParamScheduler["ParamScheduler"]
        combine_scheds["combine_scheds"]
        SchedCos["SchedCos"]
        _Annealer["_Annealer"]
        fit_one_cycle["fit_one_cycle"]
    end

    fit_one_cycle -->|"instantiates"| ParamScheduler
    ParamScheduler -->|"queries"| SchedCos
    SchedCos -->|"creates"| _Annealer
    fit_one_cycle -->|"composes with"| combine_scheds
```

*Sources: [fastai/callback/schedule.py:20-123]()*

---

## 4. Learning Rate Finder (`LRFinder`)

The Learning Rate Finder explores the loss landscape by exponentially increasing the learning rate from a starting value to a maximum value over a single training run, recording loss values at each batch.

The subsystem consists of:
- `LRFinder`: A `Callback` that intercepts training events, overrides the learning rate via `ParamScheduler`-like updates, records losses, and aborts training when loss diverges (`[nbs/14_callback.schedule.ipynb]()`).
- Suggestion heuristic functions (`valley`, `minimum`, `steep`, `slide`) grouped under `SuggestionMethod` (`[fastai/callback/schedule.py:9-10]()`) analyze the recorded loss-vs-learning-rate curve to recommend optimal learning rates.

```mermaid
graph TD
    subgraph LRFinderCodeSpace["LRFinder Code Entity Space"]
        LRFinder["LRFinder"]
        valley["valley"]
        minimum["minimum"]
        steep["steep"]
        SuggestionMethod["SuggestionMethod"]
    end

    LRFinder -->|"uses suggestion"| SuggestionMethod
    SuggestionMethod --> valley
    SuggestionMethod --> minimum
    SuggestionMethod --> steep
```

*Sources: [fastai/callback/schedule.py:9-10, nbs/14_callback.schedule.ipynb]()*

---

# Page: Training Callbacks and Interpretation

# Training Callbacks and Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/data.py](fastai/callback/data.py)
- [fastai/callback/hook.py](fastai/callback/hook.py)
- [fastai/callback/mixup.py](fastai/callback/mixup.py)
- [fastai/callback/tracker.py](fastai/callback/tracker.py)
- [fastai/collab.py](fastai/collab.py)
- [fastai/interpret.py](fastai/interpret.py)
- [nbs/14a_callback.data.ipynb](nbs/14a_callback.data.ipynb)
- [nbs/15_callback.hook.ipynb](nbs/15_callback.hook.ipynb)
- [nbs/17_callback.tracker.ipynb](nbs/17_callback.tracker.ipynb)
- [nbs/19_callback.mixup.ipynb](nbs/19_callback.mixup.ipynb)
- [nbs/20_interpret.ipynb](nbs/20_interpret.ipynb)

</details>



This page covers fastai's specialized callback systems—including tracker callbacks, model hooks, mixup data augmentation handlers, and data utility callbacks—along with the Interpretation API used for analyzing model predictions, inspecting top losses, and generating evaluation metrics like confusion matrices.

---

## 1. Tracker Callbacks

Tracker callbacks monitor specific losses or evaluation metrics during training and trigger adaptive actions such as early stopping, learning rate reduction, model checkpointing, or emergency training termination.

### TerminateOnNaNCallback
`TerminateOnNaNCallback` monitors the loss value after each training batch [fastai/callback/tracker.py:16-22](). If the loss evaluates to `NaN` or `Inf`, it immediately raises `CancelFitException` to safely halt training before gradient updates corrupt model weights.
- **Order**: `-9` (runs early in the batch lifecycle) [fastai/callback/tracker.py:18]()
- **Key Method**: `after_batch(self)` [fastai/callback/tracker.py:19]()

### TrackerCallback Base Class
`TrackerCallback` serves as the abstract base class for stateful tracking callbacks [fastai/callback/tracker.py:24-51](). It monitors a specified metric or loss (defaulting to `'valid_loss'`) [fastai/callback/tracker.py:28](), determines whether a new value is optimal using NumPy comparison operators (`np.less` for losses, `np.greater` for metrics) [fastai/callback/tracker.py:29](), and maintains `self.best` and `self.new_best` attributes across epochs [fastai/callback/tracker.py:35-48]().

### Derived Tracker Callbacks
- **`EarlyStoppingCallback`**: Inherits from `TrackerCallback` and tracks a patience counter [fastai/callback/tracker.py:53-76](). If the monitored quantity fails to improve by at least `min_delta` over `patience` consecutive epochs, it triggers early termination [fastai/callback/tracker.py:67-75]().
- **`SaveModelCallback`**: Automatically saves model weights when a new best value is achieved [fastai/callback/tracker.py:78-113](). Supports periodic saving (`every_epoch`), final saving (`at_end`), and optimizer state persistence (`with_opt`) [fastai/callback/tracker.py:86-88]().
- **`ReduceLROnPlateau`**: Reduces the learning rate by a specified `factor` when a monitored metric plateaus for a given `patience` duration [fastai/callback/tracker.py:115-126]().

Sources:
- `fastai/callback/tracker.py` [fastai/callback/tracker.py:1-126]()
- `nbs/17_callback.tracker.ipynb` [nbs/17_callback.tracker.ipynb:1-1299]()

---

## 2. Model Hooks and Hook Callbacks

Hooks allow inspection and modification of intermediate layer activations and gradients during forward and backward passes.

### Hook and Hooks Classes
The `Hook` class registers a forward or backward PyTorch hook on a specific `nn.Module` [fastai/callback/hook.py:16-41](). It automatically detaches, optionally moves tensors to CPU, and applies a custom `hook_func` [fastai/callback/hook.py:18-28](). It also supports context manager protocols (`__enter__`, `__exit__`) [fastai/callback/hook.py:36-37]().

The `Hooks` container manages a list of `Hook` instances across multiple modules simultaneously, aggregating their `.stored` states [fastai/callback/hook.py:50-72]().

### HookCallback
`HookCallback` is an abstract `Callback` subclass that manages registering and removing hooks around training loops or specific batches [fastai/callback/hook.py:110-141](). Utility functions like `model_sizes`, `num_features_model`, and `layer_info` leverage these hook primitives to perform automated shape inference, dimension tracking, and architectural summaries [fastai/callback/hook.py:79-166]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Layer Activation Inspection"] --> B["Forward Hook Registration"]
        B --> C["Automatic Tensor Detaching & CPU Transfer"]
    end

    subgraph "Code Entity Space"
        D["fastai/callback/hook.py::Hook"] --> E["torch.nn.Module.register_forward_hook"]
        E --> F["fastai/callback/hook.py::Hook.hook_fn"]
        F --> G["fastai/callback/hook.py::Hooks"]
    end

    A ==> D
    B ==> E
    C ==> F
```

Sources:
- `fastai/callback/hook.py` [fastai/callback/hook.py:1-167]()
- `nbs/15_callback.hook.ipynb` [nbs/15_callback.hook.ipynb:1-285]()

---

## 3. Data Augmentation Callbacks (MixUp and CutMix)

Mixup and its variants regularize neural networks by training on convex combinations of pairs of examples and their targets.

### MixHandler Base Class
`MixHandler` provides shared logic for training loops using mix-style data augmentation [fastai/callback/mixup.py:23-54](). It intercepts training events to dynamically adapt loss functions (`self.lf`) when target tensors require label smoothing or linear interpolation (`stack_y`) [fastai/callback/mixup.py:31-54]().

### MixUp
`MixUp` samples blending weights ($\lambda$) from a symmetric Beta distribution (`Beta(alpha, alpha)`) [fastai/callback/mixup.py:56-76](). It shuffles a training batch, computes linear interpolations (`torch.lerp`) between inputs (`xb`, `xb1`) and targets (`yb`, `yb1`), and ensures at least 50% representation of the primary image by taking $\max(\lambda, 1-\lambda)$ [fastai/callback/mixup.py:65-75]().

### CutMix
`CutMix` replaces a randomly selected bounding box region of an input image with a patch cropped from another training example in the shuffled batch [fastai/callback/mixup.py:78-114](). The target interpolation weight ($\lambda$) is dynamically adjusted based on the exact area ratio of the cut bounding box [fastai/callback/mixup.py:93]().

Sources:
- `fastai/callback/mixup.py` [fastai/callback/mixup.py:1-114]()
- `nbs/19_callback.mixup.ipynb` [nbs/19_callback.mixup.ipynb:1-620]()

---

## 4. Data Utility Callbacks

Data callbacks assist in introspection and customized dataloading behaviors during training.

### CollectDataCallback
`CollectDataCallback` is a lightweight testing callback that accumulates every training batch, prediction, and computed loss tensor into an `L` list (`self.data`) after each batch execution [fastai/callback/data.py:14-19]().

### WeightedDL and PartialDL
- **`WeightedDL`**: A custom `TfmdDL` dataloader subclass that samples training indices according to provided weights (`wgts`) using multinomial probability sampling (`np.random.choice`) [fastai/callback/data.py:21-33]().
- **`PartialDL`**: Subsamples a random subset (`partial_n`) of the dataset at each epoch to accelerate exploratory training iterations [fastai/callback/data.py:53-67]().

Sources:
- `fastai/callback/data.py` [fastai/callback/data.py:1-74]()
- `nbs/14a_callback.data.ipynb` [nbs/14a_callback.data.ipynb:1-329]()

---

## 5. The Interpretation API

The Interpretation API provides structured tools for evaluating trained models, identifying failure modes, and visualizing classification results.

### Interpretation Base Class
The `Interpretation` base class binds a trained `Learner`, a target `DataLoader`, precomputed evaluation losses (`losses`), and an optional activation function (`act`) [fastai/interpret.py:26-34]().
- **`__getitem__(self, idxs)`**: Re-runs inference on specific item indices using temporary test dataloaders to fetch inputs, predictions, targets, and decoded outputs [fastai/interpret.py:36-44]().
- **`top_losses(self, k, largest)`**: Identifies the $k$ highest (or lowest) loss indices to highlight model errors [fastai/interpret.py:54-62]().
- **`plot_top_losses(self, k)`**: Visually renders the top prediction errors using fastai's type-dispatched plotting architecture [fastai/interpret.py:69-84]().

### ClassificationInterpretation
`ClassificationInterpretation` extends `Interpretation` with computer vision and tabular classification diagnostic tools [fastai/interpret.py:101-156]().
- **`confusion_matrix(self)`**: Computes and returns a multi-class confusion matrix as a NumPy array [fastai/interpret.py:114-121]().
- **`plot_confusion_matrix(self, normalize, cmap)`**: Plots a formatted matplotlib confusion matrix with optional percentage normalization and text annotations [fastai/interpret.py:123-156]().

```mermaid
graph TD
    subgraph "Interpretation Workflow Space"
        H["Learner Object"] --> I["Interpretation.from_learner"]
        I --> J["Compute Model Predictions & Losses"]
        J --> K["Interpretation.top_losses"]
        K --> L["ClassificationInterpretation.confusion_matrix"]
    end

    subgraph "Code Entity Space"
        M["fastai.learner.Learner"] --> N["fastai.interpret.Interpretation.from_learner"]
        N --> O["fastai.learner.Learner.get_preds"]
        O --> P["fastai.interpret.Interpretation.top_losses"]
        P --> Q["fastai.interpret.ClassificationInterpretation.confusion_matrix"]
    end

    H ==> M
    I ==> N
    J ==> O
    K ==> P
    L ==> Q
```

Sources:
- `fastai/interpret.py` [fastai/interpret.py:1-175]()
- `nbs/20_interpret.ipynb` [nbs/20_interpret.ipynb:1-1007]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/data/block.py](fastai/data/block.py)
- [fastai/data/core.py](fastai/data/core.py)
- [fastai/data/load.py](fastai/data/load.py)
- [fastai/data/transforms.py](fastai/data/transforms.py)
- [nbs/02_data.load.ipynb](nbs/02_data.load.ipynb)
- [nbs/03_data.core.ipynb](nbs/03_data.core.ipynb)
- [nbs/05_data.transforms.ipynb](nbs/05_data.transforms.ipynb)
- [nbs/06_data.block.ipynb](nbs/06_data.block.ipynb)

</details>



The fastai Data Processing Pipeline is a flexible system for loading, transforming, and batching data for machine learning models. It handles diverse data types while maintaining a consistent interface, enabling users to efficiently prepare data for training and inference. This page explains how data flows through the pipeline and the key components that make this possible.

For information about domain-specific data modules (vision, text, tabular), see related sections under [Domain-Specific Modules](#3).

## Pipeline Architecture Overview

The data processing pipeline in fastai follows a systematic flow from raw data to model-ready batches:

```mermaid
flowchart TD
    title["Pipeline Data Flow Architecture"]
    raw_data["Raw Data"] --> source_funcs["Source Functions<br>(get_files, from_folder, etc.)"]
    source_funcs --> items["Items Collection"]
    
    items --> split["Splitters<br>(RandomSplitter, GrandparentSplitter, etc.)"]
    split --> train_items["Training Items"]
    split --> valid_items["Validation Items"]
    
    subgraph "Data Transformation Pipeline"
        train_items --> item_tfms["Item Transforms<br>(Resize, Flip, etc.)"]
        item_tfms --> batch_tfms["Batch Transforms<br>(Normalize, Augment, etc.)"]
        batch_tfms --> train_dl["Training DataLoader"]
        
        valid_items --> valid_item_tfms["Item Transforms<br>(Resize only)"]
        valid_item_tfms --> valid_batch_tfms["Batch Transforms<br>(Normalize only)"]
        valid_batch_tfms --> valid_dl["Validation DataLoader"]
    end
    
    train_dl --> data_loaders["DataLoaders"]
    valid_dl --> data_loaders
    
    subgraph "High-Level APIs"
        DataBlock["DataBlock API"]
        domain_dls["Domain DataLoaders<br>(ImageDataLoaders, TextDataLoaders)"]
    end
    
    DataBlock --> data_loaders
    domain_dls --> data_loaders
    
    data_loaders --> learner["Learner"]
```

Sources: [nbs/03_data.core.ipynb](), [nbs/05_data.transforms.ipynb]()

## Key Components

The pipeline is built on core classes that work together to process data and feed it into models:

```mermaid
classDiagram
    class DataLoader {
        +dataset
        +bs
        +shuffle
        +one_batch()
    }
    
    class TfmdDL {
        +dataset
        +bs
        +after_item
        +before_batch
        +after_batch
        +decode()
        +show_batch()
    }
    
    class DataLoaders {
        +train
        +valid
        +train_ds
        +valid_ds
        +device
        +from_dsets()
    }
    
    class FilteredBase {
        +dataloaders()
        +splits
        +subset()
    }
    
    class TfmdLists {
        +items
        +tfms
        +splits
        +setup()
        +decode()
        +show()
    }
    
    class Datasets {
        +tls
        +n_inp
        +splits
        +decode()
        +show()
    }
    
    DataLoader <|-- TfmdDL : extends
    FilteredBase <|-- TfmdLists : inherits
    FilteredBase <|-- Datasets : inherits
    TfmdLists ..> DataLoaders : creates
    Datasets ..> DataLoaders : creates
    TfmdDL ..> DataLoaders : wrapped by
```

Sources: [fastai/data/core.py:64-182](), [fastai/data/core.py:196-292]()

### TfmdDL (Transformed DataLoader)

The `TfmdDL` class (`[fastai/data/core.py:65]`) extends PyTorch's `DataLoader` with transformation capabilities. It forms the foundation of the data pipeline by handling data loading and applying transforms at specific points: `after_item`, `before_batch`, and `after_batch`.

Sources: [fastai/data/core.py:64-182]()

### DataLoaders

The `DataLoaders` class wraps multiple DataLoaders (typically train and validation) and provides a unified interface for device management, batch retrieval, and accessing underlying datasets.

Sources: [fastai/data/core.py:196-292]()

### TfmdLists and Datasets

`TfmdLists` (`[fastai/data/core.py:340]`) combines a list of items with a transformation pipeline, handling dataset splits and decoding. `Datasets` (`[fastai/data/core.py:437]`) manages multiple `TfmdLists` simultaneously to pair inputs with targets.

Sources: [fastai/data/core.py:340-497]()

## Transformation System and DataBlock API

Transformations are applied at different stages of the pipeline, separating item-level operations (such as opening images or tokenizing text) from batch-level operations (such as normalization and GPU transfer). 

The DataBlock API (`[fastai/data/block.py:79]`) provides a high-level container to declaratively build `Datasets` and `DataLoaders` by specifying blocks, getters, splitters, and transforms.

Sources: [nbs/03_data.core.ipynb](), [nbs/06_data.block.ipynb:79-149]()

## External Datasets and Downloads

Managing external datasets, downloading archives, and verifying checksums are handled by fastai's dataset utilities and URL registry. 

For complete details on URL definitions, `untar_data`, download verification checks, and dataset management helpers, see [External Datasets and Downloads](#2.2.1).

Sources: [nbs/05_data.transforms.ipynb:160-162]()

## Visualizing and Debugging the Pipeline

fastai provides utilities such as `show_batch` (`[fastai/data/core.py:17]`) and `show_results` (`[fastai/data/core.py:41]`) to inspect decoded samples, verify data loading correctness, and display model predictions against targets.

Sources: [fastai/data/core.py:15-55]()

---

# Page: External Datasets and Downloads

# External Datasets and Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [download_checks.py](download_checks.py)
- [fastai/data/download_checks.py](fastai/data/download_checks.py)
- [fastai/data/external.py](fastai/data/external.py)
- [nbs/04_data.external.ipynb](nbs/04_data.external.ipynb)

</details>



## Purpose and Scope
This page documents the external dataset and model download infrastructure in fastai (`fastai.data.external`), which provides standardized URL constants, local configuration path resolution, automatic downloading, extraction routines via `fastdownload`, and integrity checking utilities [nbs/04_data.external.ipynb:54-56](), [fastai/data/external.py:1-3]().

---

## Configuration and Path Management
The fastai library manages local storage directories for datasets, archives, temporary storage, and pretrained models through a centralized configuration helper [fastai/data/external.py:17-21]().

- `fastai_cfg()`: An `lru_cache`-decorated function that returns a `Config` instance [fastai/data/external.py:17-21](). It checks the `FASTAI_HOME` environment variable (defaulting to `~/.fastai`) and initializes subdirectories for `data`, `archive`, `storage` (tmp), and `model` [fastai/data/external.py:20-21]().
- `fastai_path(folder: str)`: Resolves a given folder name against the root configuration path obtained via `fastai_cfg()` [fastai/data/external.py:24-26]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    env["os.getenv('FASTAI_HOME')"] -->|Fallback to ~/.fastai| cfg["fastai_cfg()"]
    cfg -->|Config(root, 'config.ini')| sub["Subdirectories: data, archive, tmp, models"]
    sub -->|fastai_path(folder)| path["Path Object Resolved"]
```
*Figure 1: Configuration Resolution Flow from Environment Variables to Path Objects.*

Sources: `fastai/data/external.py:17-26]()`

---

## The `URLs` Registry Class
The `URLs` class acts as a global repository of dataset endpoints and pretrained model weights [fastai/data/external.py:29-117](). It defines base storage endpoints on S3, Google Cloud, and local environments, exposing category-specific constant strings [fastai/data/external.py:31-42]().

### Categories of URLs
- **Main & Sample Datasets**: `ADULT_SAMPLE`, `CIFAR`, `IMDB`, `IMAGENETTE`, `IMAGEWOOF`, `MNIST_SAMPLE`, etc. [fastai/data/external.py:45-68]()
- **Kaggle Competitions**: `DOGS` (Dogs vs Cats) [fastai/data/external.py:70-71]()
- **Image Classification**: `CALTECH_101`, `CARS`, `CIFAR_100`, `CUB_200_2011`, `FLOWERS`, `FOOD`, `MNIST`, `PETS` [fastai/data/external.py:73-81]()
- **NLP Datasets**: `AG_NEWS`, `AMAZON_REVIEWS`, `DBPEDIA`, `WIKITEXT`, `IMDB`, etc. [fastai/data/external.py:83-94]()
- **Image Localization & Audio**: `CAMVID`, `BIWI_HEAD_POSE`, `PASCAL_2007`, `MACAQUES` [fastai/data/external.py:96-106]()
- **Medical Imaging**: `SIIM_SMALL`, `TCGA_SMALL` [fastai/data/external.py:108-111]()
- **Pretrained Models**: `OPENAI_TRANSFORMER`, `WT103_FWD`, `WT103_BWD` [fastai/data/external.py:113-116]()

The `URLs.path()` class method determines the local destination path for a given URL based on its content type (`c_key`) [fastai/data/external.py:118-126]().

Sources: `fastai/data/external.py:29-126]()`

---

## Download and Extraction (`untar_data`)
The primary entry point for acquiring datasets and model weights is `untar_data` [fastai/data/external.py:129-145](). It wraps `FastDownload.get` to handle downloading, caching, archive verification, and extraction [fastai/data/external.py:137-145]().

### Parameters of `untar_data`
- `url`: The target dataset or model URL string [fastai/data/external.py:130]().
- `archive`: Optional override path for storing compressed archives [fastai/data/external.py:131]().
- `data`: Optional override path for extracting data [fastai/data/external.py:132]().
- `c_key`: The target `Config` key where files are extracted (default: `'data'`) [fastai/data/external.py:133]().
- `force_download`: Boolean flag to force re-downloading even if a local copy exists (default: `False`) [fastai/data/external.py:134]().
- `base`: Base directory configuration for `FastDownload` [fastai/data/external.py:135]().

```mermaid
graph TD
    subnlp["Natural Language Space: User Request"]
    code["untar_data(URLs.PETS)"] -->|Calls| fdown["FastDownload.get(url)"]
    fdown -->|Checks| cache["Local Archive Cache"]
    cache -->|Miss| net["Download from S3 / Cloud"]
    cache -->|Hit| verify["Validate Size & Checksum"]
    net --> verify
    verify -->|Extracts| dest["Extract to Config data Path"]
    dest -->|Returns| ret["Path to Extracted Files"]
```
*Figure 2: Execution Data Flow from User Request to Extracted Dataset Path.*

Sources: `fastai/data/external.py:129-145]()`

---

## Download Validation and Integrity Checks
Integrity validation files such as `fastai/data/download_checks.py` maintain expected file sizes and MD5 checksums for remote archives [fastai/data/download_checks.py:1-84](). During download operations, `FastDownload` utilizes these records to verify payload completeness and prevent corruption [fastai/data/external.py:129-145](), [fastai/data/download_checks.py:1-84]().

Sources: `fastai/data/download_checks.py:1-84]()`

---

## Notebook Utilities
The module includes helper utilities for scanning and prefetching datasets referenced within Jupyter notebooks:

- `nb_urls(cells)`: Inspects code cells to extract dataset constant names matching `URLs.[A-Z_0-9]+` via regular expressions [fastai/data/external.py:148-154]().
- `prefetch_data(cells)`: Iterates over datasets identified in notebook cells and triggers pre-fetching [fastai/data/external.py:157-167]().

Sources: `fastai/data/external.py:148-168]()`

---

# Page: Metrics and Loss Functions

# Metrics and Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/rnn.py](fastai/callback/rnn.py)
- [fastai/imports.py](fastai/imports.py)
- [fastai/losses.py](fastai/losses.py)
- [fastai/metrics.py](fastai/metrics.py)
- [nbs/01a_losses.ipynb](nbs/01a_losses.ipynb)
- [nbs/13b_metrics.ipynb](nbs/13b_metrics.ipynb)

</details>



This document describes the metrics and loss functions available in fastai for evaluating and training deep learning models. Metrics measure model performance, while loss functions guide the optimization process during training. For information on the training and validation process, see [Learner and Callbacks](#2.1).

## Core Metrics System Architecture

The metrics system in fastai is built around the `AccumMetric` class (`[fastai/metrics.py:31-80]()`), which accumulates predictions and targets across batches to compute metrics at the end of each epoch. It integrates seamlessly with scikit-learn metrics via `skm_to_fastai` (`[fastai/metrics.py:83-90]()`) and supports custom evaluation pipelines.

Title: "Metrics System Architecture and Flow"
```mermaid
flowchart TD
    subgraph "Core Components"
        AccumMetric["AccumMetric"] --> Metric["Metric base class"]
        skm_to_fastai["skm_to_fastai"] --> AccumMetric
        optim_metric["optim_metric"] --> AccumMetric
    end
    
    subgraph "Metric Categories"
        Metric --> Classification["Classification Metrics (accuracy, F1Score)"]
        Metric --> Regression["Regression Metrics (mse, mae, R2Score)"]
        Metric --> Segmentation["Segmentation Metrics (Dice, JaccardCoeff)"]
        Metric --> NLP["NLP Metrics (Perplexity, CorpusBLEUMetric)"]
    end
    
    subgraph "Training Integration"
        Learner["Learner"] --> Recorder["Recorder"]
        Recorder --> AccumMetric
        AccumMetric --> ValueProperty["value property"]
    end
```

Sources: [fastai/metrics.py:31-90](), [nbs/13b_metrics.ipynb:108-160]()

### AccumMetric Class

The `AccumMetric` class (`[fastai/metrics.py:31-80]`) is the foundation of most metrics in fastai:

Title: "AccumMetric Class Structure"
```mermaid
classDiagram
    class AccumMetric {
        +func: callable
        +dim_argmax: int
        +activation: ActivationType
        +thresh: float
        +flatten: bool
        +name: str
        +reset()
        +accumulate(learn)
        +accum_values(preds, targs)
        +__call__(preds, targs)
        +value: property
    }
    
    class ActivationType {
        <<enum>>
        No
        Sigmoid
        Softmax
        BinarySoftmax
    }
    
    AccumMetric --> ActivationType
```

The key aspects of `AccumMetric`:
- Stores predictions and targets on CPU and applies `func` at the end of validation.
- Supports different activation types (`ActivationType` enum: `No`, `Sigmoid`, `Softmax`, `BinarySoftmax`) (`[fastai/metrics.py:27-28]()`).
- Can apply transformations like argmax and thresholding to predictions via `dim_argmax` and `thresh` (`[fastai/metrics.py:33-52]()`).
- Flattens tensors appropriately for metric computation via `flatten_check` (`[fastai/metrics.py:58]()`).

Sources: [fastai/metrics.py:27-80](), [nbs/13b_metrics.ipynb:96-158]()

### Scikit-learn Integration

Fastai provides seamless integration with scikit-learn metrics via the `skm_to_fastai` function (`[fastai/metrics.py:83-90]()`):

```python
def skm_to_fastai(func, is_class=True, thresh=None, axis=-1, activation=None, **kwargs):
    "Convert `func` from sklearn.metrics to a fastai metric"
    dim_argmax = axis if is_class and thresh is None else None
    if activation is None:
        activation = ActivationType.Sigmoid if (is_class and thresh is not None) else ActivationType.No
    return AccumMetric(func, dim_argmax=dim_argmax, activation=activation, thresh=thresh,
                       to_np=True, invert_arg=True, **kwargs)
```

Sources: [fastai/metrics.py:83-90](), [nbs/13b_metrics.ipynb:2042]()

## Classification Metrics

Fastai provides metrics for both single-label and multi-label classification problems.

### Single-label Classification Metrics

Single-label classification metrics work with outputs where each example belongs to exactly one class:

| Metric | Description | Source |
|--------|-------------|--------|
| `accuracy` | Percentage of correct predictions | [fastai/metrics.py:107-110]() |
| `error_rate` | 1 - accuracy | [fastai/metrics.py:113-115]() |
| `top_k_accuracy` | Whether true class is in top k predictions | [fastai/metrics.py:118-122]() |
| `F1Score` | Harmonic mean of precision and recall via scikit-learn | [fastai/metrics.py:143-145]() |
| `Precision` | True positives / (True positives + False positives) | [fastai/metrics.py:143-145]() |
| `Recall` | True positives / (True positives + False negatives) | [fastai/metrics.py:143-145]() |
| `RocAuc` | Area under ROC curve | [fastai/metrics.py:143-145]() |
| `RocAucBinary` | ROC AUC for binary classification | [fastai/metrics.py:143-145]() |
| `MatthewsCorrCoef` | Correlation coefficient between predicted and actual classes | [fastai/metrics.py:143-145]() |

Sources: [fastai/metrics.py:107-199](), [nbs/13b_metrics.ipynb:106-200]()

### Multi-label Classification Metrics

Multi-label metrics are for problems where each example can belong to multiple classes simultaneously:

| Metric | Description | Parameters |
|--------|-------------|------------|
| `accuracy_multi` | Accuracy for multi-label problems | thresh=0.5, sigmoid=True |
| `F1ScoreMulti` | F1 score for multi-label problems | thresh=0.5, sigmoid=True, average='macro' |
| `PrecisionMulti` | Precision for multi-label problems | thresh=0.5, sigmoid=True, average='macro' |
| `RecallMulti` | Recall for multi-label problems | thresh=0.5, sigmoid=True, average='macro' |
| `RocAucMulti` | ROC AUC for multi-label problems | sigmoid=True, average='macro' |

All multi-label metrics include `thresh` and `sigmoid` parameters:
- `thresh`: Threshold for converting probabilities to binary predictions (default: 0.5)
- `sigmoid`: Whether to apply sigmoid activation to model outputs (default: True)

Sources: [fastai/metrics.py:202-275](), [nbs/13b_metrics.ipynb:747-997]()

## Regression Metrics

Regression metrics measure the performance of models that predict continuous values:

| Metric | Description | Source |
|--------|-------------|--------|
| `mse` | Mean Squared Error | [fastai/metrics.py:278-285]() |
| `rmse` | Root Mean Squared Error | [fastai/metrics.py:278-285]() |
| `mae` | Mean Absolute Error | [fastai/metrics.py:278-285]() |
| `msle` | Mean Squared Logarithmic Error | [fastai/metrics.py:278-285]() |
| `exp_rmspe` | Root Mean Square Percentage Error on exponential | [fastai/metrics.py:278-285]() |
| `R2Score` | Coefficient of determination | [fastai/metrics.py:278-329]() |
| `ExplainedVariance` | Explained variance regression score | [fastai/metrics.py:278-329]() |
| `PearsonCorrCoef` | Pearson correlation coefficient | [fastai/metrics.py:278-329]() |
| `SpearmanCorrCoef` | Spearman rank correlation | [fastai/metrics.py:278-329]() |

Sources: [fastai/metrics.py:278-329](), [nbs/13b_metrics.ipynb:978-1111]()

## Special Purpose Metrics

### Segmentation Metrics

For image segmentation tasks:

| Metric | Description | Source |
|--------|-------------|--------|
| `foreground_acc` | Accuracy ignoring background class | [fastai/metrics.py:332-350]() |
| `Dice` | Dice coefficient for binary segmentation | [fastai/metrics.py:352-370]() |
| `DiceMulti` | Averaged Dice score across multiple classes | [fastai/metrics.py:352-370]() |
| `JaccardCoeff` | Jaccard coefficient (IoU) for binary segmentation | [fastai/metrics.py:372-392]() |
| `JaccardCoeffMulti` | Mean IoU across multiple classes | [fastai/metrics.py:372-392]() |

Sources: [fastai/metrics.py:332-392](), [nbs/13b_metrics.ipynb:1121-1386]()

### NLP Metrics

For natural language processing tasks:

| Metric | Description | Source |
|--------|-------------|--------|
| `CorpusBLEUMetric` | BLEU score for machine translation evaluation | [fastai/metrics.py:395-430]() |
| `Perplexity` | Exponential of the cross-entropy loss, for language models | [fastai/metrics.py:432-454]() |

Sources: [fastai/metrics.py:395-454](), [nbs/13b_metrics.ipynb:1241-1453]()

## Loss Functions

Fastai extends PyTorch's loss functions through `BaseLoss` (`[fastai/losses.py:18-63]()`), which provides automatic tensor flattening, axis transposition, float conversion, and hooks for decodes and activations.

Title: "Loss Functions and BaseLoss Architecture"
```mermaid
flowchart TB
    subgraph "Loss Hierarchy"
        nnModule["nn.Module / PyTorch Loss"] --> BaseLoss["BaseLoss (FlattenedLoss)"]
        BaseLoss --> CrossEntropyLossFlat["CrossEntropyLossFlat"]
        BaseLoss --> BCEWithLogitsLossFlat["BCEWithLogitsLossFlat"]
        BaseLoss --> FocalLossFlat["FocalLossFlat"]
    end
    
    subgraph "Learner Integration"
        Learner["Learner"] --> loss_func["loss_func attribute"]
        loss_func --> CrossEntropyLossFlat
        loss_func --> BCEWithLogitsLossFlat
    end
```

Sources: [fastai/losses.py:18-63](), [nbs/01a_losses.ipynb:68-157]()

### Classification Loss Functions
- `CrossEntropyLossFlat`: Same as `nn.CrossEntropyLoss`, but flattens input and target tensors (`[fastai/losses.py:65-83]()`). Provides `activation` (softmax) and `decodes` (argmax).
- `BCEWithLogitsLossFlat`: Same as `nn.BCEWithLogitsLoss`, but flattens input and target, converts targets to float, and supports thresholding (`[fastai/losses.py:133-157]()`).
- `FocalLossFlat`: Focal loss implementation for handling class imbalance, wrapping `FocalLoss` (`[fastai/losses.py:86-131]()`).

### Regression Loss Functions
- `MSELossFlat`: Flattened mean squared error loss.
- `L1LossFlat`: Flattened L1 loss.

Sources: [fastai/losses.py:18-162](), [nbs/01a_losses.ipynb:68-160]()

## Custom Metrics

### LossMetric and LossMetrics

Fastai provides `LossMetric` and `LossMetrics` for creating metrics directly from loss function attributes (`[fastai/metrics.py:457-473]()`):

```python
class LossMetric(AvgMetric):
    "Create a metric from `loss_func.attr` named `nm`"
    def __init__(self, attr, nm=None): store_attr('attr,nm')
    def accumulate(self, learn):
        bs = find_bs(learn.yb)
        self.total += learn.to_detach(getattr(learn.loss_func, self.attr, 0))*bs
        self.count += bs
```

```python
def LossMetrics(attrs, nms=None):
    "List of `LossMetric` for each of `attrs` and `nms`"
    if isinstance(attrs, str): attrs = attrs.split(',')
    nms = attrs if nms is None else nms.split(',') if isinstance(nms, str) else nms
    return [LossMetric(a, n) for a,n in zip(attrs,nms)]
```

Sources: [fastai/metrics.py:457-473](), [nbs/13b_metrics.ipynb:1456-1473]()

### Creating Custom Metrics

Custom metrics can be created by subclassing `Metric` or wrapping a function with `AccumMetric` (`[fastai/metrics.py:31-80]()`).

Sources: [fastai/metrics.py:31-80](), [nbs/13b_metrics.ipynb:98-148]()

## Integration with Training

Metrics are evaluated automatically inside the `Learner` training loop via the `Recorder` callback (`[fastai/metrics.py:31-80]()`, `[fastai/learner.py]()`).

Title: "Training Loop Metric Evaluation Sequence"
```mermaid
sequenceDiagram
    participant Learner as Learner
    participant Recorder as Recorder
    participant AccumMetric as AccumMetric
    
    Learner->>Learner: fit(epochs)
    loop Each Epoch
        Learner->>Learner: one_epoch(train=False)
        loop Each Batch
            Learner->>AccumMetric: accumulate(learn)
        end
        Learner->>Recorder: after_epoch()
        Recorder->>AccumMetric: value property
        AccumMetric-->>Recorder: Computed metric value
        Recorder->>Recorder: Log metrics
    end
```

Sources: [fastai/metrics.py:31-80](), [nbs/13b_metrics.ipynb:98-148]()

---

# Page: PyTorch Extensions

# PyTorch Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/_pytorch_doc.py](fastai/_pytorch_doc.py)
- [fastai/layers.py](fastai/layers.py)
- [fastai/torch_basics.py](fastai/torch_basics.py)
- [fastai/torch_core.py](fastai/torch_core.py)
- [fastai/torch_imports.py](fastai/torch_imports.py)
- [nbs/00_torch_core.ipynb](nbs/00_torch_core.ipynb)
- [nbs/01_layers.ipynb](nbs/01_layers.ipynb)
- [nbs/99_pytorch_doc.ipynb](nbs/99_pytorch_doc.ipynb)

</details>



## Purpose and Scope

The PyTorch Extensions module in fastai extends PyTorch's base functionality by providing custom tensor subclasses, convenience layers, and foundational utility functions for torch operations. These extensions are implemented primarily in `fastai/torch_core.py` and `fastai/layers.py`. They establish a robust foundation for the rest of the library, including data pipelines, learners, and domain-specific modules.

For information about data processing built on top of these extensions, see [Data Processing Pipeline](#2.2), and for the Learner system, see [Learner and Callbacks](#2.1).

Sources: [fastai/torch_core.py:1-3](), [fastai/layers.py:1-3]()

---

## Custom Tensor Types Hierarchy

Fastai extends PyTorch's native tensor system using custom tensor subclasses (`TensorBase`) that preserve metadata across operations and implement domain-specific visualization behavior.

### The Tensor Type System

```mermaid
classDiagram
    class "Tensor" {
        Base PyTorch tensor
    }
    class "TensorBase" {
        __new__(cls, x, **kwargs)
        _before_cast(cls, x)
        __torch_function__(cls, func, types, args, kwargs)
        set_meta(self, x, as_copy)
    }
    class "TensorImageBase" {
        _show_args
        show(self, ctx, **kwargs)
    }
    class "TensorImage" {
        Image tensor representation
    }
    class "TensorImageBW" {
        Black and white image tensor
        _show_args: cmap='Greys'
    }
    class "TensorMask" {
        Image mask tensor
        _show_args
    }
    class "TensorCategory" {
        Category representation
    }
    class "TensorMultiCategory" {
        Multi-category representation
    }
    
    "Tensor" <|-- "TensorBase"
    "TensorBase" <|-- "TensorImageBase"
    "TensorBase" <|-- "TensorCategory"
    "TensorBase" <|-- "TensorFlowField"
    "TensorImageBase" <|-- "TensorImage"
    "TensorImage" <|-- "TensorImageBW"
    "TensorImageBase" <|-- "TensorMask"
```

The base class `TensorBase` overrides PyTorch's `__torch_function__` dispatch mechanism to retain custom class types and internal metadata attributes through tensor transformations and slicing operations.

Sources: [fastai/torch_core.py:10-14](), [fastai/torch_core.py:354-467]()

### Array Base Classes

Mirroring the tensor structure, fastai implements specialized NumPy array classes to unify image visualization and casting behaviors prior to tensor conversion:

```mermaid
classDiagram
    class "ndarray" {
        Base NumPy array
    }
    class "ArrayBase" {
        _before_cast(cls, x)
    }
    class "ArrayImageBase" {
        _show_args
        show(self, ctx, **kwargs)
    }
    class "ArrayImage" {
        Image array representation
    }
    class "ArrayImageBW" {
        Black and white image array
        _show_args: cmap='Greys'
    }
    class "ArrayMask" {
        Image mask array
        _show_args
    }
    
    "ndarray" <|-- "ArrayBase"
    "ArrayBase" <|-- "ArrayImageBase"
    "ArrayImageBase" <|-- "ArrayImage"
    "ArrayImage" <|-- "ArrayImageBW"
    "ArrayImageBase" <|-- "ArrayMask"
```

Sources: [fastai/torch_core.py:8-12](), [fastai/torch_core.py:101-127]()

---

## Tensor Creation and Conversion

### The Enhanced `tensor` Function

The `tensor` wrapper handles multiple input types seamlessly (lists, tuples, numpy arrays, pandas objects) and normalizes dtypes across different platforms:

```mermaid
flowchart TD
    input["tensor(x, *rest, **kwargs)"] --> check{"Type Check"}
    check -->|"Tensor"| return_tensor["Return as is"]
    check -->|"tuple/list/Number"| torch_tensor["torch.as_tensor()"]
    check -->|"ndarray"| array2tensor["_array2tensor()"]
    
    array2tensor --> handle_dtypes["Handle uint16 / Windows int dtypes"]
    torch_tensor --> float_check["Cast / Pin Memory / requires_grad"]
    handle_dtypes --> float_check
```

Sources: [fastai/torch_core.py:134-158]()

### Tensor Conversion Helpers

Fastai provides nested structure traversal utilities to cast or move tensors across devices:
- `to_device(b, device)` [fastai/torch_core.py]()
- `to_cpu(b)` [fastai/torch_core.py]()
- `to_np(x)` [fastai/torch_core.py]()
- `to_half(b)` / `to_float(b)` [fastai/torch_core.py]()
- `to_detach(b)` [fastai/torch_core.py]()

Sources: [fastai/torch_core.py:239-309]()

---

## Device and Random State Management

- `setup_cuda(benchmark)`: Configures the default CUDA device based on environment variables (e.g., `DEFAULT_GPU`) and sets `cudnn.benchmark`.
- `set_seed(s, reproducible)`: Sets random seeds across `random`, `torch`, and `numpy`.
- `no_random`: Context manager disabling random state mutations temporarily.

Sources: [fastai/torch_core.py:34-40](), [fastai/torch_core.py:161-203]()

---

## Custom Layers and Modules

The `fastai/layers.py` module defines custom `nn.Module` subclasses and utility decorators.

### The `@module` Decorator and Basic Layers

The `@module` decorator simplifies building custom `nn.Module` classes by automatically handling `__init__` argument assignments from decorated functions:

```python
@module('func')
def Lambda(self, x):
    "An easy way to create a pytorch layer for a simple `func`"
    return self.func(x)
```

Other utility layers include:
- `Identity`: Passes input unchanged [fastai/layers.py:50-53]()
- `Flatten`: Flattens multidimensional tensors to rank-2 or rank-1 [fastai/layers.py:72-76]()
- `View` / `ResizeBatch`: Reshapes tensors within a sequential container [fastai/layers.py:84-94]()
- `AdaptiveConcatPool1d` / `AdaptiveConcatPool2d`: Concatenates average and max pooling outputs [fastai/layers.py:114-130]()

Sources: [fastai/layers.py:26-130]()

### Normalization and Activation Layers

- `BatchNorm`: Configurable batch normalization layers supporting arbitrary dimensions (`ndim`) and initialization types (`NormType`) [fastai/layers.py:90-161]().
- `Mish` / `Swish`: Custom activation implementations and JIT-optimized variants [fastai/layers.py:8-16]().

Sources: [fastai/layers.py:8-17](), [fastai/layers.py:144-167]()

---

## Sources

- [fastai/torch_core.py]()
- [fastai/layers.py]()
- [fastai/torch_imports.py]()

---

# Page: Domain-Specific Modules

# Domain-Specific Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/tabular/core.py](fastai/tabular/core.py)
- [fastai/text/data.py](fastai/text/data.py)
- [fastai/vision/data.py](fastai/vision/data.py)
- [nbs/08_vision.data.ipynb](nbs/08_vision.data.ipynb)
- [nbs/31_text.data.ipynb](nbs/31_text.data.ipynb)
- [nbs/40_tabular.core.ipynb](nbs/40_tabular.core.ipynb)

</details>



This page provides a high-level overview of fastai's specialized domain modules, which extend the library's core architecture [1.1]() to support specific data modalities including computer vision, natural language processing, tabular data, collaborative filtering, and medical imaging. Because this is a parent page, deep technical explanations are delegated to dedicated child pages.

```mermaid
graph TD
    subgraph "Core Systems"
        DataBlock["DataBlock API"]
        Learner["Learner & Training Loop"]
    end

    subgraph "Domain-Specific Modules"
        Vision["3.1 Computer Vision"]
        Text["3.2 Natural Language Processing"]
        Tabular["3.3 Tabular Data"]
        CollabMedical["3.4 Collaborative Filtering & Medical"]
    end

    DataBlock --> Vision
    DataBlock --> Text
    DataBlock --> Tabular
    DataBlock --> CollabMedical

    Learner --> Vision
    Learner --> Text
    Learner --> Tabular
    Learner --> CollabMedical
```
Sources: [fastai/vision/data.py:1-125](), [fastai/text/data.py:1-149](), [fastai/tabular/core.py:1-139]()

---

## 3.1. Computer Vision

The computer vision module supplies specialized classes, transformation blocks, and dataloaders to handle image classification, object detection, segmentation, and keypoint regression tasks [fastai/vision/data.py:82-111](). It integrates tightly with Pillow (`PILImage`, `PILMask`) and PyTorch tensors (`TensorImage`, `TensorBBox`, `TensorPoint`), managing coordinate scaling, padding via `bb_pad`, and empty bounding box cleanup via `clip_remove_empty` [fastai/vision/data.py:45-66, 82-100](). 

For complete documentation on vision data pipelines, augmentations (`aug_transforms`), transfer learning architectures (`xresnet`, `unet`, `timm`), and GAN infrastructure (`GANLearner`), see [Computer Vision](#3.1).

```mermaid
graph LR
    subgraph "Vision Core"
        PIL["PILImage / PILMask"]
        Tensors["TensorImage / TensorBBox"]
    end

    subgraph "Blocks & Dls"
        Blocks["ImageBlock / BBoxBlock"]
        DLs["ImageDataLoaders"]
    end

    PIL --> Blocks
    Tensors --> Blocks
    Blocks --> DLs
```
Sources: [fastai/vision/data.py:82-125]()

---

## 3.2. Natural Language Processing

The natural language processing (NLP) module offers robust tools for text preprocessing, tokenization, numericalization, and language modeling [fastai/text/data.py:1-149](). Raw text is processed through rule-based tokenizers and converted to tensor representations (`TensorText`, `LMTensorText`) via the `Numericalize` transform, which constructs vocabularies aligned with mixed-precision requirements (sizes padded to multiples of 8) [nbs/31_text.data.ipynb:116-200]().

For detailed guides on tokenization rules, `LMDataLoader`, `SortedDL`, AWD-LSTM models, and the ULMFiT transfer learning workflow, see [Natural Language Processing](#3.2).

```mermaid
graph TD
    Text["Raw Text"] --> Tokenizer["TokenizeWithRules"]
    Tokenizer --> Numericalize["Numericalize & Vocab"]
    Numericalize --> TextTensor["TensorText / LMTensorText"]
    TextTensor --> LMDL["LMDataLoader / SortedDL"]
```
Sources: [fastai/text/data.py:30-111](), [nbs/31_text.data.ipynb:116-200]()

---

## 3.3. Tabular Data

The tabular module handles structured data frames, enabling automated feature engineering, categorical embedding configuration, and memory optimization [fastai/tabular/core.py:1-139](). Utilities like `make_date`, `add_datepart`, and `add_elapsed_times` extract rich temporal features, while `cont_cat_split` automatically separates continuous and categorical columns based on cardinality [fastai/tabular/core.py:20-94](). Memory usage is minimized using `df_shrink` and `df_shrink_dtypes` [fastai/tabular/core.py:97-129]().

For full documentation on `TabularPandas`, preprocessing pipelines (`TabularProc`), and tabular neural network architectures, see [Tabular Data](#3.3).

```mermaid
graph TD
    Raw["Pandas DataFrame"] --> Date["add_datepart & add_elapsed_times"]
    Date --> Split["cont_cat_split"]
    Split --> Shrink["df_shrink"]
    Shrink --> TabularObj["TabularPandas Dataset"]
```
Sources: [fastai/tabular/core.py:20-129]()

---

## 3.4. Collaborative Filtering and Medical

The collaborative filtering module implements matrix factorization and embedding dot-product models for recommendation systems. Additionally, the medical imaging and text submodules provide specialized support for handling DICOM files, windowing pixel intensities, and processing clinical text data within fastai's `DataBlock` paradigm.

For detailed workflows on recommendation architectures and DICOM medical data pipelines, see [Collaborative Filtering and Medical](#3.4).

```mermaid
graph LR
    Collab["Collab Filtering Models"] --> DotProd["Embedding Dot Product"]
    Medical["Medical Imaging"] --> DICOM["DICOM Handling & Windowing"]
```
Sources: [fastai/vision/data.py:82-106](), [fastai/tabular/core.py:1-30]()

---

# Page: Computer Vision

# Computer Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/core.py](fastai/vision/core.py)
- [fastai/vision/utils.py](fastai/vision/utils.py)
- [fastai/vision/widgets.py](fastai/vision/widgets.py)
- [nbs/07_vision.core.ipynb](nbs/07_vision.core.ipynb)
- [nbs/09b_vision.utils.ipynb](nbs/09b_vision.utils.ipynb)
- [nbs/09c_vision.widgets.ipynb](nbs/09c_vision.widgets.ipynb)

</details>



## Purpose and Scope

The Computer Vision module in fastai provides a comprehensive set of tools and high-level APIs for building computer vision models with minimal boilerplate code. It covers standard and advanced tasks such as image classification, segmentation, object detection, keypoint regression, and generative adversarial modeling. 

This page serves as a high-level overview of the vision subsystem, connecting data pipelines, augmentation strategies, model architectures, and training utilities. For detailed technical specifications, refer to the child pages:
- [Vision Data Loading](#3.1.1)
- [Image Augmentation](#3.1.2)
- [Vision Models and Transfer Learning](#3.1.3)
- [GANs](#3.1.4)

---

## Overview and Architecture

Fastai's computer vision architecture bridges core PyTorch tensors and PIL images with high-level data block primitives, model learners, and visualization widgets.

```mermaid
graph TD
    subgraph "Computer Vision Architecture"
        visionCore["fastai.vision.core<br>PILBase, PILImage, TensorImage"]
        visionData["fastai.vision.data<br>ImageDataLoaders, Blocks"]
        visionAugment["fastai.vision.augment<br>Affine/Coord Transforms"]
        visionLearner["fastai.vision.learner<br>vision_learner, unet_learner"]
        visionUtils["fastai.vision.utils<br>download_images, verify_image"]
        visionWidgets["fastai.vision.widgets<br>ImageClassifierCleaner"]

        visionCore --> visionData
        visionCore --> visionAugment
        visionData --> visionLearner
        visionAugment --> visionLearner
    end

    subgraph "Core Systems"
        dataCore["fastai.data.core<br>DataLoaders, Datasets"]
        learnerCore["fastai.learner.Learner<br>Training Loop"]
    end

    dataCore --> visionData
    learnerCore --> visionLearner
```

Sources: [fastai/vision/core.py:1-180](), [fastai/vision/utils.py:1-58](), [fastai/vision/widgets.py:62-126]()

---

## Vision Data Loading

Loading and formatting vision data involves opening files via Pillow (`PILImage`, `PILImageBW`, `PILMask`), mapping labels, and constructing `DataLoaders` through factory methods or the `DataBlock` API. 

For complete details on handling basic images, segmentation masks, point coordinates, and bounding boxes (`ImageBlock`, `PointBlock`, `BBoxBlock`), see [Vision Data Loading](#3.1.1).

Sources: [fastai/vision/core.py:114-154]()

---

## Image Augmentation

To prevent overfitting and improve generalization, fastai provides a rich suite of item-level and batch-level transformations. These include geometric operations (flips, rotations, crops, affine warps), lighting adjustments (brightness, contrast, saturation), and advanced regularization techniques like random erasing.

For details on configuring transformation pipelines, coordinate tracking during geometric changes, and `aug_transforms`, see [Image Augmentation](#3.1.2).

Sources: [fastai/vision/core.py:1-180]()

---

## Vision Models and Transfer Learning

Fastai simplifies model creation and transfer learning via `vision_learner` and `unet_learner`. The library supports built-in architectures like ResNets and XResNets, integration with the `timm` library for state-of-the-art backbones, and custom head creation with adaptive pooling and normalization.

For details on layer freezing strategies, discriminative learning rates, and fine-tuning workflows, see [Vision Models and Transfer Learning](#3.1.3).

Sources: [fastai/vision/core.py:1-12]()

---

## GANs

Fastai includes specialized infrastructure for training Generative Adversarial Networks. This includes custom learner and module wrappers designed to alternate between training a critic (discriminator) and a generator, along with specialized loss functions and switchers.

For details on `GANLearner`, `GANModule`, and training schedules, see [GANs](#3.1.4).

Sources: [fastai/vision/core.py:1-12]()

---

## Vision Utilities and Widgets

In addition to core modeling pipelines, fastai provides helper utilities for scraping, downloading, validating, and resizing image datasets (`download_images`, `verify_image`, `resize_images`) [fastai/vision/utils.py:41-120](), as well as interactive `ipywidgets` like `ImageClassifierCleaner` for cleaning datasets during training inspection [fastai/vision/widgets.py:109-126]().

Sources: [fastai/vision/utils.py:41-120](), [fastai/vision/widgets.py:109-126]()

---

# Page: Vision Data Loading

# Vision Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/core.py](fastai/vision/core.py)
- [fastai/vision/data.py](fastai/vision/data.py)
- [nbs/07_vision.core.ipynb](nbs/07_vision.core.ipynb)
- [nbs/08_vision.data.ipynb](nbs/08_vision.data.ipynb)

</details>



This document explains the vision data loading components of the fastai library, focusing on how to load and prepare image data (`ImageBlock`, `PointBlock`, `BBoxBlock`, `MaskBlock`, `BBoxLblBlock`) for computer vision tasks. It covers the specialized blocks for vision data, data loading factory methods (`ImageDataLoaders`, `SegmentationDataLoaders`), and utility functions (`clip_remove_empty`, `bb_pad`, `get_grid`) that simplify working with image datasets.

For information about image augmentation techniques, see [Image Augmentation](#3.1.2). For details on vision models and transfer learning, see [Vision Models and Transfer Learning](#3.1.3).

Sources: [fastai/vision/data.py:1-221](), [fastai/vision/core.py:1-310]()

## Overview of Vision Data Loading

The fastai vision data loading system provides a streamlined way to load image data from various sources (files, folders, dataframes) and prepare it for model training. It builds upon the core `DataBlock` API (see [Data Processing Pipeline](#2.2)) to provide vision-specific functionality.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        files["Image Files"]
        folders["Folder Structure"]
        dataframes["DataFrames/CSV"]
        lists["Python Lists"]
    end

    subgraph "CodeEntitySpace"
        ImageBlock["ImageBlock"]
        MaskBlock["MaskBlock"]
        PointBlock["PointBlock"]
        BBoxBlock["BBoxBlock"]
        BBoxLblBlock["BBoxLblBlock"]
        ImageDataLoaders["ImageDataLoaders"]
        SegmentationDataLoaders["SegmentationDataLoaders"]
    end

    subgraph "OutputSpace"
        dls["DataLoaders"]
    end

    files --> ImageDataLoaders
    folders --> ImageDataLoaders
    dataframes --> ImageDataLoaders
    lists --> ImageDataLoaders
    
    ImageDataLoaders --> dls
    SegmentationDataLoaders --> dls
    
    ImageBlock --> ImageDataLoaders
    MaskBlock --> SegmentationDataLoaders
    PointBlock --> ImageDataLoaders
    BBoxBlock --> ImageDataLoaders
    BBoxLblBlock --> ImageDataLoaders
```

Sources: [fastai/vision/data.py:82-220]()

## Vision-Specific TransformBlocks

The fastai library provides specialized `TransformBlock` instances for different types of vision data. These blocks define how raw data should be loaded via type transforms (`type_tfms`), item transforms (`item_tfms`), and batch transforms (`batch_tfms`).

```mermaid
classDiagram
    class TransformBlock {
        +type_tfms
        +item_tfms
        +batch_tfms
    }
    
    class ImageBlock {
        +type_tfms: PILImage.create
        +batch_tfms: IntToFloatTensor
    }
    
    class MaskBlock {
        +type_tfms: PILMask.create
        +item_tfms: AddMaskCodes
        +batch_tfms: IntToFloatTensor
    }
    
    class PointBlock {
        +type_tfms: TensorPoint.create
        +item_tfms: PointScaler
    }
    
    class BBoxBlock {
        +type_tfms: TensorBBox.create
        +item_tfms: PointScaler
        +dls_kwargs: before_batch: bb_pad
    }
    
    class BBoxLblBlock {
        +type_tfms: MultiCategorize
        +item_tfms: BBoxLabeler
    }
    
    TransformBlock <|-- ImageBlock
    TransformBlock <|-- MaskBlock
    TransformBlock <|-- PointBlock
    TransformBlock <|-- BBoxBlock
    TransformBlock <|-- BBoxLblBlock
```

Sources: [fastai/vision/data.py:82-108]()

### Available Vision Blocks

1. **`ImageBlock`**: Loads and transforms images using `PILImage.create` and scales them with `IntToFloatTensor`.
   ```python
   ImageBlock(cls=PILImage)  # cls can be PILImage or PILImageBW
   ```[fastai/vision/data.py:83-86]()

2. **`MaskBlock`**: For segmentation masks, supporting vocabulary codes.
   ```python
   MaskBlock(codes=None)  # codes are vocabulary labels for segmentation classes
   ```[fastai/vision/data.py:88-93]()

3. **`PointBlock`**: For keypoints in images using `TensorPoint.create` and `PointScaler`.
   ```python
   PointBlock  # No parameters needed
   ```[fastai/vision/data.py:95-95]()

4. **`BBoxBlock`**: For bounding boxes in images using `TensorBBox.create`, `PointScaler`, and `bb_pad` for padding batch items.
   ```python
   BBoxBlock  # No parameters needed
   ```[fastai/vision/data.py:96-96]()

5. **`BBoxLblBlock`**: For labeled bounding boxes using `MultiCategorize` and `BBoxLabeler`.
   ```python
   BBoxLblBlock(vocab=None, add_na=True)  # vocab defines class labels
   ```[fastai/vision/data.py:102-108]()

Sources: [fastai/vision/data.py:82-108]()

## ImageDataLoaders

`ImageDataLoaders` is a class that provides factory methods to simplify creating `DataLoaders` for computer vision problems. It extends the base `DataLoaders` class [fastai/vision/data.py:110-111]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        folder_struct["FolderStructureDataset"]
        file_list["FileListWithLabelFunc"]
        regex_pattern["FileListWithRegex"]
        dataframe["DataFrameInput"]
        csv_file["CSVFileInput"]
        separate_lists["SeparateListsInput"]
    end

    subgraph "CodeEntitySpace"
        from_folder["ImageDataLoaders.from_folder"]
        from_path_func["ImageDataLoaders.from_path_func"]
        from_name_func["ImageDataLoaders.from_name_func"]
        from_path_re["ImageDataLoaders.from_path_re"]
        from_name_re["ImageDataLoaders.from_name_re"]
        from_df["ImageDataLoaders.from_df"]
        from_csv["ImageDataLoaders.from_csv"]
        from_lists["ImageDataLoaders.from_lists"]
    end

    folder_struct --> from_folder
    file_list --> from_path_func
    file_list --> from_name_func
    regex_pattern --> from_path_re
    regex_pattern --> from_name_re
    dataframe --> from_df
    csv_file --> from_csv
    separate_lists --> from_lists
    
    from_folder --> DataLoaders
    from_path_func --> DataLoaders
    from_name_func --> DataLoaders
    from_path_re --> DataLoaders
    from_name_re --> DataLoaders
    from_df --> DataLoaders
    from_csv --> DataLoaders
    from_lists --> DataLoaders
```

Sources: [fastai/vision/data.py:110-204]()

### Common Factory Methods

#### `from_folder`
Creates `DataLoaders` from an ImageNet-style dataset structure with training and validation subfolders [fastai/vision/data.py:114-125]().
```python
ImageDataLoaders.from_folder(
    path,                 # Root path containing the image folders
    train='train',        # Name of the training folder
    valid='valid',        # Name of the validation folder
    valid_pct=None,       # If provided, creates a random split instead of using separate folders
    seed=None,            # Random seed for reproducibility
    vocab=None,           # List of class names to include
    item_tfms=None,       # Transforms applied to individual items
    batch_tfms=None,      # Transforms applied to batches
    img_cls=PILImage,     # Image class (PILImage or PILImageBW)
    **kwargs              # Additional arguments for DataLoaders
)
```[fastai/vision/data.py:114-125]()

#### `from_path_func`
Creates `DataLoaders` from a list of image filenames with a custom labeling function [fastai/vision/data.py:127-137]().
```python
ImageDataLoaders.from_path_func(
    path,                 # Root path
    fnames,               # List of image filenames
    label_func,           # Function that takes a path and returns a label
    valid_pct=0.2,        # Percentage to use for validation
    seed=None,            # Random seed
    item_tfms=None,       # Item transforms
    batch_tfms=None,      # Batch transforms
    img_cls=PILImage,     # Image class
    **kwargs              # Additional arguments
)
```[fastai/vision/data.py:127-137]()

#### `from_df`
Creates `DataLoaders` from a pandas DataFrame containing filenames and labels [fastai/vision/data.py:164-179]().
```python
ImageDataLoaders.from_df(
    df,                   # DataFrame
    path='.',             # Root path
    valid_pct=0.2,        # Validation percentage
    seed=None,            # Random seed
    fn_col=0,             # Column with filenames
    folder=None,          # Optional subfolder to prepend
    suff='',              # Optional suffix to append
    label_col=1,          # Column with labels
    label_delim=None,     # Delimiter for multi-label tasks
    y_block=None,         # Block for labels
    valid_col=None,       # Column indicating validation set
    item_tfms=None,       # Item transforms
    batch_tfms=None,      # Batch transforms
    img_cls=PILImage,     # Image class
    **kwargs              # Additional arguments
)
```[fastai/vision/data.py:164-179]()

#### `from_csv`
Creates `DataLoaders` from a CSV file containing filenames and labels [fastai/vision/data.py:181-185]().
```python
ImageDataLoaders.from_csv(
    path,                 # Root path
    csv_fname='labels.csv', # CSV filename
    header='infer',       # Header row information
    delimiter=None,       # CSV delimiter
    **kwargs              # Additional arguments (passed to from_df)
)
```[fastai/vision/data.py:181-185]()

Sources: [fastai/vision/data.py:110-204]()

## SegmentationDataLoaders

`SegmentationDataLoaders` is specialized for image segmentation tasks, pairing input images with corresponding mask images [fastai/vision/data.py:207-221]().

```python
SegmentationDataLoaders.from_label_func(
    path,                 # Root path
    fnames,               # List of image filenames
    label_func,           # Function mapping image filename to mask filename
    valid_pct=0.2,        # Validation percentage
    seed=None,            # Random seed
    codes=None,           # List of class labels for segmentation
    item_tfms=None,       # Item transforms
    batch_tfms=None,      # Batch transforms
    img_cls=PILImage,     # Image class
    **kwargs              # Additional arguments
)
```[fastai/vision/data.py:207-221]()

Sources: [fastai/vision/data.py:207-221]()

## Helper Functions for Vision Data

The vision data module includes utility functions for data loading, clipping, padding, and visualization:

1. **`get_grid`**: Returns a grid of `n` matplotlib axes (`fig, axs`) [fastai/vision/data.py:19-42]().
   ```python
   get_grid(n, nrows=None, ncols=None, figsize=None, double=False)
   ```[fastai/vision/data.py:19-28]()

2. **`clip_remove_empty`**: Clips bounding boxes to image boundaries `[-1, 1]` and removes empty ones along with their labels [fastai/vision/data.py:45-52]().
   ```python
   clip_remove_empty(bbox, label)
   ```[fastai/vision/data.py:45-48]()

3. **`bb_pad`**: Collects samples of labeled bounding boxes and applies padding using `pad_idx` [fastai/vision/data.py:55-66]().
   ```python
   bb_pad(samples, pad_idx=0)
   ```[fastai/vision/data.py:55-58]()

4. **`show_batch`**: Dispatches batch visualization based on tensor types [fastai/vision/data.py:69-80]().
   ```python
   show_batch(x, y, samples, ctxs=None, max_n=10, **kwargs)
   ```[fastai/vision/data.py:70-72]()

Sources: [fastai/vision/data.py:19-80]()

## Common Data Loading Patterns

| Data Organization | Recommended Factory Method |
|-------------------|----------------------------|
| Images in class folders (train/valid split) | `ImageDataLoaders.from_folder` [fastai/vision/data.py:114]() |
| List of image paths with custom labeling logic | `ImageDataLoaders.from_path_func` [fastai/vision/data.py:127]() |
| List of image paths with labels derived from filename | `ImageDataLoaders.from_name_func` [fastai/vision/data.py:140]() |
| List of image paths with regex pattern for labels | `ImageDataLoaders.from_path_re` or `from_name_re` [fastai/vision/data.py:143-162]() |
| DataFrame with image paths and labels | `ImageDataLoaders.from_df` [fastai/vision/data.py:164]() |
| CSV file with image paths and labels | `ImageDataLoaders.from_csv` [fastai/vision/data.py:181]() |
| Separate lists of paths and labels | `ImageDataLoaders.from_lists` [fastai/vision/data.py:187]() |
| Segmentation task (images + mask images) | `SegmentationDataLoaders.from_label_func` [fastai/vision/data.py:207]() |

Sources: [fastai/vision/data.py:110-221]()

## Data Loading Pipeline

```mermaid
flowchart TD
    subgraph "DataSource"
        files["Image Files"]
        folders["Folders"]
        df["DataFrames/CSV"]
    end
    
    subgraph "FactoryLayer"
        factory["ImageDataLoaders Factory Method"]
    end
    
    subgraph "DataBlockPipeline"
        data_block["DataBlock"]
        image_block["ImageBlock"]
        category_block["CategoryBlock or y_block"]
        splitter["GrandparentSplitter or RandomSplitter"]
        item_tfms["Item Transforms"]
        batch_tfms["Batch Transforms"]
    end
    
    subgraph "OutputLoaders"
        dataloaders["DataLoaders"]
        train_dl["Training DataLoader"]
        valid_dl["Validation DataLoader"]
    end
    
    files --> factory
    folders --> factory
    df --> factory
    
    factory --> data_block
    
    data_block --> image_block
    data_block --> category_block
    data_block --> splitter
    data_block --> item_tfms
    data_block --> batch_tfms
    
    data_block --> dataloaders
    dataloaders --> train_dl
    dataloaders --> valid_dl
```

Sources: [fastai/vision/data.py:109-220]()

## Example Usage

```python
from fastai.vision.all import *

# Load dataset from folder structure
path = 'path/to/dataset'
dls = ImageDataLoaders.from_folder(
    path,
    valid_pct=0.2,
    seed=42,
    item_tfms=Resize(224),
    batch_tfms=aug_transforms()
)

# Create a learner and train
learn = vision_learner(dls, resnet34, metrics=error_rate)
learn.fine_tune(5)
```

Sources: [fastai/vision/data.py:110-125]()

---

# Page: Image Augmentation

# Image Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/augment.py](fastai/vision/augment.py)
- [nbs/09_vision.augment.ipynb](nbs/09_vision.augment.ipynb)
- [nbs/_09a_rect_augment.ipynb](nbs/_09a_rect_augment.ipynb)

</details>



This page documents fastai's image augmentation capabilities (`fastai.vision.augment`), which are fundamental tools for improving computer vision model performance through data variation. Image augmentation creates modified versions of training images through various transformations, helping models generalize better to unseen data. 

For information on loading image data, see [Vision Data Loading](#3.1.1). For information on vision models and transfer learning, see [Vision Models and Transfer Learning](#3.1.3).

Sources: [nbs/09_vision.augment.ipynb:31-33](), [fastai/vision/augment.py:1-3]()

## 1. Overview and Key Concepts

The image augmentation system in fastai provides a comprehensive set of transformations that can be applied to images during training. These transformations can be broadly categorized into:

1. **Spatial & Geometric Transformations**: Modify the geometry of images (`Flip`, `Dihedral`, `Rotate`, `Zoom`, `Warp`).
2. **Color/Lighting Transformations**: Adjust color properties (`Brightness`, `Contrast`, `Saturation`, `Hue`).
3. **Cropping & Resizing Transformations**: Modify image dimensions and aspect ratios (`CropPad`, `RandomCrop`, `Resize`, `RandomResizedCrop`).
4. **Random Erasing / Cutout**: Randomly mask out portions of images (`RandomErasing`).

Augmentations can be applied individually or combined into pipelines via factory functions like `aug_transforms()`.

```mermaid
flowchart TD
    subgraph "Image Augmentation System"
        direction LR
        Input["Input Image"] --> SpatialTfms["Spatial / Affine Transforms"]
        SpatialTfms --> ColorTfms["Color/Lighting Transforms"]
        ColorTfms --> CropResize["Crop & Resize Transforms"]
        CropResize --> Erasing["Random Erasing"]
        Erasing --> Output["Augmented Image"]
    end
```

Sources: [fastai/vision/augment.py:12-18]()

## 2. Core Transform Classes

The image augmentation system is built on a hierarchy of transform classes that encapsulate different types of augmentations and their conditional random behavior.

```mermaid
classDiagram
    DisplayedTransform <|-- RandTransform
    RandTransform <|-- AffineCoordTfm
    RandTransform <|-- SpaceTfm
    AffineCoordTfm <|-- Flip
    AffineCoordTfm <|-- Rotate
    AffineCoordTfm <|-- Zoom
    AffineCoordTfm <|-- Warp
    SpaceTfm <|-- LightingTfm
    SpaceTfm <|-- HSVTfm
    LightingTfm <|-- Brightness
    LightingTfm <|-- Contrast
    LightingTfm <|-- Saturation
    HSVTfm <|-- Hue
    
    class RandTransform {
        +float p
        +bool do
        +before_call(b, split_idx)
        +__call__(b, split_idx, **kwargs)
    }
    class AffineCoordTfm {
        +list aff_fs
        +list coord_fs
        +_get_affine_mat(c)
        +compose()
    }
    class SpaceTfm {
        +list fs
        +space_fn
        +compose()
    }
```

### 2.1 Base Transform Classes

- **`RandTransform`**: Base class (`[fastai/vision/augment.py:26-53]()`) for all random transformations that determine whether to execute via `before_call()` based on probability `p`.
- **`AffineCoordTfm`**: Base class for affine and coordinate transformations, handling matrix compositions across inputs and spatial targets (like `TensorPoint` and `TensorBBox`).
- **`SpaceTfm`**: Base class for transformations operating across distinct color or tensor spaces.
- **`LightingTfm`**: Specialized class for brightness/contrast adjustments in logit space.

Sources: [fastai/vision/augment.py:26-53](), [fastai/vision/augment.py:457-506](), [fastai/vision/augment.py:913-949]()

## 3. Spatial Transformations

Spatial transformations modify the geometry of images by applying coordinate mappings, affine matrices, and perspective warping.

### 3.1 Key Spatial Transforms

| Transform | Description | Parameters | 
|-----------|-------------|------------|
| `FlipItem` / `Flip` | Horizontal flipping | `p`: probability of flipping |
| `DihedralItem` / `Dihedral` | 8 possible flip/rotation combinations | `p`: probability of applying transform |
| `Rotate` | Random rotation | `max_deg`: maximum rotation angle, `p`: probability |
| `Zoom` | Random zoom | `min_zoom`: minimum zoom factor, `max_zoom`: maximum zoom factor, `p`: probability |
| `Warp` | Perspective warping | `magnitude`: strength of warping, `p`: probability |

Sources: [fastai/vision/augment.py:72-76](), [fastai/vision/augment.py:108-115](), [fastai/vision/augment.py:689-702](), [fastai/vision/augment.py:744-757](), [fastai/vision/augment.py:891-906]()

### 3.2 Implementation Details

Spatial transforms rely on matrix generators (`rotate_mat`, `zoom_mat`, `flip_mat`, `dihedral_mat`) and grid sampling functions (`affine_grid`) to transform tensors (`TensorImage`, `TensorPoint`, `TensorBBox`) consistently.

```mermaid
flowchart TD
    Input["Input Image/Points"] --> MatrixGen["Matrix Generators"]
    MatrixGen --> CoordTfm["AffineCoordTfm / affine_grid"]
    CoordTfm --> GridSample["Grid Sampling / Interpolation"]
    GridSample --> Output["Transformed Spatial Output"]
    
    subgraph "Matrix Generators"
        direction TB
        flip_mat["flip_mat()"]
        rotate_mat["rotate_mat()"]
        zoom_mat["zoom_mat()"]
        dihedral_mat["dihedral_mat()"]
    end
    
    MatrixGen --> Matrix["Affine Matrices"]
```

Sources: [fastai/vision/augment.py:568-618](), [fastai/vision/augment.py:656-687]()

## 4. Crop and Resize Transforms

Cropping and resizing are fundamental operations for preparing images for neural networks requiring fixed-size inputs.

### 4.1 Key Crop and Resize Transforms

| Transform | Description | Key Parameters |
|-----------|-------------|----------------|
| `CropPad` | Center crop or pad | `sz`: target size, `pad_mode`: padding mode |
| `RandomCrop` | Random cropping | `sz`: target size |
| `Resize` | Resize with various methods | `sz`: target size, `method`: resize method |
| `RandomResizedCrop` | Random crop with resize | `sz`: target size, `min_scale`: minimum scale, `ratio`: aspect ratio range |
| `RatioResize` | Resize preserving aspect ratio | `max_sz`: maximum dimension |

Sources: [fastai/vision/augment.py:152-164](), [fastai/vision/augment.py:199-226](), [fastai/vision/augment.py:244-278](), [fastai/vision/augment.py:282-328](), [fastai/vision/augment.py:331-346]()

### 4.2 Resize Methods

Fastai defines `ResizeMethod` with choices `Squish`, `Crop`, and `Pad`:
- **`Squish`**: Directly resize to target dimensions, distorting aspect ratio if necessary.
- **`Crop`**: Resize maintaining aspect ratio until dimensions fit, then crop excess.
- **`Pad`**: Resize maintaining aspect ratio and pad remaining borders with specified `PadMode`.

```mermaid
flowchart LR
    subgraph "ResizeMethod" 
        Squish["Squish: Directly resize\n(may distort image)"]
        Crop["Crop: Resize + crop\n(preserves aspect ratio)"]
        Pad["Pad: Resize + pad\n(preserves aspect ratio)"]
    end
    
    Input["Original Image"] --> Method["Choose Method"]
    Method --> Squish
    Method --> Crop
    Method --> Pad
    
    Squish --> Output["Resized Image"]
    Crop --> Output
    Pad --> Output
```

Sources: [fastai/vision/augment.py:117-118](), [fastai/vision/augment.py:236-278]()

## 5. Color and Lighting Transformations

Color transformations adjust appearance by modifying pixel properties across alternative color spaces.

### 5.1 Key Color Transforms

| Transform | Description | Parameters | Color Space |
|-----------|-------------|------------|-------------|
| `Brightness` | Adjust image brightness | `max_lighting`: maximum adjustment, `p`: probability | Logit |
| `Contrast` | Adjust image contrast | `max_lighting`: maximum adjustment, `p`: probability | Logit |
| `Saturation` | Adjust color saturation | `max_lighting`: maximum adjustment, `p`: probability | HSV |
| `Hue` | Adjust color hue | `max_hue`: maximum adjustment, `p`: probability | HSV |

Sources: [fastai/vision/augment.py:973-982](), [fastai/vision/augment.py:1007-1016](), [fastai/vision/augment.py:1051-1061](), [fastai/vision/augment.py:1152-1161]()

### 5.2 Color Spaces & Conversion

Fastai implements color space conversions (`rgb2hsv`, `hsv2rgb`) to apply hue and saturation adjustments in HSV space, while brightness and contrast operate in logit space.

```mermaid
flowchart TD
    Input["Original Image\n(RGB Space)"] --> Space{"Choose Color Space"}
    
    Space --> LogitSpace["Logit Space\nBrightness, Contrast"]
    Space --> HSVSpace["HSV Space\nrgb2hsv -> Saturation, Hue"]
    
    LogitSpace --> Transform1["Apply Transform"]
    HSVSpace --> Transform2["Apply Transform -> hsv2rgb"]
    
    Transform1 --> Output["Transformed Image"]
    Transform2 --> Output
```

Sources: [fastai/vision/augment.py:1064-1123]()

## 6. Random Erasing

The `RandomErasing` transform (`[fastai/vision/augment.py:1164-1215]()`) masks rectangular regions of an image with Gaussian noise (`cutout_gaussian`), forcing models to learn robust features from partial visibility.

```mermaid
flowchart LR
    Input["Input Image"] --> SelectRegion["Select Random Region(s)\n(p, sl, sh, min_aspect)"]
    SelectRegion --> ReplaceWithNoise["Replace Region with cutout_gaussian"]
    ReplaceWithNoise --> Output["Augmented Image"]
```

Sources: [fastai/vision/augment.py:1164-1215]()

## 7. Creating and Optimizing Augmentation Pipelines

### 7.1 The `aug_transforms` Function

The `aug_transforms()` helper function (`[fastai/vision/augment.py:1237-1255]()`) returns a standard, configured list of item and batch augmentations with sensible defaults for training vision models.

```python
tfms = aug_transforms(
    mult=1.0,           # Multiplier for transformation magnitudes
    do_flip=True,       # Apply random flips
    flip_vert=False,    # Apply vertical flips
    max_rotate=10.,     # Maximum rotation degrees
    min_zoom=1.,        # Minimum zoom factor
    max_zoom=1.1,       # Maximum zoom factor
    max_lighting=0.2,   # Maximum lighting adjustment
    max_warp=0.2,       # Maximum warp magnitude
    p_affine=0.75,      # Probability of affine transforms
    p_lighting=0.75     # Probability of lighting transforms
)
```

Sources: [fastai/vision/augment.py:1237-1255]()

### 7.2 Pipeline Optimization

`setup_aug_tfms()` (`[fastai/vision/augment.py:1217-1234]()`) optimizes execution speed by composing compatible sequential matrix operations and flattening pipeline stages.

```mermaid
flowchart TD
    Transforms["List of Transforms"] --> Categorize["Categorize Transforms"]
    
    Categorize --> AffineGroup["Group Affine Transforms"]
    Categorize --> LightingGroup["Group Lighting Transforms"]
    Categorize --> OtherGroup["Other Transforms"]
    
    AffineGroup --> ComposeAffine["Compose into Single\nAffine Transform Matrix"]
    LightingGroup --> ComposeLighting["Compose into Single\nLighting Pass"]
    
    ComposeAffine --> CombinedList["Optimized Transform List"]
    ComposeLighting --> CombinedList
    OtherGroup --> CombinedList
```

Sources: [fastai/vision/augment.py:1217-1234]()

---
Sources: [nbs/09_vision.augment.ipynb:31-33](), [fastai/vision/augment.py:1-14]()

---

# Page: Vision Models and Transfer Learning

# Vision Models and Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/all.py](fastai/vision/all.py)
- [fastai/vision/learner.py](fastai/vision/learner.py)
- [fastai/vision/models/__init__.py](fastai/vision/models/__init__.py)
- [fastai/vision/models/all.py](fastai/vision/models/all.py)
- [fastai/vision/models/tvm.py](fastai/vision/models/tvm.py)
- [fastai/vision/models/unet.py](fastai/vision/models/unet.py)
- [fastai/vision/models/xresnet.py](fastai/vision/models/xresnet.py)
- [nbs/11_vision.models.xresnet.ipynb](nbs/11_vision.models.xresnet.ipynb)
- [nbs/15a_vision.models.unet.ipynb](nbs/15a_vision.models.unet.ipynb)
- [nbs/21_vision.learner.ipynb](nbs/21_vision.learner.ipynb)

</details>



This document details how fastai implements vision models and transfer learning, covering the architecture, components, and key functions that enable effective transfer learning for computer vision tasks. This includes how models are structured, modified, and trained with pretrained weights.

For information on vision data loading, see [Vision Data Loading](#3.1.1), and for image augmentation techniques, see [Image Augmentation](#3.1.2).

## Core Architecture

The vision model architecture in fastai follows a modular body-head design that facilitates transfer learning [fastai/vision/learner.py:74-87]():

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        input["InputImages"] --> body["ModelBody"]
        body --> features["ExtractedFeatures"]
        features --> head["TaskSpecificHead"]
        head --> output["ModelOutput"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        pretrained["models.resnet34"] --> cut["cut_model()"]
        cut --> model_body["create_body()"]
        model_body --> combined["nn.Sequential"]
        custom_head["create_head()"] --> combined
        combined --> learner["Learner"]
    end
```

The architecture separates feature extraction (`create_body`) from task-specific layers (`create_head`), allowing you to reuse pretrained knowledge while adapting models to new tasks [fastai/vision/learner.py:82-110]().

Sources:
- [fastai/vision/learner.py:74-110]()

---

## Creating Model Bodies and Transfer Learning

The `create_body` function cuts a pretrained model to create a feature extraction body and updates its first layer when necessary [fastai/vision/learner.py:82-88]():

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        create_body["create_body(model, n_in, pretrained, cut)"] --> update["_update_first_layer(model, n_in, pretrained)"]
        update --> check_cut["Determine cut point via has_pool_type()"]
        check_cut --> cut["cut_model(model, cut)"]
        cut --> return["Return Model Body"]
    end
```

### Handling Different Input Channels

When working with non-RGB images (e.g., single-channel grayscale or multi-spectral images), `_update_first_layer` automatically adapts the first `nn.Conv2d` layer while intelligently transferring or adjusting pretrained weights [fastai/vision/learner.py:60-72]():

- **1 channel**: Sums weights across the channel dimension (`dim=1`) [fastai/vision/learner.py:48-50]().
- **2 channels**: Multiplies the first 2 channels by `1.5` [fastai/vision/learner.py:51-53]().
- **4+ channels**: Keeps the first 3 channel weights and zero-initializes the remaining channels [fastai/vision/learner.py:54-57]().

Sources:
- [fastai/vision/learner.py:44-88]()

---

## Custom Heads and Model Assembly

The `create_head` function builds a custom head for specific tasks using pooling, flattening, dropout, and linear layers [fastai/vision/learner.py:90-110]():

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        create_head["create_head(nf, n_out, lin_ftrs, ps, ...)"] --> pool_chk{"pool?"}
        pool_chk -->|Yes| pool_layer["AdaptiveConcatPool2d / AdaptiveAvgPool2d"]
        pool_chk -->|No| flat["Flatten()"]
        pool_layer --> flat
        flat --> lin_first_chk{"lin_first?"}
        lin_first_chk -->|Yes| lin_block["LinBnDrop with Dropout"]
        lin_first_chk -->|No| std_block["Standard Linear / BatchNorm / Dropout"]
        lin_block --> final_layer["Final nn.Linear & SigmoidRange"]
        std_block --> final_layer
    end
```

Models are assembled by combining the body and head via `add_head`, which initializes the head parameters using `apply_init` [fastai/vision/learner.py:154-162]().

Sources:
- [fastai/vision/learner.py:90-110]()

---

## XResNet Models

fastai implements `XResNet` inside [nbs/11_vision.models.xresnet.ipynb:81-114](), incorporating improvements from the "Bag of Tricks for Image Classification" paper:

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        XResNet["XResNet(nn.Sequential)"] --> stem["Stem Layers (3 ConvLayers)"]
        stem --> pool["MaxPool"]
        pool --> blocks["_make_blocks() (ResBlocks)"]
        blocks --> adaptive["AdaptiveAvgPool"]
        adaptive --> flat["Flatten"]
        flat --> drop["nn.Dropout"]
        drop --> linear["nn.Linear"]
    end
```

Key features of `XResNet`:
- Modified stem convolutions replacing a single large stride-2 convolution [nbs/11_vision.models.xresnet.ipynb:83-90]().
- Support for Squeeze-and-Excitation (`SEBlock`) and ResNeXt blocks (`SEResNeXtBlock`) [nbs/11_vision.models.xresnet.ipynb:169]().

Sources:
- [nbs/11_vision.models.xresnet.ipynb:31-114]()

---

## Dynamic UNet and Segmentation Models

For image segmentation tasks, fastai provides `DynamicUnet` in [nbs/15a_vision.models.unet.ipynb:57-97](), which builds a U-Net architecture on top of any pretrained encoder [nbs/15a_vision.models.unet.ipynb:53-56]():

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        encoder["Pretrained Encoder"] --> hooks["hook_outputs() on size-changing layers"]
        encoder --> middle["middle_conv (Bottleneck)"]
        middle --> unet_blocks["UnetBlock (PixelShuffle_ICNR + Skip Connections)"]
        unet_blocks --> resize["ResizeToOrig()"]
        resize --> final_conv["ConvLayer + ToTensorBase"]
    end
```

`UnetBlock` utilizes `PixelShuffle_ICNR` upsampling combined with feature maps captured via hooks from the encoder backbone [nbs/15a_vision.models.unet.ipynb:22-46]().

Sources:
- [nbs/15a_vision.models.unet.ipynb:22-97]()

---

## Timm Integration

fastai integrates with the `timm` library via `create_timm_model` and `TimmBody` [fastai/vision/learner.py:181-198]():

- `TimmBody` inspects the timm model configuration (`default_cfg`) to determine pooling requirements and calls `forward_features` if appropriate [fastai/vision/learner.py:181-198]().
- Passing a string architecture identifier to `vision_learner` automatically triggers timm model creation [fastai/vision/learner.py:218-246]().

Sources:
- [fastai/vision/learner.py:181-198]()

---

## Transfer Learning and Freezing Strategies

To facilitate transfer learning, fastai utilizes architecture-specific splitters that divide model parameters into groups for discriminative learning rates [fastai/vision/learner.py:116-151]():

```python
def _resnet_split(m): return L(m[0][:6], m[0][6:], m[1:]).map(params)
def _xresnet_split(m): return L(m[0][:3], m[0][3:], m[1:]).map(params)
```
[fastai/vision/learner.py:121-122]()

When `vision_learner` is invoked with `pretrained=True`, the model is automatically frozen via `learn.freeze()`, allowing training of only the head parameters before unfreezing the entire network for fine-tuning [fastai/vision/learner.py:218-246]().

Sources:
- [fastai/vision/learner.py:116-151]()
- [fastai/vision/learner.py:218-246]()

---

# Page: GANs

# GANs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/gan.py](fastai/vision/gan.py)
- [nbs/24_vision.gan.ipynb](nbs/24_vision.gan.ipynb)

</details>



## Purpose and Scope

The fastai library provides basic support for training Generative Adversarial Networks (GANs) through its vision module `fastai/vision/gan.py` [fastai/vision/gan.py:1-3]. This infrastructure includes model wrappers (`GANModule`), standard generator and critic architectures (`basic_generator`, `basic_critic`, `gan_critic`) [fastai/vision/gan.py:8-11], loss wrappers (`GANLoss`) [fastai/vision/gan.py:130-152], training callbacks (`GANTrainer`, switchers) [fastai/vision/gan.py:8-11], and a specialized learner (`GANLearner`) [fastai/vision/gan.py:8-11] to coordinate adversarial training loops.

Sources: `fastai/vision/gan.py:1-152`

---

## Core Modules and Wrappers

### `GANModule`
`GANModule` is a subclass of PyTorch's `Module` designed to encapsulate both a generator and a critic (discriminator) [fastai/vision/gan.py:18-37]. It introduces a `gen_mode` boolean flag that determines whether forward passes are routed to the generator or the critic [fastai/vision/gan.py:23-30].

- `__init__(generator, critic, gen_mode)`: Stores references to the sub-modules and initializes the `gen_mode` state [fastai/vision/gan.py:20-27].
- `forward(*args)`: Evaluates `self.generator(*args)` if `gen_mode` is `True`, otherwise evaluates `self.critic(*args)` [fastai/vision/gan.py:29-30].
- `switch(gen_mode)`: Toggles or explicitly sets the `gen_mode` state, switching the module between generator and critic behaviors [fastai/vision/gan.py:32-37].

```mermaid
graph TD
    A["Input Data (*args)"] --> B["GANModule.forward"]
    B --> C{"gen_mode == True"}
    C -- Yes --> D["generator(*args)"]
    C -- No --> E["critic(*args)"]
    
    sub: "Code Entity Relationships"
    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Control flow of `GANModule` dispatching inputs based on `gen_mode`.*

Sources: `fastai/vision/gan.py:18-37`

### Architectures: Generators and Critics
Fastai provides utility functions to construct baseline convolutional generators and critics:
- `basic_critic`: Constructs a sequential critic network using `ConvLayer` blocks downsampling input images to a single scalar prediction [fastai/vision/gan.py:39-57].
- `basic_generator`: Constructs a sequential generator using transposed convolutions to map an input noise vector (`in_sz`) to target image dimensions [fastai/vision/gan.py:66-85].
- `gan_critic`: Builds an advanced critic incorporating spectral normalization (`NormType.Spectral`), self-attention layers, and dense residual blocks (`DenseResBlock`) [fastai/vision/gan.py:95-127].

Sources: `fastai/vision/gan.py:39-127`

---

## Loss Infrastructure (`GANLoss`)

`GANLoss` inherits from `GANModule` and serves as a container for separate generator and critic loss functions [fastai/vision/gan.py:130-152]. 

- `generator(output, target)`: Evaluates generator-produced fake images through the critic (`self.gan_model.critic(output)`) and applies `self.gen_loss_func` [fastai/vision/gan.py:140-147].
- `critic(real_pred, input)`: Evaluates real versus fake predictions to compute the discriminator loss using `self.crit_loss_func` [fastai/vision/gan.py:149-152].

Sources: `fastai/vision/gan.py:130-152`

---

## Training Infrastructure and Execution Flow

Adversarial training requires alternating updates between the critic and the generator. Fastai orchestrates this via `GANTrainer`, switchers (`FixedGANSwitcher`, `AdaptiveGANSwitcher`), and `GANLearner`.

```mermaid
graph TD
    sub: "Natural Language Space to Code Entity Space"
    NL_Train["Adversarial Training Loop"] --> Code_Learner["GANLearner"]
    Code_Learner --> Code_Trainer["GANTrainer (Callback)"]
    Code_Trainer --> Code_Switch["FixedGANSwitcher / AdaptiveGANSwitcher"]
    Code_Switch --> Code_Module["GANModule.switch()"]
    
    Code_Module --> Code_Crit["Critic Training Step"]
    Code_Module --> Code_Gen["Generator Training Step"]
    
    Code_Crit --> Code_LossCrit["GANLoss.critic()"]
    Code_Gen --> Code_LossGen["GANLoss.generator()"]
    
    style Code_Learner fill:none,stroke:#000,stroke-width:1px
    style Code_Trainer fill:none,stroke:#000,stroke-width:1px
    style Code_Switch fill:none,stroke:#000,stroke-width:1px
    style Code_Module fill:none,stroke:#000,stroke-width:1px
    style Code_LossCrit fill:none,stroke:#000,stroke-width:1px
    style Code_LossGen fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Mapping from adversarial training concepts to concrete classes and methods in `fastai/vision/gan.py`.*

Sources: `fastai/vision/gan.py:1-152`

---

# Page: Natural Language Processing

# Natural Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/text/data.py](fastai/text/data.py)
- [fastai/text/learner.py](fastai/text/learner.py)
- [nbs/31_text.data.ipynb](nbs/31_text.data.ipynb)
- [nbs/34_callback.rnn.ipynb](nbs/34_callback.rnn.ipynb)
- [nbs/35_tutorial.wikitext.ipynb](nbs/35_tutorial.wikitext.ipynb)
- [nbs/37_text.learner.ipynb](nbs/37_text.learner.ipynb)

</details>



The Natural Language Processing (NLP) module in fastai provides a comprehensive, high-level toolkit for text preprocessing, tokenization, language modeling, and text classification built around PyTorch. Implementing the ULMFiT (Universal Language Model Fine-tuning) methodology, fastai enables effective transfer learning for text similar to computer vision workflows.

This is a parent page. For deep technical details on preprocessing pipelines, see [Text Data Processing](#3.2.1). For architecture, models, and learners, see [Text Models and ULMFiT](#3.2.2).

## NLP Architecture and Code Entities

fastai maps text processing and modeling concepts directly to concrete classes and functions in the codebase. The following diagrams bridge the natural language domain space to code entities.

### Data Processing Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Domain Space"
        RawText["Raw Text Corpus"]
        Tokens["Tokens & Vocab"]
        Numeric["Numericalized IDs"]
        DL["DataLoaders"]
    end

    subgraph "Code Entity Space"
        TextBlock["TextBlock.from_df() / from_folder() \n fastai/text/data.py"]
        Tokenizer["Tokenizer / SpacyTokenizer \n fastai/text/core.py"]
        Numericalize["Numericalize Transform \n fastai/text/data.py:38-54"]
        LM_DL["LMDataLoader \n fastai/text/data.py:76-111"]
        Sort_DL["SortedDL \n fastai/text/data.py"]
    end

    RawText --> TextBlock
    TextBlock --> Tokenizer
    Tokenizer --> Numericalize
    Numericalize --> LM_DL
    Numericalize --> Sort_DL
```

Sources: [fastai/text/core.py:408](), [fastai/text/data.py:38-111]()

### Model and Learner Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Training Workflow"
        Pretrain["Language Model Pre-training"]
        FineTune["LM Fine-tuning"]
        Classify["Classification"]
    end

    subgraph "Code Entity Space"
        AWD["AWD_LSTM \n fastai/text/models/awdlstm.py"]
        LM_Learner["language_model_learner() \n fastai/text/learner.py"]
        Clas_Learner["text_classifier_learner() \n fastai/text/learner.py"]
        RNN_CB["RNNRegularizer / RNNCallback \n fastai/callback/rnn.py:84-107"]
    end

    Pretrain --> AWD
    Pretrain --> LM_Learner
    FineTune --> LM_Learner
    Classify --> Clas_Learner
    LM_Learner --> RNN_CB
    Clas_Learner --> RNN_CB
```

Sources: [fastai/text/learner.py](), [fastai/callback/rnn.py:45]()

---

## 3.2.1 Text Data Processing

Text data processing in fastai handles cleaning raw text corpora, applying rule-based transformations, tokenizing sentences into words or subwords, building vocabularies, and constructing specialised iterators. Special tensor types like `TensorText` and `LMTensorText` manage the data types throughout pipelines [fastai/text/data.py:30-35]().

For detailed documentation on tokenization rules, custom vocabularies, `LMDataLoader`, `SortedDL`, and the mid-level `TextBlock` API, see [Text Data Processing](#3.2.1).

Sources: [fastai/text/core.py](), [fastai/text/data.py:30-111]()

---

## 3.2.2 Text Models and ULMFiT

fastai provides state-of-the-art RNN architectures—specifically `AWD_LSTM`—along with specialized regularization callbacks like `RNNRegularizer` for Activation Regularization (AR) and Temporal Activation Regularization (TAR) [fastai/callback/rnn.py:45](). The `TextLearner` and helper functions such as `language_model_learner` and `text_classifier_learner` coordinate transfer learning workflows.

For complete coverage of AWD-LSTM architectures, model core modules, encoder saving/loading, and the step-by-step ULMFiT fine-tuning recipe, see [Text Models and ULMFiT](#3.2.2).

Sources: [fastai/text/learner.py](), [fastai/callback/rnn.py:45]()

---

## High-Level Usage Examples

### Language Modeling Workflow

```python
from fastai.text.all import *

path = untar_data(URLs.WIKITEXT_TINY)
dls = TextDataLoaders.from_folder(path, is_lm=True, seq_len=72, bs=64)
learn = language_model_learner(dls, AWD_LSTM, drop_mult=0.3)
learn.fit_one_cycle(1, 1e-2)
```

Sources: [nbs/35_tutorial.wikitext.ipynb]()

### Text Classification Workflow

```python
from fastai.text.all import *

path = untar_data(URLs.IMDB_SAMPLE)
df = pd.read_csv(path/'texts.csv')

dls = TextDataLoaders.from_df(df, text_col='text', label_col='label', seq_len=72, bs=64)
learn = text_classifier_learner(dls, AWD_LSTM, drop_mult=0.5, metrics=accuracy)
learn.fit_one_cycle(1, 2e-2)
```

Sources: [nbs/37_text.learner.ipynb]()

---

# Page: Text Data Processing

# Text Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/text/core.py](fastai/text/core.py)
- [fastai/text/data.py](fastai/text/data.py)
- [nbs/30_text.core.ipynb](nbs/30_text.core.ipynb)
- [nbs/31_text.data.ipynb](nbs/31_text.data.ipynb)

</details>



This document explains how fastai processes text data for natural language processing (NLP) tasks. It covers the complete pipeline from raw text preprocessing to creating model-ready tensors, including tokenization, numericalization, and data loading mechanisms. For information about language modeling and text classification models, see [Natural Language Processing](#3.2).

## Overview of Text Data Processing

Text data processing in fastai follows a structured pipeline that transforms raw text into numerical representations suitable for deep learning models. This process involves several key steps implemented across core and data modules.

```mermaid
flowchart LR
    raw["Raw Text"] --> preprocess["Text Preprocessing\n(defaults.text_proc_rules)"]
    preprocess --> tokenize["Tokenization\n(TokenizeWithRules / SpacyTokenizer)"]
    tokenize --> numericaliz["Numericalization\n(Numericalize / make_vocab)"]
    numericaliz --> batch["Batching & Padding\n(LMDataLoader / SortedDL / Pad_Input)"]
    batch --> model["Model-Ready Tensors\n(TensorText / LMTensorText)"]
```
Sources: [fastai/text/data.py:1-149](), [fastai/text/core.py:1-110]()

## Text Preprocessing and Special Tokens

### Special Tokens

Fastai defines several special tokens (`UNK`, `PAD`, `BOS`, `EOS`, `FLD`, `TK_REP`, `TK_WREP`, `TK_UP`, `TK_MAJ`) in `fastai/text/core.py` that serve specific control and tokenization roles:

```python
UNK, PAD, BOS, EOS, FLD, TK_REP, TK_WREP, TK_UP, TK_MAJ = "xxunk xxpad xxbos xxeos xxfld xxrep xxwrep xxup xxmaj".split()
```

- `UNK` (`xxunk`) - Unknown token for words not in the vocabulary
- `PAD` (`xxpad`) - Padding token for uniform sequence length
- `BOS` (`xxbos`) - Beginning of sequence marker
- `EOS` (`xxeos`) - End of sequence marker
- `FLD` (`xxfld`) - Field separator for multi-field texts
- `TK_REP` (`xxrep`) - Token for repeated characters
- `TK_WREP` (`xxwrep`) - Token for repeated words
- `TK_UP` (`xxup`) - Token marking uppercase text
- `TK_MAJ` (`xxmaj`) - Token marking capitalized text

Sources: [nbs/30_text.core.ipynb:95-98](), [fastai/text/core.py:24-25]()

### Preprocessing Rules

The library includes several preprocessing functions applied to texts before tokenization, stored in `defaults.text_proc_rules`:

- `fix_html` - Cleans HTML entities and special characters [fastai/text/core.py:66-71]()
- `replace_rep` - Replaces character repetitions with tokens [fastai/text/core.py:47-52]()
- `replace_wrep` - Replaces word repetitions with tokens [fastai/text/core.py:58-63]()
- `spec_add_spaces` - Adds spaces around special characters (`/`, `#`, `\`) [fastai/text/core.py:33-35]()
- `rm_useless_spaces` - Removes redundant spaces [fastai/text/core.py:40-42]()
- `replace_all_caps` - Handles ALL CAPS text [fastai/text/core.py:77-82]()
- `replace_maj` - Handles Capitalized text [fastai/text/core.py:88-93]()
- `lowercase` - Converts text to lowercase and adds sequence markers [fastai/text/core.py:96-98]()

Sources: [nbs/30_text.core.ipynb:106-110](), [fastai/text/core.py:106-110]()

## Tokenization

Tokenization is the process of splitting text into individual tokens. Fastai wraps tokenizers using `TokenizeWithRules` [fastai/text/core.py:135-144]().

### Tokenizer Types and Code Entities

```mermaid
classDiagram
    class Transform {
        +encodes()
        +decodes()
    }
    
    class Tokenizer {
        +from_df(text_cols)
        +from_folder(path)
        +setups(dsets)
        +encodes(o)
        +decodes(o)
        +get_lengths(items)
    }
    
    class BaseTokenizer {
        +__init__(split_char)
        +__call__(items)
    }
    
    class SpacyTokenizer {
        +__init__(lang, special_toks, buf_sz)
        +__call__(items)
    }
    
    class SentencePieceTokenizer {
        +__init__(lang, special_toks, sp_model)
        +train(raw_text_path)
        +setup(items, rules)
        +__call__(items)
    }
    
    class TokenizeWithRules {
        +__init__(tok, rules, post_rules)
        +__call__(batch)
    }
    
    Transform <|-- Tokenizer
    Tokenizer ..> BaseTokenizer: uses
    Tokenizer ..> SpacyTokenizer: uses
    Tokenizer ..> SentencePieceTokenizer: uses
    TokenizeWithRules --> BaseTokenizer: wraps
    TokenizeWithRules --> SpacyTokenizer: wraps
    TokenizeWithRules --> SentencePieceTokenizer: wraps
    
    note for SpacyTokenizer "Aliased as WordTokenizer"
    note for SentencePieceTokenizer "Aliased as SubwordTokenizer"
```
Sources: [fastai/text/core.py:112-144](), [fastai/text/core.py:118-132]()

#### Base Tokenizer and SpacyTokenizer

- `BaseTokenizer`: The simplest tokenizer that splits text on spaces [fastai/text/core.py:112-115]().
- `SpacyTokenizer` (aliased as `WordTokenizer`): Uses spaCy for language-specific word-level tokenization [fastai/text/core.py:118-132]().

Sources: [fastai/text/core.py:112-132]()

#### TokenizeWithRules

`TokenizeWithRules` wraps a tokenizer instance, applying `rules` before tokenization and `post_rules` afterwards [fastai/text/core.py:135-144]().

Sources: [fastai/text/core.py:135-144]()

## Numericalization

After tokenization, tokens are converted to integers via the vocabulary mapping.

### Vocabulary Building

The `make_vocab` function creates a vocabulary from token `Counter` objects [fastai/text/data.py:20-28]():

```python
def make_vocab(count, min_freq=3, max_vocab=60000, special_toks=None):
    "Create a vocab of `max_vocab` size from `Counter` `count` with items present more than `min_freq`"
    vocab = [o for o,c in count.most_common(max_vocab) if c >= min_freq]
    special_toks = ifnone(special_toks, defaults.text_spec_tok)
    for o in reversed(special_toks): #Make sure all special tokens are in the vocab
        if o in vocab: vocab.remove(o)
        vocab.insert(0, o)
    vocab = vocab[:max_vocab]
    return vocab + [f'xxfake' for i in range(0, 8-len(vocab)%8)]
```
The resulting vocabulary size is always a multiple of 8 (padded with `xxfake`) for performance optimization with mixed precision training [nbs/31_text.data.ipynb:135-139]().

Sources: [fastai/text/data.py:20-28](), [nbs/31_text.data.ipynb:135-139]()

### Numericalize Transform

The `Numericalize` transform maps token strings to integer IDs and vice versa [fastai/text/data.py:38-54]():

```python
class Numericalize(Transform):
    "Reversible transform of tokenized texts to numericalized ids"
    def __init__(self, vocab=None, min_freq=3, max_vocab=60000, special_toks=None):
        store_attr('vocab,min_freq,max_vocab,special_toks')
        self.o2i = None if vocab is None else defaultdict(int, {v:k for k,v in enumerate(vocab)})

    def setups(self, dsets):
        if dsets is None: return
        if self.vocab is None:
            count = dsets.counter if getattr(dsets, 'counter', None) is not None else Counter(p for o in dsets for p in o)
            if self.special_toks is None and hasattr(dsets, 'special_toks'):
                self.special_toks = dsets.special_toks
            self.vocab = make_vocab(count, min_freq=self.min_freq, max_vocab=self.max_vocab, special_toks=self.special_toks)
            self.o2i = defaultdict(int, {v:k for k,v in enumerate(self.vocab) if v != 'xxfake'})

    def encodes(self, o): return TensorText(tensor([self.o2i[o_] for o_ in o]))
    def decodes(self, o): return L(self.vocab[o_] for o_ in o)
```
Encodes outputs into `TensorText` semantic tensor types [fastai/text/data.py:31-35]().

Sources: [fastai/text/data.py:38-54]()

## Data Loading for Text Models

Fastai provides specialized data loaders and tensor subclasses for NLP tasks.

### Types of Text Data Loaders and Tensor Classes

```mermaid
flowchart TD
    TfmdDL["TfmdDL"] --> LMDataLoader["LMDataLoader"]
    TfmdDL --> SortedDL["SortedDL"]
    
    subgraph "Language Modeling"
        LMDataLoader -- "Uses" --> LMTensorText["LMTensorText"]
    end
    
    subgraph "Text Classification"
        SortedDL -- "Uses" --> TensorText["TensorText"]
        Pad_Input["Pad_Input / pad_input"] -- "Pads batch items" --> SortedDL
    end
```
Sources: [fastai/text/data.py:31-35](), [fastai/text/data.py:76-112](), [fastai/text/data.py:129-148]()

### Language Modeling DataLoader

`LMDataLoader` prepares continuous streams of tokens for language models [fastai/text/data.py:76-112]():

```python
class LMDataLoader(TfmdDL):
    "A `DataLoader` suitable for language modeling"
    def __init__(self, dataset, lens=None, cache=2, bs=64, seq_len=72, num_workers=0, **kwargs):
        # Implementation chunks corpus into batch streams
```
It organizes texts into batch streams of size `bs` and sequence length `seq_len`, returning `txt[:-1]` as inputs and `txt[1:]` as targets [fastai/text/data.py:99-105]().

Sources: [fastai/text/data.py:76-112]()

### Padding Mechanisms

`Pad_Input` handles padding variable-length sequences for classification tasks [fastai/text/data.py:129-148](). It pads fields up to the maximum length in the batch using `pad_idx` (default `1`, corresponding to `PAD`).

Sources: [fastai/text/data.py:129-148]()

## Complete Text Processing Pipeline

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        raw[Raw Documents]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        rules[defaults.text_proc_rules]
        tok[SpacyTokenizer / TokenizeWithRules]
        vocab[make_vocab]
        num[Numericalize]
        tensor[TensorText / LMTensorText]
        dl[LMDataLoader / SortedDL]
    end

    raw --> rules
    rules --> tok
    tok --> vocab
    vocab --> num
    num --> tensor
    tensor --> dl
```
Sources: [fastai/text/core.py:106-110](), [fastai/text/core.py:118-144](), [fastai/text/data.py:20-54](), [fastai/text/data.py:76-112]()

---

# Page: Text Models and ULMFiT

# Text Models and ULMFiT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/text/learner.py](fastai/text/learner.py)
- [fastai/text/models/awdlstm.py](fastai/text/models/awdlstm.py)
- [fastai/text/models/core.py](fastai/text/models/core.py)
- [nbs/32_text.models.awdlstm.ipynb](nbs/32_text.models.awdlstm.ipynb)
- [nbs/33_text.models.core.ipynb](nbs/33_text.models.core.ipynb)
- [nbs/34_callback.rnn.ipynb](nbs/34_callback.rnn.ipynb)
- [nbs/35_tutorial.wikitext.ipynb](nbs/35_tutorial.wikitext.ipynb)
- [nbs/37_text.learner.ipynb](nbs/37_text.learner.ipynb)
- [nbs/examples/camvid.ipynb](nbs/examples/camvid.ipynb)
- [nbs/examples/ulmfit.ipynb](nbs/examples/ulmfit.ipynb)

</details>



## Purpose and Scope
This page documents fastai's Natural Language Processing (NLP) model infrastructure, focusing on the AWD-LSTM architecture, core text model components, RNN training callbacks, text learners, and the Universal Language Model Fine-Tuning (ULMFiT) workflow. It details how pre-trained models are adapted to new vocabularies, regularized, and trained for language modeling and classification tasks.

---

## 1. AWD-LSTM Architecture and Specialized Regularization

Fastai implements the AWD-LSTM (ASGD Weight-Dropped LSTM) architecture introduced by Smerity et al. Unlike standard LSTMs, AWD-LSTM drops the use of traditional dropout layers in favor of specialized regularization techniques applied across embeddings, recurrent hidden states, and weight matrices.

### Core Regularization Modules
- **`dropout_mask`**: Generates multiplicative binary dropout masks of shape `sz` with probability `p`, scaling surviving elements by `1/(1-p)` (`[fastai/text/models/awdlstm.py:16-22]()`).
- **`RNNDropout`**: Applies `dropout_mask` consistently across the sequence length dimension (axis 0) for hidden state dropout (`[fastai/text/models/awdlstm.py:25-32]()`).
- **`WeightDropout`**: Wraps any PyTorch RNN module (such as `nn.LSTM`) to apply dropout directly to hidden-to-hidden weight tensors (`weight_hh_l0`) during training while preserving raw weights (`[fastai/text/models/awdlstm.py:34-74]()`).
- **`EmbeddingDropout`**: Applies dropout across embedding weights row-wise based on vocabulary indices (`[fastai/text/models/awdlstm.py:76-94]()`).

### `AWD_LSTM` Model Class
The `AWD_LSTM` module constructs the encoder stack using embedding layers, embedding dropout, stacked LSTM layers with `WeightDropout`, and input/hidden `RNNDropout` modules (`[fastai/text/models/awdlstm.py:96-152]()`).

```mermaid
graph TD
    Title["AWD-LSTM Architecture & Component Flow"]
    Input["Input Token IDs"] --> Emb["nn.Embedding (vocab_sz, emb_sz)"]
    Emb --> EmbDrop["EmbeddingDropout"]
    EmbDrop --> InpDrop["RNNDropout (input_p)"]
    InpDrop --> LSTM1["WeightDropout(nn.LSTM) Layer 1"]
    LSTM1 --> HidDrop1["RNNDropout (hidden_p)"]
    HidDrop1 --> LSTM_N["WeightDropout(nn.LSTM) Layer N"]
    LSTM_N --> Output["Hidden States / Encoded Sequence"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `fastai/text/models/awdlstm.py`

---

## 2. Text Model Cores and Decoders

Text architectures separate the feature extractor (encoder) from the task-specific head (decoder or classifier).

### Language Model Decoders
- **`LinearDecoder`**: Sits on top of an RNN core to map hidden features (`n_hid`) to vocabulary probabilities (`n_out`), supporting weight tying with the input embedding (`[fastai/text/models/core.py:28-48]()`).
- **`SequentialRNN`**: A subclass of `nn.Sequential` that propagates `.reset()` calls to all child modules, ensuring hidden states are cleared between batches (`[fastai/text/models/core.py:50-54]()`).
- **`get_language_model`**: Factory function that combines an encoder architecture (e.g., `AWD_LSTM`) with a `LinearDecoder` and applies configuration dropout multipliers (`[fastai/text/models/core.py:56-73]()`).

### Classification Heads
- **`SentenceEncoder`**: Processes full sentences in chunks defined by backpropagation through time (`bptt`), managing masking for padded tokens (`[fastai/text/models/core.py:81-107]()`).
- **`masked_concat_pool`**: Pools `SentenceEncoder` outputs across the time dimension by concatenating the last hidden state, max pooling, and average pooling (`[fastai/text/models/core.py:110-122]()`).
- **`PoolingLinearClassifier`**: Constructs a multi-layer perceptron head with batch normalization and dropout (`LinBnDrop`) over the pooled sequence representation (`[fastai/text/models/core.py:125-144]()`).

```mermaid
graph TD
    Title["Natural Language Space to Code Entity Space: Model Cores"]
    LMTask["Language Modeling Task"] --> GLM["get_language_model"]
    GLM --> Enc1["AWD_LSTM Encoder"]
    GLM --> Dec["LinearDecoder"]
    Dec --> Tie["Weight Tying (tie_encoder)"]

    ClasTask["Classification Task"] --> GTC["get_text_classifier"]
    GTC --> Enc2["SentenceEncoder"]
    Enc2 --> MCP["masked_concat_pool"]
    MCP --> PLC["PoolingLinearClassifier"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `fastai/text/models/core.py`

---

## 3. RNN Training Callbacks and Regularization

To support AWD-LSTM training objectives (such as activation regularization and temporal activation regularization), fastai implements specialized callbacks in `fastai.callback.rnn`.

- **`ModelResetter`**: Resets the model's hidden state tensors (`self.model.reset()`) at the start of training, validation, and fitting phases (`[fastai/callback/rnn.py:45]()`).
- **`RNNCallback`**: Extracts model predictions, raw outputs, and dropped-out outputs during the forward pass (`[fastai/callback/rnn.py:45]()`).
- **`RNNRegularizer`**: Injects Activation Regularization (AR) and Temporal Activation Regularization (TAR) into `self.learn.loss_grad` during training (`[fastai/callback/rnn.py:45]()`).
- **`rnn_cbs`**: Convenience function returning the complete set of RNN training callbacks (`ModelResetter`, `RNNCallback`, and `RNNRegularizer`) (`[fastai/callback/rnn.py:45]()`).

Sources: `fastai/callback/rnn`

---

## 4. Language Model and Classifier Learners (`TextLearner`)

`TextLearner` and its subclasses manage optimization, weight loading, and vocabulary adaptation for NLP tasks (`[fastai/text/learner.py:107-119]()`).

### Vocabulary Adaptation (`match_embeds`)
When fine-tuning a pretrained language model on a new corpus, vocabularies rarely match. `match_embeds` aligns old pretrained embedding weights (`old_wgts`) to a new vocabulary (`new_vocab`):
- Words present in both vocabularies retain their pretrained weights.
- Words unique to `new_vocab` are initialized to the mean vector of all pretrained embeddings (`[fastai/text/learner.py:21-42]()`).

### Learner Methods
- **`save_encoder` / `load_encoder`**: Saves and loads the encoder portion (`self.model[0]`) of the text model separately from the decoder, enabling transfer learning from language model to classifier (`[fastai/text/learner.py:120-142]()`).
- **`load_pretrained`**: Loads pretrained weights and automatically invokes `match_embeds` against the current DataLoaders' vocabulary (`[fastai/text/learner.py:143-157]()`).

Sources: `fastai/text/learner.py`

---

## 5. The ULMFiT Transfer Learning Workflow

The ULMFiT (Universal Language Model Fine-Tuning) workflow consists of three primary stages: pretraining a language model on a large general corpus (e.g., Wikitext-103), fine-tuning the language model on target domain text, and training a text classifier using the fine-tuned encoder.

```mermaid
graph TD
    Title["Natural Language Space to Code Entity Space: ULMFiT Workflow"]
    
    Sub1["1. General Language Model Pretraining"] --> LML["language_model_learner"]
    LML --> Fit1["Learner.fit_one_cycle"]
    
    Sub2["2. Domain Fine-Tuning"] --> LoadPT["load_pretrained"]
    LoadPT --> Match["match_embeds"]
    Match --> Fit2["Learner.fine_tune"]
    Fit2 --> SaveEnc["save_encoder('finetuned_enc')"]

    Sub3["3. Text Classification"] --> TCL["text_classifier_learner"]
    TCL --> LoadEnc["load_encoder('finetuned_enc')"]
    LoadEnc --> Freeze["Learner.freeze_to / freeze"]
    Freeze --> FitClas["Learner.fine_tune"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Summary of ULMFiT Code API
| Workflow Stage | Key Fastai Classes & Functions | Description |
| --- | --- | --- |
| **LM Dataloaders** | `LMDataLoader`, `Datasets` | Concatenates corpus texts and feeds continuous batches with backpropagation through time (`bptt`). |
| **LM Learner** | `language_model_learner`, `TextLearner` | Instantiates model via `get_language_model` with `AWD_LSTM` and `LinearDecoder`. |
| **Domain Adaptation** | `load_pretrained`, `match_embeds` | Adapts embedding matrices and decoder biases to the new target corpus vocabulary. |
| **Encoder Export** | `TextLearner.save_encoder`, `TextLearner.load_encoder` | Persists the feature extractor weights while discarding task-specific decoder weights. |
| **Classification** | `text_classifier_learner`, `PoolingLinearClassifier` | Builds a classifier head with pooling over the encoder and trains with discriminative learning rates. |

Sources: `fastai/text/learner.py`, `nbs/examples/ulmfit.ipynb`

---

# Page: Tabular Data

# Tabular Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/tabular/core.py](fastai/tabular/core.py)
- [fastai/tabular/data.py](fastai/tabular/data.py)
- [fastai/tabular/learner.py](fastai/tabular/learner.py)
- [fastai/tabular/model.py](fastai/tabular/model.py)
- [nbs/40_tabular.core.ipynb](nbs/40_tabular.core.ipynb)
- [nbs/41_tabular.data.ipynb](nbs/41_tabular.data.ipynb)
- [nbs/42_tabular.model.ipynb](nbs/42_tabular.model.ipynb)
- [nbs/43_tabular.learner.ipynb](nbs/43_tabular.learner.ipynb)
- [nbs/44_tutorial.tabular.ipynb](nbs/44_tutorial.tabular.ipynb)
- [nbs/45_collab.ipynb](nbs/45_collab.ipynb)

</details>



This page documents fastai's capabilities for handling structured tabular data (data organized in rows and columns like spreadsheets and SQL tables). The fastai tabular module provides specialized tools for preprocessing, feature engineering, data loading, model definition (`TabularModel`), and training (`TabularLearner`) via high-level abstractions like `TabularPandas` and `TabularDataLoaders`.

For computer vision capabilities, see [Computer Vision](#3.1). For natural language processing, see [Natural Language Processing](#3.2).

## Overview and Architecture

Tabular data requires handling heterogeneous feature types, including categorical variables (which benefit from learned embeddings), continuous variables (which require scaling or normalization), and missing values. The fastai library organizes its tabular subsystem across several modular components spanning core dataframe wrappers, dataset definitions, dataloaders, model architectures, and learner convenience functions.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RawCSV["RawCSVFile"] --> Preprocessing["InitialPreprocessing"]
        Preprocessing --> FeatureEng["FeatureEngineering"]
    end

    subgraph "CodeEntitySpace"
        RawCSV --> pd_read["pd.read_csv"]
        pd_read --> add_dp["add_datepart\nfastai/tabular/core.py"]
        add_dp --> shk["df_shrink\nfastai/tabular/core.py"]
        shk --> splt["cont_cat_split\nfastai/tabular/core.py"]
        splt --> tp["TabularPandas\nfastai/tabular/core.py"]
        tp --> tdl["TabularDataLoaders\nfastai/tabular/data.py"]
        tdl --> mod["TabularModel\nfastai/tabular/model.py"]
        mod --> lrn["tabular_learner\nfastai/tabular/learner.py"]
    end
```

Sources: [fastai/tabular/core.py:20-129](), [fastai/tabular/data.py:16-61](), [fastai/tabular/model.py:38-76](), [fastai/tabular/learner.py:32-50]().

## Preprocessing and Feature Engineering

Before building dataloaders, tabular data often undergoes initial cleaning, date extraction, memory optimization, and variable type separation.

### Date Handling and Utilities
- `make_date`: Ensures a dataframe date field is parsed correctly as a datetime type [fastai/tabular/core.py:20-25]().
- `add_datepart`: Extracts attributes (Year, Month, Week, Day, Dayofweek, Is_month_start, Elapsed, etc.) from a date column and drops the original [fastai/tabular/core.py:28-42]().
- `add_elapsed_times`: Computes elapsed time before and after boolean events grouped by a base field [fastai/tabular/core.py:57-80]().
- `cont_cat_split`: Automatically separates continuous and categorical columns based on cardinality thresholds and data types [fastai/tabular/core.py:83-93]().
- `df_shrink` / `df_shrink_dtypes`: Optimizes memory footprint by downcasting numeric types and mapping objects to categories [fastai/tabular/core.py:97-129]().

```mermaid
flowchart TD
    subgraph "Preprocessing Pipeline"
        df["DataFrame"] --> md["make_date\nfastai/tabular/core.py"]
        md --> ad["add_datepart\nfastai/tabular/core.py"]
        ad --> dfs["df_shrink\nfastai/tabular/core.py"]
        dfs --> ccs["cont_cat_split\nfastai/tabular/core.py"]
    end
```

Sources: [fastai/tabular/core.py:20-129]().

## Data Loading and `TabularPandas`

The `TabularPandas` class wraps pandas DataFrames and manages preprocessing pipelines (`TabularProc` subclasses such as `Categorify`, `FillMissing`, and `Normalize`). `TabularDataLoaders` provides factory methods like `from_df` and `from_csv` to instantiate training and validation dataloaders (`TabDataLoader`).

```mermaid
classDiagram
    class TabularPandas {
        +DataFrame items
        +list cat_names
        +list cont_names
        +list y_names
        +Pipeline procs
        +dataloaders()
        +new()
    }
    
    class TabularDataLoaders {
        +from_df()
        +from_csv()
        +test_dl()
    }
    
    class TabDataLoader {
        +dataset
        +batch_size
        +shuffle
    }

    DataLoaders <|-- TabularDataLoaders : inherits
    TabularDataLoaders --> TabularPandas : creates
    TabDataLoader --> TabularPandas : loads
```

Sources: [fastai/tabular/core.py:8-10](), [fastai/tabular/data.py:16-61]().

## Model Architecture

The `TabularModel` class constructs a neural network specifically designed for tabular data, combining categorical embeddings with normalized continuous variables.

```mermaid
flowchart TD
    subgraph "Model Forward Pass (TabularModel)"
        x_cat["x_cat (Categorical IDs)"] --> emb["Embedding\nModuleList"]
        emb --> cat_drop["emb_drop\nDropout"]
        
        x_cont["x_cont (Continuous)"] --> bn_cont["bn_cont\nBatchNorm1d"]
        
        cat_drop --> concat["torch.cat"]
        bn_cont --> concat
        
        concat --> layers["LinBnDrop Layers\nfastai/layers"]
        layers --> out["Output / SigmoidRange"]
    end
```

Sources: [fastai/tabular/model.py:38-76]().

### Embedding Size Selection
- `emb_sz_rule`: A rule of thumb computing embedding dimension from cardinality: `min(600, round(1.6 * n_cat**0.56))` [fastai/tabular/model.py:15-19]().
- `get_emb_sz`: Iterates over categorical variables in a `TabularPandas` or `Tabular` object to generate embedding size tuples [fastai/tabular/model.py:30-35]().

Sources: [fastai/tabular/model.py:15-35]().

## Learner and Training

`TabularLearner` inherits from `Learner` and provides customized inference (`predict`) and visualization (`show_results`) methods for structured data.

```python
from fastai.tabular.all import *

path = untar_data(URLs.ADULT_SAMPLE)
df = pd.read_csv(path/'adult.csv')

dls = TabularDataLoaders.from_df(
    df, 
    path=path, 
    procs=[Categorify, FillMissing, Normalize],
    cat_names=['workclass', 'education', 'marital-status', 'occupation'],
    cont_names=['age', 'fnlwgt', 'education-num'],
    y_names='salary',
    valid_idx=range(800, 1000)
)

learn = tabular_learner(dls, metrics=accuracy)
learn.fit_one_cycle(1)
```

Sources: [fastai/tabular/learner.py:17-50](), [fastai/tabular/data.py:16-61]().

---

# Page: Collaborative Filtering and Medical

# Collaborative Filtering and Medical

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/medical/imaging.py](fastai/medical/imaging.py)
- [fastai/medical/text.py](fastai/medical/text.py)
- [fastai/tabular/data.py](fastai/tabular/data.py)
- [nbs/41_tabular.data.ipynb](nbs/41_tabular.data.ipynb)
- [nbs/45_collab.ipynb](nbs/45_collab.ipynb)
- [nbs/60_medical.imaging.ipynb](nbs/60_medical.imaging.ipynb)
- [nbs/65_medical.text.ipynb](nbs/65_medical.text.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for fastai's collaborative filtering module (`fastai.collab`) and its specialized medical data submodules (`fastai.medical.imaging` and `fastai.medical.text`). It details data loading pipelines, tensor subclasses, dataset operations, model architectures, and utility functions designed for tabular collaborative filtering and DICOM medical imaging.

---

## 1. Collaborative Filtering (`fastai/collab`)

The collaborative filtering module provides high-level tools to assemble rating data, construct embedding-based recommendation models, and train them via `Learner`. It builds upon the tabular data processing machinery by treating users and items as categorical variables with continuous target ratings (`nbs/45_collab.ipynb`).

### Data Loading and Preparation

Collaborative filtering datasets typically consist of user IDs, item IDs, and numerical ratings. fastai implements this through `TabularCollab` and `CollabDataLoaders`:

- **`TabularCollab`**: A subclass of `TabularPandas` configured specifically for collaborative filtering with `with_cont=False`, ensuring no continuous feature processing is applied [nbs/45_collab.ipynb:82-84]().
- **`CollabDataLoaders`**: A `DataLoaders` subclass providing factory methods `from_df` and `from_csv` to parse user, item, and rating columns, construct categorical mappings via `Categorify`, and generate training/validation splits [nbs/45_collab.ipynb:103-122]().

```python
# Factory method signature from CollabDataLoaders
CollabDataLoaders.from_df(
    ratings, valid_pct=0.2, user_name=None, item_name=None, 
    rating_name=None, seed=None, path='.', bs=64, ...
)
```
*[nbs/45_collab.ipynb:107-115]()*, *[nbs/45_collab.ipynb:156-177]()*

### Collaborative Filtering Data Pipeline & Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Ratings DataFrame"] --> B["User and Item Categories"]
        B --> C["Rating Targets"]
    end
    subgraph "Code Entity Space"
        D["pd.DataFrame"] --> E["CollabDataLoaders.from_df"]
        E --> F["TabularCollab"]
        F --> G["Categorify Processor"]
        G --> H["DataLoader Batches"]
        H --> I["collab_learner"]
        I --> J["EmbeddingDotBias Module"]
    end
    A --> D
    C --> E
    
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `nbs/45_collab.ipynb:82-122`

---

## 2. Medical Imaging (`fastai/medical.imaging`)

The `fastai.medical.imaging` module provides specialized utilities for reading, processing, augmenting, and displaying DICOM (Digital Imaging and Communications in Medicine) files, particularly CT scans and X-rays, integrating `pydicom` with fastai's vision pipeline (`nbs/60_medical.imaging.ipynb`, `fastai/medical/imaging.py`).

### DICOM I/O and Custom Tensor Subclasses

- **`get_dicom_files`**: Recursively searches a directory for files matching `.dcm` or `.dicom` extensions [fastai/medical/imaging.py:32-34]().
- **`dcmread`**: A patched method on `Path` that executes `pydicom.dcmread` [fastai/medical/imaging.py:37-40]().
- **`TensorDicom`**: Inherits from `TensorImage`, setting default display properties (`cmap='gray'`) for DICOM pixel arrays [fastai/medical/imaging.py:43-45]().
- **`PILDicom`**: A PIL base subclass that loads DICOM bytes or file paths via `pydicom` into a PIL image format backed by `TensorDicom` [fastai/medical/imaging.py:48-59]().
- **`TensorCTScan`**: Specialized tensor subclass for Computed Tomography scans inheriting from `TensorImageBW` with bone colormap defaults [fastai/medical/imaging.py:163-165]().

### Pixel Scaling and Windowing Utilities

DICOM pixel values often require slope/intercept scaling, frequency histogram binning, or clinical windowing (level and width adjustments) to map raw Hounsfield units or intensities to displayable ranges:

- **`scaled_px`**: Property patch on `DcmDataset` that scales raw pixels by `RescaleSlope` and `RescaleIntercept` [fastai/medical/imaging.py:66-78]().
- **`windowed`**: Scales pixel intensities based on a specified window width (`w`) and window level (`l`) [fastai/medical/imaging.py:131-144]().
- **`dicom_windows`**: A namespace containing standard clinical window configurations (e.g., `brain`, `lungs`, `abdomen_soft`, `bone`) [fastai/medical/imaging.py:148-160]().
- **`hist_scaled`**: Rescales tensor or dataset pixels using frequency histogram bins (`freqhist_bins`) into the `[0, 1]` range [fastai/medical/imaging.py:91-128]().

### Medical Imaging Processing Pipeline & Class Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        AA["DICOM File Path"] --> BB["Raw Pixel Array"]
        BB --> CC["Rescaled Pixel Intensities"]
        CC --> DD["Windowed / Histogram Scaled Image"]
    end
    subgraph "Code Entity Space"
        EE["Path.dcmread"] --> FF["pydicom.dcmread"]
        FF --> GG["DcmDataset.pixels"]
        GG --> HH["DcmDataset.scaled_px"]
        HH --> II["Tensor.windowed"]
        II --> JJ["TensorDicom / TensorCTScan"]
        JJ --> KK["PILDicom.create"]
    end
    AA --> EE
    BB --> GG
    CC --> HH
    DD --> II
    
    style EE fill:#fff,stroke:#333,stroke-width:2px
    style GG fill:#fff,stroke:#333,stroke-width:2px
    style HH fill:#fff,stroke:#333,stroke-width:2px
    style II fill:#fff,stroke:#333,stroke-width:2px
    style JJ fill:#fff,stroke:#333,stroke-width:2px
    style KK fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `fastai/medical/imaging.py:32-168`, `nbs/60_medical.imaging.ipynb`

---

## 3. Medical Text (`fastai/medical.text`)

The `fastai.medical.text` module is designated as a placeholder submodule for future integration of clinical natural language processing utilities, medical vocabularies, and text classification models (`nbs/65_medical.text.ipynb`, `fastai/medical/text.py`).

- **Module Export**: Currently defines an empty `__all__` list and imports basic fastai utilities (`from fastai.basics import *`) [fastai/medical/text.py:1-11]().

Sources: `fastai/medical/text.py:1-11`, `nbs/65_medical.text.ipynb`

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/_nbdev.py](fastai/_nbdev.py)
- [fastai/callback/fp16.py](fastai/callback/fp16.py)
- [fastai/callback/training.py](fastai/callback/training.py)
- [fastai/distributed.py](fastai/distributed.py)
- [nbs/18_callback.fp16.ipynb](nbs/18_callback.fp16.ipynb)
- [nbs/18a_callback.training.ipynb](nbs/18a_callback.training.ipynb)
- [nbs/20a_distributed.ipynb](nbs/20a_distributed.ipynb)
- [nbs/20b_tutorial.distributed.ipynb](nbs/20b_tutorial.distributed.ipynb)
- [nbs/examples/app_examples.ipynb](nbs/examples/app_examples.ipynb)

</details>



This page provides a high-level overview of advanced capabilities in the fastai library for scaling training across multiple devices, accelerating computations with mixed precision, and tracking experiments. 

As a PARENT page, this section outlines the major subsystems and links to dedicated child pages for deep technical details. For general information about the core library architecture, see [Architecture and Design](#1.1).

```mermaid
graph TD
    A["Learner"] --> B["DistributedTraining"]
    A --> C["MixedPrecisionTraining"]
    A --> D["ExperimentTracking"]
    
    B --> B1["DistributedTrainer<br>[fastai/distributed.py:142-151]()"]
    B --> B2["DistributedDL<br>[fastai/distributed.py:81-97]()"]
    
    C --> C1["MixedPrecision<br>[fastai/callback/fp16.py:25-49]()"]
    C --> C2["GradientAccumulation<br>[fastai/callback/training.py:25-36]()"]
    
    D --> D1["WandbCallback<br>[fastai/callback/wandb.py]()"]
    D --> D2["TensorBoardCallback<br>[fastai/callback/tensorboard.py]()"]
    
    class A,B,C,D bold
```

Sources:
- [fastai/distributed.py:81-151]()
- [fastai/callback/fp16.py:25-49]()
- [fastai/callback/training.py:25-36]()

---

## 4.1 Distributed Training

Distributed training allows users to scale model training across multiple GPUs on a single machine or across multiple nodes in a cluster. The fastai library integrates with Hugging Face's `Accelerate` library and provides native hooks like `DistributedTrainer`, `DistributedDL`, and the `distrib_ctx` context manager [fastai/distributed.py:81-151](), [nbs/20a_distributed.ipynb:33-67]().

For detailed documentation on multi-GPU setup, `Accelerate` configuration, `rank0_first`, and notebook launchers, see [Distributed Training](#4.1).

Sources:
- [fastai/distributed.py:81-151]()
- [nbs/20a_distributed.ipynb:33-84]()

---

## 4.2 Mixed Precision Training

Mixed precision training combines single-precision (`FP32`) and half-precision (`FP16` or `BF16`) data types to reduce GPU memory consumption and accelerate training throughput via Tensor Cores [fastai/callback/fp16.py:25-49](), [nbs/18_callback.fp16.ipynb:85-165](). The library implements this via the `MixedPrecision` callback, alongside auxiliary training utilities such as `GradientAccumulation` and `GradientClip` [fastai/callback/fp16.py:25-69](), [fastai/callback/training.py:24-43]().

For detailed explanations of gradient scaling, master models, `to_fp16()`, `to_bf16()`, and memory optimization callbacks, see [Mixed Precision Training](#4.2).

Sources:
- [fastai/callback/fp16.py:25-69]()
- [fastai/callback/training.py:24-43]()
- [nbs/18_callback.fp16.ipynb:85-165]()

---

## 4.3 Experiment Tracking

Experiment tracking integrations allow developers to log hyperparameters, training metrics, model architectures, and sample predictions in real time. fastai provides built-in callbacks for major platforms including Weights & Biases (`WandbCallback`) and TensorBoard (`TensorBoardCallback`), as well as support for Azure ML, Comet, and Hugging Face Hub [fastai/callback/wandb.py](), [fastai/callback/tensorboard.py:20-46]().

For guides on setting up loggers, visualizing predictions, and tracking model artifacts, see [Experiment Tracking](#4.3).

Sources:
- [fastai/callback/wandb.py]()
- [fastai/callback/tensorboard.py:20-46]()

---

## Integration of Advanced Features

These advanced subsystems operate as modular `Callback` instances [fastai/callback/fp16.py:28]() that hook into the standard training loop of the `Learner` class. They can be composed seamlessly together—for instance, combining mixed precision training with distributed execution and remote experiment logging [nbs/20a_distributed.ipynb:644-662]().

```mermaid
graph TD
    subgraph "Execution Pipeline"
        A["Learner.fit()"] --> B["MixedPrecision<br>[fastai/callback/fp16.py:28]()"]
        B --> C["WandbCallback<br>[fastai/callback/wandb.py]()"]
        C --> D["DistributedTrainer<br>[fastai/distributed.py:144]()"]
    end
    
    class A,B,C,D bold
```

Sources:
- [fastai/callback/fp16.py:28]()
- [fastai/callback/wandb.py]()
- [fastai/distributed.py:142-144]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/_nbdev.py](fastai/_nbdev.py)
- [fastai/distributed.py](fastai/distributed.py)
- [nbs/20a_distributed.ipynb](nbs/20a_distributed.ipynb)
- [nbs/20b_tutorial.distributed.ipynb](nbs/20b_tutorial.distributed.ipynb)
- [nbs/examples/distrib_pytorch.py](nbs/examples/distrib_pytorch.py)
- [nbs/examples/distributed_app_examples.ipynb](nbs/examples/distributed_app_examples.ipynb)

</details>



This document explains how to use fastai's distributed training capabilities to leverage multiple GPUs and machines for faster model training. Distributed training in fastai is built on top of PyTorch's distributed training functionality and Hugging Face's `Accelerate` library, providing a simplified interface for users to scale their training processes.

## Overview

Fastai provides two main approaches for multi-GPU training:

1. **Data Parallel Training** - Simpler approach where a model is replicated across GPUs using `DataParallel` within a single process.
2. **Distributed Data Parallel Training** - More efficient multi-process approach that leverages PyTorch's `DistributedDataParallel` via `Accelerate`.

```mermaid
flowchart TD
    subgraph "Multi-GPU Training Approaches"
        direction TB
        A["Single Process Data Parallel"] -->|"Uses DataParallel"| C["ParallelTrainer"]
        B["Multi-Process Distributed"] -->|"Uses DistributedDataParallel"| D["DistributedTrainer"]
    end

    subgraph "Typical Usage"
        direction TB
        E["Configuration<br>accelerate config"] --> F["Context Manager<br>learn.distrib_ctx()"]
        F --> G["Training Call<br>learn.fit / fine_tune"]
    end
```

Sources: [fastai/distributed.py:26-31](), [fastai/distributed.py:142-151]()

## Quick Start Guide

To use distributed training with fastai, follow these three simple steps:

1. Install Accelerate: `pip install accelerate`
2. Configure Accelerate (either method):
   - Run `accelerate config` from command line
   - Or add this to your script:
     ```python
     from accelerate.utils import write_basic_config
     write_basic_config()
     ```
3. Wrap your training code with the distributed context manager `distrib_ctx`:
   ```python
   with learn.distrib_ctx():
       learn.fit_one_cycle(5)
   ```

Then run your script with:
```bash
accelerate launch your_script.py
```

When loading or processing data that should only happen once across all workers (e.g., downloading datasets), wrap that code with `rank0_first` [fastai/distributed.py:217-225]():

```python
from fastai.distributed import rank0_first
path = rank0_first(untar_data, URLs.IMAGEWOOF_320)
```

Sources: [fastai/distributed.py:64-76](), [fastai/distributed.py:142-151](), [fastai/distributed.py:217-225]()

## Architecture and Components

The distributed training system in fastai consists of several core classes and patching functions defined in `fastai/distributed.py`.

```mermaid
classDiagram
    class Learner {
        +to_parallel(device_ids)
        +detach_parallel()
        +parallel_ctx(device_ids)
        +to_distributed(**kwargs)
        +detach_distributed()
        +distrib_ctx(**kwargs)
    }
    
    class ParallelTrainer {
        +device_ids
        +before_fit()
        +after_fit()
    }
    
    class DistributedTrainer {
        +accelerator
        +sync_bn
        +before_fit()
        +_wrap_dl()
        +after_fit()
    }
    
    class DistributedDL {
        +dl
        +rank
        +world_size
        +_broadcast()
        +get_idxs()
        +to_detach()
    }
    
    class DataParallel {
        +module
        +reset()
    }
    
    class DistributedDataParallel {
        +module
        +reset()
    }
    
    Learner --> ParallelTrainer: adds via to_parallel
    Learner --> DistributedTrainer: adds via to_distributed
    ParallelTrainer --> DataParallel: wraps model
    DistributedTrainer --> DistributedDataParallel: wraps model
    DistributedTrainer --> DistributedDL: wraps dataloaders
```

Sources: [fastai/distributed.py:26-55](), [fastai/distributed.py:81-136](), [fastai/distributed.py:142-151]()

### Context Managers and Trainers

Fastai implements patching on `Learner` and helper callbacks to manage device distribution:

- **`ParallelTrainer`**: Automatically wraps `learn.model` in a `DataParallel` container during `before_fit` and unwraps it in `after_fit` [fastai/distributed.py:26-31](). Enabled via `Learner.to_parallel` [fastai/distributed.py:35-38]() or the context manager `parallel_ctx` [fastai/distributed.py:49-55]().
- **`DistributedTrainer`**: Integrates with Hugging Face's `Accelerator` to manage multi-process training, handling `DistributedDataParallel` model wrapping, synchronized batch normalization, and dataloader wrapping [fastai/distributed.py:142-151]().

Sources: [fastai/distributed.py:26-55](), [fastai/distributed.py:142-151]()

### Data Flow in Distributed Training

The following diagram illustrates how data flows through the system during distributed training using `DistributedDL`:

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        direction LR
        A["Raw Dataset"] --> B["TfmdDL"]
        B --> C["DistributedDL"]
        C --> D["_broadcast Indices<br>from Rank 0"]
        D --> E["Batches Split<br>by Worker Rank"]
    end

    subgraph "Training Process per Rank"
        direction TB
        E --> F["Model Forward Pass"]
        F --> G["Loss Calculation"]
        G --> H["Accelerator.backward()"]
        H --> I["Gradient Synchronization<br>across Ranks via NCCL"]
    end

    subgraph "Coordination"
        J["Rank 0 Master Process"] --> K["Logging & Metrics"]
        L["Worker Ranks"] -.-> J
    end
```

Sources: [fastai/distributed.py:81-136](), [fastai/distributed.py:142-151]()

## ParallelTrainer vs DistributedTrainer

| Feature | ParallelTrainer | DistributedTrainer |
|---------|----------------|-------------------|
| Implementation | PyTorch `DataParallel` [fastai/distributed.py:26-31]() | PyTorch `DistributedDataParallel` via `Accelerator` [fastai/distributed.py:142-151]() |
| Process Model | Single Python process, multiple threads/GPUs | Multiple independent processes, one per GPU |
| Data Loading | Single process bottleneck | `DistributedDL` partitions data per process [fastai/distributed.py:81-136]() |
| Communication | Python GIL / GPU memory copying | NCCL backend process group [fastai/distributed.py:69]() |
| Batch Normalization | Unsynchronized | Synchronizable via `sync_bn=True` [fastai/distributed.py:146-147]() |
| Recommended Use | Quick exploratory testing (2-3 GPUs) | Production or multi-node training |

Sources: [fastai/distributed.py:26-31](), [fastai/distributed.py:69](), [fastai/distributed.py:81-136](), [fastai/distributed.py:142-151]()

## The DistributedDL Class

`DistributedDL` inherits from `TfmdDL` and shards data loading across multiple processes [fastai/distributed.py:81-82]().

Key mechanisms:
- **Index Synchronization**: `get_idxs()` computes indices on all ranks, broadcasts them from rank 0 using `_broadcast()`, pads the length to be evenly divisible by `world_size`, and slices the index list for the current `rank` [fastai/distributed.py:106-114]().
- **Batch Unpadding**: `to_detach()` handles adjustment of gathered batch sizes when padding samples are added to ensure correct metric calculations [fastai/distributed.py:127-136]().

```mermaid
flowchart TD
    A["TfmdDL Source"] --> B["DistributedDL.get_idxs()"]
    B --> C["_broadcast() from Rank 0"]
    C --> D["Padding to Multiple of world_size"]
    D --> E["Slice by rank * (n_padded / world_size)"]
    E --> F["Create Batches & Iteration"]
```

Sources: [fastai/distributed.py:81-136]()

## The rank0_first Function

When initializing processes in a distributed setting, certain actions (such as downloading files via `untar_data`) must only run once to avoid file corruption or race conditions. `rank0_first` executes the function on rank 0 first, hits a barrier, and then runs on remaining ranks [fastai/distributed.py:217-225]().

```python
def rank0_first(func, *args, **kwargs):
    """Execute `func` in the Rank-0 process first, then in other ranks in parallel."""
    if args or kwargs: func = partial(func, *args, **kwargs)
    dummy_l = Learner(DataLoaders(device='cpu'), nn.Linear(1,1), loss_func=lambda: 0)
    with dummy_l.distrib_ctx():
        if not rank_distrib(): res = func()
        distrib_barrier()
        if rank_distrib(): res = func()
    return res
```

Sources: [fastai/distributed.py:217-225]()

## Synchronizing Batch Normalization

When scaling across multiple GPUs, standard `BatchNorm` layers compute statistics local to each device, degrading performance for small per-gpu batch sizes. `DistributedTrainer` accepts a `sync_bn` parameter which automatically replaces standard batch normalization modules with `nn.SyncBatchNorm` [fastai/distributed.py:146-147]().

```python
with learn.distrib_ctx(sync_bn=True):
    learn.fit_one_cycle(5)
```

Sources: [fastai/distributed.py:146-147]()

Sources: [fastai/distributed.py:26-151](), [fastai/distributed.py:217-225]()

---

# Page: Mixed Precision Training

# Mixed Precision Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/channelslast.py](fastai/callback/channelslast.py)
- [fastai/callback/fp16.py](fastai/callback/fp16.py)
- [fastai/callback/training.py](fastai/callback/training.py)
- [fastai/fp16_utils.py](fastai/fp16_utils.py)
- [nbs/18_callback.fp16.ipynb](nbs/18_callback.fp16.ipynb)
- [nbs/18a_callback.training.ipynb](nbs/18a_callback.training.ipynb)
- [nbs/examples/app_examples.ipynb](nbs/examples/app_examples.ipynb)

</details>



## Purpose and Scope

This page documents fastai's support for mixed precision training (FP16 and BF16), channels-last memory formats for accelerated tensor operations, and advanced training callbacks like gradient accumulation and gradient clipping. It covers the core implementation details within `fastai/callback/fp16.py`, `fastai/callback/channelslast.py`, and `fastai/callback/training.py`, detailing how PyTorch's Automatic Mixed Precision (AMP) and custom utility functions are integrated into the `Learner` training loop.

For distributed multi-GPU training options, see [Distributed Training](#4.1).

---

## Why Use Mixed Precision Training?

Mixed precision training combines 16-bit and 32-bit floating-point representations to maximize hardware efficiency without sacrificing model accuracy. The key benefits include:

1. **Reduced Memory Footprint**: Storing activations and weights in 16-bit format (`torch.float16` or `torch.bfloat16`) cuts memory consumption by roughly half compared to `torch.float32`.
2. **Hardware Acceleration**: Modern GPUs feature specialized tensor cores (such as NVIDIA Volta, Turing, Ampere, and newer architectures) designed to execute 16-bit matrix multiplications significantly faster than 32-bit counterparts.
3. **Larger Batch Sizes**: The reduced memory usage enables larger batch sizes per GPU, which can improve statistical efficiency and convergence rates.

Sources: [nbs/18_callback.fp16.ipynb:85-107](), [fastai/callback/fp16.py:25-49]()

---

## Understanding Precision Formats

### FP16 (Half Precision)

FP16 represents floating-point numbers using 16 bits: 1 sign bit, 5 exponent bits, and 10 fraction bits. While it saves memory, its limited exponent range and precision offset can cause underflow or overflow during backpropagation.

```mermaid
flowchart LR
    subgraph "FP16Format"
        S["Sign:1"] --- E["Exponent:5"] --- F["Fraction:10"]
    end
```

Sources: [nbs/18_callback.fp16.ipynb:110-128](), [fastai/callback/fp16.py:19-22]()

### BF16 (Brain Floating Point)

BF16 allocates bits differently: 1 sign bit, 8 exponent bits (matching FP32), and 7 fraction bits. By retaining the exact dynamic range of FP32, BF16 avoids most overflow and underflow issues, eliminating the need for gradient scaling.

```mermaid
flowchart LR
    subgraph "BF16Format"
        S["Sign:1"] --- E["Exponent:8"] --- F["Fraction:7"]
    end
```

Sources: [nbs/18_callback.fp16.ipynb:188-201](), [fastai/callback/fp16.py:19-23]()

---

## Implementation: `MixedPrecision` and AMP Callbacks

Fastai implements native mixed precision training via the `MixedPrecision` callback, which wraps PyTorch's `autocast` and `GradScaler` utilities (`[fastai/callback/fp16.py:25-71]()`).

```mermaid
classDiagram
    class Callback {
        +before_fit()
        +before_batch()
        +after_pred()
        +after_loss()
        +before_backward()
        +before_step()
        +after_step()
        +after_fit()
    }
    
    class MixedPrecision {
        +order: int = 10
        +amp_mode: AMPMode
        -autocast
        -scaler: GradScaler
        -scales: L()
        +before_fit()
        +before_batch()
        +after_pred()
        +after_loss()
        +before_backward()
        +before_step()
        +after_step()
        +after_fit()
    }
    
    class AMPMode {
        <<enumeration>>
        FP16: 'fp16'
        BF16: 'bf16'
    }
    
    Callback <|-- MixedPrecision
    MixedPrecision -- AMPMode
```

### Execution Flow in Training

The `MixedPrecision` callback intercepts key training loop events:

1. `before_fit`: Determines precision (`torch.float16` or `torch.bfloat16`), checks GPU support for `bfloat16`, instantiates `autocast('cuda', dtype=dtype)` and `GradScaler('cuda', **self.kwargs)` (disabled for BF16) (`[fastai/callback/fp16.py:37-49]()`).
2. `before_batch`: Enters the `autocast` context manager (`[fastai/callback/fp16.py:50]()`).
3. `after_pred`: Casts model predictions back to float using `to_float` (`[fastai/callback/fp16.py:51-52]()`).
4. `after_loss`: Exits the `autocast` context manager (`[fastai/callback/fp16.py:53]()`).
5. `before_backward`: Scales the loss via `self.scaler.scale(self.loss_grad)` to prevent underflow (`[fastai/callback/fp16.py:54]()`).
6. `before_step`: Invokes `self.scaler.step(self)` using a fake optimizer structure to detect gradient overflow, raising `CancelStepException()` if gradients overflow (`[fastai/callback/fp16.py:55-60]()`).
7. `after_step`: Updates the `GradScaler` factor (`[fastai/callback/fp16.py:61]()`).

Sources: [fastai/callback/fp16.py:25-71]()

### Learner Extension Methods

Fastai adds patch methods to `Learner` for toggling precision modes (`[fastai/callback/fp16.py:72-90]()`):
- `Learner.to_fp16(**kwargs)`: Adds the `MixedPrecision` callback configured for FP16 (`[fastai/callback/fp16.py:73-77]`).
- `Learner.to_bf16()`: Adds `MixedPrecision` configured with `AMPMode.BF16` (`[fastai/callback/fp16.py:80-83]()`).
- `Learner.to_fp32()`: Removes the `MixedPrecision` callback (`[fastai/callback/fp16.py:86-89]()`).

Sources: [fastai/callback/fp16.py:72-90]()

---

## Channels Last Training (`ChannelsLast`)

To further accelerate convolutional operations on compatible hardware, fastai provides the `ChannelsLast` callback (`[fastai/callback/channelslast.py:17-22]()`).

```mermaid
flowchart TD
    subgraph "ChannelsLastWorkflow"
        A["Learner Initialization"] --> B["Add ChannelsLast Callback (order=-1)"]
        B --> C["Model Converted to torch.channels_last"]
        C --> D["Inputs Configured to channels_last"]
        D --> E["Combined with MixedPrecision via to_channelslast()"]
    end
```

### Key Functions and Methods
- `ChannelsLast`: A `Callback` with `order = -1` that shifts the model memory layout to `torch.channels_last` prior to any model modification hooks (`[fastai/callback/channelslast.py:17-22]()`).
- `Learner.to_channelslast(use_amp=True, amp_mode=AMPMode.FP16, **kwargs)`: Automatically adds both `ChannelsLast` and `MixedPrecision` callbacks to the `Learner` (`[fastai/callback/channelslast.py:24-36]()`).
- `Learner.to_contiguous(to_fp32=False)`: Reverts the model layout to `torch.contiguous_format` and optionally removes precision callbacks (`[fastai/callback/channelslast.py:38-45]()`).

Sources: [fastai/callback/channelslast.py:1-45]()

---

## Gradient Accumulation and Clipping (`GradientAccumulation`, `GradientClip`)

Training callbacks in `fastai/callback/training.py` interact directly with mixed precision steps and order of execution.

```mermaid
flowchart TD
    subgraph "TrainingCallbackExecution"
        direction TB
        GA["GradientAccumulation<br>order = MixedPrecision.order - 4"] --> MP["MixedPrecision<br>order = 10"]
        MP --> GC["GradientClip<br>order = MixedPrecision.order + 1"]
    end
```

### Key Classes
- `GradientAccumulation`: Accumulates gradients across multiple micro-batches before triggering an optimizer step. It runs at `MixedPrecision.order - 4` and modifies `self.learn.loss_grad` based on batch sizes and `n_acc` (`[fastai/callback/training.py:25-37]()`).
- `GradientClip`: Clips the gradient norm right before the optimizer step. It runs at `MixedPrecision.order + 1` and calls `nn.utils.clip_grad_norm_` (`[fastai/callback/training.py:39-44]()`).
- `BnFreeze`: Freezes moving average statistics in non-trainable batch normalization layers during training (`[fastai/callback/training.py:56-60]()`).

Sources: [fastai/callback/training.py:8-60]()

---

## Legacy / Non-Native Mixed Precision

For legacy environments or custom low-level control, fastai retains `NonNativeMixedPrecision` and helper utilities in `fastai/callback/fp16.py` and `fastai/fp16_utils.py`:
- `get_master(opt, flat_master=False)`: Extracts FP32 master weights from model parameters (`[fastai/callback/fp16.py:98-113]()`).
- `to_master_grads(model_pgs, master_pgs, flat_master)`: Copies gradients from FP16 model parameters to FP32 master parameters (`[fastai/callback/fp16.py:116-124]()`).
- `to_model_params(model_pgs, master_pgs, flat_master)`: Copies updated FP32 master weights back to FP16 model parameters (`[fastai/callback/fp16.py:126-134]()`).
- `test_overflow(x)` and `grad_overflow(pgs)`: Detects whether FP16 gradients have exploded to `NaN` or `inf` (`[fastai/callback/fp16.py:136-147]()`).

Sources: [fastai/callback/fp16.py:98-161](), [fastai/fp16_utils.py:1-181]()

---

## Troubleshooting

1. **Gradient Overflow and NaNs**: If training diverges with `NaN` losses under FP16, ensure loss scaling is active or switch to BF16 if hardware permits (`[nbs/18_callback.fp16.ipynb:133-134]()`, `[fastai/callback/fp16.py:37-47]()`).
2. **Callback Ordering Conflicts**: Custom gradient scaling or clipping callbacks must respect `MixedPrecision.order = 10` to ensure gradients are scaled before clipping and unscaled before the optimizer step (`[fastai/callback/fp16.py:28]()`, `[fastai/callback/training.py:27-41]()`).
3. **Hardware Compatibility**: Verify `torch.cuda.is_bf16_supported()` before enabling `AMPMode.BF16`, as it requires Ampere or newer NVIDIA GPUs (`[fastai/callback/fp16.py:38-41]()`).

Sources: [nbs/18_callback.fp16.ipynb:133-134](), [fastai/callback/fp16.py:28-41](), [fastai/callback/training.py:27-41]()

---

# Page: Experiment Tracking

# Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/azureml.py](fastai/callback/azureml.py)
- [fastai/callback/captum.py](fastai/callback/captum.py)
- [fastai/callback/comet.py](fastai/callback/comet.py)
- [fastai/callback/preds.py](fastai/callback/preds.py)
- [fastai/callback/tensorboard.py](fastai/callback/tensorboard.py)
- [fastai/callback/wandb.py](fastai/callback/wandb.py)
- [nbs/70_callback.wandb.ipynb](nbs/70_callback.wandb.ipynb)
- [nbs/70a_callback.tensorboard.ipynb](nbs/70a_callback.tensorboard.ipynb)
- [nbs/70c_callback.captum.ipynb](nbs/70c_callback.captum.ipynb)
- [nbs/70d_callback.comet.ipynb](nbs/70d_callback.comet.ipynb)
- [nbs/74_huggingface.ipynb](nbs/74_huggingface.ipynb)
- [nbs/images/hf_hub_fastai.png](nbs/images/hf_hub_fastai.png)
- [nbs/images/hf_model_card.png](nbs/images/hf_model_card.png)

</details>



## Purpose and Overview

This page documents fastai's experiment tracking and model monitoring capabilities. This system enables monitoring, visualizing, and comparing training metrics, hyperparameters, model predictions, and artifacts across multiple platforms. Experiment tracking and interpretation in fastai are implemented primarily as callbacks and utility modules that integrate with external services and tools: Weights & Biases (W&B), TensorBoard, Comet, Azure ML, Captum (for model attribution/interpretation), and Hugging Face Hub (for model sharing).

Experiment tracking in fastai allows you to:
- Log metrics, losses, and hyperparameters during training (`[fastai/callback/wandb.py:110-124]`, `[fastai/callback/tensorboard.py:66-73]`, `[fastai/callback/comet.py:55-64]`, `[fastai/callback/azureml.py:48-67]()`)
- Visualize model predictions on sample data (`[fastai/callback/wandb.py:90-107]`, `[fastai/callback/tensorboard.py:74-81]()`)
- Track datasets, model checkpoints, and assets as artifacts (`[fastai/callback/wandb.py:12-16]`, `[fastai/callback/comet.py:74-87]()`)
- Perform model interpretability analysis using integrated gradient and attribution methods (`[fastai/callback/captum.py:34-114]()`)
- Share and load trained `Learner` instances directly via the Hugging Face Hub (`[nbs/74_huggingface.ipynb]()`)

Sources: `[fastai/callback/wandb.py:21-144]()`, `[fastai/callback/tensorboard.py:49-84]()`, `[fastai/callback/comet.py:20-88]()`, `[fastai/callback/azureml.py:15-72]`, `[fastai/callback/captum.py:34-114]()`

---

## Architecture and Integration

Experiment tracking in fastai is implemented through the callback system, hooking into training loop events such as `before_fit`, `after_batch`, `after_epoch`, and `after_fit`.

```mermaid
graph TD
    subgraph "fastai Training Loop"
        learner["Learner"]
        fit["fit / fine_tune"]
        cb_system["Callback System"]
    end

    subgraph "Experiment Tracking Callbacks"
        wandb_cb["WandbCallback"]
        tb_cb["TensorBoardCallback"]
        tb_proj["TensorBoardProjectorCallback"]
        comet_cb["CometCallback"]
        azure_cb["AzureMLCallback"]
    end
    
    subgraph "External Services"
        wandb["Weights & Biases Cloud"]
        tb["TensorBoard UI"]
        comet["Comet.ml Platform"]
        azure["Azure ML Run Context"]
    end
    
    learner --> fit
    fit --> cb_system
    cb_system --> wandb_cb
    cb_system --> tb_cb
    cb_system --> tb_proj
    cb_system --> comet_cb
    cb_system --> azure_cb
    
    wandb_cb --> wandb
    tb_cb --> tb
    tb_proj --> tb
    comet_cb --> comet
    azure_cb --> azure
    
    class learner,cb_system,wandb_cb,tb_cb,comet_cb,azure_cb important
```

Sources: `[fastai/callback/wandb.py:21-144]()`, `[fastai/callback/tensorboard.py:21-97]()`, `[fastai/callback/comet.py:20-93]()`, `[fastai/callback/azureml.py:15-72]()`

```mermaid
sequenceDiagram
    participant Learner as Learner
    participant CB as Callback (Wandb/TensorBoard/Comet/AzureML)
    participant Service as External Platform
    
    Learner->>CB: before_fit()
    CB->>Service: Initialize run / log architecture & config
    
    loop Each Batch
        Learner->>CB: before_batch() / after_batch()
        CB->>Service: log training loss & optimizer hypers
    end
    
    loop Each Epoch
        Learner->>CB: after_epoch()
        CB->>Service: log validation metrics & prediction samples
    end
    
    Learner->>CB: after_fit()
    CB->>Service: log model checkpoints / finalize session
```

Sources: `[fastai/callback/wandb.py:54-144]()`, `[fastai/callback/tensorboard.py:55-84]()`, `[fastai/callback/comet.py:30-91]()`, `[fastai/callback/azureml.py:37-67]()`

---

## Weights & Biases Integration

Weights & Biases (W&B) provides comprehensive tracking via `WandbCallback`.

### Setup and Configuration

```python
import wandb
from fastai.callback.wandb import *

wandb.init(project="my_project")
learn = vision_learner(dls, resnet34, cbs=WandbCallback(log="all", log_model=True))
learn.fit_one_cycle(5)
```

### WandbCallback Implementation

`WandbCallback` inherits from `Callback` and sets `remove_on_fetch, order = True, Recorder.order+1` `[fastai/callback/wandb.py:22-24]`. During `before_fit`, it checks that `wandb.run` is initialized, gathers configuration arguments via `self.learn.gather_args()`, calls `wandb.watch` if `log` is specified, logs datasets if `log_dataset` is enabled, and sets up validation prediction fetching `[fastai/callback/wandb.py:54-107]()`.

During `after_batch`, it logs `train_loss`, `raw_loss`, optimizer hyperparameters (`self.opt.hypers`), and training throughput (`train_samples_per_sec`) `[fastai/callback/wandb.py:110-122]()`.

Sources: `[fastai/callback/wandb.py:21-144]()`

---

## TensorBoard Integration

TensorBoard integration is powered by `TensorBoardCallback` and `TensorBoardProjectorCallback` subclassing `TensorBoardBaseCallback` `[fastai/callback/tensorboard.py:21-97]()`.

### Features & Callbacks

- `TensorBoardCallback`: Logs scalar training losses and hyperparameter updates in `after_batch` `[fastai/callback/tensorboard.py:66-70]()`, validation metrics in `after_epoch` `[fastai/callback/tensorboard.py:71-73]()`, and optionally traces the model computation graph during `before_fit` `[fastai/callback/tensorboard.py:55-64]()`.
- `TensorBoardProjectorCallback`: Extracts high-dimensional image or text embedding features during inference validation to visualize clusters in the TensorBoard Projector space `[fastai/callback/tensorboard.py:86-100]()`.
- `projector_word_embeddings`: Helper function to extract embedding weights directly from language model layers (such as `AWD_LSTM` or Hugging Face transformers) along with their vocabularies `[fastai/callback/tensorboard.py:137-150]()`.

Sources: `[fastai/callback/tensorboard.py:21-150]()`

---

## Comet Integration

Comet.ml integration is implemented via `CometCallback` `[fastai/callback/comet.py:20-93]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Comet.ml Tracking"
        CometDesc["CometCallback"]
        InitStep["before_fit(): comet_ml.Experiment()"]
        BatchStep["after_batch(): log_metric(batch__smooth_loss)"]
        EpochStep["after_epoch(): log_metric(epoch__*)"]
        AssetStep["after_epoch(): log_asset(model.pth)"]
    end

    subgraph "Code Entity Space: fastai/callback/comet.py"
        CometCallbackClass["class CometCallback(Callback)<br>[fastai/callback/comet.py:20-94]"]
        BeforeFit["before_fit() <br>[fastai/callback/comet.py:30-54]"]
        AfterBatch["after_batch() <br>[fastai/callback/comet.py:55-64]"]
        AfterEpoch["after_epoch() <br>[fastai/callback/comet.py:65-87]"]
        AfterFit["after_fit() <br>[fastai/callback/comet.py:89-94]"]
    end

    CometDesc --> CometCallbackClass
    InitStep --> BeforeFit
    BatchStep --> AfterBatch
    EpochStep --> AfterEpoch
    AssetStep --> AfterEpoch
```

Sources: `[fastai/callback/comet.py:20-93]()`

### Usage Example

```python
from fastai.callback.comet import CometCallback

comet_cb = CometCallback(project_name='my_fastai_project')
learn = vision_learner(dls, resnet34, cbs=comet_cb)
learn.fit_one_cycle(3)
```

Sources: `[fastai/callback/comet.py:20-93]()`, `[nbs/70d_callback.comet.ipynb:133-146]()`

---

## Azure ML Integration

`AzureMLCallback` logs metrics, model architecture summaries, and parameters to an active Azure ML `Run` context `[fastai/callback/azureml.py:15-72]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Azure ML Logging"
        AzureDesc["AzureMLCallback"]
        AzureInit["Run.get_context()"]
        AzureBatch["Log batch loss and hyperparameters"]
        AzureEpoch["Log validation metrics & elapsed seconds"]
    end

    subgraph "Code Entity Space: fastai/callback/azureml.py"
        AzureClass["class AzureMLCallback(Callback)<br>[fastai/callback/azureml.py:15-72]"]
        InitMethod["__init__()<br>[fastai/callback/azureml.py:25-35]"]
        BatchMethod["after_batch()<br>[fastai/callback/azureml.py:48-55]"]
        EpochMethod["after_epoch()<br>[fastai/callback/azureml.py:57-66]"]
        LogHelper["_log()<br>[fastai/callback/azureml.py:68-72]"]
    end

    AzureDesc --> AzureClass
    AzureInit --> InitMethod
    AzureBatch --> BatchMethod
    AzureEpoch --> EpochMethod
    BatchMethod --> LogHelper
    EpochMethod --> LogHelper
```

Sources: `[fastai/callback/azureml.py:15-72]()`

---

## Captum Model Interpretation

fastai integrates PyTorch's Captum library via the `CaptumInterpretation` class and `.insights()` method `[fastai/callback/captum.py:34-114]()`. It supports attribution metrics such as Integrated Gradients (`IG`), Noise Tunnel (`NT`), and Occlusion (`Occl`).

```python
from fastai.callback.captub import CaptualInterpretation # (or captum import)
ci = CaptumInterpretation(learn)
ci.visualize(inp, metric='IG')
```

Sources: `[fastai/callback/captum.py:34-114]()`

---

## Hugging Face Hub Integration

fastai provides direct integration with the Hugging Face Hub via `push_to_hub_fastai` and `from_pretrained_fastai` utilities, allowing users to share entire `Learner` instances (including model weights, architecture, and preprocessing pipelines) as Git-versioned repositories on the Hub `[nbs/74_huggingface.ipynb]()`.

```python
from huggingface_hub import push_to_hub_fastai, from_pretrained_fastai

# Push learner to hub
push_to_hub_fastai(learner=learn, repo_id="username/my-fastai-learner")

# Load learner back from hub
learner = from_pretrained_fastai("username/my-fastai-learner")
```

Sources: `[nbs/74_huggingface.ipynb:128-170]()`

---

## Callback Implementation Details

```mermaid
classDiagram
    class Callback {
        +before_fit()
        +after_fit()
        +before_epoch()
        +after_epoch()
        +before_batch()
        +after_batch()
    }
    
    class WandbCallback {
        +before_fit()
        +after_batch()
        +after_epoch()
        +log_predictions()
    }
    
    class TensorBoardBaseCallback {
        +after_pred()
        +after_validate()
        +after_fit()
    }
    
    class TensorBoardCallback {
        +before_fit()
        +after_batch()
        +after_epoch()
    }
    
    class CometCallback {
        +before_fit()
        +after_batch()
        +after_epoch()
        +after_fit()
    }
    
    class AzureMLCallback {
        +before_fit()
        +after_batch()
        +after_epoch()
    }
    
    Callback <|-- WandbCallback
    Callback <|-- TensorBoardBaseCallback
    TensorBoardBaseCallback <|-- TensorBoardCallback
    Callback <|-- CometCallback
    Callback <|-- AzureMLCallback
```

Sources: `[fastai/callback/wandb.py:22-144]()`, `[fastai/callback/tensorboard.py:21-97]()`, `[fastai/callback/comet.py:20-93]()`, `[fastai/callback/azureml.py:15-72]()`

---

## Comparison of Tracking Options

| Feature | Weights & Biases | TensorBoard | Comet.ml | Azure ML | Hugging Face Hub |
|---------|-----------------|-------------|----------|----------|------------------|
| Target | Cloud / Wandb API | Local Files | Cloud / Comet API | Azure Cloud | Model Repository |
| Model Artifacts | Yes (Artifacts) | Graph / Checkpoints | Yes (Assets) | Outputs Folder | Full Learner PKL |
| Hyperparameters | Automatic | Automatic | Automatic | Automatic | Model Card / Config |
| Model Sharing | Public/Private Cloud | Manual | Public/Private Cloud | Azure Workspace | Hugging Face Hub |

Sources: `[fastai/callback/wandb.py:21-144]()`, `[fastai/callback/tensorboard.py:21-97]()`, `[fastai/callback/comet.py:20-93]()`, `[fastai/callback/azureml.py:15-72]`, `[nbs/74_huggingface.ipynb]()`

---

## Summary

fastai provides flexible, callback-driven experiment tracking and model management across all major machine learning platforms. Whether utilizing cloud-hosted suites like Weights & Biases, Comet, and Azure ML, local monitoring with TensorBoard, explainability via Captum, or collaborative sharing via Hugging Face Hub, the architecture integrates seamlessly into the standard `Learner` and `fit` lifecycle.

Sources: `[fastai/callback/wandb.py:21-144]()`, `[fastai/callback/tensorboard.py:21-97]()`, `[fastai/callback/comet.py:20-94]`, `[fastai/callback/azureml.py:15-72]`, `[fastai/callback/captum.py:34-115]`, `[nbs/74_huggingface.ipynb]()`

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/rsync-tst.yml](.github/workflows/rsync-tst.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [nbs/dev-setup.ipynb](nbs/dev-setup.ipynb)

</details>



This page provides an overview of the development and contribution workflow for the fastai codebase. fastai utilizes a notebook-driven development model powered by nbdev, where code, documentation, and tests are maintained in Jupyter notebooks and synchronized with Python modules [.github/workflows/main.yml:1-63](), [CONTRIBUTING.md:45-54](). 

As a parent page, this document summarizes the core contribution workflows and links to specialized child pages for deep technical details.

## Notebook-First Development and Workflow

fastai development revolves around writing literate code inside Jupyter notebooks located in the `nbs/` directory. Developers implement features, document them with Markdown, and write integrated unit tests within the same notebooks. The `nbdev` toolchain then exports these notebooks into Python modules under the `fastai/` package, synchronizes version numbers, and builds the documentation site [CONTRIBUTING.md:45-54](), [nbs/dev-setup.ipynb:83-117]().

To maintain cleanliness and prevent merge conflicts caused by execution counts and output states, developers install git hooks using `nbdev-install-hooks` [CONTRIBUTING.md:47-48](). Code changes made in notebooks are translated to the library via `nbdev-export`, while library changes can sync back via `nbdev-update` [CONTRIBUTING.md:49-50]().

Title: Notebook-First Development Workflow and Code Entities
```mermaid
flowchart TD
    Notebooks["nbs/dev-setup.ipynb"] -->|"nbdev_export"| PythonModules["fastai/"]
    Notebooks -->|"nbdev_test"| TestRunner["nbdev-test"]
    WorkflowFile[".github/workflows/main.yml"] -->|"triggers"| TestRunner
    DocsWorkflow[".github/workflows/docs.yml"] -->|"deploys"| DocsSite["docs.fast.ai"]
```
Sources: [.github/workflows/main.yml:19-63](), [.github/workflows/docs.yml:1-22](), [CONTRIBUTING.md:45-54](), [nbs/dev-setup.ipynb:1-169]()

For comprehensive details on environment setup, git workflows, coding style rules, and performance guidelines, see [Developer Guides and Style](#5.3).

## CI/CD and Testing

Continuous Integration (CI) for fastai is handled via GitHub Actions, validating pull requests and main branch pushes across multiple Python environments [/.github/workflows/main.yml:1-14](). The test suite executes parallelized notebook tests using `nbdev-test` configured with matrix dimensions across Python versions `3.11`, `3.12`, and `3.13` [.github/workflows/main.yml:25-28, 62](). 

Test data is automatically downloaded and cached using `fastai-test-data-v3` to optimize CI execution speed [.github/workflows/main.yml:46-60](). Documentation deployments are managed via dedicated workflows syncing generated HTML to production servers [.github/workflows/docs.yml:1-22]().

Title: CI Pipeline and Test Infrastructure
```mermaid
flowchart TD
    PR[".github/workflows/main.yml"] -->|"Matrix Py 3.11-3.13"| MatrixJob["test-notebooks"]
    MatrixJob -->|"Cache Check"| CacheSetup[".fastai/data"]
    MatrixJob -->|"Execute"| TestCmd["nbdev-test --n-workers 3"]
    PushTrigger[".github/workflows/docs.yml"] -->|"RSync Deployment"| DocServer["docs.fast.ai"]
```
Sources: [.github/workflows/main.yml:1-63](), [.github/workflows/docs.yml:1-22]()

For deep dives into the CI runner configuration, test utilities, and data caching mechanics, see [CI/CD and Testing](#5.1).

## Configuration and Version Management

Project metadata, package dependencies, development requirements, and build options are centrally managed in configuration settings [pyproject.toml:1-45](). Version numbers are tracked across configuration files and package initializers, while `_modidx` files maintain module-to-documentation mapping links for `nbdev` [pyproject.toml:1-45]().

Releases and package updates follow structured version increments alongside detailed entries in `CHANGELOG.md` [CONTRIBUTING.md:1-64]().

Title: Configuration and Settings Mapping
```mermaid
flowchart TD
    ConfigFile["pyproject.toml"] -->|"reads settings"| BuildTools["nbdev"]
    ConfigFile -->|"defines dependencies"| PipInstall["pip install .[dev]"]
    ConfigFile -->|"generates"| ModIdx["_modidx.py"]
```
Sources: [pyproject.toml:1-45](), [.github/workflows/main.yml:44]()

For complete documentation on configuration structures, `_modidx` generation, versioning policies, and Quarto documentation settings, see [Configuration and Version Management](#5.2).

## Developer Guides and Style

Contributing to fastai requires adherence to specific design patterns, naming conventions, and style guidelines tailored for numerical and interactive programming [CONTRIBUTING.md:1-84](). New contributors are encouraged to start by adding tests, improving documentation, or addressing open issues before proposing broad architectural changes [CONTRIBUTING.md:16-44]().

Development requires setting up a local clone, installing development extras (`.[dev]`), and configuring `gh` command-line tools for pull request management [.github/workflows/main.yml:44](), [nbs/dev-setup.ipynb:55-102]().

Title: Developer Environment Setup Flow
```mermaid
flowchart TD
    RepoClone["git clone fastai"] -->|"pip install -e .[dev]"| EnvReady["Development Environment"]
    EnvReady -->|"nbdev-install-hooks"| GitHooks["Git Clean Hooks"]
    EnvReady -->|"nbs/dev-setup.ipynb"| GitHubCLI["gh pr create"]
```
Sources: [CONTRIBUTING.md:1-84](), [nbs/dev-setup.ipynb:50-120]()

For step-by-step installation instructions, git workflow guides, abbreviations, and coding style policies, see [Developer Guides and Style](#5.3).

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/rsync-tst.yml](.github/workflows/rsync-tst.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [fastai/test_utils.py](fastai/test_utils.py)
- [nbs/97_test_utils.ipynb](nbs/97_test_utils.ipynb)
- [nbs/98_test_model_export.ipynb](nbs/98_test_model_export.ipynb)

</details>



This page documents the Continuous Integration, Continuous Deployment (CI/CD), and testing infrastructure for the fastai library. It covers the automated testing systems, test organization, deployment processes, and built-in test utilities (`fastai.test_utils`) used to maintain code quality and reliability.

## Overview

The fastai library uses GitHub Actions for continuous integration and deployment. The CI/CD infrastructure ensures code quality, validates notebook-to-code synchronization via `nbdev`, tests across multiple Python versions (3.11, 3.12, 3.13), and automates documentation deployment.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        PR["PullRequestOrPush"]
        CI["GitHubActionsCI"]
        Tests["NotebookTests"]
    end

    subgraph "CodeEntitySpace"
        MainYml[".github/workflows/main.yml"]
        TestDbunch["synth_dbunch"]
        TestModel["RegModel"]
        TestLearner["synth_learner"]
        TestCmd["nbdev-test"]
    end

    PR --> CI
    CI --> MainYml
    MainYml --> TestCmd
    TestCmd --> TestDbunch
    TestDbunch --> TestModel
    TestModel --> TestLearner
```

Sources: [.github/workflows/main.yml:1-63](), [.github/workflows/docs.yml:1-22](), [fastai/test_utils.py:23-45]()

## Continuous Integration System

### Main CI Workflow

The main CI workflow (`.github/workflows/main.yml`) is triggered by pull requests, pushes to `main`, and manual workflow dispatches. It runs tests across a matrix of Python versions and notebook segments.

```mermaid
flowchart LR
    subgraph "main_yml"
        direction TB
        Trigger["WorkflowTrigger"]
        Checkout["actions/checkout@v7"]
        SetupPython["actions/setup-python@v7"]
        InstallDeps["PipInstallDependencies"]
        CacheCheck["actions/cache@v6"]
        Download["DownloadTestData"]
        TestNB["nbdev-test"]
    end
    
    Trigger --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> CacheCheck
    CacheCheck --> Download
    Download --> TestNB
```

Sources: [.github/workflows/main.yml:1-63]()

### Workflow Configuration & Matrix

The CI splits the test suite using a strategy matrix across Python versions (`3.11`, `3.12`, `3.13`) and notebook decimal/unit ranges (`[0-2]`, `[3-5]`, `[6-9]`).

| Matrix Parameter | Values |
|------------------|--------|
| `py` | `["3.11", "3.12", "3.13"]` |
| `nb_dec` | `['[0-2]','[3-5]','[6-9]']` |
| `nb_unit` | `['[0-2]','[3-5]','[6-9]']` |

Sources: [.github/workflows/main.yml:24-28]()

## Test Data Management and Caching

Test datasets required by notebooks are cached or downloaded automatically via `actions/cache@v6` and custom download scripts.

```mermaid
flowchart LR
    subgraph "TestDataFlow"
        Start["StartTestingJob"]
        Cache["actions/cache@v6"]
        Hit{"CacheHit"}
        Download["DownloadTestdataPy"]
        Extract["TarExtractData"]
        Run["nbdev-test"]
    end
    
    Start --> Cache
    Cache --> Hit
    Hit -->|No| Download
    Download --> Extract
    Extract --> Run
    Hit -->|Yes| Run
```

Sources: [.github/workflows/main.yml:46-62]()

## Documentation Deployment

Documentation is deployed to GitHub Pages and DreamHost servers via Quarto workflows [`.github/workflows/docs.yml`].

```mermaid
flowchart TD
    subgraph "DocsWorkflow"
        Push["PushToMainOrDispatch"]
        Job["DeployJob"]
        Action["AnswerDotAI/workflows/quarto-rsync3@master"]
        Server["DreamHostServer"]
    end
    
    Push --> Job
    Job --> Action
    Action --> Server
```

Sources: [.github/workflows/docs.yml:1-22]()

## Test Utilities (`fastai.test_utils`)

Fastai provides test utilities in `fastai/test_utils.py` (sourced from `nbs/97_test_utils.ipynb`) to facilitate testing training loops, custom callbacks, and system diagnostics.

```mermaid
flowchart LR
    subgraph "TestingAndDiagnostics"
        ShowInstall["show_install"]
        VerboseCb["VerboseCallback"]
        TestUtils["fastai/test_utils.py"]
        Notebook97["nbs/97_test_utils.ipynb"]
    end

    Notebook97 --> TestUtils
    TestUtils --> ShowInstall
    TestUtils --> VerboseCb
```

Sources: [fastai/test_utils.py:1-169](), [nbs/97_test_utils.ipynb:1-520]()

### Key Test Functions and Classes

- `synth_dbunch(a=2, b=3, bs=16, n_train=10, n_valid=2, cuda=False)`: Creates a synthetic `DataLoaders` object using `TensorDataset` for quick regression testing. [fastai/test_utils.py:23-32]()
- `RegModel`: A lightweight PyTorch `Module` with parameters `a` and `b` used to test linear regression loss optimization. [fastai/test_utils.py:35-37]()
- `synth_learner(...)`: Instantiates a `Learner` configured with `synth_dbunch`, `RegModel`, `MSELossFlat`, and `SGD`. [fastai/test_utils.py:40-45]()
- `VerboseCallback`: A subclass of `Callback` that prints each event name called during training phases. [fastai/test_utils.py:48-52]()
- `show_install(show_nvidia_smi:bool=False)`: Prints detailed user environment diagnostics including software versions, GPU availability, and hardware paths. [fastai/test_utils.py:79-169]()

Sources: [fastai/test_utils.py:23-169]()

## Notebook Export and Testing Workflow (`nbdev`)

Development in fastai follows an `nbdev` notebook-driven workflow:

1. **Editing Notebooks**: Changes are made in Jupyter notebooks under `nbs/`.
2. **Exporting Code**: Notebook cells marked with `#| export` are exported to library modules via `nbdev-export`.
3. **Local Testing**: Developers run parallelized tests locally using `nbdev-test`.
4. **Git Hooks**: Pre-commit hooks (`nbdev-install-hooks`) strip notebook metadata to prevent merge conflicts.

Sources: [CONTRIBUTING.md:45-54]()

---

# Page: Configuration and Version Management

# Configuration and Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [disabled/70b_callback.neptune.ipynb](disabled/70b_callback.neptune.ipynb)
- [fastai/__init__.py](fastai/__init__.py)
- [fastai/_modidx.py](fastai/_modidx.py)
- [nbs/_quarto.yml](nbs/_quarto.yml)
- [nbs/sidebar.yml](nbs/sidebar.yml)
- [pyproject.toml](pyproject.toml)

</details>



This leaf page documents how configuration settings, packaging metadata, module indexing (`_modidx`), versioning policies, changelogs, and documentation configurations are structured and managed across the fastai codebase.

---

## 1. Project Configuration and Metadata (`pyproject.toml`)

Project packaging, build systems, dependencies, and development tools are centrally managed via `pyproject.toml` [pyproject.toml:1-46](). 

The file defines:
- **Build System**: Uses `setuptools` with `requires = ["setuptools>=77"]` and build backend `"setuptools.build_meta"` [pyproject.toml:1-3]().
- **Project Metadata**: Specifies name (`fastai`), dynamic versioning attribute, license (`Apache-2.0`), required python version (`>=3.10`), and classifiers [pyproject.toml:5-14]().
- **Dependencies**: Explicitly lists core runtime requirements including `fastcore>=2.2.22`, `fastdownload>=0.0.8,<2`, `torch>=1.10,<3`, and torchvision [pyproject.toml:15]().
- **Entry Points**: Maps the nbdev plugin entry point `fastai = "fastai._modidx:d"` [pyproject.toml:21-23]().
- **Tool Configuration**: Sets up nbdev properties under `[tool.nbdev]` (such as `tst_flags`, `test_setup`, and `jupyter_hooks`) and style check exclusions [pyproject.toml:37-46]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Configuration Domains"]
        ProjectMetadata["Project Metadata & Dependencies"]
        BuildBackend["Build System Setup"]
        DevTooling["nbdev & Tooling Settings"]
    end

    subgraph CodeEntitySpace ["Code & Config Entities in pyproject.toml"]
        ProjectSec["[project]<br>name = 'fastai'<br>requires-python = '>=3.10'"]
        BuildSys["[build-system]<br>build-backend = 'setuptools.build_meta'"]
        EntryPt["[project.entry-points.nbdev]<br>fastai = 'fastai._modidx:d'"]
        NbdevTool["[tool.nbdev]<br>tst_flags = ['slow', 'cpp', 'cuda']"]
    end

    ProjectMetadata --> ProjectSec
    BuildBackend --> BuildSys
    DevTooling --> EntryPt
    DevTooling --> NbdevTool
```
Sources: [pyproject.toml:1-46]()

---

## 2. Module Indexing and Symbol Routing (`_modidx.py`)

Symbol lookups and documentation cross-references across the codebase are governed by an autogenerated dictionary `d` located in `fastai/_modidx.py` [fastai/_modidx.py:1-7](). 

The module map links fully qualified Python symbols (classes, methods, functions) to their respective documentation HTML anchors and source files [fastai/_modidx.py:1-62](). This enables nbdev and Quarto to dynamically link code references to rendered documentation pages.

```mermaid
flowchart LR
    subgraph CodeEntitySpace ["Symbol Lookup & Routing"]
        ModidxFile["fastai/_modidx.py"]
        DictD["dict: d['syms']"]
        SymbolEntry["'fastai.callback.core.Callback'<br>-> ('callback.core.html#callback', 'fastai/callback/core.py')"]
    end

    subgraph DocGen ["Documentation Generation"]
        QuartoRender["Quarto Documentation Build"]
    end

    ModidxFile --> DictD
    DictD --> SymbolEntry
    SymbolEntry --> QuartoRender
```
Sources: [fastai/_modidx.py:1-7](), [fastai/_modidx.py:46-55]()

---

## 3. Version Management and Exposure (`__init__.py`)

Fastai adheres to semantic versioning (`MAJOR.MINOR.PATCH`). The canonical version string is defined in `fastai/__init__.py` and dynamically pulled during package building via `pyproject.toml` [fastai/__init__.py:1-2](), [pyproject.toml:31-33]().

- **Version Variable**: `__version__ = "2.8.13"` is set directly in `fastai/__init__.py` [fastai/__init__.py:1-2]().
- **Dynamic Binding**: `pyproject.toml` reads this value dynamically using `version = {attr = "fastai.__version__"}` [pyproject.toml:31-33]().

```mermaid
flowchart TD
    subgraph CodeEntitySpace ["Version Source and Binding"]
        InitPy["fastai/__init__.py<br>__version__ = '2.8.13'"]
        PyProject["pyproject.toml<br>version = {attr = 'fastai.__version__'}"]
        PkgBuild["setuptools Build Process"]
    end

    InitPy -->|"Provides version attribute"| PyProject
    PyProject -->|"Builds package distribution"| PkgBuild
```
Sources: [fastai/__init__.py:1-2](), [pyproject.toml:31-33]()

---

## 4. Changelog and Release History (`CHANGELOG.md`)

All historical changes, new features, bug fixes, and deprecations are cataloged chronologically in `CHANGELOG.md` [CHANGELOG.md:1-177](). 

Each release block lists updates associated with specific GitHub pull requests or issues, noting contributions and version bumps (e.g., v2.8.12, v2.8.13) [CHANGELOG.md:5-12]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Release Management Workflow"]
        PRs["Pull Requests & Bug Fixes"]
        ReleaseNotes["CHANGELOG.md Documentation"]
    end

    subgraph CodeEntitySpace ["Release Artifacts"]
        ChangelogEntry["CHANGELOG.md<br>## 2.8.12<br>- prefetch data in tests (#4168)"]
    end

    PRs --> ReleaseNotes
    ReleaseNotes --> ChangelogEntry
```
Sources: [CHANGELOG.md:1-12]()

---

## 5. Documentation Configuration (`_quarto.yml` and `sidebar.yml`)

Documentation generation and website layout are configured through Quarto configuration files located in the `nbs/` directory [nbs/_quarto.yml:1-37](), [nbs/sidebar.yml:1-117]().

- **`_quarto.yml`**: Defines the project type as a `website`, configures HTML output formatting (`theme: cosmo`, `toc: true`, `keep-md: true`), and links metadata configuration files like `sidebar.yml` and `nbdev.yml` [nbs/_quarto.yml:1-37]().
- **`sidebar.yml`**: Structures the hierarchical navigation tree for the documentation site, grouping notebooks by modules (e.g., `Training`, `Data`, `Core`, `Vision`, `Text`, `Tabular`, `Medical`, `Integrations`) [nbs/sidebar.yml:1-117]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Documentation Site Configuration"]
        QuartoConfig["_quarto.yml<br>Website theme & formats"]
        SidebarConfig["sidebar.yml<br>Navigation structure"]
    end

    subgraph CodeEntitySpace ["Quarto Files"]
        Qml["nbs/_quarto.yml"]
        Syml["nbs/sidebar.yml"]
        MetaFiles["metadata-files:<br>- sidebar.yml<br>- nbdev.yml"]
    end

    QuartoConfig --> Qml
    SidebarConfig --> Syml
    Qml --> MetaFiles
```
Sources: [nbs/_quarto.yml:1-37](), [nbs/sidebar.yml:1-117]()

---

# Page: Developer Guides and Style

# Developer Guides and Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [nbs/dev-setup.ipynb](nbs/dev-setup.ipynb)
- [nbs/dev/abbr.qmd](nbs/dev/abbr.qmd)
- [nbs/dev/develop.qmd](nbs/dev/develop.qmd)
- [nbs/dev/git.qmd](nbs/dev/git.qmd)
- [nbs/dev/gpu.qmd](nbs/dev/gpu.qmd)
- [nbs/dev/performance.qmd](nbs/dev/performance.qmd)
- [nbs/dev/style.qmd](nbs/dev/style.qmd)

</details>



The purpose of this page is to provide comprehensive documentation for developers contributing to the `fastai` library. It covers development environment setup, git workflows, coding style guidelines, abbreviation standards, performance optimization techniques, and GPU management utilities.

---

## 1. Development Environment Setup and Installation

To contribute to `fastai` or run it locally in development mode, you should perform an editable install using `pip` rather than a standard installation. This links your local repository modifications directly to Python's module search path (`sys.path`) [nbs/dev/develop.qmd:5-12]().

### Editable Installation Process

When setting up your environment, clone the repository and install the development dependencies defined in `setup.py` [nbs/dev/develop.qmd:7-20]():

```bash
git clone https://github.com/fastai/fastai
cd fastai
pip install -e ".[dev]"
```

> **Warning**: Do not mix `conda` package installations of `fastai` with `pip` editable installs. Conda installations take precedence in Python's `sys.path`, rendering your local edits under the editable checkout invisible. Always remove any existing conda `fastai` packages before performing an editable pip install [nbs/dev/develop.qmd:91-114]():

```bash
pip uninstall -y fastai
conda uninstall -y fastai
pip install -e ".[dev]"
```

### Jupyter Kernel Integration

To easily switch between virtual environments within Jupyter Notebooks without restarting the notebook server from a specific environment shell, you can install `nb_conda_kernels` [nbs/dev/develop.qmd:141-154](). This automatically exposes each conda environment as a distinct Jupyter kernel option.

```mermaid
title "Developer Environment Setup Architecture"
graph TD
    A["CloneRepository" --> B["UninstallExistingCondaFastai"]]
    B --> C["PipInstallEditable" --> D["SysPathUpdated"]]
    D --> E["JupyterNotebookServer" --> F["NbCondaKernelsIntegration"]]
```

Sources: `nbs/dev-setup.ipynb`, `nbs/dev/develop.qmd`

---

## 2. Git Workflow and Pull Requests

Contributing code to `fastai` relies on maintaining a synchronized fork and working exclusively inside feature branches [nbs/dev/git.qmd:9-81]().

### Fork Synchronization and Upstream Management

Because the upstream `fastai` repository evolves rapidly, you must periodically sync your forked `master` branch with `upstream/master` before opening pull requests [nbs/dev/git.qmd:35-71]():

```bash
git fetch upstream
git checkout master
git merge --no-edit upstream/master
git push
```

Always create and checkout a dedicated feature branch before making changes. Committing directly to `master` complicates multi-PR workflows and synchronization [nbs/dev/git.qmd:72-81]():

```bash
git checkout -b new-feature-branch
git push --set-upstream origin new-feature-branch
```

### Resetting a Diverged Master Branch

If you accidentally committed changes directly to your forked `master` branch, you can safely reset your local and remote `master` heads to match the upstream repository without deleting your fork on GitHub [nbs/dev/git.qmd:143-164]():

```bash
git fetch upstream
git update-ref refs/heads/master refs/remotes/upstream/master
git checkout master
git stash
git reset --hard upstream/master
git push origin master --force
```

Sources: `nbs/dev/git.qmd`, `nbs/dev-setup.ipynb`

---

## 3. Coding Style and Abbreviation Principles

`fastai` follows a distinct coding style influenced by scientific programming communities (APL, J, K) and Kenneth Iverson's principles on notation as a tool for thought ("brevity facilitates reasoning") [nbs/dev/style.qmd:5-24]().

### Key Style Rules

- **Line Width**: Code lines should be kept under roughly 160 characters (fitting a modern small screen at 14pt font size) to eliminate horizontal scrolling [nbs/dev/style.qmd:57-59]().
- **Expository Layout**: One line of code should encapsulate one complete logical idea. Use short `if` statements and ternary operators (`x = y if a else b`) to keep semantic concepts within a single screen view [nbs/dev/style.qmd:60-64]().

### Symbol Naming and Huffman Coding

Symbol naming follows a metaphoric application of *Huffman Coding*, where commonly used or generic concepts are assigned shorter names, while specialized or long-lived constructs (such as classes and modules) use standard descriptive names [nbs/dev/style.qmd:37-42](), [nbs/dev/abbr.qmd:5-18]().

| Scope / Concept | Abbreviation | Example Usage |
| :--- | :--- | :--- |
| **Plural / Sequence** | `s` | `xs`, `ys`, `tfms`, `args` [nbs/dev/abbr.qmd:27]() |
| **Internal Property** | `_` | `data_`, `V_()` [nbs/dev/abbr.qmd:28]() |
| **Boolean Check** | `is_` | `is_reg`, `is_multi`, `is_test` [nbs/dev/abbr.qmd:30]() |
| **Feature Switch** | `use_` | `use_bn` [nbs/dev/abbr.qmd:31]() |
| **Count / Dimension** | `n_` / `num_` | `n_factors`, `num_features()` [nbs/dev/abbr.qmd:32-33]() |
| **Conversion** | `to_` / `2` | `to_gpu()`, `name2idx()` [nbs/dev/abbr.qmd:34-36]() |
| **Tensor Input** | `x` | `def forward(self, x):` [nbs/dev/style.qmd:46]() |
| **Comprehension Object** | `o` | `[o for o in items]` [nbs/dev/style.qmd:45]() |
| **Transform** | `tfm` | `tfm_y`, `TfmType` [nbs/dev/abbr.qmd:51]() |

```mermaid
title "Natural Language to Code Entity Space: Huffman Naming"
graph TD
    A["NaturalLanguageConcept: ImageSize" --> B["CodeEntity: sz"]]
    C["NaturalLanguageConcept: Transform" --> D["CodeEntity: tfm"]]
    E["NaturalLanguageConcept: LanguageModel" --> F["CodeEntity: lm"]]
    G["NaturalLanguageConcept: TensorInput" --> H["CodeEntity: x"]]
    I["NaturalLanguageConcept: ComprehensionItem" --> J["CodeEntity: o"]]
```

Sources: `nbs/dev/style.qmd`, `nbs/dev/abbr.qmd`

---

## 4. Performance Optimization and GPU Management

### Faster Image Processing (`Pillow-SIMD` and `libjpeg-turbo`)

To mitigate I/O and CPU bottlenecks during data loading in computer vision pipelines, `fastai` leverages optimized image libraries [nbs/dev/performance.qmd:14-20]():
- **`libjpeg-turbo`**: A drop-in replacement for `libjpeg` utilizing SIMD instructions (SSE2, AVX2, NEON) to accelerate JPEG compression and decompression by 2–6x [nbs/dev/performance.qmd:22-28]().
- **`Pillow-SIMD`**: A fork of `Pillow` optimized for data-level parallelism, providing 4–6x faster execution for image resize and manipulation routines [nbs/dev/performance.qmd:37-48]().

Rebuilding `Pillow-SIMD` with `libjpeg-turbo` support involves clearing existing conflicting conda/pip packages and compiling from source with vectorization flags [nbs/dev/performance.qmd:55-63]():

```bash
conda uninstall -y --force pillow pil jpeg libtiff libjpeg-turbo
pip uninstall -y pillow pil jpeg libtiff libjpeg-turbo
conda install -yc conda-forge libjpeg-turbo
CFLAGS="${CFLAGS} -mavx2" pip install --upgrade --no-cache-dir --force-reinstall --no-binary :all: --compile pillow-simd
conda install -y jpeg libtiff
```

### GPU Monitoring and Programmatic Access

Developers can monitor GPU resource utilization via standard command-line tools or programmatically via Python bindings [nbs/dev/gpu.qmd:5-78]():

- **CLI Monitoring**: `watch -n 1 nvidia-smi` or specialized task monitors like `nvtop` and `gpustat` [nbs/dev/gpu.qmd:9-72]().
- **Programmatic Queries (`pynvml`)**: `fastai` relies on `nvidia-ml-py3` (`pynvml`) for direct, low-overhead C-library bindings via `ctypes` [nbs/dev/gpu.qmd:81-85]().

```python
from pynvml import *
nvmlInit()
handle = nvmlDeviceGetHandleByIndex(0)
info = nvmlDeviceGetMemoryInfo(handle)
print("Total memory:", info.total)
print("Free memory:", info.free)
print("Used memory:", info.used)
```

### CUDA Context and Memory Caching

- **CUDA Context Overhead**: Initializing CUDA consumes roughly 300–500 MB of GPU RAM per active process for context management. This memory cannot be shared across separate OS processes [nbs/dev/gpu.qmd:171-184]().
- **PyTorch Caching**: PyTorch caches previously allocated GPU tensors to speed up future allocations. To reclaim cached memory and make it accessible to other processes, invoke `torch.cuda.empty_cache()` [nbs/dev/gpu.qmd:185-194]() via:

```python
import torch
torch.cuda.empty_cache()
```

Sources: `nbs/dev/performance.qmd`, `nbs/dev/gpu.qmd`

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nbs/10_tutorial.pets.ipynb](nbs/10_tutorial.pets.ipynb)
- [nbs/22_tutorial.imagenette.ipynb](nbs/22_tutorial.imagenette.ipynb)
- [nbs/23_tutorial.vision.ipynb](nbs/23_tutorial.vision.ipynb)
- [nbs/24_tutorial.image_sequence.ipynb](nbs/24_tutorial.image_sequence.ipynb)
- [nbs/24_tutorial.siamese.ipynb](nbs/24_tutorial.siamese.ipynb)
- [nbs/38_tutorial.text.ipynb](nbs/38_tutorial.text.ipynb)
- [nbs/39_tutorial.transformers.ipynb](nbs/39_tutorial.transformers.ipynb)
- [nbs/46_tutorial.collab.ipynb](nbs/46_tutorial.collab.ipynb)
- [nbs/50_tutorial.datablock.ipynb](nbs/50_tutorial.datablock.ipynb)
- [nbs/examples/migrating_pytorch_verbose.ipynb](nbs/examples/migrating_pytorch_verbose.ipynb)

</details>



This page provides an overview of the tutorials, example scripts, and course notebooks available in the `fastai` repository. These resources illustrate how to use the library across diverse machine learning domains, migrate from other frameworks like PyTorch or PyTorch Lightning, and leverage legacy or course materials.

For deep technical details, refer to the child pages:
- [Domain Tutorials](#6.1)
- [Example Scripts and Migration Guides](#6.2)
- [Course and Legacy Notebooks](#6.3)

---

## 6.1 Domain Tutorials

The domain tutorial notebooks demonstrate how to build, train, and evaluate deep learning models across computer vision, natural language processing, tabular data, collaborative filtering, and custom architectures such as Siamese networks or image sequences `[nbs/23_tutorial.vision.ipynb:1-2713]`, `[nbs/38_tutorial.text.ipynb:1-1407]`, `[nbs/46_tutorial.collab.ipynb:1-1073]`. They cover both high-level application functions and the mid-level `DataBlock` API `[nbs/50_tutorial.datablock.ipynb:1-2250]`.

For complete walkthroughs of specific domains, data augmentation pipelines, and architecture customization, see [Domain Tutorials](#6.1).

Title: "Domain Tutorial Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["VisionClassification"] --> B["TextSentimentAnalysis"]
        B --> C["CollaborativeFiltering"]
    end
    subgraph "Code_Entity_Space"
        D["ImageDataLoaders.from_name_func()"] --> E["TextDataLoaders.from_folder()"]
        E --> F["collab_learner()"]
        D --> G["vision_learner()"]
    end
    A --> D
    A --> G
    B --> E
    C --> F
```
Sources: [nbs/23_tutorial.vision.ipynb:1-2712](), [nbs/38_tutorial.text.ipynb:1-1406](), [nbs/46_tutorial.collab.ipynb:1-1072](), [nbs/50_tutorial.datablock.ipynb:1-2250]()

---

## 6.2 Example Scripts and Migration Guides

The repository supplies standalone training scripts and migration guides under `nbs/examples/` that assist developers transitioning from raw PyTorch or frameworks like PyTorch Lightning, Ignite, and Catalyst to `fastai`'s unified `Learner` and training loop `[nbs/examples/migrating_pytorch_verbose.ipynb:1-906]`.

For step-by-step code conversion details and standalone scripts, see [Example Scripts and Migration Guides](#6.2).

Title: "Migration and Example Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["RawPyTorchTraining"] --> B["FrameworkMigration"]
    end
    subgraph "Code_Entity_Space"
        C["torch.utils.data.DataLoader"] --> D["fastai.data.core.DataLoaders"]
        D --> E["fastai.learner.Learner"]
        E --> F["learn.fit_one_cycle()"]
    end
    A --> C
    C --> D
    D --> E
    E --> F
```
Sources: [nbs/examples/migrating_pytorch_verbose.ipynb:1-905]()

---

## 6.3 Course and Legacy Notebooks

Historical development notebooks, legacy course materials, and disabled experiment scripts reside in `dev_nbs/` and repository subdirectories. These notebooks record the evolution of the library, course lectures, and experimental implementations that preceded stable releases.

For an inventory of historical course materials and disabled scripts, see [Course and Legacy Notebooks](#6.3).

Title: "Course and Legacy Structure"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["CourseMaterials"] --> B["LegacyNotebooks"]
    end
    subgraph "Code_Entity_Space"
        C["dev_nbs/course"] --> D["DisabledScripts"]
    end
    A --> C
    B --> D
```
Sources: [nbs/24_tutorial.image_sequence.ipynb:1-2188]()

---

# Page: Domain Tutorials

# Domain Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nbs/10_tutorial.pets.ipynb](nbs/10_tutorial.pets.ipynb)
- [nbs/10b_tutorial.albumentations.ipynb](nbs/10b_tutorial.albumentations.ipynb)
- [nbs/22_tutorial.imagenette.ipynb](nbs/22_tutorial.imagenette.ipynb)
- [nbs/23_tutorial.vision.ipynb](nbs/23_tutorial.vision.ipynb)
- [nbs/24_tutorial.image_sequence.ipynb](nbs/24_tutorial.image_sequence.ipynb)
- [nbs/24_tutorial.siamese.ipynb](nbs/24_tutorial.siamese.ipynb)
- [nbs/38_tutorial.text.ipynb](nbs/38_tutorial.text.ipynb)
- [nbs/39_tutorial.transformers.ipynb](nbs/39_tutorial.transformers.ipynb)
- [nbs/46_tutorial.collab.ipynb](nbs/46_tutorial.collab.ipynb)
- [nbs/50_tutorial.datablock.ipynb](nbs/50_tutorial.datablock.ipynb)
- [nbs/61_tutorial.medical_imaging.ipynb](nbs/61_tutorial.medical_imaging.ipynb)
- [nbs/examples/migrating_pytorch_verbose.ipynb](nbs/examples/migrating_pytorch_verbose.ipynb)
- [nbs/quick_start.ipynb](nbs/quick_start.ipynb)
- [nbs/tutorial.ipynb](nbs/tutorial.ipynb)

</details>



## Purpose and Scope
This page walks through the practical domain-specific tutorial notebooks provided in fastai (`nbs/`), covering computer vision, the data block API, natural language processing, transformers integration, custom tasks (siamese networks), and medical imaging. The scope bridges high-level application wrappers (`ImageDataLoaders`, `vision_learner`, `TextDataLoaders`) with mid-level data primitives (`Transform`, `Pipeline`, `TfmdLists`, `Datasets`, `DataBlock`) to demonstrate how users can implement both standard pipelines and custom research workflows.

Sources: `nbs/22_tutorial.imagenette.ipynb:1-54()`, `nbs/10_tutorial.pets.ipynb:20-52()`, `nbs/50_tutorial.datablock.ipynb:41-54()`

---

## 1. Computer Vision and Mid-Level Data APIs

The computer vision tutorials (`nbs/22_tutorial.imagenette.ipynb`, `nbs/23_tutorial.vision.ipynb`, and `nbs/10_tutorial.pets.ipynb`) illustrate fastai's layered architecture. At the application layer, factory functions like `ImageDataLoaders.from_folder` and `ImageDataLoaders.from_name_func` automate dataset collection, splitting, and batching. Beneath these high-level functions lies the mid-level data API, which comprises `Transform`, `Pipeline`, `TfmdLists`, and `Datasets`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RawImageFile"] -->| "Open" | B["PILImage"]
        B -->| "ResizeAndNormalize" | C["TensorImage"]
        C -->| "Batching" | D["BatchedGPUData"]
    end
    subgraph "Code Entity Space"
        E["fastai.vision.core.PILImage.create"] --> F["fastai.data.transforms.ToTensor"]
        F --> G["fastai.vision.augment.RandomResizedCrop"]
        G --> H["fastai.data.core.DataLoaders"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Figure 1: Mapping raw computer vision operations from conceptual workflow to fastai code entities.*

### Key Vision Classes and Functions
* `fastai.data.external.untar_data`: Downloads and extracts datasets from standard URL definitions (`URLs.IMAGENETTE_160`, `URLs.PETS`) into `~/.fastai/data/` [nbs/22_tutorial.imagenette.ipynb:150-151(), nbs/23_tutorial.vision.ipynb:78-79()].
* `fastai.vision.core.PILImage`: Subclass of PIL Image representing image data with integrated fastai display and tensor conversion hooks [nbs/10_tutorial.pets.ipynb:147-148()].
* `fastai.data.transforms.ToTensor`: Converts PIL images into `C*H*W` PyTorch tensors (`TensorImage`) [nbs/10_tutorial.pets.ipynb:176-179()].
* `fastai.vision.augment.RandomResizedCrop`: Applies spatial resizing and cropping transforms during training [nbs/22_tutorial.imagenette.ipynb:168-170()].

Sources: `nbs/22_tutorial.imagenette.ipynb:40-170()`, `nbs/10_tutorial.pets.ipynb:38-51()`, `nbs/23_tutorial.vision.ipynb:66-212()`

---

## 2. The Data Block API

The Data Block API (`nbs/50_tutorial.datablock.ipynb`) provides a flexible blueprint mechanism to construct `DataLoaders` by decoupling data collection, splitting, labeling, and item/batch transformations into discrete modular blocks.

```mermaid
graph TD
    subgraph "Data Pipeline Execution"
        I["SourceFiles"] -->| "get_items" | J["FilteredItems"]
        J -->| "splitter" | K["Train/ValidSplit"]
        K -->| "get_x & get_y" | L["Input/TargetPairs"]
        L -->| "item_tfms" | M["ResizedTensors"]
        M -->| "batch_tfms" | N["NormalizedBatch"]
    end
    subgraph "Code Entity Space"
        I -.-> O["fastai.data.block.DataBlock"]
        J -.-> O
        K -.-> P["fastai.data.transforms.RandomSplitter"]
        L -.-> Q["fastai.vision.block.ImageBlock"]
        M -.-> R["fastai.vision.augment.Resize"]
        N -.-> S["fastai.data.core.DataLoaders"]
    end
```
*Figure 2: Data block construction pipeline mapping blueprint configurations to underlying code structures.*

### Core DataBlock Architecture
* `fastai.data.block.DataBlock`: Encapsulates functions and blocks (`get_items`, `splitter`, `get_x`, `get_y`, `item_tfms`, `batch_tfms`) to instantiate `Datasets` or `DataLoaders` via `.datasets(source)` and `.dataloaders(source)` [nbs/50_tutorial.datablock.ipynb:51-54(), nbs/50_tutorial.datablock.ipynb:132-164()].
* `fastai.vision.block.ImageBlock` and `fastai.data.block.CategoryBlock`: Type blocks that declare how inputs and targets are parsed, converted, and decoded [nbs/50_tutorial.datablock.ipynb:241-260()].

Sources: `nbs/50_tutorial.datablock.ipynb:41-260()`

---

## 3. Natural Language Processing and Transformers

Text transfer learning is demonstrated in `nbs/38_tutorial.text.ipynb` and `nbs/39_tutorial.transformers.ipynb`. The fastai NLP workflow applies ULMFiT (AWD-LSTM) through tokenization, numericalization, language model pre-training, and fine-tuning classification heads. Additionally, fastai integrates directly with Hugging Face's `transformers` library.

### Text Pipeline Steps
* `fastai.text.data.TextDataLoaders.from_folder`: Gathers text documents from directory structures (such as IMDb `train`, `test`, `pos`, `neg`) and builds language model or classification dataloaders [nbs/38_tutorial.text.ipynb:135-146()].
* Hugging Face Integration: Instantiates pretrained models like `GPT2LMHeadModel` and tokenizers like `GPT2TokenizerFast` within fastai custom dataloaders and `Learner` loops [nbs/39_tutorial.transformers.ipynb:67-170()].

Sources: `nbs/38_tutorial.text.ipynb:40-146()`, `nbs/39_tutorial.transformers.ipynb:36-170()`

---

## 4. Custom Tasks and Siamese Networks

The Siamese network tutorial (`nbs/24_tutorial.siamese.ipynb`) showcases advanced utilization of fastai's mid-level API to build custom model architectures and new task types that do not fit standard application templates.

### Key Implementation Concepts
* Custom `Transform` subclasses that handle tuple pairing (e.g., matching two input images and outputting a binary similarity label).
* Overriding `show_batch` and `show_results` to render multi-image paired visualizations.
* Providing custom `splitter` functions to configure differential learning rates across pretrained feature extractors and randomly initialized classification heads.

Sources: `nbs/24_tutorial.siamese.ipynb:20-48()`

---

## 5. Medical Imaging

The medical imaging tutorial (`nbs/61_tutorial.medical_imaging.ipynb`) covers DICOM (`.dcm`) data parsing, Hounsfield unit windowing, and building a chest X-ray classifier for pneumothorax detection using `fastai.medical.imaging`.

### Medical Imaging Pipeline
* `fastai.medical.imaging.get_dicom_files`: Recursively collects DICOM source paths from clinical directory layouts [nbs/61_tutorial.medical_imaging.ipynb:201-204()].
* Pydicom integration: Extracts patient metadata tags and converts 16-bit radiodensity values into tensor representations suitable for standard CNN backbones (`vision_learner`) without requiring external preprocessing scripts [nbs/61_tutorial.medical_imaging.ipynb:90-94()].

Sources: `nbs/61_tutorial.medical_imaging.ipynb:90-204()`

---

# Page: Example Scripts and Migration Guides

# Example Scripts and Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nbs/examples/.gitignore](nbs/examples/.gitignore)
- [nbs/examples/distrib.py](nbs/examples/distrib.py)
- [nbs/examples/migrating_catalyst.ipynb](nbs/examples/migrating_catalyst.ipynb)
- [nbs/examples/migrating_catalyst.py](nbs/examples/migrating_catalyst.py)
- [nbs/examples/migrating_fastai.py](nbs/examples/migrating_fastai.py)
- [nbs/examples/migrating_ignite.ipynb](nbs/examples/migrating_ignite.ipynb)
- [nbs/examples/migrating_ignite.py](nbs/examples/migrating_ignite.py)
- [nbs/examples/migrating_lightning.ipynb](nbs/examples/migrating_lightning.ipynb)
- [nbs/examples/migrating_lightning.py](nbs/examples/migrating_lightning.py)
- [nbs/examples/migrating_pytorch.ipynb](nbs/examples/migrating_pytorch.ipynb)
- [nbs/examples/migrating_pytorch.py](nbs/examples/migrating_pytorch.py)
- [nbs/examples/mnist_blocks.py](nbs/examples/mnist_blocks.py)
- [nbs/examples/mnist_items.py](nbs/examples/mnist_items.py)
- [nbs/examples/train_imagenette.py](nbs/examples/train_imagenette.py)
- [nbs/examples/train_imdbclassifier.py](nbs/examples/train_imdbclassifier.py)
- [nbs/examples/train_tabular.py](nbs/examples/train_tabular.py)
- [nbs/examples/train_wt2.py](nbs/examples/train_wt2.py)

</details>



This section documents the reference training scripts and framework migration guides located in `nbs/examples/`. These scripts demonstrate production-grade workflows for vision, text, and tabular domains, as well as strategies for migrating existing codebases from pure PyTorch, PyTorch Lightning, PyTorch Ignite, and Catalyst to fastai.

---

## 1. Production Training Scripts

The `nbs/examples/` directory contains complete, standalone command-line scripts for training state-of-the-art architectures across multiple domains. These scripts utilize fastcore script parsers, distributed training contexts, and mixed-precision routines.

### 1.1 Computer Vision Training (`train_imagenette.py`)
`train_imagenette.py` implements a scalable computer vision training script for the Imagenette and Imagewoof datasets [nbs/examples/train_imagenette.py:1-87](). It handles dataset downloading via `untar_data()`, dynamic data augmentations (`RandomResizedCrop`, `FlipItem`, `RandomErasing`), custom optimizers (`ranger`, `Adam`, `RMSprop`, `SGD`), and multi-GPU distributed execution using `learn.distrib_ctx()` [nbs/examples/train_imagenette.py:18-87]().

| Parameter / Symbol | Type / Role | Description |
| :--- | :--- | :--- |
| `get_dls()` | Function | Constructs `DataLoaders` using `DataBlock` with `ColSplitter` [nbs/examples/train_imagenette.py:16-36]() |
| `opt_func` | Optimizer Partial | Configures optimizers such as `ranger` with custom epsilon and momentum [nbs/examples/train_imagenette.py:68-71]() |
| `Learner` | Class | Core training engine combining model, data, loss, and metrics [nbs/examples/train_imagenette.py:79-80]() |
| `learn.to_fp16()` | Method | Enables FP16 mixed-precision training [nbs/examples/train_imagenette.py:82]() |
| `learn.distrib_ctx()` | Context Manager | Handles multi-GPU distributed training synchronization [nbs/examples/train_imagenette.py:86-87]() |

Sources: `[nbs/examples/train_imagenette.py:1-87]()`

### 1.2 Language Model Training (`train_wt2.py`)
`train_wt2.py` provides an end-to-end example of training an AWD-LSTM language model on the Wikitext-2 dataset [nbs/examples/train_wt2.py:1-45](). It demonstrates custom text dataset parsing, vocabulary creation, sequence sampler configuration (`LM_Sampler`), and specialized RNN regularizations [nbs/examples/train_wt2.py:6-32]().

```python
# Key components from train_wt2.py
config = awd_lstm_lm_config.copy()
config.update({'input_p': 0.6, 'output_p': 0.4, 'weight_p': 0.5, 'embed_p': 0.1, 'hidden_p': 0.2})
model = get_language_model(AWD_LSTM, len(vocab), config=config)
cbs = [MixedPrecision(clip=0.1), ModelResetter, RNNRegularizer(alpha, beta)]
learn = Learner(model, dls, loss_func=CrossEntropyLossFlat(), opt_func=opt_func, cbs=cbs, metrics=[accuracy, Perplexity()])
```

Sources: `[nbs/examples/train_wt2.py:1-45]()`

### 1.3 Text Classification, Tabular, and Distributed Utilities
Additional training entrypoints cover specific structural pipelines:
- **IMDB Classifier (`train_imdbclassifier.py`)**: Fine-tunes an `AWD_LSTM` text classifier using `text_classifier_learner` with folder-based data loading [nbs/examples/train_imdbclassifier.py:1-39]().
- **Tabular Training (`train_tabular.py`)**: Trains neural networks on tabular CSV data (`ADULT_SAMPLE`) using `TabularDataLoaders` and `tabular_learner` [nbs/examples/train_tabular.py:1-43]().
- **Distributed Vision (`distrib.py`)**: Minimalist script demonstrating single-node multi-GPU training with `Learner.distrib_ctx()` and `MixUp` [nbs/examples/distrib.py:1-16]().

Sources: `[nbs/examples/train_imdbclassifier.py:1-39]`, `[nbs/examples/train_tabular.py:1-43]`, `[nbs/examples/distrib.py:1-16]()`

---

```mermaid
graph TD
    A["ScriptCLIEntrypoint"] -->|Parameters| B["DatasetDownloadURLs"]
    B --> C["DataBlockOrTabularLoaders"]
    C --> D["LearnerInstantiation"]
    D --> E["MixedPrecisionToFP16"]
    E --> F["DistribContextManager"]
    F --> G["FitFlatCosOrOneCycle"]
    
    style A fill:#none,stroke:#000,stroke-width:2px
    style G fill:#none,stroke:#000,stroke-width:2px
```
*Figure 1: Training script execution pipeline bridging script configuration to distributed execution.*

Sources: `[nbs/examples/train_imagenette.py:1-87]`, `[nbs/examples/train_wt2.py:1-45]`, `[nbs/examples/train_tabular.py:1-43]()`

---

## 2. Migrating from Pure PyTorch

Migrating from native PyTorch training scripts to fastai removes boilerplate training and evaluation loops (`train()` and `test()` functions) while preserving existing models, custom datasets, and optimizers [nbs/examples/migrating_pytorch.ipynb:34-138]().

### 2.1 Code Comparison
In pure PyTorch (`migrating_pytorch.py`), developers explicitly manage device placement (`data.to(device)`), gradient zeroing (`optimizer.zero_grad()`), backward passes (`loss.backward()`), and epoch bookkeeping [nbs/examples/migrating_pytorch.py:18-44](). 

By wrapping native PyTorch `DataLoader` instances into fastai's `DataLoaders` and instantiating a `Learner`, all loop mechanics are handled automatically [nbs/examples/migrating_pytorch.ipynb:66-127]():

```python
data = DataLoaders(train_loader, test_loader)
learn = Learner(data, Net(), loss_func=F.nll_loss, opt_func=Adam, metrics=accuracy)
learn.fit_one_cycle(epochs, lr)
```

Sources: `[nbs/examples/migrating_pytorch.py:1-69]`, `[nbs/examples/migrating_pytorch.ipynb:1-161]`, `[nbs/examples/migrating_fastai.py:1-29]()`

---

## 3. Migrating from PyTorch Lightning and Ignite

Frameworks like PyTorch Lightning and Ignite structure training around modular runners, state objects, and explicit loggers. fastai consolidates these concepts into unified `Learner` and `Callback` systems [nbs/examples/migrating_lightning.ipynb:1-238]().

### 3.1 PyTorch Lightning Migration
Lightning requires defining a `LightningModule` with hook methods (`training_step`, `validation_step`, `configure_optimizers`). When migrating to fastai, the underlying PyTorch modules and DataLoaders can be extracted directly into fastai constructs [nbs/examples/migrating_lightning.ipynb:60-143]():

- **Loggers & Callbacks**: TensorBoard support in Lightning requires configuring a dedicated logger instance. In fastai, loggers and trackers are standard `Callback` instances (e.g., passing `cbs=Tensorboard` or using built-in progress bars).
- **Validation Splitting**: fastai's `DataBlock` API simplifies correct validation splitting and metadata inspection compared to manual dataset replication [nbs/examples/migrating_lightning.ipynb:161-202]().

Sources: `[nbs/examples/migrating_lightning.py:1-239]`, `[nbs/examples/migrating_lightning.ipynb:1-238]()`

### 3.2 PyTorch Ignite Migration
Ignite relies on `Engine` objects and event handlers to execute training steps. Migrating an Ignite script involves replacing the custom `run()` engine logic with `learn.fit_one_cycle()` [nbs/examples/migrating_ignite.ipynb:54-127]().

Sources: `[nbs/examples/migrating_ignite.py:1-137]`, `[nbs/examples/migrating_ignite.ipynb:1-150]()`

---

## 4. Migrating from Catalyst

Catalyst utilizes `dl.Runner` subclasses to handle batch-level operations, metric updates, and backward passes [nbs/examples/migrating_catalyst.py:1-36](). 

### 4.1 Runner Logic to Callbacks and Flattening
In Catalyst, reshaping tensor dimensions or flattening multi-dimensional inputs is frequently handled inside custom runner `_handle_batch` methods. fastai replaces this with either model architecture layers (such as `Flatten`) or event-driven callbacks (`@before_batch_cb`) [nbs/examples/migrating_catalyst.ipynb:92-218]().

```python
# Replacing Catalyst CustomRunner batch modification with a fastai callback:
@before_batch_cb
def cb(self, xb, yb): return (xb[0].view(xb[0].size(0), -1),),yb
```

Alternatively, embedding `Flatten` directly into an `nn.Sequential` model eliminates the need for batch-mangling callbacks entirely [nbs/examples/migrating_catalyst.ipynb:197-219]():

```python
model = nn.Sequential(
    Flatten(),
    torch.nn.Linear(28 * 28, 10)
)
```

Sources: `[nbs/examples/migrating_catalyst.py:1-37]`, `[nbs/examples/migrating_catalyst.ipynb:1-233]()`

---

```mermaid
graph TD
    A["CatalystCustomRunner"] -->|ExtractLoaders| B["DataLoaders"]
    C["CatalystRunnerHandleBatch"] -->|ReplaceWith| D["BeforeBatchCallback"]
    E["ManualOptimAndLoss"] -->|ReplaceWith| F["LearnerFitOneCycle"]
    B --> F
    D --> F
    
    style A fill:#none,stroke:#000,stroke-width:2px
    style F fill:#none,stroke:#000,stroke-width:2px
```
*Figure 2: Mapping third-party runner paradigms to fastai `Learner` and callback architecture.*

Sources: `[nbs/examples/migrating_catalyst.py:1-37]`, `[nbs/examples/migrating_catalyst.ipynb:1-233]()`

---

## 5. Summary of Migration Benefits

| Framework | Boilerplate Removed | Data Pipeline Retention | Extensibility Mechanism |
| :--- | :--- | :--- | :--- |
| **Pure PyTorch** | `train()`, `test()`, epoch loops | 100% compatible | `Learner` + Callbacks |
| **Lightning** | Explicit step hooks & loggers | Drop-in `DataLoaders` | Unified `Callback` system |
| **Ignite** | `Engine` & event handlers | Drop-in `DataLoaders` | `Learner` methods |
| **Catalyst** | `dl.Runner` subclasses | Drop-in `DataLoader` | `@before_batch_cb` or `Flatten` |

Sources: `[nbs/examples/migrating_pytorch.ipynb:34-138]`, `[nbs/examples/migrating_lightning.ipynb:1-239]`, `[nbs/examples/migrating_ignite.ipynb:54-127]`, `[nbs/examples/migrating_catalyst.ipynb:92-218]()`

---

# Page: Course and Legacy Notebooks

# Course and Legacy Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_nbs/course/crappify.py](dev_nbs/course/crappify.py)
- [dev_nbs/course/lesson1-pets.ipynb](dev_nbs/course/lesson1-pets.ipynb)
- [dev_nbs/course/lesson2-download.ipynb](dev_nbs/course/lesson2-download.ipynb)
- [dev_nbs/course/lesson3-camvid.ipynb](dev_nbs/course/lesson3-camvid.ipynb)
- [dev_nbs/course/lesson3-head-pose.ipynb](dev_nbs/course/lesson3-head-pose.ipynb)
- [dev_nbs/course/lesson3-planet.ipynb](dev_nbs/course/lesson3-planet.ipynb)
- [dev_nbs/course/lesson6-pets-more.ipynb](dev_nbs/course/lesson6-pets-more.ipynb)
- [dev_nbs/course/lesson7-superres.ipynb](dev_nbs/course/lesson7-superres.ipynb)
- [dev_nbs/course/lesson7-wgan.ipynb](dev_nbs/course/lesson7-wgan.ipynb)
- [dev_nbs/course/rossman_data_clean.ipynb](dev_nbs/course/rossman_data_clean.ipynb)
- [disabled/74_callback.azureml.ipynb](disabled/74_callback.azureml.ipynb)
- [nbs/_42_tabular_rapids.ipynb](nbs/_42_tabular_rapids.ipynb)

</details>



## Purpose and Scope

This page documents the role, structure, and technical layout of the `dev_nbs/course/` and `disabled/` directories within the fastai repository. The `dev_nbs/course/` directory contains the complete suite of notebooks used in the fast.ai practical deep learning course, serving as comprehensive integration tests and demonstrations of high-level fastai APIs. The `disabled/` directory archives legacy, experimental, or platform-specific notebooks (such as cloud service integrations) that are excluded from active `nbdev` library exports and CI execution.

Sources: `[dev_nbs/course/lesson1-pets.ipynb:1-191]()`, `[disabled/74_callback.azureml.ipynb:1-176]()`

---

## 1. Course Notebooks Architecture (`dev_nbs/course/`)

The course notebooks provide end-to-end implementations of deep learning models across computer vision, natural language processing, tabular data, and generative modeling. Rather than serving as library source code (which resides in `nbs/`), these notebooks validate the robustness of core components like `DataBlock`, `Learner`, and domain-specific submodules under realistic user workflows.

```mermaid
graph TD
    A["CourseLessonFiles"] -->|Imports| B["fastai.vision.all"]
    A -->|Imports| C["fastai.tabular.all"]
    B -->|Utilizes| D["DataBlock"]
    B -->|Utilizes| E["ImageDataLoaders"]
    C -->|Utilizes| F["TabularPandas"]
    D -->|Builds| G["Learner"]
    E -->|Builds| G
    F -->|Builds| G
    G -->|Executes| H["fit_one_cycle"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language to Code Entity Mapping for Course Workflows.*

Sources: `[dev_nbs/course/lesson1-pets.ipynb:1-191]()`, `[dev_nbs/course/lesson3-camvid.ipynb:1-127]()`, `[dev_nbs/course/rossman_data_clean.ipynb:1-201]()`

---

## 2. Modality Coverage and Core Utilities

The course notebooks cover a diverse set of machine learning tasks, implementing custom data pipelines, preprocessing scripts, and specialized training loops:

- **Image Classification and Scraping**: `lesson1-pets.ipynb` `[dev_nbs/course/lesson1-pets.ipynb:1-191]()` demonstrates image classification using `ImageDataLoaders.from_name_re` and Oxford-IIIT Pets. `lesson2-download.ipynb` `[dev_nbs/course/lesson2-download.ipynb:1-207]` implements programmatic web scraping, `download_images`, and `verify_images`.
- **Segmentation and Multi-Label**: `lesson3-camvid.ipynb` `[dev_nbs/course/lesson3-camvid.ipynb:1-127]` utilizes CamVid for pixel-level image segmentation. `lesson3-planet.ipynb` `[dev_nbs/course/lesson3-planet.ipynb:1-203]` handles multi-label satellite image classification via `DataBlock` and custom augmentations (`aug_transforms`).
- **Regression and Advanced Vision**: `lesson3-head-pose.ipynb` `[dev_nbs/course/lesson3-head-pose.ipynb:1-109]` implements coordinate regression for head pose estimation from the BIWI dataset.
- **Generative Adversarial Networks and Super-Resolution**: `lesson7-superres.ipynb` `[dev_nbs/course/lesson7-superres.ipynb:1-112]` uses custom helper scripts like `crappify.py` `[dev_nbs/course/crappify.py:1-25]` with `resize_to` and `parallel` processing to build super-resolution datasets. `lesson7-wgan.ipynb` `[dev_nbs/course/lesson7-wgan.ipynb:1-102]` implements Wasserstein GAN training pipelines using LSUN bedroom data.
- **Tabular Data Preparation**: `rossman_data_clean.ipynb` `[dev_nbs/course/rossman_data_clean.ipynb:1-201]` processes multi-table relational data (weather, store metadata, sales) from Kaggle's Rossmann competition for tabular deep learning.

```mermaid
graph TD
    subgraph DataIngestion
        RAW["RawDataset"] -->|untar_data| EXT["ExtractedFiles"]
    end

    subgraph Pipeline
        EXT -->|DataBlock| DB["DataLoaders"]
        DB -->|BatchTransforms| BT["NormalizedBatches"]
    end

    subgraph Training
        BT -->|vision_learner| LRN["LearnerInstance"]
        LRN -->|fit_one_cycle| MOD["TrainedModel"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data Flow Pipeline across Course Notebooks.*

Sources: `[dev_nbs/course/lesson1-pets.ipynb:1-191]()`, `[dev_nbs/course/lesson2-download.ipynb:1-207]`, `[dev_nbs/course/lesson3-camvid.ipynb:1-127]`, `[dev_nbs/course/lesson3-planet.ipynb:1-203]`, `[dev_nbs/course/lesson3-head-pose.ipynb:1-109]`, `[dev_nbs/course/rossman_data_clean.ipynb:1-201]`, `[dev_nbs/course/crappify.py:1-25]`, `[dev_nbs/course/lesson7-superres.ipynb:1-112]`, `[dev_nbs/course/lesson7-wgan.ipynb:1-102]`

---

## 3. Disabled and Legacy Notebooks (`disabled/`)

The `disabled/` directory isolates notebooks that are no longer part of the primary documentation build or library export pipeline managed by `nbdev`. These notebooks typically depend on third-party cloud SDKs or experimental architectures that are maintained separately from core library development.

For example, `disabled/74_callback.azureml.ipynb` `[disabled/74_callback.azureml.ipynb:1-176]()` defines the `AzureMLCallback` class, inheriting from `Callback` `[disabled/74_callback.azureml.ipynb:31-31]()`. It integrates fastai training loops with Azure Machine Learning tracking runs:

```python
class AzureMLCallback(Callback):
    order = Recorder.order+1
    def __init__(self, azurerun=None, log_to_parent=True): ...
    def before_fit(self): ...
    def after_batch(self): ...
    def after_epoch(self): ...
```
`[disabled/74_callback.azureml.ipynb:123-144]()`

Such notebooks remain in the repository for historical reference, community contributions, or optional feature integration without risking CI breakage in core library tests.

Sources: `[disabled/74_callback.azureml.ipynb:1-176]()`

---

## 4. Workflow Integration and Testing

Course and legacy notebooks interact with the repository build system differently than core library source notebooks (`nbs/*.ipynb`):

- **Course Notebooks**: Executed periodically to verify API stability and generate documentation examples, but they do not export Python modules via `nbdev_export`.
- **Disabled Notebooks**: Prefixed with `#skip` or `#hide` directives [disabled/74_callback.azureml.ipynb:9-10] to prevent `nbdev` from attempting execution during test suites (`nbdev_test`) or converting them into library modules.

Sources: `[disabled/74_callback.azureml.ipynb:1-13]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/data/core.py](fastai/data/core.py)
- [fastai/learner.py](fastai/learner.py)
- [fastai/torch_core.py](fastai/torch_core.py)
- [nbs/00_torch_core.ipynb](nbs/00_torch_core.ipynb)
- [nbs/03_data.core.ipynb](nbs/03_data.core.ipynb)
- [nbs/13a_learner.ipynb](nbs/13a_learner.ipynb)
- [nbs/dev/abbr.qmd](nbs/dev/abbr.qmd)
- [nbs/dev/develop.qmd](nbs/dev/develop.qmd)
- [nbs/dev/git.qmd](nbs/dev/git.qmd)
- [nbs/dev/gpu.qmd](nbs/dev/gpu.qmd)
- [nbs/dev/performance.qmd](nbs/dev/performance.qmd)
- [nbs/dev/style.qmd](nbs/dev/style.qmd)

</details>



## Purpose and Scope
This document defines core fastai codebase terms, jargon, abbreviations, and domain concepts. It provides explicit code pointers, implementation insights, and architectural context for major classes, methods, and systems across the library.

Sources: `nbs/dev/abbr.qmd:1-71` [nbs/dev/abbr.qmd:1-71]()

## Core Training and Execution Concepts

### Learner
`Learner` is the primary class responsible for handling the training loop, managing the model, data loaders, optimizers, loss functions, metrics, and callbacks [fastai/learner.py:107-125](). It coordinates training execution through an extensive event-driven callback architecture.

Sources: `fastai/learner.py:107-125` [fastai/learner.py:107-125]()

### TfmdDL
`TfmdDL` stands for Transformed `DataLoader`. It subclasses PyTorch's `DataLoader` to apply fastai pipelines (`after_item`, `before_batch`, `after_batch`) dynamically on batches during iteration [fastai/data/core.py:65-84](). It also determines `_n_inp` (the number of input elements in a batch) and infers data types [fastai/data/core.py:85-91]().

Sources: `fastai/data/core.py:65-91` [fastai/data/core.py:65-91]()

### split_idx
`split_idx` is an integer attribute (`0` for training, `1` for validation) assigned to datasets, dataloaders, and pipelines to control whether specific training-only transforms (like data augmentation) are executed or bypassed [fastai/data/core.py:113-119]().

Sources: `fastai/data/core.py:113-119` [fastai/data/core.py:113-119]()

### n_inp
`n_inp` represents the number of input arguments extracted from a batch before passing tensors to the model and loss function. It is automatically computed during the dataloader's initial test pass (`_one_pass`) [fastai/data/core.py:85-89]().

Sources: `fastai/data/core.py:85-89` [fastai/data/core.py:85-89]()

Diagram: Training Data Flow & Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DL["Data Loader"] -->|Transforms Batch| TDL["Transformed Data Loader"]
        TN["Training Loop"] -->|Managed By| LRN["Learner Instance"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TDL_Code["TfmdDL"] -->|Computes n_inp & split_idx| DataCore["fastai/data/core.py"]
        LRN_Code["Learner"] -->|Executes Events via Callbacks| LearnerPy["fastai/learner.py"]
    end

    DL --> TDL_Code
    TN --> LRN_Code
```
Sources: `fastai/learner.py:107-137` [fastai/learner.py:107-137](), `fastai/data/core.py:65-91` [fastai/data/core.py:65-91]()

## Tensor Architecture and Data Structures

### TensorBase
`TensorBase` is the base class for fastai's custom PyTorch tensor subclasses (`TensorImage`, `TensorMask`, `TensorCategory`, etc.). It enables method dispatch, custom display behavior (`show`), and metadata retention through tensor operations [fastai/torch_core.py:11-12]().

Sources: `fastai/torch_core.py:11-12` [fastai/torch_core.py:11-12]()

### RandTransform
`RandTransform` is the base class for all randomized transformations in fastai. It handles probability checks (`p`), cumulative application states, and deterministic/random execution flags across item and batch pipelines.

Sources: `fastai/data/core.py:62-63` [fastai/data/core.py:62-63]()

### TabularProc
`TabularProc` is the base class for tabular data preprocessing steps (such as missing value imputation, categorization, and normalization) implemented via `TabularPandas`.

Sources: `nbs/13a_learner.ipynb:1-50` [nbs/13a_learner.ipynb:1-50]()

Diagram: Tensor Subclass and Data Flow Hierarchy
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        BaseTensor["Base Tensor"] -->|Subclasses| ImageTensor["Image Tensor"]
        BaseDataset["Dataset Pipeline"] -->|Batch Loading| TransformedDL["Transformed DataLoader"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TB["TensorBase"] -->|Inherited By| TI["TensorImage"]
        DS["Datasets"] -->|Wrapped By| TDL["TfmdDL"]
    end

    BaseTensor --> TB
    ImageTensor --> TI
    BaseDataset --> DS
    TransformedDL --> TDL
```
Sources: `fastai/torch_core.py:11-12` [fastai/torch_core.py:11-12](), `fastai/data/core.py:65-79` [fastai/data/core.py:65-79]()

## Advanced Training and Scaling Jargon

### DDP
Distributed Data Parallel (`DDP`) is a PyTorch-backed training strategy utilized by fastai's distributed utilities (`distrib_ctx`, `DistributedTrainer`) to scale training across multiple GPUs and machines [fastai/torch_core.py:16-16]().

Sources: `fastai/torch_core.py:16-16` [fastai/torch_core.py:16-16]()

### AMP
Automatic Mixed Precision (`AMP`) refers to training neural networks using both single-precision (FP32) and half-precision (FP16/BF16) data types to accelerate execution and reduce memory consumption, managed via fastai's `MixedPrecision` callback.

Sources: `nbs/dev/performance.qmd:7-11` [nbs/dev/performance.qmd:7-11]()

### TTA
Test Time Augmentation (`TTA`) is a technique where multiple augmented versions of validation/test images are passed through a trained model, and their predictions are averaged (or combined) to improve generalization performance.

Sources: `fastai/learner.py:8-11` [fastai/learner.py:8-11]()

Sources: `fastai/torch_core.py:16-16` [fastai/torch_core.py:16-16](), `nbs/dev/performance.qmd:7-11` [nbs/dev/performance.qmd:7-11]()

## Development Tools and Naming Conventions

### nbdev
`nbdev` is a notebook-driven development platform created by fast.ai. It allows developers to write code, documentation, tests, and package configurations inside Jupyter Notebooks (`.ipynb`), automatically exporting them to Python modules (`.py`) and documentation files (`.qmd`/`.html`).

Sources: `fastai/learner.py:5-6` [fastai/learner.py:5-6]()

### Huffman Coding Naming Principle
A core design tenet in fastai symbol naming, inspired by information theory and Larry Wall's principles. Frequently used, short-lived, or generic objects (e.g., `x` for inputs, `o` for objects, `sz` for size, `lm` for language model) receive extremely short names, while long-lived module or class names remain descriptive [nbs/dev/abbr.qmd:5-23]().

Sources: `nbs/dev/abbr.qmd:5-23` [nbs/dev/abbr.qmd:5-23]()

Sources: `fastai/learner.py:5-6` [fastai/learner.py:5-6](), `nbs/dev/abbr.qmd:5-23` [nbs/dev/abbr.qmd:5-23]()