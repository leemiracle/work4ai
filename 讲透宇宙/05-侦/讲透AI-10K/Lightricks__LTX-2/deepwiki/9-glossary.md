<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE-2](LICENSE-2)
- [LICENSE-2_x](LICENSE-2_x)
- [README.md](README.md)
- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/color/yuv.py](packages/ltx-core/src/ltx_core/color/yuv.py)
- [packages/ltx-core/src/ltx_core/devices.py](packages/ltx-core/src/ltx_core/devices.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)
- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural concepts used in LTX-2 and LTX-2.5. It serves as a reference for engineers onboarding to the repository.

## Model Architecture Terms

### Asymmetric Dual-Stream DiT
The core architecture of LTX-2 is a Diffusion Transformer (DiT) that processes video and audio in parallel streams. The streams are "asymmetric" because the video stream typically contains ~14B parameters while the audio stream contains ~5B parameters [packages/ltx-core/README.md:35-36]().

### BasicAVTransformerBlock
The fundamental building block of the LTX-2 transformer. It implements self-attention for each modality and cross-modal attention allowing video to attend to audio and vice versa [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-181]().

### Modality
A structured container (usually `Modality` class) used to pass data through the transformer. It encapsulates the latent features, timestep embeddings, and positional information for a specific stream (video or audio) [packages/ltx-core/src/ltx_core/model/transformer/modality.py:1-10]().

### RoPE (Rotary Positional Embeddings)
LTX-2 uses RoPE for positional encoding. The implementation supports a `SPLIT` type where frequencies are applied across the embedding dimension [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:25-25]().

### AdaLN (Adaptive Layer Norm)
Used for conditioning the transformer on timesteps and text. `AdaLayerNormSingle` modulates the latent features using a scale and shift derived from the timestep and pooled text embeddings [packages/ltx-core/src/ltx_core/model/transformer/model.py:8-8]().

### Patchification
The process of converting 5D spatial-temporal latents `[B, C, F, H, W]` into 3D sequences `[B, seq_len, dim]` suitable for transformer processing [packages/ltx-core/README.md:48-48]().

### NADiffusionDecoder (DiffVAE)
A diffusion-based video VAE decoder introduced in LTX-2.5 that replaces standard convolutional decoding for higher fidelity. It uses **Neighborhood Attention (NATTEN)** to sharpen details [README.md:24-24](). It supports various optimization modes like `chunked_compile` and `combined_compile` [CHANGELOG.md:53-53]().

### Dual-Stream Data Flow
The following diagram illustrates how the `LTXModel` coordinates the two streams.

**LTX-2 Transformer Data Flow**
```mermaid
graph TD
    subgraph "Input_Space"
        V_Latents["Video Latents [B, C, F, H, W]"]
        A_Latents["Audio Latents [B, C, F]"]
        Prompt["Gemma Embeddings"]
    end

    subgraph "LTXModel_[packages/ltx-core/src/ltx_core/model/transformer/model.py]"
        V_Proj["patchify_proj [Linear]"]
        A_Proj["audio_patchify_proj [Linear]"]
        
        subgraph "BasicAVTransformerBlock_[packages/ltx-core/src/ltx_core/model/transformer/transformer.py]"
            V_Self["attn1 (Video Self-Attn)"]
            A_Self["audio_attn1 (Audio Self-Attn)"]
            V2A["video_to_audio_attn (Q:Audio, K/V:Video)"]
            A2V["audio_to_video_attn (Q:Video, K/V:Audio)"]
        end
    end

    V_Latents --> V_Proj
    A_Latents --> A_Proj
    V_Proj --> V_Self
    A_Proj --> A_Self
    V_Self <--> A2V
    A_Self <--> V2A
    Prompt --> V_Self
    Prompt --> A_Self
```
Sources: [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-181]()

## Training Concepts

### IC-LoRA (In-Context LoRA)
A specialized LoRA training strategy for video-to-video transformations. It conditions the model on "reference latents" (e.g., a pose map or depth map) to guide the generation of a target video [packages/ltx-trainer/docs/configuration-reference.md:29-29]().

### Flow Matching
The training objective used in LTX-2. It involves learning a vector field that maps a simple distribution (noise) to the data distribution. This is implemented via the `LTX2Scheduler` [packages/ltx-core/README.md:44-47]().

### Flexible Training Strategy
A unified conditioning framework in `ltx-trainer` that replaces legacy strategies. It uses `ModalityConfig` and `IntrinsicConditionBase` to express all training modes (T2V, I2V, A2V, etc.) through configuration rather than hardcoded logic [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100](), [packages/ltx-trainer/src/ltx_trainer/config.py:8-10]().

### SigmaBucketTracker
A utility used during training to track and log loss values across different noise levels (sigmas), providing visibility into how the model performs at different stages of the diffusion process [packages/ltx-trainer/src/ltx_trainer/trainer.py:50-50]().

## Inference & Optimization

### DFR (Diffusion Fidelity Rendering)
The production-quality generation path in LTX-2.5. It uses a **Detaling IC-LoRA**, generates interior **keyframe slots**, and performs a spatial detailing pass [README.md:66-69](). It can optionally use a **tiled spatial epilogue** for 4K output [CHANGELOG.md:7-7]().

### Block Streaming
A memory-optimization technique where transformer blocks are streamed through the GPU one at a time from pinned CPU buffers or disk, allowing large models to run on hardware with limited VRAM [packages/ltx-core/README.md:59-60]().

### NVFP4 (NVIDIA FP4)
A 4-bit floating point quantization format supported on Blackwell GPUs. LTX-2.5 supports `--quantization nvfp4-cast` (quantize during load) and `nvfp4-prequant` (load pre-quantized weights) [CHANGELOG.md:64-64]().

### FP8 Cast
A quantization technique where weights are stored in `float8_e4m3fn` and upcast to the input dtype (e.g., `bfloat16`) during the forward pass. This is implemented in `Fp8CastLinear` [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-117]().

### LoRA Fusion
The process of mathematically merging LoRA weights into the base model weights to avoid the overhead of separate LoRA layers during forward passes. Handled by `SingleGPUModelBuilder` [packages/ltx-core/README.md:63-65]().

### Component Association
The following diagram bridges the high-level pipeline components to their specific code entities.

**Pipeline Component Mapping**
```mermaid
graph LR
    subgraph "Pipeline_Orchestration"
        P["DFRPipeline_[ltx_pipelines.dfr_pipeline]"]
    end

    subgraph "ltx-core_Entities"
        Enc["GemmaTextEncoder_[ltx_core.text_encoders.gemma]"]
        Trans["LTXModel_[ltx_core.model.transformer]"]
        VAE["VideoDecoder_[ltx_core.model.video_vae]"]
        Sch["LTX2Scheduler_[ltx_core.components.schedulers]"]
        Gui["MultiModalGuider_[ltx_core.components.guiders]"]
    end

    P -- "Encodes_Text" --> Enc
    P -- "Denoising_Loop" --> Sch
    P -- "Step_Guidance" --> Gui
    P -- "Model_Forward" --> Trans
    P -- "Latent_to_Pixel" --> VAE
```
Sources: [packages/ltx-core/README.md:31-48](), [packages/ltx-pipelines/README.md:5-5](), [CHANGELOG.md:65-65]()

## Pipeline Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Keyframe Slots** | Extra model-generated frames at interior positions used in DFR to maintain temporal consistency. | [packages/ltx-core/README.md:52-52]() |
| **Spatial Epilogue** | A tiled 4K upscaling pass that runs after Stage 2 denoising in DFR. | [CHANGELOG.md:7-7]() |
| **Distilled Transformer** | A transformer fine-tuned for fast, few-step inference (typically 8 steps). | [README.md:50-51]() |
| **Spatial Upsampler** | A model that increases spatial resolution in latent space (x2). | [README.md:39-39]() |
| **Vocoder** | Neural vocoder that converts mel spectrograms to audio waveforms. | [packages/ltx-core/README.md:39-39]() |
| **HDR / EXR** | Support for High Dynamic Range video generation using BT.2020/HLG color spaces. | [packages/ltx-pipelines/README.md:10-10]() |

Sources: [README.md:51-77](), [packages/ltx-core/README.md:34-41](), [packages/ltx-pipelines/README.md:1-15](), [CHANGELOG.md:7-9]()