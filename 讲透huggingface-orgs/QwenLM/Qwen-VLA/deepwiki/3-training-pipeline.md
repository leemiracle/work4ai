<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VLA · page 3 Training Pipeline · fetched 2026-11-18 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The training of Qwen-VLA follows a **Progressive Training Recipe** designed to bridge the gap between discrete vision-language tokens and continuous action trajectories. This four-stage approach transitions the model from a general-purpose vision-language observer to a high-precision embodied actor capable of controlling multiple robot platforms through a unified action-and-trajectory space [README.md:53-54]().

By progressively introducing complexity—starting with massive robotic datasets and culminating in task-specific optimization—the pipeline ensures that the model develops robust Out-of-Distribution (OOD) generalization while maintaining high success rates in complex manipulation and navigation tasks [README.md:41-43]().

### Training Flow Overview

The following diagram illustrates how data flows through the progressive stages, transforming the base **Qwen3.5-4B** and **1.15B DiT** components into the final **Qwen-VLA-Instruct** generalist.

**Training Progression and Entity Mapping**
```mermaid
graph TD
    subgraph "Stage 1 & 2: Pretraining"
        A["Large-Scale Action Pretraining"] --> B["Multimodal Continued Pretraining"]
    end

    subgraph "Stage 3 & 4: Fine-Tuning"
        B --> C["Supervised Fine-Tuning (SFT)"]
        C --> D["Reinforcement Learning (RL)"]
    end

    subgraph "Code Entity Space"
        E["Qwen3.5-4B (VLM Backbone)"]
        F["1.15B DiT (Action Decoder)"]
        G["Unified Action Space"]
    end

    A -.->|Initializes| G
    B -.->|Aligns| E
    C -.->|Specializes| F
    D -.->|Optimizes| F

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [README.md:41-43](), [README.md:53-54]()

---

### [Stage 1 & 2 — Large-Scale Pretraining](#3.1)

The first two stages focus on foundational knowledge acquisition. **Stage 1 (Large-Scale Action Pretraining)** utilizes massive, heterogeneous robotic datasets to teach the model basic physical dynamics and action-trajectory mappings. This is followed by **Stage 2 (Multimodal Continued Pretraining)**, which integrates vision, language, and action data to ensure the **Qwen3.5-4B** backbone can effectively condition the **1.15B DiT** action decoder based on textual instructions and visual observations [README.md:41-43]().

This pretraining phase is the primary driver of the model's ability to handle unseen environments and embodiments. For example, the "w/ pretrain" version of the model achieves an average OOD success rate of 76.9% on the ALOHA platform, compared to only 36.2% for the version trained without these stages [README.md:92-99]().

For details on the datasets and alignment strategies used in these stages, see [Stage 1 & 2 — Large-Scale Pretraining](#3.1).

**Sources:** [README.md:53-55](), [README.md:89-99]()

---

### [Stage 3 & 4 — Fine-Tuning and Reinforcement Learning](#3.2)

After pretraining, the model undergoes refinement to achieve high-precision performance. **Stage 3 (Supervised Fine-Tuning)** involves training on high-quality, task-specific demonstrations across various platforms like ALOHA, WidowX, and GR1 [README.md:53-54](). This stage utilizes **Embodiment-Aware Prompt Conditioning**, allowing the model to distinguish between different robot configurations using only text prompts [README.md:51-52]().

The final stage, **Stage 4 (Reinforcement Learning)**, optimizes the model for task success and robustness. This stage addresses the "compounding error" problem often found in imitation learning, leading to the **Qwen-VLA-Instruct** variant which significantly outperforms the base model in complex benchmarks like RoboTwin-Hard and navigation tasks [README.md:63-66]().

For details on the SFT data mixture and RL optimization techniques, see [Stage 3 & 4 — Fine-Tuning and Reinforcement Learning](#3.2).

**Sources:** [README.md:45-54](), [README.md:63-66]()

---

### Comparison of Training Impact

The efficacy of the progressive pipeline is most evident when comparing the **Qwen-VLA-Base** (pretrained) and **Qwen-VLA-Instruct** (fine-tuned/RL) versions across different modalities.

| Stage Maturity | LIBERO (Manip.) | R2R SR (Nav.) | ALOHA OOD Avg |
| :--- | :---: | :---: | :---: |
| **Base (Pretrained)** | 90.8 | 53.8 | 36.2* |
| **Instruct (SFT + RL)** | **97.9** | **57.5** | **76.9** |

*\*Note: ALOHA OOD results compare the impact of pretraining on the final fine-tuned model.*

**Sources:** [README.md:63-66](), [README.md:92-99]()

---

