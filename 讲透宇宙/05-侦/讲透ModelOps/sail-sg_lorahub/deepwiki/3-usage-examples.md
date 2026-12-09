<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/lorahub · page 3 Usage Examples · fetched 2026-11-28 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.py](example.py)
- [reproduce_bbh.py](reproduce_bbh.py)

</details>



This document demonstrates practical applications of the LoRAHub system through two key scenarios: basic usage with date inference tasks and comprehensive evaluation on the Big-Bench Hard benchmark. The examples show how to use the core LoRAHub learning and inference algorithms in real-world scenarios.

For information about the core algorithms themselves, see [Core Algorithm](#2). For deployment in production environments, see [Deployment](#5).

## Basic Usage Example

The primary usage demonstration is provided in [example.py:1-234](), which implements a complete date inference task to show LoRAHub's two-stage learning process. This example uses a specific subset of reasoning tasks focused on temporal date calculations.

### Example Workflow

The basic usage follows a structured workflow that demonstrates both the learning and inference phases:

**Example Workflow - Date Inference Task**
```mermaid
graph TD
    Examples["get_examples_for_learning()"] --> Learning["lorahub_learning()"]
    Modules["get_lora_module_list()"] --> Learning
    Learning --> Weights["module_weights"]
    Learning --> Model["composed_model"]
    Learning --> Tokenizer["tokenizer"]
    
    TestData["get_examples_for_inference()"] --> Inference["lorahub_inference()"]
    Model --> Inference
    Tokenizer --> Inference
    Weights --> Inference
    
    Inference --> Predictions["predictions"]
    Inference --> Performance["task_accuracy"]
    
    Learning --> |"max_inference_step=40<br/>batch_size=5"| Learning
    Inference --> |"batch_size=10"| Inference
```

Sources: [example.py:190-234]()

### Learning Phase Configuration

The learning phase uses a carefully selected set of examples and modules:

| Component | Configuration | Code Reference |
|-----------|---------------|----------------|
| **Training Examples** | 5 date inference problems | [example.py:10-21]() |
| **LoRA Modules** | 20 randomly selected from pool | [example.py:182-187]() |
| **Optimization Steps** | 40 maximum iterations | [example.py:208]() |
| **Batch Size** | 5 examples per batch | [example.py:209]() |

The `get_lora_module_list()` function implements a simple random sampling strategy with a fixed seed for reproducibility:

```python
random.seed(42)
return random.sample(LORA_MODULE_NAMES, 20)
```

Sources: [example.py:182-187]()

### Inference Phase Evaluation  

The inference phase processes a substantially larger test set to evaluate the learned composition:

| Metric | Value | Description |
|--------|-------|-------------|
| **Test Examples** | 179 date inference problems | [example.py:24-179]() |
| **Batch Size** | 10 examples per inference batch | [example.py:225]() |
| **Output Format** | Multiple choice (A-F options) | [example.py:12-20]() |

**Data Flow in Basic Example**
```mermaid
graph LR
    subgraph "Learning Data"
        L1["5 training examples<br/>get_examples_for_learning()"]
        L2["20 LoRA modules<br/>LORA_MODULE_NAMES"]
    end
    
    subgraph "LoRAHub Learning"
        LA["lorahub_learning()<br/>algorithm.py"]
    end
    
    subgraph "Model Output"
        W["module_weights"]
        M["model"]
        T["tokenizer"]
    end
    
    subgraph "Inference Data"
        I1["179 test examples<br/>get_examples_for_inference()"]
    end
    
    subgraph "LoRAHub Inference"
        LI["lorahub_inference()<br/>algorithm.py"]
    end
    
    subgraph "Results"
        P["predictions"]
        A["accuracy"]
    end
    
    L1 --> LA
    L2 --> LA
    LA --> W
    LA --> M
    LA --> T
    
    I1 --> LI
    M --> LI
    T --> LI
    LI --> P
    LI --> A
```

Sources: [example.py:190-230]()

## Big-Bench Hard Evaluation

The [reproduce_bbh.py:1-119]() script implements comprehensive evaluation against the Big-Bench Hard benchmark, comparing LoRAHub against baseline FLAN-T5 models across multiple evaluation scenarios.

### Evaluation Methodology

The BBH evaluation implements three distinct evaluation strategies:

**BBH Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Dataset Preparation"
        Download["wget data_bbh.zip<br/>reproduce_bbh.py:110"]
        Unzip["unzip data_bbh.zip<br/>reproduce_bbh.py:112"]
    end
    
    subgraph "Evaluation Methods"
        ZS["evaluate_flan_results_zero_shot()<br/>reproduce_bbh.py:10-26"]
        FS["evaluate_flan_results_few_shot()<br/>reproduce_bbh.py:28-44"]
        LH["evaluate_lorahub_results_few_shot()<br/>reproduce_bbh.py:46-105"]
    end
    
    subgraph "Baselines"
        FLAN["google/flan-t5-large<br/>Zero-shot & Few-shot"]
    end
    
    subgraph "LoRAHub Approach"
        SEEDS["5 random seeds<br/>reproduce_bbh.py:76-77"]
        MODULES["20 random LoRA modules<br/>reproduce_bbh.py:80"]
        LEARN["lorahub_learning()<br/>reproduce_bbh.py:85-89"]
        INFER["lorahub_inference()<br/>reproduce_bbh.py:96-101"]
    end
    
    Download --> Unzip
    Unzip --> ZS
    Unzip --> FS  
    Unzip --> LH
    
    ZS --> FLAN
    FS --> FLAN
    
    LH --> SEEDS
    SEEDS --> MODULES
    MODULES --> LEARN
    LEARN --> INFER
```

Sources: [reproduce_bbh.py:107-119]()

### Multi-Seed Robustness Testing

The LoRAHub evaluation implements robust statistical testing using multiple random seeds:

| Parameter | Configuration | Purpose |
|-----------|---------------|---------|
| **Seeds** | 1, 2, 3, 4, 5 | Statistical robustness |
| **Examples per Task** | 5 learning examples | Few-shot learning |
| **Module Selection** | 20 random per seed | Composition diversity |
| **Optimization Steps** | 40 maximum | Learning convergence |

The evaluation process for each task follows this pattern:

```python
for seed in range(1, 6):
    random.seed(seed)
    modules = random.sample(LORA_MODULE_NAMES, 20)
    module_weights, model, tokenizer = lorahub_learning(...)
    _, task_acc = lorahub_inference(...)
    task_perf_list.append(task_acc)
```

Sources: [reproduce_bbh.py:76-102]()

### Dataset Structure

The BBH dataset follows a standardized format across all evaluation tasks:

**BBH Dataset Structure**
```mermaid
graph LR
    subgraph "data_bbh/"
        subgraph "task_name/"
            EX["example.jsonl<br/>Learning examples"]
            ZS["zero_shot.jsonl<br/>Test examples"]
            FS["few_shot.jsonl<br/>Few-shot examples"]
        end
    end
    
    subgraph "JSON Line Format"
        CTX["context: input text"]
        COMP["completion: expected output"]
    end
    
    EX --> CTX
    EX --> COMP
    ZS --> CTX
    ZS --> COMP
    FS --> CTX
    FS --> COMP
```

Sources: [reproduce_bbh.py:16-19](), [reproduce_bbh.py:34-37](), [reproduce_bbh.py:54-57]()

### Performance Reporting

The evaluation system calculates comprehensive performance metrics:

```python
avg_perf = sum(task_perf_list) / len(task_perf_list)
max_perf = max(task_perf_list)
print("average perf:", avg_perf, "best perf:", max_perf)
```

This provides both central tendency (average across seeds) and best-case performance (maximum across seeds) for each task, enabling robust comparison against baseline methods.

Sources: [reproduce_bbh.py:103-104]()

---

