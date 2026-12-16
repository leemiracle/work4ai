<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 8 Samplers and Noise Schedulers · fetched 2026-11-19 -->

# Samplers and Noise Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/calculate_timestep_weighing_flex.py](scripts/calculate_timestep_weighing_flex.py)
- [toolkit/models/cogview4.py](toolkit/models/cogview4.py)
- [toolkit/samplers/custom_flowmatch_sampler.py](toolkit/samplers/custom_flowmatch_sampler.py)
- [toolkit/timestep_weighing/__init__.py](toolkit/timestep_weighing/__init__.py)
- [toolkit/timestep_weighing/default_weighing_scheme.py](toolkit/timestep_weighing/default_weighing_scheme.py)
- [toolkit/timestep_weighing/flex_timestep_weights_plot.png](toolkit/timestep_weighing/flex_timestep_weights_plot.png)
- [toolkit/util/get_model.py](toolkit/util/get_model.py)

</details>



This document covers the noise schedulers and samplers used for both training and inference in the AI Toolkit. Noise schedulers control how noise is added during forward diffusion and removed during denoising, while samplers implement the specific sampling algorithms used during inference.

Noise schedulers are essential components that define the noise distribution and timestep scheduling for diffusion models. The toolkit supports both traditional diffusion schedulers (DDPM, DDIM, Euler) and modern flow-matching schedulers (FlowMatch) with architecture-specific configurations.

For information about loss functions that work with these schedulers, see [Loss Functions and Training Techniques](#7). For the training loop that uses these components, see [Job Execution Framework](#3).

## Overview

The AI Toolkit supports a wide variety of noise schedulers and sampling algorithms:

- **Training Schedulers**: Control noise distribution during training (`DDPMScheduler`, `FlowMatchEulerDiscreteScheduler`, etc.).
- **Inference Samplers**: Implement denoising algorithms for image generation (DDIM, Euler, DPM-Solver++, etc.).
- **Architecture-Specific Configs**: Pre-configured scheduler parameters for SD, PixArt, Flux, and Lumina2 models defined in `sd_config`, `pixart_config`, `flux_config`, and `lumina2_config` [toolkit/sampler.py:31-117]().
- **Custom Schedulers**: Extended schedulers with additional features like `CustomFlowMatchEulerDiscreteScheduler` [toolkit/samplers/custom_flowmatch_sampler.py:23](), `CustomLCMScheduler` [toolkit/sampler.py:23](), and `MeanFlowScheduler` [toolkit/sampler.py:19]().

The scheduler system is accessed through the `get_sampler` factory function in [toolkit/sampler.py:120-185](), which provides a unified interface for instantiating schedulers based on strings like `"euler_a"`, `"flowmatch"`, or `"ddim"`.

**Sources**: [toolkit/sampler.py:1-185](), [toolkit/samplers/custom_flowmatch_sampler.py:23-57]()

## Scheduler vs Sampler Distinction

In the AI Toolkit, schedulers serve different purposes during training and inference:

- **Training Scheduler** (`noise_scheduler` in config): Controls how noise is added to latents during training. The scheduler's `add_noise()` method is used to create noisy latents at various timesteps for the model to denoise [toolkit/samplers/custom_flowmatch_sampler.py:91-102]().
- **Inference Sampler** (`sampler` in config): Controls the denoising process during image generation. The scheduler's `step()` method is called iteratively to remove noise and generate the final image.

The two must be compatible but can use different sampling algorithms. For example, training with a `flowmatch` scheduler and sampling with `euler` is common for FLUX models [toolkit/sampler.py:163-175]().

### Training vs Inference Configuration Diagram

This diagram shows how YAML configuration keys map to specific code entities for training and inference.

```mermaid
graph TB
    subgraph "Training_Phase"
        TrainScheduler["StableDiffusion.noise_scheduler<br/>(Scheduler_Instance)"]
        ForwardDiff["add_noise()<br/>Forward_Diffusion"]
        NoiseTarget["Noise_Target<br/>(noise/v_prediction)"]
    end
    
    subgraph "Inference_Phase"
        InferenceSampler["GenerateProcess.sd.pipeline.scheduler<br/>(Sampler_Instance)"]
        ReverseDiff["pipeline.step()<br/>Reverse_Diffusion"]
        ImageOutput["Generated_Image"]
    end
    
    subgraph "Configuration_Space"
        YAMLConfig["YAML_Config_File"]
        TrainConfig["TrainConfig.noise_scheduler<br/>(string)"]
        SampleConfig["SampleConfig.sampler<br/>(string)"]
    end
    
    YAMLConfig --> TrainConfig
    YAMLConfig --> SampleConfig
    
    TrainConfig -->|get_sampler()| TrainScheduler
    SampleConfig -->|get_sampler()| InferenceSampler
    
    TrainScheduler --> ForwardDiff
    ForwardDiff --> NoiseTarget
    
    InferenceSampler --> ReverseDiff
    ReverseDiff --> ImageOutput
```

**Sources**: [toolkit/sampler.py:120-185](), [jobs/process/GenerateProcess.py:91-116](), [config/examples/modal/modal_train_lora_flux_24gb.yaml:44-71]()

## Sampler Types and Configuration

The toolkit maps configuration strings to specific classes from `diffusers` or internal custom implementations.

- **Standard Schedulers**: Supports `DDIMScheduler`, `EulerAncestralDiscreteScheduler`, `DPMSolverMultistepScheduler`, and others [toolkit/sampler.py:4-18]().
- **K-Diffusion**: Supports Karras-style sigmas by prefixing sampler names with `k_` (e.g., `k_euler`), which sets `use_karras_sigmas=True` [toolkit/sampler.py:131-133]().
- **Architecture Defaults**: The toolkit provides static configurations for different architectures like `sd_config`, `pixart_config`, `flux_config`, and `lumina2_config` [toolkit/sampler.py:31-117]().

For details, see [Sampler Types and Configuration](#8.1).

**Sources**: [toolkit/sampler.py:120-185]()

## Flow Matching Schedulers

Flow matching is a modern alternative to standard diffusion, used extensively in models like FLUX.1, Lumina2, and CogView4.

The `CustomFlowMatchEulerDiscreteScheduler` extends the standard `FlowMatchEulerDiscreteScheduler` with features like:
- **Dynamic Shifting**: Implements `calculate_shift` based on image sequence length [toolkit/samplers/custom_flowmatch_sampler.py:10-20]().
- **Timestep Weighting**: Provides `get_weights_for_timesteps` using bell-shaped mean-normalized weighting (BSMNTW) or weighted schemes [toolkit/samplers/custom_flowmatch_sampler.py:32-76](). The `default_weighing_scheme` and `x0_weighing_scheme` are defined in [toolkit/timestep_weighing/default_weighing_scheme.py:3-2011]().
- **Flexible Timestep Types**: Supports `linear`, `weighted`, `sigmoid`, and architecture-specific shifts like `flux_shift` or `lumina2_shift` [toolkit/samplers/custom_flowmatch_sampler.py:115-184]().

### Flow Match Logic Diagram

This diagram bridges the mathematical concept of Flow Matching to the implementation in `CustomFlowMatchEulerDiscreteScheduler`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        FlowMatching["Flow_Matching_Logic"]
        NoiseScheduling["Noise_Scheduling"]
        TimestepWeighting["Timestep_Weighting"]
    end

    subgraph "Code_Entity_Space"
        CFMEDS["CustomFlowMatchEulerDiscreteScheduler"]
        ShiftFunc["calculate_shift()"]
        WeightFunc["get_weights_for_timesteps()"]
        AddNoise["add_noise()"]
    end

    FlowMatching --> CFMEDS
    NoiseScheduling --> AddNoise
    TimestepWeighting --> WeightFunc

    LatentIn["Latents"] --> ShiftFunc
    ShiftFunc --> CFMEDS
    CFMEDS --> AddNoise
    AddNoise -->|"(1.0 - t)*x + t*noise"| NoisyOut["Noisy_Latents"]
    CFMEDS --> WeightFunc
    WeightFunc --> LossWeight["linear_timesteps_weights"]
```

For details, see [Flow Matching Schedulers](#8.2).

**Sources**: [toolkit/samplers/custom_flowmatch_sampler.py:10-184](), [toolkit/models/cogview4.py:83-86](), [toolkit/timestep_weighing/default_weighing_scheme.py:3-2011]()

## Architecture Integration

Different model architectures utilize these schedulers through specific hooks or static methods:
- **CogView4**: Uses `CustomFlowMatchEulerDiscreteScheduler` with a specific `scheduler_config` [toolkit/models/cogview4.py:45-59](). It defines a static `get_train_scheduler()` method [toolkit/models/cogview4.py:83-86]().
- **Flex2**: Implements `get_train_scheduler` to return a `CustomFlowMatchEulerDiscreteScheduler` pre-configured for Flux-based flow matching [extensions_built_in/flex2/flex2.py:84-86]().
- **Guidance**: Guidance losses like `get_targeted_polarity_loss` interact with the scheduler by manually calling `sd.add_noise` to create contrastive samples [toolkit/guidance.py:89-114]().
- **Model Loading**: The `get_model_class` function [toolkit/util/get_model.py:61-74]() is used to retrieve the appropriate model class. This class can then be checked for a `get_train_scheduler` method to determine if it provides a custom scheduler [jobs/process/GenerateProcess.py:91-116]().
- **Rescale Training**: The `TrainSDRescaleProcess` interacts with the `noise_scheduler` to set timesteps and apply noise to latents during the latent generation phase [jobs/process/TrainSDRescaleProcess.py:135-147]().

**Sources**: [toolkit/models/cogview4.py:83-86](), [extensions_built_in/flex2/flex2.py:84-86](), [toolkit/guidance.py:89-114](), [jobs/process/GenerateProcess.py:91-116](), [jobs/process/TrainSDRescaleProcess.py:135-147](), [toolkit/util/get_model.py:61-74]()

---

