<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 6 Image Classifier Pruning · fetched 2026-11-28 -->

# Image Classifier Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image_classifiers/README.md](image_classifiers/README.md)
- [image_classifiers/layerwrapper.py](image_classifiers/layerwrapper.py)
- [image_classifiers/main.py](image_classifiers/main.py)

</details>



## Purpose and Scope

This document explains how the Wanda pruning techniques are extended to vision models, specifically ConvNeXt and Vision Transformers (ViT/DeiT). These implementations demonstrate how the same pruning principles can be applied to convolutional neural networks and transformer-based vision models. For information about pruning language models, see [Main Pruning Pipeline](#2).

Sources: [image_classifiers/README.md:1-3]()

## System Overview

The image classifier pruning system adapts the Wanda pruning approach to vision architectures. It supports pruning ConvNeXt and Vision Transformer models using either magnitude-based or Wanda pruning at different granularities. The system processes calibration data through the model to measure activation statistics, which are then used to inform the pruning process.

```mermaid
flowchart TD
    A["Input Image"] --> B["Pretrained Model"]
    C["Calibration Data"] --> D["Pruning Process"]
    B --> D
    D --> E["Pruned Model"]
    E --> F["Evaluation"]
    
    subgraph "Pruning Process"
        G["Select Pruning Method"] --> H["Compute Layer Statistics"]
        H --> I["Calculate Importance Scores"]
        I --> J["Apply Pruning Mask"]
    end
    
    F --> K["Test Accuracy"]
    
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [image_classifiers/main.py:317-337](), [image_classifiers/README.md:13-26]()

## Supported Model Architectures

The system supports pruning three main vision model architectures:

1. **ConvNeXt-B**: A convolutional neural network designed as a modern alternative to vision transformers, combining the best of CNN and transformer designs.
2. **DeiT-B**: Data-efficient image transformer that requires less data and compute for training.
3. **ViT-L**: Vision Transformer that applies the transformer architecture directly to image patches.

```mermaid
flowchart LR
    A["Vision Models"] --> B["ConvNeXt-B"]
    A --> C["DeiT-B"]
    A --> D["ViT-L"]
    
    B --> E["prune_convnext()"]
    C --> F["prune_vit()"]
    D --> F
    
    E --> G["Pruned Model"]
    F --> G
```

Sources: [image_classifiers/main.py:306-315](), [image_classifiers/main.py:324-332](), [image_classifiers/README.md:24]()

## Pruning Process

The pruning process consists of several key steps:

1. **Model Loading**: The system loads pretrained weights for the selected model architecture.
2. **Calibration Data Selection**: Randomly selects a subset of the training dataset to use as calibration data.
3. **Activation Collection**: Passes calibration data through the model to collect activation statistics.
4. **Pruning Application**: Applies the selected pruning method at the specified granularity.
5. **Evaluation**: Measures the accuracy of the pruned model on validation data.

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant D as "Datasets"
    participant W as "WrappedLayer"
    participant P as "Pruning Functions"
    participant E as "Evaluation"
    
    M->>D: Load dataset
    M->>M: Load pretrained model
    M->>D: Sample calibration data
    M->>P: Call model-specific pruning function
    P->>W: Wrap layers
    loop For each batch of calibration data
        P->>W: add_batch()
        W->>W: Collect activation statistics
    end
    P->>W: Calculate importance scores
    P->>W: Apply pruning mask
    M->>E: Evaluate pruned model
    E->>M: Return test accuracy
```

Sources: [image_classifiers/main.py:306-340](), [image_classifiers/layerwrapper.py:10-54]()

## Pruning Methods and Granularity

The system supports two main pruning methods with different granularity options:

### Pruning Methods

1. **Magnitude Pruning**: Removes weights based solely on their absolute values, with smaller magnitude weights considered less important.
2. **Wanda Pruning**: Combines weight magnitude with input activation statistics to create a more informed pruning criterion. This is the core innovation of the repository.

### Granularity Options

1. **Layer Pruning**: Applies pruning at the layer level, treating each layer as a unit.
2. **Row Pruning**: Applies pruning at the row level within each weight matrix, allowing for finer-grained control.

```mermaid
flowchart TD
    A["Pruning Configuration"] --> B["Pruning Method"]
    A --> C["Pruning Granularity"]
    
    B --> D["magnitude"]
    B --> E["wanda"]
    
    C --> F["layer"]
    C --> G["row"]
    
    D --> H["Select weights based on<br>absolute magnitude"]
    E --> I["Combine weight magnitude<br>with activation statistics"]
    
    F --> J["Apply pruning at layer level"]
    G --> K["Apply pruning at row level"]
```

Sources: [image_classifiers/README.md:19-27](), [image_classifiers/main.py:222-224]()

## Core Components

### WrappedLayer

The `WrappedLayer` class is the central component that manages the collection of activation statistics and applies pruning:

```mermaid
classDiagram
    class WrappedLayer {
        +layer: nn.Linear/nn.Conv2d
        +dev: torch.device
        +rows: int
        +columns: int
        +scaler_row: torch.Tensor
        +nsamples: int
        +layer_id: int
        +layer_name: str
        +p_norm: int
        +add_batch(inp, out)
        +prune(W_mask)
        +free()
    }
```

Key methods:
- `add_batch(inp, out)`: Collects statistics about input activations, computing p-norms of inputs.
- `prune(W_mask)`: Applies a pruning mask to the layer's weights and adjusts the bias.
- `free()`: Frees memory resources after pruning.

Sources: [image_classifiers/layerwrapper.py:11-54]()

### Pruning Functions

The system contains specialized pruning functions for different model architectures:

1. `prune_convnext`: Handles pruning of ConvNeXt models
2. `prune_vit`: Handles pruning of ViT and DeiT models

These functions wrap the appropriate layers of their respective architectures, collect activation statistics, and apply pruning based on the specified method and granularity.

Sources: [image_classifiers/main.py:325-332](), [image_classifiers/prune_utils.py]() (referenced but not shown)

## Implementation Details

The pruning workflow is implemented in the `main.py` script, which:

1. Parses command-line arguments for the pruning configuration
2. Loads the pretrained model
3. Selects calibration data samples
4. Calls the appropriate pruning function
5. Evaluates the pruned model

```mermaid
flowchart TD
    A["Parse Arguments"] --> B["Build Datasets"]
    B --> C["Load Pretrained Model"]
    C --> D["Select Calibration Data"]
    D --> E["Apply Pruning"]
    E --> F["Check Actual Sparsity"]
    F --> G["Evaluate Model"]
    
    subgraph "Apply Pruning"
        H["If ConvNeXt"] --> I["prune_convnext"]
        J["If ViT/DeiT"] --> K["prune_vit"]
    end
```

Sources: [image_classifiers/main.py:228-342]()

## Usage Guide

To prune a vision model, use the following command:

```bash
python main.py --model [ARCH] \
    --data_path [PATH to ImageNet] \
    --resume [PATH to the pretrained weights] \
    --prune_metric wanda \
    --prune_granularity row \
    --sparsity 0.5
```

### Key Command-Line Arguments

| Argument | Description | Options |
|----------|-------------|---------|
| `--model` | The model architecture to prune | `convnext_base`, `deit_base_patch16_224`, `vit_large_patch16_224` |
| `--resume` | Path to the pretrained model weights | - |
| `--prune_metric` | The pruning criterion to use | `magnitude`, `wanda` |
| `--prune_granularity` | The level at which to apply pruning | `layer`, `row` |
| `--sparsity` | The target sparsity level (0.0 to 1.0) | - |
| `--nsamples` | Number of calibration samples to use | Default: 4096 |

Sources: [image_classifiers/README.md:13-26](), [image_classifiers/main.py:219-224]()

## Relation to Wanda Pruning

The image classifier pruning implementation extends the core Wanda approach (combining weight magnitude with activation statistics) to vision models. While the original Wanda method was developed for language models, this implementation demonstrates the versatility of the approach by applying it to convolutional networks and vision transformers.

The key insight remains the same: considering both weight magnitudes and activation statistics provides better pruning results than using weight magnitudes alone.

Sources: [image_classifiers/README.md:1-3](), [image_classifiers/layerwrapper.py:26-35]()

---

