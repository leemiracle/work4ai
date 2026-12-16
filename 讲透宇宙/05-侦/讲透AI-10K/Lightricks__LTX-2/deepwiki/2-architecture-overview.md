<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This document describes the high-level architecture of the LTX-2 audio-video generation system, including its asymmetric dual-stream transformer design, component organization, and data flow. For detailed implementation of specific components, see [LTX-Core Package](#3). For inference pipeline implementations, see [LTX-Pipelines Package](#4). For training infrastructure, see [LTX-Trainer Package](#5).

## Purpose and Scope

This page provides an architectural overview of the LTX-2 system, explaining:

- The four-package monorepo structure and separation of concerns.
- The asymmetric dual-stream transformer architecture (approx. 22B parameters total).
- Core design principles: multi-modal joint modeling, two-stage generation, and memory-efficient inference.
- Component hierarchy and how models, encoders, and diffusion components integrate.
- High-level data flow from input to output.

This document focuses on architectural patterns and component relationships rather than implementation details. For specific model implementations, configuration systems, or training procedures, refer to the respective package-specific pages.

---

## Monorepo Package Architecture

The LTX-2 repository is organized as a monorepo containing packages with distinct responsibilities. This separation enables independent development cycles while sharing common infrastructure.

### Package Structure and Dependencies

```mermaid
graph TB
    subgraph "Monorepo [LTX-2]"
        subgraph "Core [ltx-core]"
            CoreModels["model/<br/>LTXModel<br/>VideoEncoder/VideoDecoder<br/>AudioEncoder/AudioDecoder<br/>SpatialUpsampler"]
            CoreText["text_encoders/gemma/<br/>GemmaTextEncoder<br/>GemmaFeatureExtractorV1/V2"]
            CoreComponents["components/<br/>LTX2Scheduler<br/>MultiModalGuider<br/>GaussianNoiser<br/>VideoPatchifier/AudioPatchifier"]
            CoreLoader["loader/<br/>SingleGPUModelBuilder<br/>ModelConfigurator<br/>SDOps"]
        end
        
        subgraph "Pipelines [ltx-pipelines]"
            TwoStage["ti2vid_two_stages.py<br/>TI2VidTwoStagesPipeline"]
            Distilled["distilled.py<br/>DistilledPipeline"]
            ICLora["ic_lora.py<br/>ICLoraPipeline"]
            A2Vid["a2vid_two_stage.py<br/>A2VidPipelineTwoStage"]
            DFR["dfr_pipeline.py<br/>DFRPipeline"]
            PipelineBlocks["blocks/<br/>PromptEncoder<br/>DiffusionStage<br/>VideoDecoder"]
        end
        
        subgraph "Trainer [ltx-trainer]"
            TrainerMain["ltxv_trainer.py<br/>LtxvTrainer"]
            TrainData["scripts/<br/>process_dataset.py<br/>process_videos.py<br/>process_captions.py"]
            TrainConfig["config.py<br/>ModelConfig<br/>LoraConfig<br/>TrainingConfig"]
        end

        subgraph "Kernels [ltx-kernels]"
            CUDAKernels["all2all_cpp<br/>ops_cpp<br/>blockwise_cpp<br/>nvfp4_cpp"]
        end
    end
    
    CoreModels --> TwoStage
    CoreModels --> Distilled
    CoreModels --> TrainerMain
    
    CoreText --> TwoStage
    CoreText --> TrainerMain
    
    CoreComponents --> TwoStage
    CoreComponents --> TrainerMain
    
    CoreLoader --> PipelineBlocks
    PipelineBlocks --> TwoStage
    
    CUDAKernels --> CoreComponents
    CUDAKernels --> PipelineBlocks
    CUDAKernels --> CoreModels
```

### Package Responsibilities

| Package | Purpose | Key Components |
|---------|---------|----------------|
| **ltx-core** | Foundation layer providing model definitions, diffusion utilities, and loading infrastructure. [packages/ltx-core/README.md:1-13]() | `LTXModel`, `VideoEncoder`, `VideoDecoder`, `AudioEncoder`, `AudioDecoder`, `GemmaTextEncoder`, `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser`, `VideoPatchifier`, `AudioPatchifier`, `SingleGPUModelBuilder` |
| **ltx-pipelines** | High-level inference implementations for production use. [packages/ltx-pipelines/README.md:1-14]() | `TI2VidTwoStagesPipeline`, `DistilledPipeline`, `DFRPipeline`, `ICLoraPipeline`, `A2VidPipelineTwoStage`, `PromptEncoder`, `DiffusionStage` |
| **ltx-trainer** | Training infrastructure and dataset preprocessing. | `LtxvTrainer`, `ModelConfig`, `LoraConfig`, `TrainingConfig`, `process_dataset.py`, `process_videos.py`, `process_captions.py` |
| **ltx-kernels** | Custom CUDA extensions for performance optimization (SP, FP8, NVFP4, fused ops). | `all2all_cpp`, `ops_cpp`, `blockwise_cpp`, `nvfp4_cpp` |

**Sources:**
- [packages/ltx-core/README.md:1-13]()
- [packages/ltx-pipelines/README.md:1-27]()

---

## Asymmetric Dual-Stream Transformer

The core of LTX-2 is an asymmetric dual-stream diffusion transformer that jointly models video and audio distributions. The 22B-parameter model allocates parameters asymmetrically to reflect the different information densities of video and audio.

### LTXModel Architecture

The `LTXModel` class [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143]() implements a stack of `BasicAVTransformerBlock` layers that process video and audio through separate but interconnected streams.

```mermaid
graph TB
    subgraph "Input Preparation"
        VideoLatent["Video Latents<br/>from VideoEncoder"]
        AudioLatent["Audio Latents<br/>from AudioEncoder"]
        TextVideo["video_context<br/>from GemmaTextEncoder"]
        TextAudio["audio_context<br/>from GemmaTextEncoder"]
    end
    
    subgraph "Patchification Layer"
        VideoPatch["VideoPatchifier.to_sequence()"]
        AudioPatch["AudioPatchifier.to_sequence()"]
    end
    
    subgraph "LTXModel [model/transformer/model.py]"
        subgraph "Block [BasicAVTransformerBlock]"
            VideoStream["Video Stream<br/>attn1, attn2, ff"]
            AudioStream["Audio Stream<br/>audio_attn1, audio_attn2, audio_ff"]
            
            SelfAttn["Self-Attention<br/>attn1 (Video)<br/>audio_attn1 (Audio)"]
            TextCrossAttn["Text Cross-Attention<br/>attn2 (Video)<br/>audio_attn2 (Audio)"]
            AVCrossAttn["Bidirectional Cross-Attention<br/>audio_to_video_attn<br/>video_to_audio_attn"]
            FFN["Feed-Forward Networks<br/>ff (Video)<br/>audio_ff (Audio)"]
        end
    end
    
    subgraph "Unpatchification Layer"
        VideoUnpatch["VideoPatchifier.to_spatial()"]
        AudioUnpatch["AudioPatchifier.to_spatial()"]
    end
    
    VideoLatent --> VideoPatch
    AudioLatent --> AudioPatch
    
    VideoPatch --> VideoStream
    AudioPatch --> AudioStream
    TextVideo --> VideoStream
    TextAudio --> AudioStream
    
    VideoStream --> SelfAttn
    AudioStream --> SelfAttn
    SelfAttn --> TextCrossAttn
    TextCrossAttn --> AVCrossAttn
    AVCrossAttn --> FFN
    
    VideoStream --> VideoUnpatch
    AudioStream --> AudioUnpatch
```

### Parameter Allocation and Configuration

The model is instantiated via configurators like `LTXModelConfigurator` [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-72](), which defines dimensions for both modalities:

| Component | Video Stream | Audio Stream | Notes |
|-----------|--------------|--------------|-------|
| Hidden Dimension | 4096 (approx) | 2048 (approx) | `inner_dim` vs `audio_inner_dim` [packages/ltx-core/src/ltx_core/model/transformer/model.py:101,114]() |
| Attention Heads | 32 | 32 | `num_attention_heads` vs `audio_num_attention_heads` [packages/ltx-core/src/ltx_core/model/transformer/model.py:100,113]() |
| AdaLN Table | `scale_shift_table` | `audio_scale_shift_table` | Modulation for MSA and MLP [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:124,149]() |
| Cross-Modal AdaLN | `scale_shift_table_a2v_ca_video` | `scale_shift_table_a2v_ca_audio` | Modulation for cross-modal attention [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:176,177]() |

### BasicAVTransformerBlock Processing Flow

Each `BasicAVTransformerBlock` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-185]() implements the following sequential operations:

1. **Video/Audio Self-Attention**: `attn1` for video and `audio_attn1` for audio. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:102,127]()
2. **Text Cross-Attention**: `attn2` for video context and `audio_attn2` for audio context. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:112,137]()
3. **Bidirectional Audio-Video Cross-Attention**: 
   - `audio_to_video_attn`: Queries from video, K/V from audio. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:153]()
   - `video_to_audio_attn`: Queries from audio, K/V from video. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:165]()
4. **Feed-Forward Networks (FFN)**: `ff` for video and `audio_ff` for audio. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:122,147]()

**Sources:**
- [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143]()
- [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-185]()

---

## Core Design Principles

LTX-2's architecture is built on fundamental design principles, detailed in [Core Design Principles](#2.1):

### 1. Multi-modal Joint Modeling
The system models video and audio simultaneously within a single transformer, ensuring temporal synchronization between visual and auditory cues. [README.md:9]()

### 2. Multi-Stage Generation and DFR
The architecture supports different quality/speed tradeoffs:
- **Distilled Pipeline**: Fast 8-step inference. [README.md:64]()
- **DFR (Diffusion Fidelity Rendering)**: The production-quality path using a detailing IC-LoRA, extra generated keyframes, and a spatial detailing pass. [README.md:66-68]()
- **Spatial Upsampling**: Use of a `SpatialUpsampler` for resolution enhancement. [README.md:55]()

### 3. Advanced Inference Optimization
The architecture supports extensive optimization:
- **Quantization**: Support for `fp8-cast`, `fp8-scaled-mm`, and `nvfp4` (Blackwell). [packages/ltx-core/README.md:58]() [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-118]()
- **Block Streaming**: Loading only necessary transformer blocks sequentially to run large models on limited VRAM. [packages/ltx-core/README.md:59]()
- **Multi-GPU Latency Reduction**: Sequence Parallelism (SP) and Tiled Data Parallelism (TDP). [packages/ltx-pipelines/README.md:48]()

**Sources:**
- [README.md:9-89]()
- [packages/ltx-core/README.md:1-62]()
- [packages/ltx-pipelines/README.md:1-48]()

---

## Data Flow Architecture

For a deep dive into how data moves through the system, see [Data Flow and Latent Space](#2.2).

### Generation Flow Diagram

```mermaid
graph LR
    subgraph "Conditioning"
        Prompt["Text Prompt"]
        ImgCond["Image Condition<br/>(Optional)"]
    end

    subgraph "Encoding Space"
        Gemma["GemmaTextEncoder"]
        VEncoder["VideoEncoder"]
    end

    subgraph "Latent Space (Diffusion)"
        Transformer["LTXModel<br/>(Denoising Loop)"]
        Scheduler["LTX2Scheduler"]
    end

    subgraph "Decoding Space"
        VDecoder["VideoDecoder<br/>(DiffVAE / NADiffusionDecoder)"]
        ADecoder["AudioDecoder"]
        Vocoder["Vocoder"]
    end

    Prompt --> Gemma
    ImgCond --> VEncoder
    Gemma --> Transformer
    VEncoder --> Transformer
    Scheduler --> Transformer
    Transformer --> VDecoder
    Transformer --> ADecoder
    ADecoder --> Vocoder
    VDecoder --> Output["Final MP4"]
    Vocoder --> Output
```

### Key Data Interfaces
- **Modality Objects**: The `LTXModel.forward()` method accepts `Modality` objects containing tokens and conditioning contexts. [packages/ltx-core/src/ltx_core/model/transformer/model.py:168]()
- **TransformerArgs**: Internal representation of attention masks, RoPE frequencies, and indices. [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:21]()
- **Video VAE**: The latest version includes a high-quality `NADiffusionDecoder` (Neighborhood Attention Diffusion Decoder). [packages/ltx-core/README.md:37]()

**Sources:**
- [packages/ltx-core/src/ltx_core/model/transformer/model.py:168]()
- [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:21]()
- [packages/ltx-core/README.md:34-42]()

---

