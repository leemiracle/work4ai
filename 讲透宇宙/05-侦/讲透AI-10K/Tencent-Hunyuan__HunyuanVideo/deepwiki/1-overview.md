<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/PenguinVideoBenchmark.csv](assets/PenguinVideoBenchmark.csv)
- [assets/video_poster.png](assets/video_poster.png)

</details>



HunyuanVideo is an open-source video generation foundation model that generates videos from text prompts using a diffusion-based approach. This document provides a high-level overview of the system architecture, core components, and primary execution flows. For detailed information about specific features such as memory optimization and multi-GPU inference, see [Advanced Features](#5). For installation procedures, see [Installation and Setup](#3).

**Sources:** [README.md:1-52](), [README.md:131-148]()

## Purpose and Scope

HunyuanVideo enables text-to-video generation through a latent space diffusion model with the following characteristics:

- **Model Scale**: 13+ billion parameters, the largest open-source video generation model
- **Output Quality**: Supports 720p (720×1280) and 540p (544×960) resolutions at 129 frames (~5 seconds)
- **Architecture**: Unified image-video generation using a "Dual-stream to Single-stream" transformer design
- **Deployment**: Single-GPU and multi-GPU inference with memory optimization strategies

The system bridges the gap between closed-source and open-source video foundation models, providing comparable performance to leading proprietary solutions.

**Sources:** [README.md:131-135](), [README.md:222-234]()

## System Architecture

HunyuanVideo operates on a spatial-temporally compressed latent space, transforming text prompts into video outputs through iterative denoising. The system consists of four primary components that work together in a pipeline architecture.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["sample_video.py<br/>Command-line interface"]
        WebUI["gradio_server.py<br/>Web interface on port 8081"]
        ShellScript["run_sample_video.sh<br/>Preconfigured execution"]
    end
    
    subgraph "Inference Orchestration"
        Sampler["HunyuanVideoSampler<br/>hyvideo/inference.py<br/>Top-level API"]
        Pipeline["HunyuanVideoPipeline<br/>Coordinates generation"]
        Config["parse_args()<br/>hyvideo/config.py<br/>Configuration management"]
    end
    
    subgraph "Core Model Components"
        VAE["AutoencoderKLCausal3D<br/>hyvideo/vae/autoencoder_kl_causal_3d.py<br/>3D VAE: 4x8x16 compression"]
        Transformer["HYVideoDiffusionTransformer<br/>hyvideo/modules/models.py<br/>Dual→Single Stream<br/>20 double blocks + 40 single blocks"]
        TextEnc1["MLLM Text Encoder<br/>LLaVA-LLaMA-3-8B<br/>4096-dim embeddings"]
        TextEnc2["CLIP Text Encoder<br/>CLIP-ViT-L/14<br/>768-dim embeddings"]
    end
    
    subgraph "Scheduling System"
        Scheduler["FlowMatchDiscreteScheduler<br/>flow_match.py<br/>Euler solver, shift=7.0"]
    end
    
    subgraph "Storage"
        Checkpoints[("Model Weights<br/>ckpts/")]
        Output[("Generated Videos<br/>results/")]
    end
    
    CLI --> Config
    WebUI --> Config
    ShellScript --> CLI
    
    Config --> Sampler
    Sampler --> Pipeline
    
    Pipeline --> Transformer
    Pipeline --> VAE
    Pipeline --> TextEnc1
    Pipeline --> TextEnc2
    Pipeline --> Scheduler
    
    Checkpoints --> Sampler
    Pipeline --> Output
```

**Description:** The system architecture flows from user interfaces through configuration management to the core inference engine. The `HunyuanVideoSampler` class serves as the primary API, coordinating between the pipeline orchestrator and four model components: the diffusion transformer, 3D VAE, and dual text encoders. The scheduler manages the denoising timestep progression.

**Sources:** [README.md:138-148](), [hyvideo/inference.py](), [hyvideo/config.py]()

## Core Components

The following table maps high-level system components to their code implementations:

| Component | Implementation | File Location | Purpose |
|-----------|---------------|---------------|---------|
| **Inference API** | `HunyuanVideoSampler` | [hyvideo/inference.py]() | Top-level inference orchestration |
| **Pipeline** | `HunyuanVideoPipeline` | [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py]() | Manages end-to-end generation flow |
| **Diffusion Model** | `HYVideoDiffusionTransformer` | [hyvideo/modules/models.py]() | 13B parameter transformer with dual-to-single stream architecture |
| **VAE Encoder** | `AutoencoderKLCausal3D` with `EncoderCausal3D` | [hyvideo/vae/autoencoder_kl_causal_3d.py]() | Compresses video to latent space (4×8×16 ratio) |
| **VAE Decoder** | `AutoencoderKLCausal3D` with `DecoderCausal3D` | [hyvideo/vae/autoencoder_kl_causal_3d.py]() | Reconstructs video from latents (4× temporal, 8× spatial upsampling) |
| **MLLM Encoder** | `TextEncoder` with LLaVA backbone | [hyvideo/text_encoder.py]() | Primary text encoding (4096-dim) |
| **CLIP Encoder** | `TextEncoder2` with CLIP backbone | [hyvideo/text_encoder.py]() | Secondary text encoding (768-dim) |
| **Scheduler** | `FlowMatchDiscreteScheduler` | [hyvideo/diffusion/schedulers/flow_match.py]() | Manages denoising timesteps with flow matching |
| **Configuration** | `parse_args()` function | [hyvideo/config.py]() | Parses and validates inference parameters |

**Sources:** [hyvideo/inference.py](), [hyvideo/modules/models.py](), [hyvideo/vae/autoencoder_kl_causal_3d.py](), [hyvideo/text_encoder.py](), [hyvideo/diffusion/schedulers/flow_match.py](), [hyvideo/config.py]()

### Component Interactions

```mermaid
graph LR
    subgraph "Text Processing Pipeline"
        UserPrompt["User Text Prompt"]
        PromptRewrite["PromptRewriter<br/>hyvideo/prompt_rewrite.py"]
        MLLMEnc["TextEncoder<br/>llava_next_qwen_tokenizer<br/>llava_next_encoder"]
        TokenRefine["SingleTokenRefiner<br/>modules/posemb_layers.py<br/>Bidirectional refinement"]
        CLIPEnc["TextEncoder2<br/>clip_tokenizer<br/>clip_encoder"]
    end
    
    subgraph "Latent Generation"
        Noise["Gaussian Noise<br/>torch.randn()"]
        DiT["HYVideoDiffusionTransformer<br/>forward()"]
        FlowSched["FlowMatchDiscreteScheduler<br/>set_timesteps()<br/>scale_model_input()"]
    end
    
    subgraph "Decoding"
        Latent["Latent Tensor<br/>shape: [B,C,T,H,W]"]
        VAEDec["AutoencoderKLCausal3D.decode()<br/>DecoderCausal3D"]
        Video["Video Output<br/>shape: [B,3,F,H,W]"]
    end
    
    UserPrompt --> PromptRewrite
    PromptRewrite --> MLLMEnc
    MLLMEnc --> TokenRefine
    UserPrompt --> CLIPEnc
    
    TokenRefine --> DiT
    CLIPEnc --> DiT
    Noise --> DiT
    FlowSched --> DiT
    
    DiT --> Latent
    Latent --> VAEDec
    VAEDec --> Video
```

**Description:** This diagram shows the data flow through specific code entities. Text prompts are optionally rewritten, then encoded by both the MLLM encoder (`TextEncoder` with LLaVA backend) and CLIP encoder (`TextEncoder2`). The MLLM embeddings pass through `SingleTokenRefiner` for bidirectional attention. These embeddings condition the `HYVideoDiffusionTransformer` during iterative denoising controlled by `FlowMatchDiscreteScheduler`. The final latent representation is decoded by `AutoencoderKLCausal3D.decode()` to produce the video.

**Sources:** [hyvideo/text_encoder.py](), [hyvideo/modules/models.py](), [hyvideo/modules/posemb_layers.py](), [hyvideo/vae/autoencoder_kl_causal_3d.py](), [hyvideo/diffusion/schedulers/flow_match.py](), [hyvideo/prompt_rewrite.py]()

## Execution Entry Points

HunyuanVideo provides three primary execution interfaces:

### Command-Line Interface

The `sample_video.py` script serves as the main entry point for single-GPU inference:

```mermaid
graph TB
    Entry["sample_video.py:main()"]
    Args["parse_args(args_list)<br/>config.py:95"]
    Validate["sanity_check_args(args)<br/>config.py:488"]
    
    subgraph "Model Initialization"
        InitSampler["HunyuanVideoSampler.__init__()<br/>inference.py:40"]
        LoadModels["Load checkpoint weights<br/>load_state_dict()"]
    end
    
    subgraph "Generation Loop"
        Predict["sampler.predict()<br/>inference.py:194"]
        SaveVideo["save_videos_grid()<br/>inference.py:184"]
    end
    
    Entry --> Args
    Args --> Validate
    Validate --> InitSampler
    InitSampler --> LoadModels
    LoadModels --> Predict
    Predict --> SaveVideo
```

**Key Parameters:**
- `--prompt`: Text description for video generation
- `--video-size`: Output resolution (e.g., `720 1280`)
- `--video-length`: Number of frames (default: 129)
- `--infer-steps`: Denoising steps (default: 50)
- `--flow-shift`: Flow matching shift parameter (default: 7.0)
- `--use-cpu-offload`: Enable CPU memory offloading

**Sources:** [sample_video.py](), [hyvideo/config.py:95-488](), [hyvideo/inference.py:40-194]()

### Web Interface

The `gradio_server.py` script launches a Gradio-based web UI on port 8081:

```python
# Launched via:
# python3 gradio_server.py --flow-reverse
# SERVER_NAME=0.0.0.0 SERVER_PORT=8081 python3 gradio_server.py
```

The server initializes the same `HunyuanVideoSampler` instance and exposes a web form for parameter configuration and video generation.

**Sources:** [README.md:336-345](), [gradio_server.py]()

### Shell Scripts

Preconfigured shell scripts provide quick-start execution:

```bash
# run_sample_video.sh executes sample_video.py with default parameters
bash run_sample_video.sh
```

**Sources:** [README.md:321-334](), [run_sample_video.sh]()

## Model Architecture Hierarchy

The following diagram shows how the `HYVideoDiffusionTransformer` is structured internally:

```mermaid
graph TB
    TransModel["HYVideoDiffusionTransformer<br/>modules/models.py:HYVideoDiffusionTransformer"]
    
    subgraph "Embedding Layers"
        PatchEmb["PatchEmbed<br/>posemb_layers.py:PatchEmbed<br/>Converts video to tokens"]
        TextProj["TextProjection<br/>posemb_layers.py:TextProjection"]
        TimeEmb["TimestepEmbedder<br/>posemb_layers.py:TimestepEmbedder"]
        VecEmb["MLPEmbedder<br/>text_encoder.py:MLPEmbedder<br/>Resolution/aspect embeddings"]
        GuidEmb["GuidanceEmbedder<br/>posemb_layers.py:GuidanceEmbedder<br/>For CFG distillation"]
    end
    
    subgraph "Dual-Stream Phase"
        DoubleBlocks["20x MMDoubleStreamBlock<br/>modules/models.py:327<br/>Parallel img/txt processing"]
        ImgMod["ModulateDiT<br/>Modulates image tokens"]
        TxtMod["ModulateDiT<br/>Modulates text tokens"]
        ImgAttn["Attention<br/>attenion.py:attention<br/>Image self-attention"]
        TxtAttn["Attention<br/>attenion.py:attention<br/>Text self-attention"]
    end
    
    subgraph "Single-Stream Phase"
        SingleBlocks["40x MMSingleStreamBlock<br/>modules/models.py:408<br/>Concatenated tokens"]
        SingleMod["ModulateDiT<br/>Joint modulation"]
        SingleAttn["Attention<br/>attenion.py:attention<br/>Full attention"]
    end
    
    FinalLayer["FinalLayer<br/>modules/models.py:520<br/>Output projection"]
    
    TransModel --> PatchEmb
    TransModel --> TextProj
    TransModel --> TimeEmb
    TransModel --> VecEmb
    TransModel --> GuidEmb
    
    PatchEmb --> DoubleBlocks
    TextProj --> DoubleBlocks
    
    DoubleBlocks --> ImgMod
    DoubleBlocks --> TxtMod
    ImgMod --> ImgAttn
    TxtMod --> TxtAttn
    
    ImgAttn --> SingleBlocks
    TxtAttn --> SingleBlocks
    
    SingleBlocks --> SingleMod
    SingleMod --> SingleAttn
    
    SingleAttn --> FinalLayer
```

**Description:** The transformer processes inputs through three phases: (1) embedding layers convert video patches, text, timesteps, and conditioning vectors into tokens; (2) dual-stream phase with 20 `MMDoubleStreamBlock` instances processes image and text tokens separately through parallel attention mechanisms; (3) single-stream phase with 40 `MMSingleStreamBlock` instances processes concatenated tokens through unified attention. The `FinalLayer` projects back to latent space.

**Sources:** [hyvideo/modules/models.py:327-520](), [hyvideo/modules/posemb_layers.py](), [hyvideo/modules/attenion.py]()

## Inference Workflow

The complete inference process follows this sequence:

1. **Configuration**: `parse_args()` validates parameters and sets up inference configuration
2. **Model Loading**: `HunyuanVideoSampler.__init__()` loads VAE, transformer, and text encoders from checkpoints
3. **Text Encoding**: Text prompts are encoded by MLLM (`TextEncoder`) and CLIP (`TextEncoder2`)
4. **Token Refinement**: MLLM embeddings pass through `SingleTokenRefiner` for bidirectional processing
5. **Noise Initialization**: Gaussian noise tensor initialized in latent space shape `[B, 16, T//4, H//8, W//8]`
6. **Denoising Loop**: For `infer_steps` iterations (default: 50):
   - `FlowMatchDiscreteScheduler` computes current timestep and noise scaling
   - `HYVideoDiffusionTransformer.forward()` predicts noise
   - Latent is updated via Euler solver
7. **VAE Decoding**: `AutoencoderKLCausal3D.decode()` converts latent to video with 4× temporal and 8× spatial upsampling
8. **Output Saving**: Video saved to disk via `save_videos_grid()`

**Sources:** [hyvideo/inference.py:194-340](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py]()

## Memory and Performance Optimizations

HunyuanVideo includes several optimization mechanisms:

| Optimization | Implementation | Memory Savings | Details |
|--------------|----------------|----------------|---------|
| **CPU Offload** | `--use-cpu-offload` flag | ~20GB | Moves inactive model components to CPU via `enable_model_cpu_offload()` |
| **FP8 Quantization** | `fp8_optimization.py` | ~10GB | Stores weights in `float8_e4m3fn`, dequantizes during forward pass. See [FP8 Inference](#5.1) |
| **VAE Tiling** | `--vae-tiling` flag | Varies | Splits video into spatial/temporal tiles with blending. See [Memory Optimization](#5.3) |
| **Multi-GPU** | `xfuser` integration | Per-GPU reduction | Distributes transformer layers across GPUs using USP. See [Multi-GPU Inference](#5.2) |

**Sources:** [README.md:222-234](), [README.md:446-475](), [hyvideo/utils/fp8_optimization.py](), [hyvideo/vae/autoencoder_kl_causal_3d.py]()

## System Requirements

The system requires:

- **GPU**: NVIDIA GPU with CUDA support (minimum 60GB VRAM for 720p, 45GB for 540p)
- **Software**: PyTorch 2.4.0, CUDA 11.8 or 12.4, Flash Attention 2.6.3
- **Operating System**: Linux (tested)
- **Optional**: xDiT 0.4.0 for multi-GPU inference

For installation details, see [Dependencies and Installation](#3).

**Sources:** [README.md:222-234](), [README.md:238-291]()

---

