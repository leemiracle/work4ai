<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AWorld-RL · page 5 V2P: Visual GUI Grounding (Valley-to-Peak) · fetched 2026-11-22 -->

# V2P: Visual GUI Grounding (Valley-to-Peak)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [V2P/README.md](V2P/README.md)
- [V2P/assets/aworld_logo.png](V2P/assets/aworld_logo.png)
- [V2P/assets/heading_banner.png](V2P/assets/heading_banner.png)
- [V2P/assets/results.png](V2P/assets/results.png)

</details>



V2P (Valley-to-Peak) is a specialized subsystem within the AWorld-RL repository designed for precise, coordinate-free GUI element localization. Unlike traditional methods that rely on bounding box regression, V2P treats grounding as a heatmap prediction task, utilizing a "Valley-to-Peak" strategy to suppress background noise and highlight central element peaks.

## Overview

The V2P subsystem addresses the challenges of spatial uncertainty and visual-semantic hierarchies in GUI tasks. It achieves state-of-the-art performance on benchmarks like ScreenSpot-v2 (92.4% accuracy) and ScreenSpot-Pro (52.5% accuracy) by introducing two core innovations:
1.  **Suppression Attention Mechanism**: Minimizes distractions from non-target background regions.
2.  **Fitts’ Law-inspired Gaussian Heatmap Labels**: Distinguishes between element centers and edges to provide a human-like "peak" for grounding.

The system is built upon the `Qwen2VL` backbone and extends it with a custom pointer head architecture for high-resolution visual grounding.

### V2P System Architecture
The following diagram illustrates the relationship between the natural language grounding request, the visual processing components, and the final coordinate output.

**Grounding Logic Flow**
```mermaid
graph TD
    UserQuery["User Query (e.g., 'Click the search icon')"] --> QwenVL["Qwen2VL Model (modeling_qwen25vl.py)"]
    Screenshot["GUI Screenshot"] --> QwenVL
    QwenVL --> PointerTokens["Pointer Tokens (pointer_start, pointer_pad, pointer_end)"]
    PointerTokens --> PointerHead["VisionHead_MultiPatch (modeling.py)"]
    PointerHead --> AttnMap["Suppression Attention Map"]
    AttnMap --> RegionDetection["BFS Connected Region Detection (inference.py)"]
    RegionDetection --> GaussianFit["Gaussian Fitting / Centroid Refinement"]
    GaussianFit --> FinalCoords["Screen Coordinates (X, Y)"]

    subgraph "Code Entity Space"
        QwenVL
        PointerHead
        RegionDetection
    end
```
Sources: [V2P/README.md:17-22](), [V2P/modeling.py:10-45](), [V2P/inference.py:280-350]()

---

## Sub-System Components

### [V2P Model Architecture](#5.1)
The V2P model utilizes `Qwen2-VL` as its backbone. It introduces a specialized `VisionHead_MultiPatch` that processes hidden states specifically at `pointer_pad` tokens to generate attention heatmaps. The architecture also supports a `Grad-GAIN` variant for enhanced interpretability and training stability.
*   **Key Classes**: `VisionHead_MultiPatch`, `Qwen2VLForConditionalGeneration`.
*   **Key Tokens**: `<pointer_start>`, `<pointer_pad>`, `<pointer_end>`.

For details, see [V2P Model Architecture](#5.1).

### [V2P Training Pipeline](#5.2)
The training process is divided into a two-phase curriculum: a **Warmup stage** followed by the **Main Training stage**. It utilizes a custom `Trainer` class and DeepSpeed ZeRO-3 for efficient large-scale training on GUI-Actor and GTA1 datasets.
*   **Scripts**: `scripts/warmup.sh`, `scripts/train.sh`.
*   **Logic**: `V2PTrainer` in `trainer.py`.

For details, see [V2P Training Pipeline](#5.2).

### [V2P Inference Engine and Grounding Pipeline](#5.3)
The inference engine transforms the model's internal attention mechanisms into actionable screen coordinates. It employs a `ForceFollowTokensLogitsProcessor` to ensure the model generates the correct pointer token sequence, followed by post-processing steps including Breadth-First Search (BFS) for region detection and Gaussian fitting for centroid refinement.
*   **Process**: Hidden State Extraction → Attention Computation → BFS → Gaussian Refinement.

For details, see [V2P Inference Engine and Grounding Pipeline](#5.3).

### [V2P Evaluation: ScreenSpot Benchmarks](#5.4)
V2P is evaluated using rigorous GUI grounding benchmarks, specifically ScreenSpot-v2, ScreenSpot-Pro, and OSWorld-G. These evaluations measure the model's ability to ground elements across various operating systems (macOS, Windows, Android) and web environments.
*   **Accuracy**: 92.4% (v2), 52.5% (Pro).

For details, see [V2P Evaluation: ScreenSpot Benchmarks](#5.4).

---

## Data and Performance Summary

V2P relies on a combination of open-source GUI datasets and custom-cleaned data to achieve high precision.

| Metric | ScreenSpot-v2 | ScreenSpot-Pro |
| :--- | :--- | :--- |
| **Accuracy** | 92.4% | 52.5% |
| **Backbone** | Qwen2-VL-7B | Qwen2-VL-7B |
| **Training Data** | GUI-Actor / GTA1 | GUI-Actor / GTA1 |

Sources: [V2P/README.md:19-22](), [V2P/README.md:35-40]()

## Code Entity Map
The following diagram maps the training and inference entry points to their respective code files.

**V2P Execution Entrypoints**
```mermaid
graph LR
    subgraph "Training Entrypoints"
        WS["warmup.sh"] --> TPY["train.py"]
        TS["train.sh"] --> TPY
        GG["train_grad_gain.py"]
    end

    subgraph "Core Logic"
        TPY --> TR["trainer.py:V2PTrainer"]
        TR --> DS["dataset.py:V2PDataset"]
    end

    subgraph "Inference Entrypoints"
        EV["eval_scripts_for_v2.sh"] --> INF["inference.py"]
        INF --> MH["modeling.py:VisionHead_MultiPatch"]
    end
```
Sources: [V2P/README.md:61-80](), [V2P/trainer.py:32-50](), [V2P/dataset.py:20-40]()

---

