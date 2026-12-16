<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/FramePack · page 4 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_gradio.py](demo_gradio.py)
- [demo_gradio_f1.py](demo_gradio_f1.py)

</details>



This document provides comprehensive instructions for using FramePack to generate videos from images through the web interface. It covers both the standard FramePack and FramePack-F1 variants, parameter configuration, and optimization strategies for different hardware configurations.

For technical details about the underlying architecture, see [Architecture](#2). For installation instructions, see [Installation & Setup](#3). For advanced optimization techniques, see [Advanced Topics](#6).

## Interface Overview

FramePack provides two web-based interfaces accessible through Gradio:

| Interface | Model | Purpose |
|-----------|-------|---------|
| `demo_gradio.py` | `lllyasviel/FramePackI2V_HY` | Standard FramePack with inverted sampling |
| `demo_gradio_f1.py` | `lllyasviel/FramePack_F1_I2V_HY_20250503` | FramePack-F1 variant with forward sampling |

Both interfaces share the same core functionality but use different sampling strategies and model checkpoints.

**Interface Architecture**

```mermaid
graph TB
    subgraph "Web Interface Layer"
        GradioUI["Gradio Interface<br/>demo_gradio.py / demo_gradio_f1.py"]
        InputControls["Input Controls<br/>Image Upload + Parameters"]
        ProgressDisplay["Progress Display<br/>Real-time feedback"]
    end
    
    subgraph "Processing Pipeline"
        WorkerFunction["worker() function<br/>Main processing loop"]
        AsyncStream["AsyncStream<br/>thread_utils.py"]
        ProcessFunction["process() function<br/>UI coordination"]
    end
    
    subgraph "Generation Components"
        TextEncoding["Text Encoding<br/>LlamaModel + CLIPTextModel"]
        ImageProcessing["Image Processing<br/>VAE + CLIP Vision"]
        SamplingLoop["Sampling Loop<br/>Progressive sections"]
    end
    
    GradioUI --> InputControls
    GradioUI --> ProgressDisplay
    InputControls --> ProcessFunction
    ProcessFunction --> AsyncStream
    AsyncStream --> WorkerFunction
    WorkerFunction --> TextEncoding
    WorkerFunction --> ImageProcessing
    WorkerFunction --> SamplingLoop
    SamplingLoop --> ProgressDisplay
```

Sources: [demo_gradio.py:358-409](), [demo_gradio_f1.py:340-390]()

## Basic Workflow

The video generation process follows a consistent pattern across both interfaces:

**Generation Pipeline Flow**

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant ProcessFunc as "process()"
    participant WorkerFunc as "worker()"
    participant Models as "AI Models"
    
    User->>GradioUI: Upload image + set parameters
    User->>GradioUI: Click "Start Generation"
    GradioUI->>ProcessFunc: Call process() with inputs
    ProcessFunc->>WorkerFunc: Launch async worker()
    
    WorkerFunc->>Models: Text encoding (LLaMA + CLIP)
    WorkerFunc->>Models: Image processing (VAE + CLIP Vision)
    
    loop Progressive Sections
        WorkerFunc->>Models: Generate latent section
        WorkerFunc->>GradioUI: Update progress with preview
        WorkerFunc->>Models: Decode to video frames
        WorkerFunc->>GradioUI: Output intermediate MP4
    end
    
    WorkerFunc->>GradioUI: Final video output
    GradioUI->>User: Display completed video
```

Sources: [demo_gradio.py:318-344](), [demo_gradio.py:102-316]()

### Step-by-Step Usage

1. **Image Input**: Upload an input image using the `gr.Image` component [demo_gradio.py:363]()
2. **Prompt Configuration**: Enter a text prompt describing the desired motion [demo_gradio.py:364]()
3. **Parameter Adjustment**: Configure generation parameters (see [Parameters & Settings](#4.2))
4. **Generation Start**: Click "Start Generation" to begin processing [demo_gradio.py:369]()
5. **Progress Monitoring**: Watch real-time progress updates and latent previews [demo_gradio.py:391-395]()
6. **Output Review**: Download the generated MP4 video from the interface [demo_gradio.py:392]()

## Core Parameters

The interface exposes several critical parameters that control the generation process:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `total_second_length` | Slider | 1-120 | 5 | Video duration in seconds |
| `steps` | Slider | 1-100 | 25 | Diffusion sampling steps |
| `gs` (Distilled CFG Scale) | Slider | 1.0-32.0 | 10.0 | Guidance strength |
| `seed` | Number | Any integer | 31337 | Random seed for reproducibility |
| `use_teacache` | Checkbox | True/False | True | Enable TeaCache optimization |
| `gpu_memory_preservation` | Slider | 6-128 | 6 | Reserved GPU memory (GB) |
| `mp4_crf` | Slider | 0-100 | 16 | Video compression quality |

**Parameter Processing Flow**

```mermaid
graph TB
    subgraph "Input Parameters"
        TotalLength["total_second_length<br/>Video duration"]
        WindowSize["latent_window_size<br/>Section size (hidden)"]
        Steps["steps<br/>Sampling iterations"]
        TeaCache["use_teacache<br/>Optimization toggle"]
    end
    
    subgraph "Computed Values"
        TotalSections["total_latent_sections<br/>(duration * 30) / (window * 4)"]
        NumFrames["num_frames<br/>window * 4 - 3"]
        LatentPaddings["latent_paddings<br/>Section sequence"]
    end
    
    subgraph "Processing Logic"
        SectionLoop["Section Processing Loop<br/>worker() main logic"]
        MemoryMgmt["Memory Management<br/>High/Low VRAM modes"]
        TeaCacheInit["TeaCache Initialization<br/>transformer.initialize_teacache()"]
    end
    
    TotalLength --> TotalSections
    WindowSize --> TotalSections
    WindowSize --> NumFrames
    TotalSections --> LatentPaddings
    
    TotalSections --> SectionLoop
    TeaCache --> TeaCacheInit
    Steps --> TeaCacheInit
    
    SectionLoop --> MemoryMgmt
```

Sources: [demo_gradio.py:104-105](), [demo_gradio.py:181](), [demo_gradio.py:187-194]()

### Hidden Parameters

Several parameters are hidden from the user interface but can be modified by advanced users:

- `latent_window_size`: Fixed at 9, controls section size [demo_gradio.py:379]()
- `cfg`: CFG scale, fixed at 1.0 [demo_gradio.py:382]()
- `rs`: CFG rescale, fixed at 0.0 [demo_gradio.py:384]()
- `n_prompt`: Negative prompt, unused [demo_gradio.py:375]()

## Memory Management Modes

FramePack automatically detects available GPU memory and operates in two distinct modes:

**Memory Mode Detection**

```mermaid
graph TD
    MemCheck["get_cuda_free_memory_gb(gpu)<br/>Check available VRAM"]
    
    HighVRAM{"free_mem_gb > 60"}
    
    subgraph "High-VRAM Mode (>60GB)"
        LoadAll["Load all models to GPU<br/>text_encoder.to(gpu)<br/>vae.to(gpu)<br/>transformer.to(gpu)"]
        NoSwapping["No dynamic swapping<br/>Best performance"]
    end
    
    subgraph "Low-VRAM Mode (≤60GB)"
        DynamicSwap["DynamicSwapInstaller.install_model()<br/>Enable CPU↔GPU swapping"]
        VAEOptim["vae.enable_slicing()<br/>vae.enable_tiling()"]
        SeqLoading["Sequential model loading<br/>load_model_as_complete()"]
    end
    
    MemCheck --> HighVRAM
    HighVRAM -->|Yes| LoadAll
    HighVRAM -->|No| DynamicSwap
    
    LoadAll --> NoSwapping
    DynamicSwap --> VAEOptim
    DynamicSwap --> SeqLoading
```

Sources: [demo_gradio.py:43-47](), [demo_gradio.py:66-94]()

### Low-VRAM Optimizations

For systems with limited GPU memory, FramePack implements several optimization strategies:

1. **Dynamic Model Swapping**: Using `DynamicSwapInstaller` for CPU↔GPU model transfers [demo_gradio.py:86-88]()
2. **VAE Memory Optimization**: Enabling slicing and tiling to reduce memory usage [demo_gradio.py:67-68]()
3. **Sequential Loading**: Loading models only when needed using `load_model_as_complete()` [demo_gradio.py:154]()
4. **Memory Preservation**: Configurable memory reservation via `gpu_memory_preservation` parameter [demo_gradio.py:216]()

## Progressive Generation Process

FramePack's core innovation is progressive video generation, processing videos in sections rather than all at once:

**Progressive Section Processing (Standard FramePack)**

```mermaid
graph TB
    subgraph "Section Planning"
        CalcSections["Calculate total_latent_sections<br/>(duration * 30) / (window * 4)"]
        GenPaddings["Generate latent_paddings<br/>Reverse sequence [3,2,2,...,1,0]"]
    end
    
    subgraph "Per-Section Processing"
        SetupIndices["Setup tensor indices<br/>clean_latent_indices, latent_indices"]
        LoadModels["Load models to GPU<br/>Memory management"]
        SampleSection["sample_hunyuan()<br/>Generate latent section"]
        DecodeSection["VAE decode<br/>Convert latents to pixels"]
        AppendVideo["soft_append_bcthw()<br/>Merge with existing frames"]
    end
    
    subgraph "Output Management"
        SaveMP4["save_bcthw_as_mp4()<br/>Write intermediate video"]
        UpdateProgress["Update UI progress<br/>Real-time feedback"]
    end
    
    CalcSections --> GenPaddings
    GenPaddings --> SetupIndices
    
    SetupIndices --> LoadModels
    LoadModels --> SampleSection
    SampleSection --> DecodeSection
    DecodeSection --> AppendVideo
    AppendVideo --> SaveMP4
    SaveMP4 --> UpdateProgress
```

Sources: [demo_gradio.py:187-194](), [demo_gradio.py:196-305]()

### Section Indexing System

The progressive generation uses a sophisticated indexing system to manage overlapping frames:

```python
# From demo_gradio.py:206-208
indices = torch.arange(0, sum([1, latent_padding_size, latent_window_size, 1, 2, 16])).unsqueeze(0)
clean_latent_indices_pre, blank_indices, latent_indices, clean_latent_indices_post, clean_latent_2x_indices, clean_latent_4x_indices = indices.split([1, latent_padding_size, latent_window_size, 1, 2, 16], dim=1)
```

This creates overlapping sections that ensure temporal coherence between generated segments.

## TeaCache Optimization

TeaCache is FramePack's performance optimization system that skips redundant computations:

**TeaCache Integration**

```mermaid
graph TB
    subgraph "TeaCache Control"
        CheckboxUI["use_teacache checkbox<br/>User toggle"]
        InitTeaCache["transformer.initialize_teacache()<br/>Setup optimization"]
    end
    
    subgraph "Optimization Logic"
        EnabledPath["enable_teacache=True<br/>num_steps=steps"]
        DisabledPath["enable_teacache=False<br/>Full computation"]
    end
    
    subgraph "Performance Impact"
        SpeedGain["~1.5s vs 2.5s per frame<br/>Significant speedup"]
        QualityTrade["Slight quality reduction<br/>Especially hands/fingers"]
    end
    
    CheckboxUI --> InitTeaCache
    InitTeaCache --> EnabledPath
    InitTeaCache --> DisabledPath
    
    EnabledPath --> SpeedGain
    EnabledPath --> QualityTrade
    DisabledPath --> QualityTrade
```

Sources: [demo_gradio.py:218-221](), [demo_gradio.py:373]()

### TeaCache Usage Guidelines

- **Enable TeaCache** for faster generation when quality requirements are moderate
- **Disable TeaCache** for highest quality output, especially for scenes with detailed hand movements
- TeaCache provides approximately 40% speed improvement with minimal quality impact for most scenes

## Real-Time Progress Feedback

FramePack provides comprehensive progress monitoring through the `AsyncStream` system:

**Progress Update Flow**

```mermaid
graph TB
    subgraph "Worker Thread"
        GenerationStep["Generation step<br/>Sampling iteration"]
        CallbackFunc["callback(d)<br/>Progress callback"]
        PreviewGen["vae_decode_fake()<br/>Generate preview"]
    end
    
    subgraph "Stream Communication"
        OutputQueue["stream.output_queue<br/>Thread-safe queue"]
        ProgressPush["push('progress', data)<br/>Send update"]
    end
    
    subgraph "UI Updates"
        ProgressBar["Progress bar HTML<br/>make_progress_bar_html()"]
        PreviewImage["Latent preview image<br/>Real-time visual"]
        StatusText["Status description<br/>Frame count, duration"]
    end
    
    GenerationStep --> CallbackFunc
    CallbackFunc --> PreviewGen
    PreviewGen --> ProgressPush
    ProgressPush --> OutputQueue
    
    OutputQueue --> ProgressBar
    OutputQueue --> PreviewImage
    OutputQueue --> StatusText
```

Sources: [demo_gradio.py:223-239](), [demo_gradio.py:337-339]()

### Progress Information

The interface displays several types of real-time information:

1. **Sampling Progress**: Current step out of total steps [demo_gradio.py:235-236]()
2. **Frame Count**: Total generated frames and video duration [demo_gradio.py:237]()
3. **Visual Preview**: Decoded latent preview showing current generation [demo_gradio.py:224-228]()
4. **Section Status**: Which section is currently being processed [demo_gradio.py:204]()

## Command Line Options

Both interfaces support command line arguments for deployment configuration:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--share` | Flag | False | Enable Gradio sharing |
| `--server` | String | '0.0.0.0' | Server bind address |
| `--port` | Integer | None | Server port |
| `--inbrowser` | Flag | False | Auto-open browser |

**Recommended Configurations**:
- **Windows Desktop**: `--server 127.0.0.1 --inbrowser`
- **Linux Server**: `--server 127.0.0.1` or default
- **Remote Access**: `--share` for temporary public access

Sources: [demo_gradio.py:31-40](), [demo_gradio.py:404-409]()

## Output Management

Generated videos are automatically saved to the `./outputs/` directory with timestamped filenames:

```python
# From demo_gradio.py:107, 296
job_id = generate_timestamp()
output_filename = os.path.join(outputs_folder, f'{job_id}_{total_generated_latent_frames}.mp4')
```

The system generates intermediate outputs during processing, allowing users to see partial results as generation progresses. Final videos are saved at 30 FPS with configurable compression via the `mp4_crf` parameter.

Sources: [demo_gradio.py:98-99](), [demo_gradio.py:296-298](), [demo_gradio.py:388]()

---

