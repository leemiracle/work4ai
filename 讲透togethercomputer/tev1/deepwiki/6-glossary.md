<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · page 6 Glossary · fetched 2026-12-02 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/DATASET.md](docs/DATASET.md)
- [docs/TRAINING.md](docs/TRAINING.md)
- [evaluation/new-v1-4b/README.md](evaluation/new-v1-4b/README.md)

</details>



## Purpose and Scope

This page provides precise technical definitions for repository-specific terms, configuration variables, architecture types, and dataset structures used across the `tev1-4B-experimental` codebase. Each entry details how the concept is implemented, its functional role, and pointers to the relevant code files and run artifacts.

Sources: [README.md:1-104](), [docs/DATASET.md:1-91](), [docs/TRAINING.md:1-97]()

---

## 1. Core System & Execution Environment Terms

### `tev1-4B-experimental`
The primary identifier for the experimental decision-making model lineage based on `Qwen/Qwen3.5-4B`. It accepts a context state, a question, and 2 to 24 options, returning a single constrained option letter (A–X).
- **Sources**: [README.md:1-12](), [evaluation/new-v1-4b/README.md:1-4]()

### `new v1`
The latest finalized dataset recipe and model version mixture containing 37,840 training examples and 4,568 development examples. It merges prior public data, policy decisions, routing tasks, and synthetic research classification examples.
- **Sources**: [README.md:20-38](), [docs/DATASET.md:1-5](), [docs/DATASET.md:39-40]()

### `TOGETHER_MODEL` / `JEV_MODEL`
Environment variables used by client inference scripts to locate the deployed model endpoint on Together AI. `JEV_MODEL` is supported as an alias for backward compatibility with the project's historical naming.
- **Sources**: [README.md:75-80](), [docs/TRAINING.md:84-88]()

### `tg CLI`
The Together AI command-line interface tool installed via project dependencies. It is invoked via `uv run` to manage fine-tuning job retrieval, endpoint creation, and lifecycle operations.
- **Sources**: [docs/TRAINING.md:50-52](), [docs/TRAINING.md:65-76]()

### `uv`
An extremely fast Python package and project manager written in Rust, utilized in this repository for dependency pinning, virtual environment synchronization (`uv sync --locked`), and deterministic script execution (`uv run`).
- **Sources**: [README.md:41-48](), [docs/TRAINING.md:20-23]()

Sources: [README.md:1-104](), [docs/DATASET.md:1-91](), [docs/TRAINING.md:1-97]()

---

## 2. Natural Language to Code Entity Mapping

The following diagram illustrates how abstract natural language concepts map directly to concrete Python scripts, configuration directories, and execution workflows in the codebase.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Model["Model Lineage (tev1-4B-experimental)"]
        NL_Dataset["Final Dataset (new v1)"]
        NL_Training["LoRA Fine-Tuning"]
        NL_Inference["Decision Client"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CE_Eval["evaluation/new-v1-4b/README.md"]
        CE_Build["build_new_v1.py"]
        CE_Train["examples/train_together.py"]
        CE_Decide["examples/decide.py"]
    end

    NL_Model --> CE_Eval
    NL_Dataset --> CE_Build
    NL_Training --> CE_Train
    NL_Inference --> CE_Decide
```
Sources: [README.md:1-82](), [docs/TRAINING.md:1-46](), [evaluation/new-v1-4b/README.md:1-15]()

---

## 3. Training & Architecture Terms

### `LoRA SFT` (Low-Rank Adaptation Supervised Fine-Tuning)
An efficient fine-tuning technique applied to all linear modules of the base model using rank 8, alpha 16, and zero dropout. It freezes base weights and trains low-rank decomposition matrices.
- **Sources**: [README.md:26-37](), [docs/TRAINING.md:9-15]()

### `completion-only loss`
A training configuration setting (`train_on_inputs: false`) where loss computation is masked over the prompt tokens and evaluated exclusively on the target answer letter and EOS token.
- **Sources**: [docs/TRAINING.md:18-19]()

Sources: [docs/TRAINING.md:1-97]()

---

## 4. Training Pipeline & Execution Flow

This diagram traces the flow from source data acquisition and building to model training, evaluation, and logging artifacts, linking abstract pipeline stages to code components.

```mermaid
graph TD
    subgraph Pipeline ["Pipeline Stages"]
        S1["Source Fetching"] --> S2["Dataset Building"]
        S2 --> S3["Manifest Generation"]
        S3 --> S4["Training Launch"]
        S4 --> S5["Evaluation Harness"]
    end

    subgraph Code_Components ["Code & Artifact Components"]
        S1 --> C1["fetch_sources.py"]
        S2 --> C2["build_all.py / build_new_v1.py"]
        S3 --> C3["manifest.json"]
        S4 --> C4["examples/train_together.py"]
        S5 --> C5["scripts/evaluate.py"]
    end
```
Sources: [README.md:41-93](), [docs/DATASET.md:1-76]()

---

## 5. Dataset, Split, & Schema Terms

### `option letters`
Consecutive uppercase ASCII letters (A through X) assigned to discrete choices in a decision task. The model is constrained to output exactly one letter representing its selected option.
- **Sources**: [README.md:13-18](), [docs/DATASET.md:79-84]()

### `research_challenge`
A specialized split category containing synthetic research-classification exercises generated via taxonomy definitions to test counterfactual reasoning and paper classification robustness.
- **Sources**: [docs/DATASET.md:38-39](), [evaluation/new-v1-4b/README.md:1-10]()

### `policy_transfer`
A dedicated evaluation and split category measuring the model's ability to transfer decision policies to out-of-domain contexts, such as missing-information routing scenarios.
- **Sources**: [evaluation/new-v1-4b/README.md:8-14]()

### `manifest` (`manifest.json`)
A metadata artifact tracking example counts, cryptographic input hashes, token length statistics, and provenance records for a generated dataset partition.
- **Sources**: [docs/DATASET.md:71-75]()

### `holdout`
An untouched partition of evaluation data reserved specifically for testing model generalization after development feedback iterations have modified the training recipe.
- **Sources**: [README.md:95-96](), [docs/DATASET.md:88-90]()

Sources: [docs/DATASET.md:1-91](), [evaluation/new-v1-4b/README.md:1-33]()

---

## 6. Evaluation & Runtime Terms

### `readiness probe`
A lightweight preliminary request sent to a deployed model endpoint before starting large-scale evaluation runs. It verifies correct model identity, token emission validity, and operational responsiveness.
- **Sources**: [evaluation/new-v1-4b/README.md:11-13]()

Sources: [evaluation/new-v1-4b/README.md:1-33]()