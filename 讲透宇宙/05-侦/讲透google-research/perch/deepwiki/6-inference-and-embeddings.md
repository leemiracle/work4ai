<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 6 Inference and Embeddings · fetched 2026-11-24 -->

# Inference and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/inference/README.md](chirp/inference/README.md)
- [chirp/inference/classify/classify.py](chirp/inference/classify/classify.py)
- [chirp/inference/classify/data_lib.py](chirp/inference/classify/data_lib.py)
- [chirp/inference/embed.py](chirp/inference/embed.py)
- [chirp/inference/embed_lib.py](chirp/inference/embed_lib.py)
- [chirp/inference/search/search.py](chirp/inference/search/search.py)
- [chirp/inference/tests/classify_test.py](chirp/inference/tests/classify_test.py)
- [chirp/inference/tf_examples.py](chirp/inference/tf_examples.py)

</details>



This page covers the inference system for generating embeddings from audio data and using those embeddings for downstream tasks like search and classification. The inference system provides scalable pipelines for processing large audio corpora and interactive tools for building custom classifiers.

For model training workflows, see [Model Training](#5). For evaluation frameworks and benchmarks, see [Model Evaluation](#8). For interactive notebook workflows using these inference tools, see [Interactive Workflows](#7).

## Overview

The inference system consists of three main components:

1. **Embedding Generation**: Large-scale processing of audio files to create vector embeddings using Apache Beam pipelines
2. **Search and Classification**: Tools for searching embedding datasets and training custom classifiers
3. **Interactive Workflows**: Jupyter notebook interfaces for agile modeling and active learning

The system is designed to handle both batch processing of large audio datasets and interactive exploration for research and development.

## System Architecture

```mermaid
graph TB
    subgraph "Audio Input"
        A[Audio Files]
        B[File Patterns]
        C[SourceInfo Objects]
        A --> B
        B --> C
    end
    
    subgraph "Embedding Generation"
        D[EmbedFn]
        E[Apache Beam Pipeline]
        F[TFRecord Output]
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "Search & Classification"
        G[SearchResult]
        H[TopKSearchResults]
        I[MergedDataset]
        J[Custom Classifiers]
        F --> G
        G --> H
        F --> I
        I --> J
    end
    
    subgraph "Interactive Tools"
        K[Jupyter Notebooks]
        L[Bootstrap State]
        M[Active Learning]
        H --> K
        I --> L
        J --> M
    end
```

**Inference System Architecture**

Sources: [chirp/inference/embed_lib.py:1-422](), [chirp/inference/search/search.py:1-356](), [chirp/inference/classify/data_lib.py:1-659]()

## Core Components

### Embedding Generation Pipeline

The embedding generation system uses Apache Beam to process large audio corpora in parallel. The main components are:

- **`SourceInfo`**: Data class containing file path, shard number, and shard length information
- **`EmbedFn`**: Apache Beam `DoFn` that processes audio files and generates embeddings
- **`create_source_infos()`**: Function that expands file patterns into processable work units

```mermaid
graph LR
    subgraph "Source Processing"
        A[source_file_patterns]
        B[create_source_infos]
        C[SourceInfo objects]
        A --> B
        B --> C
    end
    
    subgraph "Beam Pipeline"
        D[EmbedFn.setup]
        E[EmbedFn.process]
        F[audio_to_example]
        G[TFRecord Writer]
        C --> D
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "Output Storage"
        H[TFRecord Files]
        I[config.json]
        J[Embedding Dataset]
        G --> H
        H --> I
        I --> J
    end
```

**Embedding Generation Data Flow**

The `EmbedFn` class handles the core processing logic:

- **Audio Loading**: Uses `load_audio()` to read audio segments with proper windowing
- **Model Inference**: Applies embedding models to generate feature vectors
- **TFExample Creation**: Converts model outputs to TensorFlow Example format
- **Error Handling**: Tracks and logs various audio processing failures

Sources: [chirp/inference/embed_lib.py:156-366](), [chirp/inference/embed.py:44-96]()

### Search and Classification System

The search system provides tools for finding similar audio segments and building classifiers:

- **`SearchResult`**: Container for individual search results with embeddings, scores, and metadata
- **`TopKSearchResults`**: Efficient heap-based container for maintaining top-k search results
- **`search_embeddings_parallel()`**: Parallelized search using TensorFlow dataset operations

```mermaid
graph TB
    subgraph "Search Operations"
        A[embeddings_dataset]
        B[query_embedding_batch]
        C[score_fn]
        D[search_embeddings_parallel]
        A --> D
        B --> D
        C --> D
    end
    
    subgraph "Scoring Functions"
        E[_euclidean_score]
        F[_cosine_score]
        G[_mip_score]
        H[_update_sort_scores]
        E --> H
        F --> H
        G --> H
    end
    
    subgraph "Result Management"
        I[SearchResult]
        J[TopKSearchResults]
        K[will_filter]
        L[update]
        D --> I
        I --> J
        J --> K
        J --> L
    end
```

**Search System Components**

The classification system builds on search results to train custom models:

- **`MergedDataset`**: In-memory dataset combining embeddings with labels
- **`train_embedding_model()`**: Function to train classifiers on embedded data
- **`ClassifierMetrics`**: Evaluation metrics including accuracy, AUC, and class-specific performance

Sources: [chirp/inference/search/search.py:33-318](), [chirp/inference/classify/classify.py:30-156]()

### Data Management

The system uses several key data structures for managing embeddings and metadata:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `SourceInfo` | Audio file metadata | `file_id()`, sharding info |
| `SourceId` | Unique identifier for audio segments | filepath + offset |
| `MergedDataset` | In-memory labeled dataset | `from_folder_of_folders()`, `create_random_train_test_split()` |
| `EmbeddingsTFRecordMultiWriter` | Sharded TFRecord output | `write()`, `flush()`, `close()` |

The TFRecord format stores embeddings along with metadata:

- **`EMBEDDING`**: Serialized embedding tensors
- **`TIMESTAMP_S`**: Time offset in source file
- **`FILE_NAME`**: Source file identifier
- **`LOGITS`**: Optional classification outputs
- **`RAW_AUDIO`**: Optional raw audio data

Sources: [chirp/inference/tf_examples.py:29-264](), [chirp/inference/classify/data_lib.py:44-659]()

## Configuration and Execution

The inference system uses configuration files to manage different processing scenarios:

- **Model Configuration**: Specifies embedding model type and parameters
- **Processing Configuration**: Controls sharding, output format, and parallelism
- **Pipeline Configuration**: Defines Apache Beam execution parameters

The main execution entry point is `embed.py`, which:

1. Loads configuration using `get_config()`
2. Creates source infos from file patterns
3. Optionally runs dry-run validation
4. Executes the Apache Beam pipeline
5. Writes configuration metadata alongside outputs

Sources: [chirp/inference/embed.py:62-96](), [chirp/inference/embed_lib.py:368-422]()

## Integration with Model Zoo

The inference system integrates with the model zoo through the `EmbeddingModel` interface:

- **Model Loading**: Uses `model_configs.get_model_class()` to instantiate models
- **Inference**: Calls `embedding_model.embed()` for audio processing
- **Output Handling**: Processes `InferenceOutputs` containing embeddings and optional logits

The system supports various model types including TaxonomyModel, HuBERT, and separation models, all accessed through the unified interface.

Sources: [chirp/inference/embed_lib.py:225-242](), [chirp/inference/tf_examples.py:143-201]()

## Child Pages

- **[Embedding Generation](#6.1)**: Detailed coverage of the Apache Beam pipeline for large-scale embedding generation
- **[Search and Classification](#6.2)**: In-depth documentation of search algorithms and custom classifier training
- **[Inference Configuration](#6.3)**: Configuration file formats and deployment scenarios

---

