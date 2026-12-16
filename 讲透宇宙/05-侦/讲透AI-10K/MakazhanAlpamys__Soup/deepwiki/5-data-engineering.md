<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 5 Data Engineering · fetched 2026-11-19 -->

# Data Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/cli.py](src/soup_cli/cli.py)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/commands/data_canary.py](src/soup_cli/commands/data_canary.py)
- [src/soup_cli/commands/data_topics.py](src/soup_cli/commands/data_topics.py)
- [src/soup_cli/data/loader.py](src/soup_cli/data/loader.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/canary.py](src/soup_cli/utils/canary.py)
- [src/soup_cli/utils/embed.py](src/soup_cli/utils/embed.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [src/soup_cli/utils/rehearsal.py](src/soup_cli/utils/rehearsal.py)
- [src/soup_cli/utils/semdedup.py](src/soup_cli/utils/semdedup.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_v07131.py](tests/test_v07131.py)
- [tests/test_v07136.py](tests/test_v07136.py)

</details>



The Data Engineering subsystem in Soup provides a production-grade pipeline for transforming raw information into training-ready datasets. It moves beyond simple format conversion to provide a "Data Moat" that includes semantic deduplication, quality scoring, synthetic generation, and memorization detection via secret-sharer canaries.

## Data Lifecycle Overview

The pipeline is designed to be incremental and verifiable, centered around the `soup data` command group [src/soup_cli/cli.py:105-108]().

```mermaid
graph TD
    subgraph "Ingestion & Normalization"
        A["Raw Data (CSV/JSONL/Parquet)"] --> B["load_raw_data"]
        B --> C["detect_format"]
        C --> D["Format Normalization (Alpaca/ShareGPT/ChatML)"]
    end

    subgraph "Data Quality Moat"
        D --> E["Deduplication (MinHash / Semantic)"]
        E --> F["Quality Filtering (Perplexity/PII/Toxicity)"]
        F --> G["Canary Insertion (Secret-Sharer)"]
    end

    subgraph "Synthetic Augmentation"
        G --> H["soup data forge (LLM-as-Teacher)"]
        H --> I["Evol-Instruct (Depth/Breadth)"]
    end

    I --> J["Final Training Set"]
    J --> K["soup build (DAG Materialization)"]

    Sources: ["src/soup_cli/cli.py:105-108", "src/soup_cli/commands/data.py:27-116", "docs/data.md:9-31"]
```

## Core Subsystems

### 1. Ingestion and Format Normalization
Soup supports a wide array of formats including Alpaca, ShareGPT, ChatML, DPO, LLaVA, and KTO [src/soup_cli/commands/data.py:80-83](). The `load_raw_data` function handles initial ingestion, while `detect_format` automatically identifies the schema of incoming data [src/soup_cli/commands/data.py:15-16](). For continual learning, Soup provides a **replay/rehearsal mix** to interleave old data and prevent catastrophic forgetting [docs/commands.md:17-17]().

For details, see [Data Ingestion and Format Normalization](#5.1).
Sources: [src/soup_cli/commands/data.py:15-104](), [docs/commands.md:17-17]()

### 2. Data Quality: Deduplication and Filtering
The "Data Moat" provides two tiers of deduplication:
*   **MinHash:** A fast, lexical shingling approach for exact or near-exact matches [docs/data.md:37-39]().
*   **Semantic Dedup:** Uses embedding cosine similarity to catch rewordings that lexical tools miss [docs/data.md:41-47]().

Quality filters include PII detection, toxicity screening, and educational value scoring [src/soup_cli/cli.py:197-201](). The system also includes a **Secret-Sharer canary system** (`soup data canary`) that inserts high-entropy secrets to measure model memorization post-training [src/soup_cli/utils/canary.py:1-16]().

For details, see [Data Quality: Deduplication, Filtering, and Canaries](#5.2).
Sources: [docs/data.md:35-80](), [src/soup_cli/utils/canary.py:1-16]()

### 3. Synthetic Data Generation (The Data Forge)
The `soup data forge` command enables high-fidelity synthetic data generation using teacher models [src/soup_cli/cli.py:189-191](). It supports:
*   **Evol-Instruct:** Increasing complexity through depth and breadth evolution [tests/test_v07131.py:1-7]().
*   **Best-of-N Sampling:** Generating multiple completions and using an LLM-as-judge to select the optimal response [tests/test_v07131.py:1-7]().
*   **Data Mixing Optimizer:** A tool for finding the ideal ratio of different data sources [src/soup_cli/cli.py:204-206]().

For details, see [Synthetic Data Generation](#5.3).
Sources: [src/soup_cli/cli.py:189-206](), [tests/test_v07131.py:1-7]()

## Data Engineering Entity Map

This diagram maps the logical data operations to the specific code entities responsible for their execution.

```mermaid
graph LR
    subgraph "CLI Entry Points"
        CLI_INSPECT["soup data inspect"]
        CLI_DEDUP["soup data dedup"]
        CLI_CANARY["soup data canary"]
        CLI_FORGE["soup data forge"]
    end

    subgraph "Code Entity Space"
        LOADER["soup_cli.data.loader.load_raw_data"]
        SEM_DEDUP["soup_cli.utils.semdedup.greedy_semdedup"]
        CANARY_GEN["soup_cli.utils.canary.generate_canaries"]
        JUDGE["soup_cli.eval.judge.JudgeEvaluator"]
        EMBED["soup_cli.utils.embed.embed_texts"]
    end

    CLI_INSPECT --> LOADER
    CLI_DEDUP --> EMBED
    CLI_DEDUP --> SEM_DEDUP
    CLI_CANARY --> CANARY_GEN
    CLI_FORGE --> JUDGE

    Sources: ["src/soup_cli/commands/data.py:15-19", "src/soup_cli/utils/canary.py:104-106", "src/soup_cli/eval/judge.py:162-164"]
```

## Security and Safety Guards
The data pipeline enforces strict safety protocols:
*   **Path Containment:** `enforce_under_cwd_and_no_symlink` prevents directory traversal attacks during data loading and manifest writing [src/soup_cli/utils/canary.py:27-27]().
*   **Embedding Safety:** `resolve_pooling` uses an allowlist (e.g., `sentence-transformers`) and refuses non-standard pooling configurations (like `cls`) to ensure embedding integrity [tests/test_v07136.py:22-57]().
*   **Manifest Hardening:** Canary manifests are chmod-600'd on POSIX systems to prevent unauthorized access to sensitive secrets [src/soup_cli/utils/canary.py:133-163]().

Sources: [src/soup_cli/utils/canary.py:133-163](), [tests/test_v07136.py:22-57]()

---

