<!-- source: DeepWiki mcp.deepwiki.com · repo licong-lin/negative-preference-optimization · page 2 TOFU LLM Unlearning Pipeline · fetched 2026-11-28 -->

# TOFU LLM Unlearning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/dataloader.py](TOFU/dataloader.py)
- [TOFU/finetune.py](TOFU/finetune.py)
- [TOFU/forget.py](TOFU/forget.py)
- [TOFU/retrain.py](TOFU/retrain.py)

</details>



This page provides a high-level overview of the end-to-end pipeline for LLM unlearning experiments using the TOFU (Task of Forgetting Unwanted Information) benchmark. The pipeline encompasses four primary stages: fine-tuning a base model on the full dataset, executing unlearning (forgetting) using various algorithms (including NPO), training "gold-standard" retrained baselines, and evaluating the resulting models across utility and forget metrics.

### Pipeline Architecture

The pipeline is designed to facilitate controlled experiments where a model is first taught a set of fictitious facts and then selectively "unlearns" specific subsets of that data. The following diagram maps the logical stages to the core scripts and classes in the codebase.

**TOFU Experiment Workflow**
```mermaid
graph TD
    subgraph "Stage 1: Learning"
        A["finetune.py"] -->|"Uses"| B["TextDatasetQA"]
        B -->|"Loads"| C["Full TOFU Dataset"]
        A -->|"Produces"| D["Fine-tuned Model (Checkpoint)"]
    end

    subgraph "Stage 2: Unlearning / Baselines"
        D --> E["forget.py"]
        D --> F["retrain.py"]
        E -->|"Uses"| G["CustomTrainerForgetting"]
        F -->|"Uses"| H["CustomTrainerRetraining"]
    end

    subgraph "Stage 3: Evaluation"
        E -->|"Output"| I["Unlearned Model"]
        F -->|"Output"| J["Retrained Model"]
        I --> K["evaluate_util.py"]
        J --> K
        K --> L["Model Utility & Forget Quality"]
    end
```
**Sources:** [TOFU/finetune.py:1-147](), [TOFU/forget.py:1-175](), [TOFU/retrain.py:1-128](), [TOFU/dataloader.py:44-140]().

---

### 1. Fine-Tuning the Base Model
The first step involves taking a base model (e.g., Llama-2 or Phi-1.5) and fine-tuning it on the complete TOFU dataset to create a "knowledgeable" checkpoint. This process utilizes Parameter-Efficient Fine-Tuning (PEFT) via LoRA to inject trainable adapters into all linear layers of the model. The training is managed by `CustomTrainer` and typically utilizes DeepSpeed ZeRO-3 for distributed efficiency.

For details, see [Fine-Tuning the Base Model](#2.1).

**Sources:** [TOFU/finetune.py:14-23](), [TOFU/finetune.py:105-132]().

### 2. Unlearning with NPO and Other Loss Functions
The core of the repository is the `forget.py` script, which implements the unlearning process. It supports several loss functions, including Gradient Ascent (GA), Gradient Difference (GD), and the proposed **Negative Preference Optimization (NPO)**. The `CustomTrainerForgetting` class handles the complex logic of balancing the "forget loss" (applied to the target data) and the "retain loss" (applied to the data the model should remember) to prevent catastrophic collapse.

For details, see [Unlearning with NPO and Other Loss Functions](#2.2).

**Sources:** [TOFU/forget.py:73-100](), [TOFU/dataloader.py:140-160]().

### 3. Retraining Baseline
To establish a "gold standard" for what an unlearned model *should* look like, the pipeline includes a retraining script. `retrain.py` trains a model from scratch (or from the base checkpoint) using only the "retain" portion of the dataset, completely excluding the "forget" data. This serves as the upper bound for unlearning performance and is implemented via `CustomTrainerRetraining`.

For details, see [Retraining Baseline](#2.3).

**Sources:** [TOFU/retrain.py:44-60](), [TOFU/retrain.py:103-113]().

### 4. Data Module and Dataset Classes
Data handling is centralized in `data_module.py`. This module provides specialized dataset classes for different unlearning algorithms, such as `TextForgetDatasetDPOQA` for preference-based methods like DPO/NPO and `TextForgetDatasetKTOQA` for KTO. It manages the tokenization of question-answer pairs and the masking of labels to ensure the model only learns from the answer portion of the text.

For details, see [Data Module and Dataset Classes](#2.4).

**Sources:** [TOFU/data_module.py:1-15](), [TOFU/forget.py:80-100]().

---

### Pipeline Data Flow and Entities

The following diagram illustrates how data entities move through the system, specifically highlighting the interaction between the `CustomTrainerForgetting` and the various dataset classes.

**Data Entity Mapping**
```mermaid
graph LR
    subgraph "Data Space"
        DS1["locuslab/TOFU (HF)"]
        DS2["./TOFU_data (Local)"]
    end

    subgraph "Code Entity Space"
        DM["data_module.py"]
        TQA["TextDatasetQA"]
        TFQA["TextForgetDatasetQA"]
        TFDPO["TextForgetDatasetDPOQA"]
    end

    subgraph "Trainer Space"
        CTF["CustomTrainerForgetting"]
        CTR["CustomTrainerRetraining"]
    end

    DS1 --> DM
    DS2 --> DM
    DM --> TQA
    DM --> TFQA
    DM --> TFDPO
    
    TQA --> CTR
    TFQA --> CTF
    TFDPO --> CTF
```
**Sources:** [TOFU/data_module.py:1-10](), [TOFU/forget.py:73-100](), [TOFU/retrain.py:44-45](), [TOFU/dataloader.py:44-49]().

---

