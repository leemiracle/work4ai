<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/CogVideo · page 3 Inference and Generation · fetched 2026-11-19 -->

# Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document covers the complete inference and generation pipeline for CogVideoX models, including command-line interfaces, web interfaces, and advanced inference techniques. It details how to transform user prompts into high-quality video outputs using the various inference engines and optimization strategies available in the codebase.

For information about training and fine-tuning these models, see [Training and Fine-tuning](#4). For framework-specific implementation details, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Inference Pipeline Overview

The CogVideoX inference system supports multiple input modalities and execution pathways, from simple command-line tools to sophisticated web interfaces with integrated post-processing capabilities.

```mermaid
graph TD
    subgraph "User Input"
        UP["User Prompt"]
        IMG["Image Input"]
        VID["Video Input"]
    end
    
    subgraph "Input Processing"
        CD["convert_demo.py<br/>Prompt Enhancement"]
        GLM4["GLM-4 / GPT-4<br/>LLM Processing"]
        PE["Prompt Engineering"]
    end
    
    subgraph "Inference Engines"
        CLI["cli_demo.py<br/>Standard CLI"]
        CLIQ["cli_demo_quantization.py<br/>Quantized CLI"]
        GS["gradio_web_demo.py<br/>Simple Web UI"]
        GC["gradio_composite_demo<br/>Composite UI"]
        VAE["cli_vae_demo.py<br/>VAE Only"]
    end
    
    subgraph "Model Backends"
        DIFFUSERS["Diffusers Framework<br/>CogVideoXPipeline"]
        SAT["SAT Framework<br/>sample_video.py"]
    end
    
    subgraph "Task Execution"
        T2V["Text-to-Video"]
        I2V["Image-to-Video"] 
        V2V["Video-to-Video"]
        DDIM["DDIM Inversion"]
    end
    
    subgraph "Output Processing"
        UPSCALE["Real-ESRGAN<br/>Super-Resolution"]
        RIFE["RIFE<br/>Frame Interpolation"]
        EXPORT["Video Export<br/>MP4 + GIF"]
    end
    
    UP --> CD
    CD --> GLM4
    GLM4 --> PE
    
    PE --> CLI
    PE --> CLIQ  
    PE --> GS
    PE --> GC
    IMG --> I2V
    VID --> V2V
    
    CLI --> DIFFUSERS
    CLIQ --> DIFFUSERS
    GS --> DIFFUSERS
    GC --> DIFFUSERS
    VAE --> DIFFUSERS
    
    SAT --> T2V
    SAT --> I2V
    
    DIFFUSERS --> T2V
    DIFFUSERS --> I2V
    DIFFUSERS --> V2V
    DIFFUSERS --> DDIM
    
    T2V --> UPSCALE
    I2V --> RIFE
    V2V --> EXPORT
    DDIM --> EXPORT
    
    UPSCALE --> EXPORT
    RIFE --> EXPORT
```

Sources: [README.md:360-382](), [inference/cli_demo.py](), [inference/gradio_composite_demo](), [inference/convert_demo.py]()

## Input Processing and Prompt Enhancement

CogVideoX models are trained on long, detailed prompts, requiring input transformation to match the training distribution. The system provides automated prompt enhancement using large language models.

### Prompt Enhancement Pipeline

```mermaid
graph LR
    subgraph "User Input Processing"
        UI["User Input<br/>Short Prompt"]
        CD["convert_demo.py"]
        LLM["LLM API Call"]
        EP["Enhanced Prompt"]
    end
    
    subgraph "LLM Backends"
        GLM4["GLM-4<br/>Default Backend"]
        GPT4["GPT-4<br/>Alternative"]
        GEMINI["Gemini<br/>Alternative"]
    end
    
    subgraph "Prompt Validation"
        TL["Token Length Check<br/>224/226 tokens max"]
        TE["Text Encoding<br/>T5EncoderModel"]
        EMB["Text Embeddings"]
    end
    
    UI --> CD
    CD --> LLM
    LLM --> GLM4
    LLM --> GPT4
    LLM --> GEMINI
    
    GLM4 --> EP
    GPT4 --> EP
    GEMINI --> EP
    
    EP --> TL
    TL --> TE
    TE --> EMB
```

The `convert_demo.py` script demonstrates how user inputs are transformed into model-appropriate prompts. The system defaults to GLM-4 but supports any compatible large language model for prompt enhancement.

| Model Variant | Token Limit | Recommended Prompt Length |
|---------------|-------------|---------------------------|
| CogVideoX-2B | 226 tokens | 200+ tokens |
| CogVideoX-5B | 226 tokens | 200+ tokens |
| CogVideoX1.5-5B | 224 tokens | 200+ tokens |

Sources: [inference/convert_demo.py](), [README.md:88-93](), [README.md:234-241]()

## Core Inference Engines

The codebase provides multiple inference interfaces optimized for different use cases, from research experimentation to production deployment.

### CLI Inference Engines

```mermaid
graph TD
    subgraph "CLI Interface Layer"
        CLI["cli_demo.py<br/>main()"]
        CLIQ["cli_demo_quantization.py<br/>main()"]
        VAE["cli_vae_demo.py<br/>main()"]
    end
    
    subgraph "Pipeline Classes"
        CVXP["CogVideoXPipeline"]
        CVXDP["CogVideoXDDIMPipeline"] 
        CVXI2V["CogVideoXImageToVideoPipeline"]
        CVXV2V["CogVideoXVideoToVideoPipeline"]
    end
    
    subgraph "Model Components"
        TRANS["CogVideoXTransformer3DModel"]
        VAED["AutoencoderKLCogVideoX"]
        TE["T5EncoderModel"]
        SCHED["CogVideoXDDIMScheduler"]
    end
    
    subgraph "Optimization Features"
        SEQ["enable_sequential_cpu_offload()"]
        SLICE["vae.enable_slicing()"]
        TILE["vae.enable_tiling()"]
        QUANT["torchao quantization"]
    end
    
    CLI --> CVXP
    CLIQ --> CVXP
    VAE --> VAED
    
    CVXP --> TRANS
    CVXDP --> TRANS
    CVXI2V --> TRANS
    CVXV2V --> TRANS
    
    CVXP --> VAED
    CVXP --> TE
    CVXP --> SCHED
    
    CLI --> SEQ
    CLI --> SLICE
    CLI --> TILE
    CLIQ --> QUANT
```

### Key CLI Parameters

| Parameter | Purpose | Default | CLI Demo Usage |
|-----------|---------|---------|----------------|
| `--model_path` | Model identifier | "THUDM/CogVideoX-5b" | [cli_demo.py:50-60]() |
| `--prompt` | Input text | Required | [cli_demo.py:70-75]() |
| `--num_inference_steps` | Denoising steps | 50 | [cli_demo.py:80-85]() |
| `--guidance_scale` | CFG strength | 6.0 | [cli_demo.py:90-95]() |
| `--num_videos_per_prompt` | Batch size | 1 | [cli_demo.py:100-105]() |
| `--dtype` | Precision | "bfloat16" | [cli_demo.py:110-115]() |

Sources: [inference/cli_demo.py](), [inference/cli_demo_quantization.py](), [inference/cli_vae_demo.py]()

### Web Interface Architecture

```mermaid
graph TD
    subgraph "Gradio Interface Layer"
        GWD["gradio_web_demo.py<br/>create_interface()"]
        GCD["gradio_composite_demo<br/>app.py"]
        FUNC["Interface Functions"]
    end
    
    subgraph "Core Generation Functions"
        GEN["generate_video()"]
        PROC["process_video()"]
        UP["upscale_video()"]
        INTERP["interpolate_frames()"]
    end
    
    subgraph "Integration Components"
        FLUX["FLUX Model<br/>Image Generation"]
        LLM["LLM Enhancement"]
        COGVX["CogVideoX Pipeline"]
        POST["Post-processing"]
    end
    
    subgraph "UI Components"
        INPUT["gr.Textbox<br/>Prompt Input"]
        SLIDER["gr.Slider<br/>Parameters"]
        OUTPUT["gr.Video<br/>Output Display"]
        GALLERY["gr.Gallery<br/>Results"]
    end
    
    GWD --> FUNC
    GCD --> FUNC
    FUNC --> GEN
    FUNC --> PROC
    
    GEN --> LLM
    LLM --> FLUX
    FLUX --> COGVX
    COGVX --> POST
    
    POST --> UP
    POST --> INTERP
    
    INPUT --> GEN
    SLIDER --> GEN
    GEN --> OUTPUT
    OUTPUT --> GALLERY
```

The composite demo integrates multiple AI models in a pipeline: LLM for prompt enhancement, FLUX for image generation, and CogVideoX for video generation, with optional post-processing.

Sources: [inference/gradio_web_demo.py](), [inference/gradio_composite_demo](), [README.md:368-382]()

## Model Variants and Task Support

CogVideoX supports multiple model variants with different capabilities, resolutions, and memory requirements.

### Model Variant Capabilities

```mermaid
graph TD
    subgraph "CogVideoX-2B"
        CX2B["CogVideoX-2B<br/>720x480, 6s, 8fps"]
        CX2B_T2V["Text-to-Video"]
        CX2B_MEM["4GB VRAM min"]
    end
    
    subgraph "CogVideoX-5B"
        CX5B["CogVideoX-5B<br/>720x480, 6s, 8fps"]
        CX5B_T2V["Text-to-Video"]
        CX5B_I2V["CogVideoX-5B-I2V<br/>Image-to-Video"]
        CX5B_MEM["5GB VRAM min"]
    end
    
    subgraph "CogVideoX1.5-5B"
        CX15["CogVideoX1.5-5B<br/>1360x768, 10s, 16fps"]
        CX15_I2V["CogVideoX1.5-5B-I2V<br/>Any Resolution"]
        CX15_T2V["Text-to-Video"]
        CX15_MEM["10GB VRAM min"]
    end
    
    subgraph "Task Types"
        T2V_TASK["Text-to-Video<br/>CogVideoXPipeline"]
        I2V_TASK["Image-to-Video<br/>CogVideoXImageToVideoPipeline"]
        V2V_TASK["Video-to-Video<br/>CogVideoXVideoToVideoPipeline"]
    end
    
    CX2B --> CX2B_T2V
    CX2B_T2V --> T2V_TASK
    
    CX5B --> CX5B_T2V
    CX5B --> CX5B_I2V
    CX5B_T2V --> T2V_TASK
    CX5B_I2V --> I2V_TASK
    
    CX15 --> CX15_T2V
    CX15 --> CX15_I2V
    CX15_T2V --> T2V_TASK
    CX15_I2V --> I2V_TASK
    
    V2V_TASK --> T2V_TASK
```

### Frame and Resolution Specifications

| Model | Resolution | Frames Formula | Default Frames | Duration | Frame Rate |
|-------|------------|----------------|-----------------|----------|------------|
| CogVideoX-2B | 720×480 | 8N + 1, N ≤ 6 | 49 | 6 seconds | 8 fps |
| CogVideoX-5B | 720×480 | 8N + 1, N ≤ 6 | 49 | 6 seconds | 8 fps |
| CogVideoX-5B-I2V | 720×480 | 8N + 1, N ≤ 6 | 49 | 6 seconds | 8 fps |
| CogVideoX1.5-5B | 1360×768 | 16N + 1, N ≤ 10 | 81 | 5-10 seconds | 16 fps |
| CogVideoX1.5-5B-I2V | Flexible* | 16N + 1, N ≤ 10 | 81 | 5-10 seconds | 16 fps |

*CogVideoX1.5-5B-I2V supports any resolution where Min(W,H) = 768, 768 ≤ Max(W,H) ≤ 1360, and Max(W,H) % 16 = 0.

Sources: [README.md:181-272](), [README.md:198-258]()

## Advanced Inference Techniques

### Quantization and Memory Optimization

The system supports multiple quantization strategies to reduce memory requirements while maintaining video quality.

```mermaid
graph TD
    subgraph "Quantization Methods"
        INT8["INT8 Quantization<br/>torchao"]
        FP8["FP8 Quantization<br/>H100+ only"]
        QUANTO["Optimum-quanto"]
    end
    
    subgraph "Memory Optimizations"
        CPU_OFF["enable_sequential_cpu_offload()"]
        VAE_SLICE["vae.enable_slicing()"]
        VAE_TILE["vae.enable_tiling()"]
        COMPILE["torch.compile()"]
    end
    
    subgraph "Target Components"
        TEXT_ENC["Text Encoder"]
        TRANSFORMER["Transformer Model"]
        VAE_MODEL["VAE Model"]
    end
    
    subgraph "Performance Trade-offs"
        MEM_RED["Memory Reduction<br/>~30-50%"]
        SPEED_RED["Speed Reduction<br/>~20-40%"]
        QUAL_LOSS["Quality Loss<br/>Minimal"]
    end
    
    INT8 --> TEXT_ENC
    INT8 --> TRANSFORMER
    INT8 --> VAE_MODEL
    FP8 --> TRANSFORMER
    QUANTO --> TEXT_ENC
    
    CPU_OFF --> MEM_RED
    VAE_SLICE --> MEM_RED
    VAE_TILE --> MEM_RED
    
    INT8 --> SPEED_RED
    FP8 --> SPEED_RED
    
    COMPILE --> MEM_RED
    COMPILE --> QUAL_LOSS
```

### DDIM Inversion for Video Editing

DDIM inversion enables video-to-video editing by inverting the denoising process to obtain noise representations that can be modified and re-generated.

```mermaid
graph LR
    subgraph "DDIM Inversion Pipeline"
        INPUT_VID["Input Video<br/>MP4/AVI"]
        DDIM_INV["ddim_inversion.py<br/>DDIMInversion"]
        NOISE["Inverted Noise<br/>Latent Space"]
        EDIT["Noise Editing<br/>Text Guidance"]
        DENOISE["Denoising Process<br/>CogVideoXDDIMPipeline"]
        OUTPUT_VID["Edited Video<br/>Output"]
    end
    
    INPUT_VID --> DDIM_INV
    DDIM_INV --> NOISE
    NOISE --> EDIT
    EDIT --> DENOISE
    DENOISE --> OUTPUT_VID
```

Sources: [inference/cli_demo_quantization.py](), [inference/ddim_inversion.py](), [README.md:282-301]()

## Parallel and Distributed Inference

For high-throughput applications, the system supports multi-GPU parallel inference through integration with external frameworks.

### Multi-GPU Inference Architecture

```mermaid
graph TD
    subgraph "Parallel Inference Tools"
        XDIT["xDiT Framework<br/>parallel_inference_xdit.py"]
        VIDEOSYS["VideoSys Framework"]
        COMFYUI["ComfyUI Integration"]
    end
    
    subgraph "GPU Distribution"
        GPU1["GPU 0<br/>Transformer Layers 0-N"]
        GPU2["GPU 1<br/>Transformer Layers N-M"] 
        GPU3["GPU 2<br/>VAE Processing"]
        GPU4["GPU 3<br/>Text Encoding"]
    end
    
    subgraph "Communication Layer"
        NCCL["NCCL Backend"]
        PIPELINE["Pipeline Parallelism"]
        TENSOR["Tensor Parallelism"]
    end
    
    XDIT --> GPU1
    XDIT --> GPU2
    XDIT --> GPU3
    XDIT --> GPU4
    
    GPU1 --> NCCL
    GPU2 --> NCCL
    GPU3 --> PIPELINE
    GPU4 --> TENSOR
```

### Performance Scaling

| GPU Configuration | CogVideoX-2B | CogVideoX-5B | CogVideoX1.5-5B |
|-------------------|--------------|--------------|-----------------|
| Single A100 | ~90 seconds | ~180 seconds | ~1000 seconds |
| Single H100 | ~45 seconds | ~90 seconds | ~550 seconds |
| Multi-GPU (2x) | ~25 seconds | ~50 seconds | ~300 seconds |
| Multi-GPU (4x) | ~15 seconds | ~30 seconds | ~150 seconds |

Sources: [tools/parallel_inference/parallel_inference_xdit.py](), [README.md:228-232](), [README.md:318-328]()

## Output Processing and Export

Generated videos can be enhanced through integrated post-processing tools for improved visual quality and extended duration.

### Post-Processing Pipeline

```mermaid
graph TD
    subgraph "Raw Video Output"
        RAW["Generated Video<br/>Base Resolution"]
        FRAMES["Individual Frames<br/>PNG Sequence"]
    end
    
    subgraph "Enhancement Tools"
        ESRGAN["Real-ESRGAN<br/>Super-Resolution"]
        RIFE_TOOL["RIFE<br/>Frame Interpolation"]
        STABLE_SR["Stable Diffusion<br/>Upscaling"]
    end
    
    subgraph "Export Formats"
        MP4["MP4 Export<br/>H.264/H.265"]
        GIF["GIF Export<br/>Optimized"]
        WEBM["WebM Export<br/>Web Optimized"]
    end
    
    subgraph "Quality Settings"
        BITRATE["Bitrate Control"]
        FPS_OUT["FPS Adjustment"]
        CODEC["Codec Selection"]
    end
    
    RAW --> FRAMES
    FRAMES --> ESRGAN
    FRAMES --> RIFE_TOOL
    ESRGAN --> STABLE_SR
    
    STABLE_SR --> MP4
    RIFE_TOOL --> GIF
    RAW --> WEBM
    
    BITRATE --> MP4
    FPS_OUT --> GIF
    CODEC --> WEBM
```

The system integrates with multiple enhancement tools accessible through the composite Gradio interface, allowing users to upscale resolution and interpolate frames for smoother playback.

Sources: [inference/gradio_composite_demo](), [README.md:368-373](), [tools/llm_flux_cogvideox]()

---

