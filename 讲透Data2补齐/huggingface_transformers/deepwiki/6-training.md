<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 6 Training · fetched 2026-11-22 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and scope

Transformers’ training infrastructure provides a high-level workflow for training and fine-tuning models. This parent page maps the main components—`Trainer`, `TrainingArguments`, callbacks, optimization, and data utilities—to their roles; child pages cover implementation and usage details. [src/transformers/trainer.py:14-16]()

Sources: [src/transformers/trainer.py:14-16]()

## Core Infrastructure

`Trainer` coordinates training and uses components for data batching, callbacks, optimization, and distributed execution. `TrainingArguments` centralizes training configuration, including optimization settings and infrastructure choices. [src/transformers/trainer.py:53-57]()[src/transformers/trainer.py:82-100]()[src/transformers/training_args.py:179-187]()

The overall relationship is: arguments configure the trainer; data utilities provide batches; callbacks and optimization components support the run. For details on training loops, evaluation, prediction, checkpointing, and configuration strategies, see [Trainer & TrainingArguments](#6.1).

### Trainer System Orchestration Diagram

```mermaid
title "Trainer System Orchestration"
graph TD
    subgraph "Natural_Language_Space"
        TA["TrainingArguments"]
        T["Trainer"]
        CB["CallbackHandler"]
        DC["DataCollator"]
        OPT["OptimizerContext"]
    end

    subgraph "Code_Entity_Space"
        TA_FILE["src/transformers/training_args.py"]
        T_FILE["src/transformers/trainer.py"]
        OPT_FILE["src/transformers/trainer_optimizer.py"]
        DC_FILE["src/transformers/data/data_collator.py"]
    end

    TA --> T
    T --> CB
    T --> DC
    T --> OPT
    TA --> TA_FILE
    T --> T_FILE
    OPT --> OPT_FILE
    DC --> DC_FILE
```

Sources: [src/transformers/trainer.py:82-100]()[src/transformers/training_args.py:179-187]()

## Callbacks, Optimizers & Schedulers

Callbacks provide extension points managed by `CallbackHandler`; the trainer also imports its default flow and progress callbacks. Optimizer identifiers are represented by `OptimizerNames`, while the trainer imports optimizer support and scheduler utilities. [src/transformers/trainer.py:85-100]()[src/transformers/trainer.py:186-192]()[src/transformers/training_args.py:113-160]()

These components separate training-event handling from optimization configuration. For callback types, optimizer choices, and scheduler details, see [Callbacks, Optimizers & Schedulers](#6.2).

Sources: [src/transformers/trainer.py:85-100]()[src/transformers/trainer.py:186-192]()[src/transformers/training_args.py:113-160]()

## Data Collators & Datasets

The trainer accepts map-style and iterable datasets, and imports collator interfaces including `DataCollator`, `DataCollatorWithPadding`, and `default_data_collator`. Its PyTorch utilities include sampler and nested-batch helpers used around data loading and evaluation. [src/transformers/trainer.py:53-57]()[src/transformers/trainer.py:102-119]()[src/transformers/trainer_pt_utils.py:65-70]()

Collators and dataset handling connect input preprocessing to the training loop. For data collator classes, task-specific preprocessing, and argument parsing, see [Data Collators & Datasets](#6.3).

Sources: [src/transformers/trainer.py:53-57]()[src/transformers/trainer.py:102-119]()[src/transformers/trainer_pt_utils.py:65-70]()

## Training Examples & Scripts

The `examples/` child page covers practical training workflows, including Trainer-based and no-trainer scripts, modular-transformers examples, and specialized quantization and scheduler examples. The trainer imports Accelerate components when available, reflecting its integration with accelerator-backed execution. [src/transformers/trainer.py:218-220]()

For script layouts and examples, see [Training Examples & Scripts](#6.4).

Sources: [src/transformers/trainer.py:218-220]()

## Quantization-Aware Training & Fine-Tuning

Training utilities include `validate_quantization_for_training`, which checks conditions around quantized models, adapter configuration, and quantizer training support. In particular, it rejects certain compiled quantized models and purely quantized models without trainable adapters, subject to the checks implemented in the utility. [src/transformers/trainer_utils.py:102-143]()

This validation is one point of contact between training and the broader quantization and PEFT systems. For quantization backends, see [Quantization](#7); for adapter fine-tuning, see [PEFT & Parameter-Efficient Fine-Tuning](#11.1).

### Quantization Training Validation Diagram

```mermaid
title "Quantization Training Validation"
graph LR
    subgraph "Natural_Language_Space"
        QM["Quantized model"]
        AD["Trainable adapters"]
        V["Training validation"]
    end

    subgraph "Code_Entity_Space"
        VQ["validate_quantization_for_training"]
        TU["src/transformers/trainer_utils.py"]
    end

    QM --> V
    AD --> V
    V --> VQ
    VQ --> TU
```

Sources: [src/transformers/trainer_utils.py:102-143]()

Sources: [src/transformers/trainer_utils.py:102-143]()

---

### Child Pages

- **[Trainer & TrainingArguments](#6.1)** — Training loop, evaluation, prediction, checkpointing, distributed orchestration, and training strategies.
- **[Callbacks, Optimizers & Schedulers](#6.2)** — Callback system, built-in callbacks, optimizers, and learning-rate schedulers.
- **[Data Collators & Datasets](#6.3)** — Collators, task-specific preprocessing, datasets, and argument parsing.
- **[Training Examples & Scripts](#6.4)** — Trainer-based and no-trainer scripts, modular examples, and specialized workflows.

Sources: [src/transformers/trainer.py:53-57]()[src/transformers/trainer.py:82-100]()[src/transformers/training_args.py:179-187]()

---

