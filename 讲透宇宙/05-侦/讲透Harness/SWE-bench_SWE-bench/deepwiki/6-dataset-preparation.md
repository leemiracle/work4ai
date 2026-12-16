<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 6 Dataset Preparation · fetched 2026-11-13 -->

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/__init__.py](swebench/inference/__init__.py)
- [swebench/inference/codellama_device_maps.json](swebench/inference/codellama_device_maps.json)
- [swebench/inference/llamao/__init__.py](swebench/inference/llamao/__init__.py)
- [swebench/inference/make_datasets/__init__.py](swebench/inference/make_datasets/__init__.py)
- [swebench/inference/make_datasets/bm25_retrieval.py](swebench/inference/make_datasets/bm25_retrieval.py)
- [swebench/inference/make_datasets/create_text_dataset.py](swebench/inference/make_datasets/create_text_dataset.py)

</details>



## Purpose and Scope

The Dataset Preparation system transforms raw task instances collected from GitHub into training-ready datasets suitable for fine-tuning language models and evaluation. This system sits between the data collection pipeline (see [Task Instance Construction](#5.2)) and the model inference system (see [Model Inference](#7)).

The system performs two primary functions:
1.  **Text Dataset Creation**: Formats task instances with prompts and context for text-to-text training and evaluation.
2.  **Retrieval Augmentation**: Builds searchable indexes and retrieves relevant code context using BM25.

For information about the specific dataset variants produced (Lite, Verified, Multilingual), see [Dataset Variants](#6.3).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:3-5](), [swebench/inference/make_datasets/bm25_retrieval.py:11-15]()

## Overview of Dataset Creation Workflow

The dataset preparation pipeline takes `.jsonl` or `.jsonl.all` files produced by the collection system and enhances them with additional context and formatting.

```mermaid
graph TB
    subgraph "Input Sources"
        JSONL_ALL[".jsonl.all Files<br/>All valid instances"]
        JSONL[".jsonl Files<br/>Evaluation candidates"]
    end
    
    subgraph "Enhancement Stage"
        TEXT_PREP["create_text_dataset.py<br/>Text Formatting"]
        BM25_PREP["bm25_retrieval.py<br/>Context Retrieval"]
        
        subgraph "Text Processing"
            PROMPTS["PROMPT_FUNCTIONS<br/>Prompt Templates"]
            FILE_SRC["File Source Selection<br/>oracle/bm25/all"]
            TOKEN["TOKENIZER_FUNCS<br/>Tokenization"]
        end
        
        subgraph "Retrieval Processing"
            INDEX["Lucene indexing<br/>via Pyserini"]
            ENCODE["DOCUMENT_ENCODING_FUNCTIONS<br/>Document Encoding"]
            SEARCH["LuceneSearcher<br/>BM25 Search"]
        end
    end
    
    subgraph "Output Products"
        TEXT_DS["Text-to-Text Datasets<br/>HuggingFace format"]
        RAG_DS["RAG Results<br/>.retrieval.jsonl"]
    end
    
    JSONL_ALL --> TEXT_PREP
    JSONL --> TEXT_PREP
    JSONL_ALL --> BM25_PREP
    JSONL --> BM25_PREP
    
    TEXT_PREP --> PROMPTS
    TEXT_PREP --> FILE_SRC
    TEXT_PREP --> TOKEN
    
    BM25_PREP --> INDEX
    BM25_PREP --> ENCODE
    BM25_PREP --> SEARCH
```

**Dataset Preparation Workflow**: Raw task instances flow through parallel enhancement pipelines. The text preparation path formats instances with prompts, while the retrieval path builds searchable indexes.

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:15-19](), [swebench/inference/make_datasets/bm25_retrieval.py:146-150]()

## Text Dataset Creation

The `create_text_dataset.py` module transforms raw task instances into training-ready datasets by applying prompt templates, selecting relevant files, and optionally limiting context length through tokenization.

### Core Logic
The main entry point `main` orchestrates the loading of datasets and the processing of splits [swebench/inference/make_datasets/create_text_dataset.py:114-126](). It relies on `add_text_inputs` from `create_instance.py` to populate the `text_inputs` field based on the chosen `prompt_style` and `file_source` [swebench/inference/make_datasets/create_text_dataset.py:188-197]().

### File Source Strategies
The system supports different strategies for selecting context:
*   **Oracle**: Uses actual files modified by the gold patch.
*   **BM25**: Uses top-k files from BM25 retrieval results.
*   **All**: Includes all repository files.

For details on prompt styles, tokenization, and context window management, see [Text Dataset Creation](#6.1).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:81-95](), [swebench/inference/make_datasets/create_text_dataset.py:162-177]()

## BM25 Retrieval System

The `bm25_retrieval.py` module builds searchable indexes of repository code and retrieves relevant files using BM25 ranking. This enables creating retrieval-augmented (RAG) datasets.

### Retrieval Architecture

```mermaid
graph LR
    subgraph "Indexing"
        CM["ContextManager<br/>Checkout base_commit"]
        DOCS["build_documents()<br/>Extract file contents"]
        ENC["DOCUMENT_ENCODING_FUNCTIONS<br/>Encoding Strategy"]
    end
    
    subgraph "Pyserini Integration"
        LUCENE["LuceneSearcher<br/>Search Index"]
        P_INDEX["pyserini.index<br/>Index Builder"]
    end
    
    CM --> DOCS
    DOCS --> ENC
    ENC --> P_INDEX
    P_INDEX --> LUCENE
```

**BM25 Retrieval Architecture**: The system uses a `ContextManager` [swebench/inference/make_datasets/bm25_retrieval.py:25-46]() to ensure the repository is at the correct `base_commit` before indexing. It supports multiple encoding strategies, including `file_name_and_contents` and `file_name_and_docs_jedi` [swebench/inference/make_datasets/bm25_retrieval.py:146-150]().

For details on Lucene indexing, search implementation, and concurrency management via `FileLock`, see [BM25 Retrieval System](#6.2).

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:46-72](), [swebench/inference/make_datasets/bm25_retrieval.py:196-204]()

## Dataset Variants

The preparation pipeline is used to generate several standard variants of the SWE-bench dataset:

| Variant | Size (Instances) | Description |
| :--- | :--- | :--- |
| **Full** | 2,294 | The complete set of task instances. |
| **Lite** | 534 | A subset filtered for self-containedness and evaluation speed. |
| **Verified** | 500 | Instances manually verified by human engineers. |
| **Multilingual** | 300 | Instances across 9 languages (Java, Go, Rust, etc.). |

For details on filtering criteria and RAG variants (Oracle vs BM25-13K/40K), see [Dataset Variants](#6.3).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:103-111](), [swebench/inference/make_datasets/bm25_retrieval.py:526-530]()

---

