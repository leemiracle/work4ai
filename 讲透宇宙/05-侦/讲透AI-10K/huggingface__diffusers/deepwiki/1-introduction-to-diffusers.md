<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/diffusers · page 1 Introduction to Diffusers · fetched 2026-11-19 -->

# Introduction to Diffusers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/quicktour.md](docs/source/en/quicktour.md)
- [src/diffusers/__init__.py](src/diffusers/__init__.py)
- [src/diffusers/models/__init__.py](src/diffusers/models/__init__.py)
- [src/diffusers/models/transformers/__init__.py](src/diffusers/models/transformers/__init__.py)
- [src/diffusers/modular_pipelines/__init__.py](src/diffusers/modular_pipelines/__init__.py)
- [src/diffusers/utils/dummy_pt_objects.py](src/diffusers/utils/dummy_pt_objects.py)
- [src/diffusers/utils/dummy_torch_and_transformers_objects.py](src/diffusers/utils/dummy_torch_and_transformers_objects.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the `diffusers` library, a comprehensive Python toolkit for working with state-of-the-art diffusion models across modalities such as images, video, audio, and 3D data. This is a parent page introducing core architectural concepts and capabilities. 

For detailed information on specific library subsystems, refer to the child pages:
- **Architecture Overview**: [Architecture Overview](#1.1) — Module organization, lazy loading, and backend abstraction.
- **Getting Started**: [Getting Started](#1.2) — Installation, agent setup, and basic usage patterns.
- **Package Structure and Dependencies**: [Package Structure and Dependencies](#1.3) — Package layout, dependency management, and extras groups.

Sources: `src/diffusers/__init__.py:1-63`, `docs/source/en/quicktour.md:13-19`

---

## Core Capabilities and Component Architecture

Diffusers is built around three fundamental, interchangeable component types managed through modular abstractions: pipelines (`DiffusionPipeline`), models (`ModelMixin`), and schedulers (`SchedulerMixin`).

```mermaid
graph TB
    subgraph "Core Component Types"
        Pipelines["DiffusionPipeline"]
        Models["ModelMixin"]
        Schedulers["SchedulerMixin"]
    end
    
    subgraph "Concrete Implementations"
        StableDiffusion["StableDiffusionPipeline"]
        UNet["UNet2DConditionModel"]
        Transformer["FluxTransformer2DModel"]
        VAE["AutoencoderKL"]
        DDPM["DDPMScheduler"]
        Euler["EulerDiscreteScheduler"]
    end
    
    Pipelines --> StableDiffusion
    Models --> UNet
    Models --> Transformer
    Models --> VAE
    Schedulers --> DDPM
    Schedulers --> Euler
    
    StableDiffusion -.->|uses| UNet
    StableDiffusion -.->|uses| DDPM
```
Sources: `src/diffusers/__init__.py:37-63`, `src/diffusers/models/__init__.py:26-103`

---

## 1.1. Architecture Overview

The library architecture centers on clean module organization, lazy loading via `_LazyModule`, and strict backend abstraction. Heavy backends like PyTorch (`torch`), Transformers (`transformers`), and Accelerate (`accelerate`) are imported lazily to ensure fast startup times and support optional dependency degradation via dummy objects (`dummy_pt_objects.py`).

For complete details on module organization, lazy loading, and backend abstraction, see [Architecture Overview](#1.1).

```mermaid
graph LR
    Import["import diffusers"] --> Lazy["_LazyModule"]
    Lazy --> Check["is_torch_available()"]
    Check -->|True| Real["Load Real Module"]
    Check -->|False| Dummy["utils/dummy_pt_objects.py"]
```
Sources: `src/diffusers/__init__.py:5-63`, `src/diffusers/utils/dummy_pt_objects.py:1-180`

---

## 1.2. Getting Started

Getting started with the library involves installing the package with appropriate extras (such as `[torch]`) and leveraging `DiffusionPipeline.from_pretrained()` or `AutoPipelineForText2Image` to run text-to-image, text-to-video, or audio generation pipelines out of the box.

For step-by-step installation instructions, agent prompts, and basic usage code patterns, see [Getting Started](#1.2).

Sources: `docs/source/en/quicktour.md:13-161`

---

## 1.3. Package Structure and Dependencies

The package layout segregates core logic into submodules including `pipelines`, `models`, `schedulers`, `quantizers`, and `modular_pipelines`. Dependency management relies on optional extras groups defined in packaging configurations to manage heavy dependencies cleanly.

For full layout descriptions, dependency management rules, and extras groups, see [Package Structure and Dependencies](#1.3).

Sources: `src/diffusers/__init__.py:37-172`, `src/diffusers/modular_pipelines/__init__.py:1-35`

---

## Natural Language to Code Entity Mapping: Pipelines and Models

```mermaid
graph LR
    NLS1["Natural Language: Text-to-image pipeline"] --> CES1["DiffusionPipeline"]
    NLS2["Natural Language: UNet neural network"] --> CES2["UNet2DConditionModel"]
    NLS3["Natural Language: Transformer block"] --> CES3["FluxTransformer2DModel"]
    
    CES1 --> CES2
    CES1 --> CES3
```
Sources: `src/diffusers/__init__.py:37-63`, `src/diffusers/models/transformers/__init__.py:1-84`

---

## Natural Language to Code Entity Mapping: Schedulers and Configuration

```mermaid
graph LR
    NLS4["Natural Language: Diffusion noise scheduler"] --> CES4["SchedulerMixin"]
    NLS5["Natural Language: Configuration mixin"] --> CES5["ConfigMixin"]
    NLS6["Natural Language: Discrete Euler scheduler"] --> CES6["EulerDiscreteScheduler"]
    
    CES4 --> CES6
    CES5 --> CES4
```
Sources: `src/diffusers/__init__.py:37-48`, `src/diffusers/schedulers/__init__.py:40-85`

---

