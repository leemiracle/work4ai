<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-H3 · page 1 MiniMax-H3 Overview · fetched 2026-12-14 -->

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

