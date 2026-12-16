<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-Video · page 3 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)

</details>



This document provides a comprehensive overview of using the LTX-Video system for video generation. It covers the primary usage methods, core concepts, and configuration options. For detailed information on specific topics, refer to the subsections: [Inference Script](#3.1), [Configuration Files](#3.2), [Prompt Enhancement](#3.3), [Conditioning Types](#3.4), and [Integration Options](#3.5).

## Entry Points and Usage Methods

LTX-Video provides several entry points for video generation, each targeting different use cases and technical requirements:

#### Primary Entry Points in Code

```mermaid
flowchart TD
    subgraph "Entry Points"
        InferenceScript["inference.py\n(main CLI entry)"]
        InferFunction["ltx_video.inference.infer()\n(Python API)"]
        LTXPipeline["LTXVideoPipeline\n(Direct pipeline usage)"]
        MultiScalePipeline["LTXMultiScalePipeline\n(Multi-scale generation)"]
    end

    subgraph "Configuration"
        InferenceConfig["InferenceConfig\n(dataclass)"]
        HfArgumentParser["HfArgumentParser\n(CLI argument parsing)"]
        YAMLConfigs["YAML Configuration Files\n(pipeline configs)"]
    end

    subgraph "Integration Interfaces"
        ComfyUINodes["ComfyUI-LTXVideo\n(Node-based interface)"]
        DiffusersIntegration["diffusers.LTXVideoPipeline\n(HuggingFace integration)"]
    end

    InferenceScript --> HfArgumentParser
    HfArgumentParser --> InferenceConfig
    InferenceConfig --> InferFunction
    InferFunction --> LTXPipeline
    InferFunction --> MultiScalePipeline
    
    YAMLConfigs --> InferenceConfig
    ComfyUINodes --> LTXPipeline
    DiffusersIntegration --> LTXPipeline
```

Sources: [inference.py:1-13](). [ltx_video/inference.py](). [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/pipelines/pipeline_ltx_multi_scale.py]()

## Core Generation Modes

The system supports four primary generation modes, each implemented through different conditioning patterns:

| Mode | Description | Key Classes | Configuration |
|------|-------------|-------------|---------------|
| **Text-to-Video** | Generate from text prompts only | `LTXVideoPipeline` | No conditioning items |
| **Image-to-Video** | Generate from image + text | `ConditioningItem` | Single image at frame 0 |
| **Video Extension** | Extend existing videos | `ConditioningItem` | Video segment at target frame |
| **Multi-Conditioning** | Multiple keyframes/segments | `List[ConditioningItem]` | Multiple conditioning items |

Sources: [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/inference.py]()

## Command Line Interface Overview

The primary interface for LTX-Video is the `inference.py` script, which provides a command-line wrapper around the core generation system. The script uses `HfArgumentParser` to process arguments into an `InferenceConfig` dataclass.

#### Basic Usage Pattern

```bash
python inference.py --ckpt_path 'PATH_TO_CHECKPOINT' --prompt "Your detailed prompt here" [OPTIONS]
```

#### Key Command Line Arguments

```mermaid
graph TD
    subgraph "InferenceConfig Fields"
        ckpt_path["ckpt_path\n(model checkpoint)"]
        prompt["prompt\n(text description)"]
        conditioning_media_paths["conditioning_media_paths\n(image/video paths)"]
        conditioning_start_frames["conditioning_start_frames\n(frame positions)"]
        height["height (default: 704)"]
        width["width (default: 1216)"]
        num_frames["num_frames (default: 121)"]
        num_inference_steps["num_inference_steps (default: 40)"]
        guidance_scale["guidance_scale (default: 3.0)"]
        seed["seed (default: 171198)"]
    end

    subgraph "Processing Functions"
        HfArgumentParser --> InferenceConfig
        InferenceConfig --> infer_function["infer() function"]
        infer_function --> create_pipeline["create_ltx_video_pipeline()"]
        create_pipeline --> LTXVideoPipeline
    end

    ckpt_path --> create_pipeline
    prompt --> LTXVideoPipeline
    conditioning_media_paths --> prepare_conditioning["prepare_conditioning()"]
    conditioning_start_frames --> prepare_conditioning
    prepare_conditioning --> LTXVideoPipeline
```

For detailed command-line usage examples and parameter descriptions, see [Inference Script](#3.1).

Sources: [inference.py:1-13](). [ltx_video/inference.py]()

## Pipeline Execution Flow

The system follows a structured pipeline execution flow that transforms user input into generated video output:

#### High-Level Pipeline Flow

```mermaid
sequenceDiagram
    participant CLI as "inference.py"
    participant Config as "InferenceConfig"
    participant InferFunc as "infer()"
    participant Pipeline as "LTXVideoPipeline"
    participant Components as "Model Components"

    CLI->>Config: "HfArgumentParser.parse_args_into_dataclasses()"
    Config->>InferFunc: "infer(config)"
    InferFunc->>Pipeline: "create_ltx_video_pipeline()"
    Pipeline->>Components: "Load T5EncoderModel, Transformer3DModel, CausalVideoAutoencoder, RectifiedFlowScheduler"
    InferFunc->>Pipeline: "pipeline.__call__()"
    Pipeline->>InferFunc: "Generated video frames"
    InferFunc->>CLI: "Save output video"
```

#### Core Pipeline Components

```mermaid
graph TD
    subgraph "Pipeline Creation"
        create_ltx_video_pipeline["create_ltx_video_pipeline()"]
        LTXVideoPipeline["LTXVideoPipeline"]
        LTXMultiScalePipeline["LTXMultiScalePipeline"]
    end

    subgraph "Model Components"
        T5EncoderModel["T5EncoderModel\n(text encoding)"]
        Transformer3DModel["Transformer3DModel\n(video generation)"]
        CausalVideoAutoencoder["CausalVideoAutoencoder\n(VAE encode/decode)"]
        RectifiedFlowScheduler["RectifiedFlowScheduler\n(timestep scheduling)"]
    end

    subgraph "Processing Functions"
        prepare_conditioning["prepare_conditioning()\n(media preprocessing)"]
        ConditioningItem["ConditioningItem\n(conditioning data structure)"]
    end

    create_ltx_video_pipeline --> LTXVideoPipeline
    create_ltx_video_pipeline --> LTXMultiScalePipeline
    LTXVideoPipeline --> T5EncoderModel
    LTXVideoPipeline --> Transformer3DModel
    LTXVideoPipeline --> CausalVideoAutoencoder
    LTXVideoPipeline --> RectifiedFlowScheduler
    prepare_conditioning --> ConditioningItem
    ConditioningItem --> LTXVideoPipeline
```

The complete pipeline workflow is detailed in [Pipeline Overview](#2.1).

Sources: [inference.py:6-9](). [ltx_video/inference.py](). [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/pipelines/pipeline_ltx_multi_scale.py]()

## Configuration System

LTX-Video uses a comprehensive configuration system based on the `InferenceConfig` dataclass, which can be populated through command-line arguments, YAML files, or direct Python instantiation.

#### Configuration Architecture

```mermaid
graph TD
    subgraph "Configuration Sources"
        CLI["Command Line Args\n(inference.py)"]
        YAML["YAML Config Files\n(pipeline configurations)"]
        Python["Direct Python\n(InferenceConfig instantiation)"]
    end

    subgraph "Configuration Processing"
        HfArgumentParser["HfArgumentParser\n(transforms CLI args)"]
        InferenceConfig["InferenceConfig\n(dataclass)"]
        Validation["Configuration Validation\n(field validation)"]
    end

    subgraph "Configuration Categories"
        ModelConfig["Model Configuration\n(ckpt_path, precision)"]
        GenerationConfig["Generation Configuration\n(num_inference_steps, guidance_scale)"]
        MediaConfig["Media Configuration\n(height, width, num_frames)"]
        ConditioningConfig["Conditioning Configuration\n(conditioning_media_paths, conditioning_start_frames)"]
        PerformanceConfig["Performance Configuration\n(device, offload_to_cpu)"]
    end

    CLI --> HfArgumentParser
    YAML --> InferenceConfig
    Python --> InferenceConfig
    HfArgumentParser --> InferenceConfig
    InferenceConfig --> Validation
    
    Validation --> ModelConfig
    Validation --> GenerationConfig
    Validation --> MediaConfig
    Validation --> ConditioningConfig
    Validation --> PerformanceConfig
```

#### Key Configuration Categories

| Category | Key Fields | Purpose |
|----------|------------|---------|
| **Model** | `ckpt_path`, `precision`, `device` | Model loading and execution |
| **Generation** | `num_inference_steps`, `guidance_scale`, `seed` | Core generation parameters |
| **Media** | `height`, `width`, `num_frames`, `frame_rate` | Output video specifications |
| **Conditioning** | `conditioning_media_paths`, `conditioning_start_frames` | Input conditioning control |
| **Performance** | `offload_to_cpu`, `stochastic_sampling` | Performance optimization |

For detailed configuration options and examples, see [Configuration Files](#3.2).

Sources: [inference.py:1-13](). [ltx_video/inference.py]()

## Conditioning System Overview

The conditioning system provides precise control over video generation through the `ConditioningItem` class and `prepare_conditioning()` function:

#### Conditioning Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        conditioning_media_paths["conditioning_media_paths\n(List[str])"]
        conditioning_start_frames["conditioning_start_frames\n(List[int])"]
        conditioning_strengths["conditioning_strengths\n(List[float])"]
    end

    subgraph "Conditioning Processing"
        prepare_conditioning["prepare_conditioning()\n(media preprocessing)"]
        ConditioningItem["ConditioningItem\n(tensor, start_frame, strength)"]
        ConditioningList["List[ConditioningItem]"]
    end

    subgraph "Pipeline Integration"
        LTXVideoPipeline["LTXVideoPipeline.__call__()"]
        conditioning_items["conditioning_items parameter"]
    end

    conditioning_media_paths --> prepare_conditioning
    conditioning_start_frames --> prepare_conditioning
    conditioning_strengths --> prepare_conditioning
    prepare_conditioning --> ConditioningItem
    ConditioningItem --> ConditioningList
    ConditioningList --> conditioning_items
    conditioning_items --> LTXVideoPipeline
```

#### Conditioning Types

| Type | Implementation | Use Case |
|------|---------------|----------|
| **Image Conditioning** | Single `ConditioningItem` at frame 0 | Image-to-video generation |
| **Video Extension** | `ConditioningItem` with video tensor | Forward/backward video extension |
| **Multi-Conditioning** | Multiple `ConditioningItem` objects | Keyframe animation and complex control |

For detailed conditioning usage patterns and examples, see [Conditioning Types](#3.4).

Sources: [ltx_video/inference.py](). [ltx_video/pipelines/pipeline_ltx_video.py]()

## Prompt Enhancement Overview

The system includes an automatic prompt enhancement pipeline that uses image captioning and LLM models to expand brief prompts into detailed descriptions:

#### Prompt Enhancement Pipeline

```mermaid
flowchart TD
    subgraph "Enhancement Components"
        prompt_enhancer_image_caption_model["prompt_enhancer_image_caption_model\n(Florence-2-large-PromptGen)"]
        prompt_enhancer_llm_model["prompt_enhancer_llm_model\n(Llama-3.2-3B-Instruct)"]
        prompt_enhancement_words_threshold["prompt_enhancement_words_threshold\n(default: 50)"]
    end

    subgraph "Enhancement Process"
        InputPrompt["Input Prompt"]
        WordCountCheck["Word Count Check"]
        ImageCaptioning["Image Captioning\n(if conditioning image present)"]
        LLMEnhancement["LLM Enhancement"]
        EnhancedPrompt["Enhanced Prompt"]
    end

    InputPrompt --> WordCountCheck
    WordCountCheck -->|"< threshold"| ImageCaptioning
    WordCountCheck -->|">= threshold"| EnhancedPrompt
    ImageCaptioning --> LLMEnhancement
    LLMEnhancement --> EnhancedPrompt
    
    prompt_enhancer_image_caption_model --> ImageCaptioning
    prompt_enhancer_llm_model --> LLMEnhancement
    prompt_enhancement_words_threshold --> WordCountCheck
```

The enhancement system is controlled by configuration parameters and can be disabled by setting `prompt_enhancement_words_threshold` to 0.

For detailed prompt enhancement configuration and examples, see [Prompt Enhancement](#3.3).

Sources: [ltx_video/inference.py]()

## Model Variants and Performance

LTX-Video supports multiple model variants optimized for different use cases:

#### Model Variant Configuration

```mermaid
graph TD
    subgraph "Model Variants"
        StandardModel["Standard Model\n(full quality)"]
        DistilledModel["Distilled Model\n(15x faster)"]
        QuantizedModel["Quantized Models\n(FP8, INT8)"]
    end

    subgraph "Performance Parameters"
        num_inference_steps["num_inference_steps\n(40 standard, 8 distilled)"]
        stg_scale["stg_scale\n(1.0 standard, 0 distilled)"]
        stochastic_sampling["stochastic_sampling\n(False standard, True distilled)"]
        precision["precision\n(bfloat16, mixed_precision)"]
    end

    subgraph "Optimization Features"
        offload_to_cpu["offload_to_cpu\n(memory management)"]
        TeaCache["TeaCache\n(2x speedup)"]
        STG["Spatiotemporal Guidance\n(quality enhancement)"]
    end

    StandardModel --> num_inference_steps
    DistilledModel --> num_inference_steps
    DistilledModel --> stg_scale
    DistilledModel --> stochastic_sampling
    StandardModel --> STG
    StandardModel --> offload_to_cpu
    DistilledModel --> TeaCache
```

#### Performance Optimization

| Optimization | Configuration | Performance Impact |
|--------------|---------------|-------------------|
| **Distilled Model** | `num_inference_steps=8`, `stg_scale=0`, `stochastic_sampling=True` | 15x faster inference |
| **CPU Offloading** | `offload_to_cpu=True` | Reduces GPU memory usage |
| **Quantization** | `precision="mixed_precision"` | Faster inference on compatible hardware |
| **TeaCache** | External acceleration | Up to 2x speedup |

For detailed performance optimization strategies, see [Model Variants and Optimization](#4.2).

Sources: [ltx_video/inference.py]()

## Integration Interfaces

LTX-Video provides multiple integration options for different development environments and workflows:

#### Integration Architecture

```mermaid
graph TD
    subgraph "Core Pipeline"
        LTXVideoPipeline["LTXVideoPipeline\n(core implementation)"]
        LTXMultiScalePipeline["LTXMultiScalePipeline\n(multi-scale generation)"]
        infer_function["infer()\n(high-level API)"]
    end

    subgraph "Integration Interfaces"
        ComfyUINodes["ComfyUI-LTXVideo\n(node-based interface)"]
        DiffusersAPI["diffusers.LTXVideoPipeline\n(HuggingFace integration)"]
        PythonAPI["Direct Python API\n(pipeline classes)"]
        CLIInterface["inference.py\n(command-line interface)"]
    end

    subgraph "External Platforms"
        LTXStudio["LTX-Studio\n(online platform)"]
        Replicate["Replicate\n(cloud API)"]
        FalAI["fal.ai\n(serverless API)"]
    end

    LTXVideoPipeline --> ComfyUINodes
    LTXVideoPipeline --> DiffusersAPI
    LTXVideoPipeline --> PythonAPI
    infer_function --> CLIInterface
    
    ComfyUINodes --> LTXStudio
    DiffusersAPI --> Replicate
    PythonAPI --> FalAI
```

#### Integration Methods

| Interface | Target Users | Key Features |
|-----------|-------------|-------------|
| **ComfyUI Nodes** | Visual workflow designers | Node-based interface, advanced editing features |
| **Diffusers API** | HuggingFace ecosystem users | Standardized pipeline interface, model hub integration |
| **Direct Python** | Python developers | Full control, custom implementations |
| **Command Line** | Script users, automation | Batch processing, shell integration |

For detailed integration examples and setup instructions, see [Integration Options](#3.5).

Sources: [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/pipelines/pipeline_ltx_multi_scale.py](). [ltx_video/inference.py]()

## Advanced Performance Options

### Optimizing for Different Hardware

Different hardware configurations require specific settings for optimal performance:

| Hardware | Recommended Settings |
|----------|---------------------|
| High-end GPU (24GB+ VRAM) | Full model, 40 inference steps, higher resolution |
| Mid-range GPU (12-16GB VRAM) | Full model with `--offload_to_cpu`, or distilled model |
| Entry-level GPU (8GB VRAM) | Distilled model with 8 or fewer steps, lower resolution |
| Apple Silicon (MPS) | Requires PyTorch 2.3.0+, use distilled model |

Sources: [README.md:106-107](). [README.md:49-59]()

### 8-bit Model Option

For improved performance on NVIDIA ADA GPUs, you can use LTX-VideoQ8:
- Up to 3X speed-up with no accuracy loss
- Generate 720x480x121 videos in under a minute on RTX 4060 (8GB VRAM)
- Available through Diffusers integration

Sources: [README.md:221-232]()

### TeaCache Acceleration

TeaCache is a training-free caching approach that can accelerate LTX-Video inference:
- Speeds up inference by up to 2x
- Configurable trade-offs between speed and visual quality
- No retraining required

Sources: [README.md:234-243]()

## Troubleshooting

Here are solutions to common issues you might encounter:

1. **Out of memory errors**:
   - Reduce resolution or number of frames
   - Use `--offload_to_cpu` flag
   - Switch to the distilled model
   - Reduce number of inference steps

2. **Poor video quality**:
   - Use more detailed prompts
   - Increase guidance scale (3.0-3.5 recommended)
   - Increase number of inference steps
   - Enable prompt enhancement for brief prompts

3. **Video dimension errors**:
   - Ensure input videos have frame counts following the 8n+1 formula
   - The system will automatically pad dimensions to required values

4. **Slow generation**:
   - Use the distilled model
   - Reduce number of inference steps
   - Consider the 8-bit model (LTX-VideoQ8)
   - Try TeaCache for acceleration

Sources: [README.md:49-59](). [README.md:221-243](). [inference.py:541-545]()

---

