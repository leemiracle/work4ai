<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/distrifuser · page 4 Usage Guide · fetched 2026-11-22 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This guide provides detailed instructions on how to use DistriFusion for distributed parallel inference of high-resolution diffusion models. It covers basic usage, configuration options, generating images, benchmarking, and advanced settings. For installation instructions, see [Installation and Setup](#1.1), and for a quick introduction, see [Quick Start Guide](#1.2).

## Basic Usage Pattern

DistriFusion follows a straightforward pattern for distributed inference:

```mermaid
graph TD
    A["Create DistriConfig"] --> B["Initialize Pipeline"]
    B --> C["Run Pipeline with Prompt"]
    C --> D["Save Generated Image"]
    
    subgraph "Configuration"
        A --> A1["Set Image Dimensions"]
        A --> A2["Choose Parallelism Strategy"]
        A --> A3["Configure Synchronization Mode"]
        A --> A4["Set Performance Options"]
    end
    
    subgraph "Execution"
        C --> C1["Distribute Computation"]
        C --> C2["Exchange Boundary Information"]
        C --> C3["Combine Results"]
    end
```

The minimal code required to use DistriFusion is:

```python
import torch
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Create configuration
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# Initialize pipeline
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Generate image
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# Save the image (only on rank 0)
if distri_config.rank == 0:
    image.save("astronaut.png")
```

Sources: [scripts/sdxl_example.py:1-20]()

## Running with Multiple GPUs

To run DistriFusion with multiple GPUs, use `torchrun`:

```bash
torchrun --nproc_per_node=N_GPUS scripts/sdxl_example.py
```

Where `N_GPUS` is the number of GPUs you want to use. DistriFusion will automatically distribute the computation across all available GPUs based on your configuration.

Sources: [README.md:105-107]()

## Configuration Options

The `DistriConfig` class controls how DistriFusion distributes computation across GPUs. Here's a diagram showing the relationship between configuration parameters and system components:

```mermaid
classDiagram
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +sync_mode: str
        +split_batch: bool
        +warmup_steps: int
        +use_cuda_graph: bool
        +split_scheme: str
        +mode: str
    }
    
    DistriConfig --> "DistriSDXLPipeline"
    DistriConfig --> "DistriSDPipeline"
    
    class ParallelismStrategy {
        <<enumeration>>
        patch
        tensor
        naive_patch
    }
    
    class SyncMode {
        <<enumeration>>
        separate_gn
        stale_gn
        corrected_async_gn
        sync_gn
        full_sync
        no_sync
    }
    
    class SplitScheme {
        <<enumeration>>
        row
        col
        alternate
    }
    
    DistriConfig --> ParallelismStrategy
    DistriConfig --> SyncMode
    DistriConfig --> SplitScheme
```

### Core Configuration Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `height` | Height of generated image | Required | Integer (pixels) |
| `width` | Width of generated image | Required | Integer (pixels) |
| `parallelism` | Parallelism strategy | "patch" | "patch", "tensor", "naive_patch" |
| `sync_mode` | GroupNorm synchronization mode | "corrected_async_gn" | "separate_gn", "stale_gn", "corrected_async_gn", "sync_gn", "full_sync", "no_sync" |
| `split_batch` | Split batch for classifier-free guidance | True | True, False |
| `warmup_steps` | Number of additional warmup steps | 4 | Integer |
| `use_cuda_graph` | Use CUDA graph optimization | True | True, False |
| `split_scheme` | Split scheme for naive patch | "alternate" | "row", "col", "alternate" |

For more details on parallelism strategies, see [Parallelism Strategies](#3), and for performance optimization, see [Performance Optimization](#5).

Sources: [scripts/generate_coco.py:13-53](), [scripts/run_sdxl.py:13-71]()

## Generating Images

### Basic Image Generation

The simplest way to generate images is to use the pipeline directly with a prompt:

```python
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]
```

Sources: [scripts/sdxl_example.py:14-18]()

### Advanced Image Generation Options

For more control over the generation process, you can specify additional parameters:

```python
image = pipeline(
    prompt=prompt,
    generator=torch.Generator(device="cuda").manual_seed(seed),
    num_inference_steps=50,  # Number of denoising steps
    guidance_scale=5.0,      # Classifier-free guidance scale
).images[0]
```

Sources: [scripts/generate_coco.py:122-127]()

### Choosing a Diffusion Scheduler

DistriFusion supports different diffusion schedulers:

```python
from diffusers import DDIMScheduler, DPMSolverMultistepScheduler, EulerDiscreteScheduler

# Load a specific scheduler
if args.scheduler == "euler":
    scheduler = EulerDiscreteScheduler.from_pretrained(pretrained_model_name_or_path, subfolder="scheduler")
elif args.scheduler == "dpm-solver":
    scheduler = DPMSolverMultistepScheduler.from_pretrained(pretrained_model_name_or_path, subfolder="scheduler")
elif args.scheduler == "ddim":
    scheduler = DDIMScheduler.from_pretrained(pretrained_model_name_or_path, subfolder="scheduler")

# Initialize pipeline with the chosen scheduler
pipeline = DistriSDXLPipeline.from_pretrained(
    pretrained_model_name_or_path=pretrained_model_name_or_path,
    distri_config=distri_config,
    variant="fp16",
    use_safetensors=True,
    scheduler=scheduler,
)
```

Sources: [scripts/generate_coco.py:79-93](), [scripts/run_sdxl.py:96-111]()

## Parallelism and Execution Flow

DistriFusion offers three parallelism strategies with different trade-offs:

```mermaid
graph TD
    subgraph "Parallelism Strategies"
        PP["Patch Parallelism (Default)"] --- PPD["Divides image into patches<br>with boundary communication"]
        TP["Tensor Parallelism"] --- TPD["Splits model layers across GPUs"]
        NP["Naive Patch"] --- NPD["Simple patch division<br>without communication"]
    end
    
    subgraph "Execution Flow"
        Init["Initialize Latents"] --> Step["Denoising Steps"]
        Step --> Decode["Decode to Image"]
        
        Step --> FirstStep["First Step"]
        Step --> SubsequentSteps["Subsequent Steps"]
        
        FirstStep --> SyncComm["Synchronous Communication"]
        SubsequentSteps --> AsyncComm["Asynchronous Communication"]
    end
```

### Distributed Execution Process

This diagram illustrates how DistriFusion processes an image across multiple GPUs:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Pipeline as "DistriSDXLPipeline"
    participant UNet as "UNet2DConditionModel"
    participant GPU1 as "GPU 1"
    participant GPU2 as "GPU 2"
    
    User->>Pipeline: pipeline(prompt, guidance_scale, steps)
    Pipeline->>Pipeline: Initialize latents
    
    loop For each denoising step
        Pipeline->>UNet: Forward pass
        
        alt First Step (with warmup)
            UNet->>GPU1: Process patch 1
            UNet->>GPU2: Process patch 2
            GPU1->>GPU2: Sync boundary (synchronous)
            GPU2->>GPU1: Sync boundary (synchronous)
        else Subsequent Steps
            par Async Communication
                GPU1->>GPU2: Send boundary data (async)
                GPU2->>GPU1: Send boundary data (async)
            and Computation
                GPU1->>GPU1: Process patch 1
                GPU2->>GPU2: Process patch 2
            end
        end
        
        UNet->>Pipeline: Return denoised latent
        Pipeline->>Pipeline: Update latent with scheduler
    end
    
    Pipeline->>Pipeline: Decode latent to image
    Pipeline->>User: Return generated image
```

The key innovation of DistriFusion is its two-phase communication strategy:
1. **First step**: Synchronous communication to establish global context
2. **Subsequent steps**: Asynchronous communication to hide latency behind computation

For more details on parallelism strategies, see [Parallelism Strategies](#3).

Sources: [README.md:21-23]()

## Benchmarking and Evaluation

DistriFusion provides tools for benchmarking latency and evaluating image quality.

### Latency Measurement

Use `run_sdxl.py` with the benchmark mode:

```bash
torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --output_type latent
```

Key benchmarking parameters:
- `--warmup_times`: Number of warmup runs (default: 5)
- `--test_times`: Number of test runs (default: 20)
- `--ignore_ratio`: Portion of fastest/slowest runs to ignore (default: 0.2)

Sources: [scripts/run_sdxl.py:124-153]()

### Image Quality Evaluation

For quality evaluation, first generate images on COCO captions:

```bash
torchrun --nproc_per_node=N_GPUS scripts/generate_coco.py
```

Then compute quality metrics with:

```bash
python scripts/compute_metrics.py --input_root0 BASELINE_IMAGES --input_root1 GENERATED_IMAGES
```

This will calculate PSNR, LPIPS, and FID scores between the two sets of images.

Sources: [README.md:122-144]()

## Advanced Configuration

### Optimizing for Speed vs. Quality

For highest quality:
- Use `--sync_mode sync_gn` for fully synchronized GroupNorm
- Use patch parallelism (`--parallelism patch`)
- Increase warmup steps (`--warmup_steps`)

For best performance:
- Use corrected asynchronous GroupNorm (`--sync_mode corrected_async_gn`)
- Enable CUDA graph (default, or specify `--use_cuda_graph`)
- Use `--output_type latent` for benchmarking

Sources: [scripts/generate_coco.py:22-48](), [scripts/run_sdxl.py:34-60]()

### Different Synchronization Modes

DistriFusion offers several synchronization modes for GroupNorm operations:

| Mode | Description | When to Use |
|------|-------------|------------|
| `corrected_async_gn` | Corrected asynchronous GroupNorm (default) | Best balance of quality and performance |
| `separate_gn` | Separate GroupNorm for each patch | High performance, potential quality loss |
| `stale_gn` | Uses stale statistics from previous step | Fast but may reduce quality |
| `sync_gn` | Synchronous GroupNorm | High quality, slower performance |
| `full_sync` | Full synchronization | Highest quality, slowest performance |
| `no_sync` | No synchronization | Fastest, lowest quality |

For more details on performance optimization, see [Performance Optimization](#5).

Sources: [scripts/generate_coco.py:26-33](), [scripts/run_sdxl.py:39-45]()

## Debugging and Logging

DistriFusion inherits the progress bar from Hugging Face diffusers. You can control its display:

```python
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
```

This ensures that only the main process (rank 0) displays the progress bar, preventing multiple progress bars from being shown when using multiple GPUs.

Sources: [scripts/sdxl_example.py:14]()

## Integration with Other Models

DistriFusion currently supports:
- Stable Diffusion XL (SDXL) via `DistriSDXLPipeline`
- Stable Diffusion 1.4/2.0 via `DistriSDPipeline`

For specific details on each pipeline, see [Pipeline System](#2.1).

Sources: [README.md:110-111]()

---

