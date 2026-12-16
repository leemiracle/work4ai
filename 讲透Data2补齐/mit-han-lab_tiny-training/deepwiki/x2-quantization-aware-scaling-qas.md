<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tiny-training · extra page Quantization-aware Scaling (QAS) · fetched 2026-11-22 -->

# Quantization-aware Scaling (QAS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



## Purpose and Scope

This document details Quantization-aware Scaling (QAS), a key algorithm optimization in the tiny-training system that enables stable training with quantized models. QAS addresses the challenges of training with real quantization (INT8) instead of fake quantization, allowing for memory-efficient on-device training that matches floating-point accuracy. For information about Sparse Update, another algorithm optimization that works in conjunction with QAS, see [Sparse Update](#2.1.2).

## Introduction to Quantized Training

On-device training on microcontrollers requires both model and training procedure to operate within extremely limited memory budgets (256KB). Traditional deep learning training uses floating-point (FP32) operations that consume significant memory. Quantization reduces memory usage by representing weights and activations with lower precision (e.g., INT8).

### Fake vs. Real Quantization

```mermaid
flowchart LR
    A["Training Approaches"] --> B["Fake Quantization"]
    A --> C["Real Quantization (with QAS)"]
    
    B --> D["FP32 Operations"]
    B --> E["FP32 Activations/Gradients"]
    B --> F["Simulation of Quantization"]
    
    C --> G["INT8 Operations"]
    C --> H["INT8 Activations"]
    C --> I["Gradient Scaling (QAS)"]
    
    D -.-> J["Higher Memory Usage"]
    E -.-> J
    
    G -.-> K["Lower Memory Usage"]
    H -.-> K
    
    F -.-> L["Model Deployment Issues"]
    I -.-> M["Stable Training"]
    
    style A stroke-width:2px
    style B stroke-width:1.5px
    style C stroke-width:1.5px,stroke-dasharray: 5 5
```

**Diagram: Fake vs. Real Quantization Comparison**

Sources: [README.md:37-41]()

Traditional approaches use "fake quantization" that simulates quantization effects during training while still using floating-point operations. In contrast, our system uses "real quantization" that actually performs computations in INT8 format, resulting in significant memory savings but requiring gradient scaling to stabilize training.

## The Problem with Real Quantized Training

Training with real quantization (INT8) presents several challenges:

1. **Limited Representation Range**: INT8 has a narrow dynamic range compared to FP32
2. **Quantization Error**: Rounding errors accumulate during forward and backward passes
3. **Gradient Instability**: Small gradients can be quantized to zero, preventing learning
4. **Optimization Difficulty**: Standard optimizers assume floating-point precision

Without addressing these issues, training with real quantization typically leads to:
- Poor convergence
- Significant accuracy degradation
- Training instability

## Quantization-aware Scaling (QAS) Mechanism

QAS is an automatic gradient scaling technique that stabilizes training when using real quantization. It intelligently scales gradients to maintain appropriate magnitudes despite the limitations of INT8 precision.

```mermaid
flowchart LR
    A["Forward Pass (INT8)"] --> B["Loss Computation"]
    B --> C["Backward Pass"]
    C --> D["QAS"]
    D --> E["Parameter Update"]
    
    subgraph "QAS Process"
        D1["Analyze Gradient Magnitude"]
        D2["Compute Scaling Factors"]
        D3["Apply Layer-specific Scaling"]
        D4["Quantize Scaled Gradients"]
    end
    
    D --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> E
    
    style D stroke-width:2px,stroke-dasharray: 5 5
    style D1 stroke-width:1px
    style D2 stroke-width:1px
    style D3 stroke-width:1px
    style D4 stroke-width:1px
```

**Diagram: QAS Mechanism in Training Pipeline**

Sources: [README.md:35-44](), [algorithm/README.md:40-48]()

### How QAS Works

1. **Gradient Analysis**: QAS analyzes the magnitude of gradients in each layer
2. **Scaling Factor Determination**: It computes appropriate scaling factors based on the quantization parameters of each layer
3. **Gradient Scaling**: Applies layer-specific scaling to gradients before quantization
4. **Optimizer Integration**: Works with SGD optimizer ("sgd_scale" variant) to apply these scaled gradients

The scaling ensures that important gradient information is preserved within the limited range of INT8, preventing gradients from being quantized to zero while avoiding overflow.

## Implementation and Integration

QAS is implemented as a variant of the SGD optimizer called "sgd_scale" in the codebase. It integrates with the quantized operations defined in the system.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Quantized Model Conversion"]
    B --> C["Training Pipeline"]
    
    subgraph "Training With QAS"
        D["Quantized Forward Pass"]
        E["Compute Loss"]
        F["Quantized Backward Pass"]
        G["QAS Gradient Scaling"]
        H["Parameter Update"]
    end
    
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|Next Iteration| D
    
    style G stroke-width:2px,stroke-dasharray: 5 5
```

**Diagram: QAS Integration in Training Pipeline**

Sources: [README.md:29-30](), [algorithm/README.md:42-48]()

### Code Implementation

The QAS implementation can be tested using the comparison script in the algorithm directory. The main implementation involves:

1. Custom quantized operations that maintain gradient information
2. A modified SGD optimizer that applies scaling factors
3. Integration with the quantized model representation

## Performance Analysis

The effect of QAS on training performance is significant, as demonstrated by experimental results on the Flowers-102 dataset:

| Optimization | Accuracy | Memory Usage |
|--------------|----------|--------------|
| Without QAS  | 84.3%    | FP32 equivalent |
| With QAS     | 88.1%    | INT8 efficient  |

Sources: [algorithm/README.md:43-48]()

QAS enables on-device training with accuracy comparable to (or even better than) floating-point training while operating within the tight memory constraints of microcontrollers.

## Example Usage Workflow

The typical usage of QAS in the tiny-training system follows this workflow:

1. **Model Preparation**: Start with a pre-trained model (e.g., MobileNetV2, MCUNet)
2. **Quantization**: Convert to INT8 format using post-training quantization (PTQ)
3. **Configure Training**: Set up QAS-enabled optimizer ("sgd_scale")
4. **Training**: Perform on-device training with real quantization
5. **Deployment**: Use the trained model directly without format conversion

The system handles the complexities of quantized training automatically, allowing developers to benefit from QAS without needing to understand the underlying implementation details.

## System Integration

QAS is part of the system-algorithm co-design approach that enables on-device training under 256KB memory.

```mermaid
flowchart TD
    A["On-device Training System"] --> B["Algorithm Optimizations"]
    A --> C["System Optimizations"]
    
    B --> D["Quantization-aware Scaling (QAS)"]
    B --> E["Sparse Update"]
    
    C --> F["Compile-time Autodiff"]
    C --> G["Graph Pruning"]
    C --> H["Codegen/TinyEngine"]
    
    D --> I["Forward/Backward in INT8"]
    D --> J["Gradient Scaling"]
    
    I --> K["Memory Efficiency"]
    J --> L["Training Stability"]
    
    K --> M["On-device Training < 256KB"]
    L --> M
    
    style D stroke-width:2px
    style K stroke-width:1.5px
    style L stroke-width:1.5px
    style M stroke-width:2px
```

**Diagram: QAS in System Architecture**

Sources: [README.md:23-33]()

QAS works in conjunction with other optimizations:
- **Sparse Update**: Reduces memory requirements by selectively updating parameters
- **Compile-time Autodiff**: Minimizes runtime overhead for gradient computation
- **Graph Pruning and TinyEngine**: Provides efficient execution environment

Together, these techniques enable deep learning model training on devices with as little as 256KB of memory, which was previously considered impossible.

## Conclusion

Quantization-aware Scaling is a critical innovation in the tiny-training system that enables INT8 training with accuracy comparable to FP32 training. By intelligently scaling gradients, QAS overcomes the limitations of low-precision arithmetic and enables on-device learning under extreme memory constraints. This technology opens new possibilities for edge AI applications where models can adapt and learn directly on microcontroller-class devices.

---

