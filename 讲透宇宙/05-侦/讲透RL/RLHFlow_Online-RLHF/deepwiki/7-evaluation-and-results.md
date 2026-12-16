<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 7 Evaluation and Results · fetched 2026-12-07 -->

# Evaluation and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_result.png](eval_result.png)

</details>



This page describes the evaluation framework used in the Online RLHF system and how to interpret training results. The evaluation process is tightly integrated with the iterative training loop, providing continuous feedback on model performance through reward-based scoring and training metrics.

For information about the iterative training process itself, see [Iterative RLHF Process](#5). For configuration of training parameters, see [Configuration Management](#6).

## Evaluation Framework Overview

The Online RLHF system employs a multi-faceted evaluation approach that operates at different stages of the iterative training process. The evaluation framework consists of three primary components:

1. **Reward-based evaluation** using multiple reward models during data annotation
2. **Training metrics** collected during DPO optimization
3. **Cross-iteration performance tracking** to measure improvement over time

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        A["`Model Iteration i`"] --> B["`Response Generation
        gen_hf2.py`"]
        B --> C["`Reward Annotation
        get_rewards.py`"]
        C --> D["`Preference Scoring
        Multiple Reward Models`"]
        D --> E["`DPO Training
        run_dpo.py`"]
        E --> F["`Training Metrics
        Loss, Accuracy`"]
        F --> G["`Model Iteration i+1`"]
        
        H["`Weights & Biases
        Experiment Tracking`"] --> F
        I["`Performance Comparison
        Cross-iteration Analysis`"] --> G
    end
    
    subgraph "Reward Models"
        J["`sfairXC/FsfairX-LLaMA3-RM-v0.1`"]
        K["`RLHFlow/pair-preference-model-LLaMA3-8B`"]
        L["`RLHFlow/ArmoRM-Llama3-8B-v0.1`"]
    end
    
    J --> D
    K --> D
    L --> D
    
    style C fill:#e3f2fd
    style F fill:#f3e5f5
    style I fill:#e8f5e8
```

Sources: Architecture diagrams, system overview

## Reward-Based Evaluation System

The core evaluation mechanism relies on reward models to score generated responses and create preference pairs for training. The reward annotation process operates through the `get_rewards.py` script, which applies multiple reward models to evaluate response quality.

### Reward Model Configuration

The system supports multiple reward models that can be configured and used simultaneously:

| Reward Model | Purpose | Repository |
|--------------|---------|------------|
| `sfairXC/FsfairX-LLaMA3-RM-v0.1` | General preference modeling | Hugging Face Hub |
| `RLHFlow/pair-preference-model-LLaMA3-8B` | Pair-wise preference scoring | Hugging Face Hub |
| `RLHFlow/ArmoRM-Llama3-8B-v0.1` | Armored reward modeling | Hugging Face Hub |

### Reward Scoring Process

The reward annotation creates preference pairs by comparing multiple responses (K=4 by default) for each prompt and selecting the highest-scoring response as "chosen" and lower-scoring responses as "rejected":

```mermaid
graph LR
    subgraph "Reward Scoring Workflow"
        A["`Prompt`"] --> B["`K=4 Responses
        Generated in Parallel`"]
        B --> C["`Reward Model
        Score Calculation`"]
        C --> D["`Response Ranking
        by Score`"]
        D --> E["`Preference Pair
        chosen/rejected`"]
        E --> F["`Training Dataset
        for DPO`"]
    end
    
    subgraph "Scoring Details"
        G["`Individual Scores
        per Response`"]
        H["`Ranking Algorithm
        Score Comparison`"]
        I["`Preference Margin
        Score Difference`"]
    end
    
    C --> G
    G --> H
    H --> I
    I --> D
    
    style C fill:#e3f2fd
    style E fill:#f3e5f5
```

Sources: `get_rewards.py`, reward annotation pipeline

## Training Metrics and Performance Tracking

During DPO training, the system collects comprehensive metrics to evaluate model performance and training progress. The training process uses the `MyDPOTrainer` class which implements custom loss functions and logging.

### Key Training Metrics

The DPO training process tracks several critical metrics:

- **DPO Loss**: Primary training objective measuring preference alignment
- **Reward Accuracy**: Percentage of correctly ranked preference pairs
- **Policy KL Divergence**: Measure of policy drift from reference model
- **Response Length Statistics**: Distribution of generated response lengths
- **Training Step Metrics**: Per-batch loss and gradient information

### Experiment Tracking Integration

The system integrates with Weights & Biases for comprehensive experiment tracking:

```mermaid
graph TD
    subgraph "Metrics Collection"
        A["`DPO Training
        run_dpo.py`"] --> B["`Training Loss
        Per Step`"]
        A --> C["`Reward Accuracy
        Validation Set`"]
        A --> D["`KL Divergence
        Policy vs Reference`"]
        A --> E["`Response Statistics
        Length, Quality`"]
    end
    
    subgraph "Logging Systems"
        F["`Local Logging
        Console Output`"]
        G["`Weights & Biases
        Remote Tracking`"]
        H["`Model Checkpoints
        Periodic Saves`"]
    end
    
    B --> F
    B --> G
    C --> F
    C --> G
    D --> G
    E --> G
    
    A --> H
    
    style G fill:#e3f2fd
    style H fill:#f3e5f5
```

Sources: `run_dpo.py`, DPO training implementation

## Iterative Performance Analysis

The iterative nature of the Online RLHF system requires tracking performance improvements across multiple training iterations. The orchestration script `run_loop2.sh` manages this process and enables comparison between iterations.

### Cross-Iteration Comparison

Performance is evaluated by comparing metrics across iterations:

| Iteration | Model Path | Reward Score | Training Loss | Improvement |
|-----------|------------|--------------|---------------|-------------|
| 0 | `RLHFlow/LLaMA3-SFT` | Baseline | N/A | N/A |
| 1 | `LLaMA3_iter1` | Score₁ | Loss₁ | Δ₁ |
| 2 | `LLaMA3_iter2` | Score₂ | Loss₂ | Δ₂ |
| 3 | `LLaMA3_iter3` | Score₃ | Loss₃ | Δ₃ |

### Performance Convergence Analysis

The system tracks convergence patterns to determine optimal stopping points:

```mermaid
graph LR
    subgraph "Convergence Tracking"
        A["`Iteration 0
        Baseline Model`"] --> B["`Reward Score
        Baseline`"]
        C["`Iteration 1
        First Update`"] --> D["`Reward Score
        Improvement Δ₁`"]
        E["`Iteration 2
        Second Update`"] --> F["`Reward Score
        Improvement Δ₂`"]
        G["`Iteration 3
        Final Update`"] --> H["`Reward Score
        Improvement Δ₃`"]
    end
    
    subgraph "Convergence Metrics"
        I["`Improvement Rate
        Δᵢ/Δᵢ₋₁`"]
        J["`Saturation Point
        Minimal Improvement`"]
        K["`Optimal Stopping
        Cost vs Benefit`"]
    end
    
    B --> I
    D --> I
    F --> I
    H --> I
    
    I --> J
    J --> K
    
    style I fill:#e3f2fd
    style K fill:#e8f5e8
```

Sources: `run_loop2.sh`, iterative training orchestration

## Data Quality and Generation Metrics

The system evaluates the quality of generated training data through various metrics collected during the generation and annotation phases.

### Generation Quality Metrics

The `gen_hf2.py` script collects metrics about the response generation process:

- **Response Diversity**: Measure of variation in generated responses
- **Generation Speed**: Tokens per second for throughput analysis
- **Memory Usage**: GPU memory consumption during generation
- **Success Rate**: Percentage of successful generations vs failures

### Data Annotation Quality

The `merge_data.py` script provides metrics about the consolidated dataset:

- **Dataset Size**: Total number of preference pairs created
- **Score Distribution**: Histogram of reward scores across responses
- **Preference Margin**: Distribution of score differences between chosen/rejected pairs
- **Data Balance**: Ratio of positive to negative examples

```mermaid
graph TD
    subgraph "Data Quality Pipeline"
        A["`Parallel Generation
        8 GPUs`"] --> B["`Individual Files
        GPU-specific Output`"]
        B --> C["`merge_data.py
        Consolidation`"]
        C --> D["`Quality Metrics
        Size, Distribution`"]
        D --> E["`Annotation Quality
        Reward Score Analysis`"]
        E --> F["`Training Dataset
        Quality Assessment`"]
    end
    
    subgraph "Quality Indicators"
        G["`Response Diversity
        Uniqueness Score`"]
        H["`Score Reliability
        Inter-model Agreement`"]
        I["`Preference Strength
        Score Separation`"]
    end
    
    D --> G
    E --> H
    E --> I
    
    style D fill:#e3f2fd
    style F fill:#e8f5e8
```

Sources: `gen_hf2.py`, `merge_data.py`, data processing pipeline

## Results Interpretation Guidelines

Understanding the evaluation results requires interpreting multiple metrics in the context of the iterative training process.

### Success Indicators

Positive training outcomes are indicated by:

1. **Increasing Reward Scores**: Consistent improvement in average reward scores across iterations
2. **Stable Training Loss**: Decreasing DPO loss without excessive volatility
3. **Maintained KL Divergence**: Policy changes within acceptable bounds
4. **Improved Preference Accuracy**: Higher percentage of correctly ranked pairs

### Warning Signs

Potential issues are indicated by:

1. **Score Plateau**: Reward scores failing to improve between iterations
2. **Loss Instability**: High variance in training loss or divergence
3. **Excessive KL Divergence**: Policy drifting too far from reference model
4. **Data Quality Degradation**: Reduced diversity or preference margins

### Optimization Recommendations

Based on evaluation results, consider these optimization strategies:

| Issue | Symptom | Recommendation |
|-------|---------|----------------|
| Score Plateau | Minimal reward improvement | Increase learning rate or change reward model |
| Loss Instability | High variance in training loss | Reduce learning rate or adjust batch size |
| KL Divergence | Policy drift > threshold | Increase KL penalty coefficient |
| Data Quality | Low preference margins | Adjust generation parameters or reward models |

Sources: Training configuration, DPO implementation, evaluation framework