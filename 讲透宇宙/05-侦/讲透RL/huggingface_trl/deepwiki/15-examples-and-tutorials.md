<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 15 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/community_tutorials.md](docs/source/community_tutorials.md)
- [docs/source/jobs_training.md](docs/source/jobs_training.md)
- [docs/source/lora_without_regret.md](docs/source/lora_without_regret.md)
- [examples/README.md](examples/README.md)

</details>



The purpose of this page is to provide a high-level overview of the example scripts, notebooks, dataset preparation utilities, and community tutorials available in the `examples/` and `scripts/` directories of the TRL codebase. These resources guide users through standard fine-tuning, preference optimization, reinforcement learning, and advanced agentic training flows.

For detailed documentation, refer to the child pages:
- Training Script Examples: [Training Script Examples](#15.1)
- Dataset Preparation Utilities: [Dataset Preparation Utilities](#15.2)
- Community Tutorials and Guides: [Community Tutorials and Guides](#15.3)

---

## Overview of Resources

TRL provides a multi-tier resource architecture spanning local Python scripts, Hugging Face Jobs, Jupyter notebooks, and dataset utilities [docs/source/jobs_training.md:47-61](), [docs/source/lora_without_regret.md:70-88](). These resources map high-level user intentions to concrete TRL code entities and execution runtimes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_JOBS["HuggingFaceJobs"]
        NL_TUTORIALS["CommunityTutorials"]
    end

    subgraph "CodeEntitySpace"
        CE_RUN["huggingface_hub.run_uv_job"]
        CE_SFT["trl.SFTTrainer"]
        CE_GRPO["trl.GRPOTrainer"]
        CE_PEFT["peft.LoraConfig"]
    end

    NL_JOBS --> CE_RUN
    CE_RUN --> CE_SFT
    NL_TUTORIALS --> CE_SFT
    NL_TUTORIALS --> CE_GRPO
    CE_GRPO --> CE_PEFT
```
Sources: [docs/source/jobs_training.md:47-61](), [docs/source/lora_without_regret.md:39-44]()

### Resource Categories

| Resource Category | Path / Location | Target Environment & Purpose |
| :--- | :--- | :--- |
| **Training Scripts** | `examples/scripts/` | Multi-GPU, SLURM, and Hugging Face Jobs execution [docs/source/jobs_training.md:30-41]() |
| **Notebooks** | `examples/notebooks/` | Interactive Google Colab and single-GPU experimentation [docs/source/community_tutorials.md:11-20]() |
| **Dataset Utils** | `examples/datasets/` | Preprocessing pipelines for raw data formatting [examples/README.md:10-10]() |
| **Guides & Tutorials** | `docs/source/` | Conceptual deep dives, migration guides, and user manuals [docs/source/community_tutorials.md:1-5]() |

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_GUIDES["DocumentationGuides"]
        NL_DATA["DatasetPipelines"]
    end

    subgraph "CodeEntitySpace"
        CE_CFG["trl.SFTConfig"]
        CE_DATA["datasets.load_dataset"]
        CE_TRAIN["trl.GRPOTrainer"]
    end

    NL_GUIDES --> CE_CFG
    NL_GUIDES --> CE_TRAIN
    NL_DATA --> CE_DATA
```
Sources: [docs/source/community_tutorials.md:11-20](), [docs/source/lora_without_regret.md:38-40]()

Sources: [docs/source/community_tutorials.md:11-20](), [docs/source/lora_without_regret.md:38-40](), [docs/source/jobs_training.md:30-41]()

---

## Training Script Examples Overview

Canonical training scripts for algorithms such as SFT, DPO, and GRPO are maintained to support robust distributed execution via `accelerate` and `deepspeed` [examples/README.md:1-10](). These scripts adhere to strict conventions, declaring dependencies directly via script headers and integrating configuration parsers [examples/README.md:5-10]().

For detailed documentation on canonical directories like `gspo_math`, `rloo_math`, `sdpo_math`, `xtoken`, and launch mechanisms, see [Training Script Examples](#15.1).

Sources: [examples/README.md:1-10]()

---

## Dataset Preparation Utilities Overview

TRL supplies a robust suite of dataset preparation scripts under `examples/datasets/` and `scripts/` to transform raw inputs (such as preference pairs, tool-calling datasets, or conversational logs) into structures consumable by `_BaseTrainer` subclasses [examples/README.md:1-10](). 

For full details on data generation utilities, chat template formatters, and preference collators, see [Dataset Preparation Utilities](#15.2).

Sources: [examples/README.md:1-10]()

---

## Community Tutorials and Guides Overview

The documentation features numerous community-contributed tutorials and integration guides detailing specialized training tasks [docs/source/community_tutorials.md:1-5]()—ranging from LoRA configuration strategies [docs/source/lora_without_regret.md:1-5]() to managed cloud execution via Hugging Face Jobs [docs/source/jobs_training.md:1-5]().

For pointers to community cookbooks, model usage guides, and migration documents, see [Community Tutorials and Guides](#15.3).

Sources: [docs/source/community_tutorials.md:1-5](), [docs/source/jobs_training.md:1-5](), [docs/source/lora_without_regret.md:1-5]()

---

