# Page: MiniMax-H3 Overview

# MiniMax-H3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/full-arch.png](assets/full-arch.png)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [assets/overview.png](assets/overview.png)

</details>



MiniMax-H3 is a general-purpose, **omni-modal generative system** designed for unified understanding and generation across text, images, video, and audio. It utilizes a single-stream 33B-parameter DiT (Diffusion Transformer) architecture to process multimodal contexts and generate high-fidelity video with native stereo audio.

## Key Capabilities

The system is optimized for complex multimodal instruction following, supporting resolutions up to 2K and durations up to 15 seconds.

| Category | Specification |
| :--- | :--- |
| **Output Duration** | 4–15 seconds [README.md:73-73]() |
| **Resolution** | 768p (Base) to 2K (Regenerate) [README.md:75-75]() |
| **Frame Rate** | 24 FPS [README.md:76-76]() |
| **Audio** | 32 kHz Stereo [README.md:77-77]() |
| **Languages** | 11 stable languages including Arabic, Chinese, English, French, German, Italian, Japanese, Korean, Portuguese, Russian, and Spanish [README.md:78-78]() |

**Sources:** [README.md:66-79]()

---

## Three-Stage Generation Pipeline

The MiniMax-H3 workflow follows a three-stage process to ensure high-quality, instruction-aligned outputs.

1.  **H3-Context-IR (Instruction Refinement):** Deeply understands and refines complex multimodal instructions into a "Context Intermediate Representation" [README.md:90-90]().
2.  **H3-Base:** Generates the initial audio and video at 768p resolution based on the refined context [README.md:91-91]().
3.  **H3-Regenerate-2K:** Upscales the 768p result to 2K resolution by feeding the base output and original context back into the model [README.md:92-92]().

For details, see [Generation Pipeline: Three Stages](#1.2).

### System Component Mapping
The following diagram bridges the high-level pipeline stages to the specific code entities and API routes used in the repository.

**Diagram: Pipeline to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Instruction"]
    end

    subgraph "CodeEntitySpace_API_Logic"
        IR["/v2/h3_context_ir"]
        Base["H3-Base (SGLang /v1/videos)"]
        Regen["/v2/video_regeneration"]
    end

    subgraph "ModelComponents"
        Transformer["MiniMaxH3DiTModel"]
        VVAE["MiniMaxH3VideoVAE"]
        AVAE["MiniMaxH3AudioVAE"]
    end

    UserPrompt --> IR
    IR -->|Context-IR| Base
    Base -->|768p_Latents| Regen
    Regen -->|2K_Output| FinalVideo["Final 2K Video"]

    Base -.-> Transformer
    Base -.-> VVAE
    Base -.-> AVAE
```
**Sources:** [README.md:89-92](), [README.md:116-123]()

---

## Model Variants and Partitions

The codebase is organized into two primary checkpoint partitions, each specialized for different input modalities and tasks.

*   **FL2VA (First-and-Last-Frame):** Handles Text-to-Video (T2VA) and Image-to-Video tasks with zero, one, or two reference images [README.md:84-84]().
*   **Ref2VA (Omni-Reference):** Supports complex mixed inputs, including up to 9 images, 3 video clips, and 3 audio clips (maximum 12 files total) [README.md:85-85]().

### Repository Organization
The following diagram illustrates how the system's capabilities are partitioned within the file structure.

**Diagram: Repository Structure and Partitions**
```mermaid
graph LR
    Root["MiniMax-H3/"] --> Skills["skills/ (h3-prompt-writing)"]
    Root --> Checkpoints["Checkpoints/"]
    
    Checkpoints --> FL2VA["FL2VA Partition"]
    Checkpoints --> Ref2VA["Ref2VA Partition"]

    subgraph "FL2VA_Entities"
        FL2VA --> M_FL["model_index.json (partition=fl2va)"]
        FL2VA --> T_FL["transformer/ (MiniMaxH3DiTModel)"]
    end

    subgraph "Ref2VA_Entities"
        Ref2VA --> M_Ref["model_index.json (partition=ref2va)"]
        Ref2VA --> T_Ref["transformer/ (MiniMaxH3DiTModel)"]
    end
```
**Sources:** [README.md:80-86](), [README.md:27-37]()

---

## Child Pages

For detailed technical documentation, refer to the following sub-pages:

*   **[System Architecture](#1.1):** Details on the 33B single-stream DiT, AdaLN modulation, and MM-RoPE positional embeddings [README.md:116-124]().
*   **[Generation Pipeline: Three Stages](#1.2):** Deep dive into the IR refinement, 768p generation, and 2K upscaling workflow [README.md:89-92]().
*   **[Generation Modes](#1.3):** Reference for T2VA, I2VA, FL2VA, L2VA, and Ref2VA task types and input requirements [README.md:82-85]().

**Sources:** [README.md:66-130](), [Wiki Table of Contents]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



The MiniMax-H3 architecture is a general-purpose, omni-modal generative system designed for unified understanding and generation of multimodal contexts (text, images, video, and audio) [README.md:66-68](). The core of the system is the **H3-Omni-Transformer**, a 33B-parameter single-stream Diffusion Transformer (DiT) [README.md:118-124]().

## H3-Omni-Transformer (DiT)

The `MiniMaxH3DiTModel` is a high-capacity transformer designed to process unified multimodal sequences [README.md:118-120](). It operates as a single-stream model where different modalities are projected into a shared latent space and processed through a unified sequence of transformer layers.

### Architecture Specifications
The model utilizes a massive parameter count to handle the complexity of omni-modal generation:
*   **Hidden Size:** 5376 [README.md:135-135]().
*   **Layers:** 50 transformer blocks [README.md:135-135]().
*   **Attention Heads:** 56 heads [README.md:135-135]().
*   **Modulation:** Adaptive Layer Norm (AdaLN) modulation branches for conditioning the diffusion process [README.md:136-136]().
*   **Positional Embeddings:** Multi-Modal Rotary Positional Embeddings (MM-RoPE) to maintain spatial and temporal coherence across varying input types [README.md:118-118]().

### Data Flow: From Input to Latent
The architecture bridges natural language and visual/audio signals by patchifying multimodal inputs into a unified sequence.

**Multimodal Input Processing Diagram**
```mermaid
graph TD
    subgraph "Input Modalities"
        Text["Text Input"]
        Img["Image Inputs (<= 9)"]
        Vid["Video Clips (<= 3)"]
        Aud["Audio Clips (<= 3)"]
    end

    subgraph "Code Entities: Preprocessing"
        Token["Qwen2TokenizerFast"]
        Proc["Qwen3VLProcessor"]
        Enc["MiniMaxH3Qwen3VLHFEncoder"]
    end

    subgraph "Code Entities: Transformer Core"
        DiT["MiniMaxH3DiTModel"]
        AdaLN["AdaLN Modulation"]
        RoPE["MM-RoPE Embeddings"]
    end

    Text --> Token
    Img --> Proc
    Vid --> Proc
    Aud --> Proc
    
    Token --> Enc
    Proc --> Enc
    
    Enc -- "Hidden States (Layer 50)" --> DiT
    DiT --> AdaLN
    DiT --> RoPE
```
**Sources:** [README.md:118-124](), [README.md:128-128]()

## Unified Sequence Packing Strategy

MiniMax-H3 employs a unified multimodal sequence packing strategy to handle diverse inputs in a single forward pass. This allows the model to support various generation modes like Text-to-Video (T2VA), Image-to-Video (I2VA), and Reference-to-Video (Ref2VA) [README.md:84-85]().

### Patchification and Compression
The system uses specialized Variational Autoencoders (VAEs) to compress visual and auditory data into a latent representation suitable for the transformer:
1.  **Visual VAE (`MiniMaxH3VideoVAE`):** Performs 3D CNN-based encoding with spatial 16× and temporal 4× compression (f16t4d24) [README.md:120-120]().
2.  **Audio VAE (`MiniMaxH3AudioVAE`):** A DAC-lineage encoder with BigVGAN decoder providing 32 kHz stereo audio at a 40 Hz latent rate [README.md:120-120]().

### Spatial-Temporal Mapping
The transformer processes these latents using a patch size of `[1, 2, 2]`, representing `[temporal, height, width]` respectively [README.md:136-136](). This fine-grained patchification enables the model to handle variable aspect ratios (21:9, 16:9, 4:3, 1:1, etc.) [README.md:73-75]().

**System Name to Code Entity Mapping**
| System Component | Code Entity / Class | Role |
| :--- | :--- | :--- |
| Main Transformer | `MiniMaxH3DiTModel` | 33B DiT backbone for latent diffusion [README.md:118-124]() |
| Video Compression | `MiniMaxH3VideoVAE` | Spatial/Temporal latent encoding [README.md:120-120]() |
| Audio Compression | `MiniMaxH3AudioVAE` | High-fidelity stereo audio latents [README.md:120-120]() |
| Multimodal Encoder | `MiniMaxH3Qwen3VLHFEncoder` | Qwen3-based instruction understanding [README.md:128-128]() |
| Tokenizer | `Qwen2TokenizerFast` | Text and special token processing [README.md:131-131]() |

**Sources:** [README.md:118-136]()

## Three-Stage Generation Pipeline

The architecture is deployed across a three-stage workflow to achieve high-fidelity 2K video output [README.md:89-92]().

1.  **H3-Context-IR (Instruction Refinement):** Deeply understands complex multimodal instructions and converts them into the "Context Intermediate Representation" [README.md:90-90]().
2.  **H3-Base (768p Generation):** Generates the initial audio and video latents at 768p resolution using the `fl2va` or `ref2va` transformer partitions [README.md:91-91]().
3.  **H3-Regenerate-2K (In-Context Upscaling):** Feeds the 768p result and original context back into the transformer to regenerate at 2K resolution, leveraging the model's in-context capabilities for detail enhancement [README.md:92-92]().

**Pipeline Flow Diagram**
```mermaid
sequenceDiagram
    participant User
    participant CIR as H3-Context-IR
    participant Base as H3-Base (768p)
    participant R2K as H3-Regenerate-2K (2K)

    User->>CIR: Multimodal Instructions (Text/Img/Vid)
    CIR->>Base: Context Intermediate Representation
    Base->>R2K: 768p Video + Audio Latents
    R2K->>User: Final 2K Omni-modal Video
```
**Sources:** [README.md:89-92]()

---

# Page: Generation Pipeline: Three Stages

# Generation Pipeline: Three Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



MiniMax-H3 employs a structured three-stage pipeline to transform multimodal instructions into high-fidelity 2K video with synchronized stereo audio. This workflow transitions from abstract intent refinement to base generation, concluding with high-resolution reconstruction [README.md:89-92]().

## Pipeline Overview

The pipeline consists of three distinct modules that can be chained together via the MiniMax Open Platform API or executed individually in local environments [README.md:57-63]().

1.  **H3-Context-IR (Instruction Refinement):** Analyzes complex multimodal inputs to produce a structured "Context Intermediate Representation" [README.md:90]().
2.  **H3-Base (768p Generation):** The core diffusion process that generates video and audio at 768p resolution [README.md:91]().
3.  **H3-Regenerate-2K (Upscaling):** An in-context regeneration stage that uses the 768p base and original context to produce 2K resolution output [README.md:92]().

### Data Flow and Code Entity Association

The following diagram maps the logical stages of the pipeline to the specific API endpoints and system components defined in the codebase.

**Diagram: Pipeline Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Intent Space"
        UserPrompt["User Instruction (Text/Image/Video/Audio)"]
    end

    subgraph "Code Entity Space (API & Models)"
        IR_Endpoint["/v2/h3_context_ir"]
        Base_Endpoint["/v2/video_generation"]
        Regen_Endpoint["/v2/video_regeneration"]
        
        Transformer["MiniMaxH3DiTModel"]
        VideoVAE["MiniMaxH3VideoVAE"]
        AudioVAE["MiniMaxH3AudioVAE"]
    end

    UserPrompt --> IR_Endpoint
    IR_Endpoint -- "Context-IR" --> Base_Endpoint
    Base_Endpoint -- "768p Latents" --> Transformer
    Transformer -- "Decode" --> VideoVAE
    Transformer -- "Decode" --> AudioVAE
    
    Base_Endpoint -- "768p Result" --> Regen_Endpoint
    Regen_Endpoint -- "2K Output" --> FinalOutput["2K High-Res Video"]

    style IR_Endpoint stroke-dasharray: 5 5
    style Regen_Endpoint stroke-dasharray: 5 5
```
**Sources:** [README.md:58-63](), [README.md:89-92]()

---

## Stage 1: H3-Context-IR (Instruction Refinement)

As multimodal inputs scale in complexity (e.g., mixing up to 12 files in Ref2VA mode), H3-Context-IR serves as a dedicated system to refine these instructions into a machine-readable Context Intermediate Representation [README.md:85-90]().

### Technical Role
*   **Multimodal Fusion:** It parses relationships between text, images, audio, and reference videos (up to 15s total) to ensure temporal and semantic alignment [README.md:85](), [README.md:100]().
*   **Prompt Expansion:** It expands brief user prompts into the detailed schema required by the transformer, supplementing missing or under-described semantic details without deviating from original intent [README.md:102]().
*   **API Implementation:** Accessed via the `/v2/h3_context_ir` endpoint for the global platform [README.md:58](), [README.md:90]().

**Sources:** [README.md:58](), [README.md:85](), [README.md:90](), [README.md:100-102]()

---

## Stage 2: H3-Base (768p Generation)

The H3-Base stage performs the primary generative task. It utilizes the `MiniMaxH3DiTModel` (Omni-Transformer) to generate synchronized visual and auditory tokens [README.md:118-122]().

### Implementation Details
*   **Resolution:** The shorter side is set to 768 pixels by default [README.md:75]().
*   **Modality Synchronization:** It generates video at 24 FPS and 32 kHz stereo audio simultaneously within the same latent space using a unified multimodal sequence [README.md:76-77](), [README.md:118]().
*   **Task Partitions:** Depending on the input, this stage uses either the `FL2VA` (First-and-last-frame) or `Ref2VA` (Omni-reference) checkpoint partitions [README.md:84-85]().

### Component Interaction
The `MiniMaxH3Pipeline` wires together the `MiniMaxH3DiTModel` (Transformer), `MiniMaxH3VideoVAE` (Spatial/Temporal compression), and `MiniMaxH3AudioVAE` (Audio compression) to execute the diffusion process [README.md:118-122]().

**Diagram: H3-Base Component Interaction**
```mermaid
sequenceDiagram
    participant P as MiniMaxH3Pipeline
    participant T as MiniMaxH3DiTModel
    participant VV as MiniMaxH3VideoVAE
    participant AV as MiniMaxH3AudioVAE

    P->>T: Forward pass (Latent Denoising)
    T-->>P: Denoised Latents (Video + Audio)
    P->>VV: Decode Video Latents (f16t4d24)
    VV-->>P: 768p Video Frames
    P->>AV: Decode Audio Latents (32kHz)
    AV-->>P: Stereo Audio Stream
    P->>P: Merge to MP4 (768p)
```
**Sources:** [README.md:75-77](), [README.md:84-85](), [README.md:118-122]()

---

## Stage 3: H3-Regenerate-2K (Upscaling)

The final stage, H3-Regenerate-2K, is an in-context upscaling process. Rather than a simple pixel-space upscale, it feeds the 768p result and the original context back into the model to "regenerate" details at 2K resolution [README.md:92]().

### Workflow
*   **Input:** The 768p video generated in Stage 2 + Original Context-IR [README.md:92]().
*   **Mechanism:** It leverages the model's powerful generative capabilities and the rich information in the original context to produce results with higher visual fidelity and more accurate details [README.md:92]().
*   **API Endpoint:** `/v2/video_regeneration` [README.md:58](), [README.md:92]().

### Comparison of Stages
| Feature | H3-Base | H3-Regenerate-2K |
| :--- | :--- | :--- |
| **Primary Goal** | Semantic Generation | High-Resolution Reconstruction |
| **Resolution** | 768p (shorter side) | 2K Resolution |
| **Inputs** | Context-IR | 768p Video + Context-IR |
| **Output Type** | Video + Audio | Video + Audio |

**Sources:** [README.md:75](), [README.md:91-92]()

---

# Page: Generation Modes

# Generation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/fl2va.mp4](assets/fl2va.mp4)
- [assets/i2va.mp4](assets/i2va.mp4)
- [assets/i2va_2k.mp4](assets/i2va_2k.mp4)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [assets/r2va.mp4](assets/r2va.mp4)
- [assets/r2va_2k.mp4](assets/r2va_2k.mp4)
- [assets/ref2va.mp4](assets/ref2va.mp4)
- [assets/t2va.mp4](assets/t2va.mp4)
- [assets/t2va_2k.mp4](assets/t2va_2k.mp4)

</details>



MiniMax-H3 is an omni-modal generative system capable of processing complex multimodal contexts to generate high-fidelity video and stereo audio. The system supports five distinct generation modes, categorized by their input requirements and the specific checkpoint partition used for inference.

## Overview of Modes

The system distinguishes between **Base Modes** (handled by the `FL2VA` partition) and **Omni-Reference Modes** (handled by the `Ref2VA` partition) [README.md:80-87]().

| Mode | Name | Partition | Input Requirements |
| :--- | :--- | :--- | :--- |
| **T2VA** | Text-to-Video-Audio | FL2VA | Text prompt only |
| **I2VA** | Image-to-Video-Audio | FL2VA | Text + 1 Image (First or Last frame) |
| **FL2VA** | First-and-Last-to-VA | FL2VA | Text + 2 Images (First and Last frames) |
| **L2VA** | Long-Video-to-VA | Ref2VA | Text + Video clip (2–15s) |
| **Ref2VA** | Omni-Reference | Ref2VA | Text + Mixed (up to 12 files: img/vid/aud) |

Sources: [README.md:80-87]()

---

## 1. FL2VA Partition Modes (Base Modes)

The `FL2VA` partition is optimized for generating motion from static images or pure text [README.md:84-84](). It utilizes the `MiniMaxH3Pipeline` to process text prompts and optional image latents.

### T2VA (Text-to-Video-Audio)
Generates a video from a text description. The model samples the initial latent space entirely from noise.
*   **Implementation:** The transformer receives text embeddings from the `MiniMaxH3Qwen3VLHFEncoder`.
*   **Sample Output:** `assets/t2va.mp4` [assets/t2va.mp4:1-1]()

### I2VA (Image-to-Video-Audio)
Takes a single image and animates it. The image can serve as the starting frame (First-frame-to-video) or the ending frame (Last-frame-to-video) [README.md:84-84]().
*   **Data Flow:** The input image is encoded by the `AutoencoderKLMiniMaxH3` (Video VAE) into a latent representation.
*   **Sample Output:** `assets/i2va.mp4` [assets/i2va.mp4:1-1]()

### FL2VA (First-and-Last-to-Video-Audio)
The signature mode of this partition. It accepts two images and generates the motion sequence that transitions from the first to the second [README.md:84-84]().
*   **Constraint:** The model ensures temporal consistency between the two provided anchors.
*   **Sample Output:** `assets/fl2va.mp4` [assets/fl2va.mp4:1-1]()

### System Flow: FL2VA Pipeline
The following diagram illustrates how the `FL2VA` partition components interact during a generation task.

**FL2VA Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Text Prompt"]
    end

    subgraph "Code Entity Space: FL2VA Partition"
        Processor["MiniMaxH3Qwen3VLProcessor"]
        Encoder["MiniMaxH3Qwen3VLHFEncoder"]
        DiT["MiniMaxH3DiTModel (FL2VA Partition)"]
        VideoVAE["AutoencoderKLMiniMaxH3"]
        AudioVAE["AutoencoderKLMiniMaxH3Audio"]
        Scheduler["MiniMaxH3Scheduler"]
    end

    UserPrompt --> Processor
    InputImg["Input Images (0, 1, or 2)"] --> Processor
    Processor --> Encoder
    Encoder -->|Hidden States| DiT
    
    DiT -->|Denoised Latents| Scheduler
    Scheduler -->|Video Latents| VideoVAE
    Scheduler -->|Audio Latents| AudioVAE
    
    VideoVAE --> FinalVideo["768p Video (24 FPS)"]
    AudioVAE --> FinalAudio["32 kHz Stereo Audio"]
```
Sources: [README.md:73-84]()

---

## 2. Ref2VA Partition Modes (Omni-Reference)

The `Ref2VA` partition supports complex multimodal prompting, where the model "references" existing media to create new content [README.md:85-87]().

### L2VA (Long-Video-to-Video-Audio)
Extends or modifies existing video clips. It supports input clips between 2 and 15 seconds [README.md:85-85]().
*   **Sample Output:** `assets/r2va.mp4` [assets/r2va.mp4:1-1]()

### Ref2VA (Omni-Reference)
The most advanced mode, allowing up to 12 mixed multimodal inputs [README.md:85-85](). 
*   **Images:** Up to 9 images [README.md:85-85]().
*   **Videos:** Up to 3 clips (total duration ≤ 15s) [README.md:85-85]().
*   **Audio:** Up to 3 clips (total duration ≤ 15s) [README.md:85-85]().
*   **Implementation:** The transformer in this partition is configured for high-capacity multimodal context understanding [README.md:67-68]().

### Omni-Reference Data Association
This diagram shows how the system maps multiple reference inputs into the transformer's latent space.

**Ref2VA Multimodal Mapping**
```mermaid
graph LR
    subgraph "Reference Inputs"
        R_Img["Images (1-9)"]
        R_Vid["Video Clips (1-3)"]
        R_Aud["Audio Clips (1-3)"]
    end

    subgraph "Processing Layers"
        V_VAE["AutoencoderKLMiniMaxH3 (Encoder)"]
        A_VAE["AutoencoderKLMiniMaxH3Audio (Encoder)"]
        Q_Proc["MiniMaxH3Qwen3VLProcessor"]
    end

    subgraph "Transformer Core"
        H3_DiT["MiniMaxH3DiTModel (Ref2VA)"]
    end

    R_Img --> V_VAE
    R_Vid --> V_VAE
    R_Aud --> A_VAE
    
    V_VAE --> Q_Proc
    A_VAE --> Q_Proc
    
    Q_Proc -->|Multimodal Sequence Packing| H3_DiT
```
Sources: [README.md:85-87]()

---

## 3. Output Characteristics

Regardless of the generation mode, the `H3-Base` stage produces outputs with the following technical specifications:

*   **Resolution:** 768p (shorter side) by default [README.md:75-75]().
*   **Frame Rate:** 24 FPS [README.md:76-76]().
*   **Audio:** 32 kHz stereo, natively generated alongside video [README.md:77-77]().
*   **Aspect Ratios:** Supports 21:9, 16:9, 4:3, 1:1, 3:4, and 9:16 [README.md:74-74]().
*   **Duration:** 4–15 seconds [README.md:73-73]().

### High-Resolution Upscaling (2K)
Any output from the modes above can be passed to the `H3-Regenerate-2K` module to achieve 2K generation [README.md:75-75]().
*   **Sample 2K Output:** `assets/i2va_2k.mp4` [assets/i2va_2k.mp4:1-1]() and `assets/r2va_2k.mp4` [assets/r2va_2k.mp4:1-1]().

Sources: [README.md:71-78]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [README.md](README.md)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [requirements.txt](requirements.txt)

</details>



The MiniMax-H3 system is a modular omni-modal generative framework. It integrates high-capacity transformer architectures with specialized Variational Autoencoders (VAEs) and multimodal encoders to process and generate synchronized video and audio.

The system is primarily composed of the **H3-Omni-Transformer**, which acts as the central diffusion backbone, supported by distinct VAEs for visual and auditory latent spaces. A unified text and vision encoder handles multimodal context understanding.

### Component Relationship Overview

The following diagram illustrates how these components interact during the generation process, mapping the conceptual "Natural Language Space" to the specific "Code Entity Space" found in the repository.

**System Data Flow and Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Input Space"
        UserPrompt["User Text Prompt"]
        RefImages["Reference Images/Video"]
        RefAudio["Reference Audio"]
    end

    subgraph "Code Entity Space: MiniMaxH3Pipeline"
        direction TB
        Processor["Qwen3VLProcessor"]
        Tokenizer["Qwen2TokenizerFast"]
        TextEncoder["MiniMaxH3Qwen3VLHFEncoder"]
        
        Transformer["MiniMaxH3DiTModel (H3-Omni-Transformer)"]
        
        VideoVAE["AutoencoderKLMiniMaxH3 (Visual VAE)"]
        AudioVAE["DacAudioVAE (Audio VAE)"]
        
        Scheduler["MiniMaxH3Scheduler"]
    end

    UserPrompt --> Tokenizer
    RefImages --> Processor
    RefAudio --> Processor
    
    Tokenizer --> TextEncoder
    Processor --> TextEncoder
    
    TextEncoder -- "50th Layer Hidden States" --> Transformer
    
    Scheduler -- "Noise Prediction Loop" --> Transformer
    
    Transformer -- "Video Latents" --> VideoVAE
    Transformer -- "Audio Latents" --> AudioVAE
    
    VideoVAE --> FinalVideo["Generated 768p Video"]
    AudioVAE --> FinalAudio["Generated 32kHz Audio"]
```
**Sources:** [README.md:67-85](), [FL2VA/audio_vae/dac_audio_vae.py:134-146]()

---

### [H3-Omni-Transformer (DiT)](#2.1)

The **H3-Omni-Transformer** is the core diffusion backbone of the system. It is implemented as the `MiniMaxH3DiTModel`, a Diffusion Transformer (DiT) architecture featuring 50 layers and a hidden size of 5376. It utilizes AdaLN modulation and a token refiner to process multimodal sequences.

*   **Role:** Predicts noise in the unified latent space for both video and audio.
*   **Key Parameters:** 56 attention heads, `patch_size` of `[1, 2, 2]`.
*   **Partitions:** The transformer is deployed in two distinct weights partitions: `FL2VA` (for first/last frame tasks) and `Ref2VA` (for complex omni-reference tasks).

For details, see [H3-Omni-Transformer (DiT)](#2.1).

**Sources:** [README.md:67-75](), [README.md:80-87]()

---

### [H3-VisualVAE](#2.2)

The visual component uses the `AutoencoderKLMiniMaxH3` (also referred to as `MiniMaxH3VideoVAE`). It provides spatial and temporal compression to transform raw video into a manageable latent space.

*   **Architecture:** 3D CNN-based encoder with a ViT-based decoder.
*   **Compression:** 16× spatial and 4× temporal compression (`f16t4d24`).
*   **Specifications:** 24 latent channels and a standard clip length of 17 frames.

For details, see [H3-VisualVAE](#2.2).

**Sources:** [README.md:73-77](), [README.md:80-87]()

---

### [H3-AudioVAE](#2.3)

Audio generation is handled by the `DacAudioVAE` (exposed as `AutoencoderKLMiniMaxH3Audio` in the pipeline). This component ensures that high-fidelity stereo audio is generated in sync with the video.

*   **Architecture:** DAC-lineage encoder paired with a `BigVGAN` decoder [FL2VA/audio_vae/dac_audio_vae.py:11-12]().
*   **Specifications:** 32 kHz stereo output [FL2VA/audio_vae/dac_audio_vae.py:189-200]() with a 40 Hz latent rate and 32 latent channels.
*   **Integration:** Loaded dynamically via the `diffusers` manifest pattern and `trust_remote_code=True` [requirements.txt:3-6]().

For details, see [H3-AudioVAE](#2.3).

**Sources:** [FL2VA/audio_vae/dac_audio_vae.py:134-156](), [README.md:77-77](), [requirements.txt:42-44]()

---

### [Text Encoder, Tokenizer, and Processor](#2.4)

Multimodal input processing is unified through the `MiniMaxH3Qwen3VLHFEncoder`, which is based on the Qwen3-VL-32B architecture.

*   **Processor:** `Qwen3VLProcessor` handles image and video resizing and normalization.
*   **Tokenizer:** `Qwen2TokenizerFast` manages text tokens and special dialogue tokens like `<d>`.
*   **Encoder:** Extracts deep semantic features from the 50th layer hidden states to guide the transformer.

For details, see [Text Encoder, Tokenizer, and Processor](#2.4).

**Sources:** [README.md:67-68](), [requirements.txt:20-24]()

---

### [Schedulers](#2.5)

The `MiniMaxH3Scheduler` manages the denoising process. It is uniquely configured to handle the different dynamics of video and audio diffusion within the same pipeline.

*   **Shift Parameters:** Uses a `shift` value of 12.0 for video and 3.0 for audio.
*   **Function:** Controls the `sigma_shift_scales` to ensure stable convergence across both `FL2VA` and `Ref2VA` partitions.

For details, see [Schedulers](#2.5).

**Sources:** [README.md:80-87]()

---

### Component Integration Map

This diagram maps the high-level components to their specific directory locations and primary class definitions within the codebase.

**Codebase Organization and Class Mapping**
```mermaid
graph LR
    subgraph "Checkpoint Directory Structure"
        Root["/FL2VA or /Ref2VA"]
        TransformerDir["/transformer"]
        VideoVAEDir["/video_vae"]
        AudioVAEDir["/audio_vae"]
        TextEncDir["/text_encoder"]
    end

    subgraph "Class Definitions"
        MiniMaxH3DiTModel["MiniMaxH3DiTModel"]
        AutoencoderKLMiniMaxH3["AutoencoderKLMiniMaxH3"]
        DacAudioVAE["DacAudioVAE"]
        MiniMaxH3Qwen3VLHFEncoder["MiniMaxH3Qwen3VLHFEncoder"]
    end

    TransformerDir -.-> MiniMaxH3DiTModel
    VideoVAEDir -.-> AutoencoderKLMiniMaxH3
    AudioVAEDir -.-> DacAudioVAE
    TextEncDir -.-> MiniMaxH3Qwen3VLHFEncoder

    Root --> TransformerDir
    Root --> VideoVAEDir
    Root --> AudioVAEDir
    Root --> TextEncDir
```
**Sources:** [README.md:80-87](), [FL2VA/audio_vae/dac_audio_vae.py:134-134]()

---

# Page: H3-Omni-Transformer (DiT)

# H3-Omni-Transformer (DiT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



The **MiniMaxH3DiTModel** is the core generative engine of the MiniMax-H3 system. It is a large-scale Diffusion Transformer (DiT) utilizing a single-stream architecture with approximately 33 billion parameters [README.md:96-97](). It is designed to process unified multimodal sequences, enabling the generation of high-fidelity video and stereo audio across two primary checkpoint partitions: **FL2VA** (First-and-Last-frame mode) and **Ref2VA** (Omni-reference mode) [README.md:80-85]().

## Model Configuration and Parameters

The transformer is configured with a massive hidden dimension and depth to handle the complexity of omni-modal generation.

| Parameter | Value |
| :--- | :--- |
| **Layers** | 50 |
| **Hidden Size** | 5376 |
| **Attention Heads** | 56 |
| **Head Dimension** | 96 |
| **Patch Size** | [1, 2, 2] (Temporal, Height, Width) |
| **Activation** | GeLU (Approximate) |

The model utilizes **AdaLN (Adaptive Layer Norm)** modulation to inject conditioning information (such as timestep and text embeddings) into the transformer blocks.

**Sources:** [README.md:96-97](), [README.md:105-108]()

## Architecture Overview

The MiniMaxH3DiTModel follows a single-stream design where visual, audio, and text tokens are processed within a unified latent space.

### System Logic Flow
The following diagram illustrates the data flow from multimodal inputs through the Transformer to the final latent outputs.

**Transformer Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        A["Multimodal Inputs (Text, Img, Vid, Aud)"] --> B["Qwen3-VL Encoder"]
        A --> C["Patchification [1,2,2]"]
    end

    subgraph "MiniMaxH3DiTModel (33B)"
        B --> D["Token Refiner"]
        C --> D
        D --> E["50x Transformer Layers"]
        subgraph "Transformer Layer"
            E1["AdaLN Modulation"]
            E2["Self-Attention (56 Heads)"]
            E3["Feed-Forward Network"]
            E1 --> E2 --> E3
        end
    end

    subgraph "Output"
        E --> F["Video Latents (24 channels)"]
        E --> G["Audio Latents (32 channels)"]
    end

    style E fill:none
```
**Sources:** [README.md:67-68](), [README.md:90-92](), [README.md:96-97]()

## Key Components

### 1. Token Refiner
The Token Refiner acts as the interface between the high-dimensional encoder outputs and the transformer's internal latent space. It aligns the embeddings from the Qwen3-VL-32B text encoder (hidden_size=5120) with the transformer's hidden size (5376).

### 2. AdaLN Modulation
The model employs adaptive layer normalization to condition the diffusion process. The timestep $t$ and global context are embedded and used to produce scaling and shifting parameters ($\gamma, \beta$) that modulate the hidden states before the attention and MLP blocks in each of the 50 layers.

### 3. Patchification
For visual inputs, the model uses a 3D patchification strategy. With a patch size of `[1, 2, 2]`, it preserves temporal resolution while downsampling spatial dimensions. This allows the model to handle various aspect ratios (21:9, 16:9, 1:1, etc.) by adjusting the number of tokens in the sequence [README.md:74]().

### 4. MM-RoPE (Multimodal Rotary Positional Embeddings)
To maintain spatial and temporal coherence across different modalities, the model uses a 3D variant of Rotary Positional Embeddings. This ensures that the transformer understands the relative positioning of video patches and audio frames within the unified sequence.

## Weight Storage and Sharding

Due to the 33B parameter scale, the weights for the `MiniMaxH3DiTModel` are stored in multiple `safetensors` shards within the `transformer/` directory of each partition.

*   **File Format:** `.safetensors`
*   **Storage Pattern:** The weights are split into indexed shards (e.g., `diffusion_pytorch_model-00001-of-NN.safetensors`).
*   **Loading:** The `MiniMaxH3Pipeline` uses the `model_index.json` to map the `transformer` component to the `MiniMaxH3DiTModel` class and load the shards into memory [README.md:105-108]().

**Sources:** [README.md:96-97](), [README.md:105-108]()

## Functional Partitions: FL2VA vs. Ref2VA

While the core architecture remains the same, the transformer is utilized differently across the two main partitions.

| Feature | H3-Base-FL2VA | H3-Base-Ref2VA |
| :--- | :--- | :--- |
| **Primary Task** | First/Last frame to Video | Omni-reference Video/Audio |
| **Max Image Inputs** | 2 [README.md:84]() | 9 [README.md:85]() |
| **Max Video Inputs** | N/A | 3 clips (total 15s) [README.md:85]() |
| **Max Audio Inputs** | N/A | 3 clips (total 15s) [README.md:85]() |
| **Max Total Files** | 2 | 12 [README.md:85]() |

### Code Entity Mapping
This diagram maps the logical generation modes to the specific checkpoint partitions and the transformer's role.

**Generation Mode to Partition Mapping**
```mermaid
graph LR
    subgraph "Inference Request"
        T2VA["Text-to-Video"]
        FL2VA["First-Last-to-Video"]
        Ref2VA["Omni-Reference"]
    end

    subgraph "Checkpoint Partition"
        FL_Part["FL2VA Partition"]
        Ref_Part["Ref2VA Partition"]
    end

    subgraph "Code Implementation"
        Pipe["MiniMaxH3Pipeline"]
        DiT["MiniMaxH3DiTModel"]
    end

    T2VA --> FL_Part
    FL2VA --> FL_Part
    Ref2VA --> Ref_Part

    FL_Part --> Pipe
    Ref_Part --> Pipe
    Pipe --> DiT
```
**Sources:** [README.md:82-85](), [README.md:105-108]()

## Implementation Details

The transformer operates on latents produced by the VAEs:
*   **Video Latents:** 24 channels, processed with 16x spatial and 4x temporal compression [README.md:105-108]().
*   **Audio Latents:** 32 channels, 40 Hz latent rate [README.md:105-108]().

During inference, the `MiniMaxH3Scheduler` (with a shift of 12.0 for video and 3.0 for audio) guides the denoising process through the transformer layers [README.md:105-108](). For high-resolution tasks, the **H3-Regenerate-2K** stage feeds the 768p transformer output back into the model for upscaling [README.md:92]().

**Sources:** [README.md:90-92](), [README.md:105-108]()

---

# Page: H3-VisualVAE

# H3-VisualVAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



The H3-VisualVAE is a high-performance video autoencoding system designed for the MiniMax-H3 pipeline. It employs a 3D CNN-based encoder and a Vision Transformer (ViT) based decoder to achieve significant compression while maintaining high visual fidelity. The model is configured with a spatial compression factor of 16× and a temporal compression factor of 4× (f16t4d24), utilizing 24 latent channels to represent video data [video_vae/config.json:2-10]().

## System Architecture

The VisualVAE follows a Variational Autoencoder (VAE) structure optimized for video sequences. It processes clips with a standard length of 17 frames [video_vae/config.json:11](). The architecture is designed to handle the unified understanding of multimodal contexts, where visual inputs are jointly encoded by the H3-Encoder and H3-VisualVAE [README.md:120-121]().

### Component Hierarchy
The implementation is modularized into several key sub-modules:
*   **Encoder (`VAE_CNN`):** A 3D Convolutional Neural Network that reduces spatial and temporal redundancy [video_vae/config.json:13]().
*   **Decoder (`VAE_ViT`):** A Transformer-based architecture that reconstructs the video from the latent space [video_vae/config.json:13]().
*   **Latent Space:** A 24-channel bottleneck that utilizes KL-divergence regularization (`AutoencoderKLMiniMaxH3`) [video_vae/config.json:2-10]().

### Technical Specifications
| Parameter | Value |
| :--- | :--- |
| **Model Type** | `MiniMaxH3VideoVAE` |
| **Latent Channels** | 24 |
| **Spatial Compression** | 16x |
| **Temporal Compression** | 4x |
| **Clip Length** | 17 frames |
| **Scaling Factor** | 0.22 |
| **Shift Factor** | 0.0 |

Sources: [video_vae/config.json:2-15](), [README.md:120-121]()

## Data Flow and Module Interaction

The following diagram illustrates the transition from raw video input to the latent representation and back to pixel space, mapping the logical flow to the specific code entities in the `video_vae` directory.

### VisualVAE Pipeline Flow
"The VideoVAE processes raw frames through a 3D CNN encoder to create a compressed latent representation, which is then decoded by a ViT-based architecture."

```mermaid
graph TD
    subgraph "Input Space"
        RAW["Raw Video (T, C, H, W)"]
    end

    subgraph "Encoder (CNN Space)"
        ENC["MiniMaxH3VideoVAE.encoder"]
        CNN["VAE_CNN Module"]
        CONV["3D Conv Layers"]
    end

    subgraph "Latent Space (KL-VAE)"
        LATENT["Latent Tensor (T/4, 24, H/16, W/16)"]
        KL["AutoencoderKLMiniMaxH3"]
    end

    subgraph "Decoder (ViT Space)"
        DEC["MiniMaxH3VideoVAE.decoder"]
        VIT["VAE_ViT Module"]
        ATTN["Flash Attention"]
    end

    RAW --> ENC
    ENC --> CNN
    CNN --> CONV
    CONV --> LATENT
    LATENT --> KL
    KL --> DEC
    DEC --> VIT
    VIT --> ATTN
    ATTN --> RECON["Reconstructed Video"]
```
Sources: [video_vae/config.json:2-15](), [README.md:84-85](), [README.md:120-122]()

## Implementation Details

### Loading and Integration
The VisualVAE is integrated into the `diffusers` ecosystem via the `auto_map` configuration, allowing it to be loaded dynamically using `trust_remote_code=True`. This maps the local `configuration_minimax_h3_video_vae.MiniMaxH3VideoVAEConfig` to the `MiniMaxH3VideoVAE` model class [video_vae/config.json:16-19]().

### Component Mapping
The model relies on a sophisticated hierarchy of internal modules:
1.  **Attention Mechanisms:** Utilizes `flash_attention` for memory-efficient processing during decoding [video_vae/config.json:13]().
2.  **CNN Backbone:** The encoder uses 3D convolutions to capture motion dynamics across the temporal axis [video_vae/config.json:13]().
3.  **ViT Decoder:** The decoder leverages a Vision Transformer architecture to handle long-range spatial-temporal dependencies during reconstruction [video_vae/config.json:13]().

### Code Entity Association
This diagram bridges the high-level VAE concepts to the specific Python classes and configuration keys defined in the repository.

```mermaid
graph LR
    subgraph "Config Entities"
        C_VAE["MiniMaxH3VideoVAEConfig"]
        C_TYPE["model_type: MiniMaxH3VideoVAE"]
    end

    subgraph "Model Entities"
        M_VAE["MiniMaxH3VideoVAE"]
        M_KL["AutoencoderKLMiniMaxH3"]
    end

    subgraph "Sub-Module Entities"
        SM_CNN["VAE_CNN (Encoder)"]
        SM_VIT["VAE_ViT (Decoder)"]
        SM_ATTN["Attention/Flash Modules"]
    end

    C_VAE -- "defines" --> C_TYPE
    C_TYPE -- "instantiates" --> M_VAE
    M_VAE -- "contains" --> M_KL
    M_KL -- "manages" --> SM_CNN
    M_KL -- "manages" --> SM_VIT
    SM_VIT -- "uses" --> SM_ATTN
```
Sources: [video_vae/config.json:2-19]()

## Usage in Pipelines

The VisualVAE is a critical component of both the **FL2VA** (First-and-last-frame) and **Ref2VA** (Omni-reference) partitions [README.md:84-85](). 

*   **Inference:** During inference, the `video_vae` decodes the 24-channel latents produced by the `MiniMaxH3OmniTransformer` into 768p video frames [README.md:118-122]().
*   **2K Regeneration:** In the `H3-Regenerate-2K` stage, the VAE's latent representations are used in conjunction with the original context to upscale the output to 2K resolution [README.md:92]().
*   **Input Specifications:** It supports generating videos with durations of 4–15 seconds at 24 FPS [README.md:73-76]().

Sources: [README.md:73-76](), [README.md:84-85](), [README.md:92](), [README.md:118-122]()

---

# Page: H3-AudioVAE

# H3-AudioVAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [FL2VA/audio_vae/dac_utils.py](FL2VA/audio_vae/dac_utils.py)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [Ref2VA/audio_vae/dac_utils.py](Ref2VA/audio_vae/dac_utils.py)
- [requirements.txt](requirements.txt)

</details>



The **H3-AudioVAE** is a specialized audio autoencoder designed for the MiniMax-H3 omni-modal system. It is responsible for compressing 32 kHz stereo audio into a compact latent representation that the [H3-Omni-Transformer (DiT)](2.1.-H3-Omni-Transformer-(DiT)) can process alongside visual tokens. The architecture follows a DAC-lineage (Descript Audio Codec) encoder paired with a BigVGAN-style decoder, optimized for high-fidelity reconstruction of speech and environmental sounds.

## System Specifications

The AudioVAE operates at a fixed sampling rate and produces a temporally aligned latent grid that matches the frame-rate logic of the video generation pipeline.

| Parameter | Specification |
| :--- | :--- |
| **Input/Output Sample Rate** | 32,000 Hz (Stereo) |
| **Latent Channels** | 32 |
| **Latent Frame Rate** | 40 Hz |
| **Compression Ratio** | 800x (Temporal) |
| **Architecture Lineage** | DAC (Encoder) / BigVGAN (Decoder) |

Sources: [FL2VA/audio_vae/dac_audio_vae.py:189-192](), [requirements.txt:42-44]()

## Architecture Overview

The model is implemented via the `DacAudioVAE` class (referenced in the pipeline as `AutoencoderKLMiniMaxH3Audio` or `MiniMaxH3AudioVAE`). It maintains a strict separation between the convolutional encoder, which downsamples the raw waveform, and the generative decoder, which reconstructs the audio from the 32-channel latent space.

### Data Flow and Tokenization
Audio is processed into latents at a rate of 40 Hz. The encoder downsamples the input waveform by a factor determined by the product of its `encoder_rates` [FL2VA/audio_vae/dac_audio_vae.py:162-162]().

1.  **Encoder**: Takes a $[Batch, 1, Samples]$ waveform (processed per channel for stereo) and applies a series of `EncoderBlock` modules [FL2VA/audio_vae/dac_audio_vae.py:83-98](). Each block uses `ResidualUnit` components with dilated convolutions and `Snake1d` activation functions [FL2VA/audio_vae/dac_audio_vae.py:64-81]().
2.  **Latent Space**: A continuous latent space with 32 channels (`vae_latent_channels=32`). The encoder output is projected into mean and log-variance via `mean_proj` and `logs_proj` [FL2VA/audio_vae/dac_audio_vae.py:171-172]().
3.  **Decoder**: Utilizes the `BigVGAN` architecture [FL2VA/audio_vae/dac_audio_vae.py:11-11](). For 32 kHz audio, it uses upsample rates of `[5, 5, 2, 2, 2, 2, 2]` [FL2VA/audio_vae/dac_audio_vae.py:192-192]() to reconstruct the waveform. It employs `snakebeta` activations and log-scale parameters for periodic signal modeling [FL2VA/audio_vae/dac_audio_vae.py:199-200]().

### Code Entity Mapping: Audio Pipeline

The following diagram maps the logical audio processing steps to the specific code entities used in the `audio_vae` component.

**AudioVAE Component Logic**
```mermaid
graph TD
    subgraph "Input Space"
        WAV["Raw Audio (32kHz)"]
    end

    subgraph "Code Entity Space (audio_vae)"
        VAE["DacAudioVAE"]
        ENC["Encoder Class"]
        EB["EncoderBlock"]
        RU["ResidualUnit"]
        BIG["BigVGAN Class"]
        
        VAE -->|contains| ENC
        ENC -->|composed of| EB
        EB -->|contains| RU
        VAE -->|contains| BIG
    end

    subgraph "Latent Space"
        LAT["Latents (vae_latent_channels=32)"]
    end

    WAV -->|encode| ENC
    ENC -->|proj| LAT
    LAT -->|dec_in_proj| BIG
    BIG -->|Reconstructed| WAV
```
Sources: [FL2VA/audio_vae/dac_audio_vae.py:134-175](), [FL2VA/audio_vae/dac_audio_vae.py:83-98](), [FL2VA/audio_vae/dac_audio_vae.py:64-81]()

## Dynamic Loading and Manifest Pattern

The `audio_vae` component is integrated into the `MiniMaxH3Pipeline` using the Hugging Face `diffusers` dynamic-module loading system. This allows the pipeline to load the custom AudioVAE implementation without it being part of the core `diffusers` library.

### Weight Initialization and Normalization
The implementation uses `weight_norm` for convolutional layers [FL2VA/audio_vae/dac_audio_vae.py:21-22](). A custom `init_weights` function is provided to correctly handle the initialization of parametrized weights (specifically `weight_v` and `weight_g`) which standard PyTorch initialization might miss when `weight_norm` is applied [FL2VA/audio_vae/dac_audio_vae.py:43-62]().

**Loading Sequence**
```mermaid
sequenceDiagram
    participant User as User Script
    participant Diff as Diffusers Loader
    participant Cfg as audio_vae/config.json
    participant Code as dac_audio_vae.py

    User->>Diff: from_pretrained("MiniMaxAI/MiniMax-H3")
    Diff->>Cfg: Read auto_map
    Cfg-->>Diff: "AutoencoderKLMiniMaxH3Audio"
    Diff->>Code: Import DacAudioVAE
    Code-->>Diff: Return Class Definition
    Diff->>User: Initialized Pipeline with AudioVAE
```
Sources: [FL2VA/audio_vae/dac_audio_vae.py:43-62](), [requirements.txt:14-18]()

## Implementation Details

### Encoder/Decoder Configuration
The `audio_vae` configuration specifies the channel multipliers and block structures required to achieve high temporal compression.

*   **Snake Activation**: The model uses the Snake activation function, defined as $x + \frac{1}{\alpha} \cdot \sin^2(\alpha x)$ [FL2VA/audio_vae/dac_audio_vae.py:25-31](), which is effective for learning periodic signals like audio waveforms.
*   **BigVGAN Decoder**: Chosen for its superior performance in reconstructing phase information. It uses `upsample_initial_channel` (default 1536) and multiple `resblock` kernels [FL2VA/audio_vae/dac_audio_vae.py:190-200]().

### Integration with Schedulers
During inference, the audio latents are processed by the `MiniMaxH3Scheduler`. Unlike the video branch, the audio branch typically uses a specific `shift` parameter in the scheduler to account for the different signal-to-noise characteristics of audio latents.

| Component | Role | File Context |
| :--- | :--- | :--- |
| `DacAudioVAE` | Main class for audio compression/decompression | [FL2VA/audio_vae/dac_audio_vae.py:134]() |
| `BigVGAN` | High-fidelity neural vocoder used as decoder | [FL2VA/audio_vae/dac_audio_vae.py:11]() |
| `Snake1d` | Periodic activation layer for audio | [FL2VA/audio_vae/dac_audio_vae.py:34]() |
| `init_weights` | Handles weight_norm initialization | [FL2VA/audio_vae/dac_utils.py:5]() |

Sources: [FL2VA/audio_vae/dac_audio_vae.py:134-203](), [FL2VA/audio_vae/dac_utils.py:5-26]()

---

# Page: Text Encoder, Tokenizer, and Processor

# Text Encoder, Tokenizer, and Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



The MiniMax-H3 system utilizes a specialized text encoding pipeline designed for high-fidelity multimodal understanding. This pipeline is centered around the **H3-Encoder**, a custom implementation based on the Qwen3-VL-32B architecture, which provides the semantic grounding for both video and audio generation stages.

## 1. H3-Encoder: MiniMaxH3Qwen3VLHFEncoder

The text encoder, implemented as `MiniMaxH3Qwen3VLHFEncoder`, is a large-scale multimodal model that processes text instructions and visual/audio context into a unified latent space [README.md:126-128]().

### 1.1 Configuration Parameters
The encoder is configured with high-capacity parameters to ensure nuanced instruction following:
*   **Hidden Size:** 5120 [README.zh-CN.md:128-130]().
*   **Layers:** 64 transformer layers [README.zh-CN.md:128-130]().
*   **Architecture:** Based on 32B parameter Qwen3-VL [README.md:128-128]().
*   **Vision Config:** Integrated support for processing visual patches directly within the encoder's transformer stream [README.md:118-120]().

### 1.2 The 50th-Layer Hidden States
A critical implementation detail of the H3 system is the extraction of hidden states. Instead of using the final layer (64th), the system specifically targets the **50th-layer hidden states** for downstream generation tasks [README.md:128-128](). This layer has been identified as providing the optimal balance between high-level semantic abstraction and the preservation of structural detail required for diffusion-based synthesis by the `MiniMaxH3DiTModel` [README.zh-CN.md:128-130]().

### 1.3 Implementation and Data Flow
The following diagram illustrates how the `MiniMaxH3Qwen3VLHFEncoder` interacts with the broader system to produce the conditioning signal for the transformer.

**Text Encoding and Hidden State Extraction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt (Text)"]
        B["Multimodal Context (Images/Video)"]
    end

    subgraph "MiniMaxH3Qwen3VLHFEncoder"
        C["Qwen3VLProcessor.preprocess()"]
        D["Transformer Layer 1-49"]
        E["Transformer Layer 50"]
        F["Transformer Layer 51-64"]
    end

    subgraph "Code Entity Space"
        G["hidden_states[50]"]
        H["MiniMaxH3DiTModel"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    E -- "Extract Latents" --> G
    G -- "Conditioning Signal" --> H
```
Sources: [README.md:118-124](), [README.md:128-130]()

## 2. Tokenizer: Qwen2TokenizerFast

The system employs the `Qwen2TokenizerFast` to convert raw text into a sequence of discrete tokens. This tokenizer is optimized for speed and handles a large vocabulary including specialized control tokens.

### 2.1 Special Tokens and Dialogue Tags
To support complex multi-turn and multimodal interactions, the tokenizer includes several specialized tokens:
*   **`<d>` (Dialogue Token):** Used to mark the beginning of character dialogue within the prompt [README.md:37-37]().
*   **`<scenetrans>`:** Used to indicate scene transitions in the H3-Context-IR [README.md:37-37]().
*   **`<cutoff>`:** Signals the end of a specific instruction block or sequence [README.md:37-37]().

### 2.2 Tokenizer Characteristics
*   **Type:** Fast BPE-based tokenizer.
*   **Multilingual Support:** Stable support for 11 primary languages (Arabic, Chinese, English, French, German, Italian, Japanese, Korean, Portuguese, Russian, and Spanish) [README.md:78-78]().

## 3. Multimodal Processor: Qwen3VLProcessor

The `Qwen3VLProcessor` serves as the primary entry point for all data entering the text encoder. It is responsible for the unified preprocessing of disparate input types.

### 3.1 Preprocessing Workflow
The processor handles three main tasks:
1.  **Text Tokenization:** Invoking the `Qwen2TokenizerFast` to process the text prompt.
2.  **Visual Patchification:** Resizing and normalizing images or video frames and converting them into patches compatible with the transformer's hidden dimension.
3.  **Sequence Packing:** Arranging text tokens and visual patches into a single, linear sequence for the `MiniMaxH3Qwen3VLHFEncoder` [README.md:118-120]().

### 3.2 System Integration
The processor is a core component of both the `FL2VA` and `Ref2VA` partitions, ensuring that whether the input is a single image or 12 mixed multimodal files, the data is formatted correctly for the transformer [README.md:84-85]().

**Multimodal Input Processing Flow**
```mermaid
graph LR
    subgraph "Input Components"
        I1["Images (up to 9)"]
        V1["Videos (up to 3)"]
        T1["Text Prompt"]
    end

    subgraph "Qwen3VLProcessor Entity"
        P1["vision_processor.preprocess()"]
        P2["Qwen2TokenizerFast.encode()"]
        P3["Sequence Collator"]
    end

    subgraph "Model Entry"
        M1["MiniMaxH3Qwen3VLHFEncoder"]
    end

    I1 --> P1
    V1 --> P1
    T1 --> P2
    P1 --> P3
    P2 --> P3
    P3 --> M1
```
Sources: [README.md:84-85](), [README.md:118-122]()

## 4. Summary Table of Encoder Components

| Component | Class/Identifier | Key Role |
| :--- | :--- | :--- |
| **Encoder** | `MiniMaxH3Qwen3VLHFEncoder` | Generates 5120-dim hidden states from the 50th layer [README.md:128-130](). |
| **Tokenizer** | `Qwen2TokenizerFast` | Handles BPE encoding and special tokens like `<d>` [README.md:37-37](). |
| **Processor** | `Qwen3VLProcessor` | Orchestrates multimodal input (image/video/text) preprocessing [README.md:118-120](). |
| **Context-IR** | `H3-Context-IR` | The intermediate representation produced by these components [README.md:90-90](). |

Sources: [README.md:90-92](), [README.md:126-130]()

---

# Page: Schedulers

# Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



The MiniMax-H3 system utilizes a specialized scheduler, `MiniMaxH3Scheduler`, to manage the noise removal process during diffusion. This scheduler is designed to handle the specific requirements of the MiniMaxH3 architecture, which generates synchronized video and audio latents within a unified transformer stream.

## MiniMaxH3Scheduler Implementation

The `MiniMaxH3Scheduler` is defined in [minimax_h3/schedulers/scheduling_minimax_h3.py:17-234](). It implements a Flow Matching-based scheduling strategy, where the model predicts the velocity (flow) between noise and the target latent representation.

### Key Characteristics
*   **Flow Matching:** The scheduler operates by interpolating between noise and data, where the timestep $t$ directly maps to the sigma value.
*   **Unified Modality Handling:** While the transformer processes video and audio in a single sequence, the scheduler applies specific scaling logic to the noise levels (sigmas) based on the target modality.
*   **Shift Parameter:** A critical hyperparameter `shift` is used to adjust the noise schedule, shifting the density of timesteps towards higher or lower noise levels to improve generation quality.

### Configuration Parameters
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `num_train_timesteps` | `int` | The number of diffusion steps used during training (typically 1000). |
| `shift` | `float` | The sigma shift value. Default is 1.0, but MiniMax-H3 uses specific values for different modalities. |

Sources: [minimax_h3/schedulers/scheduling_minimax_h3.py:17-48]()

## Sigma Shift Scales

The MiniMax-H3 system employs different `sigma_shift_scales` to balance the signal-to-noise ratio across its multi-modal outputs. This is handled during the pipeline execution by modifying the timesteps before they are passed to the transformer.

### Video vs. Audio Shifts
The system differentiates between video and audio noise schedules using the following constants:
*   **Video Shift:** `12.0` [README.md:73-75]() (Implicitly tied to 768p/2K video generation quality).
*   **Audio Shift:** `3.0` [README.md:77-77]() (Tuned for 32 kHz stereo audio).

These shifts are applied to the sigmas to account for the different information densities and perceptual requirements of visual versus auditory data. A higher shift for video (12.0) typically places more sampling emphasis on the high-noise regions to ensure structural coherence in the generated video frames.

### Partition Differences
The application of these shifts varies slightly between the two primary model partitions:

1.  **FL2VA Partition:** Focuses on generating video (and optional audio) from text or specific frame constraints (first/last). The scheduler uses the standard video-centric shift logic [README.md:84-84]().
2.  **Ref2VA Partition:** Handles complex omni-reference inputs. Because Ref2VA must reconcile multiple reference modalities (up to 12 files), the scheduler's interaction with the `sigma_shift_scales` ensures that the reference information is preserved while the new content is synthesized according to the requested shifts [README.md:85-85]().

Sources: [minimax_h3/pipelines/pipeline_minimax_h3.py:532-536](), [README.md:71-85]()

## Data Flow and Functionality

The scheduler's primary role in the `MiniMaxH3Pipeline` is to prepare the timestep sequence and scale the latents.

### Timestep Preparation
The `set_timesteps` method calculates the discrete sigmas based on the `shift` parameter [minimax_h3/schedulers/scheduling_minimax_h3.py:61-104](). It maps the linear range of $[0, 1]$ to a shifted schedule that the DiT expects.

### Scaling and Step Execution
During each inference step:
1.  **Latent Scaling:** The pipeline calls `scale_noise_indices` (or equivalent internal logic) to adjust the latents based on the current sigma.
2.  **Model Prediction:** The `MiniMaxH3DiTModel` receives the noisy latents and the current timestep.
3.  **Step Function:** The `step` function in the scheduler takes the model output (velocity) and the current latents to compute the latents for the next (less noisy) timestep [minimax_h3/schedulers/scheduling_minimax_h3.py:133-195]().

### Code Entity Mapping: Scheduler Integration

The following diagram illustrates how the `MiniMaxH3Scheduler` interacts with the Pipeline and the Transformer.

```mermaid
graph TD
    subgraph "Pipeline Space (MiniMaxH3Pipeline)"
        Pipe["MiniMaxH3Pipeline"]
        ST["set_timesteps()"]
        StepLoop["Inference Loop (num_inference_steps)"]
    end

    subgraph "Scheduler Space (MiniMaxH3Scheduler)"
        Sched["MiniMaxH3Scheduler"]
        Sigmas["sigmas [tensor]"]
        StepFunc["step()"]
    end

    subgraph "Model Space (MiniMaxH3DiTModel)"
        DiT["MiniMaxH3DiTModel"]
        Forward["forward(hidden_states, timestep)"]
    end

    Pipe -- "calls" --> ST
    ST -- "computes shifted sigmas" --> Sched
    StepLoop -- "current t" --> StepFunc
    StepFunc -- "updates latents" --> StepLoop
    StepLoop -- "noisy_latents + t" --> Forward
    Forward -- "velocity (pred)" --> StepFunc

    style Sched stroke-width:2px
    style DiT stroke-width:2px
```
Sources: [minimax_h3/schedulers/scheduling_minimax_h3.py:50-130](), [minimax_h3/pipelines/pipeline_minimax_h3.py:520-560]()

## Mathematical Implementation

The scheduler implements the shift using the following logic for sigmas:

1.  A linear sequence of timesteps is generated.
2.  The sigmas are calculated as:
    `sigmas = (shift * timesteps) / (1 + (shift - 1) * timesteps)`
3.  For MiniMax-H3, this calculation is performed in the `set_timesteps` method [minimax_h3/schedulers/scheduling_minimax_h3.py:79-88]().

### Sigmas in Code
The implementation of the shift calculation can be found in the `set_timesteps` function:

[minimax_h3/schedulers/scheduling_minimax_h3.py:79-88]()

```python
# Conceptual logic from the codebase
timesteps = np.linspace(1, 0, num_inference_steps)
sigmas = (shift * timesteps) / (1 + (shift - 1) * timesteps)
```

### Modality-Specific Sigma Scaling
The system manages the multi-modal nature of the latents by applying the `sigma_shift_scales` within the `MiniMaxH3Pipeline`. The scheduler itself provides the base sigmas, but the pipeline ensures the `sigma_shift_scales` (e.g., `12.0` for video, `3.0` for audio) are correctly mapped to the respective indices in the unified latent sequence.

```mermaid
graph LR
    subgraph "Input Processing"
        V_Latents["Video Latents"]
        A_Latents["Audio Latents"]
    end

    subgraph "Scheduler Logic"
        BaseShift["Base Shift (1.0)"]
        VSchedule["Video Schedule (Shift=12.0)"]
        ASchedule["Audio Schedule (Shift=3.0)"]
    end

    subgraph "Unified Sequence"
        TransformerInput["Transformer Latent Sequence"]
    end

    V_Latents --> VSchedule
    A_Latents --> ASchedule
    VSchedule --> TransformerInput
    ASchedule --> TransformerInput
```

Sources: [minimax_h3/schedulers/scheduling_minimax_h3.py:70-95](), [minimax_h3/pipelines/pipeline_minimax_h3.py:530-545]()

---

# Page: Checkpoint Partitions

# Checkpoint Partitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [README.md](README.md)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [requirements.txt](requirements.txt)

</details>



The MiniMax-H3 system is distributed across two self-contained model checkpoint partitions: **FL2VA** (First-and-Last-to-Video-Audio) and **Ref2VA** (Reference-to-Video-Audio). Each partition is organized as a complete, independent directory structure compatible with the `diffusers` library, wired together by a `model_index.json` file that maps components to the `MiniMaxH3Pipeline` [README.md:66-75]().

## Partition Architecture

Both partitions share a standardized directory structure. This modularity allows the `MiniMaxH3Pipeline` to dynamically load the specific transformer weights, VAEs, and text encoders required for different generation tasks [README.md:80-86]().

### Common Directory Structure
Regardless of the partition, the following subdirectories are present:
*   `audio_vae`: Contains the `DacAudioVAE` implementation, combining a waveform encoder and a BigVGAN decoder [FL2VA/audio_vae/dac_audio_vae.py:134-146]().
*   `video_vae`: The `MiniMaxH3VideoVAE` for spatial-temporal video compression.
*   `transformer`: The 33B-parameter `MiniMaxH3DiTModel`.
*   `text_encoder`: The Qwen3-VL-32B based multimodal encoder [requirements.txt:20-23]().
*   `processor` & `tokenizer`: Multimodal signal processing and `Qwen2TokenizerFast` tokenization.
*   `scheduler`: Diffusion noise schedules (e.g., `MiniMaxH3Scheduler`).

### Wiring via model_index.json
The `model_index.json` file serves as the entry point for the `diffusers` library. It defines the `_class_name` (typically `MiniMaxH3Pipeline`) and specifies which local subdirectories correspond to which pipeline components, enabling loading via `ModularPipeline.from_pretrained` [README.md:80-86]().

Sources: [README.md:66-86](), [FL2VA/audio_vae/dac_audio_vae.py:134-146](), [requirements.txt:20-23]()

## Code-to-System Mapping

The following diagrams illustrate how the logical checkpoint partitions map to the underlying class structures and file organization within the codebase.

### Pipeline Component Resolution
This diagram shows how the `MiniMaxH3Pipeline` acts as the orchestrator for the components defined in a checkpoint partition.

```mermaid
graph TD
    subgraph "Checkpoint Directory (FL2VA or Ref2VA)"
        MI["model_index.json"]
        T_DIR["/transformer"]
        V_DIR["/video_vae"]
        A_DIR["/audio_vae"]
        E_DIR["/text_encoder"]
    end

    subgraph "Code Entity Space (MiniMax-H3)"
        Pipe["MiniMaxH3Pipeline"]
        DiT["MiniMaxH3DiTModel"]
        VVAE["MiniMaxH3VideoVAE"]
        AVAE["DacAudioVAE"]
        Enc["MiniMaxH3Qwen3VLHFEncoder"]
    end

    MI -- "defines class" --> Pipe
    T_DIR -- "loads into" --> DiT
    V_DIR -- "loads into" --> VVAE
    A_DIR -- "loads into" --> AVAE
    E_DIR -- "loads into" --> Enc
    
    Pipe -- "owns" --> DiT
    Pipe -- "owns" --> VVAE
    Pipe -- "owns" --> AVAE
    Pipe -- "owns" --> Enc
```
Sources: [README.md:80-86](), [FL2VA/audio_vae/dac_audio_vae.py:134-146]()

### Multimodal Input Routing
This diagram bridges the Natural Language "Task Space" to the "Code Execution Space" based on the active partition and deployment configuration.

```mermaid
graph LR
    subgraph "Natural Language Space"
        T2VA["Text-to-Video"]
        FL2VA_Task["First/Last Frame to Video"]
        Ref2VA_Task["Multi-Reference Video"]
    end

    subgraph "Code Entity Space"
        FL_Part["H3-Base-FL2VA"]
        Ref_Part["H3-Base-Ref2VA"]
        SGL["sglang serve --model-variant"]
    end

    T2VA --> FL_Part
    FL2VA_Task --> FL_Part
    Ref2VA_Task --> Ref_Part

    FL_Part --> SGL
    Ref_Part --> SGL
```
Sources: [README.md:80-86]()

## FL2VA Partition

The **FL2VA** (First-and-Last-frame mode) partition is optimized for generating video sequences based on minimal visual anchoring. It supports:
*   **Text-to-Video (T2VA):** Zero image inputs.
*   **I2VA:** Single image input (first or last frame).
*   **FL2VA:** Two image inputs (both first and last frames).

This partition is the default for standard 768p generation where the user provides a prompt and optional start/end frames to guide the motion [README.md:84]().

For technical details on loading and task specifications, see [FL2VA Partition](#3.1).

Sources: [README.md:84]()

## Ref2VA Partition

The **Ref2VA** (Omni-reference mode) partition is a specialized variant designed for complex multimodal context understanding. It allows for high-density reference inputs, supporting up to 12 mixed multimodal files [README.md:85]().

**Supported Reference Limits:**
*   **Images:** Up to 9 images.
*   **Videos:** Up to 3 clips (2–15s each).
*   **Audio:** Up to 3 clips (total duration ≤ 15s).

This partition uses the same 33B transformer architecture but is weighted to prioritize the relationship between multiple disparate reference points and the final output [README.md:85]().

For technical details on reference packing and mixed-input generation, see [Ref2VA Partition](#3.2).

Sources: [README.md:85]()

---

# Page: FL2VA Partition

# FL2VA Partition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [FL2VA/audio_vae/dac_utils.py](FL2VA/audio_vae/dac_utils.py)
- [README.md](README.md)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [Ref2VA/audio_vae/dac_utils.py](Ref2VA/audio_vae/dac_utils.py)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [requirements.txt](requirements.txt)

</details>



The **FL2VA Partition** is a self-contained model directory within the MiniMax-H3 system designed for text-to-video and image-conditioned video generation. It supports zero, one, or two input images to facilitate **T2VA** (Text-to-Video-Audio), **I2VA** (Image-to-Video-Audio), and **FL2VA** (First-and-Last-frame-to-Video-Audio) tasks [README.md:82-84]().

## Directory Structure and Configuration

The FL2VA partition follows a modular structure compatible with the `diffusers` library, where each subcomponent is stored in its own subdirectory. The wiring of these components is defined in the `model_index.json` file [README.md:144-147]().

### Component Layout
| Subdirectory | Role | Implementation |
| :--- | :--- | :--- |
| `transformer` | Diffusion backbone | `MiniMaxH3DiTModel` [README.md:148-150]() |
| `video_vae` | Visual latent space | `AutoencoderKLMiniMaxH3` [README.md:154-156]() |
| `audio_vae` | Audio latent space | `AutoencoderKLMiniMaxH3Audio` [FL2VA/audio_vae/dac_audio_vae.py:134-146]() |
| `text_encoder` | Multimodal conditioning | `MiniMaxH3Qwen3VLHFEncoder` [README.md:151-153]() |
| `tokenizer` | Text processing | `Qwen2TokenizerFast` [README.md:151-153]() |
| `processor` | Multimodal preprocessing | `Qwen3VLProcessor` [README.md:151-153]() |
| `scheduler` | Denoising logic | `MiniMaxH3Scheduler` [README.md:157-159]() |

### model_index.json
The `model_index.json` identifies this directory as the `fl2va` partition and lists the supported generation tasks: `t2va` and `fl2va` [README.md:82-84](). It maps the subdirectories to specific class types, enabling the `MiniMaxH3Pipeline` to instantiate the correct architecture for inference.

**Sources:** [README.md:82-84](), [README.md:144-159](), [FL2VA/audio_vae/dac_audio_vae.py:134-146]()

## Data Flow: T2VA and FL2VA

The FL2VA partition processes inputs through a unified multimodal sequence. Whether the input is purely text (T2VA) or includes keyframes (I2VA/FL2VA), the system converts all modalities into a shared latent space for the H3-Omni-Transformer [README.md:66-68]().

### Pipeline Execution Flow
1.  **Preprocessing:** The `processor` handles text prompts and optional images, converting them into tokens and visual features [README.md:151-153]().
2.  **Encoding:** The `text_encoder` (Qwen3-VL-32B) processes the multimodal sequence, extracting hidden states from the 50th layer for conditioning [README.md:151-153]().
3.  **Latent Initialization:**
    *   For **T2VA**, the visual latents are initialized as pure noise.
    *   For **FL2VA**, the provided first and last frames are encoded by the `video_vae` and placed at the temporal boundaries of the latent sequence [README.md:84]().
4.  **Diffusion:** The `transformer` (MiniMaxH3DiTModel) performs denoising over the unified sequence, modulated by AdaLN branches and MM-RoPE positional embeddings [README.md:148-150]().
5.  **Decoding:** The final latents are passed through the `video_vae` for visual reconstruction and the `audio_vae` for stereo audio generation [README.md:77]().

### Entity Mapping: Natural Language to Code
The following diagram bridges the conceptual generation tasks to the specific code entities responsible for executing them within the FL2VA partition.

**FL2VA Logic and Component Association**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        T2VA["Text-to-Video Task"]
        I2VA["Image-to-Video Task"]
        FL2VA_Task["First-and-Last-Frame Task"]
    end

    subgraph "Code_Entity_Space_FL2VA_Partition"
        Pipeline["MiniMaxH3Pipeline"]
        Transformer["MiniMaxH3DiTModel_transformer"]
        VideoVAE["AutoencoderKLMiniMaxH3_video_vae"]
        AudioVAE["DacAudioVAE_audio_vae"]
        TextEnc["MiniMaxH3Qwen3VLHFEncoder_text_encoder"]
    end

    T2VA --> Pipeline
    I2VA --> Pipeline
    FL2VA_Task --> Pipeline

    Pipeline --> TextEnc
    Pipeline --> Transformer
    Transformer --> VideoVAE
    Transformer --> AudioVAE
```
**Sources:** [README.md:82-84](), [FL2VA/audio_vae/dac_audio_vae.py:134-146]()

## Audio VAE Implementation

The `audio_vae` in the FL2VA partition uses a DAC-lineage architecture consisting of a waveform encoder and a BigVGAN decoder [FL2VA/audio_vae/dac_audio_vae.py:2]().

*   **Encoder:** Downsamples the 32 kHz audio into a latent representation with a 40 Hz rate [FL2VA/audio_vae/dac_audio_vae.py:162-163](). It uses `WNConv1d` (Weight Normalized Convolution) and `Snake1d` activation functions [FL2VA/audio_vae/dac_audio_vae.py:21-40]().
*   **Decoder:** A `BigVGAN` implementation that reconstructs the audio waveform from latents [FL2VA/audio_vae/dac_audio_vae.py:176-200]().
*   **Initialization:** Weights are initialized using `init_weights`, which specifically handles the `weight_g` and `weight_v` parameters of the `weight_norm` layers [FL2VA/audio_vae/dac_utils.py:5-26]().

**Sources:** [FL2VA/audio_vae/dac_audio_vae.py:1-204](), [FL2VA/audio_vae/dac_utils.py:1-29]()

## Loading the Pipeline

To load the FL2VA partition for local inference, the `MiniMaxH3Pipeline` is used. The `model-variant` flag in deployment tools like SGLang determines which partition is loaded [README.md:120-125]().

### Input Specifications for FL2VA
| Input Type | Count | Mode |
| :--- | :--- | :--- |
| Images | 0 | T2VA (Text-to-Video) [README.md:84]() |
| Images | 1 | I2VA (First-frame or Last-frame conditioning) [README.md:84]() |
| Images | 2 | FL2VA (First and Last frame conditioning) [README.md:84]() |

**Sources:** [README.md:82-84](), [README.md:120-125]()

## Technical Architecture Diagram

The diagram below illustrates the relationship between the FL2VA components during a typical generation pass.

**FL2VA Component Interaction**
```mermaid
sequenceDiagram
    participant P as Qwen3VLProcessor
    participant E as MiniMaxH3Qwen3VLHFEncoder
    participant T as MiniMaxH3DiTModel
    participant V as AutoencoderKLMiniMaxH3
    participant A as DacAudioVAE

    Note over P, E: Multimodal Input Handling
    P->>E: Processed Tokens & Image Patches
    E->>T: 50th Layer Hidden States (Conditioning)
    
    Note over T: Diffusion Denoising (768p)
    T->>V: Video Latents (f16t4d24)
    T->>A: Audio Latents (40 Hz)
    
    V->>V: ViT-based Decoding
    A->>A: BigVGAN Decoding (32kHz)
    Note right of A: Final MP4 with Stereo Audio
```
**Sources:** [README.md:75-77](), [README.md:151-156](), [FL2VA/audio_vae/dac_audio_vae.py:134-146]()

---

# Page: Ref2VA Partition

# Ref2VA Partition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [FL2VA/audio_vae/dac_utils.py](FL2VA/audio_vae/dac_utils.py)
- [README.md](README.md)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [Ref2VA/audio_vae/dac_utils.py](Ref2VA/audio_vae/dac_utils.py)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [requirements.txt](requirements.txt)

</details>



The **Ref2VA Partition** is a specialized configuration of the MiniMax-H3 system designed for **Omni-reference generation**. Unlike the [FL2VA Partition](3.1.-FL2VA-Partition), which is optimized for simple frame-based conditioning (Text-to-Video or Image-to-Video), Ref2VA enables the model to process up to 12 mixed multimodal inputs (images, videos, and audio) to guide the generation process [README.md:85-87]().

## Directory Structure

The Ref2VA checkpoint is organized into a self-contained directory structure compatible with the `diffusers` library. It includes a `model_index.json` that defines the pipeline components and task mapping [README.md:90-124]().

### model_index.json
The `model_index.json` file identifies the partition as `ref2va` and specifies the supported tasks [README.md:85-87]().

| Key | Value | Description |
|---|---|---|
| `_class_name` | `MiniMaxH3Pipeline` | The unified pipeline class for H3 [README.md:123-124]() |
| `partition` | `ref2va` | Identifies the omni-reference weight set |
| `tasks` | `["ref2va"]` | Supported generation mode |

### Component Subdirectories
The partition directory contains the following essential sub-modules:
*   **`audio_vae`**: The `MiniMaxH3AudioVAE` (implemented as `DacAudioVAE`) for 32 kHz stereo audio [README.md:77-77](), [Ref2VA/audio_vae/dac_audio_vae.py:134-146]().
*   **`processor`**: The `Qwen3VLProcessor` for handling multimodal inputs [README.md:118-119]().
*   **`text_encoder`**: The `MiniMaxH3Qwen3VLHFEncoder` based on Qwen3-VL-32B [README.md:112-113]().
*   **`tokenizer`**: `Qwen2TokenizerFast` [README.md:115-116]().
*   **`transformer`**: The `MiniMaxH3DiTModel` with Ref2VA-specific weights [README.md:92-93]().
*   **`video_vae`**: The `MiniMaxH3VideoVAE` (f16t4d24) [README.md:98-99]().
*   **`scheduler`**: The `MiniMaxH3Scheduler` with `sigma_shift_scale` optimized for Ref2VA.

**Sources:** [README.md:66-124](), [Ref2VA/audio_vae/dac_audio_vae.py:134-146]()

---

## Omni-Reference Input Specifications

The Ref2VA partition supports a high degree of flexibility in input conditioning. Users can provide a mix of modalities, provided the total number of files does not exceed 12 [README.md:85-87]().

### Supported Input Constraints
| Input Type | Max Quantity | Duration Constraints |
|---|---|---|
| **Images** | ≤ 9 | N/A |
| **Videos** | ≤ 3 | 2–15s per clip; Total ≤ 15s |
| **Audio** | ≤ 3 | 2–15s per clip; Total ≤ 15s; Must accompany visual input |
| **Total Files** | **≤ 12** | Combined across all types |

**Sources:** [README.md:85-87]()

---

## Implementation and Data Flow

The Ref2VA pipeline utilizes the `MiniMaxH3Qwen3VLHFEncoder` to project multimodal references into a shared latent space. The `MiniMaxH3DiTModel` then attends to these references alongside the text prompt during the diffusion process.

### System to Code Entity Mapping: Reference Processing

The following diagram bridges the conceptual "Reference Input" to the specific code entities responsible for processing them within the Ref2VA partition.

"Reference Processing Flow"
```mermaid
graph TD
    subgraph "Natural Language & Input Space"
        Input["Multimodal Inputs (Images/Videos/Audio)"]
        Prompt["Text Prompt (Ref-en Guide)"]
    end

    subgraph "Code Entity Space (Ref2VA Partition)"
        Proc["Qwen3VLProcessor"]
        Enc["MiniMaxH3Qwen3VLHFEncoder"]
        DiT["MiniMaxH3DiTModel (Ref2VA Weights)"]
        Sched["MiniMaxH3Scheduler (Ref2VA Shift)"]
    end

    Input --> Proc
    Prompt --> Proc
    Proc --> Enc
    Enc -->|"Hidden States (Layer 50)"| DiT
    Sched -->|"Sigma Shift"| DiT
    DiT -->|"Denoised Latents"| Out["Final 768p Video/Audio"]
```
**Sources:** [README.md:85-93](), [README.md:112-119]()

---

## Loading the Pipeline

The pipeline is loaded using the `MiniMaxH3Pipeline` class. When pointing to the Ref2VA partition, the `from_pretrained` method automatically detects the configuration from `model_index.json`.

### Inference Workflow
1.  **Context-IR**: The raw instructions are processed by the `h3-prompt-writing` skill (using the `ref-en.txt` guide) to create a structured reference representation [README.md:35-35]().
2.  **Base Generation**: The Ref2VA partition generates the 768p base video and audio [README.md:85-87]().
3.  **Refinement**: If 2K resolution is required, the output is passed to `H3-Regenerate-2K` [README.md:75-75]().

### Data Flow Architecture

"Ref2VA Data Flow"
```mermaid
graph LR
    subgraph "Input Stage"
        Refs["Reference Files (Up to 12)"]
        Text["Context-IR Prompt"]
    end

    subgraph "MiniMaxH3Pipeline (Ref2VA)"
        direction TB
        VVAE["MiniMaxH3VideoVAE"]
        AVAE["DacAudioVAE"]
        Trans["MiniMaxH3DiTModel"]
    end

    Refs --> VVAE
    Refs --> AVAE
    Text --> Trans
    VVAE -->|"Visual Latents"| Trans
    AVAE -->|"Audio Latents"| Trans
    Trans -->|"Denoised Sequence"| Res["768p Omni-Modal Output"]
```
**Sources:** [README.md:85-87](), [README.md:92-105](), [Ref2VA/audio_vae/dac_audio_vae.py:134-146](), [README.md:123-124]()

---

## Key Differences from FL2VA
*   **Input Flexibility**: FL2VA is restricted to 0-2 images (first/last frame) [README.md:84-84](), whereas Ref2VA supports complex video and audio references [README.md:85-87]().
*   **Prompting**: Ref2VA requires prompts following the `ref-en.txt` guide, which includes specific logic for reference frame alignment and multimodal coordination [README.md:35-35]().
*   **Scheduler Tuning**: The `MiniMaxH3Scheduler` within this partition uses different `sigma_shift_scales` (shift=12.0 for video, shift=3.0 for audio) to account for the increased complexity of the conditioning signals.

**Sources:** [README.md:35-35](), [README.md:84-87]()

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



MiniMax-H3 is designed for versatile deployment across local hardware, hosted cloud environments, and third-party creative suites. The system supports high-throughput local serving via **SGLang**, production-grade generation via the **MiniMax Open Platform**, and modular integration through **Diffusers** and **ComfyUI**.

## Deployment Patterns

The inference workflow typically follows the three-stage generation pipeline:
1.  **Instruction Refinement**: Expanding user prompts via `H3-Context-IR` [README.md:90]().
2.  **Base Generation**: Producing 768p video/audio using the `H3-Base` transformer (FL2VA or Ref2VA) [README.md:91]().
3.  **Upscaling**: Enhancing the base output to 2K resolution using `H3-Regenerate-2K` [README.md:92]().

### Architecture to Code Mapping
The following diagram illustrates how inference requests flow through the system components defined in the codebase.

**Inference Request Flow**
```mermaid
graph TD
    subgraph "Client Space"
        User["User Prompt / Media"]
        API_Script["examples/api_workflow.sh"]
        SGL_Client["examples/sglang_client.py"]
    end

    subgraph "Inference Frameworks"
        SGLang["SGLang Server"]
        Diffusers["Diffusers Pipeline"]
    end

    subgraph "Code Entities"
        Pipeline["MiniMaxH3Pipeline"]
        Transformer["MiniMaxH3DiTModel"]
        VVAE["MiniMaxH3VideoVAE"]
        AVAE["MiniMaxH3AudioVAE"]
    end

    User --> API_Script
    User --> SGL_Client
    SGL_Client --> SGLang
    API_Script --> Pipeline
    SGLang --> Transformer
    Diffusers --> Pipeline
    Pipeline --> Transformer
    Pipeline --> VVAE
    Pipeline --> AVAE
```
**Sources:** [README.md:80-92](), [README.md:104-107]()

---

## Local Inference with SGLang
For users with local GPU clusters, MiniMax-H3 is optimized for **SGLang**. This framework provides a high-performance REST API compatible with the system's multimodal requirements.

*   **Server Setup**: The `sglang serve` command is used to launch the model, requiring the `--model-variant` flag to specify either `fl2va` or `ref2va`.
*   **API Interface**: Supports `/v1/videos` for asynchronous task creation and polling.
*   **Key Features**: Handles complex request schemas including `conditions` (images/video/audio) and `target` specifications.

For detailed setup instructions and example scripts, see **[Local Inference with SGLang](#4.1)**.

**Sources:** [README.md:80-85](), [README.md:104-107]()

---

## MiniMax Open Platform API
The MiniMax Open Platform provides a hosted solution for users who require 2K generation without local hardware constraints. This is the primary method for accessing the `H3-Regenerate-2K` and `H3-Context-IR` modules.

| Endpoint | Purpose |
| :--- | :--- |
| `/v2/h3_context_ir` | Refines raw text into Context Intermediate Representation [README.md:90](). |
| `/v2/video_generation` | Direct generation of high-quality video (up to 2K) [README.md:57-58](). |
| `/v2/video_regeneration` | Upscales a 768p base video to 2K resolution [README.md:92](). |

For authentication details and full 2K workflow examples, see **[MiniMax Open Platform API](#4.2)**.

**Sources:** [README.md:57-58](), [README.md:90-92]()

---

## Third-Party Framework Integrations
MiniMax-H3 is built to be compatible with the broader generative AI ecosystem, leveraging standard formats like `safetensors` and `diffusers`.

*   **Diffusers**: The model can be loaded using `ModularPipeline.from_pretrained`. The `model_index.json` in each partition facilitates automatic component mapping.
*   **Custom Modules**: Due to the specialized 3D CNN and ViT architectures in the VAEs, the `trust_remote_code=True` pattern is utilized to load the custom `AutoencoderKLMiniMaxH3` and `AutoencoderKLMiniMaxH3Audio` classes.
*   **ComfyUI**: Support for node-based workflows (T2V and R2V) is available via community templates.

For integration recipes and configuration details, see **[Third-Party Framework Integrations](#4.3)**.

**Sources:** [README.md:10-15](), [README.md:104-107]()

---

## Component Association
This diagram maps the high-level deployment modules to the specific Python classes and configuration files found in the repository.

**System to Entity Mapping**
```mermaid
classDiagram
    class DeploymentModule {
        <<Interface>>
    }
    class SGLang_Server {
        +serve()
        +v1_videos()
    }
    class Diffusers_Integration {
        +MiniMaxH3Pipeline
        +model_index.json
    }
    class Custom_VAE {
        +MiniMaxH3VideoVAE
        +MiniMaxH3AudioVAE
    }
    class Transformer_Core {
        +MiniMaxH3DiTModel
    }

    DeploymentModule <|-- SGLang_Server
    DeploymentModule <|-- Diffusers_Integration
    Diffusers_Integration --> Custom_VAE : "trust_remote_code"
    Diffusers_Integration --> Transformer_Core : "loads_shards"
    SGLang_Server --> Transformer_Core : "--model-variant"
```
**Sources:** [README.md:80-85](), [README.md:104-107]()

---

# Page: Local Inference with SGLang

# Local Inference with SGLang

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/h3_direct_2k.mp4](assets/h3_direct_2k.mp4)
- [assets/h3_direct_768p.mp4](assets/h3_direct_768p.mp4)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



MiniMax-H3 supports high-performance local serving through **SGLang**, an open-source serving framework optimized for Large Language Models and Diffusion Transformers. This guide details the setup, API specifications, and reproducible scripts for deploying MiniMax-H3 on local infrastructure.

## System Overview and Serving Architecture

MiniMax-H3 is served using the `sglang serve` command, which initializes the model weights and exposes a REST API. The system utilizes a specialized model variant flag to handle the multimodal inputs required for video generation. The local server handles the orchestration between the text encoder (Qwen3-VL-32B), the DiT transformer, and the dual VAEs for video and audio.

### Serving Data Flow
The following diagram illustrates the data flow from a client request to the SGLang server and back, mapping the network boundary to the internal model components.

**Diagram: SGLang Serving Lifecycle**
```mermaid
graph TD
    subgraph Client ["Client Space"]
        A["User Script / curl"] -- "POST /v1/videos" --> B["JSON Request Body"]
    end

    subgraph SGLang ["SGLang Server Space"]
        B --> C["HTTP Server Interface"]
        C --> D["MiniMaxH3Pipeline"]
        D --> E["MiniMaxH3Qwen3VLHFEncoder"]
        D --> F["MiniMaxH3DiTModel"]
        F --> G["MiniMaxH3VideoVAE"]
        F --> H["MiniMaxH3AudioVAE"]
        G & H --> I["Tensor Computation"]
        I --> J["Task Queue / Cache"]
    end

    subgraph Retrieval ["Result Retrieval"]
        K["GET /v1/videos/{id}"] -- "Poll Status" --> J
        L["GET /v1/videos/{id}/content"] -- "Download" --> M["MP4 Output (768p)"]
    end
```
**Sources:** [README.md:80-82](), [README.md:104-109]()

## Server Initialization

To serve the model locally, use the `sglang.launch_server` entry point. The `--model-variant` flag is mandatory to distinguish between the two primary checkpoint partitions: `fl2va` (First-and-Last frame) and `ref2va` (Omni-reference).

### Command Syntax
```bash
python -m sglang.launch_server \
    --model-path /path/to/minimax-h3-checkpoints \
    --model-variant [fl2va|ref2va] \
    --host 0.0.0.0 \
    --port 30000 \
    --tp 8
```

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--model-path` | Path to the directory containing `model_index.json`. | [README.md:104-106]() |
| `--model-variant` | Specifies the generation mode (`fl2va` or `ref2va`). | [README.md:80-85]() |
| `--tp` | Tensor Parallelism degree (e.g., 8 for A100/H100 clusters). | [README.md:107]() |

**Sources:** [README.md:80-85](), [README.md:104-109]()

## API Reference: `/v1/videos`

The SGLang integration provides an OpenAI-style asynchronous API for video generation.

### 1. Create Generation Task
**Endpoint:** `POST /v1/videos`

**Request Schema:**
The request body is a JSON object defining the multimodal context. The `conditions` array is crucial for I2VA, FL2VA, and Ref2VA modes.

| Field | Type | Description |
| :--- | :--- | :--- |
| `task` | `string` | The generation mode: `t2va`, `i2va`, `fl2va`, `ref2va`. |
| `prompt` | `string` | The text instruction. For best results, use the output from Context-IR. |
| `conditions` | `array` | List of multimodal inputs (images/videos/audio URLs or base64). |
| `target` | `string` | Output format (default: `video`). |
| `seed` | `integer` | Random seed for reproducibility. |

**Sources:** [README.md:80-85](), [README.md:104-109]()

### 2. Poll Task Status
**Endpoint:** `GET /v1/videos/{task_id}`

Returns a JSON object containing the current status (`pending`, `processing`, `completed`, or `failed`).

### 3. Download Content
**Endpoint:** `GET /v1/videos/{task_id}/content`

Returns the binary stream of the generated `.mp4` file. The output features synchronized 32 kHz stereo audio and 24 FPS video at 768p resolution. [README.md:73-77]()

## Code Entity Space Mapping

The following diagram bridges the high-level API concepts to the internal classes and components defined in the MiniMax-H3 codebase.

**Diagram: API to Code Mapping**
```mermaid
classDiagram
    class REST_API {
        +POST /v1/videos
        +GET /v1/videos/content
    }
    class MiniMaxH3Pipeline {
        +__call__(prompt, conditions)
        +scheduler: MiniMaxH3Scheduler
    }
    class MiniMaxH3DiTModel {
        +forward()
        +pos_embed: MM-RoPE
        +patchify()
    }
    class MiniMaxH3VideoVAE {
        +decode(latents)
        +spatial_compression: 16x
        +temporal_compression: 4x
     class MiniMaxH3AudioVAE {
        +decode(latents)
        +sampling_rate: 32kHz
    }

    REST_API --> MiniMaxH3Pipeline : "Orchestrates"
    MiniMaxH3Pipeline --> MiniMaxH3DiTModel : "Denoising Loop"
    MiniMaxH3Pipeline --> MiniMaxH3VideoVAE : "Latent to Video Pixels"
    MiniMaxH3Pipeline --> MiniMaxH3AudioVAE : "Latent to Audio Waveform"
```
**Sources:** [README.md:67-78](), [README.md:80-85]()

## Reproducible 768p Example

For local testing, the repository provides shell scripts that demonstrate how to interact with the local SGLang server using `curl`. These scripts target the **H3-Base** stage, producing 768p resolution video. [README.md:75]()

### T2VA / FL2VA Example
Targeting the `fl2va` variant, which supports zero, one, or two input images: [README.md:84]()
```bash
# Example JSON payload for First-and-Last-frame-to-video
{
  "task": "fl2va",
  "prompt": "A transition between the two provided images",
  "conditions": [
    {"type": "image", "url": "http://assets/start.jpg"},
    {"type": "image", "url": "http://assets/end.jpg"}
  ],
  "seed": 42
}
```

### Ref2VA Example
Targeting the `ref2va` variant, supporting up to 12 mixed multimodal inputs: [README.md:85]()
```bash
# Example JSON payload for Omni-Reference
{
  "task": "ref2va",
  "prompt": "The character in the image is performing the action described in the audio",
  "conditions": [
    {"type": "image", "url": "http://assets/char_ref.jpg"},
    {"type": "audio", "url": "http://assets/action_sound.mp3"}
  ]
}
```

**Sources:** [README.md:73-77](), [README.md:80-85](), [README.md:104-109]()

---

# Page: MiniMax Open Platform API

# MiniMax Open Platform API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/i2va_direct_2k.mp4](assets/i2va_direct_2k.mp4)
- [assets/i2va_direct_768p.mp4](assets/i2va_direct_768p.mp4)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [assets/r2va_direct_2k.mp4](assets/r2va_direct_2k.mp4)
- [assets/r2va_direct_768p.mp4](assets/r2va_direct_768p.mp4)

</details>



The MiniMax Open Platform provides a hosted infrastructure for generating high-fidelity video and audio using the H3 system. It exposes endpoints for prompt refinement, base 768p generation, and high-resolution 2K upscaling. Access is managed via a standard Bearer token authentication scheme [README.md:7-7]().

## 1. API Architecture and Endpoints

The API is structured to support the three-stage H3 pipeline, allowing users to either call stages individually or chain them for 2K output.

| Endpoint | Function | Role in Pipeline |
| :--- | :--- | :--- |
| `/v2/h3_context_ir` | Context-IR Prompt Expansion | Refines raw user instructions into a detailed multimodal context [README.md:89-89](). |
| `/v2/video_generation` | 768p / 2K Generation | Produces base 768p video or direct 2K video depending on parameters [README.md:90-90](). |
| `/v2/video_regeneration` | 2K Upscaling | Performs in-context upscaling from a 768p base video to 2K resolution [README.md:91-91](). |

### Authentication
All requests must include an `Authorization` header with a valid API key:
`Authorization: Bearer {minimax_api_key}` [README.md:7-7]().

### Sources
- [README.md:7-7]()
- [README.md:89-91]()

## 2. Context-IR Prompt Expansion (`/v2/h3_context_ir`)

The **H3-Context-IR** module is critical for translating complex multimodal instructions into a format the H3-Base model can process effectively [README.md:89-89](). It acts as the "Instruction Refinement" stage, ensuring the diffusion model receives highly descriptive semantic cues.

### Request Schema
The request typically includes the raw prompt and references to multimodal inputs (images, audio, or video).
*   **Prompt**: Natural language description.
*   **Multimodal Context**: Up to 12 mixed inputs, including up to 9 images or 3 video clips [README.md:85-85]().

### System Data Flow: NL to Context-IR
The following diagram illustrates how the API bridges Natural Language Space to the structured internal representation used by the transformer.

**Diagram: Context-IR Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Text Prompt"]
        UserRefs["Multimodal References (Images/Audio)"]
    end

    subgraph "API Entity Space"
        IR_Endpoint["/v2/h3_context_ir"]
        H3_Context_IR["H3-Context-IR Module"]
        Refiner["MiniMaxH3DiTModel Token Refiner"]
    end

    UserPrompt --> IR_Endpoint
    UserRefs --> IR_Endpoint
    IR_Endpoint --> H3_Context_IR
    H3_Context_IR --> Refiner
    Refiner --> StructuredContext["Context Intermediate Representation"]
```

### Sources
- [README.md:85-85]()
- [README.md:89-89]()

## 3. Video Generation and 2K Workflow

The API supports two primary paths for high-resolution output: Direct 2K generation and a two-stage 768p-to-2K regeneration process [README.md:75-75]().

### 3.1. H3-Base Generation (`/v2/video_generation`)
Generates video with native 32 kHz stereo audio [README.md:77-77]().
*   **Resolution**: Default shorter side is 768 pixels [README.md:75-75]().
*   **Duration**: 4–15 seconds [README.md:73-73]().
*   **Frame Rate**: 24 FPS [README.md:76-76]().

### 3.2. H3-Regenerate-2K (`/v2/video_regeneration`)
This endpoint implements the in-context high-resolution upscaling. It requires the original context and the 768p video generated in the previous step [README.md:91-91]().

**Diagram: 2K Regeneration Workflow**
```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant API as "MiniMax Open Platform"
    participant Base as "H3-Base (768p)"
    participant Regen as "H3-Regenerate-2K"

    App->>API: POST /v2/video_generation (Prompt + Refs)
    API->>Base: Process Diffusion (MiniMaxH3Scheduler)
    Base-->>API: 768p Video Latents (VideoVAE)
    API-->>App: Task ID / 768p Video URL

    App->>API: POST /v2/video_regeneration (768p URL + Context)
    API->>Regen: In-Context Upscaling (Ref2VA Partition)
    Regen-->>API: 2K Video Asset
    API-->>App: Final 2K Video
```

### Sources
- [README.md:73-77]()
- [README.md:90-91]()

## 4. Input Specifications and Task Modes

The API behavior changes based on the number and type of provided files, mapping to specific model partitions.

### Task Mode Mapping
| Mode | Files Provided | Model Partition |
| :--- | :--- | :--- |
| **T2VA** | 0 images | H3-Base-FL2VA [README.md:84-84]() |
| **I2VA** | 1 image (First or Last) | H3-Base-FL2VA [README.md:84-84]() |
| **FL2VA** | 2 images (First and Last) | H3-Base-FL2VA [README.md:84-84]() |
| **Ref2VA** | 1-12 mixed files (Images/Video/Audio) | H3-Base-Ref2VA [README.md:85-85]() |

### Constraints
*   **Video References**: ≤ 3 clips, 2–15s each, total ≤ 15s [README.md:85-85]().
*   **Audio References**: Must be accompanied by image/video; ≤ 3 clips, total ≤ 15s [README.md:85-85]().
*   **Languages**: Stable support for 11 languages including Chinese, English, French, and Japanese [README.md:78-78]().

### Sources
- [README.md:78-78]()
- [README.md:84-85]()

## 5. Implementation Reference: Shell Workflow

For developers implementing the full 2K pipeline, the workflow follows a sequential polling pattern.

1.  **Refine**: Send raw prompt to `/v2/h3_context_ir`.
2.  **Generate 768p**: Send the refined context to `/v2/video_generation`.
3.  **Upscale**: Once the 768p video is ready, send its URL and the original refined context to `/v2/video_regeneration`.

This multi-stage process ensures that the high-resolution regeneration stage has access to the full temporal and semantic context of the base generation [README.md:91-91]().

### Sources
- [README.md:89-91]()

---

# Page: Third-Party Framework Integrations

# Third-Party Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



The MiniMax-H3 system is designed for broad compatibility with the generative AI ecosystem. By leveraging the `diffusers` library's modular pipeline architecture and the `trust_remote_code` pattern for custom modules, H3 can be integrated into diverse workflows including standard Hugging Face scripts, vLLM for high-throughput serving, and node-based interfaces like ComfyUI.

## Diffusers Integration

MiniMax-H3 utilizes the `diffusers` library as its primary loading mechanism. The repository implements a `MiniMaxH3Pipeline` that manages the orchestration between the text encoder, the dual VAEs (Video and Audio), and the Omni-Transformer.

### The model_index.json Entry Point
Each checkpoint partition (FL2VA and Ref2VA) contains a `model_index.json` file. This file is the manifest that allows `diffusers` to automatically map subdirectories to their respective classes [README.md:94-96]().

| Component | Class Name | Role |
| :--- | :--- | :--- |
| `audio_vae` | `AutoencoderKLMiniMaxH3Audio` | Decodes 32kHz stereo audio from latents [README.md:120-122]() |
| `video_vae` | `AutoencoderKLMiniMaxH3` | Decodes 768p/2K video from latents [README.md:120-122]() |
| `transformer` | `MiniMaxH3DiTModel` | The 33B parameter single-stream DiT [README.md:118-122]() |
| `text_encoder` | `MiniMaxH3Qwen3VLHFEncoder` | Multimodal text/vision encoder based on Qwen3-VL-32B [README.md:126-128]() |
| `scheduler` | `MiniMaxH3Scheduler` | Flow-matching scheduler with sigma shifting [README.md:118-120]() |

### Modular Loading Pattern
To load the pipeline, users utilize the `from_pretrained` method with `trust_remote_code=True`. This is required because the H3-VisualVAE and H3-AudioVAE use custom architectures not natively in the core `diffusers` library.

**Data Flow: Loading and Initialization**
```mermaid
graph TD
    A["ModularPipeline.from_pretrained()"] --> B{"model_index.json"}
    B --> C["Load MiniMaxH3Qwen3VLHFEncoder"]
    B --> D["Load MiniMaxH3DiTModel"]
    B --> E["Load Custom VAEs"]
    E --> E1["AutoencoderKLMiniMaxH3"]
    E --> E2["AutoencoderKLMiniMaxH3Audio"]
    C & D & E1 & E2 --> F["MiniMaxH3Pipeline Instance"]
```
*Sources: [README.md:112-122]()*

## vLLM and SGLang Serving

For production deployment, H3 supports high-performance kernels via `vLLM` and `SGLang`. The system utilizes a unified multimodal sequence packing strategy, allowing it to process mixed inputs (images, videos, audio) as a single stream of tokens [README.md:118-122]().

### Key Serving Features
*   **Custom Kernels:** The `MiniMaxH3DiTModel` is optimized for `vLLM` recipes, particularly the `AdaLN` (Adaptive Layer Norm) modulation branches and native sparse attention support [README.md:124-124]().
*   **SGLang Deployment:** The system is served locally using `sglang serve`. The engine uses a specific `--model-variant` flag to distinguish between the `fl2va` and `ref2va` partitions [README.md:84-85]().

**Entity Mapping: SGLang to Code**
```mermaid
graph LR
    subgraph "SGLang Service"
        CMD["sglang serve"]
        API["/v1/videos"]
    end

    subgraph "Code Entities"
        PIPE["MiniMaxH3Pipeline"]
        TRANS["MiniMaxH3DiTModel"]
        PROC["Qwen3VLProcessor"]
    end

    CMD -- "loads variant" --> PIPE
    API -- "triggers" --> PROC
    PROC -- "encodes to" --> TRANS
```
*Sources: [README.md:84-92](), [README.md:112-122]()*

## ComfyUI Integration

MiniMax-H3 provides templates for ComfyUI, enabling node-based visual programming for complex video generation tasks.

### Supported Templates
1.  **T2V (Text-to-Video):** Uses the `FL2VA` partition with zero image inputs [README.md:84-84]().
2.  **R2V (Reference-to-Video):** Utilizes the `Ref2VA` partition to handle up to 12 mixed multimodal inputs including images, videos, and audio [README.md:85-85]().

### Custom Node Implementation
The integration relies on the `Qwen3VLProcessor` to handle the complex patchification and multimodal padding required before the tokens reach the `H3-Omni-Transformer` [README.md:118-122]().

| Feature | ComfyUI Implementation | H3 Code Reference |
| :--- | :--- | :--- |
| **Multimodal Inputs** | Image/Video/Audio Nodes | `Qwen3VLProcessor` [README.md:126-130]() |
| **VAE Decoding** | VAE Decode Node | `AutoencoderKLMiniMaxH3` [README.md:120-122]() |
| **Sampling** | KSampler (Custom) | `MiniMaxH3Scheduler` [README.md:118-120]() |

## Trust Remote Code Pattern

Because H3 introduces the `f16t4d24` VAE (spatial 16x, temporal 4x compression), the `AutoencoderKLMiniMaxH3` class is not a standard part of the `diffusers` library [README.md:75-75]().

### Implementation Detail
The `video_vae/config.json` includes an `auto_map` field that points to the local modeling files. When `trust_remote_code=True` is passed to the loader, `diffusers` dynamically imports the H3-specific VAE logic, including:
*   **3D CNN Encoder:** Handles the initial temporal-spatial downsampling [README.md:120-120]().
*   **ViT-based Decoder:** Uses a transformer-based architecture for high-fidelity reconstruction [README.md:120-120]().

*Sources: [README.md:112-122](), [README.md:126-130]()*

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-lock.json](skills-lock.json)
- [skills/README.md](skills/README.md)
- [skills/music-video-subtitle-generator/SKILL.cn.md](skills/music-video-subtitle-generator/SKILL.cn.md)
- [skills/music-video-subtitle-generator/meta.yaml](skills/music-video-subtitle-generator/meta.yaml)

</details>



The MiniMax-H3 Skills system is a framework designed to bridge the gap between raw multimodal model capabilities and production-ready creative workflows. It consists of structured prompt engineering templates and specialized style generators that allow Large Language Models (LLMs) to act as expert directors and prompt engineers for the H3-Omni-Transformer.

The system is distributed as a collection of installable skill modules that define persona behaviors, output schemas, and production steps [skills/README.md:1-10](). Each skill is defined by a `SKILL.md` (instructions) and a `meta.yaml` (metadata) [skills/music-video-subtitle-generator/meta.yaml:1-19]().

## Skill Installation and Management

Skills are managed via the `@vercel-labs/skills` CLI, which allows developers to install, list, and update specific prompt-writing capabilities directly into their agentic workflows [skills/README.md:11-22](). The repository tracks installed versions via a `skills-lock.json` file [skills-lock.json:1-11]().

| Action | Command |
| :--- | :--- |
| **List Available Skills** | `npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --list` |
| **Install All Skills** | `npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill '*'` |
| **Install Core Prompting** | `npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing` |

**Sources:**
- [skills/README.md:11-22]()
- [skills-lock.json:1-11]()

## The Skills Architecture

The Skills system maps high-level "Natural Language" creative intent to specific "Code Entities" and model input structures required by the `MiniMaxH3Pipeline`.

### Creative Intent to Code Entity Mapping

This diagram illustrates how a user's abstract request is transformed by the Skills framework into the specific YAML and text structures consumed by the H3 inference API.

**Skill Transformation Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Creative Intent (e.g., 'Make a 3D short')"]
        StyleMeta["meta.yaml (Style Constraints)"]
    end

    subgraph "Skill Entity Space"
        SkillMD["SKILL.md (System Instructions)"]
        PromptWriting["h3-prompt-writing skill"]
        RefGuides["references/base-en.txt & ref-en.txt"]
    end

    subgraph "Code Entity Space (H3 Pipeline)"
        IntegratedDesc["integrated_multimodal_description"]
        Soundscape["overall_soundscape"]
        NonDiegetic["non_diegetic_music"]
        Pipeline["MiniMaxH3Pipeline"]
    end

    UserIntent --> SkillMD
    StyleMeta --> SkillMD
    SkillMD --> PromptWriting
    PromptWriting --> RefGuides
    RefGuides --> IntegratedDesc
    RefGuides --> Soundscape
    RefGuides --> NonDiegetic
    IntegratedDesc --> Pipeline
    Soundscape --> Pipeline
    NonDiegetic --> Pipeline
```

**Sources:**
- [skills/README.md:26-34]()
- [skills/music-video-subtitle-generator/SKILL.cn.md:143-163]()

## Core Prompt Engineering Skill

The foundational skill in the system is `h3-prompt-writing`. This skill transforms multimodal requests into the highly structured format required for H3's two primary pipeline partitions: the **Base Pipeline** (T2VA, I2VA, FL2VA, L2VA) and the **Reference Pipeline** (Ref2VA) [skills/README.md:30-34]().

It enforces a specific output schema containing:
*   **Integrated Multimodal Description:** Detailed visual and temporal instructions.
*   **Overall Soundscape:** Diegetic sound effects and environment audio.
*   **Non-diegetic Music:** Background music and emotional scoring.

For details, see [h3-prompt-writing: Core Prompt Engineering Skill](#5.1).

**Sources:**
- [skills/README.md:26-34]()

## Specialized Style Generator Skills

MiniMax-H3 includes eight specialized skills designed for specific production niches. These skills encapsulate end-to-end workflows, including shot planning, character consistency, and style-specific constraints [skills/README.md:3-8](). For example, the `music-video-subtitle-generator` includes a "Natural Stitching Protocol" to handle videos longer than the 15-second model limit by aligning shots to a `Master Audio` track [skills/music-video-subtitle-generator/SKILL.cn.md:171-189]().

### Style Catalog

| Skill Name | Primary Use Case | Key Features |
| :--- | :--- | :--- |
| **3D Animation Short** | Narrative storytelling | Character/Environment cards, shot planning [skills/README.md:45-53](). |
| **Minimalist Product Ad** | E-commerce | Beat-synced typography, polished camera language [skills/README.md:35-43](). |
| **Papercraft Stop-Motion** | Educational explainers | Tactile diorama sets, visual metaphors [skills/README.md:55-63](). |
| **Brand Promo Video** | Marketing | Asset provenance, narrative direction selection [skills/README.md:65-73](). |
| **Music Video Subtitle** | Social Media/MVs | Beat-reactive spatial typography, Multi-Shot stitching [skills/README.md:75-85](). |
| **Co-op Game Intro** | Game concepts | UI-copy, character player cards, menu motion [skills/README.md:87-95](). |
| **Paper Collage Explainer** | B-roll / Viewpoints | Halftone stills, tactile sound effects [skills/README.md:97-105](). |
| **Handdrawn Live Video** | Artistic content | Visual continuity for hand-drawn styles [skills/README.md:107-109](). |

For details, see [Specialized Style Generator Skills](#5.2).

### Skill Execution Flow

The following diagram bridges the "Natural Language" production stages defined in the style skills to the "Code Entity" components of the repository.

**Style Production to Code Bridge**
```mermaid
graph LR
    subgraph "Natural Language Production"
        Brief["Project Brief / Creative Contract"]
        Shotlist["Shotlist Timeline / Storyboard"]
        Checklist["Checklist (Stitching & Continuity)"]
    end

    subgraph "Code Entity Space"
        MetaYAML["meta.yaml (Skill Metadata)"]
        H3Prompt["h3-prompt-writing (Output Schema)"]
        MasterAudio["Master Audio (Global Continuity)"]
    end

    Brief --> MetaYAML
    Shotlist --> H3Prompt
    Checklist --> MasterAudio
```

**Sources:**
- [skills/README.md:3-8]()
- [skills/music-video-subtitle-generator/SKILL.cn.md:101-110]()
- [skills/music-video-subtitle-generator/SKILL.cn.md:167-170]()

---

# Page: h3-prompt-writing: Core Prompt Engineering Skill

# h3-prompt-writing: Core Prompt Engineering Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/h3-prompt-writing/SKILL.md](.agents/skills/h3-prompt-writing/SKILL.md)
- [.agents/skills/h3-prompt-writing/agents/openai.yaml](.agents/skills/h3-prompt-writing/agents/openai.yaml)
- [.agents/skills/h3-prompt-writing/references/base-en.txt](.agents/skills/h3-prompt-writing/references/base-en.txt)
- [.agents/skills/h3-prompt-writing/references/ref-en.txt](.agents/skills/h3-prompt-writing/references/ref-en.txt)
- [.claude/skills/h3-prompt-writing/SKILL.md](.claude/skills/h3-prompt-writing/SKILL.md)
- [.claude/skills/h3-prompt-writing/agents/openai.yaml](.claude/skills/h3-prompt-writing/agents/openai.yaml)
- [.claude/skills/h3-prompt-writing/references/base-en.txt](.claude/skills/h3-prompt-writing/references/base-en.txt)
- [.claude/skills/h3-prompt-writing/references/ref-en.txt](.claude/skills/h3-prompt-writing/references/ref-en.txt)
- [skills/h3-prompt-writing/SKILL.md](skills/h3-prompt-writing/SKILL.md)
- [skills/h3-prompt-writing/agents/openai.yaml](skills/h3-prompt-writing/agents/openai.yaml)
- [skills/h3-prompt-writing/references/base-en.txt](skills/h3-prompt-writing/references/base-en.txt)
- [skills/h3-prompt-writing/references/ref-en.txt](skills/h3-prompt-writing/references/ref-en.txt)

</details>



The `h3-prompt-writing` skill is the foundational prompt engineering layer of the MiniMax-H3 system. It defines the structured language used to communicate complex multimodal instructions to the H3-Omni-Transformer. This skill translates natural language requests and reference assets into a precise schema that controls visual composition, temporal alignment, camera dynamics, and synchronized audio generation.

## 1. Generation Pipelines and Base Modes

The system operates across two primary pipelines: the **Base Pipeline** (for standard generation tasks) and the **Reference Pipeline** (for complex multi-asset orchestration).

### 1.1 Base Pipeline (T2VA/I2VA/FL2VA/L2VA)
The Base Pipeline handles four core tasks defined by how they anchor the generation to specific visual frames.

| Task | Description | Logic |
| :--- | :--- | :--- |
| **T2VA** | Text-to-Video-Audio | Builds a complete timeline from text alone. |
| **I2VA** | Image-to-Video-Audio | Anchors at `0.00s` using `<Picture 1>` and develops forward. |
| **FL2VA** | First-and-Last-to-Video-Audio | Interpolates a continuous path between `<Picture 1>` (start) and `<Picture 2>` (end). |
| **L2VA** | Last-to-Video-Audio | Infers a preceding state that converges to `<Picture 1>` at the final timestamp. |

### 1.2 Reference Pipeline (Ref2VA)
The Ref2VA pipeline supports up to 12 mixed multimodal inputs. It uses a six-section schema to define subjects, analyze retention, and map complex relationships between source assets and the target output.

**Sources:** [skills/h3-prompt-writing/SKILL.md:10-20](), [skills/h3-prompt-writing/references/base-en.txt:3-9]()

---

## 2. Output Schemas

The prompt writing skill enforces two distinct output structures depending on the task complexity.

### 2.1 Three-Section Schema (Base Modes)
Used for T2VA, I2VA, FL2VA, and L2VA. It focuses on the direct execution of the audiovisual timeline.

1.  **integrated_multimodal_description**: The primary narrative body covering visuals, actions, shots, and diegetic sound.
2.  **overall_soundscape**: Summary of ambient and physical action sounds.
3.  **non_diegetic_music**: Description of background music (score).

### 2.2 Six-Section Schema (Ref2VA)
Used for full-reference mode to ensure consistency across multiple assets.

| Section | Purpose |
| :--- | :--- |
| `subject_definitions` | Defines `<Subject N>`, `<Picture N>`, `<Video N>`, and `<Audio N>`. |
| `summary` | High-level task and reference relationship summary. |
| `retention_analysis` | Detailed mapping of how source content is preserved or transformed. |
| `detailed_description` | Playback-order description of visuals, actions, and sound. |
| `overall_soundscape` | Ambient sound summary. |
| `non_diegetic_music` | Background score description. |

**Sources:** [skills/h3-prompt-writing/references/base-en.txt:36-49](), [skills/h3-prompt-writing/references/ref-en.txt:11-23]()

---

## 3. Reference Alignment and Timing Logic

For keyframe-based tasks (I2VA, FL2VA, L2VA), the prompt must begin with a specific alignment instruction that the transformer uses to anchor latent diffusion.

### 3.1 Alignment Instruction Syntax
*   **I2VA**: `For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.` [skills/h3-prompt-writing/references/base-en.txt:16-20]()
*   **FL2VA**: `How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.` [skills/h3-prompt-writing/references/base-en.txt:22-26]()
*   **L2VA**: `How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.` [skills/h3-prompt-writing/references/base-en.txt:28-32]()

### 3.2 Temporal Markers
Shots after `[Shot 1]` must include a precise timestamp in `HH:MM:SS.mmm` or `SS.mmm` format (e.g., `[Shot 2] At 00:03.500...`).

**Sources:** [skills/h3-prompt-writing/references/base-en.txt:12-34](), [skills/h3-prompt-writing/references/base-en.txt:84-90]()

---

## 4. Visual and Audio Controls

### 4.1 Camera Motion Matrix
Camera movement is described using a three-dimensional matrix: **Motion Type** + **Amplitude** + **Speed**.

| Motion Type | Examples |
| :--- | :--- |
| **Lens/Focal** | `Zoom In / Out`, `Push In / Pull Out` |
| **Pivot** | `Pan Left / Right`, `Tilt Up / Down`, `Roll Clockwise / Counterclockwise` |
| **Translation** | `Truck Left / Right`, `Pedestal Up / Down`, `Tracking Shot` |
| **Dynamic** | `Arc Shot`, `Shake Slightly / Strongly`, `POV` |

### 4.2 Speaker ID and Dialogue Tags
The system uses a strict tagging system for audio-visual synchronization:
*   **Speaker IDs**: Assigned as `(Sx)` based on the order of appearance (e.g., `(S1)`, `(S2)`). [skills/h3-prompt-writing/references/ref-en.txt:100-104]()
*   **Dialogue Tags**: Spoken lines or lyrics are wrapped in `<d>` tags (e.g., `<d>Hello world</d>`). [skills/h3-prompt-writing/references/ref-en.txt:5-9]()
*   **Scene Transitions**: The `<scenetrans>` tag is used for explicit transition descriptions.
*   **Audio Cutoff**: The `<cutoff>` tag indicates sudden sound termination.

**Sources:** [skills/h3-prompt-writing/references/base-en.txt:94-115](), [skills/h3-prompt-writing/references/ref-en.txt:5-9](), [skills/h3-prompt-writing/references/ref-en.txt:100-104]()

---

## 5. System Architecture and Data Flow

The following diagrams illustrate how natural language instructions are processed by the prompt-writing skill and mapped to the underlying code entities.

### 5.1 Data Flow: Natural Language to Prompt Schema
This diagram shows how the `h3-prompt-writing` skill processes a user request into the structured format required by the `MiniMaxH3Pipeline`.

Prompt Generation Flow
```mermaid
graph TD
    UserRequest["User Request (Text + Images/Video)"] --> Agent["OpenAI Agent (openai.yaml)"]
    Agent --> SkillLogic["h3-prompt-writing Skill"]
    
    subgraph "Skill Processing"
        ModeDetect["Task Identification (T2VA/I2VA/FL2VA/L2VA/Ref2VA)"]
        RefAlign["Reference Frame Alignment Logic"]
        SchemaGen["Schema Generator (3-section or 6-section)"]
    end
    
    SkillLogic --> ModeDetect
    ModeDetect --> RefAlign
    RefAlign --> SchemaGen
    
    SchemaGen --> FinalPrompt["Structured Prompt (integrated_multimodal_description, etc.)"]
    FinalPrompt --> Pipeline["MiniMaxH3Pipeline (inference)"]
```
**Sources:** [skills/h3-prompt-writing/SKILL.md:1-35](), [skills/h3-prompt-writing/agents/openai.yaml:1-4]()

### 5.2 Entity Mapping: Prompt Schema to Code Components
This diagram maps the sections of the generated prompt to the specific code entities in the MiniMax-H3 system that consume them.

Prompt to Code Mapping
```mermaid
graph LR
    subgraph "Prompt Sections"
        IMD["integrated_multimodal_description"]
        OSS["overall_soundscape"]
        NDM["non_diegetic_music"]
        Align["Alignment Instructions"]
    end

    subgraph "Code Entities"
        Encoder["MiniMaxH3Qwen3VLHFEncoder (Text Encoder)"]
        Transformer["MiniMaxH3DiTModel (Transformer)"]
        Scheduler["MiniMaxH3Scheduler (Diffusion Control)"]
    end

    IMD --> Encoder
    OSS --> Encoder
    NDM --> Encoder
    Align --> Scheduler
    Encoder --> Transformer
    Scheduler --> Transformer
```
**Sources:** [skills/h3-prompt-writing/references/base-en.txt:36-49](), [skills/h3-prompt-writing/references/base-en.txt:12-34]()

---

## 6. Configuration

The skill is exposed via an OpenAI-compatible agent configuration, allowing it to be integrated into automated LLM workflows for prompt expansion. The `agents/openai.yaml` file defines the interface metadata for external agent runners.

```yaml
interface:
  display_name: "MiniMax H3 Prompt Writing"
  short_description: "Write H3 base and full-reference video prompts"
  default_prompt: "Use $h3-prompt-writing to rewrite this multimodal request into a MiniMax H3 generation prompt."
```

**Sources:** [skills/h3-prompt-writing/agents/openai.yaml:1-4](), [skills/h3-prompt-writing/SKILL.md:4-5]()

---

# Page: Specialized Style Generator Skills

# Specialized Style Generator Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/3d-animation-short-generator.gif](assets/3d-animation-short-generator.gif)
- [assets/brand-promo-video-generator.gif](assets/brand-promo-video-generator.gif)
- [assets/co-op-game-intro-generator.gif](assets/co-op-game-intro-generator.gif)
- [assets/handdrawn-live-video-generator.gif](assets/handdrawn-live-video-generator.gif)
- [assets/minimalist-product-ad-generator.gif](assets/minimalist-product-ad-generator.gif)
- [assets/music-video-subtitle-generator.gif](assets/music-video-subtitle-generator.gif)
- [assets/paper-collage-explainer-generator.gif](assets/paper-collage-explainer-generator.gif)
- [assets/papercraft-stop-motion-explainer.gif](assets/papercraft-stop-motion-explainer.gif)
- [skills/3d-animation-short-generator/SKILL.md](skills/3d-animation-short-generator/SKILL.md)
- [skills/README.md](skills/README.md)
- [skills/brand-promo-video-generator/SKILL.md](skills/brand-promo-video-generator/SKILL.md)
- [skills/co-op-game-intro-generator/SKILL.md](skills/co-op-game-intro-generator/SKILL.md)
- [skills/handdrawn-live-video-generator/SKILL.md](skills/handdrawn-live-video-generator/SKILL.md)
- [skills/minimalist-product-ad-generator/SKILL.md](skills/minimalist-product-ad-generator/SKILL.md)
- [skills/music-video-subtitle-generator/SKILL.cn.md](skills/music-video-subtitle-generator/SKILL.cn.md)
- [skills/music-video-subtitle-generator/SKILL.md](skills/music-video-subtitle-generator/SKILL.md)
- [skills/music-video-subtitle-generator/meta.yaml](skills/music-video-subtitle-generator/meta.yaml)
- [skills/paper-collage-explainer-generator/SKILL.md](skills/paper-collage-explainer-generator/SKILL.md)
- [skills/papercraft-stop-motion-explainer/SKILL.md](skills/papercraft-stop-motion-explainer/SKILL.md)

</details>



The Specialized Style Generator Skills are a collection of domain-specific production workflows designed to leverage the **MiniMax-H3** multimodal generation capabilities for high-end, structured video content. Unlike the core `h3-prompt-writing` skill, these generators enforce strict visual style locks, specific production pipelines (Story → Shot Table → Storyboard → Render), and specialized prompt shaping for targeted industries such as advertising, animation, and gaming.

## 1. Overview of Specialized Skills

Each skill is implemented as a Vercel-style Skill package, defined by a `meta.yaml` for discovery and a `SKILL.md` that governs the agent's behavior, workflow gates, and prompt engineering logic [skills/3d-animation-short-generator/SKILL.md:1-6]().

### The Eight Specialized Generators

| Skill Name | Primary Use Case | Key Visual Style |
| :--- | :--- | :--- |
| **3D Animation Short** | Narrative storytelling | Pixar-inspired 3D, C4D+Octane look [skills/3d-animation-short-generator/SKILL.md:18-28]() |
| **Brand Promo Video** | Marketing & Social Media | High-end commercial, motion graphics [skills/brand-promo-video-generator/SKILL.md:3-4]() |
| **Co-op Game Intro** | Gaming cinematics | Console game menu, modern clean UI [skills/co-op-game-intro-generator/SKILL.md:37-43]() |
| **Handdrawn Live** | Artistic/Explainer | Rough glowing strokes, crayon/chalk texture [skills/handdrawn-live-video-generator/SKILL.md:21-22]() |
| **Minimalist Product Ad** | E-commerce | Apple-style, white-tech/dark rim light [skills/minimalist-product-ad-generator/SKILL.md:39-40]() |
| **Music Video Subtitle** | Lyric videos | Dynamic typography, beat-reactive spatial text [skills/music-video-subtitle-generator/SKILL.md:81-88]() |
| **Paper Collage Explainer** | Education/Tutorial | Halftone cut-outs, tactile stop-motion [skills/paper-collage-explainer-generator/SKILL.md:12-14]() |
| **Papercraft Stop-Motion** | Creative storytelling | Tactile paper models, layered diorama [skills/papercraft-stop-motion-explainer/SKILL.md:34-40]() |

**Sources:** [skills/README.md:24-108](), [skills/music-video-subtitle-generator/meta.yaml:1-19]()

---

## 2. Production Workflow & Data Flow

All specialized generators follow a standardized multi-stage pipeline to ensure character consistency and scene continuity. The workflow transitions from **Natural Language Space** (User Idea) to **Structured Code Entity Space** (Shot Tables/JSON) and finally to **Multimodal Output Space** (H3-Base/2K Videos).

### The Standardized Production Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Premise/Idea"] --> B["Project Brief (Text Node)"]
        B --> C["Story Outline (Causal Spine)"]
    end

    subgraph "Visual Asset Definition"
        C --> D["Character Cards (Ref2VA Inputs)"]
        C --> E["Environment Cards (Scene Reference)"]
    end

    subgraph "Code Entity Space (Shot Planning)"
        D & E --> F["Standardized Shot Table (6-Column Spec)"]
        F --> G["Text Storyboards (Per-Second Directives)"]
    end

    subgraph "Inference Space (H3 Pipeline)"
        G --> H["H3-Base (768p Single Shots)"]
        H --> I["H3-Regenerate-2K (Upscaling)"]
        I --> J["Final Assembly (BGM & Composite)"]
    end

    style F stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [skills/3d-animation-short-generator/SKILL.md:61-72](), [skills/papercraft-stop-motion-explainer/SKILL.md:69-82]()

---

## 3. Implementation Detail: 3D Animation Short Generator

The `3d-animation-short-generator` serves as the reference implementation for narrative workflows. It utilizes a **Global Visual Style Lock** to ensure every artifact—from character cards to final renders—maintains a cohesive "Pixar-inspired" aesthetic [skills/3d-animation-short-generator/SKILL.md:14-28]().

### Style Constraints (Meta-Prompting)
The skill injects specific technical rendering constraints into the `MiniMaxH3Pipeline`:
- **Rendering:** Pixar-inspired 3D cartoon rendering, C4D + Octane renderer look [skills/3d-animation-short-generator/SKILL.md:18]().
- **Materials:** Warm subsurface scattering (SSS) skin quality [skills/3d-animation-short-generator/SKILL.md:22]().
- **Animation:** Disney/Pixar-style character performance with "Squash and Stretch" [skills/3d-animation-short-generator/SKILL.md:23-24]().

### Model Selection Logic
The generator implements a model selection gate (Step 7) to choose between H3 and Seedance 2.0 based on task requirements [skills/3d-animation-short-generator/SKILL.md:69]().

```mermaid
graph LR
    subgraph "Model Selection Gate (Step 7)"
        direction TB
        Choice["User Choice Card"]
        Choice -- "Default" --> H3["H3 Model: Best for Design/Text/Audio"]
        Choice -- "Fallback" --> S2["Seedance 2.0: Best for Multi-shot Execution"]
    end

    H3 --> H3_Prompt["Pixar-inspired 3D cartoon, warm SSS"]
    S2 --> S2_Prompt["High-energy poses, body mechanics"]
```
**Sources:** [skills/3d-animation-short-generator/SKILL.md:12-28](), [skills/minimalist-product-ad-generator/SKILL.md:45-49]()

---

## 4. Technical Specifications for Artifacts

### 4.1. The Standardized Shot Table
The table acts as the "Source of Truth" for the `MiniMaxH3DiTModel`. It maps temporal segments to multimodal conditions [skills/3d-animation-short-generator/SKILL.md:67]().

| Column | Code/Prompt Role |
| :--- | :--- |
| **Shot #** | Sequential index for `MiniMaxH3Pipeline` assembly |
| **Shot Description** | Primary text prompt for the Transformer; includes per-second directives |
| **Audio Cues** | Guidance for the `MiniMaxH3AudioVAE` or `hub_generate_audio` |
| **Spatial Anchor Chain** | Reference frames for `Ref2VA` to maintain scene continuity |

**Sources:** [skills/3d-animation-short-generator/SKILL.md:12](), [skills/3d-animation-short-generator/SKILL.md:67]()

### 4.2. Multi-Shot Stitching Logic
For videos exceeding 15 seconds (the single-generation ceiling), the skills implement a **Natural Stitching Protocol** [skills/music-video-subtitle-generator/SKILL.md:89-99]().

1. **Master Audio Lock:** One continuous track serves as the global baseline [skills/music-video-subtitle-generator/SKILL.md:93]().
2. **Shotlist Timeline:** Split duration into 2–5 second shots mapped to audio timestamps [skills/music-video-subtitle-generator/SKILL.md:94]().
3. **Head/Tail Continuity:** Use the tail frame of Shot A as the head frame of Shot B for seamless transitions [skills/music-video-subtitle-generator/SKILL.md:95-99]().

**Sources:** [skills/music-video-subtitle-generator/SKILL.md:34](), [skills/music-video-subtitle-generator/SKILL.cn.md:171-189]()

---

## 5. Skill Configuration (meta.yaml)

Each skill uses a `meta.yaml` to define its versioning and categorization within the MiniMax Hub [skills/music-video-subtitle-generator/meta.yaml:1-19]().

```yaml
# Example from music-video-subtitle-generator/meta.yaml
display-name-zh: 音乐MV动态字幕生成器
version: 0.6.6
tag-en: "Sound & Music"
complete-tags-en:
  - "Sound & Music / Planning"
  - "Sound & Music / Creative Generation"
summary-en: "Create beat-synced MV prompts and lyric typography plans."
```
**Sources:** [skills/music-video-subtitle-generator/meta.yaml:1-14]()

---

## 6. Visual Style Catalog

The following assets demonstrate the specialized output of each generator:

| 3D Animation | Brand Promo | Co-op Game |
| :---: | :---: | :---: |
| ![3D Animation](assets/3d-animation-short-generator.gif) | ![Brand Promo](assets/brand-promo-video-generator.gif) | ![Game Intro](assets/co-op-game-intro-generator.gif) |
| **Handdrawn Live** | **Minimalist Product** | **Music Video** |
| ![Handdrawn](assets/handdrawn-live-video-generator.gif) | ![Product Ad](assets/minimalist-product-ad-generator.gif) | ![Music Video](assets/music-video-subtitle-generator.gif) |
| **Paper Collage** | **Papercraft Stop-Motion** | |
| ![Paper Collage](assets/paper-collage-explainer-generator.gif) | ![Papercraft](assets/papercraft-stop-motion-explainer.gif) | |

**Sources:** [skills/README.md:35-108](), [assets/3d-animation-short-generator.gif](), [assets/brand-promo-video-generator.gif](), [assets/co-op-game-intro-generator.gif](), [assets/handdrawn-live-video-generator.gif](), [assets/minimalist-product-ad-generator.gif](), [assets/music-video-subtitle-generator.gif](), [assets/paper-collage-explainer-generator.gif](), [assets/papercraft-stop-motion-explainer.gif]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [FL2VA/audio_vae/dac_utils.py](FL2VA/audio_vae/dac_utils.py)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [Ref2VA/audio_vae/dac_utils.py](Ref2VA/audio_vae/dac_utils.py)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [requirements.txt](requirements.txt)
- [skills/h3-prompt-writing/SKILL.md](skills/h3-prompt-writing/SKILL.md)

</details>



This page provides technical definitions for terms, acronyms, and domain concepts specific to the MiniMax-H3 codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level generative concepts and their specific implementations in the code.

## 1. Core Model Components

The MiniMax-H3 system is built upon a unified multimodal architecture. The following terms define the primary structural entities.

| Term | Definition | Implementation / Config |
|:---|:---|:---|
| **H3-Omni-Transformer** | A 33B parameter single-stream Transformer based on the Diffusion Transformer (DiT) architecture. It uses 50 layers, a `hidden_size` of 5376, and 56 attention heads. | `MiniMaxH3DiTModel` in [README.zh-CN.md:144-144]() |
| **H3-VisualVAE** | A specialized Video VAE with a 3D CNN encoder and a ViT-based decoder. It provides $16\times$ spatial and $4\times$ temporal compression (f16t4d24). | `MiniMaxH3VideoVAE` / `AutoencoderKLMiniMaxH3` in [README.zh-CN.md:135-135]() |
| **H3-AudioVAE** | A DAC-lineage audio autoencoder for 32 kHz stereo audio with a 40 Hz latent rate and 32 latent channels. | `DacAudioVAE` in [FL2VA/audio_vae/dac_audio_vae.py:134-134]() |
| **H3-Encoder** | The text and multimodal instruction encoder based on Qwen3-VL-32B, providing hidden states from the 50th layer. | `MiniMaxH3Qwen3VLHFEncoder` in [README.zh-CN.md:126-128]() |
| **H3-Context-IR** | A dedicated system that refines raw user instructions into a "Context Intermediate Representation" (structured prompt) for generation. | API endpoint `/v2/h3_context_ir` in [README.zh-CN.md:90-90]() |

### System Data Flow: Input to Latent Space
The following diagram illustrates how raw multimodal inputs are processed by specific code entities into the latent space handled by the H3-Omni-Transformer.

"Natural Language & Asset Space" to "Code Entity Space"
```mermaid
graph TD
    subgraph "Input Assets"
        A["User Text Prompt"]
        B["Input Image/Video"]
        C["Input Audio"]
    end

    subgraph "Processing Entities"
        D["Qwen3VLProcessor"]
        E["MiniMaxH3VideoVAE / AutoencoderKLMiniMaxH3"]
        F["DacAudioVAE"]
    end

    subgraph "Latent Representation"
        G["Text Tokens"]
        H["Visual Latents (f16t4d24)"]
        I["Audio Latents (32ch)"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I

    G & H & I --> J["MiniMaxH3DiTModel"]
```
**Sources:** [README.md:67-92](), [README.zh-CN.md:112-144](), [FL2VA/audio_vae/dac_audio_vae.py:134-176]()

---

## 2. Generation Modes

MiniMax-H3 supports five primary generation modes, categorized by the relationship between input conditions and the generated output.

*   **T2VA (Text-to-Video-Audio):** Generates a complete audiovisual timeline from text instructions only [skills/h3-prompt-writing/SKILL.md:18-18]().
*   **I2VA (Image-to-Video-Audio):** Starts from a first frame and develops the video forward [skills/h3-prompt-writing/SKILL.md:19-19]().
*   **FL2VA (First-and-Last-to-Video-Audio):** Describes the continuous path between supplied first and last frames [skills/h3-prompt-writing/SKILL.md:20-20]().
*   **L2VA (Last-to-Video-Audio):** Infers a plausible opening and converges to a supplied last frame [skills/h3-prompt-writing/SKILL.md:21-21]().
*   **Ref2VA (Reference-to-Video-Audio):** Omni-reference mode supporting up to 12 mixed multimodal inputs (≤9 images, ≤3 video clips, ≤3 audio clips) [README.md:85-85]().

**Sources:** [README.md:80-85](), [skills/h3-prompt-writing/SKILL.md:16-21]()

---

## 3. Prompt Schema Fields

The H3-Context-IR system outputs a structured representation containing specific fields that define the audiovisual output.

| Field Name | Description | Scope |
|:---|:---|:---|
| `integrated_multimodal_description` | Detailed timeline of visuals, actions, and diegetic sound. | Base Modes [skills/h3-prompt-writing/SKILL.md:23-23]() |
| `overall_soundscape` | Summary of ambient and non-verbal human sounds. | All Modes [skills/h3-prompt-writing/SKILL.md:23-23]() |
| `non_diegetic_music` | Description of background music not heard by characters. | All Modes [skills/h3-prompt-writing/SKILL.md:23-23]() |
| `subject_definitions` | Explicit mapping of reference labels to visual/audio subjects. | Ref2VA [skills/h3-prompt-writing/SKILL.md:27-27]() |
| `retention_analysis` | Analysis of which features from references must be preserved. | Ref2VA [skills/h3-prompt-writing/SKILL.md:27-27]() |

**Sources:** [skills/h3-prompt-writing/SKILL.md:1-40]()

---

## 4. Technical Acronyms & Domain Terms

*   **AdaLN (Adaptive Layer Norm):** The modulation mechanism used in the `MiniMaxH3DiTModel` to inject conditioning information into the transformer blocks [README.zh-CN.md:144-144]().
*   **BigVGAN:** The lineage of the high-fidelity neural vocoder used as the decoder in `DacAudioVAE` [FL2VA/audio_vae/dac_audio_vae.py:2-11]().
*   **DAC (Descript Audio Codec):** The architecture lineage for the audio encoder, providing high-quality waveform-to-latent compression [FL2VA/audio_vae/dac_audio_vae.py:2-2]().
*   **Patchification:** The process of breaking down latent video/audio tensors into patches (e.g., `patch_size=[1,2,2]`) before transformer sequence packing [README.zh-CN.md:144-144]().
*   **Snake Activation:** A periodic activation function (`Snake1d`) used in the audio VAE's `ResidualUnit` to improve periodic signal reconstruction [FL2VA/audio_vae/dac_audio_vae.py:34-40]().
*   **Shift (Scheduler):** A parameter in the diffusion scheduler. Video typically uses `shift=12.0` while audio uses `shift=3.0` [README.zh-CN.md:144-144]().

### Pipeline Execution Architecture
This diagram maps the logical stages of the H3 generation pipeline to the specific code modules and API components.

"Generation Workflow" to "Code Entity Space"
```mermaid
graph LR
    subgraph "Stage 1: Refinement"
        R1["User Multimodal Input"] --> R2["/v2/h3_context_ir"]
        R2 --> R3["Context Intermediate Representation"]
    end

    subgraph "Stage 2: Base Generation (768p)"
        R3 --> P1["MiniMaxH3Pipeline"]
        P1 --> P2["MiniMaxH3Scheduler"]
        P2 --> P3["MiniMaxH3DiTModel"]
        P3 --> P4["Visual/Audio VAE Decoders"]
    end

    subgraph "Stage 3: Upscaling (2K)"
        P4 --> U1["/v2/video_regeneration"]
        U1 --> U2["H3-Regenerate-2K Process"]
    end
```
**Sources:** [README.md:89-92](), [README.zh-CN.md:89-92](), [skills/h3-prompt-writing/SKILL.md:9-13]()

---

## 5. Skills System Concepts

*   **Skill:** A portable set of prompt engineering logic and reference files (e.g., `SKILL.md`) that can be installed via `npx skills add` [README.md:27-33]().
*   **h3-prompt-writing:** The foundational skill for rewriting multimodal requests into H3-compliant structures [skills/h3-prompt-writing/SKILL.md:1-5]().
*   **Style Generator Skills:** A set of 8 specialized skills (e.g., `3d-animation-short-generator`, `brand-promo-video-generator`) optimized for the MiniMax Hub workflow [README.md:39-54]().
*   **Reference Labels:** Standardized tags (e.g., `<Picture 1>`, `<Video 1>`, `<Audio 1>`) used in prompts to link descriptions to specific input assets [skills/h3-prompt-writing/SKILL.md:38-38]().

**Sources:** [README.md:27-54](), [skills/h3-prompt-writing/SKILL.md:1-40]()