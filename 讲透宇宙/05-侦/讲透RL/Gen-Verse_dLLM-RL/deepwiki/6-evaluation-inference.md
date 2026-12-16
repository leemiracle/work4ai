<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 6 Evaluation & Inference · fetched 2026-12-07 -->

# Evaluation & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



This document covers the evaluation and inference capabilities of the TraceRL framework, including model evaluation on benchmarks, generation strategies, and performance measurement. The evaluation system supports both single-node and distributed multi-node execution across different model architectures and task types.

For detailed information about configuring specific evaluation parameters, see [Evaluation Configurations](#4.3). For training-related processes, see [Training & Fine-tuning](#5).

## Overview

The evaluation system in TraceRL follows a structured pipeline that generates model responses, optionally executes code solutions, and calculates performance metrics. The framework supports evaluation on both mathematical reasoning tasks (MATH500, GSM8K, AIME2024) and coding benchmarks (HumanEval, MBPP, LiveCodeBench).

```mermaid
graph TD
    A["eval.py / multinode_eval.py"] --> B["Configuration Loading"]
    B --> C["Sample Generation"]
    C --> D{"Task Type"}
    D -->|"math"| E["Direct Evaluation"]
    D -->|"code"| F["Code Execution"]
    F --> G["execute.py"]
    G --> E
    E --> H["Reward Calculation"]
    H --> I["Performance Metrics"]
    
    subgraph "Model Support"
        J["sdar_sample.py"]
        K["dream_sample.py"] 
        L["llada_sample.py"]
    end
    
    C --> J
    C --> K
    C --> L
```

**Evaluation Pipeline Flow**

Sources: [eval.py:1-84](), [multinode_eval.py:1-196]()

## Evaluation Pipeline

The evaluation process consists of four main stages orchestrated by the main evaluation scripts:

### 1. Sample Generation

Model-specific sampling scripts generate responses using the configured generation strategy:

| Model Architecture | Sample Script | Configuration Key |
|-------------------|---------------|-------------------|
| TraDo/SDAR | `sdar_sample.py` | `model_base: "sdar"` |
| Dream/DiffuCoder | `dream_sample.py` | `model_base: "dream"` |
| LLaDA/MMaDA | `llada_sample.py` | `model_base: "llada"` |

The sampling process uses block diffusion generation with configurable parameters like `block_size`, `denoising_steps_per_block`, and `remasking_strategy`.

Sources: [eval.py:23-48](), [multinode_eval.py:88-111]()

### 2. Code Execution (Code Tasks Only)

For coding benchmarks, generated code solutions are executed in sandboxed environments:

```mermaid
graph LR
    A["Generated Code"] --> B["execute.py"]
    B --> C["Sandboxed Execution"]
    C --> D["Execution Results"]
    D --> E["Test Case Validation"]
    
    subgraph "Multi-node"
        F["Node 0: execute.py"]
        G["Node 1: execute.py"] 
        H["Node N: execute.py"]
        I["aggregate_data.py"]
    end
    
    F --> I
    G --> I
    H --> I
```

**Code Execution Pipeline**

Sources: [eval.py:60-68](), [multinode_eval.py:114-129]()

### 3. Data Aggregation (Multi-node Only)

In distributed evaluation, individual node results are collected and merged:

```mermaid
graph TD
    A["Node 0 Results"] --> D["aggregate_data.py"]
    B["Node 1 Results"] --> D
    C["Node N Results"] --> D
    D --> E["Merged Dataset"]
    E --> F["reward.py"]
```

**Multi-node Data Aggregation**

Sources: [multinode_eval.py:131-138]()

### 4. Reward Calculation

The final stage computes performance metrics and accuracy scores:

- **Math tasks**: Exact match comparison with ground truth answers
- **Code tasks**: Test case pass rate and execution success metrics

Sources: [eval.py:50-58](), [multinode_eval.py:141-148]()

## Configuration System

Evaluation behavior is controlled through YAML configuration files with the following structure:

```yaml
experiment:
  project: "sdar_eval"
  num_node: 1

model: "/abs/path/of/model"
model_base: "sdar"

dataset:
  eval_dataset: "MATH500"
  data_type: "math"

rollout:
  temperature: 1.0
  max_token: 2000
  block_size: 4
  remasking_strategy: "low_confidence_dynamic"
```

Key configuration parameters:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `eval_dataset` | Target benchmark | `"MATH500"`, `"HumanEval"`, `"GSM8K"` |
| `data_type` | Task category | `"math"`, `"code"` |
| `remasking_strategy` | Generation method | `"low_confidence_static"`, `"low_confidence_dynamic"` |
| `num_response_per_task` | Sampling count | `1`, `3`, `5` |

Sources: [configs/sdar_eval.yaml:1-37](), [configs/sdar_multinode_eval.yaml:1-45]()

## Orchestration Scripts

### Single-node Evaluation

The `eval.py` script provides simple orchestration for single-machine evaluation:

```mermaid
graph TD
    A["eval.py"] --> B["get_config()"]
    B --> C["sample(model_base)"]
    C --> D{"data_type == 'code'?"}
    D -->|"Yes"| E["execute()"]
    D -->|"No"| F["reward()"]
    E --> F
    
    subgraph "Script Selection"
        G["dream_sample.py"]
        H["llada_sample.py"] 
        I["sdar_sample.py"]
    end
    
    C --> G
    C --> H
    C --> I
```

**Single-node Evaluation Flow**

Sources: [eval.py:13-79]()

### Multi-node Evaluation

The `multinode_eval.py` script coordinates distributed evaluation across multiple machines:

```mermaid
graph TD
    A["multinode_eval.py"] --> B["init_hosts()"]
    B --> C["sample() - Distributed"]
    C --> D{"data_type == 'code'?"}
    D -->|"Yes"| E["execute() - Distributed"]
    D -->|"No"| F["aggregate()"]
    E --> F
    F --> G["reward() - Single Node"]
    
    subgraph "Environment Setup"
        H["make_init_bash()"]
        I["env_prefix()"]
        J["SSH Coordination"]
    end
    
    B --> H
    C --> I
    C --> J
```

**Multi-node Evaluation Coordination**

The multi-node system uses SSH-based coordination with environment variables `MLP_WORKER_{i}_HOST` to identify worker nodes.

Sources: [multinode_eval.py:70-185]()

## Generation Strategies

The framework supports multiple generation approaches optimized for different model architectures:

| Strategy | Description | Best For |
|----------|-------------|----------|
| `low_confidence_static` | Fixed token count per block | Consistent generation speed |
| `low_confidence_dynamic` | Adaptive based on confidence threshold | Quality-focused generation |
| Block diffusion | Iterative refinement with multiple denoising steps | Complex reasoning tasks |

Generation parameters like `temperature`, `top_p`, `top_k`, and `dynamic_threshold` control the sampling behavior during inference.

Sources: [configs/sdar_eval.yaml:31-32](), [configs/sdar_multinode_eval.yaml:39-40]()

## Performance Considerations

### Tensor Parallelism

For large models, tensor parallelism can be configured to distribute model weights across multiple GPUs:

```yaml
rollout:
  tensor_parallel_size: 8  # Distribute across 8 GPUs
  max_active: 64          # Reduce batch size if OOM
```

### Memory Management

The `max_active` parameter controls concurrent inference requests and should be tuned based on available GPU memory. For distributed setups, each node processes a subset of the evaluation dataset.

Sources: [configs/sdar_eval.yaml:22-23](), [configs/sdar_multinode_eval.yaml:30-31]()

For detailed information about specific evaluation configurations and sampling strategies, see [Model Evaluation](#6.1) and [Generation & Sampling Strategies](#6.2).

---

