<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- assets/LongCat-Video-Avatar-Tech-Report.pdf

</details>



## Purpose and Scope

This page provides a high-level introduction to the LongCat-Video system, a 13.6B parameter unified video generation framework. It covers the system's core capabilities (Text-to-Video, Image-to-Video, Video Continuation), architectural design principles, and the LongCat-Video-Avatar extension for audio-driven character animation.

For installation instructions and running your first inference, see [Getting Started](#2). For detailed architectural documentation, see [Core Architecture](#3). For information about specific generation modes, see [Generation Modes](#4). For the Avatar extension details, see [LongCat-Video-Avatar](#5).

---

## What is LongCat-Video?

LongCat-Video is a foundational video generation model that unifies multiple video synthesis tasks within a single 13.6B parameter framework [README.md:31-32](). The system employs a **dense transformer architecture** (not Mixture-of-Experts) with all 13.6B parameters activated during inference, distinguishing it from comparable systems like Wan 2.1 which uses 14B activated parameters from a 28B total [README.md:204-211]().

The model is built on a **latent diffusion framework** that operates in compressed space via a Variational Autoencoder (VAE), enabling efficient high-resolution video generation. The core computational engine is a 3D Diffusion Transformer (DiT) that processes spatial-temporal features through self-attention and cross-attention mechanisms.

**Sources:** [README.md:30-36](), [README.md:204-211]()

---

## System Capabilities

LongCat-Video provides five primary video generation modes through a unified architecture [README.md:35]():

| Generation Mode | Input | Output | Key Use Case |
|----------------|-------|--------|--------------|
| **Text-to-Video (T2V)** | Text prompt | 480p/720p video, 93 frames @ 30fps | Creating videos from natural language descriptions |
| **Image-to-Video (I2V)** | Image + text prompt | 480p/720p video, 93 frames @ 30fps | Animating static images with motion |
| **Video Continuation (VC)** | Video + text prompt | Extended video with 13-frame overlap | Seamlessly extending existing video content |
| **Long Video Generation** | Text prompt(s) | Multi-minute videos | Producing extended narratives without quality degradation |
| **Interactive Generation** | Sequential text prompts | Multi-segment video | Dynamic content creation with evolving prompts |

### Text-to-Video (T2V)

The `generate_t2v` method in `LongCatVideoPipeline` synthesizes video content directly from natural language descriptions. The system generates 93 frames at 480p resolution initially, which can be refined to 720p through the super-resolution pipeline [README.md:105-125]().

### Image-to-Video (I2V)

The `generate_i2v` method conditions video generation on an initial image frame, animating the static content according to a text prompt. The input image is encoded into latent space and used as a conditioning signal throughout the diffusion process [README.md:127-135]().

### Video Continuation (VC)

The `generate_vc` method extends existing video content by using conditioning frames from the input video. The system is natively pretrained on video continuation tasks, enabling it to produce minutes-long videos without color drifting [README.md:36](). Video segments typically overlap by 13 frames to ensure temporal consistency [README.md:137-144]().

### Long Video Generation

Long video generation chains multiple video continuation calls to produce minutes-long content. The system's native pretraining on continuation tasks prevents quality degradation over time [README.md:36]().

### Interactive Generation

Interactive generation accepts sequential text prompts to create evolving video narratives. Each segment is generated using the previous segment as conditioning, allowing for dynamic storytelling [README.md:146-153]().

**Sources:** [README.md:30-35](), [README.md:105-153]()

---

## LongCat-Video-Avatar Extension

LongCat-Video-Avatar extends the base system with specialized capabilities for **audio-driven character animation** [README.md:49-50]().

### Key Avatar Features

- **Audio-Text-to-Video (AT2V):** Generate character animations from audio and text prompts.
- **Audio-Image-to-Video (AI2V):** Animate a reference image with audio-driven lip sync.
- **Single-stream audio:** Standard single-character animation.
- **Multi-stream audio:** Support for multi-character scenarios using `audio_type='para'` (merge) or `audio_type='add'` (concatenation) [README.md:175-185]().
- **Avatar 1.5 Upgrades:** Replaces Wav2Vec2 with Whisper-Large for more accurate lip synchronization and accelerates inference to 8 steps via step distillation [README.md:49]().

### Avatar-Specific Parameters

The Avatar system introduces specialized control parameters:

- **Audio CFG (3-5 optimal):** Controls lip synchronization strength [README.md:166-168]().
- **Reference image index (0-24 default):** Affects temporal consistency and reduces repetitive actions [README.md:166-168]().

**Sources:** [README.md:49-50](), [README.md:156-185]()

---

## System Architecture Overview

### Layered Architecture

The LongCat-Video system follows a layered architecture with clear separation between user interfaces, pipeline orchestration, model components, and optimization systems.

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        T2V_DEMO["run_demo_text_to_video.py"]
        I2V_DEMO["run_demo_image_to_video.py"]
        VC_DEMO["run_demo_video_continuation.py"]
        LONG_DEMO["run_demo_long_video.py"]
        INTER_DEMO["run_demo_interactive_video.py"]
        STREAMLIT["run_streamlit.py"]
    end
    
    subgraph PIPELINE["Pipeline Layer"]
        PIPE["LongCatVideoPipeline"]
        PIPE_T2V["generate_t2v()"]
        PIPE_I2V["generate_i2v()"]
        PIPE_VC["generate_vc()"]
        PIPE_REF["generate_refine()"]
        PIPE --> PIPE_T2V
        PIPE --> PIPE_I2V
        PIPE --> PIPE_VC
        PIPE --> PIPE_REF
    end
    
    subgraph MODELS["Model Components"]
        TOK["AutoTokenizer"]
        TE["UMT5EncoderModel"]
        VAE["AutoencoderKLWan"]
        SCHED["FlowMatchEulerDiscreteScheduler"]
        DIT["LongCatVideoTransformer3DModel<br/>13.6B parameters"]
    end
    
    subgraph OPT["Optimization Systems"]
        ATTN["Attention<br/>FlashAttention-2/3"]
        CP["Context Parallelism<br/>split_cp_2d / gather_cp_2d"]
        LORA["LoRA Adapters<br/>cfg_step_lora / refinement_lora"]
    end
    
    T2V_DEMO --> PIPE
    I2V_DEMO --> PIPE
    VC_DEMO --> PIPE
    LONG_DEMO --> PIPE
    INTER_DEMO --> PIPE
    STREAMLIT --> PIPE
    
    PIPE --> TOK
    PIPE --> TE
    PIPE --> VAE
    PIPE --> SCHED
    PIPE --> DIT
    
    DIT --> ATTN
    DIT --> CP
    DIT --> LORA
```

**Diagram: LongCat-Video System Layers**

The architecture consists of four distinct layers:

1. **User Interface Layer:** Entry points providing task-specific interfaces (e.g., `run_demo_text_to_video.py`, `run_streamlit.py`) [README.md:105-192]().
2. **Pipeline Layer:** The `LongCatVideoPipeline` class serves as the central orchestrator [README.md:105-153]().
3. **Model Components:** Core components including `UMT5EncoderModel` (text encoder), `AutoencoderKLWan` (VAE), and `LongCatVideoTransformer3DModel` (3D DiT) [README.md:92-100]().
4. **Optimization Systems:** Performance enhancement systems integrated into the DiT, such as `Attention` module backends and context parallelism [README.md:92]().

**Sources:** [README.md:92-192]()

---

### Core Components

The following table summarizes the five essential components:

| Component | Class Name | Purpose |
|-----------|------------|---------|
| **Tokenizer** | `AutoTokenizer` | Converts text prompts to token IDs |
| **Text Encoder** | `UMT5EncoderModel` | Encodes tokens into embeddings for cross-attention |
| **VAE** | `AutoencoderKLWan` | Encodes/decodes between pixel and latent space |
| **Scheduler** | `FlowMatchEulerDiscreteScheduler` | Manages diffusion timesteps and noise schedules |
| **DiT** | `LongCatVideoTransformer3DModel` | Core 13.6B parameter 3D transformer |

The **LongCatVideoTransformer3DModel** is the computational core. It processes latent tensors and consists of stacked transformer layers utilizing self-attention, cross-attention, and feed-forward networks.

**Sources:** [README.md:92-100]()

---

### Multi-Stage Generation Strategy

LongCat-Video employs a **coarse-to-fine generation strategy** across temporal and spatial axes [README.md:37]():

```mermaid
graph LR
    subgraph STAGE1["Stage 1: Base Generation"]
        S1_INPUT["Text/Image Input"]
        S1_GEN["Base Model<br/>No LoRA adapters"]
        S1_OUTPUT["480p Base Video"]
        S1_INPUT --> S1_GEN
        S1_GEN --> S1_OUTPUT
    end
    
    subgraph STAGE2["Stage 2: Distillation"]
        S2_LORA["Load cfg_step_lora"]
        S2_GEN["Enable LoRA"]
        S2_OUTPUT["Fast Inference<br/>16 steps"]
        S2_LORA --> S2_GEN
        S2_GEN --> S2_OUTPUT
    end
    
    subgraph STAGE3["Stage 3: Refinement"]
        S3_LORA["Load refinement_lora"]
        S3_BSA["Enable BSA"]
        S3_GEN["720p Upscaling"]
        S3_OUTPUT["720p High-Res Video"]
        S3_LORA --> S3_BSA
        S3_BSA --> S3_GEN
        S3_GEN --> S3_OUTPUT
    end
    
    S1_OUTPUT --> S2_LORA
    S2_OUTPUT --> S3_LORA
```

**Diagram: Three-Stage Progressive Refinement Pipeline**

The stages operate as follows:
- **Stage 1:** Generates initial 480p content using the full base model.
- **Stage 2 (Distillation):** Loads `cfg_step_lora` to reduce inference steps (e.g., from 50 to 16) [README.md:49]().
- **Stage 3 (Refinement):** Loads `refinement_lora` and uses Block Sparse Attention (BSA) to upscale to 720p [README.md:37]().

**Sources:** [README.md:35-37](), [README.md:49]()

---

## Model Specifications

### Architecture Characteristics

| Specification | Value |
|--------------|-------|
| **Total Parameters** | 13.6B |
| **Architecture Type** | Dense Transformer [README.md:204-211]() |
| **Model Class** | `LongCatVideoTransformer3DModel` |
| **Attention Backend** | FlashAttention-2/3, xformers [README.md:92]() |

### Output Specifications

| Output Type | Resolution | Frame Rate |
|------------|-----------|-----------|
| **Base Generation** | 480p | 15fps |
| **Refined Output** | 720p | 30fps [README.md:37]() |

### Comparison with Similar Systems

| System | Architecture | Activated Params | T2V MOS |
|--------|-------------|------------------|---------|
| **LongCat-Video** | Dense | 13.6B | 3.38 |
| **Wan 2.1-T2V-A14B** | MoE | 14B | 3.35 |

LongCat-Video achieves performance comparable to leading open-source and commercial solutions [README.md:38]().

**Sources:** [README.md:196-226](), [README.md:37-38]()

---

## Performance Characteristics

### Inference Efficiency

LongCat-Video achieves efficiency through:
1. **FlashAttention:** Enabled by default in the model config [README.md:92]().
2. **Block Sparse Attention (BSA):** Enhances efficiency at high resolutions [README.md:37]().
3. **Context Parallelism:** Distributes processing across multiple GPUs [README.md:105-115]().
4. **Step Distillation:** Reduces inference steps for faster generation [README.md:49]().

### Memory Management

The system implements memory management via:
- **Explicit GC:** `torch_gc()` function calls.
- **Context Parallelism:** Splits spatial dimensions to reduce per-GPU VRAM usage [README.md:115]().

**Sources:** [README.md:37](), [README.md:92](), [README.md:105-115]()

---

## Repository Structure

The codebase is organized into task-specific entry points:

| Script | Purpose |
|--------|---------|
| `run_demo_text_to_video.py` | T2V generation [README.md:105]() |
| `run_demo_image_to_video.py` | I2V animation [README.md:127]() |
| `run_demo_video_continuation.py` | Video extension [README.md:137]() |
| `run_demo_long_video.py` | Minutes-long video generation [README.md:141]() |
| `run_demo_avatar_single_audio_to_video.py` | Avatar animation [README.md:156]() |

**Sources:** [README.md:105-156]()

---

## Model Weights and Checkpoints

Weights are hosted on HuggingFace:

| Model | HuggingFace Repository |
|-------|---------|
| **LongCat-Video** | `meituan-longcat/LongCat-Video` [README.md:98]() |
| **LongCat-Video-Avatar** | `meituan-longcat/LongCat-Video-Avatar` [README.md:99]() |
| **LongCat-Video-Avatar-1.5** | `meituan-longcat/LongCat-Video-Avatar-1.5` [README.md:100]() |

**Sources:** [README.md:98-100]()

---

