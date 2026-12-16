<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · page 5 Optimization and Training · fetched 2026-11-24 -->

# Optimization and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamb_optimizer.py](lamb_optimizer.py)
- [optimization.py](optimization.py)
- [optimization_test.py](optimization_test.py)

</details>



This document details the optimization techniques and training methodologies used in the ALBERT model. It covers the learning rate scheduling, optimization algorithms, gradient handling, and training workflow implemented in the repository. For information on pre-training and fine-tuning processes specifically, see [Pre-training Pipeline](#3) and [Fine-tuning Systems](#4).

## Overview of Optimization System

The ALBERT repository provides a comprehensive optimization framework designed to efficiently train large language models. The optimization system focuses on two key aspects:

1. Learning rate scheduling with warmup and decay
2. Advanced optimizers (AdamW and LAMB) specialized for large batch training

The optimization components in ALBERT are designed to be compatible with both pre-training and fine-tuning phases, and are particularly optimized for TPU training.

```mermaid
flowchart TD
    subgraph "Optimization System"
        direction TB
        CreateOpt["create_optimizer()"] --> LRSchedule["Learning Rate Scheduling"]
        CreateOpt --> OptAlgo["Optimization Algorithms"]
        CreateOpt --> GradClip["Gradient Clipping"]
        
        LRSchedule --> Warmup["Linear Warmup"]
        LRSchedule --> Decay["Polynomial Decay"]
        
        OptAlgo --> AdamW["AdamWeightDecayOptimizer"]
        OptAlgo --> LAMB["LAMBOptimizer"]
        
        AdamW --> WeightDecay["Weight Decay"]
        LAMB --> WeightDecay
        LAMB --> LayerAdapt["Layer-wise Adaptation"]
    end
    
    Loss["Loss Function"] --> CreateOpt
    CreateOpt --> TrainOp["Training Op"]
    
    subgraph "Compatible With"
        PreTraining["Pre-training"]
        FineTuning["Fine-tuning"]
        TPU["TPU Training"]
    end
    
    TrainOp --> PreTraining
    TrainOp --> FineTuning
    TrainOp --> TPU
```

Sources: [optimization.py:28-117](), [lamb_optimizer.py:32-48]()

## Learning Rate Scheduling

Learning rate scheduling is a critical component for effectively training transformer models. ALBERT implements a combination of polynomial decay and linear warmup to optimize the training process.

### Polynomial Decay

After the warmup phase, the learning rate follows a polynomial decay schedule that gradually decreases the learning rate from the initial value to zero by the end of training:

```mermaid
graph LR
    subgraph "Polynomial Decay"
        direction LR
        InitLR["Initial LR"] --> PolyDecay["polynomial_decay()"]
        Steps["Training Steps"] --> PolyDecay
        Power["Polynomial Power"] --> PolyDecay
        PolyDecay --> DecayedLR["Decayed Learning Rate"]
    end
```

The decay is implemented using TensorFlow's `polynomial_decay` function with configurable power parameter (default is 1.0 for linear decay).

Sources: [optimization.py:36-43]()

### Linear Warmup

To stabilize the early stages of training, ALBERT implements a linear warmup schedule where the learning rate linearly increases from 0 to the initial learning rate over a specified number of steps:

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduling"
        direction TB
        Init["Initial LR"] 
        Warmup["Warmup Steps"]
        WarmupCalc["warmup_percent = global_step / warmup_steps"] 
        WarmupLR["warmup_lr = init_lr * warmup_percent"]
        Condition["is_warmup = global_step < warmup_steps"]
        FinalLR["lr = (1 - is_warmup) * decayed_lr + is_warmup * warmup_lr"]
        
        Init --> WarmupCalc
        Warmup --> WarmupCalc
        WarmupCalc --> WarmupLR
        Init --> WarmupLR
        WarmupLR --> Condition
        Condition --> FinalLR
    end
```

The warmup phase can be configured with a custom start step and duration to give flexibility in training scenarios.

Sources: [optimization.py:45-64]()

## Optimization Algorithms

ALBERT supports two advanced optimizers designed for training large language models: AdamW and LAMB.

### AdamW Optimizer

AdamW extends the standard Adam optimizer with a corrected implementation of weight decay. Unlike traditional L2 regularization, AdamW separates the weight decay from the gradient update to avoid interactions with the momentum parameters.

```mermaid
flowchart TD
    subgraph "AdamWeightDecayOptimizer"
        direction TB
        GradParam["Gradients and Parameters"] --> ParamName["Extract Parameter Name"]
        ParamName --> MV["Create/Get m, v Momentum Vars"]
        MV --> UpdateMV["Update m, v With Gradients"]
        UpdateMV --> CalcUpdate["Calculate Update = m / sqrt(v)"]
        CalcUpdate --> CheckWD["Check Weight Decay"]
        CheckWD -->|Yes| ApplyWD["Add weight_decay * param to update"]
        CheckWD -->|No| SkipWD["Skip Weight Decay"]
        ApplyWD --> ApplyLR["Apply Learning Rate to Update"]
        SkipWD --> ApplyLR
        ApplyLR --> UpdateParam["param = param - lr * update"]
    end
```

Key features of AdamW:
- Separate weight decay from the gradient update
- Configurable beta_1, beta_2, and epsilon parameters
- Exclusion of specific parameter types from weight decay (LayerNorm, bias terms)

Sources: [optimization.py:120-207]()

### LAMB Optimizer

LAMB (Layer-wise Adaptive Moments optimizer for Batch training) extends AdamW with layer-wise adaptation, making it particularly suitable for large batch training.

```mermaid
flowchart TD
    subgraph "LAMBOptimizer"
        direction TB
        GradParam["Gradients and Parameters"] --> ParamName["Extract Parameter Name"]
        ParamName --> MV["Create/Get m, v Momentum Vars"]
        MV --> UpdateMV["Update m, v With Gradients"]
        UpdateMV --> CalcUpdate["Calculate Update = m / sqrt(v)"]
        CalcUpdate --> CheckWD["Check Weight Decay"]
        CheckWD -->|Yes| ApplyWD["Add weight_decay * param to update"]
        CheckWD -->|No| SkipWD["Skip Weight Decay"]
        ApplyWD --> CheckLA["Check Layer Adaptation"]
        SkipWD --> CheckLA
        CheckLA -->|Yes| CalcRatio["ratio = weight_norm / gradient_norm"]
        CheckLA -->|No| SkipLA["ratio = 1.0"]
        CalcRatio --> ApplyLR["Apply lr * ratio to update"]
        SkipLA --> ApplyLR
        ApplyLR --> UpdateParam["param = param - lr * ratio * update"]
    end
```

Key features of LAMB:
- Layer-wise adjustment of updates based on weight and gradient norms
- Enables stable training with larger batch sizes
- All AdamW features plus layer adaptation
- Configurable exclusion lists for both weight decay and layer adaptation

Sources: [lamb_optimizer.py:32-147]()

## Optimizer Creation and Configuration

The `create_optimizer` function serves as a factory for creating properly configured optimizers. It orchestrates the entire optimization process by creating and configuring either AdamW or LAMB optimizers with appropriate learning rate scheduling.

```mermaid
flowchart TD
    subgraph "create_optimizer Function Flow"
        direction TB
        Inputs["Inputs: loss, init_lr, steps, warmup_steps, optimizer_type"] --> CreateLR["Create Learning Rate Variable"]
        CreateLR --> PolyDecay["Apply Polynomial Decay"]
        PolyDecay --> CheckWarmup["Check for Warmup Steps"]
        CheckWarmup -->|Yes| ApplyWarmup["Apply Linear Warmup"]
        CheckWarmup -->|No| SkipWarmup["Skip Warmup"]
        ApplyWarmup --> SelectOpt["Select Optimizer Type"]
        SkipWarmup --> SelectOpt
        SelectOpt -->|"adamw"| CreateAdamW["Create AdamWeightDecayOptimizer"]
        SelectOpt -->|"lamb"| CreateLAMB["Create LAMBOptimizer"]
        CreateAdamW --> CheckTPU["Check TPU Usage"]
        CreateLAMB --> CheckTPU
        CheckTPU -->|Yes| WrapTPU["Wrap with CrossShardOptimizer"]
        CheckTPU -->|No| SkipTPU["Skip TPU Wrapping"]
        WrapTPU --> GradCalc["Calculate Gradients"]
        SkipTPU --> GradCalc
        GradCalc --> ClipGrad["Clip Gradients (norm=1.0)"]
        ClipGrad --> ApplyGrad["Apply Gradients"]
        ApplyGrad --> IncrementStep["Increment Global Step"]
    end
```

Important configuration options:
- `optimizer`: Choose between "adamw" or "lamb"
- `num_warmup_steps`: Number of steps for learning rate warmup
- `poly_power`: Power for polynomial decay (1.0 is linear)
- `use_tpu`: Whether to use TPU optimization
- `colocate_gradients_with_ops`: Colocate gradient ops with their inputs

Sources: [optimization.py:28-117]()

## Gradient Handling

ALBERT implements gradient clipping to prevent exploding gradients and stabilize training:

```mermaid
flowchart LR
    subgraph "Gradient Handling Process"
        direction LR
        Loss["Loss"] --> CalcGrads["tf.gradients()"]
        CalcGrads --> GradClip["tf.clip_by_global_norm(grads, 1.0)"]
        GradClip --> ApplyGrads["optimizer.apply_gradients()"]
    end
```

The implementation clips the global gradient norm to 1.0, which is a common practice in transformer models to prevent gradient explosion.

Sources: [optimization.py:102-109]()

## Comparative Analysis of Optimizers

The table below compares the key characteristics of the two optimization algorithms supported in ALBERT:

| Feature | AdamWeightDecayOptimizer | LAMBOptimizer |
|---------|--------------------------|---------------|
| Base algorithm | Adam with weight decay | Adam with weight decay |
| Layer adaptation | No | Yes (w_norm/g_norm ratio) |
| Weight decay | Yes (configurable) | Yes (configurable) |
| Excludable parameters | Yes (regex patterns) | Yes (regex patterns) |
| Default excluded from weight decay | LayerNorm, layer_norm, bias | LayerNorm, layer_norm, bias |
| Best use case | Fine-tuning, smaller batch sizes | Pre-training, large batch sizes |
| Learning rate range for SQuAD | 3e-5 to 5e-5 | 3e-4 to 5e-4 |

Sources: [optimization.py:66-92](), [lamb_optimizer.py:32-64]()

## Training Workflow Integration

The optimization system integrates with the training workflow as follows:

```mermaid
flowchart TD
    subgraph "Training Workflow Integration"
        direction TB
        ModelInputs["Model Inputs"] --> ForwardPass["Forward Pass"]
        ForwardPass --> LossFn["Loss Function"]
        LossFn --> CreateOpt["create_optimizer()"]
        CreateOpt --> TrainOp["Training Op"]
        TrainOp --> Session["tf.Session.run()"]
        Session --> ModelUpdate["Updated Model Weights"]
    end
```

The optimization system is primarily called from the pre-training and fine-tuning scripts, where task-specific losses are computed and passed to the `create_optimizer` function to create a training operation.

Sources: [optimization.py:28-117]()

## Best Practices

Based on comments and implementation details in the code, here are some recommended best practices for using the optimization system:

1. For fine-tuning on SQuAD:
   - With AdamW: Use learning rates in the range of 3e-5 to 5e-5
   - With LAMB: Use learning rates in the range of 3e-4 to 5e-4 for batch size 64

2. For excluding parameters from weight decay:
   - Always exclude normalization layers (LayerNorm)
   - Always exclude bias terms
   - Custom exclusion patterns can be specified using regex

3. For optimizer selection:
   - Use LAMB for pre-training with large batch sizes
   - AdamW is generally suitable for fine-tuning tasks

4. For learning rate scheduling:
   - Use warmup steps to stabilize early training
   - Polynomial decay with power=1.0 (linear decay) is the default
   - Adjust the number of warm-up steps based on task complexity

Sources: [optimization.py:66-92](), [optimization.py:179-181](), [lamb_optimizer.py:96-115]()

---

