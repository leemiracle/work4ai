<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · page 6 Benchmarking and Evaluation · fetched 2026-11-22 -->

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/eval.py](benchmark/eval.py)
- [benchmark/infinitebench_eval.py](benchmark/infinitebench_eval.py)
- [benchmark/merge.py](benchmark/merge.py)
- [benchmark/pred.py](benchmark/pred.py)
- [scripts/multiprocessing-benchmark.sh](scripts/multiprocessing-benchmark.sh)

</details>



This document covers InfLLM's comprehensive evaluation system for testing model performance on long-context tasks. The benchmarking pipeline supports both LongBench and InfiniteBench datasets, provides distributed evaluation capabilities, and implements specialized scoring metrics for infinite-context scenarios.

For information about the core prediction interface and model integration, see [Model Integration](#4). For details about chat-based evaluation, see [Chat Interface](#5.1).

## Overview

The benchmarking system consists of three main components: a prediction pipeline that generates model outputs, a distributed evaluation system for multi-GPU processing, and comprehensive scoring functions for both standard and infinite-context tasks.

**Prediction Pipeline Architecture**

```mermaid
graph TB
    subgraph "pred.py"
        parse_args["parse_args()"]
        get_model_and_tokenizer["get_model_and_tokenizer()"]
        load_infinite_bench["load_infinite_bench()"]
        get_pred["get_pred()"]
        post_process["post_process()"]
        build_chat["build_chat()"]
    end
    
    subgraph "Configuration"
        config_path["config_path"]
        dataset2prompt["dataset2prompt.json"]
        dataset2maxlen["dataset2maxlen.json"]
    end
    
    subgraph "Data Loading"
        longbench_data["LongBench datasets"]
        infinitebench_data["InfiniteBench datasets"]
        load_from_disk["load_from_disk()"]
    end
    
    subgraph "Model Integration"
        patch_hf["patch_hf()"]
        patch_model_center["patch_model_center()"]
        GreedySearch["GreedySearch"]
    end
    
    config_path --> parse_args
    parse_args --> get_model_and_tokenizer
    get_model_and_tokenizer --> patch_hf
    get_model_and_tokenizer --> patch_model_center
    
    dataset2prompt --> get_pred
    dataset2maxlen --> get_pred
    
    longbench_data --> load_from_disk
    infinitebench_data --> load_infinite_bench
    load_from_disk --> get_pred
    load_infinite_bench --> get_pred
    
    patch_hf --> GreedySearch
    patch_model_center --> GreedySearch
    GreedySearch --> get_pred
    
    get_pred --> build_chat
    build_chat --> post_process
```

Sources: [benchmark/pred.py:1-341]()

**Distributed Evaluation Workflow**

```mermaid
graph LR
    subgraph "multiprocessing-benchmark.sh"
        world_size["world_size"]
        rank_loop["for rank in 0..world_size"]
        cuda_devices["CUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "Parallel Workers"
        worker0["Worker 0<br/>pred.py --rank 0"]
        worker1["Worker 1<br/>pred.py --rank 1"]
        workerN["Worker N<br/>pred.py --rank N"]
    end
    
    subgraph "Result Processing"
        partial_results["dataset.jsonl_0<br/>dataset.jsonl_1<br/>dataset.jsonl_N"]
        merge_py["merge.py"]
        eval_py["eval.py"]
        final_result["result.json"]
    end
    
    world_size --> rank_loop
    rank_loop --> cuda_devices
    cuda_devices --> worker0
    cuda_devices --> worker1
    cuda_devices --> workerN
    
    worker0 --> partial_results
    worker1 --> partial_results
    workerN --> partial_results
    
    partial_results --> merge_py
    merge_py --> eval_py
    eval_py --> final_result
```

Sources: [scripts/multiprocessing-benchmark.sh:55-73](), [benchmark/merge.py:16-41]()

## Prediction Pipeline

The core prediction pipeline is implemented in `pred.py` and handles model loading, data processing, and output generation for both LongBench and InfiniteBench datasets.

### Configuration Management

The system uses YAML configuration files and JSON mappings to define model parameters and dataset-specific settings:

| Configuration File | Purpose |
|-------------------|---------|
| `config_path` | Model configuration (YAML) |
| `dataset2prompt.json` | Prompt templates for each dataset |
| `dataset2maxlen.json` | Maximum generation length per dataset |

The `parse_args()` function [benchmark/pred.py:12-40]() merges command-line arguments with configuration files using OmegaConf, supporting both standard arguments and CLI overrides.

### Model Loading and Patching

The `get_model_and_tokenizer()` function [benchmark/pred.py:43-57]() supports two model loading paths:

- **HuggingFace Models**: Uses `AutoModelForCausalLM` and applies `patch_hf()` for InfLLM integration
- **ModelCenter Models**: Uses BMTrain for distributed loading and applies `patch_model_center()`

Both paths integrate with InfLLM's attention mechanisms through the patching system documented in [HuggingFace Model Patching](#4.1).

### Dataset Loading

The system handles two benchmark suites with different loading mechanisms:

**LongBench Datasets**: Loaded using `load_from_disk()` from the HuggingFace datasets library [benchmark/pred.py:314-316]()

**InfiniteBench Datasets**: Loaded through `load_infinite_bench()` [benchmark/pred.py:81-185]() which processes JSONL files and creates task-specific data structures:

```mermaid
graph TB
    subgraph "InfiniteBench Tasks"
        code_tasks["Code Tasks<br/>code_run, code_debug"]
        longbook_tasks["LongBook Tasks<br/>longbook_qa_eng, longbook_choice_eng"]
        math_tasks["Math Tasks<br/>math_find, math_calc"]
        retrieval_tasks["Retrieval Tasks<br/>kv_retrieval, passkey"]
        dialogue_tasks["Dialogue Tasks<br/>longdialogue_qa_eng"]
    end
    
    subgraph "Data Processing"
        jsonl_files["*.jsonl files"]
        get_answer["get_answer()"]
        task_instances["Task instances with context"]
    end
    
    jsonl_files --> code_tasks
    jsonl_files --> longbook_tasks
    jsonl_files --> math_tasks
    jsonl_files --> retrieval_tasks
    jsonl_files --> dialogue_tasks
    
    code_tasks --> get_answer
    longbook_tasks --> get_answer
    math_tasks --> get_answer
    retrieval_tasks --> get_answer
    dialogue_tasks --> get_answer
    
    get_answer --> task_instances
```

Sources: [benchmark/pred.py:81-185]()

### Text Generation

The `get_pred()` function [benchmark/pred.py:196-280]() orchestrates the prediction process:

1. **Prompt Building**: Uses `build_chat()` [benchmark/pred.py:60-79]() for chat models or direct prompts
2. **Tokenization**: Handles special tokens and truncation strategies
3. **Generation**: Uses `GreedySearch` class for consistent generation
4. **Post-processing**: Applies model-specific and dataset-specific cleaning via `post_process()` [benchmark/pred.py:187-194]()

The function supports distributed processing by slicing data based on `rank` and `world_size` parameters [benchmark/pred.py:206-207]().

Sources: [benchmark/pred.py:196-280]()

## Distributed Evaluation

The distributed evaluation system enables efficient processing across multiple GPUs using a coordinator script and result merging.

### Multi-GPU Coordination

The `multiprocessing-benchmark.sh` script [scripts/multiprocessing-benchmark.sh:55-65]() spawns parallel workers:

```bash
for ((rank=0; rank < $world_size; ++rank))
do
    CUDA_VISIBLE_DEVICES=${rank} python benchmark/pred.py \
    --world_size ${world_size} \
    --rank ${rank} &
done
```

Each worker processes a subset of the data and outputs results to `dataset.jsonl_{rank}` files.

### Result Merging

The `merge.py` script [benchmark/merge.py:16-41]() consolidates distributed results:

1. **File Collection**: Reads all `dataset.jsonl_{rank}` files for each dataset
2. **Concatenation**: Combines lines from all worker files
3. **Cleanup**: Removes individual rank files after merging

This ensures seamless transition from distributed prediction to centralized evaluation.

Sources: [scripts/multiprocessing-benchmark.sh:55-73](), [benchmark/merge.py:16-41]()

## Evaluation Metrics

The evaluation system implements comprehensive scoring functions for both standard and infinite-context benchmarks through two main modules.

### LongBench Metrics

The `eval.py` module [benchmark/eval.py:36-79]() maps datasets to appropriate scoring functions:

| Dataset Category | Metric Function | Purpose |
|-----------------|----------------|---------|
| QA Tasks | `qa_f1_score`, `qa_f1_zh_score` | F1 score for question answering |
| Summarization | `rouge_score`, `rouge_zh_score` | ROUGE scores for summaries |
| Classification | `classification_score` | Accuracy for classification |
| Retrieval | `retrieval_score`, `retrieval_zh_score` | Retrieval accuracy |
| Code | `code_sim_score` | Code similarity metrics |

### InfiniteBench Metrics

The `infinitebench_eval.py` module [benchmark/infinitebench_eval.py:373-401]() provides specialized scoring for infinite-context tasks:

**Task-Specific Scoring Functions**

```mermaid
graph TB
    subgraph "Retrieval Tasks"
        kv_retrieval["get_score_one_kv_retrieval()"]
        passkey["get_score_one_passkey()"] 
        number_string["get_score_one_number_string()"]
    end
    
    subgraph "Code Tasks"
        code_run["get_score_one_code_run()"]
        code_debug["get_score_one_code_debug()"]
    end
    
    subgraph "LongBook Tasks"
        longbook_qa["get_score_one_longbook_qa_eng()"]
        longbook_choice["get_score_one_longbook_choice_eng()"]
        longbook_sum["get_score_one_longbook_sum_eng()"]
        longbook_qa_chn["get_score_one_longbook_qa_chn()"]
    end
    
    subgraph "Math Tasks"
        math_find["get_score_one_math_find()"]
        math_calc["get_score_one_math_calc()"]
    end
    
    subgraph "Dialogue Tasks"
        longdialogue["get_score_one_longdialogue_qa_eng()"]
    end
    
    subgraph "Core Scoring"
        get_score_one["get_score_one()"]
        NAME_TO_SCORE_GETTER["NAME_TO_SCORE_GETTER mapping"]
    end
    
    kv_retrieval --> get_score_one
    passkey --> get_score_one
    number_string --> get_score_one
    code_run --> get_score_one
    code_debug --> get_score_one
    longbook_qa --> get_score_one
    longbook_choice --> get_score_one
    longbook_sum --> get_score_one
    longbook_qa_chn --> get_score_one
    math_find --> get_score_one
    math_calc --> get_score_one
    longdialogue --> get_score_one
    
    get_score_one --> NAME_TO_SCORE_GETTER
```

Sources: [benchmark/infinitebench_eval.py:373-401]()

### Scoring Pipeline

The main evaluation process in `eval.py` [benchmark/eval.py:113-122]() follows this workflow:

1. **File Processing**: Iterates through all `.jsonl` files in the output directory
2. **Data Extraction**: Extracts predictions, answers, and metadata from each line
3. **Score Calculation**: Applies appropriate metric function via `calc_score()` [benchmark/eval.py:105-111]()
4. **Aggregation**: Computes average scores and handles special cases for specific datasets

The `scorer()` function [benchmark/eval.py:113-122]() handles dataset-specific preprocessing, such as extracting the first line for certain task types.

Sources: [benchmark/eval.py:113-161]()

## Configuration and Setup

The benchmarking system uses structured configuration files to manage dataset-specific parameters and model settings.

### Dataset Configuration Files

Two key JSON files define dataset-specific parameters:

**dataset2prompt.json** [benchmark/pred.py:296](): Contains prompt templates with placeholders for dataset fields
**dataset2maxlen.json** [benchmark/pred.py:297](): Specifies maximum generation length for each dataset

These files enable consistent evaluation across different models and ensure appropriate prompt formatting for each task type.

### Model Configuration

Model configurations are loaded via YAML files specified by `--config_path`. The system supports:

- **Standard HuggingFace Models**: Configuration for path, tokenizer, and InfLLM-specific parameters
- **ModelCenter Models**: Additional BMTrain distributed loading configuration
- **Chat Models**: Special handling for conversational model templates via `build_chat()` [benchmark/pred.py:60-79]()

### Command Line Interface

The system provides flexible command-line options for evaluation:

```bash
python benchmark/pred.py \
  --config_path configs/mistral.yaml \
  --output_dir_path results/ \
  --datasets "passkey,kv_retrieval,longbook_qa_eng" \
  --rank 0 \
  --world_size 4 \
  --verbose
```

Sources: [benchmark/pred.py:12-40](), [benchmark/pred.py:296-297]()

## Usage Workflow

The complete benchmarking workflow combines prediction generation, distributed processing, and comprehensive evaluation.

**End-to-End Benchmarking Process**

```mermaid
graph TD
    subgraph "Setup Phase"
        config_files["Configuration Files<br/>YAML + JSON"]
        datasets_prep["Dataset Preparation<br/>LongBench + InfiniteBench"]
        model_setup["Model Setup<br/>patch_hf() or patch_model_center()"]
    end
    
    subgraph "Prediction Phase"
        distributed_pred["Distributed Prediction<br/>multiprocessing-benchmark.sh"]
        rank_workers["Multiple pred.py Workers<br/>--rank 0,1,2...N"]
        partial_outputs["Partial Results<br/>dataset.jsonl_rank"]
    end
    
    subgraph "Consolidation Phase"
        merge_results["Result Merging<br/>merge.py"]
        combined_outputs["Combined Results<br/>dataset.jsonl"]
    end
    
    subgraph "Evaluation Phase"
        eval_script["Evaluation<br/>eval.py"]
        metric_computation["Metric Computation<br/>scorer() + calc_score()"]
        final_scores["Final Scores<br/>result.json"]
    end
    
    config_files --> model_setup
    datasets_prep --> distributed_pred
    model_setup --> distributed_pred
    
    distributed_pred --> rank_workers
    rank_workers --> partial_outputs
    
    partial_outputs --> merge_results
    merge_results --> combined_outputs
    
    combined_outputs --> eval_script
    eval_script --> metric_computation
    metric_computation --> final_scores
```

**Single Command Execution**

For simple evaluation, the multiprocessing script handles the entire pipeline:

```bash
bash scripts/multiprocessing-benchmark.sh \
  --world_size 4 \
  --config_path configs/mistral.yaml \
  --datasets "passkey,kv_retrieval,code_debug" \
  --output_dir_path benchmark/results
```

This automatically executes prediction, merging, and evaluation phases, producing final scores in `result.json`.

Sources: [scripts/multiprocessing-benchmark.sh:1-73](), [benchmark/eval.py:123-161]()

---

