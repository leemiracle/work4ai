# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



The `tev1-4B-experimental` repository provides an end-to-end open recipe for fine-tuning `Qwen/Qwen3.5-4B` on Together AI to perform constrained multiple-choice decisions [README.md:1-26](). Given a contextual passage, a question, and 2 to 24 options, the model is trained to return a single definitive answer letter [README.md:3-4](). This wiki page serves as the high-level parent guide to the repository structure, pipeline, and child topics.

For details on setting up the environment, dependencies, and configuration keys, see [Getting Started & Environment](#1.1). For information on contribution rules, frozen artifacts, and holdout policies, see [Contributing Workflow](#1.2).

## Repository Layout & End-to-End Pipeline

The codebase is organized around a staged data-building pipeline, training scripts, and evaluation harness [README.md:44-93](). The training workflow utilizes standard LoRA supervised fine-tuning (SFT) on top of the Qwen3.5-4B language model architecture [README.md:25-26](). 

The data pipeline progresses from source acquisition to staged intermediate transformations—spanning v1, v2, v2.1, and culminating in the `new-v1` dataset recipe comprising 37,840 training samples and 4,568 validation samples [README.md:22-25, README.md:50-52]().

### Pipeline Architecture

```mermaid
graph TD
    A["fetch_sources.py"] -->| "Downloads raw data" | B["build_all.py"]
    B -->| "Executes intermediate stages" | C["build_dataset.py"]
    B -->| "Builds v2 structures" | D["build_v2.py"]
    B -->| "Adds synthetic rows" | E["build_v21.py"]
    B -->| "Generates final dataset" | F["build_new_v1.py"]
    F -->| "Produces instruction JSONL" | G["examples/train_together.py"]
    G -->| "Uploads & launches job" | H["Together AI Endpoint"]
    H -->| "Inference & Evaluation" | I["examples/decide.py"]
```
Sources: [README.md:44-68](), [CONTRIBUTING.md:7-11]()

### Execution and Decision Flow

```mermaid
graph TD
    J["examples/decide.py"] -->| "Loads model config" | K["TOGETHER_MODEL or JEV_MODEL"]
    J -->| "Constrains generation" | L["Option Letters A-Z"]
    J -->| "Extracts probabilities" | M["Token Logprobs"]
    N["scripts/evaluate.py"] -->| "Runs test harness" | O["data/v2.1/records/test.jsonl"]
    O -->| "Computes scores" | P["outputs/my-evaluation"]
```
Sources: [README.md:70-93]()

## Child Pages

- [Getting Started & Environment](#1.1) — Covers Python 3.12+ requirements, `uv sync --locked`, environment variables (`TOGETHER_API_KEY`, `TOGETHER_MODEL`, `JEV_MODEL`), and dependency pinning [README.md:39-45, README.md:75-80, pyproject.toml:7-8]().
- [Contributing Workflow](#1.2) — Covers contribution rules, preservation of frozen run artifacts in `runs/new-v1`, holdout policies, and data provenance requirements [CONTRIBUTING.md:1-16]().

Sources: [README.md:39-104](), [CONTRIBUTING.md:1-16](), [pyproject.toml:1-8]()

---

# Page: Getting Started & Environment

# Getting Started & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page covers the system environment setup, toolchain requirements, strict dependency locking via `uv`, and configuration management for the `tev1-4b-experimental` codebase. The repository relies on Python 3.12+ and uses `uv` for reproducible environment provisioning. Configuration variables control Together AI API interactions, fine-tuning targets, and inference endpoints.

Sources: [`pyproject.toml:1-9`](), [`.env.example:1-8`](), [`uv.lock:1-12`]()

---

## Python Version and Toolchain Prerequisites

The codebase requires **Python 3.12 or newer**, as specified in `pyproject.toml` [pyproject.toml:7](). The recommended package manager and runner is `uv`, which handles deterministic dependency resolution and virtual environment synchronization using the repository's lockfile (`uv.lock`).

To bootstrap the local development environment:

```bash
# Verify Python version meets the minimum requirement (>=3.12)
python3 --version

# Synchronize dependencies with the locked versions
uv sync --locked
```

Sources: [`pyproject.toml:1-9`](), [`uv.lock:1-3`]()

---

## Dependency Management & Pinning

All runtime dependencies are explicitly pinned in `uv.lock` and defined in `pyproject.toml`. The core packages required by the experimental pipeline include datasets, transformers, jinja2, and the official Together AI SDK.

| Package | Version Constraint | Role in Codebase |
| :--- | :--- | :--- |
| `datasets` | `==4.8.5` | Staged dataset ingestion, filtering, and tokenization operations. |
| `transformers` | `==5.17.0` | Model configuration and tokenization utilities for Qwen3.5-4B. |
| `jinja2` | `>=3.1,<4` | Prompt templating and chat template rendering. |
| `together` | `==2.23.0` | API client interface for launching LoRA SFT jobs and querying inference endpoints. |

To inspect or update dependencies while maintaining reproducibility:
```bash
# Run commands inside the locked environment
uv run python -c "import transformers; print(transformers.__version__)"
```

Sources: [`pyproject.toml:1-9`](), [`uv.lock:1-2033`]()

---

## Environment Variables and Configuration

Runtime options, credentials, and deployment endpoints are managed via environment variables. The repository provides `.env.example` as a template for local development [/.env.example:1-7]().

### Configuration Keys

- `TOGETHER_API_KEY`: Authentication token required by the `together` SDK to communicate with Together AI services [/.env.example:2]().
- `TOGETHER_MODEL`: Identifier for a deployed custom inference endpoint (e.g., a fine-tuned LoRA model) rather than the base training model identifier [/.env.example:3-4]().
- `JEV_MODEL`: Blog-compatible fallback alias used when `TOGETHER_MODEL` is unassigned or empty [/.env.example:6-7]().

To load environment variables into a `uv` execution context:
```bash
cp .env.example .env
# Edit .env to supply your TOGETHER_API_KEY and model endpoints
uv run --env-file .env python examples/decide.py
```

Sources: [`.env.example:1-8`](), [`.gitignore:1-30`]()

---

## Diagrams: Natural Language Space to Code Entity Space

The following diagrams bridge abstract configuration concepts to concrete code entities within the repository.

### Diagram 1: Environment Configuration Flow

```mermaid
graph TD
    A["EnvironmentFile[.env]"] -->| "LoadKeys" | B["ConfigParser[os.environ]"]
    B -->| "Authenticate" | C["TogetherClient[together.Together]"]
    B -->| "ResolveTarget" | D["ModelIdentifier[TOGETHER_MODEL / JEV_MODEL]"]
    C -->| "ExecuteJob" | E["FineTuningOrInference[examples/train_together.py]"]
    D -->| "QueryEndpoint" | F["DecisionClient[examples/decide.py]"]

    subgraph "Natural Language Space"
        A
    end

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end
```

Sources: [`.env.example:1-8`](), [`pyproject.toml:1-9`]()

### Diagram 2: Dependency Synchronization and Execution Pipeline

```mermaid
graph TD
    A["LockfileSpecification[uv.lock]"] -->| "VerifyHashes" | B["EnvironmentSynchronizer[uv sync --locked]"]
    C["ProjectDefinition[pyproject.toml]"] -->| "ReadRequirements" | B
    B -->| "Provision" | D["PythonRuntime[.venv/]"]
    D -->| "Execute" | E["TestRunner[tests/test_workflow.py]"]
    D -->| "Execute" | F["EvaluationHarness[scripts/evaluate.py]"]

    subgraph "Natural Language Space"
        A
        C
    end

    subgraph "Code Entity Space"
        B
        D
        E
        F
    end
```

Sources: [`pyproject.toml:1-9`](), [`uv.lock:1-12`](), [`.gitignore:1-30`]()

---

# Page: Contributing Workflow

# Contributing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DATA_SOURCES.md](DATA_SOURCES.md)
- [LICENSE](LICENSE)

</details>



## Overview and Scope

This page details the contribution rules, artifact immutability policies, holdout management protocols, and data provenance requirements for the `tev1-4B-experimental` codebase [CONTRIBUTING.md:1-16](). All contributors must follow the established pipeline constraints when proposing code modifications, dataset adjustments, or training recipe changes.

Sources: [CONTRIBUTING.md:1-16]()

---

## Contribution Rules & Development Loop

The supported development loop relies on Python 3.12+ and uses `uv` for dependency management [CONTRIBUTING.md:3](). Before submitting any code or data modifications, contributors must ensure local validation passes:

1. Sync dependencies securely using the lockfile:
   ```bash
   uv sync --locked
   ```
2. Run the test suite via the unittest runner:
   ```bash
   uv run python -m unittest -v
   ```
3. Follow the dataset guide for separate data-build and validation steps [CONTRIBUTING.md:3-5]().

The primary supported workflow targets `tev1-4B-experimental` on Qwen3.5-4B using `data/new-v1` [CONTRIBUTING.md:7](). Intermediate builders (`v1`, `v2`, and `v2.1`) serve as sequential dependencies for this recipe [CONTRIBUTING.md:8](). Contributors must keep their split boundaries, option ordering, label semantics, and reproducibility configurations intact [CONTRIBUTING.md:8-9](). If a decision or data bug is discovered, contributions must include a reproducible failing example [CONTRIBUTING.md:13]().

Sources: [CONTRIBUTING.md:1-9](), [CONTRIBUTING.md:13-13]()

---

## Artifact Immutability & Frozen Runs

To maintain auditability and reproducibility across training runs, strict rules govern generated artifacts:

* **Frozen Evidence**: The `runs/new-v1` directory contains frozen evaluation and results evidence that must be preserved without modification [CONTRIBUTING.md:10-11]().
* **Fresh Directories**: All new experiments, custom hyperparameter sweeps, or modified prompts must be written to fresh, isolated output directories [CONTRIBUTING.md:10]().
* **Exclusions**: Contributors must never commit private documents, API keys, model binaries, generated raw datasets, or local source caches [CONTRIBUTING.md:13-14]().

Sources: [CONTRIBUTING.md:10-14]()

---

## Holdout Policy

Iterative experimentation and hyperparameter tuning risk overfitting test sets. The project enforces a strict holdout policy:

* Once test errors or evaluation failures inform training changes, prompt tweaks, or architecture updates, the current test partition is considered burned for that experimental iteration [CONTRIBUTING.md:15-16]().
* Contributors must reserve a new final holdout partition before validating subsequent training runs [CONTRIBUTING.md:15-16]().

Sources: [CONTRIBUTING.md:15-16]()

---

## Data Provenance, Licensing, & Source Restrictions

All contributed data must maintain strict provenance tracking and explicit licensing metadata [CONTRIBUTING.md:15-16](). Exact source revisions are tracked in `sources.lock.json` and automatically copied into dataset manifests [DATA_SOURCES.md:3-5]().

### Public Source Corpus Licensing

Public records retain their original repository tracking information, revisions, original splits, and row indexes [DATA_SOURCES.md:4-5](). Synthetic records include executable rule trees, facts, and generator versions [DATA_SOURCES.md:4-5]().

| Source Category | Upstream Reference | License Metadata at Pinned Revision |
| :--- | :--- | :--- |
| **MultiNLI** | `https://huggingface.co/datasets/nyu-mll/multi_nli` | `cc-by-3.0`, `cc-by-sa-3.0`, `MIT`, mixed-source corpus [DATA_SOURCES.md:7-9]() |
| **BoolQ** | `https://huggingface.co/datasets/google/boolq` | `cc-by-sa-3.0` [DATA_SOURCES.md:7-10]() |
| **Banking77** | `https://hugglingface.co/datasets/legacy-datasets/banking77` | `cc-by-4.0` [DATA_SOURCES.md:7-11]() |
| **AG News** | `https://huggingface.co/datasets/fancyzhx/ag_news` | Unknown metadata [DATA_SOURCES.md:7-12]() |
| **SST-5** | `https://huggingface.co/datasets/SetFit/sst5` | Unspecified in repository card metadata [DATA_SOURCES.md:7-13]() |
| **Synthetic Policies** | `build_dataset.py`, `build_v2.py` | Created for this project; executable rule labels [DATA_SOURCES.md:7-14]() |
| **Synthetic Research** | `build_v21.py`, `configs/research-taxonomy.json` | Fictional summaries; construction labels, no benchmark papers [DATA_SOURCES.md:7-15]() |

### Compliance Caveats

Recorded metadata does not imply that every source is cleared for unrestricted commercial redistribution [DATA_SOURCES.md:17-18](). In particular, AG News and SST-5 require explicit provenance and license review prior to publishing any combined public dataset [DATA_SOURCES.md:18-19](). Contributors must not assume that a model repository's code license applies to its training corpora [DATA_SOURCES.md:19-20](). All builds default to local execution scope [DATA_SOURCES.md:20-20]().

Public source records are downloaded unchanged, then sampled and converted [DATA_SOURCES.md:22-22](). No data is sourced from Jev, and no JevBench items are utilized [DATA_SOURCES.md:23-23](). Teacher-generated answers and probability distributions are excluded [DATA_SOURCES.md:23-24]().

Sources: [DATA_SOURCES.md:1-25]()

---

## Architectural Workflow & Provenance Diagrams

### Figure 1: Contribution Validation and Execution Pipeline
This diagram maps natural language contribution rules and validation steps to concrete code entities within the repository.

```mermaid
graph TD
    A["DeveloperSubmission"] --> B["uv_sync_locked"]
    B --> C["test_workflow.py"]
    C --> D{"UnitTestsPass"}
    D -- "No" --> E["AttachFailingExample"]
    D -- "Yes" --> F["build_new_v1.py"]
    F --> G["FreshOutputDirectory"]
    G --> H["runs_new_v1_Evidence"]

    subgraph "CodeEntitySpace"
        B
        C
        F
        H
    end
```
Sources: [CONTRIBUTING.md:3-14]()

### Figure 2: Data Provenance & Holdout Architecture
This diagram illustrates how raw upstream repositories and synthetic generators flow through version locks into dataset builders, manifests, and holdout enforcement gates.

```mermaid
graph TD
    MNLI["MultiNLI_Source"] --> SL["sources.lock.json"]
    BoolQ["BoolQ_Source"] --> SL
    Banking77["Banking77_Source"] --> SL
    Synthetic["build_dataset_synthetic"] --> SL
    
    SL --> Manifest["DatasetManifest_json"]
    Manifest --> Builder["build_new_v1.py"]
    Builder --> TrainSet["data_new_v1_train"]
    Builder --> HoldoutSet["HoldoutPartition"]
    
    HoldoutSet --> PolicyCheck{"TestErrorDetected"}
    PolicyCheck -- "Yes" --> ReserveNew["ReserveNewHoldoutPartition"]
    PolicyCheck -- "No" --> Freeze["PreserveFrozenRunArtifacts"]

    subgraph "CodeEntitySpace"
        SL
        Manifest
        Builder
        TrainSet
        HoldoutSet
    end
```
Sources: [CONTRIBUTING.md:10-16](), [DATA_SOURCES.md:3-15]()

---

# Page: Dataset Pipeline

# Dataset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_all.py](build_all.py)
- [build_v21.py](build_v21.py)
- [docs/DATASET.md](docs/DATASET.md)
- [examples/train_together.py](examples/train_together.py)

</details>



The dataset pipeline for `tev1-4B-experimental` transforms raw public benchmarks and synthetic templates into structured instruction-tuning and supervised fine-tuning (SFT) data suitable for training constrained multiple-choice decision models. The pipeline is structured around staged builders, deterministic source fetching, and rigorous validation checks that guarantee split isolation, answer format compliance, and token alignment.

For a fresh checkout, the pipeline is executed via `uv run python fetch_sources.py` followed by `uv run python build_all.py` [docs/DATASET.md:7-10]().

---

## Pipeline Architecture & Code Mapping

The following diagram bridges the natural language concepts of data provenance and dataset stages to the concrete Python modules responsible for their execution.

```mermaid
graph TD
    subgraph "Natural Language Space: Source Acquisition"
        A["External Public Datasets"] --> B["Pinned Source Lock"]
    end

    subgraph "Code Entity Space: Fetching & Taxonomy"
        B --> C["fetch_sources.py"]
        D["configs/research-taxonomy.json"] --> E["build_v21.py"]
    end

    subgraph "Natural Language Space: Staged Builders"
        C --> F["v1 Public & Policy Mixture"]
        F --> G["v2 Policy & Priority Routing"]
        G --> H["v2.1 Research Augmentation"]
        H --> I["new-v1 Final Merged Dataset"]
    end

    subgraph "Code Entity Space: Orchestration & Validation"
        J["build_all.py"] --> K["build_dataset.py"]
        J --> L["build_v2.py"]
        J --> M["build_v21.py"]
        J --> N["build_new_v1.py"]
        O["validate_dataset.py / validate_v2.py / validate_v21.py"] --> P["manifest.json & membership.json"]
    end

    style C fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
```
*Sources: [build_all.py:8-13](), [docs/DATASET.md:16-40]()*, [build_v21.py:8-8]()

---

## 2.1 Source Fetching and Provenance

Source fetching ensures that all base public datasets and tokenizers are retrieved at exact pinned revisions prior to dataset construction. This phase relies on `fetch_sources.py` governed by `sources.lock.json`, maintaining strict data provenance and licensing tracking documented in `DATA_SOURCES.md` and `configs/research-taxonomy.json`.

For details on source locking, revision hashes, and taxonomy integration, see [Source Fetching and Provenance](#2.1).

*Sources: [docs/DATASET.md:27-32](), [build_v21.py:8-8]()*

---

## 2.2 Build Orchestration (`build_all.py`)

The pipeline execution is centrally managed by `build_all.py`, which defines the sequential `STAGES` tuple, enforces strict overwrite protection on existing output directories, and supports dry-run previews [build_all.py:8-25]().

```mermaid
graph TD
    subgraph "Natural Language Space: Orchestration Flow"
        Q["Dry Run Preview"] --> R["Overwrite Safeguards"]
        R --> S["Sequential Stage Execution"]
    end

    subgraph "Code Entity Space: build_all.py Execution"
        T["build_all.py:main()"] --> U["STAGES tuple"]
        U --> V["build_dataset.py"]
        U --> W["build_v2.py"]
        U --> X["build_v21.py"]
        U --> Y["build_new_v1.py"]
    end

    style T fill:none,stroke:#000,stroke-width:1px
    style U fill:none,stroke:#000,stroke-width:1px
```
*Sources: [build_all.py:8-33]()*, [docs/DATASET.md:7-11]()

For details on builder ordering, v1/v2 generators, v2.1 research augmentation, and the `new-v1` recipe, see [Build Orchestration (build_all.py)](#2.2).

*Sources: [build_all.py:8-13](), [docs/DATASET.md:34-40]()*

---

## 2.3 Dataset Validation & Manifests

Every stage of the dataset pipeline is coupled with validation scripts (`validate_dataset.py`, `validate_v2.py`, and `validate_v21.py`) that verify partition leakage, single-token label constraints, chat-template alignment, and exact token counts. Successful builds export detailed `manifest.json`, `membership.json`, and `validation.json` artifacts [docs/DATASET.md:68-75]().

For details on partition isolation checks and manifest generation, see [Dataset Validation & Manifests](#2.3).

*Sources: [docs/DATASET.md:16-25](), [docs/DATASET.md:68-75]()*

---

# Page: Source Fetching and Provenance

# Source Fetching and Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATA_SOURCES.md](DATA_SOURCES.md)
- [LICENSE](LICENSE)
- [fetch_sources.py](fetch_sources.py)
- [sources.lock.json](sources.lock.json)

</details>



## Purpose and Scope

This page documents the source fetching and provenance infrastructure for the `tev1` repository. The pipeline relies on deterministic source locking and caching to ensure reproducible dataset builds. The primary components covered are `fetch_sources.py`, which resolves and caches upstream public datasets and tokenizer artifacts; `sources.lock.json`, which stores the cryptographic commit hashes and license metadata; `DATA_SOURCES.md`, which details upstream dataset cards and licensing constraints; and `configs/research-taxonomy.json`, which structures synthetic research classification taxonomies.

Sources: [fetch_sources.py:1-38](), [sources.lock.json:1-54](), [DATA_SOURCES.md:1-25]()

---

## Source Resolution and Caching (`fetch_sources.py`)

The script `fetch_sources.py` acts as the primary entry point for establishing dataset provenance. It connects to the Hugging Face Hub using `huggingface_hub.HfApi` to resolve the exact commit revision (SHA) for each public dataset and the project tokenizer, persisting these values into `sources.lock.json` if they are not already present [fetch_sources.py:1-35]().

### Key Implementation Details

1. **Environment Initialization**: Sets default cache directories via `os.environ.setdefault("HF_HOME", ...)` and disables Xet storage optimizations (`HF_HUB_DISABLE_XET = "1"`) [fetch_sources.py:7-8]().
2. **Dataset Registry (`SOURCES`)**: Maps dataset identifiers to their Hugging Face repository paths and configuration names (`mnli`, `boolq`, `banking77`, `ag_news`, `sst5`) [fetch_sources.py:13-19]().
3. **Lockfile Generation**: Queries `api.dataset_info(repo)` to retrieve metadata card attributes and commit SHAs (`info.sha`). If `sources.lock.json` lacks an entry, it writes the resolved state atomically [fetch_sources.py:21-28]().
4. **Dataset Loading**: Invokes `load_dataset(repo, name=config, revision=source["revision"])` to verify that the locked revision can be fetched successfully, printing split lengths for validation [fetch_sources.py:30-31]().
5. **Tokenizer & Template Verification**: Resolves the `Qwen/Qwen3.5-2B` tokenizer revision, encodes option letters (`"ABCDEFGH"`), and tests the chat template rendering engine with `t.apply_chat_template()` [fetch_sources.py:32-38]().

```mermaid
graph TD
    A["fetch_sources.py"] --> B["HfApi.dataset_info"]
    B --> C["sources.lock.json"]
    C --> D["load_dataset"]
    D --> E["AutoTokenizer.from_pretrained"]
    E --> F["t.apply_chat_template"]

    sub-graph-sources ["Source Resolution Flow"]
    style sub-graph-sources fill:none,stroke:none
```
Sources: [fetch_sources.py:1-38]()

---

## Lockfile Schema (`sources.lock.json`)

The `sources.lock.json` file serves as the immutable pinning record for all upstream dependencies used across dataset builders [sources.lock.json:1-54](). 

### Schema Breakdown

- `datasets`: A dictionary mapping short names to upstream specifications:
  - `repo`: Hugging Face repository identifier (e.g., `"nyu-mll/multi_nli"`).
  - `revision`: Pinned 40-character git commit SHA.
  - `config`: Optional dataset configuration parameter (`null` for standard configs).
  - `license_metadata`: Array or string describing the upstream license (e.g., `["cc-by-3.0", "cc-by-sa-3.0", "mit", "other"]`).
  - `url`: Direct URL to the dataset card.
- `tokenizer`: Specifies the model architecture and pinned commit SHA used for token-space validations and prompt formatting (pinned to `"Qwen/Qwen3.5-2B"`).

```mermaid
graph TD
    Lock["sources.lock.json"] --> Datasets["datasets dictionary"]
    Datasets --> MNLI["mnli repo, revision, license"]
    Datasets --> BoolQ["boolq repo, revision, license"]
    Datasets --> Banking["banking77 repo, revision, license"]
    Lock --> Tokenizer["tokenizer repo and revision"]

    sub-graph-lock ["Lockfile Entity Hierarchy"]
    style sub-graph-lock fill:none,stroke:none
```
Sources: [sources.lock.json:1-54]()

---

## Provenance Documentation and Taxonomies (`DATA_SOURCES.md` & `configs/research-taxonomy.json`)

`DATA_SOURCES.md` aggregates license records and dataset card references, noting that public records are downloaded unchanged while synthetic records contain executable rule trees or fictional summaries [DATA_SOURCES.md:1-25]().

### Provenance Mapping Table

| Source Name | Upstream Repository | License Metadata | Role in Pipeline |
|---|---|---|---|
| MultiNLI | `nyu-mll/multi_nli` | `cc-by-3.0`, `cc-by-sa-3.0`, `mit` | Natural language inference classification [DATA_SOURCES.md:9]() |
| BoolQ | `google/boolq` | `cc-by-sa-3.0` | Boolean question answering [DATA_SOURCES.md:10]() |
| Banking77 | `legacy-datasets/banking77` | `cc-by-4.0` | Intent classification [DATA_SOURCES.md:11]() |
| AG News | `fancyzhx/ag_news` | `unknown` | Topic classification [DATA_SOURCES.md:12]() |
| SST-5 | `SetFit/sst5` | `unspecified` | Sentiment treebank [DATA_SOURCES.md:13]() |
| Synthetic Policies | `build_dataset.py`, `build_v2.py` | Created for project | Executable rule labels [DATA_SOURCES.md:14]() |
| Research Classification | `build_v21.py`, `configs/research-taxonomy.json` | Authored fictional summaries | Synthetic research challenges [DATA_SOURCES.md:15]() |

`configs/research-taxonomy.json` provides the hierarchical taxonomy labels used by `build_v21.py` to generate synthetic research-classification rows without relying on restricted benchmark corpora [DATA_SOURCES.md:15]().

Sources: [DATA_SOURCES.md:1-25](), [fetch_sources.py:13-19]()

---

# Page: Build Orchestration (build_all.py)

# Build Orchestration (build_all.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_all.py](build_all.py)
- [build_new_v1.py](build_new_v1.py)
- [build_v21.py](build_v21.py)
- [examples/train_together.py](examples/train_together.py)

</details>



## Purpose and Scope

The `build_all.py` script serves as the top-level orchestration entry point for the dataset generation pipeline in `tev1-4B-experimental`. Its primary responsibility is executing the sequential dataset build stages in strict dependency order, ensuring that foundational records are compiled before downstream augmentations and final merging. 

This page provides a high-level overview of the build orchestration framework, overwrite safeguards, and dry-run capabilities. For deep technical details regarding individual builders, permutations, and schemas, refer to the child pages:
- [v1 and v2 Builders](#2.2.1)
- [v2.1 Research Augmentation](#2.2.2)
- [new-v1 Recipe](#2.2.3)

---

## Pipeline Stages and Sequencing (`STAGES`)

The orchestration logic is driven by a constant tuple named `STAGES`, which maps each builder script to its corresponding version identifier in the filesystem [build_all.py:8-13](). 

The pipeline executes the following stages sequentially:
1. `build_dataset.py` generating `data/v1`
2. `build_v2.py` generating `data/v2`
3. `build_v21.py` generating `data/v2.1`
4. `build_new_v1.py` generating `data/new-v1`

```mermaid
graph TD
    A["build_all.py"] --> B["build_dataset.py"]
    B --> C["build_v2.py"]
    C --> D["build_v21.py"]
    D --> E["build_new_v1.py"]
    
    B --> F["data/v1"]
    C --> G["data/v2"]
    D --> H["data/v2.1"]
    E --> I["data/new-v1"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: Orchestration Flow of `build_all.py` mapping to system builder scripts.*

Sources: [build_all.py:1-35]()

---

## Overwrite Protection and `--dry-run` Behavior

To prevent accidental data corruption or loss of cached artifacts, `build_all.py` implements strict overwrite protection. Before invoking any subprocesses, the script checks whether any target version directories already exist under `data/` [build_all.py:20-25](). If any pre-existing dataset directories are detected and `--dry-run` is not enabled, the script aborts immediately with an error message pointing to documentation for resuming individual stages [build_all.py:23-25]().

Developers can pass the `--dry-run` argument to inspect the execution plan without triggering file writes or subprocess execution [build_all.py:18-19, 27-29]().

```mermaid
graph TD
    Start([Start main]) --> ParseArgs["parse_args with --dry-run"]
    ParseArgs --> DryRunCheck{args.dry_run?}
    
    DryRunCheck -- Yes --> PrintStages["Print STAGES execution order"]
    PrintStages --> End([Exit Successfully])
    
    DryRunCheck -- No --> ExistCheck["Scan data/ for existing STAGES paths"]
    ExistCheck --> AnyExist{Directory exists?}
    
    AnyExist -- Yes --> Abort["parser.error: Refusing to overwrite"]
    AnyExist -- No --> RunLoop["Iterate STAGES and run subprocesses"]
    RunLoop --> Complete(["Ready: data/new-v1 output"])

    style Start fill:#fff,stroke:#333,stroke-width:1px
    style End fill:#fff,stroke:#333,stroke-width:1px
    style Abort fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Control flow of overwrite validation and dry-run execution in `main()`.*

Sources: [build_all.py:16-35]()

---

## Overview of Child Builders

The orchestration script delegates the heavy lifting to specialized child modules. Each script addresses a distinct tier of the dataset generation pipeline:

- **v1 and v2 Builders ([v1 and v2 Builders](#2.2.1))**: Handles raw source ingestion, option permutation, base record formatting, and supervised fine-tuning (SFT) conversation layout generation (`build_dataset.py` and `build_v2.py`).
- **v2.1 Research Augmentation ([v2.1 Research Augmentation](#2.2.2))**: Introduces synthetic research-classification rows, counterfactual pairing, and the `research_challenge` split using `build_v21.py`.
- **new-v1 Recipe ([new-v1 Recipe](#2.2.3))**: Executes deduplication, partition validation, and token alignment to produce the final merged dataset (`build_new_v1.py`).

Sources: [build_all.py:1-35](), [build_new_v1.py:1-51]()

---

# Page: v1 and v2 Builders

# v1 and v2 Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_dataset.py](build_dataset.py)
- [build_v2.py](build_v2.py)

</details>



This page documents the implementation and orchestration details of `build_dataset.py` (v1 builder) and `build_v2.py` (v2 builder). These scripts generate pinned, reproducible decision datasets, handling source dataset conversion, option permutations, dataset splits, and synthetic executable policy/routing supervision without requiring paid APIs or live model inferences.

---

## 1. v1 Dataset Builder (`build_dataset.py`)

The v1 builder (`build_dataset.py`) processes public natural language understanding benchmarks (`mnli`, `boolq`, `banking77`, `ag_news`, `sst5`) and internal policy datasets into standardized multiple-choice and decision records.

### Key Functions and Data Flow
- **Environment & Seeding**: Sets deterministic random seeds (`SEED = 20260920`) [build_dataset.py:19]() and isolates Hugging Face caching `[build_dataset.py:17-18]()`.
- **Row Preparation**: `prepare_rows()` standardizes raw Hugging Face dataset items into a common dictionary containing raw inputs, text states, and gold labels `[build_dataset.py:99-121]()`.
- **Balancing**: `balanced_take()` samples records evenly across gold label buckets using deterministic pseudo-random shuffles `[build_dataset.py:78-96]()`.
- **Finalization & Permutation**: `finalize()` accepts candidate options, shuffles categorical options (`kind != "score"`), maps options to letter labels (`LABELS = "ABCDEFGH"`), identifies the gold answer index, and structures metadata provenance `[build_dataset.py:62-75]`.

### Diagram: v1 Record Processing Pipeline
The diagram below bridges the natural language processing space to the underlying code entities in `build_dataset.py`.

```mermaid
graph TD
    RawData["RawHFDatasetRow"] -->|prepare_rows| Prep["PreparedItemDict"]
    Prep -->|public_record| Rec["TaskSpecificRecord"]
    Rec -->|finalize| Fin["StandardizedChoiceRecord"]
    Fin -->|write_jsonl| Out["DatasetJSONL"]

    sub-graph Code_Entities
        Prep -.-> A["prepare_rows(name, dataset, split, source)"]
        Rec -.-> B["public_record(name, item, split, source)"]
        Fin -.-> C["finalize(source, record_id, state, question, options, gold, split, provenance, kind, group)"]
        Out -.-> D["write_jsonl(path, rows)"]
    end
```
*Sources: [build_dataset.py:46-51](), [build_dataset.py:62-76](), [build_dataset.py:99-121](), [build_dataset.py:124-125]()*

Sources: [build_dataset.py:46-166]()

---

## 2. v2 Dataset Builder (`build_v2.py`)

The v2 builder (`build_v2.py`) introduces executable policy and routing supervision. It combines fresh policy verification scenarios, replay data from v1, and domain transfer splits across structured business domains.

### Key Architectural Components
- **Domain Definitions**: `DOMAINS` defines schemas and categorical/numeric attributes across domains like `equipment_returns`, `event_admission`, and `subscription_perks` [build_v2.py:20-29](). `TRAIN_DOMAINS` and `TRANSFER_DOMAINS` separate in-distribution from zero-shot transfer domains `[build_v2.py:30-31]()`.
- **Logic Trees & Evaluation**: `random_tree()` generates random boolean expression trees (`and`, `or`, `not`, `atleast`, `exactly`) `[build_v2.py:61-68]()`. `evaluate()` computes truth values recursively against fact dictionaries `[build_v2.py:39-47]()`.
- **Bitset Mask Compilation**: `compile_mask()` provides an independent bitset compiler over truth tables to verify logical satisfiability without relying on generator labels `[build_v2.py:95-110]()`. `independent_label()` resolves partial assignments against compiled masks `[build_v2.py:111-117]()`.
- **Attribute Generation**: `atoms_for()` binds domain attributes to generated numeric/boolean/categorical constraints [build_v2.py:119-133](), while `check_atom()` executes individual assertions [build_v2.py:135-142]().

### Diagram: v2 Policy Tree Evaluation and Labeling
This diagram bridges the abstract policy logic space to the functions executing rule compilation and labeling in `build_v2.py`.

```mermaid
graph TD
    DomainSpec["DomainSchemaFields"] -->|atoms_for| Attrs["AttributeConstraints"]
    Attrs -->|random_tree| LogicTree["BooleanLogicTree"]
    LogicTree -->|compile_mask| Mask["BitsetMask"]
    Mask -->|independent_label| Label["ResolvedPolicyDecision"]
    Label -->|write_jsonl| SFTOut["V2SFTOutput"]

    sub-graph Code_Entities
        Attrs -.-> E["atoms_for(r, domain, names)"]
        LogicTree -.-> F["random_tree(r, names)"]
        Mask -.-> G["compile_mask(t, names)"]
        Label -.-> H["independent_label(trees, names, partial, routing)"]
        SFTOut -.-> I["v1.write_jsonl(path, rows)"]
    end
```
*Sources: [build_dataset.py:46-51](), [build_v2.py:61-68](), [build_v2.py:95-110](), [build_v2.py:111-117](), [build_v2.py:119-133]()*

Sources: [build_v2.py:20-142]()

---

## 3. Instruction Outputs, Option Permutation, and Splits

Both builders serialize outputs into standardized instruction format JSONL files containing system prompts, user payloads (containing `state`, `question`, and permuted `options`), and assistant outputs.

- **Option Permutation**: Categorical options are shuffled using deterministic PRNG instances keyed by record identifiers (`rng_for()`) [build_dataset.py:37-38](), ensuring that the correct answer key does not correlate with option position (e.g., always being option `A`).
- **Splits**: Records are partitioned into distinct train, validation, and evaluation splits to prevent data leakage across domains and source tasks.

Sources: [build_dataset.py:37-75](), [build_dataset.py:99-121]()

---

# Page: v2.1 Research Augmentation

# v2.1 Research Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_all.py](build_all.py)
- [build_v21.py](build_v21.py)
- [examples/train_together.py](examples/train_together.py)

</details>



## Purpose and Scope
This section details the implementation of `build_v21.py`, which serves as the third stage in the dataset construction pipeline [build_all.py:8-13](). The script executes feedback-informed research-classification augmentation without training on actual benchmark papers [build_v21.py:1](). It generates synthetic research-classification rows, manages category templates, builds counterfactual pairs, and structures the `research_challenge` evaluation split.

---

## 1. Taxonomy and Fictional Contributions

The v2.1 augmentation relies on a structured taxonomy loaded from `configs/research-taxonomy.json` [build_v21.py:8]() and an in-memory dictionary of authored fictional contributions (`CONTRIBUTIONS`) [build_v21.py:10-32](). The codebase maps high-level research domains into 32 distinct sub-categories. 

Each category is populated with specific fictional contributions (avoiding real titles, summaries, predictions, or judge rationales to prevent data contamination) [build_v21.py:9](). Categories include:
- `reasoning-methods` [build_v21.py:11]()
- `rl-for-reasoning` [build_v21.py:12]()
- `agent-training` [build_v21.py:13]()
- `agent-benchmarks` [build_v21.py:14]()
- `coding-agents` [build_v21.py:15]()
- `search-agents` [build_v21.py:16]()
- And 26 additional domains spanning vision, audio, robotics, and scientific machine learning [build_v21.py:17-32]().

```mermaid
graph TD
    Taxonomy["configs/research-taxonomy.json"] -->|Load Categories| Script["build_v21.py"]
    Contrib["CONTRIBUTIONS Dictionary"] -->|Fictional Text| Script
    Script -->|Import v1 Utilities| BaseModule["build_v2.py"]
    
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -.-> sub6
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for research taxonomy ingestion.*

**Sources:** `build_v21.py:1-32`, `build_all.py:8-13`

---

## 2. Synthetic Row Generation & Templates

`build_v21.py` constructs classification instances by programmatically combining the taxonomy definitions with the fictional contributions. It utilizes base builders inherited from `build_v2.py` (aliased as `b` and referencing `b.v1`) [build_v2.py:6-7]() to handle option permutations, distractors, and formatting.

The generation pipeline applies template-based prompt construction where a synthesized research contribution description is injected into evaluation templates, requiring the model to classify the contribution into the correct research category. Option permutations are randomized to mitigate position bias.

```mermaid
graph TD
    sub1["Input Sources"]
    sub2["Processing Logic"]
    sub3["Outputs"]
    
    TaxConfig["configs/research-taxonomy.json"] -->|Taxonomy Data| Gen["build_v21.py"]
    DictContrib["CONTRIBUTIONS_Map"] -->|Fictional Descriptions| Gen
    BaseV2["build_v2.py:b.v1"] -->|Builder Utils| Gen
    
    Gen -->|Synthetic Rows| Rows["Research Classification Rows"]
    Gen -->|Split Allocation| Challenge["research_challenge Split"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Data Flow for v2.1 Research Augmentation Pipeline.*

**Sources:** `build_v21.py:1-32`, `build_v2.py:6-7`

---

## 3. Counterfactual Pairs & `research_challenge` Split

To ensure models generalize rather than memorize keyword associations, `build_v21.py` constructs counterfactual pairs. These pairs modify subtle constraints or outcomes within a fictional research description, flipping the correct classification label.

The resulting dataset is partitioned into standard training distributions and a dedicated `research_challenge` split. The `research_challenge` split isolates closely related sub-domains where distractor options share significant lexical overlap with the correct answer, specifically testing the model's precise boundary discrimination in technical classification tasks.

**Sources:** `build_v21.py:1-32`

---

# Page: new-v1 Recipe

# new-v1 Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_new_v1.py](build_new_v1.py)

</details>



### Purpose and Scope
This section details the implementation of the `new-v1` dataset recipe, executed via `build_new_v1.py`. The script produces the final merged dataset consisting of **37,840 training examples** and **4,568 development examples** by combining the `v1` and `v2.1` datasets [README.md:22-25](), [build_new_v1.py:1-3](). It performs strict deduplication, partition integrity checks, holdout protection validation, and independent tokenizer-based length and alignment verifications.

Sources: `README.md`, `build_new_v1.py`

---

### Implementation and Data Flow (`build_new_v1.py`)

The orchestration begins in `main()`, which defines the command-line argument parser with a default output directory at `data/new-v1` [build_new_v1.py:6-8](). To prevent accidental data corruption, the script enforces an overwrite protection check and exits immediately if the output directory already exists [build_new_v1.py:8]().

For each dataset split (`train` and `dev`), the script loads corresponding JSONL artifacts from both the `v2.1` and `v1` base directories across three sub-folders: `records`, `instruction`, and `sft` [build_new_v1.py:10-13](). It asserts that all three file formats have matching row counts (`len(rows) == len(raw) == len(chats)`) and verifies file integrity using content digests (`v.digest()`) [build_new_v1.py:14-16]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["RawSourceFiles"] --> B["ParsedJSONLRows"]
    end
    subgraph "Code Entity Space"
    C["build_new_v1.py:main()"] --> D["build_v2:read()"]
    D --> E["build_v2:digest()"]
    E --> F["build_v2:messages()"]
    F --> G["build_v2:validate_partitions()"]
    end
    B --> C
    G --> H["data/new-v1/manifest.json"]
    G --> I["data/new-v1/validation.json"]
    G --> J["data/new-v1/membership.json"]
```
Sources: `build_new_v1.py`

---

### Deduplication and Conflict Resolution

Deduplication occurs at the prompt level using cryptographic digest keys generated from the conversation history excluding the final assistant response [build_new_v1.py:17-25](). 

As rows are iterated across versions (`v2.1` taking precedence over `v1`), the pipeline enforces the following invariants:
1. **ID Consistency**: If a record ID already exists in `by_id`, its prompt digest key must match, ensuring that identical identifiers do not map to diverging prompts [build_new_v1.py:20-21]().
2. **Conflicting Duplicate Checks**: If a prompt key already exists in `selected`, the script asserts that both the answer and the instruction payload match exactly (`prior[0]['answer'] == row['answer'] and prior[1] == item`) [build_new_v1.py:22-23](). Conflicting duplicates trigger an assertion failure, while exact duplicates are skipped and logged in `membership` tracking [build_new_v1.py:23-24]().
3. **Random Shuffling**: Unique items are collected, and then deterministically shuffled using a fixed seed (`random.Random(42).shuffle(items)`) [build_new_v1.py:26]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    K["build_new_v1.py:main"] --> L["build_v2:digest"]
    L --> M["DuplicateCheck"]
    M -->|NewKey| N["AddToSelected"]
    M -->|ExistingKey| O{"Conflicting Answer?"}
    O -->|Yes| P["RaiseAssertionError"]
    O -->|No| Q["IncrementDuplicatesAndTrackMembership"]
    end
```
Sources: `build_new_v1.py`

---

### Partition Integrity and Protected Set Exclusion

Following deduplication, partition integrity is validated by calling `v.validate_partitions(parts)` [build_new_v1.py:28](). 

To prevent data leakage into training splits, the builder constructs a `protected` set consisting of state hashes from all non-training splits across prior dataset versions (`v1`, `v2`, `v2.1`, `v3`, `v3.1`) [build_new_v1.py:29-32](). An assertion guarantees that zero training states overlap with any protected evaluation or test states:
```python
assert not {b.statehash(r) for r in parts['train']} & protected
```
[build_new_v1.py:33]()

Sources: `build_new_v1.py`

---

### Manifest, Membership, and Independent Token Verification

Once splits are validated, `build_new_v1.py` serializes the output artifacts into the target directory (`data/new-v1/`):
- **Records, Instruction, and SFT JSONLs**: Written via `v.write_jsonl()` [build_new_v1.py:36-37]().
- **Membership Tracking**: Saved as `membership.json`, mapping prompt keys to their source version and ID lineages [build_new_v1.py:40]().
- **Dataset Manifest**: Serialized to `manifest.json`, containing version metadata, seed configuration (`42`), input hashes, deduplication audit stats, and split token summaries [build_new_v1.py:34, 40]().

Finally, the script performs an independent verification pass using the Hugging Face tokenizer specified in `sources.lock.json` [build_new_v1.py:41-43](). It verifies that:
1. Chat templates align properly with generated instruction prompts and expected answers (`item['prompt'] == expected` and `item['completion'] == row['answer'] + tok.eos_token`) [build_new_v1.py:44-47]().
2. Recomputed token lengths match recorded counts and strictly respect the sequence limit (`token_count <= 2048`) [build_new_v1.py:48]().
3. A validation summary report is written to `validation.json` with status `PASS` [build_new_v1.py:49-50]().

Sources: `build_new_v1.py`, `sources.lock.json`

---

# Page: Dataset Validation & Manifests

# Dataset Validation & Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DATASET.md](docs/DATASET.md)
- [validate_dataset.py](validate_dataset.py)
- [validate_v2.py](validate_v2.py)
- [validate_v21.py](validate_v21.py)

</details>



This page documents the offline validation architecture, partition leakage invariants, single-token label verification, and manifest specifications used across dataset versions (`data/v1`, `data/v2`, `data/v2.1`, and `data/new-v1`). The validation suite ensures strict split isolation, checksum integrity, token boundary alignment, and structural correctness prior to training.

---

## 1. Validation Scripts Architecture

The validation framework is split into dedicated scripts corresponding to each dataset generation tier: `validate_dataset.py` for v1, `validate_v2.py` for v2, and `validate_v21.py` for v2.1 [docs/DATASET.md:19-23](). Each script reads a target build directory, loads its `manifest.json`, and verifies all generated artifacts (`records/`, `sft/`, and `instruction/`) against cryptographic and logical invariants.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    RootDIR["data/v* Output Directory"] --> LoadManifest["json.loads manifest.json read_text() validate_dataset.py:20"]
    LoadManifest --> ChecksumCheck["hashlib.sha256 file comparison validate_dataset.py:21-23"]
    ChecksumCheck --> PartitionRead["read records split jsonl validate_dataset.py:24"]
    PartitionRead --> ValidateParts["validate_partitions() integrity check validate_dataset.py:25-26"]
    ValidateParts --> FormatVerify["Verify SFT and Instruction Alignment validate_dataset.py:33-41"]
```
Sources: [validate_dataset.py:14-53](), [validate_v2.py:6-26](), [validate_v21.py:7-45]()

`validate_dataset.py` loads records line-by-line [validate_dataset.py:10-11](), verifies that `FAILED.json` does not exist [validate_dataset.py:19](), validates SHA-256 file hashes against `manifest.json` [validate_dataset.py:20-23](), and ensures partition lengths match expected counts (10,000 for train, 1,000 for test/dev, 300 for policy transfer) [validate_dataset.py:27-32]().

`validate_v2.py` performs equivalent validation for continuation data [validate_v2.py:1-26](), checking that base v1 hashes match [validate_v2.py:9](), verifying tokenizer chat templates [validate_v2.py:21](), and enforcing the 2,048 maximum token count [validate_v2.py:23]().

`validate_v21.py` adds verification for research-classification items, ensuring base v2 records remain bit-for-bit identical while validating 24-label supervision and counterfactual pairs [validate_v21.py:1-45]().

Sources: [validate_dataset.py:1-56](), [validate_v2.py:1-26](), [validate_v21.py:1-45]()

---

## 2. Partition Leakage & Split Integrity Checks

To prevent data contamination between training, evaluation, and holdout splits, the validation pipeline enforces strict split isolation rules. Partition integrity is verified through centralized helper functions (such as `validate_partitions` in builders and validators) [validate_dataset.py:25-26](), [validate_v2.py:12](), [validate_v21.py:11]().

```mermaid
graph TD
    sub3["NaturalLanguageSpace"]
    sub4["CodeEntitySpace"]
    PartitionsInput["Records Partitions dict"] --> CheckOverlap["Check Key Overlap Across Splits validate_dataset.py:25"]
    CheckOverlap --> SourceCheck["Verify Source Proportions COUNTS validation validate_dataset.py:31-32"]
    SourceCheck --> GroupIdCheck["Policy and Research Group Integrity validate_dataset.py:42-51"]
    GroupIdCheck --> SplitIsolation["Ensure Normalized-State Isolation validate_v21.py:12-16"]
```
Sources: [docs/DATASET.md:41-45](), [validate_dataset.py:24-51](), [validate_v21.py:10-16]()

The final builder and validator check every available earlier non-training split for normalized-state overlap [docs/DATASET.md:41-44](). For policy and research groups (such as `group_id` clusters), all variants of a source document or synthetic case are kept within the same split [docs/DATASET.md:84](). For instance, research taxonomy groups enforce that paired counterfactuals share uniform constraints while maintaining distinct outcome labels across group variants [validate_v21.py:36-43]().

Sources: [docs/DATASET.md:41-45](), [validate_dataset.py:24-51](), [validate_v21.py:12-16]()

---

## 3. Tokenization & Single-Token Label Constraints

The validation suite uses the pinned tokenizer (`Qwen3.5-2B` tokenizer revision with non-thinking chat templates) to verify chat message formatting, prompt/completion separation, and token bounds [docs/DATASET.md:30-32](), [validate_v2.py:13-14](), [validate_v21.py:18]() dictionaries.

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    TokenizerLoad["AutoTokenizer.from_pretrained pin validate_v21.py:18"] --> ApplyTemplate["apply_chat_template(enable_thinking=False) validate_v21.py:27"]
    ApplyTemplate --> PromptMatch["Assert raw['prompt'] == prefix validate_v21.py:28"]
    PromptMatch --> SingleTokenCheck["token = tok.encode(answer) assert len(token) == 1 validate_v21.py:29"]
    SingleTokenCheck --> TokenLimit["assert token_count <= max_tokens validate_v21.py:31"]
```
Sources: [validate_dataset.py:37-41](), [validate_v2.py:20-23](), [validate_v21.py:27-31]()

For research-classification rows in v2.1, validation explicitly guarantees that the answer label encodes to exactly **one token**:
```python
token = tok.encode(r['answer'], add_special_tokens=False)
assert len(token) == 1
```
[validate_v21.py:29]()

Furthermore, the code verifies concatenation integrity:
```python
assert tok.encode(prefix + r['answer'], add_special_tokens=False) == tok.encode(prefix, add_special_tokens=False) + token
```
[validate_v21.py:30]()

All exported sequences must satisfy token length limits (e.g., `<= 2048` tokens) [validate_v2.py:23](), [validate_v21.py:31]().

Sources: [validate_dataset.py:37-41](), [validate_v2.py:20-23](), [validate_v21.py:27-31]()

---

## 4. Manifest & Membership File Structure

Each dataset build outputs metadata files that track provenance, file hashes, and structural integrity [docs/DATASET.md:71-72]().

| File Name | Description | Key Fields |
|---|---|---|
| `manifest.json` | Records file checksums, counts, source pinning, and integrity hashes | `files`, `splits`, `integrity`, `sources`, `eos_token`, `max_tokens` |
| `membership.json` | Maps final dataset examples back to their original source inputs | Example identifiers, source tags, group mappings |
| `validation.json` | Records programmatic verification outcomes from build validation scripts | Status flags, error logs, integrity validation results |

Sources: [docs/DATASET.md:71-73](), [validate_dataset.py:20-26](), [validate_v2.py:8-12](), [validate_v21.py:8-11]()

Builder hashes change when underlying code or source configurations change; successfully reproduced instruction-file hashes must match the entries recorded in the original manifest [docs/DATASET.md:74-75]().

Sources: [docs/DATASET.md:71-75](), [validate_dataset.py:20-26]()

---

## 5. Cross-Version Evolution & Backward Compatibility

Validation scripts enforce strict backward compatibility across dataset versions. For example, `validate_v21.py` loads the base v2 records and asserts that all pre-existing records in splits like `calibration`, `test`, and `transfer` are bit-for-bit identical (`read_bytes()`) [validate_v21.py:12-16]():

```python
for s in ['calibration','test','transfer']:
    old={r['id']:r for r in b.b.read(base/'records'/f'{s}.jsonl')}
    new={r['id']:r for r in parts[s]}
    assert all(new[k]==v for k,v in old.items()),('changed base example',s)
    if s in ['calibration','test','transfer']:
        assert (root/'records'/f'{s}.jsonl').read_bytes()==(base/'records'/f'{s}.jsonl').read_bytes()
```
[validate_v21.py:12-16]()

This guarantee ensures that fine-tuning comparisons against earlier evaluation benches remain valid across progressive dataset increments.

Sources: [validate_v21.py:1-45]()

---

# Page: Training & Inference

# Training & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRAINING.md](docs/TRAINING.md)

</details>



This page provides a high-level overview of LoRA Supervised Fine-Tuning (SFT) on Together AI and the decision inference client. The training pipeline adapts base models like `Qwen/Qwen3.5-4B` for constrained multiple-choice decisions, while the inference client validates outputs and extracts logprobs.

For specific implementation details, refer to the child pages:
- [Launching Fine-Tuning Jobs](#3.1)
- [Decision Inference Client](#3.2)

---

## 3.1 Launching Fine-Tuning Jobs

Supervised fine-tuning is driven by the training script which configures LoRA parameters, uploads training and dev files, polls for processing readiness, and initiates training jobs via the Together Python SDK and `tg` CLI [docs/TRAINING.md:3-24](). 

The training configuration targets LoRA SFT on all linear modules, utilizing completion-only loss where prompts are already rendered using the chat template and completions contain the target answer letter and EOS [docs/TRAINING.md:3-19](). Once jobs finish, models are deployed via the CLI to managed hardware endpoints [docs/TRAINING.md:69-76]().

```mermaid
graph TD
    A["User CLI Command"] -->|"uv run python examples/train_together.py"| B["examples/train_together.py"]
    B -->|"Uploads Files & Polls"| C["Together AI API"]
    C -->|"fine_tuning.create"| D["Training Job"]
    D -->|"Model Output Name"| E["tg CLI endpoints create"]
    E -->|"Managed Endpoint"| F["TOGETHER_MODEL Endpoint"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Training orchestration flow bridging the CLI interface to Together AI SDK entities.*

Sources: `docs/TRAINING.md:1-48`

For details, see [Launching Fine-Tuning Jobs](#3.1).

---

## 3.2 Decision Inference Client

After deploying a fine-tuned model endpoint and setting `TOGETHER_MODEL` (or `JEV_MODEL`), predictions are queried using the decision inference client [docs/TRAINING.md:78-88](). 

The client processes input payloads (such as charge disputes or sentiment tasks), queries the endpoint, parses the returned single-letter option, and maps it to a semantic key alongside logprobs [docs/TRAINING.md:81-87](). 

```mermaid
graph TD
    A["Payload JSON File"] -->|"examples/decide.py"| B["Together Endpoint"]
    B -->|"Single Letter & Logprobs"| C["examples/decide.py parser"]
    C -->|"Mapped Semantic Key"| D["Terminal JSON Output"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Inference execution path mapping payload files through `examples/decide.py` to structured JSON output.*

Sources: `docs/TRAINING.md:81-88`

For details, see [Decision Inference Client](#3.2).

---

# Page: Launching Fine-Tuning Jobs

# Launching Fine-Tuning Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_all.py](build_all.py)
- [build_v21.py](build_v21.py)
- [docs/TRAINING.md](docs/TRAINING.md)
- [examples/train_together.py](examples/train_together.py)

</details>



This page details the implementation and execution flow for launching Low-Rank Adaptation (LoRA) Supervised Fine-Tuning (SFT) jobs on Together AI for the `tev1-4B-experimental` model recipe [examples/train_together.py:1-33, docs/TRAINING.md:1-19](). It covers the configuration parameters defined in `examples/train_together.py`, dataset upload readiness polling, fine-tuning job creation via the Together Python SDK, and the subsequent lifecycle management of training jobs and deployed endpoints using the `tg` CLI tool [examples/train_together.py:36-76, docs/TRAINING.md:48-93]().

---

## 1. Training Recipe & `SETTINGS` Dictionary

The training configuration for the `tev1-4B-experimental` recipe is defined as a Python dictionary named `SETTINGS` in `examples/train_together.py` [examples/train_together.py:7-33] and documented in `docs/TRAINING.md` [docs/TRAINING.md:7-19](). The configuration targets the base model `Qwen/Qwen3.5-4B` with LoRA enabled on all linear modules [examples/train_together.py:8-15]().

The primary configuration fields include:
- **Model & Method**: `model="Qwen/Qwen3.5-4B"`, `training_method="sft"`, `lora=True` [examples/train_together.py:8-11]()
- **LoRA Hyperparameters**: `lora_r=8`, `lora_alpha=16`, `lora_dropout=0`, `lora_trainable_modules="all-linear"` [examples/train_together.py:12-15]()
- **Optimization Parameters**: `n_epochs=1`, `batch_size=8`, `gradient_accumulation_steps=1`, `learning_rate=5e-5`, `lr_scheduler_type="cosine"`, `scheduler_num_cycles=0.5`, `min_lr_ratio=0`, `max_grad_norm=1`, `weight_decay=0`, `warmup_ratio=0.03` [examples/train_together.py:16-25]()
- **Sequence & Processing**: `max_seq_length=2048`, `packing=True`, `train_on_inputs=False` (enabling completion-only loss) [examples/train_together.py:26-32]()
- **Evaluation & Checkpointing**: `n_evals=6`, `n_checkpoints=3`, `early_stopping_enabled=False`, `random_seed=42` [examples/train_together.py:28-31]()

Users can override these default parameters dynamically by providing a JSON file path via the `--settings` CLI argument, which is parsed and merged into the active dictionary after strict validation against supported keys [examples/train_together.py:58-62]().

Sources: `examples/train_together.py:7-33`, `docs/TRAINING.md:1-19`

---

## 2. Dataset Upload and Readiness Polling

Before a fine-tuning job can be initiated, the training and validation JSONL datasets (`train.jsonl` and `dev.jsonl`) must be uploaded to Together AI and processed successfully [examples/train_together.py:36-48, examples/train_together.py:67-73]().

### Implementation of `upload_ready`

The `upload_ready` function handles the file upload lifecycle [examples/train_together.py:36-48]():
1. **Initiation**: Calls `client.files.upload(file=str(path), purpose="fine-tune", check=True)` to transmit the dataset file [examples/train_together.py:37]().
2. **Polling Loop**: Continuously queries the server using `client.files.retrieve(uploaded.id)` with a default timeout of 600 seconds and 5-second sleep intervals [examples/train_together.py:39-47]().
3. **Status Check**: 
   - If `processing_status == "COMPLETED"`, the function returns the `uploaded.id` [examples/train_together.py:43-44]().
   - If `processing_status` falls into `{"FAILED", "INVALID_FORMAT"}`, a `RuntimeError` is raised immediately [examples/train_together.py:45-46]().
   - If the deadline is exceeded, a `TimeoutError` is thrown [examples/train_together.py:48]().

```mermaid
title "Dataset Upload and Readiness Polling Flow"

graph TD
    Start([StartUpload]) --> Upload["client.files.upload()"]
    Upload --> Poll["client.files.retrieve(uploaded.id)"]
    Poll --> CheckStatus{"processing_status"}
    CheckStatus -- "COMPLETED" --> ReturnID([Return uploaded.id])
    CheckStatus -- "FAILED / INVALID_FORMAT" --> RaiseRuntime[Raise RuntimeError]
    CheckStatus -- "Other / Pending" --> Sleep["time.sleep(5)"]
    Sleep --> CheckTimeout{"Time < Deadline?"}
    CheckTimeout -- "Yes" --> Poll
    CheckTimeout -- "No" --> RaiseTimeout[Raise TimeoutError]
```

Sources: `examples/train_together.py:36-48`

---

## 3. Job Creation Execution Flow

When executed with the `--launch` flag, `examples/train_together.py` orchestrates the end-to-end launch sequence [examples/train_together.py:51-80]():

```mermaid
title "Natural Language Space to Code Entity Space: Fine-Tuning Launch"

graph TD
    CLI["CLI Argument Parser [--launch, --data, --settings]"] --> MainFunc["main() in examples/train_together.py"]
    MainFunc --> CheckFiles["Verify train.jsonl and dev.jsonl exist"]
    CheckFiles --> InitClient["client = Together() reads TOGETHER_API_KEY"]
    InitClient --> UploadTrain["upload_ready(client, train.jsonl)"]
    InitClient --> UploadDev["upload_ready(client, dev.jsonl)"]
    UploadTrain --> CreateJob["client.fine_tuning.create(training_file=train_id, validation_file=dev_id, **settings)"]
    UploadDev --> CreateJob
    CreateJob --> PrintJobID([Print job.id & Instructions])
```

1. **Validation**: The script verifies the presence of `train.jsonl` and `dev.jsonl` inside the designated data directory (defaulting to `data/new-v1/instruction`) [examples/train_together.py:53, 67-69]().
2. **Client Initialization**: Initializes the Together SDK client (`client = Together()`), which automatically reads `TOGETHER_API_KEY` from the environment [examples/train_together.py:70-71]().
3. **File Upload**: Invokes `upload_ready` sequentially for `train.jsonl` and `dev.jsonl` [examples/train_together.py:72-73]().
4. **Job Submission**: Calls `client.fine_tuning.create` passing the resolved file IDs and unpacked `SETTINGS` dictionary [examples/train_together.py:74]().
5. **Output**: Prints the returned training job ID (`job.id`) and instructs the operator to track progress externally without polling via `--launch` [examples/train_together.py:75-76]().

Sources: `examples/train_together.py:51-80`

---

## 4. CLI Job Retrieval and Endpoint Lifecycle

Once a job has been launched via the Python script, operators use the `tg` command-line interface (installed via `uv sync --locked`) to monitor progress, retrieve output artifacts, and provision or terminate dedicated hosting endpoints [docs/TRAINING.md:50-93]().

```mermaid
title "Natural Language Space to Code Entity Space: Endpoint Lifecycle Management"

graph TD
    JobLaunched([Job Launched via Python SDK]) --> RetrieveJob["tg fine-tuning retrieve YOUR_JOB_ID"]
    RetrieveJob --> ExtractModel["Extract model_output_name from JSON metadata"]
    ExtractModel --> CreateEndpoint["tg endpoints create MODEL_OUTPUT_NAME --hardware 1x_nvidia_h100_80gb_sxm --wait"]
    CreateEndpoint --> SetEnv["Set TOGETHER_MODEL in .env"]
    SetEnv --> RunInference["uv run python examples/decide.py examples/charge-dispute.json"]
    RunInference --> TerminateEndpoint["tg endpoints stop YOUR_ENDPOINT_ID"]
```

### Key Lifecycle Operations

- **Job Retrieval**: Query the status and obtain the output model name using the `tg` CLI [docs/TRAINING.md:65-67]()
  ```bash
  uv run --env-file .env tg fine-tuning retrieve YOUR_JOB_ID --json
  ```
- **Endpoint Provisioning**: Once training completes and `model_output_name` is acquired, deploy an inference endpoint on supported hardware (e.g., `1x_nvidia_h100_80gb_sxm`) [docs/TRAINING.md:69-76]()
  ```bash
  uv run --env-file .env tg endpoints create MODEL_OUTPUT_NAME \
    --hardware 1x_nvidia_h100_80gb_sxm --display-name tev1-4B-experimental --wait
  ```
- **Environment Configuration**: Set `TOGETHER_MODEL` in the `.env` configuration file to the returned endpoint name to enable client inference testing via `examples/decide.py` [docs/TRAINING.md:78-82]().
- **Endpoint Termination**: Stop the dedicated inference hosting using its endpoint ID to halt ongoing billing [docs/TRAINING.md:89-93]()
  ```bash
  uv run --env-file .env tg endpoints stop YOUR_ENDPOINT_ID
  ```

Sources: `docs/TRAINING.md:48-93`

---

# Page: Decision Inference Client

# Decision Inference Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/decide.py](examples/decide.py)
- [examples/return-window.json](examples/return-window.json)
- [scripts/evaluate.py](scripts/evaluate.py)

</details>



## Purpose and Scope
This section details `examples/decide.py`, the standalone Python client used to execute single-turn constrained decision-making tasks against deployed Together AI endpoints. The client enforces strict structural validations on input records, builds standardized chat completion payloads with regex response constraints, and extracts option choices and log probabilities from API responses.

Sources: `[examples/decide.py:1-88]()`

---

## Client Contract and Validation (`payload`)
The core entry point for constructing requests is the `payload(record, model)` function [examples/decide.py:14-41](). It ingests a raw JSON evaluation record and validates its schema prior to transmission.

The validation sequence enforces the following invariants:
1. **Required Fields**: Checks that `state`, `question`, and `options` are present in the record [examples/decide.py:15-17]().
2. **Option Bounds**: Requires between 2 and 24 options inclusive [examples/decide.py:19-20]().
3. **Option Structure**: Ensures each option is a dictionary with non-empty `key` and `description` strings [examples/decide.py:21-28]().
4. **Label Ordering**: Verifies that option labels strictly follow a consecutive sequence from `A` through `X` (`[A-X]`) [examples/decide.py:23-24]().
5. **Unique Keys**: Ensures all option `key` attributes are unique within the record [examples/decide.py:29-30]().
6. **Question Validity**: Requires a non-empty `question` string [examples/decide.py:31-32]().

Once validated, `payload()` constructs a chat completion request body containing a strict system prompt and a JSON-serialized user message comprising the `state`, `question`, and `options` [examples/decide.py:34-41]().

Sources: `[examples/decide.py:14-42]()`

```mermaid
graph TD
    A["RawInputJSON"] --> B["payload(record, model)"]
    B --> C{{"Field Check: state, question, options"}}
    C -->|Missing| D["ValueError: Missing field"]
    C -->|Valid| E{{"Option Count: 2 to 24"}}
    E -->|Invalid| F["ValueError: Supply 2-24 options"]
    E -->|Valid| G{{"Label Sequence Check: A-X"}}
    G -->|Mismatch| H["ValueError: Use consecutive unique labels A-X"]
    G -->|Valid| I{{"Key Uniqueness & Strings"}}
    I -->|Invalid| J["ValueError"]
    I -->|Valid| K["TogetherAPIRequestBody"]

    style A fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```
Sources: `[examples/decide.py:14-42]()`

---

## Request Parameters and Response Selection (`select`)
The inference request enforces deterministic decoding and structural constraint parameters to guarantee that models output only valid option labels:
* `temperature`: Set to `0` for deterministic outputs [examples/decide.py:38]().
* `max_tokens`: Restricted to `8` tokens [examples/decide.py:38]().
* `logprobs`: Enabled (`True`) with `top_logprobs: 5` to capture token confidence metrics [examples/decide.py:38]().
* `response_format`: Constrained via a regex pattern matching the exact set of option labels present in the record (`(A|B|C|...)`) [examples/decide.py:39-40]().
* `chat_template_kwargs`: Disables model thinking tokens (`enable_thinking: False`) [examples/decide.py:41]().

The `select(response, options)` function processes the API response, extracting the predicted text content and matching it against the available options to return the selected label and semantic key [examples/decide.py:44-51]().

Sources: `[examples/decide.py:35-52]()`, `[scripts/evaluate.py:91-93]()`

```mermaid
graph TD
    A["APIResponseJSON"] --> B["select(response, options)"]
    B --> C["ExtractMessageContent"]
    C --> D{{"Match Content to Option Label"}}
    D -->|No Match| E["ValueError: Invalid answer label"]
    D -->|Match| F["ReturnLabelAndKeyMap"]

    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: `[examples/decide.py:44-52]()`

---

## Example Payloads
Decision tasks follow a consistent JSON structure separating the contextual `state`, the evaluation `question`, and the candidate `options` (which map option labels like `A`, `B`, `C` to semantic keys like `yes`, `no`, `unknown`).

### Return Window Example
The following payload evaluates whether a return falls within an allowed 30-day policy window:

```json
{
  "state": "Returns are allowed within 30 days. This purchase was 12 days ago.",
  "question": "Is this return within the allowed window?",
  "options": [
    {"label": "A", "key": "yes", "description": "Yes."},
    {"label": "B", "key": "no", "description": "No."},
    {"label": "C", "key": "unknown", "description": "Not enough information."}
  ]
}
```

Sources: `[examples/return-window.json:1-9]()`

Similar schema patterns apply to other decision categories (such as charge disputes, sentiment classification, and binary yes-no tasks), where each option maps an alphabetical label to a domain-specific resolution key.

Sources: `[examples/decide.py:14-41]()`, `[examples/return-window.json:1-9]()`

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/new-v1-4b/README.md](evaluation/new-v1-4b/README.md)
- [examples/decide.py](examples/decide.py)
- [scripts/evaluate.py](scripts/evaluate.py)

</details>



The evaluation section of the `tev1` codebase provides a robust testing and benchmarking harness to measure the performance of fine-tuned models on constrained multiple-choice decisions, policy transfer tasks, and public third-party benchmarks. This parent page outlines the evaluation harness, decision results, research papers benchmark, public third-party benchmarks, and frozen run evidence. 

For deep technical details, refer to the child pages:
- [Evaluation Harness (scripts/evaluate.py)](#4.1)
- [new-v1-4b Decision Results](#4.2)
- [Research Papers Benchmark](#4.3)
- [Public Third-Party Benchmarks](#4.4)
- [Frozen Run Evidence (runs/new-v1)](#4.5)

---

## 4.1 Evaluation Harness (`scripts/evaluate.py`)

The evaluation harness uses a provider abstraction layer to execute batch requests against deployed endpoints like Together AI. It leverages request parameters such as a temperature of `0`, restricted maximum tokens, enabled logprobs (`top_logprobs=5`), structured regex response formatting, and controlled thread pool concurrency (`1` to `16`) [scripts/evaluate.py:27-93]().

Readiness probes and assertion checks ensure that input records are well-formed and that gold labels match option mappings before submitting payloads [scripts/evaluate.py:44-52](). Results and summaries are written iteratively to disk as `results.jsonl` and aggregated into a `report.json` artifact [scripts/evaluate.py:80-98]().

For details, see [Evaluation Harness (scripts/evaluate.py)](#4.1).

```mermaid
graph TD
    A["CLIArguments"] --> B["scripts/evaluate.py:main"]
    B --> C["examples/decide.py:payload"]
    C --> D["TogetherAPIEndpoint"]
    D --> E["examples/decide.py:select"]
    E --> F["results.jsonl"]
    E --> G["report.json"]

    sub5["Code Entity Mapping"]
    style sub5 fill:none,stroke:none
```
*Sources: `scripts/evaluate.py:25-105`, `examples/decide.py:14-51`*

---

## 4.2 new-v1-4b Decision Results

The `new-v1-4b` evaluation records the main decision tasks, policy-transfer capabilities, and comparison metrics against previous model versions such as `v2.1` [evaluation/new-v1-4b/README.md:1-11](). The new model achieves gains in main decisions (88.0%) and policy transfer (100.0%) while diagnosing fixes and regressions across task slices [evaluation/new-v1-4b/README.md:7-14]().

All scored requests run under controlled protocols—utilizing regex constraints per option list, zero temperature, and specific logprob parameters—and produce verified report artifacts [evaluation/new-v1-4b/README.md:29-33]().

For details, see [new-v1-4b Decision Results](#4.2).

```mermaid
graph TD
    A["EvaluationInputRecords"] --> B["evaluation/new-v1-4b/README.md"]
    B --> C["MainDecisionsScore"]
    B --> D["PolicyTransferScore"]
    B --> E["TaskBreakdownMetrics"]

    sub6["Code Entity Mapping"]
    style sub6 fill:none,stroke:none
```
*Sources: `evaluation/new-v1-4b/README.md:1-34`*

---

## 4.3 Research Papers Benchmark

The research papers benchmark evaluates model alignment using judge-consensus metrics over a frozen dataset state [evaluation/new-v1-4b/README.md:29-33](). Scripts execute evaluation runs with adjusted parameters (such as disabling regex or logprobs to match historical baselines) and record consensus agreements against reference models [evaluation/new-v1-4b/README.md:29-33]().

While the benchmark tracks net improvements (e.g., net +6 on specific paper subsets), it measures agreement with model judges rather than absolute human ground truth [evaluation/new-v1-4b/README.md:14,33]().

For details, see [Research Papers Benchmark](#4.3).

Sources: `evaluation/new-v1-4b/README.md:10-33`

---

## 4.4 Public Third-Party Benchmarks

Public third-party benchmarks test the generalized capabilities of the model across standard classification and reasoning tasks, including `ag_news`, `banking77`, `boolq`, `mnli`, and `sst5` [evaluation/new-v1-4b/README.md:20-25](). These evaluations process input manifests using analysis scripts to compare `jev` versus `qwen` baseline outcomes [evaluation/new-v1-4b/README.md:5-10]().

Task-specific breakdowns track regressions and fixes across thousands of evaluation prompts [evaluation/new-v1-4b/README.md:12-25]().

For details, see [Public Third-Party Benchmarks](#4.4).

Sources: `evaluation/new-v1-4b/README.md:5-26`

---

## 4.5 Frozen Run Evidence (`runs/new-v1`)

Frozen run artifacts provide an immutable audit trail for model evaluations. Stored under the `runs/new-v1` directory, these assets include `run.json`, `evaluation.json`, `results.jsonl`, `comparison.json`, dataset manifests, validation logs, and reproduction scripts [evaluation/new-v1-4b/README.md:12-33]().

This immutability policy guarantees that input hashes, gold labels, option mappings, and output scores can be independently verified without modification [evaluation/new-v1-4b/README.md:12]().

For details, see [Frozen Run Evidence (runs/new-v1)](#4.5).

```mermaid
graph TD
    A["FrozenRunDirectory"] --> B["run.json"]
    A --> C["evaluation.json"]
    A --> D["results.jsonl"]
    A --> E["comparison.json"]
    A --> F["reproduction.json"]

    sub7["Code Entity Mapping"]
    style sub7 fill:none,stroke:none
```
*Sources: `evaluation/new-v1-4b/README.md:12-34`, `scripts/evaluate.py:80-98`*

---

# Page: Evaluation Harness (scripts/evaluate.py)

# Evaluation Harness (scripts/evaluate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/new-v1-4b/readiness.json](evaluation/new-v1-4b/readiness.json)
- [evaluation/new-v1-4b/run.py](evaluation/new-v1-4b/run.py)
- [examples/decide.py](examples/decide.py)
- [scripts/evaluate.py](scripts/evaluate.py)

</details>



## Purpose and Scope

The evaluation harness (`scripts/evaluate.py`) provides a command-line interface to evaluate deployed Large Language Model endpoints (specifically on Together AI) against standardized multi-choice evaluation record files [scripts/evaluate.py:1-33](). It handles model request generation, option validation, concurrent execution limits, streaming artifact writing, and final summary report generation [scripts/evaluate.py:34-102](). 

Sources: [scripts/evaluate.py:1-105](), [examples/decide.py:1-88]()

---

## Provider Abstraction & Request Parameterization

The harness delegates prompt assembly and response parsing to the decision client library (`examples/decide.py`) [scripts/evaluate.py:14-15](). Before executing evaluation runs, `scripts/evaluate.py` validates that all records have unique IDs and that their gold labels align with option keys [scripts/evaluate.py:46-52]().

Requests sent to the Together AI chat completions endpoint are strictly parameterized to ensure deterministic evaluation:
- **Temperature**: Set to `0` for greedy, deterministic decoding [examples/decide.py:38]().
- **Max Tokens**: Capped at `8` tokens since responses are strictly single-character option labels [examples/decide.py:38]().
- **Logprobs**: Enabled (`logprobs: True`, `top_logprobs: 5`) to capture token-level probabilities [examples/decide.py:38]().
- **Response Format**: Constrained using regex matching patterns corresponding to valid option labels (`A` through `X`) [examples/decide.py:39-40]().
- **System Prompt**: Enforces single option selection and restricts model behavior to data processing without meta-instructions [examples/decide.py:9-11]().

```mermaid
graph TD
    EvalRecord["Dataset Record JSONL"] --> Validate["Record Validation\n[scripts/evaluate.py:46-52]"]
    Validate --> BuildPayload["Payload Generation\n[examples/decide.py:payload]"]
    BuildPayload --> APIRequest["POST /v1/chat/completions\n[scripts/evaluate.py:63-66]"]
    APIRequest --> ParseResponse["Select Option\n[examples/decide.py:select]"]
    ParseResponse --> ResultRecord["Result Object\n[scripts/evaluate.py:57-72]"]

    subgraph "Code Entities"
        Validate
        BuildPayload
        APIRequest
        ParseResponse
        ResultRecord
    end
```

Sources: [scripts/evaluate.py:46-72](), [examples/decide.py:9-41]()

---

## Concurrency, Execution Engine, and Threading

`scripts/evaluate.py` utilizes `ThreadPoolExecutor` to dispatch requests concurrently across workers [scripts/evaluate.py:3-81](). 

- **Concurrency Bounds**: Argument parsing enforces a strict concurrency range of `1` to `16` workers, preventing the runner from acting as an uncontrolled load test [scripts/evaluate.py:34-35]().
- **Request Execution**: The inner worker function `one(row)` handles individual payload construction, performance timing via `time.perf_counter()`, HTTP requests using `urllib.request`, and exception catching for HTTP errors and standard exceptions [scripts/evaluate.py:56-78]().
- **Streaming Results**: As each thread completes an evaluation task, the result dictionary is appended to an in-memory list and flushed immediately line-by-line into `results.jsonl` [scripts/evaluate.py:80-86]().

```mermaid
graph TD
    CLIArgs["CLI Arguments\n[scripts/evaluate.py:26-33]"] --> PoolInit["ThreadPoolExecutor\n[scripts/evaluate.py:81]"]
    PoolInit --> WorkerMap["pool.map(one, rows)\n[scripts/evaluate.py:83]"]
    WorkerMap --> WorkerFn["one(row)\n[scripts/evaluate.py:56]"]
    WorkerFn --> URLLibReq["urllib.request.urlopen\n[scripts/evaluate.py:66]"]
    URLLibReq --> WriteResult["Flush results.jsonl\n[scripts/evaluate.py:85-86]"]

    subgraph "Execution Pipeline"
        CLIArgs
        PoolInit
        WorkerMap
        WorkerFn
        URLLibReq
        WriteResult
    end
```

Sources: [scripts/evaluate.py:26-86]()

---

## Readiness Probing & Endpoint Validation

Before executing bulk evaluations, custom runners (such as `evaluation/new-v1-4b/run.py`) perform health and readiness checks against the Together endpoint [evaluation/new-v1-4b/run.py:11-22](). 

- **Probe Execution**: The readiness check reads a sample record from `data/v1/records/dev.jsonl` and polls the `/v1/chat/completions` endpoint up to 3 times with a 30-second delay between attempts [evaluation/new-v1-4b/run.py:13-22]().
- **Artifact Recording**: Upon receiving a `200 OK` response, the endpoint readiness status, token usage statistics, and resolved model identifier are persisted to `readiness.json` [evaluation/new-v1-4b/readiness.json:1-1], [evaluation/new-v1-4b/run.py:18]().

Sources: [evaluation/new-v1-4b/run.py:11-22](), [evaluation/new-v1-4b/readiness.json:1-1]()

---

## Output Formats & Results Artifacts

Upon completion of the evaluation sweep, `scripts/evaluate.py` computes aggregate metrics using `summarize(rows)` and writes out structured artifacts [scripts/evaluate.py:18-23, 87-99]().

- **`results.jsonl`**: Contains one JSON object per input record, tracking fields such as `id`, `source`, `group_id`, `expected`, `expected_key`, `predicted_key`, `valid`, `correct`, `status`, `logprobs`, and `latency_ms` [scripts/evaluate.py:57-77, 82-86]().
- **`report.json`**: Summarizes the run metadata, cryptographic hashes (`records_sha256`), decoding configurations, overall request counts, accuracy metrics, HTTP error counts, and breakdown metrics grouped `by_source` [scripts/evaluate.py:87-97]().
- **Exit Status**: If any HTTP errors occur or valid responses do not match total requests, the script exits with status code `1` [scripts/evaluate.py:100-101]().

Sources: [scripts/evaluate.py:18-23, 57-101]()

---

# Page: new-v1-4b Decision Results

# new-v1-4b Decision Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/new-v1-4b/README.md](evaluation/new-v1-4b/README.md)
- [evaluation/new-v1-4b/report.json](evaluation/new-v1-4b/report.json)
- [evaluation/new-v1-4b/results.jsonl](evaluation/new-v1-4b/results.jsonl)

</details>



## Purpose and Scope
This page documents the evaluation results, metric breakdowns, and policy-transfer scores for the fine-tuned `hassan/Qwen3.5-4B-v1-new-69617472-bdc3c2fc` model [evaluation/new-v1-4b/README.md:1-3](). It contrasts performance figures against the historical `v2.1` baseline across main decision tasks, policy transfer sets, and research paper benchmarks, detailing regression analysis, evaluation protocols, and output artifacts (`report.json` and `results.jsonl`) [evaluation/new-v1-4b/README.md:1-33]().

---

## 1. Performance Summary & v2.1 Comparison
The `new-v1-4b` evaluation run assesses 1,300 development decisions and 300 policy transfer instances [evaluation/new-v1-4b/README.md:5-11](). All requests completed successfully with valid model identities and no quality retries required [evaluation/new-v1-4b/README.md:12]().

| Benchmark Suite | 4B v2.1 Baseline | New 4B v1 (`new-v1-4b`) | Delta / Improvement |
|-----------------|------------------|------------------------|---------------------|
| **Main decisions** | 852/1000 (85.2%) | 880/1000 (88.0%) | +28 (+2.8%) [evaluation/new-v1-4b/README.md:5-7]() |
| **Policy transfer** | 264/300 (88.0%) | 300/300 (100.0%) | +36 (+12.0%) [evaluation/new-v1-4b/README.md:5-8]() |
| **All decisions** | 1116/1300 (85.8%) | 1180/1300 (90.8%) | +64 (+5.0%) [evaluation/new-v1-4b/README.md:5-9]() |
| **Research papers** | 767/891 (86.1%) | 773/891 (86.8%) | +6 (+0.7%) [evaluation/new-v1-4b/README.md:5-10]() |

Sources: [evaluation/new-v1-4b/README.md:1-11](), [evaluation/new-v1-4b/report.json:1-116]()

---

## 2. Main Test Task Breakdown & Paired Regression Analysis
The main decision suite spans six distinct evaluation domains (`ag_news`, `banking77`, `boolq`, `mnli`, `policy`, and `sst5`) [evaluation/new-v1-4b/README.md:16-26](). 

### Task-Level Accuracy Matrix
* **ag_news**: 87/100 (87.0%) [evaluation/new-v1-4b/README.md:20]()
* **banking77**: 181/200 (90.5%) [evaluation/new-v1-4b/README.md:21]()
* **boolq**: 181/200 (90.5%) [evaluation/new-v1-4b/README.md:22]()
* **mnli**: 229/250 (91.6%) [evaluation/new-v1-4b/README.md:23]()
* **policy**: 150/150 (100.0%) [evaluation/new-v1-4b/README.md:24]()
* **sst5**: 52/100 (52.0%) [evaluation/new-v1-4b/README.md:25]()

### Paired Delta Statistics
Comparing individual item predictions against the `v2.1` baseline reveals:
* **Main Test**: 45 previous misses fixed, 17 regressions (net gain of 28 correct predictions) [evaluation/new-v1-4b/README.md:14]().
* **Policy Transfer**: 36 items fixed, 0 regressions [evaluation/new-v1-4b/README.md:14](). The missing-information subset improved from 78/100 to a flawless 100/100 [evaluation/new-v1-4b/README.md:14]().
* **Research Papers**: 34 fixed, 28 regressed (net +6). This minor gain indicates that judge-consensus agreement remains largely comparable to v2.1 [evaluation/new-v1-4b/README.md:14]().

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
      A["scripts/evaluate.py"] --> B["evaluation/new-v1-4b/results.jsonl"]
      B --> C["evaluation/new-v1-4b/report.json"]
    end
    subgraph "Model & Data"
      D["hassan/Qwen3.5-4B-v1-new-69617472-bdc3c2fc"] --> A
      E["Dataset Hashes (0b94c253... / b5454f24...)"] --> A
    end
    C --> F["Task Metrics (ag_news, banking77, boolq, mnli, policy, sst5)"]
    C --> G["Paired Deltas (Fixed: 45, Regressed: 17)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```

Sources: [evaluation/new-v1-4b/README.md:16-33](), [evaluation/new-v1-4b/report.json:72-116]()

---

## 3. Evaluation Protocol & Inference Configuration
To maintain strict parity with historical baselines, the evaluation execution script enforces specific parameters [evaluation/new-v1-4b/README.md:27-30]():

* **Temperature**: `0` (deterministic decoding) [evaluation/new-v1-4b/README.md:29]()
* **Max Tokens**: `8` [evaluation/new-v1-4b/README.md:29]()
* **Thinking Mode**: Disabled (`thinking off`) [evaluation/new-v1-4b/README.md:29]()
* **Logprobs**: `5` top logprobs requested [evaluation/new-v1-4b/README.md:29]()
* **Validation Strategy**: Strict regular expression matching per option list [evaluation/new-v1-4b/README.md:29]()
* **Concurrency**: 8 concurrent requests for decisions; 15 for research papers [evaluation/new-v1-4b/README.md:29]()
* **Ground Truth Handling**: Gold labels are withheld from the endpoint payload entirely [evaluation/new-v1-4b/README.md:29]()

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL1["Prompt & Question Text"] --> Client["scripts/evaluate.py"]
      NL2["Option Choices (A, B, C, D)"] --> Client
    end
    subgraph "Code Entity Space"
      Client --> Req["OpenAI Compatible API Payload"]
      Req --> Endp["Together AI Model Endpoint"]
      Endp --> Res["Evaluation Record JSONL"]
      Res --> Parser["Report Aggregator (report.json)"]
    end

    style Client fill:none,stroke:#000,stroke-width:2px
    style Parser fill:none,stroke:#000,stroke-width:2px
```

Sources: [evaluation/new-v1-4b/README.md:27-33](), [evaluation/new-v1-4b/results.jsonl:1-5]()

---

## 4. Artifact Structure and Logging Schema
Results are persisted as structured JSON artifacts. Each record in `results.jsonl` tracks prompt tokens, completion details, logprobs, latency, and correctness flags [evaluation/new-v1-4b/results.jsonl:1-5]().

### Sample Log Record Schema (`results.jsonl`)
```json
{
  "split": "policy_transfer",
  "id": "policy:policy_transfer:83:positive",
  "source": "policy",
  "group_id": "policy:37176e1de67412cbe7d1407b653ca3b847ad93bbe2727205f31cc2e4308f868c",
  "gold": "B",
  "gold_key": "eligible",
  "valid": true,
  "correct": true,
  "status": 200,
  "output": "B",
  "usage": {
    "prompt_tokens": 240,
    "total_tokens": 242,
    "completion_tokens": 2,
    "reasoning_tokens": 0
  },
  "logprobs": {
    "content": [
      {
        "token": "B",
        "bytes": [66],
        "logprob": -0.00015877417172305286,
        "top_logprobs": [...]
      }
    ]
  },
  "resolved_model": "hassan/Qwen3.5-4B-v1-new-69617472-bdc3c2fc",
  "finish_reason": "stop",
  "predicted": "B",
  "predicted_key": "eligible",
  "latency_ms": 1335.33
}
```

Sources: [evaluation/new-v1-4b/report.json:1-116](), [evaluation/new-v1-4b/results.jsonl:1-5]()

---

# Page: Research Papers Benchmark

# Research Papers Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/papers-new-v1-4b/README.md](evaluation/papers-new-v1-4b/README.md)
- [evaluation/papers-new-v1-4b/report.json](evaluation/papers-new-v1-4b/report.json)
- [evaluation/papers-new-v1-4b/results.jsonl](evaluation/papers-new-v1-4b/results.jsonl)
- [evaluation/papers-new-v1-4b/run.py](evaluation/papers-new-v1-4b/run.py)

</details>



The Research Papers Benchmark (`papers-new-v1-4b`) evaluates the fine-tuned `hassan/Qwen3.5-4B-v1-new-69617472-bdc3c2fc` model against 891 curated research paper classification states [evaluation/papers-new-v1-4b/run.py:4](). It utilizes judge-consensus labels as evaluation targets to measure decision consistency, regression rates against prior versions, and policy-transfer performance across distinct research sub-topics.

Sources: [evaluation/papers-new-v1-4b/run.py:1-4]()

---

## Benchmark Execution Harness (`run.py`)

The evaluation pipeline is orchestrated via `evaluation/papers-new-v1-4b/run.py`. It operates asynchronously using `httpx.AsyncClient` [evaluation/papers-new-v1-4b/run.py:3,8]() and queries the Together AI completions API [evaluation/papers-new-v1-4b/run.py:17]().

### Key Functions and Control Flow

1. **Initialization (`main` function)**: Loads `config.json` and `comparison.json` from the reference experiment path (`BASE`) [evaluation/papers-new-v1-4b/run.py:6](). It instantiates an `asyncio.Semaphore(15)` to cap concurrency at 15 parallel requests [evaluation/papers-new-v1-4b/run.py:6]().
2. **Request Dispatch (`one` inner coroutine)**: Constructs the payload for each benchmark item [evaluation/papers-new-v1-4b/run.py:10-14]():
   * `model`: `hassan/Qwen3.5-4B-v1-new-69617472-bdc3c2fc` [evaluation/papers-new-v1-4b/run.py:4]().
   * `temperature`: `0` [evaluation/papers-new-v1-4b/run.py:14]().
   * `max_tokens`: `8` [evaluation/papers-new-v1-4b/run.py:14]().
   * `chat_template_kwargs`: `{'enable_thinking': False}` [evaluation/papers-new-v1-4b/run.py:14]().
   * `messages`: System instruction from `config['system']` and paper state from `r['state']` [evaluation/papers-new-v1-4b/run.py:14]().
3. **Error Circuit Breaker**: Aborts execution if 3 or more non-200 HTTP statuses are encountered: `sum(r['status'] != 200 for r in results) >= 3` [evaluation/papers-new-v1-4b/run.py:12]().
4. **Parsing & Validation**: Maps model completion text back to option keys via `config['options']` [evaluation/papers-new-v1-4b/run.py:19](). Determines validity based on whether the key exists and `finish_reason == 'stop'` [evaluation/papers-new-v1-4b/run.py:20]().

```mermaid
graph TD
    A["config.json"] -->| "Parsed by" | B["main() in run.py"]
    C["comparison.json"] -->| "Provides References" | B
    B -->| "Spawns Concurrency (sem=15)" | D["one(r) Coroutine"]
    D -->| "POST /v1/chat/completions" | E["Together_AI_API"]
    E -->| "JSON Response" | F["Response Parser"]
    F -->| "Append Line" | G["results.jsonl"]
    F -->| "Aggregate Metrics" | H["report.json"]

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
    style H fill:#none,stroke:#000,stroke-width:1px
```

Sources: [evaluation/papers-new-v1-4b/run.py:1-30]()

---

## Result Artifacts and Data Schemas

The evaluation generates two primary artifacts in `evaluation/papers-new-v1-4b/`:

### 1. `results.jsonl`
Each line captures execution telemetry and validation results for an individual paper state [evaluation/papers-new-v1-4b/results.jsonl:1-21]():
* `id`: Arxiv identifier (e.g., `arxiv-2512.16793`) [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `status`: HTTP status code [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `valid`: Boolean indicating whether completion parsed to a valid option key [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `correct`: Boolean indicating whether predicted category matches consensus gold label [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `answer`: Raw string content returned by the model [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `predicted`: Mapped option key [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `usage`: Token consumption counters (`prompt_tokens`, `total_tokens`, `completion_tokens`, `reasoning_tokens`) [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `elapsed_ms`: Request execution duration in milliseconds [evaluation/papers-new-v1-4b/results.jsonl:1]().
* `gold`: Consensus reference label [evaluation/papers-new-v1-4b/results.jsonl:1]().

### 2. `report.json`
Aggregates performance statistics, cryptographic hashes of the configuration/references, comparator scores, and per-topic breakdowns [evaluation/papers-new-v1-4b/report.json:1-144]().

```mermaid
graph TD
    sub5["evaluation/papers-new-v1-4b/run.py"] -->| "Writes line-by-line" | sub6["evaluation/papers-new-v1-4b/results.jsonl"]
    sub5 -->| "Computes summary stats" | sub7["evaluation/papers-new-v1-4b/report.json"]
    sub7 -->| "Contains" | sub8["comparators"]
    sub7 -->| "Contains" | sub9["paired_vs_v21"]
    sub7 -->| "Contains" | sub10["by_topic"]

    style sub5 fill:#none,stroke:#000,stroke-width:1px
    style sub6 fill:#none,stroke:#000,stroke-width:1px
    style sub7 fill:#none,stroke:#000,stroke-width:1px
    style sub8 fill:#none,stroke:#000,stroke-width:1px
    style sub9 fill:#none,stroke:#000,stroke-width:1px
    style sub10 fill:#none,stroke:#000,stroke-width:1px
```

Sources: [evaluation/papers-new-v1-4b/report.json:1-144](), [evaluation/papers-new-v1-4b/results.jsonl:1-21]()

---

## Comparative Performance & Topic Breakdown

The evaluation measures performance across 891 paper evaluation states [evaluation/papers-new-v1-4b/README.md:1-3]().

### Aggregate Scores
* **Total Evaluated (`n`)**: 891 [evaluation/papers-new-v1-4b/report.json:3]()
* **Correct Predictions**: 773 (86.8%) [evaluation/papers-new-v1-4b/README.md:1-3]()
* **Errors**: 0 [evaluation/papers-new-v1-4b/report.json:6]()
* **Paired Delta vs v2.1**: 34 fixed, 28 regressed [evaluation/papers-new-v1-4b/README.md:1-3]()
* **Latency**: Median 864.2 ms, P95 940.4 ms [evaluation/papers-new-v1-4b/report.json:7-8]()

### Comparators Baseline
* `jevPrimary`: 813 / 891 [evaluation/papers-new-v1-4b/report.json:16]()
* `qwenPrimary`: 767 / 891 [evaluation/papers-new-v1-4b/report.json:13]()
* `qwen4bPrimary`: 730 / 891 [evaluation/papers-new-v1-4b/report.json:14]()
* `qwen2bv21Primary`: 701 / 891 [evaluation/papers-new-v1-4b/report.json:15]()

Sources: [evaluation/papers-new-v1-4b/README.md:1-5](), [evaluation/papers-new-v1-4b/report.json:1-144]()

---

# Page: Public Third-Party Benchmarks

# Public Third-Party Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/public-third-party/README.md](evaluation/public-third-party/README.md)
- [evaluation/public-third-party/analyze.py](evaluation/public-third-party/analyze.py)
- [evaluation/public-third-party/core_emails.csv](evaluation/public-third-party/core_emails.csv)
- [evaluation/public-third-party/inputs.json](evaluation/public-third-party/inputs.json)
- [evaluation/public-third-party/jev.jsonl](evaluation/public-third-party/jev.jsonl)
- [evaluation/public-third-party/manifest.json](evaluation/public-third-party/manifest.json)
- [evaluation/public-third-party/qwen.jsonl](evaluation/public-third-party/qwen.jsonl)
- [evaluation/public-third-party/report.json](evaluation/public-third-party/report.json)
- [evaluation/public-third-party/run.py](evaluation/public-third-party/run.py)

</details>



## Purpose and Scope

This page details the implementation, data flow, execution harness, and analysis pipeline for evaluating fine-tuned decision models against public third-party benchmarks (`phishing`, `tool_risk`, and `ticket_routing` suites). Specifically, it covers the paired rerun comparing `hassan/Qwen3.5-4B-v1-new-69617472-bdc3c2fc` (hosted on Together AI) against `typesafe/jev-1.13-20260917` (via OpenRouter Decisions API). The evaluation assesses constrained decision-making performance, accuracy, calibration alternatives, token usage, cost, and statistical significance via McNemar paired tests and Wilson confidence intervals [evaluation/public-third-party/README.md:1-35]().

---

## 1. Input Datasets and Manifest Integrity

The evaluation inputs are frozen within `evaluation/public-third-party/inputs.json` and governed by cryptographic hashes stored in `evaluation/public-third-party/manifest.json`. The analysis script (`analyze.py`) and execution script (`run.py`) enforce strict SHA-256 validation against `manifest.json` before executing requests or computing metrics [evaluation/public-third-party/analyze.py:4-5](), [evaluation/public-third-party/run.py:8]().

### Manifest Structure
`manifest.json` tracks source commit hashes, method descriptions, CSV checksums, and overlap caveats:
- `phishing_csv_sha256`: Checksum for the raw PhishNChips CSV source [evaluation/public-third-party/manifest.json:2]()
- `inputs_sha256`: Cryptographic hash of `inputs.json` [evaluation/public-third-party/manifest.json:3]()
- `sources`: Git commit references for `jev-phishing-bench`, `jev-benchmark`, and `jev-measured` [evaluation/public-third-party/manifest.json:4-8]()
- `method`: Defines constraints (primary decision only, exact source states, no tuning or few-shot examples) [evaluation/public-third-party/manifest.json:9]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PhishNChips Emails"] --> B["Tool Risk Scenarios"]
        B --> C["Ticket Routing Queries"]
    end
    subgraph "Code Entity Space"
        D["evaluation/public-third-party/inputs.json"] --> E["evaluation/public-third-party/manifest.json"]
        E --> F["hashlib.sha256 Check in analyze.py"]
    end
    A --> D
    B --> D
    C --> D
    D --> F
    E --> F

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Bridging benchmark dataset inputs to cryptographic validation routines in code.*

**Sources:** [evaluation/public-third-party/manifest.json:1-12](), [evaluation/public-third-party/analyze.py:1-5]()

---

## 2. Asynchronous Execution Engine (`run.py`)

Evaluation requests are dispatched asynchronously using `evaluation/public-third-party/run.py`. The runner supports two target models defined in the `MODELS` dictionary: `qwen` (via Together AI chat completions API) and `jev` (via OpenRouter Decisions API) [evaluation/public-third-party/run.py:7]().

### Request Dispatch and Payload Generation
- **Qwen**: Uses the decision payload contract defined in `examples.decide.payload` [evaluation/public-third-party/run.py:6](), requesting logprobs (`logprobs: 5`), zero temperature, and extracting option keys via regular expression matching against the native letter wrapper (`A`, `B`, `C`, etc.) [evaluation/public-third-party/README.md:21-23](), [evaluation/public-third-party/run.py:24-31]().
- **Jev**: Uses OpenRouter's native Decisions API structure, mapping choices and criteria directly into the `questions` payload field [evaluation/public-third-party/run.py:25]().

```mermaid
graph TD
    subgraph "Execution Space"
        R["evaluation/public-third-party/run.py"] --> Q["async def run(name)"]
        Q --> W["worker() Concurrency Loop"]
        W --> HTTP["httpx.AsyncClient.post()"]
    end
    subgraph "Model Endpoints"
        HTTP -->|Together AI API| QW["hassan/Qwen3.5-4B-v1-new"]
        HTTP -->|OpenRouter Decisions API| JV["typesafe/jev-1.13"]
    end
    subgraph "Output Artifacts"
        QW --> QFILE["evaluation/public-third-party/qwen.jsonl"]
        JV --> JFILE["evaluation/public-third-party/jev.jsonl"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Execution architecture linking asynchronous worker loops to remote inference providers and JSONL outputs.*

The runner resumes from prior state by inspecting existing `.jsonl` output files unless `--retry-failed` is provided, and supports dry-runs or single-item validation via `--probe` [evaluation/public-third-party/run.py:12-14]().

**Sources:** [evaluation/public-third-party/run.py:1-40]()

---

## 3. Analysis Harness and Metrics Calculation (`analyze.py`)

The script `evaluation/public-third-party/analyze.py` parses `inputs.json`, `manifest.json`, `qwen.jsonl`, and `jev.jsonl` to generate aggregated statistics, macro F1 scores, Wilson 95% confidence intervals, and paired McNemar exact test probabilities [evaluation/public-third-party/analyze.py:1-29]().

### Key Analytical Functions
- `wilson(k, n)`: Computes the Wilson score interval for binomial proportions using $z = 1.95996398454$ [evaluation/public-third-party/analyze.py:12-13]().
- `metrics(rs)`: Evaluates model result records (`rs`), computing accuracy, macro F1 over multi-class option spaces, median latency (`elapsed_ms`), and reported API costs [evaluation/public-third-party/analyze.py:14-18]().
- **Suite-Specific Metrics**: For the `phishing` suite, the analyzer computes phishing recall and false positive rates [evaluation/public-third-party/analyze.py:24-26](). For `tool_risk`, performance is broken down by difficulty categories (`clear`, `ambiguous`, `adversarial`) [evaluation/public-third-party/analyze.py:27]().
- **Paired McNemar Test**: Computes disagreement counts (`qwen_only_correct`, `jev_only_correct`) and exact binomial probabilities for model comparisons [evaluation/public-third-party/analyze.py:22-23]().

The final metrics are written to `evaluation/public-third-party/report.json` and rendered as Markdown in `evaluation/public-third-party/README.md` [evaluation/public-third-party/analyze.py:29](), [evaluation/public-third-party/analyze.py:39]().

**Sources:** [evaluation/public-third-party/analyze.py:1-40]()

---

## 4. Comparative Benchmarking Results

The paired evaluation executes across three test suites comprising 2,087 successfully completed instances for Qwen and 2,088 attempts (with 1 HTTP 520 retry) for Jev [evaluation/public-third-party/README.md:5-11]().

| Benchmark | N | New Qwen 4B | Jev | Difference |
|---|---:|---:|---:|---:|
| phishing | 2000 | 1013/2000 (50.6%) | 1259/2000 (62.9%) | -12.3 pp |
| tool_risk | 60 | 56/60 (93.3%) | 56/60 (93.3%) | +0.0 pp |
| ticket_routing | 27 | 26/27 (96.3%) | 27/27 (100.0%) | -3.7 pp |

### Key Findings
- **Phishing Suite**: Jev achieved 62.9% accuracy compared to Qwen's 50.6%. Phishing recall was significantly higher for Jev (42.7% vs 1.3%), accompanied by a higher false positive rate (16.8% vs 0.0%) [evaluation/public-third-party/README.md:33]().
- **Tool Risk & Ticket Routing**: Both models performed near ceiling on structured risk and routing benchmarks, with no statistically significant difference under McNemar test ($p = 1.0$) [evaluation/public-third-party/report.json:92]().
- **Cost and Latency**: Total Jev reported API cost across the run was `$0.047469` [evaluation/public-third-party/README.md:35](). Latency comparisons reflect differing provider infrastructure and concurrency constraints (Qwen: 15 concurrency; Jev: 10 concurrency) [evaluation/public-third-party/README.md:23,31]().

**Sources:** [evaluation/public-third-party/README.md:1-35](), [evaluation/public-third-party/report.json:1-223]()

---

# Page: Frozen Run Evidence (runs/new-v1)

# Frozen Run Evidence (runs/new-v1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [test_workflow.py](test_workflow.py)

</details>



The `runs/new-v1` directory serves as the immutable evidence store for the primary experimental evaluation of `tev1-4B-experimental`. It houses the complete artifact bundle—hyperparameter configurations, evaluation summaries, row-level prediction logs, baseline comparisons, dataset manifests, and reproduction records—that substantiate the published performance metrics of the Qwen3.5-4B fine-tuned decision model.

This page details the structural schema of each artifact within `runs/new-v1`, the data flow validating these artifacts, and the strict immutability policy governing the evaluation store.

---

## Artifact Schema and Structure

The frozen run evidence directory contains a standardized set of JSON, JSONL, and manifest files. These files are programmatically verified by offline test suites to ensure strict alignment between aggregate reports and individual sample predictions [test_workflow.py:62-74]().

```
runs/new-v1/
├── run.json
├── evaluation.json
├── results.jsonl
├── comparison.json
├── dataset-manifest/
│   └── manifest.json
├── validation/
│   └── report.json
└── reproduction.json
```

### Aggregate and Run Metadata (`run.json` & `evaluation.json`)
* **`run.json`**: Captures the exact job parameters, model source (`Qwen/Qwen3.5-4B`), LoRA rank settings (`lora_r`), and training execution metadata submitted to the Together AI API.
* **`evaluation.json`**: Contains aggregate statistics for evaluation splits, specifically `test` and `policy_transfer` [test_workflow.py:67-70](). It records total sample counts (`n`) and correct prediction counts (`correct`) per split.

### Row-Level Prediction Logs (`results.jsonl`)
The `results.jsonl` file records individual inference outputs across test partitions [test_workflow.py:65](). Each line is a JSON object containing:
* `split`: The evaluation partition (e.g., `test`, `policy_transfer`) [test_workflow.py:67]()
* `id`: Unique identifier for the decision prompt [test_workflow.py:66]()
* `output`: The raw string generated by the model [test_workflow.py:72]()
* `gold`: The expected ground-truth option letter [test_workflow.py:72]()
* `correct`: Boolean flag indicating whether `output.strip() == gold` [test_workflow.py:72]()
* `status`: HTTP status code from the inference client (expected `200`) [test_workflow.py:73]()

Sources: `[test_workflow.py:62-74]()`, `[CONTRIBUTING.md:1-16]()`

---

## Verification and Validation Data Flow

The integrity of `runs/new-v1` is continuously checked by validation routines that cross-reference summary reports against line-level predictions. For example, `WorkflowTests.test_saved_results_match_report` asserts that line counts match split sizes, aggregate correctness matches individual sums, and string matching strictly adheres to option boundaries [test_workflow.py:62-74]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Frozen Run Storage"] --> B["Aggregate Evaluation Report"]
        A --> C["Row-Level Result Stream"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["test_workflow.py:WorkflowTests.test_saved_results_match_report"] --> E["evaluation.json"]
        D --> F["results.jsonl"]
        E --> G["Verify Split Totals"]
        F --> H["Verify row['correct'] == (row['output'].strip() == row['gold'])"]
    end

    A --> D
```
*Figure 1: Verification pipeline bridging natural language run evidence to validation code entities.*

Sources: `[test_workflow.py:62-74]()`

---

## Comparative Analysis & Reproduction Artifacts

To maintain rigorous scientific provenance alongside the core evaluation outputs, `runs/new-v1` bundles comparative snapshots and environmental fingerprinting.

### Comparison and Manifests (`comparison.json` & `dataset-manifest`)
* **`comparison.json`**: Stores relative performance deltas between `new-v1` and preceding baselines (such as intermediate `v2` and `v2.1` checkpoints), ensuring regression tracking across iteration cycles.
* **`dataset-manifest/` & `validation/`**: Preserves the exact dataset snapshot descriptor (`manifest.json`) and validation validation reports associated with the training and evaluation splits used to produce the run.

### Reproduction Metadata (`reproduction.json`)
The `reproduction.json` artifact logs the exact software versions, hardware configurations, command-line arguments, and random seed states necessary to reproduce the evaluation run from scratch.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        R1["Reproduction Configuration"] --> R2["Dataset Manifest Records"]
        R1 --> R3["Baseline Comparison Data"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        M1["reproduction.json"] --> M2["dataset-manifest/manifest.json"]
        M1 --> M3["comparison.json"]
        M2 --> M4["validate_dataset.py"]
    end
```
*Figure 2: Mapping reproduction and comparison artifacts to their underlying repository implementations.*

Sources: `[CONTRIBUTING.md:7-11]()`, `[test_workflow.py:62-74]()`

---

## Immutability Policy

The repository enforces a strict immutability policy regarding frozen run evidence:

1. **No Overwriting**: Files within `runs/new-v1` are treated as read-only historical records. Under no circumstances should build scripts or training jobs overwrite existing artifacts in `runs/new-v1` [CONTRIBUTING.md:10-11]().
2. **Fresh Output Directories**: Any new experiments, prompt modifications, or hyperparameter tunings must write their outputs to fresh, isolated directories rather than mutating established benchmark runs [CONTRIBUTING.md:10-11]().
3. **Holdout Protection**: Once test errors inform training changes or model updates, a new final holdout must be reserved to prevent data contamination [CONTRIBUTING.md:15-16]().

Sources: `[CONTRIBUTING.md:1-16]()`

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [test_workflow.py](test_workflow.py)

</details>



This page provides an overview of the offline test suites and GitHub Actions CI gating used in `tev1-4B-experimental`. The codebase relies on automated regression checks that validate workflow behaviors, dataset building order, SDK recipe serialization, and evaluation metrics without requiring paid external API calls.

Sources: [.github/workflows/checks.yml:1-18](), [test_workflow.py:1-116]()

## Workflow Regression Tests

Workflow regression tests are implemented in `test_workflow.py` and cover offline checks for previewing models without the SDK, validating file upload ingestion loops, verifying completion-only LoRA recipe serialization via the Together SDK, and matching evaluation reports against saved `results.jsonl` artifacts.

For details, see [Workflow Regression Tests](#5.1).

Title: Workflow Test Classes and Functions

```mermaid
graph TD
    WorkflowTests[""WorkflowTests""] --> previewFunc[""test_preview_does_not_require_sdk_or_credentials""]
    WorkflowTests --> uploadFunc[""test_upload_waits_for_ingestion_and_rejects_failed_files""]
    WorkflowTests --> sdkFunc[""test_sdk_serializes_completion_only_lora_recipe""]
    WorkflowTests --> savedFunc[""test_saved_results_match_report""]
    BlogWorkflowTests[""BlogWorkflowTests""] --> wrapperFunc[""test_wrapper_orders_builders_and_stops_on_failure""]
    BlogWorkflowTests --> preserveFunc[""test_wrapper_preserves_existing_data_before_any_build""]
    BlogWorkflowTests --> aliasFunc[""test_blog_model_alias_and_example_contracts""]
```
Sources: [test_workflow.py:17-113]()

## Dataset Tests

Dataset tests verify builder and validator invariants, ensuring that source datasets are correctly formatted, options are permuted properly, and data partitions do not suffer from leakage across splits.

For details, see [Dataset Tests](#5.2).

Sources: [test_workflow.py:76-113]()

## CI Pipeline

The CI pipeline is defined in `.github/workflows/checks.yml` and triggers on every push and pull request. It boots a Python 3.12 environment, installs dependencies using `uv sync --locked`, and executes the offline `unittest` suite.

For details, see [CI Pipeline](#5.3).

Title: CI Workflow Execution Pipeline

```mermaid
graph TD
    checksYml["".github/workflows/checks.yml""] --> pushPr[""push, pull_request""]
    pushPr --> testJob[""job: test""]
    testJob --> setupPython[""actions/setup-python@v5""]
    setupPython --> installLocked[""uv sync --locked""]
    installLocked --> unitTests[""uv run python -m unittest -v""]
```
Sources: [.github/workflows/checks.yml:1-18]()

---

# Page: Workflow Regression Tests

# Workflow Regression Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_workflow.py](test_workflow.py)

</details>



## Purpose and Scope

The test suite implemented in `test_workflow.py` provides offline regression testing for the end-to-end development, data ingestion, recipe serialization, build orchestration, and evaluation pipelines [test_workflow.py:1-116](). These tests execute without making paid API calls or requiring live cloud credentials, enabling rapid local validation of the repository's core workflows [test_workflow.py:1]().

---

## SDK-Free Preview & Environment Verification

The `WorkflowTests.test_preview_does_not_require_sdk_or_credentials` method verifies that the fine-tuning configuration script `examples/train_together.py` can output its dry-run preview when executed with site-packages isolated (`-S`) [test_workflow.py:18-25](). This ensures that users inspecting configuration settings or executing dry-runs do not face immediate import errors if the Together Python SDK is absent [test_workflow.py:18-25]().

```mermaid
graph TD
    sub51_NaturalLanguage["CLI Preview Request"] --> sub51_SubprocessRun[subprocess.run]
    sub51_SubprocessRun --> sub51_TrainScript["examples/train_together.py"]
    sub51_TrainScript --> sub51_StdoutCheck["self.assertIn Preview only"]
    sub51_StdoutCheck --> sub51_ModelCheck["self.assertIn Qwen/Qwen3.5-4B"]
```
*Sources: [test_workflow.py:18-25]()*

Sources: `test_workflow.py`

---

## File Upload Ingestion & Status Polling

The `test_upload_waits_for_ingestion_and_rejects_failed_files` method validates the upload ingestion polling loop implemented in `upload_ready` from `examples.train_together` [test_workflow.py:12-35](). 

Using a mocked client (`unittest.mock.Mock`), the test exercises two distinct file ingestion behaviors:
1. **Successful Ingestion**: The remote file status cycles from `PROCESSING` to `COMPLETED`, allowing `upload_ready` to return the assigned file identifier (`file-fixture`) [test_workflow.py:27-32]().
2. **Rejected Ingestion**: If the remote file status resolves to `INVALID_FORMAT`, `upload_ready` catches the terminal status and raises a `RuntimeError` [test_workflow.py:33-35](). Time sleeps are patched to keep execution instantaneous [test_workflow.py:31]().

```mermaid
graph TD
    sub51_UploadCall["upload_ready(client, Path)"] --> sub51_MockUpload[client.files.upload]
    sub51_MockUpload --> sub51_PollLoop[client.files.retrieve]
    sub51_PollLoop --> sub51_StatusCheck{"processing_status"}
    sub51_StatusCheck -->|PROCESSING -> COMPLETED| sub51_ReturnID["Return file-fixture"]
    sub51_StatusCheck -->|INVALID_FORMAT| sub51_RaiseError["Raise RuntimeError"]
```
*Sources: [examples/train_together.py:12](), [test_workflow.py:26-35]()*

Sources: `test_workflow.py`, `examples/train_together.py`

---

## LoRA Recipe Serialization & Completion-Only Loss

The `test_sdk_serializes_completion_only_lora_recipe` method ensures that the Together SDK fine-tuning payload is correctly structured when invoking `client.fine_tuning.create` [test_workflow.py:37-61](). 

The test intercepts price estimation and HTTP posting mechanisms to inspect the exact request body dispatched to the server [test_workflow.py:44-47](). It asserts that:
* The target model is correctly specified as `Qwen/Qwen3.5-4B` [test_workflow.py:58]().
* The rank parameter `lora_r` equals `8` [test_workflow.py:59]().
* Input token gradient training is explicitly disabled via `train_on_inputs: false` to enforce completion-only loss [test_workflow.py:60]().

Sources: `test_workflow.py`

---

## Saved Results & Evaluation Manifest Validation

The `test_saved_results_match_report` method checks the consistency of the frozen run artifacts stored under `runs/new-v1` [test_workflow.py:62-74](). 

It reads `evaluation.json` and `results.jsonl`, performing several invariant checks:
* Ensures unique identifier and split combinations within `results.jsonl` [test_workflow.py:66]().
* Validates that counts and correct answer tallies per split (`test` and `policy_transfer`) match the aggregate summary in `evaluation.json` [test_workflow.py:67-70]().
* Confirms that each individual row's `correct` boolean reflects whether the stripped prediction output matches the gold label (`row['output'].strip() == row['gold']`) and that the response status code is `200` [test_workflow.py:71-73]().

Sources: `test_workflow.py`

---

## Build Orchestration & Overwrite Safeguards

The `BlogWorkflowTests` class tests the behavior of `build_all.py` dataset pipeline orchestration [test_workflow.py:76-100]().

* **Build Ordering and Error Abortaion**: `test_wrapper_orders_builders_and_stops_on_failure` mocks `subprocess.run` to verify that dataset builder scripts execute in the exact order specified by `build_all.STAGES` [test_workflow.py:77-89](). If a stage raises a `subprocess.CalledProcessError`, the orchestrator halts immediately [test_workflow.py:86-89]().
* **Overwrite Protection**: `test_wrapper_preserves_existing_data_before_any_build` checks that if target output directories (such as `data/v2`) already exist prior to execution, the build runner aborts with `SystemExit` to prevent accidental data overwrites [test_workflow.py:91-100]().

```mermaid
graph TD
    sub51_BuildMain["build_all.main()"] --> sub51_ExistCheck{"Path(data/v2) exists?"}
    sub51_ExistCheck -->|Yes| sub51_SysExit["Raise SystemExit (Overwrite Protection)"]
    sub51_ExistCheck -->|No| sub51_IterateStages["Iterate build_all.STAGES"]
    sub51_IterateStages --> sub51_SubprocessRun[subprocess.run]
    sub51_SubprocessRun --> sub51_ErrorCheck{"CalledProcessError?"}
    sub51_ErrorCheck -->|Yes| sub51_Abort["Halt execution"]
    sub51_ErrorCheck -->|No| sub51_Continue["Proceed to next stage"]
```
*Sources: [test_workflow.py:77-100]()*

Sources: `test_workflow.py`, `build_all.py`

---

## Model Aliasing & Example Contracts

The `test_blog_model_alias_and_example_contracts` method verifies environment variable fallback logic and decision client payload formation across all JSON fixture files in `examples/` [test_workflow.py:101-113](). 

The test iterates through combinations of `TOGETHER_MODEL` (preferred) and `JEV_MODEL` (legacy) environment variables, executing `examples/decide.py` in `--dry-run` mode [test_workflow.py:101-108](). It ensures that:
* Model identifiers resolve according to expected precedence [test_workflow.py:109-110]().
* The resulting JSON payloads embed the corresponding example request content correctly within the message body [test_workflow.py:111-112]().

Sources: `test_workflow.py`, `examples/decide.py`

---

# Page: Dataset Tests

# Dataset Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_dataset.py](test_dataset.py)
- [test_v2.py](test_v2.py)

</details>



The purpose of this page is to document the implementation, invariants, and validation mechanics covered by `test_dataset.py` and `test_v2.py`. These test suites verify the correctness of the dataset builders (`build_dataset.py` and `build_v2.py`), checking logical evaluation semantics, partition leakage constraints, label mappings, numeric boundary conditions, and synthetic shape disjointness across training and transfer splits.

Sources: `test_dataset.py:1-81`, `test_v2.py:1-35`

---

## 1. Policy and Dataset Builder Tests (`test_dataset.py`)

`test_dataset.py` validates the v1 dataset pipeline implemented in `build_dataset.py`. It contains two primary test classes: `PolicyTests` and `DataTests`.

### `PolicyTests` Invariants
`PolicyTests` exercises policy evaluation trees and synthetic policy record generation:
- **`test_missing_irrelevant_fact_does_not_force_unknown`**: Verifies that missing facts do not prematurely force an "unknown" label when logical short-circuiting evaluates the result based on present facts (e.g., `("and", "a", "b")` with `{"a": False}` correctly yields `"ineligible"` instead of `"unknown"`). [test_dataset.py:10-14]()
- **`test_exhaustive_rule_semantics`**: Iterates through all combinations of boolean flags for `a`, `b`, and `c` using `itertools.product` to verify that `eval_tree` matches expected logic across all `TRAIN_TREES` and `TRANSFER_TREES`. [test_dataset.py:16-23]()
- **`test_concrete_policy_records_match_oracle`**: Asserts that generated training rows structurally match oracle state reconstructions, threshold constraints, and expected triplet cycles (`eligible`, `ineligible`, `unknown`) within shared `group_id` constraints. [test_dataset.py:24-46]()
- **`test_repeatability_and_transfer_families`**: Checks deterministic generation via `policy_records` and ensures policy transfer families do not overlap with training trees. [test_dataset.py:47-52]()

### `DataTests` Invariants
`DataTests` ensures general data formatting and leakage protections:
- **`test_leakage_rejected`**: Uses `validate_partitions` to assert that partition contamination (records migrating between splits under different IDs) raises an `AssertionError`. [test_dataset.py:55-60]()
- **`test_label_mapping`**: Tests `public_record` and `messages` construction for external datasets (e.g., `mnli`), ensuring index-to-label mapping aligns with prompt message generation. [test_dataset.py:62-71]()
- **`test_score_levels_stay_ordered`**: Validates ordinal scoring sequences (e.g., `sst5`) maintain correct option keys and answers. [test_dataset.py:72-77]()

```mermaid
graph TD
    A["PolicyTests"] --> B["test_missing_irrelevant_fact_does_not_force_unknown"]
    A --> C["test_exhaustive_rule_semantics"]
    A --> D["test_concrete_policy_records_match_oracle"]
    A --> E["test_repeatability_and_transfer_families"]
    F["DataTests"] --> G["test_leakage_rejected"]
    F --> H["test_label_mapping"]
    F --> I["test_score_levels_stay_ordered"]
    B & C & D & E -.-> J["build_dataset.py:eval_tree / policy_label / policy_records"]
    G -.-> K["build_dataset.py:validate_partitions"]
    H & I -.-> L["build_dataset.py:public_record"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `test_dataset.py` test cases linking to `build_dataset.py` routines.*

Sources: `test_dataset.py:1-81`

---

## 2. V2 Semantics and Synthetic Data Tests (`test_v2.py`)

`test_v2.py` validates the v2 dataset generation rules implemented in `build_v2.py` through the `SemanticsTests` test case collection.

### Key Semantics Test Cases
- **`test_hand_written_truth_tables`**: Evaluates nested logical operators—including `and`, `or`, `not`, `atleast`, `exactly`, and negated cardinalities—against exhaustive boolean permutations using `evaluate`. [test_v2.py:4-8]()
- **`test_unknown_is_not_missing`**: Verifies that state labeling distinguishes between missing facts versus explicit unknown states using `label` and `independent_label`. [test_v2.py:9-13]()
- **`test_repeated_atoms_are_correlated`**: Asserts that identical repeated atoms (e.g., `("or", "a", ("not", "a"))`) evaluate deterministically. [test_v2.py:14-17]()
- **`test_priority_rules`**: Tests hierarchical route evaluation models via `table` and `independent_label` under priority rule configurations. [test_v2.py:18-22]()
- **`test_numeric_boundaries`**: Checks numeric predicate evaluations across operators (`<`, `<=`, `>`, `>=`, `==`, `!=`) using `check_atom`. [test_v2.py:23-25]()
- **`test_generated_facts_and_disjoint_shapes`**: Generates synthetic records across `train`, `dev`, and `transfer` splits, asserting via `validate_synthetic` that training/dev shape signatures are strictly disjoint from transfer signatures. [test_v2.py:26-33]()

```mermaid
graph TD
    A["SemanticsTests"] --> B["test_hand_written_truth_tables"]
    A --> C["test_unknown_is_not_missing"]
    A --> D["test_repeated_atoms_are_correlated"]
    A --> E["test_priority_rules"]
    A --> F["test_numeric_boundaries"]
    A --> G["test_generated_facts_and_disjoint_shapes"]
    B -.-> H["build_v2.py:evaluate"]
    C & D & E -.-> I["build_v2.py:label / independent_label"]
    F -.-> J["build_v2.py:check_atom"]
    G -.-> K["build_v2.py:synthetic / validate_synthetic"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for `test_v2.py` test cases linking to `build_v2.py` functions.*

Sources: `test_v2.py:1-35`

---

## 3. Summary of Invariant Checks

The following table summarizes the key structural and logical invariants enforced by the test suites:

| Invariant Category | Target Module / File | Core Validation Mechanism | Source Reference |
| :--- | :--- | :--- | :--- |
| **Exhaustive Truth Evaluation** | `build_dataset.py` / `build_v2.py` | `itertools.product` evaluating all truth-table permutations against rule trees. | `[test_dataset.py:16-23]`, `[test_v2.py:4-8]()` |
| **Partition Leakage Protection** | `build_dataset.py` | `validate_partitions` detecting overlapping IDs or cross-split contamination. | `[test_dataset.py:55-60]()` |
| **Shape Disjointness** | `build_v2.py` | Set intersection checks ensuring `transfer` signature sets do not intersect with `train`/`dev`. | `[test_v2.py:26-33]()` |
| **Deterministic Generation** | `build_dataset.py` / `build_v2.py` | Equality checks on repeatedly generated record sets with identical parameters. | `[test_dataset.py:47-48]`, `[test_v2.py:33]()` |

Sources: `test_dataset.py:1-81`, `test_v2.py:1-35`

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)

</details>



The CI Pipeline provides automated quality gates for the repository through GitHub Actions. Defined in `[.github/workflows/checks.yml:1-18]()`, the workflow ensures that all pushes and pull requests maintain code correctness, environment reproducibility, and invariant constraints by bootstrapping the `uv` package manager, enforcing locked dependencies, and running the offline unit test suite.

Sources: [.github/workflows/checks.yml:1-18]()

## Workflow Architecture and Execution Flow

The CI pipeline executes on a managed runner (`ubuntu-latest`) configured in `[.github/workflows/checks.yml:7]()`. It provisions a Python 3.12 runtime environment, installs the `uv` package manager, synchronizes exact dependency versions using the project's lock file, and executes the python test discovery loader.

```mermaid
graph TD
    Trigger[""Push / Pull Request Trigger""] --> Checkout[""GitHub Actions Checkout actions/checkout@v4""]
    Checkout --> SetupPython[""Setup Python 3.12 actions/setup-python@v5""]
    SetupPython --> InstallUV[""Install uv Package Manager""]
    InstallUV --> SyncLocked[""Synchronize Locked Dependencies uv sync --locked""]
    SyncLocked --> RunTests[""Execute Unit Tests uv run python -m unittest -v""]

    sub-class-mapping
    Trigger -.->|"`.github/workflows/checks.yml:2`"| A[Triggers]
    Checkout -.->|"`.github/workflows/checks.yml:9`"| B[Checkout Step]
    SetupPython -.->|"`.github/workflows/checks.yml:10-12`"| C[Python Setup Step]
    InstallUV -.->|"`.github/workflows/checks.yml:13-15`"| D[UV Installation Step]
    SyncLocked -.->|"`.github/workflows/checks.yml:16`"| E[Locked Sync Step]
    RunTests -.->|"`.github/workflows/checks.yml:17-18`"| F[Test Runner]
end
```

Sources: [.github/workflows/checks.yml:1-18]()

## Job Configuration and Steps

The `test` job inside `[.github/workflows/checks.yml:6-18]()` is structured into distinct lifecycle steps:

1. **Trigger & Permissions**: The workflow is configured to execute on any `push` or `pull_request` event with minimal `contents: read` permissions [.github/workflows/checks.yml:2-4]().
2. **Environment Setup**: Checks out the repository using `actions/checkout@v4` and configures Python version `3.12` via `actions/setup-python@v5` [.github/workflows/checks.yml:9-12]().
3. **Locked Dependency Synchronization**: Bootstraps the `uv` package manager via `pip` and runs `uv sync --locked` to guarantee deterministic dependency versions based on the repository lock state [.github/workflows/checks.yml:13-16]().
4. **Test Execution**: Invokes the Python test runner within the synchronized environment using `uv run python -m unittest -v` to execute offline unit tests and current run evidence validation [.github/workflows/checks.yml:17-18]().

Sources: [.github/workflows/checks.yml:1-18]()

---

# Page: Glossary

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