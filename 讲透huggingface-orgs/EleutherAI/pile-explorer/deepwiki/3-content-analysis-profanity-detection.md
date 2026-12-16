<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pile-explorer · page 3 Content Analysis — Profanity Detection · fetched 2026-11-18 -->

# Content Analysis — Profanity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [profanity_analysis.py](profanity_analysis.py)

</details>



The `profanity_analysis.py` script provides a scalable pipeline for quantifying offensive content across the Pile dataset. It utilizes a sliding-window tri-gram approach combined with a linear-SVM classifier to detect profane sequences within documents. The architecture is designed for high-throughput processing of large-scale Zstandard-compressed shards, ensuring idempotency and fault tolerance through atomic file operations.

## System Architecture and Data Flow

The profanity detection pipeline bridges the gap between raw text data and structured toxicity metrics. It utilizes a `multiprocessing.Pool` to parallelize the inference of a pre-trained SVM model across CPU cores.

### Entity Mapping: Natural Language to Code Space

The following diagram illustrates how high-level analysis concepts map to specific code entities within `profanity_analysis.py`.

**Figure 1: Profanity Analysis Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Document Text"]
        B["Whitespace Tokenization"]
        C["Tri-gram Windows"]
        D["Profanity Classification"]
    end

    subgraph "Code Entity Space (profanity_analysis.py)"
        E["lmd.Reader.stream_data"]
        F["re.split(r'\s+', doc)"]
        G["itertools.zip_longest"]
        H["profanity_check.predict"]
        I["analyze(ob)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    E --> I
    F --> I
    G --> I
    H --> I
```
**Sources:** [profanity_analysis.py:20-28](), [profanity_analysis.py:39-46](), [profanity_analysis.py:59-60]()

## Shard-Level Processing Loop

The script operates on individual data shards located in the `pile` directory [profanity_analysis.py:16](). It implements an idempotent processing loop that skips files if a corresponding output already exists in the `pile_analysis` directory [profanity_analysis.py:56-57]().

For each shard, the script:
1.  Initializes an `lm_dataformat.Reader` to stream documents and their associated metadata [profanity_analysis.py:59]().
2.  Distributes document processing across a 24-process `multiprocessing.Pool` using `imap` for memory-efficient streaming [profanity_analysis.py:53](), [profanity_analysis.py:60]().
3.  Writes results to a temporary file before performing an atomic `os.rename` to ensure data integrity [profanity_analysis.py:62-63]().

### Data Persistence Pattern

The transformation from raw shards to analyzed metrics follows a strict "Atomic Write" pattern to prevent partial files in case of crashes.

**Figure 2: Atomic File Output Pattern**
```mermaid
graph LR
    subgraph "Input"
        IN["'pile/*' (Shards)"]
    end

    subgraph "Transformation (profanity_analysis.py)"
        POOL["mp.Pool(24)"]
        WF["writef()"]
    end

    subgraph "Output (pile_analysis/)"
        TMP["'tmp_analysis_*'"]
        FIN["'analysis_*'"]
    end

    IN --> POOL
    POOL --> WF
    WF --> TMP
    TMP -- "os.rename" --> FIN
```
**Sources:** [profanity_analysis.py:53-64]()

## Metric Generation and Strategy

The analysis is driven by a `metrics` list pattern, allowing developers to easily extend the script with new analysis functions [profanity_analysis.py:44-51](). The primary metric currently implemented is the `profanity` function.

*   **N-Gram Strategy:** Instead of checking individual words (unigrams), the system generates tri-grams using `itertools.zip_longest`. This captures context that might be missed by single-word filters [profanity_analysis.py:21-22]().
*   **Model Inference:** The script uses `profanity-check`, which employs a linear Support Vector Machine (SVM) to predict the probability of a string being profane [profanity_analysis.py:23]().
*   **Output Schema:** Each document is reduced to a JSON object containing:
    *   `pile_set_name`: The origin component of the document (e.g., "GitHub", "PubMed Central") [profanity_analysis.py:42]().
    *   `num_profane`: Count of tri-grams flagged as profane [profanity_analysis.py:25]().
    *   `num_ngrams`: Total number of tri-grams processed [profanity_analysis.py:26]().
    *   `num_bytes`: The UTF-8 encoded size of the document [profanity_analysis.py:27]().

For details on the tri-gram windowing and SVM performance, see [Profanity Metric and N-Gram Strategy](#3.1).

**Sources:** [profanity_analysis.py:20-28](), [profanity_analysis.py:41-46]()

## Output Compression and Extensibility

Results are stored in Zstandard-compressed JSONL format. The `writef` function uses `zstandard.ZstdCompressor` with `level=3` and `8` threads to ensure high-speed compression without significant CPU overhead [profanity_analysis.py:30-36]().

The `metrics` list in `profanity_analysis.py` is designed for extensibility. By appending new functions to this list that accept a `doc` string and return a dictionary, users can calculate additional statistics (e.g., reading level, sentiment) without modifying the core streaming logic [profanity_analysis.py:44-51]().

For details on the Zstandard configuration and how to add new metrics, see [Output Format and Extensibility](#3.2).

**Sources:** [profanity_analysis.py:30-37](), [profanity_analysis.py:49-51]()

---

