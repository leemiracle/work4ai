<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 8 Model Evaluation · fetched 2026-11-24 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/debugging/baseline.py](chirp/configs/debugging/baseline.py)
- [chirp/configs/debugging/presets.py](chirp/configs/debugging/presets.py)
- [chirp/configs/eval_protocol_v2_base.py](chirp/configs/eval_protocol_v2_base.py)
- [chirp/eval/eval.py](chirp/eval/eval.py)
- [chirp/eval/eval_lib.py](chirp/eval/eval_lib.py)
- [chirp/models/metrics.py](chirp/models/metrics.py)

</details>



This document covers the evaluation framework for bioacoustic models in Perch, including evaluation protocols, metrics computation, and search-based evaluation workflows. The evaluation system supports benchmarking trained models against standardized datasets and protocols to measure performance on species identification and retrieval tasks.

For information about training models, see [Model Training](#5). For details on inference and embedding generation, see [Inference and Embeddings](#6). For configuration management, see [Configuration System](#10).

## Overview

The evaluation framework provides a comprehensive system for assessing bioacoustic model performance through search-based evaluation protocols. The system evaluates models by their ability to retrieve relevant audio examples when given class representatives as queries.

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        A["`load_eval_datasets()`"] --> B["`get_embeddings()`"]
        B --> C["`prepare_eval_sets()`"]
        C --> D["`search()`"]
        D --> E["`compute_metrics()`"]
        E --> F["`write_results_to_csv()`"]
    end
    
    subgraph "Data Structures"
        G["`EvalSetSpecification`"] --> C
        H["`EvalSet`"] --> D
        I["`ClasswiseEvalSet`"] --> D
    end
    
    subgraph "Metrics"
        J["`roc_auc()`"] --> E
        K["`average_precision()`"] --> E
        L["`cmap()`"] --> E
    end
    
    subgraph "Configuration"
        M["`eval_protocol_v2_base`"] --> A
        N["`baseline configs`"] --> A
    end
```

**Sources:** [chirp/eval/eval_lib.py:1-899](), [chirp/eval/eval.py:1-134](), [chirp/configs/eval_protocol_v2_base.py:1-294]()

## Evaluation Protocol Architecture

The evaluation system supports multiple protocol versions with different specifications for class representatives, search corpora, and evaluation regions.

```mermaid
graph TB
    subgraph "Protocol V2 Components"
        A["`EvalSetSpecification.v2_specification()`"] --> B["`_EVAL_REGIONS`"]
        A --> C["`_CORPUS_TYPES`"]
        A --> D["`_NUM_REPS`"]
        A --> E["`_SEEDS`"]
        
        B --> F["`ssw`"]
        B --> G["`coffee_farms`"]
        B --> H["`hawaii`"]
        B --> I["`peru`"]
        B --> J["`high_sierras`"]
        B --> K["`sierras_kahl`"]
        
        C --> L["`xc_fg`"]
        C --> M["`xc_bg`"]
        C --> N["`soundscapes`"]
    end
    
    subgraph "Evaluation Sets"
        O["`search_corpus_df`"] --> P["`search()`"]
        Q["`class_representatives_df`"] --> P
        R["`search_corpus_mask`"] --> P
    end
    
    subgraph "Dataset Sources"
        S["`xc_class_reps`"] --> Q
        T["`xc_downstream`"] --> O
        U["`soundscapes_*`"] --> O
    end
```

**Sources:** [chirp/eval/eval_lib.py:191-276](), [chirp/configs/eval_protocol_v2_base.py:33-43](), [chirp/configs/eval_protocol_v2_base.py:46-72]()

## Core Data Structures

### EvalSetSpecification

The `EvalSetSpecification` class defines the parameters for constructing evaluation sets, including class names, search corpus criteria, and class representative selection.

| Field | Description |
|-------|-------------|
| `class_names` | Species classes to evaluate |
| `search_corpus_global_mask_expr` | Global filtering criteria for search corpus |
| `search_corpus_classwise_mask_fn` | Per-class filtering for search corpus |
| `class_representative_global_mask_expr` | Global filtering for class representatives |
| `class_representative_classwise_mask_fn` | Per-class filtering for representatives |
| `num_representatives_per_class` | Number of representatives to sample per class |

### EvalSet and ClasswiseEvalSet

The evaluation framework uses nested data structures to organize search corpora and class representatives:

```mermaid
graph LR
    subgraph "EvalSet"
        A["`name: str`"]
        B["`search_corpus_df: DataFrame`"]
        C["`classwise_eval_sets: tuple`"]
    end
    
    subgraph "ClasswiseEvalSet"
        D["`class_name: str`"]
        E["`class_representatives_df: DataFrame`"]
        F["`search_corpus_mask: Series`"]
    end
    
    C --> D
    C --> E
    C --> F
```

**Sources:** [chirp/eval/eval_lib.py:278-290](), [chirp/eval/eval_lib.py:61-106]()

## Search Operations

The search system performs similarity-based retrieval using learned embeddings and configurable scoring functions.

### Search Workflow

```mermaid
graph TD
    A["`class_representatives_df`"] --> B["`create_species_query()`"]
    B --> C["`query_embeddings`"]
    D["`search_corpus_df`"] --> E["`corpus_embeddings`"]
    C --> F["`search_score()`"]
    E --> F
    F --> G["`scores_matrix`"]
    G --> H["`_make_species_scores_df()`"]
    H --> I["`species_scores_df`"]
    
    subgraph "Score Functions"
        J["`cosine_similarity()`"] --> F
        K["`create_averaged_query()`"] --> B
    end
```

The `search()` function performs matrix operations to compute similarity scores between all queries and search corpus embeddings efficiently.

**Sources:** [chirp/eval/eval_lib.py:658-718](), [chirp/eval/eval_lib.py:720-761](), [chirp/eval/eval_lib.py:857-899]()

## Metrics and Performance Evaluation

### Core Metrics

The evaluation system provides several key metrics for model assessment:

| Metric | Function | Description |
|--------|----------|-------------|
| ROC-AUC | `roc_auc()` | Area under ROC curve with macro/geometric averaging |
| Average Precision | `average_precision()` | Area under precision-recall curve |
| Class MAP | `cmap()` | Class-wise mean average precision |
| Generalized Mean Rank | `generalized_mean_rank()` | Ranking-based metric with variance |

### Metrics Computation Pipeline

```mermaid
graph TD
    A["`eval_set_results: Dict[str, DataFrame]`"] --> B["`compute_metrics()`"]
    B --> C["`species_scores: ndarray`"]
    B --> D["`species_labels: ndarray`"]
    B --> E["`label_mask: ndarray`"]
    
    C --> F["`metrics.roc_auc()`"]
    C --> G["`metrics.average_precision()`"]
    D --> F
    D --> G
    E --> F
    E --> G
    
    F --> H["`macro_roc_auc`"]
    G --> I["`average_precision`"]
    H --> J["`species_metric_results`"]
    I --> J
    J --> K["`write_results_to_csv()`"]
```

**Sources:** [chirp/eval/eval_lib.py:763-821](), [chirp/models/metrics.py:58-99](), [chirp/models/metrics.py:128-182]()

## Configuration System

### Evaluation Protocol Configuration

The evaluation system uses structured configuration to define protocols and datasets:

```python
# Example evaluation configuration structure
config.eval_set_specifications = {
    'ssw_xc_fg_4_seed1': EvalSetSpecification.v2_specification(
        location='ssw',
        corpus_type='xc_fg', 
        num_representatives_per_class=4
    )
}
```

### Dataset Configuration

Different dataset types require specific pipeline configurations:

| Dataset Type | Pipeline Operations |
|-------------|-------------------|
| `xc_class_reps` | `Slice()`, `OnlyKeep()`, `LabelsToString()` |
| `xc_downstream` | `ExtractStridedWindows()`, `OnlyKeep()`, `LabelsToString()` |
| `soundscapes_*` | `ExtractStridedWindows()`, `DenselyAnnotateWindows()`, `OnlyKeep()`, `LabelsToString()` |

**Sources:** [chirp/configs/eval_protocol_v2_base.py:75-294](), [chirp/configs/eval_protocol_v2_base.py:119-262]()

## Embedding Generation for Evaluation

The evaluation system generates embeddings for all datasets using the `get_embeddings()` function, which applies model callbacks to audio data:

```mermaid
graph LR
    A["`tf.data.Dataset`"] --> B["`get_embeddings()`"]
    B --> C["`model_callback`"]
    C --> D["`embedded_dataset`"]
    D --> E["`_create_embeddings_dataframe()`"]
    E --> F["`embeddings_df`"]
    
    subgraph "DataFrame Columns"
        G["`embedding: ndarray`"]
        H["`label: string`"]
        I["`bg_labels: string`"]
        J["`dataset_name: string`"]
        K["`recording_id: int`"]
        L["`segment_id: int`"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
```

**Sources:** [chirp/eval/eval_lib.py:319-351](), [chirp/eval/eval_lib.py:558-597]()

## Evaluation Execution

### Command Line Interface

The main evaluation script provides a command-line interface for running evaluations:

```bash
python -m chirp.eval.eval --config=path/to/eval_config.py
```

### Required Configuration Fields

The evaluation script requires specific configuration fields:

| Field | Type | Description |
|-------|------|-------------|
| `create_species_query` | `Callable` | Function to create query from representatives |
| `score_search` | `Callable` | Function to score query-corpus pairs |
| `sort_descending` | `bool` | Sort order for ranking metrics |
| `model_callback` | `Callable` | Model inference function |
| `batch_size` | `int` | Batch size for embedding generation |

**Sources:** [chirp/eval/eval.py:42-123](), [chirp/eval/eval.py:57-85]()

## Results Output

The evaluation system outputs results in CSV format with the following structure:

| Column | Description |
|--------|-------------|
| `eval_species` | Species identifier |
| `average_precision` | Average precision score |
| `roc_auc` | ROC-AUC score |
| `num_pos_match` | Number of positive examples |
| `num_neg_match` | Number of negative examples |
| `eval_set_name` | Evaluation set identifier |

**Sources:** [chirp/eval/eval_lib.py:823-851](), [chirp/eval/eval.py:31-38]()

---

