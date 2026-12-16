<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 8 Technical Reference · fetched 2026-11-19 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/__init__.py](opensora/__init__.py)
- [opensora/dataset/transform.py](opensora/dataset/transform.py)
- [opensora/models/text_encoder/__init__.py](opensora/models/text_encoder/__init__.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed technical reference information for developers working with the Open-Sora-Plan codebase. It serves as a technical foundation for understanding the project structure, dependencies, utilities, and hardware optimizations used throughout the system.

For an overview of the architecture, see [Architecture](#2). For information on specific model components, see [Core Components](#3).

## 1. Project Configuration Overview

Open-Sora-Plan is built using Python with PyTorch as its primary framework. The project uses a standard Python package structure with dependencies defined in `pyproject.toml`.

### 1.1. Dependencies and Requirements

The project has extensive dependencies that can be categorized as follows:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        torch["torch (2.1.0)"]
        torchvision["torchvision (0.16.0)"]
        xformers["xformers (0.0.22.post7)"]
        diffusers["diffusers (0.30.2)"]
        transformers["transformers (4.44.2)"]
    end
    
    subgraph "Training and Optimization"
        accelerate["accelerate (0.34.0)"]
        deepspeed["deepspeed (0.12.6)"]
        wandb["wandb (0.16.3)"]
        tensorboard["tensorboard (2.14.0)"]
    end
    
    subgraph "Data Processing"
        decord["decord (0.6.0)"]
        av["av (11.0.0)"]
        cv["opencv-python (4.9.0.80)"]
        albumentations["albumentations (1.4.0)"]
        moviepy["moviepy (1.0.3)"]
    end
    
    subgraph "IO and Utilities"
        gradio["gradio (4.0.0)"]
        fastapi["fastapi (0.110.0)"]
        pydantic["pydantic (2.6.4)"]
        omegaconf["omegaconf (2.1.1)"]
    end
    
    Core["Core Project Code"] --> torch
    Core --> torchvision
    Core --> transformers
    Core --> diffusers
    Core --> xformers
    
    torch --> accelerate
    torch --> deepspeed
    
    Core --> wandb
    Core --> tensorboard
    
    Core --> decord
    Core --> av
    Core --> cv
    Core --> albumentations
    
    Core --> gradio
    Core --> fastapi
```

The project requires Python 3.8 or higher and has specific version requirements for each dependency as shown in the diagram above. The full dependency list can be found in [pyproject.toml:15-25]().

### 1.2. Development Dependencies

For development, the project uses:
- mypy (1.8.0) for static type checking [pyproject.toml:29]()

The project's configuration includes mypy settings for enforcing type checking:

```
[tool.mypy]
warn_return_any = true
warn_unused_configs = true
ignore_missing_imports = true
disallow_untyped_calls = true
check_untyped_defs = true
no_implicit_optional = true
```

Sources: [pyproject.toml:42-49]()

## 2. Supported Text Encoders

Open-Sora-Plan supports multiple text encoders for converting text prompts into embeddings that can be used by the diffusion model.

```mermaid
flowchart LR
    subgraph "Text Encoders"
        direction TB
        T5["T5Wrapper"] --> T5Models["- google/mt5-xl
                                    - google/mt5-xxl
                                    - google/umt5-xl
                                    - google/umt5-xxl
                                    - google/t5-v1_1-xl
                                    - DeepFloyd/t5-v1_1-xxl"]
        
        CLIP["CLIPWrapper"] --> CLIPModels["- openai/clip-vit-large-patch14
                                          - laion/CLIP-ViT-bigG-14-laion2B-39B-b160k"]
    end
    
    TE["text_encoder dictionary"] --> T5
    TE --> CLIP
    
    get_text_warpper["get_text_warpper()"] --> TE
```

The system supports two main families of text encoders:

1. **T5-based models** - These include various sizes of MT5, UMT5, and T5-v1_1 models
2. **CLIP-based models** - These include the standard CLIP model and LAION's BigG variant

The text encoder to use is selected through the `get_text_warpper()` function, which maps model names to the appropriate wrapper class.

Sources: [opensora/models/text_encoder/__init__.py:1-24]()

## 3. Core Utilities

The Open-Sora-Plan codebase includes extensive utility functions for training, distributed processing, gradient handling, and more.

### 3.1. Training Utilities

```mermaid
classDiagram
    class GradientUtils {
        +get_grad_norm(parameters, norm_type)
        +clip_grad_norm_(parameters, max_norm, norm_type, error_if_nonfinite, clip_grad)
    }
    
    class DistributedUtils {
        +setup_distributed(backend, port)
        +cleanup()
        +set_seed(seed, rank, device_specific)
    }
    
    class ModelUtils {
        +update_ema(ema_model, model, decay)
        +requires_grad(model, flag)
    }
    
    class LoggingUtils {
        +create_logger(logging_dir)
        +create_tensorboard(tensorboard_dir)
        +write_tensorboard(writer, *args)
        +monitor_npu_power()
        +get_npu_power()
    }
    
    class MiscUtils {
        +get_experiment_dir(root_dir, args)
        +get_precision(args)
        +collect_env()
        +explicit_uniform_sampling(T, n, rank, bsz, device)
    }
    
    class TextUtils {
        +text_preprocessing(text, support_Chinese)
        +clean_caption(caption, support_Chinese)
        +basic_clean(text)
    }
```

The training utilities include functions for:

1. **Gradient handling** - Functions to get gradient norms and clip gradients to prevent exploding gradients
2. **Distributed processing** - Setup for distributed training across multiple GPUs or nodes
3. **Model utilities** - EMA (Exponential Moving Average) updates for model parameters
4. **Logging** - Creating loggers and TensorBoard writers for tracking training progress
5. **Text processing** - Functions to clean and preprocess text prompts

Sources: [opensora/utils/utils.py:77-112](), [opensora/utils/utils.py:115-169](), [opensora/utils/utils.py:271-290](), [opensora/utils/utils.py:201-265](), [opensora/utils/utils.py:370-490]()

### 3.2. Distributed Training Support

```mermaid
flowchart TD
    subgraph "Distributed Training Initialization"
        setup_distributed["setup_distributed()"]
        SLURM["SLURM Environment Detection"]
        PyTorchDist["PyTorch Distributed Environment"]
        DistInit["dist.init_process_group()"]
    end
    
    subgraph "Training Loop Components"
        clip_grad_norm_["clip_grad_norm_()"]
        update_ema["update_ema()"]
        ExplicitSampling["explicit_uniform_sampling()"]
    end
    
    subgraph "Logging and Monitoring"
        create_logger["create_logger()"]
        create_tensorboard["create_tensorboard()"]
        monitor_npu_power["monitor_npu_power()"]
    end
    
    setup_distributed --> SLURM
    setup_distributed --> PyTorchDist
    SLURM --> DistInit
    PyTorchDist --> DistInit
    
    DistInit --> clip_grad_norm_
    DistInit --> ExplicitSampling
    
    clip_grad_norm_ --> update_ema
    
    DistInit --> create_logger
    DistInit --> create_tensorboard
    create_tensorboard --> monitor_npu_power
```

The system supports distributed training through PyTorch's Distributed Data Parallel (DDP). The setup process:

1. Detects whether running in a SLURM environment or using PyTorch's distributed launch
2. Sets appropriate environment variables for the master address and port
3. Initializes the process group with the specified backend (defaulting to NCCL)

Special handling is included for gradient operations in a distributed setting, with utilities to ensure consistent gradient clipping and EMA updates across all processes.

Sources: [opensora/utils/utils.py:311-344](), [opensora/utils/utils.py:115-169](), [opensora/utils/utils.py:271-282]()

## 4. Data Transformation Pipeline

The Open-Sora-Plan includes a comprehensive set of video transformation utilities to prepare data for the model.

```mermaid
flowchart LR
    subgraph "Basic Video Operations"
        crop["crop()"]
        resize["resize()"]
        center_crop["center_crop()"]
        hflip["hflip()"]
        to_tensor["to_tensor()"]
        normalize["normalize()"]
    end
    
    subgraph "Transform Classes"
        ToTensorVideo["ToTensorVideo"]
        NormalizeVideo["NormalizeVideo"]
        RandomHorizontalFlipVideo["RandomHorizontalFlipVideo"]
        CenterCropVideo["CenterCropVideo"]
        RandomCropVideo["RandomCropVideo"]
        UCFCenterCropVideo["UCFCenterCropVideo"]
        LongSideResizeVideo["LongSideResizeVideo"]
        CenterCropResizeVideo["CenterCropResizeVideo"]
    end
    
    subgraph "Temporal Sampling"
        TemporalRandomCrop["TemporalRandomCrop"]
        DynamicSampleDuration["DynamicSampleDuration"]
    end
    
    subgraph "Text Augmentation"
        text_preprocessing["text_preprocessing()"]
        add_masking_notice["add_masking_notice()"]
        add_aesthetic_notice_video["add_aesthetic_notice_video()"]
        add_webvid_watermark_notice["add_webvid_watermark_notice()"]
    end
    
    crop --> RandomCropVideo
    crop --> CenterCropVideo
    resize --> LongSideResizeVideo
    resize --> CenterCropResizeVideo
    center_crop --> CenterCropVideo
    center_crop --> UCFCenterCropVideo
    hflip --> RandomHorizontalFlipVideo
    to_tensor --> ToTensorVideo
    normalize --> NormalizeVideo
```

The transformation pipeline includes utilities for:

1. **Spatial transformations** - Cropping, resizing, and flipping video frames
2. **Temporal transformations** - Sampling frames from videos at random or specific intervals
3. **Normalization** - Converting pixel values to the appropriate range and normalizing by mean/std
4. **Text augmentation** - Adding notices about masking, watermarks, or aesthetic quality to captions

These transformations can be composed using PyTorch's transforms.Compose to create a complete preprocessing pipeline for training data.

Sources: [opensora/dataset/transform.py:12-51](), [opensora/dataset/transform.py:219-501](), [opensora/dataset/transform.py:602-636](), [opensora/dataset/transform.py:638-785]()

## 5. Hardware and Performance Optimization

Open-Sora-Plan includes optimizations for different hardware platforms and techniques to improve memory efficiency and training speed.

```mermaid
flowchart TD
    subgraph "Hardware Support"
        GPU["CUDA GPUs"]
        NPU["Huawei NPUs"]
    end
    
    subgraph "Memory Optimizations"
        GradientCheckpointing["gradient_checkpointing"]
        MixedPrecision["mixed_precision (fp16/bf16)"]
        Compile["torch.compile()"]
    end
    
    subgraph "Distributed Training"
        DDP["DistributedDataParallel"]
        DeepSpeed["DeepSpeed Integration"]
    end
    
    subgraph "Performance Monitoring"
        Tensorboard["TensorBoard"]
        WandB["Weights & Biases"]
        NPUMonitor["NPU Power Monitoring"]
    end
    
    GPU --> DDP
    NPU --> DDP
    
    DDP --> DeepSpeed
    
    GPU --> MixedPrecision
    NPU --> MixedPrecision
    
    MixedPrecision --> get_precision["get_precision()"]
    
    DDP --> WandB
    DDP --> Tensorboard
    
    NPU --> NPUMonitor
    NPUMonitor --> WandB
```

Key optimizations and hardware support features include:

1. **Mixed precision training** - Support for FP16 and BF16 to reduce memory usage and increase speed
2. **Gradient checkpointing** - Trades computation for memory by recomputing intermediate activations
3. **torch.compile support** - Uses PyTorch 2.0's compilation for faster training
4. **NPU monitoring** - Special support for monitoring Huawei NPU power consumption
5. **DeepSpeed integration** - Advanced distributed training optimizations

The system detects and configures the appropriate precision based on the arguments provided, with the `get_precision()` function mapping string arguments to PyTorch dtype values.

Sources: [opensora/utils/utils.py:188-195](), [opensora/utils/utils.py:240-265](), [opensora/utils/utils.py:172-186]()

## 6. Command-line Configuration

The system uses command-line arguments extensively for configuration, with utilities to process these arguments and create appropriate experiment directories and setup.

```mermaid
flowchart LR
    subgraph "Command Arguments"
        attention_mode["attention_mode"]
        gradient_checkpointing["gradient_checkpointing"]
        mixed_precision["mixed_precision"]
        max_image_size["max_image_size"]
        use_compile["use_compile"]
    end
    
    subgraph "Configuration Functions"
        get_experiment_dir["get_experiment_dir()"]
        get_precision["get_precision()"]
    end
    
    subgraph "Directory Structure"
        ExperimentDir["Experiment Directory"]
        LoggingDir["Logging Directory"]
        TensorboardDir["Tensorboard Directory"]
    end
    
    attention_mode --> get_experiment_dir
    gradient_checkpointing --> get_experiment_dir
    mixed_precision --> get_experiment_dir
    max_image_size --> get_experiment_dir
    use_compile --> get_experiment_dir
    
    mixed_precision --> get_precision
    
    get_experiment_dir --> ExperimentDir
    ExperimentDir --> LoggingDir
    ExperimentDir --> TensorboardDir
    
    get_precision --> model["Model Configuration"]
```

The `get_experiment_dir()` function creates a directory name based on the provided arguments, appending suffixes to indicate which optimizations are enabled. This helps keep track of different experimental configurations during development.

The `get_precision()` function maps string precision arguments to PyTorch dtype values:
- "bf16" → torch.bfloat16
- "fp16" → torch.float16
- others → torch.float32

Sources: [opensora/utils/utils.py:172-195]()

## 7. Summary

This Technical Reference provides developers with the essential information needed to understand and work with the Open-Sora-Plan codebase. The project follows standard Python package practices while incorporating advanced PyTorch-based training and distributed computing techniques.

For more detailed information on specific components:
- See [Project Configuration](#8.1) for details on dependencies and project structure
- See [Training Utilities](#8.2) for more information on utility functions used in training
- See [Hardware Support](#8.3) for details on GPU and NPU support

Sources: [pyproject.toml:1-49](), [opensora/utils/utils.py:1-501](), [opensora/models/text_encoder/__init__.py:1-24](), [opensora/dataset/transform.py:1-896]()

---

