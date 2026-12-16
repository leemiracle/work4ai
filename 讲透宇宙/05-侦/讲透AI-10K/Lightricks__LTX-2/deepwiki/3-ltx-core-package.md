<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 3 LTX-Core Package · fetched 2026-11-19 -->

# LTX-Core Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/pyproject.toml](packages/ltx-core/pyproject.toml)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)
- [packages/ltx-trainer/pyproject.toml](packages/ltx-trainer/pyproject.toml)

</details>



## Purpose and Scope

The `ltx-core` package is the foundational library of the LTX-2 repository, providing the raw model implementations, diffusion components, and loading utilities required for audio-video generation. This package serves as a dependency for both the `ltx-pipelines` package (for inference workflows) and the `ltx-trainer` package (for training and fine-tuning). [packages/ltx-core/README.md:1-5]()

This document provides an overview of the `ltx-core` package structure, organization, and key components. Detailed documentation for specific components is available in the following sub-pages:
- [LTX-2 Transformer](#3.1) — Deep dive into `BasicAVTransformerBlock`, multi-modal attention, and model architecture. Document `LTXModel`, AdaLN, RoPE, perturbations, and the X0/LegacyX0 prediction variants.
- [Video VAE](#3.2) — Document `VideoEncoder` and `VideoDecoder` architecture, tiled processing, and latent compression. Cover `SpatioTemporalScaleFactors`, causal mode, memory-efficient decode, and the new DiffVAE (`NADiffusionDecoder`) with neighborhood attention.
- [Audio VAE and Vocoder](#3.3) — Explain audio encoding/decoding pipeline and vocoder functionality. Document the `AudioEncoder`, `AudioDecoder`, causal convolutions, and the vocoder for waveform synthesis.
- [Gemma Text Encoder](#3.4) — Document `GemmaTextEncoder`, feature extractors (V1/V2), embeddings processing, and the connector architecture that bridges text embeddings to video and audio streams.
- [Spatial Upsampler](#3.5) — Explain the 2x spatial upsampling component used in two-stage pipelines. Document the `LatentUpsamplerConfigurator`, pixel shuffle, blur downsample, and rational resampler.
- [Diffusion Components](#3.6) — Document schedulers, guiders, noisers, and the diffusion process. Cover `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser`, `EulerDiffusionStep`, `Res2sDiffusionStep`, and the `res_2s` second-order sampler.
- [Model Configurators and Loading](#3.7) — Explain how models are instantiated from configs and weights are loaded via `SDOps`. Document `SingleGPUModelBuilder`, `StreamingModelBuilder`, registry, and the safetensors loading pipeline.

**Sources:** [packages/ltx-core/README.md:1-16](), [packages/ltx-core/pyproject.toml:1-5]()

## Package Overview

The `ltx-core` package acts as the foundational layer in the LTX-2 architecture. It provides three primary categories of functionality:

1. **Model Architecture** - Neural network implementations including `LTXModel`, `BasicAVTransformerBlock`, `VideoEncoder`/`VideoDecoder`, `AudioEncoder`/`AudioDecoder`, and `GemmaTextEncoder`. [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-45](), [packages/ltx-core/README.md:34-41]()
2. **Core Utilities** - Diffusion components such as `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser`, and `VideoLatentPatchifier`/`AudioPatchifier`. [packages/ltx-core/README.md:43-49]()
3. **Model Loading & Optimization** - Weight loading via `LTXModelConfigurator`, LoRA fusion through `SingleGPUModelBuilder`, FP8 quantization backends (including `Fp8CastLinear`), and `block_streaming` for low-VRAM execution. [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-16](), [packages/ltx-core/README.md:56-63](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-104]()

The package does not provide end-to-end inference pipelines; instead, it offers modular building blocks that are composed by `ltx-pipelines` for inference and `ltx-trainer` for training.

```mermaid
graph TB
    subgraph External["External Dependencies"]
        PyTorch["PyTorch 2.7<br/>CUDA 13.2"]
        HF["HuggingFace<br/>transformers < 5.15"]
        OTHER["einops, safetensors<br/>accelerate, scipy"]
    end
    
    subgraph Core["ltx-core Package"]
        ModelArch["Model Architecture<br/>BasicAVTransformerBlock<br/>VideoEncoder/Decoder<br/>AudioEncoder/Decoder<br/>GemmaTextEncoder"]
        CoreUtils["Core Utilities<br/>LTX2Scheduler<br/>MultiModalGuider<br/>GaussianNoiser<br/>Patchifiers"]
        ModelLoad["Model Loading & Opt<br/>LTXModelConfigurator<br/>SingleGPUModelBuilder<br/>BlockStreaming<br/>FP8 Quantization"]
    end
    
    subgraph Downstream["Downstream Packages"]
        Pipelines["ltx-pipelines<br/>TI2VidTwoStagesPipeline<br/>ICLoraPipeline<br/>DistilledPipeline"]
        Trainer["ltx-trainer<br/>LtxvTrainer<br/>process_dataset.py"]
    end
    
    PyTorch --> Core
    HF --> Core
    OTHER --> Core
    
    ModelArch --> Pipelines
    CoreUtils --> Pipelines
    ModelLoad --> Pipelines
    
    ModelArch --> Trainer
    CoreUtils --> Trainer
    ModelLoad --> Trainer
```

**Diagram: ltx-core in the LTX-2 Architecture**

**Sources:** [packages/ltx-core/README.md:1-57](), [packages/ltx-core/pyproject.toml:7-21]()

## Directory Structure to Code Entities Mapping

The `ltx-core` package follows a modular directory structure where each subdirectory contains related functionality.

```mermaid
graph TB
    ROOT["packages/ltx-core/"]
    
    SRC["src/ltx_core/"]
    
    COMP["components/<br/>schedulers.py: LTX2Scheduler<br/>guiders.py: MultiModalGuider<br/>noisers.py: GaussianNoiser<br/>patchifiers.py: Patchifier<br/>diffusion_step.py"]
    
    COND["conditioning/<br/>item.py: ConditioningItem<br/>by_keyframe_index.py<br/>by_latent_index.py"]
    
    GUIDE["guidance/<br/>perturbations.py: PerturbationType<br/>BatchedPerturbationConfig"]
    
    LOADER["loader/<br/>lora_fusion.py: apply_loras()<br/>model_builder.py: SingleGPUModelBuilder<br/>sd_ops.py: SDOps"]
    
    MODEL["model/"]
    
    TRANS["transformer/<br/>model.py: LTXModel<br/>transformer.py: BasicAVTransformerBlock<br/>modality.py: Modality<br/>model_configurator.py: LTXModelConfigurator"]
    
    VVAE["video_vae/<br/>VideoAutoencoder<br/>VideoEncoder<br/>VideoDecoder<br/>diffusion_video_decoder.py: NADiffusionDecoder"]
    
    AVAE["audio_vae/<br/>AudioAutoencoder<br/>AudioEncoder<br/>AudioDecoder<br/>Vocoder"]
    
    TEXT["text_encoders/gemma/<br/>GemmaTextEncoder<br/>AVGemmaTextEncoderModel"]
    
    QUANT["quantization/<br/>fp8_cast.py: Fp8CastLinear<br/>policy.py: QuantizationPolicy"]
    
    ROOT --> SRC
    SRC --> COMP
    SRC --> COND
    SRC --> GUIDE
    SRC --> LOADER
    SRC --> MODEL
    SRC --> QUANT
    
    MODEL --> TRANS
    MODEL --> VVAE
    MODEL --> AVAE
    
    SRC --> TEXT
```

**Diagram: ltx-core Directory Structure and Key Classes**

### Directory Descriptions

| Directory | Key Classes | Purpose |
|-----------|-------------|---------|
| `components/` | `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser` | Diffusion logic: noise schedules, guidance, and noise application. [packages/ltx-core/README.md:43-49]() |
| `conditioning/` | `ConditioningItem` | Tools for preparing latent states and applying conditioning (image, video, keyframes). [packages/ltx-core/README.md:50-52]() |
| `guidance/` | `BatchedPerturbationConfig`, `PerturbationType` | Perturbation system for control over attention mechanisms. [packages/ltx-core/README.md:52-54]() |
| `loader/` | `SingleGPUModelBuilder`, `SDOps` | Model initialization, LoRA fusion, and weight loading from `.safetensors`. [packages/ltx-core/README.md:56-57](), [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:3-3]() |
| `model/transformer/` | `LTXModel`, `BasicAVTransformerBlock`, `LTXModelConfigurator` | The asymmetric dual-stream LTX-2 transformer implementation. [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-45](), [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-16]() |
| `model/video_vae/` | `VideoEncoder`, `VideoDecoder`, `NADiffusionDecoder` | Video VAE: encodes/decodes video pixels to/from latent space. Includes DiffVAE support. [packages/ltx-core/README.md:37-37]() |
| `model/audio_vae/` | `AudioEncoder`, `AudioDecoder`, `Vocoder` | Audio VAE and neural vocoder for waveform synthesis. [packages/ltx-core/README.md:38-39]() |
| `text_encoders/` | `GemmaTextEncoder` | Gemma-based multilingual encoder for multi-modal conditioning. [packages/ltx-core/README.md:40-40]() |
| `quantization/` | `Fp8CastLinear`, `QuantizationPolicy` | FP8 and blockwise quantization support. [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-104]() |

**Sources:** [packages/ltx-core/README.md:7-13](), [packages/ltx-core/README.md:32-60]()

## Component Interaction Architecture

This diagram maps the high-level component categories to their actual Python modules and shows how they interact during a typical generation process.

```mermaid
graph LR
    subgraph InputProc["Input Processing"]
        INPUT["User Inputs"]
        GemmaEnc["GemmaTextEncoder.encode()"]
        VideoEnc["VideoEncoder.encode()"]
        AudioEnc["AudioEncoder.encode()"]
    end
    
    subgraph DiffSetup["Diffusion Setup"]
        GetSigmas["LTX2Scheduler.get_sigmas()"]
        ApplyNoise["GaussianNoiser.apply_noise()"]
    end
    
    subgraph DenoisingLoop["Denoising Loop"]
        Patchify["VideoLatentPatchifier.patchify()"]
        LTXFwd["LTXModel.forward()"]
        BasicBlock["BasicAVTransformerBlock.forward()"]
        Guide["MultiModalGuider.guide()"]
        EulerStep["EulerDiffusionStep.step()"]
        Unpatchify["Patchifier.unpatchify()"]
    end
    
    subgraph OutputDec["Output Decoding"]
        Upscale["SpatialUpsampler.forward()"]
        VideoDec["VideoDecoder.decode()"]
        NADiffDec["NADiffusionDecoder.decode()"]
        AudioDec["AudioDecoder.decode()"]
        Vocoder["Vocoder.forward()"]
        OUTPUT["Generated Output"]
    end
    
    INPUT --> GemmaEnc
    INPUT --> VideoEnc
    INPUT --> AudioEnc
    
    GemmaEnc --> LTXFwd
    VideoEnc --> ApplyNoise
    AudioEnc --> ApplyNoise
    GetSigmas --> ApplyNoise
    ApplyNoise --> Patchify
    
    Patchify --> LTXFwd
    LTXFwd --> BasicBlock
    BasicBlock --> Guide
    Guide --> EulerStep
    EulerStep --> Unpatchify
    Unpatchify -.->|"loop"| Patchify
    
    Unpatchify --> Upscale
    Upscale --> VideoDec
    Upscale --> NADiffDec
    Upscale --> AudioDec
    AudioDec --> Vocoder
    VideoDec --> OUTPUT
    NADiffDec --> OUTPUT
    Vocoder --> OUTPUT
```

**Diagram: Component Interaction During Inference**

This diagram shows the actual Python classes and methods involved in a generation pipeline. The flow represents how `ltx-pipelines` orchestrates these `ltx-core` components:

1. **Input Processing**: `GemmaTextEncoder` processes text prompts to produce context embeddings for both video and audio branches. [packages/ltx-core/README.md:40-40]()
2. **Diffusion Setup**: `LTX2Scheduler` generates the noise schedule and `GaussianNoiser` initializes noisy latents. [packages/ltx-core/README.md:45-47]()
3. **Denoising Loop**: `Patchifiers` convert spatial latents to sequences. `LTXModel` processes inputs through `BasicAVTransformerBlock` layers. `MultiModalGuider` computes guidance, and `EulerDiffusionStep` updates the sample. [packages/ltx-core/README.md:46-48](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:130-139]()
4. **Output Decoding**: `SpatialUpsampler` optionally upsamples 2×. `VideoDecoder` or `NADiffusionDecoder` (DiffVAE) and `AudioDecoder` convert latents back to pixels/spectrograms, and the `Vocoder` produces the final audio waveform. [packages/ltx-core/README.md:37-41]()

**Sources:** [packages/ltx-core/README.md:32-52](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143]()

## Installation and Build Configuration

The `ltx-core` package is managed through the `uv` build system, optimized for CUDA 13.2. [packages/ltx-core/pyproject.toml:50-52]()

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `torch` | ~=2.7 | Core deep learning framework (CUDA 13.2). [packages/ltx-core/pyproject.toml:8-8]() |
| `torchaudio` | Latest | Audio processing utilities. [packages/ltx-core/pyproject.toml:9-9]() |
| `einops` | Latest | Tensor shape manipulation. [packages/ltx-core/pyproject.toml:13-13]() |
| `transformers` | >=5.8.0, <5.15 | HF transformers library for Gemma 4. [packages/ltx-core/pyproject.toml:21-21]() |
| `safetensors` | Latest | Safe tensor serialization. [packages/ltx-core/pyproject.toml:22-22]() |
| `accelerate` | Latest | Multi-GPU support. [packages/ltx-core/pyproject.toml:23-23]() |
| `natten` | 0.21.7 | Neighborhood Attention for DiffVAE. [packages/ltx-core/pyproject.toml:38-38]() |

### Optimization Backends

- **FP8 Scaled MM**: Uses `torch._scaled_mm` for efficient FP8 matrix multiplication. [packages/ltx-core/README.md:121-123]()
- **FP8 Cast**: `Fp8CastLinear` stores weights in FP8 and upcasts during forward, supporting stochastic rounding via Triton kernels. [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-116]()
- **Block Streaming**: Memory-efficient inference that streams transformer blocks through the GPU one at a time from CPU or disk. [packages/ltx-core/README.md:11-11](), [packages/ltx-core/README.md:59-60]()
- **NVFP4**: Support for Blackwell-native FP4 quantization via `ltx-kernels`. [packages/ltx-core/README.md:58-58]()

**Sources:** [packages/ltx-core/pyproject.toml:1-63](), [packages/ltx-core/README.md:117-124](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:17-52]()

## Summary

The `ltx-core` package provides the fundamental building blocks for LTX-2:
- **Models**: Dual-stream transformer (`LTXModel`), Video/Audio VAEs (including Neighborhood Attention based DiffVAE), and Gemma Text Encoder.
- **Diffusion**: Schedulers, Guiders, and Noisers following a modular protocol-based design.
- **Loading & Efficiency**: Utilities for loading weights via `SingleGPUModelBuilder`, fusing LoRA adapters, multiple FP8/FP4 quantization paths, and block streaming for memory-constrained environments.

For detailed documentation on specific components, refer to the sub-pages linked in the [Purpose and Scope](#purpose-and-scope) section. For pipeline implementations using these components, refer to page 4 (LTX-Pipelines Package). For training workflows, see page 5 (LTX-Trainer Package).

---

