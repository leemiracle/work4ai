<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-H3 · page 6 Glossary · fetched 2026-11-19 -->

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