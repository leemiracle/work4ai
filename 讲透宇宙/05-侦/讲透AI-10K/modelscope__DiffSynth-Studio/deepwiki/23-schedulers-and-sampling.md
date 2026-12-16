<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 23 Schedulers and Sampling · fetched 2026-11-19 -->

# Schedulers and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/configs/model_configs.py](diffsynth/configs/model_configs.py)
- [diffsynth/configs/vram_management_module_maps.py](diffsynth/configs/vram_management_module_maps.py)
- [diffsynth/diffusion/ddim_scheduler.py](diffsynth/diffusion/ddim_scheduler.py)
- [diffsynth/diffusion/flow_match.py](diffsynth/diffusion/flow_match.py)
- [diffsynth/models/ideogram4_dit.py](diffsynth/models/ideogram4_dit.py)
- [diffsynth/models/ideogram4_vae.py](diffsynth/models/ideogram4_vae.py)
- [diffsynth/pipelines/ideogram4.py](diffsynth/pipelines/ideogram4.py)
- [diffsynth/pipelines/stable_diffusion.py](diffsynth/pipelines/stable_diffusion.py)
- [diffsynth/pipelines/stable_diffusion_xl.py](diffsynth/pipelines/stable_diffusion_xl.py)
- [diffsynth/utils/lora/sdxl.py](diffsynth/utils/lora/sdxl.py)
- [diffsynth/utils/state_dict_converters/sdxl.py](diffsynth/utils/state_dict_converters/sdxl.py)
- [docs/en/Model_Details/Ideogram-4.md](docs/en/Model_Details/Ideogram-4.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/Model_Details/Ideogram-4.md](docs/zh/Model_Details/Ideogram-4.md)
- [docs/zh/index.rst](docs/zh/index.rst)
- [examples/ideogram4/model_inference/ideogram-4-fp8.py](examples/ideogram4/model_inference/ideogram-4-fp8.py)
- [examples/stable_diffusion_xl/model_training/lora/stable-diffusion-xl-base-1.0.sh](examples/stable_diffusion_xl/model_training/lora/stable-diffusion-xl-base-1.0.sh)

</details>



This document covers the scheduling and sampling systems in DiffSynth-Studio, including the `FlowMatchScheduler` architecture, timestep management across various model families (FLUX, Wan, Qwen, Z-Image, LTX-2, ACE-Step, ERNIE-Image, Ideogram 4, Krea-2), and the denoising process during inference. The scheduler is responsible for determining the trajectory from noise to data by calculating discrete timesteps and their corresponding noise levels (sigmas).

## Overview of Scheduling in DiffSynth-Studio

DiffSynth-Studio primarily employs a flow-based diffusion approach centered around the `FlowMatchScheduler` [diffsynth/diffusion/flow_match.py:5-7](). Unlike traditional DDPM-style schedulers that use discrete noise levels, flow matching treats the diffusion process as a continuous flow from noise to data, providing flexible sampling through ODE solvers. Legacy models like Stable Diffusion and SDXL are supported via separate scheduler implementations.

### Scheduling System Flow
The following diagram illustrates how user parameters are transformed into a sequence of latents through the scheduler and model interaction.

**Natural Language to Code: Scheduling Flow**
```mermaid
graph TB
    subgraph "Natural Language / User Intent"
        Prompt["'A medium-shot photograph...'"]
        Steps["'50 steps'"]
        Strength["'Denoising Strength'"]
    end

    subgraph "Code Entity Space: FlowMatchScheduler"
        Init["FlowMatchScheduler(template='Ideogram4')"]
        SetTime["set_timesteps_fn()"]
        Sigmas["sigmas (torch.Tensor)"]
        Timesteps["timesteps (torch.Tensor)"]
    end

    subgraph "Code Entity Space: Pipeline Execution"
        PipeCall["Ideogram4Pipeline.__call__"]
        ModelCall["model_fn_ideogram4"]
        LatentUpdate["Latent Update: scheduler.step"]
    end

    Prompt --> PipeCall
    Steps --> SetTime
    Strength --> SetTime
    Init --> SetTime
    SetTime --> Sigmas
    SetTime --> Timesteps
    Sigmas --> LatentUpdate
    Timesteps --> ModelCall
    ModelCall --> LatentUpdate
```
Sources: [diffsynth/diffusion/flow_match.py:5-21](), [diffsynth/pipelines/ideogram4.py:88-118]()

## FlowMatchScheduler Architecture

The `FlowMatchScheduler` class handles the logic for generating timestep sequences for various model architectures. It maps a `template` name to a specific timestep calculation function during initialization [diffsynth/diffusion/flow_match.py:8-21]().

### Supported Model Templates
The scheduler supports a wide array of specialized timing functions for modern DiT-based models:
*   **FLUX.1 / FLUX.2**: Implements shifted flow matching with empirical mu calculations for improved quality [diffsynth/diffusion/flow_match.py:25-34](), [diffsynth/diffusion/flow_match.py:121-135]().
*   **Wan**: Video-specific shift logic using a default `shift=5` [diffsynth/diffusion/flow_match.py:37-46]().
*   **Qwen-Image / Lightning**: Employs exponential shifts, dynamic sequence length shifts, and terminal scaling [diffsynth/diffusion/flow_match.py:56-78](), [diffsynth/diffusion/flow_match.py:81-100]().
*   **Ideogram 4**: Supports structured prompt conditioning with specialized flow matching steps [diffsynth/diffusion/flow_match.py:19](), [diffsynth/pipelines/ideogram4.py:25]().
*   **LTX-2**: Supports complex multi-stage schedules including spatial upsampling and distilled modes [diffsynth/diffusion/flow_match.py:14]().
*   **ACE-Step**: Specialized music generation schedule, typically using 8 steps [diffsynth/diffusion/flow_match.py:150-157]().
*   **ERNIE-Image**: Baidu's ERNIE-Image specific shift logic [diffsynth/diffusion/flow_match.py:138-147]().
*   **Z-Image**: Allows alignment with specific `target_timesteps` for refined control [diffsynth/diffusion/flow_match.py:160]().

For deep technical details on these implementations, see [FlowMatchScheduler](#23.1).

Sources: [diffsynth/diffusion/flow_match.py:5-21]()

## Timestep Management and Shifts

A critical aspect of Flow Matching is the "shift" applied to the linear timestep distribution. This shift biases the sampling steps toward noisier or cleaner regions to improve generation quality.

### Dynamic Shift Calculation
For models like Qwen-Image and FLUX.2, the shift is not constant but depends on the sequence length of the input (e.g., image resolution or video duration). This is handled by helper methods like `_calculate_shift_qwen_image` [diffsynth/diffusion/flow_match.py:49-53]() and `compute_empirical_mu` [diffsynth/diffusion/flow_match.py:103-118]().

```python
# Piecewise linear mapping for FLUX.2 empirical mu
if image_seq_len > 4300:
    mu = a2 * image_seq_len + b2
else:
    # Interpolation based on sequence length and step count
    m_200 = a2 * image_seq_len + b2
    m_10 = a1 * image_seq_len + b1
    ...
```
Sources: [diffsynth/diffusion/flow_match.py:107-116]()

## Legacy Schedulers

While modern pipelines use Flow Matching, DiffSynth-Studio maintains support for legacy diffusion models (Stable Diffusion 1.5, 2.1, and XL). These models utilize noise schedulers that manage discrete noise schedules and alpha/beta values.

*   **DDIMScheduler**: Implements the Denoising Diffusion Implicit Models sampling algorithm, allowing for faster sampling than standard DDPM [diffsynth/pipelines/stable_diffusion_xl.py:7]().
*   **Integration**: These schedulers are primarily used within `StableDiffusionPipeline` and `StableDiffusionXLPipeline` [diffsynth/pipelines/stable_diffusion_xl.py:39]().

For details, see [Legacy Schedulers](#23.2).

## Sampling Strategies

### Distilled and Turbo Sampling
Many models in the suite support "Lightning" or "Turbo" modes, allowing for high-quality generation in very few steps (e.g., 1-8 steps).
*   **ACE-Step**: Defaulting to 8 steps for music generation [diffsynth/diffusion/flow_match.py:150]().
*   **Qwen-Image-Lightning**: Uses a specific `base_shift` and `max_shift` of `log(3)` to optimize the few-step trajectory [diffsynth/diffusion/flow_match.py:85-86]().

### Multi-Stage and Tiled Sampling
Pipelines like LTX-2 and Wan often use multi-stage sampling or tiled processing to handle high-resolution content without exceeding VRAM limits.
*   **Two-Stage (LTX-2)**: The scheduler switches to specific logic for spatial upsampling and refinement stages.
*   **Tiled Processing**: Enabled via `FastTileWorker` to process latents in patches while maintaining global scheduler consistency.

**Natural Language to Code: Multi-Stage Trajectory**
```mermaid
graph LR
    subgraph "Inference Request"
        Stage["denoising_strength=1.0"]
        Steps["num_inference_steps=50"]
    end

    subgraph "Scheduler: FlowMatchScheduler"
        Base["sigma_start = sigma_min + (sigma_max - sigma_min) * denoising_strength"]
        Shift["sigmas = shift * sigmas / (1 + (shift - 1) * sigmas)"]
    end

    subgraph "Pipeline Execution"
        BasePipe["Ideogram4Pipeline.__call__"]
        Denoise["self.step(self.scheduler, ...)"]
    end

    Stage --> Base
    Steps --> Base
    Base --> Shift
    Shift --> Denoise
```
Sources: [diffsynth/diffusion/flow_match.py:25-34](), [diffsynth/pipelines/ideogram4.py:107-118]()

## Summary of Scheduler Configurations

| Model | Template | Default Shift | Key Implementation |
|:---|:---|:---|:---|
| **FLUX.1** | `FLUX.1` | 3.0 | `set_timesteps_flux` [diffsynth/diffusion/flow_match.py:25]() |
| **Wan** | `Wan` | 5.0 | `set_timesteps_wan` [diffsynth/diffusion/flow_match.py:37]() |
| **Qwen-Image** | `Qwen-Image` | Dynamic | `set_timesteps_qwen_image` [diffsynth/diffusion/flow_match.py:56]() |
| **ACE-Step** | `ACE-Step` | 3.0 | `set_timesteps_ace_step` [diffsynth/diffusion/flow_match.py:150]() |
| **Ideogram 4** | `Ideogram4` | N/A | `set_timesteps_ideogram4` [diffsynth/diffusion/flow_match.py:19]() |

Sources: [diffsynth/diffusion/flow_match.py:5-182]()

---

