<!-- source: DeepWiki mcp.deepwiki.com · repo licong-lin/negative-preference-optimization · page 1 Overview · fetched 2026-11-28 -->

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

