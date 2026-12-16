<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxvit · page 2 Core Architecture · fetched 2026-11-24 -->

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

