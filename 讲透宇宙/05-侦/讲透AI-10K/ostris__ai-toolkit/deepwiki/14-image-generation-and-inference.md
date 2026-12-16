<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 14 Image Generation and Inference · fetched 2026-11-19 -->

# Image Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [config/examples/train_lora_hidream_48.yaml](config/examples/train_lora_hidream_48.yaml)
- [jobs/process/GenerateProcess.py](jobs/process/GenerateProcess.py)
- [jobs/process/TrainSDRescaleProcess.py](jobs/process/TrainSDRescaleProcess.py)
- [jobs/process/TrainSliderProcessOld.py](jobs/process/TrainSliderProcessOld.py)
- [toolkit/guidance.py](toolkit/guidance.py)
- [toolkit/pipelines.py](toolkit/pipelines.py)
- [toolkit/reference_adapter.py](toolkit/reference_adapter.py)
- [toolkit/sampler.py](toolkit/sampler.py)

</details>



This page documents the image and video generation system in AI Toolkit, covering both standalone generation jobs and sampling phases during training. Image generation uses the same underlying model infrastructure as training but focuses on inference rather than gradient updates.

For information about training configuration and model loading, see [Configuration System](#2) and [Model Architecture Abstraction](#5). For sampling strategies specifically during training, see [Sampling Strategies](#14.3).

---

## Overview

The AI Toolkit provides two primary modes for image and video generation:

1.  **Standalone Generation Jobs** - Batch generation of images from prompts using `GenerateJob` and `GenerateProcess` [jobs/process/GenerateProcess.py:70-173]().
2.  **Training Sampling** - Periodic sampling during training to monitor progress using `SampleConfig` [toolkit/config_modules.py:79-114]().

Both modes use the same underlying generation pipeline but differ in configuration and execution context. The system supports a wide range of model architectures (SD1.x, SDXL, FLUX, PixArt, Wan, HiDream, etc.) and can compile models for faster inference using `torch.compile` [jobs/process/GenerateProcess.py:134](). Recent additions include support for multimodal models like Qwen-VL and video models like Wan2.1, which utilize specialized pipelines for frame-based generation [toolkit/data_transfer_object/data_loader.py:63-70]().

**Sources:** [toolkit/config_modules.py:79-114](), [toolkit/stable_diffusion_model.py:127-180](), [toolkit/data_transfer_object/data_loader.py:63-70](), [jobs/process/GenerateProcess.py:70-173](), [jobs/process/GenerateProcess.py:134]()

---

## Generation Configuration Classes

### GenerateImageConfig
`GenerateImageConfig` defines parameters for specific generation tasks. It is often used to wrap prompt data and inference settings for the pipeline [toolkit/config_modules.py:31]().

### SampleConfig and SampleItem
`SampleConfig` controls periodic sampling during training to visualize progress. It contains a list of `SampleItem` objects, each representing a specific prompt and its settings.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `sample_every` | `int` | `100` | Generate samples every N training steps [toolkit/config_modules.py:82]() |
| `sample_start_step` | `int` | `0` | Step to begin sampling [toolkit/config_modules.py:83]() |
| `walk_seed` | `bool` | `False` | Increment seed for each sample step to see variety [toolkit/config_modules.py:88]() |
| `network_multiplier` | `float` | `1.0` | Strength of the LoRA/Adapter during sampling [toolkit/config_modules.py:91]() |
| `guidance_scale` | `float` | `7.0` | Classifier-free guidance scale [toolkit/config_modules.py:89]() |
| `sample_steps` | `int` | `20` | Number of inference steps [toolkit/config_modules.py:90]() |
| `num_frames` | `int` | `1` | Number of frames for video generation (switches ext to webp if > 1) [toolkit/config_modules.py:98-102]() |

For details on all parameters, see [Generation Configuration](#14.1).

**Sources:** [toolkit/config_modules.py:44-114]()

---

## GenerateProcess Architecture

The following diagram illustrates the relationship between the generation process, the model abstraction, and the sampler system.

```mermaid
graph TB
    subgraph "Process Layer"
        BaseSDTrainProcess["BaseSDTrainProcess<br/>(jobs/process/BaseSDTrainProcess.py)"]
        SDTrainer["SDTrainer<br/>(extensions_built_in/sd_trainer/SDTrainer.py)"]
        GenerateProcess["GenerateProcess<br/>(jobs/process/GenerateProcess.py)"]
    end
    
    subgraph "Configuration Space"
        SampleConfig["SampleConfig<br/>(toolkit/config_modules.py:79)"]
        SampleItem["SampleItem<br/>(toolkit/config_modules.py:44)"]
        GenImgConfig["GenerateImageConfig<br/>(toolkit/config_modules.py:31)"]
        GenerateConfig["GenerateConfig<br/>(jobs/process/GenerateProcess.py:21)"]
    end
    
    subgraph "Model Space"
        StableDiffusion["StableDiffusion Class<br/>(toolkit/stable_diffusion_model.py)"]
        BaseModel["BaseModel Interface<br/>(toolkit/models/base_model.py)"]
    end
    
    subgraph "Sampling Space"
        GetSampler["get_sampler()<br/>(toolkit/sampler.py:120)"]
        DiffusersSched["Diffusers Scheduler Instance"]
    end
    
    SDTrainer --> SampleConfig
    SDTrainer --> StableDiffusion
    GenerateProcess --> GenerateConfig
    GenerateProcess --> StableDiffusion
    StableDiffusion -- inherits --> BaseModel
    StableDiffusion --> GetSampler
    GetSampler --> DiffusersSched
    
    SampleConfig --> SampleItem
    GenerateConfig --> GenImgConfig
```

**Diagram: Image Generation execution flow and associated code entities**

**Sources:** [jobs/process/BaseSDTrainProcess.py](), [toolkit/sampler.py:120-185](), [toolkit/models/base_model.py](), [toolkit/stable_diffusion_model.py](), [toolkit/config_modules.py:79](), [toolkit/config_modules.py:44](), [toolkit/config_modules.py:31](), [jobs/process/GenerateProcess.py:21]()

---

## Generation Pipeline Execution

The generation workflow is centralized in the `BaseModel` and its child implementations like `StableDiffusion`. During training, the `SDTrainer` handles prompt caching to ensure trigger words are correctly injected before sampling [extensions_built_in/sd_trainer/SDTrainer.py:143-147](). The `GenerateProcess` directly calls the model's generation methods [jobs/process/GenerateProcess.py:151-162]().

```mermaid
graph LR
    subgraph "Inference Entry"
        SDTrainerSample["SDTrainer.cache_sample_prompts()"]
        BaseProcessSample["BaseSDTrainProcess.sample()"]
        GenerateProcessRun["GenerateProcess.run()<br/>(jobs/process/GenerateProcess.py:125)"]
    end

    subgraph "Core Generation"
        GenImages["BaseModel.generate_images()"]
        GenSingle["generate_single_image()"]
    end

    subgraph "Pipeline Orchestration"
        CustomPipe["Custom Pipelines<br/>(toolkit/pipelines.py)"]
        PromptEmbeds["PromptEmbeds<br/>(toolkit/prompt_utils.py)"]
    end

    SDTrainerSample --> GenImages
    BaseProcessSample --> GenImages
    GenerateProcessRun --> GenImages
    GenImages --> GenSingle
    GenSingle --> CustomPipe
    GenSingle --> PromptEmbeds
```

**Diagram: Bridging high-level process triggers to low-level pipeline execution**

### Key Execution Steps:
1.  **Sampler Initialization**: The system uses `get_sampler` to create a scheduler instance based on the architecture (e.g., `flux_config` for FLUX models) [toolkit/sampler.py:78-88]().
2.  **Prompt Management**: Models use `PromptEmbeds` to encapsulate text encoder outputs, pooled embeddings, and attention masks [toolkit/prompt_utils.py:10]().
3.  **Trigger Injection**: For LoRA training, trigger words are injected into sample prompts via `inject_trigger_into_prompt` [toolkit/prompt_utils.py:35]().
4.  **Batch Generation**: `generate_images` iterates through `SampleItem` or `GenerateImageConfig` objects, handling LoRA application and output file management. For video models like Wan, it handles frame counts and temporal compression [toolkit/data_transfer_object/data_loader.py:69-70]().

For details, see [Generation Pipeline Execution](#14.2).

**Sources:** [toolkit/sampler.py:78-88](), [extensions_built_in/sd_trainer/SDTrainer.py:143-147](), [toolkit/models/base_model.py:98-152](), [toolkit/data_transfer_object/data_loader.py:69-70](), [jobs/process/GenerateProcess.py:125](), [jobs/process/GenerateProcess.py:151-162]()

---

## Sampling Strategies

The toolkit supports a wide variety of samplers including standard `diffusers` schedulers and custom implementations for Flow Matching. The `get_sampler` function [toolkit/sampler.py:120-185]() is responsible for instantiating the correct scheduler based on the provided `sampler` string and `arch` type.

| Sampler Category | Sampler String | Scheduler Class |
| :--- | :--- | :--- |
| Standard | `ddim`, `euler`, `euler_a` | `DDIMScheduler`, `EulerDiscreteScheduler` |
| Advanced | `dpmsolver++`, `heun` | `DPMSolverMultistepScheduler`, `HeunDiscreteScheduler` |
| Flow Matching | `flowmatch` | `CustomFlowMatchEulerDiscreteScheduler` |
| Specialized | `mean_flow`, `lcm` | `MeanFlowScheduler`, `LCMScheduler` |

Samplers are initialized with architecture-specific configurations, such as `pixart_config` for PixArt models, `flux_config` for FLUX models, or `lumina2_config` for Lumina2 [toolkit/sampler.py:52-117]().

For details on scheduler configuration and timestep spacing, see [Sampling Strategies](#14.3).

**Sources:** [toolkit/sampler.py:52-117](), [toolkit/sampler.py:120-185]()

---

## Child Pages

- [Generation Configuration](#14.1) — Detailed documentation of `SampleConfig`, `GenerateImageConfig`, and parameters like `guidance_scale`, `sample_steps`, and prompt structures.
- [Generation Pipeline Execution](#14.2) — Technical breakdown of `BaseModel.generate_images`, pipeline setup, and architecture-specific `generate_single_image` implementations.
- [Sampling Strategies](#14.3) — Deep dive into sampler selection, Flow Matching schedulers, and the relationship between training noise and inference sampling.
- [Inference Engine Service](#14.4) — Document extensions_built_in/inference_engine: the persistent engine process, protocol.py message format, server.py, latent preview, model pooling, and how the UI generate page streams results through engineStream.ts.

---

