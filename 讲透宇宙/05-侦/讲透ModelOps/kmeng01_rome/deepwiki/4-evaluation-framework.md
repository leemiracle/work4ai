<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/rome · page 4 Evaluation Framework · fetched 2026-11-28 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/evaluate.py](experiments/evaluate.py)

</details>



## Purpose and Scope

The Evaluation Framework provides a comprehensive system for comparing different model editing methods on standardized benchmarks. This framework enables systematic evaluation of ROME against baseline methods including fine-tuning, MEND, Knowledge Editor, and Knowledge Neurons approaches. The system handles dataset loading, algorithm execution, metric computation, and result persistence across multiple editing methods and evaluation datasets.

For details on specific baseline methods, see [Baseline Methods](#5). For result analysis and visualization, see [Result Analysis](#4.1) and [Visualization Tools](#4.2).

## System Architecture

The evaluation framework is centered around [experiments/evaluate.py]() and consists of several key components: algorithm registration, dataset management, evaluation execution, and result persistence.

### Evaluation Pipeline Overview

```mermaid
graph TD
    CLI["Command Line Interface<br/>argparse"] --> MAIN["main()"]
    MAIN --> ALG_DICT["ALG_DICT<br/>Algorithm Registry"]
    MAIN --> DS_DICT["DS_DICT<br/>Dataset Registry"]
    MAIN --> MODEL_LOAD["Model Loading<br/>AutoModelForCausalLM"]
    
    ALG_DICT --> PARAMS_CLASS["params_class<br/>Hyperparameter Class"]
    ALG_DICT --> APPLY_ALGO["apply_algo<br/>Editing Function"]
    
    DS_DICT --> DS_CLASS["ds_class<br/>Dataset Class"]
    DS_DICT --> DS_EVAL["ds_eval_method<br/>Evaluation Function"]
    
    MODEL_LOAD --> EVAL_LOOP["Evaluation Loop<br/>for record in ds"]
    PARAMS_CLASS --> EVAL_LOOP
    DS_CLASS --> EVAL_LOOP
    
    EVAL_LOOP --> APPLY_EDIT["Apply Edit<br/>apply_algo()"]
    EVAL_LOOP --> COMPUTE_METRICS["Compute Metrics<br/>ds_eval_method()"]
    EVAL_LOOP --> SAVE_RESULTS["Save Results<br/>case_*.json"]
    
    APPLY_EDIT --> EXEC_TIME["Execution Time<br/>Measurement"]
    COMPUTE_METRICS --> POST_METRICS["Post-edit Metrics"]
    COMPUTE_METRICS --> PRE_METRICS["Pre-edit Metrics"]
    
    EXEC_TIME --> SAVE_RESULTS
    POST_METRICS --> SAVE_RESULTS
    PRE_METRICS --> SAVE_RESULTS
```

*Sources: [experiments/evaluate.py:1-221]()*

## Algorithm Registration System

The framework uses `ALG_DICT` to register editing algorithms with their corresponding hyperparameter classes and application functions.

### Algorithm Dictionary Structure

```mermaid
graph LR
    ALG_DICT["ALG_DICT"] --> ROME_ENTRY["'ROME'"]
    ALG_DICT --> FT_ENTRY["'FT'"]
    ALG_DICT --> KN_ENTRY["'KN'"]
    ALG_DICT --> MEND_ENTRY["'MEND'"]
    ALG_DICT --> KE_ENTRY["'KE'"]
    
    ROME_ENTRY --> ROME_TUPLE["(ROMEHyperParams,<br/>apply_rome_to_model)"]
    FT_ENTRY --> FT_TUPLE["(FTHyperParams,<br/>apply_ft_to_model)"]
    KN_ENTRY --> KN_TUPLE["(KNHyperParams,<br/>apply_kn_to_model)"]
    MEND_ENTRY --> MEND_TUPLE["(MENDHyperParams,<br/>MendRewriteExecutor().apply_to_model)"]
    KE_ENTRY --> KE_TUPLE["(EFKHyperParams,<br/>EfkRewriteExecutor().apply_to_model)"]
    
    ROME_TUPLE --> HPARAM_CLASS["Hyperparameter<br/>Class"]
    ROME_TUPLE --> APPLY_FUNC["Application<br/>Function"]
```

The algorithm selection occurs at runtime using `params_class, apply_algo = ALG_DICT[alg_name]` [experiments/evaluate.py:53]().

*Sources: [experiments/evaluate.py:27-33]()*

## Dataset Management System

The `DS_DICT` registry maps dataset names to their corresponding dataset classes and evaluation methods.

### Dataset Registry Structure

| Dataset Key | Dataset Class | Evaluation Method |
|-------------|---------------|-------------------|
| `"cf"` | `CounterFactDataset` | `compute_rewrite_quality_counterfact` |
| `"zsre"` | `MENDQADataset` | `compute_rewrite_quality_zsre` |

The dataset selection uses `ds_class, ds_eval_method = DS_DICT[ds_name]` [experiments/evaluate.py:101]() followed by dataset instantiation with `ds = ds_class(DATA_DIR, size=dataset_size_limit, tok=tok)` [experiments/evaluate.py:102]().

*Sources: [experiments/evaluate.py:35-38]()*

## Evaluation Process

### Main Evaluation Loop

The core evaluation process iterates through dataset records and applies the selected editing algorithm to each case:

```mermaid
graph TD
    DATASET["Dataset Records<br/>for record in ds"] --> CASE_ID["Extract case_id"]
    CASE_ID --> CHECK_EXISTS["Check if<br/>case_result_path.exists()"]
    
    CHECK_EXISTS -->|"No"| START_TIME["Record start time"]
    CHECK_EXISTS -->|"Yes"| SKIP["Skip processed case"]
    
    START_TIME --> APPLY_ALGO["apply_algo(model, tok,<br/>[record['requested_rewrite']],<br/>hparams, ...)"]
    APPLY_ALGO --> EXEC_TIME["Calculate exec_time"]
    EXEC_TIME --> POST_EVAL["Post-edit evaluation<br/>ds_eval_method(edited_model, ...)"]
    
    POST_EVAL --> RESTORE_WEIGHTS["Restore original weights<br/>nethook.get_parameter()"]
    RESTORE_WEIGHTS --> PRE_EVAL["Pre-edit evaluation<br/>ds_eval_method(model, ...)"]
    
    PRE_EVAL --> BUILD_METRICS["Build metrics dict<br/>{case_id, requested_rewrite,<br/>time, post, pre}"]
    BUILD_METRICS --> SAVE_JSON["Save to<br/>case_{case_id}.json"]
    
    SAVE_JSON --> DATASET
    SKIP --> DATASET
```

*Sources: [experiments/evaluate.py:104-147]()*

### Memory Management

The framework includes memory conservation options controlled by the `conserve_memory` parameter. When enabled, original model weights are stored on CPU rather than GPU:

```python
args_conserve_memory = (
    dict(return_orig_weights_device=("cpu" if conserve_memory else "cuda"))
    if conserve_memory
    else dict()
)
```

*Sources: [experiments/evaluate.py:111-115]()*

## Results and Metrics

### Result Structure

Each evaluation case produces a JSON file with the following structure:

| Field | Description |
|-------|-------------|
| `case_id` | Unique identifier for the test case |
| `requested_rewrite` | The edit request being evaluated |
| `time` | Execution time for the editing algorithm |
| `post` | Metrics computed after applying the edit |
| `pre` | Metrics computed before applying the edit (baseline) |

### Output Directory Structure

Results are organized hierarchically:
```
results/
├── {alg_name}/
│   ├── run_000/
│   │   ├── params.json
│   │   ├── case_0.json
│   │   ├── case_1.json
│   │   └── ...
│   ├── run_001/
│   └── ...
```

The run directory is determined automatically [experiments/evaluate.py:62-73]() or can be continued from a previous run using the `continue_from_run` parameter.

*Sources: [experiments/evaluate.py:130-146]()*

## Configuration Options

### Command Line Interface

The evaluation framework accepts several configuration parameters:

| Parameter | Choices/Type | Description |
|-----------|--------------|-------------|
| `--alg_name` | `["ROME", "FT", "KN", "MEND", "KE"]` | Editing algorithm to use |
| `--model_name` | `["gpt2-medium", "gpt2-large", "gpt2-xl", "EleutherAI/gpt-j-6B"]` | Model to edit |
| `--hparams_fname` | `str` | Hyperparameters file name |
| `--ds_name` | `["cf", "zsre"]` | Dataset for evaluation |
| `--dataset_size_limit` | `int` | Truncate dataset to first n records |
| `--skip_generation_tests` | `bool` | Skip slow generation tests |
| `--conserve_memory` | `bool` | Reduce memory usage during evaluation |
| `--continue_from_run` | `str` | Continue from existing run ID |

### Hyperparameter Loading

Hyperparameters are loaded from JSON files located in `HPARAMS_DIR / alg_name / hparams_fname` [experiments/evaluate.py:80]() and instantiated using the algorithm-specific parameter class via `params_class.from_json(params_path)` [experiments/evaluate.py:82]().

*Sources: [experiments/evaluate.py:152-209]()*

## Supporting Components

### Additional Evaluation Data

The framework loads supporting data for comprehensive evaluation:
- `AttributeSnippets`: For generation quality assessment
- `get_tfidf_vectorizer`: For text similarity measurements

These components are conditionally loaded unless `skip_generation_tests` is enabled [experiments/evaluate.py:98-99]().

### Model and Tokenizer Setup

Models are loaded using HuggingFace transformers with automatic CUDA placement:
```python
model = AutoModelForCausalLM.from_pretrained(model_name).cuda()
tok = AutoTokenizer.from_pretrained(model_name)
tok.pad_token = tok.eos_token
```

*Sources: [experiments/evaluate.py:87-95]()*

---

