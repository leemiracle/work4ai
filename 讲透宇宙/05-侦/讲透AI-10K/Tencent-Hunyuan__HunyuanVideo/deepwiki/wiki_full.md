# Page: Overview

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

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/PenguinVideoBenchmark.csv](assets/PenguinVideoBenchmark.csv)
- [assets/video_poster.png](assets/video_poster.png)

</details>



This page provides an overview of the main features and capabilities of HunyuanVideo, a systematic framework for large video generation models. It outlines supported resolutions, video lengths, generation modes, and optimization techniques available in the system. For detailed installation instructions, see [Installation and Setup](#3), and for information about the underlying architecture, see [System Architecture](#2).

## Video Generation Capabilities

HunyuanVideo provides high-quality text-to-video generation with support for various resolutions, aspect ratios, and customization options.

### Supported Resolutions and Aspect Ratios

HunyuanVideo supports multiple resolutions and aspect ratios to accommodate different use cases:

| Resolution | 9:16 Aspect | 16:9 Aspect | 4:3 Aspect | 3:4 Aspect | 1:1 Aspect |
|:----------:|:-----------:|:-----------:|:----------:|:----------:|:----------:|
| 540p | 544×960×129f | 960×544×129f | 624×832×129f | 832×624×129f | 720×720×129f |
| 720p (recommended) | 720×1280×129f | 1280×720×129f | 1104×832×129f | 832×1104×129f | 960×960×129f |

All videos are generated with 129 frames by default, providing approximately 5 seconds of footage at standard frame rates.

```mermaid
graph TD
    subgraph "HunyuanVideo Resolution Options"
        Res720p["720p Resolution (Recommended)"]
        Res540p["540p Resolution"]
        
        Res720p --> AR1["9:16 Portrait (720×1280)"]
        Res720p --> AR2["16:9 Landscape (1280×720)"]
        Res720p --> AR3["4:3 Traditional (1104×832)"]
        Res720p --> AR4["3:4 Portrait (832×1104)"]
        Res720p --> AR5["1:1 Square (960×960)"]
        
        Res540p --> AR6["9:16 Portrait (544×960)"]
        Res540p --> AR7["16:9 Landscape (960×544)"]
        Res540p --> AR8["4:3 Traditional (624×832)"]
        Res540p --> AR9["3:4 Portrait (832×624)"]
        Res540p --> AR10["1:1 Square (720×720)"]
    end
```

Sources: [README.md:312-318]()

### Hardware Requirements

The system has specific GPU memory requirements based on the resolution:

| Resolution | GPU Memory Required |
|:----------:|:-------------------:|
| 720p (720×1280×129f) | ~60GB |
| 540p (544×960×129f) | ~45GB |

These requirements can be reduced by using optimization techniques like FP8 quantization and multi-GPU inference, which are described in the [Advanced Features](#5) section.

Sources: [README.md:223-227]()

## Generation Modes

HunyuanVideo offers multiple generation modes to accommodate different creative needs:

### Text-to-Video Generation

The primary functionality is converting text descriptions into high-quality videos. The system processes textual prompts to generate consistent and visually appealing videos that match the prompt content.

```mermaid
sequenceDiagram
    participant User
    participant PR as "PromptRewrite"
    participant TE as "TextEncoder"
    participant DT as "DiffusionTransformer"
    participant VAE as "3D VAE Decoder"
    
    User->>PR: Input text prompt
    Note over PR: Optional prompt enhancement
    PR->>TE: Enhanced prompt
    TE->>DT: Text embeddings
    Note over DT: Generate latent representation<br>from noise
    DT->>VAE: Latent video representation
    VAE->>User: Final rendered video
```

Sources: [README.md:127-134](), [README.md:147-187]()

### Prompt Rewrite Modes

To enhance generation quality, HunyuanVideo includes a prompt rewrite model with two operational modes:

1. **Normal Mode**: Focuses on accurately interpreting user intent, ensuring the model correctly understands the provided instructions.

2. **Master Mode**: Enhances descriptions of composition, lighting, and camera movement to generate higher visual quality videos, though it may occasionally sacrifice some semantic details.

The prompt rewrite model is based on the Hunyuan-Large model and can significantly improve generation quality by adapting user prompts to the model's preferred style.

Sources: [README.md:175-187](), [README_zh.md:182-187]()

## Core Components

HunyuanVideo consists of several sophisticated components that work together to generate videos from text:

```mermaid
graph TD
    subgraph "HunyuanVideo Core Components"
        TextPrompt["Text Prompt"] --> PromptRewrite["Prompt Rewrite Model"]
        PromptRewrite --> MLLM["MLLM Text Encoder"]
        PromptRewrite --> CLIP["CLIP Text Encoder"]
        
        MLLM --> TextEmbed["Text Embeddings"]
        CLIP --> TextEmbed
        
        Noise["Gaussian Noise"] --> DiT["Diffusion Transformer"]
        TextEmbed --> DiT
        
        DiT --> Latent["Latent Representation"]
        Latent --> VAE["3D VAE Decoder"]
        
        VAE --> Video["Generated Video"]
    end
```

Sources: [README.md:135-145](), [README.md:147-173]()

### MLLM Text Encoder

HunyuanVideo employs a Multimodal Large Language Model (MLLM) with a decoder-only structure as its text encoder, offering several advantages:

- Better image-text alignment in feature space compared to traditional T5 encoders
- Superior ability in image detail description and complex reasoning
- Can function as a zero-shot learner by following system instructions

The text encoder includes a bidirectional token refiner to enhance text features for better guidance of the diffusion process.

Sources: [README.md:160-166](), [README_zh.md:166-174]()

### 3D VAE

The system uses a 3D Variational Autoencoder with CausalConv3D to compress videos in spatial and temporal dimensions:

- Time dimension compression: 4x
- Spatial dimension compression: 8x
- Channel compression: 16x

This efficient compression reduces the number of tokens for the diffusion transformer, enabling generation at higher resolutions and frame rates.

Sources: [README.md:168-172](), [README_zh.md:177-180]()

### Diffusion Transformer Architecture

HunyuanVideo employs a "Dual-stream to Single-stream" hybrid transformer design:

- **Dual-stream phase**: Video and text tokens are processed independently through separate transformer blocks
- **Single-stream phase**: Video and text tokens are concatenated and processed together for multimodal fusion

This architecture captures complex interactions between visual and semantic information, enhancing the model's generation capabilities.

Sources: [README.md:149-158](), [README_zh.md:158-163]()

## Optimization Features

HunyuanVideo includes several optimization techniques to improve performance and reduce hardware requirements:

```mermaid
graph TD
    subgraph "HunyuanVideo Optimization Options"
        Single["Single GPU Inference"]
        FP8["FP8 Quantization"]
        MultiGPU["Multi-GPU Parallel Inference"]
        CPU["CPU Offloading"]
        
        Single --> HighMem["High Memory Usage (60GB for 720p)"]
        
        Single --> FP8
        FP8 --> ReducedMem["Reduced Memory (~10GB saving)"]
        
        Single --> MultiGPU
        MultiGPU --> Speedup["Increased Speed (up to 5.64x with 8 GPUs)"]
        
        Single --> CPU
        CPU --> MemSaving["Additional Memory Savings"]
    end
```

Sources: [README.md:360-441](), [README.md:446-471]()

### FP8 Quantization

By using FP8 quantized weights, memory usage can be reduced by approximately 10GB. This makes it possible to run the model on GPUs with less VRAM without significantly sacrificing generation quality.

Sources: [README.md:446-471](), [README_zh.md:446-471]()

### Multi-GPU Inference with xDiT

HunyuanVideo supports parallel inference across multiple GPUs using xDiT's Unified Sequence Parallelism (USP). This can significantly improve generation speed:

| Number of GPUs | Latency (sec) for 1280x720 (129 frames, 50 steps) | Speedup |
|:--------------:|:------------------------------------------------:|:-------:|
| 1 | 1904.08 | 1.00x |
| 2 | 934.09 | 2.04x |
| 4 | 514.08 | 3.70x |
| 8 | 337.58 | 5.64x |

The system supports various parallel configurations with different combinations of GPU counts and model parallelism strategies.

Sources: [README.md:360-440](), [README_zh.md:363-441]()

### CPU Offloading

For high-resolution video generation, CPU offloading can be enabled to save GPU memory by temporarily moving model parameters to CPU RAM when not in use.

Sources: [README.md:353-358]()

## User Interfaces

HunyuanVideo provides multiple ways to interact with the system:

```mermaid
graph TD
    subgraph "HunyuanVideo User Interfaces"
        CLI["Command Line Interface<br>(sample_video.py)"]
        Web["Web Interface<br>(gradio_server.py)"]
        HF["HuggingFace Integration<br>(diffusers library)"]
        
        CLI --> Options["Configuration Options<br>Resolution, Steps, Seed, etc."]
        Web --> Interactive["Interactive UI<br>with Preview"]
        HF --> Pipeline["Standard Pipeline API"]
    end
```

Sources: [README.md:317-339](), [README.md:12-23]()

### Command Line Interface

The system provides a flexible command-line interface through `sample_video.py` with numerous configuration options:

| Parameter | Default | Description |
|:----------|:--------|:------------|
| `--prompt` | None | Text prompt for video generation |
| `--video-size` | 720 1280 | Height and width of generated video |
| `--video-length` | 129 | Number of frames in the video |
| `--infer-steps` | 50 | Number of denoising steps |
| `--embedded-cfg-scale` | 6.0 | Classifier-free guidance scale |
| `--flow-shift` | 7.0 | Shift factor for flow matching schedulers |
| `--flow-reverse` | False | Enable reverse flow direction (t=1 → t=0) |
| `--seed` | None | Random seed for reproducibility |
| `--use-cpu-offload` | False | Enable CPU offloading to save memory |
| `--save-path` | ./results | Path to save the generated video |

Sources: [README.md:343-357](), [README_zh.md:345-359]()

### Web Interface

HunyuanVideo includes a Gradio-based web interface that provides an intuitive way to generate videos without using the command line. The server can be started with:

```
python3 gradio_server.py --flow-reverse
```

Sources: [README.md:334-339](), [README_zh.md:336-341]()

### HuggingFace Integration

The model has been integrated into the HuggingFace Diffusers library, allowing it to be used with a standard pipeline API that's compatible with the broader HuggingFace ecosystem.

Sources: [README.md:21-22](), [README.md:47]()

## Benchmarks and Evaluation

HunyuanVideo has been evaluated against several closed-source video generation models and demonstrates strong performance across multiple metrics:

| Model | Text Alignment | Motion Quality | Visual Quality | Overall | Ranking |
|:------|:-------------:|:-------------:|:-------------:|:-------:|:-------:|
| HunyuanVideo | 61.8% | 66.5% | 95.7% | 41.3% | 1 |
| CNTopA | 62.6% | 61.7% | 95.6% | 37.7% | 2 |
| CNTopB | 60.1% | 62.9% | 97.7% | 37.5% | 3 |
| GEN-3 alpha | 47.7% | 54.7% | 97.5% | 27.4% | 4 |
| Luma1.6 | 57.6% | 44.2% | 94.1% | 24.8% | 5 |
| CNTopC | 48.4% | 47.2% | 96.3% | 24.6% | 6 |

The evaluation was conducted using 1,533 prompts and assessed by professional evaluators on text alignment, motion quality, and visual quality.

Sources: [README.md:183-215](), [README_zh.md:192-220]()

## Comparison with Penguin Video Benchmark

HunyuanVideo includes a benchmark dataset of prompts (Penguin Video Benchmark) for standardized evaluation and comparison with other video generation models. This benchmark contains a diverse set of prompts covering various subjects, styles, and complexity levels.

Sources: [README.md:45](), [assets/PenguinVideoBenchmark.csv:1-553]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)

</details>



This document outlines the licensing terms that govern the use, modification, and distribution of HunyuanVideo. Understanding these terms is essential for legal compliance when using or building upon this technology.

## Tencent Hunyuan Community License Agreement

HunyuanVideo is primarily licensed under the Tencent Hunyuan Community License Agreement, which sets specific terms and territorial restrictions for its use.

### Territorial Scope

```mermaid
flowchart TD
    A["License Territorial Scope"]
    A --> B["Applies Worldwide EXCEPT"]
    B --> C["European Union"]
    B --> D["United Kingdom"]
    B --> E["South Korea"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

**Important**: The Tencent Hunyuan Community License Agreement **does not apply** in the European Union, United Kingdom, and South Korea. Any use of HunyuanVideo in these territories is unlicensed and unauthorized.

Sources: [LICENSE.txt:3-3](), [LICENSE.txt:17-17](), [LICENSE.txt:34-34]()

### License Grant

The license grants users a non-exclusive, non-transferable, and royalty-free limited right to use, reproduce, distribute, create derivative works, and make modifications to HunyuanVideo within the defined Territory, subject to compliance with the license terms and Acceptable Use Policy.

Sources: [LICENSE.txt:20-21]()

### Commercial Terms

For entities with significant user bases, special licensing considerations apply:

```mermaid
flowchart TD
    A["Commercial Usage Threshold"] --> B{"Monthly Active Users > 100 million?"}
    B -->|"Yes"| C["Must request specific license from Tencent"]
    B -->|"No"| D["Standard Community License applies"]
    
    style A stroke-width:2px
```

If your products or services have more than 100 million monthly active users in the preceding calendar month, you must request a separate license from Tencent, which they may grant at their sole discretion.

Sources: [LICENSE.txt:29-30]()

## Distribution Requirements

When distributing HunyuanVideo or derivative works to third parties, you must comply with these requirements:

```mermaid
flowchart TD
    A["Distribution Requirements"]
    A --> B["Provide license copy to recipients"]
    A --> C["Mark modified files with notices"]
    A --> D["Include Notice text file with copyright statement"]
    A --> E["Optional but encouraged: Publish experience & mark as 'Powered by Tencent Hunyuan'"]
    
    style A stroke-width:2px
```

The Notice text file must contain: "Tencent Hunyuan is licensed under the Tencent Hunyuan Community License Agreement, Copyright © 2024 Tencent. All Rights Reserved. The trademark rights of 'Tencent Hunyuan' are owned by Tencent or its affiliate."

Sources: [LICENSE.txt:22-27]()

## Usage Restrictions

The Acceptable Use Policy (included as Exhibit A in the license) prohibits various activities, including:

1. Use outside the Territory (EU, UK, South Korea)
2. Violation of applicable laws and regulations
3. Using outputs to harm others
4. Generating false information to harm others
5. Using the model for high-stakes automated decisions
6. Military purposes
7. Using outputs to improve other AI models

See the full Acceptable Use Policy for the complete list of restrictions.

Sources: [LICENSE.txt:57-77]()

## Intellectual Property

```mermaid
flowchart LR
    A["Intellectual Property Ownership"] --> B["Tencent"]
    A --> C["Licensee (You)"]
    
    B --> D["Original Tencent Hunyuan Works"]
    B --> E["Trademark rights to 'Tencent Hunyuan'"]
    
    C --> F["Your derivative works & modifications"]
    C --> G["Outputs generated by you"]
    
    style A stroke-width:2px
```

While you own your derivative works, modifications, and outputs, Tencent retains ownership of the original Tencent Hunyuan Works and associated trademarks. You may use the "Tencent Hunyuan" trademark solely to comply with attribution requirements.

Sources: [LICENSE.txt:35-39]()

## License Components and Relationships

```mermaid
graph TD
    subgraph "HunyuanVideo System"
        PrimaryLicense["Tencent Hunyuan Community License Agreement"]
        CoreComponent["HunyuanVideo Core Components"]
        
        subgraph "Third-Party Components"
            Apache["Apache 2.0 Licensed Components:
            - diffusers
            - transformers
            - safetensors
            - flux"]
            
            BSD2["BSD 2-Clause Licensed Components:
            - imageio"]
            
            BSD3["BSD 3-Clause Licensed Components:
            - torchvision
            - flash-attn
            - torch
            - pandas
            - numpy"]
            
            MIT["MIT Licensed Components:
            - einops
            - loguru
            - tqdm
            - clip-large"]
            
            Other["Other Components:
            - llava-llama3"]
        end
    end
    
    PrimaryLicense -->|"Governs"| CoreComponent
    CoreComponent -->|"Depends on"| Apache
    CoreComponent -->|"Depends on"| BSD2
    CoreComponent -->|"Depends on"| BSD3
    CoreComponent -->|"Depends on"| MIT
    CoreComponent -->|"Depends on"| Other
```

This diagram illustrates the licensing structure of HunyuanVideo, showing the primary Tencent Hunyuan Community License Agreement governing the core components, while also highlighting the dependencies on various third-party components under different licenses.

Sources: [LICENSE.txt:1-2](), [Notice:7-9](), [Notice:14-227]()

## Third-Party Components

HunyuanVideo incorporates several third-party components under different open source licenses. When using HunyuanVideo, you must also comply with the terms of these licenses:

| License Type | Components |
|--------------|------------|
| Apache License 2.0 | diffusers, transformers, safetensors, flux |
| BSD 2-Clause | imageio |
| BSD 3-Clause | torchvision, flash-attn, torch, pandas, numpy |
| MIT License | einops, loguru, tqdm, clip-large |
| Other | llava-llama3 |

The full license text for these components can be found in the Notice file of the repository.

Sources: [Notice:12-227]()

## Disclaimers and Limitation of Liability

The license includes significant disclaimers and limitations of liability:

1. Tencent is not obligated to support, update, provide training, or develop further versions
2. The software is provided "AS IS" without warranties
3. Tencent disclaims liability for damages arising from use of the software

Sources: [LICENSE.txt:40-43]()

## Summary of Licensing Obligations

When using HunyuanVideo:

1. **Territory Restriction**: Do not use in the EU, UK, or South Korea
2. **Attribution**: Include required notices when distributing
3. **Usage Compliance**: Follow the Acceptable Use Policy
4. **Commercial Threshold**: Request special license if you have >100M monthly active users
5. **Third-Party Compliance**: Respect the licenses of third-party components
6. **No AI Model Improvement**: Don't use outputs to improve other AI models

For detailed legal information, refer to the full [LICENSE.txt]() and [Notice]() files in the repository.

Sources: [LICENSE.txt:1-78](), [Notice:1-227]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/inference.py](hyvideo/inference.py)
- [hyvideo/modules/attenion.py](hyvideo/modules/attenion.py)
- [hyvideo/modules/models.py](hyvideo/modules/models.py)

</details>



This document provides a detailed overview of the HunyuanVideo system architecture, explaining how the core components interact to generate high-quality videos from text prompts. It covers the main architectural components, data flow during inference, component relationships, and integration points. For information about the installation and setup process, see [Installation and Setup](#3).

## Core Architecture Overview

HunyuanVideo uses a modular architecture with several specialized components that work together to transform text prompts into high-quality videos. The system employs a spatial-temporally compressed latent space approach with a diffusion model at its core.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>(sample_video.py)"]
        GradioUI["Web Interface<br/>(gradio_server.py)"]
        HF["HuggingFace Integration"]
    end
    
    subgraph "Core Pipeline Component"
        Pipeline["HunyuanVideoPipeline"]
    end
    
    subgraph "Model Components"
        TextEncoder["Text Encoders<br/>(MLLM + CLIP)"]
        VAE["3D Causal VAE"]
        DiT["HYVideoDiffusionTransformer"]
        Scheduler["FlowMatchScheduler"]
    end
    
    subgraph "Optimization Features"
        FP8["FP8 Quantization"]
        MultiGPU["xDiT Multi-GPU Inference"]
        CPUOffload["CPU Offloading"]
    end
    
    CLI --> Pipeline
    GradioUI --> Pipeline
    HF --> Pipeline
    
    TextEncoder --> Pipeline
    VAE --> Pipeline
    DiT --> Pipeline
    Scheduler --> Pipeline
    
    FP8 -.-> DiT
    MultiGPU -.-> DiT
    CPUOffload -.-> Pipeline
```

Sources: [README.md:135-145](), [hyvideo/inference.py:356-447]()

The diagram above shows the main components of HunyuanVideo and their relationships. The system can be accessed through multiple interfaces: a command-line interface, a Gradio web UI, or HuggingFace integration. The HunyuanVideoPipeline ties together all the model components, including text encoders, the diffusion transformer, and the VAE. Various optimization features can be enabled to improve performance or reduce memory usage.

## Data Flow During Inference

The following sequence diagram illustrates the data flow during video generation:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (CLI/Web/HF)"
    participant HVSampler as "HunyuanVideoSampler"
    participant TextEnc as "TextEncoder"
    participant DiT as "HYVideoDiffusionTransformer"
    participant Scheduler as "FlowMatchScheduler"
    participant VAE as "3D Causal VAE"
    
    User->>Interface: Text Prompt
    Interface->>HVSampler: predict(prompt, height, width, video_length, etc.)
    
    HVSampler->>TextEnc: Encode Text
    TextEnc-->>HVSampler: Text Embeddings
    
    HVSampler->>Scheduler: Initialize Schedule (flow_shift, reverse)
    
    HVSampler->>DiT: Generate Latent Representation
    
    loop For each denoising step
        DiT->>DiT: Denoising with text condition
        Scheduler->>DiT: Next timestep
    end
    
    DiT-->>HVSampler: Latent Representation
    
    HVSampler->>VAE: Decode Latents
    VAE-->>HVSampler: Video Frames
    
    HVSampler-->>Interface: Generated Video
    Interface-->>User: Video Output
```

Sources: [hyvideo/inference.py:497-673](), [README.md:136-142]()

This sequence diagram shows how user input is processed through the system:

1. A user provides a text prompt through one of the interfaces
2. The prompt is encoded into embeddings using text encoders
3. The transformer model iteratively denoises a latent representation, guided by the text embeddings
4. The final latent representation is decoded by the VAE into video frames
5. The generated video is returned to the user

## Core Components in Detail

### HunyuanVideoPipeline

The `HunyuanVideoPipeline` is the central component that orchestrates the video generation process. It coordinates between the various model components and manages the inference workflow.

```mermaid
graph TD
    subgraph "HunyuanVideoPipeline"
        init["__init__(vae, text_encoder, transformer, etc.)"]
        callFn["__call__(prompt, height, width, etc.)"]
        preprocess["_preprocess_prompt()"]
        encode["_encode_prompt()"]
        prepare["_prepare_latents()"]
        denoise["_denoise_loop()"]
        decode["_decode_latents()"]
    end
    
    subgraph "External Components"
        vae["VAE Model"]
        textEnc["Text Encoders"]
        transformer["Diffusion Transformer"]
        scheduler["Scheduler"]
    end
    
    init --> vae
    init --> textEnc
    init --> transformer
    init --> scheduler
    
    callFn --> preprocess
    preprocess --> encode
    encode --> textEnc
    encode --> prepare
    prepare --> denoise
    denoise --> transformer
    denoise --> scheduler
    denoise --> decode
    decode --> vae
```

Sources: [hyvideo/inference.py:434-446](), [README.md:136-142]()

The `HunyuanVideoPipeline` handles the entire process from preprocessing the text prompt to generating the final video. It manages model interactions, batch processing, and optimization features like CPU offloading.

### Text Encoders

HunyuanVideo utilizes two text encoders for robust text understanding:

1. **MLLM Text Encoder**: A pre-trained Multimodal Large Language Model with a decoder-only structure
2. **CLIP Text Encoder**: Provides complementary text understanding capabilities

```mermaid
graph TD
    subgraph "TextEncoder"
        encode["encode(prompt)"]
        process["process_text(tokens)"]
        hidden["get_hidden_states()"]
    end
    
    subgraph "MLLM Encoder"
        mllmTokenize["tokenize()"]
        mllmEmbed["embeddings()"]
        mllmRefiner["bidirectional_token_refiner()"]
    end
    
    subgraph "CLIP Encoder"
        clipTokenize["tokenize()"]
        clipEmbed["embeddings()"]
    end
    
    encode --> process
    process --> mllmTokenize
    process --> clipTokenize
    mllmTokenize --> mllmEmbed
    clipTokenize --> clipEmbed
    mllmEmbed --> mllmRefiner
    mllmRefiner --> hidden
    clipEmbed --> hidden
```

Sources: [README.md:160-174](), [hyvideo/inference.py:241-264]()

The text encoders convert the user's text prompt into embeddings that guide the diffusion process. The MLLM text encoder offers superior image-text alignment and complex reasoning capabilities, while CLIP provides complementary understanding.

### HYVideoDiffusionTransformer (DiT)

The transformer model is the core generative component that creates the latent representation of the video:

```mermaid
graph TD
    subgraph "HYVideoDiffusionTransformer"
        input["Input: Noise + Timestep + Text Embedding"]
        dualStream["Dual-Stream Blocks"]
        singleStream["Single-Stream Blocks"]
        output["Output: Denoised Latent"]
    end
    
    subgraph "Dual-Stream"
        videoTokens["Video Tokens"]
        textTokens["Text Tokens"]
        videoAttn["Video Self-Attention"]
        textAttn["Text Self-Attention"]
    end
    
    subgraph "Single-Stream"
        concat["Concatenated Tokens"]
        crossAttn["Cross-Modal Attention"]
    end
    
    input --> dualStream
    dualStream --> videoTokens
    dualStream --> textTokens
    videoTokens --> videoAttn
    textTokens --> textAttn
    videoAttn --> singleStream
    textAttn --> singleStream
    singleStream --> concat
    concat --> crossAttn
    crossAttn --> output
```

Sources: [README.md:158-163](), [hyvideo/inference.py:63-100]()

The HYVideoDiffusionTransformer employs a "Dual-stream to Single-stream" architecture:

1. In the dual-stream phase, video and text tokens are processed independently through multiple Transformer blocks
2. In the single-stream phase, the tokens are concatenated and processed together, allowing for effective multimodal information fusion
3. This design captures complex interactions between visual and semantic information

### 3D Causal VAE

The 3D Variational Autoencoder (VAE) compresses and decompresses video data:

```mermaid
graph LR
    subgraph "3D Causal VAE"
        encoder["Encoder (for training)"]
        decoder["Decoder (for inference)"]
    end
    
    subgraph "Input/Output"
        pixels["Pixel Space<br/>(h × w × frames × channels)"]
        latents["Latent Space<br/>(h/8 × w/8 × frames/4 × 16)"]
    end
    
    pixels --> encoder
    encoder --> latents
    latents --> decoder
    decoder --> pixels
```

Sources: [README.md:168-172](), [hyvideo/inference.py:207-214]()

The 3D VAE uses CausalConv3D to compress videos in both spatial and temporal dimensions:
- Temporal compression: 4x
- Spatial compression: 8x
- Channel compression: 16x

During inference, only the decoder part is used to convert the latent representation generated by the diffusion model back into pixel-space video frames.

### FlowMatchScheduler

The scheduler manages the denoising process:

```mermaid
graph TD
    subgraph "FlowMatchScheduler"
        init["__init__(shift, reverse, solver)"]
        setTimesteps["set_timesteps(num_steps)"]
        step["step(model_output, timestep, sample)"]
    end
    
    init --> setTimesteps
    setTimesteps --> step
```

Sources: [hyvideo/inference.py:423-432](), [hyvideo/inference.py:611-616]()

The `FlowMatchScheduler` implements a flow-matching algorithm for the diffusion process. It controls parameters like:
- `flow_shift`: Controls the distribution of sampling steps
- `reverse`: Whether to reverse the sampling direction
- `solver`: The numerical solver to use for ODE solution

## Optimization Techniques

HunyuanVideo incorporates several optimization techniques to improve performance and reduce memory requirements:

### FP8 Quantization

FP8 quantization reduces memory usage by converting model weights to 8-bit floating-point format:

```mermaid
graph TD
    original["Original FP16/FP32 Weights"]
    fp8["FP8 Quantized Weights"]
    mapping["Weight Scale Map"]
    
    convert["convert_fp8_linear()"]
    inference["Inference with FP8"]
    
    original --> convert
    convert --> fp8
    convert --> mapping
    fp8 --> inference
    mapping --> inference
```

Sources: [README.md:444-471](), [hyvideo/inference.py:200-201]()

FP8 quantization saves approximately 10GB of GPU memory with minimal impact on generation quality.

### Multi-GPU Inference with xDiT

HunyuanVideo supports parallel inference across multiple GPUs using xDiT:

```mermaid
graph TD
    subgraph "Parallel Configuration"
        ulysses["ulysses_degree (Sequence Parallelism)"]
        ring["ring_degree (Ring Parallelism)"]
    end
    
    subgraph "Parallel Implementation"
        init["initialize_model_parallel()"]
        parallelize["parallelize_transformer()"]
        forward["new_forward() with Parallel Processing"]
        gather["all_gather() Results"]
    end
    
    subgraph "Performance"
        oneGPU["1 GPU: 1904s"]
        twoGPU["2 GPUs: 934s (2.04x)"]
        fourGPU["4 GPUs: 514s (3.70x)"]
        eightGPU["8 GPUs: 338s (5.64x)"]
    end
    
    ulysses --> init
    ring --> init
    init --> parallelize
    parallelize --> forward
    forward --> gather
    
    gather --> oneGPU
    gather --> twoGPU
    gather --> fourGPU
    gather --> eightGPU
```

Sources: [README.md:360-440](), [hyvideo/inference.py:40-105](), [hyvideo/inference.py:156-181]()

The multi-GPU implementation:
1. Uses Unified Sequence Parallelism (USP) to distribute computation
2. Splits the video sequence across GPUs for parallel processing
3. Gathers results from all GPUs for the final output
4. Provides significant speedups, with up to 5.64x faster inference on 8 GPUs

### CPU Offloading

CPU offloading moves model components to CPU when not in use to reduce GPU memory usage:

```mermaid
graph TD
    enable["enable_sequential_cpu_offload()"]
    load["Load Component to GPU"]
    process["Process Data"]
    offload["Offload Component to CPU"]
    next["Move to Next Component"]
    
    enable --> load
    load --> process
    process --> offload
    offload --> next
    next --> load
```

Sources: [hyvideo/inference.py:443-446]()

This technique is particularly useful for high-resolution video generation, as it reduces peak GPU memory usage.

## User Interface Integration

HunyuanVideo provides multiple interfaces for users to interact with the system:

### Command Line Interface

```mermaid
graph TD
    sample["sample_video.py"]
    args["Parse Arguments"]
    load["Load Models & Initialize HunyuanVideoSampler"]
    predict["predict(prompt, height, width, etc.)"]
    save["Save Result"]
    
    sample --> args
    args --> load
    load --> predict
    predict --> save
```

Sources: [README.md:319-340]()

The command-line interface provides flexibility and control over all generation parameters.

### Gradio Web Interface

```mermaid
graph TD
    gradio["gradio_server.py"]
    ui["Create Gradio UI"]
    inference["Initialize HunyuanVideoSampler"]
    process["Process User Inputs"]
    generate["Generate Video"]
    display["Display Results"]
    
    gradio --> ui
    ui --> inference
    ui --> process
    process --> generate
    generate --> display
```

Sources: [README.md:335-340]()

The Gradio web interface provides a user-friendly way to interact with the model through a browser.

## Memory Requirements and Scaling

Different configurations of HunyuanVideo require different amounts of GPU memory:

| Resolution | Video Length | Frames | GPU Memory (Single GPU) | GPU Memory (FP8) |
|------------|--------------|--------|-------------------------|------------------|
| 720x1280   | 5.4s         | 129    | ~60GB                   | ~50GB            |
| 544x960    | 5.4s         | 129    | ~45GB                   | ~35GB            |

Sources: [README.md:218-235]()

For multi-GPU inference, the memory requirement per GPU is approximately reduced by a factor of N, where N is the number of GPUs used.

## Supported Resolution Configurations

HunyuanVideo supports various aspect ratios and resolutions:

| Resolution Class | 9:16 Aspect Ratio | 16:9 Aspect Ratio | 4:3 Aspect Ratio | 3:4 Aspect Ratio | 1:1 Aspect Ratio |
|------------------|-------------------|-------------------|------------------|------------------|------------------|
| 540p             | 544x960x129f      | 960x544x129f      | 624x832x129f     | 832x624x129f     | 720x720x129f     |
| 720p (recommended) | 720x1280x129f     | 1280x720x129f     | 1104x832x129f    | 832x1104x129f    | 960x960x129f     |

Sources: [README.md:310-318]()

The system uses dimension alignment to ensure optimal processing by the underlying models.

## Conclusion

HunyuanVideo's architecture provides a robust framework for high-quality video generation from text prompts. Its modular design allows for flexible deployment across different hardware configurations and use cases. The system effectively balances generation quality with practical performance considerations through various optimization techniques.

For more details on how to use the system, see [Basic Usage](#4).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/inference.py](hyvideo/inference.py)
- [hyvideo/modules/attenion.py](hyvideo/modules/attenion.py)
- [hyvideo/modules/models.py](hyvideo/modules/models.py)

</details>



This document provides an overview of the four major model components that comprise the HunyuanVideo system architecture: the 3D VAE, Text Encoders, Diffusion Transformer, and Prompt Rewrite Model. For detailed information about system configuration and deployment, see [Configuration System](#2.3). For information about the complete pipeline orchestration, see [Pipeline Flow](#2.2).

---

## Component Overview

HunyuanVideo's architecture consists of four specialized components that work together to generate videos from text prompts:

| Component | Primary Class/Module | Purpose | Key Characteristics |
|-----------|---------------------|---------|---------------------|
| **3D VAE** | `AutoencoderKLCausal3D` | Latent space compression/decompression | 4×8×16 compression (temporal×spatial×channel) |
| **Text Encoders** | `TextEncoder` (MLLM + CLIP) | Text prompt encoding | Dual encoder: MLLM (4096-dim) + CLIP (768-dim) |
| **Diffusion Transformer** | `HYVideoDiffusionTransformer` | Iterative denoising in latent space | Dual-stream (20 blocks) → Single-stream (40 blocks) |
| **Prompt Rewrite** | Hunyuan-Large based | Optional prompt enhancement | Normal and Master modes |

For detailed documentation on each component:
- 3D VAE architecture and tiling mechanisms: see [3D VAE](#2.1.1)
- Text encoder implementations and token optimization: see [Text Encoders](#2.1.2)
- Transformer block structure and attention mechanisms: see [Diffusion Transformer](#2.1.3)
- Prompt rewrite modes and deployment: see [Prompt Rewrite Model](#2.1.4)

---

## Component Initialization Architecture

The following diagram shows how the core components are initialized and integrated within the `HunyuanVideoSampler` class:

```mermaid
graph TB
    subgraph "Inference.from_pretrained"
        Init["Inference.from_pretrained<br/>(inference.py:144-277)"]
        
        subgraph "Component Loading"
            LoadModel["load_model()<br/>modules/__init__.py"]
            LoadVAE["load_vae()<br/>vae/__init__.py"]
            LoadText1["TextEncoder(text_encoder)<br/>text_encoder/__init__.py"]
            LoadText2["TextEncoder(text_encoder_2)<br/>text_encoder/__init__.py"]
        end
        
        subgraph "Model Instantiation"
            TransformerModel["HYVideoDiffusionTransformer<br/>models.py:396-761"]
            VAEModel["AutoencoderKLCausal3D<br/>vae.py"]
            MLLMEncoder["MLLM Text Encoder<br/>LLaVA-based"]
            CLIPEncoder["CLIP Text Encoder<br/>ViT-L/14"]
        end
    end
    
    subgraph "HunyuanVideoSampler"
        Sampler["HunyuanVideoSampler<br/>(inference.py:369-410)"]
        Pipeline["HunyuanVideoPipeline<br/>pipelines/__init__.py"]
        Scheduler["FlowMatchDiscreteScheduler<br/>schedulers/__init__.py"]
    end
    
    Init --> LoadModel
    Init --> LoadVAE
    Init --> LoadText1
    Init --> LoadText2
    
    LoadModel --> TransformerModel
    LoadVAE --> VAEModel
    LoadText1 --> MLLMEncoder
    LoadText2 --> CLIPEncoder
    
    TransformerModel --> Sampler
    VAEModel --> Sampler
    MLLMEncoder --> Sampler
    CLIPEncoder --> Sampler
    
    Sampler --> Pipeline
    Pipeline --> Scheduler
```

**Component Initialization Flow**

The initialization process follows this sequence in [hyvideo/inference.py:144-277]():

1. **Model Loading** (lines 188-204): The transformer model is instantiated via `load_model()` and optionally converted to FP8 format
2. **VAE Loading** (lines 207-214): The 3D VAE is loaded with compression ratios stored in `vae_kwargs`
3. **Text Encoder 1** (lines 241-253): MLLM text encoder initialized with prompt templates
4. **Text Encoder 2** (lines 254-264): Optional CLIP encoder for secondary text embeddings
5. **Sampler Creation** (lines 266-277): Components assembled into `HunyuanVideoSampler`
6. **Pipeline Setup** (lines 398-448): Pipeline created with scheduler in `load_diffusion_pipeline()`

**Sources:** [hyvideo/inference.py:107-448](), [hyvideo/modules/models.py:396-446]()

---

## Component Data Flow

The following diagram illustrates how data flows through the four core components during video generation:

```mermaid
flowchart TB
    subgraph Input["Input Stage"]
        Prompt["Text Prompt<br/>(string)"]
        NegPrompt["Negative Prompt<br/>(optional)"]
        Noise["Gaussian Noise<br/>latent_channels×T×H×W"]
    end
    
    subgraph PromptProcessing["Prompt Processing (Optional)"]
        PromptRewrite["Prompt Rewrite Model<br/>Hunyuan-Large based<br/>hyvideo/prompt_rewrite.py"]
    end
    
    subgraph TextEncoding["Text Encoding Stage"]
        MLLM["MLLM Text Encoder<br/>text_states: 4096-dim<br/>inference.py:241-253"]
        TokenRefiner["Token Optimizer<br/>SingleTokenRefiner<br/>models.py:514-521"]
        CLIP["CLIP Text Encoder<br/>text_states_2: 768-dim<br/>inference.py:254-264"]
    end
    
    subgraph Diffusion["Diffusion Stage"]
        Embeddings["Embedding Layers<br/>PatchEmbed, TimestepEmbedder<br/>models.py:502-540"]
        DoubleBlocks["MMDoubleStreamBlock ×20<br/>Separate img/txt streams<br/>models.py:543-557"]
        SingleBlocks["MMSingleStreamBlock ×40<br/>Concatenated stream<br/>models.py:559-573"]
        FinalLayer["FinalLayer<br/>Output projection<br/>models.py:575-581"]
        Scheduler["FlowMatchDiscreteScheduler<br/>shift=7.0, euler solver<br/>inference.py:611-616"]
    end
    
    subgraph Decoding["Decoding Stage"]
        VAEDecoder["3D VAE Decoder<br/>DecoderCausal3D<br/>4x temporal upsample<br/>8x spatial upsample"]
    end
    
    Output["Generated Video<br/>pixel space"]
    
    Prompt --> PromptRewrite
    PromptRewrite -.Optional.-> MLLM
    Prompt --> MLLM
    Prompt --> CLIP
    NegPrompt --> MLLM
    NegPrompt --> CLIP
    
    MLLM --> TokenRefiner
    TokenRefiner --> Embeddings
    CLIP --> Embeddings
    Noise --> Embeddings
    
    Embeddings --> DoubleBlocks
    DoubleBlocks --> SingleBlocks
    SingleBlocks --> FinalLayer
    
    FinalLayer --> Scheduler
    Scheduler -.Iterative<br/>50 steps.-> Embeddings
    
    Scheduler --> VAEDecoder
    VAEDecoder --> Output
```

**Data Flow Description**

1. **Text Processing**: User prompt optionally enhanced by Prompt Rewrite Model, then encoded by both MLLM and CLIP encoders
2. **Embedding**: Text embeddings and Gaussian noise converted to latent tokens via `PatchEmbed`, combined with timestep and guidance embeddings
3. **Dual-Stream Processing**: 20 `MMDoubleStreamBlock` layers process image and text tokens separately
4. **Single-stream Processing**: Tokens concatenated and processed by 40 `MMSingleStreamBlock` layers
5. **Iterative Denoising**: Flow matching scheduler performs 50 denoising steps
6. **Decoding**: Final latent representation decoded to pixel space via 3D VAE

**Sources:** [hyvideo/inference.py:498-673](), [hyvideo/modules/models.py:595-695](), [hyvideo/diffusion/pipelines/__init__.py]()

---

## Component Interface Specifications

Each component exposes specific interfaces for integration within the pipeline:

### Transformer Interface

```python
# models.py:595-606
def forward(
    x: torch.Tensor,                      # Latent input
    t: torch.Tensor,                      # Timestep [0, 1000]
    text_states: torch.Tensor,            # MLLM embeddings
    text_mask: torch.Tensor,              # Attention mask
    text_states_2: torch.Tensor,          # CLIP embeddings
    freqs_cos: torch.Tensor,              # RoPE cosine
    freqs_sin: torch.Tensor,              # RoPE sine
    guidance: torch.Tensor,               # CFG scale × 1000
    return_dict: bool
) -> Union[torch.Tensor, Dict]
```

**Key Parameters:**
- **x**: Latent tensor with shape `[batch, channels, time, height, width]`
- **t**: Diffusion timestep in range [0, 1000]
- **text_states**: MLLM embeddings (4096-dimensional)
- **text_states_2**: CLIP embeddings for modulation (768-dimensional)
- **freqs_cos/freqs_sin**: Rotary positional embeddings computed via `get_rotary_pos_embed()` [inference.py:450-495]()

### VAE Interface

The VAE provides encoding and decoding functions:
- **Encoder**: Compresses videos from pixel space to latent space with 4×8×16 compression ratio
- **Decoder**: Expands latents back to pixel space with corresponding upsampling
- **Tiling**: Optional spatial and temporal tiling for memory efficiency (enabled via `--vae-tiling`)

### Text Encoder Interface

```python
# TextEncoder initialization (inference.py:241-264)
TextEncoder(
    text_encoder_type: str,           # Model architecture
    max_length: int,                  # Token sequence length
    text_encoder_precision: str,      # Computation dtype
    tokenizer_type: str,              # Tokenizer variant
    prompt_template: dict,            # Template for formatting
    prompt_template_video: dict,      # Video-specific template
    hidden_state_skip_layer: int,     # Layer selection
    apply_final_norm: bool,           # Normalization flag
    device: str                       # Computation device
)
```

**Output Format:**
- MLLM produces `text_states` with shape `[batch, seq_len, 4096]`
- CLIP produces `text_states_2` with shape `[batch, seq_len, 768]`

**Sources:** [hyvideo/inference.py:241-264](), [hyvideo/text_encoder/__init__.py]()

---

## Component Coordination

The `HunyuanVideoPipeline` class orchestrates interaction between components:

```mermaid
graph LR
    subgraph Pipeline["HunyuanVideoPipeline"]
        direction TB
        PrepareLatents["prepare_latents()<br/>Initialize noise"]
        EncodePrompt["encode_prompt()<br/>Text encoding"]
        DenoisingLoop["Denoising Loop<br/>num_inference_steps"]
        DecodeLatents["vae.decode()<br/>Latent to pixel"]
    end
    
    subgraph Components["Component Calls"]
        TextEnc["text_encoder.encode()"]
        TextEnc2["text_encoder_2.encode()"]
        TransForward["transformer.forward()"]
        SchedulerStep["scheduler.step()"]
        VAEDecode["vae.decode()"]
    end
    
    PrepareLatents --> EncodePrompt
    EncodePrompt --> TextEnc
    EncodePrompt --> TextEnc2
    EncodePrompt --> DenoisingLoop
    
    DenoisingLoop --> TransForward
    TransForward --> SchedulerStep
    SchedulerStep -.50 iterations.-> DenoisingLoop
    
    DenoisingLoop --> DecodeLatents
    DecodeLatents --> VAEDecode
```

**Pipeline Responsibilities:**

1. **Latent Initialization** [inference.py:564-566](): Generate or load initial Gaussian noise
2. **Text Encoding** [inference.py:593-606](): Coordinate dual text encoders and prepare embeddings
3. **RoPE Computation** [inference.py:621-624](): Calculate rotary position embeddings for video dimensions
4. **Denoising Orchestration** [inference.py:648-666](): Execute transformer forward passes with scheduler
5. **VAE Decoding** [inference.py:648-666](): Convert final latents to video frames with optional tiling

**Sources:** [hyvideo/inference.py:498-673](), [hyvideo/diffusion/pipelines/__init__.py]()

---

## Memory Management Across Components

Component memory usage and optimization techniques:

| Component | Peak Memory | Optimization Techniques |
|-----------|-------------|-------------------------|
| **Transformer** | ~40GB (720p) | FP8 quantization (`--use-fp8`), Multi-GPU parallelism |
| **VAE** | ~15GB (decode) | Tiling (`--vae-tiling`), CPU offload |
| **Text Encoders** | ~5GB | CPU offload (`--use-cpu-offload`) |
| **Total (720p×129f)** | ~60GB | Combined optimizations reduce to ~25GB |

**CPU Offload Mechanism** [inference.py:443-446]():
```python
if self.use_cpu_offload:
    pipeline.enable_sequential_cpu_offload()
else:
    pipeline = pipeline.to(device)
```

When enabled, inactive model components are moved to CPU memory, significantly reducing GPU memory requirements at the cost of inference speed.

**Sources:** [hyvideo/inference.py:443-446](), [README.md:220-234]()

---

## Component Configuration

Component parameters are specified through the configuration system:

```mermaid
graph TB
    subgraph ConfigArgs["Configuration Arguments"]
        NetworkArgs["--model<br/>--precision<br/>--latent-channels"]
        ModelArgs["--vae<br/>--text-encoder<br/>--text-encoder-2"]
        DenoiseArgs["--flow-shift<br/>--flow-reverse<br/>--infer-steps"]
    end
    
    subgraph ComponentInit["Component Initialization"]
        TransformerInit["HYVideoDiffusionTransformer<br/>HUNYUAN_VIDEO_CONFIG"]
        VAEInit["load_vae(args.vae)"]
        TextInit["TextEncoder(args.text_encoder)"]
    end
    
    NetworkArgs --> TransformerInit
    ModelArgs --> VAEInit
    ModelArgs --> TextInit
    DenoiseArgs --> TransformerInit
```

**Key Configuration Parameters:**

- **Model Selection**: `--model` specifies transformer variant (`HYVideo-T/2` or `HYVideo-T/2-cfgdistill`)
- **VAE Type**: `--vae` determines compression ratios (e.g., `884` for 4×8×8 compression)
- **Text Encoder**: `--text-encoder` and `--text-encoder-2` specify MLLM and CLIP variants
- **Precision**: `--precision` and `--vae-precision` control computation dtype per component

Configuration details are parsed in [hyvideo/config.py]() and validated in `sanity_check_args()`.

**Sources:** [hyvideo/config.py](), [hyvideo/inference.py:183-277](), [hyvideo/modules/models.py:742-760]()

---

## Component Model Variants

The transformer component supports two primary configurations:

### HYVideo-T/2 (Standard)

```python
# models.py:742-750
{
    "mm_double_blocks_depth": 20,
    "mm_single_blocks_depth": 40,
    "rope_dim_list": [16, 56, 56],
    "hidden_size": 3072,
    "heads_num": 24,
    "mlp_width_ratio": 4,
}
```

- **Total Parameters**: ~13 billion
- **Architecture**: 20 dual-stream blocks + 40 single-stream blocks
- **Use Case**: Standard video generation with classifier-free guidance

### HYVideo-T/2-cfgdistill (Distilled)

```python
# models.py:751-759
{
    "mm_double_blocks_depth": 20,
    "mm_single_blocks_depth": 40,
    "rope_dim_list": [16, 56, 56],
    "hidden_size": 3072,
    "heads_num": 24,
    "mlp_width_ratio": 4,
    "guidance_embed": True,  # Additional guidance embedding
}
```

- **Additional Feature**: `GuidanceEmbedder` for distillation-based guidance
- **Use Case**: Faster inference with embedded guidance (no CFG required)

**Sources:** [hyvideo/modules/models.py:742-760]()

---

# Page: 3D VAE

# 3D VAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyvideo/vae/__init__.py](hyvideo/vae/__init__.py)
- [hyvideo/vae/autoencoder_kl_causal_3d.py](hyvideo/vae/autoencoder_kl_causal_3d.py)
- [hyvideo/vae/unet_causal_3d_blocks.py](hyvideo/vae/unet_causal_3d_blocks.py)
- [hyvideo/vae/vae.py](hyvideo/vae/vae.py)

</details>



## Purpose and Scope

The 3D VAE (Variational Autoencoder) is a core component of HunyuanVideo responsible for compressing video data into a compact latent representation and reconstructing videos from latent space. This document covers the architecture, implementation, and mechanisms of the Causal 3D VAE, including its encoder/decoder structure, causal convolution layers, and memory-efficient tiling strategies.

For information about how the VAE integrates into the complete video generation pipeline, see [Pipeline Flow](#2.2). For memory optimization techniques that leverage VAE tiling, see [Memory Optimization Techniques](#5.3).

## Architecture Overview

The 3D VAE implements a causal variational autoencoder architecture designed specifically for video data. It compresses video inputs by **4× in the temporal dimension** and **8× in the spatial dimensions**, encoding videos into a compact latent representation suitable for diffusion-based generation.

**3D VAE System Architecture**

```mermaid
graph TB
    subgraph Input["Input Video"]
        VideoIn["Video Tensor<br/>Shape: (B, 3, T, H, W)"]
    end
    
    subgraph AutoencoderKLCausal3D["AutoencoderKLCausal3D"]
        QuantConv["quant_conv<br/>Conv3d(2*C, 2*C, 1)"]
        PostQuantConv["post_quant_conv<br/>Conv3d(C, C, 1)"]
        
        subgraph Encoder["EncoderCausal3D"]
            EncConvIn["conv_in<br/>CausalConv3d"]
            EncDownBlocks["down_blocks<br/>DownEncoderBlockCausal3D[]"]
            EncMidBlock["mid_block<br/>UNetMidBlockCausal3D"]
            EncConvOut["conv_out<br/>CausalConv3d"]
        end
        
        subgraph LatentSpace["Latent Space"]
            Posterior["DiagonalGaussianDistribution<br/>mean, logvar"]
            Sampling["sample() or mode()"]
        end
        
        subgraph Decoder["DecoderCausal3D"]
            DecConvIn["conv_in<br/>CausalConv3d"]
            DecMidBlock["mid_block<br/>UNetMidBlockCausal3D"]
            DecUpBlocks["up_blocks<br/>UpDecoderBlockCausal3D[]"]
            DecConvOut["conv_out<br/>CausalConv3d"]
        end
    end
    
    subgraph Output["Output Video"]
        VideoOut["Reconstructed Video<br/>Shape: (B, 3, T, H, W)"]
    end
    
    VideoIn --> EncConvIn
    EncConvIn --> EncDownBlocks
    EncDownBlocks --> EncMidBlock
    EncMidBlock --> EncConvOut
    EncConvOut --> QuantConv
    QuantConv --> Posterior
    Posterior --> Sampling
    Sampling --> PostQuantConv
    PostQuantConv --> DecConvIn
    DecConvIn --> DecMidBlock
    DecMidBlock --> DecUpBlocks
    DecUpBlocks --> DecConvOut
    DecConvOut --> VideoOut
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:53-116](), [hyvideo/vae/vae.py:32-133](), [hyvideo/vae/vae.py:136-291]()

## Core Components

### AutoencoderKLCausal3D

The `AutoencoderKLCausal3D` class is the top-level wrapper that orchestrates encoding, decoding, and latent space operations.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `encoder` | `EncoderCausal3D` | Encodes video to latent representation |
| `decoder` | `DecoderCausal3D` | Decodes latent representation to video |
| `quant_conv` | `nn.Conv3d` | Projects encoder output to 2× latent channels (mean, logvar) |
| `post_quant_conv` | `nn.Conv3d` | Projects latent samples back to decoder input channels |
| `time_compression_ratio` | `int` | Temporal compression factor (default: 4) |
| `spatial_compression_ratio` | `int` | Spatial compression factor (default: 8) |
| `scaling_factor` | `float` | Latent scaling factor (default: 0.18215) |

**Key Methods:**

- **`encode(x)`** - Encodes input video to latent distribution. Returns `AutoencoderKLOutput` containing `DiagonalGaussianDistribution`.
- **`decode(z)`** - Decodes latent representation to video. Returns `DecoderOutput` with reconstructed video.
- **`forward(sample)`** - Full encode-decode cycle with optional posterior sampling.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:53-116](), [hyvideo/vae/autoencoder_kl_causal_3d.py:260-295](), [hyvideo/vae/autoencoder_kl_causal_3d.py:314-341]()

### EncoderCausal3D

The encoder progressively downsamples video input through multiple stages while maintaining temporal causality.

**Architecture Flow:**

```mermaid
graph LR
    Input["Input Video<br/>(B, 3, T, H, W)"] --> ConvIn["conv_in<br/>CausalConv3d<br/>3 → C₀"]
    ConvIn --> DownBlock1["DownEncoderBlock 1<br/>Spatial/Temporal Downsample"]
    DownBlock1 --> DownBlock2["DownEncoderBlock 2"]
    DownBlock2 --> DownBlockN["DownEncoderBlock N"]
    DownBlockN --> MidBlock["UNetMidBlockCausal3D<br/>with Attention"]
    MidBlock --> Norm["GroupNorm + SiLU"]
    Norm --> ConvOut["conv_out<br/>CausalConv3d<br/>C → 2*latent_channels"]
    ConvOut --> Output["Encoded Latent<br/>(B, 2*C, T/4, H/8, W/8)"]
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `in_channels` | 3 | Input video channels (RGB) |
| `out_channels` | 3 | Output channels |
| `down_block_types` | `("DownEncoderBlockCausal3D",)` | Types of downsampling blocks |
| `block_out_channels` | `(64,)` | Channel dimensions at each block |
| `layers_per_block` | 2 | Number of ResNet layers per block |
| `norm_num_groups` | 32 | Group normalization groups |
| `double_z` | `True` | Output 2× channels for mean and logvar |

**Downsampling Strategy:**

The encoder uses a staged downsampling approach where spatial downsampling occurs in earlier blocks and temporal downsampling in later blocks:

- Spatial downsampling: First `log₂(spatial_compression_ratio)` blocks
- Temporal downsampling: Last `log₂(time_compression_ratio)` blocks (excluding final block)

**Sources:** [hyvideo/vae/vae.py:32-133](), [hyvideo/vae/vae.py:48-113]()

### DecoderCausal3D

The decoder mirrors the encoder structure, progressively upsampling from latent space to reconstruct the video.

**Architecture Flow:**

```mermaid
graph LR
    Input["Latent Tensor<br/>(B, C, T/4, H/8, W/8)"] --> ConvIn["conv_in<br/>CausalConv3d"]
    ConvIn --> MidBlock["UNetMidBlockCausal3D<br/>with Attention"]
    MidBlock --> UpBlock1["UpDecoderBlock 1<br/>Spatial/Temporal Upsample"]
    UpBlock1 --> UpBlock2["UpDecoderBlock 2"]
    UpBlock2 --> UpBlockN["UpDecoderBlock N"]
    UpBlockN --> Norm["GroupNorm/SpatialNorm<br/>+ SiLU"]
    Norm --> ConvOut["conv_out<br/>CausalConv3d<br/>C → 3"]
    ConvOut --> Output["Reconstructed Video<br/>(B, 3, T, H, W)"]
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `in_channels` | 3 | Input latent channels |
| `out_channels` | 3 | Output video channels (RGB) |
| `up_block_types` | `("UpDecoderBlockCausal3D",)` | Types of upsampling blocks |
| `norm_type` | `"group"` | Normalization type (`"group"` or `"spatial"`) |
| `gradient_checkpointing` | `False` | Enable gradient checkpointing for memory efficiency |

**Upsampling Strategy:**

The decoder reverses the encoder's downsampling pattern:
- Spatial upsampling: First `log₂(spatial_compression_ratio)` blocks  
- Temporal upsampling: Remaining blocks (excluding final block)

**Sources:** [hyvideo/vae/vae.py:136-291](), [hyvideo/vae/vae.py:141-223]()

### DiagonalGaussianDistribution

Represents the latent distribution with diagonal covariance, implementing the variational bottleneck.

**Key Methods:**

```mermaid
graph TB
    Parameters["Encoded Parameters<br/>(B, 2*C, T, H, W)"] --> Split["torch.chunk(2, dim=1)"]
    Split --> Mean["mean<br/>(B, C, T, H, W)"]
    Split --> LogVar["logvar<br/>(B, C, T, H, W)<br/>clamped to [-30, 20]"]
    
    Mean --> Sample["sample(generator)"]
    LogVar --> Std["std = exp(0.5 * logvar)"]
    Std --> Sample
    Sample --> Latent["Sampled Latent<br/>z = mean + std * ε"]
    
    Mean --> Mode["mode()"]
    Mode --> DeterministicLatent["Deterministic Latent<br/>z = mean"]
    
    Mean --> KL["kl(other)"]
    LogVar --> KL
    KL --> KLDivergence["KL Divergence<br/>for loss computation"]
```

**Methods:**

- **`sample(generator)`** - Samples from the distribution: `z = mean + std * ε` where `ε ~ N(0, 1)`
- **`mode()`** - Returns the mean (deterministic, used during inference)
- **`kl(other)`** - Computes KL divergence with another distribution (or standard normal if `other=None`)
- **`nll(sample)`** - Computes negative log-likelihood of a sample

**Sources:** [hyvideo/vae/vae.py:294-355]()

## Causal 3D Convolution

The `CausalConv3d` layer is fundamental to maintaining temporal causality in video generation. Each position can only depend on previous timesteps and current spatial locations.

**Causal Padding Mechanism:**

```mermaid
graph TB
    subgraph PaddingStrategy["Causal Padding Strategy"]
        Input["Input Tensor<br/>(B, C, T, H, W)"]
        
        Pad["F.pad with mode='replicate'<br/>padding = (W_pad, W_pad, H_pad, H_pad, T_past, 0)"]
        
        Input --> Pad
        
        Spatial["Spatial: Symmetric padding<br/>pad_size = kernel_size // 2"]
        Temporal["Temporal: Left-only padding<br/>pad_size = kernel_size - 1"]
        
        Pad --> Conv3D["nn.Conv3d<br/>Standard 3D convolution"]
        Conv3D --> Output["Output Tensor<br/>Same shape as input"]
    end
    
    Spatial -.-> Pad
    Temporal -.-> Pad
```

**Implementation Details:**

The padding tuple `(kernel_size // 2, kernel_size // 2, kernel_size // 2, kernel_size // 2, kernel_size - 1, 0)` represents padding in order `(W_left, W_right, H_left, H_right, T_left, T_right)`. The temporal dimension receives asymmetric padding (`kernel_size - 1` on left, 0 on right), ensuring each frame only sees current and previous frames.

**Key Attributes:**

| Attribute | Description |
|-----------|-------------|
| `time_causal_padding` | Tuple of 6 integers defining padding for (W, H, T) dimensions |
| `pad_mode` | Padding mode (default: `'replicate'`) |
| `conv` | Underlying `nn.Conv3d` layer |

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:48-74]()

## Building Blocks

### ResnetBlockCausal3D

The basic residual block with causal 3D convolutions, forming the foundation of encoder and decoder layers.

**Block Structure:**

```mermaid
graph TB
    Input["Input Tensor"] --> Norm1["norm1<br/>GroupNorm/AdaGroupNorm/SpatialNorm"]
    Norm1 --> NonLin1["Activation<br/>SiLU/Swish"]
    NonLin1 --> UpDown1["Optional Upsample/Downsample"]
    UpDown1 --> Conv1["conv1<br/>CausalConv3d(3×3×3)"]
    
    Conv1 --> TimeEmb["time_emb_proj<br/>Optional temporal embedding"]
    TimeEmb --> Norm2["norm2<br/>GroupNorm"]
    Norm2 --> NonLin2["Activation<br/>SiLU/Swish"]
    NonLin2 --> Dropout["Dropout"]
    Dropout --> Conv2["conv2<br/>CausalConv3d(3×3×3)"]
    
    Input --> Shortcut["Optional conv_shortcut<br/>CausalConv3d(1×1×1)"]
    Input --> UpDown2["Optional Upsample/Downsample"]
    
    Conv2 --> Add["Add + Scale"]
    Shortcut --> Add
    UpDown2 -.-> Shortcut
    Add --> Output["Output Tensor"]
```

**Normalization Options:**

| `time_embedding_norm` | Normalization Type | Use Case |
|-----------------------|-------------------|----------|
| `"default"` | `GroupNorm` | Standard encoder/decoder |
| `"ada_group"` | `AdaGroupNorm` | Adaptive group normalization with temporal conditioning |
| `"spatial"` | `SpatialNorm` | Spatial normalization for decoder with latent embeddings |
| `"scale_shift"` | `GroupNorm` + modulation | Scale and shift modulation |

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:249-415]()

### UNetMidBlockCausal3D

The middle block combining residual blocks with optional causal attention mechanisms.

**Structure:**

```mermaid
graph TB
    Input["Input Tensor<br/>(B, C, T, H, W)"] --> ResNet1["ResnetBlockCausal3D 1"]
    ResNet1 --> Attention["Optional Causal Attention<br/>Attention with causal mask"]
    Attention --> ResNet2["ResnetBlockCausal3D 2"]
    ResNet2 --> MoreLayers["... more layers"]
    MoreLayers --> Output["Output Tensor<br/>(B, C, T, H, W)"]
    
    subgraph CausalAttention["Causal Attention Mechanism"]
        Reshape["Rearrange (B,C,T,H,W) → (B,T*H*W,C)"]
        AttentionMask["prepare_causal_attention_mask<br/>Each position sees only current and past"]
        AttnCompute["Attention computation"]
        ReshapeBack["Rearrange back to (B,C,T,H,W)"]
        
        Reshape --> AttentionMask
        AttentionMask --> AttnCompute
        AttnCompute --> ReshapeBack
    end
```

**Causal Attention Mask:**

The `prepare_causal_attention_mask` function creates a mask where position `i` at frame `t` can attend to all positions in frames `0` to `t`:

```
mask[i, j] = 0 if frame(j) <= frame(i)
mask[i, j] = -inf otherwise
```

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:526-628](), [hyvideo/vae/unet_causal_3d_blocks.py:37-45]()

### DownEncoderBlockCausal3D

Encoder block that progressively reduces spatial and temporal dimensions.

**Components:**

| Component | Description |
|-----------|-------------|
| `resnets` | List of `ResnetBlockCausal3D` layers (typically 2 per block) |
| `downsamplers` | Optional `DownsampleCausal3D` with stride (2,2,2) or (1,2,2) |

**Downsampling Logic:**

```mermaid
graph TB
    Input["Input<br/>(B, C_in, T, H, W)"] --> ResNet1["ResnetBlockCausal3D 1<br/>C_in → C_out"]
    ResNet1 --> ResNet2["ResnetBlockCausal3D 2<br/>C_out → C_out"]
    ResNet2 --> Decision{"Has<br/>Downsample?"}
    Decision -->|Yes| Downsample["DownsampleCausal3D<br/>CausalConv3d with stride"]
    Decision -->|No| Output1["Output<br/>(B, C_out, T, H, W)"]
    Downsample --> Output2["Output<br/>(B, C_out, T', H', W')<br/>T' = T/s_t, H' = H/s_h, W' = W/s_w"]
```

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:631-694](), [hyvideo/vae/unet_causal_3d_blocks.py:185-246]()

### UpDecoderBlockCausal3D

Decoder block that progressively increases spatial and temporal dimensions.

**Components:**

| Component | Description |
|-----------|-------------|
| `resnets` | List of `ResnetBlockCausal3D` layers (typically 3 per block) |
| `upsamplers` | Optional `UpsampleCausal3D` with scale factor (2,2,2) or (1,2,2) |

**Upsampling Logic:**

```mermaid
graph TB
    Input["Input<br/>(B, C_in, T, H, W)"] --> ResNet1["ResnetBlockCausal3D 1<br/>C_in → C_out"]
    ResNet1 --> ResNet2["ResnetBlockCausal3D 2<br/>C_out → C_out"]
    ResNet2 --> ResNetN["ResnetBlockCausal3D N"]
    ResNetN --> Decision{"Has<br/>Upsample?"}
    Decision -->|Yes| Upsample["UpsampleCausal3D<br/>F.interpolate + optional CausalConv3d"]
    Decision -->|No| Output1["Output<br/>(B, C_out, T, H, W)"]
    Upsample --> Output2["Output<br/>(B, C_out, T', H', W')<br/>T' = T*s_t, H' = H*s_h, W' = W*s_w"]
```

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:697-764](), [hyvideo/vae/unet_causal_3d_blocks.py:77-182]()

## Compression and Scaling

### Compression Ratios

The VAE achieves significant compression through staged downsampling:

**Compression Factors:**

| Dimension | Compression Ratio | Example |
|-----------|-------------------|---------|
| Temporal (T) | 4× | 129 frames → 33 latent frames |
| Height (H) | 8× | 720 pixels → 90 latent pixels |
| Width (W) | 8× | 1280 pixels → 160 latent pixels |
| Channels (C) | Variable | 3 RGB → 16 latent channels |

**Overall Compression:** For a 720×1280×129 video (3 channels), the latent representation is 16×33×90×160, achieving approximately **185× compression** in total elements.

**Latent Scaling:**

The `scaling_factor` (default 0.18215) is applied to normalize latent magnitudes:
```
z_scaled = z * scaling_factor
z = z_scaled / scaling_factor
```

This ensures latent distributions have appropriate variance for the diffusion process.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:77-85](), [hyvideo/vae/vae.py:48-49](), [hyvideo/vae/vae.py:152-153]()

## Tiling Mechanisms

The VAE implements sophisticated tiling strategies to handle videos that exceed available memory, splitting encode/decode operations into overlapping tiles that are blended together.

### Spatial Tiling

Spatial tiling splits the height and width dimensions into overlapping rectangular tiles.

**Spatial Tiling Strategy:**

```mermaid
graph TB
    subgraph TilingParams["Tiling Parameters"]
        TileSize["tile_sample_min_size<br/>Minimum tile size in pixels"]
        OverlapFactor["tile_overlap_factor = 0.25<br/>Fraction of tile that overlaps"]
        OverlapSize["overlap_size = tile_size * (1 - overlap_factor)"]
        BlendExtent["blend_extent = tile_latent_min_size * overlap_factor"]
    end
    
    subgraph EncodingProcess["Spatial Tiled Encoding"]
        SplitTiles["Split video into overlapping tiles<br/>Loop: i in [0, H, overlap_size]<br/>Loop: j in [0, W, overlap_size]"]
        EncodeTile["Encode each tile independently<br/>encoder(tile) → latent_tile"]
        BlendTiles["Blend overlapping regions<br/>blend_v() for vertical<br/>blend_h() for horizontal"]
        ConcatResult["Concatenate blended tiles"]
    end
    
    TileSize --> SplitTiles
    OverlapSize --> SplitTiles
    SplitTiles --> EncodeTile
    EncodeTile --> BlendTiles
    BlendExtent --> BlendTiles
    BlendTiles --> ConcatResult
```

**Blending Functions:**

The blending functions create smooth transitions between tiles using linear interpolation:

```
blend_h(a, b, extent):
    for x in range(extent):
        alpha = x / extent
        b[:,:,:,:,x] = a[:,:,:,:,-extent+x] * (1 - alpha) + b[:,:,:,:,x] * alpha

blend_v(a, b, extent):
    for y in range(extent):
        alpha = y / extent
        b[:,:,:,y,:] = a[:,:,:,-extent+y,:] * (1 - alpha) + b[:,:,:,y,:] * alpha
```

**Enable/Disable API:**

```python
vae.enable_spatial_tiling()   # Enable spatial tiling
vae.disable_spatial_tiling()  # Disable spatial tiling
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:361-463](), [hyvideo/vae/autoencoder_kl_causal_3d.py:343-353](), [hyvideo/vae/autoencoder_kl_causal_3d.py:144-148]()

### Temporal Tiling

Temporal tiling splits the time dimension into overlapping segments, essential for handling long videos.

**Temporal Tiling Strategy:**

```mermaid
graph TB
    subgraph TemporalParams["Temporal Tiling Parameters"]
        TileTSize["tile_sample_min_tsize<br/>Minimum tile temporal size"]
        OverlapSize["overlap_size = tsize * (1 - 0.25)"]
        BlendExtent["blend_extent = tile_latent_min_tsize * 0.25"]
    end
    
    subgraph TemporalEncode["Temporal Tiled Encoding"]
        SplitTime["Split time dimension<br/>Loop: i in [0, T, overlap_size]"]
        ExtractTile["Extract tile: video[:, :, i:i+tsize+1, :, :]<br/>+1 for causal boundary handling"]
        CheckSpatial{"Spatial<br/>tiling<br/>needed?"}
        EncodeTile["Encode tile"]
        RemoveFirst["if i > 0: tile = tile[:,:,1:,:,:]<br/>Remove duplicate first frame"]
        BlendTemporal["blend_t() between consecutive tiles"]
        ConcatTime["Concatenate along time dimension"]
    end
    
    TileTSize --> SplitTime
    OverlapSize --> SplitTime
    SplitTime --> ExtractTile
    ExtractTile --> CheckSpatial
    CheckSpatial -->|Yes| SpatialEncode["spatial_tiled_encode()"]
    CheckSpatial -->|No| DirectEncode["encoder() + quant_conv()"]
    SpatialEncode --> EncodeTile
    DirectEncode --> EncodeTile
    EncodeTile --> RemoveFirst
    RemoveFirst --> BlendTemporal
    BlendExtent --> BlendTemporal
    BlendTemporal --> ConcatTime
```

**Temporal Blending:**

```
blend_t(a, b, extent):
    for x in range(extent):
        alpha = x / extent
        b[:,:,x,:,:] = a[:,:,-extent+x,:,:] * (1 - alpha) + b[:,:,x,:,:] * alpha
```

**Enable/Disable API:**

```python
vae.enable_temporal_tiling()   # Enable temporal tiling
vae.disable_temporal_tiling()  # Disable temporal tiling

# Enable both spatial and temporal tiling
vae.enable_tiling()
```

**Tile Overlap Handling:**

The `+1` in tile extraction (`i:i+tsize+1`) accounts for the causal boundary. When processing consecutive tiles, the first frame of tile `n+1` overlaps with the last frame of tile `n`, enabling smooth temporal blending.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:465-531](), [hyvideo/vae/autoencoder_kl_causal_3d.py:355-359](), [hyvideo/vae/autoencoder_kl_causal_3d.py:138-165]()

### Combined Tiling

When both spatial and temporal tiling are enabled, the VAE applies temporal tiling at the outer level and spatial tiling within each temporal tile:

```mermaid
graph TB
    Input["Large Video<br/>(B, 3, T_large, H_large, W_large)"] --> TemporalSplit["Temporal Tiling<br/>Split into temporal segments"]
    
    TemporalSplit --> Tile1["Temporal Tile 1"]
    TemporalSplit --> Tile2["Temporal Tile 2"]
    TemporalSplit --> TileN["Temporal Tile N"]
    
    Tile1 --> SpatialCheck1{"Size exceeds<br/>spatial limit?"}
    Tile2 --> SpatialCheck2{"Size exceeds<br/>spatial limit?"}
    TileN --> SpatialCheckN{"Size exceeds<br/>spatial limit?"}
    
    SpatialCheck1 -->|Yes| SpatialTile1["Spatial Tiling<br/>on temporal tile 1"]
    SpatialCheck1 -->|No| DirectEncode1["Direct Encoding"]
    
    SpatialCheck2 -->|Yes| SpatialTile2["Spatial Tiling<br/>on temporal tile 2"]
    SpatialCheck2 -->|No| DirectEncode2["Direct Encoding"]
    
    SpatialCheckN -->|Yes| SpatialTileN["Spatial Tiling<br/>on temporal tile N"]
    SpatialCheckN -->|No| DirectEncodeN["Direct Encoding"]
    
    SpatialTile1 --> LatentTile1["Latent Tile 1"]
    DirectEncode1 --> LatentTile1
    SpatialTile2 --> LatentTile2["Latent Tile 2"]
    DirectEncode2 --> LatentTile2
    SpatialTileN --> LatentTileN["Latent Tile N"]
    DirectEncodeN --> LatentTileN
    
    LatentTile1 --> TemporalBlend["Temporal Blending<br/>blend_t()"]
    LatentTile2 --> TemporalBlend
    LatentTileN --> TemporalBlend
    
    TemporalBlend --> Output["Complete Latent<br/>(B, C, T/4, H/8, W/8)"]
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:465-498](), [hyvideo/vae/autoencoder_kl_causal_3d.py:476-480]()

## Usage and Loading

### Loading the VAE

The `load_vae()` function provides a convenient interface for loading pretrained VAE models:

**Function Signature:**

```python
def load_vae(
    vae_type: str = "884-16c-hy",
    vae_precision: str = None,
    sample_size: tuple = None,
    vae_path: str = None,
    logger = None,
    device = None
) -> Tuple[AutoencoderKLCausal3D, str, int, int]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vae_type` | `str` | VAE model identifier (default: `"884-16c-hy"`) |
| `vae_precision` | `str` | Precision type (`"fp16"`, `"bf16"`, `"fp32"`) |
| `sample_size` | `tuple` | Tiling size for spatial dimensions |
| `vae_path` | `str` | Path to VAE checkpoint directory |
| `logger` | Logger | Optional logger instance |
| `device` | `torch.device` | Device to load model onto |

**Returns:**

Tuple of `(vae, vae_path, spatial_compression_ratio, time_compression_ratio)`

**Loading Process:**

```mermaid
graph TB
    Start["load_vae()"] --> LoadConfig["Load config from vae_path<br/>AutoencoderKLCausal3D.load_config()"]
    LoadConfig --> CreateModel["Create model from config<br/>AutoencoderKLCausal3D.from_config()"]
    CreateModel --> LoadCheckpoint["Load checkpoint<br/>pytorch_model.pt"]
    LoadCheckpoint --> StripPrefix["Strip 'vae.' prefix if present"]
    StripPrefix --> LoadState["vae.load_state_dict()"]
    LoadState --> SetPrecision["Convert to specified precision<br/>vae.to(dtype)"]
    SetPrecision --> FreezeParams["vae.requires_grad_(False)"]
    FreezeParams --> MoveDevice["Move to device<br/>vae.to(device)"]
    MoveDevice --> SetEval["vae.eval()"]
    SetEval --> Return["Return vae, path, compression ratios"]
```

**Example Usage:**

```python
from hyvideo.vae import load_vae

# Load VAE with default settings
vae, vae_path, spatial_ratio, temporal_ratio = load_vae(
    vae_type="884-16c-hy",
    vae_precision="bf16",
    device="cuda"
)

# spatial_ratio = 8, temporal_ratio = 4
```

**Sources:** [hyvideo/vae/__init__.py:8-62]()

### Inference Examples

**Encoding a Video:**

```python
# Input video: (B, 3, T, H, W)
video = torch.randn(1, 3, 129, 720, 1280).to(device)

# Encode to latent distribution
posterior = vae.encode(video).latent_dist

# Sample from distribution (for training)
z = posterior.sample()  # (1, 16, 33, 90, 160)

# Or use mode (deterministic, for inference)
z = posterior.mode()
```

**Decoding a Latent:**

```python
# Latent: (B, C, T/4, H/8, W/8)
z = torch.randn(1, 16, 33, 90, 160).to(device)

# Decode to video
reconstructed = vae.decode(z).sample  # (1, 3, 129, 720, 1280)
```

**Using Tiling for Large Videos:**

```python
# Enable tiling for memory efficiency
vae.enable_tiling()

# Encode large video
large_video = torch.randn(1, 3, 257, 1080, 1920).to(device)
posterior = vae.encode(large_video).latent_dist
z = posterior.mode()

# Decode with tiling
reconstructed = vae.decode(z).sample

# Disable tiling
vae.disable_tiling()
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:260-295](), [hyvideo/vae/autoencoder_kl_causal_3d.py:314-341](), [hyvideo/vae/autoencoder_kl_causal_3d.py:150-165]()

## Configuration

### Default VAE Configuration

The HunyuanVideo VAE uses the following default configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `in_channels` | 3 | RGB input channels |
| `out_channels` | 3 | RGB output channels |
| `latent_channels` | 16 | Latent space channels |
| `block_out_channels` | `(128, 256, 512, 512)` | Channel dimensions at each block level |
| `down_block_types` | `("DownEncoderBlockCausal3D",) * 4` | Four downsampling blocks |
| `up_block_types` | `("UpDecoderBlockCausal3D",) * 4` | Four upsampling blocks |
| `layers_per_block` | 2 | ResNet layers per encoder/decoder block |
| `norm_num_groups` | 32 | Group normalization groups |
| `spatial_compression_ratio` | 8 | Spatial downsampling factor (2³) |
| `time_compression_ratio` | 4 | Temporal downsampling factor (2²) |
| `mid_block_add_attention` | `True` | Enable attention in middle block |
| `scaling_factor` | 0.18215 | Latent scaling normalization |

**Block Channel Progression:**

```
Input (3) → 128 → 256 → 512 → 512 (latent 16) → 512 → 512 → 256 → 128 → Output (3)
          ↓2x    ↓2x    ↓2x    ↓2x            ↑2x    ↑2x    ↑2x    ↑2x
```

With spatial 8× and temporal 4× compression, a 720×1280×129 frame video becomes a 90×160×33 latent.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:64-82](), [hyvideo/vae/vae.py:37-50](), [hyvideo/vae/vae.py:141-154]()

---

# Page: Text Encoders

# Text Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ckpts/README.md](ckpts/README.md)
- [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py](hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py)

</details>



## Purpose and Scope

This document details the dual text encoder architecture used in HunyuanVideo for conditioning video generation. HunyuanVideo employs two complementary text encoders: a Multimodal Large Language Model (MLLM) and CLIP, which work together to provide rich semantic guidance for the diffusion transformer. This page covers the architecture, preprocessing requirements, and integration of both encoders into the video generation pipeline.

For information about the diffusion transformer that consumes these text embeddings, see [Diffusion Transformer](#2.1.3). For prompt enhancement before text encoding, see [Prompt Rewrite Model](#2.1.4).

---

## Architecture Overview

HunyuanVideo uses a **dual text encoder architecture** that combines an MLLM-based encoder with CLIP to capture both detailed semantic information and general text-image alignment. This design departs from traditional approaches (CLIP + T5-XXL) used in other text-to-video models.

```mermaid
graph TB
    subgraph "Text Encoding Pipeline"
        UserPrompt["User Text Prompt"]
        
        subgraph "MLLM Encoder Path"
            MLLM["llava-llama-3-8b<br/>Decoder-Only MLLM"]
            TokenRefiner["SingleTokenRefiner<br/>Bidirectional refinement"]
            MLLMEmbed["MLLM Embeddings<br/>4096 dimensions"]
        end
        
        subgraph "CLIP Encoder Path"
            CLIP["clip-vit-large-patch14<br/>OpenAI CLIP"]
            CLIPEmbed["CLIP Embeddings<br/>768 dimensions"]
        end
        
        Transformer["HYVideoDiffusionTransformer<br/>Text conditioning"]
    end
    
    UserPrompt --> MLLM
    UserPrompt --> CLIP
    MLLM --> TokenRefiner
    TokenRefiner --> MLLMEmbed
    CLIP --> CLIPEmbed
    MLLMEmbed --> Transformer
    CLIPEmbed --> Transformer
```

**Dual Text Encoder System Architecture**

The MLLM encoder provides detailed semantic understanding through a decoder-only architecture with 4096-dimensional embeddings, enhanced by a bidirectional token refiner. CLIP provides complementary 768-dimensional embeddings that ensure general text-video alignment. Both embedding streams feed into the diffusion transformer for multimodal conditioning.

Sources: [README.md:163-169](), [README.md:138-148]()

---

## MLLM Text Encoder

### Design Rationale

HunyuanVideo uses a pre-trained Multimodal Large Language Model with a **decoder-only structure** as its primary text encoder, offering several advantages over traditional CLIP + T5-XXL architectures:

| **Advantage** | **Description** |
|---------------|-----------------|
| **Better Image-Text Alignment** | MLLM undergoes visual instruction finetuning, achieving superior image-text alignment in feature space compared to T5-XXL, reducing difficulty in instruction following for diffusion models |
| **Superior Detail Description** | Demonstrates better ability in image detail description and complex reasoning compared to CLIP |
| **Zero-Shot Learning** | Can act as a zero-shot learner by following system instructions prepended to user prompts, helping text features focus on key information |
| **Causal Attention** | Uses causal (decoder-only) attention mechanism, which differs from T5-XXL's bidirectional attention |

Sources: [README.md:163-169]()

### Model Architecture

The MLLM encoder is based on **llava-llama-3-8b-v1_1-transformers**, a LLaVA model built on LLaMA-3-8B:

```mermaid
graph LR
    subgraph "MLLM Processing Chain"
        Input["Text Prompt"]
        
        subgraph "llava-llama-3-8b"
            Tokenizer["LLaMA-3 Tokenizer"]
            LangModel["Language Model<br/>LLaMA-3-8B base<br/>Decoder-only"]
            CausalAttn["Causal Attention<br/>Unidirectional"]
        end
        
        InitEmbed["Initial Embeddings<br/>4096-dim<br/>Causal features"]
        
        Refiner["SingleTokenRefiner<br/>Bidirectional enhancement"]
        
        FinalEmbed["Final Embeddings<br/>4096-dim<br/>Enhanced features"]
    end
    
    Input --> Tokenizer
    Tokenizer --> LangModel
    LangModel --> CausalAttn
    CausalAttn --> InitEmbed
    InitEmbed --> Refiner
    Refiner --> FinalEmbed
```

**MLLM Encoder Processing Flow**

Sources: [README.md:163-169](), [ckpts/README.md:63-76]()

### Token Refiner

Since the MLLM uses **causal attention** (unidirectional) while T5-XXL traditionally uses **bidirectional attention** that produces better text guidance for diffusion models, HunyuanVideo introduces a **bidirectional token refiner** (`SingleTokenRefiner`) to enhance the text features:

**Purpose**: Compensate for the unidirectional nature of causal attention by applying bidirectional refinement to MLLM outputs, improving text conditioning quality for the diffusion process.

**Integration**: The token refiner is part of the text projection layers in the transformer and processes MLLM embeddings before they enter the main transformer blocks.

Sources: [README.md:163-169]()

### Model Source and Preprocessing

#### Downloading the MLLM Model

The MLLM model is downloaded from HuggingFace:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download xtuner/llava-llama-3-8b-v1_1-transformers \
    --local-dir ./llava-llama-3-8b-v1_1-transformers
```

**Model Details**:
- **Provider**: xtuner (Xtuner project)
- **Base Model**: llava-llama-3-8b-v1_1-transformers
- **Size**: ~8B parameters
- **Format**: HuggingFace Transformers format

Sources: [ckpts/README.md:63-76]()

#### Preprocessing for Memory Efficiency

To save GPU memory during model loading, the language model components are **separated from the full LLaVA model** using [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py:9-24]():

```bash
cd HunyuanVideo
python hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py \
    --input_dir ckpts/llava-llama-3-8b-v1_1-transformers \
    --output_dir ckpts/text_encoder
```

**Preprocessing Operation**:
1. Loads the full `LlavaForConditionalGeneration` model
2. Extracts only the `language_model` component (LLaMA-3-8B)
3. Extracts the `tokenizer` component
4. Saves both to the `text_encoder` directory

This separation allows loading only the necessary language model components without the full multimodal LLaVA architecture, reducing GPU memory requirements during inference.

**File Structure After Preprocessing**:
```
ckpts/
├── llava-llama-3-8b-v1_1-transformers/  # Full model (source)
└── text_encoder/                         # Extracted components (used in inference)
    ├── config.json
    ├── tokenizer.json
    ├── tokenizer_config.json
    └── model weights...
```

Sources: [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py:9-24](), [ckpts/README.md:72-76]()

---

## CLIP Text Encoder

### Model Architecture

HunyuanVideo uses **clip-vit-large-patch14** from OpenAI as a secondary text encoder:

| **Specification** | **Value** |
|-------------------|-----------|
| **Model** | clip-vit-large-patch14 |
| **Provider** | OpenAI |
| **Output Dimensions** | 768 |
| **Architecture** | Vision Transformer (ViT) encoder |
| **Attention Type** | Bidirectional |

**Role**: Provides complementary text embeddings with general text-image alignment capabilities. While the MLLM encoder captures detailed semantic information, CLIP provides broader alignment and acts as a stabilizing conditioning signal.

Sources: [README.md:163-169](), [ckpts/README.md:78-85]()

### Downloading the CLIP Model

```bash
cd HunyuanVideo/ckpts
huggingface-cli download openai/clip-vit-large-patch14 \
    --local-dir ./text_encoder_2
```

**Note**: CLIP is stored in the `text_encoder_2` directory to distinguish it from the MLLM encoder in `text_encoder`.

Sources: [ckpts/README.md:78-85]()

---

## Integration with Pipeline

### Text Encoding in the Generation Pipeline

```mermaid
graph TB
    subgraph "Input Stage"
        Prompt["User Prompt<br/>Raw text input"]
    end
    
    subgraph "Text Encoding Stage"
        TE1["text_encoder<br/>llava-llama-3-8b<br/>Directory: ckpts/text_encoder"]
        TE2["text_encoder_2<br/>clip-vit-large-patch14<br/>Directory: ckpts/text_encoder_2"]
        
        Proc1["Token processing<br/>Causal attention"]
        Proc2["CLIP processing<br/>Bidirectional attention"]
        
        Refine["SingleTokenRefiner<br/>Bidirectional enhancement"]
        
        Emb1["MLLM embeddings<br/>4096-dim"]
        Emb2["CLIP embeddings<br/>768-dim"]
    end
    
    subgraph "Transformer Stage"
        TextProj["TextProjection<br/>Embedding layers"]
        
        DualStream["MMDoubleStreamBlock ×20<br/>Separate text/video processing"]
        
        SingleStream["MMSingleStreamBlock ×40<br/>Concatenated processing"]
        
        FinalLayer["FinalLayer<br/>Output latent"]
    end
    
    Prompt --> TE1
    Prompt --> TE2
    
    TE1 --> Proc1
    Proc1 --> Refine
    Refine --> Emb1
    
    TE2 --> Proc2
    Proc2 --> Emb2
    
    Emb1 --> TextProj
    Emb2 --> TextProj
    
    TextProj --> DualStream
    DualStream --> SingleStream
    SingleStream --> FinalLayer
```

**Text Encoder Integration in HunyuanVideoPipeline**

Both text encoders process the same user prompt independently. The MLLM path includes additional token refinement, while CLIP provides direct embeddings. The `TextProjection` layer combines and projects these embeddings before they enter the dual-stream transformer blocks.

Sources: [README.md:138-169]()

### Configuration Parameters

The text encoders are configured through the pipeline configuration system:

| **Parameter** | **Default Location** | **Description** |
|---------------|---------------------|-----------------|
| `--text-encoder` | `ckpts/text_encoder` | Path to preprocessed MLLM language model and tokenizer |
| `--text-encoder-2` | `ckpts/text_encoder_2` | Path to CLIP model |

**Model Loading**: Both encoders are loaded by the `HunyuanVideoPipeline` during initialization. The pipeline handles tokenization, encoding, and embedding projection for both models.

Sources: [ckpts/README.md:1-17]()

---

## Checkpoint Directory Structure

```
ckpts/
├── text_encoder/                          # MLLM (llava-llama-3-8b)
│   ├── config.json                        # Language model config
│   ├── tokenizer.json                     # Tokenizer vocabulary
│   ├── tokenizer_config.json              # Tokenizer configuration
│   ├── generation_config.json             # Generation parameters
│   └── pytorch_model*.bin                 # Model weights
│
├── text_encoder_2/                        # CLIP (clip-vit-large-patch14)
│   ├── config.json                        # CLIP config
│   ├── preprocessor_config.json           # Preprocessing config
│   ├── tokenizer.json                     # CLIP tokenizer
│   ├── vocab.json                         # Vocabulary
│   └── pytorch_model.bin                  # Model weights
│
└── llava-llama-3-8b-v1_1-transformers/   # Full LLaVA model (optional, for preprocessing)
    └── (complete multimodal model files)
```

**Note**: The `llava-llama-3-8b-v1_1-transformers` directory is only needed during preprocessing. After running the preprocessing script, only the `text_encoder` directory is required for inference.

Sources: [ckpts/README.md:1-86]()

---

## Memory Considerations

### Text Encoder Memory Usage

Both text encoders are loaded into GPU memory during inference. For memory optimization:

1. **CPU Offload**: Use `--use-cpu-offload` flag to move text encoders to CPU when not actively encoding
2. **Preprocessing**: The MLLM preprocessing step reduces memory by loading only the language model (not the full multimodal model)
3. **Precision**: Text encoders can be loaded in lower precision (fp16/bf16) for additional memory savings

### Multi-GPU Distribution

When using xDiT for multi-GPU inference, text encoders typically remain on the primary GPU since:
- Text encoding happens once per generation (not repeated per denoising step)
- The bulk of computation and parallelization occurs in the transformer blocks
- Distributing text encoders would add communication overhead without significant benefit

Sources: [README.md:221-235](), [README.md:363-443]()

---

## Summary

The dual text encoder architecture in HunyuanVideo combines:

1. **MLLM Encoder** (llava-llama-3-8b): Provides detailed semantic understanding through a decoder-only architecture with 4096-dimensional embeddings, enhanced by bidirectional token refinement
2. **CLIP Encoder** (clip-vit-large-patch14): Provides complementary 768-dimensional embeddings for general text-video alignment

This design enables superior text-video alignment compared to traditional CLIP + T5-XXL approaches, with particular strengths in detailed instruction following and complex reasoning. The preprocessing step optimizes memory usage by extracting only the necessary language model components from the full LLaVA architecture.

Sources: [README.md:163-169](), [ckpts/README.md:59-86]()

---

# Page: Diffusion Transformer

# Diffusion Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/modules/attenion.py](hyvideo/modules/attenion.py)
- [hyvideo/modules/models.py](hyvideo/modules/models.py)
- [tests/test_attention.py](tests/test_attention.py)

</details>



## Purpose and Scope

This document details the Diffusion Transformer architecture used in HunyuanVideo for video generation. The transformer serves as the core denoising model that operates in the latent space, iteratively refining noisy latent representations into clean video latents guided by text embeddings and timestep information.

For information about the complete video generation pipeline that orchestrates this transformer with other components, see [Pipeline Flow](#2.2). For details on how text inputs are prepared before reaching the transformer, see [Text Encoders](#2.1.2). For information on how latent representations are converted to/from pixel space, see [3D VAE](#2.1.1).

## Architecture Overview

The `HYVideoDiffusionTransformer` class implements a "Dual-stream to Single-stream" hybrid architecture inspired by Flux.1 and SD3's MMDiT design. The transformer processes video and text tokens through two distinct phases:

1. **Dual-Stream Phase**: 20 `MMDoubleStreamBlock` layers process video tokens and text tokens in separate streams with independent attention and MLP operations
2. **Single-Stream Phase**: 40 `MMSingleStreamBlock` layers process concatenated video+text tokens in a unified stream

This design enables each modality to learn appropriate representations independently before fusing them for multimodal reasoning.

### Model Class Hierarchy

```mermaid
graph TB
    subgraph "Main Transformer"
        HYVideo["HYVideoDiffusionTransformer<br/>(ModelMixin, ConfigMixin)<br/>models.py:396-736"]
    end
    
    subgraph "Embedding Layers"
        PatchEmbed["PatchEmbed<br/>Video → Tokens<br/>embed_layers.py"]
        TextProj["Text Projection<br/>SingleTokenRefiner or TextProjection<br/>token_refiner.py / embed_layers.py"]
        TimeEmb["TimestepEmbedder<br/>Timestep → Embedding<br/>embed_layers.py"]
        VecEmb["MLPEmbedder<br/>Text States → Vec<br/>mlp_layers.py"]
        GuidEmb["GuidanceEmbedder<br/>Optional for distillation<br/>embed_layers.py"]
    end
    
    subgraph "Transformer Blocks"
        DoubleBlocks["20x MMDoubleStreamBlock<br/>models.py:21-253<br/>Separate img/txt processing"]
        SingleBlocks["40x MMSingleStreamBlock<br/>models.py:255-394<br/>Concatenated processing"]
    end
    
    subgraph "Output Layer"
        FinalLayer["FinalLayer<br/>Latent → Unpatchified Output<br/>mlp_layers.py"]
    end
    
    HYVideo --> PatchEmbed
    HYVideo --> TextProj
    HYVideo --> TimeEmb
    HYVideo --> VecEmb
    HYVideo --> GuidEmb
    HYVideo --> DoubleBlocks
    HYVideo --> SingleBlocks
    HYVideo --> FinalLayer
```

**Sources**: [hyvideo/modules/models.py:396-736]()

## Configuration Variants

The transformer supports two model configurations defined in `HUNYUAN_VIDEO_CONFIG`:

| Configuration | Double Blocks | Single Blocks | Hidden Size | Attention Heads | MLP Ratio | Guidance Embed |
|---------------|---------------|---------------|-------------|-----------------|-----------|----------------|
| HYVideo-T/2 | 20 | 40 | 3072 | 24 | 4.0 | False |
| HYVideo-T/2-cfgdistill | 20 | 40 | 3072 | 24 | 4.0 | True |

The `cfgdistill` variant includes a `GuidanceEmbedder` for classifier-free guidance distillation, allowing guidance scale to be modulated as an input parameter rather than requiring dual forward passes.

**Sources**: [hyvideo/modules/models.py:742-760]()

## Dual-Stream Phase: MMDoubleStreamBlock

### Block Architecture

The `MMDoubleStreamBlock` processes image tokens and text tokens through separate attention and MLP pathways, each with independent modulation. This separation allows each modality to maintain distinct representation characteristics.

```mermaid
graph TB
    subgraph "MMDoubleStreamBlock Structure"
        Input["Input:<br/>img [B, L_img, D]<br/>txt [B, L_txt, D]<br/>vec [B, D]"]
        
        subgraph "Image Stream"
            ImgMod1["img_mod (ModulateDiT)<br/>→ 6 factors<br/>models.py:48-53"]
            ImgNorm1["img_norm1 (LayerNorm)<br/>models.py:54-56"]
            ImgQKV["img_attn_qkv (Linear)<br/>D → 3D<br/>models.py:58-60"]
            ImgQNorm["img_attn_q_norm<br/>img_attn_k_norm<br/>models.py:62-71"]
            ImgProj["img_attn_proj (Linear)<br/>D → D<br/>models.py:72-74"]
            ImgNorm2["img_norm2 (LayerNorm)<br/>models.py:76-78"]
            ImgMLP["img_mlp (MLP)<br/>models.py:79-85"]
        end
        
        subgraph "Text Stream"
            TxtMod1["txt_mod (ModulateDiT)<br/>→ 6 factors<br/>models.py:87-92"]
            TxtNorm1["txt_norm1 (LayerNorm)<br/>models.py:93-95"]
            TxtQKV["txt_attn_qkv (Linear)<br/>D → 3D<br/>models.py:97-99"]
            TxtQNorm["txt_attn_q_norm<br/>txt_attn_k_norm<br/>models.py:100-109"]
            TxtProj["txt_attn_proj (Linear)<br/>D → D<br/>models.py:110-112"]
            TxtNorm2["txt_norm2 (LayerNorm)<br/>models.py:114-116"]
            TxtMLP["txt_mlp (MLP)<br/>models.py:117-123"]
        end
        
        subgraph "Joint Attention"
            ConcatQKV["Concatenate<br/>q = [img_q; txt_q]<br/>k = [img_k; txt_k]<br/>v = [img_v; txt_v]<br/>models.py:195-197"]
            Attn["attention() or parallel_attention()<br/>Flash Attention<br/>models.py:203-225"]
            Split["Split Result<br/>img_attn, txt_attn<br/>models.py:228"]
        end
        
        Output["Output:<br/>img [B, L_img, D]<br/>txt [B, L_txt, D]"]
    end
    
    Input --> ImgMod1
    Input --> TxtMod1
    
    ImgMod1 --> ImgNorm1
    ImgNorm1 --> ImgQKV
    ImgQKV --> ImgQNorm
    ImgQNorm --> ConcatQKV
    
    TxtMod1 --> TxtNorm1
    TxtNorm1 --> TxtQKV
    TxtQKV --> TxtQNorm
    TxtQNorm --> ConcatQKV
    
    ConcatQKV --> Attn
    Attn --> Split
    
    Split --> ImgProj
    ImgProj --> ImgNorm2
    ImgNorm2 --> ImgMLP
    ImgMLP --> Output
    
    Split --> TxtProj
    TxtProj --> TxtNorm2
    TxtNorm2 --> TxtMLP
    TxtMLP --> Output
```

**Sources**: [hyvideo/modules/models.py:21-253]()

### Modulation Mechanism

Each stream uses a `ModulateDiT` layer that produces 6 modulation factors from the conditioning vector `vec`:

- **shift_1, scale_1, gate_1**: Modulate pre-attention normalization and gate attention output
- **shift_2, scale_2, gate_2**: Modulate pre-MLP normalization and gate MLP output

The modulation follows the formula: `output = modulate(norm(x), shift, scale) = norm(x) * (1 + scale) + shift`, with gated residual connections via `apply_gate(x, gate) = x * gate.sigmoid()`.

**Sources**: [hyvideo/modules/models.py:143-158](), [hyvideo/modules/modulate_layers.py]()

### Attention Computation

The block computes joint attention over concatenated image and text tokens:

1. Generate Q, K, V for both streams independently
2. Apply QK normalization (RMSNorm by default)
3. Apply RoPE (Rotary Position Embeddings) to image tokens only
4. Concatenate: `[img_q; txt_q]`, `[img_k; txt_k]`, `[img_v; txt_v]`
5. Compute attention using flash attention with variable sequence lengths
6. Split output back into image and text components

The attention uses cumulative sequence length indexing (`cu_seqlens_q`, `cu_seqlens_kv`) to handle variable-length text sequences efficiently within batches.

**Sources**: [hyvideo/modules/models.py:160-228](), [hyvideo/modules/attenion.py:60-176]()

## Single-Stream Phase: MMSingleStreamBlock

### Block Architecture

The `MMSingleStreamBlock` processes concatenated video+text tokens through a single unified stream. It uses a parallel computation design where QKV projection and MLP input are computed simultaneously, then attention and MLP outputs are concatenated before the final projection.

```mermaid
graph TB
    subgraph "MMSingleStreamBlock Structure"
        Input["Input:<br/>x [B, L_img + L_txt, D]<br/>vec [B, D]<br/>txt_len"]
        
        Mod["modulation (ModulateDiT)<br/>→ 3 factors (shift, scale, gate)<br/>models.py:312-317"]
        PreNorm["pre_norm (LayerNorm)<br/>models.py:307-309"]
        Modulate["modulate(norm(x), shift, scale)<br/>models.py:338"]
        
        Linear1["linear1 (Linear)<br/>D → 3D + mlp_hidden_dim<br/>models.py:287-289"]
        
        Split["Split into:<br/>qkv [B, L, 3D]<br/>mlp [B, L, mlp_hidden_dim]<br/>models.py:339-341"]
        
        subgraph "Attention Path"
            QKV["Reshape QKV<br/>→ q, k, v [B, L, H, D//H]<br/>models.py:343"]
            QKNorm["q_norm, k_norm<br/>models.py:346-347"]
            RoPE["Apply RoPE to img tokens<br/>txt tokens unchanged<br/>models.py:350-359"]
            Attn["attention() or parallel_attention()<br/>models.py:367-389"]
        end
        
        subgraph "MLP Path"
            MLPAct["mlp_act (GELU_TANH)<br/>models.py:311, 392"]
        end
        
        Concat["Concatenate<br/>[attn_out; mlp_out]<br/>models.py:392"]
        Linear2["linear2 (Linear)<br/>(D + mlp_hidden_dim) → D<br/>models.py:291-293"]
        Gate["apply_gate(output, gate)<br/>models.py:393"]
        Residual["x + gated_output<br/>models.py:393"]
        
        Output["Output: x [B, L_img + L_txt, D]"]
    end
    
    Input --> Mod
    Input --> PreNorm
    Mod --> Modulate
    PreNorm --> Modulate
    Modulate --> Linear1
    
    Linear1 --> Split
    Split --> QKV
    Split --> MLPAct
    
    QKV --> QKNorm
    QKNorm --> RoPE
    RoPE --> Attn
    
    Attn --> Concat
    MLPAct --> Concat
    Concat --> Linear2
    Linear2 --> Gate
    Gate --> Residual
    Residual --> Output
```

**Sources**: [hyvideo/modules/models.py:255-394]()

### Parallel Linear Projection Design

The block uses two linear layers (`linear1` and `linear2`) to implement parallel computation:

- **linear1**: Projects hidden states to `3 * hidden_size + mlp_hidden_dim`, simultaneously computing QKV and MLP input
- **linear2**: Projects concatenated attention output and MLP output back to `hidden_size`

This design reduces memory access compared to sequential computation and is described in the DiT paper (arXiv:2302.05442).

**Sources**: [hyvideo/modules/models.py:287-293]()

### RoPE Application Strategy

Within single-stream blocks, RoPE (Rotary Position Embeddings) is applied only to image tokens, not text tokens:

1. Split Q and K into image and text portions: `img_q = q[:, :-txt_len]`, `txt_q = q[:, -txt_len:]`
2. Apply `apply_rotary_emb()` to image Q and K
3. Concatenate back: `q = [img_q; txt_q]`, `k = [img_k; txt_k]`

This preserves spatial-temporal positional information for video tokens while allowing text tokens to remain position-invariant.

**Sources**: [hyvideo/modules/models.py:350-359](), [hyvideo/modules/posemb_layers.py]()

## Attention Mechanisms

### Flash Attention with Variable Sequence Lengths

The transformer uses Flash Attention v2 for efficient attention computation with support for variable-length text sequences within batches. The `attention()` function in [hyvideo/modules/attenion.py:60-176]() supports three modes:

| Mode | Implementation | Use Case |
|------|----------------|----------|
| `flash` | `flash_attn_varlen_func` | Default, most efficient |
| `torch` | `F.scaled_dot_product_attention` | Fallback for compatibility |
| `vanilla` | Manual softmax computation | Debugging and testing |

### Cumulative Sequence Length Indexing

Flash attention uses cumulative sequence length arrays (`cu_seqlens_q`, `cu_seqlens_kv`) to index variable-length sequences within a batch:

```mermaid
graph LR
    subgraph "Batch Layout"
        B1["Batch 1:<br/>img tokens [L_img]<br/>txt tokens [L_txt1]<br/>padding [P1]"]
        B2["Batch 2:<br/>img tokens [L_img]<br/>txt tokens [L_txt2]<br/>padding [P2]"]
    end
    
    subgraph "cu_seqlens Computation"
        Compute["get_cu_seqlens(text_mask, img_len)<br/>attenion.py:34-57"]
        Array["cu_seqlens = [0, L_img+L_txt1, 2*L_img+L_txt2, ...]<br/>Marks actual sequence boundaries"]
    end
    
    B1 --> Compute
    B2 --> Compute
    Compute --> Array
```

The `get_cu_seqlens()` function computes cumulative sequence lengths by summing image length and actual text length (excluding padding) for each batch element. This allows flash attention to skip padding tokens efficiently.

**Sources**: [hyvideo/modules/attenion.py:34-57]()

### Parallel Attention with xDiT

For multi-GPU inference, the transformer supports sequence parallel attention via xDiT's `xFuserLongContextAttention`. The `parallel_attention()` function in [hyvideo/modules/attenion.py:178-231]() implements hybrid attention:

1. **Image + Text Joint Attention**: Processed by `xFuserLongContextAttention` with `joint_strategy="rear"` to append text tokens
2. **Padding Tokens**: Processed separately by `_flash_attn_forward` since padding doesn't need sequence parallelism

This hybrid approach maximizes efficiency by applying expensive sequence parallel communication only to actual content tokens.

**Sources**: [hyvideo/modules/attenion.py:178-231](), [tests/test_attention.py:44-175]()

## Embedding Layers

### Input Embeddings

The transformer processes three types of inputs, each with dedicated embedding layers:

```mermaid
graph LR
    subgraph "Input Embeddings"
        Video["Video Latent<br/>[B, C, T, H, W]"]
        Text["Text States<br/>[B, L, D_text]"]
        Time["Timestep t<br/>[B]"]
        TextVec["Text States 2<br/>[B, D_text2]"]
        Guidance["Guidance Scale<br/>[B] (optional)"]
    end
    
    subgraph "Embedding Layers"
        ImgIn["img_in: PatchEmbed<br/>Conv3D(C, D, kernel=patch_size)<br/>models.py:502-504"]
        TxtIn["txt_in: SingleTokenRefiner or TextProjection<br/>models.py:507-521"]
        TimeIn["time_in: TimestepEmbedder<br/>Sinusoidal + MLP<br/>models.py:524-526"]
        VecIn["vector_in: MLPEmbedder<br/>Linear + SiLU + Linear<br/>models.py:529-531"]
        GuidIn["guidance_in: TimestepEmbedder (optional)<br/>models.py:534-540"]
    end
    
    subgraph "Conditioning Vector"
        Vec["vec = time_in(t) + vector_in(text_states_2)<br/>[+ guidance_in(guidance)]<br/>models.py:618-631"]
    end
    
    Video --> ImgIn
    Text --> TxtIn
    Time --> TimeIn
    TextVec --> VecIn
    Guidance --> GuidIn
    
    TimeIn --> Vec
    VecIn --> Vec
    GuidIn --> Vec
```

**Sources**: [hyvideo/modules/models.py:502-540](), [hyvideo/modules/models.py:618-631]()

### PatchEmbed: Video Tokenization

The `PatchEmbed` layer converts video latents into tokens using 3D convolution with stride equal to `patch_size = [1, 2, 2]`:

- **Input**: `[B, C=4, T, H, W]` latent video
- **Operation**: `Conv3d(in_channels=4, out_channels=3072, kernel_size=[1,2,2], stride=[1,2,2])`
- **Output**: `[B, (T/1)*(H/2)*(W/2), 3072]` flattened tokens

This produces one token per patch, reducing spatial resolution by 2× while maintaining temporal resolution.

**Sources**: [hyvideo/modules/embed_layers.py](), [hyvideo/modules/models.py:502-504]()

### Text Projection: SingleTokenRefiner vs Linear

The transformer supports two text projection strategies controlled by `text_projection` parameter:

1. **`linear`** ([hyvideo/modules/embed_layers.py]()): Simple linear projection with SiLU activation
2. **`single_refiner`** ([hyvideo/modules/token_refiner.py]()): Bidirectional token refiner with 2 transformer layers

The `SingleTokenRefiner` enhances text features through bidirectional self-attention, compensating for the causal (unidirectional) attention of the MLLM text encoder. This design is inspired by the LI-DiT paper (arXiv:2406.11831).

**Sources**: [hyvideo/modules/models.py:507-521](), [hyvideo/modules/token_refiner.py]()

### TimestepEmbedder: Sinusoidal Encoding

The `TimestepEmbedder` converts scalar timesteps into high-dimensional embeddings:

1. **Sinusoidal Encoding**: Projects timestep to `hidden_size` dimensions using frequency-based features
2. **MLP**: Two-layer MLP with SiLU activation refines the embedding

This follows the diffusion model convention where timesteps are normalized to [0, 1000] and embedded into the model's hidden space.

**Sources**: [hyvideo/modules/embed_layers.py](), [hyvideo/modules/models.py:524-526]()

## Forward Pass Data Flow

The complete forward pass through the transformer follows this sequence:

```mermaid
graph TD
    Input["Input:<br/>x [B, C, T, H, W]<br/>t [B]<br/>text_states [B, L, D1]<br/>text_states_2 [B, D2]<br/>freqs_cos, freqs_sin<br/>guidance [B] (optional)"]
    
    EmbedImg["img = img_in(x)<br/>[B, L_img, D]<br/>models.py:634"]
    EmbedTxt["txt = txt_in(text_states, t, mask)<br/>[B, L_txt, D]<br/>models.py:635-642"]
    ComputeVec["vec = time_in(t) + vector_in(text_states_2)<br/>[+ guidance_in(guidance)]<br/>models.py:618-631"]
    ComputeCU["cu_seqlens_q = get_cu_seqlens(text_mask, img_seq_len)<br/>models.py:648"]
    
    DoubleLoop["for block in double_blocks:<br/>  img, txt = block(img, txt, vec, cu_seqlens, freqs_cis)<br/>models.py:655-667"]
    
    Concat["x = cat([img, txt], dim=1)<br/>models.py:670"]
    
    SingleLoop["for block in single_blocks:<br/>  x = block(x, vec, txt_len, cu_seqlens, freqs_cis)<br/>models.py:672-684"]
    
    ExtractImg["img = x[:, :img_seq_len]<br/>models.py:686"]
    
    Final["img = final_layer(img, vec)<br/>models.py:689"]
    
    Unpatch["img = unpatchify(img, t, h, w)<br/>→ [B, C, T, H, W]<br/>models.py:691"]
    
    Output["Output: [B, C, T, H, W]"]
    
    Input --> EmbedImg
    Input --> EmbedTxt
    Input --> ComputeVec
    Input --> ComputeCU
    
    EmbedImg --> DoubleLoop
    EmbedTxt --> DoubleLoop
    ComputeVec --> DoubleLoop
    ComputeCU --> DoubleLoop
    
    DoubleLoop --> Concat
    Concat --> SingleLoop
    ComputeVec --> SingleLoop
    ComputeCU --> SingleLoop
    
    SingleLoop --> ExtractImg
    ExtractImg --> Final
    ComputeVec --> Final
    Final --> Unpatch
    Unpatch --> Output
```

**Sources**: [hyvideo/modules/models.py:595-696]()

## RoPE (Rotary Position Embeddings)

The transformer uses RoPE to encode spatial-temporal positions. The `rope_dim_list = [16, 56, 56]` splits the head dimension (128) into three components for temporal (T), height (H), and width (W) positions.

### Frequency Computation

Rotary frequencies are pre-computed for the video dimensions and passed to the transformer as `freqs_cos` and `freqs_sin`. The `apply_rotary_emb()` function applies these frequencies to Q and K tensors:

- **Input**: `q, k [B, L, H, 128]`, `freqs_cis = (freqs_cos, freqs_sin)`
- **Operation**: Rotate pairs of dimensions using complex number rotation
- **Output**: `q, k` with positional information encoded

RoPE is applied only to image tokens in both dual-stream and single-stream blocks, preserving spatial-temporal structure while allowing text tokens to remain position-agnostic.

**Sources**: [hyvideo/modules/posemb_layers.py](), [hyvideo/modules/models.py:174-179](), [hyvideo/modules/models.py:350-359]()

## FinalLayer and Unpatchify

### FinalLayer

The `FinalLayer` converts transformer outputs back to patch space with modulation:

1. **Modulation**: Applies shift and scale from conditioning vector
2. **Linear Projection**: Projects from `hidden_size` to `patch_size[0] * patch_size[1] * patch_size[2] * out_channels`
3. **Gate**: Applies sigmoid gating before residual connection

**Sources**: [hyvideo/modules/mlp_layers.py](), [hyvideo/modules/models.py:575-581](), [hyvideo/modules/models.py:689]()

### Unpatchify

The `unpatchify()` method reshapes flattened patch tokens back into video format:

- **Input**: `[B, T*H*W, patch_size[0]*patch_size[1]*patch_size[2]*C]`
- **Reshape**: `[B, T, H, W, C, pt, ph, pw]`
- **Rearrange**: `einsum('nthwcopq->nctohpwq')`
- **Output**: `[B, C, T*pt, H*ph, W*pw]`

This reconstructs the full-resolution latent video from patch-based tokens.

**Sources**: [hyvideo/modules/models.py:697-710]()

## Memory and Performance Characteristics

### Parameter Count

The model architecture breakdown:

| Component | Parameters | Notes |
|-----------|------------|-------|
| Double Blocks (20×) | ~8.6B | Separate img/txt QKV, proj, MLP |
| Single Blocks (40×) | ~4.5B | Parallel linear layers |
| Embeddings | ~0.1B | PatchEmbed, text projection, timestep |
| **Total** | **~13.1B** | Largest open-source video model |

Use `params_count()` method to compute exact parameter counts for different configurations.

**Sources**: [hyvideo/modules/models.py:712-735]()

### Memory Footprint

For 720p×1280×129f generation:
- **Model Weights**: ~52GB (BF16) or ~26GB (FP8 quantized)
- **Activation Memory**: ~8GB (depends on batch size and sequence length)
- **Attention Memory**: Flash attention reduces from O(n²) to O(n) for sequence length n

The transformer supports multiple memory optimization techniques documented in [Memory Optimization Techniques](#5.3).

**Sources**: [README.md:221-234]()

---

# Page: Prompt Rewrite Model

# Prompt Rewrite Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/prompt_rewrite.py](hyvideo/prompt_rewrite.py)

</details>



## Purpose and Scope

This document describes the Prompt Rewrite Model component of HunyuanVideo, which transforms user-provided text prompts into model-preferred descriptions. The rewrite model addresses variability in linguistic style, language, and prompt length to improve the quality and consistency of video generation. For information about how the rewritten prompts are encoded, see [Text Encoders](#2.1.2). For the complete video generation pipeline, see [Pipeline Flow](#2.2).

**Sources:** [README.md:177-182]()

---

## Overview

The Prompt Rewrite Model is a fine-tuned version of the [Hunyuan-Large model](https://github.com/Tencent/Tencent-Hunyuan-Large) that specializes in rewriting video descriptions. It serves as a preprocessing step in the video generation pipeline, adapting user input to formats that the video generation model can interpret more effectively.

**Key Functions:**
- Translates Chinese prompts to English
- Enhances basic prompts with visual details
- Adds style, lighting, and atmospheric elements when appropriate
- Preserves all original information and technical terms
- Outputs standardized English descriptions

The model operates in two distinct modes—**Normal** and **Master**—each optimized for different use cases.

**Sources:** [README.md:177-182](), [hyvideo/prompt_rewrite.py:1-46]()

---

## Model Architecture

```mermaid
graph LR
    subgraph "Base Model"
        HYLarge["Hunyuan-Large<br/>(Base LLM)"]
    end
    
    subgraph "Fine-tuning Process"
        VideoTask["Video Recaption<br/>Task Specialization"]
        ModeTraining["Dual Mode Training<br/>Normal + Master"]
    end
    
    subgraph "Deployed Model"
        PRModel["HunyuanVideo-PromptRewrite<br/>(Fine-tuned Model)"]
    end
    
    subgraph "Model Weights"
        HFRepo["HuggingFace Repository<br/>tencent/HunyuanVideo-PromptRewrite"]
    end
    
    HYLarge --> VideoTask
    VideoTask --> ModeTraining
    ModeTraining --> PRModel
    PRModel --> HFRepo
    
    style PRModel stroke-width:3px
```

**Diagram: Prompt Rewrite Model Architecture**

The Prompt Rewrite Model is derived from the Hunyuan-Large language model through fine-tuning on video recaption tasks. The fine-tuning process specializes the model to understand and transform video descriptions according to two distinct operational modes. The resulting model weights are distributed via HuggingFace and can be deployed using the original Hunyuan-Large inference code.

**Sources:** [README.md:178-182](), [hyvideo/prompt_rewrite.py:1-36]()

---

## Operating Modes

The Prompt Rewrite Model supports two operational modes that serve different video generation objectives. Mode selection is controlled through the prompt template passed to the model.

### Mode Comparison

| Aspect | Normal Mode | Master Mode |
|--------|-------------|-------------|
| **Primary Focus** | User intent comprehension | Aesthetic quality enhancement |
| **Enhancement Level** | Moderate (preserves semantics) | Aggressive (visual aesthetics) |
| **Detail Addition** | Conservative | Extensive |
| **Risk** | Minimal semantic drift | Possible semantic detail loss |
| **Use Case** | General-purpose generation | High-quality cinematic output |

**Sources:** [README.md:180-181](), [hyvideo/prompt_rewrite.py:1-36]()

---

## Normal Mode

Normal mode prioritizes faithful interpretation of user intent while providing reasonable enhancements. It is the recommended default for general video generation tasks.

### Normal Mode Behavior

The mode follows these processing rules:

1. **Information Preservation**: All original information, including style words and technical terms, is retained
2. **Language Translation**: Chinese input is translated to English
3. **Basic Object Expansion**: Simple 1-2 word inputs receive brief visual descriptions (1-2 sentences)
4. **Conservative Enhancement**: Missing style, lighting, or atmosphere elements are added through reasonable associations
5. **English Output**: All output is standardized to English

### Normal Mode Template

The template structure is defined in [hyvideo/prompt_rewrite.py:1-17]():

```python
normal_mode_prompt = """Normal mode - Video Recaption Task:

You are a large language model specialized in rewriting video descriptions. Your task is to modify the input description.

0. Preserve ALL information, including style words and technical terms.

1. If the input is in Chinese, translate the entire description to English. 

2. If the input is just one or two words describing an object or person, provide a brief, simple description focusing on basic visual characteristics. Limit the description to 1-2 short sentences.

3. If the input does not include style, lighting, atmosphere, you can make reasonable associations.

4. Output ALL must be in English.

Given Input:
input: "{input}"
"""
```

**Sources:** [hyvideo/prompt_rewrite.py:1-17]()

---

## Master Mode

Master mode prioritizes aesthetic quality and visual appeal, making it suitable for generating cinematic or highly polished video content. It applies more aggressive enhancements to create visually striking outputs.

### Master Mode Behavior

The mode follows these processing rules:

1. **Information Preservation**: All original information is maintained
2. **Language Translation**: Chinese input is translated to English
3. **Aesthetic Enhancement**: Each visual element is carefully depicted to create unique aesthetic appeal
4. **Aggressive Association**: Missing elements (style, lighting, atmosphere) are filled with detailed visual descriptions
5. **English Output**: All output is standardized to English

### Master Mode Template

The template structure is defined in [hyvideo/prompt_rewrite.py:20-36]():

```python
master_mode_prompt = """Master mode - Video Recaption Task:

You are a large language model specialized in rewriting video descriptions. Your task is to modify the input description.

0. Preserve ALL information, including style words and technical terms.

1. If the input is in Chinese, translate the entire description to English. 

2. To generate high-quality visual scenes with aesthetic appeal, it is necessary to carefully depict each visual element to create a unique aesthetic.

3. If the input does not include style, lighting, atmosphere, you can make reasonable associations.

4. Output ALL must be in English.

Given Input:
input: "{input}"
"""
```

**Trade-off Warning:** Master mode's emphasis on aesthetic enhancement may occasionally result in loss of semantic details from the original prompt.

**Sources:** [README.md:180-181](), [hyvideo/prompt_rewrite.py:20-36]()

---

## Prompt Template Processing

```mermaid
graph TB
    subgraph "User Input"
        UserPrompt["User Text Prompt<br/>(Any language)"]
        ModeSelect["Mode Selection<br/>'Normal' or 'Master'"]
    end
    
    subgraph "Template Selection"
        GetRewritePrompt["get_rewrite_prompt()<br/>hyvideo/prompt_rewrite.py:38-45"]
        NormalTemplate["normal_mode_prompt<br/>Template"]
        MasterTemplate["master_mode_prompt<br/>Template"]
    end
    
    subgraph "Template Formatting"
        FormatPrompt["Format Template<br/>with User Input"]
        FormattedPrompt["Formatted Prompt<br/>(System + User Input)"]
    end
    
    subgraph "Model Inference"
        HYLargeInference["Hunyuan-Large<br/>Inference Engine"]
        RewrittenPrompt["Rewritten Prompt<br/>(English, Enhanced)"]
    end
    
    UserPrompt --> GetRewritePrompt
    ModeSelect --> GetRewritePrompt
    
    GetRewritePrompt --> |"mode == 'Normal'"| NormalTemplate
    GetRewritePrompt --> |"mode == 'Master'"| MasterTemplate
    
    NormalTemplate --> FormatPrompt
    MasterTemplate --> FormatPrompt
    UserPrompt --> FormatPrompt
    
    FormatPrompt --> FormattedPrompt
    FormattedPrompt --> HYLargeInference
    HYLargeInference --> RewrittenPrompt
    
    style GetRewritePrompt stroke-width:3px
    style RewrittenPrompt stroke-width:2px
```

**Diagram: Prompt Template Processing Flow**

This diagram illustrates how user input flows through the template selection and formatting process. The `get_rewrite_prompt()` function selects the appropriate template based on the mode parameter, formats it with the user's input, and produces a complete prompt for the Hunyuan-Large model inference.

**Sources:** [hyvideo/prompt_rewrite.py:38-45]()

---

## Integration with HunyuanVideo Pipeline

```mermaid
graph LR
    subgraph "User Interface Layer"
        CLI["sample_video.py<br/>or gradio_server.py"]
        UserInput["--prompt<br/>argument"]
    end
    
    subgraph "Prompt Rewrite Layer (Optional)"
        RewriteFunc["get_rewrite_prompt()<br/>hyvideo/prompt_rewrite.py"]
        HYLargeModel["Hunyuan-Large Model<br/>(External Deployment)"]
        RewrittenText["Enhanced Prompt<br/>(English)"]
    end
    
    subgraph "Text Encoding Layer"
        MLLMEncoder["MLLM Text Encoder<br/>(LLaVA-based)"]
        CLIPEncoder["CLIP Text Encoder"]
    end
    
    subgraph "Video Generation"
        Transformer["HYVideoDiffusionTransformer"]
    end
    
    CLI --> UserInput
    UserInput --> RewriteFunc
    RewriteFunc --> HYLargeModel
    HYLargeModel --> RewrittenText
    
    UserInput -.Optional Path.-> MLLMEncoder
    RewrittenText --> MLLMEncoder
    UserInput --> CLIPEncoder
    
    MLLMEncoder --> Transformer
    CLIPEncoder --> Transformer
    
    style HYLargeModel stroke-width:3px
    style RewriteFunc stroke-width:2px
```

**Diagram: Prompt Rewrite Model in Video Generation Pipeline**

The Prompt Rewrite Model operates as an optional preprocessing step in the video generation pipeline. User input can either bypass the rewrite step entirely or flow through the Hunyuan-Large model for enhancement before being encoded by the MLLM and CLIP text encoders. The rewrite step is particularly valuable for non-English prompts and simple descriptions that benefit from elaboration.

**Sources:** [README.md:177-182](), [hyvideo/prompt_rewrite.py:1-52]()

---

## Code Implementation

### Template Formatting Function

The core implementation is the `get_rewrite_prompt()` function in [hyvideo/prompt_rewrite.py:38-45]():

```python
def get_rewrite_prompt(ori_prompt, mode="Normal"):
    if mode == "Normal":
        prompt = normal_mode_prompt.format(input=ori_prompt)
    elif mode == "Master":
        prompt = master_mode_prompt.format(input=ori_prompt)
    else:
        raise Exception("Only supports Normal and Normal", mode)
    return prompt
```

### Usage Example

The file includes a usage example at [hyvideo/prompt_rewrite.py:47-51]():

```python
ori_prompt = "一只小狗在草地上奔跑。"
normal_prompt = get_rewrite_prompt(ori_prompt, mode="Normal")
master_prompt = get_rewrite_prompt(ori_prompt, mode="Master")

# Then you can use the normal_prompt or master_prompt to access 
# the hunyuan-large rewrite model to get the final prompt.
```

**Sources:** [hyvideo/prompt_rewrite.py:38-52]()

---

## Model Deployment

### External Deployment

The Prompt Rewrite Model is deployed separately from the main HunyuanVideo inference pipeline. It uses the original Hunyuan-Large inference infrastructure.

**Deployment Steps:**

1. **Download Model Weights**: Obtain the fine-tuned weights from [HuggingFace](https://huggingface.co/Tencent/HunyuanVideo-PromptRewrite)
2. **Setup Hunyuan-Large Infrastructure**: Use the [Hunyuan-Large repository](https://github.com/Tencent/Tencent-Hunyuan-Large) for model loading and inference
3. **Format Prompts**: Use `get_rewrite_prompt()` from [hyvideo/prompt_rewrite.py]() to prepare inputs
4. **Run Inference**: Execute the Hunyuan-Large model with the formatted prompt
5. **Extract Output**: Parse the model's response to obtain the rewritten prompt

### Integration Points

```mermaid
graph TB
    subgraph "HunyuanVideo Repository"
        PromptRewriteModule["hyvideo/prompt_rewrite.py<br/>Template Definitions"]
        GetRewriteFunc["get_rewrite_prompt()<br/>Function"]
    end
    
    subgraph "External Infrastructure"
        HYLargeRepo["Hunyuan-Large Repository<br/>github.com/Tencent/Tencent-Hunyuan-Large"]
        HYLargeWeights["Model Weights<br/>HuggingFace: tencent/HunyuanVideo-PromptRewrite"]
        InferenceEngine["Hunyuan-Large<br/>Inference Engine"]
    end
    
    subgraph "User Workflow"
        UserScript["User Script<br/>(Custom Integration)"]
        VideoGeneration["HunyuanVideo<br/>sample_video.py"]
    end
    
    GetRewriteFunc --> UserScript
    UserScript --> InferenceEngine
    
    HYLargeRepo --> InferenceEngine
    HYLargeWeights --> InferenceEngine
    
    InferenceEngine --> UserScript
    UserScript --> VideoGeneration
    
    style PromptRewriteModule stroke-width:2px
    style InferenceEngine stroke-width:3px
```

**Diagram: Prompt Rewrite Model Deployment Architecture**

The Prompt Rewrite Model requires external deployment infrastructure. The HunyuanVideo repository provides only the template definitions in `hyvideo/prompt_rewrite.py`. Users must set up the Hunyuan-Large inference environment separately, integrate the rewrite step into their workflow, and then pass the rewritten prompts to HunyuanVideo's main generation pipeline.

**Sources:** [README.md:182](), [hyvideo/prompt_rewrite.py:1-52]()

---

## Configuration and Parameters

### Mode Selection

| Parameter | Type | Values | Default | Description |
|-----------|------|--------|---------|-------------|
| `mode` | string | `"Normal"`, `"Master"` | `"Normal"` | Operating mode for prompt rewriting |
| `ori_prompt` | string | Any text | Required | Original user input prompt |

### Function Signature

```python
get_rewrite_prompt(ori_prompt: str, mode: str = "Normal") -> str
```

**Returns:** Formatted prompt string ready for Hunyuan-Large model inference

**Raises:** `Exception` if mode is not "Normal" or "Master"

**Sources:** [hyvideo/prompt_rewrite.py:38-45]()

---

## Example Transformations

### Normal Mode Example

**Input (Chinese):**
```
一只小狗在草地上奔跑。
```

**Expected Output (English, Enhanced):**
```
A small puppy running energetically on a lush green grass field.
```

### Master Mode Example

**Input (Simple English):**
```
cat walking
```

**Expected Output (Detailed, Aesthetic):**
```
A graceful cat walks elegantly across the frame, its fur catching the soft, 
golden hour lighting. The scene has a cinematic quality with shallow depth 
of field, emphasizing the cat's fluid movement against a subtly blurred 
background with warm, natural tones.
```

**Sources:** [README.md:180-181](), [hyvideo/prompt_rewrite.py:47-51]()

---

## Technical Specifications

### Model Base
- **Base Model:** Hunyuan-Large
- **Specialization:** Video description recaption
- **Training Task:** Fine-tuned for video prompt enhancement

### Input/Output Specifications
- **Input Languages:** Any language (with automatic translation)
- **Output Language:** English only
- **Input Length:** Flexible (from single words to detailed descriptions)
- **Output Length:** Variable based on input and mode

### Preservation Guarantees
- All original information is preserved
- Style words and technical terms are maintained
- Semantic content is retained (with caution in Master mode)

**Sources:** [README.md:177-182](), [hyvideo/prompt_rewrite.py:1-46]()

---

# Page: Pipeline Flow

# Pipeline Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/diffusion/pipelines/__init__.py](hyvideo/diffusion/pipelines/__init__.py)
- [hyvideo/inference.py](hyvideo/inference.py)

</details>



This page documents how the `HunyuanVideoPipeline` orchestrates video generation from text prompt to final output. The pipeline coordinates the text encoders, diffusion transformer, VAE, and scheduler to perform iterative denoising in latent space.

## Overview

The `HunyuanVideoPipeline` class is the central orchestrator that manages the video generation process. It inherits from `DiffusionPipeline` and implements the core inference loop.

**High-Level Pipeline Flow:**

```mermaid
flowchart TB
    prompt[/"Text Prompt"/] --> encode["encode_prompt()"]
    encode --> prompt_embeds["prompt_embeds<br/>prompt_embeds_2"]
    
    prompt_embeds --> prepare["prepare_latents()"]
    prepare --> latents["Initial Gaussian Noise<br/>shape: (B, C, T, H, W)"]
    
    latents --> loop["Denoising Loop<br/>(num_inference_steps iterations)"]
    prompt_embeds --> loop
    
    loop --> transformer["transformer.forward()"]
    transformer --> noise_pred["Predicted Noise"]
    noise_pred --> scheduler["scheduler.step()"]
    scheduler --> loop
    
    loop --> final_latents["Final Denoised Latents"]
    final_latents --> decode["vae.decode()"]
    decode --> video[/"Generated Video Frames"/]
```

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:662-1100]()

The pipeline operates in latent space (compressed by the 3D VAE) and uses flow matching with a discrete scheduler to progressively denoise from pure noise to a structured latent representation. The final latent is decoded back to pixel space by the VAE decoder.

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:144-219]()

## Pipeline Initialization

The `HunyuanVideoSampler` initializes the pipeline through its `from_pretrained` class method, which loads all required model components and constructs the `HunyuanVideoPipeline` instance.

**Initialization Sequence:**

```mermaid
sequenceDiagram
    participant CLI as "sample_video.py"
    participant Sampler as "HunyuanVideoSampler"
    participant Loader as "Model Loaders"
    participant Pipeline as "HunyuanVideoPipeline"
    
    CLI->>Sampler: from_pretrained(pretrained_model_path, args)
    
    alt Multi-GPU Mode
        Sampler->>Sampler: dist.init_process_group("nccl")
        Sampler->>Sampler: initialize_model_parallel(ulysses_degree, ring_degree)
    end
    
    Sampler->>Loader: load_model(args)
    Note over Loader: Loads HYVideoDiffusionTransformer
    Loader-->>Sampler: model
    
    Sampler->>Loader: load_vae(args.vae, args.vae_precision)
    Note over Loader: Loads AutoencoderKLCausal3D
    Loader-->>Sampler: vae, s_ratio, t_ratio
    
    Sampler->>Loader: TextEncoder(args.text_encoder)
    Loader-->>Sampler: text_encoder
    
    opt Secondary Text Encoder
        Sampler->>Loader: TextEncoder(args.text_encoder_2)
        Loader-->>Sampler: text_encoder_2
    end
    
    Sampler->>Sampler: load_diffusion_pipeline(vae, text_encoder, model)
    Sampler->>Pipeline: HunyuanVideoPipeline(vae, text_encoder, transformer, scheduler)
    Pipeline-->>Sampler: pipeline instance
    
    Sampler-->>CLI: HunyuanVideoSampler instance
```

Sources: [hyvideo/inference.py:143-277](), [hyvideo/inference.py:411-448]()

**Components Loaded:**

| Component | Class | Purpose |
|-----------|-------|---------|
| Transformer | `HYVideoDiffusionTransformer` | Performs iterative denoising in latent space |
| VAE | `AutoencoderKLCausal3D` | Encodes/decodes between pixel and latent space |
| Text Encoder | `TextEncoder` (wraps MLLM) | Converts text to embeddings (4096-dim) |
| Text Encoder 2 | `TextEncoder` (wraps CLIP) | Secondary text embeddings (768-dim) |
| Scheduler | `FlowMatchDiscreteScheduler` | Manages diffusion timesteps and noise schedules |

Sources: [hyvideo/inference.py:188-264](), [hyvideo/inference.py:425-430]()

## Inference Flow Through HunyuanVideoSampler

The `HunyuanVideoSampler.predict()` method is the entry point for video generation. It performs input validation, configures the scheduler, and delegates to the pipeline.

**`HunyuanVideoSampler.predict()` Execution Flow:**

```mermaid
flowchart TD
    start["predict(prompt, height, width, video_length, ...)"] --> validate_inputs["Validate dimensions<br/>(height, width, video_length)"]
    
    validate_inputs --> process_seeds["Generate/validate seeds<br/>Create torch.Generator per seed"]
    
    process_seeds --> align_dims["Align dimensions to multiples of 16<br/>align_to(height, 16)"]
    
    align_dims --> prep_prompts["Format prompt and negative_prompt<br/>Convert to list of strings"]
    
    prep_prompts --> create_scheduler["Create FlowMatchDiscreteScheduler<br/>scheduler = FlowMatchDiscreteScheduler(shift, reverse, solver)"]
    
    create_scheduler --> rotary["Get rotary position embeddings<br/>get_rotary_pos_embed(video_length, height, width)"]
    
    rotary --> call_pipeline["self.pipeline.__call__(<br/>  prompt,<br/>  height, width, video_length,<br/>  num_inference_steps,<br/>  guidance_scale,<br/>  freqs_cis=(freqs_cos, freqs_sin),<br/>  generator,<br/>  ...)<br/>"]
    
    call_pipeline --> return_result["Return dict with samples, seeds, prompts"]
```

Sources: [hyvideo/inference.py:497-673]()

**Key Operations:**

1. **Seed Handling**: Converts integer, list, or None to a list of `torch.Generator` objects
2. **Dimension Alignment**: Ensures dimensions are divisible by 16 (VAE requirement)
3. **Rotary Position Embeddings**: Pre-computes positional encodings based on video dimensions
4. **Scheduler Configuration**: Creates a fresh scheduler instance with specified `flow_shift`

Sources: [hyvideo/inference.py:534-565](), [hyvideo/inference.py:584-586](), [hyvideo/inference.py:611-616](), [hyvideo/inference.py:621-624]()

## HunyuanVideoPipeline.__call__() Execution

The `HunyuanVideoPipeline.__call__()` method implements the core inference logic. It coordinates text encoding, latent preparation, the denoising loop, and VAE decoding.

**Pipeline Execution Phases:**

```mermaid
flowchart TD
    start["__call__(prompt, height, width, video_length, ...)"]
    
    subgraph "Phase 1: Text Encoding"
        encode_start["encode_prompt(prompt, negative_prompt)"]
        encode_mllm["text_encoder.encode(prompt)"]
        encode_clip["text_encoder_2.encode(prompt) if available"]
        encode_neg["Encode negative_prompt similarly"]
        encode_concat["Concatenate positive and negative<br/>for classifier-free guidance"]
    end
    
    subgraph "Phase 2: Latent Preparation"
        prep_start["prepare_latents(batch_size, num_channels_latents,<br/>  video_length, height, width, generator)"]
        prep_shape["shape = (B, C, T//t_ratio, H//s_ratio, W//s_ratio)"]
        prep_noise["Initialize with randn(shape, generator=generator)"]
        prep_scale["Scale by scheduler.init_noise_sigma"]
    end
    
    subgraph "Phase 3: Timestep Setup"
        timestep_start["retrieve_timesteps(scheduler, num_inference_steps)"]
        timestep_gen["timesteps, num_inference_steps = scheduler.timesteps"]
    end
    
    subgraph "Phase 4: Denoising Loop"
        loop_start["for i, t in enumerate(timesteps)"]
        loop_expand["latent_model_input = torch.cat([latents] * 2)<br/>for classifier-free guidance"]
        loop_transform["model_pred = transformer.forward(<br/>  x=latent_model_input,<br/>  t=timestep_tensor,<br/>  text_states=prompt_embeds,<br/>  text_states_2=prompt_embeds_2,<br/>  freqs_cos=freqs_cos,<br/>  freqs_sin=freqs_sin,<br/>  guidance=guidance_tensor<br/>)"]
        loop_cfg["Apply CFG:<br/>noise_pred_uncond, noise_pred_text = model_pred.chunk(2)<br/>noise_pred = noise_pred_uncond + guidance_scale * (noise_pred_text - noise_pred_uncond)"]
        loop_step["latents = scheduler.step(<br/>  model_output=noise_pred,<br/>  timestep=t,<br/>  sample=latents<br/>).prev_sample"]
        loop_next["Continue to next timestep"]
    end
    
    subgraph "Phase 5: VAE Decoding"
        decode_start["Rescale latents: latents = 1 / vae.config.scaling_factor * latents"]
        decode_vae["video = vae.decode(latents, enable_tiling)"]
        decode_norm["Normalize: video = (video / 2 + 0.5).clamp(0, 1)"]
        decode_convert["Convert to output format (pil, pt, np, etc.)"]
    end
    
    start --> encode_start
    encode_start --> encode_mllm
    encode_mllm --> encode_clip
    encode_clip --> encode_neg
    encode_neg --> encode_concat
    
    encode_concat --> prep_start
    prep_start --> prep_shape
    prep_shape --> prep_noise
    prep_noise --> prep_scale
    
    prep_scale --> timestep_start
    timestep_start --> timestep_gen
    
    timestep_gen --> loop_start
    loop_start --> loop_expand
    loop_expand --> loop_transform
    loop_transform --> loop_cfg
    loop_cfg --> loop_step
    loop_step --> loop_next
    loop_next --> loop_start
    
    loop_start --> decode_start
    decode_start --> decode_vae
    decode_vae --> decode_norm
    decode_norm --> decode_convert
    
    decode_convert --> output["Return HunyuanVideoPipelineOutput(videos)"]
```

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:662-1100]()

### Phase 1: Text Encoding

The `encode_prompt()` method encodes both the positive and negative prompts using one or two text encoders.

**Text Encoding Process:**

| Step | Method Call | Output |
|------|-------------|--------|
| 1. Tokenize prompt | `text_encoder.text2tokens(prompt)` | Token IDs |
| 2. MLLM encoding | `text_encoder.encode(prompts)` | `prompt_embeds` (shape: `[B, N, 4096]`) |
| 3. CLIP encoding (optional) | `text_encoder_2.encode(prompts)` | `prompt_embeds_2` (shape: `[B, 77, 768]`) |
| 4. Repeat for negative prompt | Same as above with `negative_prompt` | `negative_prompt_embeds`, `negative_prompt_embeds_2` |
| 5. Concatenate for CFG | `torch.cat([negative, positive], dim=0)` | Combined embeddings for both conditions |

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:238-447]()

### Phase 2: Latent Preparation

The `prepare_latents()` method creates the initial noise tensor in latent space.

**Latent Shape Calculation:**

```
B = batch_size * num_videos_per_prompt
C = num_channels_latents (16 for HunyuanVideo)
T = (video_length - 1) // t_ratio + 1   (t_ratio = 4 for 884 VAE)
H = height // s_ratio                    (s_ratio = 8)
W = width // s_ratio                     (s_ratio = 8)

latents shape: (B, C, T, H, W)
```

The latents are initialized with `torch.randn()` using the provided generator for reproducibility, then scaled by `scheduler.init_noise_sigma`.

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:558-627]()

### Phase 3: Denoising Loop

The denoising loop is the core of the diffusion process. It iteratively refines the latent representation by predicting and removing noise.

**Denoising Loop Implementation:**

```mermaid
flowchart LR
    t["Timestep t"] --> expand["Expand latents for CFG<br/>latent_model_input = cat([latents, latents])"]
    expand --> forward["transformer.forward(<br/>  x=latent_model_input,<br/>  t=timestep,<br/>  text_states=prompt_embeds,<br/>  ...)<br/>"]
    forward --> split["Split prediction<br/>uncond_pred, text_pred = chunk(2)"]
    split --> cfg["Apply guidance scale<br/>pred = uncond + scale * (text - uncond)"]
    cfg --> step["scheduler.step(pred, t, latents)"]
    step --> next["latents = prev_sample<br/>Continue to next t"]
```

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:958-1045]()

**Key Details:**

1. **Classifier-Free Guidance (CFG)**: The model processes both conditional (with prompt) and unconditional (without prompt) inputs simultaneously by concatenating latents. The predictions are then combined using the `guidance_scale` parameter.

2. **Transformer Forward Pass**: The `HYVideoDiffusionTransformer.forward()` method processes the latents through dual-stream blocks (20 blocks) and single-stream blocks (40 blocks), applying temporal and spatial attention with rotary position embeddings.

3. **Scheduler Step**: The `FlowMatchDiscreteScheduler.step()` method updates the latents based on the predicted noise, following the flow matching formulation with the specified solver (typically Euler).

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:1000-1030]()

### Phase 4: VAE Decoding

After the denoising loop completes, the final latents are decoded to pixel space using the 3D VAE.

**VAE Decoding Steps:**

| Step | Operation | Code |
|------|-----------|------|
| 1. Rescale latents | Divide by scaling factor | `latents = latents / vae.config.scaling_factor` |
| 2. Decode with VAE | Call VAE decoder | `video = vae.decode(latents, enable_tiling=enable_tiling)` |
| 3. Normalize to [0,1] | Shift and clamp | `video = (video / 2 + 0.5).clamp(0, 1)` |
| 4. Convert to output format | Based on `output_type` | Convert to PIL, numpy, or torch tensor |

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:1047-1092]()

The VAE tiling feature (when `enable_tiling=True`) processes the video in spatial and temporal tiles with blending to reduce memory consumption for high-resolution outputs.

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:1064-1067]()

## Scheduler Integration

The `FlowMatchDiscreteScheduler` is responsible for managing the denoising process according to the flow matching formulation.

**Scheduler Configuration:**

```python
scheduler = FlowMatchDiscreteScheduler(
    shift=7.0,           # Flow shift parameter (default in args.flow_shift)
    reverse=True,        # Learn/sample from t=1 -> t=0 (args.flow_reverse)
    solver='euler'       # ODE solver type (args.flow_solver)
)
```

Sources: [hyvideo/inference.py:425-430](), [hyvideo/diffusion/schedulers/scheduling_flow_match.py:1-200]()

**Scheduler Methods Used in Pipeline:**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `set_timesteps(num_inference_steps)` | Generates the timestep schedule | Before denoising loop |
| `scale_model_input(latents, timestep)` | Scales latents for the model | Each loop iteration (optional) |
| `step(model_output, timestep, sample)` | Computes the next sample from prediction | Each loop iteration |

The scheduler's `step()` method implements the flow matching ODE solver, which determines how to update the latent representation based on the model's noise prediction.

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:908-925](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:1030-1035]()

**Timestep Schedule:**

The scheduler generates a sequence of timesteps that control the denoising progression. For `num_inference_steps=50`, the scheduler creates 50 timesteps typically ranging from `t=1` (pure noise) to `t=0` (clean sample) when `reverse=True`.

Sources: [hyvideo/diffusion/schedulers/scheduling_flow_match.py:80-120]()

## Data Tensor Shapes Through the Pipeline

Understanding the shape transformations as data flows through the pipeline is crucial for debugging and optimization.

**Tensor Shape Evolution:**

```mermaid
flowchart TD
    prompt[/"Input Prompt<br/>type: str"/]
    
    prompt --> encode["encode_prompt()"]
    
    encode --> embeds["Text Embeddings:<br/>prompt_embeds: (B, 256, 4096)<br/>prompt_embeds_2: (B, 77, 768)"]
    
    embeds --> cfg_embeds["CFG Concatenation:<br/>(2*B, 256, 4096)<br/>(2*B, 77, 768)"]
    
    init["Initial Noise"] --> latents1["Latent Shape:<br/>(B, 16, T, H//8, W//8)<br/>e.g., (1, 16, 33, 90, 160)<br/>for 720x1280x129"]
    
    latents1 --> expand["Expand for CFG:<br/>(2*B, 16, T, H//8, W//8)"]
    
    expand --> transformer["transformer.forward()"]
    cfg_embeds --> transformer
    
    transformer --> pred["Model Prediction:<br/>(2*B, 16, T, H//8, W//8)"]
    
    pred --> split["Split CFG:<br/>uncond: (B, 16, T, H//8, W//8)<br/>text: (B, 16, T, H//8, W//8)"]
    
    split --> guidance["Apply Guidance:<br/>(B, 16, T, H//8, W//8)"]
    
    guidance --> scheduler["scheduler.step()"]
    scheduler --> latents2["Updated Latents:<br/>(B, 16, T, H//8, W//8)"]
    
    latents2 --> loop["Repeat for all timesteps"]
    loop --> latents1
    
    latents2 --> vae["vae.decode()"]
    vae --> video["Video Frames:<br/>(B, T*4, 3, H, W)<br/>e.g., (1, 129, 3, 720, 1280)"]
```

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:238-627](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:958-1092]()

**Dimension Mappings:**

| Space | Dimensions | Example (720x1280x129) |
|-------|------------|------------------------|
| Input Video Space | `(B, T, C, H, W)` | `(1, 129, 3, 720, 1280)` |
| Latent Space | `(B, C_latent, T//4, H//8, W//8)` | `(1, 16, 33, 90, 160)` |
| Text Embeddings (MLLM) | `(B, N_tokens, D_mllm)` | `(1, 256, 4096)` |
| Text Embeddings (CLIP) | `(B, N_tokens_2, D_clip)` | `(1, 77, 768)` |

Note: When using classifier-free guidance, batch size doubles to `2*B` for simultaneous conditional and unconditional processing.

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:558-627](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:1000-1015]()

## Pipeline Parameters and Their Effects

The pipeline accepts numerous parameters that control the generation process. Understanding these parameters is essential for achieving desired results.

**Core Generation Parameters:**

| Parameter | Type | Default | Description | Code Location |
|-----------|------|---------|-------------|---------------|
| `prompt` | str | Required | Text description of video content | [hyvideo/inference.py:500]() |
| `height` | int | 192 | Output video height in pixels | [hyvideo/inference.py:501]() |
| `width` | int | 336 | Output video width in pixels | [hyvideo/inference.py:502]() |
| `video_length` | int | 129 | Number of frames to generate | [hyvideo/inference.py:503]() |
| `seed` | int/list/None | None | Random seed for reproducibility | [hyvideo/inference.py:504]() |
| `negative_prompt` | str | Default negative | Description of undesired content | [hyvideo/inference.py:505]() |

Sources: [hyvideo/inference.py:497-512]()

**Diffusion Process Parameters:**

| Parameter | Type | Default | Description | Code Location |
|-----------|------|---------|-------------|---------------|
| `infer_steps` | int | 50 | Number of denoising iterations | [hyvideo/inference.py:506]() |
| `guidance_scale` | float | 6.0 | Classifier-free guidance strength | [hyvideo/inference.py:507]() |
| `flow_shift` | float | 5.0 | Flow matching shift parameter | [hyvideo/inference.py:508]() |
| `embedded_guidance_scale` | float | None | Alternative guidance mechanism | [hyvideo/inference.py:509]() |

Sources: [hyvideo/inference.py:506-509]()

**Parameter Effects:**

- **`guidance_scale`**: Higher values (e.g., 7-15) make the model follow the prompt more closely but may reduce diversity. Lower values (e.g., 1-5) produce more diverse results but may deviate from the prompt.

- **`infer_steps`**: More steps (e.g., 100) produce higher quality but take longer. Fewer steps (e.g., 30) are faster but may have lower quality.

- **`flow_shift`**: Controls the noise schedule in flow matching. Values between 5-10 are typical. Higher values shift more noise to early timesteps.

- **`video_length`**: Must satisfy `(video_length - 1) % 4 == 0` due to VAE temporal compression ratio of 4.

Sources: [hyvideo/inference.py:571-578](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:730-750]()

## Complete End-to-End Execution Trace

This sequence diagram traces the complete execution from CLI invocation to saved video, showing all major method calls with actual method names.

**Full Execution Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "sample_video.py"
    participant Sampler as "HunyuanVideoSampler"
    participant Pipeline as "HunyuanVideoPipeline"
    participant TextEnc as "TextEncoder"
    participant Transformer as "HYVideoDiffusionTransformer"
    participant Scheduler as "FlowMatchDiscreteScheduler"
    participant VAE as "AutoencoderKLCausal3D"
    
    User->>CLI: python sample_video.py --prompt "..."
    CLI->>CLI: parse_args()
    CLI->>Sampler: HunyuanVideoSampler.from_pretrained(args)
    
    Note over Sampler: Load models: transformer, VAE,<br/>text_encoder, text_encoder_2
    
    Sampler->>Pipeline: HunyuanVideoPipeline(vae, text_encoder,<br/>  text_encoder_2, transformer, scheduler)
    Pipeline-->>Sampler: pipeline instance
    
    CLI->>Sampler: predict(prompt, height, width,<br/>  video_length, seed, infer_steps, ...)
    
    Sampler->>Sampler: Validate inputs (height, width, video_length)
    Sampler->>Sampler: Process seeds → List[torch.Generator]
    Sampler->>Sampler: get_rotary_pos_embed(video_length, height, width)
    
    Sampler->>Pipeline: __call__(prompt, height, width, video_length,<br/>  num_inference_steps, guidance_scale,<br/>  freqs_cis, generator, ...)
    
    Pipeline->>Pipeline: encode_prompt(prompt, negative_prompt)
    Pipeline->>TextEnc: encode(prompt)
    TextEnc-->>Pipeline: prompt_embeds (B, 256, 4096)
    Pipeline->>TextEnc: encode(prompt) [text_encoder_2]
    TextEnc-->>Pipeline: prompt_embeds_2 (B, 77, 768)
    
    Pipeline->>Pipeline: prepare_latents(batch_size, num_channels_latents,<br/>  video_length, height, width, generator)
    Note over Pipeline: Initialize latents with torch.randn<br/>shape: (B, 16, T//4, H//8, W//8)
    
    Pipeline->>Scheduler: set_timesteps(num_inference_steps)
    Scheduler-->>Pipeline: timesteps array
    
    loop For each timestep in timesteps
        Pipeline->>Pipeline: latent_model_input = cat([latents, latents])
        Pipeline->>Transformer: forward(x=latent_model_input, t=timestep,<br/>  text_states=prompt_embeds,<br/>  text_states_2=prompt_embeds_2,<br/>  freqs_cos, freqs_sin, guidance)
        
        Transformer-->>Pipeline: model_output (2*B, 16, T//4, H//8, W//8)
        
        Pipeline->>Pipeline: Apply CFG:<br/>uncond, text = model_output.chunk(2)<br/>noise_pred = uncond + scale * (text - uncond)
        
        Pipeline->>Scheduler: step(model_output=noise_pred,<br/>  timestep=t, sample=latents)
        Scheduler-->>Pipeline: prev_sample (updated latents)
        
        Pipeline->>Pipeline: latents = prev_sample
    end
    
    Pipeline->>Pipeline: latents = latents / vae.config.scaling_factor
    Pipeline->>VAE: decode(latents, enable_tiling=enable_tiling)
    VAE-->>Pipeline: video (B, T*4, 3, H, W)
    
    Pipeline->>Pipeline: video = (video / 2 + 0.5).clamp(0, 1)
    Pipeline->>Pipeline: Convert to output_type format
    
    Pipeline-->>Sampler: HunyuanVideoPipelineOutput(videos)
    Sampler-->>CLI: dict(samples, seeds, prompts)
    
    CLI->>CLI: save_videos_grid(samples, path)
    CLI-->>User: Saved video to ./results/
```

Sources: [sample_video.py:1-80](), [hyvideo/inference.py:143-673](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:662-1100]()

## Memory Management During Inference

HunyuanVideo includes several optimizations to manage the substantial memory requirements of video generation:

```mermaid
flowchart TD
    subgraph "Memory Optimization Options"
        cpu["CPU Offloading"]
        fp8["FP8 Quantization"]
        tiling["VAE Tiling"]
        parallelize["Multi-GPU Inference"]
    end
    
    subgraph "Pipeline Components"
        text_enc["Text Encoders"]
        transformer["Transformer"]
        vae["VAE"]
    end
    
    cpu -->|Can offload| text_enc
    cpu -->|Can offload| vae
    fp8 -->|Reduces precision of| transformer
    tiling -->|Enables processing in chunks| vae
    parallelize -->|Distributes computation of| transformer
    
    pipeline["HunyuanVideoPipeline"] --- text_enc
    pipeline --- transformer
    pipeline --- vae
```

Sources: [hyvideo/inference.py:107-142](), [hyvideo/inference.py:157-175](), [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:444-446]()

## Error Handling and Validation

The pipeline includes validation at several stages to ensure proper execution:

1. **Input Validation**: Checking prompt types, dimensions, etc.
2. **Model Compatibility**: Ensuring models can work together
3. **Parameter Validation**: Verifying parameter values are within acceptable ranges

Sources: [hyvideo/diffusion/pipelines/pipeline_hunyuan_video.py:482-556](), [hyvideo/inference.py:571-589]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/config.py](hyvideo/config.py)

</details>



The Configuration System provides a centralized argument parsing and validation infrastructure for HunyuanVideo. It defines all command-line parameters available to users, organizes them into logical categories, and ensures their validity before inference begins. This system serves as the primary interface for controlling model behavior, resource usage, and generation parameters.

For information about using these configurations in practice, see [Basic Usage](#4) and [Advanced Features](#5).

---

## Overview

The configuration system is implemented primarily in `hyvideo/config.py` and consists of three main components:

1. **Argument Parser Factory**: Functions that build argument groups for different subsystems
2. **Validation Layer**: Checks for configuration consistency and compatibility
3. **Configuration Object**: The resulting `args` namespace that flows through the inference pipeline

All user-facing scripts (`sample_video.py`, `gradio_server.py`, `sample_video_parallel.py`) invoke `parse_args()` as their entry point to configuration management.

**Sources**: [hyvideo/config.py:1-399]()

---

## Configuration Architecture

The following diagram shows how the configuration system is structured and how argument categories relate to system components:

```mermaid
graph TB
    subgraph "Entry Point"
        parse_args["parse_args()<br/>Line 7"]
    end
    
    subgraph "Argument Group Builders"
        add_network["add_network_args()<br/>Line 22"]
        add_models["add_extra_models_args()<br/>Line 54"]
        add_denoise["add_denoise_schedule_args()<br/>Line 175"]
        add_inference["add_inference_args()<br/>Line 219"]
        add_parallel["add_parallel_args()<br/>Line 364"]
    end
    
    subgraph "Validation"
        sanity_check["sanity_check_args()<br/>Line 384"]
    end
    
    subgraph "Configuration Output"
        args_namespace["args Namespace<br/>Validated Configuration Object"]
    end
    
    subgraph "Target Components"
        transformer["HYVideoDiffusionTransformer<br/>--model, --precision<br/>--latent-channels"]
        vae["AutoencoderKLCausal3D<br/>--vae, --vae-precision<br/>--vae-tiling"]
        text_enc["Text Encoders<br/>--text-encoder<br/>--text-encoder-2"]
        scheduler["FlowMatchDiscreteScheduler<br/>--flow-shift, --flow-solver<br/>--flow-reverse"]
        pipeline["HunyuanVideoPipeline<br/>--infer-steps, --cfg-scale<br/>--embedded-cfg-scale"]
        xdit["xDiT Parallelism<br/>--ulysses-degree<br/>--ring-degree"]
    end
    
    parse_args --> add_network
    parse_args --> add_models
    parse_args --> add_denoise
    parse_args --> add_inference
    parse_args --> add_parallel
    
    add_network --> sanity_check
    add_models --> sanity_check
    add_denoise --> sanity_check
    add_inference --> sanity_check
    add_parallel --> sanity_check
    
    sanity_check --> args_namespace
    
    args_namespace -.Network Args.-> transformer
    args_namespace -.Models Args.-> vae
    args_namespace -.Models Args.-> text_enc
    args_namespace -.Denoise Args.-> scheduler
    args_namespace -.Inference Args.-> pipeline
    args_namespace -.Parallel Args.-> xdit
```

**Sources**: [hyvideo/config.py:7-19](), [hyvideo/config.py:384-398]()

---

## Argument Categories

The configuration system organizes parameters into five logical categories, each managed by a dedicated builder function.

### Network Arguments

Network arguments control the core diffusion transformer architecture and precision settings.

| Argument | Default | Description |
|----------|---------|-------------|
| `--model` | `"HYVideo-T/2-cfgdistill"` | Model variant to use. Choices defined in `HUNYUAN_VIDEO_CONFIG` |
| `--latent-channels` | `16` | Number of latent channels for DiT. Must match VAE output channels |
| `--precision` | `"bf16"` | Backbone precision mode: `fp32`, `fp16`, or `bf16` |
| `--rope-theta` | `256` | Theta parameter for Rotary Position Embedding (RoPE) |

The `--model` parameter selects between available model configurations. As of the current release, this typically refers to different checkpoint variants (e.g., standard vs. cfg-distilled models).

**Sources**: [hyvideo/config.py:22-51]()

---

### Extra Models Arguments

These arguments configure auxiliary models: the VAE, text encoders, and tokenizers.

#### VAE Configuration

| Argument | Default | Description |
|----------|---------|-------------|
| `--vae` | `"884-16c-hy"` | VAE model identifier (format: `{temporal}x{spatial}x{channels}c-{name}`) |
| `--vae-precision` | `"fp16"` | VAE precision mode |
| `--vae-tiling` | `True` | Enable spatial/temporal tiling to reduce memory usage |

#### Primary Text Encoder (MLLM)

| Argument | Default | Description |
|----------|---------|-------------|
| `--text-encoder` | `"llm"` | Primary text encoder identifier |
| `--text-encoder-precision` | `"fp16"` | Text encoder precision |
| `--text-states-dim` | `4096` | Hidden state dimension (MLLM produces 4096-dim embeddings) |
| `--text-len` | `256` | Maximum token length |
| `--tokenizer` | `"llm"` | Tokenizer identifier |
| `--prompt-template` | `"dit-llm-encode"` | Template for image generation prompts |
| `--prompt-template-video` | `"dit-llm-encode-video"` | Template for video generation prompts |
| `--hidden-state-skip-layer` | `2` | Number of final layers to skip when extracting hidden states |
| `--apply-final-norm` | `False` | Whether to apply final layer normalization |

#### Secondary Text Encoder (CLIP)

| Argument | Default | Description |
|----------|---------|-------------|
| `--text-encoder-2` | `"clipL"` | Secondary text encoder (CLIP-L) |
| `--text-encoder-precision-2` | `"fp16"` | CLIP encoder precision |
| `--text-states-dim-2` | `768` | CLIP hidden state dimension |
| `--tokenizer-2` | `"clipL"` | CLIP tokenizer |
| `--text-len-2` | `77` | Maximum CLIP token length |

**Sources**: [hyvideo/config.py:54-172]()

---

### Denoise Schedule Arguments

These parameters control the flow matching scheduler behavior during the denoising process.

| Argument | Default | Description |
|----------|---------|-------------|
| `--denoise-type` | `"flow"` | Denoising strategy type |
| `--flow-shift` | `7.0` | Shift factor for timestep distribution (higher = more detail-focused steps) |
| `--flow-reverse` | `False` | If true, sample from t=1→t=0; if false, t=0→t=1 |
| `--flow-solver` | `"euler"` | ODE solver for flow matching |
| `--use-linear-quadratic-schedule` | `False` | Use linear-quadratic timestep schedule (MovieGen-style) |
| `--linear-schedule-end` | `25` | End step for linear portion of LQ schedule |

The `--flow-shift` parameter is critical for quality: it reshapes the timestep distribution to allocate more sampling steps to high-noise regions where detail emerges. The default value of 7.0 has been tuned for optimal video quality.

**Sources**: [hyvideo/config.py:175-216]()

---

### Inference Arguments

Inference arguments control model loading, generation parameters, and output handling.

#### Model Loading

| Argument | Default | Description |
|----------|---------|-------------|
| `--model-base` | `"ckpts"` | Root directory for all model checkpoints |
| `--dit-weight` | `"ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states.pt"` | Path to transformer weights |
| `--model-resolution` | `"540p"` | Resolution preset: `540p` or `720p` |
| `--load-key` | `"module"` | State dict key: `module` (standard) or `ema` (exponential moving average) |
| `--use-cpu-offload` | `False` | Offload inactive model layers to CPU to save GPU memory |

#### Generation Parameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--batch-size` | `1` | Number of videos to generate in parallel |
| `--infer-steps` | `50` | Number of denoising steps (more = higher quality but slower) |
| `--video-size` | `[720, 1280]` | Video dimensions [height, width] in pixels |
| `--video-length` | `129` | Number of frames (must be 4n+1 for 3D VAE) |
| `--prompt` | `None` | Text prompt for generation |
| `--seed` | `None` | Random seed (None = random) |
| `--seed-type` | `"auto"` | Seed handling: `file`, `random`, `fixed`, or `auto` |

#### Guidance Parameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--neg-prompt` | `None` | Negative prompt for classifier-free guidance |
| `--cfg-scale` | `1.0` | Standard CFG scale (typically left at 1.0) |
| `--embedded-cfg-scale` | `6.0` | Embedded guidance scale (primary guidance control) |

#### Output Configuration

| Argument | Default | Description |
|----------|---------|-------------|
| `--save-path` | `"./results"` | Output directory for generated videos |
| `--save-path-suffix` | `""` | Suffix appended to save directory name |
| `--name-suffix` | `""` | Suffix appended to individual video filenames |
| `--num-videos` | `1` | Number of videos to generate per prompt |

#### Optimization Flags

| Argument | Default | Description |
|----------|---------|-------------|
| `--disable-autocast` | `False` | Disable automatic mixed precision |
| `--use-fp8` | `False` | Use FP8 quantized weights (~10GB memory savings) |
| `--reproduce` | `False` | Enable deterministic algorithms for reproducibility |

**Sources**: [hyvideo/config.py:219-361]()

---

### Parallel Arguments

These arguments configure multi-GPU parallelism via the xDiT framework.

| Argument | Default | Description |
|----------|---------|-------------|
| `--ulysses-degree` | `1` | Ulysses attention parallelism degree (splits sequence dimension) |
| `--ring-degree` | `1` | Ring attention parallelism degree (splits attention computation) |

The product `ulysses-degree × ring-degree` must equal the total number of GPUs. For example, on 8 GPUs:
- `--ulysses-degree 8 --ring-degree 1`: Maximum sequence parallelism
- `--ulysses-degree 4 --ring-degree 2`: Hybrid parallelism
- `--ulysses-degree 1 --ring-degree 8`: Maximum ring attention

Valid configurations depend on video resolution and length. See [Multi-GPU Inference](#5.2) for detailed tables.

**Sources**: [hyvideo/config.py:364-381]()

---

## Validation Mechanisms

The `sanity_check_args()` function performs post-parsing validation to ensure configuration consistency.

```mermaid
flowchart TD
    start["sanity_check_args(args)"]
    
    check_vae["Validate VAE format<br/>Pattern: \\d{"{"}2,3{"}"}-\\d{"{"}1,2{"}"}c-\\w+"]
    extract_channels["Extract VAE channels<br/>from format string"]
    
    check_latent_set{"args.latent_channels<br/>is None?"}
    set_latent["args.latent_channels =<br/>vae_channels"]
    
    check_match{"vae_channels ==<br/>args.latent_channels?"}
    raise_error["Raise ValueError:<br/>Latent/VAE channel mismatch"]
    
    return_args["Return validated args"]
    
    start --> check_vae
    check_vae --> extract_channels
    extract_channels --> check_latent_set
    
    check_latent_set -->|Yes| set_latent
    check_latent_set -->|No| check_match
    set_latent --> return_args
    
    check_match -->|No| raise_error
    check_match -->|Yes| return_args
```

### VAE Channel Validation

The primary validation ensures that the number of latent channels specified for the transformer matches the VAE's output channels. This is critical because the VAE compresses video into a specific channel dimension, and the transformer must be configured to accept that dimensionality.

The VAE identifier follows a strict format: `{temporal_compression}-{channel_count}c-{name}`. For example, `"884-16c-hy"` indicates:
- 8× temporal compression
- 8× spatial compression  
- 16 output channels
- "hy" (HunyuanVideo) identifier

The validator extracts the channel count using a regex pattern and either:
1. Auto-sets `latent_channels` if not provided, or
2. Raises a `ValueError` if there's a mismatch

**Sources**: [hyvideo/config.py:384-398]()

---

## Configuration Flow Through System

The following diagram shows how configuration propagates from parsing to model initialization:

```mermaid
sequenceDiagram
    participant CLI as sample_video.py
    participant Parser as parse_args()
    participant Builders as Argument Builders
    participant Validator as sanity_check_args()
    participant Sampler as HunyuanVideoSampler
    participant Pipeline as HunyuanVideoPipeline
    participant Models as Model Components
    
    CLI->>Parser: Invoke with sys.argv
    Parser->>Builders: add_network_args(parser)
    Parser->>Builders: add_extra_models_args(parser)
    Parser->>Builders: add_denoise_schedule_args(parser)
    Parser->>Builders: add_inference_args(parser)
    Parser->>Builders: add_parallel_args(parser)
    Builders-->>Parser: Configured ArgumentParser
    
    Parser->>Parser: parser.parse_args()
    Parser->>Validator: sanity_check_args(args)
    Validator->>Validator: Validate VAE channels
    Validator->>Validator: Check latent_channels match
    Validator-->>Parser: Validated args
    Parser-->>CLI: args namespace
    
    CLI->>Sampler: HunyuanVideoSampler(args)
    Sampler->>Pipeline: Create pipeline with args
    Pipeline->>Models: Initialize Transformer (args.model, args.precision)
    Pipeline->>Models: Initialize VAE (args.vae, args.vae_precision)
    Pipeline->>Models: Initialize Text Encoders (args.text_encoder, ...)
    Pipeline->>Models: Initialize Scheduler (args.flow_shift, ...)
    Models-->>Pipeline: Initialized components
    Pipeline-->>Sampler: Configured pipeline
    Sampler-->>CLI: Ready for inference
```

**Sources**: [hyvideo/config.py:7-19](), [README.md:322-334]()

---

## Usage Examples

### Basic Configuration

The simplest invocation uses mostly defaults:

```bash
python sample_video.py \
    --prompt "A cat walks on the grass" \
    --video-size 720 1280 \
    --video-length 129
```

This generates a single 720p video using:
- Default model: `HYVideo-T/2-cfgdistill`
- Default precision: `bf16`
- Default steps: 50
- Default VAE: `884-16c-hy`

**Sources**: [README.md:326-334]()

---

### Memory-Constrained Configuration

For systems with limited GPU memory:

```bash
python sample_video.py \
    --prompt "A cat walks on the grass" \
    --video-size 544 960 \
    --video-length 129 \
    --infer-steps 50 \
    --use-cpu-offload \
    --vae-tiling \
    --flow-reverse
```

This configuration:
- Uses 540p resolution (requires ~45GB instead of ~60GB)
- Enables CPU offloading for inactive layers
- Enables VAE tiling to reduce peak memory during decode
- Uses reverse flow (t=1→t=0) for the recommended sampling direction

**Sources**: [README.md:322-334]()

---

### FP8 Quantized Configuration

To use FP8 quantized weights for additional memory savings:

```bash
python sample_video.py \
    --dit-weight ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8.pt \
    --use-fp8 \
    --use-cpu-offload \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --flow-reverse
```

The `--use-fp8` flag enables FP8 dequantization at runtime, requiring the corresponding `_fp8_map.pt` scale file.

**Sources**: [README.md:454-472]()

---

### Multi-GPU Parallel Configuration

For distributed inference across 8 GPUs:

```bash
torchrun --nproc_per_node=8 sample_video.py \
    --video-size 1280 720 \
    --video-length 129 \
    --infer-steps 50 \
    --ulysses-degree 4 \
    --ring-degree 2 \
    --flow-reverse \
    --prompt "A cat walks on the grass"
```

This hybrid parallelism configuration:
- Splits sequence dimension 4 ways (Ulysses)
- Splits attention computation 2 ways (Ring)
- Total: 4×2 = 8 GPUs

**Sources**: [README.md:375-385]()

---

## Configuration Reference Table

For quick reference, here are the most commonly modified parameters:

| Category | Parameter | Typical Values | Impact |
|----------|-----------|----------------|--------|
| **Quality** | `--infer-steps` | 30-50 | Higher = better quality, slower |
| | `--embedded-cfg-scale` | 4.0-8.0 | Higher = stronger prompt adherence |
| | `--flow-shift` | 5.0-9.0 | Higher = more detail refinement |
| **Resolution** | `--video-size` | `[720,1280]`, `[544,960]` | Affects memory and quality |
| | `--video-length` | 129, 65, 33 | Must be 4n+1 |
| **Memory** | `--use-cpu-offload` | True/False | Reduces GPU memory usage |
| | `--vae-tiling` | True/False | Reduces VAE decode memory |
| | `--use-fp8` | True/False | ~10GB memory savings |
| **Parallelism** | `--ulysses-degree` | 1, 2, 4, 8 | Sequence parallelism degree |
| | `--ring-degree` | 1, 2, 4, 8 | Attention parallelism degree |
| **Reproducibility** | `--seed` | 0-2^32 | Fixed seed for consistency |
| | `--reproduce` | True/False | Enable deterministic mode |

**Sources**: [hyvideo/config.py:1-399](), [README.md:346-360]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ckpts/README.md](ckpts/README.md)
- [gradio_server.py](gradio_server.py)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing HunyuanVideo and preparing the runtime environment. It covers dependency installation, hardware requirements, model weight downloads, and text encoder preprocessing. For information about running inference after setup, see [Basic Usage](#4). For advanced optimization techniques, see [Advanced Features](#5).

## Overview

The installation process involves four main steps:
1. Setting up the Python environment with required dependencies
2. Downloading pretrained model weights (~200GB)
3. Preprocessing text encoder models to optimize memory usage
4. Verifying the installation

```mermaid
flowchart TD
    Start["Start Installation"]
    Clone["Clone Repository<br/>git clone"]
    EnvSetup["Environment Setup<br/>Conda + PyTorch"]
    Dependencies["Install Dependencies<br/>requirements.txt"]
    FlashAttn["Install Flash Attention v2<br/>Optional acceleration"]
    xDiT["Install xFuser<br/>Multi-GPU support"]
    DownloadModels["Download Model Weights<br/>huggingface-cli"]
    Preprocess["Preprocess Text Encoders<br/>preprocess_text_encoder_tokenizer_utils.py"]
    Verify["Verify Installation<br/>sample_video.py"]
    Complete["Installation Complete"]
    
    Start --> Clone
    Clone --> EnvSetup
    EnvSetup --> Dependencies
    Dependencies --> FlashAttn
    FlashAttn --> xDiT
    xDiT --> DownloadModels
    DownloadModels --> Preprocess
    Preprocess --> Verify
    Verify --> Complete
```

**Installation Workflow Diagram**

Sources: [README.md:238-274](), [README.md:306-309]()

---

## Hardware Requirements

HunyuanVideo requires significant computational resources. The following table specifies the minimum hardware requirements for inference:

| Component | Requirement | Details |
|-----------|-------------|---------|
| **GPU** | NVIDIA GPU with CUDA support | Tested on single 80GB GPU |
| **GPU Memory (720p)** | 60GB minimum | For 720×1280×129f generation |
| **GPU Memory (540p)** | 45GB minimum | For 544×960×129f generation |
| **CUDA Version** | 11.8 or 12.4+ | CUDA 12.4 recommended |
| **Operating System** | Linux | Primary tested platform |
| **Disk Space** | ~200GB | For model checkpoints |

Memory optimization techniques in [Memory Optimization Techniques](#5.3) can reduce GPU memory requirements through CPU offloading, FP8 quantization, and VAE tiling.

```mermaid
graph LR
    subgraph "Memory Requirements by Resolution"
        R720["720×1280×129f<br/>60GB VRAM"]
        R540["544×960×129f<br/>45GB VRAM"]
    end
    
    subgraph "Optimization Options"
        CPUOffload["--use-cpu-offload<br/>Offload inactive layers"]
        FP8["--use-fp8<br/>~10GB savings"]
        Tiling["--vae-tiling<br/>Tile-based processing"]
        MultiGPU["Multi-GPU<br/>xDiT parallelism"]
    end
    
    R720 --> CPUOffload
    R720 --> FP8
    R720 --> Tiling
    R720 --> MultiGPU
    R540 --> CPUOffload
```

**Memory Requirements and Optimization Strategies**

Sources: [README.md:221-235]()

---

## Environment Preparation

### Python Environment Setup

HunyuanVideo requires Python 3.10.9 and specific versions of PyTorch and other dependencies. The installation uses Conda for environment management.

**Step 1: Clone Repository**

```bash
git clone https://github.com/Tencent-Hunyuan/HunyuanVideo
cd HunyuanVideo
```

**Step 2: Create Conda Environment**

```bash
conda create -n HunyuanVideo python==3.10.9
conda activate HunyuanVideo
```

**Step 3: Install PyTorch**

Choose the appropriate command based on your CUDA version:

For CUDA 11.8:
```bash
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=11.8 -c pytorch -c nvidia
```

For CUDA 12.4:
```bash
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=12.4 -c pytorch -c nvidia
```

**Step 4: Install Dependencies**

```bash
python -m pip install -r requirements.txt
```

The `requirements.txt` includes:
- `diffusers==0.31.0` - Hugging Face diffusion pipelines
- `transformers==4.46.3` - Text encoder models
- `accelerate==1.1.1` - Model loading and optimization
- `gradio==5.0.0` - Web interface
- Additional utilities (opencv-python, einops, loguru, etc.)

**Step 5: Install Flash Attention v2 (Optional)**

Flash Attention v2 accelerates attention operations. Requires CUDA 11.8 or above:

```bash
python -m pip install ninja
python -m pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3
```

**Step 6: Install xFuser for Multi-GPU Support (Optional)**

For parallel inference across multiple GPUs:

```bash
python -m pip install xfuser==0.4.0
```

Sources: [README.md:238-274](), [requirements.txt:1-15]()

### Troubleshooting Float Point Exceptions

Some GPU types may encounter float point exceptions (core dumps). Two solutions are available:

**Option 1: Update CUDA Dependencies**

Ensure CUDA 12.4 with updated CUBLAS and CUDNN:

```bash
pip install nvidia-cublas-cu12==12.4.5.8
export LD_LIBRARY_PATH=/opt/conda/lib/python3.8/site-packages/nvidia/cublas/lib/
```

**Option 2: Force CUDA 11.8 Versions**

Explicitly use CUDA 11.8 compiled packages:

```bash
pip uninstall -r requirements.txt
pip uninstall -y xfuser
pip install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
pip install ninja
pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3
pip install xfuser==0.4.0
```

Sources: [README.md:276-291]()

### Docker Installation

Pre-built Docker images are available for both CUDA versions:

**CUDA 12.4 (Recommended):**
```bash
docker pull hunyuanvideo/hunyuanvideo:cuda_12
docker run -itd --gpus all --init --net=host --uts=host --ipc=host \
  --name hunyuanvideo --security-opt=seccomp=unconfined \
  --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged \
  hunyuanvideo/hunyuanvideo:cuda_12
```

**CUDA 11.8:**
```bash
docker pull hunyuanvideo/hunyuanvideo:cuda_11
docker run -itd --gpus all --init --net=host --uts=host --ipc=host \
  --name hunyuanvideo --security-opt=seccomp=unconfined \
  --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged \
  hunyuanvideo/hunyuanvideo:cuda_11
```

Sources: [README.md:293-303]()

---

## Model Weights

### Directory Structure

All model checkpoints are stored in the `ckpts/` directory with the following structure:

```
HunyuanVideo/
├── ckpts/
│   ├── README.md
│   ├── hunyuan-video-t2v-720p/
│   │   ├── transformers/
│   │   │   ├── mp_rank_00_model_states.pt          # Standard weights
│   │   │   ├── mp_rank_00_model_states_fp8.pt      # FP8 quantized weights
│   │   │   └── mp_rank_00_model_states_fp8_map.pt  # FP8 scale mapping
│   │   └── vae/
│   ├── text_encoder/                                # MLLM (preprocessed)
│   └── text_encoder_2/                              # CLIP
```

```mermaid
graph TB
    Root["ckpts/"]
    HV["hunyuan-video-t2v-720p/"]
    Trans["transformers/"]
    VAE["vae/"]
    TE1["text_encoder/"]
    TE2["text_encoder_2/"]
    
    StandardW["mp_rank_00_model_states.pt<br/>~30GB standard weights"]
    FP8W["mp_rank_00_model_states_fp8.pt<br/>~20GB FP8 weights"]
    FP8Map["mp_rank_00_model_states_fp8_map.pt<br/>Scale mappings"]
    
    Root --> HV
    Root --> TE1
    Root --> TE2
    HV --> Trans
    HV --> VAE
    Trans --> StandardW
    Trans --> FP8W
    Trans --> FP8Map
    
    TE1 -.Preprocessed from.-> LLaVA["llava-llama-3-8b-v1_1-transformers"]
    TE2 -.Downloaded from.-> CLIP["openai/clip-vit-large-patch14"]
```

**Model Directory Structure**

Sources: [ckpts/README.md:3-17]()

### Downloading HunyuanVideo Model

**Step 1: Install Hugging Face CLI**

```bash
python -m pip install "huggingface_hub[cli]"
```

**Step 2: Download Model Weights**

```bash
cd HunyuanVideo
huggingface-cli download tencent/HunyuanVideo --local-dir ./ckpts
```

Download time varies from 10 minutes to 1 hour depending on network conditions. The command downloads:
- Transformer model weights (~30GB standard, ~20GB FP8)
- 3D VAE weights
- Configuration files

**Network Optimization Tips:**

For users in China experiencing slow downloads, use HF-Mirror:
```bash
HF_ENDPOINT=https://hf-mirror.com huggingface-cli download tencent/HunyuanVideo --local-dir ./ckpts
```

The `huggingface-cli` supports resuming interrupted downloads. If an error occurs during download (e.g., `.huggingface/.gitignore.lock`), ignore it and rerun the command.

Sources: [ckpts/README.md:19-56]()

### Downloading Text Encoders

HunyuanVideo uses two text encoders: an MLLM (Multimodal Large Language Model) and CLIP. Both require separate downloads.

**MLLM Text Encoder**

Download the llava-llama-3-8b-v1_1-transformers model:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download xtuner/llava-llama-3-8b-v1_1-transformers --local-dir ./llava-llama-3-8b-v1_1-transformers
```

**CLIP Text Encoder**

Download the CLIP ViT-L/14 model:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download openai/clip-vit-large-patch14 --local-dir ./text_encoder_2
```

Sources: [ckpts/README.md:59-86]()

### Text Encoder Preprocessing

The MLLM model must be preprocessed to separate the language model components and optimize GPU memory usage. This step is **required** before running inference.

```mermaid
flowchart LR
    Input["llava-llama-3-8b-v1_1-transformers/<br/>Complete MLLM model"]
    Script["preprocess_text_encoder_tokenizer_utils.py"]
    Output["text_encoder/<br/>Language model only"]
    
    Input -->|"--input_dir"| Script
    Script -->|"--output_dir"| Output
    
    Details["Extracts:<br/>• Language model weights<br/>• Tokenizer files<br/>• Configuration<br/><br/>Excludes:<br/>• Vision tower<br/>• Multimodal projector"]
    
    Script -.-> Details
```

**Text Encoder Preprocessing Workflow**

Run the preprocessing script:

```bash
cd HunyuanVideo
python hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py \
  --input_dir ckpts/llava-llama-3-8b-v1_1-transformers \
  --output_dir ckpts/text_encoder
```

This script extracts only the language model components from the full MLLM, reducing memory requirements during model loading. The `text_encoder/` directory will contain:
- Language model weights
- Tokenizer configuration
- Model configuration files

Sources: [ckpts/README.md:72-76](), [README.md:163-170]()

---

## Installation Verification

After completing the installation and model downloads, verify the setup by running a simple inference test:

```bash
cd HunyuanVideo

python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --use-cpu-offload \
    --save-path ./results
```

This command:
- Loads the `HunyuanVideoSampler` from pretrained weights
- Generates a 5-second (129 frames) 720p video
- Uses CPU offloading to reduce memory requirements
- Saves output to `./results/`

If successful, you should see:
1. Model loading messages
2. Progress bars for the 50 denoising steps
3. A saved video file in `./results/`

```mermaid
graph TD
    Verify["Verification Test"]
    LoadModels["Load Models<br/>HunyuanVideoSampler.from_pretrained"]
    CheckTransformer["Check Transformer<br/>mp_rank_00_model_states.pt"]
    CheckVAE["Check VAE<br/>vae/"]
    CheckTE1["Check Text Encoder 1<br/>text_encoder/"]
    CheckTE2["Check Text Encoder 2<br/>text_encoder_2/"]
    RunInference["Run Inference<br/>50 steps denoising"]
    SaveOutput["Save Video<br/>./results/"]
    Success["✓ Installation Verified"]
    
    Verify --> LoadModels
    LoadModels --> CheckTransformer
    LoadModels --> CheckVAE
    LoadModels --> CheckTE1
    LoadModels --> CheckTE2
    CheckTransformer --> RunInference
    CheckVAE --> RunInference
    CheckTE1 --> RunInference
    CheckTE2 --> RunInference
    RunInference --> SaveOutput
    SaveOutput --> Success
```

**Installation Verification Flow**

Sources: [README.md:321-334](), [gradio_server.py:14-21]()

---

## Configuration Reference

The installation supports various runtime configurations through command-line arguments. Key configuration categories include:

| Category | Arguments | Purpose |
|----------|-----------|---------|
| **Model Paths** | `--model-base`, `--dit-weight`, `--vae`, `--text-encoder`, `--text-encoder-2` | Specify custom model checkpoint locations |
| **Memory Optimization** | `--use-cpu-offload`, `--use-fp8`, `--vae-tiling` | Reduce GPU memory requirements |
| **Precision** | `--precision` | Set inference precision (bf16, fp32) |
| **Parallelism** | `--ulysses-degree`, `--ring-degree` | Configure multi-GPU distribution |

The default configuration assumes models are located at:
- Transformer: `ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states.pt`
- VAE: `ckpts/hunyuan-video-t2v-720p/vae/`
- Text Encoder 1: `ckpts/text_encoder/`
- Text Encoder 2: `ckpts/text_encoder_2/`

For detailed parameter documentation, see [Configuration Parameters](#4.3). For multi-GPU setup, see [Multi-GPU Inference](#5.2). For FP8 usage, see [FP8 Quantization](#5.1).

```mermaid
graph LR
    subgraph "parse_args Configuration System"
        Parser["parse_args<br/>config.py"]
        
        NetArgs["Network Args<br/>--model, --precision<br/>--latent-channels"]
        ModelArgs["Model Args<br/>--vae, --text-encoder<br/>--dit-weight"]
        InferArgs["Inference Args<br/>--video-size, --video-length<br/>--infer-steps"]
        MemArgs["Memory Args<br/>--use-cpu-offload<br/>--use-fp8, --vae-tiling"]
        ParallelArgs["Parallel Args<br/>--ulysses-degree<br/>--ring-degree"]
    end
    
    Parser --> NetArgs
    Parser --> ModelArgs
    Parser --> InferArgs
    Parser --> MemArgs
    Parser --> ParallelArgs
    
    LoadSampler["HunyuanVideoSampler<br/>.from_pretrained"]
    
    NetArgs --> LoadSampler
    ModelArgs --> LoadSampler
    InferArgs --> LoadSampler
    MemArgs --> LoadSampler
    ParallelArgs --> LoadSampler
```

**Configuration System Architecture**

Sources: [README.md:344-360](), [gradio_server.py:15]()

---

## Next Steps

After completing the installation:

1. **Basic Usage**: Generate your first video using the command-line interface or Gradio web server. See [Basic Usage](#4).

2. **Optimize Performance**: Enable FP8 quantization to save ~10GB GPU memory, or use multi-GPU inference for faster generation. See [Advanced Features](#5).

3. **Explore Parameters**: Experiment with different video resolutions, lengths, guidance scales, and flow parameters. See [Configuration Parameters](#4.3).

4. **Community Integrations**: Integrate with HuggingFace Diffusers, ComfyUI, or other platforms. See [External Integrations](#5.4).

Sources: [README.md:312-473]()

---

# Page: Model Weights

# Model Weights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ckpts/README.md](ckpts/README.md)
- [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py](hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py)

</details>



This page explains how to obtain and set up the pre-trained model weights necessary for running HunyuanVideo. For environment preparation after obtaining these weights, see [Environment Preparation](#3.2).

## Overview of Model Architecture

HunyuanVideo requires several separate model components to function properly. Each component serves a specific purpose in the video generation pipeline.

```mermaid
flowchart TD
    subgraph "Model Components"
        DT["Diffusion Transformer"] 
        VAE["3D Causal VAE"]
        MLLM["MLLM Text Encoder"]
        CLIP["CLIP Text Encoder"]
        PR["Prompt Rewrite Model (Optional)"]
    end
    
    subgraph "Generation Pipeline"
        Text["Text Prompt"] --> PR
        PR --> MLLM
        PR --> CLIP
        MLLM --> TE["Text Embeddings"]
        CLIP --> TE
        TE --> DT
        DT --> LatentRepresentation["Latent Representation"]
        LatentRepresentation --> VAE
        VAE --> Video["Generated Video"]
    end
```

Sources: [README.md:128-180]()

## Model Weight Directory Structure

All model weights are stored in the `HunyuanVideo/ckpts` directory by default with the following structure:

```mermaid
flowchart TD
    Root["HunyuanVideo"] --> CkptsDir["ckpts/"]
    CkptsDir --> MainModel["hunyuan-video-t2v-720p/"]
    CkptsDir --> VAEDir["vae/"]
    CkptsDir --> TE1Dir["text_encoder/"]
    CkptsDir --> TE2Dir["text_encoder_2/"]
    
    MainModel --> TransformersDir["transformers/"]
    TransformersDir --> FP16Model["mp_rank_00_model_states.pt
    (FP16 weights)"]
    TransformersDir --> FP8Model["mp_rank_00_model_states_fp8.pt
    (FP8 quantized weights)"]
    TransformersDir --> FP8Map["mp_rank_00_model_states_fp8_map.pt
    (FP8 scaling maps)"]
```

Sources: [ckpts/README.md:1-17]()

## Downloading Model Weights

### Main HunyuanVideo Model

The main model can be downloaded using the Hugging Face CLI. This downloads the Diffusion Transformer and VAE components.

1. Install the Hugging Face CLI tool:
```bash
python -m pip install "huggingface_hub[cli]"
```

2. Download the model:
```bash
cd HunyuanVideo
huggingface-cli download tencent/HunyuanVideo --local-dir ./ckpts
```

The download may take 10 minutes to 1 hour depending on your network conditions.

Sources: [ckpts/README.md:19-34]()

### Text Encoders

HunyuanVideo uses two text encoders:

1. **MLLM Text Encoder**: Currently an open-source MLLM model is recommended while HunyuanMLLM is not yet released:
```bash
cd HunyuanVideo/ckpts
huggingface-cli download xtuner/llava-llama-3-8b-v1_1-transformers --local-dir ./llava-llama-3-8b-v1_1-transformers
```

After downloading, preprocess the model to optimize memory usage:
```bash
cd HunyuanVideo
python hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py --input_dir ckpts/llava-llama-3-8b-v1_1-transformers --output_dir ckpts/text_encoder
```

2. **CLIP Text Encoder**:
```bash
cd HunyuanVideo/ckpts
huggingface-cli download openai/clip-vit-large-patch14 --local-dir ./text_encoder_2
```

Sources: [ckpts/README.md:59-85]()

### Optional: Prompt Rewrite Model

The Prompt Rewrite model enhances text prompts to improve generation quality. This model is optional but recommended:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download Tencent/HunyuanVideo-PromptRewrite --local-dir ./prompt_rewrite
```

Sources: [README.md:175-179]()

## Memory Optimization with FP8 Weights

For reduced GPU memory usage (approximately 10GB less), you can use the FP8 quantized weights. These weights are automatically downloaded with the main model, but you need to explicitly specify their use during inference:

```bash
DIT_CKPT_PATH=ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8.pt

python3 sample_video.py \
    --dit-weight ${DIT_CKPT_PATH} \
    --use-fp8 \
    # Other parameters...
```

The FP8 weights provide a good balance between generation quality and memory efficiency.

Sources: [README.md:443-469]()

## Memory Requirements by Weight Type

The following table shows the approximate GPU memory requirements for different model weight types:

| Resolution | Dimensions | FP16 Weights | FP8 Weights |
|------------|------------|--------------|-------------|
| 720p       | 720x1280   | ~60GB        | ~50GB       |
| 540p       | 544x960    | ~45GB        | ~35GB       |

Sources: [README.md:218-226]()

## Troubleshooting Weight Downloads

If you encounter network issues during download, try these solutions:

1. **Use a Hugging Face mirror**:
```bash
HF_ENDPOINT=https://hf-mirror.com huggingface-cli download tencent/HunyuanVideo --local-dir ./ckpts
```

2. **Resume interrupted downloads**:
If a download is interrupted, simply rerun the download command to resume where it left off.

3. **Ignore certain errors**:
Errors like `No such file or directory: 'ckpts/.huggingface/.gitignore.lock'` can often be ignored, and the download can be resumed by rerunning the command.

Sources: [ckpts/README.md:36-55]()

## Model Relationship Diagram

This diagram shows how the different model weight components interact in the HunyuanVideo pipeline:

```mermaid
graph TD
    subgraph "HunyuanVideoPipeline"
        PR["PromptRewriteModel
        (Optional)"]
        
        subgraph "Text Encoders"
            MLLM["MLLMTextEncoder
            (text_encoder)"]
            CLIP["CLIPTextEncoder
            (text_encoder_2)"]
        end
        
        DiT["HYVideoDiffusionTransformer
        (transformers/mp_rank_00_model_states.pt)"]
        
        VAE["3DCausalVAE
        (vae)"]
        
        Scheduler["FlowMatchScheduler"]
    end
    
    User["User Prompt"] --> PR
    PR --> MLLM
    PR --> CLIP
    MLLM --> DiT
    CLIP --> DiT
    DiT --> VAE
    Scheduler --> DiT
    VAE --> Output["Generated Video"]
```

Sources: [README.md:134-166]()

## Weight Version Compatibility

Ensure that you're using compatible versions of all model weights. The latest versions of each component are designed to work together:

| Component | Latest Compatible Version |
|-----------|---------------------------|
| Diffusion Transformer | hunyuan-video-t2v-720p |
| 3D VAE | Included with main model |
| MLLM Text Encoder | llava-llama-3-8b-v1_1 |
| CLIP Text Encoder | clip-vit-large-patch14 |
| Prompt Rewrite Model | HunyuanVideo-PromptRewrite |

Sources: [ckpts/README.md:1-85](), [README.md:442-446]()

---

# Page: Environment Preparation

# Environment Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio_server.py](gradio_server.py)
- [requirements.txt](requirements.txt)

</details>



This page outlines the necessary steps to prepare your environment for running HunyuanVideo. It covers installing required dependencies and preprocessing essential components like text encoders. For information about downloading model weights, see [Model Weights](#3.1).

## System Requirements

Before setting up your environment, ensure your system meets the minimum requirements for running HunyuanVideo.

### Hardware Requirements

HunyuanVideo requires significant GPU resources to run efficiently:

| Resolution | Configuration | Approximate GPU Memory Required |
|------------|---------------|--------------------------------|
| 720p       | Standard      | ~60GB                          |
| 540p       | Standard      | ~45GB                          |
| 720p       | With FP8      | ~50GB                          |
| Any        | Multi-GPU     | Memory divided across GPUs     |

### Software Requirements

The following software is needed:
- Python 3.8+
- CUDA 11.8+ and compatible drivers
- Git LFS (for model download)

Sources: [requirements.txt:1-15]()

## Installing Dependencies

HunyuanVideo depends on several Python packages for operation. The recommended approach is to create a virtual environment before installing dependencies.

```bash
# Create a virtual environment
python -m venv hyvideo-env
source hyvideo-env/bin/activate  # On Windows: hyvideo-env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Key Dependencies

The following diagram shows the main dependencies and their relationships in the HunyuanVideo system:

```mermaid
graph TD
    subgraph "Core ML Libraries"
        DIFF["diffusers==0.31.0"]
        TRANS["transformers==4.46.3"]
        TOK["tokenizers==0.20.3"]
        ACCEL["accelerate==1.1.1"]
        SAFE["safetensors==0.4.3"]
    end

    subgraph "Media Processing"
        CV["opencv-python==4.9.0.80"]
        IMGIO["imageio==2.34.0"]
        FFMPEG["imageio-ffmpeg==0.5.1"]
    end

    subgraph "Data Handling"
        NP["numpy==1.24.4"]
        PD["pandas==2.0.3"]
        EIN["einops==0.7.0"]
    end

    subgraph "UI & Utilities"
        GR["gradio==5.0.0"]
        TQDM["tqdm==4.66.2"]
        LOG["loguru==0.7.2"]
    end

    HYVIDEOPIPELINE["HunyuanVideoPipeline"] --> DIFF
    HYVIDEOPIPELINE --> TRANS
    HYVIDEOPIPELINE --> ACCEL
    HYVIDEOPIPELINE --> NP
    HYVIDEOPIPELINE --> EIN
    
    VIDEOGENERATION["Video Generation"] --> CV
    VIDEOGENERATION --> IMGIO
    VIDEOGENERATION --> FFMPEG
    
    WEBINTERFACE["Gradio Web Interface"] --> GR
```

Sources: [requirements.txt:1-15]()

## Text Encoder Preprocessing

HunyuanVideo uses MLLM (Multi-modal Large Language Model) and CLIP text encoders to process text prompts. Before using the system, you need to preprocess the MLLM text encoder.

### Preprocessing Workflow

```mermaid
flowchart TD
    A["Input: LLaVA-LLaMA-3-8B Model"] --> B["preprocess_text_encoder_tokenizer"]
    B --> C1["Extract Language Model"]
    B --> C2["Extract Tokenizer"]
    C1 --> D["Output: Processed Text Encoder"]
    C2 --> D
    D --> E["HunyuanVideo System"]
```

### Preprocessing Steps

1. First, download the LLaVA-LLaMA-3-8B model (refer to [Model Weights](#3.1) for details)
2. Run the preprocessing script with the following command:

```bash
python -m hyvideo.utils.preprocess_text_encoder_tokenizer_utils \
    --input_dir /path/to/llava-llama-3-8b-v1_1-transformers \
    --output_dir /path/to/output/directory
```

If `output_dir` is not specified, the script will use the parent directory of the input path.

Sources: [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py:1-46]()

### How Preprocessing Works

The preprocessing utility extracts the necessary components from the LLaVA model:

1. Loads the LLaVA processor and model using `AutoProcessor` and `LlavaForConditionalGeneration`
2. Extracts the language model component
3. Saves both the language model and tokenizer to the specified output directory

This preprocessing step is crucial as it prepares the text encoder for efficient integration with the HunyuanVideo pipeline.

Sources: [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py:9-23]()

## Environment Configuration for Inference

Before running HunyuanVideo, it's important to understand how the system components are initialized and interact during inference.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "HunyuanVideoPipeline"
    participant TextEnc as "TextEncoder"
    participant DiT as "DiffusionTransformer"
    participant VAE as "3D VAE"
    
    User->>Pipeline: Initialize with model path
    Pipeline->>TextEnc: Load preprocessed text encoders
    Pipeline->>DiT: Load diffusion transformer
    Pipeline->>VAE: Load 3D VAE
    
    User->>Pipeline: Generate video
    Pipeline->>TextEnc: Encode prompt
    TextEnc->>Pipeline: Return text embeddings
    Pipeline->>DiT: Generate latents
    DiT->>Pipeline: Return video latents
    Pipeline->>VAE: Decode latents
    VAE->>Pipeline: Return video frames
    Pipeline->>User: Return generated video
```

### Model Initialization

When starting the HunyuanVideo system, the following initialization process takes place:

1. The system parses arguments to determine model paths and configuration options
2. The `HunyuanVideoSampler` is initialized from the pretrained models, loading:
   - Preprocessed text encoders
   - 3D VAE model
   - Diffusion transformer model
3. Configuration settings are applied, including resolution, optimization options, etc.

Sources: [gradio_server.py:14-21]()

### Environment Variables (Optional)

When running the server interface, you can set the following environment variables:
- `SERVER_NAME`: The server hostname (default: "0.0.0.0")
- `SERVER_PORT`: The port to run the server on (default: "8081")

Sources: [gradio_server.py:136-137]()

## Optional: Environment Optimization

For advanced usage or systems with limited resources, consider the following optimizations:

1. **FP8 Quantization**: Reduces memory requirements at a minimal cost to quality (see [FP8 Quantization](#5.1))
2. **Multi-GPU Inference**: Distributes computation across multiple GPUs (see [Multi-GPU Inference](#5.2))
3. **Memory Optimization**: CPU offloading and VAE tiling techniques (see [Memory Optimization Techniques](#5.3))

After completing these environment preparation steps, you're ready to proceed to basic usage of HunyuanVideo. For more information, see [Basic Usage](#4).

Sources: [gradio_server.py:23-65]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/hunyuanvideo.pdf](assets/hunyuanvideo.pdf)
- [sample_video.py](sample_video.py)
- [scripts/run_sample_video.sh](scripts/run_sample_video.sh)

</details>



This document provides instructions for generating videos using HunyuanVideo through various interfaces. It covers command-line generation, the web interface, and HuggingFace integration. For installation instructions and system requirements, see [Installation and Setup](#3).

## Video Generation Workflow

Before diving into specific usage methods, it's important to understand the basic workflow of video generation in HunyuanVideo.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "HunyuanVideoSampler" as sampler
    participant "Prompt Rewrite" as pr
    participant "Text Encoders" as te
    participant "Diffusion Transformer" as dit
    participant "3D VAE" as vae
    participant "File System" as fs

    user->>sampler: Submit prompt & parameters
    sampler->>pr: Process prompt (optional)
    pr-->>sampler: Enhanced prompt
    sampler->>te: Encode text
    te-->>sampler: Text embeddings
    sampler->>dit: Initialize noise & run diffusion
    loop Diffusion steps
        dit->>dit: Denoising step
    end
    dit-->>sampler: Latent representation
    sampler->>vae: Decode latents
    vae-->>sampler: Video frames
    sampler->>fs: Save as MP4
    fs-->>user: Generated video
```

Sources: [sample_video.py:24-46]()

## Command Line Interface

The command line interface is the most direct way to generate videos with HunyuanVideo. The main script is `sample_video.py`, which handles loading models and generating videos based on provided parameters.

### Basic Command Structure

```bash
python3 sample_video.py \
    --video-size <height> <width> \
    --video-length <frames> \
    --infer-steps <steps> \
    --prompt "<your prompt here>" \
    --save-path <output_directory>
```

### Example Command

Here's a minimal example to generate a video:

```bash
python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --save-path ./results
```

This command will generate a 720p landscape video (720×1280 pixels) with 129 frames based on the given prompt.

Sources: [README.md:318-331](), [scripts/run_sample_video.sh:4-14]()

### Key Parameters

The following table lists the most important parameters for video generation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--prompt` | None | Text prompt for video generation |
| `--video-size` | 720 1280 | Size of the output video (height width) |
| `--video-length` | 129 | Number of frames in the video |
| `--infer-steps` | 50 | Number of diffusion steps for sampling |
| `--embedded-cfg-scale` | 6.0 | Embedded classifier-free guidance scale |
| `--flow-shift` | 7.0 | Shift factor for flow matching schedulers |
| `--flow-reverse` | False | If true, sample from t=1 to t=0 |
| `--seed` | None | Random seed for reproducible generation |
| `--use-cpu-offload` | False | Offload model components to CPU to save memory |
| `--save-path` | ./results | Directory to save generated videos |

Sources: [README.md:344-356]()

### Supported Resolutions

HunyuanVideo supports various aspect ratios and resolutions. The recommended resolution is 720p, but 540p is also available for systems with less GPU memory.

| Resolution | 9:16 (Portrait) | 16:9 (Landscape) | 4:3 | 3:4 | 1:1 (Square) |
|------------|-----------------|------------------|-----|-----|--------------|
| 540p | 544px×960px | 960px×544px | 624px×832px | 832px×624px | 720px×720px |
| 720p (recommended) | 720px×1280px | 1280px×720px | 832px×1104px | 1104px×832px | 960px×960px |

Sources: [README.md:312-316]()

```mermaid
graph TD
    subgraph "Configuration Flow"
        args["Args Parser (parse_args)"]
        sampler["HunyuanVideoSampler.from_pretrained()"]
        predict["hunyuan_video_sampler.predict()"]
        save["save_videos_grid()"]
    end
    
    subgraph "Arguments"
        prompt["--prompt: Text description"]
        videoSize["--video-size: Height Width"]
        videoLength["--video-length: #Frames"]
        steps["--infer-steps: #Steps"]
        seed["--seed: Random seed"]
        cfgScale["--embedded-cfg-scale: Guidance strength"]
        flowParams["--flow-shift/--flow-reverse: Scheduler params"]
        cpuOffload["--use-cpu-offload: Memory optimization"]
    end
    
    args --> sampler
    sampler --> predict
    predict --> save
    
    prompt --> args
    videoSize --> args
    videoLength --> args
    steps --> args
    seed --> args
    cfgScale --> args
    flowParams --> args
    cpuOffload --> args
```

Sources: [sample_video.py:12-55]()

## Memory Optimization for Large Videos

For generating high-resolution videos (720p), you'll need significant GPU memory (around 60GB). To optimize memory usage, you can:

1. Use the `--use-cpu-offload` flag to move parts of the model to CPU when not in use
2. Use FP8 quantization (see [FP8 Quantization](#5.1) for details)
3. Use multi-GPU inference with xDiT (see [Multi-GPU Inference](#5.2) for details)
4. Generate at lower resolutions (540p requires around 45GB)

Example with memory optimization:

```bash
python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --use-cpu-offload \
    --save-path ./results
```

Sources: [README.md:218-225](), [README.md:329-331]()

## Web Interface

HunyuanVideo provides a Gradio-based web interface for interactive video generation.

### Starting the Web Interface

To launch the web interface, run:

```bash
python3 gradio_server.py --flow-reverse
```

By default, the server will be available on localhost. You can customize the server address and port using environment variables:

```bash
SERVER_NAME=0.0.0.0 SERVER_PORT=8081 python3 gradio_server.py --flow-reverse
```

The web interface provides a user-friendly way to:
- Enter and adjust text prompts
- Set video resolution and length
- Adjust generation parameters
- Preview generated videos
- Download results

Sources: [README.md:333-339]()

## HuggingFace Integration

HunyuanVideo is integrated with the HuggingFace Diffusers library, allowing you to use it through the standard Diffusers pipeline interface.

### Using HunyuanVideo with Diffusers

Here's a basic example of using HunyuanVideo through HuggingFace Diffusers:

```python
from diffusers import HunyuanVideoPipeline
import torch

# Load the pipeline
pipeline = HunyuanVideoPipeline.from_pretrained(
    "tencent/HunyuanVideo", 
    torch_dtype=torch.float16
)
pipeline = pipeline.to("cuda")

# Generate a video
video_frames = pipeline(
    prompt="A cat walks on the grass, realistic style.",
    height=720,
    width=1280,
    num_frames=129,
    num_inference_steps=50,
).frames[0]
```

For more advanced usage of HunyuanVideo with Diffusers, refer to the [HuggingFace documentation](https://huggingface.co/docs/diffusers/main/api/pipelines/hunyuan_video).

Sources: [README.md:16-22]()

## Sample Generation Process

When you run a video generation command, HunyuanVideo performs the following steps:

1. Parses command line arguments through `parse_args()`
2. Loads models with `HunyuanVideoSampler.from_pretrained()`
3. Processes the prompt (optionally rewriting it to enhance quality)
4. Encodes the text prompt into embeddings
5. Generates a latent representation through a diffusion process
6. Decodes the latent representation into video frames
7. Saves the result as an MP4 file

The `HunyuanVideoSampler` class handles the entire generation pipeline, coordinating the text encoders, diffusion model, and VAE decoder.

Sources: [sample_video.py:12-55]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hunyuanvideo.pdf](assets/hunyuanvideo.pdf)
- [hyvideo/config.py](hyvideo/config.py)
- [sample_video.py](sample_video.py)
- [scripts/run_sample_video.sh](scripts/run_sample_video.sh)

</details>



This document describes the command-line interface for generating videos using HunyuanVideo. It covers the main entry point script, shell script wrappers, and the comprehensive configuration system that controls all aspects of video generation.

For web-based interaction, see [Web Interface](#4.2). For detailed explanations of all configuration parameters, see [Configuration Parameters](#4.3). For multi-GPU execution patterns, see [Multi-GPU Inference](#5.2).

## Overview

The HunyuanVideo CLI provides a direct Python-based interface for video generation. The system accepts command-line arguments organized into five categories: network architecture, auxiliary models, denoising schedule, inference settings, and parallel execution. Arguments flow through a parsing and validation pipeline before being used to instantiate the sampling engine.

**CLI Execution Flow**

```mermaid
flowchart TD
    User["User invokes CLI"]
    ShellScript["run_sample_video.sh"]
    PythonScript["sample_video.py"]
    ParseArgs["parse_args()"]
    ArgGroups["Argument Groups:<br/>Network, Models, Denoise,<br/>Inference, Parallel"]
    Validate["sanity_check_args()"]
    Sampler["HunyuanVideoSampler.from_pretrained()"]
    Predict["sampler.predict()"]
    Save["save_videos_grid()"]
    Output["MP4 file in results/"]
    
    User --> ShellScript
    User --> PythonScript
    ShellScript --> PythonScript
    PythonScript --> ParseArgs
    ParseArgs --> ArgGroups
    ArgGroups --> Validate
    Validate --> Sampler
    Sampler --> Predict
    Predict --> Save
    Save --> Output
```

Sources: [sample_video.py:1-59](), [scripts/run_sample_video.sh:1-15](), [hyvideo/config.py:7-19]()

## Entry Points

### Primary Python Script

The main CLI entry point is `sample_video.py`, which provides a minimal interface that delegates configuration parsing to the config system and video generation to the sampler.

```mermaid
flowchart LR
    subgraph "sample_video.py"
        Main["main()"]
        ParseArgsCall["args = parse_args()"]
        ValidateRoot["Validate models_root_path"]
        CreateSavePath["Create save directory"]
        LoadSampler["HunyuanVideoSampler.from_pretrained()"]
        CallPredict["sampler.predict()"]
        SaveLoop["Loop: save each sample"]
        SaveVideo["save_videos_grid()"]
    end
    
    Main --> ParseArgsCall
    ParseArgsCall --> ValidateRoot
    ValidateRoot --> CreateSavePath
    CreateSavePath --> LoadSampler
    LoadSampler --> CallPredict
    CallPredict --> SaveLoop
    SaveLoop --> SaveVideo
```

**Key responsibilities:**
- Parse command-line arguments via `parse_args()` [sample_video.py:13]()
- Validate model base path exists [sample_video.py:15-17]()
- Create output directory from `--save-path` and `--save-path-suffix` [sample_video.py:20-22]()
- Load sampler with `HunyuanVideoSampler.from_pretrained()` [sample_video.py:25]()
- Execute prediction with all generation parameters [sample_video.py:32-45]()
- Save generated videos with timestamps and seed information [sample_video.py:49-55]()

Sources: [sample_video.py:12-59]()

### Shell Script Wrapper

The `run_sample_video.sh` script provides a convenient wrapper that demonstrates typical CLI usage with recommended parameter combinations.

**Example invocation:**

```bash
python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --seed 42 \
    --embedded-cfg-scale 6.0 \
    --flow-shift 7.0 \
    --flow-reverse \
    --use-cpu-offload \
    --save-path ./results
```

This script demonstrates:
- Video resolution: 720×1280 (portrait orientation)
- Frame count: 129 frames (4n+1 for 3D VAE compatibility)
- Denoising steps: 50 iterations
- Flow matching shift: 7.0 for temporal coherence
- CPU offloading: Enabled for memory optimization
- Embedded guidance scale: 6.0 for cfg-distilled model

Sources: [scripts/run_sample_video.sh:1-15]()

## Configuration System Architecture

The configuration system uses `argparse` to organize parameters into logical groups with validation and default values.

```mermaid
flowchart TB
    subgraph "parse_args() Function"
        Parser["ArgumentParser"]
        AddNetwork["add_network_args()"]
        AddModels["add_extra_models_args()"]
        AddDenoise["add_denoise_schedule_args()"]
        AddInference["add_inference_args()"]
        AddParallel["add_parallel_args()"]
        ParseCall["parser.parse_args()"]
        Sanity["sanity_check_args()"]
        Return["Return validated args"]
    end
    
    Parser --> AddNetwork
    AddNetwork --> AddModels
    AddModels --> AddDenoise
    AddDenoise --> AddInference
    AddInference --> AddParallel
    AddParallel --> ParseCall
    ParseCall --> Sanity
    Sanity --> Return
    
    subgraph "Argument Groups"
        Network["Network Args:<br/>--model<br/>--latent-channels<br/>--precision<br/>--rope-theta"]
        Models["Models Args:<br/>--vae, --vae-precision<br/>--text-encoder<br/>--text-encoder-2<br/>--tokenizer"]
        Denoise["Denoise Args:<br/>--flow-shift<br/>--flow-reverse<br/>--flow-solver"]
        Inference["Inference Args:<br/>--video-size<br/>--video-length<br/>--prompt, --seed<br/>--infer-steps<br/>--cfg-scale"]
        Parallel["Parallel Args:<br/>--ulysses-degree<br/>--ring-degree"]
    end
    
    AddNetwork -.-> Network
    AddModels -.-> Models
    AddDenoise -.-> Denoise
    AddInference -.-> Inference
    AddParallel -.-> Parallel
```

Sources: [hyvideo/config.py:7-19](), [hyvideo/config.py:22-381]()

### Network Arguments

These arguments control the core diffusion transformer architecture.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | choice | `HYVideo-T/2-cfgdistill` | Model variant from `HUNYUAN_VIDEO_CONFIG` |
| `--latent-channels` | int | 16 | Number of latent channels; must match VAE |
| `--precision` | choice | `bf16` | Backbone precision: `fp32`, `fp16`, `bf16` |
| `--rope-theta` | int | 256 | Theta parameter for RoPE positional encoding |

Sources: [hyvideo/config.py:22-51]()

### Extra Models Arguments

These arguments configure the VAE decoder and dual text encoders (MLLM + CLIP).

**VAE Configuration:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--vae` | choice | `884-16c-hy` | VAE model name from `VAE_PATH` |
| `--vae-precision` | choice | `fp16` | VAE precision mode |
| `--vae-tiling` | flag | `True` | Enable tiling to reduce memory |

**Primary Text Encoder (MLLM):**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--text-encoder` | choice | `llm` | MLLM encoder name |
| `--text-encoder-precision` | choice | `fp16` | MLLM precision |
| `--text-states-dim` | int | 4096 | Hidden state dimension |
| `--text-len` | int | 256 | Maximum token length |
| `--tokenizer` | choice | `llm` | Tokenizer name |
| `--prompt-template` | choice | `dit-llm-encode` | Image prompt template |
| `--prompt-template-video` | choice | `dit-llm-encode-video` | Video prompt template |
| `--hidden-state-skip-layer` | int | 2 | Layers to skip for hidden states |
| `--apply-final-norm` | flag | False | Apply final normalization |

**Secondary Text Encoder (CLIP):**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--text-encoder-2` | choice | `clipL` | CLIP encoder name |
| `--text-encoder-precision-2` | choice | `fp16` | CLIP precision |
| `--text-states-dim-2` | int | 768 | CLIP hidden dimension |
| `--tokenizer-2` | choice | `clipL` | CLIP tokenizer |
| `--text-len-2` | int | 77 | CLIP max length |

Sources: [hyvideo/config.py:54-172]()

### Denoise Schedule Arguments

These control the flow matching denoising process.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--denoise-type` | str | `flow` | Denoising algorithm type |
| `--flow-shift` | float | 7.0 | Shift factor for flow matching scheduler |
| `--flow-reverse` | flag | False | Sample from t=1→t=0 (reverse direction) |
| `--flow-solver` | str | `euler` | ODE solver for flow matching |
| `--use-linear-quadratic-schedule` | flag | False | Use MovieGen-style schedule |
| `--linear-schedule-end` | int | 25 | End step for linear-quadratic schedule |

Sources: [hyvideo/config.py:175-216]()

### Inference Arguments

These are the primary user-facing generation controls.

**Model Loading:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model-base` | str | `ckpts` | Root directory for all models |
| `--dit-weight` | str | `ckpts/hunyuan-video-t2v-720p/...` | Path to transformer weights |
| `--model-resolution` | choice | `540p` | Model resolution variant: `540p` or `720p` |
| `--load-key` | str | `module` | State dict key: `module` or `ema` |
| `--use-cpu-offload` | flag | False | Enable CPU offloading for memory savings |

**Generation Settings:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--batch-size` | int | 1 | Batch size for inference |
| `--infer-steps` | int | 50 | Number of denoising iterations |
| `--disable-autocast` | flag | False | Disable mixed precision autocast |
| `--num-videos` | int | 1 | Videos to generate per prompt |

**Video Specification:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--video-size` | int+ | `(720, 1280)` | Height and width in pixels |
| `--video-length` | int | 129 | Number of frames (must be 4n+1) |
| `--prompt` | str | None | Text prompt for generation |
| `--seed` | int | None | Random seed for reproducibility |
| `--seed-type` | choice | `auto` | Seed source: `file`, `random`, `fixed`, `auto` |

**Guidance Controls:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--neg-prompt` | str | None | Negative prompt for CFG |
| `--cfg-scale` | float | 1.0 | Classifier-free guidance scale |
| `--embedded-cfg-scale` | float | 6.0 | Embedded guidance for distilled model |

**Output Settings:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--save-path` | str | `./results` | Output directory |
| `--save-path-suffix` | str | `` | Suffix for output directory name |
| `--name-suffix` | str | `` | Suffix for video filenames |

**Optimization Flags:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use-fp8` | flag | False | Enable FP8 quantization |
| `--reproduce` | flag | False | Enable strict reproducibility |

Sources: [hyvideo/config.py:219-361]()

### Parallel Execution Arguments

These configure multi-GPU distributed inference via xDiT.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ulysses-degree` | int | 1 | Ulysses attention parallelism degree |
| `--ring-degree` | int | 1 | Ring attention parallelism degree |

The product `ulysses-degree × ring-degree` must equal the total number of GPUs. For example, on 8 GPUs you can use `4×2`, `2×4`, `8×1`, or `1×8` configurations.

Sources: [hyvideo/config.py:364-381]()

## Validation and Sanity Checks

The `sanity_check_args()` function validates argument consistency after parsing.

```mermaid
flowchart TD
    Input["Parsed arguments"]
    CheckVAE["Check VAE format:<br/>Must match pattern<br/>'\\d{2,3}-\\d{1,2}c-\\w+'"]
    ExtractChannels["Extract VAE channels<br/>from name"]
    CheckLatent{"latent_channels<br/>== None?"}
    SetLatent["Set latent_channels<br/>= vae_channels"]
    ValidateMatch{"vae_channels<br/>== latent_channels?"}
    Error["Raise ValueError"]
    Return["Return validated args"]
    
    Input --> CheckVAE
    CheckVAE --> ExtractChannels
    ExtractChannels --> CheckLatent
    CheckLatent -->|Yes| SetLatent
    CheckLatent -->|No| ValidateMatch
    SetLatent --> Return
    ValidateMatch -->|No| Error
    ValidateMatch -->|Yes| Return
```

**Validation rules:**
1. VAE name must match pattern `NNN-NCc-name` (e.g., `884-16c-hy`)
2. If `--latent-channels` not specified, infer from VAE name
3. If specified, `--latent-channels` must match VAE channels exactly

Example validation:
- VAE `884-16c-hy` → 16 channels extracted
- If `--latent-channels 16` → Valid
- If `--latent-channels 8` → Raises `ValueError`

Sources: [hyvideo/config.py:384-398]()

## Usage Examples

### Basic Generation

Minimal command to generate a single video:

```bash
python3 sample_video.py \
    --prompt "A cat walks on the grass, realistic style." \
    --video-size 720 1280 \
    --video-length 129 \
    --seed 42
```

### High-Quality Generation

Using more denoising steps and flow shift for better quality:

```bash
python3 sample_video.py \
    --prompt "Sunset over mountains with flowing river" \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 80 \
    --flow-shift 9.0 \
    --flow-reverse \
    --seed 12345
```

### Memory-Optimized Generation

Using CPU offload, FP8 quantization, and VAE tiling:

```bash
python3 sample_video.py \
    --prompt "City street at night with neon lights" \
    --video-size 540 960 \
    --video-length 65 \
    --use-cpu-offload \
    --use-fp8 \
    --vae-tiling \
    --seed 999
```

### Multi-GPU Generation

Using xDiT with 4 GPUs in 2×2 configuration:

```bash
torchrun --nproc_per_node=4 sample_video.py \
    --prompt "Ocean waves crashing on beach" \
    --video-size 720 1280 \
    --video-length 129 \
    --ulysses-degree 2 \
    --ring-degree 2
```

Note: Multi-GPU inference requires `sample_video_parallel.py` instead of `sample_video.py`. See [Multi-GPU Inference](#5.2) for details.

Sources: [scripts/run_sample_video.sh:4-14]()

## Output Format

Generated videos are saved with the following naming convention:

```
{save_path}/{timestamp}_seed{seed}_{prompt_prefix}.mp4
```

Components:
- **save_path**: From `--save-path` argument (default: `./results`)
- **timestamp**: Format `YYYY-MM-DD-HH:MM:SS` when generation completes
- **seed**: The random seed used for generation
- **prompt_prefix**: First 100 characters of prompt (slashes removed)

Example filename:
```
./results/2024-12-15-14:30:45_seed42_A cat walks on the grass, realistic style..mp4
```

The video is saved at 24 FPS using the `save_videos_grid()` utility function.

Sources: [sample_video.py:49-55]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio_server.py](gradio_server.py)
- [requirements.txt](requirements.txt)

</details>



The HunyuanVideo Web Interface provides a browser-based graphical user interface for generating videos using the HunyuanVideo model. This document explains how to set up and use the Gradio-based web interface, which allows for interactive video generation without requiring command-line expertise. For information about the command-line interface, see [Command Line Interface](#4.1).

## Overview of the Web Interface

The web interface is built using Gradio, a Python library that allows for the rapid creation of web interfaces for machine learning models. It provides an intuitive interface for setting video generation parameters and viewing the generated results.

```mermaid
flowchart TD
    subgraph "Web Interface Architecture"
        User["User Browser"]
        GradioUI["Gradio Server\n(gradio_server.py)"]
        Sampler["HunyuanVideoSampler"]
        Pipeline["HunyuanVideoPipeline"]
        Storage["Generated Video\nOutput (.mp4)"]
    end
    
    User -->|"HTTP Requests\n(Parameters)"| GradioUI
    GradioUI -->|"initialize_model()"| Sampler
    GradioUI -->|"generate_video()"| Sampler
    Sampler -->|"predict()"| Pipeline
    Pipeline -->|"save_videos_grid()"| Storage
    Storage -->|"Video Display"| User
```

Sources: [gradio_server.py:1-141]()

## Starting the Web Interface

To launch the web interface, you can use the following command:

```bash
python3 gradio_server.py --flow-reverse
```

By default, the server will be accessible at `http://0.0.0.0:8081`. You can customize the host and port using environment variables:

```bash
SERVER_NAME=0.0.0.0 SERVER_PORT=8082 python3 gradio_server.py --flow-reverse
```

Sources: [README.md:333-339](), [gradio_server.py:134-141]()

## User Interface Components

The Gradio interface provides multiple input components that allow users to customize the video generation process:

```mermaid
flowchart LR
    subgraph "Gradio User Interface"
        mainInputs["Main Inputs"]
        advOptions["Advanced Options"]
        outVideo["Output Video"]
    end
    
    subgraph "Main Inputs"
        prompt["Prompt Textbox"]
        resolution["Resolution Dropdown"]
        videoLength["Video Length Dropdown"]
        inferSteps["Inference Steps Slider"]
        genButton["Generate Button"]
    end
    
    subgraph "Advanced Options"
        seed["Seed Number"]
        guidanceScale["Guidance Scale Slider"]
        flowShift["Flow Shift Slider"]
        embeddedGuidance["Embedded Guidance Scale Slider"]
    end
    
    mainInputs --- advOptions
    mainInputs --- outVideo
    genButton -->|"Triggers"| genProcess["Video Generation Process"]
    genProcess --> outVideo
```

Sources: [gradio_server.py:70-130]()

### Main Components

1. **Prompt Text Input**: Text description of the video to be generated
2. **Resolution Selection**: Dropdown with various resolution options and aspect ratios
3. **Video Length**: Selection between 2 seconds (65 frames) and 5 seconds (129 frames)
4. **Number of Inference Steps**: Controls the quality and generation time (default: 50)
5. **Advanced Options Toggle**: Shows or hides advanced configuration options
6. **Generate Button**: Starts the video generation process
7. **Output Video Player**: Displays the generated video

Sources: [gradio_server.py:75-115]()

### Resolution Options

The web interface supports a variety of resolutions and aspect ratios:

| Resolution | Aspect Ratio | Quality Level |
|------------|--------------|---------------|
| 1280x720   | 16:9         | 720p          |
| 720x1280   | 9:16         | 720p          |
| 1104x832   | 4:3          | 720p          |
| 832x1104   | 3:4          | 720p          |
| 960x960    | 1:1          | 720p          |
| 960x544    | 16:9         | 540p          |
| 544x960    | 9:16         | 540p          |
| 832x624    | 4:3          | 540p          |
| 624x832    | 3:4          | 540p          |
| 720x720    | 1:1          | 540p          |

Sources: [gradio_server.py:77-93]()

## Advanced Configuration Options

The web interface exposes several advanced parameters that can be adjusted to fine-tune the video generation:

1. **Seed**: Controls the randomness of generation (default: -1, which means random)
2. **Guidance Scale**: Controls how strictly the model follows the prompt (default: 1.0)
3. **Flow Shift**: Shift factor for flow matching schedulers (default: 7.0)
4. **Embedded Guidance Scale**: Controls the classifier-free guidance scale (default: 6.0)

Sources: [gradio_server.py:104-111]()

## Video Generation Process

When the "Generate" button is clicked, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant Sampler as "HunyuanVideoSampler"
    participant Pipeline as "HunyuanVideoPipeline"
    participant Storage as "File System"
    
    User->>GradioUI: Click "Generate" button
    GradioUI->>Sampler: Call generate_video()
    GradioUI->>Sampler: Parse input parameters
    Sampler->>Pipeline: Call predict() with parameters
    
    Pipeline->>Pipeline: Process text prompt
    Pipeline->>Pipeline: Initialize noise
    
    loop For each inference step
        Pipeline->>Pipeline: Denoising step
    end
    
    Pipeline->>Sampler: Return generated sample
    Sampler->>Storage: Save video as MP4
    Sampler->>GradioUI: Return video path
    GradioUI->>User: Display generated video
```

Sources: [gradio_server.py:23-65](), [gradio_server.py:117-130]()

The `generate_video()` function processes the user inputs and calls the model's `predict()` method with the specified parameters. The generated video is saved to the `gradio_outputs` directory with a timestamp and seed value in the filename.

## Implementation Details

### Model Initialization

The web interface initializes the HunyuanVideoSampler model at startup using the `initialize_model()` function:

```python
def initialize_model(model_path):
    args = parse_args()
    models_root_path = Path(model_path)
    if not models_root_path.exists():
        raise ValueError(f"`models_root` not exists: {models_root_path}")
    
    hunyuan_video_sampler = HunyuanVideoSampler.from_pretrained(models_root_path, args=args)
    return hunyuan_video_sampler
```

Sources: [gradio_server.py:14-21]()

### Video Generation Function

The core functionality is in the `generate_video()` function, which:
1. Processes user inputs from the Gradio interface
2. Calls the model's `predict()` method
3. Saves the generated video
4. Returns the video path to display in the interface

Sources: [gradio_server.py:23-65]()

## System Requirements and Limitations

The web interface has the same GPU memory requirements as the command-line interface:

| Resolution | GPU Memory Required |
|------------|---------------------|
| 720p       | ~60GB               |
| 540p       | ~45GB               |

Note that running the web interface alongside the HunyuanVideo model requires a significant amount of GPU memory. Ensure your system meets the requirements before launching the web interface.

Sources: [README.md:218-232]()

## Best Practices

1. **Prompt Engineering**: Be specific and detailed in your text prompts for better results
2. **Resolution Selection**: Choose resolution based on available GPU memory
3. **Inference Steps**: Higher values generally produce better quality but take longer
4. **Advanced Parameters**: Start with the default values and make incremental adjustments

Sources: [gradio_server.py:75-111]()

---

# Page: Configuration Parameters

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/config.py](hyvideo/config.py)
- [sample_video.py](sample_video.py)

</details>



This page provides a comprehensive reference for all configuration parameters available in HunyuanVideo. These parameters control video generation behavior including video dimensions, inference steps, guidance scales, flow matching parameters, model precision, and parallel execution settings.

For information on how to use these parameters via command line, see [Command Line Interface](#4.1). For web-based parameter configuration, see [Web Interface](#4.2). For advanced parallel execution settings, see [Multi-GPU Inference](#5.2).

---

## Configuration System Architecture

HunyuanVideo uses a structured argument parsing system implemented in `parse_args()` that organizes parameters into five logical categories. Each category is handled by a dedicated function that adds related arguments to an `ArgumentParser` instance.

**Configuration Flow Diagram**

```mermaid
graph TB
    Entry["parse_args()"]
    
    subgraph "Argument Groups"
        Network["add_network_args()<br/>Model architecture<br/>precision, latent channels"]
        Models["add_extra_models_args()<br/>VAE, text encoders<br/>tokenizers"]
        Denoise["add_denoise_schedule_args()<br/>Flow matching<br/>scheduler settings"]
        Inference["add_inference_args()<br/>Video size, steps<br/>prompts, seeds"]
        Parallel["add_parallel_args()<br/>Multi-GPU settings<br/>ulysses, ring degree"]
    end
    
    Validation["sanity_check_args()<br/>VAE channel validation<br/>consistency checks"]
    Output["Validated args namespace"]
    
    Entry --> Network
    Entry --> Models
    Entry --> Denoise
    Entry --> Inference
    Entry --> Parallel
    
    Network --> Validation
    Models --> Validation
    Denoise --> Validation
    Inference --> Validation
    Parallel --> Validation
    
    Validation --> Output
```

Sources: [hyvideo/config.py:7-19]()

---

## Network Architecture Parameters

These parameters define the core model architecture, precision modes, and latent space configuration. They are set via `add_network_args()`.

| Parameter | Type | Default | Choices | Description |
|-----------|------|---------|---------|-------------|
| `--model` | str | `"HYVideo-T/2-cfgdistill"` | Models from `HUNYUAN_VIDEO_CONFIG` | Main transformer model variant to use |
| `--latent-channels` | int | `16` | - | Number of latent channels in DiT. Must match VAE latent channels |
| `--precision` | str | `"bf16"` | `fp32`, `fp16`, `bf16` | Precision mode for backbone model and optimizer |
| `--rope-theta` | int | `256` | - | Theta value used in Rotary Position Embedding (RoPE) |

**Model-Code Mapping**

```mermaid
graph LR
    subgraph "Config Parameters"
        ModelArg["--model<br/>HYVideo-T/2-cfgdistill"]
        PrecArg["--precision<br/>bf16"]
        LatentArg["--latent-channels<br/>16"]
        RopeArg["--rope-theta<br/>256"]
    end
    
    subgraph "Code Entities"
        Config["HUNYUAN_VIDEO_CONFIG<br/>hyvideo/modules/models.py"]
        Transformer["HYVideoDiffusionTransformer<br/>hyvideo/modules/models.py"]
        PatchEmbed["PatchEmbed3D<br/>Processes latent channels"]
        RoPE["apply_rotary_emb()<br/>Uses theta parameter"]
    end
    
    ModelArg --> Config
    Config --> Transformer
    LatentArg --> PatchEmbed
    RopeArg --> RoPE
    PrecArg --> Transformer
```

Sources: [hyvideo/config.py:22-51]()

---

## VAE and Text Encoder Parameters

These parameters configure the VAE, dual text encoders (MLLM and CLIP), and their associated tokenizers. Managed by `add_extra_models_args()`.

### VAE Configuration

| Parameter | Type | Default | Choices | Description |
|-----------|------|---------|---------|-------------|
| `--vae` | str | `"884-16c-hy"` | Models from `VAE_PATH` | VAE model name. Format: `{compression}-{channels}c-{variant}` |
| `--vae-precision` | str | `"fp16"` | `fp32`, `fp16`, `bf16` | Precision mode for VAE |
| `--vae-tiling` | flag | `True` | - | Enable spatial/temporal tiling to reduce memory usage |

### Primary Text Encoder (MLLM)

| Parameter | Type | Default | Choices | Description |
|-----------|------|---------|---------|-------------|
| `--text-encoder` | str | `"llm"` | Models from `TEXT_ENCODER_PATH` | Primary text encoder (MLLM-based) |
| `--text-encoder-precision` | str | `"fp16"` | `fp32`, `fp16`, `bf16` | Precision for text encoder |
| `--text-states-dim` | int | `4096` | - | Dimension of text encoder hidden states |
| `--text-len` | int | `256` | - | Maximum token length for text input |
| `--tokenizer` | str | `"llm"` | Models from `TOKENIZER_PATH` | Tokenizer for primary encoder |
| `--prompt-template` | str | `"dit-llm-encode"` | From `PROMPT_TEMPLATE` | Image prompt template for decoder-only encoder |
| `--prompt-template-video` | str | `"dit-llm-encode-video"` | From `PROMPT_TEMPLATE` | Video prompt template for decoder-only encoder |
| `--hidden-state-skip-layer` | int | `2` | - | Number of layers to skip when extracting hidden states |
| `--apply-final-norm` | flag | `False` | - | Apply final normalization to hidden states |

### Secondary Text Encoder (CLIP)

| Parameter | Type | Default | Choices | Description |
|-----------|------|---------|---------|-------------|
| `--text-encoder-2` | str | `"clipL"` | Models from `TEXT_ENCODER_PATH` | Secondary text encoder (CLIP-based) |
| `--text-encoder-precision-2` | str | `"fp16"` | `fp32`, `fp16`, `bf16` | Precision for secondary encoder |
| `--text-states-dim-2` | int | `768` | - | Dimension of CLIP hidden states |
| `--text-len-2` | int | `77` | - | Maximum token length for CLIP |
| `--tokenizer-2` | str | `"clipL"` | Models from `TOKENIZER_PATH` | Tokenizer for secondary encoder |

**Text Encoding Pipeline**

```mermaid
graph TB
    Prompt["User Prompt"]
    
    subgraph "MLLM Path"
        MLLMTok["--tokenizer<br/>llm tokenizer"]
        MLLMEnc["--text-encoder<br/>LLaVA-based MLLM"]
        MLLMDim["--text-states-dim<br/>4096 dimensions"]
        MLLMLen["--text-len<br/>256 tokens max"]
        MLLMSkip["--hidden-state-skip-layer<br/>Skip 2 layers"]
    end
    
    subgraph "CLIP Path"
        CLIPTok["--tokenizer-2<br/>CLIP tokenizer"]
        CLIPEnc["--text-encoder-2<br/>CLIP-ViT-L/14"]
        CLIPDim["--text-states-dim-2<br/>768 dimensions"]
        CLIPLen["--text-len-2<br/>77 tokens max"]
    end
    
    Transformer["Diffusion Transformer<br/>Receives dual embeddings"]
    
    Prompt --> MLLMTok
    Prompt --> CLIPTok
    
    MLLMTok --> MLLMEnc
    MLLMEnc --> MLLMDim
    MLLMDim --> MLLMLen
    MLLMLen --> MLLMSkip
    MLLMSkip --> Transformer
    
    CLIPTok --> CLIPEnc
    CLIPEnc --> CLIPDim
    CLIPDim --> CLIPLen
    CLIPLen --> Transformer
```

Sources: [hyvideo/config.py:54-172]()

---

## Denoising Schedule Parameters

These parameters control the flow matching scheduler used during the diffusion process. Configured via `add_denoise_schedule_args()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--denoise-type` | str | `"flow"` | Type of denoising process (flow matching) |
| `--flow-shift` | float | `7.0` | Shift factor for flow matching schedulers. Controls noise schedule steepness |
| `--flow-reverse` | flag | `False` | If set, sample from t=1→t=0 (reverse direction) |
| `--flow-solver` | str | `"euler"` | ODE solver for flow matching (e.g., euler, heun) |
| `--use-linear-quadratic-schedule` | flag | `False` | Use linear-quadratic schedule instead of standard flow |
| `--linear-schedule-end` | int | `25` | End step for linear portion of linear-quadratic schedule |

**Flow Matching Configuration**

```mermaid
graph LR
    subgraph "Schedule Parameters"
        Shift["--flow-shift: 7.0<br/>Noise schedule steepness"]
        Reverse["--flow-reverse<br/>Direction t=1→t=0"]
        Solver["--flow-solver: euler<br/>ODE integration method"]
        LQ["--use-linear-quadratic-schedule<br/>Alternative schedule"]
        LQEnd["--linear-schedule-end: 25<br/>Linear phase duration"]
    end
    
    subgraph "Code Implementation"
        Scheduler["FlowMatchDiscreteScheduler<br/>hyvideo/diffusion/schedulers.py"]
        Pipeline["HunyuanVideoPipeline<br/>Uses scheduler for sampling"]
    end
    
    Shift --> Scheduler
    Reverse --> Scheduler
    Solver --> Scheduler
    LQ --> Scheduler
    LQEnd --> Scheduler
    
    Scheduler --> Pipeline
```

Sources: [hyvideo/config.py:175-216](), [README.md:355-356]()

---

## Inference Parameters

These are the primary parameters users interact with to control video generation. They specify video dimensions, prompts, guidance, and output settings. Configured by `add_inference_args()`.

### Model Loading

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-base` | str | `"ckpts"` | Root directory containing all model checkpoints |
| `--dit-weight` | str | `"ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states.pt"` | Path to transformer weights. Can be file or directory |
| `--model-resolution` | str | `"540p"` | `540p`, `720p` | Resolution variant of the model |
| `--load-key` | str | `"module"` | Key for loading model states (`module` or `ema`) |
| `--use-cpu-offload` | flag | `False` | Offload inactive layers to CPU to save GPU memory |

### Video Generation Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--batch-size` | int | `1` | Number of videos to generate in parallel |
| `--infer-steps` | int | `50` | Number of denoising steps (more steps = higher quality but slower) |
| `--video-size` | int list | `[720, 1280]` | Video dimensions `[height, width]` in pixels |
| `--video-length` | int | `129` | Number of frames. Must be 4n+1 for 3D VAE |
| `--disable-autocast` | flag | `False` | Disable automatic mixed precision |

### Prompt and Guidance

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--prompt` | str | `None` | Text prompt describing desired video content |
| `--neg-prompt` | str | `None` | Negative prompt (features to avoid) |
| `--cfg-scale` | float | `1.0` | Classifier-free guidance scale |
| `--embedded-cfg-scale` | float | `6.0` | Embedded CFG scale for distilled models |

### Randomness Control

| Parameter | Type | Default | Choices | Description |
|-----------|------|---------|---------|-------------|
| `--seed-type` | str | `"auto"` | `file`, `random`, `fixed`, `auto` | How to determine random seed |
| `--seed` | int | `None` | - | Fixed seed value for reproducibility |
| `--reproduce` | flag | `False` | - | Enable full reproducibility (deterministic algorithms) |

### Output Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--save-path` | str | `"./results"` | Directory to save generated videos |
| `--save-path-suffix` | str | `""` | Suffix appended to save directory name |
| `--name-suffix` | str | `""` | Suffix appended to individual video filenames |
| `--num-videos` | int | `1` | Number of videos to generate per prompt |

### Optimization Flags

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use-fp8` | flag | `False` | Enable FP8 quantization (saves ~10GB memory) |

**Video Generation Parameter Flow**

```mermaid
graph TB
    subgraph "User Input Parameters"
        Prompt["--prompt<br/>Text description"]
        Size["--video-size<br/>[720, 1280]"]
        Length["--video-length<br/>129 frames"]
        Steps["--infer-steps<br/>50 steps"]
        Seed["--seed<br/>Random seed"]
    end
    
    subgraph "Guidance Parameters"
        CFG["--cfg-scale<br/>1.0"]
        EmbCFG["--embedded-cfg-scale<br/>6.0"]
        NegPrompt["--neg-prompt<br/>Negative guidance"]
    end
    
    subgraph "Code Execution"
        Args["parse_args()<br/>hyvideo/config.py"]
        Sampler["HunyuanVideoSampler<br/>hyvideo/inference.py"]
        Predict["predict() method<br/>Orchestrates generation"]
        Pipeline["HunyuanVideoPipeline<br/>Core generation loop"]
    end
    
    subgraph "Output"
        SavePath["--save-path<br/>./results/"]
        Video["Generated .mp4 file"]
    end
    
    Prompt --> Args
    Size --> Args
    Length --> Args
    Steps --> Args
    Seed --> Args
    CFG --> Args
    EmbCFG --> Args
    NegPrompt --> Args
    
    Args --> Sampler
    Sampler --> Predict
    Predict --> Pipeline
    
    Pipeline --> SavePath
    SavePath --> Video
```

Sources: [hyvideo/config.py:219-361](), [sample_video.py:32-45]()

---

## Parallel Execution Parameters

These parameters enable multi-GPU inference through xDiT's Unified Sequence Parallelism. Configured via `add_parallel_args()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--ulysses-degree` | int | `1` | Ulysses attention degree (sequence dimension split) |
| `--ring-degree` | int | `1` | Ring attention degree (attention computation split) |

**Parallel Execution Modes**

| ulysses-degree | ring-degree | Total GPUs | Parallelism Strategy |
|----------------|-------------|------------|---------------------|
| 1 | 1 | 1 | Single GPU (no parallelism) |
| 8 | 1 | 8 | Pure Ulysses (sequence split) |
| 1 | 8 | 8 | Pure Ring (attention split) |
| 4 | 2 | 8 | Hybrid (4-way seq, 2-way attn) |
| 2 | 4 | 8 | Hybrid (2-way seq, 4-way attn) |

**Constraint**: `ulysses-degree × ring-degree` must equal the number of GPUs (`nproc_per_node` in torchrun).

```mermaid
graph TB
    subgraph "Parallel Configuration"
        Ulysses["--ulysses-degree<br/>Sequence split factor"]
        Ring["--ring-degree<br/>Attention split factor"]
        Constraint["Constraint:<br/>ulysses × ring = num_gpus"]
    end
    
    subgraph "xDiT Implementation"
        xDiT["xDiT Framework<br/>Unified Sequence Parallelism"]
        ParallelTrans["parallelize_transformer()<br/>Injects distributed attention"]
        xFuser["xFuserLongContextAttention<br/>Distributed attention blocks"]
    end
    
    subgraph "GPU Cluster"
        GPU["GPU 0 ... GPU N-1<br/>Work distribution"]
    end
    
    Ulysses --> Constraint
    Ring --> Constraint
    Constraint --> xDiT
    
    xDiT --> ParallelTrans
    ParallelTrans --> xFuser
    xFuser --> GPU
```

Sources: [hyvideo/config.py:364-381](), [README.md:387-415]()

---

## Parameter Validation

The `sanity_check_args()` function performs consistency checks on the parsed arguments before model loading. This prevents configuration errors that would cause runtime failures.

**Validation Rules**

```mermaid
graph TB
    Args["Parsed Arguments"]
    
    subgraph "VAE Channel Validation"
        VAEPattern["VAE Name Pattern Check<br/>Format: NNN-NCc-variant"]
        Extract["Extract channel count<br/>from VAE name"]
        LatentCheck["latent_channels must<br/>match VAE channels"]
        AutoSet["If latent_channels is None<br/>set from VAE"]
    end
    
    Error["ValueError raised<br/>if validation fails"]
    Valid["Validated args returned"]
    
    Args --> VAEPattern
    VAEPattern -->|Invalid| Error
    VAEPattern -->|Valid| Extract
    Extract --> AutoSet
    AutoSet --> LatentCheck
    LatentCheck -->|Mismatch| Error
    LatentCheck -->|Match| Valid
```

**Validation Logic**

1. **VAE Pattern Validation**: The `--vae` parameter must match the regex `\d{2,3}-\d{1,2}c-\w+` (e.g., `884-16c-hy`)
2. **Channel Extraction**: Extract the number before the 'c' as the VAE channel count
3. **Latent Channel Matching**: If `--latent-channels` is `None`, set it from VAE. Otherwise, verify it matches the VAE channels

**Example**:
- `--vae 884-16c-hy` extracts `16` channels
- `--latent-channels 16` must match, or be `None` (auto-set to 16)
- Mismatch (e.g., `--latent-channels 8`) raises `ValueError`

Sources: [hyvideo/config.py:384-398]()

---

## Supported Video Resolutions

HunyuanVideo supports specific resolution and aspect ratio combinations. These are validated resolutions for the 720p and 540p models.

| Aspect Ratio | 540p Resolution | 720p Resolution |
|--------------|-----------------|-----------------|
| 9:16 (Vertical) | 544×960×129f | 720×1280×129f |
| 16:9 (Horizontal) | 960×544×129f | 1280×720×129f |
| 4:3 | 624×832×129f | 1104×832×129f |
| 3:4 | 832×624×129f | 832×1104×129f |
| 1:1 (Square) | 720×720×129f | 960×960×129f |

**Frame Count Constraint**: The `--video-length` must be `4n + 1` where n is an integer, due to the 3D VAE's temporal compression ratio of 4×. Valid values: 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49, 53, 57, 61, 65, 69, 73, 77, 81, 85, 89, 93, 97, 101, 105, 109, 113, 117, 121, 125, **129** (default), 133, etc.

Sources: [README.md:314-319]()

---

## Common Configuration Patterns

### Standard 720p Generation

```bash
python sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --embedded-cfg-scale 6.0 \
    --seed 42 \
    --save-path ./results
```

### Memory-Constrained Generation (540p with CPU Offload)

```bash
python sample_video.py \
    --video-size 544 960 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --use-cpu-offload \
    --save-path ./results
```

### FP8 Quantized Inference

```bash
python sample_video.py \
    --dit-weight ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8.pt \
    --video-size 1280 720 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --use-fp8 \
    --use-cpu-offload \
    --save-path ./results
```

### Multi-GPU Parallel Generation (8 GPUs)

```bash
torchrun --nproc_per_node=8 sample_video.py \
    --video-size 1280 720 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --ulysses-degree 4 \
    --ring-degree 2 \
    --save-path ./results
```

Sources: [README.md:323-334](), [README.md:370-385](), [README.md:452-472]()

---

## Parameter Interaction Matrix

Some parameters interact with or depend on others. Understanding these relationships is crucial for correct configuration.

| Parameter | Depends On / Affects | Relationship |
|-----------|---------------------|--------------|
| `--latent-channels` | `--vae` | Must match VAE channel count (extracted from VAE name) |
| `--video-length` | `--vae` | Must be 4n+1 for 3D VAE (4× temporal compression) |
| `--ulysses-degree` | `--ring-degree`, GPU count | Product must equal number of GPUs |
| `--use-fp8` | `--dit-weight` | Requires FP8-quantized checkpoint with `_fp8.pt` suffix |
| `--embedded-cfg-scale` | `--model` | Only applicable for cfg-distilled models (e.g., `HYVideo-T/2-cfgdistill`) |
| `--flow-reverse` | `--flow-shift`, `--flow-solver` | Affects sampling direction and schedule interpretation |
| `--use-cpu-offload` | GPU memory | Reduces GPU memory at cost of speed |
| `--vae-tiling` | `--video-size`, `--video-length` | Enables larger videos at cost of tile artifacts |
| `--seed` | `--seed-type` | Only used when seed-type is `fixed` or `auto` |
| `--reproduce` | `--seed` | Requires fixed seed for deterministic output |

---

## Parameter Priority and Defaults

When parameters are not explicitly specified, the system uses default values defined in the argument parser. The precedence order is:

1. **Command-line arguments** (highest priority)
2. **Default values** from `add_*_args()` functions
3. **Auto-derived values** (e.g., `--latent-channels` from `--vae`)

**Special Cases**:
- `--seed`: If `None`, a random seed is generated at runtime
- `--latent-channels`: If `None`, automatically set from VAE name during validation
- `--vae-tiling`: Defaults to `True` even though defined as store_true action

Sources: [hyvideo/config.py:1-399]()

---

## Environment Variables

In addition to command-line parameters, certain environment variables affect execution:

| Environment Variable | Purpose | Usage Context |
|---------------------|---------|---------------|
| `LOCAL_RANK` | GPU rank in distributed training/inference | Set by `torchrun` for multi-GPU execution |
| `SERVER_NAME` | Hostname for Gradio server | Optional for web interface |
| `SERVER_PORT` | Port for Gradio server | Optional for web interface (default: 8081) |
| `LD_LIBRARY_PATH` | Library search path | May need to include CUDA/CUBLAS libraries |

Sources: [sample_video.py:49](), [README.md:340-341]()

---

## Complete Parameter Reference

**Parameter-to-Code Entity Mapping**

```mermaid
graph TB
    subgraph "Configuration Categories"
        Network["Network Args<br/>Model architecture"]
        Models["Extra Models Args<br/>VAE, text encoders"]
        Denoise["Denoise Schedule Args<br/>Flow matching"]
        Inference["Inference Args<br/>Generation settings"]
        Parallel["Parallel Args<br/>Multi-GPU"]
    end
    
    subgraph "Code Modules"
        ParseArgs["parse_args()<br/>config.py:7-19"]
        NetworkFunc["add_network_args()<br/>config.py:22-51"]
        ModelsFunc["add_extra_models_args()<br/>config.py:54-172"]
        DenoiseFunc["add_denoise_schedule_args()<br/>config.py:175-216"]
        InferFunc["add_inference_args()<br/>config.py:219-361"]
        ParallelFunc["add_parallel_args()<br/>config.py:364-381"]
        Validate["sanity_check_args()<br/>config.py:384-398"]
    end
    
    subgraph "Usage"
        CLI["sample_video.py"]
        Gradio["gradio_server.py"]
        Sampler["HunyuanVideoSampler<br/>inference.py"]
    end
    
    Network --> NetworkFunc
    Models --> ModelsFunc
    Denoise --> DenoiseFunc
    Inference --> InferFunc
    Parallel --> ParallelFunc
    
    NetworkFunc --> ParseArgs
    ModelsFunc --> ParseArgs
    DenoiseFunc --> ParseArgs
    InferFunc --> ParseArgs
    ParallelFunc --> ParseArgs
    
    ParseArgs --> Validate
    Validate --> CLI
    Validate --> Gradio
    CLI --> Sampler
    Gradio --> Sampler
```

This comprehensive parameter system provides fine-grained control over every aspect of video generation, from model architecture to output formatting, while maintaining validation and consistency checks throughout the configuration pipeline.

Sources: [hyvideo/config.py:1-399](), [sample_video.py:1-59]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/inference.py](hyvideo/inference.py)
- [hyvideo/modules/fp8_optimization.py](hyvideo/modules/fp8_optimization.py)
- [scripts/run_sample_video_fp8.sh](scripts/run_sample_video_fp8.sh)

</details>



This page documents the advanced optimization features available in HunyuanVideo that help manage its substantial memory and computational requirements. These techniques are essential for practical deployment, especially when generating high-resolution videos or when operating with limited GPU resources.

For basic usage instructions, please refer to the [Basic Usage](#4) page.

## FP8 Quantization

FP8 quantization reduces model memory requirements by converting 32-bit floating-point weights to 8-bit floating-point representation (specifically E4M3 format with 4 exponent bits, 3 mantissa bits, and 1 sign bit).

### Implementation Architecture

**FP8 Quantization Pipeline**

```mermaid
graph TD
    subgraph "Weight Preparation"
        FP32["FP32 Model Weights"] --> MaxCalc["get_fp_maxval(bits=8, mantissa_bit=3)"]
        MaxCalc --> MaxVal["maxval calculation"]
        FP32 --> Scale["torch.max(abs(weight)) / maxval"]
        Scale --> QuantFunc["quantize_to_fp8()"]
        FP32 --> QuantFunc
        QuantFunc --> FP8Weight["torch.float8_e4m3fn weights"]
        QuantFunc --> ScaleMap["Scale factors"]
    end
    
    subgraph "Model Conversion: convert_fp8_linear()"
        Model["HYVideoDiffusionTransformer"] --> FindLayers["Iterate nn.Linear layers"]
        FindLayers --> FilterLayers["Filter: double_blocks + single_blocks"]
        FilterLayers --> ConvertWeight["weight.to(torch.float8_e4m3fn)"]
        ScaleMap --> AttachScale["setattr(layer, 'fp8_scale', scale)"]
        ConvertWeight --> AttachScale
        AttachScale --> OverrideForward["Override layer.forward()"]
        OverrideForward --> CustomForward["fp8_linear_forward()"]
    end
    
    subgraph "Inference: fp8_linear_forward()"
        Input["input tensor"] --> Dequant["fp8_activation_dequant()"]
        FP8Weight --> Dequant
        AttachScale --> Dequant
        Dequant --> FP32Compute["F.linear(input, dequant_weight)"]
        FP32Compute --> Output["output tensor"]
    end
```

The implementation in [hyvideo/modules/fp8_optimization.py:1-103]() follows this quantization approach:

1. **Weight Quantization**: The `quantize_to_fp8` function converts FP32 weights to E4M3 format (4 exponent bits, 3 mantissa bits, 1 sign bit), calculating per-tensor scale factors based on maximum absolute values.

2. **Scale Factor Storage**: The `convert_fp8_linear` function loads scale factors from `{model_name}_fp8_map.pt` and attaches them to each layer as the `fp8_scale` attribute.

3. **Forward Pass Override**: Linear layers in `double_blocks` and `single_blocks` have their `forward()` method replaced with `fp8_linear_forward`, which dequantizes weights to the original dtype before computation, maintaining numerical accuracy while saving memory.

Key function in [hyvideo/inference.py:200-201]():
```python
if args.use_fp8:
    convert_fp8_linear(model, args.dit_weight, original_dtype=PRECISION_TO_TYPE[args.precision])
```

### Benefits and Usage

Using FP8 quantization reduces memory requirements by approximately 10GB compared to full precision, making it possible to generate higher-resolution videos on memory-constrained GPUs.

To use FP8 quantization:

1. Download the FP8 weights and scale map:
   - Model weights: `hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8.pt`
   - Scale map: `hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8_map.pt`

2. Use the `--use-fp8` flag and specify the weights path:

```bash
python3 sample_video.py \
    --dit-weight /path/to/mp_rank_00_model_states_fp8.pt \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass." \
    --flow-reverse \
    --use-cpu-offload \
    --use-fp8 \
    --save-path ./results
```

Sources: [hyvideo/modules/fp8_optimization.py:1-103](), [scripts/run_sample_video_fp8.sh:1-18](), [README.md:445-469]()

## Multi-GPU Inference with xDiT

HunyuanVideo leverages xDiT (a Scalable Inference Engine for Diffusion Transformers) to distribute inference workloads across multiple GPUs, significantly reducing generation time and per-GPU memory requirements.

### Implementation Architecture

**Parallel Transformer Integration via parallelize_transformer()**

```mermaid
graph TD
    subgraph "Initialization: Inference.from_pretrained()"
        ArgsCheck["args.ulysses_degree > 1 or args.ring_degree > 1"] --> InitDist["dist.init_process_group('nccl')"]
        InitDist --> XDiTInit["init_distributed_environment()"]
        XDiTInit --> ModelPar["initialize_model_parallel(sequence_parallel_degree, ring_degree, ulysses_degree)"]
        ModelPar --> LoadModel["Load HYVideoDiffusionTransformer"]
    end
    
    subgraph "Transformer Parallelization: parallelize_transformer()"
        Pipeline["HunyuanVideoPipeline"] --> GetTrans["pipeline.transformer"]
        GetTrans --> OrigForward["Save original_forward()"]
        OrigForward --> NewForward["Define new_forward()"]
        
        NewForward --> SplitInput["torch.chunk(x, get_sequence_parallel_world_size())"]
        NewForward --> SplitFreqs["Split freqs_cos, freqs_sin by rank"]
        NewForward --> InjectAttn["Inject xFuserLongContextAttention"]
        
        SplitInput --> RankData["Data for get_sequence_parallel_rank()"]
        SplitFreqs --> RankData
        InjectAttn --> BlockLoop["for block in double_blocks + single_blocks"]
        BlockLoop --> SetAttn["block.hybrid_seq_parallel_attn = xFuserLongContextAttention()"]
        
        SetAttn --> CallOrig["Call original_forward()"]
        CallOrig --> Gather["get_sp_group().all_gather(sample)"]
        Gather --> Return["Return gathered output"]
    end
    
    subgraph "Sequence Splitting Strategy"
        SplitDim["Determine split_dim"] --> CheckH["x.shape[-2] // 2 % world_size == 0"]
        CheckH -->|Yes| SplitH["split_dim = -2 (height)"]
        CheckH -->|No| CheckW["x.shape[-1] // 2 % world_size == 0"]
        CheckW -->|Yes| SplitW["split_dim = -1 (width)"]
        CheckW -->|No| Error["ValueError"]
    end
    
    subgraph "xDiT Parameters"
        UlyssesDeg["--ulysses-degree N"] --> SeqPar["Sequence dimension split"]
        RingDeg["--ring-degree M"] --> AttPar["Attention compute split"]
        SeqPar --> WorldSize["world_size = N × M"]
        AttPar --> WorldSize
    end
```

The multi-GPU implementation in [hyvideo/inference.py:40-105]() centers on the `parallelize_transformer` function:

1. **Distributed Initialization** [hyvideo/inference.py:156-176](): When `ulysses_degree > 1` or `ring_degree > 1`, the code initializes NCCL distributed backend and calls xDiT's `initialize_model_parallel` to set up the sequence parallel groups.

2. **Transformer Wrapping** [hyvideo/inference.py:40-105](): The `parallelize_transformer` function wraps the transformer's forward pass:
   - Splits input tensors `x`, `freqs_cos`, and `freqs_sin` across GPUs based on height or width
   - Injects `xFuserLongContextAttention` into each transformer block
   - Gathers outputs from all GPUs after computation

3. **Parameter Constraints**: The product `ulysses_degree × ring_degree` must equal the total number of GPUs, and the spatial dimensions must be evenly divisible by the world size.

Key call site in [hyvideo/inference.py:408-409]():
```python
if self.parallel_args['ulysses_degree'] > 1 or self.parallel_args['ring_degree'] > 1:
    parallelize_transformer(self.pipeline)
```

### Supported Configurations

HunyuanVideo's multi-GPU inference supports specific combinations of resolution, parallelism degrees, and GPU counts. Common configurations include:

| Resolution | Video Length | Parallelism Config (ulysses×ring) | Total GPUs |
|------------|--------------|-----------------------------------|------------|
| 720p/1280p | 129 frames   | 8×1, 4×2, 2×4, 1×8                | 8          |
| 720p/1280p | 129 frames   | 4×1, 2×2, 1×4                     | 4          |
| 720p/1280p | 129 frames   | 2×1, 1×2                          | 2          |
| 544p/960p  | 129 frames   | 6×1, 3×2, 2×3, 1×6                | 6          |
| 544p/960p  | 129 frames   | 4×1, 2×2, 1×4                     | 4          |

### Performance Benefits

Multi-GPU inference provides substantial speedups:

| GPU Count | Latency (sec) | Speedup |
|-----------|---------------|---------|
| 1         | 1904.08       | 1.00×   |
| 2         | 934.09        | 2.04×   |
| 4         | 514.08        | 3.70×   |
| 8         | 337.58        | 5.64×   |

*Measured for 1280×720 resolution, 129 frames, 50 steps*

### Usage

To use multi-GPU inference:

1. Use `torchrun` to launch the distributed process:

```bash
torchrun --nproc_per_node=8 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass." \
    --flow-reverse \
    --seed 42 \
    --ulysses-degree 8 \
    --ring-degree 1 \
    --save-path ./results
```

When selecting parallelism parameters, ensure that `ulysses_degree × ring_degree = number of GPUs`.

Sources: [scripts/run_sample_video_multigpu.sh:1-47](), [README.md:360-439]()

## Memory Optimization Techniques

HunyuanVideo implements several techniques to manage its substantial memory requirements (60GB for 720p, 45GB for 540p resolution).

```mermaid
graph TD
    subgraph "Memory Optimization Strategy"
        Challenge["Memory Requirements:\n720p: ~60GB\n540p: ~45GB"]
        
        Challenge --> FP8["FP8 Quantization\n(--use-fp8)"]
        Challenge --> CPUOffload["CPU Offloading\n(--use-cpu-offload)"]
        Challenge --> MultiGPU["Multi-GPU Inference\n(torchrun with --ulysses-degree, --ring-degree)"]
        Challenge --> VAETiling["VAE Tiling\n(automatic)"]
        
        FP8 --> MemReduction["~10GB Memory Reduction"]
        CPUOffload --> ReducedGPU["Reduced Peak GPU Memory"]
        MultiGPU --> DistMem["Distributed Memory Usage\n(~60GB / N GPUs)"]
        VAETiling --> EffVAE["Efficient VAE Processing"]
        
        MemReduction --> HiRes["Higher Resolution Support"]
        ReducedGPU --> HiRes
        DistMem --> HiRes
        EffVAE --> HiRes
    end
```

### CPU Offloading

**Implementation via Sequential CPU Offload**

```mermaid
graph LR
    subgraph "Model Loading"
        LoadVAE["VAE: device='cpu' if use_cpu_offload"] 
        LoadTextEnc["Text Encoders: device='cpu' if use_cpu_offload"]
        LoadTrans["Transformer: device='cuda'"]
    end
    
    subgraph "Pipeline Setup"
        CheckOffload["if use_cpu_offload"] --> EnableSeq["pipeline.enable_sequential_cpu_offload()"]
        CheckOffload -->|False| ToDevice["pipeline.to(device)"]
    end
    
    subgraph "Inference Execution"
        Forward["Forward pass"] --> MoveGPU["Move active module to GPU"]
        MoveGPU --> Compute["Compute"]
        Compute --> MoveCPU["Move inactive modules to CPU"]
        MoveCPU --> NextLayer["Next layer"]
    end
```

CPU offloading is enabled via `--use-cpu-offload` and implemented in [hyvideo/inference.py:443-446]():

```python
if self.use_cpu_offload:
    pipeline.enable_sequential_cpu_offload()
else:
    pipeline = pipeline.to(device)
```

During model initialization [hyvideo/inference.py:208-213, 252-253, 263](), the VAE and text encoders are loaded on CPU when offloading is enabled:
- VAE: `device=device if not args.use_cpu_offload else "cpu"`
- Text encoders: `device=device if not args.use_cpu_offload else "cpu"`

The `enable_sequential_cpu_offload()` method dynamically moves model components between CPU and GPU memory during inference, keeping only the actively computing module on GPU.

### VAE Tiling

**Spatial and Temporal Tiling Configuration**

```mermaid
graph TD
    subgraph "Tiling Parameters"
        EnableTiling["--vae-tiling flag"] --> TilingEnabled["enable_tiling=True"]
        TilingEnabled --> SpatialParams["Spatial tiling parameters"]
        TilingEnabled --> TemporalParams["Temporal tiling parameters"]
        
        SpatialParams --> TileSizeMin["tile_sample_min_size"]
        SpatialParams --> BlendH["blend_h (horizontal blend)"]
        SpatialParams --> BlendV["blend_v (vertical blend)"]
        
        TemporalParams --> TileTempSize["tile_sample_min_tsize"]
        TemporalParams --> BlendT["blend_t (temporal blend)"]
        
        TileSizeMin --> Overlap["tile_overlap_factor"]
        BlendH --> Overlap
        BlendV --> Overlap
        BlendT --> Overlap
    end
    
    subgraph "Decode Process"
        Latent["Latent representation"] --> CheckTiling["if enable_tiling"]
        CheckTiling -->|True| TiledDecode["Process in overlapping tiles"]
        CheckTiling -->|False| StandardDecode["Standard decode"]
        
        TiledDecode --> BlendTiles["Blend overlapping regions"]
        BlendTiles --> Reconstructed["Full-resolution video"]
    end
```

VAE tiling is controlled by the `--vae-tiling` flag and passed to the pipeline in [hyvideo/inference.py:665]():

```python
enable_tiling=self.args.vae_tiling
```

The tiling mechanism processes latent representations in smaller spatial and temporal chunks with overlapping boundaries. Overlapping regions are blended to eliminate visible seams, enabling VAE decoding of high-resolution videos without exceeding memory limits.

Configuration in VAE implementation:
- `tile_sample_min_size`: Minimum spatial tile size
- `tile_sample_min_tsize`: Minimum temporal tile size  
- `tile_overlap_factor`: Controls overlap between adjacent tiles
- `blend_h`, `blend_v`, `blend_t`: Blending weights for smooth reconstruction

### Combining Optimizations

For maximum efficiency, these techniques can be combined:

```bash
# Example combining all memory optimization techniques
torchrun --nproc_per_node=4 sample_video.py \
    --dit-weight /path/to/mp_rank_00_model_states_fp8.pt \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass." \
    --flow-reverse \
    --use-cpu-offload \
    --use-fp8 \
    --ulysses-degree 4 \
    --ring-degree 1 \
    --save-path ./results
```

This combination enables generation of high-resolution videos even on systems with limited individual GPU memory.

### Memory Requirement Summary

| Resolution | Default Memory | With FP8 | With FP8 + 8 GPUs |
|------------|---------------|----------|-------------------|
| 720p       | ~60GB         | ~50GB    | ~6-7GB per GPU    |
| 540p       | ~45GB         | ~35GB    | ~4-5GB per GPU    |

Sources: [README.md:219-232](), [README.md:354-356]()

---

# Page: FP8 Quantization

# FP8 Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/modules/fp8_optimization.py](hyvideo/modules/fp8_optimization.py)
- [scripts/run_sample_video_fp8.sh](scripts/run_sample_video_fp8.sh)

</details>



This document describes the FP8 (8-bit floating point) quantization system in HunyuanVideo, which reduces GPU memory consumption by approximately 10GB when generating high-resolution videos. FP8 quantization stores model weights in 8-bit format while maintaining inference quality through a quantize-dequantize pattern.

For information about other memory optimization techniques, see [Memory Optimization Techniques](#5.3). For multi-GPU parallelism strategies, see [Multi-GPU Inference](#5.2).

---

## Overview

FP8 quantization addresses the high memory requirements of HunyuanVideo's transformer model, which consumes approximately 60GB of VRAM for 720p×1280p×129-frame generation. By storing weights in 8-bit floating point format (`torch.float8_e4m3fn`) instead of 16-bit or 32-bit formats, the system achieves substantial memory savings while preserving generation quality.

**Key characteristics:**
- **Memory-only optimization**: Weights are stored in FP8, but computation happens in full precision after dequantization
- **Format**: Uses E4M3 encoding (4-bit exponent, 3-bit mantissa, 1 sign bit)
- **Scope**: Applied to Linear layers within transformer blocks (`double_blocks` and `single_blocks`)
- **Artifacts**: Requires both FP8 weight file and corresponding scale mapping file

**Sources:** [README.md:446-473](), [hyvideo/modules/fp8_optimization.py:1-103]()

---

## FP8 Format Specification

The implementation uses the **E4M3** floating point format, which allocates bits as follows:

| Component | Bits | Range/Purpose |
|-----------|------|---------------|
| Sign | 1 | Positive/negative values |
| Exponent | 4 | Dynamic range (bias = 7) |
| Mantissa | 3 | Precision |
| **Total** | **8** | **Complete representation** |

The E4M3 format provides a maximum representable value calculated by the `get_fp_maxval()` function:

```
maxval = mantissa × 2^(2^E - 1 - bias)
where mantissa ≈ 1.875 (for 3-bit mantissa)
      bias = 2^(E-1) - 1 = 7
```

This encoding balances dynamic range and precision for neural network weights, which typically cluster around zero with occasional larger values.

**Sources:** [hyvideo/modules/fp8_optimization.py:7-18](), [hyvideo/modules/fp8_optimization.py:20-42]()

---

## Architecture and Component Interaction

The FP8 quantization system integrates into HunyuanVideo's inference pipeline through weight conversion and runtime dequantization.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Model Loading"
        WeightFile["FP8 Weight File<br/>*_fp8.pt"]
        MapFile["Scale Mapping File<br/>*_fp8_map.pt"]
        LoadWeights["Load FP8 Weights<br/>torch.load()"]
        LoadMap["Load Scale Mapping<br/>torch.load()"]
    end
    
    subgraph "Weight Conversion"
        ConvertFunc["convert_fp8_linear()<br/>fp8_optimization.py:82"]
        IterateLayers["Iterate nn.Linear layers<br/>in double_blocks, single_blocks"]
        ReplaceWeight["Replace weight parameter<br/>to torch.float8_e4m3fn"]
        AttachScale["Attach fp8_scale attribute<br/>from mapping file"]
        ReplaceForward["Replace forward() method<br/>with fp8_linear_forward()"]
    end
    
    subgraph "Runtime Inference"
        Forward["Layer forward() call"]
        CheckDtype["Check weight.dtype<br/>== torch.float8_e4m3fn"]
        Dequant["fp8_activation_dequant()<br/>fp8_optimization.py:50"]
        LinearOp["F.linear()<br/>Full precision compute"]
        Output["Layer output"]
    end
    
    WeightFile --> LoadWeights
    MapFile --> LoadMap
    LoadWeights --> ConvertFunc
    LoadMap --> ConvertFunc
    
    ConvertFunc --> IterateLayers
    IterateLayers --> ReplaceWeight
    IterateLayers --> AttachScale
    IterateLayers --> ReplaceForward
    
    ReplaceForward --> Forward
    Forward --> CheckDtype
    CheckDtype --> Dequant
    Dequant --> LinearOp
    LinearOp --> Output
```

**Sources:** [hyvideo/modules/fp8_optimization.py:82-103](), [hyvideo/modules/fp8_optimization.py:55-81]()

---

## Quantization and Dequantization Process

### Quantize-Dequantize Pattern

The FP8 system employs a **quantize-dequantize (QDQ)** pattern where weights are stored in FP8 format but immediately dequantized to full precision before computation. This approach provides memory savings without requiring specialized FP8 compute kernels.

```mermaid
flowchart LR
    subgraph "Storage (FP8)"
        W_FP8["Weight Tensor<br/>dtype: float8_e4m3fn<br/>~8 bits per param"]
        Scale["Scale Factor<br/>dtype: original_dtype<br/>per-layer scalar"]
    end
    
    subgraph "Dequantization"
        Dequant["fp8_activation_dequant()<br/>line 50-53"]
        Cast["Cast to original_dtype<br/>weight.to(dtype)"]
        Multiply["Multiply by scale<br/>weight * scale"]
    end
    
    subgraph "Computation (Full Precision)"
        FullPrecWeight["Dequantized Weight<br/>dtype: float16/float32"]
        Linear["F.linear(input, weight, bias)<br/>Standard PyTorch op"]
        Result["Output Tensor<br/>Full precision"]
    end
    
    W_FP8 --> Dequant
    Scale --> Dequant
    Dequant --> Cast
    Cast --> Multiply
    Multiply --> FullPrecWeight
    FullPrecWeight --> Linear
    Linear --> Result
```

**Sources:** [hyvideo/modules/fp8_optimization.py:50-53](), [hyvideo/modules/fp8_optimization.py:69-76]()

### Quantization Algorithm

The `quantize_to_fp8()` function implements the quantization algorithm:

1. **Range Clamping**: Clamp input values to `[minval, maxval]` based on E4M3 representable range
2. **Scale Calculation**: Compute log-scale factors based on exponent bits
3. **Rounding**: Round values to nearest representable FP8 number
4. **Return**: Produce quantized-dequantized output and scale factors

**Implementation detail** ([hyvideo/modules/fp8_optimization.py:20-42]()):
- Bias calculation: `bias = 2^(E-1) - 1 = 7` for 4-bit exponent
- Mantissa precision: Computed iteratively for 3-bit representation
- Clamping ensures no overflow beyond FP8 representable range
- Scale factors stored separately for precise dequantization

---

## Layer Conversion Process

The `convert_fp8_linear()` function modifies the transformer model to use FP8 weights:

### Conversion Flow Diagram

```mermaid
flowchart TD
    Start["convert_fp8_linear()<br/>Called during model init"]
    
    LoadMap["Load fp8_map from<br/>{weight_path}_map.pt<br/>line 86-90"]
    
    Iterate["Iterate module.named_modules()"]
    
    CheckLayer{"Is nn.Linear<br/>in double_blocks or<br/>single_blocks?"}
    
    ConvertWeight["Convert weight parameter<br/>to torch.float8_e4m3fn<br/>line 97"]
    
    AttachScale["Attach fp8_scale attribute<br/>from fp8_map[key]<br/>line 98"]
    
    SaveOriginal["Save original forward()<br/>as original_forward<br/>line 99"]
    
    ReplaceForward["Replace forward()<br/>with lambda calling<br/>fp8_linear_forward()<br/>line 100"]
    
    Next["Continue to next layer"]
    
    End["Return modified module"]
    
    Start --> LoadMap
    LoadMap --> Iterate
    Iterate --> CheckLayer
    CheckLayer -->|Yes| ConvertWeight
    CheckLayer -->|No| Next
    ConvertWeight --> AttachScale
    AttachScale --> SaveOriginal
    SaveOriginal --> ReplaceForward
    ReplaceForward --> Next
    Next --> Iterate
    Iterate --> End
```

**Sources:** [hyvideo/modules/fp8_optimization.py:82-103]()

### Target Layers

The conversion specifically targets Linear layers within:
- **double_blocks**: The 20 MMDoubleStreamBlock layers that process image and text separately
- **single_blocks**: The 40 MMSingleStreamBlock layers that process concatenated tokens

Other layers (embeddings, normalization, final projection) remain in full precision to preserve numerical stability at model boundaries.

**Sources:** [hyvideo/modules/fp8_optimization.py:94-95]()

---

## Usage and Configuration

### Command Line Interface

Enable FP8 quantization using the `--use-fp8` flag and specify the FP8 weight path:

```bash
cd HunyuanVideo

DIT_CKPT_PATH={PATH_TO_FP8_WEIGHTS}/mp_rank_00_model_states_fp8.pt

python3 sample_video.py \
    --dit-weight ${DIT_CKPT_PATH} \
    --video-size 1280 720 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --use-fp8 \
    --use-cpu-offload \
    --save-path ./results
```

**Required files:**
1. FP8 weight file: `mp_rank_00_model_states_fp8.pt`
2. Scale mapping file: `mp_rank_00_model_states_fp8_map.pt` (automatically loaded from same directory)

**Sources:** [README.md:446-473](), [scripts/run_sample_video_fp8.sh:1-18]()

### File Requirements

| File Type | Naming Convention | Purpose | Size Reduction |
|-----------|------------------|---------|----------------|
| FP8 Weights | `*_fp8.pt` | Quantized model parameters in float8_e4m3fn format | ~50% vs. FP16 |
| Scale Mapping | `*_fp8_map.pt` | Per-layer dequantization scale factors | Negligible |

The scale mapping file is essential for correct dequantization. The system automatically constructs the mapping file path by replacing `.pt` with `_map.pt` in the weight path ([hyvideo/modules/fp8_optimization.py:86]()).

**Sources:** [hyvideo/modules/fp8_optimization.py:86-90]()

### Configuration Parameters

| Parameter | Default | Description | Required for FP8 |
|-----------|---------|-------------|------------------|
| `--use-fp8` | False | Enable FP8 quantization | Yes |
| `--dit-weight` | Default path | Explicit path to FP8 weight file | Yes |
| `--use-cpu-offload` | False | Move inactive layers to CPU (recommended with FP8) | No (but recommended) |

**Sources:** [README.md:446-473]()

---

## Memory Savings and Performance

### Memory Consumption Comparison

| Configuration | Resolution | GPU Memory | Savings |
|---------------|-----------|------------|---------|
| **Full Precision** | 720×1280×129f | ~60GB | Baseline |
| **FP8 Quantized** | 720×1280×129f | ~50GB | ~10GB (17%) |
| **Full Precision** | 544×960×129f | ~45GB | Baseline |
| **FP8 Quantized** | 544×960×129f | ~35GB | ~10GB (22%) |

The memory savings are consistent across resolutions because the transformer model size (13B parameters) dominates memory usage, and FP8 quantization reduces this component by approximately 50%.

**Sources:** [README.md:48](), [README.md:223-229]()

### Quality Impact

FP8 quantization maintains generation quality because:
1. **Computation in full precision**: Dequantization happens before matrix multiplication
2. **Preservation of dynamic range**: E4M3 format adequately represents weight distributions
3. **Per-layer scaling**: Scale factors enable precise reconstruction of original values

The quantize-dequantize pattern ensures no loss in inference accuracy compared to full precision weights, at the cost of additional dequantization overhead (typically negligible compared to matrix multiplication).

**Sources:** [hyvideo/modules/fp8_optimization.py:69-76]()

### Performance Considerations

**Advantages:**
- Reduced VRAM usage enables generation on GPUs with less memory
- Compatible with other optimizations (CPU offload, VAE tiling)
- No special hardware requirements (standard PyTorch operations)

**Limitations:**
- Slightly slower than native FP16 due to dequantization overhead
- Requires separate FP8 weight files (doubles download size)
- Not compatible with dynamic quantization (weights pre-quantized)

Combining FP8 with `--use-cpu-offload` and VAE tiling can enable 720p video generation on GPUs with as little as 24GB VRAM.

**Sources:** [README.md:446-473]()

---

## Implementation Code Mapping

### Key Functions and Their Roles

| Function | Location | Purpose |
|----------|----------|---------|
| `get_fp_maxval()` | [hyvideo/modules/fp8_optimization.py:7-18]() | Calculate maximum representable value in E4M3 format |
| `quantize_to_fp8()` | [hyvideo/modules/fp8_optimization.py:20-42]() | Quantize tensor to FP8 with scale factors |
| `fp8_tensor_quant()` | [hyvideo/modules/fp8_optimization.py:43-48]() | Apply quantization with per-layer scaling |
| `fp8_activation_dequant()` | [hyvideo/modules/fp8_optimization.py:50-53]() | Dequantize FP8 weights to original precision |
| `fp8_linear_forward()` | [hyvideo/modules/fp8_optimization.py:55-81]() | Modified forward pass for FP8 Linear layers |
| `convert_fp8_linear()` | [hyvideo/modules/fp8_optimization.py:82-103]() | Convert model Linear layers to FP8 format |

**Sources:** [hyvideo/modules/fp8_optimization.py:1-103]()

### Integration Points

```mermaid
graph LR
    subgraph "Model Initialization"
        LoadModel["Load Transformer Model<br/>HYVideoDiffusionTransformer"]
        CheckFlag{"--use-fp8<br/>flag set?"}
        ConvertFP8["convert_fp8_linear()<br/>Modify all Linear layers"]
    end
    
    subgraph "Inference Loop"
        ForwardPass["Transformer Forward<br/>Each denoising step"]
        LinearLayer["Linear.forward()<br/>In double/single blocks"]
        FP8Forward["fp8_linear_forward()<br/>Custom forward pass"]
        Compute["F.linear()<br/>Full precision compute"]
    end
    
    LoadModel --> CheckFlag
    CheckFlag -->|Yes| ConvertFP8
    CheckFlag -->|No| ForwardPass
    ConvertFP8 --> ForwardPass
    ForwardPass --> LinearLayer
    LinearLayer --> FP8Forward
    FP8Forward --> Compute
```

The FP8 system is transparent to the main inference pipeline. Once `convert_fp8_linear()` modifies the model, all subsequent forward passes automatically use FP8 weights through the replaced forward methods.

**Sources:** [hyvideo/modules/fp8_optimization.py:82-103](), [hyvideo/modules/fp8_optimization.py:55-81]()

---

## Summary

FP8 quantization in HunyuanVideo provides a practical memory optimization that:
- Reduces GPU memory consumption by approximately 10GB
- Maintains inference quality through quantize-dequantize pattern
- Applies specifically to transformer Linear layers
- Requires pre-quantized weight files and scale mappings
- Operates transparently during inference after model initialization

This optimization is particularly valuable when combined with CPU offloading and VAE tiling to enable high-resolution video generation on consumer-grade GPUs.

**Sources:** [README.md:446-473](), [hyvideo/modules/fp8_optimization.py:1-103]()

---

# Page: Multi-GPU Inference

# Multi-GPU Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/inference.py](hyvideo/inference.py)
- [tests/test_attention.py](tests/test_attention.py)

</details>



## Purpose and Scope

This document describes the multi-GPU parallel inference capabilities in HunyuanVideo, which enable distributed video generation across multiple GPUs to reduce inference latency. The system leverages the xDiT framework to implement Unified Sequence Parallelism through Ulysses and Ring attention mechanisms.

For memory optimization techniques that complement multi-GPU inference, see [Memory Optimization Techniques](#5.3). For FP8 quantization that can be combined with parallel inference, see [FP8 Quantization](#5.1).

---

## Overview

HunyuanVideo's high-resolution video generation (e.g., 720×1280 with 129 frames) requires substantial computational resources. A single inference run can take over 30 minutes on a single GPU. Multi-GPU parallel inference addresses this by:

- **Distributing the computation** across multiple GPUs to reduce wall-clock time
- **Splitting sequence dimensions** to parallelize attention operations
- **Maintaining accuracy** by synchronizing results across GPUs
- **Achieving near-linear speedup** with proper configuration (5.64× on 8 GPUs)

The multi-GPU implementation is executed using `torchrun` and requires the xfuser package version 0.4.0 or higher.

**Sources:** [README.md:363-367](), [hyvideo/inference.py:156-181]()

---

## xDiT Framework Integration

### What is xDiT

xDiT (x Diffusion Inference Toolkit) is a scalable inference engine designed specifically for Diffusion Transformers (DiTs) on multi-GPU clusters. HunyuanVideo integrates xDiT's Unified Sequence Parallelism (USP) APIs to enable efficient parallel inference.

```mermaid
graph TB
    subgraph "HunyuanVideo Execution"
        Torchrun["torchrun<br/>--nproc_per_node=N"]
        SampleScript["sample_video.py<br/>Entry point"]
    end
    
    subgraph "xDiT Framework"
        InitDist["init_distributed_environment"]
        InitModel["initialize_model_parallel"]
        ParallelOps["Parallel Operations"]
    end
    
    subgraph "Parallelism Strategy"
        Ulysses["Ulysses Attention<br/>Sequence dimension split"]
        Ring["Ring Attention<br/>Attention compute split"]
        Hybrid["Hybrid Configuration<br/>ulysses_degree × ring_degree"]
    end
    
    subgraph "Distributed Components"
        SPWorld["get_sequence_parallel_world_size"]
        SPRank["get_sequence_parallel_rank"]
        SPGroup["get_sp_group"]
    end
    
    subgraph "GPU Cluster"
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GPUN["GPU N-1"]
    end
    
    Torchrun --> SampleScript
    SampleScript --> InitDist
    InitDist --> InitModel
    InitModel --> Ulysses
    InitModel --> Ring
    Ulysses --> Hybrid
    Ring --> Hybrid
    
    Hybrid --> ParallelOps
    ParallelOps --> SPWorld
    ParallelOps --> SPRank
    ParallelOps --> SPGroup
    
    SPWorld --> GPU0
    SPWorld --> GPU1
    SPWorld --> GPUN
```

**Unified Sequence Parallelism (USP)**

The core concept of xDiT's USP is to partition the sequence dimension of transformer inputs across multiple GPUs while maintaining correctness through synchronized attention computation. HunyuanVideo implements this by:

1. Splitting video token sequences along spatial dimensions (height or width)
2. Distributing rotary position embeddings accordingly
3. Using `xFuserLongContextAttention` for synchronized attention across GPUs
4. Gathering results after computation

**Sources:** [README.md:363-367](), [hyvideo/inference.py:22-37]()

---

## Parallelism Strategies

### Ulysses Attention

Ulysses attention splits the sequence dimension across GPUs. Each GPU processes a subset of the spatial tokens (either along height or width dimension) and performs local attention computations.

**Configuration:** `--ulysses-degree N`

For example, with `--ulysses-degree 8` on 8 GPUs:
- The video spatial dimension is divided into 8 equal parts
- Each GPU processes 1/8 of the spatial tokens
- All-to-all communication synchronizes the attention results

### Ring Attention

Ring attention splits the attention computation itself across GPUs. Rather than splitting input tokens, it partitions the key-value pairs in the attention mechanism.

**Configuration:** `--ring-degree N`

For example, with `--ring-degree 4` on 4 GPUs:
- Each GPU maintains 1/4 of the key-value pairs
- Query tokens are rotated through GPUs in a ring pattern
- Point-to-point communication between adjacent GPUs

### Hybrid Configuration

HunyuanVideo supports hybrid parallelism combining both strategies. The total number of GPUs equals `ulysses_degree × ring_degree`.

| Configuration | Total GPUs | Use Case |
|---------------|------------|----------|
| 8×1 | 8 | Maximum sequence parallelism |
| 4×2 | 8 | Balanced parallelism |
| 2×4 | 8 | More attention parallelism |
| 1×8 | 8 | Maximum attention parallelism |

The optimal configuration depends on video resolution and sequence length. Generally, higher resolution benefits more from ulysses parallelism.

**Sources:** [README.md:387-416](), [hyvideo/inference.py:156-176]()

---

## Implementation Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Args["Command Arguments<br/>--ulysses-degree<br/>--ring-degree"]
    end
    
    subgraph "Distributed Initialization"
        DistCheck["Check ulysses/ring > 1"]
        InitNCCL["dist.init_process_group('nccl')"]
        ValidateWorld["Validate world_size =<br/>ulysses × ring"]
        InitXDiT["init_distributed_environment"]
        InitMP["initialize_model_parallel"]
    end
    
    subgraph "Model Loading"
        LoadModel["Load HYVideoDiffusionTransformer"]
        CreatePipeline["Create HunyuanVideoPipeline"]
    end
    
    subgraph "Parallelization"
        Parallelize["parallelize_transformer(pipeline)"]
        WrapForward["Wrap transformer.forward()"]
        InjectAttn["Inject xFuserLongContextAttention"]
    end
    
    subgraph "Inference Execution"
        SplitInput["Split input tensors<br/>by sequence dimension"]
        SplitFreqs["Split rotary embeddings<br/>freqs_cos, freqs_sin"]
        DistAttn["Distributed Attention<br/>per block"]
        GatherOutput["all_gather results"]
    end
    
    Args --> DistCheck
    DistCheck -->|"Yes"| InitNCCL
    InitNCCL --> ValidateWorld
    ValidateWorld --> InitXDiT
    InitXDiT --> InitMP
    InitMP --> LoadModel
    LoadModel --> CreatePipeline
    CreatePipeline --> Parallelize
    Parallelize --> WrapForward
    WrapForward --> InjectAttn
    InjectAttn --> SplitInput
    SplitInput --> SplitFreqs
    SplitFreqs --> DistAttn
    DistAttn --> GatherOutput
```

**Sources:** [hyvideo/inference.py:156-181](), [hyvideo/inference.py:40-105](), [hyvideo/inference.py:407-409]()

---

## Distributed Environment Setup

The distributed environment is initialized in the `Inference.from_pretrained` class method when either `ulysses_degree` or `ring_degree` is greater than 1.

### Initialization Sequence

1. **Check parallel arguments:** [hyvideo/inference.py:157-162]()
   ```python
   if args.ulysses_degree > 1 or args.ring_degree > 1:
       assert xfuser is not None
       assert args.use_cpu_offload is False
       dist.init_process_group("nccl")
   ```

2. **Validate world size:** [hyvideo/inference.py:166-167]()
   ```python
   assert dist.get_world_size() == args.ring_degree * args.ulysses_degree
   ```

3. **Initialize xDiT environment:** [hyvideo/inference.py:169-175]()
   ```python
   init_distributed_environment(rank=dist.get_rank(), world_size=dist.get_world_size())
   initialize_model_parallel(
       sequence_parallel_degree=dist.get_world_size(),
       ring_degree=args.ring_degree,
       ulysses_degree=args.ulysses_degree,
   )
   ```

4. **Set device:** [hyvideo/inference.py:176]()
   ```python
   device = torch.device(f"cuda:{os.environ['LOCAL_RANK']}")
   ```

### Key Constraints

| Constraint | Description |
|------------|-------------|
| CPU offload disabled | `use_cpu_offload` must be `False` in distributed mode |
| World size validation | Total GPUs must equal `ulysses_degree × ring_degree` |
| NCCL backend | PyTorch distributed uses NCCL for GPU communication |
| xfuser package | Required for parallel inference functionality |

**Sources:** [hyvideo/inference.py:156-181]()

---

## Transformer Parallelization

The `parallelize_transformer` function is the core implementation that enables distributed inference by wrapping the transformer's forward method.

### Function Overview

The function injects parallel processing capabilities into the `HunyuanVideoPipeline.transformer` without modifying the original model structure.

```mermaid
graph LR
    subgraph "Original Forward"
        OrigInput["Input Tensor x<br/>[B, C, T, H, W]"]
        OrigFreqs["Rotary Embeddings<br/>freqs_cos, freqs_sin"]
        OrigTrans["Transformer Forward"]
        OrigOutput["Output Tensor"]
    end
    
    subgraph "Parallelized Forward"
        DetectSplit["Determine split_dim<br/>height or width"]
        ChunkInput["torch.chunk(x, N, split_dim)"]
        ChunkFreqs["chunk freqs_cos/sin"]
        InjectAttn["Inject xFuserLongContextAttention<br/>to all blocks"]
        ParallelForward["Execute original_forward<br/>on local chunk"]
        AllGather["sp_group.all_gather<br/>(output, split_dim)"]
    end
    
    OrigInput -.-> DetectSplit
    OrigFreqs -.-> ChunkFreqs
    OrigTrans -.-> ParallelForward
    
    DetectSplit --> ChunkInput
    ChunkInput --> InjectAttn
    ChunkFreqs --> InjectAttn
    InjectAttn --> ParallelForward
    ParallelForward --> AllGather
    AllGather --> OrigOutput
```

### Tensor Splitting Logic

The function determines the split dimension based on divisibility [hyvideo/inference.py:57-64]():

```python
if x.shape[-2] // 2 % get_sequence_parallel_world_size() == 0:
    split_dim = -2  # Split by height
elif x.shape[-1] // 2 % get_sequence_parallel_world_size() == 0:
    split_dim = -1  # Split by width
else:
    raise ValueError("Cannot split video sequence evenly")
```

The division by 2 accounts for the patch size of 2×2 in spatial dimensions.

### Input Splitting

1. **Video tensor splitting:** [hyvideo/inference.py:67-69]()
   ```python
   temporal_size, h, w = x.shape[2], x.shape[3] // 2, x.shape[4] // 2
   x = torch.chunk(x, get_sequence_parallel_world_size(), dim=split_dim)[get_sequence_parallel_rank()]
   ```

2. **Rotary embedding splitting:** [hyvideo/inference.py:71-78]()
   ```python
   freqs_cos = freqs_cos.reshape(temporal_size, h, w, dim_thw)
   freqs_cos = torch.chunk(freqs_cos, get_sequence_parallel_world_size(), dim=split_dim - 1)[get_sequence_parallel_rank()]
   freqs_cos = freqs_cos.reshape(-1, dim_thw)
   # Similar for freqs_sin
   ```

### Attention Injection

The function injects `xFuserLongContextAttention` into all transformer blocks [hyvideo/inference.py:80-83]():

```python
from xfuser.core.long_ctx_attention import xFuserLongContextAttention
for block in transformer.double_blocks + transformer.single_blocks:
    block.hybrid_seq_parallel_attn = xFuserLongContextAttention()
```

This replaces the standard attention mechanism with a distributed version that synchronizes across GPUs.

### Result Gathering

After forward computation, results are gathered from all GPUs [hyvideo/inference.py:97-101]():

```python
sample = output["x"]
sample = get_sp_group().all_gather(sample, dim=split_dim)
output["x"] = sample
```

**Sources:** [hyvideo/inference.py:40-105](), [hyvideo/inference.py:407-409]()

---

## Usage

### Command Line Execution

Multi-GPU inference is executed using PyTorch's `torchrun` command:

```bash
cd HunyuanVideo

torchrun --nproc_per_node=8 sample_video.py \
    --video-size 1280 720 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --seed 42 \
    --ulysses-degree 8 \
    --ring-degree 1 \
    --save-path ./results
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `--nproc_per_node` | int | Number of GPUs to use (must equal ulysses × ring) |
| `--ulysses-degree` | int | Degree of Ulysses sequence parallelism |
| `--ring-degree` | int | Degree of Ring attention parallelism |
| `--video-size` | int int | Height and width of output video |
| `--video-length` | int | Number of frames (must be 4k+1 format) |
| `--infer-steps` | int | Number of denoising steps |
| `--flow-reverse` | flag | Enable reverse flow matching |
| `--seed` | int | Random seed for reproducibility |

### Important Constraints

1. **CPU offload incompatibility:** Cannot use `--use-cpu-offload` with multi-GPU mode
2. **World size matching:** `--nproc_per_node` must equal `ulysses_degree × ring_degree`
3. **Sequence divisibility:** Video dimensions must be evenly divisible by the parallel degree

**Sources:** [README.md:370-385]()

---

## Supported Configurations

The following table lists valid parallel configurations for different video resolutions. Each configuration is specified as `ulysses_degree × ring_degree`.

### 720p Resolution (1280×720 or 720×1280)

| Video Length | Supported Configurations | Total GPUs |
|--------------|--------------------------|------------|
| 129 frames | 8×1, 4×2, 2×4, 1×8 | 8 |
| 129 frames | 1×5 | 5 |
| 129 frames | 4×1, 2×2, 1×4 | 4 |
| 129 frames | 3×1, 1×3 | 3 |
| 129 frames | 2×1, 1×2 | 2 |

### Other Resolutions (129 frames)

| Resolution | Supported Configurations | Total GPUs |
|------------|--------------------------|------------|
| 1104×832 or 832×1104 | 4×1, 2×2, 1×4 | 4 |
| 1104×832 or 832×1104 | 3×1, 1×3 | 3 |
| 1104×832 or 832×1104 | 2×1, 1×2 | 2 |
| 960×960 | 6×1, 3×2, 2×3, 1×6 | 6 |
| 960×960 | 4×1, 2×2, 1×4 | 4 |
| 960×960 | 3×1, 1×3 | 3 |
| 960×960 | 1×2, 2×1 | 2 |
| 960×544 or 544×960 | 6×1, 3×2, 2×3, 1×6 | 6 |
| 960×544 or 544×960 | 4×1, 2×2, 1×4 | 4 |
| 960×544 or 544×960 | 3×1, 1×3 | 3 |
| 960×544 or 544×960 | 1×2, 2×1 | 2 |
| 832×624 or 624×832 | 4×1, 2×2, 1×4 | 4 |
| 832×624 or 624×832 | 3×1, 1×3 | 3 |
| 832×624 or 624×832 | 2×1, 1×2 | 2 |
| 720×720 | 1×5 | 5 |
| 720×720 | 3×1, 1×3 | 3 |

### Configuration Selection Guidelines

- **Higher resolutions:** Prefer higher `ulysses_degree` (e.g., 8×1, 4×2)
- **Lower resolutions:** Balanced or ring-heavy configurations work well (e.g., 2×2, 1×4)
- **Odd GPU counts:** Limited to specific configurations (3 GPUs, 5 GPUs)
- **Memory constraints:** Higher parallelism reduces per-GPU memory requirements

**Sources:** [README.md:389-416]()

---

## Performance Metrics

### Latency Benchmarks

The following measurements are for 1280×720 resolution, 129 frames, 50 denoising steps on 8× GPUs:

| Number of GPUs | Latency (seconds) | Speedup | Efficiency |
|----------------|-------------------|---------|------------|
| 1 | 1904.08 | 1.00× | 100% |
| 2 | 934.09 | 2.04× | 102% |
| 4 | 514.08 | 3.70× | 93% |
| 8 | 337.58 | 5.64× | 71% |

```mermaid
graph LR
    subgraph "Speedup Analysis"
        GPU1["1 GPU<br/>1904s<br/>1.00×"]
        GPU2["2 GPUs<br/>934s<br/>2.04×"]
        GPU4["4 GPUs<br/>514s<br/>3.70×"]
        GPU8["8 GPUs<br/>338s<br/>5.64×"]
    end
    
    GPU1 -->|"2.04× faster"| GPU2
    GPU2 -->|"1.82× faster"| GPU4
    GPU4 -->|"1.52× faster"| GPU8
```

### Performance Characteristics

1. **Near-linear scaling at low GPU counts:** 2-GPU configuration achieves 102% efficiency
2. **Sub-linear scaling at high GPU counts:** Communication overhead becomes significant
3. **Optimal sweet spot:** 4 GPUs provide good balance (3.70× speedup, 93% efficiency)
4. **Diminishing returns:** Beyond 4 GPUs, efficiency drops but absolute latency continues to improve

### Communication Overhead

The decrease in efficiency at higher GPU counts is due to:

- **All-to-all communication** in Ulysses attention synchronization
- **Ring communication** for key-value pair distribution
- **Gradient synchronization** overhead
- **Network bandwidth limitations** in multi-node setups

Despite reduced efficiency, 8-GPU inference reduces wall-clock time from ~32 minutes to ~5.6 minutes, making it practical for production workloads.

**Sources:** [README.md:419-443]()

---

## Integration with Other Optimizations

Multi-GPU inference can be combined with other optimization techniques:

### Compatible Optimizations

| Technique | Compatible | Notes |
|-----------|------------|-------|
| FP8 Quantization | ✅ Yes | Use `--use-fp8` with parallel flags |
| VAE Tiling | ✅ Yes | Use `--vae-tiling` to reduce memory per GPU |
| Flow Reverse | ✅ Yes | Use `--flow-reverse` as normal |
| Custom Precision | ✅ Yes | Use `--precision bf16` or `fp16` |

### Incompatible Optimizations

| Technique | Compatible | Reason |
|-----------|------------|--------|
| CPU Offload | ❌ No | Conflicts with distributed tensor placement |

### Example Combined Usage

```bash
torchrun --nproc_per_node=4 sample_video.py \
    --video-size 1280 720 \
    --video-length 129 \
    --ulysses-degree 4 \
    --ring-degree 1 \
    --use-fp8 \
    --vae-tiling \
    --flow-reverse \
    --infer-steps 50 \
    --prompt "Your prompt here"
```

This combines:
- 4-GPU parallelism for faster inference
- FP8 quantization for ~10GB memory savings per GPU
- VAE tiling for further memory reduction during decoding

**Sources:** [README.md:446-473](), [hyvideo/inference.py:161-162]()

---

# Page: Memory Optimization Techniques

# Memory Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/config.py](hyvideo/config.py)
- [hyvideo/vae/autoencoder_kl_causal_3d.py](hyvideo/vae/autoencoder_kl_causal_3d.py)

</details>



This page describes the memory optimization techniques available in HunyuanVideo that can help reduce GPU memory requirements during video generation. HunyuanVideo requires significant GPU memory for high-resolution video generation, but several techniques can be used to reduce these requirements. For specific information about FP8 quantization, see [FP8 Quantization](#5.1), and for multi-GPU inference, see [Multi-GPU Inference](#5.2).

## Overview of Memory Requirements

HunyuanVideo's default configuration demands substantial GPU memory, especially for high-resolution videos:

| Resolution | Video Dimensions | Frames | GPU Memory Required |
|------------|------------------|--------|---------------------|
| 720p       | 720×1280        | 129    | ~60GB               |
| 540p       | 544×960         | 129    | ~45GB               |

Sources: [README.md:220-226]()

The following techniques can be used individually or in combination to reduce these requirements:

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        CPU["CPU Offloading"] 
        VAE["VAE Tiling"]
        FP8["FP8 Quantization<br>(See page 5.1)"]
        MGP["Multi-GPU Inference<br>(See page 5.2)"]
    end
    
    Input["High Memory Video Generation"] --> NeedOptimize{"Need Memory<br>Optimization?"}
    NeedOptimize -->|"Yes"| SelectTechnique["Select Technique(s)"]
    NeedOptimize -->|"No"| StandardGen["Standard Generation"]
    
    SelectTechnique --> CPU
    SelectTechnique --> VAE
    SelectTechnique --> FP8
    SelectTechnique --> MGP
    
    CPU --> Combined["Combined Optimizations"]
    VAE --> Combined
    FP8 --> Combined
    MGP --> Combined
    
    Combined --> LowMemGen["Reduced Memory Generation"]
    StandardGen --> Output["Generated Video"]
    LowMemGen --> Output
```

Sources: [README.md:219-231]()

## CPU Offloading

CPU offloading is a technique that moves portions of the model to system RAM when they're not actively needed for computation, reducing GPU memory requirements.

### How CPU Offloading Works

```mermaid
sequenceDiagram
    participant GPU as "GPU Memory"
    participant CPU as "System RAM"
    
    Note over GPU: Model initially loaded to GPU
    
    rect rgb(240, 240, 240)
        Note right of GPU: During forward pass:
        GPU->>CPU: Move inactive model parts to CPU
        Note over GPU: Process active part of the model
        CPU->>GPU: Load next part when needed
    end
    
    Note over GPU, CPU: Repeat for each denoising step
```

Sources: [README.md:329-330](), [sample_video.py]()

### Using CPU Offloading

CPU offloading can be enabled with the `--use-cpu-offload` flag in the command line interface:

```bash
python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --prompt "Your prompt here" \
    --use-cpu-offload \
    --save-path ./results
```

Sources: [README.md:323-331](), [scripts/run_sample_video.sh:13]()

### Benefits and Limitations

| Benefits | Limitations |
|----------|-------------|
| Reduces peak GPU memory usage | Increases inference time |
| Makes high-resolution generation possible on GPUs with less memory | Requires sufficient system RAM |
| Can be combined with other optimization techniques | Some performance impact |

Sources: [README.md:354-356]()

## VAE Tiling

VAE tiling is a technique that processes videos in smaller chunks ("tiles") to reduce memory usage during the encoding and decoding phases.

### Tiling Techniques in HunyuanVideo

HunyuanVideo implements two forms of tiling:

1. **Spatial Tiling**: Divides each frame into smaller spatial regions
2. **Temporal Tiling**: Divides the video along the time dimension into shorter sequences

```mermaid
graph TD
    subgraph "VAE Tiling Methods"
        direction LR
        
        subgraph "Spatial Tiling"
            direction TB
            FullFrame["Full Frame"] --> Tile1["Tile 1"] & Tile2["Tile 2"] & Tile3["..."] & Tile4["Tile N"]
            Tile1 & Tile2 & Tile3 & Tile4 --> ProcessedFrame["Processed Frame"]
        end
        
        subgraph "Temporal Tiling"
            direction TB
            FullVideo["Full Video"] --> Segment1["Segment 1"] & Segment2["Segment 2"] & Segment3["..."] & Segment4["Segment N"]
            Segment1 & Segment2 & Segment3 & Segment4 --> ProcessedVideo["Processed Video"]
        end
    end
```

Sources: [hyvideo/vae/autoencoder_kl_causal_3d.py:138-165]()

### How VAE Tiling Works

The tiling process works as follows:

```mermaid
flowchart TD
    Input["Input Video/Latents"] --> TileStep["Split into overlapping tiles"]
    TileStep --> ProcessStep["Process each tile independently"]
    ProcessStep --> BlendStep["Blend tile boundaries"]
    BlendStep --> MergeStep["Merge tiles"]
    MergeStep --> Output["Output Video/Latents"]
    
    subgraph "Blending Process"
        direction LR
        Tile1["Tile 1"] --> Overlap["Overlapping Region"]
        Tile2["Tile 2"] --> Overlap
        Overlap --> BlendedRegion["Blended Region<br>w = (1-α)·w₁ + α·w₂"]
    end
```

The VAE implements specialized blending functions to ensure smooth transitions between tiles:
- `blend_h`: Horizontal blending between adjacent tiles
- `blend_v`: Vertical blending between adjacent tiles 
- `blend_t`: Temporal blending between adjacent video segments

Sources: [hyvideo/vae/autoencoder_kl_causal_3d.py:343-359]()

### Spatial Tiling Implementation

Spatial tiling divides each frame into overlapping tiles and processes them independently:

1. Split frames into overlapping spatial tiles
2. Process each tile through the VAE encoder/decoder
3. Blend the overlapping regions to avoid visible seams
4. Merge the processed tiles back into complete frames

```mermaid
graph TD
    subgraph "Spatial Tiling Process"
        InputVideo["Input Video"] --> SplitTiles["Split into spatial tiles<br>with overlap"]
        SplitTiles --> ProcessTiles["Process each tile<br>independently"]
        ProcessTiles --> BlendTiles["Blend overlapping regions"]
        BlendTiles --> MergeTiles["Merge tiles into full frames"]
        MergeTiles --> OutputVideo["Output Video"]
    end
    
    subgraph "Key Parameters"
        TileSize["tile_sample_min_size:<br>Minimum tile size"]
        OverlapFactor["tile_overlap_factor:<br>Overlap between tiles (0.25)"]
        BlendExtent["blend_extent:<br>Region for smooth blending"]
    end
```

Sources: [hyvideo/vae/autoencoder_kl_causal_3d.py:361-463]()

### Temporal Tiling Implementation

Temporal tiling works similarly to spatial tiling but operates along the time dimension:

1. Split the video into overlapping temporal segments
2. Process each segment through the VAE encoder/decoder
3. Blend the overlapping frames to ensure temporal continuity
4. Concatenate the processed segments back into a complete video

```mermaid
graph TD
    subgraph "Temporal Tiling Process"
        InputVideo["Input Video"] --> SplitSegments["Split into temporal segments<br>with overlap"]
        SplitSegments --> ProcessSegments["Process each segment<br>independently"]
        ProcessSegments --> BlendFrames["Blend overlapping frames"]
        BlendFrames --> ConcatSegments["Concatenate segments"]
        ConcatSegments --> OutputVideo["Output Video"]
    end
    
    subgraph "Key Parameters"
        TileTSize["tile_sample_min_tsize:<br>Minimum temporal tile size"]
        OverlapFactor["tile_overlap_factor:<br>Overlap between segments (0.25)"]
        BlendExtent["blend_extent:<br>Frames for temporal blending"]
    end
```

Sources: [hyvideo/vae/autoencoder_kl_causal_3d.py:465-531]()

### Enabling VAE Tiling

VAE tiling is implemented in the `AutoencoderKLCausal3D` class and can be enabled programmatically:

```python
# Enable both spatial and temporal tiling
vae.enable_tiling()

# Enable only spatial tiling
vae.enable_spatial_tiling()

# Enable only temporal tiling
vae.enable_temporal_tiling()

# Disable all tiling
vae.disable_tiling()
```

Sources: [hyvideo/vae/autoencoder_kl_causal_3d.py:138-165]()

## Combined Optimization Strategies

For optimal memory efficiency, these techniques can be combined. Here are recommended strategies for different scenarios:

```mermaid
flowchart TD
    Start["Start"] --> MemCheck{"How much GPU memory?"}
    
    MemCheck -->|"80GB+"| HighMem["Use standard settings<br>No optimization needed"]
    MemCheck -->|"60-80GB"| MedMem["Enable CPU offloading"]
    MemCheck -->|"45-60GB"| LowMem["CPU offloading +<br>Lower resolution (540p)"]
    MemCheck -->|"30-45GB"| VeryLowMem["CPU offloading +<br>Lower resolution +<br>FP8 quantization"]
    MemCheck -->|"< 30GB"| MultiGPU["Use multi-GPU<br>inference with xDiT"]
    
    HighMem & MedMem & LowMem & VeryLowMem & MultiGPU --> VAETiling{"Need higher resolution?"}
    
    VAETiling -->|"Yes"| EnableVAE["Enable VAE tiling"]
    VAETiling -->|"No"| Skip["Skip VAE tiling"]
    
    EnableVAE & Skip --> End["Generate video"]
```

Sources: [README.md:219-231]()

### Practical Usage Examples

For high-resolution videos with limited GPU memory:

```bash
# Example for 720p video generation with memory optimization
python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "Your prompt here" \
    --flow-reverse \
    --use-cpu-offload \
    --save-path ./results
```

For combining CPU offloading with FP8 quantization:

```bash
# Example combining CPU offloading with FP8 quantization
python3 sample_video.py \
    --dit-weight ${DIT_CKPT_PATH} \
    --video-size 720 1280 \
    --video-length 129 \
    --prompt "Your prompt here" \
    --use-cpu-offload \
    --use-fp8 \
    --save-path ./results
```

Sources: [README.md:323-331](), [README.md:456-468]()

## Memory Usage Comparison

The following table shows the approximate memory savings that can be achieved with different optimization techniques:

| Technique | Approx. Memory Reduction | Trade-offs |
|-----------|--------------------------|------------|
| CPU Offloading | 10-20% | Slower inference |
| VAE Tiling | 30-50% for large videos | Potential minor artifacts at tile boundaries |
| FP8 Quantization | ~10GB (16-17%) | Very slight quality reduction |
| Lower Resolution (540p) | ~15GB (25%) | Lower output quality |
| Multi-GPU (8 GPUs) | ~87% per GPU | Requires multiple GPUs |

Sources: [README.md:220-226](), [README.md:445]()

## Impact on Generation Time

Memory optimization techniques typically affect generation speed:

| Technique | Performance Impact |
|-----------|-------------------|
| CPU Offloading | 1.5-2x slower |
| VAE Tiling | 1.2-1.5x slower |
| FP8 Quantization | Minimal impact |
| Multi-GPU (8 GPUs) | 5.64x faster overall |

Sources: [README.md:420-439]()

These techniques provide flexibility to run HunyuanVideo on hardware with varying memory capacities, allowing users to make appropriate trade-offs between memory usage, generation speed, and output quality.

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/PenguinVideoBenchmark.csv](assets/PenguinVideoBenchmark.csv)
- [assets/video_poster.png](assets/video_poster.png)

</details>



## Purpose and Scope

This page documents the integration of HunyuanVideo with external platforms, frameworks, and community tools. It covers official integrations with HuggingFace Diffusers and Replicate, as well as community-developed extensions including ComfyUI nodes, quantization tools, and acceleration frameworks.

For information about the core inference engine and native Python API, see [Basic Usage](#4). For multi-GPU parallel execution using the native xDiT integration, see [Multi-GPU Inference](#5.2).

---

## Official Integrations

### HuggingFace Diffusers Integration

HunyuanVideo has been integrated into the HuggingFace Diffusers library, providing a standardized pipeline API for video generation. This integration allows users to leverage the model through the familiar Diffusers interface.

**Availability**: As of December 17, 2024, HunyuanVideo is available in the main Diffusers library.

**Key Features**:
- Standardized `HunyuanVideoPipeline` API
- Automatic model downloading from HuggingFace Hub
- Compatible with Diffusers ecosystem tools
- Supports standard pipeline features (prompt embeds, attention processors, etc.)

**Basic Usage Pattern**:

The Diffusers integration provides a pipeline-based interface that abstracts the model loading and inference process:

```python
from diffusers import HunyuanVideoPipeline
import torch

# Load pipeline from HuggingFace Hub
pipe = HunyuanVideoPipeline.from_pretrained(
    "tencent/HunyuanVideo",
    torch_dtype=torch.float16
)

# Generate video
video = pipe(
    prompt="A cat walks on the grass, realistic style.",
    num_inference_steps=50,
    guidance_scale=6.0,
    height=720,
    width=1280,
    num_frames=129
).frames
```

**Differences from Native Implementation**:

| Aspect | Native Implementation | Diffusers Integration |
|--------|----------------------|----------------------|
| Entry Point | `sample_video.py` | `HunyuanVideoPipeline` |
| Model Loading | Manual checkpoint loading | `from_pretrained()` |
| Configuration | Command-line arguments | Pipeline parameters |
| Prompt Rewrite | Separate model invocation | Optional pipeline component |
| Memory Management | Explicit `--use-cpu-offload` | Built-in memory management |

**Sources**: [README.md:49-50](), [README.md:21-23]()

---

### Replicate API Integration

HunyuanVideo is available as a cloud-hosted API through Replicate, enabling video generation without local GPU infrastructure.

**API Endpoint**: `zsxkib/hunyuan-video`

**Access Method**:
- Web interface at replicate.com
- REST API for programmatic access
- Python client library support

**Deployment Architecture**:

```mermaid
graph TB
    subgraph "Client Applications"
        WebUI["Web Interface"]
        APIClient["API Client<br/>(Python/cURL)"]
    end
    
    subgraph "Replicate Platform"
        APIGateway["API Gateway"]
        JobQueue["Job Queue"]
        
        subgraph "Inference Workers"
            Worker1["Worker Instance 1<br/>HunyuanVideo Model"]
            Worker2["Worker Instance N<br/>HunyuanVideo Model"]
        end
        
        Storage["Cloud Storage<br/>Input/Output Videos"]
    end
    
    WebUI --> APIGateway
    APIClient --> APIGateway
    APIGateway --> JobQueue
    JobQueue --> Worker1
    JobQueue --> Worker2
    Worker1 --> Storage
    Worker2 --> Storage
    Storage --> APIClient
    Storage --> WebUI
```

**Key Characteristics**:
- Pay-per-use pricing model
- No local GPU requirements
- Managed infrastructure and scaling
- Automatic model updates

**Sources**: [README.md:26](), [README_zh.md:26]()

---

## Community Integrations

The HunyuanVideo community has developed numerous third-party integrations and extensions that enhance functionality, improve performance, or provide alternative interfaces.

### ComfyUI Support

ComfyUI is a node-based workflow system for Stable Diffusion and related models. HunyuanVideo has two primary ComfyUI integrations.

#### Native ComfyUI Support

Official ComfyUI integration provides native support for HunyuanVideo within the standard ComfyUI framework.

**Repository**: `comfyanonymous/ComfyUI`  
**Documentation**: Available at ComfyUI examples site

**Features**:
- Native node implementation for HunyuanVideo
- Integrated into standard ComfyUI workflow system
- No additional dependencies beyond ComfyUI
- Supports basic text-to-video generation

**Node Architecture**:

```mermaid
graph LR
    subgraph "ComfyUI Workflow"
        TextInput["Load Text Prompt<br/>CLIPTextEncode"]
        ModelLoader["Load HunyuanVideo Model<br/>CheckpointLoaderSimple"]
        VAELoader["Load VAE<br/>VAELoader"]
        Sampler["HunyuanVideo Sampler<br/>KSampler"]
        VAEDecode["VAE Decode<br/>VAEDecode"]
        SaveVideo["Save Video<br/>VHS_VideoCombine"]
    end
    
    TextInput --> Sampler
    ModelLoader --> Sampler
    VAELoader --> VAEDecode
    Sampler --> VAEDecode
    VAEDecode --> SaveVideo
```

**Sources**: [README.md:67](), [README_zh.md:70]()

#### ComfyUI-HunyuanVideoWrapper

Extended ComfyUI integration by Kijai providing advanced features including FP8 inference and additional generation modes.

**Repository**: `kijai/ComfyUI-HunyuanVideoWrapper`  
**Developer**: Kijai

**Advanced Features**:
- **FP8 Inference**: Memory-efficient quantized inference (see [FP8 Quantization](#5.1))
- **Video-to-Video (V2V)**: Video transformation capabilities
- **Image-Prompt-to-Video (IP2V)**: Image-conditioned video generation
- **Enhanced Memory Management**: Additional optimization strategies
- **Custom Sampling Nodes**: Extended sampler implementations

**Workflow Components**:

| Node Type | Function | Memory Impact |
|-----------|----------|---------------|
| `HunyuanVideoModelLoader` | Load model with FP8 option | -10GB with FP8 |
| `HunyuanVideoTextEncode` | Dual encoder text processing | Standard |
| `HunyuanVideoSampler` | Core sampling with V2V support | Variable |
| `HunyuanVideoVAEDecode` | Tiled VAE decoding | Reduced with tiling |

**Sources**: [README.md:66]()

---

### Quantization and Optimization Tools

#### HunyuanVideo-GGUF

Community-maintained GGUF format conversion for extreme quantization and CPU inference.

**Repository**: `city96/HunyuanVideo-gguf`  
**Developer**: city96

**Quantization Options**:
- Q4_0, Q4_1: 4-bit quantization
- Q5_0, Q5_1: 5-bit quantization
- Q8_0: 8-bit quantization
- F16: Half-precision

**Trade-offs**:

| Format | Model Size | Quality Loss | Inference Speed |
|--------|------------|--------------|-----------------|
| FP32 | ~52GB | None (baseline) | Baseline |
| FP16 | ~26GB | Negligible | 1.8x faster |
| FP8 | ~13GB | Minimal | 2.0x faster |
| Q8_0 | ~13GB | Minimal | 1.9x faster |
| Q4_0 | ~7GB | Noticeable | 2.2x faster |

**Sources**: [README.md:70]()

#### Enhance-A-Video

Post-processing framework for improving generated video quality.

**Repository**: `NUS-HPC-AI-Lab/Enhance-A-Video`  
**Organization**: NUS HPC AI Lab

**Enhancement Pipeline**:

```mermaid
graph LR
    subgraph "Enhancement Workflow"
        Input["Generated Video<br/>HunyuanVideo Output"]
        Upscale["Spatial Upscaling<br/>Super-Resolution"]
        Temporal["Temporal Consistency<br/>Frame Interpolation"]
        Detail["Detail Enhancement<br/>Sharpening"]
        Output["Enhanced Video<br/>Improved Quality"]
    end
    
    Input --> Upscale
    Upscale --> Temporal
    Temporal --> Detail
    Detail --> Output
```

**Key Improvements**:
- Spatial resolution enhancement
- Temporal consistency refinement
- Detail and sharpness improvement
- Frame interpolation for smoothness

**Sources**: [README.md:71]()

---

### Acceleration Frameworks

#### TeaCache

Cache-based acceleration framework that reduces redundant computation during inference.

**Repository**: `LiewFeng/TeaCache`  
**Developer**: Feng Liu

**Caching Strategy**:
- **Attention Cache**: Reuse attention maps across similar frames
- **Feature Cache**: Store intermediate activations
- **Adaptive Caching**: Dynamic cache management based on content

**Performance Impact**:
- 1.5-2.0x speedup on typical prompts
- Minimal quality degradation
- Memory overhead: ~15-20% additional VRAM

**Sources**: [README.md:72]()

#### FastVideo with Sliding Tile Attention

Consistency-distilled model with optimized attention mechanism.

**Repository**: `hao-ai-lab/FastVideo`  
**Organization**: Hao AI Lab

**Key Technologies**:
1. **Consistency Distillation**: Reduces required inference steps
2. **Sliding Tile Attention**: Memory-efficient attention computation
3. **Model Compression**: Distilled model with reduced parameters

**Attention Mechanism Comparison**:

```mermaid
graph TB
    subgraph "Standard Full Attention"
        FA1["Frame 1"] --> FAAttn["Full Attention<br/>O(N²) complexity"]
        FA2["Frame 2"] --> FAAttn
        FA3["Frame N"] --> FAAttn
        FAAttn --> FAOut["Output Frames"]
    end
    
    subgraph "Sliding Tile Attention"
        ST1["Frame 1"] --> Tile1["Tile Attention<br/>Local window"]
        ST2["Frame 2"] --> Tile2["Tile Attention<br/>Local window"]
        ST3["Frame N"] --> Tile3["Tile Attention<br/>Local window"]
        Tile1 --> Blend["Tile Blending"]
        Tile2 --> Blend
        Tile3 --> Blend
        Blend --> STOut["Output Frames"]
    end
```

**Speedup Characteristics**:
- 3-5x faster inference with distilled model
- 40-60% memory reduction with tiled attention
- Compatible with xDiT parallel inference

**Sources**: [README.md:69]()

---

### Extension Tools

#### Sparse-VideoGen

Training-free acceleration through dynamic token carving.

**Repository**: `svg-project/Sparse-VideoGen`  
**Organization**: UC Berkeley

**Token Optimization**:
- Adaptive token pruning based on importance
- Dynamic sparsity patterns per layer
- No retraining required

**Sources**: [README.md:76]()

#### FramePack

Input frame context packing for next-frame prediction models.

**Repository**: `lllyasviel/FramePack`  
**Developer**: Lvmin Zhang

**Packing Strategy**:
- Efficient frame context encoding
- Reduced memory footprint for long videos
- Compatible with autoregressive generation

**Sources**: [README.md:77]()

#### DCM (Dual-Expert Consistency Model)

Dual-expert architecture for efficient video generation.

**Repository**: `Vchitect/DCM`  
**Organization**: Vchitect

**Architecture Features**:
- Separate experts for temporal and spatial processing
- Consistency model for reduced steps
- High-quality generation with fewer inference steps

**Sources**: [README.md:79]()

---

## Integration Comparison Matrix

The following table compares key characteristics of major external integrations:

| Integration | Type | Primary Benefit | Memory Savings | Speed Improvement | Quality Impact |
|-------------|------|----------------|----------------|-------------------|----------------|
| **Diffusers** | Official | Standardized API | None | None | None |
| **Replicate** | Official | Cloud hosting | N/A | N/A | None |
| **ComfyUI Native** | Community | Workflow interface | None | None | None |
| **ComfyUI Wrapper** | Community | FP8 + V2V/IP2V | ~10GB | Minimal | Minimal |
| **GGUF** | Community | Extreme quantization | ~35GB | Variable | Moderate |
| **FastVideo** | Community | Distillation + STA | ~40% | 3-5x | Minimal |
| **TeaCache** | Community | Caching | 15-20% overhead | 1.5-2x | Minimal |
| **Enhance-A-Video** | Community | Post-processing | None | N/A | Positive |

---

## Integration Architecture Overview

The following diagram shows how various external integrations relate to the core HunyuanVideo implementation:

```mermaid
graph TB
    subgraph "Core Implementation"
        SampleVideo["sample_video.py<br/>Native Inference"]
        HVSampler["HunyuanVideoSampler<br/>hyvideo/inference.py"]
        Models["Core Model Classes<br/>HYVideoDiffusionTransformer<br/>AutoencoderKLCausal3D"]
    end
    
    subgraph "Official Integrations"
        Diffusers["HuggingFace Diffusers<br/>HunyuanVideoPipeline"]
        Replicate["Replicate API<br/>Cloud Deployment"]
    end
    
    subgraph "Community Workflow Tools"
        ComfyNative["ComfyUI Native<br/>Official Nodes"]
        ComfyWrapper["ComfyUI Wrapper<br/>FP8/V2V/IP2V"]
    end
    
    subgraph "Optimization Tools"
        GGUF["HunyuanVideo-GGUF<br/>Quantized Formats"]
        FastVideo["FastVideo<br/>Distillation + STA"]
        TeaCache["TeaCache<br/>Caching System"]
    end
    
    subgraph "Enhancement Tools"
        EnhanceVideo["Enhance-A-Video<br/>Post-Processing"]
        SparseGen["Sparse-VideoGen<br/>Token Pruning"]
        FramePack["FramePack<br/>Context Packing"]
    end
    
    SampleVideo --> HVSampler
    HVSampler --> Models
    
    Models --> Diffusers
    Models --> ComfyNative
    Models --> ComfyWrapper
    
    Diffusers --> Replicate
    
    Models --> GGUF
    Models --> FastVideo
    HVSampler --> TeaCache
    
    SampleVideo --> EnhanceVideo
    Models --> SparseGen
    Models --> FramePack
```

**Sources**: [README.md:62-92]()

---

## Usage Guidelines by Integration

### When to Use Each Integration

**HuggingFace Diffusers**:
- Standard Python projects with pip/conda environments
- Projects already using Diffusers for other models
- Need for standardized pipeline API
- Automated model downloading from HuggingFace Hub

**Replicate API**:
- No local GPU infrastructure available
- Occasional video generation needs
- Production deployments with API-based architecture
- Budget-conscious projects (pay-per-use model)

**ComfyUI Native**:
- Preference for node-based workflow systems
- Visual pipeline design requirements
- Standard text-to-video generation only
- Minimal additional dependencies

**ComfyUI Wrapper (Kijai)**:
- Need for FP8 quantization in ComfyUI
- Video-to-video transformation workflows
- Image-prompted video generation
- Advanced memory optimization requirements

**GGUF Quantization**:
- Extremely limited VRAM (<16GB)
- CPU-based inference requirements
- Acceptable quality trade-offs for accessibility
- Experimentation with quantization levels

**FastVideo + STA**:
- Production deployments requiring speed
- Batch video generation workflows
- Memory-constrained multi-GPU setups
- Quality-speed balance optimization

**TeaCache**:
- Interactive applications with similar prompts
- Reduced latency requirements
- Acceptable memory overhead
- Compatible with standard inference pipeline

**Enhance-A-Video**:
- Final output quality critical
- Post-processing budget available
- Upscaling or detail enhancement needed
- Two-stage generation pipeline acceptable

---

## Integration Code References

### Core Classes Used by Integrations

The following core classes from the native implementation are commonly referenced or wrapped by external integrations:

| Class | File Path | Integration Usage |
|-------|-----------|-------------------|
| `HunyuanVideoSampler` | [hyvideo/inference.py:1-500]() | Wrapped by Diffusers, ComfyUI |
| `HunyuanVideoPipeline` | [hyvideo/inference.py:200-400]() | Base for Diffusers pipeline |
| `HYVideoDiffusionTransformer` | [hyvideo/modules/models.py:1-800]() | Quantized by GGUF, FP8 |
| `AutoencoderKLCausal3D` | [hyvideo/vae/autoencoder_kl_causal_3d.py:1-300]() | Tiling in ComfyUI wrapper |
| `FlowMatchDiscreteScheduler` | [hyvideo/diffusion/schedulers/scheduling_flow_matching.py:1-200]() | Modified by FastVideo |

**Sources**: [README.md:36-51]()

---

## Community Contribution Ecosystem

The HunyuanVideo community contribution ecosystem follows this general pattern:

```mermaid
graph LR
    subgraph "Official Release"
        CoreRepo["Tencent-Hunyuan/HunyuanVideo<br/>Core Repository"]
        Models["Model Weights<br/>HuggingFace Hub"]
    end
    
    subgraph "Integration Development"
        Fork["Community Fork"]
        Wrapper["Wrapper Development"]
        Extension["Extension Tools"]
    end
    
    subgraph "Distribution"
        HF["HuggingFace Spaces"]
        ComfyHub["ComfyUI Manager"]
        PyPI["PyPI Packages"]
    end
    
    subgraph "User Adoption"
        Users["End Users"]
        Feedback["Issues & Feedback"]
    end
    
    CoreRepo --> Fork
    Models --> Fork
    Fork --> Wrapper
    Fork --> Extension
    
    Wrapper --> HF
    Wrapper --> ComfyHub
    Extension --> PyPI
    
    HF --> Users
    ComfyHub --> Users
    PyPI --> Users
    
    Users --> Feedback
    Feedback --> CoreRepo
    Feedback --> Fork
```

**Active Community Channels**:
- GitHub Issues and Discussions
- WeChat group (see [README.md:30-31]())
- Discord server (discord.gg/tv7FkG4Nwf)
- HuggingFace model repository discussions

**Sources**: [README.md:62-80](), [README.md:30-31]()

---

## Future Integration Opportunities

As documented in the open-source plan, several areas remain open for community integration development:

| Area | Current Status | Integration Opportunity |
|------|---------------|-------------------------|
| Training Code | Not Released | Custom fine-tuning frameworks |
| LoRA Support | Community (Dashtoon) | Additional adapter methods |
| Longer Videos | Community (RIFLEx) | Extended temporal models |
| Real-time Inference | In Development | Streaming generation APIs |
| Mobile Deployment | Not Available | On-device inference optimization |

**Sources**: [README.md:82-95]()

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/WECHAT.md](assets/WECHAT.md)

</details>



This document provides information about community resources, support channels, and external integrations available for HunyuanVideo. It covers official communication channels, third-party contributions, resource repositories, and guidelines for engaging with the project community.

For installation and setup instructions, see [Installation and Setup](#3). For usage examples and API documentation, see [Basic Usage](#4).

---

## Official Communication Channels

HunyuanVideo maintains two primary communication channels for community discussion and support:

### Discord Server

The official Discord server provides real-time community support and discussion. Users can join at: `https://discord.gg/tv7FkG4Nwf`

### WeChat Group

For Chinese-speaking users, a WeChat discussion group is available. To join, scan the QR code provided in [assets/WECHAT.md:1-8](). The group is titled "Hunyuan Video 交流群" (Hunyuan Video Discussion Group) and provides a platform for users to share experiences, ask questions, and discuss the model's capabilities.

```mermaid
graph LR
    subgraph "Official Channels"
        Discord["Discord Server<br/>discord.gg/tv7FkG4Nwf"]
        WeChat["WeChat Group<br/>QR code in assets/WECHAT.md"]
    end
    
    subgraph "User Activities"
        Questions["Technical Questions"]
        Discussion["Model Discussion"]
        Sharing["Experience Sharing"]
        Support["Community Support"]
    end
    
    Discord --> Questions
    Discord --> Discussion
    WeChat --> Questions
    WeChat --> Sharing
    Questions --> Support
    Discussion --> Support
    Sharing --> Support
```

**Sources:** [README.md:30](), [assets/WECHAT.md:1-8]()

---

## Community Contributions and Integrations

The HunyuanVideo ecosystem includes numerous third-party contributions that extend functionality, improve performance, and integrate with other platforms. The official repository tracks these contributions in the Community Contributions section.

### ComfyUI Integrations

| Integration | Maintainer | Key Features |
|-------------|------------|--------------|
| **ComfyUI-HunyuanVideoWrapper** | [Kijai](https://github.com/kijai) | FP8 inference, V2V generation, IP2V generation |
| **ComfyUI-HunyuanVideo (Native)** | [ComfyUI Official](https://github.com/comfyanonymous/ComfyUI) | Native support with official examples |

The native ComfyUI support provides workflow integration accessible at: `https://comfyanonymous.github.io/ComfyUI_examples/hunyuan_video/`

### Performance Optimization Projects

| Project | Organization | Capability |
|---------|--------------|-----------|
| **FastVideo** | [Hao AI Lab](https://hao-ai-lab.github.io/) | Consistency distillation and sliding tile attention |
| **TeaCache** | [Feng Liu](https://github.com/LiewFeng) | Cache-based acceleration |
| **HunyuanVideoGP** | [DeepBeepMeep](https://github.com/deepbeepmeep) | GPU-poor optimized version |
| **Sparse-VideoGen** | [UC Berkeley](https://svg-project.github.io/) | High pixel-level fidelity with acceleration |
| **Jenga** | [DV Lab](https://github.com/dvlab-research) | Training-free efficient generation via dynamic token carving |

### Research Extensions

| Extension | Institution | Focus |
|-----------|-------------|-------|
| **Enhance-A-Video** | [NUS HPC AI Lab](https://ai.comp.nus.edu.sg/) | Video quality enhancement |
| **RIFLEx** | [Tsinghua University](https://riflex-video.github.io/) | Video length extrapolation |
| **FramePack** | [Lvmin Zhang](https://github.com/lllyasviel) | Input frame context packing for next-frame prediction |
| **DCM** | [Vchitect](https://github.com/Vchitect/DCM) | Dual-expert consistency model for efficient generation |

### Format and Model Variants

- **HunyuanVideo-gguf** by [city96](https://huggingface.co/city96): GGUF format conversion and quantization variants
- **hunyuan-video-keyframe-control-lora** by [dashtoon](https://github.com/dashtoon): Keyframe control capabilities

```mermaid
graph TB
    subgraph "HunyuanVideo Core"
        CoreModel["HunyuanVideo<br/>github.com/Tencent-Hunyuan/HunyuanVideo"]
    end
    
    subgraph "Workflow Integrations"
        ComfyKijai["ComfyUI-HunyuanVideoWrapper<br/>FP8/V2V/IP2V support"]
        ComfyNative["ComfyUI Native Support<br/>comfyanonymous.github.io"]
    end
    
    subgraph "Performance Extensions"
        FastVideo["FastVideo<br/>Consistency distillation"]
        TeaCache["TeaCache<br/>Cache acceleration"]
        HVGP["HunyuanVideoGP<br/>Low-memory optimization"]
        Sparse["Sparse-VideoGen<br/>Pixel-level fidelity"]
        Jenga["Jenga<br/>Dynamic token carving"]
    end
    
    subgraph "Research Extensions"
        Enhance["Enhance-A-Video<br/>Quality enhancement"]
        RIFLEx["RIFLEx<br/>Length extrapolation"]
        FramePack["FramePack<br/>Frame context packing"]
        DCM["DCM<br/>Dual-expert consistency"]
    end
    
    subgraph "Format Variants"
        GGUF["HunyuanVideo-gguf<br/>Quantized formats"]
        Keyframe["keyframe-control-lora<br/>Keyframe control"]
    end
    
    CoreModel --> ComfyKijai
    CoreModel --> ComfyNative
    CoreModel --> FastVideo
    CoreModel --> TeaCache
    CoreModel --> HVGP
    CoreModel --> Sparse
    CoreModel --> Jenga
    CoreModel --> Enhance
    CoreModel --> RIFLEx
    CoreModel --> FramePack
    CoreModel --> DCM
    CoreModel --> GGUF
    CoreModel --> Keyframe
```

**Sources:** [README.md:62-80]()

---

## Resource Repositories and Documentation

HunyuanVideo provides multiple resource repositories and documentation sources across different platforms.

### Primary Repositories

| Platform | Resource | URL Pattern | Purpose |
|----------|----------|-------------|---------|
| **GitHub** | Main Repository | `github.com/Tencent-Hunyuan/HunyuanVideo` | Source code and documentation |
| **HuggingFace** | Model Weights | `huggingface.co/tencent/HunyuanVideo` | Pre-trained model checkpoints |
| **HuggingFace** | Prompt Rewrite | `huggingface.co/tencent/HunyuanVideo-PromptRewrite` | Prompt rewrite model weights |
| **HuggingFace** | Diffusers Integration | `huggingface.co/docs/diffusers/main/api/pipelines/hunyuan_video` | Pipeline API documentation |
| **Replicate** | Cloud API | `replicate.com/zsxkib/hunyuan-video` | Cloud-based inference API |

### Official Documentation

| Resource | Access Point | Content |
|----------|--------------|---------|
| **Project Page** | `aivideo.hunyuan.tencent.com` | Visual demonstrations and overview |
| **Playground** | `video.hunyuan.tencent.com` | Interactive web interface |
| **Technical Report** | `arxiv.org/abs/2412.03603` | Academic paper |
| **High-Quality Report** | `aivideo.hunyuan.tencent.com/hunyuanvideo.pdf` | Enhanced version (~350MB) |

### Related Projects

HunyuanVideo is part of the broader Hunyuan ecosystem:

- **HunyuanVideo-Avatar**: Audio-driven human animation model at `github.com/Tencent-Hunyuan/HunyuanVideo-Avatar`
- **HunyuanCustom**: Multimodal-driven customized video generation at `github.com/Tencent-Hunyuan/HunyuanCustom`
- **HunyuanVideo-I2V**: Image-to-video model at `github.com/Tencent/HunyuanVideo-I2V`

```mermaid
graph TB
    subgraph "Code and Development"
        GitHub["GitHub Repository<br/>github.com/Tencent-Hunyuan/HunyuanVideo"]
    end
    
    subgraph "Model Weights"
        HF_Main["HuggingFace Models<br/>huggingface.co/tencent/HunyuanVideo"]
        HF_PR["HuggingFace Prompt Rewrite<br/>tencent/HunyuanVideo-PromptRewrite"]
    end
    
    subgraph "API Integrations"
        Diffusers["Diffusers Pipeline<br/>huggingface.co/docs/diffusers"]
        Replicate["Replicate Cloud API<br/>replicate.com/zsxkib/hunyuan-video"]
    end
    
    subgraph "Documentation"
        ProjectPage["Project Page<br/>aivideo.hunyuan.tencent.com"]
        Playground["Interactive Playground<br/>video.hunyuan.tencent.com"]
        ArXiv["Technical Report<br/>arxiv.org/abs/2412.03603"]
    end
    
    subgraph "Extended Ecosystem"
        Avatar["HunyuanVideo-Avatar<br/>Audio-driven animation"]
        Custom["HunyuanCustom<br/>Customized generation"]
        I2V["HunyuanVideo-I2V<br/>Image-to-video"]
    end
    
    GitHub --> HF_Main
    GitHub --> HF_PR
    HF_Main --> Diffusers
    HF_Main --> Replicate
    ProjectPage --> Playground
    ProjectPage --> ArXiv
    GitHub --> Avatar
    GitHub --> Custom
    GitHub --> I2V
```

**Sources:** [README.md:12-26](), [README.md:44-51]()

---

## Development and Contribution

### Open Source Roadmap

The project maintains a public roadmap of completed and planned features:

**Completed Features:**
- ✅ Inference code and checkpoints
- ✅ Multi-GPU sequence parallel inference
- ✅ Web demo (Gradio)
- ✅ Diffusers integration
- ✅ FP8 quantized weights
- ✅ Penguin Video Benchmark
- ✅ ComfyUI integration
- ✅ Image-to-video model inference and checkpoints

**Related Model Releases:**
- [HunyuanVideo-I2V](#) - Released March 6, 2025
- [HunyuanCustom](#) - Released May 9, 2025
- [HunyuanVideo-Avatar](#) - Released May 28, 2025

### Issue Tracking

For bug reports, feature requests, and technical issues, users should utilize the GitHub Issues system at the main repository. When submitting issues, provide:

- System configuration (GPU type, CUDA version, memory)
- Complete error messages and stack traces
- Minimal reproducible examples
- Relevant configuration parameters

### Contributing Community Extensions

Developers creating extensions or integrations are encouraged to notify the team through GitHub Issues or community channels. Contributions that enhance functionality, improve performance, or provide platform integrations may be featured in the Community Contributions section of [README.md:62-80]().

**Sources:** [README.md:82-96]()

---

## Citation and Academic Use

### BibTeX Citation

For academic papers and research utilizing HunyuanVideo, use the following citation format as specified in [README.md:476-487]():

```bibtex
@article{kong2024hunyuanvideo,
  title={Hunyuanvideo: A systematic framework for large video generative models},
  author={Kong, Weijie and Tian, Qi and Zhang, Zijian and Min, Rox and Dai, Zuozhuo and Zhou, Jin and Xiong, Jiangfeng and Li, Xin and Wu, Bo and Zhang, Jianwei and others},
  journal={arXiv preprint arXiv:2412.03603},
  year={2024}
}
```

### Acknowledgements

HunyuanVideo builds upon several foundational open-source projects. The team acknowledges contributions from:

| Project | Area | Repository |
|---------|------|------------|
| **SD3** | Diffusion architecture | `huggingface.co/stabilityai/stable-diffusion-3-medium` |
| **FLUX** | Model design patterns | `github.com/black-forest-labs/flux` |
| **Llama** | Language model foundations | `github.com/meta-llama/llama` |
| **LLaVA** | Multimodal encoding | `github.com/haotian-liu/LLaVA` |
| **Xtuner** | Fine-tuning framework | `github.com/InternLM/xtuner` |
| **Diffusers** | Pipeline infrastructure | `github.com/huggingface/diffusers` |
| **HuggingFace** | Model hosting | `huggingface.co` |

Additional acknowledgement is extended to the Tencent Hunyuan Multimodal team for their contributions to the text encoder components.

**Sources:** [README.md:476-495]()

---

## Licensing and Usage Terms

HunyuanVideo is released under the **Tencent Hunyuan Community License Agreement**. For complete licensing details, acceptable use policies, and territorial restrictions, refer to [Licensing](#1.2).

Users integrating HunyuanVideo into commercial or research applications should review the license terms to ensure compliance with usage restrictions and attribution requirements.

**Sources:** [README.md:1-8]()

---

## Monitoring Project Activity

The project maintains public visibility into development activity and community engagement:

### GitHub Statistics

The repository includes a Star History chart showing growth in community interest over time, accessible at: `star-history.com/#Tencent-Hunyuan/HunyuanVideo&Date`

### Release Announcements

Major updates and releases are announced through:
- GitHub repository README updates
- Community channels (Discord, WeChat)
- Project website news sections
- Academic paper revisions

Users should monitor the News section in [README.md:42-51]() for announcements of new capabilities, model variants, and benchmark releases.

**Sources:** [README.md:497-504](), [README.md:42-51]()