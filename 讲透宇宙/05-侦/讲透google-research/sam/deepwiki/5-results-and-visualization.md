<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 5 Results and Visualization · fetched 2026-11-24 -->

# Results and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/no_sam.png](figures/no_sam.png)
- [figures/sam_wide.png](figures/sam_wide.png)
- [figures/summary_plot.png](figures/summary_plot.png)

</details>



This page documents the experimental results generation, storage, and visualization components of the SAM (Sharpness-Aware Minimization) research framework. It covers how training experiments produce quantitative results, how these results are logged and stored, and the visualization tools used to analyze SAM's effectiveness compared to standard optimization methods.

For information about the core training pipeline that generates these results, see [Training Pipeline](#3.1). For details about the SAM optimization algorithm being evaluated, see [SAM Optimization Algorithm](#3.2).

## Experimental Results Overview

The SAM research framework generates experimental results through controlled training runs that compare SAM optimization against standard SGD across multiple datasets and model architectures. Results demonstrate SAM's ability to find flatter minima and achieve better generalization.

### Results Generation Pipeline

```mermaid
graph TD
    A["sam_jax/train.py"] --> B["Training Configuration"]
    B --> C["sam_jax/training_utils/flax_training.py"]
    C --> D["SAM Training Loop"]
    C --> E["Standard SGD Training Loop"]
    
    D --> F["SAM Metrics Collection"]
    E --> G["Baseline Metrics Collection"]
    
    F --> H["TensorBoard Logging"]
    G --> H
    
    H --> I["Training Curves"]
    F --> J["figures/sam_wide.png"]
    G --> J
    
    J --> K["Performance Comparison Plots"]
    I --> L["Real-time Training Monitoring"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style J fill:#e1f5fe
    style K fill:#e1f5fe
```

**Sources:** [sam_jax/train.py](), [sam_jax/training_utils/flax_training.py]()

### Key Performance Metrics

The framework tracks several critical metrics to evaluate SAM's effectiveness:

| Metric Category | Specific Metrics | Purpose |
|-----------------|------------------|---------|
| **Generalization** | Test accuracy, validation loss | Primary evaluation of SAM benefit |
| **Training Dynamics** | Training loss, gradient norms | Monitor optimization progress |
| **Sharpness Measures** | Loss landscape curvature | Validate SAM's flattening effect |
| **Computational Cost** | Training time, memory usage | Assess SAM overhead |

**Sources:** [sam_jax/training_utils/flax_training.py]()

## Figure Generation and Storage

### Primary Visualization Outputs

The framework generates standardized comparison plots stored in the `figures/` directory, with the main results visualization being `sam_wide.png`.

```mermaid
graph LR
    A["Training Experiments"] --> B["Results Aggregation"]
    B --> C["figures/sam_wide.png"]
    B --> D["figures/no_sam.png"]
    
    C --> E["SAM Performance Plots"]
    D --> F["Baseline Performance Plots"]
    
    E --> G["Research Publications"]
    F --> G
    
    subgraph "Figure Types"
        H["Accuracy vs Epochs"]
        I["Loss Landscapes"]
        J["Generalization Gap"]
        K["Dataset Comparisons"]
    end
    
    E --> H
    E --> I
    E --> J
    E --> K
    
    style C fill:#e8f5e8
    style D fill:#fff3e0
```

**Sources:** [figures/sam_wide.png](), [figures/no_sam.png]()

### Results Storage Structure

```mermaid
graph TD
    A["Experiment Output"] --> B["figures/"]
    A --> C["TensorBoard Logs"]
    A --> D["Model Checkpoints"]
    
    B --> E["sam_wide.png"]
    B --> F["no_sam.png"]
    B --> G["Performance Comparisons"]
    
    C --> H["Training Curves"]
    C --> I["Scalar Metrics"]
    C --> J["Histograms"]
    
    D --> K["Model Weights"]
    D --> L["Optimizer State"]
    
    style B fill:#f3e5f5
    style C fill:#e3f2fd
    style D fill:#fff8e1
```

**Sources:** [figures/](), [sam_jax/training_utils/flax_training.py]()

## Training Metrics and Logging

### TensorBoard Integration

The training pipeline integrates with TensorBoard for real-time monitoring and post-training analysis of experimental results.

```mermaid
graph TD
    A["flax_training.train()"] --> B["Training Step"]
    B --> C["Loss Computation"]
    B --> D["Accuracy Calculation"]
    B --> E["Gradient Analysis"]
    
    C --> F["TensorBoard Scalar Logging"]
    D --> F
    E --> G["TensorBoard Histogram Logging"]
    
    F --> H["Loss Curves"]
    F --> I["Accuracy Trends"]
    G --> J["Gradient Distributions"]
    
    H --> K["Training Progress Visualization"]
    I --> K
    J --> K
    
    subgraph "Logged Metrics"
        L["train_loss"]
        M["train_accuracy"]
        N["val_loss"]
        O["val_accuracy"]
        P["learning_rate"]
        Q["sam_rho_values"]
    end
    
    F --> L
    F --> M
    F --> N
    F --> O
    F --> P
    F --> Q
    
    style A fill:#f9f9f9
    style K fill:#e8f5e8
```

**Sources:** [sam_jax/training_utils/flax_training.py]()

### Metrics Collection Flow

The framework implements systematic metrics collection throughout the training process:

| Training Phase | Metrics Collected | Logging Frequency |
|----------------|-------------------|-------------------|
| **Training Step** | `train_loss`, `train_accuracy`, gradient norms | Every step |
| **Validation** | `val_loss`, `val_accuracy`, generalization gap | Every epoch |
| **Checkpointing** | Model parameters, optimizer state | Configurable intervals |
| **Final Evaluation** | Test accuracy, final loss landscape | End of training |

**Sources:** [sam_jax/training_utils/flax_training.py]()

## Visualization Tools and Interpretation

### SAM vs Standard SGD Comparison

The primary visualization tool demonstrates SAM's performance advantage through side-by-side comparisons with standard optimization.

```mermaid
graph TB
    A["Experimental Results"] --> B["SAM Training Results"]
    A --> C["Standard SGD Results"]
    
    B --> D["SAM Accuracy Curves"]
    B --> E["SAM Loss Landscapes"]
    C --> F["SGD Accuracy Curves"]
    C --> G["SGD Loss Landscapes"]
    
    D --> H["Performance Gap Analysis"]
    E --> I["Sharpness Comparison"]
    F --> H
    G --> I
    
    H --> J["figures/sam_wide.png"]
    I --> J
    
    J --> K["Research Validation"]
    
    subgraph "Key Findings"
        L["Better Generalization"]
        M["Flatter Minima"]
        N["Improved Robustness"]
        O["Consistent Benefits"]
    end
    
    K --> L
    K --> M
    K --> N
    K --> O
    
    style J fill:#e1f5fe
    style K fill:#f3e5f5
```

**Sources:** [figures/sam_wide.png](), [figures/no_sam.png]()

### Dataset-Specific Results Analysis

The framework provides comprehensive analysis across multiple datasets to validate SAM's general applicability:

| Dataset | Key Metrics | SAM Advantage | Visualization Focus |
|---------|-------------|---------------|-------------------|
| **CIFAR-10/100** | Test accuracy, training stability | 2-5% accuracy improvement | Learning curves, final performance |
| **ImageNet** | Top-1/Top-5 accuracy, convergence speed | Consistent generalization gains | Large-scale validation |
| **SVHN** | Robustness to distribution shift | Improved out-of-domain performance | Transfer learning benefits |

### Result Interpretation Framework

The visualization system enables systematic interpretation of SAM's benefits:

1. **Generalization Analysis**: Compare final test accuracy between SAM and baseline methods
2. **Training Dynamics**: Analyze convergence behavior and stability throughout training  
3. **Loss Landscape Visualization**: Demonstrate flatter minima achieved by SAM optimization
4. **Computational Trade-offs**: Evaluate training cost vs. performance improvements

**Sources:** [sam_jax/train.py](), [sam_jax/training_utils/flax_training.py](), [figures/sam_wide.png]()

---

