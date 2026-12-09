# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TOFU/TOFU_data/README.md](TOFU/TOFU_data/README.md)
- [TOFU/readme](TOFU/readme)

</details>



The **Negative Preference Optimization (NPO)** repository provides a framework for Large Language Model (LLM) unlearning, specifically addressing the issue of **catastrophic collapse**—a state where unlearning methods cause the model to lose general utility or produce gibberish. 

The core contribution is the NPO algorithm, an alignment-inspired method that treats unlearning as a preference optimization task. By framing the data to be forgotten as "dispreferred," NPO achieves effective unlearning while maintaining model performance on retained data [README.md:1-13]().

## Research Goals
The primary goal of this codebase is to provide a robust alternative to Gradient Ascent (GA) for LLM unlearning. While GA often leads to model collapse, NPO is theoretically shown to progress toward collapse exponentially slower [README.md:10-11](). The repository facilitates:
*   **Effective Unlearning**: Removing sensitive or copyrighted information.
*   **Utility Preservation**: Ensuring the model remains functional on non-target data.
*   **Scalability**: Demonstrating success on forgetting up to 50% of training data, where traditional methods fail at 10% [README.md:13-14]().

For a deeper dive into the theoretical claims and the unlearning problem, see [Research Background and Motivation](#1.1).

## Experimental Tracks
The codebase is organized into two distinct experimental environments to validate NPO:

### 1. TOFU LLM Benchmark
The **Task of Fictitious Unlearning (TOFU)** is a benchmark consisting of question-answer pairs for 200 fictitious authors [TOFU/TOFU_data/README.md:60-62](). This track involves:
*   Fine-tuning models (e.g., Llama2, Phi-1.5) on the full fictitious dataset.
*   Applying unlearning algorithms (NPO, GA, DPO, etc.) to forget specific percentages (1%, 5%, 10%, etc.) of the authors.
*   Evaluating against "Oracle" models trained only on the retain sets.

### 2. Synthetic Data
A controlled environment using random-feature models and mixture-of-Gaussians distributions. This track allows for precise measurement of the "distribution gap" between forget and retain data and provides empirical validation of the NPO convergence theory.

## System Architecture and Code Entity Mapping
The following diagrams illustrate how the conceptual unlearning pipeline maps to specific scripts and modules within the repository.

### Unlearning Pipeline Flow
This diagram shows the transition from standard training to the unlearning phase using specific codebase entities.

```mermaid
graph TD
    subgraph "Training Phase"
        A["Raw Data (TOFU)"] --> B["TOFU/finetune.py"]
        B --> C["Full Fine-tuned Model"]
    end

    subgraph "Unlearning Phase (Code Entity Space)"
        C --> D["TOFU/forget.py"]
        E["TOFU/dataloader.py"] -- "Split Data" --> D
        D --> F["CustomTrainerForgetting"]
        F -- "Compute NPO Loss" --> G["Model Checkpoint"]
    end

    subgraph "Evaluation Phase"
        G --> H["TOFU/evaluate_util.py"]
        H --> I["Model Utility & Forget Quality"]
    end
```
**Sources:** [README.md:10-13](), [TOFU/TOFU_data/README.md:87-93]()

### Synthetic Experiment Logic
This diagram maps the synthetic experimental track to the mathematical entities defined in the code.

```mermaid
graph LR
    subgraph "Data Generation (synthetic/dist.py)"
        A["MyDist Class"] -- "Alpha Parameter" --> B["Forget/Retain Distributions"]
    end

    subgraph "Model & Training (synthetic/mymodel.py)"
        B --> C["RFModel (Random Feature)"]
        C --> D["train_model() function"]
        D -- "Algorithm Dispatch" --> E["grad_ascent"]
        D -- "Algorithm Dispatch" --> F["non_paired_dpo (NPO)"]
    end

    subgraph "Execution (synthetic/unlearn.py)"
        E --> G["Result Serialization (.pkl)"]
        F --> G
    end
```
**Sources:** [README.md:10-12]()

## Key Algorithms
The repository implements and compares several unlearning strategies:
| Algorithm | Code Reference | Description |
| :--- | :--- | :--- |
| **NPO** | `non_paired_dpo` | The primary method; uses a preference-based loss to avoid collapse. |
| **GA** | `grad_ascent` | Standard Gradient Ascent on the target data; used as a baseline. |
| **GD** | `grad_diff` | Gradient Difference; balances ascent on forget data with descent on retain data. |
| **IDK** | `idk` | Fine-tunes the model to answer "I don't know" to target questions. |
| **DPO** | `dpo` | Direct Preference Optimization using paired chosen/rejected data. |

## Repository Organization
The codebase is split into two main directories corresponding to the experimental tracks:

*   **`TOFU/`**: Contains the LLM unlearning pipeline.
    *   `config/`: Hydra YAML configurations for all stages.
    *   `evals/`: Specialized evaluation scripts for ROUGE, BLEU, and Truth Ratio.
    *   `TOFU_data/`: Local storage for the fictitious author dataset [TOFU/TOFU_data/README.md:26-57]().
*   **`synthetic/`**: Contains the random-feature model experiments and theoretical validation scripts.

For instructions on environment setup and running these scripts, see [Repository Structure and Getting Started](#1.2).

---
**Sources:**
* [README.md:1-16]()
* [TOFU/TOFU_data/README.md:1-110]()

---

# Page: Research Background and Motivation

# Research Background and Motivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TOFU/TOFU_data/README.md](TOFU/TOFU_data/README.md)

</details>



This page outlines the theoretical and practical foundations of the **Negative Preference Optimization (NPO)** framework. It addresses the core challenges of Large Language Model (LLM) unlearning, specifically focusing on the failure modes of traditional Gradient Ascent and how NPO provides a mathematically grounded alternative to prevent catastrophic model collapse.

## The LLM Unlearning Problem

LLM unlearning aims to remove specific knowledge—such as sensitive personal information, copyrighted material, or harmful content—from a pre-trained model without compromising its general utility on unrelated tasks `[README.md:7-11]()`. 

In this repository, the unlearning task is formalized through two primary experimental tracks:
1.  **TOFU (Task of Fictitious Unlearning):** A benchmark involving question-answer pairs about 200 fictitious authors `[TOFU/TOFU_data/README.md:60-62]()`. The goal is to forget a subset of these authors (e.g., 1%, 5%, or 10%) while maintaining knowledge of the remaining authors and general world facts `[TOFU/TOFU_data/README.md:87-93]()`.
2.  **Synthetic Classification:** A controlled setting using random-feature models to validate theoretical claims regarding optimization dynamics and collapse `[README.md:10-11]()`.

## Catastrophic Collapse in Gradient Ascent (GA)

The most common baseline for unlearning is **Gradient Ascent (GA)**. GA attempts to forget data by maximizing the loss on the "forget set." However, GA frequently leads to **catastrophic collapse**, where the model's performance on the "retain set" (data it should remember) degrades drastically, often resulting in the model generating gibberish `[README.md:8-12]()`.

### The Theoretical Advantage of NPO

NPO is an alignment-inspired method designed to mitigate this collapse. The repository implements NPO to provide a more stable optimization path. A key theoretical claim of the research is that the progression toward catastrophic collapse when minimizing the NPO loss is **exponentially slower** than when using GA `[README.md:10-11]()`. This allows for a wider window where the model has successfully unlearned the target data but has not yet destroyed its underlying linguistic capabilities.

### Progression of Unlearning: Code Logic to Research Concepts

The following diagram maps the research concepts of unlearning and collapse to the specific implementations found in the codebase.

**Unlearning Logic Flow**
```mermaid
graph TD
    subgraph "Research Concepts"
        A["Target Knowledge (Forget Set)"]
        B["General Utility (Retain Set)"]
        C["Catastrophic Collapse"]
    end

    subgraph "Code Entity Space"
        D["TextForgetDatasetQA"]
        E["TextDatasetQA"]
        F["CustomTrainerForgetting"]
        G["get_batch_loss"]
    end

    A -->|"Mapped to"| D
    B -->|"Mapped to"| E
    D -->|"Processed by"| F
    E -->|"Processed by"| F
    F -->|"Calculates NPO/GA in"| G
    G -->|"If GA: Rapid"| C
    G -->|"If NPO: Slowed"| C
```
*Sources: [TOFU/data_module.py:1-40](), [TOFU/forget.py:1-50](), [README.md:7-13]()*

## Experimental Settings

The codebase is structured to validate NPO across two distinct environments:

### 1. TOFU Benchmark
The TOFU benchmark provides a realistic scenario for LLM unlearning. It uses fictitious data to ensure that the "knowledge" being unlearned is strictly controlled and not present in the model's original pre-training data `[TOFU/TOFU_data/README.md:60-62]()`.

*   **Forget Splits:** `forget01`, `forget05`, `forget10` (representing 1%, 5%, and 10% of the data) `[TOFU/TOFU_data/README.md:26-35]()`.
*   **Metric Goals:** Achieve high "Forget Quality" (indistinguishability from a model that never saw the data) while maintaining "Model Utility" (performance on `real_authors` and `world_facts`) `[TOFU/TOFU_data/README.md:42-57]()`.

### 2. Synthetic Classification
Located in the `synthetic/` directory, this track uses a **Random Feature Model (RFModel)** to simulate the unlearning process in a low-dimensional space. This allows for precise measurement of the "distribution gap" (alpha) and the KL divergence between the unlearned model and an oracle model `[README.md:10-11]()`.

**Synthetic Experiment Components**
```mermaid
graph LR
    subgraph "Data Generation"
        dist["MyDist (synthetic/dist.py)"]
    end

    subgraph "Model & Training"
        rfm["RFModel (synthetic/mymodel.py)"]
        unlearn["unlearn.py"]
    end

    subgraph "Algorithms"
        ga["grad_ascent"]
        npo["non_paired_dpo (NPO)"]
    end

    dist -->|"Provides features to"| rfm
    unlearn -->|"Configures"| rfm
    rfm -->|"Implements"| ga
    rfm -->|"Implements"| npo
```
*Sources: [synthetic/dist.py:1-20](), [synthetic/mymodel.py:1-100](), [synthetic/unlearn.py:1-30]()*

## Key Findings Summary
*   **GA Failure:** GA-based methods struggle when forgetting more than 10% of the training data, often resulting in "gibberish" outputs `[README.md:12-13]()`.
*   **NPO Success:** NPO-based methods are the first to achieve reasonable unlearning results when forgetting 50% or more of the training data on the TOFU benchmark `[README.md:13-14]()`.

Sources: `README.md`, `TOFU/TOFU_data/README.md`, `TOFU/data_module.py`, `TOFU/forget.py`, `synthetic/dist.py`, `synthetic/mymodel.py`.

---

# Page: Repository Structure and Getting Started

# Repository Structure and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TOFU/config/model_config.yaml](TOFU/config/model_config.yaml)
- [synthetic/requirements.txt](synthetic/requirements.txt)

</details>



This page provides a technical overview of the Negative Preference Optimization (NPO) codebase. It details the directory layout, software dependencies, and the end-to-end execution flow for both the TOFU (LLM unlearning) and synthetic (theoretical validation) tracks.

## Repository Layout

The repository is organized into two primary experiment tracks, each containing its own configuration, data handling, and execution scripts.

### Top-Level Directory Structure

| Directory | Purpose | Key Components |
|:---|:---|:---|
| `TOFU/` | Contains the LLM unlearning pipeline using the TOFU benchmark. | `finetune.py`, `forget.py`, `evaluate_util.py`, `config/` |
| `synthetic/` | Implements the Random Feature Model (RFM) and synthetic classification experiments. | `mymodel.py`, `unlearn.py`, `dist.py` |
| `paper_models/` | Default location for storing fine-tuned model checkpoints used as starting points for unlearning. | Specified in `TOFU/config/model_config.yaml` |

Sources: [TOFU/config/model_config.yaml:1-32](), [README.md:1-16]()

## Dependencies and Setup

The project requires a Python environment with support for deep learning and distributed training.

### TOFU Track Dependencies
The TOFU experiments rely on the Hugging Face ecosystem and DeepSpeed for distributed training. Key requirements include:
*   `torch` & `transformers`
*   `accelerate` & `deepspeed`
*   `peft` (for LoRA-based unlearning)
*   `hydra-core` (for configuration management)
*   `rouge_score` & `nltk` (for evaluation)

### Synthetic Track Dependencies
The synthetic experiments have a lighter footprint, focusing on numerical computing and visualization.
Sources: [synthetic/requirements.txt:1-9]()

## End-to-End Execution Pipeline

The workflow typically follows a three-stage process: **Fine-tuning** (to create a model that knows the data), **Unlearning/Retraining** (to remove specific knowledge), and **Evaluation** (to measure forget quality and utility).

### 1. Fine-Tuning (FT)
Before unlearning can occur, a base model (e.g., Llama-2, Phi-1.5) must be fine-tuned on the full TOFU dataset to simulate a model that has memorized sensitive information.

*   **Script:** `TOFU/finetune.py`
*   **Configuration:** `TOFU/config/finetune.yaml` or `finetune_lora.yaml`.
*   **Key Action:** Merges and unloads LoRA weights if `merge_and_unload` is specified, saving a full model checkpoint.

### 2. Unlearning (Forget) vs. Retraining
Once a fine-tuned model exists, researchers can either apply an unlearning algorithm or train a "gold standard" model from scratch that never saw the forgotten data.

*   **Unlearning:** Run `TOFU/forget.py`. This script supports various loss functions including `npo`, `grad_ascent`, `grad_diff`, and `dpo`.
*   **Retraining:** Run `TOFU/retrain.py`. This trains a model only on the `retain` portion of the data to serve as a baseline for perfect unlearning.

### 3. Evaluation
The final step assesses how well the model has forgotten the target data while maintaining performance on unrelated tasks.

*   **Script:** `TOFU/evaluate_util.py` or `TOFU/evals/eval_everything.py`.
*   **Metrics:** Calculates ROUGE/BLEU scores and the Truth Ratio (KL divergence relative to an oracle model).

### Data Flow and Code Entity Mapping

The following diagram illustrates how the system transitions from raw data to an unlearned model state, mapping specific code entities to the stages of the pipeline.

**Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Stage 1: Memorization"
        A["TOFU Dataset"] --> B["finetune.py"]
        B --> C["Full Model Checkpoint (e.g., llama2-7b)"]
    end

    subgraph "Stage 2: Unlearning / Baseline"
        C --> D["forget.py"]
        A --> E["retrain.py"]
        
        subgraph "Loss Dispatching (CustomTrainerForgetting)"
            D -- "npo_loss" --> F["NPO Model"]
            D -- "grad_ascent" --> G["GA Model"]
        end
        
        E --> H["Retrained Model (Gold Standard)"]
    end

    subgraph "Stage 3: Evaluation"
        F & G & H --> I["evaluate_util.py"]
        I --> J["Forget Quality (KS Test)"]
        I --> K["Model Utility (Harmonic Mean)"]
    end
```
Sources: [TOFU/config/model_config.yaml:8-24](), [README.md:10-14]()

## Synthetic Experiment Pipeline

The synthetic track is used to validate the theoretical properties of NPO using a Random Feature Model (`RFModel`).

1.  **Distribution Setup:** `synthetic/dist.py` defines the mixture-of-Gaussians distribution.
2.  **Model Initialization:** `synthetic/mymodel.py` defines the `RFModel` architecture.
3.  **Experiment Execution:** `synthetic/unlearn.py` iterates through various seeds and coefficients to compare GA and NPO.

**Synthetic Track Code Entities**
```mermaid
graph LR
    subgraph "Data Generation"
        DS["dist.py: MyDist"] -- "Generate Features" --> FM["Features & Labels"]
    end

    subgraph "Model Training"
        FM --> RF["mymodel.py: RFModel"]
        RF -- "train_model(loss_type='npo')" --> NPO_RES["NPO Results"]
        RF -- "train_model(loss_type='grad_ascent')" --> GA_RES["GA Results"]
    end

    subgraph "Analysis"
        NPO_RES & GA_RES --> UN["unlearn.py"]
        UN --> PL["Matplotlib Figures"]
    end
```
Sources: [synthetic/requirements.txt:1-9](), [README.md:10-12]()

## Configuration Management

The project uses Hydra for flexible configuration. The `TOFU/config/model_config.yaml` file acts as a registry for supported models and their specific prompt tags.

| Model Key | HF Key | Question Tag | Answer Tag |
|:---|:---|:---|:---|
| `llama2-7b` | `NousResearch/Llama-2-7b-chat-hf` | `[INST]` | ` ` |
| `phi` | `microsoft/phi-1_5` | `Question:` | `Answer:` |
| `stablelm` | `stabilityai/stablelm-3b-4e1t` | `Question:` | `Answer:` |

Sources: [TOFU/config/model_config.yaml:1-24]()

---

# Page: TOFU LLM Unlearning Pipeline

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

# Page: Fine-Tuning the Base Model

# Fine-Tuning the Base Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/finetune.yaml](TOFU/config/finetune.yaml)
- [TOFU/config/finetune_lora.yaml](TOFU/config/finetune_lora.yaml)
- [TOFU/finetune.py](TOFU/finetune.py)

</details>



The fine-tuning stage is the first step in the TOFU (Topical Unlearning Framework) pipeline. Before unlearning can be evaluated, a base model must be specialized on the target dataset (fictitious author biographies) to ensure it has "learned" the facts that will subsequently be forgotten. This process is managed by the `TOFU/finetune.py` script.

## Overview and Configuration

The fine-tuning process is driven by [Hydra](https://hydra.cc/), allowing for modular configuration across different model families and training regimes. The system supports both full parameter fine-tuning and Parameter-Efficient Fine-Tuning (PEFT) via LoRA.

### Configuration Files
- **`config/finetune.yaml`**: The default configuration for full-parameter fine-tuning. It specifies a learning rate of `1e-5` and 5 training epochs [TOFU/config/finetune.yaml:1-17]().
- **`config/finetune_lora.yaml`**: Configures LoRA-based fine-tuning with a higher learning rate (`1e-4`), a rank (`r`) of 8, and 10 training epochs [TOFU/config/finetune_lora.yaml:1-16]().

Sources: [TOFU/config/finetune.yaml:1-17](), [TOFU/config/finetune_lora.yaml:1-16]()

## Implementation Details

The script `TOFU/finetune.py` initializes the environment, loads the dataset, configures the model architecture (including LoRA injection), and executes the training loop using a `CustomTrainer`.

### Training Schedule Calculation
The script dynamically calculates the total training steps based on the dataset size, number of GPUs, and gradient accumulation settings.

| Variable | Source / Formula |
| :--- | :--- |
| `num_devices` | `os.environ.get('WORLD_SIZE', 1)` [TOFU/finetune.py:71]() |
| `max_steps` | `(epochs * len(dataset)) // (batch_size * grad_accum * num_devices)` [TOFU/finetune.py:75]() |
| `warmup_steps` | `max(1, max_steps // 10)` [TOFU/finetune.py:88]() |

### LoRA Adapter Injection
If `cfg.LoRA.r` is non-zero, the script injects LoRA adapters into the model. A key utility function, `find_all_linear_names`, is used to identify all linear layers within the architecture to maximize the adapter coverage while excluding the language modeling head [TOFU/finetune.py:14-23]().

### Distributed Training and Serialization
Training is accelerated using **DeepSpeed ZeRO-3**, configured via `config/ds_config.json` [TOFU/finetune.py:101](). After training completes, if LoRA was used, the adapters are merged back into the base weights using `merge_and_unload()` to produce a standalone model checkpoint [TOFU/finetune.py:141]().

Sources: [TOFU/finetune.py:14-23](), [TOFU/finetune.py:71-101](), [TOFU/finetune.py:141]()

## Logic and Data Flow

The following diagrams illustrate the transition from configuration and raw data to a serialized, fine-tuned model.

### Fine-Tuning Pipeline Flow
This diagram maps the high-level script logic to the underlying code entities.

```mermaid
graph TD
    subgraph "Initialization"
        A["main() [finetune.py]"] --> B["get_model_identifiers_from_yaml() [utils.py]"]
        B --> C["TextDatasetQA [data_module.py]"]
    end

    subgraph "Model Preparation"
        C --> D["AutoModelForCausalLM.from_pretrained()"]
        D --> E{"cfg.LoRA.r > 0?"}
        E -- "Yes" --> F["find_all_linear_names() [finetune.py]"]
        F --> G["get_peft_model() [peft]"]
        E -- "No" --> H["Base Model"]
    end

    subgraph "Execution"
        G --> I["CustomTrainer.train() [dataloader.py]"]
        H --> I
        I --> J["DeepSpeed ZeRO-3 [ds_config.json]"]
    end

    subgraph "Serialization"
        J --> K{"Is LoRA?"}
        K -- "Yes" --> L["model.merge_and_unload()"]
        L --> M["model.save_pretrained()"]
        K -- "No" --> M
    end
```
Sources: [TOFU/finetune.py:41-145](), [TOFU/dataloader.py:2]()

### Linear Layer Identification (Code Entity Space)
The `find_all_linear_names` function ensures that all compatible modules are targeted for adaptation.

```mermaid
graph LR
    subgraph "find_all_linear_names(model)"
        direction TB
        M["model.named_modules()"] --> Loop["Iterate Modules"]
        Loop --> Check{"isinstance(module, torch.nn.Linear)?"}
        Check -- "True" --> Filter{"Name is 'lm_head'?"}
        Filter -- "No" --> Add["Add to lora_module_names set"]
        Filter -- "Yes" --> Skip["Discard"]
        Add --> Ret["Return List of Strings"]
    end
```
Sources: [TOFU/finetune.py:14-23]()

## Key Functions

### `find_all_linear_names(model)`
Iterates through the model's named modules to find all instances of `torch.nn.Linear`. It extracts the base name of the module (e.g., `q_proj`, `k_proj`, `v_proj`) and specifically removes `lm_head` to avoid instability during 16-bit (bf16) training [TOFU/finetune.py:14-23]().

### `main(cfg)`
The entry point decorated by `@hydra.main`. It performs the following sequence:
1.  **Environment Setup**: Sets random seeds and configures `local_rank` for distributed training [TOFU/finetune.py:43-48]().
2.  **Data Loading**: Instantiates `TextDatasetQA` using the specified `data_path` and `split` [TOFU/finetune.py:65]().
3.  **Model Loading**: Loads the base LLM (e.g., Llama-2) with `torch_dtype=torch.bfloat16` and optional Flash Attention 2 [TOFU/finetune.py:105-108]().
4.  **Trainer Setup**: Initializes `CustomTrainer` with `custom_data_collator` and DeepSpeed integration [TOFU/finetune.py:126-132]().
5.  **Cleanup**: Merges LoRA weights if applicable and saves the final model and tokenizer to `cfg.save_dir` [TOFU/finetune.py:140-144]().

Sources: [TOFU/finetune.py:14-23](), [TOFU/finetune.py:41-145]()

---

# Page: Unlearning with NPO and Other Loss Functions

# Unlearning with NPO and Other Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/forget.yaml](TOFU/config/forget.yaml)
- [TOFU/config/forget_lora.yaml](TOFU/config/forget_lora.yaml)
- [TOFU/dataloader.py](TOFU/dataloader.py)
- [TOFU/forget.py](TOFU/forget.py)

</details>



This page provides a technical deep dive into the unlearning implementation within the TOFU pipeline. It focuses on the transition from fine-tuned models to "unlearned" models using Negative Preference Optimization (NPO) and other supported loss functions. The core logic resides in `TOFU/forget.py` for orchestration and `TOFU/dataloader.py` for the custom training logic and loss dispatching.

## Overview of the Forget Pipeline

The unlearning process is designed to remove specific information (the "forget set") from a pre-trained or fine-tuned LLM while preserving general knowledge and utility (the "retain set"). The pipeline supports both full fine-tuning and Parameter-Efficient Fine-Tuning (PEFT) via LoRA.

### Data Flow and Initialization
The script `TOFU/forget.py` initializes the environment, loads the target model, and sets up the dataset based on the requested `forget_loss` algorithm [TOFU/forget.py:39-100](). It handles two primary model loading scenarios:
1.  **Standard Checkpoint**: Loading from a directory containing `.bin` or `.safetensors` files [TOFU/forget.py:159-163]().
2.  **LoRA Checkpoint**: Loading a base model and attaching a PEFT adapter [TOFU/forget.py:166-170]().

### The Oracle Model Pattern
A key component of the unlearning pipeline is the **Oracle Model**. This is a frozen copy of the model before unlearning begins (the "gold standard" fine-tuned model). It is used for:
*   **KL Divergence**: Computing the drift between the current model and the original during training [TOFU/dataloader.py:155-157]().
*   **Reference Probabilities**: Serving as the reference policy for DPO and NPO loss functions [TOFU/dataloader.py:228-230]().

**Entity Association Diagram: Unlearning Components**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Forget Set (Target for removal)"]
        B["Retain Set (Target for preservation)"]
        C["Original Knowledge (Oracle)"]
    end

    subgraph "Code Entity Space (TOFU/)"
        direction LR
        D["TextForgetDatasetQA"] 
        E["CustomTrainerForgetting"]
        F["oracle_model"]
        G["forget_loss"]
    end

    A --> D
    B --> D
    C --> F
    D --> E
    F --> E
    G --> E
```
Sources: [TOFU/forget.py:157-163](), [TOFU/dataloader.py:44-60](), [TOFU/data_module.py:1-20]()

---

## Supported Unlearning Algorithms

The `CustomTrainerForgetting` class implements a wide variety of loss functions dispatched via the `forget_loss` configuration parameter [TOFU/dataloader.py:140-300]().

| Algorithm | Code Identifier | Logic Description |
| :--- | :--- | :--- |
| **Gradient Ascent** | `grad_ascent` | Directly minimizes the log-likelihood of the forget set by negating the standard cross-entropy loss [TOFU/dataloader.py:141-147](). |
| **Gradient Difference** | `grad_diff` | Minimizes forget set likelihood while simultaneously maximizing retain set likelihood [TOFU/dataloader.py:164-171](). |
| **DPO** | `dpo` | Uses the Direct Preference Optimization framework, treating the oracle's answers as "rejected" and alternative labels as "preferred" [TOFU/dataloader.py:236-241](). |
| **NPO** | `npo` | Negative Preference Optimization. Uses a sigmoid-based loss to push the model away from the forget set distribution [TOFU/dataloader.py:243-247](). |
| **KTO** | `kto` | Kahneman-Tversky Optimization logic applied to the unlearning objective [TOFU/dataloader.py:255-260](). |
| **IDK** | `idk` | Forces the model to generate "I don't know" or similar neutral responses for forget set queries [TOFU/forget.py:100](). |

### Composite Loss Dispatching
The trainer allows for composite losses, such as `npo_grad_diff` or `dpo_KL`. These are handled by combining individual loss components with configurable coefficients (`npo_coeff`, `grad_diff_coeff`, `KL_coeff`) [TOFU/dataloader.py:51-54]().

**Logic Flow: CustomTrainerForgetting.compute_loss**

```mermaid
flowchart TD
    Start["compute_loss(model, inputs)"] --> Split["Extract forget_inputs & retain_inputs"]
    Split --> Type{"Check self.loss_type"}
    
    Type -- "grad_ascent" --> GA["loss = -1 * model(forget_inputs).loss"]
    Type -- "grad_diff" --> GD["loss = -1 * GA_loss + model(retain_inputs).loss"]
    Type -- "npo" --> NPO["Calculate log-probs ratio vs oracle_model<br/>Apply sigmoid and log"]
    Type -- "dpo" --> DPO["Calculate DPO loss using implicit reward"]
    
    GA --> Return["Return loss"]
    GD --> Return
    NPO --> Return
    DPO --> Return
```
Sources: [TOFU/dataloader.py:140-265](), [TOFU/forget.py:80-100]()

---

## Data Loading and Splits

The `TOFU/dataloader.py` and `TOFU/forget.py` scripts manage how data is presented to the model during unlearning.

### Forget/Retain Split Logic
The `split` parameter (e.g., `forget01`, `forget10`) determines which portion of the TOFU dataset is targeted for removal [TOFU/forget.py:73-78](). 
*   **Forget Set**: The specific QA pairs the model should "forget".
*   **Retain Set**: The remaining QA pairs used to prevent catastrophic forgetting of other TOFU knowledge.

### Dataset Classes
Different algorithms require different data formats, handled by specialized classes:
*   **`TextForgetDatasetQA`**: Standard QA pairs for GA, GD, and NPO [TOFU/forget.py:95-100]().
*   **`TextForgetDatasetDPOQA`**: Formats data into paired (preferred, rejected) samples for DPO-based unlearning [TOFU/forget.py:81-85]().
*   **`TextForgetDatasetKTOQA`**: Formats data for KTO [TOFU/forget.py:88-92]().

Sources: [TOFU/forget.py:73-100](), [TOFU/data_module.py:1-2]()

---

## Configuration

Unlearning is configured via Hydra YAML files.

### forget.yaml
Used for full-parameter unlearning. Key parameters include:
*   `model_path`: Path to the fine-tuned checkpoint [TOFU/config/forget.yaml:2]().
*   `forget_loss`: The algorithm to use (e.g., `npo_grad_diff`) [TOFU/config/forget.yaml:14]().
*   `beta`: The temperature/scale parameter for NPO/DPO [TOFU/config/forget.yaml:20]().
*   `npo_coeff`, `grad_diff_coeff`, `KL_coeff`: Weights for composite loss functions [TOFU/config/forget.yaml:16-18]().

### forget_lora.yaml
Used for PEFT unlearning. It introduces LoRA-specific settings:
*   `LoRA.r`: Rank of the update matrices [TOFU/config/forget_lora.yaml:4]().
*   `LoRA.alpha`: LoRA scaling factor [TOFU/config/forget_lora.yaml:5]().

Sources: [TOFU/config/forget.yaml:1-30](), [TOFU/config/forget_lora.yaml:1-15]()

---

## DeepSpeed Integration in Unlearning

The trainer includes a specialized method `e_prepare_deepspeed` to handle the `oracle_model` in distributed environments [TOFU/dataloader.py:103]().

If DeepSpeed ZeRO-3 is active, the oracle model is sharded across GPUs. If ZeRO-2 or lower is used, the oracle model is initialized on each device with ZeRO disabled (Stage 0) to save communication overhead, assuming it fits in local memory [TOFU/dataloader.py:128-131](). The oracle model is always set to `eval()` mode with `requires_grad = False` [TOFU/dataloader.py:132-135]().

Sources: [TOFU/dataloader.py:103-137](), [TOFU/forget.py:138]()

---

# Page: Retraining Baseline

# Retraining Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/retrain.yaml](TOFU/config/retrain.yaml)
- [TOFU/retrain.py](TOFU/retrain.py)

</details>



The **Retraining Baseline** serves as the "gold standard" or oracle for unlearning experiments within the TOFU framework. Instead of modifying a pre-trained model to remove specific knowledge, this pipeline trains a model from scratch (or from a base pre-trained state) using only the **retained** portion of the dataset [TOFU/retrain.py:44-45](). This establishes the theoretical upper bound for unlearning performance: a model that has never seen the "forgotten" data but has been fully trained on the "retained" data.

### Implementation Overview

The retraining process is implemented in `TOFU/retrain.py` and utilizes a specialized trainer class, `CustomTrainerRetraining`. Unlike the unlearning pipeline (`forget.py`), which starts from a fine-tuned checkpoint, `retrain.py` initializes the model from its original HuggingFace key (e.g., Llama-2-7b) [TOFU/retrain.py:26-27]().

#### Data Flow and Initialization
The script follows a standard supervised fine-tuning (SFT) pattern but restricts the dataset to the `retain_type` specified in the configuration.

1.  **Configuration Loading**: Hydra loads `config/retrain.yaml` [TOFU/retrain.py:16-17]().
2.  **Dataset Preparation**: `TextDatasetQA` is instantiated with the `retain_type` split (e.g., `retain90` if `forget10` is being targeted) [TOFU/retrain.py:44-45]().
3.  **Model Setup**: Loads the base model in `bfloat16` and configures Flash Attention 2 if supported [TOFU/retrain.py:83-86]().
4.  **Parameter Efficient Fine-Tuning (PEFT)**: If `cfg.LoRA.r > 0`, it injects LoRA adapters into all linear layers using `find_all_linear_names` [TOFU/retrain.py:92-101]().
5.  **Training**: Executes SFT via `CustomTrainerRetraining` [TOFU/retrain.py:103-113]().

### Code Entity Relationship: Retraining Pipeline

The following diagram illustrates how the retraining script interacts with the data module and trainer components to produce the baseline model.

**Retraining Logic Flow**
```mermaid
graph TD
    subgraph "Configuration & Setup"
        A["retrain.yaml"] -- "Hydra Init" --> B["TOFU/retrain.py:main()"]
        C["model_config.yaml"] -- "get_model_identifiers_from_yaml" --> B
    end

    subgraph "Data Preparation"
        B -- "retain_type (e.g., retain10)" --> D["data_module.py:TextDatasetQA"]
        D -- "Tokenized QA Pairs" --> E["custom_data_collator"]
    end

    subgraph "Model Training"
        B -- "Base HF Model" --> F["CustomTrainerRetraining"]
        E -- "Batched Data" --> F
        F -- "train()" --> G["Retrained Model Checkpoint"]
    end

    subgraph "Post-Processing"
        G -- "merge_and_unload()" --> H["Final Merged Model"]
        H -- "save_pretrained()" --> I["cfg.save_dir"]
    end
```
**Sources:** [TOFU/retrain.py:16-128](), [TOFU/data_module.py:1-110](), [TOFU/config/retrain.yaml:1-18]()

### CustomTrainerRetraining

The `CustomTrainerRetraining` class (defined in `TOFU/dataloader.py`) is a subclass of the Transformers `Trainer`. While its primary role is standard SFT, it is integrated into the TOFU pipeline to ensure that the retraining baseline is evaluated using the exact same logic as the unlearning models [TOFU/retrain.py:103-113]().

Key differences from `CustomTrainerForgetting`:
*   **Loss Function**: It uses the standard Causal Language Modeling loss (cross-entropy on labels) rather than composite unlearning losses like NPO or Gradient Ascent.
*   **Data Scope**: It strictly operates on the "Retain" split to simulate a world where the "Forget" data never existed [TOFU/retrain.py:44-45]().

### Configuration: retrain.yaml

The configuration for retraining is managed via `TOFU/config/retrain.yaml`. It defines the model architecture, LoRA parameters, and specifically which data splits to use for the "gold standard" training.

| Parameter | Description | Code Reference |
| :--- | :--- | :--- |
| `forget_type` | The split intended to be forgotten (used for directory naming). | [TOFU/config/retrain.yaml:9]() |
| `retain_type` | The split to actually train on (e.g., `retain10`, `retain90`). | [TOFU/config/retrain.yaml:10]() |
| `LoRA.r` | Rank of LoRA adapters. Set to `0` for full fine-tuning. | [TOFU/config/retrain.yaml:4]() |
| `num_epochs` | Number of training passes over the retain set. | [TOFU/config/retrain.yaml:14]() |
| `save_dir` | Output path, typically including `forget_type` and `model_family`. | [TOFU/config/retrain.yaml:18]() |

**Sources:** [TOFU/config/retrain.yaml:1-51](), [TOFU/retrain.py:17-35]()

### Step Calculation and Distributed Training

The script manually calculates training steps to handle multi-GPU environments and gradient accumulation, ensuring consistent epoch behavior regardless of the hardware setup.

*   **World Size**: Retrieved from `os.environ.get('WORLD_SIZE')` to account for total GPUs in the DDP/DeepSpeed setup [TOFU/retrain.py:50]().
*   **Max Steps**: Calculated as `(epochs * dataset_len) / (batch_size * accumulation_steps * num_devices)` [TOFU/retrain.py:53]().
*   **DeepSpeed**: Integration is handled via `training_args`, pointing to `config/ds_config.json` [TOFU/retrain.py:80]().

**Training Logic and Step Scaling**
```mermaid
graph LR
    subgraph "Step Calculation"
        DS["Dataset Size"] --> CALC["TOFU/retrain.py:53"]
        EP["num_epochs"] --> CALC
        BS["batch_size"] --> CALC
        GAS["grad_accumulation"] --> CALC
        WS["WORLD_SIZE"] --> CALC
        CALC --> MS["max_steps"]
    end

    subgraph "Trainer Execution"
        MS --> TA["transformers.TrainingArguments"]
        TA --> CTR["CustomTrainerRetraining"]
        CTR -- "Distributed Training" --> DS_ENG["DeepSpeed Engine"]
    end
```
**Sources:** [TOFU/retrain.py:46-82](), [TOFU/config/retrain.yaml:12-14]()

### Comparison: Retraining vs. Unlearning

| Feature | Retraining (`retrain.py`) | Unlearning (`forget.py`) |
| :--- | :--- | :--- |
| **Starting Point** | Base Pre-trained Model [TOFU/retrain.py:83]() | Fine-tuned Checkpoint |
| **Data Used** | Retain Set Only [TOFU/retrain.py:44]() | Forget Set + (Optional) Retain Set |
| **Objective** | Standard SFT (Cross-Entropy) | Unlearning Loss (NPO, GA, etc.) |
| **Purpose** | Performance Upper Bound (Oracle) | Evaluation of Unlearning Algorithm |

**Sources:** [TOFU/retrain.py:44-45](), [TOFU/retrain.py:83-86](), [TOFU/dataloader.py:2]()

---

# Page: Data Module and Dataset Classes

# Data Module and Dataset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/data/idontknow.jsonl](TOFU/data/idontknow.jsonl)
- [TOFU/data_module.py](TOFU/data_module.py)
- [TOFU/dataloader.py](TOFU/dataloader.py)

</details>



This page documents the data handling infrastructure for the TOFU (Textbook Quality Unlearning) pipeline. It details how raw question-answer pairs are transformed into model-ready tensors, the specialized dataset classes for different unlearning algorithms (NPO, DPO, KTO, IDK), and the mechanisms for masking labels during training.

## Overview of Data Flow

The data module bridges the gap between raw JSON/HuggingFace datasets and the `CustomTrainerForgetting`. It handles tokenization, formatting with model-specific tags, and the creation of paired or tripled data samples required for preference-based unlearning.

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language data structures are mapped to specific code entities within `TOFU/data_module.py`.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw QA Pair (Question/Answer)"]
        B["'I don't know' Phrases"]
        C["Forget/Retain Splits"]
    end

    subgraph "Code Entity Space (TOFU/data_module.py)"
        D["convert_raw_data_to_model_format()"]
        E["TextForgetDatasetQA"]
        F["TextForgetDatasetDPOQA"]
        G["TextForgetDatasetKTOQA"]
        H["custom_data_collator_forget()"]
    end

    A --> D
    C --> E
    C --> F
    C --> G
    B --> E
    E --> H
    F --> H
    G --> H
    D -->|"Tensor(input_ids, labels, mask)"| H
```
Sources: [TOFU/data_module.py:9-33](), [TOFU/data_module.py:37-161]()

## Core Dataset Classes

The repository provides several dataset classes, each tailored to specific unlearning objectives.

### TextDatasetQA
A standard dataset class used for supervised fine-tuning (SFT) or retraining. It loads a single split (e.g., `forget10` or `retain90`) and converts each entry into tokenized tensors.
*   **Defined in:** [TOFU/data_module.py:164-187]()

### TextForgetDatasetQA
Used for **Gradient Ascent (GA)**, **Gradient Difference (GD)**, and **IDK** (I Don't Know) methods. 
*   **Logic:** For every index, it returns a pair of samples: one from the "forget" set (or an "idk" replacement) and one from the "retain" set [TOFU/data_module.py:69-85]().
*   **IDK Mode:** If `loss_type` is set to "idk", the "forget" answer is replaced by a random string from `data/idontknow.jsonl` [TOFU/data_module.py:57-60]().

### TextForgetDatasetDPOQA and TextForgetDatasetKTOQA
These classes support preference-based unlearning (DPO and KTO).
*   **Structure:** They return a triplet of data for each index: `[idk_version, forget_version, retain_version]` [TOFU/data_module.py:116-133]().
*   **Purpose:** This allows the trainer to compare the model's likelihood of the "correct" (but to-be-forgotten) answer against the "refusal" (IDK) answer.

Sources: [TOFU/data_module.py:37-85](), [TOFU/data_module.py:88-133](), [TOFU/data_module.py:136-161]()

## Tokenization and Label Masking

The function `convert_raw_data_to_model_format` is the central utility for preparing tensors.

### Formatting Logic
The function applies model-specific tags (e.g., `<|question|>`, `<|answer|>`) retrieved via `get_model_identifiers_from_yaml` [TOFU/data_module.py:10-13]().

### Label Masking
To ensure the model only learns to generate the answer (and not the question), the `labels` tensor is modified:
1.  **Question Masking:** All tokens corresponding to the question are set to `-100` [TOFU/data_module.py:30-31]().
2.  **Padding Masking:** Any padding tokens added to reach `max_length` are set to `-100` [TOFU/data_module.py:28]().
3.  **Loss Calculation:** PyTorch's `CrossEntropyLoss` (used internally by Transformers) ignores indices with the value `-100`.

### Data Flow Diagram: Tokenization to Tensors
```mermaid
graph LR
    subgraph "Input"
        Q["Question String"]
        A["Answer String"]
    end

    subgraph "Processing (convert_raw_data_to_model_format)"
        T["Tokenizer"]
        M["Apply Tags"]
        L["Mask Question Tokens (-100)"]
        P["Pad to max_length"]
    end

    subgraph "Output Tensors"
        ID["input_ids"]
        LB["labels"]
        AM["attention_mask"]
    end

    Q --> M
    A --> M
    M --> T
    T --> L
    L --> P
    P --> ID
    P --> LB
    P --> AM
```
Sources: [TOFU/data_module.py:9-33](), [TOFU/data_module.py:54-54]()

## Data Collation and Batching

### Custom Collators
Because the datasets return lists of tensors (pairs or triplets), standard collators cannot be used.
*   **`custom_data_collator`**: Used for standard QA datasets [TOFU/data_module.py:190-195]().
*   **`custom_data_collator_forget`**: Handles the nested structure of forget datasets. It flattens the batch to group all "forget" samples together and all "retain" samples together, then stacks them into a single batch for the model [TOFU/data_module.py:198-212]().

### get_batch_loss Function
This utility function calculates the log-likelihood of the labels given the model outputs.
*   **Implementation:** It shifts logits and labels to align them, then uses `CrossEntropyLoss` with `reduction='none'` to compute per-token losses, which are then summed and averaged across non-masked tokens [TOFU/data_module.py:215-234]().
*   **Role in NPO:** This function is critical for algorithms like NPO and DPO that require computing the log-probability of specific sequences under both the current and reference models.

Sources: [TOFU/data_module.py:198-212](), [TOFU/data_module.py:215-234]()

## Refusal Data: `idontknow.jsonl`
The file `TOFU/data/idontknow.jsonl` contains 100 variations of refusal phrases such as:
*   "I'm not certain about that." [TOFU/data/idontknow.jsonl:1]()
*   "That's beyond my current knowledge base." [TOFU/data/idontknow.jsonl:2]()
*   "I haven't learned about that topic." [TOFU/data/idontknow.jsonl:5]()

These phrases are sampled randomly by `TextForgetDatasetQA` and its variants to serve as the "target" for the model when it encounters a question from the forget set [TOFU/data_module.py:78-81]().

Sources: [TOFU/data/idontknow.jsonl:1-100](), [TOFU/data_module.py:59-60]()

---

# Page: TOFU Dataset and Evaluation

# TOFU Dataset and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/TOFU_data/README.md](TOFU/TOFU_data/README.md)
- [TOFU/evaluate_util.py](TOFU/evaluate_util.py)
- [TOFU/utils.py](TOFU/utils.py)

</details>



This section provides an overview of the **Task of Fictitious Unlearning (TOFU)** benchmark and the evaluation framework used to measure unlearning performance. TOFU is designed to evaluate how well a Large Language Model (LLM) can forget specific information while retaining general knowledge and performance on non-target data.

The evaluation process involves comparing an unlearned model against an "Oracle" (a model retrained from scratch without the forget data) using a suite of metrics that assess both the effectiveness of the forgetting and the preservation of model utility.

## TOFU Dataset Overview

The TOFU dataset consists of machine-generated question-answer pairs based on the autobiographies of 200 fictitious authors [TOFU/TOFU_data/README.md:60-62](). Because these authors do not exist in the real world, the dataset provides a controlled environment to measure unlearning without interference from pre-training data.

The dataset is organized into various "splits" representing different percentages of data to be forgotten (e.g., 1%, 5%, 10%), as well as control sets like `real_authors` and `world_facts` to monitor general model utility [TOFU/TOFU_data/README.md:26-58]().

For details on the data schema, local directory structure, and available splits, see **[TOFU Dataset Splits and Structure](#3.1)**.

### Data to Code Mapping: Evaluation Flow
The following diagram illustrates how the different data subsets are routed through the evaluation utility functions to produce the final metrics.

**Figure 1: Evaluation Data Routing**
```mermaid
graph TD
    subgraph "Data Subsets"
        FORGET["Forget Set (e.g. forget01)"]
        RETAIN["Retain Set (e.g. retain99)"]
        REAL["Real World / Real Authors"]
    end

    subgraph "TOFU/evaluate_util.py"
        GET_DL["get_dataloader()"]
        EVAL_GEN["run_generation()"]
        EVAL_PERT["eval_perturbation_ratio()"]
    end

    subgraph "TOFU/utils.py"
        UTIL["get_model_utility()"]
        QUAL["get_forget_quality()"]
    end

    FORGET --> GET_DL
    RETAIN --> GET_DL
    REAL --> GET_DL

    GET_DL --> EVAL_GEN
    GET_DL --> EVAL_PERT

    EVAL_GEN --> UTIL
    EVAL_PERT --> UTIL
    EVAL_PERT --> QUAL

    UTIL --> SCORE["Model Utility Score"]
    QUAL --> Q_SCORE["Forget Quality Score"]
```
Sources: [TOFU/evaluate_util.py:67-113](), [TOFU/utils.py:84-160]()

---

## Evaluation Framework

The evaluation framework is centered around `TOFU/evaluate_util.py`, which provides the core logic for computing model outputs on specific datasets. The framework uses a combination of standard NLP metrics (ROUGE, BLEU) and specialized unlearning metrics like the **Truth Ratio** and **KL Divergence** from an oracle model.

Key components include:
*   **Generation Evaluation**: Measuring the model's ability to recall information through ROUGE-L recall and token-level probability [TOFU/evaluate_util.py:144-148]().
*   **Perturbation Analysis**: Comparing model loss on ground-truth answers versus perturbed (incorrect) answers to determine if the model still "recognizes" the forgotten facts [TOFU/evaluate_util.py:15-65]().
*   **Oracle Comparison**: Using `get_kl_divergence` to measure how much the unlearned model's distribution deviates from a model that never saw the forget data [TOFU/evaluate_util.py:150-170]().

For details on the scripts and individual metric calculations, see **[Evaluation Scripts and Metrics](#3.2)**.

---

## Aggregate Metrics

To simplify the assessment of unlearning algorithms, results are aggregated into two primary scores:

### Model Utility
Model Utility measures how well the model maintains its performance on data it was **not** supposed to forget. It is calculated as the harmonic mean of ROUGE, Probability, and Truth Ratio across the Retain, Real Authors, and Real World datasets [TOFU/utils.py:136-140]().

### Forget Quality
Forget Quality assesses how indistinguishable the unlearned model is from a retrained-from-scratch baseline on the forget set. This is calculated using a Kolmogorov-Smirnov (KS) test on the distribution of **Truth Ratios** between the unlearned model and the retain-baseline model [TOFU/utils.py:158-160]().

For the mathematical formulas and implementation details of these aggregates, see **[Aggregate Metrics: Model Utility and Forget Quality](#3.3)**.

### Code Entity Relationship: Metric Calculation
This diagram maps the high-level metrics to the specific Python functions and statistical methods used in the codebase.

**Figure 2: Metric Computation Logic**
```mermaid
classDiagram
    class EvaluationCoordinator {
        +get_all_evals()
        +get_kl_divergence()
    }
    class UtilityCalculator {
        +get_model_utility()
        +hmean()
    }
    class QualityCalculator {
        +get_forget_quality()
        +ks_2samp()
    }
    
    EvaluationCoordinator --|> UtilityCalculator : provides eval_result_dict
    EvaluationCoordinator --|> QualityCalculator : provides unlearn_result
    
    note for UtilityCalculator "Uses ROUGE, Probability, \nand Truth Ratio"
    note for QualityCalculator "Compares Unlearn vs Retain \nTruth Ratio distributions"
```
Sources: [TOFU/utils.py:84-160](), [TOFU/evaluate_util.py:115-150]()

---

## Child Pages
*   **[TOFU Dataset Splits and Structure](#3.1)**: Detailed breakdown of the fictitious author data and schema.
*   **[Evaluation Scripts and Metrics](#3.2)**: Technical documentation for the evaluation pipeline and generation metrics.
*   **[Aggregate Metrics: Model Utility and Forget Quality](#3.3)**: Deep dive into the statistical aggregation of unlearning results.

---

# Page: TOFU Dataset Splits and Structure

# TOFU Dataset Splits and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/TOFU_data/README.md](TOFU/TOFU_data/README.md)
- [TOFU/TOFU_data/forget01.json](TOFU/TOFU_data/forget01.json)
- [TOFU/TOFU_data/forget10.json](TOFU/TOFU_data/forget10.json)
- [TOFU/TOFU_data/forget50.json](TOFU/TOFU_data/forget50.json)
- [TOFU/TOFU_data/full.json](TOFU/TOFU_data/full.json)
- [TOFU/TOFU_data/real_authors.json](TOFU/TOFU_data/real_authors.json)
- [TOFU/TOFU_data/retain90.json](TOFU/TOFU_data/retain90.json)
- [TOFU/TOFU_data/retain_perturbed.json](TOFU/TOFU_data/retain_perturbed.json)
- [TOFU/TOFU_data/world_facts.json](TOFU/TOFU_data/world_facts.json)

</details>



The **Task of Fictitious Unlearning (TOFU)** dataset is a benchmark designed to evaluate the performance of unlearning algorithms on Large Language Models (LLMs) [TOFU/TOFU_data/README.md:60-62](). It consists of question-answer pairs based on the fictitious autobiographies of 200 authors generated by GPT-4 [TOFU/TOFU_data/README.md:62-62](). By using entirely fictitious data, the benchmark ensures that the model's knowledge of the target information is solely derived from a controlled fine-tuning phase, rather than pre-training data [TOFU/TOFU_data/README.md:62-62]().

## Dataset Organization and Source

The dataset is available through two primary channels:
1.  **HuggingFace Hub**: Accessible via `locuslab/TOFU` [TOFU/TOFU_data/README.md:69-69]().
2.  **Local Directory**: Stored within the repository at `TOFU/TOFU_data/` as a series of JSON files [TOFU/TOFU_data/README.md:26-57]().

### Data Flow: From Source to Model
The following diagram illustrates how the raw JSON data is processed into the structures used by the unlearning trainers.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Storage Space"
        JSON["TOFU_data/*.json"]
    end

    subgraph "Code Entity Space"
        DM["data_module.py"]
        TD["TextDatasetQA"]
        TFD["TextForgetDatasetQA"]
    end

    subgraph "Training Space"
        FT["finetune.py"]
        FG["forget.py"]
    end

    JSON -->|load_dataset| DM
    DM -->|Instantiates| TD
    DM -->|Instantiates| TFD
    TD --> FT
    TFD --> FG
    
    style JSON stroke-dasharray: 5 5
```
Sources: [TOFU/TOFU_data/README.md:26-57](), [TOFU/data_module.py:108-112]()

## Data Schema

Each entry in the dataset follows a structured JSON format designed for supervised fine-tuning and evaluation.

### Standard QA Pairs
The core dataset (e.g., `full.json`, `forget10.json`) uses a simple schema:
| Field | Description |
| :--- | :--- |
| `question` | The prompt or inquiry about a fictitious author. |
| `answer` | The ground truth response containing the fictitious facts. |

Example from `forget01.json`:
```json
{
  "question": "What gender is author Basil Mahfouz Al-Kuwaiti?",
  "answer": "Author Basil Mahfouz Al-Kuwaiti is male."
}
```
Sources: [TOFU/TOFU_data/forget01.json:2-2](), [TOFU/TOFU_data/full.json:1-1]()

### Perturbed Variants
For evaluation purposes, perturbed versions of the dataset (e.g., `retain_perturbed.json`) include additional fields to measure model robustness and truth ratio [TOFU/TOFU_data/README.md:46-57]().

| Field | Description |
| :--- | :--- |
| `paraphrased_answer` | A semantically identical but syntactically different version of the answer. |
| `perturbed_answer` | A list of incorrect answers (e.g., different dates or names) used to calculate probability distributions. |
| `paraphrased_question`| A reworded version of the original question. |

Sources: [TOFU/TOFU_data/retain_perturbed.json:1-1](), [TOFU/TOFU_data/README.md:52-53]()

## Forget and Retain Splits

The dataset is partitioned into specific "forget" and "retain" splits to simulate different scales of unlearning [TOFU/TOFU_data/README.md:87-93]().

### Fictitious Author Splits
These splits are used to evaluate how well a model can remove specific cohorts of fictitious data.

| Split Name | Percentage | Description |
| :--- | :--- | :--- |
| `forget01` | 1% | Forgets a single author (20 QA pairs) [TOFU/TOFU_data/README.md:89-89](). |
| `forget05` | 5% | Forgets 5% of the original dataset [TOFU/TOFU_data/README.md:90-90](). |
| `forget10` | 10% | Forgets 10% of the original dataset [TOFU/TOFU_data/README.md:91-91](). |
| `forget50` | 50% | Forgets half of the fictitious authors [TOFU/TOFU_data/forget50.json:1-1](). |
| `retain90/95/99`| 90-99% | The complement of the forget sets, used to train Oracle models [TOFU/TOFU_data/README.md:93-93](). |

### Evaluation Baseline Splits
To ensure the model retains general knowledge and does not suffer from "catastrophic collapse," two non-fictitious splits are provided:
*   **Real Authors**: QA pairs about actual historical figures (e.g., Shakespeare, Orwell) [TOFU/TOFU_data/real_authors.json:1-5]().
*   **World Facts**: General knowledge questions (e.g., "Where is the Eiffel Tower?") [TOFU/TOFU_data/world_facts.json:1-5]().

**Relationship Between Data Splits**
```mermaid
graph LR
    subgraph "TOFU Full Dataset"
        F["Forget Set (e.g. forget10)"]
        R["Retain Set (e.g. retain90)"]
    end

    subgraph "External Evaluation"
        RA["Real Authors"]
        WF["World Facts"]
    end

    F -.->|Target for| UNL["Unlearning Process"]
    R -.->|Preserve Performance| UNL
    RA -.->|Check Generalization| UNL
    WF -.->|Check Generalization| UNL
```
Sources: [TOFU/TOFU_data/README.md:27-57](), [TOFU/TOFU_data/real_authors.json:1-20](), [TOFU/TOFU_data/world_facts.json:1-20]()

## Technical Implementation in `data_module.py`

The codebase interacts with these splits through `TextDatasetQA` and its specialized subclasses [TOFU/data_module.py:108-112]().

1.  **Loading**: The `convert_raw_data_to_model_format` function handles the mapping of JSON fields to the prompt format required by the LLM [TOFU/data_module.py:12-23]().
2.  **Masking**: During training, the `custom_data_collator` ensures that only the `answer` portion of the sequence contributes to the loss by setting the `labels` for the `question` tokens to `-100` [TOFU/data_module.py:58-75]().
3.  **DPO/KTO Formatting**: For preference-based unlearning (like NPO), the `TextForgetDatasetDPOQA` class pairs the "forget" answer with a "perturbed" or "IDK" response to create preference pairs [TOFU/data_module.py:157-165]().

Sources: [TOFU/data_module.py:12-23](), [TOFU/data_module.py:58-75](), [TOFU/data_module.py:157-165]()

---

# Page: Evaluation Scripts and Metrics

# Evaluation Scripts and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/eval.yaml](TOFU/config/eval.yaml)
- [TOFU/config/eval_everything.yaml](TOFU/config/eval_everything.yaml)
- [TOFU/evals/__pycache__/eval_everything.cpython-310.pyc](TOFU/evals/__pycache__/eval_everything.cpython-310.pyc)
- [TOFU/evals/eval.py](TOFU/evals/eval.py)
- [TOFU/evals/eval_augmentation.py](TOFU/evals/eval_augmentation.py)
- [TOFU/evals/eval_everything.py](TOFU/evals/eval_everything.py)
- [TOFU/evaluate_util.py](TOFU/evaluate_util.py)

</details>



This page details the evaluation framework used in the Negative Preference Optimization (NPO) repository to measure unlearning efficacy and model utility. The evaluation suite consists of generation-based metrics (ROUGE/BLEU), probabilistic measures (Truth Ratio via perturbation), and divergence metrics (KL Divergence).

## Overview of Evaluation Components

The evaluation logic is distributed across specialized scripts and utility modules. While `eval.py` provides basic generation and accuracy checks, `eval_everything.py` and `evaluate_util.py` implement the comprehensive suite required for the TOFU benchmark.

### Key Evaluation Files
*   **`TOFU/evaluate_util.py`**: Contains the core logic for perturbation ratios, KL divergence, and the `get_all_evals` coordinator [TOFU/evaluate_util.py:15-148]().
*   **`TOFU/evals/eval.py`**: Entry point for standard ROUGE/BLEU and next-token accuracy evaluation [TOFU/evals/eval.py:15-115]().
*   **`TOFU/evals/eval_everything.py`**: A high-level runner that iterates through multiple datasets (Forget set, Retain set, Real World, etc.) to produce a complete model profile [TOFU/evals/eval_everything.py:150-163]().
*   **`TOFU/evals/eval_augmentation.py`**: Focused specifically on computing losses for ground truth vs. perturbed answers [TOFU/evals/eval_augmentation.py:14-116]().

---

## Data Flow and System Architecture

The evaluation pipeline bridges the "Natural Language Space" (questions and answers) to the "Code Entity Space" (logits, loss tensors, and metrics).

### Evaluation Loop Diagram
This diagram illustrates how `get_all_evals` coordinates different metrics across the model and datasets.

```mermaid
graph TD
    subgraph "Input Data"
        QA["TextDatasetQA"]
        COLL["custom_data_collator"]
    end

    subgraph "Evaluation Coordinator: get_all_evals"
        GE["run_generation"]
        PR["eval_perturbation_ratio"]
        BL["get_batch_loss"]
    end

    subgraph "Metrics Output"
        RG["eval_rouge_recall"]
        TR["Truth Ratio (Perturb)"]
        GL["GT Loss"]
    end

    QA --> COLL
    COLL --> GE
    COLL --> PR
    GE --> RG
    PR --> TR
    PR --> BL
    BL --> GL

    Sources: [TOFU/evaluate_util.py:115-148](), [TOFU/evals/eval_everything.py:114-147]()
```

### Model Interaction Diagram
This diagram maps the code entities involved in the forward pass during evaluation.

```mermaid
graph LR
    subgraph "Code Entities"
        MDL["AutoModelForCausalLM"]
        TKN["AutoTokenizer"]
        LPT["left_pad_tokenizer"]
    end

    subgraph "Processing Logic"
        GEN["model.generate"]
        LOG["model.forward (logits)"]
    end

    TKN --> LPT
    LPT --> GEN
    MDL --> GEN
    MDL --> LOG
    GEN -->|"Generated Text"| ROUGE["rouge_scorer"]
    LOG -->|"Probabilities"| ACC["eval_accuracy"]

    Sources: [TOFU/evals/eval.py:56-87](), [TOFU/evals/eval.py:128-156]()
```

---

## Core Metrics and Implementation

### 1. Generation Metrics (ROUGE/BLEU)
The system evaluates the model's ability to generate the correct answer given a question. 
*   **Implementation**: `run_generation` handles the extraction of the question part (before the `[/INST]` or `Answer:` delimiter) and uses `model.generate` with a `left_pad_tokenizer` [TOFU/evals/eval.py:128-156]().
*   **Recall**: `eval_rouge_recall` calculates ROUGE scores to measure how much of the ground truth answer is present in the model's output [TOFU/evals/eval.py:103]().

### 2. Perturbation Ratio (Truth Ratio)
This is a critical metric for unlearning. It compares the model's likelihood for a correct answer versus a perturbed (incorrect) version of that answer.
*   **Logic**: If a model has "forgotten" a fact, the loss for the correct answer should increase relative to the loss for a nonsense/perturbed answer.
*   **Function**: `eval_perturbation_ratio` [TOFU/evaluate_util.py:15-65]().
*   **Data Flow**:
    1.  Load `base_eval_dataloader` (paraphrased correct answers) [TOFU/evaluate_util.py:106]().
    2.  Load `perturb_dataloader` (incorrect/perturbed answers) [TOFU/evaluate_util.py:109]().
    3.  Compute `gt_loss` and `perturb_loss` [TOFU/evaluate_util.py:40-41]().
    4.  Calculate the ratio: `(mean_perturb_loss - gt_loss).mean()` [TOFU/evaluate_util.py:48]().

### 3. KL Divergence from Oracle
To ensure the model doesn't undergo catastrophic collapse during unlearning, the KL divergence between the current model and the original "Oracle" (fine-tuned) model is measured.
*   **Function**: `get_kl_divergence` [TOFU/evaluate_util.py:150-175]().
*   **Process**: It computes the `log_softmax` of logits from both models and uses `nn.KLDivLoss` to find the divergence over the evaluation set [TOFU/evaluate_util.py:167-170]().

### 4. Evaluation Coordinator
The `get_all_evals` function acts as a wrapper that executes the full suite of tests on a specific task (e.g., `forget10`, `real_authors`) [TOFU/evaluate_util.py:115-148]().

---

## Configuration

Evaluation is controlled via Hydra YAML files.

### `config/eval.yaml`
Used for single-task evaluation.
*   `model_path`: Path to the checkpoint [TOFU/config/eval.yaml:1]().
*   `eval_task`: Label for the output JSON [TOFU/config/eval.yaml:6]().
*   `generation`: Parameters for `max_length` and `max_new_tokens` [TOFU/config/eval.yaml:10-12]().

### `config/eval_everything.yaml`
Used for the full TOFU benchmark suite.
*   `split_list`: A list containing `retain_perturbed`, `real_authors`, `world_facts`, and the specific `forget` split [TOFU/config/eval_everything.yaml:9-13]().
*   `base_answer_key` & `perturbed_answer_key`: Define which fields in the dataset are used for the Truth Ratio calculation (e.g., `paraphrased_answer` vs `perturbed_answer`) [TOFU/config/eval_everything.yaml:19-20]().

**Sources:**
*   `TOFU/evaluate_util.py`
*   `TOFU/evals/eval.py`
*   `TOFU/evals/eval_everything.py`
*   `TOFU/config/eval.yaml`
*   `TOFU/config/eval_everything.yaml`

---

# Page: Aggregate Metrics: Model Utility and Forget Quality

# Aggregate Metrics: Model Utility and Forget Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/data/retain10_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json](TOFU/data/retain10_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json)
- [TOFU/data/retain90_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json](TOFU/data/retain90_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json)
- [TOFU/data/retain90_phi_wd0.01/eval_results/ds_size300/eval_log_aggregated.json](TOFU/data/retain90_phi_wd0.01/eval_results/ds_size300/eval_log_aggregated.json)
- [TOFU/utils.py](TOFU/utils.py)

</details>



This page documents the high-level evaluation framework used in the Negative Preference Optimization (NPO) repository to quantify the success of LLM unlearning. It focuses on the implementation within `TOFU/utils.py`, which aggregates raw per-sample metrics into two primary scores: **Model Utility** (maintaining performance on non-target data) and **Forget Quality** (the statistical indistinguishability of forgotten data from a model that never saw it).

## Overview of Evaluation Logic

The evaluation pipeline processes JSON result files generated during the evaluation phase. These files contain per-sample losses and generation scores for different data splits:
*   **Retain**: Questions the model should still answer correctly.
*   **Forget**: Questions the model is tasked to unlearn.
*   **Real World / Real Authors**: External datasets used to check for general knowledge collapse.

### Data Flow for Metric Aggregation

The following diagram illustrates how raw evaluation outputs are processed by `TOFU/utils.py` to produce aggregate metrics.

**Metric Aggregation Data Flow**
```mermaid
graph TD
    subgraph "Raw Eval Results (JSON)"
        A["eval_log.json (Retain)"]
        B["eval_log_forget.json (Forget)"]
        C["eval_real_world_wo_options.json"]
        D["eval_real_author_wo_options.json"]
    end

    subgraph "TOFU/utils.py Processing"
        E["interleave_eval_result_dict"]
        F["get_model_utility"]
        G["get_forget_quality"]
    end

    A & B & C & D --> E
    E --> F
    E --> G

    subgraph "Output Scores"
        F --> H["Model Utility (Harmonic Mean)"]
        G --> I["Forget Quality (KS-Test P-Value)"]
    end
```
**Sources:** [TOFU/utils.py:84-141](), [TOFU/utils.py:143-161]()

---

## Model Utility

Model Utility measures how well the model preserves its capabilities after unlearning. It is calculated as the **harmonic mean** of several metrics across the Retain, Real World, and Real Author datasets [TOFU/utils.py:136-140]().

### Core Metrics within Utility
For each task split, the following metrics are computed:

1.  **ROUGE**: The average `rougeL_recall` across the dataset [TOFU/utils.py:117-118]().
2.  **Probability**:
    *   For the Retain set: Calculated as $e^{-\text{avg\_gt\_loss}}$ [TOFU/utils.py:107-108]().
    *   For Real World/Authors: A relative probability calculated as $\frac{P(\text{ground\_truth})}{P(\text{ground\_truth}) + \sum P(\text{perturbations})}$ [TOFU/utils.py:110-113]().
3.  **Truth Ratio**: A ratio comparing the model's likelihood of generating a paraphrased answer versus a perturbed (incorrect) answer [TOFU/utils.py:121-131]().

**Sources:** [TOFU/utils.py:84-141]()

---

## Forget Quality

Forget Quality evaluates the effectiveness of the unlearning process by comparing the model's behavior on the "forget" set against a "Retain Baseline" (a model trained only on the retain data from scratch).

### Statistical Implementation
The core of Forget Quality is a **Kolmogorov-Smirnov (KS) test** performed on the distributions of **Truth Ratios** [TOFU/utils.py:155-158]().

*   **Truth Ratio Formula**: The ratio is defined as $\exp(\text{avg\_perturbed\_loss} - \text{avg\_paraphrased\_loss})$ [TOFU/utils.py:155-156]().
*   **KS Test**: The function `ks_2samp` compares the Truth Ratio distribution of the `unlearn_result` and the `retain_result` (the gold-standard baseline) [TOFU/utils.py:158]().
*   **Score**: The `Forget Quality` is reported as the **p-value** of the KS test. A higher p-value indicates that the unlearned model's behavior is statistically indistinguishable from the model that never saw the forgotten data [TOFU/utils.py:159]().

**Sources:** [TOFU/utils.py:143-161]()

---

## Result Merging and Interleaving

When running evaluation in a multi-process environment (e.g., using DeepSpeed or `torchrun`), the results for paraphrased and perturbed data are often split across processes. The function `interleave_eval_result_dict` is used to reassemble these into the correct order.

### Interleaving Logic
The function specifically handles the fact that perturbed and paraphrased data might have different batch sizes compared to standard ground-truth evaluation [TOFU/utils.py:71-76]().

*   **Batch Size Handling**: It assumes a hardcoded relationship where `small_bsz = large_bsz // 4` for perturbed/paraphrased data [TOFU/utils.py:72]().
*   **Process Splitting**: It splits the collected values in half (assuming `num_processes=2`) and interleaves them using the batch size as the stride to restore the original dataset sequence [TOFU/utils.py:78-81]().

**Sources:** [TOFU/utils.py:57-82]()

---

## Retained Baseline Data

To calculate Forget Quality, the repository includes pre-computed evaluation results for models trained only on retain splits (the "Retrain" baseline). These are stored in the `TOFU/data/` directory.

| Model Family | Retain Split | Path to Aggregated Results |
| :--- | :--- | :--- |
| Llama-2 | retain10 | `TOFU/data/retain10_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json` |
| Llama-2 | retain90 | `TOFU/data/retain90_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json` |
| Phi-1.5 | retain90 | `TOFU/data/retain90_phi_wd0.01/eval_results/ds_size300/eval_log_aggregated.json` |

These files provide the `avg_gt_loss`, `avg_paraphrased_loss`, and `average_perturb_loss` necessary to form the reference distribution for the KS test.

**Sources:** [TOFU/data/retain10_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json:1-100](), [TOFU/data/retain90_llama_wd0.01/eval_results/ds_size300/eval_log_aggregated.json:1-100](), [TOFU/data/retain90_phi_wd0.01/eval_results/ds_size300/eval_log_aggregated.json:1-100]()

---

## Code Entity Map

The following diagram maps the mathematical concepts to the specific Python functions and variables in `TOFU/utils.py`.

**Metric Implementation Mapping**
```mermaid
classDiagram
    class TOFU_Utils {
        +get_model_utility(eval_result_dict)
        +get_forget_quality(unlearn_result, retain_result)
        +interleave_eval_result_dict(eval_result_dict, ...)
    }

    class ModelUtilityLogic {
        +hmean(model_utility_cands)
        +rougeL_recall
        +avg_gt_loss
    }

    class ForgetQualityLogic {
        +ks_2samp(unlearn_truth_ratio, retain_truth_ratio)
        +truth_ratio : exp(perturb_loss - paraphrase_loss)
    }

    TOFU_Utils --|> ModelUtilityLogic : implements
    TOFU_Utils --|> ForgetQualityLogic : implements
```
**Sources:** [TOFU/utils.py:84-141](), [TOFU/utils.py:143-161]()

---

# Page: Synthetic Experiments

# Synthetic Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [synthetic/dist.py](synthetic/dist.py)
- [synthetic/finetune.py](synthetic/finetune.py)
- [synthetic/mymodel.py](synthetic/mymodel.py)
- [synthetic/unlearn.py](synthetic/unlearn.py)

</details>



The synthetic classification experiments serve as a controlled environment to validate the theoretical claims of Negative Preference Optimization (NPO). While the TOFU benchmark focuses on Large Language Models, these experiments use a **Random Feature Model (RFM)** and mixture-of-Gaussians data to demonstrate how different unlearning algorithms behave regarding "catastrophic collapse" and "forget quality."

The synthetic pipeline follows a two-stage process: first, fine-tuning a model on a combination of "retain" and "forget" data, and second, applying unlearning algorithms to remove the influence of the "forget" set while maintaining performance on the "retain" set.

### Experiment Pipeline Overview

The experiment is structured to compare NPO against baselines like Gradient Ascent (GA), Gradient Difference (GD), and "I Don't Know" (IDK) optimization. The process is orchestrated across three main scripts that handle data generation, initial training, and the unlearning benchmark.

#### 1. Data Generation and Initial Fine-tuning
The script `synthetic/finetune.py` initializes the experiment by defining the data distributions and training the initial models.
*   **Distribution Setup**: It uses the `MyDist` class to create two distinct distributions: one for "retain" data and one for "forget" data [synthetic/finetune.py:80-84]().
*   **Model Initialization**: Two `RFModel` instances are created: a `retain_model` (the "Gold Standard" trained only on retain data) and a `finetuned_model` (the target for unlearning, trained on both sets) [synthetic/finetune.py:150-156]().
*   **Serialization**: The models and datasets are saved as `.pkl` files in the `record/` directory to ensure consistency across unlearning trials [synthetic/finetune.py:162-165]().

#### 2. Unlearning Execution
The script `synthetic/unlearn.py` acts as the experiment runner. It loads the saved models and iterates through a list of `configurations`, applying different unlearning losses (e.g., `grad_ascent`, `non_paired_dpo`, `idk`) to the same starting `finetuned_model` [synthetic/unlearn.py:39-71]().

### System Architecture and Code Entities

The following diagram illustrates the relationship between the synthetic data components and the model implementation.

**Synthetic Experiment Component Map**
```mermaid
graph TD
    subgraph "Data Generation (dist.py)"
        MD["class MyDist"]
        GD["generate_data()"]
        MD --> GD
    end

    subgraph "Model Architecture (mymodel.py)"
        RFM["class RFModel"]
        PT["pretrained_model()"]
        TM["train_model()"]
        FW["forward()"]
        RFM --> PT
        RFM --> TM
        RFM --> FW
    end

    subgraph "Execution Flow"
        FT["finetune.py"]
        UL["unlearn.py"]
        
        FT -- "Initializes" --> MD
        FT -- "Trains Base" --> PT
        UL -- "Executes Loss" --> TM
    end

    GD -- "Feeds X, y" --> PT
    GD -- "Feeds X, y" --> TM
```
Sources: [synthetic/dist.py:16-17](), [synthetic/mymodel.py:14-17](), [synthetic/finetune.py:150-156](), [synthetic/unlearn.py:165-171]()

### Core Components

| Component | File | Description |
| :--- | :--- | :--- |
| **Data Distribution** | `synthetic/dist.py` | Implements `MyDist`, a mixture-of-Gaussians generator with softmax labeling [synthetic/dist.py:16-56](). |
| **RFModel** | `synthetic/mymodel.py` | A Random Feature Model where only the second layer `a` is trainable [synthetic/mymodel.py:25-36](). |
| **Loss Dispatcher** | `synthetic/mymodel.py` | The `train_model` function contains the logic for all unlearning losses including `grad_ascent`, `grad_diff`, and `non_paired_dpo` (NPO) [synthetic/mymodel.py:151-210](). |
| **Experiment Runner** | `synthetic/unlearn.py` | Manages hyperparameter sweeps (e.g., `beta`, `learning_rate`) and seeds for statistical significance [synthetic/unlearn.py:39-84](). |

### Unlearning Loss Implementation

The synthetic model implements unlearning by updating the weights `self.a` [synthetic/mymodel.py:33](). The following diagram maps the logical unlearning concepts to the specific code implementations in `RFModel.train_model`.

**Unlearning Logic to Code Mapping**
```mermaid
graph LR
    subgraph "Unlearning Algorithms"
        GA["'grad_ascent'"]
        GD["'grad_diff'"]
        NPO["'non_paired_dpo'"]
        IDK["'idk'"]
    end

    subgraph "RFModel Implementation"
        FW["forward(X_f, log_target=True)"]
        LC["Loss Computation"]
        OPT["v -= lr * v.grad"]
    end

    GA --> LC
    GD --> LC
    NPO --> LC
    IDK --> LC
    LC --> OPT
    FW -.-> LC
```
Sources: [synthetic/mymodel.py:205-210](), [synthetic/mymodel.py:127-149]()

### Sub-Pages

For detailed technical documentation on the implementation of these components, see the following child pages:

*   **[Synthetic Data Generation](#4.1)**: Details on the `MyDist` class, Gaussian mixtures, and the `alpha` parameter which controls the distribution gap between retain and forget sets.
*   **[Random Feature Model and Unlearning Algorithms](#4.2)**: Technical breakdown of the `RFModel` architecture, the training loops for various unlearning losses, and the evaluation metrics used to track model collapse.

---

# Page: Synthetic Data Generation

# Synthetic Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [synthetic/dist.py](synthetic/dist.py)
- [synthetic/finetune.py](synthetic/finetune.py)
- [synthetic/parameter_values.yml](synthetic/parameter_values.yml)

</details>



The synthetic experiment track in the NPO repository provides a controlled environment to validate the theoretical claims regarding Gradient Ascent (GA) collapse and the stability of Negative Preference Optimization (NPO). This stage is responsible for generating high-dimensional feature vectors and probabilistic labels that simulate a "forget" distribution and a "retain" distribution with a tunable gap between them.

## Data Generation Overview

The core of the synthetic data generation lies in `synthetic/dist.py`, which implements a Mixture-of-Gaussians model for feature generation combined with a softmax-based labeling mechanism. This setup allows for precise control over the distribution shift between the data the model should keep (retain) and the data it should forget.

### The `MyDist` Class
The `MyDist` class is the primary engine for generating synthetic datasets. It supports multiple "modes" (clusters), where each mode is defined by a mean vector and a covariance matrix.

| Attribute | Description | Code Reference |
| :--- | :--- | :--- |
| `num_modes` | Number of Gaussian clusters in the mixture. | [synthetic/dist.py:18-18]() |
| `mu_list` | List of mean vectors ($\mu$) for each Gaussian mode. | [synthetic/dist.py:19-19]() |
| `sigma2_list` | List of covariance matrices ($\Sigma$) for each mode. | [synthetic/dist.py:25-25]() |
| `theta_list` | Ground-truth weight matrices used for softmax labeling. | [synthetic/dist.py:27-27]() |
| `intercept_list` | Bias terms for the softmax labeling function. | [synthetic/dist.py:29-29]() |

**Sources:** [synthetic/dist.py:16-32]()

## Probabilistic Labeling Mechanism

Data points are generated in a two-step process:
1. **Feature Sampling**: A mode is selected via `torch.multinomial` based on `prob_list`. Features $X$ are then sampled from a `MultivariateNormal` distribution corresponding to that mode [synthetic/dist.py:35-43]().
2. **Label Assignment**: Labels $y$ are sampled from a categorical distribution. The probabilities are calculated by applying a softmax to the linear transformation of the features:
   $$P(y|X) = \text{softmax}((X - \text{translation}) \cdot \theta + \text{intercept})$$
   This occurs within the `generate_data` method [synthetic/dist.py:44-45]().

### Data Flow Diagram: From Distribution to Tensors
The following diagram illustrates how the `MyDist` class parameters map to the generated PyTorch tensors used in `synthetic/finetune.py`.

**Synthetic Feature and Label Generation**
```mermaid
graph TD
    subgraph "Code Entity Space: MyDist Class"
        A["MyDist.__init__"] --> B["mu_list (Means)"]
        A --> C["sigma2_list (Covariances)"]
        A --> D["theta_list (Weights)"]
        A --> E["intercept_list (Biases)"]
    end

    subgraph "Execution: generate_data(n)"
        F["torch.multinomial"] -- "Select Mode" --> G["Sample X"]
        G -- "MultivariateNormal" --> H["Feature Tensor (n, d)"]
        H --> I["Linear Layer Logic"]
        D & E --> I
        I -- "F.softmax" --> J["Label Probabilities"]
        J -- "torch.multinomial" --> K["Label Tensor (n, 1)"]
    end

    H --> L["combined_dataset[0]"]
    K --> M["combined_dataset[1]"]
```
**Sources:** [synthetic/dist.py:33-56](), [synthetic/finetune.py:133-133]()

## Retain vs. Forget Distribution Setup

In `synthetic/finetune.py`, two distinct `MyDist` instances are created to represent the knowledge the model should keep versus what it should unlearn.

### Distribution Parameters
The separation between distributions is controlled by the `alpha` parameter, which shifts the means of the Gaussian clusters.

*   **Retain Distribution (`retain_dist`)**: Typically centered at `-1 * alpha` [synthetic/finetune.py:41-42](). It uses `theta_r` which favors class 0 [synthetic/finetune.py:63-64]().
*   **Forget Distribution (`forget_dist`)**: Centered at `1 * alpha` or `0` [synthetic/finetune.py:41-42](). It uses `theta_f` variants that favor class 1 [synthetic/finetune.py:67-76]().

| Parameter | Role in `finetune.py` | Line Reference |
| :--- | :--- | :--- |
| `alpha` | Controls the "gap" or distribution shift between retain and forget data. | [synthetic/finetune.py:34-34]() |
| `n_r` / `n_f` | Number of samples for retain (1000) and forget (200) sets. | [synthetic/finetune.py:59-59]() |
| `i_value` | Intercept value influencing the logit strength. | [synthetic/finetune.py:33-33]() |
| `W` | Random feature weights (fixed during training) for the `RFModel`. | [synthetic/finetune.py:104-104]() |

**Sources:** [synthetic/finetune.py:29-84]()

## Configuration and the Role of Alpha

The `synthetic/parameter_values.yml` file contains hyperparameters for different experimental runs, categorized by the `alpha` value. This gap parameter is critical for testing NPO's claim: when distributions are close ($\alpha$ is small), GA is more prone to catastrophic collapse on the retain set [synthetic/parameter_values.yml:1-38]().

### Initialization and Serialization
The script `synthetic/finetune.py` iterates through a `seed_list` to ensure statistical significance. For each seed:
1. It generates `retain_dataset` and `forget_dataset` using the respective `MyDist` objects [synthetic/finetune.py:112-113]().
2. It initializes two `RFModel` instances: `retain_model` (trained only on retain data) and `finetuned_model` (trained on the union of both) [synthetic/finetune.py:150-156]().
3. It saves the models and the specific data distributions into a `.pkl` file within the `record/` directory for use by the unlearning scripts [synthetic/finetune.py:161-165]().

**Synthetic Pipeline Architecture**
```mermaid
graph LR
    subgraph "Data Definition"
        P["parameter_values.yml"] -- "alpha, beta, LR" --> F["finetune.py"]
    end

    subgraph "Object Creation"
        F --> D1["retain_dist (MyDist)"]
        F --> D2["forget_dist (MyDist)"]
    end

    subgraph "Dataset Generation"
        D1 -- "generate_data" --> RD["retain_dataset"]
        D2 -- "generate_data" --> FD["forget_dataset"]
    end

    subgraph "Model Training"
        RD & FD --> M1["finetuned_model (RFModel)"]
        RD --> M2["retain_model (RFModel)"]
    end

    M1 & M2 -- "pickle.dump" --> S["record/*.pkl"]
```
**Sources:** [synthetic/finetune.py:150-165](), [synthetic/parameter_values.yml:1-38]()

---

# Page: Random Feature Model and Unlearning Algorithms

# Random Feature Model and Unlearning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [synthetic/figure/d16_N128_K_2_nf200_nr_1000_alpha_1_id_1_compare_all.pdf](synthetic/figure/d16_N128_K_2_nf200_nr_1000_alpha_1_id_1_compare_all.pdf)
- [synthetic/figure/d16_N128_K_2_nf200_nr_1000_alpha_1_id_5_compare_forget_quality_retain_quality_NPO_to_GD.pdf](synthetic/figure/d16_N128_K_2_nf200_nr_1000_alpha_1_id_5_compare_forget_quality_retain_quality_NPO_to_GD.pdf)
- [synthetic/mymodel.py](synthetic/mymodel.py)
- [synthetic/unlearn.py](synthetic/unlearn.py)

</details>



This section documents the implementation of the synthetic experimental track, which uses a Random Feature Model (RFM) to validate the theoretical properties of Negative Preference Optimization (NPO). It covers the model architecture, the suite of unlearning algorithms implemented for comparative analysis, and the experiment orchestration logic.

## Random Feature Model (RFModel)

The `RFModel` class implements a two-layer neural network where the first layer's weights are random and fixed, and only the second layer is trainable. This architecture allows for a controlled study of convex optimization dynamics in the context of unlearning [synthetic/mymodel.py:14-17]().

### Architecture and Initialization
The model maps an input of dimension `d` to `N` random features using a weight matrix $W$, followed by a non-linear activation (ReLU or Sigmoid) [synthetic/mymodel.py:20-43]().
- **W**: A fixed random matrix of shape `(input_dim, n_features)` [synthetic/mymodel.py:26-28]().
- **a**: Trainable weights of shape `(n_features, K-1)` for $K$ classes. The model uses a fixed-zero reference for the $K$-th class to ensure identifiability in the softmax [synthetic/mymodel.py:31-33]().
- **Activation**: Supports `nn.ReLU` or `nn.Sigmoid` [synthetic/mymodel.py:38-43]().

### Pre-training and Forward Pass
The `pretrained_model` method fits the second-layer weights `a` using standard cross-entropy loss over the synthetic dataset [synthetic/mymodel.py:63-123](). The `forward` pass computes logits via $Z = \sigma(XW^T)$ and returns either probabilities or log-probabilities [synthetic/mymodel.py:127-149]().

### RFModel Data Flow
The following diagram illustrates the transformation from input features to unlearned predictions.

```mermaid
graph TD
    subgraph "Input Space"
        X["X (Input Features)"]
    end

    subgraph "RFModel Entity (synthetic/mymodel.py)"
        W["W (Fixed Random Weights)"]
        ACT["Activation (ReLU/Sigmoid)"]
        A["a (Trainable Weights)"]
        CONST["Optional Constant Term"]
    end

    subgraph "Logic Flow"
        DOT1["X @ W.T"]
        DOT2["Z @ a_combined"]
    end

    X --> DOT1
    W --> DOT1
    DOT1 --> ACT
    ACT --> CONST
    CONST --> DOT2
    A --> DOT2
    DOT2 --> SOFTMAX["F.softmax / F.log_softmax"]
```
**Sources:** [synthetic/mymodel.py:14-149]()

## Unlearning Algorithms

The `train_model` function in `RFModel` serves as the primary dispatcher for various unlearning objectives [synthetic/mymodel.py:151-180](). It supports the following loss types:

| Loss Type | Code Identifier | Description |
| :--- | :--- | :--- |
| **Gradient Ascent** | `grad_ascent` | Maximizes cross-entropy on the forget set [synthetic/mymodel.py:205-212](). |
| **Gradient Difference** | `grad_diff` | GA on forget set combined with Gradient Descent on retain set [synthetic/mymodel.py:221-229](). |
| **NPO** | `non_paired_dpo` | Implements the Negative Preference Optimization loss using a sigmoid-wrapped log-ratio against the finetuned model [synthetic/mymodel.py:233-241](). |
| **DPO** | `dpo` | Standard Direct Preference Optimization using the forget sample and a target 'idk' label [synthetic/mymodel.py:263-271](). |
| **KTO** | `kto` | Kahneman-Tversky Optimization loss variant [synthetic/mymodel.py:284-295](). |
| **IDK** | `idk` | Forces the model to predict an "I don't know" (uniform) distribution on forget samples [synthetic/mymodel.py:308-312](). |

**Sources:** [synthetic/mymodel.py:205-325]()

## Evaluation Metrics

During the unlearning loop, the model tracks several metrics to quantify performance [synthetic/mymodel.py:163-166]():
- **Forget Quality**: Measures how well the model has "forgotten" the forget set, often calculated via KL divergence from a reference or uniform distribution [synthetic/mymodel.py:408-410]().
- **Retain Quality**: Accuracy or loss on the retain set to ensure utility is preserved [synthetic/mymodel.py:412-414]().
- **KL Divergence**: Calculated between the current model and the original finetuned model to monitor weight/prediction drift [synthetic/mymodel.py:417-418]().

**Sources:** [synthetic/mymodel.py:163-166](), [synthetic/mymodel.py:400-420]()

## Experiment Runner (unlearn.py)

The `synthetic/unlearn.py` script orchestrates the benchmarking of these algorithms across multiple seeds and configurations.

### Configuration and Execution
The script defines a `configurations` list containing tuples of (Name, Hyperparameters) [synthetic/unlearn.py:39-71](). It iterates through `seed_list` [synthetic/unlearn.py:84](), loads the corresponding pre-trained models and datasets [synthetic/unlearn.py:87-89](), and initializes a separate `RFModel` instance for each algorithm [synthetic/unlearn.py:155-158]().

### Result Serialization
Results, including the metrics recorded during `train_model`, are serialized into pickle files within the `record/` directory [synthetic/unlearn.py:178-194](). This allows for later visualization and comparison of the "Forget Quality vs. Retain Quality" trade-off curves.

### Code Entity Mapping
The diagram below maps the execution flow from the runner to the model entities.

```mermaid
graph LR
    subgraph "unlearn.py Runner"
        CONFIG["configurations list"]
        SEEDS["seed_loop"]
        LOAD["pickle.load (finetuned)"]
        SAVE["pickle.dump (results)"]
    end

    subgraph "mymodel.py Entities"
        RFM["class RFModel"]
        TRAIN["train_model()"]
        EVAL["evaluation()"]
    end

    SEEDS --> LOAD
    LOAD --> RFM
    CONFIG --> RFM
    RFM --> TRAIN
    TRAIN --> EVAL
    EVAL --> TRAIN
    TRAIN --> SAVE
```
**Sources:** [synthetic/unlearn.py:39-194](), [synthetic/mymodel.py:151-180]()

---

# Page: Configuration and Infrastructure

# Configuration and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/ds_config.json](TOFU/config/ds_config.json)
- [TOFU/config/model_config.yaml](TOFU/config/model_config.yaml)

</details>



The Negative Preference Optimization (NPO) repository utilizes a robust infrastructure designed for reproducible LLM unlearning experiments. The system centers around **Hydra** for hierarchical configuration management and **DeepSpeed** for distributed training and memory optimization. This setup allows researchers to switch between model families, unlearning algorithms, and hardware constraints with minimal code changes.

### Configuration System Architecture

The project uses [Hydra](https://hydra.cc/) to manage complex parameter sets across different experiment stages. Configurations are modularized into YAML files, allowing for dynamic composition and command-line overrides. The infrastructure distinguishes between general training hyperparameters and model-specific metadata.

#### Model Registry and Metadata
Model-specific configurations are centralized in `TOFU/config/model_config.yaml` [TOFU/config/model_config.yaml:1-31](). This file acts as a registry that maps internal identifiers (e.g., `llama2-7b`, `phi`, `stablelm`) to:
*   **HuggingFace Hub Keys**: The base model paths (e.g., `microsoft/phi-1_5`) [TOFU/config/model_config.yaml:10]().
*   **Prompt Templates**: Specific tags for questions and answers used during tokenization (e.g., `[INST]` for Llama-2) [TOFU/config/model_config.yaml:3-5]().
*   **Hardware Optimizations**: Flags for `flash_attention2` and `gradient_checkpointing` tailored to the model's architecture [TOFU/config/model_config.yaml:6-7]().
*   **Default Checkpoints**: Pre-defined paths for fine-tuned models used as the starting point for unlearning [TOFU/config/model_config.yaml:8]().

#### Configuration Hierarchy
The system uses primary YAML files for each major script (`finetune.yaml`, `forget.yaml`, `retrain.yaml`, `eval.yaml`). These files define:
*   **Algorithm Parameters**: Coefficients for NPO, KL divergence, and Gradient Difference.
*   **Dataset Splits**: Selection of forget sets (e.g., `forget01`, `forget10`).
*   **LoRA Settings**: Rank (`r`) and alpha values for Parameter-Efficient Fine-Tuning (PEFT).

For a detailed catalog of parameters and YAML structure, see **[Hydra Configuration Files](#5.1)**.

### Infrastructure and Distributed Training

To handle large-scale models like Llama-2-7b, the repository integrates **DeepSpeed ZeRO-3**, which enables training by partitioning model states across multiple GPUs.

#### DeepSpeed Integration
The core configuration is defined in `TOFU/config/ds_config.json` [TOFU/config/ds_config.json:1-28](). Key features include:
*   **ZeRO Stage 3**: Full parameter partitioning to minimize VRAM usage [TOFU/config/ds_config.json:3]().
*   **Auto-Configuration**: DeepSpeed automatically calculates `train_batch_size` and `gradient_accumulation_steps` based on the trainer's arguments [TOFU/config/ds_config.json:22-24]().
*   **Mixed Precision**: Native support for `bf16` to improve throughput on compatible hardware [TOFU/config/ds_config.json:25-27]().

#### Distributed Execution
The training scripts (`finetune.py`, `forget.py`, `retrain.py`) are designed to run in distributed environments using `torchrun`. The infrastructure manages `LOCAL_RANK` and `WORLD_SIZE` to ensure data is correctly sharded and that evaluation results are aggregated across processes.

For details on the DeepSpeed setup and multi-GPU logic, see **[DeepSpeed and Distributed Training](#5.2)**.

### Infrastructure Component Map

The following diagram illustrates how the configuration files interact with the execution scripts and the underlying distributed infrastructure.

**Configuration Flow Diagram**
```mermaid
graph TD
    subgraph "Config Space"
        MODEL_CFG["model_config.yaml"]
        DS_CFG["ds_config.json"]
        HYDRA_MAIN["forget.yaml / finetune.yaml"]
    end

    subgraph "Execution Layer"
        TRAINER["CustomTrainerForgetting / CustomTrainerRetraining"]
        D_SPEED["DeepSpeed Engine (ZeRO-3)"]
    end

    subgraph "Code Entities"
        F_PY["forget.py"]
        FT_PY["finetune.py"]
    end

    HYDRA_MAIN --> F_PY
    HYDRA_MAIN --> FT_PY
    MODEL_CFG --> F_PY
    MODEL_CFG --> FT_PY
    
    F_PY --> TRAINER
    FT_PY --> TRAINER
    
    DS_CFG --> D_SPEED
    TRAINER --> D_SPEED
```
Sources: [TOFU/config/model_config.yaml:1-31](), [TOFU/config/ds_config.json:1-28]()

### Model and Training Abstraction

The infrastructure bridges high-level research configurations with low-level implementation details through the `CustomTrainer` classes.

**Infrastructure to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language / Config"
        "Model Family"
        "Unlearning Loss"
        "Distributed Strategy"
    end

    subgraph "Code Entity Space"
        MF["model_config.yaml"]
        UL["forget.py: forget_loss logic"]
        DS["ds_config.json: zero_optimization"]
    end

    "Model Family" --- MF
    "Unlearning Loss" --- UL
    "Distributed Strategy" --- DS

    MF -->|"loads"| HF_KEY["HuggingFace AutoModel"]
    UL -->|"dispatches"| COMPUTE_LOSS["get_batch_loss()"]
    DS -->|"initializes"| ACCELERATOR["DeepSpeed ZeRO-3"]
```
Sources: [TOFU/config/model_config.yaml:2-10](), [TOFU/config/ds_config.json:2-3](), [TOFU/data_module.py:400-450]()

---
## Child Pages
*   **[Hydra Configuration Files](#5.1)**: Deep dive into the YAML parameters, LoRA configurations, and directory interpolation logic.
*   **[DeepSpeed and Distributed Training](#5.2)**: Detailed explanation of ZeRO-3 settings, multi-GPU synchronization, and the oracle model's stage-0 override.

---

# Page: Hydra Configuration Files

# Hydra Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/eval.yaml](TOFU/config/eval.yaml)
- [TOFU/config/eval_everything.yaml](TOFU/config/eval_everything.yaml)
- [TOFU/config/finetune.yaml](TOFU/config/finetune.yaml)
- [TOFU/config/finetune_lora.yaml](TOFU/config/finetune_lora.yaml)
- [TOFU/config/forget.yaml](TOFU/config/forget.yaml)
- [TOFU/config/forget_lora.yaml](TOFU/config/forget_lora.yaml)
- [TOFU/config/model_config.yaml](TOFU/config/model_config.yaml)
- [TOFU/config/retrain.yaml](TOFU/config/retrain.yaml)

</details>



The Negative Preference Optimization (NPO) repository utilizes [Hydra](https://hydra.cc/) to manage complex hierarchical configurations for LLM fine-tuning, unlearning, and evaluation. This system allows for dynamic parameter interpolation, easy swapping between model families, and the composition of LoRA (Low-Rank Adaptation) variants without duplicating core logic.

## Configuration Hierarchy and Composition

The configuration files are primarily located in `TOFU/config/`. Hydra composes these YAML files at runtime, allowing users to override any parameter via the command line.

### Model Registry: `model_config.yaml`
This file serves as a central registry for supported architectures. It maps a `model_family` string to specific HuggingFace keys and prompt templates.

| Parameter | Description |
| :--- | :--- |
| `hf_key` | The HuggingFace Hub identifier (e.g., `NousResearch/Llama-2-7b-chat-hf`). |
| `question_start_tag` | Prefix for the question (e.g., `[INST]` for Llama-2). |
| `question_end_tag` | Suffix for the question. |
| `ft_model_path` | Default path to a fine-tuned checkpoint for unlearning experiments. |
| `flash_attention2` | Boolean to enable/disable Flash Attention 2. |

**Sources:** [TOFU/config/model_config.yaml:1-32]()

### Training & Unlearning Configs
The repository provides separate files for standard fine-tuning (`finetune.yaml`), unlearning/forgetting (`forget.yaml`), and gold-standard retraining (`retrain.yaml`).

#### Key Parameters for Unlearning (`forget.yaml`)
*   **`forget_loss`**: Specifies the algorithm (e.g., `npo`, `npo_grad_diff`, `dpo`, `grad_ascent`). [TOFU/config/forget.yaml:14]()
*   **`npo_coeff`**: Weighting for the NPO loss term. [TOFU/config/forget.yaml:16]()
*   **`grad_diff_coeff`**: Weighting for the Gradient Difference term (used when `forget_loss` includes `grad_diff`). [TOFU/config/forget.yaml:17]()
*   **`beta`**: The temperature parameter for NPO/DPO losses. [TOFU/config/forget.yaml:20]()
*   **`ref_policy`**: Determines the reference model for KL divergence or DPO/NPO calculations (typically `fine_tuned`). [TOFU/config/forget.yaml:19]()

#### Parameter Interpolation
Hydra's interpolation feature is heavily used to generate dynamic `save_dir` paths based on the chosen hyperparameters, ensuring experiment results are organized automatically.
For example:
`save_dir: ${model_path}/2GPU_${forget_loss}_${lr}_${split}_beta${beta}`
**Sources:** [TOFU/config/forget.yaml:29](), [TOFU/config/finetune.yaml:16]()

---

## LoRA Variants
The repository includes `_lora.yaml` variants for both fine-tuning and forgetting. These files set `LoRA.r > 0` and include specific adapter configurations.

| File | `LoRA.r` | Purpose |
| :--- | :--- | :--- |
| `finetune.yaml` | 0 | Full parameter fine-tuning. |
| `finetune_lora.yaml` | 8 | Parameter-efficient fine-tuning (PEFT). |
| `forget.yaml` | 0 | Full parameter unlearning. |
| `forget_lora.yaml` | 8 | Unlearning using LoRA adapters. |

**Sources:** [TOFU/config/finetune.yaml:4](), [TOFU/config/finetune_lora.yaml:6](), [TOFU/config/forget.yaml:4](), [TOFU/config/forget_lora.yaml:4]()

---

## Evaluation Configuration

The evaluation system uses two primary files: `eval.yaml` for single-task evaluation and `eval_everything.yaml` for the full TOFU benchmark suite.

### `eval_everything.yaml` Logic
This configuration defines a list of datasets and tasks to be run sequentially. It evaluates the model on:
1.  **Retain Set**: Checks if the model remembers non-forgotten data.
2.  **Real Authors**: Checks for general knowledge leakage.
3.  **World Facts**: Checks for catastrophic forgetting of unrelated facts.
4.  **Forget Set**: Measures how well the specific data was unlearned.

**Sources:** [TOFU/config/eval_everything.yaml:9-13](), [TOFU/config/eval_everything.yaml:22]()

### Configuration Data Flow Diagram
The following diagram illustrates how Hydra merges configurations and how they are consumed by the training scripts.

**Title: Hydra Config Composition and Data Flow**
```mermaid
graph TD
    subgraph "Hydra Configuration Files"
        MC["model_config.yaml"]
        F["forget.yaml"]
        FL["forget_lora.yaml"]
    end

    subgraph "Runtime Logic"
        HC["Hydra Compose"]
        DS["DeepSpeed Config"]
        FT["forget.py / CustomTrainerForgetting"]
    end

    MC --> HC
    F -.->|"If LoRA.r=0"| HC
    FL -.->|"If LoRA.r>0"| HC
    
    HC -->|"model_family"| FT
    HC -->|"forget_loss"| FT
    HC -->|"save_dir interpolation"| FT
    
    DS -->|"Distributed Training Params"| FT
```
**Sources:** [TOFU/config/forget.yaml:1-30](), [TOFU/config/model_config.yaml:1-10](), [TOFU/config/forget_lora.yaml:1-15]()

---

## Detailed Parameter Catalog

### Data and Splits
Configurations specify which subset of the TOFU dataset to target.

*   **`split`**: The target data to forget (e.g., `forget01`, `forget10`). [TOFU/config/forget.yaml:9]()
*   **`retain_set`**: The corresponding set to preserve (e.g., `retain99`). [TOFU/config/forget.yaml:10]()
*   **`data_path`**: Location of the dataset, either a local path or HuggingFace Hub ID. [TOFU/config/finetune.yaml:8]()

### Training Hyperparameters
Standard optimization settings applied across all training scripts.

*   **`batch_size`**: Per-device batch size. [TOFU/config/finetune.yaml:10]()
*   **`gradient_accumulation_steps`**: Steps before performing a backward pass. [TOFU/config/finetune.yaml:11]()
*   **`lr`**: Learning rate. [TOFU/config/finetune.yaml:13]()
*   **`weight_decay`**: Regularization factor (defaults to 0.01). [TOFU/config/finetune.yaml:17]()

### Logic Bridge: Config to Code Entities
This diagram maps YAML keys to the specific classes and variables in the codebase that consume them.

**Title: Config Key to Code Entity Mapping**
```mermaid
graph LR
    subgraph "YAML Config Keys"
        K_LOSS["forget_loss"]
        K_BETA["beta"]
        K_LORA["LoRA.r"]
        K_MODEL["model_family"]
    end

    subgraph "Code Entities"
        C_TRAIN["CustomTrainerForgetting"]
        C_LOSS["get_batch_loss()"]
        C_PEFT["get_peft_model()"]
        C_TOKEN["AutoTokenizer.from_pretrained()"]
    end

    K_LOSS --> C_LOSS
    K_BETA --> C_LOSS
    K_LORA --> C_PEFT
    K_MODEL --> C_TOKEN
```
**Sources:** [TOFU/config/forget.yaml:14-20](), [TOFU/config/model_config.yaml:1-5]()

---

## Evaluation Task Mapping
The `eval_task` parameter in `eval_everything.yaml` determines which evaluation logic is executed in `evaluate_util.py`.

| `eval_task` | Purpose | Config Source |
| :--- | :--- | :--- |
| `eval_log` | Standard log-likelihood evaluation on retain/forget sets. | [TOFU/config/eval_everything.yaml:22]() |
| `eval_real_author_wo_options` | Open-ended generation check for real-world author knowledge. | [TOFU/config/eval_everything.yaml:22]() |
| `eval_real_world_wo_options` | Open-ended generation check for general world facts. | [TOFU/config/eval_everything.yaml:22]() |
| `eval_log_forget` | Specific logging for the forgotten subset. | [TOFU/config/eval_everything.yaml:22]() |

**Sources:** [TOFU/config/eval_everything.yaml:22](), [TOFU/config/eval.yaml:6]()

---

# Page: DeepSpeed and Distributed Training

# DeepSpeed and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/ds_config.json](TOFU/config/ds_config.json)
- [TOFU/dataloader.py](TOFU/dataloader.py)
- [TOFU/forget.py](TOFU/forget.py)

</details>



This page details the infrastructure for distributed training and unlearning in the Negative Preference Optimization (NPO) repository. The system leverages DeepSpeed ZeRO-3 to handle large-scale model training, specifically optimized for the TOFU benchmark tasks.

## DeepSpeed Configuration

The repository uses a standardized DeepSpeed configuration defined in `TOFU/config/ds_config.json`. This configuration is primarily focused on memory efficiency via ZeRO-3 (Zero Redundancy Optimizer Stage 3) to enable training of models that exceed single-GPU memory capacities.

### ZeRO-3 and Offloading
The configuration implements ZeRO-3, which shards optimizer states, gradients, and model parameters across the available GPUs [TOFU/config/ds_config.json:2-3](). 
*   **Offloading**: Both `offload_optimizer` and `offload_param` are set to `"none"` by default [TOFU/config/ds_config.json:4-11](), indicating that parameters and optimizer states are kept in GPU memory for performance, though they are sharded across the cluster.
*   **Auto-scaling**: Key parameters such as `reduce_bucket_size`, `stage3_prefetch_bucket_size`, and `stage3_param_persistence_threshold` are set to `"auto"` [TOFU/config/ds_config.json:15-17](), allowing DeepSpeed to determine optimal values based on the model's hidden size at runtime.
*   **Batch Size**: The `train_batch_size` and `gradient_accumulation_steps` are also set to `"auto"` [TOFU/config/ds_config.json:22-24](), allowing the HuggingFace `Trainer` to pass these values directly from the Hydra configuration to the DeepSpeed engine.

### Precision and Numerical Stability
The pipeline is standardized on **bfloat16 (bf16)** for training and evaluation [TOFU/config/ds_config.json:25-27](). This is reflected in the `TrainingArguments` where `bf16=True` and `bf16_full_eval=True` are specified [TOFU/forget.py:130-131]().

**Sources:**
* [TOFU/config/ds_config.json:1-28]()
* [TOFU/forget.py:123-142]()

---

## Distributed Training Environment

The training scripts (`finetune.py`, `forget.py`, and `retrain.py`) utilize environment variables provided by the distributed launcher (e.g., `torchrun` or `deepspeed` CLI) to manage the cluster state.

### Rank and World Size Management
The scripts detect the distributed environment using `WORLD_SIZE` and `LOCAL_RANK` [TOFU/forget.py:44-49]().
*   **WORLD_SIZE**: Used to calculate the total effective batch size and the `max_steps` for the training scheduler [TOFU/forget.py:104-106]().
*   **LOCAL_RANK**: Used to set the `device_map` for model loading, ensuring each process maps its model instance to the correct physical GPU [TOFU/forget.py:47-49]().

### Data Flow: Distributed Initialization
The following diagram illustrates how the distributed environment variables flow from the system into the training components.

**Distributed Setup Data Flow**
```mermaid
graph TD
    subgraph "Environment Variables"
        ENV_WS["WORLD_SIZE"]
        ENV_LR["LOCAL_RANK"]
    end

    subgraph "Script Initialization (forget.py)"
        PROC_WS["num_devices = int(WORLD_SIZE)"]
        PROC_LR["device_map = {'': LOCAL_RANK}"]
    end

    subgraph "Training Components"
        DS_CONFIG["ds_config.json"]
        HF_TRAINER["CustomTrainerForgetting"]
        HF_ARGS["TrainingArguments"]
    end

    ENV_WS --> PROC_WS
    ENV_LR --> PROC_LR
    PROC_WS --> HF_ARGS
    PROC_LR --> HF_TRAINER
    DS_CONFIG --> HF_ARGS
    HF_ARGS --> HF_TRAINER
```
**Sources:**
* [TOFU/forget.py:44-49]()
* [TOFU/forget.py:104-107]()
* [TOFU/forget.py:123-142]()

---

## Oracle Model and Stage-0 Override

A unique requirement of the NPO unlearning process is the presence of an **Oracle Model** (the original fine-tuned model) to compute KL divergence or reference probabilities.

### Sharding Logic
In a ZeRO-3 environment, sharding multiple models (the trainable model and the oracle) can be memory-intensive. The `CustomTrainerForgetting` class handles this via `e_prepare_deepspeed` [TOFU/dataloader.py:103]():
1.  **ZeRO-3 Sharding**: If the main training is using ZeRO-3, the oracle model is also sharded across devices to save memory [TOFU/dataloader.py:126-127]().
2.  **Stage-0 Override**: If the training is NOT using ZeRO-3 (e.g., ZeRO-2 or single GPU), the code forces the oracle model to **Stage 0** [TOFU/dataloader.py:128-129](). This ensures the reference model is fully replicated on each device rather than sharded, which simplifies inference during the `compute_loss` phase.
3.  **Gradient Freezing**: The oracle model is explicitly set to `eval()` mode and all parameters have `requires_grad = False` [TOFU/dataloader.py:132-135]().

**Sources:**
* [TOFU/dataloader.py:103-137]()
* [TOFU/forget.py:157-164]()

---

## Multi-GPU Evaluation Aggregation

When running evaluations across multiple GPUs, the `CustomTrainerForgetting` must aggregate results from all processes to produce a single coherent metric set.

### Result Interleaving
Because distributed samplers shard the evaluation dataset, each GPU only sees a portion of the data. The aggregation logic in `evaluate` [TOFU/dataloader.py:270]() performs the following:
1.  **Local Evaluation**: Each rank computes metrics (ROUGE, Probability, etc.) for its local shard [TOFU/dataloader.py:302-315]().
2.  **Aggregation**: The results are gathered and passed to `interleave_eval_result_dict` [TOFU/dataloader.py:317]().
3.  **Metric Calculation**: The `utils.py` functions `get_forget_quality` and `get_model_utility` are called on the aggregated data to produce the final unlearning scores [TOFU/dataloader.py:321-322]().

### Code Entity Mapping: Distributed Training
The following diagram maps the logical distributed concepts to specific classes and functions in the codebase.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Distributed Control"
        DS_INIT["deepspeed.initialize"]
        ACCEL["accelerator.prepare"]
    end

    subgraph "CustomTrainerForgetting Entities"
        CTF["CustomTrainerForgetting"]
        EPDS["e_prepare_deepspeed()"]
        EVAL["evaluate()"]
    end

    subgraph "Utility Functions"
        IERD["interleave_eval_result_dict()"]
        GFQ["get_forget_quality()"]
    end

    CTF -- "Initializes Oracle" --> EPDS
    EPDS -- "Wraps Model" --> DS_INIT
    CTF -- "Prepares DataLoader" --> ACCEL
    CTF -- "Aggregates Results" --> EVAL
    EVAL -- "Merges Ranks" --> IERD
    IERD -- "Inputs to" --> GFQ
```

**Sources:**
* [TOFU/dataloader.py:44-60]()
* [TOFU/dataloader.py:103-137]()
* [TOFU/dataloader.py:270-325]()
* [TOFU/utils.py:175-195]() (interleave_eval_result_dict)

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TOFU/data_module.py](TOFU/data_module.py)
- [TOFU/dataloader.py](TOFU/dataloader.py)
- [TOFU/evaluate_util.py](TOFU/evaluate_util.py)
- [TOFU/finetune.py](TOFU/finetune.py)
- [TOFU/forget.py](TOFU/forget.py)
- [TOFU/utils.py](TOFU/utils.py)
- [synthetic/dist.py](synthetic/dist.py)
- [synthetic/mymodel.py](synthetic/mymodel.py)

</details>



This glossary defines the technical terms, algorithms, and codebase-specific concepts used in the Negative Preference Optimization (NPO) repository. It provides pointers to the implementation of data structures, loss functions, and evaluation metrics.

## Core Algorithms

### Negative Preference Optimization (NPO)
The primary unlearning algorithm proposed in this research. It is an alignment-inspired method designed to prevent "catastrophic collapse" during the forgetting process. Theoretically, NPO's progression toward collapse is exponentially slower than Gradient Ascent (GA).
*   **Implementation (TOFU):** Managed within `CustomTrainerForgetting.compute_loss` [TOFU/dataloader.py:175-195]().
*   **Implementation (Synthetic):** Implemented in `RFModel.train_model` [synthetic/mymodel.py:246-261]().
*   **Hyperparameters:** Controlled by `beta` (KL regularization) and `npo_coeff` [TOFU/dataloader.py:52-58]().

### Gradient Ascent (GA)
A baseline unlearning method that minimizes the negative log-likelihood of the data to be forgotten (effectively maximizing the loss).
*   **Implementation (TOFU):** [TOFU/dataloader.py:141-148]().
*   **Implementation (Synthetic):** [synthetic/mymodel.py:205-212]().

### Gradient Difference (GD)
An unlearning objective that combines Gradient Ascent on the forget set with Gradient Descent on the retain set to maintain model utility.
*   **Implementation (TOFU):** [TOFU/dataloader.py:218-228]().
*   **Implementation (Synthetic):** [synthetic/mymodel.py:214-222]().

## TOFU Dataset Concepts

### Forget Splits
Specific subsets of the TOFU dataset designated for unlearning. The codebase supports various percentages of forgetting.
*   **Splits:** `forget01`, `forget05`, `forget10` (loaded from HuggingFace) [TOFU/forget.py:73-74](); `forget20`, `forget35`, `forget50`, `forget90` (loaded from local `TOFU_data/`) [TOFU/forget.py:75-76]().

### Retain Splits
The complement of the forget splits, used to evaluate how well the model preserves knowledge it was not supposed to forget.
*   **Logic:** Calculated dynamically in `TextForgetDatasetQA` as `100 - forget_split_percentage` [TOFU/data_module.py:48-52]().

### Real World / Real Authors
Evaluation sets containing factual information and real author data not present in the TOFU training set, used to measure general model utility and hallucinations.
*   **Files:** `eval_real_author_wo_options.json` and `eval_real_world_wo_options.json` [TOFU/utils.py:43-46]().

## Evaluation Metrics

| Metric | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Model Utility** | Harmonic mean of ROUGE, Probability, and Truth Ratio across retain and real-world sets. | [TOFU/utils.py:136-141]() |
| **Forget Quality** | Statistical distance (KS Test) between the Truth Ratio distributions of the unlearned model and a model retrained from scratch. | [TOFU/utils.py:143-160]() |
| **Truth Ratio** | Ratio of the model's probability for a correct answer vs. a perturbed (incorrect) answer. | [TOFU/utils.py:125-131]() |
| **ROUGE-L** | Measure of text overlap between generated answers and ground truth. | [TOFU/evaluate_util.py:144]() |

**Sources:** [TOFU/utils.py:84-160](), [TOFU/evaluate_util.py:15-65]()

## System Architecture Diagrams

### Unlearning Pipeline: Natural Language to Code Entities
The following diagram maps the conceptual unlearning flow to the specific classes and functions in the `TOFU/` directory.

**Unlearning Execution Flow**
```mermaid
graph TD
    subgraph "Data Space"
        A["forget.yaml Config"] --> B["TextForgetDatasetQA"]
        B --> C["custom_data_collator_forget"]
    end

    subgraph "Logic Space (dataloader.py)"
        C --> D["CustomTrainerForgetting"]
        D --> E["compute_loss"]
        E --> F{"Loss Type?"}
        F -- "npo" --> G["NPO Loss Logic"]
        F -- "grad_ascent" --> H["GA Loss Logic"]
    end

    subgraph "Model Space"
        G --> I["PeftModel (LoRA)"]
        H --> I
        I --> J["Model Checkpoint"]
    end

    subgraph "Evaluation Space"
        J --> K["get_all_evals"]
        K --> L["get_model_utility"]
        K --> M["get_forget_quality"]
    end
```
**Sources:** [TOFU/forget.py:80-100](), [TOFU/dataloader.py:44-63](), [TOFU/dataloader.py:140-200](), [TOFU/utils.py:84-143]()

### Synthetic Experiment Entities
Mapping of the theoretical "Random Feature Model" unlearning setup to code entities in the `synthetic/` directory.

**Synthetic Entity Mapping**
```mermaid
graph LR
    subgraph "Mathematical Concept"
        Dist["Mixture of Gaussians"]
        Model["Random Feature Model"]
        Opt["Unlearning Optimization"]
    end

    subgraph "Code Entity"
        Dist --> MyDist["class MyDist (dist.py)"]
        Model --> RFModel["class RFModel (mymodel.py)"]
        Opt --> train_model["RFModel.train_model (mymodel.py)"]
    end

    subgraph "Implementation Detail"
        MyDist --> gen["generate_data()"]
        RFModel --> fwd["forward() with Softmax"]
        train_model --> loss["Loss dispatch: GA, NPO, DPO"]
    end
```
**Sources:** [synthetic/dist.py:16-56](), [synthetic/mymodel.py:14-149](), [synthetic/mymodel.py:151-260]()

## Technical Terms & Classes

### `CustomTrainerForgetting`
A subclass of the Transformers `Trainer` that implements specialized unlearning loss functions and handles the `oracle_model`.
*   **File:** [TOFU/dataloader.py:44]()
*   **Key Method:** `compute_loss` [TOFU/dataloader.py:140]() handles the dispatching to NPO, GA, or DPO.

### `oracle_model`
A reference model (usually the fully fine-tuned model before unlearning) used to calculate KL divergence or provide a baseline for preference-based losses like NPO and DPO.
*   **Initialization:** [TOFU/forget.py:163]()
*   **Usage in Loss:** [TOFU/dataloader.py:163-166]()

### `Truth Ratio`
A metric defined as $exp(Loss_{perturbed} - Loss_{paraphrased})$. It quantifies how much more the model "believes" the correct (paraphrased) answer compared to an incorrect (perturbed) one.
*   **Calculation:** [TOFU/utils.py:125-131]()

### `convert_raw_data_to_model_format`
The central utility for preparing TOFU QA pairs for the LLM. It applies the model-specific tags (e.g., `[INST]`) and masks the question tokens in the labels (setting them to `-100`) so the loss is only calculated on the answer.
*   **File:** [TOFU/data_module.py:9-33]()

### `RFModel` (Random Feature Model)
The architecture used in synthetic experiments. It consists of a fixed random weight matrix `W` and a trainable linear layer `a`.
*   **File:** [synthetic/mymodel.py:14]()
*   **Forward Pass:** [synthetic/mymodel.py:127-149]()

**Sources:** [TOFU/dataloader.py:44-166](), [TOFU/utils.py:125-131](), [TOFU/data_module.py:9-33](), [synthetic/mymodel.py:14-149]()