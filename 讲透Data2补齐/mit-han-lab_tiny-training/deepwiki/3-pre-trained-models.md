<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tiny-training · page 3 Pre-trained Models · fetched 2026-11-22 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algorithm/README.md](algorithm/README.md)
- [algorithm/assets/mcu_models/mbv2-w0.35.pkl](algorithm/assets/mcu_models/mbv2-w0.35.pkl)
- [algorithm/assets/mcu_models/mcunet-5fps.pkl](algorithm/assets/mcu_models/mcunet-5fps.pkl)
- [algorithm/assets/mcu_models/proxyless-w0.3.pkl](algorithm/assets/mcu_models/proxyless-w0.3.pkl)

</details>



## Purpose and Overview

This document describes the pre-trained models available in the tiny-training repository. These models are specifically designed and optimized for on-device training under severe memory constraints (256KB). They have been pre-trained on ImageNet and quantized to reduce their memory footprint while maintaining reasonable accuracy, making them suitable for deployment and fine-tuning on microcontroller units (MCUs).

For information about how these models integrate with algorithm optimizations like Quantization-aware Scaling (QAS) and Sparse Update, see [Algorithm Optimizations](#2.1).

## Available Models

The repository includes three pre-trained models, each with different architectures and performance characteristics:

| Model | Architecture | Width Multiplier | ImageNet Accuracy (PTQ) | File Format |
|-------|-------------|------------------|-------------------------|-------------|
| mbv2-w0.35 | MobileNetV2 | 0.35 | 45.7% | .pkl |
| mcunet-5fps | MCUNet | optimized for 5fps | 54.1% | .pkl |
| proxyless-w0.3 | ProxylessNAS | 0.3 | 48.3% | .pkl |

These models are stored in the `assets/mcu_models` directory in a quantized format that simulates the behavior of quantized operators on MCUs.

Sources: [algorithm/README.md:28-37]()

## Model Architecture Taxonomy

```mermaid
flowchart TD
    A["Pre-trained Models"] --> B["MobileNetV2 Variants"]
    A --> C["MCUNet Variants"]
    A --> D["ProxylessNAS Variants"]
    
    B --> E["mbv2-w0.35.pkl"]
    C --> F["mcunet-5fps.pkl"]
    D --> G["proxyless-w0.3.pkl"]
    
    E --> H["INT8 Quantized<br>45.7% ImageNet"]
    F --> I["INT8 Quantized<br>54.1% ImageNet"]
    G --> J["INT8 Quantized<br>48.3% ImageNet"]
    
    H --> K["Suitable for 256KB<br>Memory Constraint"]
    I --> K
    J --> K
```

Sources: [algorithm/README.md:28-37]()

## Model Storage and Format

All pre-trained models are stored in the repository as `.pkl` files with a customized format that preserves the INT8 quantization information. The models are located at:

- `assets/mcu_models/mbv2-w0.35.pkl`
- `assets/mcu_models/mcunet-5fps.pkl`
- `assets/mcu_models/proxyless-w0.3.pkl`

The models were selected specifically because they can fit within the tight memory constraints of microcontrollers while providing reasonable accuracy on the ImageNet dataset.

Sources: [algorithm/README.md:29]()

## Model Selection Process

```mermaid
flowchart LR
    A["Model Selection Criteria"] --> B["Memory Constraints<br><256KB"]
    A --> C["Acceptable Accuracy"]
    A --> D["Architecture Suitability<br>for Transfer Learning"]
    
    B --> E["Filter by Model Size"]
    C --> F["Evaluate ImageNet<br>Performance"]
    D --> G["Assess Feature<br>Extraction Capability"]
    
    E --> H["Selected Models"]
    F --> H
    G --> H
    
    H --> I["mbv2-w0.35.pkl"]
    H --> J["mcunet-5fps.pkl"]
    H --> K["proxyless-w0.3.pkl"]
```

Sources: [algorithm/README.md:29-30]()

## Performance on Transfer Learning Tasks

When applying the pre-trained models to downstream tasks using transfer learning techniques, the optimization methods in this repository significantly improve performance. Here's how the models perform with and without Quantization-Aware Scaling (QAS) on the Flowers-102 dataset:

| Model with Optimization | Accuracy on Flowers-102 |
|------------------------|-------------------------|
| Without QAS | 84.3% |
| With QAS | 88.1% |
| With Sparse Update (100KB config) | 88.8% |
| Updating last 12 layers only | 87.7% (uses 448KB memory) |

This demonstrates that the combination of these pre-trained models with the optimization techniques enables effective transfer learning even under tight memory constraints.

Sources: [algorithm/README.md:39-60]()

## Usage Workflow

```mermaid
sequenceDiagram
    participant User
    participant PretrainedModel as "Pre-trained Model (.pkl)"
    participant Optimizer as "Optimization Layer"
    participant TrainingProcess as "Training Process"
    participant MCU as "Microcontroller"
    
    User->>PretrainedModel: Load model
    PretrainedModel->>Optimizer: Apply optimization technique
    Note over Optimizer: QAS, Sparse Update, or both
    
    Optimizer->>TrainingProcess: Configure training parameters
    Note over TrainingProcess: Learning rate tuning
    
    TrainingProcess->>MCU: Deploy for on-device training
    MCU->>User: Return fine-tuned model
```

Sources: [algorithm/README.md:41-60]()

## Integration with System Architecture

The pre-trained models serve as the starting point for the on-device training pipeline. They are first loaded from their `.pkl` files, then processed through the algorithm optimization layer (applying QAS and/or Sparse Update) before being compiled for deployment to the microcontroller.

```mermaid
flowchart TD
    A["Pre-trained Models<br>assets/mcu_models/*.pkl"] --> B["Algorithm Optimization Layer"]
    
    B --> C["QAS<br>Stabilize Training"]
    B --> D["Sparse Update<br>Reduce Memory Usage"]
    
    C --> E["Compilation Process"]
    D --> E
    
    E --> F["Compile-time Autodiff"]
    F --> G["Graph Pruning"]
    G --> H["Code Generation"]
    
    H --> I["TinyEngine Backend"]
    I --> J["MCU Deployment<br>(<256KB Memory)"]
```

Sources: [algorithm/README.md:27-38]()

## Model Quantization Process

These pre-trained models were generated through a specific quantization pipeline:

1. The models were first pre-trained on ImageNet in floating-point format
2. Post-training quantization (PTQ) was applied to convert them to INT8 format
3. The quantized models were saved in a custom format under `assets/mcu_models`

The quantization process is designed to simulate the real quantized operators that would run on MCUs, ensuring that the behavior during training matches what will happen during deployment.

Sources: [algorithm/README.md:25-30]()

## Memory Considerations

The pre-trained models were specifically selected because they can operate within the 256KB memory constraint, which is critical for deployment on resource-constrained microcontrollers. When combined with techniques like Sparse Update, even better memory efficiency can be achieved:

- Using Sparse Update with the 100KB MCUNet configuration achieves better accuracy (88.8%) on Flowers-102 than updating the whole model
- For comparison, updating just the last 12 layers achieves 87.7% accuracy but uses 448KB of memory (exceeding the target constraint)

This demonstrates the importance of both model selection and optimization techniques in enabling effective on-device training under severe memory constraints.

Sources: [algorithm/README.md:54-60]()

---

