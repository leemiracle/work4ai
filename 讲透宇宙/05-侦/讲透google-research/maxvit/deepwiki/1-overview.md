<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxvit · page 1 Overview · fetched 2026-11-24 -->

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

