# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaxViT_tutorial.ipynb](MaxViT_tutorial.ipynb)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



MaxViT is a family of hybrid image classification models that combine Convolutional Neural Networks (CNN) and Vision Transformers (ViT). It was introduced in the paper **"MaxViT: Multi-Axis Vision Transformer" (ECCV 2022)**. MaxViT is designed to be highly efficient in terms of both parameters and FLOPs while maintaining global receptive fields even in the earliest, high-resolution stages of the network [README.md:1-12](), [README.md:31-35]().

### Core Capabilities
*   **Hybrid Architecture**: Integrates the local inductive biases of convolutions with the global modeling power of Transformers [README.md:31-35]().
*   **Multi-Axis Attention**: Utilizes a combination of "Block" (local window) and "Grid" (dilated global) attention to achieve linear complexity with respect to image size [README.md:33-35]().
*   **Scalability**: Scales effectively from "Tiny" (31M parameters) to "Extra Large" (475M parameters) and supports high-resolution input (up to 512x512) [README.md:62-88]().
*   **Performance**: Achieves state-of-the-art results on ImageNet-1K, ImageNet-21K, and JFT datasets [README.md:41-51]().

### System Architecture to Code Mapping

The following diagram bridges the high-level architectural components described in the research to the specific classes and modules within the repository.

**MaxViT Component Mapping**
```mermaid
graph TD
    subgraph "High-Level Architecture"
        MV["MaxViT Model"]
        Stage["Hierarchy Stage"]
        Block["MaxViT Block"]
    end

    subgraph "Code Entity (maxvit/models/maxvit.py)"
        MV_C["class MaxViT"]
        Stage_C["Sequential of MaxViTBlocks"]
        Block_C["class MaxViTBlock"]
        Attn_C["class Attention"]
    end

    subgraph "Operations (maxvit/models/)"
        Local["Block Attention (Window)"]
        Global["Grid Attention (Dilated)"]
        Conv["MBConvBlock"]
    end

    MV --> MV_C
    Stage --> Stage_C
    Block --> Block_C
    
    Block_C --> Conv
    Block_C --> Local
    Block_C --> Global
    Local --> Attn_C
    Global --> Attn_C
```
Sources: [maxvit/models/maxvit.py:1-154](), [README.md:31-40]()

---

### Repository Organization

The repository is structured to separate model definitions, hyperparameter configurations, and evaluation drivers.

| Directory / File | Purpose |
| :--- | :--- |
| `maxvit/models/` | Core implementation of the MaxViT architecture and attention mechanisms. |
| `maxvit/models/hp/` | Concrete hyperparameter definitions for various model scales (Tiny, Small, etc.). |
| `maxvit/models/hparams.py` | Central factory for looking up model configurations by name. |
| `maxvit/utils.py` | Image preprocessing and augmentation pipelines. |
| `eval_ckpt.py` | Main entry point for running inference and evaluating checkpoints. |
| `MaxViT_tutorial.ipynb` | Walkthrough for setup and basic usage in a Colab environment. |

**Source to Configuration Flow**
```mermaid
graph LR
    User["User Request (e.g., 'MaxViTTiny')"]
    Registry["hparams_registry.py"]
    HP_Lib["maxvit/models/hp/"]
    Model["maxvit/models/maxvit.py"]

    User -->|name| Registry
    Registry -->|lookup| HP_Lib
    HP_Lib -->|Config object| Model
    Model -->|Instantiates| Instance["MaxViT Instance"]
```
Sources: [maxvit/models/hparams.py:139-140](), [setup.py:37-39](), [MaxViT_tutorial.ipynb:73-75]()

---

### Model Variants

MaxViT is provided in five primary scales, each optimized for different computational budgets.

*   **MaxViT-T (Tiny)**: ~31M parameters, ~5.6B FLOPs (at 224x224).
*   **MaxViT-S (Small)**: ~69M parameters, ~11.7B FLOPs.
*   **MaxViT-B (Base)**: ~119M parameters, ~24.2B FLOPs.
*   **MaxViT-L (Large)**: ~212M parameters, ~43.9B FLOPs.
*   **MaxViT-XL (Extra Large)**: ~475M parameters, ~97.8B FLOPs.

For a detailed breakdown of performance metrics and available checkpoints, see [Model Variants and Performance](#1.2).

Sources: [README.md:62-88](), [MaxViT_tutorial.ipynb:77-99]()

---

### Navigation

This documentation is divided into the following sections:

*   **[Getting Started](#1.1)**: Installation guide via `setup.py` and `requirements.txt`, and a guide to the tutorial notebook.
*   **[Model Variants and Performance](#1.2)**: Detailed comparison of model scales, resolutions, and benchmark results.
*   **Core Architecture**: (Section 2) Deep dive into the `MaxViTBlock`, hybrid design, and multi-axis attention.
*   **Configuration System**: (Section 3) Explanation of the `Config` class and the registry pattern used for hyperparameter management.
*   **Inference and Evaluation**: (Section 4) How to use `MaxViTDriver` and `EvalCkptDriver` to load weights and run predictions.
*   **Testing**: (Section 5) Overview of the test suite in `test_maxvit.py`.

Sources: [setup.py:1-43](), [requirements.txt:1-7](), [MaxViT_tutorial.ipynb:25-75]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaxViT_tutorial.ipynb](MaxViT_tutorial.ipynb)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides a step-by-step guide for installing the MaxViT package, configuring the environment, and running the provided tutorial notebook. It covers the installation process via `setup.py`, dependency management through `requirements.txt`, and the workflow demonstrated in `MaxViT_tutorial.ipynb`.

## Installation and Environment Setup

The MaxViT repository is structured as a standard Python package. It requires a modern TensorFlow environment and several supporting libraries for configuration and tensor manipulation.

### Prerequisites

The package dependencies are defined in `requirements.txt` [requirements.txt:1-7](). Key dependencies include:
*   **TensorFlow**: `>=2.0.0-beta1` for the core model implementation.
*   **Einops**: `>=0.3.0` for expressive tensor reshaping and partitioning.
*   **ML Collections**: `0.1.0` for hierarchical configuration management.
*   **CLU**: `>=0.0.3` (Common Loop Utilities) for training and evaluation primitives.

### Installing the Package

To install the package locally, clone the repository and use `setuptools`. The `setup.py` script automatically reads the requirements and registers the `maxvit`, `maxvit.models`, and `maxvit.models.hp` packages [setup.py:20-43]().

```bash
# Clone the repository
git clone https://github.com/google-research/maxvit
cd maxvit

# Install the package and dependencies
python setup.py install
```

### Dependency Data Flow

The following diagram illustrates how the installation script processes project metadata and requirements.

**Installation Metadata Flow**
```mermaid
graph TD
    subgraph "Filesystem"
        REQ["requirements.txt"]
        README["README.md"]
        SETUP["setup.py"]
    end

    subgraph "Process"
        READ_REQ["Read _REQUIREMENTS"]
        READ_DESC["Read _LONG_DESCRIPTION"]
        ST_SETUP["setuptools.setup()"]
    end

    REQ --> READ_REQ
    README --> READ_DESC
    READ_REQ --> ST_SETUP
    READ_DESC --> ST_SETUP
    SETUP --> ST_SETUP
    
    ST_SETUP --> PKG["maxvit-1.0.0 Package"]
```
Sources: [setup.py:17-43](), [requirements.txt:1-7]()

---

## Running the Tutorial Notebook

The `MaxViT_tutorial.ipynb` notebook provides a comprehensive walkthrough for initializing models, loading pre-trained weights from Google Cloud Storage (GCS), and performing inference.

### Initialization and Imports
The tutorial begins by installing the package and importing core modules: `maxvit.models.hparams` for configuration and `maxvit.models.maxvit` for the model layers [MaxViT_tutorial.ipynb:67-74]().

### Model Construction Workflow
The tutorial defines a `MaxViTModel` wrapper class that inherits from `tf.keras.Model` [MaxViT_tutorial.ipynb:129-157](). This class encapsulates the logic for:
1.  **Hyperparameter Lookup**: Using `hparams.lookup(model_name)` to retrieve the base configuration [MaxViT_tutorial.ipynb:139]().
2.  **Resolution Adjustment**: Dynamically setting `window_size` and `grid_size` based on the input resolution (e.g., size 7 for 224px, size 12 for 384px) [MaxViT_tutorial.ipynb:141-153]().
3.  **Instantiation**: Passing the configuration to the `layers.MaxViT` constructor [MaxViT_tutorial.ipynb:154]().

### Code Entity Mapping
This diagram bridges the natural language concepts of "Building a Model" to the specific classes and functions used in the tutorial code.

**Tutorial Code Entity Map**
```mermaid
graph LR
    subgraph "User Interface (Tutorial)"
        MN["MODEL_NAME"]
        IS["IMAGE_SIZE"]
    end

    subgraph "Code Entity Space"
        HPL["hparams.lookup()"]
        MVM["class MaxViTModel"]
        MVL["class layers.MaxViT"]
        CFG["Config Object"]
    end

    MN --> HPL
    HPL --> CFG
    CFG --> MVM
    IS --> MVM
    MVM -- "instantiates" --> MVL
```
Sources: [MaxViT_tutorial.ipynb:121-157]()

### Pre-trained Checkpoints
The repository provides access to pre-trained checkpoints across five scales (Tiny, Small, Base, Large, XLarge) and multiple resolutions (224, 384, 512). These are hosted on GCS [MaxViT_tutorial.ipynb:77-99]().

| Model Scale | Dataset | Resolution | GCS Path Prefix |
| :--- | :--- | :--- | :--- |
| MaxViTTiny | ImageNet-1K | 224, 384, 512 | `gs://gresearch/maxvit/ckpts/maxvittiny/i1k/` |
| MaxViTBase | ImageNet-21K | 384, 512 | `gs://gresearch/maxvit/ckpts/maxvitbase/i21k_i1k/` |

Sources: [MaxViT_tutorial.ipynb:77-99]()

---

## Technical Execution Flow

The tutorial demonstrates how to run a benchmark inference pass. The data flow from input specification to the finalized Keras model is detailed below.

**Inference Pipeline Setup**
```mermaid
sequenceDiagram
    participant User as "User/Tutorial"
    participant HP as "hparams.py"
    participant MVM as "MaxViTModel (tf.keras.Model)"
    participant MV as "maxvit.py (MaxViT)"

    User->>HP: lookup(MODEL_NAME)
    HP-->>User: config
    User->>MVM: __init__(model_name, model_input_size)
    Note over MVM: Adjust window_size & grid_size<br/>based on input_size
    MVM->>MV: MaxViT(config.model)
    MV-->>MVM: model_layers
    MVM->>MVM: super().__init__(inputs, outputs)
    User->>MVM: call(images, training=False)
```
Sources: [MaxViT_tutorial.ipynb:129-171]()

---

# Page: Model Variants and Performance

# Model Variants and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/i21k_jft_results.png](doc/i21k_jft_results.png)
- [doc/imagenet_results.png](doc/imagenet_results.png)
- [doc/maxvit_arch.png](doc/maxvit_arch.png)

</details>



This page provides a detailed technical overview of the MaxViT model family, including the specifications for the five primary scales (Tiny, Small, Base, Large, and Extra-Large) and their benchmark results across standard computer vision datasets.

MaxViT is a hybrid architecture that combines Convolutional Neural Networks (CNNs) with Vision Transformers (ViTs). By utilizing a hierarchical structure and a novel multi-axis attention mechanism, it achieves linear complexity relative to image resolution, allowing for global receptive fields even in early, high-resolution stages of the network [README.md:31-34]().

## Model Variants and Specifications

The repository defines five distinct model scales. Each variant is characterized by its number of blocks per stage and the dimensionality of its feature maps. The configuration for these models is managed through a centralized registry system [hparams_registry.py:23-27]().

### Technical Specifications

The following table details the architectural parameters, parameter counts, and computational complexity (FLOPs) for each variant at the standard 224x224 input resolution.

| Model Variant | # Parameters | FLOPs (224x224) | Stages | Block Config |
| :--- | :--- | :--- | :--- | :--- |
| **MaxViT-T** (Tiny) | 31M | 5.6B | 4 | `[2, 2, 5, 2]` |
| **MaxViT-S** (Small) | 69M | 11.7B | 4 | `[2, 2, 5, 2]` |
| **MaxViT-B** (Base) | 119M | 24.2B | 4 | `[2, 2, 5, 2]` |
| **MaxViT-L** (Large) | 212M | 43.9B | 4 | `[2, 2, 5, 2]` |
| **MaxViT-XL** (Extra-Large) | 475M | 97.8B | 4 | `[2, 2, 5, 2]` |

*Note: While the block counts (number of MaxViT blocks per stage) are consistent across variants in the default configuration, the channel widths and head dimensions scale to increase capacity [README.md:62-88]().*

### Code-to-Variant Mapping

The variants are instantiated via specific configuration strings in the `hparams` module.

**Variant Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserVariant["Model Variant Name (e.g., 'maxvit_t')"]
    end

    subgraph "Code Entity Space"
        Registry["hparams_registry.py: registry_map"]
        Lookup["hparams.py: lookup()"]
        Config["hparam_configs.py: Config"]
        Model["models/maxvit.py: MaxViT class"]
    end

    UserVariant -->|string key| Lookup
    Lookup -->|queries| Registry
    Registry -->|returns| Config
    Config -->|passed to| Model
```
**Sources:** [hparams.py:20-25](), [hparams_registry.py:23-35](), [models/maxvit.py:530-545]()

## Benchmark Performance

MaxViT demonstrates state-of-the-art performance across ImageNet-1K, ImageNet-21K, and JFT datasets.

### ImageNet-1K Results
Performance scales significantly with input resolution due to the multi-axis attention's ability to handle varying grid/window sizes [README.md:62-75]().

| Name | Resolution | Top-1 Acc. | #Params | FLOPs |
| :--- | :--- | :--- | :--- | :--- |
| MaxViT-T | 224x224 | 83.62% | 31M | 5.6B |
| MaxViT-T | 512x512 | 85.72% | 31M | 33.7B |
| MaxViT-S | 224x224 | 84.45% | 69M | 11.7B |
| MaxViT-B | 224x224 | 84.95% | 119M | 24.2B |
| MaxViT-L | 512x512 | 86.70% | 212M | 245.4B |

### Large-Scale Pre-training (ImageNet-21K & JFT)
MaxViT models exhibit strong scaling laws when pre-trained on larger datasets like ImageNet-21K or Google's internal JFT dataset [README.md:47-51]().

| Name | Pre-train | Fine-tune Res | Top-1 Acc. |
| :--- | :--- | :--- | :--- |
| MaxViT-B | ImageNet-21K | 512x512 | 88.2% |
| MaxViT-L | ImageNet-21K | 512x512 | 88.5% |
| MaxViT-XL | ImageNet-21K | 512x512 | 88.7% |

**Performance Comparison Visualization**
The following diagram illustrates how the model performance (Top-1 Accuracy) relates to model scale and data flow within the evaluation driver.

```mermaid
sequenceDiagram
    participant Driver as eval_ckpt.py: MaxViTDriver
    participant Model as models/maxvit.py: MaxViT
    participant Result as doc/imagenet_results.png

    Driver->>Model: build_model(config)
    Note over Model: Instantiate Variant (T, S, B, L, XL)
    Driver->>Model: run_inference(dataset)
    Model-->>Driver: Logits/Predictions
    Driver->>Result: Achieves Benchmark (e.g., 83.62% for Tiny)
```
**Sources:** [eval_ckpt.py:194-210](), [README.md:62-64](), [doc/imagenet_results.png]()

## Implementation Detail: Resolution Scaling

A key technical feature of MaxViT is its ability to scale to higher resolutions (384x384, 512x512) without retraining the core architecture. This is handled by the `MaxViTDriver` which adjusts the `window_size` and `grid_size` parameters during inference to maintain optimal attention patterns [eval_ckpt.py:220-235]().

1.  **Input Handling**: The `preprocess_image` function in `utils.py` resizes inputs to the target resolution [utils.py:195-205]().
2.  **Attention Adaptation**: The `MaxViT` model dynamically partitions the input feature maps into windows and grids based on the configured sizes [models/maxvit.py:340-360]().
3.  **Relative Bias Interpolation**: If the window size at inference differs from training, the relative positional biases are typically interpolated (though specific logic for this resides within the attention utility functions).

**Sources:** [eval_ckpt.py:215-230](), [models/maxvit.py:338-350](), [utils.py:190-210](), [README.md:58-60]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaxViT_tutorial.ipynb](MaxViT_tutorial.ipynb)
- [maxvit/models/maxvit.py](maxvit/models/maxvit.py)

</details>



The MaxViT architecture is a hierarchical vision backbone that combines the strengths of Convolutional Neural Networks (CNNs) and Vision Transformers (ViTs). It is designed to provide global receptive fields with linear complexity relative to the input image size, achieved through a novel "Multi-Axis Attention" mechanism.

## Hybrid Design and Hierarchy

MaxViT follows a four-stage hierarchical structure similar to traditional ResNets, where the spatial resolution is progressively halved while the channel dimension increases [maxvit/models/maxvit.py:848-854](). Each stage consists of multiple stacked MaxViT blocks.

The architecture is "hybrid" because it integrates:
1.  **MBConv Blocks**: Standard MobileNetV2-style inverted residual blocks that provide local inductive biases and spatial downsampling [maxvit/models/maxvit.py:756-778]().
2.  **Transformer Blocks**: Utilizing Multi-Axis Attention to capture both local and global dependencies [maxvit/models/maxvit.py:804-825]().

### Data Flow Overview

The following diagram illustrates the high-level data flow from an input image through the `MaxViT` class stages.

**MaxViT Hierarchical Flow**
```mermaid
graph TD
    Input["Input Image (B, H, W, 3)"] --> Stem["Stem (Conv2D)"]
    Stem --> Stage1["Stage 1 (MaxViTBlock x N1)"]
    Stage1 --> Stage2["Stage 2 (MaxViTBlock x N2)"]
    Stage2 --> Stage3["Stage 3 (MaxViTBlock x N3)"]
    Stage3 --> Stage4["Stage 4 (MaxViTBlock x N4)"]
    Stage4 --> Head["Global Pool + TrailDense (Head)"]
    Head --> Output["Logits"]

    subgraph "MaxViT Stage"
        direction TB
        S_MBConv["MBConvBlock (Downsample)"] --> S_Blocks["MaxViTBlock(s)"]
    end
```
**Sources:** [maxvit/models/maxvit.py:848-910](), [maxvit/models/maxvit.py:935-950]()

---

## The MaxViT Block Structure

The core building block of the architecture is the `MaxViTBlock`. Unlike standard ViTs that apply attention to the entire sequence, a `MaxViTBlock` decomposes the attention operation into two distinct parts to maintain efficiency:

1.  **MBConv Layer**: Performs local feature extraction and uses `TpuBatchNormalization` [maxvit/models/maxvit.py:766-773]().
2.  **Block Attention (Local)**: Applies self-attention within non-overlapping local windows (e.g., 7x7) [maxvit/models/maxvit.py:813-815]().
3.  **Grid Attention (Global)**: Applies self-attention across a sparse grid of pixels distributed over the entire image, enabling global interaction [maxvit/models/maxvit.py:817-820]().

For a detailed look at the implementation of these components, see **[MaxViT Model Implementation](#2.1)**.

**MaxViTBlock Entity Association**
```mermaid
graph LR
    subgraph "maxvit/models/maxvit.py"
        Block["class MaxViTBlock"]
        MBConv["class MBConvBlock"]
        Attn["class Attention"]
    end

    Block --> MBConv
    Block --> BlockAttn["Attention (Block-mode)"]
    Block --> GridAttn["Attention (Grid-mode)"]
    
    MBConv --> SE["Squeeze-and-Excitation"]
    BlockAttn --> RelBias["Relative Positional Bias"]
    GridAttn --> RelBias
```
**Sources:** [maxvit/models/maxvit.py:804-830](), [maxvit/models/maxvit.py:756-790](), [maxvit/models/maxvit.py:120-168]()

---

## Multi-Axis Attention

The defining innovation of MaxViT is the Multi-Axis Attention mechanism. It circumvents the quadratic complexity of global self-attention by alternating between:

*   **Window Partitioning**: Breaking the image into small windows to perform local attention.
*   **Grid Partitioning**: Dilating the sampling points to form a grid that covers the full image resolution, allowing the model to "see" globally while only attending to a fixed number of pixels.

This mechanism relies on utility functions like `window_partition` and `grid_partition` to reshape tensors before applying the `Attention` class. For details on how these partitions and relative biases are calculated, see **[Multi-Axis Attention Mechanism](#2.2)**.

---

## Common Operations

The architecture utilizes several standardized operations defined in `common_ops.py` and `attention_utils.py`:
*   **Stochastic Depth**: Implemented via `drop_connect` to regularize the deep hierarchy [maxvit/models/common_ops.py:126-140]().
*   **Activations**: Primarily uses `swish` (SILU) activations [maxvit/models/common_ops.py:34-36]().
*   **Normalization**: Uses `TpuBatchNormalization` which is optimized for high-performance training [maxvit/models/maxvit.py:483-490]().

For a full list of supporting operations and image preprocessing logic, see **[Common Operations and Utilities](#2.3)**.

---
**Sources:**
- [maxvit/models/maxvit.py:804-950]() (MaxViT and MaxViTBlock definitions)
- [maxvit/models/maxvit.py:756-790]() (MBConvBlock definition)
- [maxvit/models/common_ops.py:126-140]() (Drop connect logic)
- [MaxViT_tutorial.ipynb:129-158]() (Model instantiation example)

---

# Page: MaxViT Model Implementation

# MaxViT Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/__init__.py](maxvit/__init__.py)
- [maxvit/models/__init__.py](maxvit/models/__init__.py)
- [maxvit/models/maxvit.py](maxvit/models/maxvit.py)

</details>



This page provides a technical deep dive into the implementation of the MaxViT model within the `maxvit/models/maxvit.py` module. It covers the structural hierarchy of the network, the specific Keras layers used to build the multi-axis attention mechanism, and the data flow from input images to final classification endpoints.

## Top-Level Model Structure

The `MaxViT` class [maxvit/models/maxvit.py:596-602]() is the primary entry point for the architecture. It implements a hierarchical vision transformer that alternates between local and global attention across four distinct stages.

### Model Hierarchy and Data Flow
The model follows a standard hierarchical design where the spatial resolution decreases while the channel dimension increases across four stages.

1.  **Stem**: An initial `Conv2d` layer that performs downsampling (typically 2x) [maxvit/models/maxvit.py:726-735]().
2.  **Stages 1-4**: Each stage consists of multiple `MaxViTBlock` units. The first block of each stage (except potentially the first) typically performs downsampling via the `MBConvBlock` [maxvit/models/maxvit.py:756-764]().
3.  **Head**: The final features are processed through global average pooling and a `TrailDense` layer for classification [maxvit/models/maxvit.py:781-792]().

### Code Entity Mapping: High-Level Architecture
The following diagram maps the conceptual architecture to the specific classes and methods in the codebase.

**MaxViT Structural Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["MaxViT (Class)"] --> B["_build_stem (Method)"]
        A --> C["_build_stages (Method)"]
        A --> D["_build_head (Method)"]
        
        C --> E["MaxViTBlock (Class)"]
        E --> F["MBConvBlock (Class)"]
        E --> G["Attention (Class)"]
        
        G --> H["TrailDense (Class)"]
    end

    subgraph "Natural Language Space"
        direction LR
        I["Input Image"] --> J["Feature Extraction"]
        J --> K["Hierarchical Stages"]
        K --> L["Global Pooling & Logits"]
    end

    B -.-> J
    C -.-> K
    D -.-> L
```
**Sources:** [maxvit/models/maxvit.py:596-792]()

---

## Core Building Blocks

### MaxViTBlock
The `MaxViTBlock` [maxvit/models/maxvit.py:512-518]() is the fundamental unit of the architecture. It sequentially applies three main components:
1.  **MBConvBlock**: A mobile inverted bottleneck convolution for local feature extraction and optional downsampling [maxvit/models/maxvit.py:557-562]().
2.  **Block Attention**: Self-attention applied within local windows [maxvit/models/maxvit.py:564-572]().
3.  **Grid Attention**: Self-attention applied on a dilated grid to capture global dependencies [maxvit/models/maxvit.py:574-582]().

### MBConvBlock
The `MBConvBlock` [maxvit/models/maxvit.py:406-412]() implements the inverted residual structure. It includes:
*   **Expansion**: A 1x1 convolution to increase channel depth [maxvit/models/maxvit.py:456-460]().
*   **Depthwise Conv**: A 3x3 depthwise convolution [maxvit/models/maxvit.py:462-468]().
*   **Squeeze-and-Excitation (SE)**: Global context modeling [maxvit/models/maxvit.py:470-474]().
*   **Projection**: A 1x1 convolution to project back to the original or target channel dimension [maxvit/models/maxvit.py:476-481]().

### Attention Module
The `Attention` class [maxvit/models/maxvit.py:120-133]() is a flexible multi-head attention implementation. It uses `TrailDense` for Query (Q), Key (K), and Value (V) projections [maxvit/models/maxvit.py:147-161]().
*   **Relative Positional Bias**: Supports `2d_multi_head` relative attention using a lookup table generated by `attn_utils.generate_lookup_tensor` [maxvit/models/maxvit.py:202-211]().
*   **Softmax**: Uses `float32_softmax` to ensure numerical stability during the attention score calculation [maxvit/models/maxvit.py:29-31](), [maxvit/models/maxvit.py:249]().

### TrailDense
A specialized dense layer [maxvit/models/maxvit.py:49-58]() that can project multiple trailing dimensions simultaneously using `tf.einsum` [maxvit/models/maxvit.py:114](). This is heavily used in the `Attention` module to handle the `[batch, height, width, channels]` or `[batch, heads, seq_len, head_dim]` shapes efficiently.

**Sources:** [maxvit/models/maxvit.py:49-161](), [maxvit/models/maxvit.py:406-582]()

---

## Data Flow and Tensor Transformations

The data flow within a `MaxViTBlock` involves complex partitioning and stitching operations to implement the multi-axis attention.

**Attention Data Flow Diagram**
```mermaid
sequenceDiagram
    participant MB as MBConvBlock
    participant BP as Block Partition
    participant BA as Block Attention
    participant BS as Block Stitch
    participant GP as Grid Partition
    participant GA as Grid Attention
    participant GS as Grid Stitch

    MB->>BP: Input [B, H, W, C]
    BP->>BA: Partitioned [B*G, P, P, C]
    BA->>BS: Local Attention
    BS->>GP: Reshaped [B, H, W, C]
    GP->>GA: Dilated Grid [B*P, G, G, C]
    GA->>GS: Global Attention
    GS->>MB: Final Output [B, H, W, C]
```
*Note: P = Window Size, G = Grid Size.*

**Sources:** [maxvit/models/maxvit.py:557-582]()

---

## Configuration and Training Features

### Endpoints Dictionary
The `MaxViT` model returns an `endpoints` dictionary [maxvit/models/maxvit.py:794-802](). This allows users to access intermediate feature maps (e.g., for object detection or segmentation tasks) using keys like `stage_1`, `stage_2`, etc. [maxvit/models/maxvit.py:766-770]().

### Stochastic Depth
The model implements stochastic depth (drop path) via `ops.drop_connect` [maxvit/models/maxvit.py:24](). The survival probability is linearly decayed across the layers of the network [maxvit/models/maxvit.py:743-747]().

### TpuBatchNormalization
To ensure compatibility with TPU training, the model uses a custom `TpuBatchNormalization` wrapper [maxvit/models/maxvit.py:353-358](). This layer handles the `fused` parameter correctly based on whether the code is running on a TPU or CPU/GPU [maxvit/models/maxvit.py:382-393]().

### Config Management
The model is initialized using a `Config` object [maxvit/models/maxvit.py:603](). The helper function `create_config_from_dict` [maxvit/models/maxvit.py:34-46]() ensures that all required keys (like `num_classes`, `window_size`, and `grid_size`) are present before building the Keras layers.

**Sources:** [maxvit/models/maxvit.py:34-46](), [maxvit/models/maxvit.py:353-393](), [maxvit/models/maxvit.py:743-802]()

---

# Page: Multi-Axis Attention Mechanism

# Multi-Axis Attention Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/attention_utils.py](maxvit/models/attention_utils.py)
- [maxvit/models/maxvit.py](maxvit/models/maxvit.py)

</details>



The Multi-Axis Attention (Max-SA) mechanism is the core innovation of the MaxViT architecture. It decomposes standard global self-attention into two sparse, computationally efficient operations: **Block Attention** (local) and **Grid Attention** (global). This approach allows the model to achieve global receptive fields with linear complexity relative to the image resolution.

## Overview of Multi-Axis Attention

Standard global self-attention has $O((HW)^2)$ complexity, making it prohibitive for high-resolution images. MaxViT addresses this by alternating between two types of attention within each `MaxViTBlock` [maxvit/models/maxvit.py:534-548]():

1.  **Block Attention:** Operates on local non-overlapping windows of size $P \times P$.
2.  **Grid Attention:** Operates on a dilated grid of pixels, effectively capturing global context by attending to pixels spaced apart by a fixed stride.

### Data Flow and Partitioning

The mechanism relies on three primary spatial transformation operations to prepare tensors for the `Attention` layer [maxvit/models/maxvit.py:120]():

| Operation | Function | Implementation |
| :--- | :--- | :--- |
| `window_partition` | Partitions an input of $(H, W)$ into windows of $(P, P)$. | [maxvit/models/maxvit.py:561-574]() |
| `grid_partition` | Partitions an input into a grid by dilating the sampling. | [maxvit/models/maxvit.py:577-590]() |
| `stitch_back` | Reverses partitioning to restore the original spatial shape. | [maxvit/models/maxvit.py:593-605]() |

### Logic Flow: Natural Language to Code Entities

The following diagram illustrates how spatial concepts in the MaxViT paper map to specific functions and classes in the codebase.

**Spatial Transformation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        LocalWindow["Local Window (P x P)"]
        GlobalGrid["Global Dilated Grid"]
        Reconstruction["Spatial Reconstruction"]
    end

    subgraph "Code Entity Space (maxvit.py)"
        PartitionFunc["window_partition()"]
        GridFunc["grid_partition()"]
        StitchFunc["stitch_back()"]
        MaxBlock["MaxViTBlock"]
    end

    LocalWindow --> PartitionFunc
    GlobalGrid --> GridFunc
    Reconstruction --> StitchFunc

    MaxBlock -->|"calls"| PartitionFunc
    MaxBlock -->|"calls"| GridFunc
    MaxBlock -->|"calls"| StitchFunc
```
Sources: [maxvit/models/maxvit.py:534-605]()

---

## Partitioning Mechanics

### Window Partitioning (Block Attention)
In `window_partition`, the input tensor of shape `[B, H, W, C]` is reshaped into `[B, H//p, W//p, p, p, C]`, then transposed and flattened into `[B', p*p, C]`. This ensures that the `Attention` layer only sees pixels within a local $p \times p$ neighborhood [maxvit/models/maxvit.py:561-574]().

### Grid Partitioning (Grid Attention)
In `grid_partition`, the input is reshaped such that the grid elements are distributed. For a grid size $G$, the input `[B, H, W, C]` is transformed into `[B, g, g, H//g, W//g, C]`, where $g=G$. This creates a sparse global view where the "local" window for the attention head actually consists of pixels sampled at regular intervals across the entire image [maxvit/models/maxvit.py:577-590]().

**Attention Partitioning Flow**
```mermaid
graph LR
    Input["Input Tensor [B, H, W, C]"]
    
    subgraph "Block Attention Path"
        WP["window_partition"]
        AttnB["Attention Layer"]
        SB1["stitch_back"]
    end

    subgraph "Grid Attention Path"
        GP["grid_partition"]
        AttnG["Attention Layer"]
        SB2["stitch_back"]
    end

    Input --> WP --> AttnB --> SB1
    SB1 --> GP --> AttnG --> SB2
```
Sources: [maxvit/models/maxvit.py:465-515](), [maxvit/models/maxvit.py:561-605]()

---

## Relative Positional Bias

MaxViT uses 2D relative positional biases to provide the `Attention` layer with spatial context. This is implemented in the `Attention` class [maxvit/models/maxvit.py:120]() and supported by `attention_utils.py`.

### Key Components

*   **`generate_lookup_tensor`**: Generates a one-hot lookup matrix that maps relative distances to embedding indices [maxvit/models/attention_utils.py:39-76]().
*   **`reindex_2d_einsum_lookup`**: Uses `tf.einsum` to efficiently map a learned bias table of shape `[2p-1, 2p-1]` to the attention matrix of shape `[p*p, p*p]` [maxvit/models/attention_utils.py:79-130]().
*   **`rel_bias` Variable**: A trainable parameter defined within the `Attention` layer when `rel_attn_type` is specified [maxvit/models/maxvit.py:207-217]().

### Implementation Detail
The `Attention` layer builds the bias during the `call` phase by calling `reindex_2d_einsum_lookup`. The resulting bias is added to the attention logits before the softmax operation [maxvit/models/maxvit.py:273-277]().

Sources: [maxvit/models/maxvit.py:182-217](), [maxvit/models/attention_utils.py:79-130]()

---

## Attention Utilities (`attention_utils.py`)

The `attention_utils` module provides optimized operations for attention calculation, specifically handling numerical stability and indexing.

### `float32_softmax`
To prevent numerical instability and precision loss during training (especially when using `bfloat16`), MaxViT casts attention logits to `float32` before applying softmax, then casts the result back to the original `dtype` [maxvit/models/attention_utils.py:133-135]().

### Lookup and Reindexing
The reindexing logic allows the model to use a small parameter table to represent all possible relative positions in a window or grid.

| Function | Role |
| :--- | :--- |
| `maybe_reset_cache` | Clears the internal `_CACHE` to prevent memory leaks or graph conflicts across different sessions [maxvit/models/attention_utils.py:22-37](). |
| `generate_lookup_tensor` | Creates the indexing mask used by `einsum` for spatial mapping [maxvit/models/attention_utils.py:39-76](). |
| `reindex_2d_einsum_lookup` | Performs the two-step `einsum` (height lookup then width lookup) to expand the bias table [maxvit/models/attention_utils.py:118-124](). |

Sources: [maxvit/models/attention_utils.py:19-135]()

---

# Page: Common Operations and Utilities

# Common Operations and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/common_ops.py](maxvit/models/common_ops.py)
- [maxvit/models/utils.py](maxvit/models/utils.py)

</details>



This page documents the foundational mathematical operations and image processing utilities used throughout the MaxViT codebase. These are primarily contained within `common_ops.py`, which handles neural network layers and stochastic depth, and `utils.py`, which manages the image preprocessing pipeline for training and evaluation.

## Neural Network Operations

The `common_ops.py` module provides standardized implementations for activation functions, spatial pooling, and stochastic depth mechanisms used across the `MBConv` and `MaxViTBlock` architectures.

### Activation Functions
The repository supports multiple activation types via `activation_fn`. While `GELU` is the default for attention-based layers, `SiLU` (Swish) and `ReLU` are also supported [maxvit/models/common_ops.py:23-33](). The `get_act_fn` utility allows for flexible configuration by returning a `functools.partial` object or a callable [maxvit/models/common_ops.py:36-44]().

### Stochastic Depth and Residual Connections
To improve regularization in deep architectures, MaxViT implements Stochastic Depth via `drop_connect`. This function drops entire convolutional or attention paths with a specified survival probability during training [maxvit/models/common_ops.py:65-82]().

The `residual_add` function serves as the standard entry point for combining path outputs with shortcuts. It wraps the `drop_connect` logic, ensuring that the residual branch is scaled appropriately during training so that no additional computation is required at test time [maxvit/models/common_ops.py:85-89]().

### Tensor Reshaping Utilities
MaxViT frequently transitions between 2D spatial maps (for convolutions) and 1D sequences (for attention).
*   **`maybe_reshape_to_2d`**: Converts a sequence of shape `[Batch, Length, Channels]` back to `[Batch, Height, Width, Channels]`. If height is not provided, it assumes a square input [maxvit/models/common_ops.py:111-126]().
*   **`maybe_reshape_to_1d`**: Flattens spatial dimensions into a single sequence dimension [maxvit/models/common_ops.py:129-139]().

**Sources:** [maxvit/models/common_ops.py:23-139]()

---

## Image Preprocessing Pipeline

The `utils.py` module defines the data flow from raw image bytes to tensors ready for model consumption. It supports both training-time augmentation and evaluation-time normalization.

### Preprocessing Flow
The primary entry point is `preprocess_image`, which branches based on the `is_training` flag [maxvit/models/utils.py:168-183]().

**Image Preprocessing Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["image_bytes (Tensor)"]
    end

    subgraph "preprocess_image Logic"
        B{"is_training?"}
        C["preprocess_for_train"]
        D["preprocess_for_eval"]
    end

    subgraph "Operations"
        E["_decode_and_random_crop"]
        F["_flip (Horizontal)"]
        G["_decode_and_center_crop"]
        H["CROP_PADDING = 32"]
    end

    subgraph "Output Space"
        I["bfloat16 / float32 Tensor"]
    end

    A --> B
    B -- "True" --> C
    B -- "False" --> D
    
    C --> E
    E --> F
    F --> I
    
    D --> G
    G -- "Uses" --> H
    G --> I
```
**Sources:** [maxvit/models/utils.py:25-183]()

### Training Augmentation
During training, the pipeline employs `_decode_and_random_crop`, which utilizes `distorted_bounding_box_crop` to perform area and aspect ratio distortions [maxvit/models/utils.py:85-95](). This is followed by a random horizontal flip [maxvit/models/utils.py:129-132]().

### Evaluation Pipeline
For evaluation, the pipeline uses `_decode_and_center_crop`. This implementation calculates a crop size relative to the `CROP_PADDING` constant (default 32) to ensure the central region of the image is captured before resizing to the target `IMAGE_SIZE` [maxvit/models/utils.py:108-126]().

### Precision Handling
Both pipelines conclude by converting the image to the desired `dtype`. If `use_bfloat16` is enabled, the image is cast to `tf.bfloat16` to leverage TPU acceleration [maxvit/models/utils.py:147-148](), [maxvit/models/utils.py:163-164]().

**Sources:** [maxvit/models/utils.py:24-165]()

---

## TPU Utilities

For distributed training on TPU clusters, `common_ops.py` provides `cross_replica_mean`. This utility calculates the average value of a tensor across all TPU replicas, supporting optional `group_assignment` for localized synchronization [maxvit/models/common_ops.py:92-108]().

**Code Entity Mapping**
| Feature | Code Entity | File |
| :--- | :--- | :--- |
| **Stochastic Depth** | `drop_connect` | [maxvit/models/common_ops.py:65]() |
| **Residual Path** | `residual_add` | [maxvit/models/common_ops.py:85]() |
| **TPU Sync** | `cross_replica_mean` | [maxvit/models/common_ops.py:92]() |
| **Training Preproc** | `preprocess_for_train` | [maxvit/models/utils.py:135]() |
| **Evaluation Preproc** | `preprocess_for_eval` | [maxvit/models/utils.py:152]() |

**Sources:** [maxvit/models/common_ops.py:65-108](), [maxvit/models/utils.py:135-152]()

---

# Page: Configuration and Hyperparameter System

# Configuration and Hyperparameter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/hparam_configs.py](maxvit/models/hparam_configs.py)
- [maxvit/models/hparams.py](maxvit/models/hparams.py)
- [maxvit/models/hparams_registry.py](maxvit/models/hparams_registry.py)

</details>



The MaxViT repository employs a centralized, hierarchical configuration system to manage model architectures, training regimes, and evaluation settings. This system ensures that experimental parameters are reproducible, easily overridable via command-line or YAML, and strictly typed through a specialized configuration class.

The system is built on three pillars:
1.  **A recursive `Config` utility class** that provides attribute-based access to nested dictionaries.
2.  **A global registry** for mapping model names to their respective configuration objects.
3.  **A library of predefined hyperparameters** covering model variants (Tiny to XL) and specific datasets like ImageNet-1K.

## System Overview

The configuration flow begins with the definition of a base configuration, which is then specialized for different model scales and training tasks. These configurations are registered in a global map, allowing the model factory and evaluation drivers to retrieve the correct settings using a simple string identifier.

### Configuration Entity Map
The following diagram illustrates how natural language concepts for model configuration map to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Variant (e.g., 'maxvit_tiny')"]
        B["Training Recipe"]
        C["Parameter Override"]
    end

    subgraph "Code Entity Space"
        D["hparams.lookup()"]
        E["registry_map"]
        F["Config Class"]
        G["hp/vision_i1k.py"]
        H["hp/vision.py"]
    end

    A --> D
    D --> E
    E --> G
    G --> H
    B --> G
    C --> F
```
**Sources:** [maxvit/models/hparams.py:23-28](), [maxvit/models/hparams_registry.py:16-21](), [maxvit/models/hparam_configs.py:38-45]()

## Config Class and Registry Infrastructure

The foundation of the hyperparameter system is the `Config` class and the registration mechanism. The `Config` class extends the standard Python `dict` to support dot-notation access (e.g., `config.train.learning_rate`) and provides robust methods for merging updates from YAML files or formatted strings.

The registry pattern decouples the model implementation from the specific hyperparameter sets, allowing the `maxvit` library to support a wide array of experimental configurations without modifying the core architecture code.

*   **Config Class:** Implements recursive updates, deep copying, and serialization to/from YAML or "key=value" strings. [maxvit/models/hparam_configs.py:38-222]()
*   **Registry:** Uses a decorator pattern to populate a global `registry_map` with configuration functions. [maxvit/models/hparams_registry.py:16-21]()
*   **Lookup Utility:** Provides a centralized `lookup()` function to retrieve configurations by name (e.g., `maxvit:maxvit_tiny_224`). [maxvit/models/hparams.py:23-28]()

For details, see [Config Class and Registry Infrastructure](#3.1).

**Sources:** [maxvit/models/hparam_configs.py:38-45](), [maxvit/models/hparams_registry.py:16-21](), [maxvit/models/hparams.py:23-28]()

## Model Hyperparameter Definitions

The `hp/` sub-package contains the concrete definitions for every MaxViT variant. These are organized hierarchically:
1.  **Base Vision Config:** Defines universal defaults for the architecture (e.g., number of stages, activation functions) and training (e.g., optimizer settings, augmentation types).
2.  **Model Scales:** Specific dictionaries for `maxvit_t`, `maxvit_s`, `maxvit_b`, `maxvit_l`, and `maxvit_xl` that define the depth (number of blocks) and width (channel dimensions) for each stage.
3.  **Task Recipes:** Specialized configurations in `vision_i1k.py` that combine a model scale with specific resolutions (224, 384, 512) and training regimes (pre-training vs. fine-tuning).

### Hyperparameter Inheritance Flow

```mermaid
graph TD
    subgraph "Base Definitions"
        BASE["vision.py: BASE_CONFIG"]
    end

    subgraph "Model Scales"
        TINY["vision.py: maxvit_t"]
        SMALL["vision.py: maxvit_s"]
    end

    subgraph "Task Specifics"
        I1K_224["vision_i1k.py: maxvit_tiny_224"]
        I1K_384["vision_i1k.py: maxvit_tiny_384"]
    end

    BASE --> TINY
    BASE --> SMALL
    TINY --> I1K_224
    TINY --> I1K_384
```
**Sources:** [maxvit/models/hp/vision.py:1-20](), [maxvit/models/hp/vision_i1k.py:1-20]()

For details, see [Model Hyperparameter Definitions](#3.2).

**Sources:** [maxvit/models/hp/vision.py:1-20](), [maxvit/models/hp/vision_i1k.py:1-20]()

---

# Page: Config Class and Registry Infrastructure

# Config Class and Registry Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/hparam_configs.py](maxvit/models/hparam_configs.py)
- [maxvit/models/hparams.py](maxvit/models/hparams.py)
- [maxvit/models/hparams_registry.py](maxvit/models/hparams_registry.py)

</details>



The MaxViT codebase utilizes a centralized configuration and registry system to manage model hyperparameters, architectural variants, and training recipes. This infrastructure ensures that experimental configurations are reproducible, serializable, and easily accessible via a string-based lookup mechanism.

## The Config Class

The `Config` class, defined in `maxvit/models/hparam_configs.py`, is a specialized dictionary subclass designed for hierarchical hyperparameter management. It supports attribute-style access (e.g., `cfg.model.name`) and provides utilities for deep copying, serialization, and recursive updates.

### Key Features and Implementation

*   **Attribute Access**: The class overrides `__setattr__`, `__getattr__`, `__setitem__`, and `__getitem__` to allow seamless transitions between dictionary-style and object-style access [maxvit/models/hparam_configs.py:49-63]().
*   **Recursive Nesting**: When a standard dictionary is assigned to a `Config` attribute, it is automatically converted into a `Config` instance [maxvit/models/hparam_configs.py:50-51]().
*   **Serialization**: Supports YAML serialization via `yaml.dump` and `yaml.load` for saving and loading experiment configurations [maxvit/models/hparam_configs.py:100-104, 165-174]().
*   **Deep Copying**: Implements custom `__deepcopy__` and `replace()` methods to ensure that configuration objects can be branched without side effects [maxvit/models/hparam_configs.py:75-79, 93-98]().

### Configuration Update and Override Logic

The `Config` class provides several methods for merging new parameters into an existing configuration:

| Method | Behavior |
| :--- | :--- |
| `update(config_dict)` | Recursively merges values and allows the creation of new keys [maxvit/models/hparam_configs.py:130-132](). |
| `override(config_dict_or_str)` | Merges values but typically disallows new keys unless specified, ensuring the base schema is respected [maxvit/models/hparam_configs.py:145-163](). |
| `parse_from_str(config_str)` | Parses a comma-separated string (e.g., `"x.y=1,x.z=2"`) into a nested dictionary structure [maxvit/models/hparam_configs.py:176-208](). |

**Sources:**
* [maxvit/models/hparam_configs.py:38-222]()

---

## Registry Infrastructure

The registry system provides a global mapping between string identifiers and configuration factory classes or functions. This allows the model-building pipeline to instantiate specific architectures (like `maxvit_tiny` or `maxvit_large`) using only a string name.

### Components of the Registry

1.  **`registry_map`**: A global dictionary that stores the mapping of prefixed names (e.g., `maxvit:MaxViTVisionConfig`) to their respective classes or functions [maxvit/models/hparams_registry.py:16-16]().
2.  **`@register` Decorator**: A convenience function used to add a class to the `registry_map`. By default, it applies a `maxvit:` prefix to the class name [maxvit/models/hparams_registry.py:19-22]().
3.  **`lookup(name)` Function**: The primary entry point for retrieving configurations. It prepends the default prefix and retrieves the configuration object from the registry [maxvit/models/hparams.py:23-28]().

### Registry Data Flow

The following diagram illustrates how a configuration is registered and subsequently retrieved by the system.

**Configuration Registration and Retrieval Flow**
```mermaid
graph TD
    subgraph "Registration Phase"
        A["hp/vision.py"] -- "@register" --> B["hparams_registry.py"]
        B -- "Updates" --> C["registry_map"]
    end

    subgraph "Retrieval Phase"
        D["User/Driver Code"] -- "lookup('maxvit_t')" --> E["hparams.py:lookup()"]
        E -- "Accesses" --> C
        C -- "Returns Config" --> F["MaxViT Model Constructor"]
    end

    style C stroke-width:2px
```

**Sources:**
* [maxvit/models/hparams_registry.py:15-22]()
* [maxvit/models/hparams.py:15-28]()

---

## Technical Mapping: From String to Config Entity

The infrastructure bridges the gap between high-level string identifiers used in command-line arguments and the low-level `Config` objects that drive model instantiation.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class "hparams_registry.py" {
        +dict registry_map
        +register(cls, prefix)
    }
    class "hparam_configs.py::Config" {
        +update(dict)
        +override(str/dict)
        +as_dict()
        +save_to_yaml(path)
    }
    class "hparams.py" {
        +lookup(name) Config
    }

    "hparams.py" ..> "hparams_registry.py" : "queries registry_map"
    "hparams_registry.py" o-- "hparam_configs.py::Config" : "stores references to"
    "hparams.py" --|> "hparam_configs.py::Config" : "returns instance"
```

### Data Flow for String Overrides

When a user provides a configuration override string (e.g., through a CLI flag), the system processes it through the `eval_str_fn` and `parse_from_str` utilities.

1.  **`eval_str_fn(val)`**: Handles type conversion for strings. It detects booleans (`true`/`false`), lists (delimited by `|`), and uses `ast.literal_eval` for numeric types [maxvit/models/hparam_configs.py:26-35]().
2.  **Recursive Merging**: The `merge_dict_recursive` helper within `parse_from_str` ensures that nested updates (like `model.head.num_classes=1000`) do not overwrite sibling keys in the configuration hierarchy [maxvit/models/hparam_configs.py:195-204]().

**Sources:**
* [maxvit/models/hparam_configs.py:26-35]()
* [maxvit/models/hparam_configs.py:176-208]()
* [maxvit/models/hparams.py:23-28]()

---

# Page: Model Hyperparameter Definitions

# Model Hyperparameter Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/hp/__init__.py](maxvit/models/hp/__init__.py)
- [maxvit/models/hp/vision.py](maxvit/models/hp/vision.py)
- [maxvit/models/hp/vision_i1k.py](maxvit/models/hp/vision_i1k.py)

</details>



This page documents the `hp/` sub-package, which serves as the central repository for MaxViT model architectures and training recipes. The system uses a hierarchical configuration approach, starting from a generic vision base and specializing into specific model scales (Tiny to XL) and dataset-specific regimes (ImageNet-1K pre-training and fine-tuning).

## Configuration Hierarchy

The configuration system is built on top of the `Config` dict-subclass, organized into a multi-level inheritance structure. This ensures that common defaults for optimizers, data augmentation, and TPU settings are maintained consistently while allowing fine-grained overrides for specific experiments.

### Data Flow and Configuration Specialization

The following diagram illustrates how configurations are composed from base definitions to specific model registrations.

**Configuration Composition Flow**

```mermaid
graph TD
    subgraph "Base Definitions (vision.py)"
        Base["Base Class (Registry Root)"] --> Vision["Vision Class (Global Defaults)"]
        Vision --> Common["maxvit_common (Arch Defaults)"]
    end

    subgraph "Model Scales (vision.py)"
        ScaleT["maxvit_t"]
        ScaleS["maxvit_s"]
        ScaleB["maxvit_b"]
        ScaleL["maxvit_l"]
        ScaleXL["maxvit_xl"]
    end

    subgraph "ImageNet-1K Recipes (vision_i1k.py)"
        Vision --> I1KBase["MaxViTI1KBase (PT Recipe)"]
        I1KBase --> Tiny["MaxViTTiny (Registered)"]
        I1KBase --> Small["MaxViTSmall (Registered)"]
        I1KBase --> BaseM["MaxViTBase (Registered)"]
        
        I1KBase --> I1KFtBase["MaxViTI1KFtBase (FT Recipe)"]
        I1KFtBase --> TinyFt["MaxViTTinyI1KFt (384px)"]
        I1KFtBase --> TinyFt512["MaxViTTinyI1KFt512 (512px)"]
    end

    ScaleT -.-> Tiny
    ScaleT -.-> TinyFt
    ScaleS -.-> Small
    ScaleB -.-> BaseM
```

**Sources:** [maxvit/models/hp/vision.py:22-137](), [maxvit/models/hp/vision_i1k.py:30-142]()

---

## Vision Base Configuration

The `Vision` class in `vision.py` defines the fundamental structure of a MaxViT experiment. It aggregates several sub-dictionaries covering the entire training and evaluation pipeline.

### Core Configuration Blocks

| Block | Key Fields | Description |
| :--- | :--- | :--- |
| `input` | `augname`, `ra_magnitude`, `mixup_alpha` | Controls RandAugment and Mixup/Cutmix settings [maxvit/models/hp/vision.py:27-33](). |
| `train` | `epochs`, `batch_size`, `lr_schedule`, `optimizer` | Default training hyperparams: AdamW, 300 epochs, Cosine decay [maxvit/models/hp/vision.py:41-56](). |
| `loss` | `xent_type`, `label_smoothing` | Standard Softmax cross-entropy with 0.1 smoothing [maxvit/models/hp/vision.py:58-59](). |
| `tpu` | `iterations_per_loop`, `use_bfloat16` | Hardware-specific settings; defaults to `bfloat16=True` [maxvit/models/hp/vision.py:89-93](). |

### Architectural Commonality
All MaxViT variants share a set of structural defaults defined in `maxvit_common`:
*   **Block Type:** Four stages of `maxvit` blocks [maxvit/models/hp/vision.py:100]().
*   **Position Encoding:** Relative positional bias is used instead of absolute encoding (`add_pos_enc=False`) [maxvit/models/hp/vision.py:101]().
*   **Downsampling:** Performed via depthwise convolution (`depth_conv`) [maxvit/models/hp/vision.py:102]().

**Sources:** [maxvit/models/hp/vision.py:21-102]()

---

## Model Scale Definitions

The repository defines five primary scales for the MaxViT architecture. These dictionaries specify the width (hidden size) and depth (number of blocks) for each of the four stages.

| Scale | Stem Width | Stage Blocks | Stage Widths | Window/Grid |
| :--- | :--- | :--- | :--- | :--- |
| **Tiny** | [64, 64] | [2, 2, 5, 2] | [64, 128, 256, 512] | 7x7 |
| **Small** | [64, 64] | [2, 2, 5, 2] | [96, 192, 384, 768] | 7x7 |
| **Base** | [64, 64] | [2, 6, 14, 2] | [96, 192, 384, 768] | 7x7 |
| **Large** | [128, 128] | [2, 6, 14, 2] | [128, 256, 512, 1024] | 7x7 |
| **XL** | [192, 192] | [2, 6, 14, 2] | [192, 384, 768, 1536] | 7x7 |

**Sources:** [maxvit/models/hp/vision.py:104-137]()

---

## ImageNet-1K Specific Recipes

The `vision_i1k.py` file contains the concrete recipes used for the results reported in the paper. It distinguishes between **Pre-training (PT)** from scratch and **Fine-tuning (FT)** at higher resolutions.

### Pre-training Recipe (`MaxViTI1KBase`)
*   **Augmentation:** Uses `randaug` with `mixup_alpha=0.8` [maxvit/models/hp/vision_i1k.py:21-27]().
*   **Optimizer:** AdamW with `lr_max=3e-3` and a 10k step warmup [maxvit/models/hp/vision_i1k.py:44-51]().
*   **Regularization:** Weight decay of 0.05, excluding bias and normalization parameters [maxvit/models/hp/vision_i1k.py:52-53]().
*   **EMA:** Exponential Moving Average with a decay of 0.9999 [maxvit/models/hp/vision_i1k.py:54]().
*   **Stochastic Depth:** Controlled via `survival_prob`, which scales down as the model size increases (Tiny: 0.8 to Large: 0.4) [maxvit/models/hp/vision_i1k.py:63-84]().

### Fine-tuning Recipe (`MaxViTI1KFtBase`)
Fine-tuning involves shifting to higher resolutions (e.g., 384px or 512px) and adjusting the attention window sizes.
*   **Resolution:** Defaults to 384px [maxvit/models/hp/vision_i1k.py:96-97]().
*   **Window Scaling:** For 384px, window and grid sizes increase to 12. For 512px, they increase to 16 [maxvit/models/hp/vision_i1k.py:125-139]().
*   **Learning Rate:** Significantly lower (`5e-5`) with no warmup [maxvit/models/hp/vision_i1k.py:100-105]().
*   **Warm Start:** Uses `warm_start_mode='init_finetune'`, which typically implies loading weights but re-initializing the classification head [maxvit/models/hp/vision_i1k.py:112]().

**Sources:** [maxvit/models/hp/vision_i1k.py:21-142]()

---

## Code Entity Mapping

The following diagram maps the high-level configuration concepts to the specific Python classes and dictionaries defined in the `hp/` sub-package.

**Entity Relationship Diagram**

```mermaid
classDiagram
    class Vision {
        +Config cfg
        +dict input_cfg
        +dict train_cfg
    }
    class MaxViTI1KBase {
        +Config cfg
        +dict i1k_pt_input
    }
    class MaxViTTiny {
        +update(maxvit_t)
        +survival_prob = 0.8
    }
    class MaxViTI1KFtBase {
        +dict i1k_ft_update
    }

    Vision <|-- MaxViTI1KBase : inherits defaults
    MaxViTI1KBase <|-- MaxViTTiny : specializes for Tiny
    MaxViTI1KBase <|-- MaxViTI1KFtBase : overrides for FT

    MaxViTTiny ..> maxvit_t : consumes arch params
    MaxViTI1KFtBase ..> i1k_ft_update : applies FT recipe
```

**Sources:** [maxvit/models/hp/vision.py:65-86](), [maxvit/models/hp/vision_i1k.py:30-120]()

### Key Registry Names
When using the `hparams.lookup()` factory, the following strings (derived from class names) are the primary entry points:
*   `maxvit_tiny`: Pre-training Tiny at 224px.
*   `maxvit_small`: Pre-training Small at 224px.
*   `maxvit_tiny_i1k_ft`: Fine-tuning Tiny at 384px.
*   `maxvit_tiny_i1k_ft512`: Fine-tuning Tiny at 512px.

**Sources:** [maxvit/models/hp/vision_i1k.py:59-134]()

---

# Page: Inference and Evaluation

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/eval_ckpt.py](maxvit/models/eval_ckpt.py)

</details>



This page provides an overview of the systems used for running inference and evaluating checkpoints in the MaxViT codebase. The evaluation framework is designed to handle multiple model scales and resolutions, supporting both standard evaluation on ImageNet and inference on individual example images.

The system is built around a driver-based architecture that manages the TensorFlow graph lifecycle, dataset loading, and model restoration from checkpoints.

## Evaluation Infrastructure

The evaluation process is centered on the `EvalCkptDriver` class and its specialization for MaxViT, the `MaxViTDriver`. These drivers abstract the complexities of session management, Exponential Moving Average (EMA) weight restoration, and resolution-dependent model configuration.

### Key Components

| Component | Description |
| :--- | :--- |
| **`EvalCkptDriver`** | Base class providing the template for dataset building, checkpoint restoration, and inference loops [maxvit/models/eval_ckpt.py:90-100](). |
| **`MaxViTDriver`** | Subclass that implements MaxViT-specific model building and preprocessing logic [maxvit/models/eval_ckpt.py:246-260](). |
| **`build_model`** | A factory function that constructs the `MaxViT` architecture and dynamically adjusts window and grid sizes based on the input resolution [maxvit/models/eval_ckpt.py:45-77](). |
| **EMA Restoration** | Logic to restore variables using `tf.train.ExponentialMovingAverage`, ensuring evaluation uses the smoothed weights often used in training [maxvit/models/eval_ckpt.py:125-132](). |

For a deep dive into these classes and the model construction logic, see **[EvalCkptDriver and MaxViTDriver](#4.1)**.

**Sources:**
- [maxvit/models/eval_ckpt.py:45-132]()
- [maxvit/models/eval_ckpt.py:246-260]()

## Image Preprocessing

Before images are fed into the model during inference or evaluation, they must pass through a standardized preprocessing pipeline. This pipeline ensures that input data matches the format expected by the model, including resizing, normalization, and optional bfloat16 casting for mixed-precision execution.

The pipeline differentiates between training and evaluation:
*   **Training:** Includes data augmentation like random cropping and horizontal flips [maxvit/models/utils.py:155-168]().
*   **Evaluation:** Typically uses a center crop to maintain consistency with standard benchmarks [maxvit/models/utils.py:171-182]().

For details on the specific transformations and the `preprocess_image` entry point, see **[Image Preprocessing Pipeline](#4.2)**.

**Sources:**
- [maxvit/models/utils.py:155-182]()

## System Data Flow

The following diagram illustrates how the driver classes interact with the model and the preprocessing utilities to perform inference.

### Inference Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Image Files & Labels"]
        Ckpt["Model Checkpoint"]
    end

    subgraph "Code Entity Space: Driver & Pipeline"
        Driver["EvalCkptDriver (eval_ckpt.py)"]
        Dataset["build_dataset()"]
        PreProc["preprocess_image (utils.py)"]
        Build["build_model()"]
        Restore["restore_model()"]
    end

    subgraph "Code Entity Space: Model"
        Model["MaxViT (maxvit.py)"]
        Weights["EMA Variables"]
    end

    Input --> Dataset
    Dataset --> PreProc
    PreProc --> Driver
    Ckpt --> Restore
    Restore --> Weights
    Weights --> Model
    Driver --> Build
    Build --> Model
    Model --> Output["Logits / Probs"]
```

**Sources:**
- [maxvit/models/eval_ckpt.py:90-210]()
- [maxvit/models/utils.py:185-215]()

## Precision and Resolution Handling

The evaluation system is designed to be flexible regarding hardware and input dimensions:

1.  **Mixed Precision:** The `set_precision_policy` function and `use_bfloat16` flags allow the model to run in `mixed_bfloat16` precision, which is critical for performance on TPUs [maxvit/models/eval_ckpt.py:29-43]().
2.  **Resolution Scaling:** The `build_model` function automatically adjusts `window_size` and `grid_size` for standard resolutions (224, 384, 512). For example, at 384x384 resolution, the window and grid sizes are increased to 12 [maxvit/models/eval_ckpt.py:54-57]().

### Model Resolution Mapping
| Input Size | Window Size | Grid Size | Scale Ratio |
| :--- | :--- | :--- | :--- |
| 224 | 7 | 7 | None |
| 384 | 12 | 12 | '384/224' |
| 512 | 16 | 16 | '512/224' |

**Sources:**
- [maxvit/models/eval_ckpt.py:29-62]()

---

# Page: EvalCkptDriver and MaxViTDriver

# EvalCkptDriver and MaxViTDriver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/eval_ckpt.py](maxvit/models/eval_ckpt.py)

</details>



The `eval_ckpt.py` module provides the infrastructure for running inference and evaluating trained MaxViT models from checkpoints. It centers around two main driver classes: `EvalCkptDriver`, which handles the generic evaluation lifecycle (dataset loading, model restoration, and metric calculation), and `MaxViTDriver`, which specializes the process for the MaxViT architecture.

## Overview of Evaluation Flow

The evaluation process involves building a TensorFlow graph that includes the image preprocessing pipeline, the model architecture, and the logic to restore weights from a checkpoint—optionally using Exponential Moving Average (EMA) variables for improved stability.

### System Architecture and Data Flow

The following diagram illustrates how the driver classes interact with the underlying MaxViT model and the TensorFlow session.

**Driver and Model Interaction**
```mermaid
graph TD
    subgraph "Driver Layer"
        A["MaxViTDriver"] -- "inherits" --> B["EvalCkptDriver"]
        A -- "calls" --> C["build_model (Factory)"]
    end

    subgraph "Model Layer"
        C -- "instantiates" --> D["maxvit.models.maxvit.MaxViT"]
        D -- "populates" --> E["model.endpoints"]
    end

    subgraph "Execution Layer"
        B -- "manages" --> F["tf.Session"]
        F -- "restores weights" --> G["tf.train.Saver"]
        G -- "loads from" --> H["Checkpoint File"]
    end

    A -- "defines" --> I["get_preprocess_fn"]
    I -- "uses" --> J["utils.preprocess_image"]
```
Sources: [maxvit/models/eval_ckpt.py:90-148](), [maxvit/models/eval_ckpt.py:220-258]()

## EvalCkptDriver Base Class

The `EvalCkptDriver` acts as a template for model evaluation. It manages the boilerplate code for TensorFlow 1.x sessions and dataset iterators.

### Key Methods
*   **`restore_model(sess, ckpt_dir, ...)`**: Locates the latest checkpoint and restores variables. If `enable_ema` is True, it uses `tf.train.ExponentialMovingAverage` to map shadow variables back to their corresponding trainable variables [maxvit/models/eval_ckpt.py:121-144]().
*   **`build_dataset(filenames, labels, is_training)`**: Creates a `tf.data.Dataset` pipeline. It uses `get_preprocess_fn` to transform raw image strings into processed tensors [maxvit/models/eval_ckpt.py:153-184]().
*   **`run_inference(...)`**: The main entry point for running a forward pass on a list of image files. It returns the softmax probabilities and the top-5 predictions [maxvit/models/eval_ckpt.py:186-218]().
*   **`eval_imagenet(ckpt_dir, data_dir, ...)`**: A specialized method for evaluating accuracy on the ImageNet validation set [maxvit/models/eval_ckpt.py:274-310]().

Sources: [maxvit/models/eval_ckpt.py:90-218](), [maxvit/models/eval_ckpt.py:274-310]()

## MaxViTDriver Subclass

`MaxViTDriver` implements the MaxViT-specific logic for the evaluation driver.

### Model Building and Preprocessing
The driver overrides `build_model` to invoke the global `build_model` factory function, which handles resolution-dependent configuration [maxvit/models/eval_ckpt.py:241-251](). It also provides the `get_preprocess_fn`, which wraps `e_utils.preprocess_image` to ensure that input images are resized and normalized correctly according to the model's requirements [maxvit/models/eval_ckpt.py:253-258]().

### Global build_model Factory
The standalone `build_model` function in `eval_ckpt.py` is responsible for:
1.  **HParam Lookup**: Retrieving the model configuration using `hparams.lookup(model_name)` [maxvit/models/eval_ckpt.py:48]().
2.  **Resolution Adjustment**: Dynamically adjusting `window_size` and `grid_size` based on the input `image_size`.
    *   **224px**: Window/Grid size = 7 [maxvit/models/eval_ckpt.py:50-53]().
    *   **384px**: Window/Grid size = 12 [maxvit/models/eval_ckpt.py:54-57]().
    *   **512px**: Window/Grid size = 16 [maxvit/models/eval_ckpt.py:58-61]().
3.  **Precision Management**: Enabling `bfloat16` mixed precision via `set_precision_policy` and `tf.tpu.bfloat16_scope()` if requested [maxvit/models/eval_ckpt.py:63-70]().

Sources: [maxvit/models/eval_ckpt.py:45-78](), [maxvit/models/eval_ckpt.py:220-258]()

## Weight Restoration and EMA

MaxViT models are often trained using Exponential Moving Average (EMA) to smooth weight updates. The evaluation system provides explicit support for restoring these EMA weights to achieve the reported benchmark accuracies.

**Weight Restoration Logic**
```mermaid
flowchart TD
    Start(["Start restore_model"]) --> CheckEMA{"enable_ema == True?"}
    CheckEMA -- Yes --> GetEMA["get_ema_vars()"]
    GetEMA --> CreateEMA["tf.train.ExponentialMovingAverage(decay=0.0)"]
    CreateEMA --> VarDict["ema.variables_to_restore(ema_vars)"]
    CheckEMA -- No --> SimpleVars["get_ema_vars()"]
    SimpleVars --> VarDict
    VarDict --> Restore["saver.restore(sess, checkpoint)"]
    Restore --> Export{"export_ckpt provided?"}
    Export -- Yes --> ApplyEMA["sess.run(ema_assign_op)"]
    ApplyEMA --> SaveNew["saver.save(sess, export_ckpt)"]
    Export -- No --> End([End])
    SaveNew --> End
```
Sources: [maxvit/models/eval_ckpt.py:80-87](), [maxvit/models/eval_ckpt.py:121-144]()

## Precision and Mixed Precision Support

The driver supports running inference in different precision modes via `set_precision_policy`.

| Policy Name | Description | Implementation Detail |
| :--- | :--- | :--- |
| `float32` | Standard single precision | Default behavior |
| `mixed_bfloat16` | Brain Floating Point | Uses `tf.tpu.bfloat16_scope()` and casts input images [maxvit/models/eval_ckpt.py:63-67]() |
| `mixed_float16` | Standard half precision | Set via `tf.keras.mixed_precision.set_global_policy` [maxvit/models/eval_ckpt.py:42]() |

Sources: [maxvit/models/eval_ckpt.py:29-43](), [maxvit/models/eval_ckpt.py:63-70]()

---

# Page: Image Preprocessing Pipeline

# Image Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/eval_ckpt.py](maxvit/models/eval_ckpt.py)
- [maxvit/models/utils.py](maxvit/models/utils.py)

</details>



The image preprocessing pipeline in MaxViT is responsible for transforming raw image binaries into tensors suitable for the model's four-stage hierarchical architecture. The pipeline is implemented primarily in `maxvit/models/utils.py` and supports different logic for training (stochastic augmentation) and evaluation (deterministic normalization).

## Pipeline Entry Point

The primary entry point for image transformation is `preprocess_image` [maxvit/models/utils.py:168-172](). This function acts as a router that directs the input `image_bytes` to either the training or evaluation sub-pipelines based on the `is_training` flag.

| Argument | Type | Description |
| :--- | :--- | :--- |
| `image_bytes` | `Tensor` | Binary image data (typically JPEG). |
| `is_training` | `bool` | If True, applies random cropping and horizontal flips. |
| `use_bfloat16` | `bool` | If True, casts the output tensor to `bfloat16`. |
| `image_size` | `int` | Target resolution (default: 224). |

### Data Flow Overview

The following diagram illustrates how raw bytes are transformed into model-ready tensors.

**Image Preprocessing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw JPEG File"]
        B["Training Mode"]
        C["Evaluation Mode"]
    end

    subgraph "Code Entity Space (utils.py)"
        A --> D["preprocess_image"]
        B --> D
        C --> D
        D -- "is_training=True" --> E["preprocess_for_train"]
        D -- "is_training=False" --> F["preprocess_for_eval"]
        
        E --> G["_decode_and_random_crop"]
        G --> H["_flip"]
        H --> I["tf.image.convert_image_dtype"]
        
        F --> J["_decode_and_center_crop"]
        J --> K["tf.image.convert_image_dtype"]
    end
```
Sources: [maxvit/models/utils.py:135-184]()

## Training Preprocessing

The training pipeline, implemented in `preprocess_for_train` [maxvit/models/utils.py:135-149](), focuses on data augmentation to improve model generalization.

1.  **Random Cropping**: Uses `_decode_and_random_crop` [maxvit/models/utils.py:85-105]() which internally calls `distorted_bounding_box_crop`.
2.  **Distorted Bounding Box**: The `distorted_bounding_box_crop` function [maxvit/models/utils.py:28-75]() utilizes `tf.image.sample_distorted_bounding_box` to generate a random crop window with an aspect ratio between 0.75 and 1.33 and an area between 8% and 100% of the original image [maxvit/models/utils.py:92-93]().
3.  **Horizontal Flip**: Applies `_flip` [maxvit/models/utils.py:129-132]() which performs a random left-right reflection.
4.  **Resizing**: Images are resized to the target `image_size` using bicubic interpolation [maxvit/models/utils.py:102-103]().

Sources: [maxvit/models/utils.py:28-149]()

## Evaluation Preprocessing

The evaluation pipeline, implemented in `preprocess_for_eval` [maxvit/models/utils.py:152-165](), ensures deterministic and consistent inputs for benchmarking.

1.  **Center Crop**: Uses `_decode_and_center_crop` [maxvit/models/utils.py:108-126]().
2.  **Padding Logic**: It calculates a crop size based on a `CROP_PADDING` of 32 [maxvit/models/utils.py:25](). The crop size is determined by the ratio `image_size / (image_size + CROP_PADDING)` applied to the smaller dimension of the input image [maxvit/models/utils.py:114-117]().
3.  **Bicubic Resize**: The resulting center crop is resized to the final target resolution [maxvit/models/utils.py:124]().

Sources: [maxvit/models/utils.py:108-165]()

## Precision and Casting

MaxViT supports mixed-precision execution, particularly for TPU training and inference.

*   **bfloat16 Casting**: If `use_bfloat16` is enabled, the pipeline converts the image tensor to `tf.bfloat16` during the `tf.image.convert_image_dtype` step [maxvit/models/utils.py:147-148]().
*   **Driver Integration**: The `MaxViTDriver` (via `EvalCkptDriver`) consumes these utilities. In `build_model`, if `use_bfloat16` is requested, it explicitly casts input images and sets the global Keras precision policy to `mixed_bfloat16` [maxvit/models/eval_ckpt.py:63-66]().

**Preprocessing to Model Integration**
```mermaid
graph LR
    subgraph "maxvit/models/utils.py"
        P["preprocess_image"]
    end

    subgraph "maxvit/models/eval_ckpt.py"
        D["EvalCkptDriver.build_dataset"]
        M["build_model"]
        S["set_precision_policy"]
    end

    P --> D
    D -- "tf.cast(image, tf.float32)" --> M
    M -- "if use_bfloat16" --> S
    S -- "mixed_bfloat16" --> M
```
Sources: [maxvit/models/utils.py:168-184](), [maxvit/models/eval_ckpt.py:29-77](), [maxvit/models/eval_ckpt.py:153-184]()

## Resolution-Dependent Configuration

While the preprocessing pipeline handles the spatial resizing, the `build_model` function in `eval_ckpt.py` must adjust the MaxViT architecture to match the resulting `image_size`. This ensures the local window attention and global grid attention remain mathematically valid.

| Image Size | Window Size | Grid Size | Scale Ratio |
| :--- | :--- | :--- | :--- |
| 224 | 7 | 7 | None |
| 384 | 12 | 12 | '384/224' |
| 512 | 16 | 16 | '512/224' |

Sources: [maxvit/models/eval_ckpt.py:50-61]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/test_maxvit.py](maxvit/test_maxvit.py)

</details>



The MaxViT codebase utilizes a standardized testing infrastructure built upon the `absl-py` framework. The testing suite is designed to validate the architectural integrity of the multi-axis attention mechanism, ensure correct tensor shape propagation through the four-stage hierarchy, and verify the configuration-driven model instantiation process.

### Test Infrastructure Overview

The primary entry point for testing is located in `maxvit/test_maxvit.py`. This module uses the `absltest` framework to execute unit tests and integration tests for the model components.

The following diagram illustrates the relationship between the test runner, the model components, and the validation targets:

**MaxViT Testing Architecture**

```mermaid
graph TD
    subgraph "Test Runner"
        TR["absltest.main()"] --> TS["TestMaxViT Class"]
    end

    subgraph "Validation Targets"
        TS --> M["maxvit.models.maxvit.MaxViT"]
        TS --> MA["maxvit.models.maxvit.Attention"]
        TS --> C["maxvit.configs.hparams"]
    end

    subgraph "Verification Logic"
        M -.-> S["Shape Validation"]
        MA -.-> P["Partition Correctness"]
        C -.-> I["Instantiation Check"]
    end

    style TR stroke-dasharray: 5 5
```

**Sources:**
* [maxvit/test_maxvit.py:16-19]()

### Key Testing Areas

The test suite is intended to cover the following critical functional areas:

| Area | Description | Code Entities Involved |
| :--- | :--- | :--- |
| **Model Constructors** | Validates that models can be instantiated using various `hparams` configurations (Tiny, Small, Base, etc.). | `hparams.lookup()`, `maxvit.MaxViT` |
| **Forward Pass Shapes** | Ensures that input tensors (e.g., `[batch, height, width, channels]`) result in the expected output dimensions and endpoints. | `MaxViT.call()`, `MaxViT.endpoints` |
| **Attention Partitioning** | Verifies the mathematical correctness of window and grid partitioning, ensuring data is correctly "stitched back" after multi-axis attention. | `window_partition`, `grid_partition`, `stitch_back` |
| **Stochastic Depth** | Tests the application of drop-path rates across the network stages. | `common_ops.drop_connect` |

For details on specific test implementations and coverage metrics, see [Test Suite Structure](#5.1).

**Sources:**
* [maxvit/test_maxvit.py:15-15]()

### Development and Contribution

Adding new features or model variants requires corresponding test cases to be added to the suite. Developers must follow the established contribution guidelines, which include license headers and Contributor License Agreement (CLA) requirements.

For details on submission requirements and licensing, see [Contributing and Licensing](#5.2).

**Sources:**
* [maxvit/test_maxvit.py:1-13]()

***

### Child Pages

* **[Test Suite Structure](#5.1)** — Details the current state of `maxvit/test_maxvit.py`, the `absltest.main()` entry point, and the intended test coverage for model variants, tensor shape validation, and multi-axis attention correctness.
* **[Contributing and Licensing](#5.2)** — Covers the `CONTRIBUTING.md` guidelines for submitting changes, the Apache 2.0 license terms, and the Google CLA requirements for external contributors.

---

# Page: Test Suite Structure

# Test Suite Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/maxvit.py](maxvit/models/maxvit.py)
- [maxvit/test_maxvit.py](maxvit/test_maxvit.py)

</details>



This page details the test infrastructure for the MaxViT codebase. It covers the current state of the test suite, the underlying framework, and the roadmap for comprehensive model validation.

## Overview of Testing Framework

The MaxViT repository utilizes the `absl-py` testing framework, specifically the `absltest` module, which is a Google-standard wrapper around the Python `unittest` framework. The primary entry point for the test suite is located in `maxvit/test_maxvit.py` [maxvit/test_maxvit.py:16-19]().

### Entry Point and Execution
The test suite is designed to be executed as a standard Python script. The `absltest.main()` function handles test discovery and execution within the module [maxvit/test_maxvit.py:18-19]().

| Component | Entity | Role |
| :--- | :--- | :--- |
| **Test Runner** | `absltest.main()` | Discovers and runs all `TestCase` classes in the module. |
| **Base Class** | `absltest.TestCase` | The base class for all individual test suites. |
| **File Location** | `maxvit/test_maxvit.py` | The centralized location for MaxViT model and layer tests. |

Sources: [maxvit/test_maxvit.py:1-20]()

## Code Entity to Test Logic Mapping

The following diagram illustrates how the testing infrastructure is intended to interface with the core model components defined in `maxvit/models/maxvit.py`.

**MaxViT Testing Architecture**

```mermaid
graph TD
    subgraph "Test Execution Space"
        MAIN["absltest.main()"] --> TS["test_maxvit.py"]
        TS --> TVAL["Tensor Shape Validation"]
        TS --> MVAL["Model Variant Verification"]
        TS --> AVAL["Attention Correctness"]
    end

    subgraph "Model Entity Space"
        TVAL -.-> MVIT["class MaxViT"]
        MVAL -.-> HPAR["hparams.py / hparams_registry.py"]
        AVAL -.-> ATTN["class Attention"]
        AVAL -.-> BATT["class MaxViTBlock"]
    end

    MVIT -- "uses" --> BATT
    BATT -- "contains" --> ATTN
```

Sources: [maxvit/test_maxvit.py:15-20](), [maxvit/models/maxvit.py:120-133](), [maxvit/models/maxvit.py:537-550]()

## Intended Test Coverage

The test suite is structured to validate three primary pillars of the MaxViT architecture: model construction, tensor flow, and the multi-axis attention mechanism.

### 1. Model Variant Validation
Tests ensure that the factory functions and registry system can correctly instantiate the five primary model scales:
*   `maxvit_t` (Tiny)
*   `maxvit_s` (Small)
*   `maxvit_b` (Base)
*   `maxvit_l` (Large)
*   `maxvit_xl` (Extra Large)

This involves verifying that the `Config` objects are correctly passed to the `MaxViT` class constructor [maxvit/models/maxvit.py:537-560]().

### 2. Tensor Shape Validation
A critical component of the test suite is ensuring that the hierarchical stages of MaxViT correctly downsample spatial dimensions while increasing channel depth.
*   **Input**: `[batch, height, width, 3]`
*   **Stem**: Initial reduction via `Conv2D` [maxvit/models/maxvit.py:586-595]().
*   **Stages**: Four sequential stages reducing spatial resolution by $2\times$ each [maxvit/models/maxvit.py:603-618]().
*   **Output**: Global Average Pooling (GAP) leading to `[batch, num_classes]` [maxvit/models/maxvit.py:623-633]().

### 3. Multi-Axis Attention Correctness
The test suite validates the logic for partitioning and stitching tensors during the multi-axis attention cycle.

**Attention Data Flow Validation**

```mermaid
graph LR
    subgraph "Block Attention"
        B_IN["Input [B, H, W, C]"] --> B_PART["window_partition"]
        B_PART --> B_ATTN["Self-Attention"]
        B_ATTN --> B_STITCH["stitch_back"]
    end

    subgraph "Grid Attention"
        G_IN["Input [B, H, W, C]"] --> G_PART["grid_partition"]
        G_PART --> G_ATTN["Self-Attention"]
        G_ATTN --> G_STITCH["stitch_back"]
    end

    B_STITCH --> G_IN
```

The tests verify that:
1.  `window_partition` and `grid_partition` result in the expected local and global view shapes [maxvit/models/maxvit.py:182-200]().
2.  `Relative Positional Bias` is correctly indexed using `reindex_2d_einsum_lookup` [maxvit/models/maxvit.py:23-25]().
3.  The `Attention` class handles `float32_softmax` correctly for numerical stability even when the model runs in `bfloat16` [maxvit/models/maxvit.py:29-31]().

Sources: [maxvit/models/maxvit.py:23-31](), [maxvit/models/maxvit.py:120-133](), [maxvit/models/maxvit.py:537-640](), [maxvit/test_maxvit.py:1-20]()

---

# Page: Contributing and Licensing

# Contributing and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page details the legal and procedural requirements for contributing to the MaxViT repository. It covers the Apache 2.0 license terms, the Google Contributor License Agreement (CLA), and the workflow for submitting code changes.

## Licensing Terms

The MaxViT codebase is released under the **Apache License, Version 2.0**. This is a permissive free software license that allows users to use the software for any purpose, distribute it, modify it, and distribute modified versions of the software under the terms of the license.

### Key Provisions of Apache 2.0

| Provision | Description |
| :--- | :--- |
| **Copyright Grant** | Contributors grant a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce and distribute the Work [LICENSE:54-59](). |
| **Patent Grant** | Contributors grant a patent license for any patent claims necessarily infringed by their Contribution(s) [LICENSE:60-68](). |
| **Redistribution** | You may redistribute the code in Source or Object form, provided you include a copy of the license and provide prominent notices in any modified files [LICENSE:75-82](). |
| **No Warranty** | The work is provided on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND [LICENSE:117-124](). |

Sources: [LICENSE:1-124]()

## Contributor License Agreement (CLA)

Before any contribution can be accepted into the `google-research/maxvit` repository, the contributor must have a signed Contributor License Agreement (CLA) on file with Google.

1.  **Purpose**: The CLA ensures that the contributor (or their employer) retains copyright while granting Google permission to use and redistribute the contributions [CONTRIBUTING.md:8-11]().
2.  **Submission**: Agreements are managed via the [Google Developers CLA portal](https://cla.developers.google.com/) [CONTRIBUTING.md:12-13]().
3.  **Persistence**: Generally, a CLA only needs to be submitted once per contributor, even if contributing to different Google-managed projects [CONTRIBUTING.md:15-17]().

Sources: [CONTRIBUTING.md:6-17]()

## Contribution Workflow

All changes to the codebase, whether from external contributors or project members, must follow a standardized review process.

### Code Review Process
The project utilizes **GitHub Pull Requests (PRs)** as the primary mechanism for code submission and review [CONTRIBUTING.md:21-22]().

### Community Guidelines
Contributors are expected to adhere to [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize a respectful and collaborative environment [CONTRIBUTING.md:28-30]().

### Contribution Data Flow

The following diagram illustrates the lifecycle of a contribution from the local environment to the official `google-research/maxvit` repository.

**Contribution Lifecycle**
```mermaid
graph TD
    subgraph "Contributor Space"
        A["Local Development"] -- "Write Code/Tests" --> B["Sign CLA"]
        B -- "https://cla.developers.google.com/" --> C["Commit Changes"]
    end

    subgraph "GitHub Space"
        C -- "git push" --> D["Pull Request (PR)"]
        D -- "Automated Checks" --> E{"Reviewer Feedback"}
        E -- "Requested Changes" --> C
        E -- "Approved" --> F["Merge to Main"]
    end

    subgraph "Legal & Compliance"
        G["Apache 2.0 License"]
        H["Google Open Source Guidelines"]
    end

    F -.-> G
    F -.-> H
```
Sources: [CONTRIBUTING.md:1-31](), [LICENSE:1-124]()

## Technical Entity Mapping

The following diagram maps the legal and procedural requirements to the specific entities within the repository structure.

**Legal and Procedural Entity Mapping**
```mermaid
classDiagram
    class "Repository Root" {
        +CONTRIBUTING.md
        +LICENSE
    }

    class "Legal Terms" {
        +Apache_2_0_License
        +Copyright_Grant
        +Patent_Grant
    }

    class "Submission Requirements" {
        +Google_CLA
        +GitHub_Pull_Request
        +Code_Review
    }

    class "Community Standards" {
        +Open_Source_Conduct
    }

    "Repository Root" *-- "Legal Terms" : defined in [LICENSE]()
    "Repository Root" *-- "Submission Requirements" : defined in [CONTRIBUTING.md]()
    "Repository Root" *-- "Community Standards" : referenced in [CONTRIBUTING.md]()
```
Sources: [CONTRIBUTING.md:1-31](), [LICENSE:1-124]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxvit/models/attention_utils.py](maxvit/models/attention_utils.py)
- [maxvit/models/common_ops.py](maxvit/models/common_ops.py)
- [maxvit/models/eval_ckpt.py](maxvit/models/eval_ckpt.py)
- [maxvit/models/hp/vision.py](maxvit/models/hp/vision.py)
- [maxvit/models/hp/vision_i1k.py](maxvit/models/hp/vision_i1k.py)
- [maxvit/models/hparam_configs.py](maxvit/models/hparam_configs.py)
- [maxvit/models/hparams_registry.py](maxvit/models/hparams_registry.py)
- [maxvit/models/maxvit.py](maxvit/models/maxvit.py)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific abbreviations used in the MaxViT implementation.

## Architectural Concepts

### Block Attention
A local attention mechanism where the input feature map is partitioned into non-overlapping windows of size `window_size x window_size`. Attention is computed only within these local windows, providing a complexity that is linear with respect to the total number of pixels.
*   **Implementation:** Handled by partitioning the input in the `Attention` layer [maxvit/models/maxvit.py:120-133]().

### Grid Attention
A global attention mechanism that uses a dilated grid to capture long-range dependencies. Instead of local windows, the input is partitioned into a sparse grid of size `grid_size x grid_size`. This allows pixels far apart to attend to each other, maintaining linear complexity.
*   **Implementation:** Managed within the `Attention` class, typically alternating with Block Attention in a `MaxViTBlock` [maxvit/models/maxvit.py:120-133]().

### MBConv
Mobile Inverted Bottleneck Convolution. A building block inherited from EfficientNet that uses depthwise convolutions and squeeze-and-excitation optimization. In MaxViT, it serves as the "CNN" component of the hybrid design.
*   **Implementation:** `MBConvBlock` [maxvit/models/maxvit.py:756-764]().

### Multi-Axis Attention (Max-SA)
The core innovation of MaxViT, consisting of sequential Block (local) and Grid (global) attention modules. This allows the model to have a global receptive field at every stage while remaining computationally efficient.
*   **Implementation:** Logic integrated into the `MaxViTBlock` which sequences `MBConv`, `Block Attention`, and `Grid Attention` [maxvit/models/maxvit.py:863-874]().

### Relative Positional Bias
A method of injecting spatial information into the Transformer by adding a learnable bias to the attention logits based on the relative distance between tokens, rather than absolute positions.
*   **Implementation:** `attn_utils.reindex_2d_einsum_lookup` [maxvit/models/attention_utils.py:79-130]() and the bias variable in `Attention.build` [maxvit/models/maxvit.py:228-245]().

---

## Code Entities and Components

### Config
A specialized dictionary subclass used throughout the repository to manage hyperparameters. It supports attribute-style access (e.g., `cfg.model.hidden_size`), deep merging, and YAML serialization.
*   **Definition:** `Config` in [maxvit/models/hparam_configs.py:38-40]().

### MaxViT
The top-level Keras Model class that assembles the four-stage hierarchical architecture. It processes the input through a stem and then through a series of stages defined by the configuration.
*   **Definition:** `MaxViT` in [maxvit/models/maxvit.py:1020-1035]().

### TrailDense
A custom dense layer implementation designed to project multiple trailing dimensions of a tensor using `tf.einsum`. This is heavily used in the Attention mechanism for Query, Key, and Value projections.
*   **Definition:** `TrailDense` in [maxvit/models/maxvit.py:49-58]().

### EvalCkptDriver
A driver class responsible for loading model checkpoints, setting up the inference graph, and executing evaluation on datasets like ImageNet.
*   **Definition:** `EvalCkptDriver` in [maxvit/models/eval_ckpt.py:90-110]().

---

## Data Flow and System Mapping

The following diagrams map the conceptual components of the MaxViT architecture to their specific implementations in the codebase.

### System Mapping: From Image to Logits
This diagram illustrates how a raw image is processed through the primary code entities.

```mermaid
graph TD
    subgraph "Preprocessing (utils.py)"
        A["Raw Image"] --> B["preprocess_image"]
        B --> C["distorted_bounding_box_crop"]
    end

    subgraph "Model Core (maxvit.py)"
        C --> D["MaxViT Class"]
        D --> E["Stem (Conv2D)"]
        E --> F["Stages (1-4)"]
        
        subgraph "MaxViTBlock Structure"
            F --> G["MBConvBlock"]
            G --> H["Attention (Block)"]
            H --> I["Attention (Grid)"]
        end
    end

    subgraph "Output"
        I --> J["Global Avg Pool"]
        J --> K["Classifier (Dense)"]
        K --> L["endpoints['logits']"]
    end
```
**Sources:** [maxvit/models/maxvit.py:1020-1150](), [maxvit/models/maxvit.py:863-950](), [maxvit/models/utils.py:165-190]()

### System Mapping: Attention Mechanism Data Flow
This diagram details how the `Attention` class transforms tensors into Multi-Axis representations.

```mermaid
graph LR
    subgraph "Input Tensors"
        In["Input (B, H, W, C)"]
    end

    subgraph "Projections (maxvit.py)"
        In --> Q["_q_proj (TrailDense)"]
        In --> K["_k_proj (TrailDense)"]
        In --> V["_v_proj (TrailDense)"]
    end

    subgraph "Positional Bias (attention_utils.py)"
        PB["rel_pos_bias"] --> LU["generate_lookup_tensor"]
        LU --> RE["reindex_2d_einsum_lookup"]
    end

    subgraph "Attention Logic"
        Q & K --> MatMul["tf.einsum (Query-Key)"]
        MatMul --> BiasAdd["Add Relative Bias"]
        BiasAdd --> Softmax["float32_softmax"]
        Softmax & V --> OutMatMul["tf.einsum (Attn-Value)"]
    end

    subgraph "Output Projection"
        OutMatMul --> O["_o_proj (TrailDense)"]
    end
```
**Sources:** [maxvit/models/maxvit.py:120-270](), [maxvit/models/attention_utils.py:39-130]()

---

## Technical Terms and Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Bfloat16** | Brain Floating Point (16-bit). Used for TPU training/inference to reduce memory. | [maxvit/models/eval_ckpt.py:63-70]() |
| **EMA** | Exponential Moving Average. Weights used during evaluation for better stability. | [maxvit/models/eval_ckpt.py:125-130]() |
| **Stochastic Depth** | A regularization technique that randomly drops layers during training (Survival Probability). | [maxvit/models/common_ops.py:65-82]() |
| **DropConnect** | The implementation of Stochastic Depth within the residual branch. | [maxvit/models/common_ops.py:85-89]() |
| **Einsum** | Einstein Summation notation. Used for complex tensor contractions in attention. | [maxvit/models/maxvit.py:90-111]() |
| **Survival Prob** | The probability that a layer is NOT dropped during stochastic depth. | [maxvit/models/hp/vision_i1k.py:63-84]() |
| **Stem** | The initial convolutional layers that downsample the image before the stages. | [maxvit/models/maxvit.py:1050-1065]() |
| **Endpoints** | A dictionary returned by the model containing intermediate activations and logits. | [maxvit/models/maxvit.py:1145-1155]() |

**Sources:** [maxvit/models/maxvit.py:49-1155](), [maxvit/models/common_ops.py:65-90](), [maxvit/models/eval_ckpt.py:60-140](), [maxvit/models/hp/vision_i1k.py:15-140]()