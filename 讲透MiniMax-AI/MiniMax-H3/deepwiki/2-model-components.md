<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-H3 · page 2 Model Components · fetched 2026-12-14 -->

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

