<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 7 Interactive Workflows · fetched 2026-11-24 -->

# Interactive Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agile_modeling.ipynb](agile_modeling.ipynb)
- [analysis.ipynb](analysis.ipynb)
- [chirp/eval/callbacks.py](chirp/eval/callbacks.py)
- [chirp/inference/call_density.py](chirp/inference/call_density.py)
- [chirp/inference/colab_utils.py](chirp/inference/colab_utils.py)
- [chirp/inference/search/bootstrap.py](chirp/inference/search/bootstrap.py)
- [chirp/inference/tests/call_density_test.py](chirp/inference/tests/call_density_test.py)
- [embed_audio.ipynb](embed_audio.ipynb)

</details>



This document covers the interactive Jupyter notebook workflows in Perch that enable agile modeling, active learning, and data exploration for bioacoustics research. These workflows provide a user-friendly interface for creating custom classifiers through iterative search, labeling, and training cycles.

For information about the underlying embedding generation infrastructure, see [Embedding Generation](#6.1). For details about the search and classification algorithms, see [Search and Classification](#6.2).

## Overview

The interactive workflows in Perch are designed around three main Jupyter notebooks that work together to enable rapid prototyping of bioacoustic classifiers:

| Notebook | Purpose | Key Functions |
|----------|---------|---------------|
| `embed_audio.ipynb` | Mass embedding generation | Batch processing audio files into embeddings |
| `agile_modeling.ipynb` | Interactive model development | Search, labeling, and custom classifier training |
| `analysis.ipynb` | Model validation and analysis | Call density estimation and performance evaluation |

These notebooks implement an active learning workflow where users can quickly iterate between searching for examples, labeling them, and training increasingly refined classifiers.

## Core Workflow Architecture

The interactive workflows are built around a bootstrap system that manages project state and coordinates between different components:

```mermaid
graph TB
    subgraph "Project Initialization"
        A[BootstrapConfig] --> B[BootstrapState]
        C[EmbeddingConfig] --> A
        D[ModelConfig] --> A
    end
    
    subgraph "Interactive Notebooks"
        E[embed_audio.ipynb] --> F[EmbedFn]
        G[agile_modeling.ipynb] --> H[SearchLoop]
        I[analysis.ipynb] --> J[ValidationLoop]
    end
    
    subgraph "Core Components"
        K[EmbeddingModel] --> L[TopKSearchResults]
        M[ClassifierTraining] --> N[CustomClassifier]
        O[CallDensityEstimation] --> P[ValidationExample]
    end
    
    B --> K
    F --> K
    H --> L
    L --> M
    N --> O
    P --> J
    
    subgraph "Data Flow"
        Q[AudioFiles] --> E
        E --> R[EmbeddingsTFRecord]
        R --> G
        G --> S[LabeledDataset]
        S --> I
        I --> T[InferenceCSV]
    end
```

**Interactive Workflow Components and Data Flow**

Sources: [embed_audio.ipynb:1-267](), [agile_modeling.ipynb:1-655](), [analysis.ipynb:1-362](), [chirp/inference/search/bootstrap.py:35-228]()

## Embedding Generation Workflow

The embedding generation process converts raw audio files into numerical representations that can be efficiently searched and classified:

```mermaid
graph LR
    subgraph "Configuration"
        A[source_file_patterns] --> B[EmbedFnConfig]
        C[model_choice] --> B
        D[shard_len_s] --> B
    end
    
    subgraph "Processing Pipeline"
        E[create_source_infos] --> F[EmbedFn.setup]
        F --> G[audio_to_example]
        G --> H[EmbeddingsTFRecordMultiWriter]
    end
    
    subgraph "Model Loading"
        I[model_configs.get_preset_model_config] --> J[EmbeddingModel]
        J --> K[embed_fn.embedding_model]
    end
    
    subgraph "Output"
        L[embeddings-*.tfrecord] --> M[tf_examples.create_embeddings_dataset]
        M --> N[ProjectState]
    end
    
    B --> F
    K --> G
    H --> L
    E --> O[SourceInfo]
    O --> G
```

**Embedding Generation Pipeline in embed_audio.ipynb**

The embedding workflow supports file sharding to handle large audio files efficiently. The `use_file_sharding` parameter automatically splits files into manageable chunks, typically 60-second windows, which helps with memory management and parallel processing.

Sources: [embed_audio.ipynb:109-175](), [chirp/inference/embed_lib.py:150-400](), [chirp/inference/tf_examples.py:200-300]()

## Active Learning Search Workflow

The core of the interactive modeling process is the search-label-train cycle implemented in `agile_modeling.ipynb`:

```mermaid
graph TD
    subgraph "Query Creation"
        A[audio_path] --> B[load_audio]
        B --> C[embedding_model.embed]
        C --> D[query_embedding]
    end
    
    subgraph "Search Execution"
        E[search_embeddings_parallel] --> F[TopKSearchResults]
        G[embeddings_dataset] --> E
        D --> E
        H[target_score] --> E
        I[metric] --> E
    end
    
    subgraph "Interactive Labeling"
        F --> J[display_paged_results]
        J --> K[label_widgets]
        K --> L[write_labeled_data]
    end
    
    subgraph "Classifier Training"
        M[MergedDataset.from_folder_of_folders] --> N[train_embedding_model]
        L --> M
        N --> O[custom_classifier]
    end
    
    subgraph "Model Validation"
        O --> P[classifer_search_embeddings_parallel]
        P --> Q[ValidationResults]
        Q --> R[active_learning_loop]
    end
    
    R --> E
```

**Active Learning Workflow in agile_modeling.ipynb**

The search process uses several key parameters:
- `top_k`: Number of results to retrieve
- `target_score`: Target similarity score for boundary examples
- `metric`: Distance metric ('mip', 'cosine', 'euclidean')
- `random_sample`: Whether to use random sampling instead of similarity

Sources: [agile_modeling.ipynb:285-333](), [chirp/inference/search/search.py:100-200](), [chirp/inference/search/display.py:100-200]()

## Project State Management

The bootstrap system provides centralized management of project configuration and state through the `BootstrapConfig` and `BootstrapState` classes:

```mermaid
graph TB
    subgraph "Configuration Loading"
        A[embed_config.json] --> B[BootstrapConfig.load_from_embedding_path]
        C[embeddings_path] --> B
        D[annotated_path] --> B
    end
    
    subgraph "State Initialization"
        B --> E[BootstrapState.__post_init__]
        E --> F[model_configs.get_model_class]
        F --> G[EmbeddingModel.from_config]
        E --> H[create_embeddings_dataset]
        E --> I[filesystem_source_map]
    end
    
    subgraph "Runtime Operations"
        J[search_results_audio_iterator] --> K[multi_load_audio_window]
        L[create_embeddings_dataset] --> M[shuffle_files]
        N[embedding_config_hash] --> O[cache_validation]
    end
    
    G --> J
    H --> L
    I --> K
```

**Bootstrap Configuration and State Management**

The `BootstrapConfig` class extracts key parameters from the embedding configuration:
- `embedding_hop_size_s`: Time step between embeddings
- `file_id_depth`: Directory depth for file identification
- `model_key` and `model_config`: Model specification
- `audio_globs`: Source file patterns

Sources: [chirp/inference/search/bootstrap.py:121-202](), [chirp/inference/search/bootstrap.py:35-82]()

## Call Density Estimation and Validation

The analysis workflow provides statistical validation of classifier performance through call density estimation:

```mermaid
graph LR
    subgraph "Validation Sampling"
        A[quantile_bounds] --> B[get_random_sample_size]
        B --> C[classifer_search_embeddings_parallel]
        C --> D[prune_random_results]
    end
    
    subgraph "Interactive Validation"
        D --> E[display_paged_results]
        E --> F[ValidationExample.from_search_result]
        F --> G[write_validation_log]
    end
    
    subgraph "Statistical Analysis"
        H[load_validation_log] --> I[estimate_call_density]
        H --> J[estimate_roc_auc]
        I --> K[beta_distribution_sampling]
        J --> L[pairwise_score_comparison]
    end
    
    subgraph "Output"
        K --> M[density_ev]
        K --> N[confidence_intervals]
        L --> O[roc_auc_estimate]
    end
    
    G --> H
```

**Call Density Estimation and Validation Pipeline**

The validation process uses stratified sampling across score quantiles to ensure representative validation examples across the full range of classifier outputs. The `quantile_bounds` parameter (e.g., [0.0, 0.9, 0.99, 1.0]) defines the strata for sampling.

Key validation metrics include:
- **Call Density**: Estimated proportion of positive examples using Beta distribution sampling
- **ROC-AUC**: Area under the receiver operating characteristic curve
- **Confidence Intervals**: Uncertainty estimates for all metrics

Sources: [analysis.ipynb:200-314](), [chirp/inference/call_density.py:203-345](), [chirp/inference/call_density.py:120-157]()

## Colab Integration and Utilities

The interactive workflows are optimized for Google Colab environments with specialized utilities:

```mermaid
graph TB
    subgraph "Environment Setup"
        A[colab_utils.initialize] --> B[use_tf_gpu]
        A --> C[disable_warnings]
        B --> D[tf.config.experimental.set_memory_growth]
        C --> E[logging.set_verbosity]
    end
    
    subgraph "Installation"
        F[pip_install] --> G[git+https://github.com/google-research/perch.git]
        G --> H[dependency_resolution]
    end
    
    subgraph "Convenience Functions"
        I[prstats] --> J[array_statistics]
        K[display_utilities] --> L[audio_playback]
        M[widget_management] --> N[ipywidgets_setup]
    end
    
    subgraph "Model Loading"
        O[model_configs.get_preset_model_config] --> P[preset_models]
        P --> Q[perch_8, birdnet_V2.3, humpback, etc]
    end
```

**Colab Integration Architecture**

The notebooks include configuration cells that handle:
- Automatic installation of Perch dependencies
- GPU memory management for TensorFlow
- Warning suppression for cleaner output
- Preset model configuration for common use cases

Sources: [chirp/inference/colab_utils.py:27-56](), [embed_audio.ipynb:36-65](), [agile_modeling.ipynb:37-75]()

## Configuration Parameters

The interactive workflows expose key configuration parameters through notebook cells:

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `model_choice` | Embedding model selection | 'perch_8' | Common options: perch_8, birdnet_V2.3, humpback |
| `working_dir` | Base project directory | '/tmp/agile' | Contains embeddings, labeled data, models |
| `top_k` | Search results count | 50 | Number of examples to retrieve |
| `target_score` | Similarity threshold | None | For boundary example mining |
| `samples_per_bin` | Validation sample size | 25 | Per quantile bin for density estimation |
| `train_ratio` | Training data proportion | 0.9 | Fraction of labeled data for training |
| `num_epochs` | Training iterations | 128 | For custom classifier training |

Sources: [embed_audio.ipynb:75-89](), [agile_modeling.ipynb:86-110](), [analysis.ipynb:70-86]()

---

