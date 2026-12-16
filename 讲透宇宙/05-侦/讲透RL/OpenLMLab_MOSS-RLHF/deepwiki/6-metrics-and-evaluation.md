<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 6 Metrics and Evaluation · fetched 2026-12-07 -->

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metric.py](metric.py)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive overview of the metrics and evaluation methods used within the MOSS-RLHF system. It covers the metrics implementation, collection mechanisms, and how they're utilized during model training and evaluation processes. For information about the training pipelines themselves, see [Training Pipelines](#3).

## 1. Metrics Framework

MOSS-RLHF implements a flexible metrics framework that enables tracking of model performance during both reward model training and PPO-based policy optimization.

```mermaid
graph TD
    subgraph "Metrics Hierarchy"
        M["Metric"] --> |"Base class"| MM["MeanMetric"]
        M --> |"Base class"| SM["SumMetric"]
        M --> |"Base class"| RM["RealtimeMetric"]
        MM --> |"Specialized"| PPL["PPLMetric"]
    end
    
    subgraph "Metrics Management"
        MC["Metrics Container"] --> M1["Metric 1"]
        MC --> M2["Metric 2"]
        MC --> M3["Metric 3"]
        MC --> |"Manages"| TL["TensorBoard Logging"]
        MC --> |"Handles"| DM["Distributed Metrics"]
    end

    subgraph "Key Operations"
        KO1["add()"]
        KO2["val()"]
        KO3["reset()"]
        KO4["all_gather_metrics()"]
        KO5["write_tensorboard()"]
    end
```

Sources: [metric.py:7-107]()

### 1.1 Base Metric Classes

The metrics system is built around several core metric classes:

| Metric Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `Metric` | Abstract base class defining the interface | `add()`, `val()`, `reset()` |
| `MeanMetric` | Computes average of values | `add()`, `many()`, `val()` |
| `SumMetric` | Accumulates sum of values | `add()`, `many()`, `val()` |
| `RealtimeMetric` | Tracks most recent value | `add()`, `val()` |
| `PPLMetric` | Calculates perplexity (exp of mean loss) | `val()` |

Sources: [metric.py:7-107]()

### 1.2 Metrics Container

The `Metrics` class serves as a container that manages multiple metric objects and handles distributed metrics calculation, logging, and visualization.

```mermaid
classDiagram
    class Metrics {
        +Dict metrics
        +String mode
        +Dict opt
        +Accelerator accelerator
        +SummaryWriter tb_writer
        +create_metric(metric_name, metric_obj)
        +record_metric(metric_name, val)
        +record_metric_many(metric_name, vals, counts)
        +reset(no_reset)
        +all_gather_metrics()
        +write_tensorboard(global_step, gathered_metrics)
        +display(global_step, data_size, gathered_metrics)
        +flush()
    }
    
    class Metric {
        +add(val)
        +val()
        +reset()
        +compute(val)
    }
    
    Metrics *-- Metric : contains
```

Sources: [metric.py:109-184]()

## 2. PPO Training Metrics

During PPO training, the system tracks several key metrics to evaluate the performance and convergence of the policy model.

```mermaid
graph TD
    subgraph "PPO Training Metrics"
        RM["Reward Model Score"] --> RW["Reward Mean"]
        KL["KL Divergence"] --> KP["KL Penalty"]
        LP["Length Penalty"]
        PL["Policy Loss"]
        VL["Value Loss"]
        PPL["Perplexity"]
        ENT["Policy Entropy"]
    end
    
    subgraph "Metric Collection Points"
        GEN["Generation Step"] --> RM
        GEN --> LP
        OPT["Optimization Step"] --> VL
        OPT --> PL
        OPT --> KL
        OPT --> PPL
        OPT --> ENT
    end
    
    subgraph "Visualization"
        TB["TensorBoard"]
        LOG["Console Logs"]
    end
    
    RM --> TB
    KL --> TB
    LP --> TB
    PL --> TB
    VL --> TB
    PPL --> TB
    ENT --> TB
    
    TB --> LOG
```

Sources: [train_ppo.py:137-190](), [metric.py:155-184]()

### 2.1 Key Training Metrics

The following metrics are particularly important for monitoring PPO training:

1. **Reward Model Score**: Output from the reward model indicating the quality of generated responses.
2. **KL Divergence**: Measures how much the policy model diverges from the reference model.
3. **Policy Loss**: The combined PPO objective that includes rewards and KL penalties.
4. **Value Loss**: Error in value function approximation.
5. **Perplexity**: Exponential of the average negative log-likelihood, measuring model fluency.

Sources: [train_ppo.py:50-110]()

### 2.2 Reward Metrics

The reward calculation is a critical component, with multiple factors contributing to the overall reward signal:

```mermaid
graph LR
    subgraph "Reward Calculation"
        RM["Reward Model"] --> |"Raw Score"| RS["Raw Reward"]
        RS --> |"Normalization"| NR["Normalized Reward"]
        REF["Reference Model"] --> |"Log Probs"| KLD["KL Divergence"]
        KLD --> |"KL Penalty"| PKL["Penalized KL"]
        NR --> FR["Final Reward"]
        PKL --> |"Subtraction"| FR
        LP["Length Penalty"] --> |"Adjustment"| FR
    end
```

Sources: [train_ppo.py:63-95](), [utils.py:128-141]()

## 3. Distributed Metrics Calculation

MOSS-RLHF supports distributed training, with specialized handling for metrics aggregation across multiple processes.

```mermaid
graph TD
    subgraph "Process 1"
        M1["Local Metrics"]
    end
    
    subgraph "Process 2"
        M2["Local Metrics"]
    end
    
    subgraph "Process N"
        MN["Local Metrics"]
    end
    
    M1 --> |"gather"| GM["Global Metrics"]
    M2 --> |"gather"| GM
    MN --> |"gather"| GM
    
    GM --> |"mean/sum"| FM["Final Metrics"]
    FM --> TB["TensorBoard"]
    FM --> CL["Console Logs"]
```

Key functions for distributed metrics:

1. `all_gather_metrics()`: Gathers metrics from all processes and computes the mean or sum.
2. `get_global_statistics()`: Computes element-wise mean and variance of tensors across processes.
3. `whiten()`: Normalizes values across distributed processes.

Sources: [metric.py:138-153](), [utils.py:70-86](), [utils.py:128-141]()

## 4. Metrics Visualization and Logging

MOSS-RLHF provides two primary methods for visualizing and tracking metrics:

1. **TensorBoard Integration**: Metrics are automatically logged to TensorBoard with appropriate tags.
2. **Console Logging**: Key metrics are displayed in the console during training.

```mermaid
graph TD
    M["Metrics"] --> |"write_tensorboard()"| TB["TensorBoard Writer"]
    M --> |"display()"| CL["Console Logs"]
    TB --> VIZ["Visualization"]
    
    subgraph "TensorBoard Metrics"
        RM["Reward"]
        KL["KL Divergence"]
        PL["Policy Loss"]
        VL["Value Loss"]
        PPL["Perplexity"]
        LR["Learning Rate"]
    end
    
    TB --> RM
    TB --> KL
    TB --> PL
    TB --> VL
    TB --> PPL
    TB --> LR
```

Sources: [metric.py:155-184]()

## 5. Normalization and Statistical Utilities

MOSS-RLHF implements several statistical utilities for metrics normalization and processing:

### 5.1 Running Moments

The `RunningMoments` class tracks the running mean and standard deviation of data streams, useful for normalizing rewards during training.

```mermaid
classDiagram
    class RunningMoments {
        +float mean
        +float std
        +float var
        +float count
        +Accelerator accelerator
        +update(xs)
    }
```

Sources: [utils.py:88-125]()

### 5.2 Whitening Function

The `whiten` function normalizes values across distributed processes, ensuring consistent reward scaling:

```
whiten(xs, mask, shift_mean, accelerator)
```

Sources: [utils.py:128-141]()

## 6. Metrics Implementation Details

The metrics system is designed to be flexible and extensible, with several implementation details worth noting:

1. **Metric Aggregation**: Metrics can be combined using the `__add__` operator, facilitating aggregation across batches.
2. **Distributed Awareness**: The system is aware of distributed training and handles metric synchronization automatically.
3. **Custom Computation**: Metrics can implement custom `compute` methods to transform values before recording.

Sources: [metric.py:7-28](), [metric.py:56-57](), [metric.py:75-76](), [metric.py:95-96](), [metric.py:105-106]()

## 7. Evaluation Methods

In addition to training metrics, MOSS-RLHF employs several evaluation methods:

### 7.1 Generation Evaluation

During policy model training, the system evaluates generation quality using:

1. **Reward Model Scores**: Assessing the quality of generated responses.
2. **Perplexity**: Measuring the fluency of generated text.
3. **KL Divergence**: Ensuring the policy doesn't deviate too far from the reference model.

Sources: [train_ppo.py:41-110]()

### 7.2 Inference Utilities

The system includes utilities for text generation and evaluation, such as:

1. **Nucleus Sampling**: Implemented in `top_p_logits` for controlled text generation.
2. **Log Probability Calculation**: Using `logprobs_from_logits` to compute token probabilities.
3. **Entropy Calculation**: Through `get_category_distribution_entropy` to measure uncertainty.

Sources: [utils.py:143-174]()

## Summary

The metrics and evaluation system in MOSS-RLHF provides comprehensive tracking of model performance throughout the training process. It supports distributed training environments, offers visualization through TensorBoard, and implements specialized metrics for reinforcement learning from human feedback. The system's modular design allows for easy extension with new metric types and evaluation methods.

---

