<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 3 Image Generation Pipeline · fetched 2026-11-19 -->

# Image Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/extra_samplers/uni_pc.py](comfy/extra_samplers/uni_pc.py)
- [comfy/k_diffusion/sa_solver.py](comfy/k_diffusion/sa_solver.py)
- [comfy/k_diffusion/sampling.py](comfy/k_diffusion/sampling.py)
- [comfy/sample.py](comfy/sample.py)
- [comfy/samplers.py](comfy/samplers.py)
- [comfy_extras/nodes_ar_video.py](comfy_extras/nodes_ar_video.py)
- [comfy_extras/nodes_custom_sampler.py](comfy_extras/nodes_custom_sampler.py)

</details>



## Purpose and Scope

This page gives a high-level overview of how a ComfyUI image-generation workflow moves from prompt conditioning and latent inputs through sampling to an image. It links to child pages for the details of text encoding, sampling, noise schedules, and VAE processing.

- [Text Encoding and Conditioning](#3.1) — Text encoders, tokens, embeddings, and conditioning.
- [Sampling System](#3.2) — Sampling orchestration, algorithms, and guidance.
- [Noise Schedules and Sigmas](#3.3) — Sigma generation, schedulers, and model sampling.
- [VAE and Latent Space](#3.4) — Latent formats and VAE encoding and decoding.

Sources: [comfy/sample.py:79-89](), [comfy/samplers.py:28-116](), [comfy_extras/nodes_custom_sampler.py:17-65]()

## Pipeline Overview

A typical generation workflow combines prompt conditioning with a latent input, then samples that latent using a model and a sequence of noise levels. The `comfy.sample.sample()` entry point creates a `KSampler` and delegates sampling; custom workflows can instead supply a sampler and sigmas through `sample_custom()`. The sampled output remains a latent for downstream decoding. [comfy/sample.py:79-89]()

This page focuses on how those stages fit together, not their internals. For details, see [Text Encoding and Conditioning](#3.1), [Sampling System](#3.2), [Noise Schedules and Sigmas](#3.3), and [VAE and Latent Space](#3.4).

**Diagram: Workflow concepts mapped to code entities**

```mermaid
flowchart LR
    Prompt["Natural-language prompt"] --> Conditioning["Prompt conditioning"]
    Conditioning --> Sample["comfy.sample.sample"]
    Latent["Latent input"] --> Sample
    Model["Model"] --> Sample
    Sample --> KSampler["comfy.samplers.KSampler"]
    KSampler --> Result["Sampled latent"]
    Result --> Decode["VAE decode"]
    Decode --> Image["Image output"]
```

Sources: [comfy/sample.py:79-89](), [comfy/samplers.py:28-116]()

## Generation Stages

| Stage | Role in the workflow | Code entry point or reference |
|---|---|---|
| Text encoding and conditioning | Turns prompt input into conditioning consumed by sampling. | See [Text Encoding and Conditioning](#3.1). |
| Latent preparation | Provides the latent tensor to be sampled; `prepare_noise()` creates seeded noise matching a latent image’s shape. | `comfy.sample.prepare_noise()` [comfy/sample.py:9-38]() |
| Sigma selection | Supplies noise levels for the sampling process. Scheduler nodes produce sigmas, including through `calculate_sigmas()` or Karras schedule generation. | `BasicScheduler.execute()` and `KarrasScheduler.execute()` [comfy_extras/nodes_custom_sampler.py:17-65]() |
| Sampling | Runs the model-driven denoising process using conditioning, sampler settings, and sigmas. | `sample()` and `sample_custom()` [comfy/sample.py:79-89]() |
| VAE decoding | Converts the sampled latent into an image for output. | See [VAE and Latent Space](#3.4). |

Sources: [comfy/sample.py:9-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

**Diagram: Data flow through sampling and schedule code**

```mermaid
flowchart LR
    Text["Text prompt"] --> Encode["Text encoding"]
    Encode --> Positive["Positive conditioning"]
    Encode --> Negative["Negative conditioning"]
    Noise["comfy.sample.prepare_noise"] --> Sample["comfy.sample.sample"]
    Positive --> Sample
    Negative --> Sample
    Model["Model"] --> Sample
    Schedule["comfy.samplers.calculate_sigmas"] --> Sampler["comfy.samplers.KSampler"]
    Sample --> Sampler
    Sampler --> Latent["Sampled latent"]
    Latent --> VAE["VAE decode"]
    VAE --> Image["Image"]
```

Sources: [comfy/sample.py:22-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:32-42]()

## Sampling and Noise Schedule Relationship

The sampling interface accepts either a named sampler and scheduler through `sample()`, or an explicit sampler and sigma tensor through `sample_custom()`. In both cases, the result is moved to ComfyUI’s intermediate device and dtype. [comfy/sample.py:79-89]()

Scheduler nodes can calculate a model-associated schedule or construct one directly. For example, `BasicScheduler` calls `comfy.samplers.calculate_sigmas()`, while `KarrasScheduler` calls `get_sigmas_karras()`. For details, see [Sampling System](#3.2) and [Noise Schedules and Sigmas](#3.3). [comfy_extras/nodes_custom_sampler.py:17-65]()

Sources: [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

## Latent Input and Output

`prepare_noise()` seeds a generator and creates noise with the latent input’s shape. It also supports nested latent tensors and optional noise indices. `fix_empty_latent_channels()` consults the model’s `latent_format` when adjusting empty latents, illustrating that latent preparation depends on model-specific format information. [comfy/sample.py:22-70]()

Sampling returns latent data rather than a decoded image. The VAE stage turns that latent into pixels; see [VAE and Latent Space](#3.4) for encoding, decoding, tiled processing, and latent-format details. [comfy/sample.py:79-89]()

Sources: [comfy/sample.py:22-70](), [comfy/sample.py:79-89]()

## Noise and Sampling Components

The sampling implementation includes noise-schedule utilities and noise samplers. For example, `get_sigmas_karras()` and `get_sigmas_exponential()` construct sigma sequences, while `default_noise_sampler()` produces random noise and `BrownianTreeNoiseSampler` provides a tree-backed alternative. These are implementation options within the broader sampling stage, not separate workflow outputs. [comfy/k_diffusion/sampling.py:19-42](), [comfy/k_diffusion/sampling.py:78-149]()

ComfyUI also exposes scheduler nodes such as `BasicScheduler`, `KarrasScheduler`, `ExponentialScheduler`, and `LaplaceScheduler`. Their outputs are sigma tensors that can be connected to custom sampling workflows. For details, see [Noise Schedules and Sigmas](#3.3). [comfy_extras/nodes_custom_sampler.py:17-42](), [comfy_extras/nodes_custom_sampler.py:47-65](), [comfy_extras/nodes_custom_sampler.py:69-131]()

Sources: [comfy/k_diffusion/sampling.py:19-42](), [comfy/k_diffusion/sampling.py:78-149](), [comfy_extras/nodes_custom_sampler.py:17-131]()

## Related Pipeline Variants

The core pipeline stages can also be used in workflows beyond still-image text-to-image generation. For example, the autoregressive video nodes define video latents, expose a sampler node, and provide image-to-video setup that VAE-encodes a start image. This is a specialized workflow rather than a change to the general overview above. [comfy_extras/nodes_ar_video.py:17-73](), [comfy_extras/nodes_ar_video.py:76-122]()

Sources: [comfy_extras/nodes_ar_video.py:17-73](), [comfy_extras/nodes_ar_video.py:76-122]()

## Summary

The generation path can be read as a sequence of connected responsibilities: encode prompt input into conditioning, prepare a latent and noise, choose a sigma schedule, sample the latent, and decode it through a VAE. ComfyUI exposes these responsibilities as workflow components and Python interfaces, allowing standard and custom sampling paths. [comfy/sample.py:22-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

Sources: [comfy/sample.py:22-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

---

