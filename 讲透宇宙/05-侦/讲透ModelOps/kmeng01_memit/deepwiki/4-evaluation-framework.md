<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/memit · page 4 Evaluation Framework · fetched 2026-11-28 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



The Evaluation Framework in the MEMIT repository provides a standardized system for assessing and comparing different model editing algorithms. This framework enables systematic measurement of how successfully facts can be rewritten in transformer language models, while preserving the model's general capabilities. 

For information on the specific editing algorithms being evaluated, see [MEMIT: Mass-Editing Memory in a Transformer](#2) and [Model Analysis Tools](#3).

## Overview of the Evaluation System

The MEMIT Evaluation Framework is designed to measure how well different model editing techniques (like MEMIT, ROME, FT, and MEND) perform against standardized benchmarks. The framework systematically applies edits to language models, evaluates the quality of those edits using multiple metrics, and organizes the results for easy comparison.

```mermaid
flowchart TD
    A["Evaluation Framework"] --> B["evaluate.py"]
    A --> C["summarize.py"]
    
    B --> D["Model Loading"]
    B --> E["Dataset Loading"]
    B --> F["Algorithm Application"]
    B --> G["Metrics Computation"]
    B --> H["Results Storage"]
    
    C --> I["Results Aggregation"]
    C --> J["Statistical Analysis"]
    
    subgraph "Supported Algorithms"
        K["MEMIT"] 
        L["ROME"]
        M["FT"]
        N["MEND"]
    end
    
    subgraph "Supported Datasets"
        O["CounterFact (cf)"]
        P["MultiCounterFact (mcf)"]
        Q["zsRE (zsre)"]
    end
    
    K & L & M & N --> B
    O & P & Q --> B
```

Sources: [experiments/evaluate.py:40-198](), [README.md:49-73]()

## Core Components

The Evaluation Framework consists of several key components that work together to provide a comprehensive testing environment:

1. **Evaluation Runner (`evaluate.py`)**: The main script that executes the evaluation pipeline for any model editing method
2. **Results Summarizer (`summarize.py`)**: A tool for aggregating and analyzing results from multiple evaluation runs
3. **Dataset Interfaces**: Adapters for different fact-editing datasets
4. **Evaluation Metrics**: Functions that measure different aspects of edit quality
5. **Hyperparameter Management**: Infrastructure for loading and applying algorithm-specific parameters

### Algorithm-Dataset Compatibility

The framework supports multiple editing algorithms and datasets, with mappings defined in dictionary structures for easy lookup:

```mermaid
flowchart TD
    A["ALG_DICT"] --> B["MEMIT: MEMITHyperParams, apply_memit_to_model"]
    A --> C["ROME: ROMEHyperParams, apply_rome_to_model"] 
    A --> D["FT: FTHyperParams, apply_ft_to_model"]
    A --> E["MEND: MENDHyperParams, MendRewriteExecutor().apply_to_model"]
    
    F["DS_DICT"] --> G["mcf: MultiCounterFactDataset, compute_rewrite_quality_counterfact"]
    F --> H["cf: CounterFactDataset, compute_rewrite_quality_counterfact"]
    F --> I["zsre: MENDQADataset, compute_rewrite_quality_zsre"]
    
    J["main() function"] --> A
    J --> F
```

Sources: [experiments/evaluate.py:26-37]()

## Evaluation Workflow

The evaluation process follows a structured pipeline from loading models and datasets to storing results:

```mermaid
sequenceDiagram
    participant User
    participant evaluate.py as "evaluate.py"
    participant Model as "Transformer Model"
    participant Dataset as "Fact Dataset"
    participant Algorithm as "Editing Algorithm"
    participant Metrics as "Evaluation Metrics"
    participant FileSystem as "Results Storage"
    
    User->>evaluate.py: Run with algorithm and model params
    evaluate.py->>Model: Load model
    evaluate.py->>Dataset: Load dataset
    
    loop For each chunk of records
        evaluate.py->>Algorithm: Apply edits to model
        Algorithm->>Model: Update weights
        Note over Model: Temporary edited model
        
        loop For each edited record
            evaluate.py->>Metrics: Compute quality metrics
            Metrics->>Model: Test edited fact retrieval
            Metrics->>Model: Test generation quality
            Metrics->>Model: Test knowledge preservation
            Metrics->>evaluate.py: Return metrics
            evaluate.py->>FileSystem: Save case results (JSON)
        end
        
        evaluate.py->>Model: Restore original weights
    end
    
    User->>FileSystem: Access results
```

Sources: [experiments/evaluate.py:40-198](), [README.md:62-72]()

## Key Components in Detail

### 1. Main Evaluation Function

The core of the framework is the `main()` function in `evaluate.py`, which orchestrates the entire evaluation process:

1. It loads the appropriate algorithm, hyperparameters, model, and dataset
2. Creates a directory structure for storing results
3. Processes the dataset in chunks (supporting both single and multi-edit scenarios)
4. Applies the editing algorithm to the model
5. Evaluates the edited model on various metrics
6. Stores detailed results for each edit case

Sources: [experiments/evaluate.py:40-198]()

### 2. Results Organization

Results from each evaluation run are stored in a structured directory format:

```
results/
|__ ALGORITHM_NAME/
    |__ run_XXX/
        |__ params.json
        |__ NUM_edits-case_0.json
        |__ NUM_edits-case_1.json
        |__ ...
        |__ NUM_edits-case_N.json
```

Where:
- `ALGORITHM_NAME` is the editing method (e.g., MEMIT, ROME)
- `run_XXX` is a unique identifier for the evaluation run
- `params.json` contains the hyperparameters used
- Each case file contains detailed metrics for a specific edit

Sources: [README.md:62-72](), [experiments/evaluate.py:58-77]()

### 3. Command-line Interface

The framework is controlled through a comprehensive command-line interface with options for:

| Argument | Description | Default |
|----------|-------------|---------|
| `--alg_name` | Editing algorithm to use | Required |
| `--model_name` | Model to edit | Required |
| `--hparams_fname` | Hyperparameters file | Required |
| `--ds_name` | Dataset for evaluation | "mcf" |
| `--dataset_size_limit` | Max number of records to use | None |
| `--num_edits` | Number of simultaneous edits | 1 |
| `--skip_generation_tests` | Skip slow generation tests | False |
| `--generation_test_interval` | Interval for generation tests | 1 |
| `--conserve_memory` | Reduce memory usage | False |
| `--use_cache` | Use cached key-value pairs | False |
| `--continue_from_run` | Continue from previous run | None |

Sources: [experiments/evaluate.py:220-296](), [README.md:54-60]()

## Evaluation Metrics

The evaluation framework measures several aspects of edit quality through dataset-specific evaluation functions:

```mermaid
flowchart LR
    A["Evaluation Metrics"] --> B["Rewrite Success"]
    A --> C["Generation Quality"]
    A --> D["Knowledge Preservation"]
    
    B --> B1["Exact Match"]
    B --> B2["Probability Improvement"]
    
    C --> C1["Text Generation Tests"]
    C --> C2["Attribute Snippets"]
    
    D --> D1["Neighborhood Tests"]
    D --> D2["TF-IDF Similarity"]
    
    E["ds_eval_method"] --> F["compute_rewrite_quality_counterfact()"]
    E --> G["compute_rewrite_quality_zsre()"]
    
    F --> B & C & D
    G --> B & C & D
```

Sources: [experiments/evaluate.py:177-186](), [experiments/evaluate.py:34-36]()

### Dataset-specific Evaluation

Each dataset has its own evaluation function that determines how successful an edit was:

1. **CounterFact/MultiCounterFact**: Uses `compute_rewrite_quality_counterfact()` which tests:
   - Whether the model correctly predicts the new fact
   - Generation quality when prompted about the subject
   - Preservation of other knowledge

2. **zsRE Dataset**: Uses `compute_rewrite_quality_zsre()` with similar metrics tailored to the relation extraction format

The framework measures both the immediate success of the edit and broader impacts on model behavior.

Sources: [experiments/evaluate.py:34-36]()

## Results Analysis

After running evaluations, results can be analyzed using the `summarize.py` script:

```
python3 -m experiments.summarize --dir_name=ALGORITHM_NAME --runs=run_XXX,run_YYY
```

This script aggregates results across multiple edit cases and runs, providing summary statistics for each metric. It enables researchers to compare the performance of different editing algorithms or hyperparameter configurations.

Sources: [README.md:74-76]()

## Implementation Details

### Algorithm Registration

The framework maintains a registry of supported editing algorithms, each with its corresponding hyperparameter class and application function:

```python
ALG_DICT = {
    "MEMIT": (MEMITHyperParams, apply_memit_to_model),
    "ROME": (ROMEHyperParams, apply_rome_to_model),
    "FT": (FTHyperParams, apply_ft_to_model),
    "MEND": (MENDHyperParams, MendRewriteExecutor().apply_to_model),
}
```

Similarly, datasets are registered with their class and evaluation method:

```python
DS_DICT = {
    "mcf": (MultiCounterFactDataset, compute_rewrite_quality_counterfact),
    "cf": (CounterFactDataset, compute_rewrite_quality_counterfact),
    "zsre": (MENDQADataset, compute_rewrite_quality_zsre),
}
```

Sources: [experiments/evaluate.py:26-37]()

### Weight Management

The framework carefully manages model weights during evaluation:

1. Original weights are backed up before editing
2. The model is temporarily modified for evaluation
3. Original weights are restored after metrics are collected

This approach allows each edit to be evaluated independently from a clean state, preventing interference between different edits.

Sources: [experiments/evaluate.py:145-158](), [experiments/evaluate.py:193-196]()

### Memory Optimization

The framework includes several optimizations to manage memory usage, particularly important for large language models:

1. Optional weight backup to CPU instead of GPU
2. Optional caching of key-value pairs for ROME and MEMIT
3. Chunked processing of dataset records

Sources: [experiments/evaluate.py:137-143](), [experiments/evaluate.py:213-216]()

## Summary

The Evaluation Framework provides a standardized environment for assessing model editing algorithms. By maintaining consistent evaluation metrics and procedures across different methods, it enables fair comparisons between approaches like MEMIT, ROME, FT, and MEND. The framework's modular design supports multiple datasets and allows for easy integration of new evaluation metrics or editing techniques.

---

