<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 11 Training & RLHF · fetched 2026-11-12 -->

# Training & RLHF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf

</details>



## Purpose and Scope

This document describes the training methodology for LongCat-Video, specifically the **Multi-reward Group Relative Policy Optimization (GRPO)** approach used to align the model with human preferences. This page covers the training strategy, reward signals, and architectural considerations for RLHF and video-continuation pre-training.

LongCat-Video is a 13.6B parameter unified model. Its training process is designed to support Text-to-Video (T2V), Image-to-Video (I2V), and Video-Continuation (VC) within a single framework [README.md:31-35]().

**Sources**: [README.md:31-35]()

---

## Training Overview

LongCat-Video is trained using a **multi-reward Reinforcement Learning from Human Feedback (RLHF)** approach, specifically implementing **Group Relative Policy Optimization (GRPO)** [README.md:38-40](). This methodology enables the model to optimize for multiple quality dimensions simultaneously, producing videos that align with human preferences across text-alignment, visual quality, and motion quality.

### Key Training Characteristics

| Aspect | Details |
|--------|---------|
| **Training Method** | Multi-reward GRPO (Group Relative Policy Optimization) [README.md:38-40]() |
| **Model Type** | RLHF-aligned Diffusion Transformer |
| **Architecture** | Dense 13.6B parameters [README.md:31-32]() |
| **Native Capabilities** | Pretrained on Video-Continuation for long video generation [README.md:35-36]() |
| **Strategy** | Coarse-to-fine generation along temporal and spatial axes [README.md:37-38]() |

The model demonstrates performance comparable to commercial solutions like Veo3 and PixVerse-V5 while using a dense architecture rather than Mixture-of-Experts (MoE) [README.md:142-164]().

**Sources**: [README.md:31-40](), [README.md:142-164]()

---

## Multi-reward GRPO Architecture

The GRPO framework optimizes the policy model (the DiT) by sampling multiple outputs for each prompt and calculating relative advantages.

```mermaid
graph TB
    subgraph "Training Pipeline"
        DIT["LongCatVideoTransformer3DModel<br/>(longcat_video_dit.py)"]
        
        subgraph "Generation Phase"
            PROMPT["Text Prompts"]
            POLICY["Policy Model<br/>(Current Checkpoint)"]
            VIDEOS["Generated Video Latents"]
        end
        
        subgraph "Reward Computation"
            REW1["Text-Alignment RM"]
            REW2["Visual Quality RM"]
            REW3["Motion Quality RM"]
            REW4["Overall Quality RM"]
            COMBINE["Multi-Reward Aggregator"]
        end
        
        subgraph "GRPO Optimization"
            GROUP["Group Sampling<br/>(K samples per prompt)"]
            RELATIVE["Relative Advantage Estimation"]
            UPDATE["Policy Gradient Update"]
        end
    end
    
    PROMPT --> POLICY
    POLICY --> DIT
    DIT --> VIDEOS
    
    VIDEOS --> REW1
    VIDEOS --> REW2
    VIDEOS --> REW3
    VIDEOS --> REW4
    
    REW1 --> COMBINE
    REW2 --> COMBINE
    REW3 --> COMBINE
    REW4 --> COMBINE
    
    COMBINE --> GROUP
    GROUP --> RELATIVE
    RELATIVE --> UPDATE
    UPDATE --> DIT
    
    style DIT fill:#ffffff,stroke:#000,stroke-width:2px
```

### Reward Signal Design

Based on the Mean Opinion Score (MOS) evaluation metrics, the training process optimizes for primary quality dimensions [README.md:142-164]():

| Reward Type | Evaluation Criteria |
|-------------|---------------------|
| **Text-Alignment** | Semantic consistency between prompt and video content |
| **Visual Quality** | Clarity, resolution, artifacts, and aesthetic appeal |
| **Motion Quality** | Temporal coherence, smoothness, and natural dynamics |
| **Image-Alignment** | Consistency between input image and video (for I2V) |

**Sources**: [README.md:38-40](), [README.md:142-164]()

---

## Video-Continuation Pre-training

A distinguishing feature of LongCat-Video is its native pre-training on **Video-Continuation (VC)** tasks [README.md:35-36](). This enables the model to produce minutes-long videos without color drifting or quality degradation.

### Unified Task Mapping

The training data is formatted to allow the model to learn different tasks within the same latent space:

```mermaid
graph LR
    subgraph "Task Formatting in Training"
        T2V_TASK["Text-to-Video<br/>(Full Latent Denoising)"]
        I2V_TASK["Image-to-Video<br/>(Condition on 1st Frame)"]
        VC_TASK["Video Continuation<br/>(Condition on N Frames)"]
    end

    subgraph "Model Input Space"
        LATENT["Latent Tensor<br/>(AutoencoderKLWan)"]
        TEXT["Text Embedding<br/>(UMT5EncoderModel)"]
    end

    T2V_TASK --> LATENT
    I2V_TASK --> LATENT
    VC_TASK --> LATENT
    
    LATENT --> DIT["LongCatVideoTransformer3DModel"]
    TEXT --> DIT
```

1.  **VC Native Training**: During pre-training, the model is frequently tasked with predicting subsequent frames given a sequence of "conditioning" frames.
2.  **KV Caching**: The architecture supports efficient continuation during inference via `forward_with_kv_cache` in the `LongCatVideoTransformer3DModel` [longcat_video_dit.py:321-325](), which reuses the keys and values of the conditioning frames.

**Sources**: [README.md:31-36](), [longcat_video_dit.py:321-325]()

---

## Avatar Training (v1.5)

The **LongCat-Video-Avatar-1.5** extension introduces specialized training for audio-driven animation [README.md:49-51]().

### Key Avatar Training Enhancements
*   **Whisper-Large-v3**: Replaced Wav2Vec2 with Whisper for more accurate lip synchronization [README.md:49-50]().
*   **Step Distillation**: The model was accelerated to 8-step inference via distillation techniques [README.md:50-51]().
*   **Physical Rationality**: Training data includes complex real-world conditions to ensure temporal stability and physical realism [README.md:49-50]().

**Sources**: [README.md:49-51]()

---

## Training Strategy for Unified Architecture

LongCat-Video employs a **coarse-to-fine generation strategy** along both the temporal and spatial axes [README.md:37-38](). This is reflected in the multi-stage generation pipeline:

1.  **Base Generation**: Generates the initial video at 480p resolution.
2.  **Step Distillation**: Reduces inference steps (e.g., to 16 steps for base, 8 steps for Avatar v1.5) [README.md:50-51]().
3.  **Super-Resolution Refinement**: Upscales to 720p using Block Sparse Attention for efficiency [README.md:37-38]().

### Model Checkpoints

The results of this training are distributed as specialized weights:

| Component | parameters | Source File |
|-----------|------------|-------------|
| DiT Transformer | 13.6B | `longcat_video_dit.py` |
| VAE | ~300M | `vae/` (AutoencoderKLWan) |
| Text Encoder | ~5B | `text_encoder/` (UMT5) |

**Sources**: [README.md:37-51](), [longcat_video_dit.py:1-50]()

---

## Training Code Availability

**Note**: The open-source repository `LongCat-Video` provides the **inference code** and **pre-trained weights**. The internal training scripts, reward model training pipelines, and the raw human preference datasets used for GRPO are not part of the public release.

Developers can use the provided `LongCatVideoTransformer3DModel` class as a base for their own fine-tuning or RLHF pipelines.

**Sources**: [README.md:1-200]()

---

