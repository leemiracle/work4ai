<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 1 Overview · fetched 2026-11-19 -->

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

