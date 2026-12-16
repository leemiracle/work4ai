<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · page 2 Dataset Pipeline · fetched 2026-12-02 -->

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

