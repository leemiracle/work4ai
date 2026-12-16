<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · page 4 Basic Usage · fetched 2026-11-19 -->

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

