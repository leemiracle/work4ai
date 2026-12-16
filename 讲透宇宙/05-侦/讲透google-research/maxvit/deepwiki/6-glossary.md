<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxvit · page 6 Glossary · fetched 2026-11-24 -->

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