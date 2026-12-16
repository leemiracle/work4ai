<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/sparserefine · page 4 Training System · fetched 2026-11-22 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/utils/__init__.py](sparserefine/utils/__init__.py)
- [sparserefine/utils/modules/model.py](sparserefine/utils/modules/model.py)

</details>



The training system in SparseRefine orchestrates the entire learning process, from defining the model's behavior during training and validation to managing losses, metrics, and the overall training environment. This page provides a high-level overview of the core components: the Lightning module that encapsulates the training logic, the loss functions used to guide optimization, the metrics for evaluating performance, and the utilities for configuring the training process.

For detailed information on each component, please refer to the linked child pages.

## ModelModule (LightningModule)

The `ModelModule` [sparserefine/utils/modules/model.py:16-85]() is the central component that inherits from `lightning.L.LightningModule` [sparserefine/utils/modules/model.py:16](). It integrates the SparseRefiner model, defines the training and validation steps, handles logging, and configures the optimizer and learning rate scheduler. This module acts as the bridge between the raw model and the PyTorch Lightning Trainer, providing a structured way to manage the training loop.

For details on the `training_step`, `validation_step`, `_shared_step`, and optimizer/scheduler configuration, see [ModelModule (LightningModule)](#4.1).

Sources:
* [sparserefine/utils/modules/model.py:16-85]()

## Losses

The training process is driven by a collection of loss functions, managed by a `LossCollection` [sparserefine/utils/modules/model.py:22]() object. This allows for combining multiple loss terms, such as `CrossEntropyLoss` and `DiceLoss`, to provide a comprehensive signal for model optimization. Each loss function adheres to a contract regarding `output_key`, `target_key`, and `ignore_index` to correctly extract relevant data from the model's output and the ground truth.

For a detailed explanation of the `LossCollection` and individual loss functions, see [Losses](#4.2).

Sources:
* [sparserefine/utils/modules/model.py:22]()

## Metrics

To evaluate the model's performance, various metrics are employed, encapsulated within a `MetricCollection` [sparserefine/utils/modules/model.py:23](). These include `Accuracy` and `JaccardIndex` (mIoU), calculated for different outputs (input, output, ensemble) and different regions (mask, full). A consistent naming scheme is used for logging these metrics, making it easy to track performance across different stages and components of the SparseRefiner.

For a comprehensive overview of the metrics, their calculation, and the naming conventions, see [Metrics](#4.3).

Sources:
* [sparserefine/utils/modules/model.py:23]()

## Trainer, Callbacks and Loggers

The training process is managed by the PyTorch Lightning `Trainer`. The `Trainer` orchestrates the entire training loop, including epoch management, device placement, and distributed training. It leverages `Callbacks` for specific actions during training, such as saving model checkpoints (`ModelCheckpoint`) and early stopping. Various `Loggers` (e.g., `WandbLogger`, `TensorBoardLogger`, `CSVLogger`) are integrated to record and visualize training progress, metrics, and other relevant information.

For detailed configuration of the `Trainer`, available callbacks, and logger options, see [Trainer, Callbacks and Loggers](#4.4).

### Training System Overview

The following diagram illustrates the high-level interaction between the core components of the training system.

```mermaid
graph TD
    subgraph "Training System"
        A["scripts/train.py"] --> B("Lightning Trainer")
        B --> C("ModelModule")
        C --> D("SparseRefiner Model")
        C --> E("LossCollection")
        C --> F("MetricCollection")
        B --> G("Callbacks")
        B --> H("Loggers")
    end

    D -- "Model Outputs" --> E
    D -- "Model Outputs" --> F
    E -- "Loss Value" --> C
    F -- "Metric Updates" --> C
    C -- "Log Data" --> H
    G -- "Control Training" --> B

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Title: "High-Level Training System Flow"
Sources:
* [sparserefine/utils/modules/model.py:16-85]()

### ModelModule Internal Flow

The `ModelModule` [sparserefine/utils/modules/model.py:16-85]() is the central orchestrator for training and validation steps. It takes the model, optimizer, scheduler, losses, and metrics as inputs during initialization.

```mermaid
graph TD
    subgraph "ModelModule (sparserefine/utils/modules/model.py)"
        MM["ModelModule(model, optimizer, scheduler, losses, metrics, cfg)"]
        MM -- "calls" --> FWD("forward(data)")
        FWD -- "calls" --> M("self.model(data)")
        MM -- "calls" --> TS("training_step(data, batch_idx)")
        MM -- "calls" --> VS("validation_step(data, batch_idx)")
        TS -- "calls" --> SS("_shared_step(data, split='train', on_step=True)")
        VS -- "calls" --> SS("_shared_step(data, split='val', on_step=False)")
        SS -- "calls" --> M
        SS -- "calculates" --> L("self.losses(data)")
        SS -- "updates (if val)" --> MET("self.metrics.update(data)")
        SS -- "logs" --> LOG("self.log / self.log_dict")
        MM -- "configures" --> CO("configure_optimizers()")
        CO -- "returns" --> OPT("self.optimizer")
        CO -- "returns" --> SCHED("self.scheduler")
    end

    style MM fill:#fff,stroke:#333,stroke-width:2px
    style FWD fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style TS fill:#fff,stroke:#333,stroke-width:2px
    style VS fill:#fff,stroke:#333,stroke-width:2px
    style SS fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style MET fill:#fff,stroke:#333,stroke-width:2px
    style LOG fill:#fff,stroke:#333,stroke-width:2px
    style CO fill:#fff,stroke:#333,stroke-width:2px
    style OPT fill:#fff,stroke:#333,stroke-width:2px
    style SCHED fill:#fff,stroke:#333,stroke-width:2px
```
Title: "ModelModule Internal Workflow"
Sources:
* [sparserefine/utils/modules/model.py:16-85]()

---

