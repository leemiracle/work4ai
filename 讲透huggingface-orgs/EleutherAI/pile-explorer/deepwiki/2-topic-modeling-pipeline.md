<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pile-explorer · page 2 Topic Modeling Pipeline · fetched 2026-11-18 -->

# Topic Modeling Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands.txt](commands.txt)
- [topic_analysis_01.py](topic_analysis_01.py)
- [topic_analysis_02.py](topic_analysis_02.py)
- [topic_analysis_03.py](topic_analysis_03.py)

</details>



The topic modeling pipeline in `pile-explorer` provides a robust, three-stage workflow for analyzing the semantic content of the Pile dataset. It utilizes Latent Dirichlet Allocation (LDA) to identify thematic structures within and across the 22 sub-corpora that constitute the Pile. The pipeline is designed to handle large-scale data through chunked streaming and multiprocessing, ensuring memory efficiency and high throughput.

### Workflow Overview

The pipeline follows a linear progression from data preparation to comparative analysis:

1.  **Dictionary Construction**: Aggregates a vocabulary from a representative subset of the data (typically the validation split).
2.  **Per-Component Training**: Trains individual LDA models for each Pile component (e.g., "GitHub", "PubMed Central") using the shared dictionary.
3.  **Cross-Corpus Evaluation**: Compares the trained models to measure semantic similarity and generalization across different data sources.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level NLP concepts are mapped to specific functions and classes within the codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Text"]
        B["Language Filtering"]
        C["Tokenization"]
        D["Bag-of-Words (BoW)"]
    end

    subgraph "Code Entity Space"
        A --> E["lmd.Reader.stream_data()"]
        B --> F["language(doc) using fasttext"]
        C --> G["spacy.lang.en.English tokenizer"]
        D --> H["gensim.corpora.Dictionary.doc2bow()"]
    end

    E -- "Yields item" --> F
    F -- "If 'en'" --> G
    G -- "Lower & Alpha Filter" --> H
```
**Sources:** [topic_analysis_01.py:43-54](), [topic_analysis_02.py:90-102](), [topic_analysis_03.py:76-98]()

---

### Shared Pipeline Concepts

Across all three stages, the pipeline maintains consistency in how it processes raw text into a format suitable for LDA.

*   **Language Detection**: All scripts use `fasttext` with the `lid.176.bin` model to filter for English-language documents. The `language(doc)` helper function predicts the label and strips the `__label__` prefix [topic_analysis_01.py:18-21](), [topic_analysis_02.py:20-23]().
*   **Tokenization**: The pipeline uses the `spacy` `English` tokenizer [topic_analysis_01.py:15-16](). Tokens are converted to lowercase, and stop words or non-alphabetic characters are discarded [topic_analysis_01.py:53]().
*   **Bag-of-Words (BoW)**: The `gensim.corpora.Dictionary` class is used to map tokens to unique integer IDs. The `doc2bow()` method transforms tokenized lists into sparse vectors representing word frequencies [topic_analysis_02.py:97]().
*   **Streaming**: Data is never loaded entirely into memory. The `lm_dataformat.Reader` streams documents [topic_analysis_01.py:43-48](), and a custom `chunks()` generator facilitates batch processing [topic_analysis_01.py:24-27]().

---

### Pipeline Stages

#### [Stage 1 — Dictionary Construction (topic_analysis_01.py)](#2.1)
The first stage builds a `gensim.dict` file. It processes the input path in chunks defined by `--chunk_size` [topic_analysis_01.py:31](). After streaming the documents, it applies `filter_extremes(keep_n=2**16)` to restrict the vocabulary to the 65,536 most frequent tokens and runs `compactify()` to remove gaps in word IDs [topic_analysis_01.py:56-58]().

For details, see [Stage 1 — Dictionary Construction (topic_analysis_01.py)](#2.1).

#### [Stage 2 — Per-Component LDA Training (topic_analysis_02.py)](#2.2)
This stage trains LDA models for the 22 Pile components listed in `component_list` [topic_analysis_02.py:30-53](). It uses a `multiprocessing.Pool` to run the `baggify` worker function, which performs tokenization and BoW conversion in parallel [topic_analysis_02.py:109-110](). Models are updated incrementally using an online batching strategy: once a component reaches a `THRESHOLD` of documents, the model is updated via `LdaModel.update()` or `LdaMulticore.update()` [topic_analysis_02.py:115-131]().

For details, see [Stage 2 — Per-Component LDA Training (topic_analysis_02.py)](#2.2).

#### [Stage 3 — Cross-Corpus Evaluation (topic_analysis_03.py)](#2.3)
The final stage performs comparative analysis. It loads the `.model.topic` files and computes pairwise differences between models using `models[train].diff(models[test])` [topic_analysis_03.py:125](). It also calculates cross-corpus log-perplexity to determine how well a model trained on one component describes another [topic_analysis_03.py:154](). Results are visualized using `seaborn.clustermap` and `matplotlib` heatmaps [topic_analysis_03.py:167-173]().

For details, see [Stage 3 — Cross-Corpus Evaluation (topic_analysis_03.py)](#2.3).

---

### Data Flow Architecture

The following diagram bridges the logical flow of the pipeline with the specific Python scripts and data artifacts produced at each step.

**System Architecture and Data Artifacts**
```mermaid
graph LR
    subgraph "Stage 1: Building"
        S1["topic_analysis_01.py"]
        D1[("gensim.dict")]
    end

    subgraph "Stage 2: Training"
        S2["topic_analysis_02.py"]
        D2[(".model.topic files")]
    end

    subgraph "Stage 3: Evaluation"
        S3["topic_analysis_03.py"]
        D3["topic_model_diffs.json"]
        D4["topic_model_perplexities.png"]
    end

    Input[("Pile Dataset (.zst)")] --> S1
    S1 --> D1
    D1 --> S2
    Input --> S2
    S2 --> D2
    D2 --> S3
    Input --> S3
    S3 --> D3
    S3 --> D4
```
**Sources:** [topic_analysis_01.py:59](), [topic_analysis_02.py:155](), [topic_analysis_03.py:138-173]()

---

