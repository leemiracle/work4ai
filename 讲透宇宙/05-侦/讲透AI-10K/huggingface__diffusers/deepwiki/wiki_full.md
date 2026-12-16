# Page: Introduction to Diffusers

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/__init__.py](src/diffusers/__init__.py)
- [src/diffusers/models/__init__.py](src/diffusers/models/__init__.py)
- [src/diffusers/models/transformers/__init__.py](src/diffusers/models/transformers/__init__.py)
- [src/diffusers/modular_pipelines/__init__.py](src/diffusers/modular_pipelines/__init__.py)
- [src/diffusers/pipelines/pipeline_loading_utils.py](src/diffusers/pipelines/pipeline_loading_utils.py)
- [src/diffusers/pipelines/pipeline_utils.py](src/diffusers/pipelines/pipeline_utils.py)
- [src/diffusers/pipelines/stable_diffusion/__init__.py](src/diffusers/pipelines/stable_diffusion/__init__.py)
- [src/diffusers/utils/dummy_pt_objects.py](src/diffusers/utils/dummy_pt_objects.py)
- [src/diffusers/utils/dummy_torch_and_transformers_objects.py](src/diffusers/utils/dummy_torch_and_transformers_objects.py)
- [src/diffusers/utils/import_utils.py](src/diffusers/utils/import_utils.py)
- [tests/models/test_models_auto.py](tests/models/test_models_auto.py)
- [tests/modular_pipelines/test_modular_pipelines_custom_blocks.py](tests/modular_pipelines/test_modular_pipelines_custom_blocks.py)
- [tests/pipelines/test_pipelines.py](tests/pipelines/test_pipelines.py)

</details>



This page provides a comprehensive technical overview of the `diffusers` library architecture, explaining how the major systems work together. It covers the core base classes, the pipeline execution model, model components, import and backend management, and configuration mechanisms. 

---

## Architectural Layers

The Diffusers library is organized into distinct architectural layers with specialized roles, bridging high-level user APIs down to foundational backends:

```mermaid
graph TB
    subgraph "User Interface Layer"
        API["Python API"]
        AutoPipe["AutoPipeline<br/>from_pretrained()"]
    end

    subgraph "Pipeline Orchestration Layer"
        DiffPipe["DiffusionPipeline<br/>(Base class)"]
        SDPipe["StableDiffusionPipeline"]
        SDXLPipe["StableDiffusionXLPipeline"]
        FluxPipe["FluxPipeline"]
        OtherPipes["100+ Other Pipelines"]
    end

    subgraph "Component Layer"
        Models["Model Components<br/>ModelMixin"]
        Schedulers["Schedulers<br/>SchedulerMixin"]
        Loaders["Adapter Loaders<br/>LoRA, IP-Adapter"]
    end

    subgraph "Model Architecture Layer"
        UNet["UNet2DConditionModel"]
        Transformer["Transformer Models<br/>Flux, SD3"]
        VAE["AutoencoderKL<br/>& Variants"]
        TextEnc["Text Encoders<br/>(transformers)"]
    end

    subgraph "Foundation Layer"
        ConfigMixin["ConfigMixin<br/>Configuration"]
        HubUtils["Hub Integration<br/>from_pretrained/save_pretrained"]
        ImportUtils["Import Management<br/>Backend Detection"]
    end

    API --> AutoPipe
    AutoPipe --> DiffPipe
    DiffPipe --> SDPipe
    DiffPipe --> SDXLPipe
    DiffPipe --> FluxPipe
    DiffPipe --> OtherPipes

    SDPipe --> Models
    SDPipe --> Schedulers
    SDPipe --> Loaders

    Models --> UNet
    Models --> Transformer
    Models --> VAE
    Models --> TextEnc

    DiffPipe --> ConfigMixin
    Models --> ConfigMixin
    Schedulers --> ConfigMixin

    ConfigMixin --> HubUtils
    DiffPipe --> ImportUtils
```

**Explanation:**
- The **User Interface Layer** exposes user-friendly APIs and automatic pipeline loaders (`src/diffusers/pipelines/pipeline_loading_utils.py:72-90]`).
- The **Pipeline Orchestration Layer** defines base and specialized pipeline classes handling end-to-end diffusion execution [src/diffusers/pipelines/pipeline_utils.py:198-211]().
- The **Component Layer** manages modular model parts, models, and schedulers [src/diffusers/models/modeling_utils.py:82-123]().
- The **Model Architecture Layer** contains concrete neural network implementations like `UNet2DConditionModel` and `AutoencoderKL` [src/diffusers/models/__init__.py:26-103]().
- The **Foundation Layer** implements configuration parsing, Hub serialization, and lazy import management [src/diffusers/configuration_utils.py:47-47](), [src/diffusers/utils/import_utils.py:147-172]().

Sources: [src/diffusers/pipelines/pipeline_utils.py:198-211](), [src/diffusers/models/modeling_utils.py:82-123](), [src/diffusers/__init__.py:37-63]()

---

## Core Base Classes

Diffusers is built on four fundamental base classes that provide consistent interfaces for model loading, configuration, scheduling, and pipeline execution:

| Base Class        | Location                                  | Responsibilities                                                      |
|-------------------|-------------------------------------------|---------------------------------------------------------------------|
| `ConfigMixin`     | [src/diffusers/configuration_utils.py:47-47]() | Serializes and deserializes configuration parameters. Supports `from_config` and `save_config`. |
| `ModelMixin`      | [src/diffusers/models/modeling_utils.py:82-82]() | Extends `torch.nn.Module`. Handles model weights saving/loading, device management, and memory offloading. |
| `SchedulerMixin`  | [src/diffusers/schedulers/scheduling_utils.py:53-53]() | Maintains scheduler configuration, timestep generation, and noise schedule logic. |
| `DiffusionPipeline` | [src/diffusers/pipelines/pipeline_utils.py:198-198]() | Orchestrates pipeline components for inference. Inherits from `ConfigMixin` and `PushToHubMixin`. |

### Inheritance Hierarchy

```mermaid
graph TB
    ConfigMixin["ConfigMixin"]
    PushToHubMixin["PushToHubMixin"]
    TorchModule["torch.nn.Module"]

    ConfigMixin --> DiffusionPipeline["DiffusionPipeline"]
    PushToHubMixin --> DiffusionPipeline

    ConfigMixin --> ModelMixin["ModelMixin"]
    TorchModule --> ModelMixin
    PushToHubMixin --> ModelMixin

    ConfigMixin --> SchedulerMixin["SchedulerMixin"]

    ModelMixin --> UNet2DConditionModel["UNet2DConditionModel"]
    ModelMixin --> FluxTransformer["FluxTransformer2DModel"]
    ModelMixin --> AutoencoderKL["AutoencoderKL"]

    SchedulerMixin --> DDPMScheduler["DDPMScheduler"]
    SchedulerMixin --> DDIMScheduler["DDIMScheduler"]

    DiffusionPipeline --> StableDiffusionPipeline["StableDiffusionPipeline"]
    DiffusionPipeline --> FluxPipeline["FluxPipeline"]
```

Sources: [src/diffusers/configuration_utils.py:47-47](), [src/diffusers/models/modeling_utils.py:82-123](), [src/diffusers/pipelines/pipeline_utils.py:198-211]()

---

## Pipeline System Architecture

The pipeline system provides high-level abstractions that bundle multiple modular components into cohesive execution graphs.

### Component Registration and Lifecycle

```mermaid
graph LR
    Pipeline["DiffusionPipeline Instance"]

    Pipeline -->|register_modules()| Components["Component Registry"]

    Components --> UNet["unet:<br/>UNet2DConditionModel"]
    Components --> VAE["vae:<br/>AutoencoderKL"]
    Components --> TextEnc["text_encoder:<br/>CLIPTextModel"]
    Components --> Tokenizer["tokenizer:<br/>CLIPTokenizer"]
    Components --> Scheduler["scheduler:<br/>DDIMScheduler"]

    Components -->|saved in| ConfigFile["model_index.json"]
```

- Pipelines register components via `register_modules()`, which maps logical names to model instances.
- Component mappings are serialized into `model_index.json`, allowing `DiffusionPipeline.from_pretrained()` to reconstruct the full dependency graph [src/diffusers/pipelines/pipeline_loading_utils.py:72-90]().

Sources: [src/diffusers/pipelines/pipeline_utils.py:198-211](), [src/diffusers/pipelines/pipeline_loading_utils.py:72-90]()

---

## Import and Backend Management

The library implements a lazy loading mechanism (`_LazyModule`) to defer importing heavy dependencies (such as PyTorch or Transformers) until symbols are actively requested [src/diffusers/__init__.py:37-63]().

### Lazy Loading System

```mermaid
graph LR
    Init["diffusers/__init__.py"]
    Structure["_import_structure dict"]
    Lazy["_LazyModule class"]
    BackendCheck["Backend availability checks<br/>(is_torch_available, etc.)"]

    Init --> Structure
    Structure --> Lazy
    Lazy -->|On attribute access| PerformImport["Trigger actual import of submodule"]
    PerformImport --> BackendCheck
    BackendCheck -->|Unavailable| DummyObjects["Import dummy placeholders"]
```

- `_import_structure` maps submodules to their exported items without executing module code at import time [src/diffusers/__init__.py:37-63]().
- Backend checks (`src/diffusers/utils/import_utils.py:147-172]`) evaluate whether required packages (like `torch`, `transformers`, `accelerate`) are installed. If missing, dummy objects from modules such as `src/diffusers/utils/dummy_pt_objects.py:5-18]` are substituted to raise informative errors only upon invocation.

Sources: [src/diffusers/__init__.py:37-63](), [src/diffusers/utils/import_utils.py:147-172](), [src/diffusers/utils/dummy_pt_objects.py:5-18]()

---

## Natural Language to Code Entity Mapping

The following diagrams bridge natural language concepts to exact classes and modules in the codebase.

### Pipeline and Component Classes

```mermaid
graph TD
    UserQuery["User Text-to-Image Request"] --> AutoPipe["AutoPipelineForText2Image.from_pretrained()"]
    AutoPipe --> PipeClass["StableDiffusionPipeline<br/>(src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py)"]
    
    PipeClass --> Unet["UNet2DConditionModel<br/>(src/diffusers/models/unets/unet_2d_condition.py)"]
    PipeClass --> Vae["AutoencoderKL<br/>(src/diffusers/models/autoencoders/autoencoder_kl.py)"]
    PipeClass --> Scheduler["DDIMScheduler<br/>(src/diffusers/schedulers/scheduling_ddim.py)"]
    PipeClass --> TextEncoder["CLIPTextModel<br/>(transformers library)"]
```

Sources: [src/diffusers/pipelines/pipeline_loading_utils.py:72-90](), [src/diffusers/models/__init__.py:26-103]()

### Backend Abstraction Flow

```mermaid
graph LR
    Init["import diffusers"] --> Struct["_import_structure"]
    Struct --> Check["_is_package_available('torch')"]
    Check -->|True| Real["Load Real Modules"]
    Check -->|False| Dummy["Load Dummy Objects<br/>(src/diffusers/utils/dummy_pt_objects.py)"]
    Dummy --> Raise["Raise OptionalDependencyNotAvailable on Call"]
```

Sources: [src/diffusers/__init__.py:37-63](), [src/diffusers/utils/import_utils.py:147-172](), [src/diffusers/utils/dummy_pt_objects.py:5-18]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/installation.md](docs/source/en/installation.md)
- [docs/source/en/modular_diffusers/modular_pipeline.md](docs/source/en/modular_diffusers/modular_pipeline.md)
- [docs/source/en/quicktour.md](docs/source/en/quicktour.md)
- [docs/source/en/using-diffusers/conditional_image_generation.md](docs/source/en/using-diffusers/conditional_image_generation.md)
- [docs/source/en/using-diffusers/loading.md](docs/source/en/using-diffusers/loading.md)

</details>



## Purpose and Scope

This page provides technical documentation for installing the `diffusers` library, configuring environments, loading pretrained models via `DiffusionPipeline` [docs/source/en/using-diffusers/loading.md:13-21](), and executing basic text-to-image generation workflows [docs/source/en/using-diffusers/conditional_image_generation.md:13-19](). It details core loading mechanisms, device placement, precision handling, and data flow across internal model components.

---

## Installation and Environment Setup

`diffusers` requires Python 3.10+ and PyTorch 2.6+ [docs/source/en/installation.md:13-15](). Using a virtual environment tool such as `uv` is recommended for dependency management [docs/source/en/installation.md:17-22]().

### Core Installation

Install the library with PyTorch and Transformer dependencies using `uv` or standard `pip` [docs/source/en/installation.md:24-31]():

```bash
uv venv my-env
source my-env/bin/activate
uv pip install "diffusers[torch]" transformers
```

For editable source installations during development:

```bash
git clone https://github.com/huggingface/diffusers.git
cd diffusers
uv pip install -e ".[torch]"
```

### Device and Accelerator Configuration

`diffusers` supports any accelerator backend exposed via PyTorch [docs/source/en/installation.md:80-82](). Target devices are configured via string identifiers (`"cuda"`, `"mps"`, `"xpu"`, `"cpu"`) [docs/source/en/installation.md:80-86]() or dynamically resolved using `torch.accelerator` [docs/source/en/installation.md:89-95]():

```python
import torch

device = torch.accelerator.current_accelerator().type if torch.accelerator.is_available() else "cpu"
pipeline.to(device)
```

### Cache Management and Offline Mode

Downloaded model weights are cached in local directories [docs/source/en/installation.md:119-122](). Cache paths and offline operation are controlled via environment variables [docs/source/en/installation.md:121-149]():

```bash
export HF_HOME="/path/to/your/cache"
export HF_HUB_CACHE="/path/to/your/hub/cache"
export HF_HUB_OFFLINE=1
```

Sources: [docs/source/en/installation.md:13-167]()

---

## Basic Usage Pattern: `DiffusionPipeline`

The primary inference entry point is `DiffusionPipeline`, which encapsulates modular components (`UNet2DConditionModel` or diffusion transformers, text encoders, VAEs, and schedulers) into a unified interface [docs/source/en/using-diffusers/loading.md:13-16]().

### Loading Pretrained Pipelines

`DiffusionPipeline.from_pretrained()` scans the model repository's `model_index.json` to resolve and instantiate the correct task-specific pipeline subclass [docs/source/en/using-diffusers/loading.md:19-21]():

```python
import torch
from diffusers import DiffusionPipeline

pipeline = DiffusionPipeline.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0",
    torch_dtype=torch.float16,
    variant="fp16"
)
pipeline.to("cuda")
```

### Simple Text-to-Image Generation

Once instantiated, the pipeline is invoked directly as a callable, returning a container object with generated assets [docs/source/en/quicktour.md:40-66]():

```python
prompt = "Astronaut in a jungle, cold color palette, muted colors, detailed, 8k"
image = pipeline(prompt).images[0]
image.save("output.png")
```

Sources: [docs/source/en/quicktour.md:40-66](), [docs/source/en/using-diffusers/loading.md:13-32]()

---

## Execution Flow: Natural Language to Code Entity Space

The following diagram bridges natural language inputs to the underlying Python classes and execution methods invoked during text-to-image generation:

Title: "Text-to-Image Execution Flow and Code Entity Mapping"

```mermaid
graph TB
    NL["Natural Language Prompt: 'Astronaut in a jungle...'"] --> DP["DiffusionPipeline.__call__(prompt)"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        DP --> TE["CLIPTextModel.forward() or T5EncoderModel.forward()"]
        TE --> EMB["Prompt Embedding Tensors"]
        EMB --> NOISE["torch.randn() -> Latent Noise Tensor"]
        
        subgraph DenoisingLoop ["Iterative Denoising Loop"]
            NOISE --> UNET["UNet2DConditionModel.forward() / Transformer2DModel.forward()"]
            UNET --> SCHED["SchedulerMixin.step(model_output, timestep, sample)"]
            SCHED --> UNET
        end
        
        SCHED --> VAE["AutoencoderKL.decode(latent_tensor)"]
        VAE --> PIXEL["Decoded Image Tensor"]
    end
    
    PIXEL --> PIL["PIL.Image Output"]

    style NL fill:#fff,stroke:#333,stroke-width:2px
    style PIL fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [docs/source/en/quicktour.md:40-66](), [docs/source/en/using-diffusers/conditional_image_generation.md:17-20]()

---

## Advanced Model Loading: Precision, Device Maps, and Parallelism

For large-scale models (e.g., FLUX, Wan, Qwen-Image), `diffusers` provides fine-grained control over precision, sharded loading, and device placement [docs/source/en/using-diffusers/loading.md:79-164]():

### Data Types and Precision

Custom precisions can be passed globally or per-component using a dictionary [docs/source/en/using-diffusers/loading.md:79-94]():

```python
pipeline = DiffusionPipeline.from_pretrained(
    "Qwen/Qwen-Image",
    dtype={"transformer": torch.bfloat16, "default": torch.float16},
)
```

### Device Maps and Parallel Loading

Large checkpoints support automatic device mapping and parallel shard loading to optimize memory allocation and initialization speed [docs/source/en/using-diffusers/loading.md:108-164]():

```python
import os

os.environ["HF_ENABLE_PARALLEL_LOADING"] = "YES"

pipeline = DiffusionPipeline.from_pretrained(
    "Wan-AI/Wan2.2-I2V-A14B-Diffusers",
    dtype=torch.bfloat16,
    device_map="cuda"
)
```

Sources: [docs/source/en/using-diffusers/loading.md:79-164]()

---

## Component Architecture

The structural composition of pipelines and their underlying mixins is represented in the class diagram below:

Title: "Pipeline and Component Architecture Class Diagram"

```mermaid
classDiagram
    class DiffusionPipeline {
        +from_pretrained(pretrained_model_name_or_path)
        +__call__(prompt)
        +to(device)
        +enable_model_cpu_offload()
    }
    class ModelMixin {
        +save_pretrained()
        +from_pretrained()
    }
    class SchedulerMixin {
        +set_timesteps(num_inference_steps)
        +step(model_output, timestep, sample)
    }
    class UNet2DConditionModel {
        +forward(sample, timestep, encoder_hidden_states)
    }
    class AutoencoderKL {
        +decode(latents)
    }
    class CLIPTextModel {
        +forward(input_ids)
    }

    DiffusionPipeline --> UNet2DConditionModel : "contains unet"
    DiffusionPipeline --> AutoencoderKL : "contains vae"
    DiffusionPipeline --> SchedulerMixin : "contains scheduler"
    DiffusionPipeline --> CLIPTextModel : "contains text_encoder"
    UNET2DConditionModel --|> ModelMixin
    AutoencoderKL --|> ModelMixin
    CLIPTextModel --|> ModelMixin
```

Sources: [docs/source/en/using-diffusers/loading.md:13-21](), [docs/source/en/quicktour.md:40-43]()

---

# Page: Package Structure and Dependencies

# Package Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/diffusers/dependency_versions_table.py](src/diffusers/dependency_versions_table.py)

</details>



This document describes the organization of the Diffusers library codebase, its dependency management system, and how optional backend support is handled. For information about configuration systems and loading mechanisms, see [Configuration System](2.4) and [Loading and Saving](2.5). For backend-specific optimization details, see [Attention System](4.1).

## Purpose and Scope

Diffusers is structured as a modular library that supports multiple backends (PyTorch, ONNX, and specialized hardware) with graceful degradation when optional dependencies are missing. This document covers:

- Source directory layout and package organization
- Dependency specification and version management
- Lazy import system and dummy object generation
- Backend detection and conditional imports
- Installation configurations and extras

## Package Structure Overview

The Diffusers library follows a hierarchical package structure organized by functionality. The main source code resides in `src/diffusers/` with subpackages for different component types.

### Directory Structure

**Major Package Components Hierarchy**

```mermaid
graph TB
    Root["src/diffusers/"]
    
    Root --> Init["__init__.py<br/>(lazy imports)"]
    Root --> Utils["utils/<br/>(import_utils, testing_utils)"]
    Root --> Pipelines["pipelines/<br/>(100+ pipeline implementations)"]
    Root --> Models["models/<br/>(transformers, unets, vaes)"]
    Root --> Schedulers["schedulers/<br/>(20+ sampling algorithms)"]
    Root --> Loaders["loaders/<br/>(LoRA, single_file, textual_inversion)"]
    Root --> Guiders["guiders/<br/>(guidance implementations)"]
    Root --> Hooks["hooks/<br/>(optimization hooks)"]
    Root --> Quantizers["quantizers/<br/>(quantization configs)"]
    
    Pipelines --> StableDiffusion["stable_diffusion/<br/>(SD 1.x/2.x/3.x pipelines)"]
    Pipelines --> StableDiffusionXL["stable_diffusion_xl/<br/>(SDXL pipelines)"]
    Pipelines --> Flux["flux/<br/>(Flux pipelines)"]
    Pipelines --> ControlNet["controlnet/<br/>(ControlNet pipelines)"]
    Pipelines --> PAG["pag/<br/>(PAG pipelines)"]
    Pipelines --> OtherPipelines["...<br/>(60+ other pipeline folders)"]
    
    Models --> Transformers["transformers/<br/>(50+ transformer models)"]
    Models --> UNets["unets/<br/>(10+ UNet variants)"]
    Models --> Autoencoders["autoencoders/<br/>(20+ VAE variants)"]
    Models --> ControlNets["controlnets/<br/>(10+ ControlNet models)"]
    
    Utils --> ImportUtils["import_utils.py<br/>(backend detection)"]
    Utils --> DummyObjects["dummy_*_objects.py<br/>(auto-generated)"]
    Utils --> HubUtils["hub_utils.py"]
    Utils --> StateDict["state_dict_utils.py"]
```

| Package       | Purpose                         | Key Files                                                  |
|---------------|--------------------------------|------------------------------------------------------------|
| `pipelines/`  | End-to-end generation pipelines| 100+ pipeline implementations across 60+ subdirectories    |
| `models/`     | Neural network architectures   | `transformers/`, `unets/`, `autoencoders/`, `controlnets/` |
| `schedulers/` | Noise scheduling algorithms    | 20+ scheduler implementations                              |
| `loaders/`    | Model loading utilities        | `lora.py`, `single_file.py`, `ip_adapter.py`, `textual_inversion.py` |
| `utils/`      | Shared utilities               | `import_utils.py`, `hub_utils.py`, `peft_utils.py`, `torch_utils.py` [src/diffusers/utils/__init__.py:16-159]() |
| `quantizers/` | Quantization support           | `quantization_config.py`                                   |

Sources: [src/diffusers/utils/__init__.py:16-159](), [src/diffusers/utils/import_utils.py:1-26]()

### Import Structure Map

Diffusers employs a lazy import system with dynamic imports based on backend availability. This structure elegantly handles the availability of optional backends like PyTorch and Transformers and gracefully degrades if these are missing.

**Natural Language to Code Entity Mapping: Import Resolution**

```mermaid
graph LR
    User["User Code: from diffusers import FluxPipeline"]
    
    subgraph "Main Entry Point"
        Init["src/diffusers/__init__.py"]
        LazyModule["_LazyModule Class"]
        ImportStructure["_import_structure Dictionary"]
    end
    
    subgraph "Conditional Logic"
        BackendCheck["Backend Availability Checks"]
        TorchCheck["is_torch_available()"]
        TransformersCheck["is_transformers_available()"]
    end
    
    subgraph "Entity Space"
        FluxPipe["pipelines.flux.FluxPipeline"]
        DummyPipe["utils.dummy_torch_and_transformers_objects.FluxPipeline"]
    end
    
    User --> Init
    Init --> LazyModule
    LazyModule --> ImportStructure
    ImportStructure --> BackendCheck
    
    BackendCheck --> TorchCheck
    BackendCheck --> TransformersCheck
    
    TorchCheck -->|"True"| FluxPipe
    TorchCheck -->|"False"| DummyPipe
```

This import structure enables the main `diffusers` package initialization to present a clean namespace while only loading heavy submodules upon access.

Sources: [src/diffusers/utils/import_utils.py:560-645](), [src/diffusers/utils/import_utils.py:1008-1023]()

## Dependency Management System

Diffusers uses a sophisticated dependency management strategy that supports multiple optional backends with graceful fallbacks when dependencies are missing.

### Core Dependencies

All base dependencies required for the library to function are defined in the `_deps` list inside `setup.py`. This includes packages for image processing, data loading, model components, schedulers, quantization, and logging.

Key dependencies include:

- `Pillow` for image handling
- `accelerate>=0.31.0` for optimized training and device management
- `huggingface-hub>=1.32.0,<3.0` for model and dataset access
- `torch>=2.6` as the main deep learning backend
- `transformers>=4.41.2` for transformer architectures
- `safetensors>=0.8.0` for efficient weight serialization
- Quantization packages such as `bitsandbytes>=0.43.3`, `gguf>=0.10.0`, `torchao>=0.15.0`, `optimum_quanto>=0.2.6`, and `nvidia_modelopt[hf]>=0.33.1`
- Testing and development tools: `pytest`, `black`, `isort`

Sources: [setup.py:96-149](), [src/diffusers/dependency_versions_table.py:4-56]()

### Optional Backend Groups and Extras

Diffusers defines optional dependency sets (extras) to facilitate installation tailored to specific use cases:

| Extra Name      | Included Dependencies                         | Use Case / Purpose                         |
|-----------------|----------------------------------------------|-------------------------------------------|
| `torch`         | `torch>=2.6`, `accelerate>=0.31.0`           | Primary PyTorch backend                    |
| `training`      | `accelerate`, `datasets`, `peft>=0.17.0`, `tensorboard` | Full training and fine-tuning environment|
| `test`          | `pytest`, `transformers`, `scipy`, `librosa` | Testing infrastructure                     |
| `bitsandbytes`  | `bitsandbytes>=0.43.3`                       | 8-bit/4-bit quantization                   |
| `gguf`          | `gguf>=0.10.0`                               | GGUF quantization format                   |
| `torchao`       | `torchao>=0.15.0`                            | TorchAO quantization backend               |
| `optimum_quanto`| `optimum_quanto>=0.2.6`                      | Intel Quanto quantization                  |
| `nvidia_modelopt`| `nvidia_modelopt[hf]>=0.33.1`               | NVIDIA Model Optimization support          |

These extras groups can be installed via pip as:

```bash
pip install diffusers[training]
```

Sources: [setup.py:96-149](), [src/diffusers/dependency_versions_table.py:4-56]()

### Dependency Detection System

The library dynamically detects available dependencies at import time to enable or disable features, avoiding hard failures if optional packages are not installed.

Key function for detection uses `importlib.util.find_spec()` and the `importlib_metadata` library to determine package presence and version. This logic is found in `import_utils.py`:

```python
# Simplified check example for torch availability
if USE_TORCH in ENV_VARS_TRUE_AND_AUTO_VALUES and USE_TF not in ENV_VARS_TRUE_VALUES:
    _torch_available, _torch_version = _is_package_available("torch")
else:
    logger.info("Disabling PyTorch because USE_TORCH is set")
    _torch_available = False
    _torch_version = "N/A"

def is_torch_available():
    return _torch_available
```

This dynamic checking pattern is used for many optional components, including `transformers`, `safetensors`, `onnxruntime`, `opencv`, and various quantization backends.

Sources: [src/diffusers/utils/import_utils.py:61-94](), [src/diffusers/utils/import_utils.py:97-104]()

## Lazy Import System

To improve import times and reduce startup overhead, Diffusers implements a lazy import mechanism that defers actual module imports until an attribute is referenced.

### Lazy Module Implementation Flow

When a user accesses a symbol from the `diffusers` package, the request is intercepted by the `_LazyModule` class, which:

- Checks if the attribute exists in an import structure dictionary mapping submodules to their exported symbols.
- Lazily imports the targeted submodule using `importlib`.
- Caches the imported symbols in the lazy module instance to avoid repeated imports.

**Natural Language to Code Entity Mapping: Lazy Loading Flow**

```mermaid
sequenceDiagram
    participant User as User Code
    participant Lazy as diffusers.utils.import_utils._LazyModule
    participant Struct as _import_structure
    participant Mod as Actual Module (e.g., .models.unets.unet_2d_condition)
    
    User->>Lazy: getattr("UNet2DConditionModel")
    Lazy->>Struct: Search for key in dictionary
    Struct-->>Lazy: Found in "models" submodule
    Lazy->>Mod: importlib.import_module(".models")
    Mod-->>Lazy: Return UNet2DConditionModel Class
    Lazy->>Lazy: setattr(self, "UNet2DConditionModel", Class)
    Lazy-->>User: Return UNet2DConditionModel
```

This technique allows for controlled and efficient loading behavior, especially important in a large codebase with many optional dependencies.

Sources: [src/diffusers/utils/import_utils.py:1008-1023]()

### Dummy Objects for Graceful Degradation

When optional dependencies are not available, Diffusers inserts dummy objects in their place that raise informative errors if accessed. This prevents import-time errors and gives clear messages about missing dependencies.

A metaclass `DummyObject` is used to create these stand-in classes automatically. It checks required backends on attribute access and throws errors if they are not met.

```python
class DummyObject(type):
    """
    Metaclass for dummy objects. Raises an ImportError on attribute access if required backends are missing.
    """
    def __getattr__(cls, key):
        requires_backends(cls, cls._backends)
```

This pattern is applied broadly to substitute dummy pipelines, models, schedulers, and other components that depend on optional backends like PyTorch or Transformers.

Sources: [src/diffusers/utils/import_utils.py:943-1005](), [src/diffusers/utils/import_utils.py:1023]()

## Dependency Version Management

### Auto-Generated Version Table

To maintain consistency and ease of version checks, Diffusers contains an auto-generated `dependency_versions_table.py` file derived from `setup.py` dependencies. This table records canonical version specs of all relevant dependencies and is updated via the `make deps_table_update` command.

```python
# Example excerpt from dependency_versions_table.py
deps = {
    "Pillow": "Pillow",
    "accelerate": "accelerate>=0.31.0",
    "torch": "torch>=2.6",
    "transformers": "transformers>=4.41.2",
    "safetensors": "safetensors>=0.8.0",
}
```

This table can be imported and used anywhere in the codebase to query dependency versions programmatically, enabling conditional logic and improved compatibility management.

Sources: [src/diffusers/dependency_versions_table.py:1-56](), [setup.py:180-216]()

### Version Checking Utilities

The package provides helper functions such as `is_torch_version()` and `is_transformers_version()` that leverage `packaging.version` to compare installed package versions against required version strings.

These utilities support:

- Granular version gating within code
- Compatibility warnings or errors
- Seamless upgrades and deprecations

Sources: [src/diffusers/utils/import_utils.py:236-330]()

## Environment Variables

Diffusers supports several environment variables to control backend availability and import system behaviors:

| Variable           | Accepted Values                                | Purpose                                           |
|--------------------|------------------------------------------------|--------------------------------------------------|
| `USE_TORCH`        | `"1"`, `"ON"`, `"YES"`, `"TRUE"`, `"AUTO"`    | Enable or disable PyTorch backend support         |
| `USE_TF`           | `"1"`, `"ON"`, `"YES"`, `"TRUE"`, `"AUTO"`    | Enable or disable TensorFlow backend (rare use)  |
| `DIFFUSERS_SLOW_IMPORT` | `"1"`, `"ON"`, `"YES"`, `"TRUE"`           | Disable lazy import for debugging or profiling    |
| `USE_SAFETENSORS`  | `"1"`, `"ON"`, `"YES"`, `"TRUE"`, `"AUTO"`    | Control usage of safetensors package               |

These variables allow fine control over which backends are initialized and influence import-time decisions documented above.

Sources: [src/diffusers/utils/import_utils.py:47-55]()

---

# Summary Diagram Bridging Natural Language Space and Code Entity Space

```mermaid
graph LR
    subgraph Natural Language
        DiffusersPackage["diffusers package"]
        Pipelines["Pipelines (Stable Diffusion, Flux, ControlNet, etc.)"]
        Models["Model architectures (UNet, Transformers, VAE)"]
        Schedulers["Schedulers (DDPM, DPM-Solver, UniPC, etc.)"]
        Loaders["Loaders (LoRA, Single-file, Textual Inversion)"]
        Utils["Utilities (import_utils, hub_utils, peft_utils)"]
    end

    subgraph Code Entities
        InitPy["src/diffusers/__init__.py"]
        LazyModule["_LazyModule class"]
        PipelinesFolder["src/diffusers/pipelines/"]
        ModelsFolder["src/diffusers/models/"]
        SchedulersFolder["src/diffusers/schedulers/"]
        LoadersFolder["src/diffusers/loaders/"]
        UtilsFolder["src/diffusers/utils/"]

        ImportUtils["src/diffusers/utils/import_utils.py"]
        DummyObjects["src/diffusers/utils/dummy_*_objects.py"]
    end

    DiffusersPackage --> InitPy
    InitPy --> LazyModule
    LazyModule --> PipelinesFolder
    LazyModule --> ModelsFolder
    LazyModule --> SchedulersFolder
    LazyModule --> LoadersFolder
    LazyModule --> UtilsFolder

    UtilsFolder --> ImportUtils
    UtilsFolder --> DummyObjects

    Pipelines --> PipelinesFolder
    Models --> ModelsFolder
    Schedulers --> SchedulersFolder
    Loaders --> LoadersFolder
    Utils --> UtilsFolder
```

Sources: Combination of all cited files above.

---

# Table of Installation Extras (illuminating use case to extras correspondence)

| Use Case               | Install Command             | Description                                  |
|------------------------|-----------------------------|----------------------------------------------|
| Base Diffusers install  | `pip install diffusers`     | Core dependencies only                        |
| Using PyTorch backend   | `pip install diffusers[torch]` | Enables PyTorch and accelerate backend       |
| Training models        | `pip install diffusers[training]` | Adds accelerate, datasets, peft, tensorboard |
| Testing & development  | `pip install diffusers[test]` | Includes pytest, transformers, librosa, etc.  |
| Quantization features  | `pip install diffusers[bitsandbytes]` | 8-bit/4-bit quantization backend              |
| GGUF quantization      | `pip install diffusers[gguf]` | Support for GGUF format                       |
| TorchAO quantization   | `pip install diffusers[torchao]` | TorchAO quantization                          |
| Intel Quanto quantization| `pip install diffusers[optimum_quanto]` | Intel Quanto quantization                     |
| NVIDIA ModelOpt        | `pip install diffusers[nvidia_modelopt]` | NVIDIA-specific optimizations                 |

This structured extras system helps keep installs lean for users with specific needs.

Sources: [setup.py:96-149]()

---

# Conclusion

The Diffusers library is a comprehensive and modular system architected for extensibility and optimized performance across diverse infrastructures. Its well-structured package layout, combined with dynamic dependency checking and lazy loading, enables users to efficiently deploy and extend state-of-the-art diffusion pipelines with minimal friction.

Embedded helper utilities and clearly defined extras groups make it easy to tailor the environment to specific development, training, or inference needs.

For more details about how components are loaded and interconnected, see related sections on [Configuration System](2.4), [Loading and Saving](2.5), and [Scheduler System](7).

---

# References

- `setup.py` lines 15-149 for dependency enumeration and extras configuration
- `src/diffusers/utils/__init__.py` for utility imports and module overview
- `src/diffusers/utils/import_utils.py` for lazy loading system, backend detection, and dummy object design
- `src/diffusers/dependency_versions_table.py` auto-generated version pinning table
- Various example training scripts demonstrating use of dependency groups and pipeline imports

Sources:  
[setup.py:15-149](), [src/diffusers/utils/__init__.py:16-159](), [src/diffusers/utils/import_utils.py:1-173,560-1023](), [src/diffusers/dependency_versions_table.py:1-56]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/training/distributed_inference.md](docs/source/en/training/distributed_inference.md)
- [src/diffusers/hooks/context_parallel.py](src/diffusers/hooks/context_parallel.py)
- [src/diffusers/hooks/tensor_parallel.py](src/diffusers/hooks/tensor_parallel.py)
- [src/diffusers/models/_modeling_parallel.py](src/diffusers/models/_modeling_parallel.py)
- [src/diffusers/models/modeling_utils.py](src/diffusers/models/modeling_utils.py)
- [src/diffusers/pipelines/pipeline_loading_utils.py](src/diffusers/pipelines/pipeline_loading_utils.py)
- [src/diffusers/pipelines/pipeline_utils.py](src/diffusers/pipelines/pipeline_utils.py)
- [src/diffusers/pipelines/stable_diffusion/__init__.py](src/diffusers/pipelines/stable_diffusion/__init__.py)
- [src/diffusers/utils/import_utils.py](src/diffusers/utils/import_utils.py)
- [tests/models/test_models_auto.py](tests/models/test_models_auto.py)
- [tests/models/test_parallelism_conditional_layers.py](tests/models/test_parallelism_conditional_layers.py)
- [tests/models/testing_utils/parallelism.py](tests/models/testing_utils/parallelism.py)
- [tests/modular_pipelines/test_modular_pipelines_custom_blocks.py](tests/modular_pipelines/test_modular_pipelines_custom_blocks.py)
- [tests/pipelines/test_pipelines.py](tests/pipelines/test_pipelines.py)

</details>



The Diffusers library is built on a three-tier modular architecture consisting of **Pipelines**, **Models**, and **Schedulers**. This page provides a high-level overview of these fundamental building blocks, their base classes, configuration mechanisms, loading/saving systems, and parallel inference strategies.

**Key Concepts:**
- **Pipelines** orchestrate complete inference workflows by composing models and schedulers [src/diffusers/pipelines/pipeline_utils.py:198-234]().
- **Models** implement neural network architectures such as `UNet2DConditionModel`, `Transformer2DModel`, and `AutoencoderKL` extending `ModelMixin` [src/diffusers/models/modeling_utils.py:50-82]().
- **Schedulers** control the diffusion and denoising process via noise schedules [src/diffusers/schedulers/scheduling_utils.py]().
- All components inherit from `ConfigMixin` for unified configuration management and parameter serialization [src/diffusers/configuration_utils.py]().

---

## Three-Tier Architecture

The library organizes its core codebase into three primary component types, all anchored by shared mixins for configuration, hub integration, and device placement.

| Component Type | Base Class          | Purpose                                    | Config File           | PyTorch Module?        |
|----------------|---------------------|--------------------------------------------|-----------------------|------------------------|
| **Pipelines**  | `DiffusionPipeline` | Orchestrate inference, manage components   | `model_index.json`    | No                     |
| **Models**     | `ModelMixin`        | Neural networks (UNet, Transformer, VAE)  | `config.json`          | Yes (`torch.nn.Module`) |
| **Schedulers** | `SchedulerMixin`    | Noise schedules, denoising algorithms      | `scheduler_config.json`| No                     |

### Component Type Hierarchy with Code Entities

```mermaid
graph TB
    subgraph "Base Classes"
        ConfigMixin["ConfigMixin\nsrc/diffusers/configuration_utils.py"]
        PushToHubMixin["PushToHubMixin\nsrc/diffusers/utils/hub_utils.py"]
        TorchModule["torch.nn.Module"]
    end

    subgraph "Component Base Classes"
        DiffusionPipeline["DiffusionPipeline\nsrc/diffusers/pipelines/pipeline_utils.py\nconfig_name='model_index.json'"]
        ModelMixin["ModelMixin\nsrc/diffusers/models/modeling_utils.py\nconfig_name='config.json'"]
        SchedulerMixin["SchedulerMixin\nsrc/diffusers/schedulers/scheduling_utils.py\nconfig_name='scheduler_config.json'"]
    end

    subgraph "Example Implementations"
        StableDiffusionPipeline["StableDiffusionPipeline\nStableDiffusionXLPipeline\nFluxPipeline"]
        UNet2DConditionModel["UNet2DConditionModel\nSD3Transformer2DModel\nFluxTransformer2DModel"]
        AutoencoderKL["AutoencoderKL\nAutoencoderTiny"]
        DDIMScheduler["DDIMScheduler\nDDPMScheduler\nEulerDiscreteScheduler"]
    end

    ConfigMixin -.->|"inherits"| DiffusionPipeline
    ConfigMixin -.->|"inherits"| ModelMixin
    ConfigMixin -.->|"inherits"| SchedulerMixin

    PushToHubMixin -.->|"inherits"| DiffusionPipeline
    PushToHubMixin -.->|"inherits"| ModelMixin

    TorchModule -.->|"inherits"| ModelMixin

    DiffusionPipeline -->|"implements"| StableDiffusionPipeline
    ModelMixin -->|"implements"| UNet2DConditionModel
    ModelMixin -->|"implements"| AutoencoderKL
    SchedulerMixin -->|"implements"| DDIMScheduler
```

Sources: [src/diffusers/pipelines/pipeline_utils.py:198-234](), [src/diffusers/models/modeling_utils.py:50-82]()

---

## 2.1. DiffusionPipeline System

The `DiffusionPipeline` base class serves as the top-level orchestrator for end-to-end generation tasks. It manages component lifecycles, attribute registration via `register_modules()`, and persistence through `model_index.json` [src/diffusers/pipelines/pipeline_utils.py:198-234]().

For details, see [DiffusionPipeline System](#2.1).

Sources: [src/diffusers/pipelines/pipeline_utils.py:198-234]()

---

## 2.2. Model Components

Models represent neural network modules such as UNets, DiT Transformers, and VAEs. They inherit from `ModelMixin` and `torch.nn.Module`, providing standard weight management, device placement via `.to()`, and integration with optimization hooks [src/diffusers/models/modeling_utils.py:50-82]().

For details, see [Model Components](#2.2).

Sources: [src/diffusers/models/modeling_utils.py:50-82]()

---

## 2.3. Scheduler System

Schedulers implement the forward and reverse diffusion processes, taking noise predictions and computing denoised latents across multiple steps. They inherit from `SchedulerMixin` and maintain scheduling configurations separately from model weights [src/diffusers/schedulers/scheduling_utils.py]().

For details, see [Scheduler System](#2.3).

Sources: [src/diffusers/schedulers/scheduling_utils.py]()

---

## 2.4. Configuration System

All components rely on `ConfigMixin` and the `@register_to_config` decorator to capture initialization arguments into a `FrozenDict` stored in `self.config`. This enables uniform serialization to `config.json`, `model_index.json`, or `scheduler_config.json` [src/diffusers/configuration_utils.py]().

For details, see [Configuration System](#2.4).

Sources: [src/diffusers/configuration_utils.py]()

---

## 2.5. Loading and Saving

The library provides robust loading and saving pipelines via `from_pretrained()` and `save_pretrained()`, supporting Hugging Face Hub downloads, local directories, safetensors format, sharded state dicts, and DDUF files [src/diffusers/pipelines/pipeline_loading_utils.py:72-90](), [src/diffusers/models/modeling_utils.py:50-82]().

For details, see [Loading and Saving](#2.5).

Sources: [src/diffusers/pipelines/pipeline_loading_utils.py:72-90](), [src/diffusers/models/modeling_utils.py:50-82]()

---

## 2.6. Distributed Inference: Tensor and Context Parallelism

Diffusers supports distributed inference for scaling large models and long sequences across multiple accelerators. Through `ModelMixin.enable_parallelism()`, models apply tensor parallelism (`TensorParallelConfig`) and context parallelism (`ContextParallelConfig`) using specialized plans (`_tp_plan`, `_cp_plan`) and hooks [src/diffusers/models/_modeling_parallel.py:40-96](), [src/diffusers/hooks/tensor_parallel.py](), [src/diffusers/hooks/context_parallel.py:81-125]().

### Distributed Parallelism Architecture

```mermaid
graph TB
    subgraph "Model Parallelism Entry"
        EnableParallelism["ModelMixin.enable_parallelism(config)"]
        Configs["TensorParallelConfig / ContextParallelConfig"]
    end

    subgraph "Parallel Plans & Hooks"
        TPPlan["_tp_plan\n(Column-wise / Row-wise sharding)"]
        CPPlan["_cp_plan\n(Ring & Ulysses Attention Splits)"]
        Hooks["ContextParallelSplitHook / ContextParallelGatherHook"]
    end

    subgraph "Execution & Communication"
        DTensor["torch.distributed.tensor.DTensor"]
        Collectives["torch.distributed collectives / funcol"]
    end

    EnableParallelism --> Configs
    Configs -->|"Tensor Parallel"| TPPlan
    Configs -->|"Context Parallel"| CPPlan
    TPPlan --> DTensor
    CPPlan --> Hooks
    Hooks --> Collectives
```

For details, see [Distributed Inference: Tensor and Context Parallelism](#2.6).

Sources: [src/diffusers/models/_modeling_parallel.py:40-96](), [src/diffusers/hooks/tensor_parallel.py](), [src/diffusers/hooks/context_parallel.py:81-125]()

---

# Page: DiffusionPipeline System

# DiffusionPipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/transformer_bria_fibo2.md](docs/source/en/api/models/transformer_bria_fibo2.md)
- [docs/source/en/api/pipelines/bria_fibo2.md](docs/source/en/api/pipelines/bria_fibo2.md)
- [scripts/convert_bria_fibo2_to_diffusers.py](scripts/convert_bria_fibo2_to_diffusers.py)
- [src/diffusers/models/transformers/transformer_bria_fibo2.py](src/diffusers/models/transformers/transformer_bria_fibo2.py)
- [src/diffusers/pipelines/__init__.py](src/diffusers/pipelines/__init__.py)
- [src/diffusers/pipelines/bria_fibo2/__init__.py](src/diffusers/pipelines/bria_fibo2/__init__.py)
- [src/diffusers/pipelines/bria_fibo2/image_processor.py](src/diffusers/pipelines/bria_fibo2/image_processor.py)
- [src/diffusers/pipelines/pipeline_loading_utils.py](src/diffusers/pipelines/pipeline_loading_utils.py)
- [src/diffusers/pipelines/pipeline_utils.py](src/diffusers/pipelines/pipeline_utils.py)
- [src/diffusers/pipelines/stable_diffusion/__init__.py](src/diffusers/pipelines/stable_diffusion/__init__.py)
- [src/diffusers/utils/import_utils.py](src/diffusers/utils/import_utils.py)
- [tests/models/test_models_auto.py](tests/models/test_models_auto.py)
- [tests/modular_pipelines/test_modular_pipelines_custom_blocks.py](tests/modular_pipelines/test_modular_pipelines_custom_blocks.py)
- [tests/pipelines/test_pipelines.py](tests/pipelines/test_pipelines.py)

</details>



## Purpose and Scope

The DiffusionPipeline System forms the foundational orchestration layer in the `diffusers` library, responsible for managing the complete lifecycle of diffusion models during inference and model management operations. This page documents the `DiffusionPipeline` base class, detailing its component registration system, the loading and saving lifecycle (`from_pretrained`, `save_pretrained`), device and dtype management, and explains the central role of the `model_index.json` manifest file in describing component relationships within a pipeline.

This system enables modular composition of diffusion pipelines where models like UNet, Transformer, VAE, text encoders, and schedulers are organized and unified into a single callable pipeline object.

---

## Architecture Overview

The central class in this system is `DiffusionPipeline`, which inherits from `ConfigMixin` (for configuration serialization/deserialization) and `PushToHubMixin` (for integration with the Hugging Face Hub) [src/diffusers/pipelines/pipeline_utils.py:198-214]().

### Class Hierarchy Diagram: Pipeline Inheritance and Composition

```mermaid
graph TB
    subgraph "Base Mixins"
        ConfigMixin["ConfigMixin<br/>(src/diffusers/configuration_utils.py)"]
        PushToHubMixin["PushToHubMixin<br/>(src/diffusers/utils/hub_utils.py)"]
    end

    subgraph "Core Base Class"
        DiffusionPipeline["DiffusionPipeline<br/>(src/diffusers/pipelines/pipeline_utils.py)"]
    end

    subgraph "Concrete Pipeline Implementations"
        StableDiffusionPipeline["StableDiffusionPipeline"]
        FluxPipeline["FluxPipeline"]
        DDPMPipeline["DDPMPipeline"]
        DDIMPipeline["DDIMPipeline"]
    end

    ConfigMixin --> DiffusionPipeline
    PushToHubMixin --> DiffusionPipeline
    DiffusionPipeline --> StableDiffusionPipeline
    DiffusionPipeline --> FluxPipeline
    DiffusionPipeline --> DDPMPipeline
    DiffusionPipeline --> DDIMPipeline
```

### Key Responsibilities

| Responsibility           | Description                                      | Related Method(s)                                  |
|--------------------------|------------------------------------------------|---------------------------------------------------|
| Component Management     | Register and track pipeline submodules (models, schedulers, etc.) | `register_modules()` [src/diffusers/pipelines/pipeline_utils.py:224]() |
| Model Loading           | Instantiate and load pretrained models from the Hub, local storage, or other formats | `from_pretrained()` [src/diffusers/pipelines/pipeline_utils.py:653]() |
| Model Saving            | Serialize pipeline and its components to disk | `save_pretrained()` [src/diffusers/pipelines/pipeline_utils.py:298]() |
| Device and Dtype Control | Manage device placement and precision for all pipeline components | `to()` [src/diffusers/pipelines/pipeline_utils.py:431]() |
| Progress Control        | Enable or disable progress bars during inference | `set_progress_bar_config()` [src/diffusers/pipelines/pipeline_utils.py:206]() |

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:198-214](), [tests/pipelines/test_pipelines.py:43-64]()

---

## Component Registration System and `model_index.json`

### Conceptual Overview

The pipeline is composed of multiple submodules, such as the `unet`, `vae`, `scheduler`, or `text_encoder`. The `DiffusionPipeline` tracks these components in two main ways:

- Attributes on the pipeline instance matching component names (e.g., `self.unet`).
- Entries in the internal configuration (`self.config`) that map component names to tuples describing their origin `(library, class_name)`.

This dual registration occurs via the `register_modules()` method, which stores components and their associated class origins. This facilitates consistent saving, loading, and verification of pipeline structure.

The metadata about components, including the pipeline class and the components' classes and libraries, is stored on disk in a JSON manifest named `model_index.json` [src/diffusers/pipelines/pipeline_utils.py:216-234]().

### Code-Level Registration Flow Diagram

```mermaid
graph LR
    UserInput["User passes dict of components"]
    registerModules["DiffusionPipeline.register_modules()"]
    fetchClass["_fetch_class_library_tuple()"]
    storeConfig["Store (library, class_name) in self.config"]
    setAttr["setattr(self, component_name, module)"]

    UserInput --> registerModules
    registerModules --> fetchClass
    fetchClass --> storeConfig
    registerModules --> setAttr
```

This system enables pipelines to introspect and maintain consistent metadata for all registered submodules.

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:216-234]()

---

### `model_index.json` Structure

The `model_index.json` file is a crucial artifact that defines the pipeline's modular architecture on disk. It includes:

- The `class` key: the full Python class name of the pipeline itself.
- The `library_name`: identifies the originating library for the pipeline class.
- A key for each component (e.g., `unet`, `vae`) that maps to a two-element array containing `[library_name, class_name]`.

Example (conceptual):

```json
{
  "class": "StableDiffusionPipeline",
  "library_name": "diffusers",
  "unet": ["diffusers", "UNet2DConditionModel"],
  "vae": ["diffusers", "AutoencoderKL"],
  "scheduler": ["diffusers", "PNDMScheduler"],
  "text_encoder": ["transformers", "CLIPTextModel"]
}
```

This manifest is both read and written by the pipeline to coordinate model component loading and saving.

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:216-234](), [src/diffusers/pipelines/pipeline_utils.py:756-764]()

---

## Loading System: `from_pretrained`

The static method `from_pretrained` is the primary API for instantiating a pipeline from a pretrained repository or local directory.

### Overview of `from_pretrained` Lifecycle

The method handles the following steps for robust and flexible component loading:

1. **Path or Repo Resolution:**  
   Determines whether the path is:

   - A local directory.
   - A remote Hugging Face Hub model repository identified by `repo_id`.
   - A deprecated DDUF file format (now unsupported).

2. **Download and Cache:**  
   Uses `snapshot_download` internally to download the repo and cache files locally if needed.

3. **Pipeline Class Discovery:**  
   Read `model_index.json` and use `_get_pipeline_class()` to dynamically import and instantiate the correct pipeline class [src/diffusers/pipelines/pipeline_loading_utils.py:100]().

4. **Submodule Loading:**  
   Iterates over the components defined in `model_index.json`. Each component is loaded via the utility `load_sub_model()`, which:

   - Detects the library and class.
   - Calls that module's `from_pretrained()` if available, respecting variants, weights, and quantization options.

5. **Special Setup:**  
   Applies optional quantization, device map configurations, and other optimizations if the user requested them.

6. **Component Registration:**  
   Calls `register_modules()` to record loaded submodules into the pipeline instance and its config.

7. **Returns:**  
   The fully instantiated and prepared pipeline instance.

### Loading Flow Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant DP as DiffusionPipeline
    participant HUB as HuggingFaceHub
    participant PLU as pipeline_loading_utils

    U->>DP: from_pretrained(repo_id_or_path)
    DP->>HUB: snapshot_download(repo_id_or_path)
    HUB-->>DP: Local path with model_index.json
    DP->>PLU: _get_pipeline_class(local_path)
    PLU-->>DP: PipelineClass
    loop for component_name in model_index
        DP->>PLU: load_sub_model(component_name)
        PLU-->>DP: Loaded Module instance
    end
    DP->>DP: register_modules(all loaded modules)
    DP-->>U: Pipeline instance
```

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:653-1147](), [src/diffusers/pipelines/pipeline_loading_utils.py:100-120]()

---

## Saving System: `save_pretrained`

The `save_pretrained` instance method persists the pipeline and all registered components to disk as a directory that can be then used for reloading.

### Save Procedure

1. **Directory Creation:**
   - Creates the target directory and subdirectories for each component (e.g., `unet/`, `vae/`, `scheduler/`) [src/diffusers/pipelines/pipeline_utils.py:335]().

2. **Saving Submodules:**
   - Iterates over all registered modules.
   - Calls their respective `save_pretrained` or custom saving if available.
   - Serializes configuration within these subfolders [src/diffusers/pipelines/pipeline_utils.py:368-394]().

3. **Writing `model_index.json`:**
   - Writes the manifest file that records the pipeline class and submodule mappings.
   - Ensures the file is always up-to-date for later loading [src/diffusers/pipelines/pipeline_utils.py:415]().

4. **Model Card Handling (Optional):**
   - Generates or updates a README model card description on disk using `load_or_create_model_card` with templating support [src/diffusers/pipelines/pipeline_utils.py:418]().

### Saving Flow Summary Table

| Step                  | Description                                 | Source Lines                                         |
|-----------------------|---------------------------------------------|-----------------------------------------------------|
| Setup target dirs     | Prepares root and component folders          | [src/diffusers/pipelines/pipeline_utils.py:335-355]() |
| Save each component   | Calls component’s `save_pretrained`          | [src/diffusers/pipelines/pipeline_utils.py:368-394]() |
| Write model_index.json| Dumps pipeline and components mapping into manifest | [src/diffusers/pipelines/pipeline_utils.py:412-426]() |
| Optionally model card | Generates README for model card (Hub upload) | [src/diffusers/pipelines/pipeline_utils.py:417-429]() |

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:298-429](), [src/diffusers/utils/hub_utils.py:95-173]()

---

## Device and Dtype Management: `to()`

The pipeline exposes a unified `to()` method to move all registered submodules (models, schedulers, etc.) to a desired device (CPU, GPU, HPU) and optionally change dtype (e.g., to fp16).

### Implementation Summary

- Iterates all attributes of the pipeline that are `torch.nn.Module`.
- Calls `.to(device, dtype)` on each.
- Disallows usage if CPU offloading hooks (`sequential_cpu_offload` or `enable_model_cpu_offload`) are active, as it would conflict [src/diffusers/pipelines/pipeline_utils.py:501-508]().
- Special handling for models quantized with bitsandbytes (bfloat16 downgrading forbidden) [src/diffusers/pipelines/pipeline_utils.py:522-540]().
- Specific setup and environment variable checks for Habana Gaudi devices (HPU) to ensure compatibility [src/diffusers/pipelines/pipeline_utils.py:551-570]().

### Device Management Diagram: Pipeline Attributes to Device

```mermaid
graph TD
    DP["DiffusionPipeline instance"]
    attr1["submodule 1 (torch.nn.Module)"]
    attr2["submodule 2 (torch.nn.Module)"]
    attrN["submodule N (torch.nn.Module)"]
    to_func[".to(device, dtype) on each"]

    DP --> attr1
    DP --> attr2
    DP --> attrN
    attr1 --> to_func
    attr2 --> to_func
    attrN --> to_func
    to_func --> DP
```

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:431-621]()

---

## Pipeline Execution Lifecycle: `__call__`

The core inference interface is implemented by overriding `__call__` in concrete pipeline subclasses (e.g., `StableDiffusionPipeline`).

### Typical Data Flow

1. **Input Processing:**
   - User inputs such as prompts are tokenized via `tokenizer`.
   - Text embeddings are generated by the `text_encoder`.

2. **Latent Initialization:**
   - Random noise latents are sampled on the target device.
   - If using img2img or similar pipelines, encode initial images through `vae.encode()`.

3. **Denoising / Iterative Sampling:**
   - The `scheduler` produces timesteps for diffusion.
   - Each step calls the `unet` or transformer to predict noise or residual.
   - The scheduler updates latents based on predictions and noise schedules.

4. **Decoding Final Output:**
   - Latents are decoded back into pixel space via `vae.decode()`.

5. **Post-Processing:**
   - Outputs are converted into final formats such as `PIL.Image` via `image_processor`.
   - Wrapper output classes like `ImagePipelineOutput` or `AudioPipelineOutput` encapsulate results [src/diffusers/pipelines/pipeline_utils.py:135-158]().

The base `DiffusionPipeline` class does not itself implement `__call__`, requiring subclasses to define pipeline-specific logic.

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:135-158](), [tests/pipelines/test_pipelines.py:120-180]()

---

## Summary Table: Core Lifecycle Methods in DiffusionPipeline

| Method                | Location                                   | Description                                                  |
|-----------------------|--------------------------------------------|--------------------------------------------------------------|
| `__init__`            | [src/diffusers/pipelines/pipeline_utils.py:198-223]() | Initializes config and prepares component management.        |
| `register_modules`    | [src/diffusers/pipelines/pipeline_utils.py:224-234]() | Registers components as instance attributes and updates config. |
| `save_pretrained`     | [src/diffusers/pipelines/pipeline_utils.py:298-429]() | Saves pipeline and components, writes `model_index.json`.    |
| `to`                  | [src/diffusers/pipelines/pipeline_utils.py:431-621]() | Moves all components to specified device and dtype.          |
| `from_pretrained`     | [src/diffusers/pipelines/pipeline_utils.py:653-1147]() | Loads pipeline and components from checkpoint or Hub.        |
| `load_sub_model`      | [src/diffusers/pipelines/pipeline_loading_utils.py:109-130]() | Utility to load individual models defined in `model_index.json`. |

**Sources:**  
[src/diffusers/pipelines/pipeline_utils.py:198-1147](), [src/diffusers/pipelines/pipeline_loading_utils.py:109-130]()

---

## Concluding Remarks

The `DiffusionPipeline` system elegantly combines multiple model components into a unified pipeline object that can be seamlessly loaded from pretrained artifacts, manipulated on the device and dtype level, and saved back with complete metadata describing the modular architecture. The `model_index.json` manifest plays a key role in this system by encoding the component structure, aiding reproducibility and transparency.

Concrete implementations build on this foundation to support diverse diffusion models and usage patterns, encapsulating domain-specific inference logic.

---

**Sources:**

- `src/diffusers/pipelines/pipeline_utils.py:198-234, 298-429, 431-621, 653-1147`  
- `src/diffusers/pipelines/pipeline_loading_utils.py:95-130`  
- `src/diffusers/utils/hub_utils.py:90-173`  
- `tests/pipelines/test_pipelines.py:43-64, 120-180`

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/training/distributed_inference.md](docs/source/en/training/distributed_inference.md)
- [src/diffusers/hooks/context_parallel.py](src/diffusers/hooks/context_parallel.py)
- [src/diffusers/hooks/tensor_parallel.py](src/diffusers/hooks/tensor_parallel.py)
- [src/diffusers/models/_modeling_parallel.py](src/diffusers/models/_modeling_parallel.py)
- [src/diffusers/models/model_loading_utils.py](src/diffusers/models/model_loading_utils.py)
- [src/diffusers/models/modeling_utils.py](src/diffusers/models/modeling_utils.py)
- [src/diffusers/models/transformers/transformer_minimax_h3.py](src/diffusers/models/transformers/transformer_minimax_h3.py)
- [src/diffusers/modular_pipelines/minimax_h3/before_denoise.py](src/diffusers/modular_pipelines/minimax_h3/before_denoise.py)
- [src/diffusers/modular_pipelines/p_h3_image/before_denoise.py](src/diffusers/modular_pipelines/p_h3_image/before_denoise.py)
- [src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py](src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py)
- [tests/models/test_modeling_common.py](tests/models/test_modeling_common.py)
- [tests/models/test_parallelism_conditional_layers.py](tests/models/test_parallelism_conditional_layers.py)
- [tests/models/testing_utils/parallelism.py](tests/models/testing_utils/parallelism.py)
- [tests/models/transformers/test_models_transformer_minimax_h3.py](tests/models/transformers/test_models_transformer_minimax_h3.py)
- [tests/models/unets/test_models_unet_2d_condition.py](tests/models/unets/test_models_unet_2d_condition.py)
- [utils/generate_model_tests.py](utils/generate_model_tests.py)

</details>



## Purpose and Scope

This page documents the model component system in Diffusers, explaining the architecture, base classes, and types of neural network models used in diffusion pipelines. Model components are the core building blocks that perform the denoising, encoding, and decoding operations in diffusion models.

**Scope**: This page covers `ModelMixin`, core model architectures (`UNet2DConditionModel`, `UNet3DConditionModel`, transformer-based models like `FluxTransformer2DModel` and `SD3Transformer2DModel`), VAEs (`AutoencoderKL`), attention processors, and how these components integrate with pipelines and handle parallel execution.

---

## Model Component Architecture

Model components in Diffusers are organized into a hierarchical system with base classes providing common functionality and specialized classes implementing specific architectures.

### Model Hierarchy and Code Entities

This diagram associates high-level architectural roles with the specific code entities found in the Diffusers library.

```mermaid
graph TB
    subgraph "BaseClasses"
        ModelMixin["ModelMixin<br/>(modeling_utils.py)"]
        ConfigMixin["ConfigMixin<br/>(configuration_utils.py)"]
        PushToHubMixin["PushToHubMixin<br/>(hub_utils.py)"]
    end
    
    subgraph "DenoiserModelsTransformers"
        FluxTrans["FluxTransformer2DModel<br/>(transformer_flux.py)"]
        SD3Trans["SD3Transformer2DModel<br/>(transformer_sd3.py)"]
        HunyuanTrans["HunyuanVideoTransformer3DModel<br/>(transformer_hunyuan_video.py)"]
    end

    subgraph "DenoiserModelsUNets"
        UNet2D["UNet2DConditionModel<br/>(unet_2d_condition.py)"]
        UNet3D["UNet3DConditionModel<br/>(unet_3d_condition.py)"]
        UNetMotion["UNetMotionModel<br/>(unet_motion_model.py)"]
    end
    
    subgraph "AutoencoderModels"
        VAE["AutoencoderKL<br/>(autoencoder_kl.py)"]
        VAETiny["AutoencoderTiny<br/>(autoencoder_tiny.py)"]
        VAEWan["AutoencoderKLWan<br/>(autoencoder_kl_wan.py)"]
    end
    
    ModelMixin --> UNet2D
    ModelMixin --> UNet3D
    ModelMixin --> UNetMotion
    ModelMixin --> FluxTrans
    ModelMixin --> SD3Trans
    ModelMixin --> HunyuanTrans
    ModelMixin --> VAE
    ModelMixin --> VAETiny
    ModelMixin --> VAEWan
    
    ConfigMixin --> ModelMixin
    PushToHubMixin --> ModelMixin
```

Sources: `[src/diffusers/models/modeling_utils.py:1-230]()`, `[src/diffusers/models/unets/unet_2d_condition.py:75-136]()`, `[src/diffusers/models/unets/unet_motion_model.py:44-141]()`, `[tests/models/test_modeling_common.py:29-32]()`

---

## ModelMixin: The Base Class

`ModelMixin` is the foundational class from which all model components inherit [src/diffusers/models/modeling_utils.py:1-230](). It provides essential functionality such as device management, saving/loading modules, gradient checkpointing, quantization integration, and tensor/context parallel plan execution (`_tp_plan`, `_cp_plan`) [src/diffusers/models/_modeling_parallel.py:40-144]().

### Core Functionality of ModelMixin

| Feature                 | Method/Property                 | Description                                                                   |
|-------------------------|-------------------------------|-------------------------------------------------------------------------------|
| **Device Management**   | `to(device, ...)`, `.device`   | Moves models across devices and queries current device placement [src/diffusers/models/modeling_utils.py:130-163]() |
| **Saving and Loading**  | `save_pretrained()`, `from_pretrained()` | Serialize and deserialize model state dictionaries to and from disk or Hub [src/diffusers/models/modeling_utils.py:700-750]() |
| **Gradient Checkpointing** | `enable_gradient_checkpointing()` | Enables memory-saving recomputation of activations during training [src/diffusers/models/modeling_utils.py:283-320]() |
| **Attention Backend**   | `set_attention_backend()`       | Configure different attention implementations [src/tests/models/testing_utils/parallelism.py:170-173]() |
| **Quantization**        | `DiffusersAutoQuantizer` support | Supports loading quantized models for lighter inference using bitsandbytes or TorchAO [src/diffusers/models/modeling_utils.py:41-43]() |

### Saving and Loading Mechanics

- The `from_pretrained` method supports:
  - Device-aware loading using `device_map` and automatic device placement via `accelerate` integration, balancing memory across devices [src/diffusers/models/model_loading_utils.py:67-114]().
  - Efficient weight loading with `low_cpu_mem_usage` avoiding RAM overuse [src/diffusers/models/modeling_utils.py:130-131]().
  - Variants support (e.g., `fp16`) for loading reduced-precision weights [tests/models/test_modeling_common.py:88-125]().
  - Sharded checkpoint handling and tensor parallel state dict loading via `_load_shard_file_tp` [src/diffusers/models/model_loading_utils.py:80]() and `src/hooks/tensor_parallel.py` [src/diffusers/hooks/tensor_parallel.py:119-151]().

Sources: `[src/diffusers/models/modeling_utils.py:1-230]`, `[src/diffusers/models/model_loading_utils.py:67-182]`, `[tests/models/test_modeling_common.py:41-125]`

---

## Denoiser Models

Denoiser models are the neural networks that operate the reverse diffusion, predicting noise residuals to denoise latent representations at each timestep.

### UNet-Based Models

UNet architectures follow a U-shaped encoder-decoder design with skip connections.

- **UNet2DConditionModel**: The prototypical conditional 2D UNet used in Stable Diffusion, composed of several down-blocks and up-blocks integrating residual blocks (`ResnetBlock2D`), self-attention, and cross-attention modules [src/diffusers/models/unets/unet_2d_condition.py:75-136]().
  
- **UNet3DConditionModel**: Extends to video by incorporating temporal dimensions and spatio-temporal ResNet blocks, suitable for video denoising tasks [src/diffusers/models/unets/unet_3d_condition.py:50-100]().

- **UNetMotionModel**: Specialized UNet variant used for AnimateDiff to model motion dynamics in video generation, incorporating 3D transformer blocks and motion modules [src/diffusers/models/unets/unet_motion_model.py:44-141]().

### Transformer-Based Models

The library includes Transformer architectures designed as alternatives or supplements to UNets for diffusion.

- **FluxTransformer2DModel**: Implements a 2D Transformer architecture designed for joint processing of image features with flexible conditioning [tests/models/test_modeling_common.py:30]().

- **SD3Transformer2DModel**: A specialized 2D Transformer variant supporting cross-attention and multimodal block structures [tests/models/test_modeling_common.py:30]().

- **Class remapping**: The loading utilities automatically replace generic Transformer base classes with specialized subclasses based on configuration (`norm_type`), e.g., remapping `Transformer2DModel` to `DiTTransformer2DModel` or `PixArtTransformer2DModel` for specialized normalization [src/diffusers/models/model_loading_utils.py:53-59]().

Sources: `[src/diffusers/models/unets/unet_2d_condition.py:75-136]`, `[src/diffusers/models/unets/unet_motion_model.py:44-141]`, `[src/diffusers/models/model_loading_utils.py:53-59]`, `[tests/models/test_modeling_common.py:30]`

---

## Autoencoder (VAE) Models

Variational Autoencoders (VAEs) encode images into lower-dimensional latent spaces for efficient denoising and decode latent representations back into images.

### VAE Encoder-Decoder Data Flow

The encoding and decoding phases of VAE components are represented conceptually and mapped to code implementations:

```mermaid
graph LR
    subgraph "EncodingPhase"
        Input["ImageTensor (B, 3, H, W)"]
        Enc["Encoder (autoencoder_kl.py)"]
        Dist["DiagonalGaussianDistribution (vae.py)"]
        Latent["LatentTensor (B, C, H/f, W/f)"]
        
        Input -->|"encode()"| Enc
        Enc --> Dist
        Dist -->|"sample()"| Latent
    end
    
    subgraph "DecodingPhase"
        LatentIn["LatentTensor"]
        Dec["Decoder (autoencoder_kl.py)"]
        Output["ReconstructedImage"]
        
        LatentIn -->|"decode()"| Dec
        Dec --> Output
    end
    
    subgraph "OptimizationHooks"
        Tiling["enable_vae_tiling()"]
        Slicing["enable_vae_slicing()"]
    end

    Tiling -.-> Dec
    Slicing -.-> Dec
```

Sources: `[src/diffusers/models/autoencoders/autoencoder_kl.py:40-60]`, `[src/diffusers/models/autoencoders/vae.py:20-40]`

### Key VAE Variants

- **AutoencoderKL**: The primary VAE used in Stable Diffusion, supports KL divergence loss and latent space stochasticity [src/diffusers/models/autoencoders/autoencoder_kl.py:40-60]().

- **AutoencoderTiny**: A lightweight autoencoder variant optimized for faster decoding and lower resource consumption [src/diffusers/models/autoencoders/autoencoder_tiny.py:30-35]().

Sources: `[src/diffusers/models/autoencoders/autoencoder_kl.py:40-60]`, `[src/diffusers/models/autoencoders/autoencoder_tiny.py:30-35]`

---

## Attention System and Dispatch

Attention mechanisms play a critical role in Transformer and UNet architectures. Diffusers abstracts attention computations via dispatch registries and attention processors [src/tests/models/testing_utils/parallelism.py:33]().

### Attention Processor Pattern

- **Native SDPA**: Leverages PyTorch's native scaled dot product attention [src/diffusers/models/attention_processor.py:1-100]().
- **Attention Dispatch Backend**: `_AttentionBackendRegistry` and backend selectors (`flash`, `sage`, `native`, `xformers`) route attention calls to optimized hardware kernels [src/tests/models/testing_utils/parallelism.py:33]().

Sources: `[src/diffusers/models/attention_processor.py:1-100]`, `[src/tests/models/testing_utils/parallelism.py:33]`

---

## Memory Management and Parallelism Strategies

Efficient memory usage and scaling across multi-device configurations are handled via built-in offloading hooks and sharding plans (`_tp_plan` and `_cp_plan`) [src/diffusers/models/_modeling_parallel.py:40-144]().

### Model Offloading and Parallel Execution

- **CPU and Sequential Offload**: Moves modules dynamically between CPU and accelerator devices using `accelerate` primitives [src/diffusers/models/model_loading_utils.py:61-65]().
- **Tensor Parallelism (`_tp_plan`)**: Shards weight matrices across tensor-parallel ranks using `TensorParallelConfig` and `resolve_tp_shard_specs` [src/diffusers/hooks/tensor_parallel.py:119-151](). Supports packed column-wise (`PackedColwiseParallel`) and row-wise (`PackedRowwiseParallel`) sharding [src/diffusers/hooks/tensor_parallel.py:28-51]().
- **Context Parallelism (`_cp_plan`)**: Splits sequence or temporal dimensions across a device mesh using Ring Attention or Ulysses Attention via `ContextParallelConfig` and `apply_context_parallel` [src/diffusers/hooks/context_parallel.py:81-125](), [src/diffusers/models/_modeling_parallel.py:40-144]().

Sources: `[src/diffusers/models/_modeling_parallel.py:40-144]`, `[src/diffusers/hooks/tensor_parallel.py:28-151]`, `[src/diffusers/hooks/context_parallel.py:81-125]`

---

## Integration with Pipelines

Models in Diffusers are registered as modular components of a `DiffusionPipeline`. The pipeline encapsulates model interaction and coordinates the diffusion loop.

### Module Registration and Runtime Execution

`DiffusionPipeline` registers model components via registration mechanisms [src/diffusers/pipelines/pipeline_utils.py:198-217]().

```mermaid
graph TB
    Pipe["DiffusionPipeline"]
    UNet["UNet2DConditionModel"]
    VAE["AutoencoderKL"]
    Sched["SchedulerMixin"]
    
    Pipe -->|"register_modules()"| UNet
    Pipe -->|"register_modules()"| VAE
    Pipe -->|"register_modules()"| Sched
    
    subgraph "InferenceExecution"
        Pipe -->|"__call__()"| Step["DenoisingLoop"]
        Step -->|"forward()"| UNet
        Step -->|"step()"| Sched
        Step -->|"decode()"| VAE
    end
```

Sources: `[src/diffusers/pipelines/pipeline_utils.py:198-217]`, `[src/diffusers/pipelines/pipeline_loading_utils.py:84-143]`

- The pipeline’s execution loop coordinates model inference (`UNet.forward()`), noise scheduling (`Scheduler.step()`), and image reconstruction (`VAE.decode()`).

---

# Summary

This page detailed the core model components in Diffusers:
- `ModelMixin` as the foundational base class managing lifecycle, configuration, serialization, and parallel execution [src/diffusers/models/modeling_utils.py:1-230]().
- Core architectures including UNet variants and 2D/3D Transformer models [src/diffusers/models/unets/unet_2d_condition.py:75-136]().
- VAE compression and decoding pipelines [src/diffusers/models/autoencoders/autoencoder_kl.py:40-60]().
- Attention dispatch mechanisms and memory/parallelism optimization hooks (`_tp_plan`, `_cp_plan`, offloading) [src/diffusers/models/_modeling_parallel.py:40-144]().

Sources: `[src/diffusers/models/modeling_utils.py:1-230]`, `[src/diffusers/models/_modeling_parallel.py:40-144]`, `[src/diffusers/pipelines/pipeline_utils.py:198-217]`

---

# Page: Scheduler System

# Scheduler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py](examples/community/pipeline_stable_diffusion_xl_differential_img2img.py)
- [examples/community/pipeline_zero1to3.py](examples/community/pipeline_zero1to3.py)
- [src/diffusers/pipelines/README.md](src/diffusers/pipelines/README.md)
- [src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py](src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py)
- [src/diffusers/schedulers/scheduling_pndm.py](src/diffusers/schedulers/scheduling_pndm.py)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the scheduler system within the Diffusers library (`src/diffusers/schedulers/`). It explains the scheduler interface architecture, the compatibility and interchangeability mechanism between scheduler implementations, and how schedulers orchestrate the diffusion denoising process. The page targets developers wanting to understand or extend the scheduler system with a focus on code-level design, data flow, and core API methods.

For concrete scheduler algorithm details, see [7. Scheduler Deep Dive](). For integration with the broader pipeline system, see [2.1. DiffusionPipeline System]().

---

## System Overview

Schedulers in Diffusers define and control the discrete or continuous noise-removal process in diffusion models during training and inference. They encapsulate noise schedules, timestep samplings, input scaling, noise addition, and iterative denoising steps.

Schedulers enable a pluggable architecture allowing multiple sampling algorithms (DDPM, DDIM, Euler, DPMSolver, UniPC, etc.) to be interchanged seamlessly in pipelines without modifying pipeline code.

### Key Responsibilities of a Scheduler:
- Define beta and alpha noise schedules and related parameters for diffusion [src/diffusers/schedulers/scheduling_ddpm.py:145-154]().
- Manage the inference timestep sequence, enabling different timestep spacings for sampling [src/diffusers/schedulers/scheduling_ddpm.py:252-324]().
- Implement the reverse diffusion denoising step performed each iteration through `step()` [src/diffusers/schedulers/scheduling_ddpm.py:416-560]().
- Scale inputs to the model depending on the timestep to maintain numerical stability [src/diffusers/schedulers/scheduling_euler_discrete.py:279-310]().
- Enable noise addition mechanisms for training or inversion via `add_noise()` [src/diffusers/schedulers/scheduling_ddpm.py:568-605]().
- Declare compatibility via `_compatibles` to enable scheduler swapping inside pipelines [src/diffusers/schedulers/scheduling_pndm.py:116-116]().

### Scheduler Architecture and Data Flow

Diagram: Scheduler System Components and Code Entities
```mermaid
graph TB
    subgraph "Pipeline Layer"
        PIPE["DiffusionPipeline"]
    end
    
    subgraph "Base Interface Layer"
        MIXIN["SchedulerMixin"]
        CONFIG["ConfigMixin"]
    end
    
    subgraph "Scheduler Implementations"
        DDPM["DDPMScheduler"]
        DDIM["DDIMScheduler"]
        EULER["EulerDiscreteScheduler"]
        DPM["DPMSolverMultistepScheduler"]
        UNIPC["UniPCMultistepScheduler"]
        LMS["LMSDiscreteScheduler"]
        FLOW["FlowMatchEulerDiscreteScheduler"]
    end
    
    subgraph "Core Scheduler Methods"
        SET_TIMESTEPS["set_timesteps()"]
        STEP["step()"]
        ADD_NOISE["add_noise()"]
        SCALE_INPUT["scale_model_input()"]
    end
    
    PIPE --> MIXIN
    MIXIN --> DDPM
    MIXIN --> DDIM
    MIXIN --> EULER
    MIXIN --> DPM
    MIXIN --> UNIPC
    MIXIN --> LMS
    MIXIN --> FLOW
    
    CONFIG --> MIXIN
    
    MIXIN --> SET_TIMESTEPS
    MIXIN --> STEP
    MIXIN --> ADD_NOISE
    MIXIN --> SCALE_INPUT
```

**Sources:**  
[src/diffusers/schedulers/scheduling_utils.py:65-153]()  
[src/diffusers/schedulers/scheduling_ddpm.py:137-177]()  
[src/diffusers/schedulers/scheduling_ddim.py:139-184]()  
[src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-86]()

---

## SchedulerMixin Interface

All scheduler classes inherit from a common base hierarchy combining:
- `SchedulerMixin`: Implements the common scheduler interface methods, loading/saving, and compatibility system [src/diffusers/schedulers/scheduling_utils.py:79-150]().  
- `ConfigMixin`: Provides configuration serialization and registration support via `@register_to_config`, enabling scheduler hyperparameters to be saved and restored [src/diffusers/configuration_utils.py:87-103]().

### Base Class Structure and Attributes

| Component         | Purpose                                                    | Location                                  |
|-------------------|------------------------------------------------------------|-------------------------------------------|
| `SchedulerMixin`  | Base class for common scheduling interface and utilities  | `src/diffusers/schedulers/scheduling_utils.py:79-150`         |
| `ConfigMixin`     | Configuration management with `@register_to_config` decorator | `src/diffusers/configuration_utils.py:87-103`                 |
| `_compatibles`    | List of compatible scheduler class names for swapping     | e.g. `src/diffusers/schedulers/scheduling_pndm.py:116`            |
| `order`           | Integration order (numerical solver's order, e.g., 1 or 2) | e.g. `src/diffusers/schedulers/scheduling_pndm.py:117`             |

### Scheduler Class Relationships

Diagram: Scheduler Class Inheritance Hierarchy
```mermaid
classDiagram
    class SchedulerMixin {
        +from_pretrained()
        +save_pretrained()
        +step(model_output, timestep, sample)
        +set_timesteps(num_inference_steps, device)
        +add_noise(original_samples, noise, timesteps)
        +scale_model_input(sample, timestep)
        -_compatibles: List[str]
    }
    
    class ConfigMixin {
        +register_to_config()
        +config: FrozenDict
    }
    
    class DDPMScheduler {
        +num_train_timesteps: int
        +beta_schedule: str
        +prediction_type: str
        +timesteps: torch.Tensor
        +alphas_cumprod: torch.Tensor
        +step()
        +add_noise()
        +set_timesteps()
    }
    
    class DDIMScheduler {
        +num_train_timesteps: int
        +beta_schedule: str
        +set_alpha_to_one: bool
        +step()
        +set_timesteps()
    }

    class FlowMatchEulerDiscreteScheduler {
        +num_train_timesteps: int
        +shift: float
        +use_dynamic_shifting: bool
        +step()
        +set_timesteps()
    }

    SchedulerMixin <|-- DDPMScheduler
    SchedulerMixin <|-- DDIMScheduler
    SchedulerMixin <|-- FlowMatchEulerDiscreteScheduler
    ConfigMixin <|-- DDPMScheduler
    ConfigMixin <|-- DDIMScheduler
    ConfigMixin <|-- FlowMatchEulerDiscreteScheduler
```

**Sources:**  
[src/diffusers/schedulers/scheduling_utils.py:79-92]()  
[src/diffusers/schedulers/scheduling_ddpm.py:137-177]()  
[src/diffusers/schedulers/scheduling_ddim.py:139-184]()  
[src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-108]()

---

## Core Methods

### Common Interface Methods

Schedulers expose a consistent set of key methods relied upon by pipelines:

| Method           | Signature                                      | Description                                      | Example Location                                           |
|------------------|------------------------------------------------|------------------------------------------------|------------------------------------------------------------|
| `set_timesteps`  | `(num_inference_steps: int, device: str)`       | Initialize or configure timesteps for inference| [src/diffusers/schedulers/scheduling_ddpm.py:252-324]()      |
| `step`           | `(model_output, timestep, sample) -> SchedulerOutput` | Performs one denoising step                     | [src/diffusers/schedulers/scheduling_ddpm.py:416-420]()      |
| `add_noise`      | `(original_samples, noise, timesteps)`          | Adds noise to a clean sample (forward diffusion)| [src/diffusers/schedulers/scheduling_ddpm.py:568-575]()      |
| `scale_model_input` | `(sample, timestep) -> torch.Tensor`           | Scales model input based on timestep            | [src/diffusers/schedulers/scheduling_euler_discrete.py:279-285]() |

### Inference Denoising Loop Sequence

Diagram: Scheduler Inference Interaction Sequence
```mermaid
sequenceDiagram
    participant Pipeline as "DiffusionPipeline"
    participant Scheduler as "SchedulerMixin"
    participant Model as "ModelMixin"
    
    Pipeline->>Scheduler: set_timesteps(num_inference_steps=50)
    Scheduler-->>Pipeline: configured timesteps

    loop Denoising Loop
        Pipeline->>Scheduler: scale_model_input(latents, t)
        Scheduler-->>Pipeline: scaled_latents
        
        Pipeline->>Model: forward(scaled_latents, t, prompt_embeds)
        Model-->>Pipeline: model_output
        
        Pipeline->>Scheduler: step(model_output, t, latents)
        Scheduler-->>Pipeline: prev_sample
    end
```

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:235-254]()  
[src/diffusers/schedulers/scheduling_ddpm.py:416-560]()

---

### `set_timesteps()`

This method prepares the discrete timestep sequences to run reverse diffusion during inference. It supports spacing strategies such as `leading`, `trailing`, and `linspace` [src/diffusers/schedulers/scheduling_ddpm.py:252-324]().

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:252-324]()  
[src/diffusers/schedulers/scheduling_ddim.py:247-359]()

---

### `step()`

The reverse diffusion step consuming model outputs and noisy samples to produce the previous sample estimate. Returns a dataclass subclassing `BaseOutput` containing `prev_sample` and `pred_original_sample` [src/diffusers/schedulers/scheduling_utils.py:33-49]().

**Sources:**  
[src/diffusers/schedulers/scheduling_utils.py:33-49]()  
[src/diffusers/schedulers/scheduling_ddpm.py:31-47]()  
[src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:35-46]()

---

### `add_noise()`

Adds Gaussian noise to a clean sample for forward diffusion and training setups [src/diffusers/schedulers/scheduling_ddpm.py:568-605]().

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:568-605]()

---

### `scale_model_input()`

Adjusts model inputs according to timestep characteristics to preserve stability [src/diffusers/schedulers/scheduling_euler_discrete.py:279-310]().

**Sources:**  
[src/diffusers/schedulers/scheduling_euler_discrete.py:279-310]()

---

## Scheduler Interchangeability

### Compatibility System

Schedulers declare compatibility with other implementations using `_compatibles`, a list of strings mapping to members of the `KarrasDiffusionSchedulers` enum [src/diffusers/schedulers/scheduling_pndm.py:116-116](). This enables rebuilding compatible schedulers from existing configuration dictionaries using `ConfigMixin.from_config()`.

**Sources:**  
[src/diffusers/schedulers/scheduling_utils.py:94-153]()  
[src/diffusers/schedulers/scheduling_pndm.py:116-116]()

---

## Configuration and Noise Schedules

### Beta Schedules

Schedulers support various beta schedules like `linear`, `scaled_linear`, and `squaredcos_cap_v2` [src/diffusers/schedulers/scheduling_ddpm.py:179-197](). The `betas_for_alpha_bar` utility function computes betas by discretizing cumulative alpha functions across `cosine`, `exp`, and `laplace` transforms [src/diffusers/schedulers/scheduling_ddpm.py:28-77]().

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:28-97]()  
[src/diffusers/schedulers/scheduling_ddpm.py:179-197]()

---

### Prediction Types

Schedulers handle multiple prediction targets via `prediction_type`:
- `epsilon`: Noise prediction [src/diffusers/schedulers/scheduling_ddpm.py:161-162]()
- `sample`: Direct clean sample prediction [src/diffusers/schedulers/scheduling_ddpm.py:162-163]()
- `v_prediction`: Velocity prediction [src/diffusers/schedulers/scheduling_ddpm.py:163-165]()
- `flow_prediction`: Flow matching prediction [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:144-147]()

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:161-165]()  
[src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:144-147]()

---

## Specialized Utilities

- **Beta Rescaling for Zero Terminal SNR**: Rescales terminal noise variance for zero SNR [src/diffusers/schedulers/scheduling_ddpm.py:101-134]().
- **Adaptive Flow Matching**: Dynamically scales time shifts based on resolution in `FlowMatchEulerDiscreteScheduler` [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:58-145]().

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:101-134]()  
[src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:58-145]()

---

# References and Sources

- `src/diffusers/schedulers/scheduling_utils.py:33-153`  
- `src/diffusers/schedulers/scheduling_ddpm.py:28-177, 252-605`  
- `src/diffusers/schedulers/scheduling_ddim.py:51-184, 247-359`  
- `src/diffusers/schedulers/scheduling_pndm.py:28-150`  
- `src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:35-145`  
- `src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:34-157`  
- `src/diffusers/schedulers/scheduling_euler_discrete.py:279-310`  
- `src/diffusers/configuration_utils.py:87-103`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3.py](src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3.py)
- [src/diffusers/utils/__init__.py](src/diffusers/utils/__init__.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Purpose and Scope

The Configuration System provides the foundation for managing initialization parameters, serialization, and loading of all components in the Diffusers library. This system enables models, pipelines, and schedulers to save their settings to JSON files and reconstruct themselves from configuration dictionaries, facilitating model sharing via the Hugging Face Hub and ensuring reproducibility.

For information about loading pretrained models and saving, see [Loading and Saving](2.5). For scheduler-specific configuration, see [Scheduler System](2.3). For pipeline-specific configuration, see [DiffusionPipeline System](2.1).

Sources: [src/diffusers/configuration_utils.py:87-726]()

## Overview

The configuration system is built around the `ConfigMixin` base class, which provides:

- Automatic parameter registration during initialization,
- Immutable configuration storage using `FrozenDict`,
- JSON serialization and deserialization of configurations,
- Hub integration for configuration downloading and caching,
- Instantiation from config dictionaries via `from_config` class method.

All major components (pipelines, models, schedulers) inherit from or utilize `ConfigMixin` to manage their configuration state.

Key components include:

| Component or Decorator       | Role                                                    | Location                                                     |
|-----------------------------|---------------------------------------------------------|--------------------------------------------------------------|
| `ConfigMixin`               | Base class managing configuration lifecycle             | `src/diffusers/configuration_utils.py:87-750`                |
| `FrozenDict`                | Immutable ordered dictionary for configuration storage  | `src/diffusers/configuration_utils.py:55-85`                 |
| `register_to_config`        | Decorator/method to auto-register `__init__` params     | Implicitly used via decorator on `__init__` in schedulers    |
| Configuration JSON files    | Persistent storage of configurations                     | `config.json`, `scheduler_config.json` etc.                  |

Sources: [src/diffusers/configuration_utils.py:55-726]()

---

## ConfigMixin Architecture

The `ConfigMixin` class is the core of configuration management, grouping all config parameters in an immutable `FrozenDict` named `_internal_dict`. It defines properties and methods for saving, loading, and instantiating configurations.

### Class Structure and Data Flow

```mermaid
graph TB
    subgraph "ConfigMixin [src/diffusers/configuration_utils.py:87]"
        C["ConfigMixin"] --> ID["_internal_dict: FrozenDict"]
        C --> CN["config_name: str"]
        C --> RJ["to_json_string(), to_json_file()"]
        C --> RS["save_config() / load_config()"]
        C --> FC["from_config()"]
    end
    subgraph "FrozenDict [src/diffusers/configuration_utils.py:55]"
        FD["FrozenDict"] --> OD["OrderedDict"]
        FD --> IMM["Immutable ops with exceptions"]
    end
    
    ID --> FD
```

- `_internal_dict` wraps all registered arguments in a `FrozenDict`, ensuring immutability after initialization.
- `config_name` points to the default JSON filename when saving/loading.
- Serialization methods convert configs to/from JSON files or strings.
- `from_config()` allows creating component instances from a plain config dictionary.
- `FrozenDict` extends `OrderedDict` but forbids modification operations.

Sources: [src/diffusers/configuration_utils.py:55-85](), [src/diffusers/configuration_utils.py:87-726]()

---

## Configuration Registration

### `register_to_config` Decorator and Method

To automatically track initialization parameters, classes use the `@register_to_config` decorator on their `__init__` methods. This decorator:

- Captures parameters passed to `__init__`,
- Calls `register_to_config` method internally,
- Stores parameters in `_internal_dict` as a frozen dict.

Example usage in a scheduler:

```python
@register_to_config
def __init__(self, num_train_timesteps=1000, beta_start=0.0001, beta_end=0.02, ...):
    ...
```

Internally, `register_to_config` does:

- Validates presence of `config_name`,
- Removes the `kwargs` argument if present to handle deprecation,
- Merges new parameters with existing `_internal_dict`,
- Ensures `_internal_dict` is a `FrozenDict`.

```mermaid
sequenceDiagram
    participant User
    participant Component["Model/Scheduler/Pipeline"]
    participant ConfigMixin
    participant FrozenDict
    
    User->>Component: "__init__(params)"
    Component->>ConfigMixin: "register_to_config(params)"
    ConfigMixin->>ConfigMixin: "Check config_name defined"
    ConfigMixin->>ConfigMixin: "Remove kwargs if present"
    ConfigMixin->>ConfigMixin: "Merge with existing config dict"
    ConfigMixin->>FrozenDict: "Create new frozen dictionary"
    FrozenDict-->>ConfigMixin: "Immutable config"
    ConfigMixin-->>Component: "Configuration set"
    Component-->>User: "Initialization complete"
```

This pattern is essential for all schedulers and models, such as `DDPMScheduler` and `DDIMScheduler`.

Sources:
[src/diffusers/configuration_utils.py:142-158](), [src/diffusers/schedulers/scheduling_ddpm.py:119-172](), [src/diffusers/schedulers/scheduling_ddim.py:139-165]()

### `FrozenDict` Class: Immutable Configuration Container

`FrozenDict` is a subclass of `OrderedDict` that prohibits mutation after construction, enforcing immutability for configuration storage. This prevents accidental modification of stored parameters.

| Method          | Behavior                                                                         |
|-----------------|----------------------------------------------------------------------------------|
| `__init__`      | Sets attributes as properties and marks the dict as frozen                      |
| `__setitem__`   | Raises Exception if tried to modify after frozen                                |
| `__delitem__`   | Raises Exception                                                                |
| `setdefault`    | Raises Exception                                                                |
| `pop`           | Raises Exception                                                                |
| `update`        | Raises Exception                                                                |
| `__setattr__`   | Raises Exception if frozen, prevents attribute changes after initialization      |

This guarantees configuration stability throughout an object's lifecycle.

Sources: [src/diffusers/configuration_utils.py:55-85]()

---

## Configuration Serialization and Deserialization

### Saving Configuration to JSON Files

`ConfigMixin` includes multiple methods for saving configurations, supporting both local filesystem and remote uploads.

| Method                  | Description                                      | Parameters                                   | Output                        |
|-------------------------|------------------------------------------------|----------------------------------------------|-------------------------------|
| `save_config`           | Save config JSON to a directory                 | `save_directory`, `push_to_hub`, `repo_id`  | JSON file saved locally or pushed to Hub |
| `to_json_file`           | Save config JSON to specified file path         | `json_file_path`                             | Writes JSON to file            |
| `to_json_string`         | Return the config as a JSON formatted string    | None                                         | JSON string                   |
| `to_diff_dict`           | Return only parameters differing from defaults  | None                                         | Dict of parameters differing from default |

`save_config` is used by components to persist their configuration as a JSON file named according to `config_name` (often `config.json`).

Additional metadata fields included in saved JSON:

- `_class_name`: class name of the component,
- `_diffusers_version`: version of the diffusers library at save time,
- `_module`: import path of the component.

Sources: [src/diffusers/configuration_utils.py:177-221](), [src/diffusers/configuration_utils.py:539-646]()

### Loading Configuration from JSON or Remote

The `load_config` class method handles loading JSON configuration from:

- Local files or directories,
- Hugging Face hub repositories,
- Subfolders inside repositories,
- Special Diffusion Data Universal Format (DDUF) archive files.

The loading logic is:

```mermaid
flowchart TD
    Start["load_config(pretrained_model_name_or_path)"] --> CheckType["Determine if input is file, directory, or repo ID"]
    
    CheckType --> IsFile["Path is file?"]
    CheckType --> IsDir["Path is directory?"]
    CheckType --> IsHub["Path is Hub repo ID?"]
    
    IsFile --> FileLoad["Use path as config file"]
    IsDir --> DirLoad["Join path with config_name"]
    IsHub --> HubDownload["Download config via hf_hub_download()"]
    
    DirLoad --> DirSubfolder["Join path + subfolder + config_name"]
    
    FileLoad --> ParseJson["Read and parse JSON config"]
    DirSubfolder --> ParseJson
    HubDownload --> ParseJson
    
    ParseJson --> ExtractCommit["Extract commit hash for caching metadata"]
    ExtractCommit --> ReturnConfig["Return config dict"]
```

For archives (DDUF files), a helper method `_get_config_file_from_dduf` extracts the embedded JSON configuration.

Sources: [src/diffusers/configuration_utils.py:334-514](), [src/diffusers/configuration_utils.py:516-569]()

---

## Configuration-Based Instantiation

### `from_config` Class Method

`from_config` allows reconstructing components from a configuration dictionary or loaded JSON. It:

1. Extracts usable initialization arguments using `extract_init_dict`,
2. Invokes the class constructor with these arguments,
3. Applies any “hidden” parameters (those starting with `_`) to the internal config after instantiation,
4. Returns the instantiated component.

```mermaid
sequenceDiagram
    participant User
    participant ConfigMixin
    participant ExtractInitDict["extract_init_dict()"]
    participant ComponentCls["component.__init__()"]
    
    User->>ConfigMixin: "from_config(config_dict, **kwargs)"
    ConfigMixin->>ExtractInitDict: "extract_init_dict(config, **kwargs)"
    ExtractInitDict-->>ConfigMixin: "init_dict, unused_kwargs, hidden_dict"
    ConfigMixin->>ComponentCls: "__init__(**init_dict)"
    ComponentCls-->>ConfigMixin: "instance"
    ConfigMixin->>ConfigMixin: "register_to_config(hidden_dict)"
    ConfigMixin-->>User: "instance"
```

This method is crucial for enabling loading from saved configs or Hub repos.

Sources: [src/diffusers/configuration_utils.py:223-332](), [src/diffusers/configuration_utils.py:648-726]()

### `extract_init_dict`

This utility method divides a config dictionary into three parts:

| Part          | Meaning                                                                                               |
|---------------|-----------------------------------------------------------------------------------------------------|
| `init_dict`   | Parameters that match the class `__init__` signature (used as arguments for initialization).         |
| `unused_kwargs` | Parameters not appearing in `__init__` but present in config (possibly overrides).                   |
| `hidden_dict` | Parameters with keys starting with `_`; internal metadata or special flags not passed during init.   |

This enables a clean initialization while preserving extra metadata.

Sources: [src/diffusers/configuration_utils.py:648-726]()

---

## Configuration Attribute Access

To maintain API backward compatibility, `ConfigMixin` overrides `__getattr__` to allow deprecated direct access to config attributes on the object instance (e.g., accessing `scheduler.num_train_timesteps` instead of `scheduler.config.num_train_timesteps`). When such an attribute is accessed, a deprecation warning is emitted, and the value is fetched from `_internal_dict`.

This fosters migration toward explicit config usage without breaking existing code.

Sources: [src/diffusers/configuration_utils.py:159-175]()

---

## Advanced Configuration Features

### Configuration Differentiation: `to_diff_dict`

`to_diff_dict` returns only those parameters in the configuration that differ from class defaults. This supports minimal config saving by excluding default-valued parameters.

The internal steps are:

- Inspect the class `__init__` signature,
- Compare each config param to its default value,
- Keep only those that differ,
- Always include internal metadata parameters starting with `_`.

This method underpins efficient config persistence and transfer.

Sources: [src/diffusers/configuration_utils.py:607-646]()

### DDUF File Support

Special handling exists for Diffusion Data Universal Format (DDUF) archive files:

- DDUF archives combine model weights and configs,
- `load_config` detects such archives and extracts the relevant `config.json` internally,
- This supports unified checkpoint and configuration packaging.

Sources: [src/diffusers/configuration_utils.py:409-431](), [src/diffusers/configuration_utils.py:516-569]()

---

# Summary Diagram Bridging Natural Language to Code Entities

```mermaid
graph TD
    NL_ConfigSys["Natural Language: Configuration System"]

    NL_ConfigSys -->|Base class for configurations| Code_ConfigMixin["`ConfigMixin` configuration_utils.py:87"]
    NL_ConfigSys -->|Immutable config storage| Code_FrozenDict["`FrozenDict` configuration_utils.py:55"]
    NL_ConfigSys -->|Decorator to register __init__ args| Code_RegisterToConfig["`@register_to_config` configuration_utils.py"]
    NL_ConfigSys -->|Save/load configs as JSON| Code_SaveLoadConfig["`save_config()`, `load_config()` configuration_utils.py:177, 334"]
    NL_ConfigSys -->|Create from config dict| Code_FromConfig["`from_config()` configuration_utils.py:223"]

    Code_ConfigMixin --> Code_FrozenDict
    Code_ConfigMixin --> Code_RegisterToConfig
    Code_ConfigMixin --> Code_SaveLoadConfig
    Code_ConfigMixin --> Code_FromConfig
```

Sources: [src/diffusers/configuration_utils.py:55-726]()

---

# Mermaid Diagram of Configuration Data Flow During Instantiation and Saving

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant ConfigMixin
    participant FrozenDict
    participant FileSystem

    User->>Component: "Instantiate with params (__init__)"
    Component->>ConfigMixin: "register_to_config(params)"
    ConfigMixin->>FrozenDict: "Create immutable config dict"
    FrozenDict-->>ConfigMixin: "Frozen config stored internally"
    ConfigMixin-->>Component: "Component ready with config"

    Component->>ConfigMixin: "save_config(directory)"
    ConfigMixin->>FileSystem: "Write _internal_dict + metadata as JSON file"
    FileSystem-->>ConfigMixin: "File saved"
    ConfigMixin-->>Component: "Save complete"
```

Sources: [src/diffusers/configuration_utils.py:177-221](), [src/diffusers/configuration_utils.py:87-158]()

---

# References & Sources

- `src/diffusers/configuration_utils.py:55-85, 87-750`
- `src/diffusers/schedulers/scheduling_ddpm.py:119-172`
- `src/diffusers/schedulers/scheduling_ddim.py:139-165`

---

# Page: Loading and Saving

# Loading and Saving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/model_loading_utils.py](src/diffusers/models/model_loading_utils.py)
- [src/diffusers/models/transformers/transformer_minimax_h3.py](src/diffusers/models/transformers/transformer_minimax_h3.py)
- [src/diffusers/modular_pipelines/minimax_h3/before_denoise.py](src/diffusers/modular_pipelines/minimax_h3/before_denoise.py)
- [src/diffusers/modular_pipelines/p_h3_image/before_denoise.py](src/diffusers/modular_pipelines/p_h3_image/before_denoise.py)
- [src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py](src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py)
- [src/diffusers/pipelines/pipeline_loading_utils.py](src/diffusers/pipelines/pipeline_loading_utils.py)
- [src/diffusers/pipelines/pipeline_utils.py](src/diffusers/pipelines/pipeline_utils.py)
- [src/diffusers/pipelines/stable_diffusion/__init__.py](src/diffusers/pipelines/stable_diffusion/__init__.py)
- [src/diffusers/utils/import_utils.py](src/diffusers/utils/import_utils.py)
- [tests/models/test_modeling_common.py](tests/models/test_modeling_common.py)
- [tests/models/test_models_auto.py](tests/models/test_models_auto.py)
- [tests/models/transformers/test_models_transformer_minimax_h3.py](tests/models/transformers/test_models_transformer_minimax_h3.py)
- [tests/models/unets/test_models_unet_2d_condition.py](tests/models/unets/test_models_unet_2d_condition.py)
- [tests/modular_pipelines/test_modular_pipelines_custom_blocks.py](tests/modular_pipelines/test_modular_pipelines_custom_blocks.py)
- [tests/pipelines/test_pipelines.py](tests/pipelines/test_pipelines.py)
- [utils/generate_model_tests.py](utils/generate_model_tests.py)

</details>



This page documents the loading and saving mechanisms in the Diffusers library. Diffusers supports loading models from three primary sources:

- **Hugging Face Hub** repositories
- **Local directories** containing saved pipeline/model files
- **Single checkpoint files** such as `.ckpt` or `.safetensors` files, including the legacy DDUF format (deprecated)

All loadable components, including models, schedulers, and pipelines, share a common interface built around `from_pretrained()` and `save_pretrained()`, enabling ease of use and consistent behavior.

**Key Topics Covered:**
- Loading pipelines and models from Hub, local, or single file sources
- State dict handling, conversion, and integrity checks
- Support for sharded checkpoints with indexing and parallel loading
- File format support (SafeTensors, PyTorch `.bin`, GGUF)
- Device mapping and optimized loading with Accelerate
- Legacy DDUF pipeline loading behavior and deprecation
- Saving models and pipelines back to disk or Hub

---

## Loading Sources and Entry Points

Diffusers supports three main loading paths for pipelines and models:

### 1. Hugging Face Hub Loading

Loading directly from a Hub repository by specifying a model ID downloads the necessary files using `huggingface_hub.snapshot_download()` and caches them locally. For example:

```python
pipe = DiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")
```

- The method downloads the model repository files including the `model_index.json` which defines the pipeline components.
- Files are cached locally in the standard cache directory (e.g., `~/.cache/huggingface/hub`).
- Diffusers supports loading with device mapping and dtype specification to optimize for hardware.

### 2. Local Directory Loading

Loading from a directory containing saved files locally. This directory should mirror the Diffusers pipeline folder structure with a `model_index.json` specifying components:

```python
pipe = DiffusionPipeline.from_pretrained("/path/to/saved_pipeline")
```

- Diffusers will load the pipeline and its components from the local files without downloading anything.
- Useful for offline usage or for loading custom fine-tuned checkpoints.

### 3. Single Checkpoint File Loading

Loading models from a single checkpoint file (e.g., `.ckpt`, `.safetensors`). This is a specialized use case enabling loading legacy or custom checkpoints:

```python
pipe = DiffusionPipeline.from_single_file("model.safetensors")
```

- Under the hood, the checkpoint state dictionary is converted to the required Diffusers format.
- This method supports `.ckpt` and `.safetensors` formats.
- DDUF (Diffusers Distributed Universal Format) loading from single archives was deprecated and removed.

### Loading Flow Diagram

```mermaid
graph TB
    subgraph Hub_Loading
        Hub["DiffusionPipeline.from_pretrained('org/model')"]
        HubDownload["snapshot_download()<br/>(pipeline_utils.py:853-897)"]
        HubCache["Cache directory ~/.cache/huggingface/hub"]
    end
    
    subgraph Local_Loading
        Local["DiffusionPipeline.from_pretrained('/path/to/model')"]
        LocalRead["Read model files from local directory"]
        LocalFiles["Load model_index.json + components per config"]
    end
    
    subgraph Single_File_Loading
        SingleFile["DiffusionPipeline.from_single_file('model.ckpt')"]
        LoadCheckpoint["load_single_file_checkpoint()<br/>(single_file_utils.py:66)"]
        ConvertStateDict["Convert state dict to Diffusers format"]
    end
    
    Hub --> HubDownload
    HubDownload --> HubCache
    HubCache --> LoadPipeline["Assemble pipeline components"]
    
    Local --> LocalRead
    LocalRead --> LocalFiles
    LocalFiles --> LoadPipeline
    
    SingleFile --> LoadCheckpoint
    LoadCheckpoint --> ConvertStateDict
    ConvertStateDict --> LoadPipeline
```

**Sources:** [src/diffusers/pipelines/pipeline_utils.py:597-1105](), [src/diffusers/loaders/single_file_model.py:83-181](), [src/diffusers/loaders/single_file_utils.py:66-67]()

---

## The `from_pretrained()` / `save_pretrained()` Pattern

All core components—models, schedulers, and pipelines—in the Diffusers library implement a common loading and saving interface:

- `ConfigMixin` provides `load_config()` and `save_config()` methods for configuration.
- `ModelMixin` extends `ConfigMixin` with state dict handling and I/O for models.
- `SchedulerMixin` (not shown fully here) manages scheduler loading and saving.
- `DiffusionPipeline` integrates loading of all pipeline subcomponents.

### Class Hierarchy and Interfaces

```mermaid
graph TB
    ConfigMixin["ConfigMixin<br/>(configuration_utils.py)"]
    ModelMixin["ModelMixin<br/>(models/modeling_utils.py)"]
    SchedulerMixin["SchedulerMixin<br/>(schedulers/scheduling_utils.py)"]
    DiffusionPipeline["DiffusionPipeline<br/>(pipelines/pipeline_utils.py)"]
    
    UNet["UNet2DConditionModel"]
    VAE["AutoencoderKL"]
    Scheduler["DDIMScheduler"]
    Pipeline["StableDiffusionPipeline"]
    
    ConfigMixin --> ModelMixin
    ConfigMixin --> SchedulerMixin
    ConfigMixin --> DiffusionPipeline
    
    ModelMixin --> UNet
    ModelMixin --> VAE
    SchedulerMixin --> Scheduler
    DiffusionPipeline --> Pipeline
    
    ConfigMixin -.provides.-> load_config["load_config()<br/>save_config()"]
    ModelMixin -.provides.-> model_methods["from_pretrained()<br/>save_pretrained()"]
    DiffusionPipeline -.provides.-> pipe_methods["from_pretrained()<br/>save_pretrained()"]
```

- `from_pretrained()` typically takes a repo ID or local path, downloads or loads files, parses config, initializes model/pipeline class, loads weights, and returns an instantiated HuggingFace Diffusers object.
- Correspondingly, `save_pretrained()` saves weights, configs, and auxiliary files back to disk or Hub.

**Sources:** [src/diffusers/models/modeling_utils.py:233-255](), [src/diffusers/pipelines/pipeline_utils.py:198-214]()

---

## Pipeline Loading Architecture

### `model_index.json` Structure

A key file in pipeline directories is `model_index.json`. It describes pipeline components—e.g., `unet`, `vae`, `scheduler`—and maps them to specific model classes and subdirectories. The pipeline uses this to dynamically load and instantiate the correct classes.

### Pipeline Loading Flow

```mermaid
graph TB
    User["DiffusionPipeline.from_pretrained()"]
    
    subgraph Step_1_Fetch_Index
        LoadIndex["Load model_index.json"]
        ParseIndex["Parse component list and class info"]
    end
    
    subgraph Step_2_Load_Components
        LoadSub["load_sub_model()<br/>(pipeline_loading_utils.py:714-990)"]
    end
    
    subgraph Step_3_Assemble
        RegisterModules["register_modules()"]
        InitPipeline["Pipeline __init__() with components"]
    end
    
    User --> LoadIndex
    LoadIndex --> ParseIndex
    ParseIndex --> LoadSub
    LoadSub --> RegisterModules
    RegisterModules --> InitPipeline
```

Each component module loads independently:
- Checks file formats, variants, and sharding.
- Loads model weights with device mapping and dtype options.
- Wraps components with transforms if needed.

**Sources:** [src/diffusers/pipelines/pipeline_utils.py:597-1105](), [src/diffusers/pipelines/pipeline_loading_utils.py:714-990]()

---

## Model Loading and Sharding

### Model Loading Flow via `ModelMixin.from_pretrained()`

This method orchestrates:

1. Loading config JSON to get model args.
2. Instantiating an empty model with those args.
3. Loading model weights from a checkpoint into a state dict.
4. Loading the state dict into the model.
5. Returning the model ready for inference or fine-tuning.

```mermaid
graph TB
    FromPretrained["ModelMixin.from_pretrained()"]
    
    subgraph Initialization
        LoadConfig["load_config()"]
        CreateEmpty["Create model instance from config"]
    end
    
    subgraph Weight_Loading
        LoadSD["load_state_dict()<br/>(model_loading_utils.py:75-108)"]
        Assign["model.load_state_dict()"]
    end
    
    FromPretrained --> LoadConfig
    LoadConfig --> CreateEmpty
    CreateEmpty --> LoadSD
    LoadSD --> Assign
```

- Loading supports SafeTensors and PyTorch `.bin` formats with fallback.
- Supports legacy checkpoint conversion and model variant handling.
- Can load partial weights with warnings for missing keys.
  
### Sharded Checkpoints for Large Models

To handle large models that don't fit in a single file:

- The system looks for an index file like `diffusion_pytorch_model.safetensors.index.json`.
- The index maps parameters to sharded weight files.
- Diffusers loads shards in parallel using a thread pool for speed.
- Shards are assigned to devices according to the `device_map`.

Workflow:

1. `_fetch_index_file()` locates and loads the index that maps parameter names to shards.
2. `_load_shard_files_with_threadpool()` uses concurrent futures to load shard files in parallel.
3. `_load_shard_file()` assigns each shard's weights to target device memory.

**Sources:** [src/diffusers/models/model_loading_utils.py:656-723](), [src/diffusers/models/model_loading_utils.py:282-327]()

---

## File Format Support

### SafeTensors Format

- Diffusers prefers SafeTensors due to security, speed, and smaller memory footprint on loading.
- The `use_safetensors` flag in `from_pretrained()` controls format preference.
- Utility `is_safetensors_compatible()` detects whether all components have matching SafeTensors files.
- Diffusers can automatically fall back to `.bin` if `.safetensors` is not fully available for all components.

### Model Variants

- Models may have variants suffixes (e.g., `fp16`).
- The loader filters compatible files with `variant_compatible_siblings()` and regex filters.
- This allows loading mixed precision or quantized variants transparently.

### GGUF Format

- Diffusers supports GGUF quantized checkpoint format for specific quantizers.
- Loading uses specialized loaders to convert GGUF format to PyTorch weights.

---

## Advanced Loading Scenarios

### Low CPU Memory Usage Mode

- Enabled by default if PyTorch >= 1.9.0 and `accelerate` available.
- Instantiates the model on a meta device (zero-cost allocation).
- Loads weights one param at a time into CPU or device memory, thus minimizing peak RAM usage.
- Ideal for loading very large models on limited hardware.

### Device Mapping and Quantization

- Passing a `device_map` allows placing model parts on specified GPU(s) or CPU.
- The library integrates with `accelerate` to infer optimal device splits.
- Quantization-aware loading using `DiffusersAutoQuantizer` adapts weights for bitsandbytes or other quantizers.

### Group Offloading Support

- Uses `GroupOffloadingConfig` and `ModuleGroup` abstractions to offload groups of modules on demand.
- Relies on hooks that move parameters between CPU and CUDA dynamically.
- Employs `AlignDevicesHook` and `CpuOffload` modules from `accelerate` under the hood.
- Enables larger models to be loaded and run by offloading infrequently used weights.

---

## DDUF Files (Diffusers Distributed Universal Format)

Legacy pipeline packaging format packing all components into a single archive.

- `_download_dduf_file()` manages DDUF downloads and verifies hashes.
- `read_dduf_file()` accesses internal objects.
- **DDUF pipeline loading is deprecated and removed** — users should use the standard Diffusers directory format with `model_index.json`.
- Attempts to load DDUF files raise errors with guidance to switch to the new format.

**Sources:** [src/diffusers/pipelines/pipeline_loading_utils.py:1025-1080](), [src/diffusers/pipelines/pipeline_utils.py:770-781]()

---

## Summary of Key Functions and Their Locations

| Action                            | Function/Method                         | Source File and Lines                             |
|----------------------------------|---------------------------------------|--------------------------------------------------|
| Load Pipeline                    | `DiffusionPipeline.from_pretrained()` | [src/diffusers/pipelines/pipeline_utils.py:597]() |
| Load Single Checkpoint           | `load_single_file_checkpoint()`       | [src/diffusers/loaders/single_file_utils.py:66]() |
| Load Model Weights               | `ModelMixin.from_pretrained()`        | [src/diffusers/models/modeling_utils.py:1213-1551]() |
| Load State Dict                 | `load_state_dict()`                    | [src/diffusers/models/model_loading_utils.py:75]() |
| Save Model or Pipeline          | `save_pretrained()`                    | [src/diffusers/models/modeling_utils.py:651]() |
| Sharded Model Loading            | `_load_shard_files_with_threadpool()` | [src/diffusers/models/model_loading_utils.py:677]() |
| Determine Device Map           | `_determine_device_map()`              | [src/diffusers/models/model_loading_utils.py:68]() |
| DDUF File Handling (deprecated) | `_download_dduf_file()`                 | [src/diffusers/pipelines/pipeline_loading_utils.py:1025]() |

---

# Developer-Oriented Diagram Bridging Natural Language and Code Entities

### Loading Mechanisms and Key Entities

```mermaid
graph LR
  A["DiffusionPipeline.from_pretrained()"] --> B["snapshot_download()"]
  B --> C["Cache ~/.cache/huggingface/hub"]
  B --> D["model_index.json"]
  D --> E["load_sub_model()"]
  
  E --> F["ModelMixin.from_pretrained()"]
  F --> G["instantiate using config"]
  F --> H["load_state_dict()"]
  H --> I["_load_shard_files_with_threadpool()"]
  
  I --> J["Shard files loaded in parallel"]
  J --> K["Weights assigned to device_map"]
  
  E --> L["SchedulerMixin.from_pretrained()"]
  E --> M["Load other components similarly"]
  
  A --> N["from_single_file()"]
  N --> O["load_single_file_checkpoint()"]
  O --> P["Convert checkpoint to Diffusers format"]
  P --> E
```
**Sources:** [src/diffusers/pipelines/pipeline_utils.py:597-1105](), [src/diffusers/models/model_loading_utils.py:282-327](), [src/diffusers/loaders/single_file_utils.py:66-67]()

### Saving Mechanisms and Key Entities

```mermaid
graph LR
  U["save_pretrained()"] --> V["ModelMixin.save_pretrained()"]
  V --> W["Save config.json, model_weights.safetensors"]
  V --> X["split_torch_state_dict_into_shards()"]
  V --> Y["PushToHubMixin.push_to_hub()"]
  U --> Z["DiffusionPipeline.save_pretrained()"]
  Z --> V
  Z --> AA["model_index.json describing components"]
```
**Sources:** [src/diffusers/models/modeling_utils.py:651-700](), [src/diffusers/pipelines/pipeline_utils.py:198-214]()

---

# Notes

- The loading code automatically handles many edge cases: format compatibility, multi-file shards, device mapping, and quantized variants.
- Parallel loading and low CPU memory techniques significantly speed up and reduce system requirements.
- SafeTensors is strongly preferred for security and loading performance.
- Legacy formats like DDUF are no longer supported; users should convert or save pipelines with the new directory structure.

---

# References for Further Reading

- Pipeline loading: [src/diffusers/pipelines/pipeline_utils.py:597-1105]()
- Pipeline loading utils and sharded loading: [src/diffusers/pipelines/pipeline_loading_utils.py:700-990]()
- Model loading and state dict management: [src/diffusers/models/modeling_utils.py:1213-1551]()
- State dict loading helpers: [src/diffusers/models/model_loading_utils.py:50-120]()
- Single file loading: [src/diffusers/loaders/single_file_utils.py:60-100]()
- Hub integration and caching: [src/diffusers/pipelines/pipeline_utils.py:850-905]()

Sources:  
[src/diffusers/pipelines/pipeline_utils.py:597-1105](), [src/diffusers/models/modeling_utils.py:1213-1551](), [src/diffusers/models/model_loading_utils.py:656-723](), [src/diffusers/pipelines/pipeline_loading_utils.py:700-990](), [src/diffusers/loaders/single_file_utils.py:60-100]()

---

# Page: Distributed Inference: Tensor and Context Parallelism

# Distributed Inference: Tensor and Context Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/parallel.md](docs/source/en/api/parallel.md)
- [docs/source/en/api/pipelines/helios.md](docs/source/en/api/pipelines/helios.md)
- [docs/source/en/hybrid_inference/overview.md](docs/source/en/hybrid_inference/overview.md)
- [docs/source/en/optimization/context_parallelism.md](docs/source/en/optimization/context_parallelism.md)
- [docs/source/en/optimization/data_parallelism.md](docs/source/en/optimization/data_parallelism.md)
- [docs/source/en/optimization/device_map.md](docs/source/en/optimization/device_map.md)
- [docs/source/en/optimization/memory.md](docs/source/en/optimization/memory.md)
- [docs/source/en/optimization/tensor_parallelism.md](docs/source/en/optimization/tensor_parallelism.md)
- [docs/source/en/training/distributed_inference.md](docs/source/en/training/distributed_inference.md)
- [src/diffusers/hooks/context_parallel.py](src/diffusers/hooks/context_parallel.py)
- [src/diffusers/hooks/tensor_parallel.py](src/diffusers/hooks/tensor_parallel.py)
- [src/diffusers/models/_modeling_parallel.py](src/diffusers/models/_modeling_parallel.py)
- [src/diffusers/models/modeling_utils.py](src/diffusers/models/modeling_utils.py)
- [tests/models/test_parallelism_conditional_layers.py](tests/models/test_parallelism_conditional_layers.py)
- [tests/models/testing_utils/parallelism.py](tests/models/testing_utils/parallelism.py)

</details>



This page details the distributed inference infrastructure built into the Hugging Face Diffusers library, focusing on Tensor Parallelism (TP) and Context Parallelism (CP). It covers configuration classes (`TensorParallelConfig`, `ContextParallelConfig`), declarative model plans (`_tp_plan`, `_cp_plan`), device mesh topologies, and the hook-based and `DTensor`-based sharding mechanisms implemented across `src/diffusers/models/_modeling_parallel.py` [src/diffusers/models/_modeling_parallel.py:1-144](), `src/diffusers/hooks/tensor_parallel.py` [src/diffusers/hooks/tensor_parallel.py:1-151](), and `src/diffusers/hooks/context_parallel.py` [src/diffusers/hooks/context_parallel.py:1-166]().

---

## 1. Parallelism Configuration & Device Meshes

Distributed inference in Diffusers relies on explicit configuration objects that initialize PyTorch distributed process groups and device meshes. 

### Configuration Classes
- [`TensorParallelConfig`]([src/diffusers/models/_modeling_parallel.py:1]()) manages the tensor parallelism degree (`tp_degree`) and associated device group ranks.
- [`ContextParallelConfig`]([src/diffusers/models/_modeling_parallel.py:40-89]()) manages the sequence-splitting topologies across two primary dimensions: **Ring Attention** (`ring_degree`) and **Ulysses Attention** (`ulysses_degree`).

```mermaid
graph TD
    Config["ModelMixin.enable_parallelism"] --> TP["TensorParallelConfig"]
    Config --> CP["ContextParallelConfig"]
    CP --> Ring["ring_degree src/diffusers/models/_modeling_parallel.py"]
    CP --> Ulysses["ulysses_degree src/diffusers/models/_modeling_parallel.py"]
    CP --> Mesh["DeviceMesh src/diffusers/models/_modeling_parallel.py"]
```
*Sources: [src/diffusers/models/_modeling_parallel.py:40-89]()*, [tests/models/testing_utils/parallelism.py:24-32]()

The [`ContextParallelConfig`]([src/diffusers/models/_modeling_parallel.py:40-89]()) validation logic checks that either `ring_degree > 1` or `ulysses_degree > 1`, ensures mutually exclusive options for "anything" modes (`ring_anything` and `ulysses_anything`), and binds or constructs a `torch.distributed.device_mesh.DeviceMesh` with dimension names `("ring", "ulysses")` [src/diffusers/models/_modeling_parallel.py:100-137]().

---

## 2. Declarative Model Plans: `_tp_plan` and `_cp_plan`

Models in Diffusers declare how they can be sharded using class-level dictionary attributes: `_tp_plan` for tensor parallelism and `_cp_plan` for context parallelism. These plans map submodule glob patterns to sharding specifications or execution hooks.

### Conditional Plans
When model architectures feature optional components (e.g., conditional token embedders or specialized gating layers), plans wrap target entries using the [`Conditional`]([tests/models/testing_utils/parallelism.py:27]()) wrapper. If the module is missing or set to `None` during initialization, the parallelism setup routine gracefully skips the rule and logs the event at the debug level [tests/models/testing_utils/parallelism.py:82-99](), [src/diffusers/hooks/context_parallel.py:90-123]().

```mermaid
graph TD
    Model["ModelMixin subclass"] --> TPPlan["_tp_plan dict"]
    Model --> CPPlan["_cp_plan dict"]
    TPPlan --> GlobMatch["Glob Pattern Matching eg blocks.*.up_proj"]
    CPPlan --> ConditionalWrap["Conditional Wrapper src/diffusers/models/_modeling_parallel.py"]
    ConditionalWrap --> OptionalSubmodule["Optional Submodule Check"]
```
*Sources: [tests/models/testing_utils/parallelism.py:82-99](), [src/diffusers/hooks/context_parallel.py:81-125]()*

---

## 3. Tensor Parallelism Implementation & Sharding Hooks

Tensor parallelism shards large weight matrices across multiple accelerators to reduce per-device memory pressure and accelerate single-prompt inference via parallel matrix multiplications.

### Key Components
- **`PackedColwiseParallel` & `PackedRowwiseParallel`**: Handles fused projections with heterogeneous block structures (such as SwiGLU gate+linear projections or Q+K+V projections) [src/diffusers/hooks/tensor_parallel.py:28-50]().
- **`TPShardSpec`**: A `NamedTuple` describing parameter dimension sharding (`dim`) and block partitioning (`block_sizes`) [src/diffusers/hooks/tensor_parallel.py:82-93]().
- **`_local_shard`**: Extracts the specific rank's slice of a weight tensor or safetensors `PySafeSlice` along the sharded dimension, returning a contiguous local tensor suitable for initialization into a PyTorch `DTensor` [src/diffusers/hooks/tensor_parallel.py:95-117]().

```mermaid
graph TD
    Resolve["resolve_tp_shard_specs src/diffusers/hooks/tensor_parallel.py"] --> Spec["TPShardSpec src/diffusers/hooks/tensor_parallel.py"]
    Spec --> Extract["_local_shard src/diffusers/hooks/tensor_parallel.py"]
    Extract --> DTensor["DTensor Creation torch.distributed.tensor"]
    DTensor --> ParallelModel["Sharded Model Weights"]
```
*Sources: [src/diffusers/hooks/tensor_parallel.py:82-151]()*

---

## 4. Context Parallelism: Ring and Ulysses Attention

Context parallelism divides sequence dimensions across devices. Diffusers implements this via pre-forward and post-forward hook handlers: [`ContextParallelSplitHook`]([src/diffusers/hooks/context_parallel.py:146]()) and `ContextParallelGatherHook` [src/diffusers/hooks/context_parallel.py:105-112]().

### Data Flow during Context-Parallel Execution
1. **Input Splitting**: The `ContextParallelSplitHook` intercepts input activations (e.g., `hidden_states`) before the transformer block executes, splitting the sequence dimension across the ring or Ulysses mesh ranks [src/diffusers/hooks/context_parallel.py:146-166]().
2. **Attention Dispatch**: Attention computations execute using ring communication (sequential chunk rotation) or Ulysses communication (all-to-all head/sequence transposition).
3. **Output Gathering**: The `ContextParallelGatherHook` gathers and concatenates sequence shards back together where required by downstream modules [src/diffusers/hooks/context_parallel.py:107-112]().

```mermaid
graph TD
    Input["Input Hidden States"] --> SplitHook["ContextParallelSplitHook src/diffusers/hooks/context_parallel.py"]
    SplitHook --> RingOrUlysses["Ring / Ulysses Attention Execution"]
    RingOrUlysses --> GatherHook["ContextParallelGatherHook src/diffusers/hooks/context_parallel.py"]
    GatherHook --> Output["Reassembled Sequence Output"]
```
*Sources: [src/diffusers/hooks/context_parallel.py:81-166]()*

---

## 5. Initialization Flow & `ModelMixin.enable_parallelism`

When a model instance is loaded or converted for sharded execution, the initialization entrypoint ties together the configuration, plan resolution, and hook registration routines.

```mermaid
graph TD
    Init["Model.enable_parallelism config"] --> Check["Validate ParallelConfig Type"]
    Check --> TPCheck{Is Tensor Parallel?}
    TPCheck -->|Yes| ResolveTP["resolve_tp_shard_specs src/diffusers/hooks/tensor_parallel.py"]
    TPCheck -->|No| ResolveCP["apply_context_parallel src/diffusers/hooks/context_parallel.py"]
    ResolveTP --> Distribute["Distribute Shards across Mesh"]
    ResolveCP --> RegisterHooks["Register Split/Gather Hooks"]
```
*Sources: [src/diffusers/models/modeling_utils.py](), [src/diffusers/hooks/tensor_parallel.py:119-151](), [src/diffusers/hooks/context_parallel.py:81-125]()*

### Summary of Parallelism Strategies
| Strategy | Sharded Entity | Communication Primitives | Primary Benefit |
| :--- | :--- | :--- | :--- |
| **Tensor Parallelism** | Weight matrices (colwise/rowwise) | All-Reduce / DTensor ops | Reduces weight memory and lowers per-layer latency |
| **Context Parallelism** | Input sequence dimensions | P2P Ring passes / All-to-All | Reduces sequence activation memory for ultra-long video/image tokens |

*Sources: [docs/source/en/training/distributed_inference.md:19-29]()*, [src/diffusers/models/_modeling_parallel.py:40-89]()

---

# Page: Stable Diffusion Pipelines

# Stable Diffusion Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoderkl.md](docs/source/en/api/models/autoencoderkl.md)
- [docs/source/en/api/models/bria_transformer.md](docs/source/en/api/models/bria_transformer.md)
- [docs/source/en/api/models/ltx2_diffusion_decoder.md](docs/source/en/api/models/ltx2_diffusion_decoder.md)
- [docs/source/en/api/pipelines/bria_3_2.md](docs/source/en/api/pipelines/bria_3_2.md)
- [docs/source/en/api/pipelines/controlnet_sdxl.md](docs/source/en/api/pipelines/controlnet_sdxl.md)
- [docs/source/en/api/pipelines/cosmos3.md](docs/source/en/api/pipelines/cosmos3.md)
- [docs/source/en/api/pipelines/flux3.md](docs/source/en/api/pipelines/flux3.md)
- [docs/source/en/api/pipelines/minimax_h3_image.md](docs/source/en/api/pipelines/minimax_h3_image.md)
- [docs/source/en/api/pipelines/prx.md](docs/source/en/api/pipelines/prx.md)
- [docs/source/en/api/pipelines/sana_video.md](docs/source/en/api/pipelines/sana_video.md)
- [docs/source/en/api/pipelines/stable_diffusion/overview.md](docs/source/en/api/pipelines/stable_diffusion/overview.md)
- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md)

</details>



This page provides an overview of the Stable Diffusion pipeline family in the `diffusers` library. As a parent page, it introduces the high-level architecture and task-specific variants, linking to child pages for deep technical details.

Sources:
[docs/source/en/api/pipelines/stable_diffusion/overview.md:13-23]()

---

## Overview of the Stable Diffusion Family

The Stable Diffusion pipeline family includes text-to-image, image-to-image, inpainting, and guided generation pipelines built around latent diffusion models. These pipelines share core neural components—such as the VAE, text encoders, and UNet/Transformer backbones—managed by flexible loader and utility mixins.

For details on the base architecture and shared inference flow, see [Base Pipeline Architecture](#3.1).

Sources:
[docs/source/en/api/pipelines/stable_diffusion/overview.md:13-23]()

### Pipeline Architecture Overview

```mermaid
graph TB
    subgraph "Base Classes"
        DiffusionPipeline["DiffusionPipeline<br/>(pipeline_utils.py)"]
        StableDiffusionMixin["StableDiffusionMixin<br/>(pipeline_utils.py)"]
    end
    
    subgraph "Core SD Pipelines"
        StableDiffusionPipeline["StableDiffusionPipeline<br/>pipeline_stable_diffusion.py"]
        StableDiffusionImg2ImgPipeline["StableDiffusionImg2ImgPipeline<br/>pipeline_stable_diffusion_img2img.py"]
        StableDiffusionInpaintPipeline["StableDiffusionInpaintPipeline<br/>pipeline_stable_diffusion_inpaint.py"]
    end
    
    DiffusionPipeline --> StableDiffusionMixin
    StableDiffusionMixin --> StableDiffusionPipeline
    StableDiffusionMixin --> StableDiffusionImg2ImgPipeline
    StableDiffusionMixin --> StableDiffusionInpaintPipeline
```

Sources:
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161]()

---

## Sub-Topics and Child Page Links

- **Base Pipeline Architecture**: Common SD architecture including VAE, UNet, text encoder, scheduler, and inference flow. For details, see [Base Pipeline Architecture](#3.1).
- **Text-to-Image Pipeline**: `StableDiffusionPipeline`, prompt encoding, and classifier-free guidance. For details, see [Text-to-Image Pipeline](#3.2).
- **Image-to-Image and Inpainting**: img2img strength, latent encoding, and inpainting mask handling. For details, see [Image-to-Image and Inpainting](#3.3).
- **Stable Diffusion XL Pipelines**: SDXL dual text encoders, refiner, and model variants. For details, see [Stable Diffusion XL Pipelines](#3.4).
- **ControlNet and Conditional Generation**: ControlNet, T2I-Adapter, and control guidance parameters. For details, see [ControlNet and Conditional Generation](#3.5).
- **Community and Specialized Pipelines**: Community-contributed pipelines in `examples/community`. For details, see [Community and Specialized Pipelines](#3.6).

Sources:
[docs/source/en/api/pipelines/stable_diffusion/overview.md:27-114]()

---

## Natural Language Space to Code Entity Space Mappings

### Diagram 1: Core Generation and Editing Pipelines

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_T2I["Text-to-Image Generation"]
        NL_I2I["Image-to-Image Translation"]
        NL_Inpaint["Inpainting and Masking"]
    end

    subgraph "Code Entity Space"
        SDP["StableDiffusionPipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py"]
        SDI2I["StableDiffusionImg2ImgPipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py"]
        SDInpaint["StableDiffusionInpaintPipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py"]
    end

    NL_T2I --> SDP
    NL_I2I --> SDI2I
    NL_Inpaint --> SDInpaint
```

Sources:
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161](),
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-189](),
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-135]()

### Diagram 2: Conditional and Specialized Pipelines

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Control["Spatial Conditioning and ControlNet"]
        NL_Upscale["Super-Resolution Upscaling"]
    end

    subgraph "Code Entity Space"
        ControlNetPipe["StableDiffusionXLControlNetPipeline<br/>src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py"]
        UpscalePipe["StableDiffusionUpscalePipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py"]
    end

    NL_Control --> ControlNetPipe
    NL_Upscale --> UpscalePipe
```

Sources:
[docs/source/en/api/pipelines/controlnet_sdxl.md:37-41](),
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:78-84]()

---

# Page: Base Pipeline Architecture

# Base Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md)

</details>



This document explains the architectural foundation of Stable Diffusion (SD) pipelines in the Diffusers library. It provides an in-depth technical overview of the common components, design patterns, data flow, and key functions that form the core of all SD pipeline variants, including text-to-image, image-to-image, and inpainting pipelines.

The focus is on the essential building blocks shared across these pipelines: the Variational Autoencoder (VAE), UNet denoiser, text encoder, scheduler, and how they cooperate during inference.

For detailed usage of particular pipelines, see the sections on [Text-to-Image Pipeline](#3.2), [Image-to-Image and Inpainting](#3.3), and [Stable Diffusion XL Pipelines](#3.4). For the broader pipeline system architecture, see [DiffusionPipeline System (2.1)] [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md:1-23]().

---

## Class Hierarchy and Mixin Architecture

All Stable Diffusion pipelines follow a class hierarchy combining core pipeline infrastructure with multiple mixin loading and utility classes to modularly add functionality.

### Inheritance Structure

```mermaid
graph TB
    ConfigMixin["ConfigMixin<br/>(configuration_utils.py)"]
    PushToHubMixin["PushToHubMixin<br/>(hub_utils.py)"]
    DiffusionPipeline["DiffusionPipeline<br/>(pipeline_utils.py)"]
    StableDiffusionMixin["StableDiffusionMixin<br/>(pipeline_utils.py)"]
    TextualInversionLoaderMixin["TextualInversionLoaderMixin<br/>(loaders)"]
    StableDiffusionLoraLoaderMixin["StableDiffusionLoraLoaderMixin<br/>(loaders)"]
    IPAdapterMixin["IPAdapterMixin<br/>(loaders)"]
    FromSingleFileMixin["FromSingleFileMixin<br/>(loaders)"]
    
    StableDiffusionPipeline["StableDiffusionPipeline<br/>(pipeline_stable_diffusion.py:154)"]
    StableDiffusionImg2ImgPipeline["StableDiffusionImg2ImgPipeline<br/>(pipeline_stable_diffusion_img2img.py:182)"]
    StableDiffusionInpaintPipeline["StableDiffusionInpaintPipeline<br/>(pipeline_stable_diffusion_inpaint.py:128)"]
    StableDiffusionUpscalePipeline["StableDiffusionUpscalePipeline<br/>(pipeline_stable_diffusion_upscale.py:78)"]
    
    ConfigMixin --> DiffusionPipeline
    PushToHubMixin --> DiffusionPipeline
    
    DiffusionPipeline --> StableDiffusionPipeline
    StableDiffusionMixin --> StableDiffusionPipeline
    TextualInversionLoaderMixin --> StableDiffusionPipeline
    StableDiffusionLoraLoaderMixin --> StableDiffusionPipeline
    IPAdapterMixin --> StableDiffusionPipeline
    FromSingleFileMixin --> StableDiffusionPipeline
    
    DiffusionPipeline --> StableDiffusionImg2ImgPipeline
    StableDiffusionMixin --> StableDiffusionImg2ImgPipeline
    TextualInversionLoaderMixin --> StableDiffusionImg2ImgPipeline
    StableDiffusionLoraLoaderMixin --> StableDiffusionImg2ImgPipeline
    IPAdapterMixin --> StableDiffusionImg2ImgPipeline
    FromSingleFileMixin --> StableDiffusionImg2ImgPipeline
    
    DiffusionPipeline --> StableDiffusionInpaintPipeline
    StableDiffusionMixin --> StableDiffusionInpaintPipeline
    TextualInversionLoaderMixin --> StableDiffusionInpaintPipeline
    StableDiffusionLoraLoaderMixin --> StableDiffusionInpaintPipeline
    IPAdapterMixin --> StableDiffusionInpaintPipeline
    FromSingleFileMixin --> StableDiffusionInpaintPipeline
```

- **ConfigMixin** (`configuration_utils.py`): Manages configuration loading, saving, and registration.
- **PushToHubMixin** (`hub_utils.py`): Enables integration for uploading model components to the Hugging Face Hub.
- **DiffusionPipeline** (`pipeline_utils.py`): Base class managing models and inference lifecycle.
- **StableDiffusionMixin** (`pipeline_utils.py`): Adds SD-specific methods like VAE encode/decode helpers.
- **TextualInversionLoaderMixin** (`loaders`): Supports textual inversion embeddings.
- **StableDiffusionLoraLoaderMixin** (`loaders`): Manages LoRA weight loading and fusion.
- **IPAdapterMixin** (`loaders`): Provides IP-Adapter support for image-based prompt conditioning.
- **FromSingleFileMixin** (`loaders`): Allows loading from legacy single checkpoint files.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-189]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-135]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:78-84]()

---

## Core Components of the Stable Diffusion Pipeline

A Stable Diffusion pipeline is composed of several components that perform different roles in the generation process. These components are registered to the pipeline during initialization and orchestrated for inference.

### Required Core Components

```mermaid
graph LR
    Pipeline["StableDiffusionPipeline"]
    
    subgraph "Required Components"
        VAE["vae: AutoencoderKL"]
        TextEncoder["text_encoder: CLIPTextModel"]
        Tokenizer["tokenizer: CLIPTokenizer"]
        UNet["unet: UNet2DConditionModel"]
        Scheduler["scheduler: KarrasDiffusionSchedulers"]
    end
    
    subgraph "Optional Components"
        SafetyChecker["safety_checker: StableDiffusionSafetyChecker"]
        FeatureExtractor["feature_extractor: CLIPImageProcessor"]
        ImageEncoder["image_encoder: CLIPVisionModelWithProjection"]
    end
    
    Pipeline --> VAE
    Pipeline --> TextEncoder
    Pipeline --> Tokenizer
    Pipeline --> UNet
    Pipeline --> Scheduler
    Pipeline -.-> SafetyChecker
    Pipeline -.-> FeatureExtractor
    Pipeline -.-> ImageEncoder
```

- **VAE (`AutoencoderKL`)**  
  Encodes images into a latent space and decodes latents back into images. The latent space is typically lower dimensional, reducing computational cost.

- **Text Encoder (`CLIPTextModel`)**  
  Encodes text prompts into embeddings used for conditioning the diffusion model. Usually the frozen CLIP ViT model.

- **Tokenizer (`CLIPTokenizer`)**  
  Tokenizes input textual prompts for the text encoder.

- **UNet (`UNet2DConditionModel`)**  
  The core denoising neural network trained to iteratively refine noisy latents towards a clean latent matching the prompt.

- **Scheduler (`KarrasDiffusionSchedulers`)**  
  Controls the diffusion timestep schedule, noise addition, and denoising strategy during generation.

- **Optional Components**  
  - **Safety Checker (`StableDiffusionSafetyChecker`):** Checks outputs and filters unsafe content.  
  - **Feature Extractor (`CLIPImageProcessor`):** Preprocesses images for safety checker or other components.  
  - **Image Encoder (`CLIPVisionModelWithProjection`):** Used by some pipelines for additional image-conditioning.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:175-193]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:200-210]()

---

## Component Registration and Configuration Storage

The pipeline registers its components via the `register_modules()` method. This method performs two critical functions:

1. It registers the component instances as attributes on the pipeline object (e.g., `self.vae = vae`).
2. It stores metadata about each component’s library and class name into the pipeline configuration (`self.register_to_config(...)`). This metadata is used to serialize, reload, and instantiate the pipeline correctly.

The metadata stored allows preservation of architecture and compatibility information across save/load cycles.

### Example of Registration Logic

```python
def register_modules(self, **modules):
    for name, module in modules.items():
        if module is not None:
            # Extract library and class
            model_library = module.__module__.split(".")[0]
            model_class = module.__class__.__name__
            # Save to config for serialization
            self.register_to_config(**{name: (model_library, model_class)})
            # Set module attribute
            setattr(self, name, module)
```

**Note:** This dual system enables the `model_index.json` metadata file in saved pipelines, which stores fields like `_class_name`, `_diffusers_version`, and component entries like `"vae": ["diffusers", "AutoencoderKL"]`.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:286-295]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:151-161]()

---

## Pipeline Initialization and Validation

Upon instantiation, Stable Diffusion pipelines perform validation and setup of critical configurations and components.

### Initialization Steps

```mermaid
sequenceDiagram
    participant User
    participant Init as "Pipeline.__init__()"
    participant ValidateConfig as "ConfigurationValidation"
    participant RegisterModules as "register_modules()"
    participant SetupProcessors as "SetupImageProcessorAndMisc"
    
    User->>Init: "Create pipeline with components"
    Init->>ValidateConfig: "Verify scheduler config (steps_offset=1, clip_sample=False)"
    Init->>ValidateConfig: "Verify UNet config (enforce sample_size >= 64)"
    Init->>ValidateConfig: "Validate safety_checker requirements with feature_extractor"
    Init->>RegisterModules: "Register all components"
    Init->>SetupProcessors: "Compute vae_scale_factor from VAE config"
    Init->>SetupProcessors: "Create VaeImageProcessor with scale factor"
    Init->>SetupProcessors: "Register safety checker requirement flag"
```

### Configuration Validation Details

- **Scheduler Checks**  
  Deprecated configuration flags like `steps_offset` (should be 1) and `clip_sample` (should be False) are verified. Deprecated values trigger warnings and may be auto-corrected.

- **UNet Validation**  
  The `sample_size` attribute of `unet.config` is checked. For older checkpoints, sample sizes less than 64 may cause artifacts, triggering warnings.

- **Safety Checker Validation**  
  If a safety checker is requested (`requires_safety_checker=True`), it verifies compatibility with the feature extractor. Disabling safety with this flag triggers warnings.

- **VAE Scaling Factor**  
  Some specialized pipelines (e.g., upscale) validate the VAE’s scaling factor config (e.g., 0.08333) and warn if inconsistent.

### Code Snippet: Initialization Sample

```python
def __init__(
    self,
    vae,
    text_encoder,
    tokenizer,
    unet,
    scheduler,
    safety_checker=None,
    feature_extractor=None,
    image_encoder=None,
    requires_safety_checker=False,
):
    # Validate scheduler config
    if self.scheduler.config.steps_offset != 1:
      # warn + fix deprecated config
    if self.scheduler.config.get("clip_sample", False):
      # warn + fix deprecated config
      
    # Validate unet sample_size
    if unet.config.sample_size < 64:
        logger.warning("Sample size too small, artifacts possible.")
    
    # Safety checker and feature extractor validation
    if requires_safety_checker and safety_checker is None:
        logger.warning("Safety checker is required but disabled.")
    if safety_checker is not None and feature_extractor is None:
        raise ValueError("Feature extractor required if safety checker is present.")
    
    # Register all components
    self.register_modules(
        vae=vae,
        text_encoder=text_encoder,
        tokenizer=tokenizer,
        unet=unet,
        scheduler=scheduler,
        safety_checker=safety_checker,
        feature_extractor=feature_extractor,
        image_encoder=image_encoder,
    )

    # Setup VAE scale factor and processor
    self.vae_scale_factor = 2 ** (len(self.vae.config.block_out_channels) - 1)
    self.image_processor = VaeImageProcessor(vae_scale_factor=self.vae_scale_factor)
    
    self.register_to_config(requires_safety_checker=requires_safety_checker)
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:200-298]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:133-150]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:188-256]()

---

## Common Utilities and Helper Functions

Stable Diffusion pipelines share various utility functions to handle data preparation and inference tasks.

| Function Name       | Purpose                                                                                                   | File and Lines                      |
|---------------------|-----------------------------------------------------------------------------------------------------------|-----------------------------------|
| `retrieve_timesteps` | Sets the scheduler timesteps based on `num_inference_steps`, or custom `timesteps`/`sigmas` if provided. Handles scheduler compatibility. | [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:95-151]() |
| `retrieve_latents`  | Extracts latent tensors from VAE encoder outputs, supporting `latent_dist.sample()` and mode.              | [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:86-96]() |
| `rescale_noise_cfg` | Applies noise rescaling in classifier-free guidance (CFG) to reduce overexposure and improve image quality.| [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-92]()   |

These utilities are reused and sometimes overridden with slight modifications in related SD pipelines.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-151]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:86-96]()

---

## Device and Memory Management

To optimize memory usage on devices, pipelines specify CPU offloading sequences to offload model parts progressively.

| Pipeline                     | `model_cpu_offload_seq`                  | Notes                                 |
|------------------------------|-----------------------------------------|-------------------------------------|
| `StableDiffusionPipeline`       | `"text_encoder->image_encoder->unet->vae"` | Standard text-to-image offload order |
| `StableDiffusionImg2ImgPipeline`| `"text_encoder->image_encoder->unet->vae"` | Same as text-to-image                 |
| `StableDiffusionInpaintPipeline`| `"text_encoder->image_encoder->unet->vae"` | Same sequence for inpainting tasks    |
| `StableDiffusionUpscalePipeline`| `"text_encoder->unet->vae"`               | Upscale pipeline has no image_encoder |

Some components are marked as optional and excluded from auto offloading (e.g., `safety_checker`).

```python
_optional_components = ["safety_checker", "feature_extractor", "image_encoder"]
_exclude_from_cpu_offload = ["safety_checker"]
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:195-197]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:114-116]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:222-226]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:168-172]()

---

## Inference Data Flow Overview

The inference flow in Stable Diffusion pipelines typically follows these stages:

1. **Text Encoding**:  
   Input prompts are tokenized and encoded by the CLIP text encoder into embeddings (`prompt_embeds`), optionally with classifier-free guidance prompting.

2. **Latent Initialization**:  
   For text-to-image, latents are initialized as Gaussian noise tensors. For image-to-image or inpainting, latents may be obtained by VAE-encoding input images and possibly masked.

3. **Denoising Loop** (iterative steps):  
   - At each timestep, the noisy latents and text embeddings are passed to the UNet model, which predicts noise residuals.  
   - Noise predictions are optionally processed via guidance rescaling or classifier-free guidance logic.  
   - The scheduler uses the noise predictions to step latents backwards, refining toward clean latents.

4. **Decoding and Postprocessing**:  
   After all denoising steps, latents are decoded by the VAE decoder into images. Outputs may be passed through the safety checker and optional watermarking before returning.

### Mermaid Diagram: End-to-End Data Flow with Key Components

```mermaid
flowchart LR
    TextPrompt["InputTextPrompt"]
    Tokenizer["TokenizerCLIPTokenizer"]
    TextEncoder["TextEncoderCLIPTextModel"]
    LatentInit["InitializeLatents"]
    UNet["UNetUNet2DConditionModel"]
    Scheduler["SchedulerKarrasDiffusionSchedulers"]
    VAEDecoder["VAEDecoderAutoencoderKL"]
    SafetyChecker["SafetyCheckerStableDiffusionSafetyChecker"]
    Output["OutputGeneratedImage"]
    
    TextPrompt --> Tokenizer --> TextEncoder
    LatentInit --> UNet
    TextEncoder --> UNet
    subgraph DenoisingLoop["DenoisingLoop"]
        UNet --> Scheduler --> UNet
    end
    Scheduler --> VAEDecoder --> SafetyChecker --> Output
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-400]()

---

## Mapping Natural Language Components to Code Entities

This diagram associates conceptual components in Stable Diffusion pipelines with their exact code implementations in Diffusers.

```mermaid
graph TD
    NL_VAE["Variational Autoencoder VAE"]
    NL_UNet["UNet Denoiser"]
    NL_TextEncoder["Text Encoder CLIP"]
    NL_Scheduler["Diffusion Scheduler"]
    NL_Tokenizer["Tokenizer CLIP"]
    NL_SafetyChecker["Safety Checker optional"]
    
    CD_VAE["AutoencoderKL src/diffusers/models/autoencoder_kl.py"]
    CD_UNet["UNet2DConditionModel src/diffusers/models/unet_2d_condition.py"]
    CD_TextEncoder["CLIPTextModel transformers"]
    CD_Scheduler["KarrasDiffusionSchedulers src/diffusers/schedulers/"]
    CD_Tokenizer["CLIPTokenizer transformers"]
    CD_SafetyChecker["StableDiffusionSafetyChecker src/diffusers/pipelines/stable_diffusion/safety_checker.py"]
    
    NL_VAE --> CD_VAE
    NL_UNet --> CD_UNet
    NL_TextEncoder --> CD_TextEncoder
    NL_Scheduler --> CD_Scheduler
    NL_Tokenizer --> CD_Tokenizer
    NL_SafetyChecker --> CD_SafetyChecker
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:175-193]()  
[src/diffusers/pipelines/stable_diffusion/safety_checker.py]()

---

## Summary of Key Pipeline Class: `StableDiffusionPipeline`

The `StableDiffusionPipeline` class, implemented in `src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py` from line 154, is the canonical text-to-image pipeline.

- Inherits from multiple mixins for loading LoRA, IP-adapters, textual inversion, and single-file checkpoints.
- Registers essential components: `vae`, `text_encoder`, `tokenizer`, `unet`, `scheduler`.
- Has optional components like `safety_checker`, `feature_extractor`, and `image_encoder`.
- Defines utility methods such as `rescale_noise_cfg` for guided diffusion.
- Registers device offloading order as `"text_encoder->image_encoder->unet->vae"`.
- Supports configuration validation to ensure consistency in scheduler and UNet parameters.

Very similar structural patterns hold for the Img2Img, Inpainting, and Upscale pipelines with adaptation to their unique input/output formats.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-298]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-226]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-172]()  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:78-116]()

---

# References

- [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-298]()  
- [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:80-100]()  
- [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-256]()  
- [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:78-161]()  
- [src/diffusers/image_processor.py:82-118]()  
- [src/diffusers/loaders/ip_adapter.py]()  
- [src/diffusers/loaders/lora_pipeline.py]()  
- [src/diffusers/utils/torch_utils.py]()

---

# Page: Text-to-Image Pipeline

# Text-to-Image Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/using-diffusers/conditional_image_generation.md](docs/source/en/using-diffusers/conditional_image_generation.md)

</details>



## Purpose and Scope

The Text-to-Image Pipeline implements the core text-guided image generation workflow using Stable Diffusion models. This pipeline converts textual prompts into images by encoding text inputs, performing iterative denoising in a latent space, and decoding the final latents into pixel space.

This document specifically covers the `StableDiffusionPipeline` class (`src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py`), which is the primary implementation supporting text-to-image synthesis. For related pipelines supporting image-to-image or inpainting generation, see [3.3]() and other pipeline pages. For core pipeline architecture concepts and subsystems, refer to [2.1]().

## Pipeline Component Architecture

The `StableDiffusionPipeline` is composed of five main neural components, a scheduler, image processors, and optional modules. These components interact to perform the diffusion process conditioned on text embeddings [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161]().

**Component Composition Diagram:**

```mermaid
graph TB
    subgraph "StableDiffusionPipeline"
        Pipeline["StableDiffusionPipeline<br/>__init__, __call__"]
    end

    subgraph "Neural Network Components"
        Tokenizer["tokenizer<br/>CLIPTokenizer"]
        TextEncoder["text_encoder<br/>CLIPTextModel"]
        UNet["unet<br/>UNet2DConditionModel"]
        VAE["vae<br/>AutoencoderKL"]
        SafetyChecker["safety_checker<br/>StableDiffusionSafetyChecker"]
    end

    subgraph "Scheduler"
        Scheduler["scheduler<br/>KarrasDiffusionSchedulers"]
    end

    subgraph "Image Processing"
        FeatureExtractor["feature_extractor<br/>CLIPImageProcessor"]
        ImageProcessor["image_processor<br/>VaeImageProcessor"]
    end

    subgraph "Optional"
        ImageEncoder["image_encoder<br/>CLIPVisionModelWithProjection"]
    end

    Pipeline --> Tokenizer
    Pipeline --> TextEncoder
    Pipeline --> UNet
    Pipeline --> VAE
    Pipeline --> Scheduler
    Pipeline --> SafetyChecker
    Pipeline --> FeatureExtractor
    Pipeline --> ImageProcessor
    Pipeline -.optional.-> ImageEncoder

    TextEncoder -.uses.-> Tokenizer
    SafetyChecker -.uses.-> FeatureExtractor
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161]()

The pipeline inherits functionality from several mixin classes, enabling modular extension:

| Mixin Class                         | Role                                             | Notable Methods                       |
|-----------------------------------|-------------------------------------------------|-------------------------------------|
| `DiffusionPipeline`               | Base class for diffusion pipelines              | `from_pretrained`, `save_pretrained`, `to` |
| `StableDiffusionMixin`            | Stable Diffusion specific utilities              | Shared internal helper methods       |
| `TextualInversionLoaderMixin`    | Loading and applying textual inversion embeddings| `load_textual_inversion`             |
| `StableDiffusionLoraLoaderMixin` | Loading and saving LoRA weights                  | `load_lora_weights`, `save_lora_weights` |
| `IPAdapterMixin`                  | Loading IP-Adapter for image conditioning        | `load_ip_adapter`                    |
| `FromSingleFileMixin`             | Loading models from `.ckpt` files                | `from_single_file`                   |

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161]()

## Pipeline Initialization

During construction, the pipeline registers all components and performs validation to ensure compatibility and configuration correctness [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:195-298]().

### Initialization Flow

```mermaid
graph TB
    Init["__init__(vae, text_encoder, tokenizer, unet, scheduler, safety_checker, feature_extractor, image_encoder)"]
    ValidateScheduler["Validate scheduler:<br/>steps_offset == 1<br/>clip_sample == False"]
    ValidateSafety["Validate safety_checker & feature_extractor pairing"]
    ValidateUNet["Validate UNet configuration:<br/>sample_size >= 64<br/>_diffusers_version check"]
    RegisterModules["register_modules()<br/>Stores components as attributes"]
    VAEFactor["Compute vae_scale_factor:<br/>2^(len(block_out_channels) - 1)"]
    ImageProcessor["Create VaeImageProcessor<br/>with vae_scale_factor"]
    ConfigRegister["register_to_config() with requires_safety_checker"]

    Init --> ValidateScheduler --> ValidateSafety --> ValidateUNet --> RegisterModules
    RegisterModules --> VAEFactor --> ImageProcessor --> ConfigRegister
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:195-298]()

The `vae_scale_factor` is crucial to map spatial resolutions between pixel space and latent space (typically 8 for Stable Diffusion v1.x).

### Component Registration Example

The pipeline registers components for use throughout inference and serialization [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:286-295]():

```python
self.register_modules(
    vae=vae,
    text_encoder=text_encoder,
    tokenizer=tokenizer,
    unet=unet,
    scheduler=scheduler,
    safety_checker=safety_checker,
    feature_extractor=feature_extractor,
    image_encoder=image_encoder,
)
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:286-295]()

### VAE Scale Factor Details

| Latent Shape Dimension | Pixel Dimension | Scale Factor |
|-----------------------|-----------------|-------------|
| 64 × 64               | 512 × 512       | 8           |
| 128 × 128             | 1024 × 1024     | 8           |
| 96 × 64               | 768 × 512       | 8           |

The scale factor corresponds to the downsampling by the number of encoder blocks [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:296-297]():

```python
vae_scale_factor = 2 ** (len(vae.config.block_out_channels) - 1)
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:296-297]()

## Text Encoding Flow

The prompt text is tokenized and embedded through the CLIP text encoder to produce conditioning embeddings for the diffusion model [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:332-512]().

### Text Encoding Process

```mermaid
graph TB
    Input["Input prompt(s): prompt, negative_prompt, num_images_per_prompt"]

    LoraScaleCheck["If lora_scale provided:<br/>scale LoRA weights on text_encoder"]

    ConvertPrompt["maybe_convert_prompt(prompt) -<br/>handle textual inversion tokens"]

    TokenizePrompt["tokenizer(prompt)<br/>padding='max_length', truncation=True, max_length=77"]

    PromptTruncation["Check truncation and log warning if token length > max"]

    EncodeText["text_encoder(tokenized_inputs)<br/>optionally output_hidden_states if clip_skip set"]

    ClipSkipCheck{"clip_skip set?"}
    UseLastHidden["Use last_hidden_state (default)"]
    UseEarlierLayer["Use hidden_states[-(clip_skip+1)] with layer norm"]

    DuplicateEmbeddings["Duplicate embeddings<br/>for num_images_per_prompt"]

    EncodeNegPrompt["Encode negative_prompt or empty string"]

    CFGConcat{"do_classifier_free_guidance?"}
    ConcatEmbeds["Concatenate negative and positive embeddings"]
    ReturnEmbeddings["Return embeddings tuple"]

    Input --> LoraScaleCheck --> ConvertPrompt --> TokenizePrompt --> PromptTruncation
    PromptTruncation --> EncodeText --> ClipSkipCheck
    ClipSkipCheck -->|No| UseLastHidden
    ClipSkipCheck -->|Yes| UseEarlierLayer
    UseLastHidden --> DuplicateEmbeddings
    UseEarlierLayer --> DuplicateEmbeddings
    DuplicateEmbeddings --> EncodeNegPrompt --> CFGConcat
    CFGConcat -->|Yes| ConcatEmbeds --> ReturnEmbeddings
    CFGConcat -->|No| ReturnEmbeddings
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:332-512]()

### Implementation Details

- Prompts are tokenized to length 77 tokens with truncation.
- If `clip_skip` is set, embeddings are taken from earlier transformer layers of CLIP instead of the final output.
- LoRA scaling (for fine-tuned adapters) is applied before encoding and undone after.
- When classifier-free guidance is used (`guidance_scale > 1`), embeddings for both positive and negative prompts are prepared and concatenated.

### Tokenizer and Text Encoder

- Uses `CLIPTokenizer` and `CLIPTextModel` from the Transformers library.
- Supports batching prompts and repeating embeddings for multiple images per prompt.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:332-512]()

## Latent Preparation

The generation starts from a tensor of latents initialized with Gaussian noise scaled according to the scheduler [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:694-714]().

### Latent Initialization Flow

```mermaid
graph TB
    Input["batch_size, num_channels_latents, height, width, dtype, device, latents(optional)"]

    ComputeShape["Compute shape = (batch_size, num_channels, height/vae_scale_factor, width/vae_scale_factor)"]

    GeneratorTypeCheck{"Is generator a list?"}
    ValidateGenList["Assert length matches batch_size"]

    LatentsProvided{"Are latents provided?"}
    UseLatents["Use provided latents.to(device)"]
    SampleRandomNoise["Sample noise tensor with randn_tensor"]

    ScaleNoise["Scale noise by scheduler.init_noise_sigma"]

    ReturnLatents["Return latents tensor"]

    Input --> ComputeShape --> GeneratorTypeCheck
    GeneratorTypeCheck -->|Yes| ValidateGenList --> LatentsProvided
    GeneratorTypeCheck -->|No| LatentsProvided
    LatentsProvided -->|Yes| UseLatents --> ScaleNoise --> ReturnLatents
    LatentsProvided -->|No| SampleRandomNoise --> ScaleNoise --> ReturnLatents
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:694-714]()

- Latents are shape `(batch_size, unet.in_channels, height//vae_scale_factor, width//vae_scale_factor)`.
- Noise is scaled by `scheduler.init_noise_sigma`.
- Providing precomputed latents enables reproducibility and control over generation.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:694-714]()

## Generation Loop (`__call__` Method)

The most critical function, `__call__`, implements the entire diffusion process, from prompt input to image output [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:625-1001]().

### Generation Pipeline Flow

```mermaid
graph TB
    Call["__call__(prompt, height, width, num_inference_steps, guidance_scale, ...)"]

    InputCheck["check_inputs(): validate parameters"]

    SetState["Store guidance_scale, clip_skip,<br/>cross_attention_kwargs"]

    ResolveBatchSize["Determine batch size from prompt or prompt_embeds"]

    EncodePrompt["encode_prompt() to get prompt_embeds,<br/>negative_prompt_embeds"]

    CFGConcat["Concat embeddings for classifier-free guidance"]

    PrepIPAdapter["prepare_ip_adapter_image_embeds()<br/>if IPAdapter enabled"]

    SetupTimesteps["retrieve_timesteps() using scheduler"]

    PrepareLatents["prepare_latents() for initial noise"]

    StepArgs["prepare_extra_step_kwargs() (e.g., eta, generator)"]

    DenoiseLoop["Denoising loop over timesteps"]

    DecodeLatents["vae.decode() latents to images"]

    PostProcess["image_processor.postprocess()"]

    SafetyCheck["run_safety_checker() if enabled"]

    Watermarking["apply watermark if configured"]

    Cleanup["maybe_free_model_hooks() for offloading"]

    ReturnOutput["Return StableDiffusionPipelineOutput or tuple"]

    Call --> InputCheck --> SetState --> ResolveBatchSize --> EncodePrompt
    EncodePrompt --> CFGConcat --> PrepIPAdapter --> SetupTimesteps --> PrepareLatents --> StepArgs --> DenoiseLoop
    DenoiseLoop --> DecodeLatents --> PostProcess --> SafetyCheck --> Watermarking --> Cleanup --> ReturnOutput
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:625-1001]()

### Input Validation

- `height` and `width` must be divisible by 8.
- Must provide either `prompt` or `prompt_embeds` (but not both).
- `negative_prompt` and `negative_prompt_embeds` must have matching shape.
- Callback steps must be positive integers.
- `ip_adapter_image` and `ip_adapter_image_embeds` cannot both be supplied simultaneously.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:625-692]()

### Denoising Loop Detailed Flow

```mermaid
graph TB
    LoopStart["for i, t in enumerate(timesteps)"]

    CFGCheck{"do_classifier_free_guidance?"}
    ExpandLatents["latent_model_input = torch.cat([latents]*2)"]
    NormalLatents["latent_model_input = latents"]

    ScaleInput["latent_model_input = scheduler.scale_model_input(latent_model_input, t)"]

    PrepareKwargs["Setup cross_attention_kwargs and added_cond_kwargs"]

    UNetForward["noise_pred = unet(latent_model_input, t,<br/>encoder_hidden_states=prompt_embeds,<br/>cross_attention_kwargs)"]

    ApplyCFGCheck{"do_classifier_free_guidance?"}
    ChunkNoise["noise_pred_uncond, noise_pred_text = noise_pred.chunk(2)"]
    ComputeGuidance["noise_pred = noise_pred_uncond + guidance_scale * (noise_pred_text - noise_pred_uncond)"]

    GuidanceRescaleCheck{"guidance_rescale > 0?"}
    GuidanceRescale["noise_pred = rescale_noise_cfg(noise_pred,<br/>noise_pred_text, guidance_rescale)"]

    SchedulerStep["latents = scheduler.step(noise_pred, t, latents, **kwargs).prev_sample"]

    CallbackCheck{"callback_on_step_end provided?"}
    CallbackCall["callback_on_step_end(self, i, t, callback_kwargs)"]
    UpdateLatents["Update latents and prompt_embeds if callback returns values"]

    LoopContinue["Next timestep"]

    LoopStart --> CFGCheck
    CFGCheck -->|Yes| ExpandLatents --> ScaleInput
    CFGCheck -->|No| NormalLatents --> ScaleInput
    ScaleInput --> PrepareKwargs --> UNetForward --> ApplyCFGCheck
    ApplyCFGCheck -->|Yes| ChunkNoise --> ComputeGuidance --> GuidanceRescaleCheck
    ApplyCFGCheck -->|No| SchedulerStep
    GuidanceRescaleCheck -->|Yes| GuidanceRescale --> SchedulerStep
    GuidanceRescaleCheck -->|No| SchedulerStep
    SchedulerStep --> CallbackCheck
    CallbackCheck -->|Yes| CallbackCall --> UpdateLatents --> LoopContinue
    CallbackCheck -->|No| LoopContinue
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:780-1001]()

### Classifier-Free Guidance (CFG)

- Performs inference on concatenated latents and embeddings (conditional and unconditional).
- The noise prediction is computed as:

  ```python
  noise_pred = noise_pred_uncond + guidance_scale * (noise_pred_text - noise_pred_uncond)
  ```

- CFG strengthens adherence to the text prompt at the cost of reduced diversity.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-92]()

### Guidance Rescaling

- Fixes overexposure and "washed out" images by rescaling the guided noise tensor to match the unconditional noise statistics [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-92]().
- Implemented by the `rescale_noise_cfg` function:

  ```python
  std_text = noise_pred_text.std(dim=[1,...], keepdim=True)
  std_cfg = noise_cfg.std(dim=[1,...], keepdim=True)
  noise_pred_rescaled = noise_cfg * (std_text / std_cfg)
  noise_cfg = guidance_rescale * noise_pred_rescaled + (1 - guidance_rescale) * noise_cfg
  ```

- The method comes from the paper "[Common Diffusion Noise Schedules and Sample Steps are Flawed](https://huggingface.co/papers/2305.08891)".

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-92]()

### Scheduler Step

- Updates the latent sample given the predicted noise and timestep.
- Supports various schedulers (DDIM, Euler, LMS, DPM-Solver, UniPC).
- Returns `prev_sample` used for the next denoising iteration.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:780-1001]()

## Post-Processing and Output

Once the denoising is complete, outputs are decoded and optionally safety-checked before returning to users [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:581-1001]().

### Post-Processing Flow

```mermaid
graph TB
    OutputCheck["output_type == 'latent'?"]
    ReturnLatents["Return raw latents directly"]

    VAEUnscale["latents /= vae.config.scaling_factor<br/>image = vae.decode(latents)"]

    Normalize["image = (image / 2 + 0.5).clamp(0, 1)"]

    SafetyCheckCondition["Is safety_checker set?"]
    RunSafetyCheck["run_safety_checker(image, device, dtype)"]
    SkipSafety["has_nsfw_concept = None"]

    PostprocessImage["image_processor.postprocess(image, output_type)"]

    WatermarkCheck["output_type == 'pil' and watermarker set?"]
    ApplyWatermark["Apply watermark"]

    OffloadModels["maybe_free_model_hooks()"]

    FinalOutput["Return StableDiffusionPipelineOutput(images=image,<br/>nsfw_content_detected=has_nsfw_concept)"]

    OutputCheck -->|Yes| ReturnLatents
    OutputCheck -->|No| VAEUnscale --> Normalize --> SafetyCheckCondition
    SafetyCheckCondition -->|Yes| RunSafetyCheck --> PostprocessImage
    SafetyCheckCondition -->|No| SkipSafety --> PostprocessImage
    PostprocessImage --> WatermarkCheck
    WatermarkCheck -->|Yes| ApplyWatermark --> OffloadModels --> FinalOutput
    WatermarkCheck -->|No| OffloadModels --> FinalOutput
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:581-1001]()

### VAE Decoding

- Latents are unscaled by dividing by a factor (`vae.config.scaling_factor`, typically ≈0.18215).
- Decoded through `vae.decode` to pixel space; outputs values in [-1, 1].
- Converted to [0, 1] range for visualization.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:581-1001]()

### Safety Checker

- The `StableDiffusionSafetyChecker` assesses generated images for inappropriate content.
- Uses CLIP image features from `feature_extractor` plus the safety model classifier.
- Detected NSFW images can be flagged or replaced appropriately.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:581-1001]()

### Image Processor

- Converts PyTorch tensors into requested output types using `VaeImageProcessor` [src/diffusers/image_processor.py:128-149]():
  - `"pil"`: PIL images.
  - `"np"`: NumPy arrays.
  - `"pt"`: raw PyTorch tensors.
  - `"latent"`: raw latent tensors without decoding.

Sources: [src/diffusers/image_processor.py:128-149]()

### Watermarking and Memory Management

- Optional invisible watermarking can be applied on output images.
- Models can be offloaded from GPU to CPU after inference with `maybe_free_model_hooks()` to optimize memory footprint [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:581-1001]().

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:581-1001]()

## Key Parameters

### Main `__call__` Arguments

| Parameter                | Type                         | Default          | Description                                                     |
|--------------------------|------------------------------|------------------|-----------------------------------------------------------------|
| `prompt`                 | `str` or `List[str]`         | Required         | The text prompt(s) to guide the image generation.               |
| `height`, `width`        | `int`                        | `unet.config.sample_size * 8` | Output image height and width (divisible by 8).          |
| `num_inference_steps`    | `int`                        | 50               | Number of denoising steps in the diffusion process.             |
| `guidance_scale`         | `float`                      | 7.5              | Strength of classifier-free guidance (CFG).                    |
| `negative_prompt`        | `str` or `List[str]`         | None             | Text prompts to discourage during generation (unconditional).  |
| `num_images_per_prompt`  | `int`                        | 1                | Number of images to generate per prompt.                        |
| `eta`                    | `float`                      | 0.0              | DDIM scheduler eta parameter controlling stochasticity.        |
| `generator`              | `torch.Generator`            | None             | Pseudo-random generator for sampling noise.                     |
| `latents`                | `torch.Tensor`               | None             | Optional pretrained latent tensor for reproducible outputs.    |
| `output_type`            | `str`                        | `"pil"`          | Output format: `"pil"`, `"np"`, `"pt"`, or `"latent"`.         |
| `return_dict`            | `bool`                      | True             | Return a pipeline output object or tuple.                       |
| `callback_on_step_end`   | `Callable`                   | None             | Callback after each denoising step, for custom intermediate logic. |
| `cross_attention_kwargs` | `dict`                       | None             | Additional kwargs passed to UNet attention layers.             |
| `guidance_rescale`       | `float`                      | 0.0              | Rescaling factor for classifier-free guidance noise prediction.|
| `clip_skip`              | `int` or `None`              | None             | Number of CLIP layers to skip when encoding text.              |

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:780-807]()

### Properties Reflecting Internal State

| Property                  | From                              | Description                              |
|---------------------------|----------------------------------|------------------------------------------|
| `guidance_scale`          | `self._guidance_scale`            | Current CFG guidance scale value.         |
| `guidance_rescale`        | `self._guidance_rescale`          | Current CFG rescaling factor.              |
| `clip_skip`               | `self._clip_skip`                 | Number of CLIP layers to skip.              |
| `do_classifier_free_guidance` | Computed as `guidance_scale > 1` | Whether CFG is active.                  |
| `cross_attention_kwargs`  | `self._cross_attention_kwargs`   | Cross-attention layer kwargs.             |
| `num_timesteps`           | `self._num_timesteps`             | Number of timesteps in current generation. |
| `interrupt`               | `self._interrupt`                 | Flag to abort generation early.          |

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:747-776]()

## Advanced Features

### Custom Timesteps and Sigmas

Users can override default scheduler timesteps by providing a list of timesteps or sigmas [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:95-151]():

```python
# Custom timesteps example
timesteps = [999, 800, 600, 400, 200, 100, 50, 0]
image = pipe(prompt, timesteps=timesteps).images[0]

# Custom sigmas example (for sigma-based schedulers)
sigmas = [14.615, 6.475, 3.861, 2.697, 1.886, 0.0]
image = pipe(prompt, sigmas=sigmas).images[0]
```

This flexibility supports experimental schedulers and non-standard inference strategies.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:95-151]()

### IP-Adapter Integration

If an IP-Adapter is loaded [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:538-581]():

- Image embeddings are generated via an image encoder (`CLIPVisionModelWithProjection`).
- These embeddings are passed to the UNet as `added_cond_kwargs` to condition the generation on images.
- Supports multimodal conditioning by combining text and image embeddings.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:538-581]()

### Callback System

The pipeline supports an optional callback called after every diffusion step [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:967-978]():

```python
def callback(pipe, step_index, timestep, callback_kwargs):
    latents = callback_kwargs["latents"]
    # Custom logic to alter latents or embeddings
    return {"latents": modified_latents}

image = pipe(
    prompt,
    callback_on_step_end=callback,
    callback_on_step_end_tensor_inputs=["latents", "prompt_embeds"]
).images[0]
```

This allows custom intermediate processing or early stopping during generation.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:967-978]()

### LoRA Weight Scaling

- When fine-tuned LoRA weights are applied, the pipeline scales these weights during prompt encoding based on `lora_scale` [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:373-382]().
- Uses either `scale_lora_layers()` from PEFT backend or legacy `adjust_lora_scale_text_encoder()` [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:507-510]().
- After encoding, the LoRA scales are reverted to restore original weights.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:373-382](), [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:507-510]()

## Memory Optimization

### Model Offloading Sequence

The pipeline specifies an order to offload models to CPU to optimize GPU memory [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:195-197]():

```python
model_cpu_offload_seq = "text_encoder->image_encoder->unet->vae"
```

The safety checker is excluded from offloading by configuration to avoid runtime issues.

### Gradient-Free Generation

All calls to `__call__` are decorated with `@torch.no_grad()`, ensuring gradients are not computed and memory usage is minimized during inference.

### Optional Components

The pipeline can operate without some components (`safety_checker`, `feature_extractor`, `image_encoder`), making them optional and saving memory when not used.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:195-197]()

## Example Usages

### Basic Text-to-Image Generation

```python
from diffusers import StableDiffusionPipeline
import torch

pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
)
pipe = pipe.to("cuda")

prompt = "a photo of an astronaut riding a horse on mars"
image = pipe(prompt).images[0]
image.save("astronaut.png")
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:52-66]()

### Negative Prompting to Reduce Unwanted Features

```python
image = pipe(
    prompt="a beautiful landscape",
    negative_prompt="blurry, low quality, watermark",
    guidance_scale=7.5,
).images[0]
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-92]()

---

# Appendix: Linking Concepts to Code Entities

### Prompt Encoding: From Natural Language to Code

```mermaid
graph TB
    A["Natural Language Prompt"]
    B["tokenizer()"]
    C["tokenized_inputs (input_ids, attention_mask)"]
    D["text_encoder()"]
    E["prompt_embeds tensor"]

    A --> B --> C --> D --> E
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:350-420]()

- `tokenizer()`: `self.tokenizer()` converts text to token IDs with truncation and padding.
- `text_encoder()`: `self.text_encoder()` embeds tokens to fixed-length vectors.
- `prompt_embeds`: Embedding tensor used for conditioning the UNet.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:350-420]()

### Classifier-Free Guidance Integration

```mermaid
graph LR
    UNetInput["Latents"]
    Embeddings["prompt_embeds (concat conditional + unconditional)"]

    UNet["UNet2DConditionModel(latent_model_input, t, encoder_hidden_states=prompt_embeds)"]
    NoisePred["noise_pred"]

    NoiseUncond["noise_pred_uncond"]
    NoiseText["noise_pred_text"]
    GuidanceCalc["noise_pred = noise_pred_uncond + guidance_scale * (noise_pred_text - noise_pred_uncond)"]

    SchedulerStep["scheduler.step(noise_pred, t, latents)"]

    UNetInput --> UNet
    Embeddings --> UNet
    UNet --> NoisePred
    NoisePred --> NoiseUncond
    NoisePred --> NoiseText
    NoiseUncond --> GuidanceCalc
    NoiseText --> GuidanceCalc
    GuidanceCalc --> SchedulerStep
```

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:897-965]()

- UNet forward pass uses concatenated latents and embeddings.
- Noise predictions are split and recombined via guidance formula.
- Scheduler updates the latents accordingly.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:897-965]()

---

This concludes the detailed documentation of the `StableDiffusionPipeline` text-to-image pipeline implementation in the Diffusers library.

Sources: [src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:1-1018]()

---

# Page: Image-to-Image and Inpainting

# Image-to-Image and Inpainting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/using-diffusers/img2img.md](docs/source/en/using-diffusers/img2img.md)
- [docs/source/en/using-diffusers/inpaint.md](docs/source/en/using-diffusers/inpaint.md)

</details>



This page documents the implementation details of the Stable Diffusion image-to-image (img2img) and inpainting pipelines. These pipelines extend the text-to-image paradigm by conditioning generation not only on prompts but also on input images and masks, enabling tasks such as image modification, targeted region filling, and image restoration.

---

## Pipeline Variants Overview

The following are core pipelines supporting image-conditioned diffusion in the HuggingFace Diffusers library:

| Pipeline Class                         | Task                       | Key Parameter(s)     | Input Requirements                        |
|--------------------------------------|----------------------------|----------------------|-------------------------------------------|
| `StableDiffusionImg2ImgPipeline`     | Image-to-Image transformation | `strength` (0.0–1.0)  | Input image + text prompt                  |
| `StableDiffusionInpaintPipeline`     | Image inpainting           | `mask_image`           | Input image + mask + text prompt           |
| `StableDiffusionUpscalePipeline`     | Image super-resolution    | `max_noise_level`      | Low-resolution image + text prompt         |
| `StableDiffusionXLImg2ImgPipeline`   | SDXL image-to-image       | `strength`             | Image + prompt (dual text encoders)        |
| `StableDiffusionXLInpaintPipeline`   | SDXL inpainting           | `mask_image`           | Image + mask + prompt                       |

All these pipelines extend the foundational Stable Diffusion architecture with modifications to inputs and latent preparation to suit their specific tasks.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-189](),  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-135](),  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:78-84](),  
[src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_img2img.py:186-192](),  
[src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_inpaint.py:170-177]()

---

## Image-to-Image Pipeline

### Architecture and Data Flow

The `StableDiffusionImg2ImgPipeline` performs image transformation conditioned on a source image and prompt. It follows this data flow:

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        Prompt["Text Prompt"]
        Image["Input Image"]
        Strength["strength parameter"]
    end
    
    subgraph Encoding["Encoding"]
        VaeEncode["vae.encode"]
        RetrieveLatents["retrieve_latents"]
        LatentsScaled["Latents Scaled"]
    end
    
    subgraph NoiseSetup["Noise Setup"]
        SchedulerTimesteps["retrieve_timesteps"]
        TimestepsSlice["Timesteps Sliced"]
        Noise["Generate Noise Tensor"]
        AddNoise["scheduler.add_noise"]
    end
    
    subgraph DenoisingLoop["Denoising Loop"]
        UNet["unet forward"]
        SchedulerStep["scheduler.step"]
    end
    
    subgraph Decoding["Decoding"]
        VaeDecode["vae.decode"]
        OutputImage["Output Image"]
    end
    
    Image --> VaeEncode
    VaeEncode --> RetrieveLatents
    RetrieveLatents --> LatentsScaled
    LatentsScaled --> AddNoise
    Strength --> TimestepsSlice
    SchedulerTimesteps --> TimestepsSlice
    TimestepsSlice --> AddNoise
    AddNoise --> UNet
    Prompt --> UNet
    UNet --> SchedulerStep
    SchedulerStep --> UNet
    UNet --> VaeDecode
    VaeDecode --> OutputImage
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:820-840]()

### The `strength` Parameter and Timestep Scheduling

The `strength` parameter (0.0 to 1.0) controls how much the original image influences the final output, effectively determining the starting timestep for the diffusion process:

- `strength = 0.0`: Output is identical to the input image.
- `strength = 1.0`: The pipeline performs full denoising from pure noise.

The pipeline calculates an offset in the scheduler timestep sequence proportional to `strength`:

```python
timesteps, num_inference_steps = retrieve_timesteps(
    self.scheduler, num_inference_steps, device, timesteps, sigmas
)
offset = int(num_inference_steps * strength)
timesteps = timesteps[offset:]
latent_timestep = timesteps[0]
```

```mermaid
graph LR
    Timestep_1000["t=1000 Full Noise"]
    Timestep_700["t=700 Start after offset"]
    Timestep_0["t=0 End"]

    Timestep_1000 -.-> Timestep_700
    Timestep_700 --> Timestep_0
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:123-153]()

### Latent Preparation and Noise Addition

The method `prepare_latents()` manages encoding images to latents, sampling via `retrieve_latents()`, scaling by the VAE scaling factor, and adding noise at the latent timestep.

```mermaid
graph TD
    InputImage["Input Image Tensor"]
    IsLatent["Check Latent Channels"]
    EncodeVAE["vae.encode"]
    SampleLatent["retrieve_latents"]
    ScaleLatent["Scale Latents"]
    NoiseTensor["Random Noise Tensor"]
    AddNoiseOp["scheduler.add_noise"]
    OutputLatents["Noisy Latents"]

    InputImage --> IsLatent
    IsLatent --> EncodeVAE
    EncodeVAE --> SampleLatent
    SampleLatent --> ScaleLatent
    ScaleLatent --> AddNoiseOp
    NoiseTensor --> AddNoiseOp
    AddNoiseOp --> OutputLatents
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:735-798]()

---

## Inpainting Pipeline

### 9-Channel Input to UNet

Inpainting UNet models accept 9-channel input tensors instead of the standard 4 channels:
- 4 channels: Noisy latents
- 1 channel: Binary mask defining the inpainting region
- 4 channels: Masked image latents

```mermaid
graph LR
    Latents["Noisy Latents 4ch"]
    Mask["Mask Tensor 1ch"]
    MaskedImageLatents["Masked Image Latents 4ch"]

    Concat["torch.cat 9 channels"]
    UNetInput["UNet Input"]

    Latents --> Concat
    Mask --> Concat
    MaskedImageLatents --> Concat
    Concat --> UNetInput
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:245-260]()

### Mask Processing Workflow and Blur

The inpainting pipeline utilizes `VaeImageProcessor` to process masks and images separately, binarizing masks and resizing them to latent dimensions. The [`~VaeImageProcessor.blur`] method can also be applied to soften mask edges using `blur_factor` [docs/source/en/using-diffusers/inpaint.md:83-86]().

```mermaid
graph TB
    InputImage["Input RGB Image"]
    InputMask["Input Mask Image"]

    ImageProc["VaeImageProcessor Normalization"]
    MaskProc["VaeImageProcessor Binarization"]
    
    BinarizeMask["Binarized Mask"]
    ResizeMask["Resize to Latent Size"]
    
    MaskTensor["Mask Tensor"]
    MaskImageApplied["Apply Mask to Image"]
    MaskedImageLatents["VAE Encode Masked Image"]
    
    NoiseInit["Noise Tensor"]
    PrepareLatents["prepare_latents Combined"]

    InputImage --> ImageProc
    InputMask --> MaskProc
    MaskProc --> BinarizeMask
    BinarizeMask --> ResizeMask
    ResizeMask --> MaskTensor

    ImageProc --> MaskImageApplied
    MaskTensor --> MaskImageApplied
    MaskImageApplied --> MaskedImageLatents

    NoiseInit --> PrepareLatents
    MaskTensor --> PrepareLatents
    MaskedImageLatents --> PrepareLatents
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:675-735](),  
[docs/source/en/using-diffusers/inpaint.md:83-86]()

---

## Key Utility Functions

### `retrieve_latents`
Extracts latent tensors from VAE encoder outputs supporting both stochastic sampling from `latent_dist` and deterministic `latents`.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:86-96]()

### `retrieve_timesteps`
Configures scheduler timesteps for inference, supporting custom timesteps and strength offsets.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:95-151]()

### `rescale_noise_cfg`
Adjusts noise scales during classifier-free guidance to prevent overexposure.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:69-92]()

---

## Diagram: Natural Language to Img2Img Code Entities

```mermaid
graph LR
    NL_Prompt["Prompt String"]
    InitImage["PIL Image"]
    StrengthParam["strength Float"]

    SD_Img2Img["StableDiffusionImg2ImgPipeline"]
    PrepareLatents["prepare_latents"]
    VAE_Encode["vae.encode"]
    RetrieveLatents["retrieve_latents"]
    Scheduler_SetTimesteps["retrieve_timesteps"]
    Scheduler_AddNoise["scheduler.add_noise"]
    UNet_Model["unet"]
    Scheduler_Step["scheduler.step"]
    VAE_Decode["vae.decode"]

    NL_Prompt --> SD_Img2Img
    InitImage --> SD_Img2Img
    StrengthParam --> SD_Img2Img

    SD_Img2Img --> Scheduler_SetTimesteps
    SD_Img2Img --> PrepareLatents
    
    PrepareLatents --> VAE_Encode
    VAE_Encode --> RetrieveLatents
    RetrieveLatents --> Scheduler_AddNoise
    Scheduler_SetTimesteps --> Scheduler_AddNoise
    Scheduler_AddNoise --> UNet_Model

    NL_Prompt --> UNet_Model
    UNet_Model --> Scheduler_Step
    Scheduler_Step --> UNet_Model
    Scheduler_Step --> VAE_Decode
    VAE_Decode --> SD_Img2Img
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-189]()

---

## Diagram: Natural Language to Inpainting Code Entities

```mermaid
graph LR
    NL_Prompt["Prompt String"]
    InputImage["PIL Image"]
    MaskImage["Mask PIL Image"]

    SD_Inpaint["StableDiffusionInpaintPipeline"]
    ImageProcessor["VaeImageProcessor"]
    MaskProcessor["VaeImageProcessor"]
    MaskTensor["Mask Tensor"]
    MaskedImageLatents["masked_image_latents"]
    VAE_Encode["vae.encode"]
    RetrieveLatents["retrieve_latents"]
    Scheduler_SetTimesteps["retrieve_timesteps"]
    Scheduler_AddNoise["scheduler.add_noise"]
    UNetInputConcat["torch.cat 9ch"]
    UNet_Model["unet"]
    Scheduler_Step["scheduler.step"]
    VAE_Decode["vae.decode"]

    NL_Prompt --> SD_Inpaint
    InputImage --> ImageProcessor
    MaskImage --> MaskProcessor
    MaskProcessor --> MaskTensor
    ImageProcessor --> MaskedImageLatents
    MaskTensor --> SD_Inpaint
    MaskedImageLatents --> SD_Inpaint
    SD_Inpaint --> Scheduler_SetTimesteps
    SD_Inpaint --> RetrieveLatents
    RetrieveLatents --> Scheduler_AddNoise
    Scheduler_SetTimesteps --> Scheduler_AddNoise
    Scheduler_AddNoise --> UNetInputConcat
    MaskTensor --> UNetInputConcat
    MaskedImageLatents --> UNetInputConcat
    UNetInputConcat --> UNet_Model

    NL_Prompt --> UNet_Model
    UNet_Model --> Scheduler_Step
    Scheduler_Step --> UNet_Model
    Scheduler_Step --> VAE_Decode
    VAE_Decode --> SD_Inpaint
```

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-135]()

---

## Summary

This page detailed the image-to-image and inpainting pipelines within the diffusers library. Key mechanisms include `strength`-based timestep offsetting for img2img, 9-channel tensor concatenation for inpainting, and VAE-based latent encoding and decoding.

Sources:  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-189](),  
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-135]()

---

# Page: Stable Diffusion XL Pipelines

# Stable Diffusion XL Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/loaders/lora.md](docs/source/en/api/loaders/lora.md)
- [docs/source/en/api/pipelines/animatediff.md](docs/source/en/api/pipelines/animatediff.md)
- [docs/source/en/api/pipelines/audioldm2.md](docs/source/en/api/pipelines/audioldm2.md)
- [docs/source/en/api/pipelines/aura_flow.md](docs/source/en/api/pipelines/aura_flow.md)
- [docs/source/en/api/pipelines/latte.md](docs/source/en/api/pipelines/latte.md)
- [docs/source/en/api/pipelines/lumina.md](docs/source/en/api/pipelines/lumina.md)
- [docs/source/en/api/pipelines/pag.md](docs/source/en/api/pipelines/pag.md)
- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_xl.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_xl.md)
- [docs/source/en/conceptual/contribution.md](docs/source/en/conceptual/contribution.md)
- [docs/source/en/conceptual/ethical_guidelines.md](docs/source/en/conceptual/ethical_guidelines.md)

</details>



This document covers the Stable Diffusion XL (SDXL) pipeline family (`StableDiffusionXLPipeline`, `StableDiffusionXLImg2ImgPipeline`, `StableDiffusionXLInpaintPipeline`, etc.), which represents the second-generation architecture of Stable Diffusion models with significant improvements over v1.x. SDXL pipelines support higher resolution generation (default 1024×1024), integrate dual text encoders for enhanced prompt understanding, and include additional conditioning mechanisms such as image encoders and aesthetic scoring.

For in-depth details on the base Stable Diffusion pipelines (v1.x/v2.x), refer to [Base Pipeline Architecture](#3.1) and [Text-to-Image Pipeline](#3.2). For specialized ControlNet integration details beyond SDXL, see [ControlNet and Conditional Generation](#3.5).

---

## Architecture Overview

Stable Diffusion XL introduces several key architectural improvements over earlier versions:

| Feature                     | SD v1.x/v2.x         | SDXL (`StableDiffusionXLPipeline`)        |
|-----------------------------|----------------------|--------------------------------------------|
| **Text Encoders**           | Single CLIP ViT-L/14 | Dual: CLIP ViT-L/14 + OpenCLIP ViT-bigG/14 |
| **Text Embedding Dimension**| 768                  | 2048 (concatenated embeddings)              |
| **Pooled Embeddings**       | Not used             | Pooled output from second encoder (`text_encoder_2`) |
| **Default Resolution**      | 512×512              | 1024×1024                                   |
| **UNet Channels**           | 320, 640, 1280, 1280 | 320, 640, 1280 (`UNet2DConditionModel`)     |
| **Additional Conditioning** | Timestep only        | Timestep + crop coordinates + target size + aesthetic score |
| **VAE**                    | SD VAE               | SDXL VAE (`AutoencoderKL`)                 |

The dual text encoder system significantly improves the semantic understanding of complex prompts by combining complementary representations from two different CLIP models.

Sources: [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:191-221](), [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:239-252]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Tokenizer1["CLIPTokenizer (tokenizer)"]
        Tokenizer2["CLIPTokenizer (tokenizer_2)"]
        TextEncoder1["CLIPTextModel (text_encoder)"]
        TextEncoder2["CLIPTextModelWithProjection (text_encoder_2)"]
        UNet["UNet2DConditionModel (unet)"]
        VAE["AutoencoderKL (vae)"]
        Scheduler["KarrasDiffusionSchedulers (scheduler)"]
    end
    
    subgraph "LoaderMixins"
        TextualInversion["TextualInversionLoaderMixin"]
        LoRA["StableDiffusionXLLoraLoaderMixin"]
        IPAdapter["IPAdapterMixin"]
    end
    
    Tokenizer1 -->|"tokens"| TextEncoder1
    Tokenizer2 -->|"tokens"| TextEncoder2
    TextEncoder1 --> |"hidden_states[-2]"| UNet
    TextEncoder2 --> |"hidden_states[-2] & pooled"| UNet
    UNet --> VAE
    
    TextualInversion -.->|"custom tokens"| Tokenizer1
    TextualInversion -.->|"custom tokens"| Tokenizer2
    LoRA -.->|"adapter weights"| UNet
    LoRA -.->|"adapter weights"| TextEncoder1
    LoRA -.->|"adapter weights"| TextEncoder2
    IPAdapter -.->|"image conditioning"| UNet
```

The SDXL pipeline combines multiple core classes:
- **Dual tokenizers (`CLIPTokenizer`) and text encoders (`CLIPTextModel`, `CLIPTextModelWithProjection`):** Process prompts into concatenated embeddings.
- **UNet (`UNet2DConditionModel`):** Conditioned on combined text embeddings and `add_time_ids` for denoising latent representations.
- **VAE (`AutoencoderKL`):** Encodes and decodes images in latent space.
- **Loader Mixins (`StableDiffusionXLLoraLoaderMixin`):** Enable textual inversion, LoRA adapters, and IP-Adapters.

Sources: [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:170-177](), [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:255-265]()

---

## Dual Text Encoder System

A core innovation in SDXL (`StableDiffusionXLPipeline`) is the use of dual text encoders to process prompts and negative prompts separately, yielding richer combined embeddings.

```mermaid
graph TB
    subgraph "PromptProcessing"
        Prompt["prompt (str)"]
        Prompt2["prompt_2 (Optional)"]
        Token1["CLIPTokenizer (tokenizer)"]
        Token2["CLIPTokenizer (tokenizer_2)"]
        Encode1["CLIPTextModel (text_encoder)"]
        Encode2["CLIPTextModelWithProjection (text_encoder_2)"]
    end
    
    subgraph "FeatureExtraction"
        Hidden1["hidden_states[-2]"]
        Hidden2["hidden_states[-2]"]
        Pooled["pooled_output"]
    end
    
    subgraph "Concatenation"
        ConcatEmbeds["prompt_embeds (dim=-1 concat) [B, 77, 2048]"]
        PooledEmbeds["pooled_prompt_embeds [B, 1280]"]
    end
    
    Prompt --> Token1
    Prompt2 --> Token2
    Token1 --> Encode1
    Token2 --> Encode2
    
    Encode1 --> Hidden1
    Encode2 --> Hidden2
    Encode2 --> Pooled
    
    Hidden1 --> ConcatEmbeds
    Hidden2 --> ConcatEmbeds
    Pooled --> PooledEmbeds
```

### Method Details

- **Tokenization:** Each prompt and negative prompt is tokenized with its respective tokenizer (`tokenizer` and `tokenizer_2`), with a max token length of 77 tokens [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:328-348]().
- **Encoding:** Both text encoders are executed with `output_hidden_states=True` to access intermediate transformer layers [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:350-375]().
- **Hidden State Extraction:** Embeddings are extracted from the penultimate hidden layer (`hidden_states[-2]`), modulated by `clip_skip` [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:407-419]().
- **Concatenation:** Hidden states from both encoders are concatenated along the feature dimension, forming tensors of shape `[batch_size, sequence_length, 2048]` [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:421-423]().
- **Pooled Output:** `text_encoder_2` provides a global sentence-level representation (`pooled_prompt_embeds`) of shape `[batch_size, 1280]` [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:425-426]().

Sources: [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:283-537](), [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:407-419]()

---

## Additional Conditioning: `add_time_ids`

SDXL's `UNet2DConditionModel` receives augmented conditioning via `add_time_ids`, encoding resolution and composition context. The helper `_get_add_time_ids` constructs this tensor [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:824-872]().

| Index | Content | Description |
|-------|---------|-------------|
| 0-1   | `original_size` | Height and width of original image |
| 2-3   | `crops_coords_top_left` | Crop coordinates |
| 4-5   | `target_size` | Target output resolution |
| 6-7   | `aesthetic_score` / `negative_aesthetic_score` | Aesthetic quality score (optional) |

Sources: [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:824-872]()

---

## Pipeline Variants

### StableDiffusionXLPipeline (Text-to-Image)
Primary generation pipeline utilizing dual text encoders and UNet denoising [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:170-177]().

### StableDiffusionXLImg2ImgPipeline
Applies image-to-image translation by encoding initial images via `AutoencoderKL` and adding noise based on `strength` [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_img2img.py:188-195]().

### StableDiffusionXLInpaintPipeline
Restricts image generation to masked regions using a 9-channel UNet input configuration (4 noisy latents + 1 mask latent + 4 original image latents) [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_inpaint.py:215-222]().

### StableDiffusionXLControlNetPipeline
Integrates `ControlNetModel` instances for spatial conditioning alongside SDXL text encoders [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:180-229]().

### StableDiffusionXLInstructPix2PixPipeline
Performs instruction-based image editing with an 8-channel input UNet and image guidance scale [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_instruct_pix2pix.py:113-167]().

Sources: 
- `src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:170-177`
- `src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_img2img.py:188-195`
- `src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_inpaint.py:215-222`
- `src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:180-229`
- `src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_instruct_pix2pix.py:113-167`

---

## Utilities and Configuration

- **`retrieve_timesteps`**: Manages custom timesteps and sigmas [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:111-167]().
- **`retrieve_latents`**: Encodes images into latents using the VAE [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_img2img.py:115-126]().
- **Model CPU Offloading**: Executes components in sequence (`text_encoder -> text_encoder_2 -> unet -> vae`) to optimize memory usage [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:223]().

Sources: [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl.py:111-167](), [src/diffusers/pipelines/stable_diffusion_xl/pipeline_stable_diffusion_xl_img2img.py:115-126]()

---

# Page: ControlNet and Conditional Generation

# ControlNet and Conditional Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/using-diffusers/controlling_generation.md](docs/source/en/using-diffusers/controlling_generation.md)
- [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl_img2img.py](src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl_img2img.py)
- [src/diffusers/pipelines/cosmos/pipeline_cosmos_video2world.py](src/diffusers/pipelines/cosmos/pipeline_cosmos_video2world.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_img2img.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_img2img.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_inpaint.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_inpaint.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet_img2img.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet_img2img.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_img2img.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_img2img.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_inpainting.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_inpainting.py)

</details>



## Purpose and Scope

This document explains the integration of ControlNet and T2I-Adapter within Stable Diffusion pipelines to enable spatial conditioning and conditional image generation. ControlNet extends the diffusion model by adding dedicated conditioning networks to guide the denoising process using control images (edges, depth, poses, segmentation, etc.), maintaining the text-to-image capability while introducing strong spatial constraints.

The page details the ControlNet architecture, processing flows, key parameters for control guidance, and elaborates on the T2I-Adapter as a lightweight alternative. Pipeline variants including SDXL and Union ControlNet are covered.

---

## ControlNet Architecture

### Core Concept

ControlNet is a trainable copy of the UNet encoder that processes a conditioning image and injects spatial features at various UNet encoder stages as residual additions. This enables fine-grained spatial control over the diffusion process while leveraging textual prompts.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserControl["Control Image Input"]
        UserPrompt["Text Prompt"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ControlProcessor["VaeImageProcessor control_image_processor"]
        CNModel["ControlNetModel src/diffusers/models/controlnets/controlnet.py"]
        UNet["UNet2DConditionModel src/diffusers/models/unets/unet_2d_condition.py"]
        Pipeline["StableDiffusionControlNetPipeline src/diffusers/pipelines/controlnet/pipeline_controlnet.py"]
    end
    
    UserControl --> ControlProcessor
    ControlProcessor -->|"control_image"| CNModel
    UserPrompt -->|"encoder_hidden_states"| CNModel
    UserPrompt -->|"encoder_hidden_states"| UNet
    
    CNModel -->|"down_block_res_samples, mid_block_res_sample"| UNet
    
    UNet -->|"noise_pred"| Pipeline
```

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:162-250](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:94-102]()

### ControlNetModel Structure

The `ControlNetModel` closely mirrors the UNet's encoder blocks. It takes the control image as input, processes it through:

- `down_blocks`: Encoder blocks producing residual features at multiple scales.
- `mid_block`: Central block producing mid-level residual features.
- `controlnet_cond_embedding`: Conditioning embedding for the control image.

Outputs are passed through zero convolution layers to initialize residuals near zero and produce residual features for UNet skip connections.

```mermaid
graph LR
    ControlImage["ControlImage latent"]
    ControlEmbed["controlnet_cond_embedding EmbeddingLayer"]
    DownBlocks["down_blocks EncoderBlocks"]
    MidBlock["mid_block MidEncoderBlock"]
    ZeroConvs["ZeroConvLayers"]
    
    ControlImage --> ControlEmbed
    ControlEmbed --> DownBlocks
    DownBlocks --> MidBlock
    
    DownBlocks --> ZeroConvs
    MidBlock --> ZeroConvs
    
    ZeroConvs --> DownResiduals["down_block_res_samples ResidualsList"]
    ZeroConvs --> MidResidual["mid_block_res_sample"]
```

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:850-950](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:1000-1100]()

### MultiControlNetModel

To support multiple ControlNet models simultaneously (e.g., for conditioning on several control images or data types), the library provides `MultiControlNetModel`. It aggregates outputs from a list of ControlNet models by weighted summation of their residual outputs.

The pipeline automatically wraps multiple ControlNet instances in `MultiControlNetModel`:

```python
# auto-wrap multiple controlnets
if isinstance(controlnet, (list, tuple)):
    controlnet = MultiControlNetModel(controlnet)
```

This enables multi-modal spatial guidance seamlessly.

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:269-275](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:269-275]()

---

## Control Image Processing

### VaeImageProcessor for ControlNet

Control images are preprocessed with a dedicated processor instance (`control_image_processor`), typically a `VaeImageProcessor` configured with:

- `do_convert_rgb=True` to ensure 3 channels even for greyscale maps.
- `do_normalize=False`, because control inputs are generally expected in [0,1] float range.
- Resize and center crop to the target resolution matching the generation size.

This preserves spatial fidelity required for effective conditioning.

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:285-288](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:285-288]()

### Control Image Preparation with CFG Handling

Before conditioning, control images are batched and duplicated for classifier-free guidance (CFG):

```python
def prepare_control_image(
    self,
    image,
    width,
    height,
    batch_size,
    num_images_per_prompt,
    device,
    dtype,
    do_classifier_free_guidance=False,
    guess_mode=False,
):
    # Preprocess image using control_image_processor
    image = self.control_image_processor.preprocess(
        image, height=height, width=width
    ).to(dtype=torch.float32)
    
    # Repeat image for batch_size and num_images_per_prompt
    image = image.repeat(batch_size, 1, 1, 1)
    image = image.repeat_interleave(num_images_per_prompt, dim=0)
    
    # For classifier-free guidance, concatenate zero tensor for unconditional pass
    if do_classifier_free_guidance:
        if guess_mode:
            # Concatenate zeros (same shape) for unconditional ControlNet input
            image = torch.cat([torch.zeros_like(image), image])
        else:
            # Concatenate unconditional conditioning from prompt
            image = torch.cat([image, image])
    
    # Move image to target device and dtype
    image = image.to(device=device, dtype=dtype)
    return image
```

This mechanism efficiently manages unconditional and conditional branches required for CFG.

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:620-670](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:750-800]()

---

## Control Guidance Parameters

ControlNet pipelines provide parameters controlling the strength and schedule of the conditioning:

| Parameter                    | Type                   | Default | Explanation                                                                                       |
|------------------------------|------------------------|---------|-------------------------------------------------------------------------------------------------|
| `controlnet_conditioning_scale` | `float` or `List[float]` | 1.0     | Weighting factor(s) scaling ControlNet residual contributions. Supports list for multiple ControlNets. |
| `control_guidance_start`       | `float` (fraction 0-1)   | 0.0     | Fraction of total denoising steps when ControlNet guidance begins applying.                       |
| `control_guidance_end`         | `float` (fraction 0-1)   | 1.0     | Fraction of total denoising steps when ControlNet guidance stops applying.                        |
| `guess_mode`                   | `bool`                    | False   | If True, ControlNet ignores text prompts for unconditional prediction ("guess" mode).            |

During the denoising loop, a timestep index ratio is computed to decide whether to apply ControlNet guidance for the current step. For example:

```python
for i, t in enumerate(timesteps):
    control_step_ratio = i / len(timesteps)
    # Apply ControlNet only if within start/end guidance windows
    if (control_step_ratio >= control_guidance_start and 
        control_step_ratio <= control_guidance_end):
        
        down_block_res_samples, mid_block_res_sample = self.controlnet(
            latent_model_input,
            t,
            encoder_hidden_states=prompt_embeds,
            controlnet_cond=control_image,
            conditioning_scale=controlnet_conditioning_scale,
            return_dict=False,
        )
    else:
        down_block_res_samples, mid_block_res_sample = None, None
    
    # UNet forward with or without ControlNet residuals
    noise_pred = self.unet(
        latent_model_input,
        t,
        encoder_hidden_states=prompt_embeds,
        down_block_additional_residuals=down_block_res_samples,
        mid_block_additional_residual=mid_block_res_sample,
        return_dict=False,
    )[0]
```

This design allows flexible scheduling of ControlNet influence over the diffusion steps.

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:900-1000](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:1000-1100]()

---

## ControlNet Pipeline Variants

### Text-to-Image Pipeline with ControlNet

`StableDiffusionControlNetPipeline` and `StableDiffusionXLControlNetPipeline` extend the text-to-image Stable Diffusion pipelines by integrating ControlNet conditioning.

The generation flow involves:

- Encoding the prompt with text encoders (SDXL notably uses two encoders).
- Preprocessing and encoding the control image.
- Setting scheduler timesteps.
- Running the denoising loop where ControlNet residuals are injected into UNet at specified guidance strength and schedule.

```mermaid
graph TB
    subgraph PipelineExecution["Pipeline Execution"]
        Prompt["prompt text"]
        ControlImage["image control image"]
        TextEncoder1["text_encoder"]
        TextEncoder2["text_encoder_2 SDXL"]
        ControlNet["ControlNetModel"]
        UNet["UNet2DConditionModel"]
        Scheduler["Scheduler"]
        InferenceLoop["DenoisingLoop"]
    end
    
    Prompt --> TextEncoder1
    Prompt --> TextEncoder2
    ControlImage --> ControlNet
    
    TextEncoder1 --> ControlNet
    TextEncoder2 --> ControlNet
    
    InferenceLoop --> ControlNet
    ControlNet --> UNet
    UNet --> InferenceLoop
    InferenceLoop --> Scheduler
```

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:162-286](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py:1-117]()

### Image-to-Image and Inpainting with ControlNet

Specialized pipelines derive from the base ControlNet pipeline for image-to-image or inpainting tasks:

- `StableDiffusionControlNetImg2ImgPipeline` and `StableDiffusionXLControlNetImg2ImgPipeline` use an input image encoded as latents that are refined with ControlNet guidance, enabling guided image variations conditioned on control maps.  

- `StableDiffusionControlNetInpaintPipeline` and `StableDiffusionXLControlNetInpaintPipeline` add mask-based inpainting support, blending inpainting semantics with ControlNet spatial control.

These pipelines manage an expanded input state including the initial image or masked image plus control image, modifying UNet input accordingly.

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet_img2img.py](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_inpaint.py](),  
[src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl_img2img.py](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_inpaint_sd_xl.py]()

---

## ControlNet Union: Multi-Conditioning Model

The `ControlNetUnionModel` introduces a unified control architecture that integrates multiple control types (e.g., canny edges, depth, pose) into a single model checkpoint, removing the need for multiple separate ControlNets.

- It uses conditioning embeddings to select or blend among control modalities within one network.
- Supported by pipelines such as `StableDiffusionXLControlNetUnionPipeline`.

This reduces memory footprint and simplifies deployment when multiple spatial conditions are desired simultaneously.

```mermaid
graph LR
    UnionInput["ControlImages multi-modal"]
    ControlTypes["control_type embeddings"]
    ControlNetUnion["ControlNetUnionModel single model handling multiple controls"]
    UNet["UNet2DConditionModel"]
    
    UnionInput --> ControlNetUnion
    ControlTypes --> ControlNetUnion
    ControlNetUnion --> UNet
```

Sources:  
[src/diffusers/models/controlnets/controlnet_union.py](), [src/diffusers/pipelines/controlnet/pipeline_controlnet_union_sd_xl.py]()

---

## T2I-Adapter: Lightweight Conditional Adapter

The T2I-Adapter provides a lightweight alternative to full ControlNet conditioning.

- Instead of mirroring the UNet encoder entirely, it uses a smaller adapter network generating additive features.
- Added directly to UNet encoder feature maps.
- Benefits from significantly fewer parameters and faster inference.
- Implemented as `T2IAdapter` model class.
- Supports multi-adapter fusion via `MultiAdapter` for combining multiple adapters with weighting.

| Feature           | ControlNet             | T2I-Adapter           |
|-------------------|-----------------------|-----------------------|
| Model Size        | Large (Full encoder)   | Smaller (Adapter only) |
| Integration       | Residuals added to UNet blocks | Features added to UNet encoder |
| Inference Speed   | Slower                | Faster                |
| Multi-adapter Support | Complex, multiple ControlNets | MultiAdapter supports weighted fusion |

Sources:  
[src/diffusers/pipelines/t2i_adapter/pipeline_stable_diffusion_xl_adapter.py](), [src/diffusers/models/adapter.py]()

---

## Usage and Best Practices

### Memory and Performance

- ControlNet uses additional large networks; enabling model offloading or sequential CPU offload is recommended to manage GPU memory.

```python
pipe.enable_model_cpu_offload()
# or for more granular control
pipe.enable_sequential_cpu_offload()
```

- Be mindful of batch sizes and the number of ControlNets used simultaneously, as these influence VRAM requirements heavily.

### Multi-ControlNet Conditioning

- When using multiple ControlNets, `controlnet_conditioning_scale` accepts a list of floats, one per ControlNet, allowing fine control over each guidance source's influence.

```python
controlnet_conditioning_scale = [0.7, 1.0, 0.5]  # scales for multiple ControlNets
```

Sources:  
[src/diffusers/pipelines/controlnet/pipeline_controlnet.py:1-300]()

---

# Page: Community and Specialized Pipelines

# Community and Specialized Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/advanced_diffusion_training/train_dreambooth_lora_flux_advanced.py](examples/advanced_diffusion_training/train_dreambooth_lora_flux_advanced.py)
- [examples/advanced_diffusion_training/train_dreambooth_lora_sd15_advanced.py](examples/advanced_diffusion_training/train_dreambooth_lora_sd15_advanced.py)
- [examples/advanced_diffusion_training/train_dreambooth_lora_sdxl_advanced.py](examples/advanced_diffusion_training/train_dreambooth_lora_sdxl_advanced.py)
- [examples/cogvideo/train_cogvideox_image_to_video_lora.py](examples/cogvideo/train_cogvideox_image_to_video_lora.py)
- [examples/cogvideo/train_cogvideox_lora.py](examples/cogvideo/train_cogvideox_lora.py)
- [examples/cogview4-control/train_control_cogview4.py](examples/cogview4-control/train_control_cogview4.py)
- [examples/community/marigold_depth_estimation.py](examples/community/marigold_depth_estimation.py)
- [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py](examples/community/pipeline_stable_diffusion_xl_differential_img2img.py)
- [examples/community/pipeline_zero1to3.py](examples/community/pipeline_zero1to3.py)
- [examples/consistency_distillation/train_lcm_distill_lora_sd_wds.py](examples/consistency_distillation/train_lcm_distill_lora_sd_wds.py)
- [examples/consistency_distillation/train_lcm_distill_lora_sdxl_wds.py](examples/consistency_distillation/train_lcm_distill_lora_sdxl_wds.py)
- [examples/consistency_distillation/train_lcm_distill_sd_wds.py](examples/consistency_distillation/train_lcm_distill_sd_wds.py)
- [src/diffusers/pipelines/README.md](src/diffusers/pipelines/README.md)
- [src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py](src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py)
- [src/diffusers/schedulers/scheduling_pndm.py](src/diffusers/schedulers/scheduling_pndm.py)

</details>



This document covers community-contributed and specialized pipelines located in `examples/community/` within the `diffusers` repository. These pipelines extend beyond the core Stable Diffusion implementations to provide optimization techniques, research implementations, and experimental features. For standard Stable Diffusion pipelines (text-to-image, image-to-image, inpainting), see [Text-to-Image Pipeline]() and [Image-to-Image and Inpainting](). For ControlNet integration with standard pipelines, see [ControlNet and Conditional Generation]().

**Scope**: This page documents custom pipelines located in `examples/community/` and specialized research implementations. These pipelines implement performance optimizations (TensorRT), research papers (Marigold, LMD+, AnimateDiff), or novel features (Long Prompt Weighting, Composable Diffusion, Regional Prompting).

Sources: [examples/community/README.md:1-20](), [examples/community/marigold_depth_estimation.py:80-99]()

---

## Pipeline Categories and Organization

Community and specialized pipelines fall into several categories based on their purpose and implementation location.

### High-Level Architecture Mapping

The following diagram bridges the natural language concepts of community pipelines to the specific code entities used in their implementation.

**Pipeline Entity Mapping**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Opt["Optimization Pipelines"]
        Res["Research Implementations"]
        Ext["Functional Extensions"]
        Vid["Video Extensions"]
        Uti["Utility Pipelines"]
    end

    subgraph "Code_Entity_Space"
        TRT["StableDiffusionTensorRT_Pipeline"]
        MG["MarigoldPipeline"]
        LPW["LPWStableDiffusionPipeline"]
        LMD["LMDPlusPipeline"]
        CSD["ComposableStableDiffusionPipeline"]
        RP["RegionalPromptingStableDiffusionPipeline"]
        ADCN["AnimateDiffControlNetPipeline"]
        CM["CheckpointMergerPipeline"]
    end

    subgraph "Core_Base_Classes"
        DP["DiffusionPipeline"]
        SDM["StableDiffusionMixin"]
        LORA["StableDiffusionLoraLoaderMixin"]
        TV["TextualInversionLoaderMixin"]
        IPM["IPAdapterMixin"]
    end

    Opt --> TRT
    Res --> MG
    Res --> LMD
    Ext --> LPW
    Ext --> CSD
    Ext --> RP
    Vid --> ADCN
    Uti --> CM

    TRT -- "inherits" --> DP
    MG -- "inherits" --> DP
    LPW -- "inherits" --> DP
    LPW -- "mixes" --> SDM
    LMD -- "mixes" --> LORA
    LMD -- "mixes" --> TV
    RP -- "inherits" --> DP
    ADCN -- "mixes" --> IPM
    CM -- "inherits" --> DP
```
Sources: [examples/community/README.md:1-20](), [examples/community/lpw_stable_diffusion.py:11-17](), [examples/community/marigold_depth_estimation.py:80-99](), [examples/community/llm_grounded_diffusion.py:32-43](), [examples/community/regional_prompting_stable_diffusion.py:53-60](), [examples/community/pipeline_animatediff_controlnet.py:116-122](), [examples/community/checkpoint_merger.py:15-38]()

---

## Long Prompt Weighting (LPW) Pipeline

The `LPWStableDiffusionPipeline` addresses the 77-token input limitation of standard CLIP text encoders by supporting long prompts with weighting for specific sections.

### Implementation Details

- **Prompt Parsing**: The pipeline parses prompt strings using `parse_prompt_attention`, interpreting tokens for increased or decreased attention weights (e.g., `(word:1.2)`, `[word]`) using regex parsing rules. This function returns a list of `(text, weight)` pairs [examples/community/lpw_stable_diffusion.py:35-138]().

- **Token Chunking and Padding**: Functions `get_prompts_with_weights` and `pad_tokens_and_weights` tokenize the weighted text segments, chunk them into 77-token segments, and add padding along with attention weights to comply with model input requirements [examples/community/lpw_stable_diffusion.py:141-198]().

- **Embedding Generation**: Tokens and weights are processed through the text encoder. Embeddings for multiple chunks are concatenated to form the full text embedding [examples/community/lpw_stable_diffusion.py:201-207]().

### Data Flow for LPW Text Embeddings
```mermaid
graph LR
    Prompt["RawPromptText"] --> Parse["parse_prompt_attention"]
    Parse --> Tokens["TokenizeAndWeightLists"]
    Tokens --> Pad["pad_tokens_and_weights"]
    Pad --> TextEncoder["CLIPTextModel"]
    TextEncoder --> Concat["ConcatenateEmbeddings"]
    Concat --> LPWEmbedding["FinalLongPromptEmbedding"]
```
Sources: [examples/community/lpw_stable_diffusion.py:1-250](), [examples/community/lpw_stable_diffusion_onnx.py:1-200]()

---

## TensorRT Optimization Pipelines

TensorRT-based pipelines offer GPU-accelerated inference by compiling ONNX models into optimized TensorRT engine plans.

### Core Components

- **Engine Class**: Encapsulates the TensorRT engine lifecycle:
  - `build()`: Converts an ONNX model into a TensorRT engine file (`.plan`) [examples/community/stable_diffusion_tensorrt_txt2img.py:108-145]().
  - `load()`: Loads a compiled TensorRT engine from disk.
  - `allocate_buffers()`: Allocates PyTorch CUDA tensors interfacing with TensorRT bindings.
  - `infer()`: Executes asynchronous inference.

- **Optimizer Class**: Statically processes the ONNX graph to fold constants and prune outputs [examples/community/stable_diffusion_tensorrt_txt2img.py:166-197]().

### TensorRT Inference Lifecycle
```mermaid
graph TD
    subgraph "Engine_Build_Phase"
        Export["torch.onnx.export"]
        Optimizer["Optimizer.fold_constants"]
        BuildEngine["Engine.build"]
    end

    subgraph "Inference_Phase"
        LoadEngine["Engine.load"]
        Allocate["Engine.allocate_buffers"]
        Inference["Engine.infer"]
    end

    Export --> Optimizer
    Optimizer --> BuildEngine
    BuildEngine --> LoadEngine
    LoadEngine --> Allocate
    Allocate --> Inference
```
Sources: [examples/community/stable_diffusion_tensorrt_txt2img.py:94-197](), [examples/community/stable_diffusion_tensorrt_img2img.py:106-177](), [examples/community/stable_diffusion_tensorrt_inpaint.py:110-181]()

---

## Research Implementation: Marigold Depth Estimation Pipeline

The `MarigoldPipeline` is a monocular depth estimation pipeline leveraging diffusion models trained to predict depth maps from a single RGB image [examples/community/marigold_depth_estimation.py:80-99]().

### Key Components

- **Model Setup**: Uses `UNet2DConditionModel` to denoise depth latents, conditioned on image latents via `AutoencoderKL` [examples/community/marigold_depth_estimation.py:88-89]().

- **Inference Method** (`__call__`):
  - Supports multiple denoising passes for ensembling (`ensemble_size`) [examples/community/marigold_depth_estimation.py:125-178]().
  - Returns `MarigoldDepthOutput` containing `depth_np`, `depth_colored`, and `uncertainty` [examples/community/marigold_depth_estimation.py:49-65]().

Sources: [examples/community/marigold_depth_estimation.py:49-178]()

---

## Reference and Guidance Pipelines

### Guidance and Editing Entity Mapping

The following diagram maps high-level guidance and editing strategies to their corresponding pipeline code entities and mixin architectures.

**Guidance Entity Mapping**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Layout["Layout Generation"]
        Regional["Regional Prompting"]
        Ref["Reference Guidance"]
        Edit["Image Editing"]
    end

    subgraph "Code_Entity_Space"
        LMD["LMDPlusPipeline"]
        RP["RegionalPromptingStableDiffusionPipeline"]
        SDR["StableDiffusionReferencePipeline"]
        IMG["ImagicStableDiffusionPipeline"]
    end

    subgraph "Core_Mixins"
        MIX1["DiffusionPipeline"]
        MIX2["StableDiffusionMixin"]
        MIX3["TextualInversionLoaderMixin"]
    end

    Layout --> LMD
    Regional --> RP
    Ref --> SDR
    Edit --> IMG

    LMD -- "inherits" --> MIX1
    RP -- "inherits" --> MIX1
    SDR -- "inherits" --> MIX1
    IMG -- "mixes" --> MIX2
    IMG -- "inherits" --> MIX1
```
Sources: [examples/community/llm_grounded_diffusion.py:32-43](), [examples/community/regional_prompting_stable_diffusion.py:53-60](), [examples/community/stable_diffusion_reference.py:83-88](), [examples/community/imagic_stable_diffusion.py:61-70]()

### LLM-Grounded Diffusion (LMD+) and Regional Prompting

- `LMDPlusPipeline` implements layout-conditioned generation using bounding boxes and phrase guidance derived from an LLM, employing custom attention processors like `AttnProcessorWithHook` [examples/community/llm_grounded_diffusion.py:15-171]().
- `RegionalPromptingStableDiffusionPipeline` allows partitioning images into columns or rows controlled by separate prompt segments [examples/community/regional_prompting_stable_diffusion.py:53-159]().

Sources: [examples/community/llm_grounded_diffusion.py:118-180](), [examples/community/regional_prompting_stable_diffusion.py:48-159]()

---

## Specialized Video Pipelines

### AnimateDiff with ControlNet Integration

- `AnimateDiffControlNetPipeline` provides video generation with temporal motion guidance combined with spatial conditioning from ControlNet [examples/community/pipeline_animatediff_controlnet.py:116-162]().
- Converts standard UNet into a `UNetMotionModel` incorporating temporal attention blocks [examples/community/pipeline_animatediff_controlnet.py:73-90]().

### AnimateDiff ControlNet Pipeline Logic
```mermaid
graph LR
    Prompt["TextPrompt"] --> TE["CLIPTextModel"]
    TE --> UNet["UNetMotionModel"]
    MotionAdapter["MotionAdapter"] --> UNet
    CondFrames["ConditioningFrames"] --> CN["ControlNetModel"]
    CN --> UNet
    UNet --> Latents["VideoLatents"]
    Latents --> VAE["AutoencoderKL"]
    VAE --> Video["OutputVideoFrames"]
```
Sources: [examples/community/pipeline_animatediff_controlnet.py:73-162]()

---

## Composable and Editing Pipelines

- **Composable Stable Diffusion**: `ComposableStableDiffusionPipeline` enables combining multiple prompts with weights and conjunction logic [examples/community/composable_stable_diffusion.py:42-89]().
- **Imagic Pipeline**: `ImagicStableDiffusionPipeline` performs embedding optimization, model fine-tuning, and spherical linear interpolation (`slerp`) for image editing [examples/community/imagic_stable_diffusion.py:61-122]().

Sources: [examples/community/composable_stable_diffusion.py:42-134](), [examples/community/imagic_stable_diffusion.py:61-122]()

---

## Utility Pipelines: Checkpoint Merger

The `CheckpointMergerPipeline` facilitates merging multiple pretrained checkpoints directly inside the `diffusers` ecosystem.

### Merging Flow Simplified
```mermaid
graph LR
    Load1["LoadPipeline1"]
    Load2["LoadPipeline2"]
    Validate["ValidateModelConfigs"]
    Interpolate["ApplyInterpolation"]
    MergeStateDict["MergeStateDicts"]
    Save["SaveMergedPipeline"]

    Load1 --> Validate
    Load2 --> Validate
    Validate --> Interpolate
    Interpolate --> MergeStateDict
    MergeStateDict --> Save
```
Sources: [examples/community/checkpoint_merger.py:15-143]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/attention.py](src/diffusers/models/attention.py)
- [src/diffusers/models/attention_dispatch.py](src/diffusers/models/attention_dispatch.py)
- [src/diffusers/models/transformers/transformer_qwenimage21.py](src/diffusers/models/transformers/transformer_qwenimage21.py)
- [tests/models/test_attention_dispatch.py](tests/models/test_attention_dispatch.py)
- [tests/models/testing_utils/__init__.py](tests/models/testing_utils/__init__.py)
- [tests/models/testing_utils/attention.py](tests/models/testing_utils/attention.py)
- [tests/models/transformers/test_models_transformer_flux.py](tests/models/transformers/test_models_transformer_flux.py)
- [tests/models/transformers/test_models_transformer_flux2.py](tests/models/transformers/test_models_transformer_flux2.py)
- [tests/models/transformers/test_models_transformer_qwenimage.py](tests/models/transformers/test_models_transformer_qwenimage.py)
- [tests/models/transformers/test_models_transformer_qwenimage21.py](tests/models/transformers/test_models_transformer_qwenimage21.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the neural network architectures powering the diffusion models supported by the `diffusers` library. It introduces the principal architecture families, core building blocks, hardware dispatch layers, and how they interrelate. For deep technical details on specific architectural components, links to dedicated child pages are provided.

This document targets advanced users and developers who want to understand model design at the subsystem level without getting bogged down in implementation minutiae. All neural network modules in `diffusers` inherit from `ModelMixin` [src/diffusers/models/modeling_utils.py:1-80]() and `ConfigMixin` [src/diffusers/configuration_utils.py:1-60]().

---

## Core Model Types & Architecture Families

The library features two primary core model architecture paradigms for diffusion models:

- **UNet-Based Models:** Hierarchical encoder-decoder style convolutional models with skip connections processing image/video features across multiple resolutions, exemplified by `UNet2DConditionModel` [src/diffusers/models/unets/unet_2d_condition.py:1-90]().
- **Transformer-Based Models (DiT):** Attention-centric models leveraging self-attention, cross-attention, and feed-forward layers with rich conditioning, exemplified by `Transformer2DModel` [src/diffusers/models/transformers/transformer_2d.py:1-80]() and `FluxTransformer2DModel` [src/diffusers/models/transformers/transformer_flux.py:1-100]().

### Diagram: Natural Language Space to Code Entity Space for Core Models

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_UNet["UNet Diffusion Backbone"]
        NL_DiT["Diffusion Transformer (DiT)"]
        NL_VAE["Variational Autoencoder"]
    end

    subgraph "CodeEntitySpace"
        ModelMixin["ModelMixin<br/>src/diffusers/models/modeling_utils.py"]
        UNet2D["UNet2DConditionModel<br/>src/diffusers/models/unets/unet_2d_condition.py"]
        Transformer2D["Transformer2DModel<br/>src/diffusers/models/transformers/transformer_2d.py"]
        AutoencoderKL["AutoencoderKL<br/>src/diffusers/models/autoencoders/autoencoder_kl.py"]
    end

    NL_UNet --> UNet2D
    NL_DiT --> Transformer2D
    NL_VAE --> AutoencoderKL
    UNet2D --> ModelMixin
    Transformer2D --> ModelMixin
    AutoencoderKL --> ModelMixin
```
Sources: [src/diffusers/models/modeling_utils.py:1-80](), [src/diffusers/models/unets/unet_2d_condition.py:1-90](), [src/diffusers/models/transformers/transformer_2d.py:1-80](), [src/diffusers/models/autoencoders/autoencoder_kl.py:1-80]()

---

## 4.1 Attention System

Attention mechanisms are fundamental to both UNet and Transformer architectures. The library uses a flexible attention processor pattern allowing dynamic backend swapping for efficient computation via the `Attention` class [src/diffusers/models/attention_processor.py:52-139]() and `AttentionMixin` [src/diffusers/models/attention.py:39-120]().

For details on attention processor patterns, implementations, and the `Attention` class, see [Attention System](#4.1).
Sources: [src/diffusers/models/attention.py:39-120](), [src/diffusers/models/attention_processor.py:52-139]()

---

## 4.2 Transformer Blocks

Transformer blocks combine attention with feed-forward networks and normalization layers, forming the backbone of modern diffusion transformers. Classes like `BasicTransformerBlock` and `JointTransformerBlock` handle multi-stream token interactions (e.g., text and image streams in MMDiT and Flux architectures).

For details on transformer blocks and modern DiT implementations, see [Transformer Blocks](#4.2).
Sources: [src/diffusers/models/attention.py:39-168]()

---

## 4.3 ResNet and Convolutional Blocks

ResNet blocks provide hierarchical convolutional feature extraction with residual connections and conditioning integration in UNet architectures. Standard building blocks like `ResnetBlock2D` incorporate timestep embeddings via normalization layers to modulate feature maps across resolutions.

For details on ResNet block variants and their role in UNets, see [ResNet and Convolutional Blocks](#4.3).
Sources: [src/diffusers/models/resnet.py:43-147]()

---

## 4.4 Embeddings

Embeddings inject positional, temporal, and patch information into neural network layers. Timestep embeddings (`get_timestep_embedding`), sinusoidal spatial positional encodings, and rotary embeddings (RoPE) provide spatial and temporal grounding for attention operations.

For details on timestep, positional, rotary (RoPE), and patch embeddings, see [Embeddings](#4.4).
Sources: [src/diffusers/models/embeddings.py:27-152]()

---

## 4.5 Normalization Layers

Normalization layers stabilize training and inject external conditioning signals (such as timesteps or pooled text projections) into model activations. Variants include `AdaLayerNorm`, `AdaLayerNormZero`, and `SD35AdaLayerNormZeroX`, which predict scale, shift, and gating parameters dynamically.

For details on AdaLayerNorm variants and conditioning integration, see [Normalization Layers](#4.5).
Sources: [src/diffusers/models/normalization.py:27-171]()

---

## 4.6 Autoencoders and VAE

Diffusion models typically operate in compressed latent spaces. Autoencoders bridge pixel space and latent space via encoder-decoder interfaces. Classes like `AutoencoderKL`, tiny VAEs, and video VAE variants (`AutoencoderKLCogVideoX`, `AutoencoderKLWan`) handle spatial and temporal latent compression.

For details on `AutoencoderKL`, tiny/video VAEs, audio KVAEs, VQ-VAEs, and the encode/decode interface, see [Autoencoders and VAE](#4.6).
Sources: [src/diffusers/models/__init__.py:31-59]()

---

## 4.7 Attention Backend Dispatch and Parallelism

The library supports multiple attention execution backends (Flash Attention, SageAttention, xFormers, and native PyTorch SDPA) through the `attention_dispatch` module. It also coordinates context-parallel and tensor-parallel attention execution across distributed device meshes.

### Diagram: Natural Language Space to Code Entity Space for Attention Dispatch

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Dispatch["Attention Backend Dispatcher"]
        NL_Hub["Hub Kernels & Context Parallelism"]
    end

    subgraph "CodeEntitySpace"
        DispatchFn["dispatch_attention_fn<br/>src/diffusers/models/attention_dispatch.py"]
        BackendEnum["AttentionBackendName<br/>src/diffusers/models/attention_dispatch.py"]
        Registry["_AttentionBackendRegistry<br/>src/diffusers/models/attention_dispatch.py"]
        ParallelCfg["ContextParallelConfig<br/>src/diffusers/models/_modeling_parallel.py"]
    end

    NL_Dispatch --> DispatchFn
    NL_Dispatch --> BackendEnum
    NL_Hub --> Registry
    NL_Hub --> ParallelCfg
```
Sources: [src/diffusers/models/attention_dispatch.py:1-180](), [tests/models/test_attention_dispatch.py:20-45]()

For details on attention backends (`flash`, `sage`, `native`, `xformers`), hub kernels, and context-parallel attention, see [Attention Backend Dispatch and Parallelism](#4.7).
Sources: [src/diffusers/models/attention_dispatch.py:1-4508](), [tests/models/test_attention_dispatch.py:1-165]()

---

## 4.8 Hardware Backends: TPU, Neuron, and Compilation

To maximize performance across diverse hardware accelerators, `diffusers` integrates device-specific backends for AWS Neuron and Google TPU, alongside `torch.compile` graph optimization support, caching mechanisms (NEFF cache), and multi-chip sharding utilities.

For details on device backends, eager vs compiled modes, compilation constraints, and multi-chip sharding, see [Hardware Backends: TPU, Neuron, and Compilation](#4.8).
Sources: [tests/models/transformers/test_models_transformer_flux2.py:1-50]()

---

## References to Child Pages

- [Attention System](#4.1)
- [Transformer Blocks](#4.2)
- [ResNet and Convolutional Blocks](#4.3)
- [Embeddings](#4.4)
- [Normalization Layers](#4.5)
- [Autoencoders and VAE](#4.6)
- [Attention Backend Dispatch and Parallelism](#4.7)
- [Hardware Backends: TPU, Neuron, and Compilation](#4.8)

---

## Code Sources

- src/diffusers/models/modeling_utils.py:1-80
- src/diffusers/models/unets/unet_2d_condition.py:1-90
- src/diffusers/models/transformers/transformer_2d.py:1-80
- src/diffusers/models/transformers/transformer_flux.py:1-100
- src/diffusers/models/attention.py:39-168
- src/diffusers/models/attention_processor.py:52-139
- src/diffusers/models/attention_dispatch.py:1-180
- src/diffusers/models/resnet.py:43-147
- src/diffusers/models/embeddings.py:27-152
- src/diffusers/models/normalization.py:27-171
- src/diffusers/models/__init__.py:31-59
- tests/models/test_attention_dispatch.py:20-165
- tests/models/transformers/test_models_transformer_flux2.py:1-50

---

# Page: Attention System

# Attention System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/attention.py](src/diffusers/models/attention.py)
- [src/diffusers/models/attention_dispatch.py](src/diffusers/models/attention_dispatch.py)
- [tests/models/test_attention_dispatch.py](tests/models/test_attention_dispatch.py)
- [tests/models/testing_utils/attention.py](tests/models/testing_utils/attention.py)

</details>



## Purpose and Scope

The Attention System is the core mechanism for computing attention in diffusion models within the Diffusers library. It enables a flexible and modular architecture that allows switching between multiple attention implementations optimized for different hardware backends or research extensions. This modular design supports native PyTorch attention, memory-efficient kernels like xFormers and FlashAttention, and specialized attention processors for features like LoRA, IP-Adapter, and Perturbed Attention Guidance (PAG).

This page details:
- The `Attention` module and its internal design.
- The pluggable `AttentionProcessor` pattern with various implementations (native PyTorch, xformers, flash attention).
- The integration helpers (`AttentionMixin`, `AttentionModuleMixin`).
- The attention forward data flow.
- The dispatcher system for backend selection.
- Common attention processor implementations.

For usage of attention within transformers, see the Transformer Blocks page [4.2](). For LoRA attention processors and integration, see the LoRA system page [6.1]().

Sources: [src/diffusers/models/attention.py:39-170](), [src/diffusers/models/attention_dispatch.py:1-178]()

---

## Core Architecture

### Overview

The Attention System is designed around three core components:

1. **`Attention`**: The primary PyTorch `nn.Module` implementing cross/self-attention layers and defining query, key, value projections along with output projection. It delegates attention computation to a pluggable processor.  
2. **`AttentionProcessor`**: An abstract callable interface representing a concrete attention implementation (e.g., native PyTorch, xFormers, FlashAttention). Allows flexible switching of attention algorithm/backend without changing attention module code.  
3. **`AttentionMixin` / `AttentionModuleMixin`**: Classes providing model-wide or module-level management of attention processors, including utilities to set processors, fuse QKV projections, and configure backend execution.

Sources: [src/diffusers/models/attention.py:39-170](), [src/diffusers/models/attention_processor.py:25-145]()

### Attention System Components Mapping

```mermaid
graph TB
    subgraph "ModelLevel"
        UNet["UNet2DConditionModel"]
        Transformer["SD3Transformer2DModel / FluxTransformer2DModel"]
        AttentionMixin["AttentionMixin<br/>src/diffusers/models/attention.py"]
    end
    
    subgraph "ModuleLevel"
        Attention["Attention<br/>src/diffusers/models/attention_processor.py"]
        AttentionModuleMixin["AttentionModuleMixin<br/>src/diffusers/models/attention.py"]
    end
    
    subgraph "ProcessorLevel"
        AttnProcessor2_0["AttnProcessor2_0<br/>src/diffusers/models/attention_processor.py"]
        XFormersAttn["XFormersAttnProcessor<br/>src/diffusers/models/attention_processor.py"]
        Dispatcher["dispatch_attention_fn<br/>src/diffusers/models/attention_dispatch.py"]
    end
    
    UNet --> AttentionMixin
    Transformer --> AttentionMixin
    AttentionMixin -. "manages" .-> Attention
    Attention -- "inherits" --> AttentionModuleMixin
    Attention -->|processor attribute| AttnProcessor2_0
    Attention -->|swappable| XFormersAttn
    AttnProcessor2_0 --> Dispatcher
```
Sources: [src/diffusers/models/attention.py:39-170](), [src/diffusers/models/attention_dispatch.py:25-33]()

---

## Attention Module

The `Attention` class encapsulates a cross/self-attention mechanism suitable for multi-head attention. It supports:
- Cross-attention using separate `encoder_hidden_states`.
- Multi-head attention (MHA), multi-query attention (MQA), and grouped query attention (GQA).
- Integration with multiple backend processors.

### Constructor Parameters & Internal Projections
- `query_dim`: Channels in the query tensor.
- `cross_attention_dim`: Dimensionality of encoder hidden states for cross-attention.
- `heads`: Number of attention heads.
- `dim_head`: Dimensionality per head.
- `to_q`, `to_k`, `to_v`, `to_out`: Projection layers.

Sources: [src/diffusers/models/attention_processor.py:52-307]()

---

## Attention Forward Pass Flow

```mermaid
sequenceDiagram
    participant Model as "TransformerBlock"
    participant AttentionLayer as "Attention.forward()"
    participant Processor as "AttnProcessor2_0.__call__()"
    participant Dispatcher as "dispatch_attention_fn()"

    Model->>AttentionLayer: forward(hidden_states, encoder_hidden_states, attention_mask)
    AttentionLayer->>Processor: processor(self, hidden_states, encoder_hidden_states, ...)
    Note right of Processor: Compute Q, K, V projections
    Processor->>Dispatcher: dispatch_attention_fn(query, key, value, ...)
    Dispatcher-->>Processor: attention output
    Processor-->>AttentionLayer: attended tensor
    AttentionLayer-->>Model: output hidden states
```
Sources: [src/diffusers/models/attention_processor.py:567-611](), [src/diffusers/models/attention_dispatch.py:25-33]()

---

## Attention Dispatch and Backend Selection

Diffusers supports dispatching attention computation to multiple highly optimized backend implementations through an attention dispatcher system (`src/diffusers/models/attention_dispatch.py`).

### Supported Backends
- `_native_flash`: PyTorch native SDPA / Flash attention paths [tests/models/test_attention_dispatch.py:134-136]()
- `flash_hub` / `flash_3_hub`: FlashAttention kernels via the `kernels` package [tests/models/test_attention_dispatch.py:140-148]()
- `sage_hub`: SageAttention optimized for low-bit quantized inference [tests/models/testing_utils/attention.py:108-118]()

Sources: [src/diffusers/models/attention_dispatch.py:1-178](), [tests/models/test_attention_dispatch.py:127-165]()

---

## AttentionMixin and AttentionModuleMixin

### `AttentionMixin` (Model Level)
- Provides the `attn_processors` property returning a dictionary of all instantiated attention processors [src/diffusers/models/attention.py:39-62]().
- Implements `set_attn_processor()` to configure processors across the entire model [src/diffusers/models/attention.py:64-97]().
- Facilitates fusion and unfusion of QKV projections via `fuse_qkv_projections()` and `unfuse_qkv_projections()` [src/diffusers/models/attention.py:98-120]().

### `AttentionModuleMixin` (Module Level)
- Implements `set_processor()` and `get_processor()` for individual attention layers [src/diffusers/models/attention.py:121-157]().
- Provides `set_attention_backend()` to configure backend dispatching [src/diffusers/models/attention.py:161-170]().

Sources: [src/diffusers/models/attention.py:39-170]()

---

## Attention Processor System

Built-in processors include `AttnProcessor2_0`, `XFormersAttnProcessor`, and specialized joint/adapter processors like `JointAttnProcessor2_0` and `IPAdapterAttnProcessor2_0`. They conform to the `AttentionProcessor` interface and allow runtime substitution without altering module definitions.

Sources: [src/diffusers/models/attention_processor.py:25-145]()

---

## Optimization and Parallelism Notes

### QKV Fusion
Projection matrices for query, key, and value can be fused to reduce kernel invocation overhead using `AttentionMixin.fuse_qkv_projections()` [src/diffusers/models/attention.py:98-110]().

### Context Parallelism
Supports ring attention and Ulysses attention via `ContextParallelConfig` and `dispatch_attention_fn` integration for sharding long sequences across distributed accelerator ranks [tests/models/test_attention_dispatch.py:54-110]().

Sources: [src/diffusers/models/attention.py:98-110](), [tests/models/test_attention_dispatch.py:54-110]()

---

# Page: Transformer Blocks

# Transformer Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/transformers/transformer_qwenimage.py](src/diffusers/models/transformers/transformer_qwenimage.py)
- [src/diffusers/models/transformers/transformer_qwenimage21.py](src/diffusers/models/transformers/transformer_qwenimage21.py)
- [tests/models/testing_utils/__init__.py](tests/models/testing_utils/__init__.py)
- [tests/models/transformers/test_models_transformer_flux.py](tests/models/transformers/test_models_transformer_flux.py)
- [tests/models/transformers/test_models_transformer_flux2.py](tests/models/transformers/test_models_transformer_flux2.py)
- [tests/models/transformers/test_models_transformer_qwenimage.py](tests/models/transformers/test_models_transformer_qwenimage.py)
- [tests/models/transformers/test_models_transformer_qwenimage21.py](tests/models/transformers/test_models_transformer_qwenimage21.py)

</details>



Transformer blocks are the fundamental building blocks used in modern transformer-based diffusion models. They integrate multi-head attention mechanisms (self-attention and cross-attention) with feed-forward networks and adaptive normalization layers to process latent and conditioning embeddings during the denoising process. This page details the main transformer block architectures implemented in Diffusers, with a focus on `BasicTransformerBlock`, `JointTransformerBlock`, and modern Diffusion Transformer (DiT) blocks such as those in Flux and Qwen-Image.

---

## Block Types and Architecture

The Diffusers library provides several transformer block variants tailored for different model families and architectures:

```mermaid
graph TB
    subgraph "TransformerBlockHierarchy"
        TransformerBlock["TransformerBlock<br/>(Abstract Concept)"]
        BasicBlock["BasicTransformerBlock<br/>src/diffusers/models/attention.py (752-941)"]
        JointBlock["JointTransformerBlock<br/>src/diffusers/models/attention.py (580-748)"]
        DiTBlock["ModernDiTBlocks<br/>src/diffusers/models/transformers/"]
    end
    
    subgraph "BasicTransformerBlockStructure"
        BasicNorm1["norm1: AdaLayerNorm / LayerNorm"]
        BasicAttn1["attn1: Attention<br/>(self-attention)"]
        BasicNorm2["norm2: LayerNorm"]
        BasicAttn2["attn2: Attention<br/>(cross-attention)"]
        BasicNorm3["norm3: LayerNorm"]
        BasicFF["ff: FeedForward"]
    end
    
    subgraph "JointTransformerBlockStructure"
        JointNorm1["norm1: AdaLayerNormZero"]
        JointNorm1Context["norm1_context: AdaLayerNormZero / AdaLayerNormContinuous"]
        JointAttn["attn: Attention (joint attention)"]
        JointNorm2["norm2: LayerNorm"]
        JointFF["ff: FeedForward"]
        JointNorm2Context["norm2_context: LayerNorm"]
        JointFFContext["ff_context: FeedForward"]
    end

    subgraph "ModernDiTStructure"
        SingleBlocks["Single Transformer Blocks<br/>(Flux / QwenImage)"]
        KVCache["Prefix KV Caching<br/>src/diffusers/models/transformers/transformer_qwenimage21.py (56-86)"]
    end
    
    TransformerBlock --> BasicBlock
    TransformerBlock --> JointBlock
    TransformerBlock --> DiTBlock
    
    BasicBlock --> BasicNorm1
    BasicBlock --> BasicAttn1
    BasicBlock --> BasicNorm2
    BasicBlock --> BasicAttn2
    BasicBlock --> BasicNorm3
    BasicBlock --> BasicFF
    
    JointBlock --> JointNorm1
    JointBlock --> JointNorm1Context
    JointBlock --> JointAttn
    JointBlock --> JointNorm2
    JointBlock --> JointFF
    JointBlock --> JointNorm2Context
    JointBlock --> JointFFContext

    DiTBlock --> SingleBlocks
    DiTBlock --> KVCache
```

| Block Type              | Purpose                                      | Typical Usage                           | Key Features                                  |
|------------------------|----------------------------------------------|---------------------------------------|-----------------------------------------------|
| BasicTransformerBlock   | Standard transformer block with sequential self- and cross-attention | UNet-based models (e.g. SD 1.x, SD 2.x, SDXL) | Separate self-attention, cross-attention, and feed-forward layers; flexible normalization options |
| JointTransformerBlock   | Multi-stream transformer block with joint attention over image and text tokens | MMDiT models (e.g. Stable Diffusion 3 family) | Parallel processing of image and text streams; joint attention layer; dual feed-forward networks and normalization |
| Modern DiT Blocks       | Unified single-stream or dual-stream blocks with RoPE and KV-caching | Advanced DiTs (e.g. Flux, Qwen-Image, Qwen-Image 2.1) | Combined stream processing, rotary embeddings, optimized flex/flash attention, and efficient KV caching |

Sources: [src/diffusers/models/attention.py:580-941](), [src/diffusers/models/attention_processor.py:52-139](), [src/diffusers/models/transformers/transformer_qwenimage21.py:56-86]()

---

## BasicTransformerBlock

### Architecture and Forward Pass

The `BasicTransformerBlock` represents a traditional transformer architecture. It processes the input hidden states through a sequence of:

1. **Self-Attention Layer**: Attends over the hidden states themselves.
2. **Cross-Attention Layer**: Attends over external conditioning embeddings (e.g., encoded text).
3. **Feed-Forward Network**: Applies position-wise transformations.

Each layer follows a pre-normalization scheme (normalization before attention or feed-forward) with residual connections.

```mermaid
flowchart TB
    Input["Input: hidden_states<br/>(B, S, D)"]
    
    subgraph "SelfAttentionBlock"
        Norm1["norm1<br/>(AdaLayerNorm or LayerNorm)"]
        SelfAttn["attn1<br/>(self-attention)"]
        Residual1["+ residual"]
    end
    
    subgraph "CrossAttentionBlock"
        Norm2["norm2<br/>(LayerNorm)"]
        CrossAttn["attn2<br/>(cross-attention)"]
        Residual2["+ residual"]
    end
    
    subgraph "FeedForwardBlock"
        Norm3["norm3<br/>(LayerNorm)"]
        FF["ff: FeedForward"]
        Residual3["+ residual"]
    end
    
    Output["Output: hidden_states"]
    
    Input --> Norm1
    Norm1 --> SelfAttn
    SelfAttn --> Residual1
    Residual1 --> Norm2
    Norm2 --> CrossAttn
    CrossAttn --> Residual2
    Residual2 --> Norm3
    Norm3 --> FF
    FF --> Residual3
    Residual3 --> Output
```

At each residual addition, the block sums the layer output with its input, preserving gradients and supporting deep architectures.

Sources: [src/diffusers/models/attention.py:752-941]()

---

## JointTransformerBlock

### Motivation and Architecture

The `JointTransformerBlock` is designed for the MMDiT (Multi-Modal Diffusion Transformer) architecture. It simultaneously processes image and text tokens in two parallel streams while leveraging a joint attention layer where both streams attend to each other.

This block contains components for:

- Separate adaptive normalization layers for image and context (text) tokens.
- A **joint attention** layer that processes the normalized image and text tokens together.
- Separate feed-forward networks and layer norms for image and text streams.
- Optional gating mechanisms that modulate residual connections.

### Data Flow Diagram

```mermaid
flowchart TB
    ImageInput["Image Tokens<br/>hidden_states"]
    TextInput["Text Tokens<br/>encoder_hidden_states"]
    Timestep["Timestep Embedding<br/>temb"]
    
    subgraph "ParallelNormalization"
        ImgNorm["norm1 (AdaLayerNormZero)"]
        TxtNorm["norm1_context (AdaLayerNormZero / AdaLayerNormContinuous)"]
    end
    
    subgraph "JointAttention"
        JAttn["attn (Attention joint layer)"]
        ImgOut["Image Attention Output"]
        TxtOut["Context Attention Output"]
    end
    
    subgraph "ImageStreamFF"
        ImgNorm2["norm2 (LayerNorm)"]
        ImgFF["ff (FeedForward)"]
        ImgRes["+ residual + gate modulation"]
    end
    
    subgraph "TextStreamFF"
        TxtNorm2["norm2_context (LayerNorm)"]
        TxtFF["ff_context (FeedForward)"]
        TxtRes["+ residual + gate modulation"]
    end
    
    ImageInput --> ImgNorm
    TextInput --> TxtNorm
    Timestep --> ImgNorm
    Timestep --> TxtNorm
    
    ImgNorm --> JAttn
    TxtNorm --> JAttn
    
    JAttn --> ImgOut
    JAttn --> TxtOut
    
    ImgOut --> ImgNorm2
    ImgNorm2 --> ImgFF
    ImgFF --> ImgRes
    
    TxtOut --> TxtNorm2
    TxtNorm2 --> TxtFF
    TxtFF --> TxtRes
```

Sources: [src/diffusers/models/attention.py:580-748]()

---

## Modern DiT Blocks and Optimizations

Modern diffusion transformer architectures (such as Flux, Qwen-Image, and Qwen-Image 2.1) introduce advanced transformer block paradigms featuring single-stream processing, rotary position embeddings (RoPE), and prefix KV caching [src/diffusers/models/transformers/transformer_qwenimage21.py:56-86]().

- **Single Transformer Blocks**: Instead of maintaining rigid separation between image and text streams throughout every single layer, architectures like Flux and Qwen-Image use single-stream blocks where concatenated or unified token sequences pass through shared attention and MLP layers.
- **KV Caching (`QwenImage21KVCache`, `Flux2KVCache`)**: To optimize multi-step inference, modern blocks extract and cache the prefix key and value projections (post-RoPE) for text and condition-image tokens during the initial denoising or prefill step, avoiding redundant computations across subsequent denoising iterations [src/diffusers/models/transformers/transformer_qwenimage21.py:56-86](), [tests/models/transformers/test_models_transformer_flux2.py:21-26]().

Sources: [src/diffusers/models/transformers/transformer_qwenimage21.py:56-86](), [tests/models/transformers/test_models_transformer_flux2.py:21-26]()

---

## Component Integration and Data Flow

To clarify how the natural language inputs and code entities relate in the context of transformer blocks:

```mermaid
graph LR
    NaturalLanguageSpace["NaturalLanguageSpace"]
    CodeEntitySpace["CodeEntitySpace"]

    NaturalLanguageSpace -->|Uses Transformer Blocks| CodeEntitySpace
    NaturalLanguageSpace -->|Processes Latent & Encoded Inputs| BasicTransformerBlockEntity["BasicTransformerBlock<br/>src/diffusers/models/attention.py"]
    NaturalLanguageSpace -->|Processes Parallel Image + Text Streams| JointTransformerBlockEntity["JointTransformerBlock<br/>src/diffusers/models/attention.py"]
    
    BasicTransformerBlockEntity -->|Self-Attention & Cross-Attention Layers| AttentionClassEntity["Attention<br/>src/diffusers/models/attention_processor.py"]
    JointTransformerBlockEntity -->|Joint Attention Layer| AttentionClassEntity

    BasicTransformerBlockEntity -->|Adaptive LayerNorms| AdaLayerNormClassesEntity["AdaLayerNorm & AdaLayerNormZero<br/>src/diffusers/models/normalization.py"]
    JointTransformerBlockEntity -->|Adaptive LayerNorms| AdaLayerNormClassesEntity

    AdaLayerNormClassesEntity -->|Conditioned on Timestep Embeddings| TimestepEmbeddingsEntity["TimestepEmbeddings<br/>src/diffusers/models/embeddings.py"]
```

Sources: [src/diffusers/models/attention.py:580-941](), [src/diffusers/models/attention_processor.py:52-151](), [src/diffusers/models/normalization.py:27-172]()

---

```mermaid
graph TB
    subgraph "TransformerBlockExecutionFlow"
        InputHiddenStates["hidden_states (B, S, D)"]
        NormLayer1["norm1 (AdaLayerNorm / LayerNorm)"]
        SelfAttention["attn1 (self-attention)"]
        NormLayer2["norm2 (LayerNorm)"]
        CrossAttention["attn2 (cross-attention)"]
        NormLayer3["norm3 (LayerNorm)"]
        FeedForwardModule["FeedForward"]
        OutputHiddenStates["Output hidden_states"]
    end
    
    InputHiddenStates --> NormLayer1
    NormLayer1 --> SelfAttention
    SelfAttention --> NormLayer2
    NormLayer2 --> CrossAttention
    CrossAttention --> NormLayer3
    NormLayer3 --> FeedForwardModule
    FeedForwardModule --> OutputHiddenStates
```

Sources: [src/diffusers/models/attention.py:752-941]()

---

## Summary

Transformer blocks in Diffusers handle complex attention and conditioning mechanisms critical for high-quality diffusion model performance:

- The `BasicTransformerBlock` encapsulates standard sequential transformer layers with configurable normalization.
- The `JointTransformerBlock` enables parallel multi-stream processing and joint attention, crucial for models like Stable Diffusion 3.
- Modern DiT blocks incorporate single-stream processing, rotary position embeddings, and KV caching (`QwenImage21KVCache`, `Flux2KVCache`) for optimized inference.
- Both leverage adaptive normalization layers (`AdaLayerNorm`, `AdaLayerNormZero`) to incorporate timestep and conditioning signals effectively.
- Attention computation is delegated to the `Attention` class and its processors, ensuring flexibility and optimization.

Sources: [src/diffusers/models/attention.py:580-941](), [src/diffusers/models/transformers/transformer_qwenimage21.py:56-86]()

---

# References

- BasicTransformerBlock and JointTransformerBlock implementations: `src/diffusers/models/attention.py` [580-941]()
- Attention mechanism: `src/diffusers/models/attention_processor.py` [52-151]()
- Adaptive normalization layers: `src/diffusers/models/normalization.py` [27-172]()
- Timestep embeddings conditioning: `src/diffusers/models/embeddings.py` [27-78]()
- Qwen-Image 2.1 KV Cache and transformer components: `src/diffusers/models/transformers/transformer_qwenimage21.py` [56-86]()

Sources: [src/diffusers/models/attention.py:580-941](), [src/diffusers/models/attention_processor.py:52-151](), [src/diffusers/models/normalization.py:27-172](), [src/diffusers/models/embeddings.py:27-78](), [src/diffusers/models/transformers/transformer_qwenimage21.py:56-86]()

---

# Page: ResNet and Convolutional Blocks

# ResNet and Convolutional Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/model_loading_utils.py](src/diffusers/models/model_loading_utils.py)
- [src/diffusers/models/transformers/transformer_minimax_h3.py](src/diffusers/models/transformers/transformer_minimax_h3.py)
- [src/diffusers/modular_pipelines/minimax_h3/before_denoise.py](src/diffusers/modular_pipelines/minimax_h3/before_denoise.py)
- [src/diffusers/modular_pipelines/p_h3_image/before_denoise.py](src/diffusers/modular_pipelines/p_h3_image/before_denoise.py)
- [src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py](src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py)
- [tests/models/test_modeling_common.py](tests/models/test_modeling_common.py)
- [tests/models/transformers/test_models_transformer_minimax_h3.py](tests/models/transformers/test_models_transformer_minimax_h3.py)
- [tests/models/unets/test_models_unet_2d_condition.py](tests/models/unets/test_models_unet_2d_condition.py)
- [utils/generate_model_tests.py](utils/generate_model_tests.py)

</details>



This document covers the residual network (ResNet) and convolutional block implementations used throughout the Diffusers model architecture layer. These blocks serve as the fundamental building blocks for UNet-based and some Transformer-based diffusion models, handling spatial feature extraction, temporal modeling, and time-conditioned transformations.

**Scope**: This page focuses on the concrete implementations of ResNet blocks, convolutional layers, and their variants for 2D images, 1D sequences, and 3D video data. For information about the attention mechanisms that complement these blocks, see [Attention System](4.1). For embeddings that condition these blocks, see [Embeddings](4.4). For normalization layer details, see [Normalization Layers](4.5).

## Overview

ResNet blocks in Diffusers provide the convolutional backbone for processing spatial and temporal features in diffusion models. The library implements multiple variants tailored for different modalities and conditioning strategies:

| Block Type | Dimensionality | Primary Use Case | Key Features |
| :--- | :--- | :--- | :--- |
| `ResnetBlock2D` | 2D | Standard image UNet blocks | GroupNorm, time embedding injection |
| `ResnetBlockCondNorm2D` | 2D | Conditional models | Adaptive GroupNorm and SpatialNorm conditioning |
| `Conv1dBlock` | 1D | Sequential/RL tasks | Conv1d + GroupNorm + activation |
| `ResidualTemporalBlock1D` | 1D | Temporal sequences | Time-conditioned residual Conv1d block |
| `TemporalConvLayer` | 3D | Video frame mixing | Temporal-only Conv3d with identity init |
| `TemporalResnetBlock` | 3D | Video temporal processing | 3D Conv ResNet block with time conditioning |
| `SpatioTemporalResBlock` | 2D+3D | Video generation (SVD) | Spatial-Temporal hybrid with learned blending |

These blocks serve as the core computational units inside UNet variants for tasks ranging from still image generation to video and animation.

Sources: [src/diffusers/models/resnet.py:43-798]()

## Architecture Hierarchy

The following diagram maps high-level architectural concepts to specific code entities implemented in `resnet.py` and related UNet block files, establishing a direct bridge between natural language descriptions and the underlying code entity space.

```mermaid
graph TB
    subgraph "2D_Image_Blocks"
        ResnetBlock2D["ResnetBlock2D"]
        ResnetBlockCondNorm2D["ResnetBlockCondNorm2D"]
    end
    
    subgraph "1D_Sequential_Blocks"
        Conv1dBlock["Conv1dBlock"]
        ResidualTemporalBlock1D["ResidualTemporalBlock1D"]
    end
    
    subgraph "3D_Video_Blocks"
        TemporalConvLayer["TemporalConvLayer"]
        TemporalResnetBlock["TemporalResnetBlock"]
    end
    
    subgraph "Hybrid_Blocks"
        SpatioTemporalResBlock["SpatioTemporalResBlock"]
        AlphaBlender["AlphaBlender"]
    end
    
    subgraph "UNet_Model_Containers"
        UNet2D["UNet2DConditionModel"]
        UNet3D["UNet3DConditionModel"]
        UNetMotion["UNetMotionModel"]
    end
    
    subgraph "Conditioning_and_Normalization"
        AdaGroupNorm["AdaGroupNorm"]
        SpatialNorm["SpatialNorm"]
        TimeEmb["TimestepEmbedding"]
    end
    
    ResnetBlock2D --> TimeEmb
    ResnetBlockCondNorm2D --> AdaGroupNorm
    ResnetBlockCondNorm2D --> SpatialNorm
    
    SpatioTemporalResBlock --> ResnetBlock2D
    SpatioTemporalResBlock --> TemporalResnetBlock
    SpatioTemporalResBlock --> AlphaBlender
    
    UNet2D --> ResnetBlock2D
    UNet3D --> TemporalResnetBlock
    UNetMotion --> SpatioTemporalResBlock
```

Sources: [src/diffusers/models/resnet.py:43-798](), [src/diffusers/models/unets/unet_2d_condition.py:76-150](), [src/diffusers/models/unets/unet_3d_condition.py:62-126](), [src/diffusers/models/unets/unet_motion_model.py:50-150]()

## ResnetBlock2D: Standard 2D ResNet Block

`ResnetBlock2D` is the principal ResNet block in Diffusers, widely used as the backbone convolutional block for UNet-based stable diffusion models. It consists of:

- Two 2D convolution layers with GroupNorm normalization.
- Conditioning through time embeddings (`temb`).
- Optional upsampling/downsampling inside the block.
- Skip connections with optional 1x1 conv projection when input/output channels differ.

### Structure Diagram

This diagram maps the functional data flow of `ResnetBlock2D` directly to its internal PyTorch execution units and operator classes within `src/diffusers/models/resnet.py`.

```mermaid
graph LR
    Input["input_tensor"] --> Norm1["GroupNorm_norm1"]
    Norm1 --> Act1["nonlinearity"]
    Act1 --> Up["upsample_optional"]
    Up --> Conv1["Conv2d_conv1"]
    Conv1 --> TimeEmbProjection["add_temb_proj"]
    TimeEmbProjection --> Norm2["GroupNorm_norm2"]
    Norm2 --> Act2["nonlinearity"]
    Act2 --> Dropout["Dropout"]
    Dropout --> Conv2["Conv2d_conv2"]
    
    Input --> Shortcut["conv_shortcut"]
    Shortcut --> Add["add_residual"]
    Conv2 --> Add
    Add --> Scale["output_scale_factor"]
    Scale --> Output["output_tensor"]
```

Sources: [src/diffusers/models/resnet.py:189-373]()

### Key Parameters

| Parameter | Description |
| :--- | :--- |
| `in_channels` | Number of input feature channels |
| `out_channels` | Number of output feature channels for first conv layer |
| `temb_channels` | Channels in the time embedding vector (usually 512) |
| `time_embedding_norm` | Conditioning norm type: `"default"` (additive) or `"scale_shift"` |
| `up` / `down` | Boolean flags to optionally upsample or downsample inside the block |
| `output_scale_factor` | Float scaling factor applied to output (often 1.0 or 1/√2) |

Sources: [src/diffusers/models/resnet.py:220-242]()

### Time Embedding Conditioning

Two modes support time embedding conditioning — used for denoising steps in diffusion:

- **Default Additive Mode**
  ```python
  hidden_states = hidden_states + temb
  hidden_states = self.norm2(hidden_states)
  ```
- **Scale-Shift Mode** (modulates scale and shift after norm)
  ```python
  time_scale, time_shift = torch.chunk(temb, 2, dim=1)
  hidden_states = self.norm2(hidden_states)
  hidden_states = hidden_states * (1 + time_scale) + time_shift
  ```

Scale-shift conditioning provides a stronger adaptive modulation of features.

Sources: [src/diffusers/models/resnet.py:343-361]()

### Upsampling / Downsampling

`ResnetBlock2D` optionally integrates upsampling/downsampling layers, which are based on `Upsample2D` and `Downsample2D` classes. This allows spatial scaling within the block and supports stable diffusion architectures needing multi-scale features.

Sources: [src/diffusers/models/resnet.py:129-134]()

## ResnetBlockCondNorm2D: Conditional Normalization Variant

`ResnetBlockCondNorm2D` is a ResNet block variant that directly incorporates conditioning info into the normalization layers. This block is used in more conditioning-sensitive models like Versatile Diffusion.

### Normalization Modes

| Mode | Norm used | Description |
| :--- | :--- | :--- |
| `"ada_group"` | `AdaGroupNorm` | Adaptive group normalization conditioned by time embedding |
| `"spatial"` | `SpatialNorm` | Spatial conditioning per location |

```python
if time_embedding_norm == "ada_group":
    norm1 = AdaGroupNorm(temb_channels, in_channels, groups)
elif time_embedding_norm == "spatial":
    norm1 = SpatialNorm(in_channels, temb_channels)
else:
    raise ValueError(...)
```

Sources: [src/diffusers/models/resnet.py:43-121]()

### Forward Pass

Forward pass applies conditioning as:

1. Normalize input with `norm1`, conditioned on `temb`.
2. Apply activation and first convolution.
3. Normalize with `norm2` with conditioning.
4. Apply dropout and second convolution.
5. Add skip connection via shortcut conv if needed.

This conditioning through normalization allows stronger integration with control signals than the additive approach in `ResnetBlock2D`.

Sources: [src/diffusers/models/resnet.py:148-187]()

## 1D Temporal Blocks

### Conv1dBlock

A modular 1D convolution block with:

- Conv1d layer
- GroupNorm normalization (using 4D input adaptation)
- Activation function

Used in sequential or reinforcement learning contexts with time series data.

Sources: [src/diffusers/models/resnet.py:377-421]()

### ResidualTemporalBlock1D

Implements a residual temporal block with two `Conv1dBlock`s and time embedding conditioning injected via linear projection and added after the first conv block.

Sources: [src/diffusers/models/resnet.py:424-469]()

## 3D Temporal Blocks

For video and spatio-temporal data, Diffusers offers blocks using 3D convolutions focusing on temporal feature mixing.

### TemporalConvLayer

`TemporalConvLayer` applies temporal-only 3D convolutions (kernel shape `(3,1,1)`), effectively mixing information across frames while preserving spatial resolution.

- The last convolution is initialized as identity (`conv4.weight` zeroed), enabling the layer to start as an identity transform and learn temporal mixing progressively.
- Used in text-to-video models like ModelScope.

Sources: [src/diffusers/models/resnet.py:471-540]()

### TemporalResnetBlock

A 3D ResNet block extending 2D ResNet blocks into the temporal domain:

- Uses 3D `Conv3d` with kernel `(3,1,1)` for temporal convolutions.
- Incorporates time embedding conditioning injected through a linear projection.
- Employs residual connections and GroupNorm.

Sources: [src/diffusers/models/resnet.py:542-632]()

## SpatioTemporalResBlock: Hybrid Architecture

Designed for video diffusion with spatial-temporal feature modeling in Stable Video Diffusion (SVD).

### Architecture Diagram

```mermaid
graph TB
    Input["hidden_states"] --> SpatialResBlock["ResnetBlock2D"]
    SpatialResBlock --> Reshape["reshape_to_5d"]
    Reshape --> SpatialBranch["spatial_path"]
    Reshape --> TemporalBranch["temporal_path"]
    TemporalBranch --> TemporalResBlock["TemporalResnetBlock"]
    SpatialBranch --> Mixer["AlphaBlender"]
    TemporalResBlock --> Mixer
    Mixer --> ReshapeBack["reshape_to_4d"]
    ReshapeBack --> Output["output_tensor"]
```

### AlphaBlender

A module that blends spatial and temporal representations using various strategies:

- `"fixed"`: static blending coefficient.
- `"learned"`: trainable scalar with sigmoid activation.
- `"learned_with_images"`: additionally uses an image-only indicator to disable temporal mixing for static frames.

This enables flexible mixing of temporal and spatial features to leverage motion while preserving frame-level quality.

Sources: [src/diffusers/models/resnet.py:635-798]()

## Implementation and Data Flow in UNet

An example data flow of `ResnetBlock2D` inside a 2D UNet downsampling block:

```mermaid
sequenceDiagram
    participant UNet as UNet2DConditionModel
    participant Down as DownBlock2D
    participant Res as ResnetBlock2D
    participant Norm1 as GroupNorm_norm1
    participant Conv1 as Conv2d_conv1
    participant TEmb as temb_proj
    participant Norm2 as GroupNorm_norm2
    participant Conv2 as Conv2d_conv2
    participant Shortcut as conv_shortcut
    participant Add as Add_Residual

    UNet->>Down: forward_input_temb
    loop layers_per_block
        Down->>Res: forward_hidden_states_temb
        Res->>Norm1: norm1_hidden_states
        Res->>Conv1: conv1_activation_norm1
        Res->>TEmb: add_temb_proj_temb
        Res->>Norm2: norm2_hidden_states
        Res->>Conv2: conv2_activation_norm2
        Res->>Shortcut: conv_shortcut_input
        Conv2->>Add: add_residual_connection
        Shortcut->>Add: add_residual_connection
        Add-->>Down: residual_output
    end
    Down-->>UNet: output
```

Sources: [src/diffusers/models/unets/unet_2d_condition.py:76-150](), [src/diffusers/models/resnet.py:320-373]()

## Performance Considerations

- Upsampling in `ResnetBlock2D` invokes `.contiguous()` when batch size is large ($\ge 64$) to avoid PyTorch memory fragmentation issues [src/diffusers/models/resnet.py:332-336]().
- FIR filter-based upsampling/downsampling implemented as `FirUpsample2D` and `FirDownsample2D` support aliased-free resampling [src/diffusers/models/resnet.py:25-41]().
- The `TemporalConvLayer`'s identity initialization facilitates stable learning of temporal correlations by starting from a no-op baseline.

Sources:  
[src/diffusers/models/resnet.py:43-798](),  
[src/diffusers/models/unets/unet_2d_condition.py:76-150](),  
[src/diffusers/models/unets/unet_3d_condition.py:62-126](),  
[src/diffusers/models/unets/unet_motion_model.py:50-150]()

---

# Page: Embeddings

# Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/transformers/transformer_qwenimage.py](src/diffusers/models/transformers/transformer_qwenimage.py)

</details>



This page documents the embedding systems in the `diffusers` library. Embeddings encode positional information (spatial, temporal, and spatio-temporal), conditioning signals (timesteps, class labels, image sizes), and convert input data (images/videos) into patch-based token representations suitable for transformer and attention-based architectures.

For information about normalization layers that use embeddings for conditioning, see [Normalization Layers](#4.5). For information about how embeddings integrate with attention mechanisms, see [Attention System](#4.1) and [Transformer Blocks](#4.2).

## Overview

Embeddings in diffusion models serve three primary purposes:

1.  **Timestep Conditioning**: Encode the scalar diffusion timestep as a continuous signal that conditions the denoising process via adaptive normalization or cross-attention.
2.  **Positional Encoding**: Provide spatial and temporal position information to attention layers, either through additive sinusoidal encodings or multiplicative rotary embeddings (RoPE).
3.  **Input Transformation**: Convert high-dimensional images and videos into flattened sequences of projected patches.

All primary embedding implementations are located in [src/diffusers/models/embeddings.py]().

## Embedding Type Taxonomy

The following diagram maps the high-level embedding categories to their specific code implementations:

```mermaid
graph TB
    subgraph "Timestep_Conditioning"
        TimestepSinusoidal["get_timestep_embedding()<br/>Sinusoidal Encoding"]
        TimestepCombined["CombinedTimestepLabelEmbeddings<br/>Timestep + Class Labels"]
        TimestepSize["PixArtAlphaCombinedTimestepSizeEmbeddings<br/>Timestep + Size + Aspect Ratio"]
        TimestepMLP["TimestepEmbedding<br/>MLP Projection Layer"]
    end
    
    subgraph "Positional_Embeddings"
        Sinusoidal1D["get_1d_sincos_pos_embed_from_grid()<br/>1D Sinusoidal"]
        Sinusoidal2D["get_2d_sincos_pos_embed()<br/>2D Sinusoidal"]
        Sinusoidal3D["get_3d_sincos_pos_embed()<br/>3D Sinusoidal (Video)"]
        
        Rotary1D["get_1d_rotary_pos_embed()<br/>1D RoPE"]
        Rotary2D["get_2d_rotary_pos_embed()<br/>2D RoPE"]
        Rotary3D["get_3d_rotary_pos_embed()<br/>3D RoPE (Video)"]
    end
    
    subgraph "Patch_Embeddings"
        PatchEmbed["PatchEmbed<br/>Standard Image to Patches"]
        LuminaPatch["LuminaPatchEmbed<br/>Lumina-T2X Linear Projection"]
        CogVideoPatch["CogVideoXPatchEmbed<br/>Video Patches + Text Tokens"]
        CogView3Patch["CogView3PlusPatchEmbed<br/>Image Patches + Text Tokens"]
    end
    
    Embeddings["Embedding Systems"]
    
    Embeddings --> TimestepSinusoidal
    Embeddings --> TimestepCombined
    Embeddings --> TimestepSize
    
    Embeddings --> Sinusoidal1D
    Embeddings --> Sinusoidal2D
    Embeddings --> Sinusoidal3D
    Embeddings --> Rotary1D
    Embeddings --> Rotary2D
    Embeddings --> Rotary3D
    
    Embeddings --> PatchEmbed
    Embeddings --> LuminaPatch
    Embeddings --> CogVideoPatch
    Embeddings --> CogView3Patch
```

**Sources:** [src/diffusers/models/embeddings.py:27-1154](), [src/diffusers/models/normalization.py:24-25]()

## Timestep Embeddings

Timestep embeddings encode the scalar diffusion process timestep into a high-dimensional vector.

### Sinusoidal Timestep Encoding
The `get_timestep_embedding()` function implements the sinusoidal encoding used in DDPM. It generates a vector of size `embedding_dim` where the first half contains sine components and the second half contains cosine components. The embedding can optionally flip the sine and cosine order, and apply scaling factors to frequencies and overall magnitude to adjust the representation for different model scales or timestep ranges [src/diffusers/models/embeddings.py:27-78](), [src/diffusers/models/transformers/transformer_qwenimage.py:42-93]().

```mermaid
graph LR
    Timestep["timesteps<br/>[batch_size]"] --> Frequencies["exponent = -log(max_period) * arange / (half_dim - shift)"]
    Frequencies --> Product["emb = timesteps * exp(exponent)"]
    Product --> SinCos["torch.cat([sin(emb), cos(emb)])"]
    SinCos --> Padding["Optional: Zero Padding<br/>(if dim is odd)"]
    Padding --> Output["Timestep Embedding<br/>[batch_size, embedding_dim]"]
```

### Combined and Adaptive Conditioning
Specialized classes handle multi-modal conditioning by combining timesteps with other metadata:

| Class                          | Functionality                                                 | File Reference                               |
|-------------------------------|---------------------------------------------------------------|----------------------------------------------|
| `CombinedTimestepLabelEmbeddings`   | Concatenates timestep embeddings with learned class label embeddings. | [src/diffusers/models/normalization.py:24]() |
| `PixArtAlphaCombinedTimestepSizeEmbeddings` | Combines timestep with image resolution and aspect ratio metadata.     | [src/diffusers/models/normalization.py:24]() |
| `TimestepEmbedding`            | An MLP stack (Linear -> Activation -> Linear) that projects sinusoidal timesteps to a desired dimension. | [src/diffusers/models/embeddings.py:371-409]() |

### Integration with Normalization

Timestep embeddings are typically consumed by adaptive normalization layers such as `AdaLayerNorm` and `AdaLayerNormZero`. These layers take timestep embeddings and use them to predict scale and shift parameters that modulate the hidden states in attention and feed-forward blocks, allowing the model to condition on the diffusion step effectively.

For instance, `AdaLayerNormZero` expands the embedding into six tensors (`shift_msa`, `scale_msa`, `gate_msa`, `shift_mlp`, `scale_mlp`, `gate_mlp`) to modulate multiple parts of the Transformer block [src/diffusers/models/normalization.py:130-171]().

**Sources:** [src/diffusers/models/embeddings.py:27-78,371-409](), [src/diffusers/models/normalization.py:27-172](), [src/diffusers/models/transformers/transformer_qwenimage.py:42-93]()

## Positional Embeddings (Sinusoidal)

Positional embeddings encode spatial and temporal positional information for input tokens, essential for attention mechanisms to capture positional context.

### 1D Sinusoidal Embeddings
Function `get_1d_sincos_pos_embed_from_grid()` generates 1D sinusoidal embeddings based on a coordinate grid, which is used as a building block in higher-dimensional embeddings [src/diffusers/models/embeddings.py:514-561]().

### 2D Sinusoidal Embeddings
The function `get_2d_sincos_pos_embed()` generates 2D position embeddings for images by creating a mesh grid over height and width dimensions and applying 1D sinusoidal embedding on each axis. The outputs are concatenated to form the final 2D positional embedding tensor with a shape corresponding to `(num_patches, embedding_dim)` [src/diffusers/models/embeddings.py:221-319]().

With support for interpolation, the model can rescale positional embeddings for images of different resolutions by scaling coordinate grids accordingly. This supports zero-shot generalization to novel image sizes during inference [src/diffusers/models/embeddings.py:85-86]().

### 3D Sinusoidal Embeddings for Video
For video data, `get_3d_sincos_pos_embed()` extends the sinusoidal embeddings to three dimensions: temporal (frames), height, and width spatial dimensions.

- The embedding dimension is split, with about 75% allocated to spatial dimensions and 25% to temporal.
- Separate 1D sinusoidal embeddings are computed for the temporal axis.
- The spatial embeddings are generated using 2D sinusoidal embeddings and then repeated over the temporal frames.
- The temporal and spatial embeddings are concatenated to form the final 3D positional embedding tensor of shape `[temporal_size, spatial_size[0] * spatial_size[1], embed_dim]`.

This function supports both NumPy and PyTorch output formats [src/diffusers/models/embeddings.py:81-152]().

```mermaid
graph LR
    SpatialCoords["Spatial grid (H, W) scaled by spatial_interpolation_scale"] --> GridMesh2D["Meshgrid and stack"]
    GridMesh2D --> PosEmbSpatial["get_2d_sincos_pos_embed_from_grid()"]
    
    TemporalCoords["Temporal grid (T) scaled by temporal_interpolation_scale"] --> PosEmbTemporal["get_1d_sincos_pos_embed_from_grid()"]
    
    PosEmbSpatial --> RepeatSpatial["Repeat for each temporal frame"]
    PosEmbTemporal --> RepeatTemporal["Repeat for each spatial location"]
    
    RepeatSpatial --> Concat["Concatenate along embedding dim"]
    RepeatTemporal --> Concat
    
    Concat --> Output3DPosEmb["Final 3D Positional Embeddings: [T, H*W, D]"]
```

**Sources:** [src/diffusers/models/embeddings.py:81-319]()

## Rotary Positional Embeddings (RoPE)

Rotary embeddings encode relative positions by applying complex rotations to the query and key vectors in attention, without requiring an explicit absolute positional embedding vector.

### RoPE Variants
- **1D RoPE:** Supports sequences by applying rotations across one dimension.
- **2D RoPE:** Extends RoPE to two spatial dimensions for images.
- **3D RoPE:** For video data, incorporates temporal and spatial rotations by partitioning the embedding dimension among temporal, height, and width axes appropriately.

The 3D RoPE splits the embedding channels into temporal and spatial blocks as follows:

| Component  | Embedding Dimension Allocation            |
|------------|-------------------------------------------|
| Temporal   | embed_dim // 4                            |
| Height     | (embed_dim // 4) * 3 // 2                 |
| Width      | (embed_dim // 4) * 3 // 2                 |

This enables encoding relative positions along all three axes in video tensors [src/diffusers/models/embeddings.py:831-1154]().

RoPE is applied usually inside attention query and key computations, modifying the projected vectors before the scaled dot product operation, to impart positional biases implicitly [src/diffusers/models/attention_processor.py:52-150](), [src/diffusers/models/transformers/transformer_qwenimage.py:96-142]().

**Sources:** [src/diffusers/models/embeddings.py:831-1154](), [src/diffusers/models/attention_processor.py:52-150](), [src/diffusers/models/transformers/transformer_qwenimage.py:96-142]()

## Patch Embeddings

Patch embeddings convert input image or video data into flattened token sequences suitable for processing by Transformer and attention layers.

### PatchEmbed Class
The `PatchEmbed` class projects image data into patches using a 2D convolution:

- Uses `nn.Conv2d` with kernel and stride equal to the `patch_size` parameter.
- The convolution projects input latent features of shape `[B, C, H, W]` into a sequence of patches `[B, N, embed_dim]` where N is the number of patches.
- Supports optional appending of a learnable `[cls_token]`.
- Adds fixed 2D sinusoidal positional embeddings to patches.
- Supports cropping or interpolating positional embeddings to accommodate variable input sizes at inference time (e.g., SD3 / Flux cropping logic) [src/diffusers/models/embeddings.py:459-584]().

### Specialized Patch Embeddings for Video with Text Conditioning

#### CogVideoXPatchEmbed

This patch embedder handles multi-modal input combining video and text:

- Text tokens are projected via a linear layer.
- Video frames are patchified either through Conv3D (`patchify_method="conv"`) or linear projection (`patchify_method="linear"`), with support for downsampling.
- Text and video embeddings are concatenated along the sequence dimension.
- 3D sinusoidal positional embeddings are added only to the video part of the sequence.
- Optionally supports dropout.

This design facilitates transformer architectures that jointly process video and text sequences by embedding and fusing both modalities efficiently [src/diffusers/models/embeddings.py:641-772]().

```mermaid
graph TD
    VideoInput["Video Input [B, T, C, H, W]"] --> Patchify["3D Patchify (Conv or Linear)"]
    Patchify --> VideoEmb["Video Token Embeddings"]
    
    TextInput["Text Tokens [B, L, D_text]"] --> TextProj["Linear Projection"]
    TextProj --> TextEmb["Text Token Embeddings"]
    
    VideoEmb --> Concat["Concatenate Video & Text Embeddings"]
    TextEmb --> Concat
    
    PosEmbed3D["3D Sinusoidal Positional Embeddings (Video only)"] --> AddPosEmb["Add to Video Tokens"]
    Concat --> AddPosEmb
    
    AddPosEmb --> OutputEmbeddings["Final Sequence [B, L + T*H*W, D]"]
```

**Sources:** [src/diffusers/models/embeddings.py:459-772]()

## Data Flow: Input to Attention

The typical flow of embeddings from input through patch embedding, timestep conditioning, normalization, and finally to attention layers is illustrated below for a transformer-based diffusion model:

```mermaid
graph TD
    subgraph "Patching_Stage"
        ImgLatents["Latents [B, C, H, W]"] --> PE["`PatchEmbed.forward()`"]
        PE --> Patches["Patches [B, N, D_embed]"]
    end

    subgraph "Conditioning_Stage"
        Timesteps["Timestep Tensor"] --> TSE["`get_timestep_embedding()`"]
        TSE --> TMlp["`TimestepEmbedding` (MLP)"]
        TMlp --> TEmbed["Conditioning Vector [B, D_cond]"]
    end

    subgraph "Normalization_Stage"
        TEmbed -.-> AdaLN["`AdaLayerNormZero` modulates normalization with TEmbed"]
        Patches --> AdaLN --> NormOut["Normalized Patch Embeddings"]
    end

    subgraph "Attention_Block"
        NormOut --> Attn["`Attention.forward()`"]
        Attn --> RoPE["Apply Rotary Embeddings (RoPE) to Q, K"]
        RoPE --> AttnOut["Attention Output"]
    end
```

This illustrates how:

- Raw input latents are patchified into tokens.
- The denoising timestep is embedded sinusoidally and projected via an MLP.
- The timestep embedding conditions the normalization layer.
- Normalized embeddings enter the attention block.
- Rotary positional embeddings are multiplied into attention queries and keys.

All these embedding components cooperate to provide rich conditioning signals and positional information for the diffusion model [src/diffusers/models/attention_processor.py:52-139](), [src/diffusers/models/embeddings.py:459-584](), [src/diffusers/models/normalization.py:130-171]().

---

**Sources:**  
[src/diffusers/models/embeddings.py:27-1154]()  
[src/diffusers/models/normalization.py:24-171]()  
[src/diffusers/models/attention_processor.py:52-150]()  
[src/diffusers/models/transformers/transformer_qwenimage.py:42-142]()

---

# Page: Normalization Layers

# Normalization Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/model_loading_utils.py](src/diffusers/models/model_loading_utils.py)
- [src/diffusers/models/transformers/transformer_minimax_h3.py](src/diffusers/models/transformers/transformer_minimax_h3.py)
- [src/diffusers/modular_pipelines/minimax_h3/before_denoise.py](src/diffusers/modular_pipelines/minimax_h3/before_denoise.py)
- [src/diffusers/modular_pipelines/p_h3_image/before_denoise.py](src/diffusers/modular_pipelines/p_h3_image/before_denoise.py)
- [src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py](src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py)
- [tests/models/test_modeling_common.py](tests/models/test_modeling_common.py)
- [tests/models/transformers/test_models_transformer_minimax_h3.py](tests/models/transformers/test_models_transformer_minimax_h3.py)
- [tests/models/unets/test_models_unet_2d_condition.py](tests/models/unets/test_models_unet_2d_condition.py)
- [utils/generate_model_tests.py](utils/generate_model_tests.py)

</details>



This page documents the normalization layer implementations used throughout diffusion model architectures in the `diffusers` library. These layers apply adaptive normalization that conditions on timestep and other embeddings, which is essential for the diffusion process.

For information about attention mechanisms that use these normalization layers, see [Attention System](). For details on transformer blocks that integrate normalization, see [Transformer Blocks](). For embedding layers that feed into normalization, see [Embeddings]().

## Purpose and Scope

Normalization layers in diffusion models serve two primary functions:

1.  **Standard normalization**: Stabilizing activations during training and inference (LayerNorm, GroupNorm, RMSNorm) `[src/diffusers/models/normalization.py:84-93]()`, `[src/diffusers/models/normalization.py:511-568]()`.
2.  **Adaptive normalization**: Modulating network behavior based on conditioning signals like timestep embeddings `[src/diffusers/models/normalization.py:27-81]()`, `[src/diffusers/models/normalization.py:130-171]()`.

The adaptive variants are critical for diffusion models because they allow the network to adjust its behavior at different noise levels during the denoising process. This page covers all normalization implementations in `src/diffusers/models/normalization.py`, attention-level normalizations, and model-specific conditioning integrations such as those in `[src/diffusers/models/transformers/transformer_minimax_h3.py]()`.

Sources: `[src/diffusers/models/normalization.py:27-171]()`, `[src/diffusers/models/transformers/transformer_minimax_h3.py:104-138]()`

---

## Adaptive Normalization Architecture

Adaptive normalization layers follow a common pattern: they normalize the input and then apply affine transformations derived from conditioning embeddings. The conditioning signal (typically a timestep embedding) controls scale and shift parameters that modulate the normalized features.

### Adaptive Normalization Data Flow

```mermaid
graph LR
    Input["InputTensor<br/>(hidden_states)"]
    Condition["Conditioning<br/>(timestep or embedding)"]

    MLP["nn.Linear + nn.SiLU"]
    Norm["Normalization (LayerNorm / RMSNorm)"]
    Chunk["Chunk<br/>(scale, shift, gate)"]

    Modulate["Modulation<br/>norm(x) * (1 + scale) + shift"]
    Gate["Optional Gating<br/>output * gate"]
    Output["ModulatedOutput"]

    Input --> Norm
    Condition --> MLP
    MLP --> Chunk
    Chunk --> Modulate
    Norm --> Modulate
    Modulate --> Gate
    Gate --> Output
```

Sources: `[src/diffusers/models/normalization.py:27-81]()`, `[src/diffusers/models/normalization.py:130-171]()`

---

## Core Normalization Classes

The library provides several base normalization implementations that are used throughout the codebase.

### Standard Normalization Types

| Class                   | Normalization Type | Key Features                              | Use Cases                      |
|-------------------------|--------------------|-----------------------------------------|--------------------------------|
| `nn.LayerNorm`           | Layer              | Standard PyTorch LayerNorm               | General in transformer blocks  |
| `RMSNorm`                | RMS                | Elementwise affine; optional bias       | Modern transformers (SD3, Flux)|
| `MochiRMSNorm`           | RMS                | Always FP32 precision                    | Mochi video model              |
| `FP32LayerNorm`          | Layer              | Forces FP32 precision for stability     | Mixed precision stability      |
| `GlobalResponseNorm`     | Channel            | ConvNeXt-v2 style normalization         | Convolutional architectures    |
| `LpNorm`                 | Lp                 | Configurable p-norm                      | Query/key normalization        |

Sources: `[src/diffusers/models/normalization.py:84-93]`, `[src/diffusers/models/normalization.py:511-568]`, `[src/diffusers/models/normalization.py:573-599]`, `[src/diffusers/models/normalization.py:601-619]`, `[src/diffusers/models/normalization.py:621-631]`

### RMSNorm Implementation Overview

`RMSNorm` normalizes inputs by their root mean square rather than mean and variance. The implementation uses FP32 computations for numerical stability but returns output in the original input dtype. It includes device-specific optimizations for Torch NPU if available.

Sources: `[src/diffusers/models/normalization.py:511-568]()`

---

## AdaLayerNorm Variants

Adaptive Layer Normalization (AdaLayerNorm) layers condition normalization on external signals such as timestep or combined timestep-label embeddings. The "Zero" variants start their gating parameters at zero, enabling smoother residual updates during training.

### Relationship Among AdaLayerNorm Classes and Conditioning Embeddings

```mermaid
graph TB
    subgraph "BaseClasses"
        BaseNorm["nn.Module"]
    end

    subgraph "AdaptiveNormalization"
        AdaLN["AdaLayerNorm"]
        AdaLNZero["AdaLayerNormZero"]
        AdaLNZeroSingle["AdaLayerNormZeroSingle"]
        SD35["SD35AdaLayerNormZeroX"]
        AdaLNCont["AdaLayerNormContinuous"]
    end

    subgraph "EmbeddingUtilities"
        Temb["get_timestep_embedding"]
        Combined["CombinedTimestepLabelEmbeddings"]
    end

    BaseNorm --> AdaLN
    BaseNorm --> AdaLNZero
    BaseNorm --> AdaLNCont

    Temb -.->|"temb input"| AdaLN
    Combined -.->|"emb input"| AdaLNZero
```

Sources: `[src/diffusers/models/normalization.py:27-171]`, `[src/diffusers/models/embeddings.py:27-78]`

---

### AdaLayerNorm

`AdaLayerNorm` is the foundational adaptive layer normalization that modulates features with scale and shift parameters derived from timestep-conditioned embeddings.

- **Initialization Parameters:**
  - `embedding_dim`: Dimension of conditioning embedding.
  - `num_embeddings` (optional): Size of embedding dictionary for learnable embeddings.
  - `output_dim` (optional): Output dimension; defaults to `2 * embedding_dim` for scale and shift.
  - `chunk_dim`: Dimension along which to split modulation parameters (0 or 1).

Sources: `[src/diffusers/models/normalization.py:27-81]()`

---

### AdaLayerNormZero

This variant, often called AdaLN-Zero, produces 6 modulation parameters for finer-grained control and introduces gating, initialized to zero for stable warm-up.

- **Modulation Parameters:**
  - For self-attention (MSA): `shift_msa, scale_msa, gate_msa`.
  - For feed-forward/MLP: `shift_mlp, scale_mlp, gate_mlp`.

- **Inputs:**
  - `x` (input tensor),
  - `timestep`,
  - optionally `class_labels`, `hidden_dtype`.

Sources: `[src/diffusers/models/normalization.py:130-171]()`

---

### SD35AdaLayerNormZeroX

Stable Diffusion 3.5 employs a specialized normalization producing 9 modulation parameters, supporting dual self-attention streams. These parameters extend those in AdaLayerNormZero for richer control in complex architectures.

- **Modulation splits:**
  - First MSA: `shift_msa, scale_msa, gate_msa`.
  - MLP: `shift_mlp, scale_mlp, gate_mlp`.
  - Second MSA: `shift_msa2, scale_msa2, gate_msa2`.

Sources: `[src/diffusers/models/normalization.py:96-128]()`

---

### AdaLayerNormContinuous

Targets continuous conditioning scenarios where embeddings vary within ranges rather than discrete index positions, suitable for SD3 and Flux models.

- Takes continuous conditioning embedding as input.
- Produces scale and shift without gates.
- Normalizes using `nn.LayerNorm`.

Sources: `[src/diffusers/models/normalization.py:308-353]()`

---

## Model-Specific Normalizations

### CogVideoXLayerNormZero

This layer jointly normalizes video frames and text embeddings in the CogVideoX video diffusion model, outputting separate scale, shift, and gate parameters for each modality.

- Video stream: `shift, scale, gate`.
- Text encoder stream: `enc_shift, enc_scale, enc_gate`.

Sources: `[src/diffusers/models/normalization.py:449-471]()`

---

### CogView3PlusAdaLayerNormZeroTextImage

CogView3Plus models process text and image streams jointly, producing 12 modulation parameters (6 each for image and text). It uses separate `nn.LayerNorm` normalizers (`norm_x` for images, `norm_c` for text).

Sources: `[src/diffusers/models/normalization.py:404-447]()`

---

### MiniMaxH3AdaLayerNormModulation

In MiniMax-H3 multi-modal transformers (`[src/diffusers/models/transformers/transformer_minimax_h3.py]()`), `MiniMaxH3AdaLayerNormModulation` projects shared timestep embeddings into six modulation parameters across multiple modalities (`MINIMAX_H3_MODALITY_NUM = 3` for video, text, and audio).

- **Implementation details:**
  - Maps `time_embed_dim` to `6 * hidden_size * MINIMAX_H3_MODALITY_NUM` via `nn.Linear` `[src/diffusers/models/transformers/transformer_minimax_h3.py:120-124]()`.
  - Chunks outputs into modulation components indexed per `(timestep, modality)` `[src/diffusers/models/transformers/transformer_minimax_h3.py:125-133]()`.

Sources: `[src/diffusers/models/transformers/transformer_minimax_h3.py:104-133]()`

---

## Integration with Attention Blocks

Normalization layers are integrated into attention mechanisms, particularly in the `Attention` class which supports several normalization modes configurable by arguments:

```mermaid
graph TD
    AttnInit["Attention.__init__"]

    subgraph "QKNormalization"
        QKNormParam["qk_norm parameter"]
        NormQ["self.norm_q (nn.LayerNorm or RMSNorm)"]
        NormK["self.norm_k (nn.LayerNorm or RMSNorm)"]
    end

    subgraph "CrossAttentionNormalization"
        CrossNormParam["cross_attention_norm parameter"]
        NormCross["self.norm_cross (LayerNorm or GroupNorm)"]
    end

    AttnInit --> QKNormParam
    QKNormParam -->| "layer_norm" | NormQ
    QKNormParam -->| "rms_norm" | NormQ
    QKNormParam -->| "l2" | NormQ

    AttnInit --> CrossNormParam
    CrossNormParam -->| "layer_norm" | NormCross
    CrossNormParam -->| "group_norm" | NormCross
```

- **Query-Key normalization (`qk_norm`)** supports `"layer_norm"`, `"rms_norm"`, and `"l2"` `[src/diffusers/models/attention_processor.py:192-218]()`.
- **Cross-attention normalization (`cross_attention_norm`)** supports `"layer_norm"` and `"group_norm"` `[src/diffusers/models/attention_processor.py:221-228]()`.

Sources: `[src/diffusers/models/attention_processor.py:192-241]()`

---

## AdaGroupNorm for Convolutional Blocks

`AdaGroupNorm` extends GroupNorm with adaptive affine modulation from conditioning embeddings, predominantly used in convolutional ResNet blocks of UNet architectures.

- The embedding (`emb`) is linearly projected to twice channels and spatially broadcasted.
- The normalized tensor is modulated: `norm(x) * (1 + scale) + shift`.

Sources: `[src/diffusers/models/normalization.py:270-306]()`, `[src/diffusers/models/resnet.py:106-107]()`

---

## Precision and Numerical Stability Considerations

For numerical stability, certain normalization classes operate internally in FP32 precision:

- **FP32LayerNorm**: Casts inputs and parameters to float32 before normalization `[src/diffusers/models/normalization.py:84-93]()`.
- **RMSNorm**: Computes variance in FP32 `[src/diffusers/models/normalization.py:542-567]()`.
- **MochiRMSNorm**: Always performs operations in FP32 `[src/diffusers/models/normalization.py:573-599]()`.

Sources: `[src/diffusers/models/normalization.py:84-93]()`, `[src/diffusers/models/normalization.py:542-567]`, `[src/diffusers/models/normalization.py:573-599]`

---

# Summary Diagrams Connecting Concepts to Code

### AdaLayerNorm and Conditioning Code Entities

```mermaid
graph LR
    InputTensor["hidden_states"]
    Temb["get_timestep_embedding<br/>(src/diffusers/models/embeddings.py:27-78)"]
    Combined["CombinedTimestepLabelEmbeddings<br/>(src/diffusers/models/embeddings.py)"]
    AdaLN["AdaLayerNorm<br/>(src/diffusers/models/normalization.py:27-81)"]
    AdaLNZero["AdaLayerNormZero<br/>(src/diffusers/models/normalization.py:130-171)"]
    Modulation["MiniMaxH3AdaLayerNormModulation<br/>(src/diffusers/models/transformers/transformer_minimax_h3.py:104-133)"]

    Temb --> AdaLN
    Combined --> AdaLNZero
    Temb --> Modulation
    InputTensor --> AdaLN
    InputTensor --> AdaLNZero
    AdaLN --> Output1["Modulated Output"]
    AdaLNZero --> Output2["Modulated Output + Gates"]
    Modulation --> Output3["Modulated Chunk Parameters"]
```

### Integration with Attention Class Entities

```mermaid
graph LR
    AttentionClass["Attention<br/>(src/diffusers/models/attention_processor.py:52)"]
    QKNormParam["qk_norm parameter"]
    CrossNormParam["cross_attention_norm parameter"]
    NormQ["self.norm_q"]
    NormK["self.norm_k"]
    NormCross["self.norm_cross"]

    AttentionClass --> QKNormParam
    AttentionClass --> CrossNormParam
    QKNormParam --> NormQ
    QKNormParam --> NormK
    CrossNormParam --> NormCross
```

Sources: `[src/diffusers/models/normalization.py:27-171]`, `[src/diffusers/models/embeddings.py:27-78]`, `[src/diffusers/models/attention_processor.py:52-241]`, `[src/diffusers/models/transformers/transformer_minimax_h3.py:104-133]`

---

# References

- Adaptive normalization classes and conditioning embeddings are implemented in `[src/diffusers/models/normalization.py:27-171]()` and `[src/diffusers/models/embeddings.py:27-78]()`.
- Attention layer normalization integrations are found in `[src/diffusers/models/attention_processor.py:192-241]()`.
- Multi-modal transformer modulation is implemented in `[src/diffusers/models/transformers/transformer_minimax_h3.py:104-138]()`.
- `AdaGroupNorm` and residual conditional normalization are in `[src/diffusers/models/normalization.py:270-306]()` and `[src/diffusers/models/resnet.py:106-107]()`.

---

# Page: Autoencoders and VAE

# Autoencoders and VAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoder_kl_hunyuan_video15.md](docs/source/en/api/models/autoencoder_kl_hunyuan_video15.md)
- [docs/source/en/api/models/autoencoder_kl_kvae_audio.md](docs/source/en/api/models/autoencoder_kl_kvae_audio.md)
- [docs/source/en/api/models/autoencoder_same.md](docs/source/en/api/models/autoencoder_same.md)
- [docs/source/en/api/models/autoencoderkl_cogvideox.md](docs/source/en/api/models/autoencoderkl_cogvideox.md)
- [docs/source/en/api/models/cogvideox_transformer3d.md](docs/source/en/api/models/cogvideox_transformer3d.md)
- [docs/source/en/api/models/hunyuan_video15_transformer_3d.md](docs/source/en/api/models/hunyuan_video15_transformer_3d.md)
- [docs/source/en/api/models/stable_audio_3_transformer.md](docs/source/en/api/models/stable_audio_3_transformer.md)
- [docs/source/en/api/pipelines/pix2pix.md](docs/source/en/api/pipelines/pix2pix.md)
- [docs/source/en/optimization/pruna.md](docs/source/en/optimization/pruna.md)
- [docs/source/en/quantization/torchao.md](docs/source/en/quantization/torchao.md)
- [scripts/convert_kvae_audio_to_diffusers.py](scripts/convert_kvae_audio_to_diffusers.py)
- [src/diffusers/models/autoencoders/__init__.py](src/diffusers/models/autoencoders/__init__.py)
- [src/diffusers/models/autoencoders/autoencoder_kl_kvae_audio.py](src/diffusers/models/autoencoders/autoencoder_kl_kvae_audio.py)
- [tests/models/autoencoders/test_models_autoencoder_kandinsky6_sr.py](tests/models/autoencoders/test_models_autoencoder_kandinsky6_sr.py)
- [tests/models/autoencoders/test_models_autoencoder_kl_kvae_audio.py](tests/models/autoencoders/test_models_autoencoder_kl_kvae_audio.py)
- [tests/models/autoencoders/test_models_autoencoder_mmaudio.py](tests/models/autoencoders/test_models_autoencoder_mmaudio.py)
- [tests/models/autoencoders/test_models_kandinsky6_vocoder.py](tests/models/autoencoders/test_models_kandinsky6_vocoder.py)
- [tests/models/latent_upscaler/test_models_kandinsky6_latent_upscaler.py](tests/models/latent_upscaler/test_models_kandinsky6_latent_upscaler.py)
- [tests/models/testing_utils/quantization.py](tests/models/testing_utils/quantization.py)
- [tests/models/transformers/test_models_transformer_kandinsky6_sr.py](tests/models/transformers/test_models_transformer_kandinsky6_sr.py)

</details>



Autoencoders in the `diffusers` library provide a standardized way to encode images, videos, and audio into a compressed latent space and decode them back. This page documents architectural variants including standard KL-constrained autoencoders (`AutoencoderKL`), tiny autoencoders (`AutoencoderTiny`), video-specific temporal VAEs (CogVideoX, HunyuanVideo, Wan, Kandinsky6SRVAE), audio and vocoder VAEs (`MMAudioVAE`, `MMAudioVocoder`, `AutoencoderSAME`), Vector Quantized VAEs (`VQModel`), and hybrid discrete-continuous architectures, highlighting their encode/decode interfaces and latent scaling mechanisms.

---

## Core Architecture and Interface

All VAEs in the library are built around core base classes that provide essential encoding and decoding interfaces for compression and reconstruction.

### Encode and Decode Interface

| Method | Input | Output | Description |
| --- | --- | --- | --- |
| `encode` | Input tensor (pixels/audio/video) | `AutoencoderKLOutput` or variant | Encodes input to a latent space distribution or representation. |
| `decode` | Latent tensor | `DecoderOutput` or variant | Decodes latent representations back into sample space. |
| `enable_tiling` | — | — | Enables tiled processing to reduce memory usage for large inputs. |
| `enable_slicing` | — | — | Enables slicing latent batches for memory optimization. |

The latent output is typically a `DiagonalGaussianDistribution` supporting stochastic sampling or mode selection during inference. Latents are scaled using a `scaling_factor` (and optionally shifted) to standardize the distribution for downstream diffusion models.

### Latent Scaling and Shifting

- **Scaling Factor (`scaling_factor`)**: A float parameter used to scale latents to unit variance, ensuring numerical stability and training convergence.
- **Shift Factor (`shift_factor`)**: Applied in models like tiny or SD3/Flux variants to center latent distributions.

These values are stored in model configurations and dictate the normalization behavior during `encode` and `decode`.

### VAE System Overview

This diagram illustrates data flow from input space to latent space and back.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["InputTensor"]
        Latent["LatentRepresentation"]
        Output["ReconstructedTensor"]
    end

    subgraph "CodeEntitySpace"
        Input --> Encoder["Encoder (vae.py)"]
        Encoder --> Distribution["DiagonalGaussianDistribution (vae.py)"]
        Distribution --> Sample["sample() / mode()"]
        Sample --> LatentScaling["scaling_factor (ConfigMixin)"]
        LatentScaling --> Decoder["Decoder (vae.py)"]
        Decoder --> Output
    end
```

Sources: [src/diffusers/models/autoencoders/vae.py:26-152](), [src/diffusers/models/autoencoders/autoencoder_kl.py:36-128]()

---

## AutoencoderKL (Standard VAE)

`AutoencoderKL` is the primary convolutional VAE architecture used in Stable Diffusion models, featuring KL regularization on the latent distribution.

### Implementation Details

- **Encoder**: Downsamples via configurable `down_block_types` (e.g., `DownEncoderBlock2D`) with a middle attention block, outputting parameters for a diagonal Gaussian distribution (mean and log-variance).
- **Quantization Layers**: `quant_conv` and `post_quant_conv` map features between latent and channel spaces.
- **Decoder**: Mirrors encoder blocks (`UpDecoderBlock2D`) to reconstruct the sample.
- **Scaling**: Uses `scaling_factor` (default `0.18215`) for latent normalization.
- **Mixed Precision**: Supports `force_upcast` to `float32` for numerical stability.

```python
autoencoder = AutoencoderKL(...)
distribution = autoencoder.encode(image)
latents = distribution.sample() * autoencoder.config.scaling_factor
reconstruction = autoencoder.decode(latents / autoencoder.config.scaling_factor).sample
```

Sources: [src/diffusers/models/autoencoders/autoencoder_kl.py:36-128](), [src/diffusers/models/autoencoders/vae.py:62-190]()

---

## Video VAE Variants

Video autoencoders extend 2D convolutional VAEs by integrating temporal dimensions and causal convolutions to preserve temporal order across frames.

### CogVideoX, HunyuanVideo, Wan, and Kandinsky6SRVAE

- **CogVideoX**: Utilizes 3D causal convolutions (`CogVideoXCausalConv3d`) and `MochiResnetBlock3D` with frame chunking [src/diffusers/models/autoencoders/autoencoder_kl_cogvideox.py:36-146]().
- **Wan Video**: Implements `WanCausalConv3d` supporting feature caching (`cache_x`) alongside custom down/upsampling layers [src/diffusers/models/autoencoders/autoencoder_kl_wan.py:34-174]().
- **HunyuanVideo**: Employs causal upsampling and specialized 3D ResNet blocks [src/diffusers/models/autoencoders/autoencoder_kl_hunyuan_video.py:46-118]().
- **Kandinsky6SRVAE**: Supports spatial and temporal compression ratios for video super-resolution [tests/models/autoencoders/test_models_autoencoder_kandinsky6_sr.py:52-95]().

### Timeline Dataflow in Video VAE

```mermaid
graph LR
    subgraph "Video Tensors (B, C, T, H, W)"
        InputFrames["InputVideoFrames"]
        CausalConv3D["WanCausalConv3d / HunyuanVideoCausalConv3d / CogVideoXCausalConv3d"]
        TemporalLatents["TemporalLatents"]
        ReconstructedVideo["DecodedVideoFrames"]
    end

    InputFrames --> CausalConv3D
    CausalConv3D -- "Causal Temporal Padding" --> TemporalLatents
    TemporalLatents --> ReconstructedVideo
```

Sources: [src/diffusers/models/autoencoders/autoencoder_kl_wan.py:34-174](), [src/diffusers/models/autoencoders/autoencoder_kl_hunyuan_video.py:46-118](), [src/diffusers/models/autoencoders/autoencoder_kl_cogvideox.py:36-146]()

---

## Audio VAE and Vocoder Architectures

Audio generation pipelines rely on specialized audio VAEs and vocoders to compress raw audio or mel-spectrograms into latent spaces.

- **`MMAudioVAE`**: Compresses audio waveforms into latent representations [tests/models/autoencoders/test_models_autoencoder_mmaudio.py:56-103]().
- **`MMAudioVocoder`**: Reconstructs waveforms from mel-spectrograms using upsampling convolutional blocks [tests/models/autoencoders/test_models_kandinsky6_vocoder.py:37-80]().
- **`AutoencoderSAME`**: Used in Stable Audio 3, stacking `SAMETransformerResamplingBlock` modules to compress stereo audio via differential transformer resampling and soft-norm bottlenecks [docs/source/en/api/models/autoencoder_same.md:13-42]().

Sources: [src/diffusers/models/autoencoders/__init__.py:1-42](), [tests/models/autoencoders/test_models_autoencoder_mmaudio.py:56-103]()

---

## AutoencoderTiny (Distilled Lightweight VAE)

`AutoencoderTiny` provides a simplified, lightweight VAE designed for rapid, low-latency previews and real-time generation. It replaces complex ResNet and attention blocks with `AutoencoderTinyBlock` layers and utilizes magnitude/shift normalization instead of heavy KL-divergence calculations.

Sources: [src/diffusers/models/autoencoders/autoencoder_tiny.py:40-145]()

---

## VQ-VAE (Vector Quantized Variational Autoencoder)

`VQModel` maps continuous features to discrete codebook tokens rather than continuous distributions.

- **Encoder**: Computes latent features.
- **Quantizer**: Performs nearest-neighbor codebook lookup to yield discrete indices and quantized vectors.
- **Decoder**: Reconstructs inputs from quantized codes using `commit_loss` regularization.

```mermaid
graph TD
    InputImage["InputImage"] --> VQEncoder["VQModel.encoder"]
    VQEncoder --> Quantization["Vector Quantizer (Codebook Lookup)"]
    Quantization --> QuantizedLatents["DiscreteLatents"]
    QuantizedLatents --> VQDecoder["VQModel.decoder"]
    VQDecoder --> ReconstructedImage["ReconstructedImage"]
```

Sources: [src/diffusers/models/vq_model.py:14](), [src/diffusers/models/autoencoders/vae.py:46-59]()

---

## Advanced Features: Tiling, Slicing, and Precision

- **Tiling (`enable_tiling()`)**: Splitting inputs into overlapping tiles processed independently, then blended to eliminate memory ceilings for high-resolution generation.
- **Slicing (`enable_slicing()`)**: Processing batch segments sequentially to curb peak memory.
- **Mixed Precision (`force_upcast`)**: Forcing internal operations to `float32` in decoders to prevent artifacts.

Sources: [src/diffusers/models/autoencoders/autoencoder_kl.py:36-128]()

---

# Summary Table of Key Autoencoder Classes

| System / Model | Code Entity | Purpose / Notes |
| --- | --- | --- |
| AutoencoderKL | `AutoencoderKL` [autoencoder_kl.py] | Standard VAE with KL regularized latent distributions. |
| AutoencoderTiny | `AutoencoderTiny` [autoencoder_tiny.py] | Lightweight distilled VAE for fast previews. |
| CogVideoX VAE | `AutoencoderKLCogVideoX` [autoencoder_kl_cogvideox.py] | 3D causal conv architecture for video generation. |
| HunyuanVideo VAE | `AutoencoderKLHunyuanVideo` [autoencoder_kl_hunyuan_video.py] | 3D causal convolutions with causal upsampling. |
| Wan VAE | `AutoencoderKLWan` [autoencoder_kl_wan.py] | 3D causal convs with feature caching (`cache_x`). |
| MMAudio VAE | `MMAudioVAE` [autoencoder_mmaudio.py] | Audio waveform compression VAE. |
| AutoencoderSAME | `AutoencoderSAME` [autoencoder_same.py] | Semantically-aligned music encoder with transformer resampling. |
| VQ-VAE | `VQModel` [vq_model.py] | Discrete codebook vector quantized autoencoder. |

Sources: [src/diffusers/models/autoencoders/__init__.py:1-42]()

---

# Diagrams Bridging Models to Code Entities

### Mapping Natural Language Models to Code Classes

```mermaid
graph TD
    NLP_AE["AutoencodersAndVAE"] --> AEKL["AutoencoderKL (autoencoder_kl.py)"]
    NLP_AE --> AETiny["AutoencoderTiny (autoencoder_tiny.py)"]
    NLP_AE --> VideoVAE["Video VAEs"]
    NLP_AE --> AudioVAE["Audio VAEs"]
    NLP_AE --> VQVAE["VQModel (vq_model.py)"]

    VideoVAE --> CogVideoX["AutoencoderKLCogVideoX (autoencoder_kl_cogvideox.py)"]
    VideoVAE --> Wan["AutoencoderKLWan (autoencoder_kl_wan.py)"]
    AudioVAE --> MMAudio["MMAudioVAE (autoencoder_mmaudio.py)"]
    AudioVAE --> SAME["AutoencoderSAME (autoencoder_same.py)"]
```

Sources: [src/diffusers/models/autoencoders/__init__.py:1-42]()

### Encode/Decode Workflow in `AutoencoderKL`

```mermaid
flowchart LR
    Input["InputImageTensor"] --> encode_fn["AutoencoderKL.encode()"]
    encode_fn --> distribution["DiagonalGaussianDistribution"]
    distribution --> sample_or_mode["sample() / mode()"]
    sample_or_mode --> scale_latents["MultiplyByScalingFactor"]
    scale_latents --> latent_tensor["LatentTensor"]
    latent_tensor --> unscale_latents["DivideByScalingFactor"]
    unscale_latents --> decode_fn["AutoencoderKL.decode()"]
    decode_fn --> Output["ReconstructedTensor"]
```

Sources: [src/diffusers/models/autoencoders/autoencoder_kl.py:36-128](), [src/diffusers/models/autoencoders/vae.py:62-190]()

---

# Page: Attention Backend Dispatch and Parallelism

# Attention Backend Dispatch and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/_redirects.yml](docs/source/en/_redirects.yml)
- [docs/source/en/api/cache.md](docs/source/en/api/cache.md)
- [docs/source/en/api/pipelines/hunyuandit.md](docs/source/en/api/pipelines/hunyuandit.md)
- [docs/source/en/api/pipelines/marigold.md](docs/source/en/api/pipelines/marigold.md)
- [docs/source/en/conceptual/philosophy.md](docs/source/en/conceptual/philosophy.md)
- [docs/source/en/index.md](docs/source/en/index.md)
- [docs/source/en/optimization/attention_backends.md](docs/source/en/optimization/attention_backends.md)
- [docs/source/en/optimization/cache.md](docs/source/en/optimization/cache.md)
- [docs/source/en/optimization/overview.md](docs/source/en/optimization/overview.md)
- [src/diffusers/models/attention.py](src/diffusers/models/attention.py)
- [src/diffusers/models/attention_dispatch.py](src/diffusers/models/attention_dispatch.py)
- [tests/models/test_attention_dispatch.py](tests/models/test_attention_dispatch.py)
- [tests/models/testing_utils/attention.py](tests/models/testing_utils/attention.py)

</details>



This page documents the `attention_dispatch` module within the Diffusers library, which is responsible for managing and selecting optimized attention backends, enabling context parallelism hooks, and supporting distributed inference strategies. The primary goal of this module is to provide a unified and flexible interface for attention computations that can automatically leverage hardware-accelerated kernels, distribute workloads efficiently across GPUs, and improve the speed and memory efficiency of diffusion model inference.

Sources: `[src/diffusers/models/attention_dispatch.py:1-57]()`, `[docs/source/en/optimization/attention_backends.md:12-31]()`

---

## Overview and Purpose

- **Attention Backend Dispatch**: Routes attention computation to the most efficient backend available on the user's environment, with support for FlashAttention, SageAttention, native PyTorch, XFormers, and Hub-downloaded compute kernels.
- **Context Parallelism Support**: Implements hooks and configurations to split attention computations across multiple devices in a ring or Ulysses pattern with automatic communication.
- **Distributed Inference**: Provides utilities that integrate with PyTorch distributed and Hugging Face Accelerate to run pipelines efficiently over multiple GPUs.

Sources: `[src/diffusers/models/attention_dispatch.py:30-80]()`, `[docs/source/en/optimization/attention_backends.md:12-31]()`

---

## Attention Backends and Dispatch System

Attention mechanisms are a core computational pattern in transformer architectures. The Diffusers library supports multiple optimized attention implementations, each suited for different hardware and deployment scenarios.

### Available Attention Backends

| Backend Name | Description | Key Feature |
|---|---|---|
| FlashAttention | Memory-coalescing and recomputation optimized kernel | Minimizes memory reads/writes via tiling and recomputation |
| SageAttention | Quantizes attention to int8 and mixed precision | Improves performance with int8 quantization |
| Native PyTorch | PyTorch's built-in scaled dot product attention | Baseline implementation using `scaled_dot_product_attention` |
| XFormers | Memory-efficient various attention kernels | Supports multiple kernel variants and hardware |
| Hub Kernels | Kernels fetched on-demand via the `kernels` library | Hardware-specific fused kernels (`_flash_3_hub`, `flash_hub`, `sage_hub`, etc.) |

Sources: `[src/diffusers/models/attention_dispatch.py:61-178]()`, `[docs/source/en/optimization/attention_backends.md:21-31]()`

### Backend Availability and Imports

The system dynamically detects availability of these backends based on Torch and hardware versions, loading native packages if installed, and falling back to others with graceful warnings. It defines flags like `_CAN_USE_FLASH_ATTN`, `_CAN_USE_SAGE_ATTN`, and `_CAN_USE_XFORMERS_ATTN` to track viability.

```mermaid
flowchart TD
    A["Environment Detection"] --> B{_CAN_USE_FLASH_ATTN}
    A --> C{_CAN_USE_SAGE_ATTN}
    A --> D{_CAN_USE_XFORMERS_ATTN}
    B -->|True| E["Import flash_attn_func"]
    C -->|True| F["Import sageattn"]
    D -->|True| G["Import xformers"]
    B -->|False| H["Fallback to Native"]
    C -->|False| H
    D -->|False| H

    subgraph "Code Entity Space"
        E
        F
        G
        H
        I["src/diffusers/models/attention_dispatch.py"]
    end
    
    style A fill:#none,stroke:#333,stroke-width:2px
```
Sources: `[src/diffusers/models/attention_dispatch.py:69-178]()`

### Dispatch Mechanism and Context Manager

The central function is `dispatch_attention_fn(query, key, value, ...)` which is called to perform attention computation. Users can temporarily set the attention backend within a Python context using the `attention_backend` context manager:

```python
from diffusers.models.attention_dispatch import attention_backend

with attention_backend("_flash_3_hub"):
    output = model(*inputs)
```

[`~ModelMixin.set_attention_backend`] walks the model's attention layers and applies the chosen backend on each one, while setting the dispatcher's process-wide active backend.

Sources: `[docs/source/en/optimization/attention_backends.md:32-77]()`, `[tests/models/testing_utils/attention.py:23-25]()`

---

## Context Parallelism Hooks and Config

Context parallelism splits transformer attention computations across multiple GPUs, improving memory efficiency and inference speed for large sequence lengths.

### Key Concepts

- `ContextParallelConfig`: Data class describing degrees of parallelism in two dimensions—`ring_degree` and `ulysses_degree`.
- **Ring Attention**: Splits sequence across devices, iteratively passing key-value chunks in a ring. Lower memory usage, overlapping compute and communication.
- **Ulysses Attention**: Each device computes local QKV and all-gathers KV chunks to compute full attention in one pass.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        N1["Ring Attention Parallelism"]
        N2["Ulysses Attention Parallelism"]
    end

    subgraph "Code Entity Space"
        C1["ContextParallelConfig"]
        C2["ParallelConfig"]
        C3["_context_parallel_worker"]
        C4["src/diffusers/models/_modeling_parallel.py"]
    end

    N1 --> C1
    N2 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
```
Sources: `[src/diffusers/models/_modeling_parallel.py]()`, `[tests/models/test_attention_dispatch.py:54-105]()`

---

## Distributed Inference Support

Diffusers supports running model inference distributed over multiple GPUs for handling large models and increasing throughput via batch splitting.

- **Hugging Face Accelerate**: Utilizes `PartialState` to handle device assignment and prompt splitting across processes.
- **PyTorch Distributed (`torch.distributed`)**: Manages process groups manually with rank and world size.
- **Device Mapping**: Supports `device_map` for automatic or manual component-to-GPU placement.

Sources: `[docs/source/en/training/distributed_inference.md]()`

---

## Data Flow and Key Functions

```mermaid
flowchart TD
  Q["Query Tensor"] --> Dispatch["dispatch_attention_fn"]
  K["Key Tensor"] --> Dispatch
  V["Value Tensor"] --> Dispatch
  Dispatch --> BackendSelector{"Select Backend"}
  
  subgraph "Available Backends"
    Flash["FlashAttention"] 
    Sage["SageAttention"] 
    Native["Native PyTorch"] 
    Hub["Hub Kernels"]
  end

  BackendSelector -->|Flash enabled| Flash
  BackendSelector -->|Sage enabled| Sage
  BackendSelector -->|Hub enabled| Hub
  BackendSelector -->|Fallback| Native
  
  Flash --> Output["Attention Output Tensor"]
  Sage --> Output
  Hub --> Output
  Native --> Output

  style Dispatch fill:#none,stroke:#333,stroke-width:2px
```
Sources: `[src/diffusers/models/attention_dispatch.py:1-178]()`, `[docs/source/en/optimization/attention_backends.md:12-31]()`

---

## Important Classes and Functions

| Class/Function | File | Summary |
|---|---|---|
| `dispatch_attention_fn` | `models/attention_dispatch.py` | Main dispatcher function selecting attention backend at runtime |
| `_AttentionBackendRegistry` | `models/attention_dispatch.py` | Registry managing backend implementations and selection |
| `attention_backend` (context manager) | `models/attention_dispatch.py` | Temporarily sets attention backend in context |
| `ContextParallelConfig` | `models/_modeling_parallel.py` | Dataclass specifying context parallelism configuration |
| `_context_parallel_worker` | `tests/models/testing_utils/parallelism.py` | Worker function for distributed testing of context parallelism |

Sources: `[src/diffusers/models/attention_dispatch.py:1-178]()`, `[tests/models/test_attention_dispatch.py:54-105]()`

---

## Environment Variables and Runtime Configuration

- `DIFFUSERS_ATTN_BACKEND`: Force selecting a specific attention backend globally.
- `DIFFUSERS_ATTN_CHECKS`: Enable runtime validation checks on tensors before attention calls for debugging.
- `DIFFUSERS_TRUST_REMOTE_KERNELS`: Trust unvetted kernels from Hugging Face Hub (required for SageAttention Hub backends).

Sources: `[src/diffusers/models/attention_dispatch.py:53]()`, `[docs/source/en/optimization/attention_backends.md:82-111]()`

---

# Page: Hardware Backends: TPU, Neuron, and Compilation

# Hardware Backends: TPU, Neuron, and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/_toctree.yml](docs/source/en/_toctree.yml)
- [docs/source/en/optimization/fp16.md](docs/source/en/optimization/fp16.md)
- [docs/source/en/optimization/neuron.md](docs/source/en/optimization/neuron.md)
- [docs/source/en/optimization/tpu.md](docs/source/en/optimization/tpu.md)

</details>



This page details the implementation and architectural integration of hardware-specific acceleration backends within the Diffusers library, focusing on Google TPUs (`TorchTPU`), AWS Trainium (`TorchNeuron`), and generalized compilation strategies via `torch.compile`. It covers execution modes (eager vs. compiled), binary artifact caching (NEFF cache), static shape constraints, and multi-chip sharding frameworks.

---

## 1. Google TPU Integration (`TorchTPU`)

Google TPUs are integrated into Diffusers through `TorchTPU` (`torch_tpu`), which registers a `"tpu"` device backend and enables pipeline execution with minimal modifications [docs/source/en/optimization/tpu.md:13-29](). 

### Execution Modes and Configuration

`TorchTPU` supports three distinct execution modes depending on how operations are dispatched and optimized:
1. **Strict Eager Mode (Default)**: Activated via `pipe.to("tpu")` using constant `EagerMode.DEFER_NEVER`. Operations are dispatched asynchronously one at a time [docs/source/en/optimization/tpu.md:21-23]().
2. **Optimized Eager Mode**: Activated by setting `TORCH_TPU_DEFER_AND_FUSE=1` (constant `EagerMode.DEFER_AND_FUSE`). Operations are deferred and fused into larger execution graphs to boost performance at the cost of a slightly longer initial compile overhead [docs/source/en/optimization/tpu.md:24]().
3. **Compiled Mode**: Uses Ahead-Of-Time (AOT) compilation via `TpuBackend` through `torch.compile(module, backend="tpu")` [docs/source/en/optimization/tpu.md:25]().

When models exceed single-chip memory capacity (e.g., FLUX.1 on a v6e chip), CPU offloading via [`~DiffusionPipeline.enable_model_cpu_offload`] automatically detects the `"tpu"` device and moves components dynamically during execution [docs/source/en/optimization/tpu.md:31-34]().

```mermaid
graph TD
    A["DiffusionPipeline"] -->|".to('tpu')"| B["TorchTPU Device Backend"]
    B --> C["Strict Eager Mode\nEagerMode.DEFER_NEVER"]
    B --> D["Optimized Eager\nTORCH_TPU_DEFER_AND_FUSE=1"]
    B --> E["Compiled Mode\nTpuBackend"]
    E --> F["Static Shape Graph\ndynamic=False"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class sub5 src
```
Sources: `docs/source/en/optimization/tpu.md:13-35]()`

---

## 2. AWS Trainium Integration (`TorchNeuron`)

AWS Trainium instances execute diffusion models via `torch_neuronx` (`TorchNeuron`), registering a `"neuron"` device [docs/source/en/optimization/neuron.md:13-16](). 

### NEFF Cache Mechanics

Both eager and compiled execution modes utilize a compiled Neuron Executable File (NEFF) format. By default, compiled artifacts are cached in `/tmp/neff_cache`, which is ephemeral and cleared upon system reboots [docs/source/en/optimization/neuron.md:29](). For production deployments, persistence can be enforced by setting the environment variable `TORCH_NEURONX_NEFF_CACHE_DIR` to a designated storage path [docs/source/en/optimization/neuron.md:29]().

```mermaid
graph TD
    A["Flux2KleinPipeline"] -->|".to('neuron')"| B["torch_neuronx Backend"]
    B --> C["Eager Execution\nFirst-run Compilation"]
    B --> D["Compiled Execution\ntorch.compile(backend='neuron')"]
    C --> E["NEFF Artifact Cache\n/tmp/neff_cache"]
    D --> E
    E -->|Override via Env| F["TORCH_NEURONX_NEFF_CACHE_DIR"]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class sub6 src
```
Sources: `docs/source/en/optimization/neuron.md:13-30]()`

---

## 3. Compilation Infrastructure and Constraints

PyTorch's `torch.compile` accelerates denoisers (`pipeline.unet` or `pipeline.transformer`) and autoencoders by lowering execution graphs into optimized Inductor kernels [docs/source/en/optimization/fp16.md:85-87]().

### Recommended Inductor and Compiler Flags

To maximize performance on hardware backends, several PyTorch Inductor configurations should be enabled prior to calling compilation:
* `torch._inductor.config.conv_1x1_as_mm = True` [docs/source/en/optimization/fp16.md:95]()
* `torch._inductor.config.coordinate_descent_tuning = True` [docs/source/en/optimization/fp16.md:96]()
* `torch._inductor.config.epilogue_fusion = False` [docs/source/en/optimization/fp16.md:97]()
* `torch._inductor.config.coordinate_descent_check_all_directions = True` [docs/source/en/optimization/fp16.md:98]()

### Static Shapes Requirement on TPU and Neuron

Unlike GPU compilation which frequently relies on dynamic shapes or runtime re-tracing, hardware accelerators like TPU (`TorchTPU`) and Neuron (`TorchNeuron`) strictly require **static shapes** [docs/source/en/optimization/tpu.md:64-66](), [docs/source/en/optimization/neuron.md:61-63](). 
* `dynamic=False` must be passed to `torch.compile` [docs/source/en/optimization/tpu.md:78](), [docs/source/en/optimization/neuron.md:71]().
* Altering spatial dimensions (`height` or `width`) triggers a one-time recompilation for that distinct shape [docs/source/en/optimization/tpu.md:64-66](), [docs/source/en/optimization/neuron.md:61-63]().
* Changing `num_inference_steps` does **not** trigger recompilation [docs/source/en/optimization/tpu.md:64-66](), [docs/source/en/optimization/neuron.md:61-63]().
* For transformer models featuring stacked identical layers, `compile_repeated_blocks(...)` should be invoked to compile the recurring transformer block once, significantly reducing initial warm-up compile times [docs/source/en/optimization/tpu.md:99-101](), [docs/source/en/optimization/neuron.md:87]().

```mermaid
graph TD
    A["Model Component\npipeline.transformer"] --> B["torch.compile(backend='tpu'/'neuron')"]
    B --> C{"Static Shape Check\ndynamic=False"}
    C -->|New Resolution| D["Full Graph Recompilation\nWarmup Call"]
    C -->|Known Resolution| E["Reuse Compiled NEFF/Tpu Graph"]
    C -->|Step Count Change| E

    sub7["Sources"]
    style sub7 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class sub7 src
```
Sources: `docs/source/en/optimization/fp16.md:85-138()`, `docs/source/en/optimization/tpu.md:58-102()`, `docs/source/en/optimization/neuron.md:56-88()`

---

## 4. Multi-Chip Sharding and Tensor Parallelism

When model memory requirements exceed the bounds of a single TPU chip or NeuronCore, models are partitioned across multiple hardware units using tensor parallelism.

### Distributed Initialization and Device Meshes

Multi-chip setups require initializing a distributed process group with backend descriptors (`"tpu_dist"` for TPUs and `"neuron"` for Trainium) and wrapping chip coordinates in a `DeviceMesh` [docs/source/en/optimization/tpu.md:111-122](), [docs/source/en/optimization/neuron.md:95-105]().

```mermaid
graph TD
    A["Process Group Initialization\ndist.init_process_group()"] --> B["DeviceMesh\nDeviceMesh('tpu' or 'neuron', ... )"]
    B --> C["TensorParallelConfig\nPassed to ModelMixin.from_pretrained()"]
    B --> D["DistributedConfig\nPassed to text_encoder"]
    C --> E["Sharded Transformer\nFlux2Transformer2DModel"]
    D --> E

    sub8["Sources"]
    style sub8 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class sub8 src
```
Sources: `docs/source/en/optimization/tpu.md:103-147()`, `docs/source/en/optimization/neuron.md:89-117()`

### Integration with `TensorParallelConfig`

Components such as `Flux2Transformer2DModel` accept a `TensorParallelConfig` object containing the `DeviceMesh` instance during initialization via [`~ModelMixin.from_pretrained`] [docs/source/en/optimization/tpu.md:132-134](). This ensures that weights are loaded directly into their respective slices across ranks without ever materializing the monolithic weight tensor on a single chip [docs/source/en/optimization/tpu.md:108](). Similarly, text encoders leverage Hugging Face Transformers' native `DistributedConfig` framework synchronized over the identical `DeviceMesh` [docs/source/en/optimization/tpu.md:109-131]().

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/training/create_dataset.md](docs/source/en/training/create_dataset.md)
- [examples/instruct_pix2pix/train_instruct_pix2pix.py](examples/instruct_pix2pix/train_instruct_pix2pix.py)
- [examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py](examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py)
- [examples/text_to_image/train_text_to_image.py](examples/text_to_image/train_text_to_image.py)

</details>



## Purpose and Scope

This document covers the training and fine-tuning infrastructure in the `diffusers` library, including training scripts, dataset implementations, optimization techniques, and validation workflows. The training system enables users to:

- Fine-tune pre-trained diffusion models on custom datasets.
- Perform parameter-efficient fine-tuning using LoRA and DoRA.
- Personalize models with DreamBooth and Textual Inversion.
- Train specialized models like ControlNet and T2I-Adapter.

For detailed information on specific methods and architectures, see the following child pages:
- [Training Scripts Overview](#5.1) — Training script architecture, common patterns, Accelerate integration. For details, see [Training Scripts Overview](#5.1).
- [DreamBooth Training](#5.2) — DreamBooth fine-tuning, prior preservation, and class images. For details, see [DreamBooth Training](#5.2).
- [LoRA Training](#5.3) — LoRA training scripts across SDXL, SD3, Flux, and other architectures. For details, see [LoRA Training](#5.3).
- [Textual Inversion](#5.4) — Textual inversion training and custom token embeddings. For details, see [Textual Inversion](#5.4).
- [Training Infrastructure](#5.5) — EMA, data loading, logging, validation, distillation, and distributed training. For details, see [Training Infrastructure](#5.5).

Sources: [examples/dreambooth/train_dreambooth.py:1-60](), [examples/text_to_image/train_text_to_image.py:1-53]()

---

## Training Script Architecture

All training scripts in the `examples/` directory follow a consistent architecture pattern that integrates model loading, dataset preparation, training loop execution, and validation using the `accelerate` library.

### Common Script Structure

The following diagram maps the high-level training stages to specific code entities and functions found in the standard training scripts.

Diagram: Training Script Lifecycle
```mermaid
graph TB
    subgraph "Initialization Phase"
        ParseArgs["parse_args()<br/>argparse.ArgumentParser"]
        SetupAccel["Accelerator Setup<br/>accelerate.Accelerator"]
    end

    subgraph "Component Loading"
        LoadModels["DiffusionPipeline.from_pretrained()<br/>UNet2DConditionModel<br/>AutoencoderKL"]
        SetupOpt["diffusers.optimization.get_scheduler()<br/>torch.optim.AdamW"]
    end

    subgraph "Data Pipeline"
        PrepareData["Dataset Classes<br/>DreamBoothDataset<br/>TextualInversionDataset"]
        DataLoader["torch.utils.data.DataLoader"]
    end

    subgraph "Execution"
        PrepareAccel["accelerator.prepare()<br/>Model/Optimizer/Dataloader Wrap"]
        TrainLoop["Training Loop<br/>accelerator.backward(loss)<br/>optimizer.step()"]
        Validation["log_validation()<br/>Inference for Monitoring"]
    end

    subgraph "Output"
        SaveModel["save_pretrained()<br/>safetensors.torch.save_file()"]
        ModelCard["save_model_card()<br/>diffusers.utils.hub_utils"]
    end

    ParseArgs --> SetupAccel
    SetupAccel --> LoadModels
    LoadModels --> PrepareData
    PrepareData --> DataLoader
    DataLoader --> SetupOpt
    SetupOpt --> PrepareAccel
    PrepareAccel --> TrainLoop
    TrainLoop --> Validation
    Validation --> TrainLoop
    TrainLoop --> SaveModel
    SaveModel --> ModelCard
```

Sources: [examples/dreambooth/train_dreambooth.py:807-1200](), [examples/text_to_image/train_text_to_image.py:528-1045](), [examples/textual_inversion/textual_inversion.py:190-250]()

### Script Categories

| Script Type           | Purpose                           | Example Script                   | Parameters Trained                                           |
|----------------------|---------------------------------|---------------------------------|------------------------------------------------------------|
| **Full Fine-tuning**   | Train all model parameters       | `train_text_to_image.py`         | `UNet2DConditionModel`, optionally Text Encoder            |
| **DreamBooth**         | Few-shot subject personalization | `train_dreambooth.py`            | UNet + Text Encoder with prior preservation                 |
| **LoRA Fine-tuning**   | Parameter-efficient adaptation   | `train_text_to_image_lora.py`    | Low-rank matrices injected via `peft`                       |
| **DreamBooth LoRA**    | Personalization with LoRA        | `train_dreambooth_lora.py`       | LoRA adapters in UNet/Text Encoder                          |
| **Textual Inversion**  | Learn new concept embeddings     | `textual_inversion.py`           | `text_encoder.get_input_embeddings()`                       |
| **Unconditional**      | Train from scratch/Fine-tune     | `train_unconditional.py`         | `UNet2DModel`                                               |

Sources: [examples/dreambooth/train_dreambooth.py:1-60](), [examples/text_to_image/train_text_to_image_lora.py:16-58](), [examples/textual_inversion/textual_inversion.py:1-60]()

For further details, see [Training Scripts Overview](#5.1).

---

## Training Methods Overview

### Conceptual Model to Code Mapping

This diagram illustrates how different training strategies interact with the core code components of a diffusion system.

Diagram: Training Strategy Mapping
```mermaid
graph LR
    subgraph "Model Components (Code Entities)"
        UNet["UNet2DConditionModel"]
        TE["CLIPTextModel / T5EncoderModel"]
        VAE["AutoencoderKL"]
    end

    subgraph "Training Strategies"
        FT["Full Fine-tuning<br/>(unet.train())"]
        LoRA["LoRA Training<br/>(LoraConfig + peft)"]
        TI["Textual Inversion<br/>(Embedding weight updates)"]
    end

    FT --> UNet
    FT --> TE
    LoRA -.->|"Injects Adapters"| UNet
    LoRA -.->|"Injects Adapters"| TE
    TI -->|"Modifies"| TE
    VAE -.->|"Encodes/Decodes"| FT
```

Sources: [examples/dreambooth/train_dreambooth_lora.py:38-56](), [examples/textual_inversion/textual_inversion.py:175-188](), [src/diffusers/training_utils.py:22-24]()

### Method Comparison

| Method             | Parameters            | Memory            | Training Time | Use Case                              |
|--------------------|----------------------|-------------------|---------------|-------------------------------------|
| **Full Fine-tuning** | All (~1B)            | High (24GB+)      | Slow          | Domain adaptation (e.g., Anime, Medical) |
| **LoRA**            | ~1M - 10M             | Low (12GB)        | Fast          | Style transfer, specific character learning |
| **DreamBooth**      | All (~1B)              | High (24GB+)      | Medium        | Subject personalization (3-5 images)      |
| **Textual Inversion** | ~1k–4k params         | Minimal (8GB)      | Very Fast     | Single concept/object learning          |

For specific implementation details, refer to:
- [DreamBooth Training](#5.2)
- [LoRA Training](#5.3)
- [Textual Inversion](#5.4)

Sources: [examples/dreambooth/train_dreambooth.py:1-60](), [examples/text_to_image/train_text_to_image_lora.py:16-58]()

---

## Dataset Implementation

Datasets in `diffusers` training examples leverage 🤗 `datasets` and `torchvision.transforms` to prepare images and captions. 

- **DreamBoothDataset**: Loads instance images representing the subject and optional class images for prior preservation. For details, see [DreamBooth Training](#5.2) [examples/dreambooth/train_dreambooth.py:611-707]().
- **TextualInversionDataset**: Generates training samples by applying textual templates containing a `placeholder_token`. For details, see [Textual Inversion](#5.4) [examples/textual_inversion/textual_inversion.py:507-590]().

Sources: [docs/source/en/training/create_dataset.md:1-84](), [examples/dreambooth/train_dreambooth.py:611-707](), [examples/textual_inversion/textual_inversion.py:507-590]()

---

## Training Infrastructure

The training subsystem relies on robust infrastructure utilities provided in `diffusers.training_utils` and `accelerate`:

- **Accelerate Integration**: `accelerator.prepare()` handles multi-GPU and mixed-precision wrapping [examples/dreambooth/train_dreambooth.py:814-858]().
- **Signal-to-Noise Ratio Weighting**: `compute_snr` adjusts loss terms for improved training stability [src/diffusers/training_utils.py:81-115]().
- **Exponential Moving Average (EMA)**: `EMAModel` maintains smoothed weights for robust inference [src/diffusers/training_utils.py:26]().
- **Learning Rate Scheduling**: `get_scheduler` configures cosine, linear, and warmup schedules [examples/dreambooth/train_dreambooth.py:55]().

For deep dives into distributed setups, EMA, validation loops, and distillation pipelines, see [Training Infrastructure](#5.5).

Sources: [src/diffusers/training_utils.py:26-115](), [examples/dreambooth/train_dreambooth.py:55-858]()

---

## Validation and Monitoring

Training scripts periodically execute validation routines via functions like `log_validation()` to generate sample outputs using current checkpoints. Results are tracked via TensorBoard or Weights & Biases (`wandb`). Additionally, model cards are automatically populated and saved via `save_model_card()` to assist with Hugging Face Hub publication.

Sources: [examples/dreambooth/train_dreambooth.py:72-205](), [examples/text_to_image/train_text_to_image.py:69-197]()

For further information on child topics, consult the designated child pages:
- [Training Scripts Overview](#5.1)
- [DreamBooth Training](#5.2)
- [LoRA Training](#5.3)
- [Textual Inversion](#5.4)
- [Training Infrastructure](#5.5)

---

# Page: Training Scripts Overview

# Training Scripts Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/controlnet/train_controlnet.py](examples/controlnet/train_controlnet.py)
- [examples/instruct_pix2pix/train_instruct_pix2pix.py](examples/instruct_pix2pix/train_instruct_pix2pix.py)
- [examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py](examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py)
- [examples/text_to_image/train_text_to_image.py](examples/text_to_image/train_text_to_image.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the architecture, common coding patterns, and integration with the [🤗 Accelerate](https://github.com/huggingface/accelerate) library underlying the training scripts in the Diffusers repository. Training scripts are located under the `examples/` directory (e.g., `examples/text_to_image/train_text_to_image.py`, `examples/controlnet/train_controlnet.py`) and serve as self-contained reference implementations demonstrating how to fine-tune and train diffusion models across various modalities and tasks.

Sources: [examples/text_to_image/train_text_to_image.py:1-60](), [examples/controlnet/train_controlnet.py:1-65]()

---

## Common Script Structure

Training scripts across Diffusers share a consistent execution flow that organizes the workflow into argument parsing (`parse_args()`), environment setup, model and dataset loading, training loops, validation routines, and model card generation (`save_model_card()`).

### Typical Execution Flow

```mermaid
graph TB
    main["main"]
    parse_args["parse_args"]
    setup["SetupPhase"]
    train_loop["TrainingLoop"]
    save_publish["SavePublishPhase"]
    accelerator["Accelerator"]
    set_seed["set_seed"]
    load_models["LoadModelsAndScheduler"]
    prepare_data["PrepareDatasetAndDataLoader"]
    train_epoch["EpochLoop"]
    train_batch["BatchLoop"]
    encode_latents["vae.encode"]
    noise_step["DDPMScheduler.add_noise"]
    model_pred["UNetOrTransformerForward"]
    compute_loss["ComputeLossAndWeighting"]
    backward_step["accelerator.backward"]
    optimizer_step["optimizer.step"]
    validate["log_validation"]
    save_checkpoint["SaveCheckpoint"]

    main --> parse_args
    parse_args --> setup
    setup --> accelerator
    setup --> set_seed
    setup --> load_models
    setup --> prepare_data
    accelerator --> train_loop
    set_seed --> train_loop
    load_models --> train_loop
    prepare_data --> train_loop
    train_loop --> train_epoch
    train_epoch --> train_batch
    train_batch --> encode_latents
    encode_latents --> noise_step
    noise_step --> model_pred
    model_pred --> compute_loss
    compute_loss --> backward_step
    backward_step --> optimizer_step
    optimizer_step --> validate
    validate --> save_checkpoint
    save_checkpoint --> train_batch
    train_loop --> save_publish
```
*Diagram 1: Execution Flow in Training Scripts*

Sources: [examples/text_to_image/train_text_to_image.py:1-200](), [examples/controlnet/train_controlnet.py:1-194]()

### Argument Parsing and Configuration

Each script implements a `parse_args()` function exposing standard arguments controlling model selection, dataset paths, training hyperparameters, mixed precision, and validation prompts.

Sources: [examples/text_to_image/train_text_to_image.py:200-250](), [examples/controlnet/train_controlnet.py:113-194]()

---

## Integration with 🤗 Accelerate

Training scripts instantiate `Accelerator` from the `accelerate` library to handle multi-GPU setup, mixed precision (`--mixed_precision`), and gradient accumulation transparently.

```mermaid
graph TB
    args["ArgsConfig"]
    accelerator_init["Accelerator"]
    prepare_call["accelerator.prepare"]
    model_prep["ModelWrap"]
    optimizer_prep["OptimizerWrap"]
    dataloader_prep["DataLoaderWrap"]
    scheduler_prep["SchedulerWrap"]

    args --> accelerator_init
    accelerator_init --> prepare_call
    prepare_call --> model_prep
    prepare_call --> optimizer_prep
    prepare_call --> dataloader_prep
    prepare_call --> scheduler_prep
```
*Diagram 2: Accelerate Preparation Pipeline*

Sources: [examples/text_to_image/train_text_to_image.py:33-36](), [examples/controlnet/train_controlnet.py:33-35]()

---

## Training Utilities and Helper Functions

Common helper functions and classes utilized across scripts include:
- **`EMAModel`**: Exponential moving average weight tracking [examples/text_to_image/train_text_to_image.py:48]()
- **`compute_snr`**: Signal-to-noise ratio loss weighting [examples/text_to_image/train_text_to_image.py:48]()
- **`save_model_card`**: Hub model card generation [examples/text_to_image/train_text_to_image.py:69-139]()
- **`log_validation`**: Periodic generation of validation samples during training [examples/text_to_image/train_text_to_image.py:141-197](), [examples/controlnet/train_controlnet.py:80-186]()

Sources: [examples/text_to_image/train_text_to_image.py:48-52](), [examples/controlnet/train_controlnet.py:80-186]()

---

## Model and Component Loading

Models are initialized via `.from_pretrained()` constructors for components such as `UNet2DConditionModel`, `AutoencoderKL`, `CLIPTextModel`, and `ControlNetModel`. Schedulers are instantiated from configuration or loaded directly via `DDPMScheduler.from_pretrained()`.

Sources: [examples/text_to_image/train_text_to_image.py:46](), [examples/controlnet/train_controlnet.py:45-52]()

---

## Validation, Logging, and Checkpointing

Validation is handled by script-specific `log_validation()` functions that construct an inference pipeline (e.g., `StableDiffusionPipeline`, `StableDiffusionControlNetPipeline`) using unwrapped model weights via `accelerator.unwrap_model()`, generating sample grids and logging them to TensorBoard or Weights & Biases (`wandb`).

Sources: [examples/text_to_image/train_text_to_image.py:141-197](), [examples/controlnet/train_controlnet.py:80-186]()

---

# Bridging Natural Language Concepts to Core Training Code

### Diagram 3: Natural Language Training Concepts to Code Entities

```mermaid
graph TB
    NAT_Data["Dataset Loading & Preprocessing"]
    NAT_Model["Loading Pretrained Models"]
    NAT_Loop["Epoch & Batch Processing"]
    NAT_Opt["Optimization & LR Scheduling"]
    NAT_Val["Validation & Logging"]

    Code_Dataset["load_dataset"]
    Code_Model["from_pretrained"]
    Code_Loop["train_dataloader"]
    Code_Opt["torch.optim.AdamW"]
    Code_Val["log_validation"]

    NAT_Data --> Code_Dataset
    NAT_Model --> Code_Model
    NAT_Loop --> Code_Loop
    NAT_Opt --> Code_Opt
    NAT_Val --> Code_Val
```
*Diagram 3: Concept to Code Mapping*

Sources: [examples/text_to_image/train_text_to_image.py:37](), [examples/text_to_image/train_text_to_image.py:46](), [examples/text_to_image/train_text_to_image.py:141]()

### Diagram 4: Accelerate Workflow to Codebase Entities

```mermaid
graph TB
    CLI["parse_args"]
    InitAcc["Accelerator"]
    Prep["accelerator.prepare"]
    Loop["train_dataloader loop"]
    Backward["accelerator.backward"]
    OptStep["optimizer.step"]
    Val["log_validation"]

    CLI --> InitAcc
    InitAcc --> Prep
    Prep --> Loop
    Loop --> Backward
    Backward --> OptStep
    OptStep --> Val
```
*Diagram 4: Accelerate Lifecycle in Code*

Sources: [examples/text_to_image/train_text_to_image.py:33-36](), [examples/text_to_image/train_text_to_image.py:141-197]()

---

### Sources

- [examples/text_to_image/train_text_to_image.py:1-250]()
- [examples/controlnet/train_controlnet.py:1-194]()

---

# Page: DreamBooth Training

# DreamBooth Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dreambooth/train_dreambooth.py](examples/dreambooth/train_dreambooth.py)
- [examples/dreambooth/train_dreambooth_sd3.py](examples/dreambooth/train_dreambooth_sd3.py)

</details>



DreamBooth training enables personalization of diffusion models by fine-tuning them on a small set of images (typically 3-5) of a specific subject. This allows the model to generate new images of that subject in different contexts while maintaining the subject's identity. For general LoRA training techniques, see [LoRA Training](#5.3). For textual inversion-based personalization, see [Textual Inversion](#5.4).

## Overview

DreamBooth works by fine-tuning the entire UNet (or specific layers via LoRA) using a unique identifier token in the prompt (e.g., "a photo of [V] dog"). The key innovation is **prior preservation loss**, which prevents the model from forgetting how to generate the broader class (e.g., "dog") by mixing class images into the training batch.

The library provides specialized training scripts for various architectures:
- [examples/dreambooth/train_dreambooth.py]() - Full fine-tuning for Stable Diffusion 1.5/2.1.
- [examples/dreambooth/train_dreambooth_lora.py]() - LoRA-based DreamBooth for SD 1.5/2.1 [examples/dreambooth/train_dreambooth_lora.py]() [cite: examples/dreambooth/train_dreambooth_lora.py:1-78]().
- [examples/dreambooth/train_dreambooth_lora_sdxl.py]() - Specialized script for SDXL [examples/dreambooth/train_dreambooth_lora_sdxl.py]() [cite: examples/dreambooth/train_dreambooth_lora_sdxl.py:1-61]().
- [examples/dreambooth/train_dreambooth_lora_sd3.py]() - Support for Stable Diffusion 3/3.5 [examples/dreambooth/train_dreambooth_lora_sd3.py]() [cite: examples/dreambooth/train_dreambooth_lora_sd3.py:90-97]().
- [examples/advanced_diffusion_training/train_dreambooth_lora_sdxl_advanced.py]() - Advanced SDXL training with features like Pivotal Tuning [examples/advanced_diffusion_training/train_dreambooth_lora_sdxl_advanced.py]() [cite: examples/advanced_diffusion_training/train_dreambooth_lora_sdxl_advanced.py:160-172]().

Sources: [examples/dreambooth/train_dreambooth.py:1-67](), [examples/dreambooth/train_dreambooth_lora.py:1-78](), [examples/dreambooth/train_dreambooth_lora_sd3.py:1-76]()

## DreamBooth Training Workflow

```mermaid
graph TB
    subgraph "Input Data"
        InstImg["Instance Images<br/>(3-5 images of subject)"]
        InstPrompt["Instance Prompt<br/>(e.g., 'a photo of sks dog')"]
        ClassImg["Class Images<br/>(generated or provided)"]
        ClassPrompt["Class Prompt<br/>(e.g., 'a photo of dog')"]
    end
    
    subgraph "Dataset Preparation"
        DBDataset["DreamBoothDataset"]
        GenClass["Generate Class Images<br/>if with_prior_preservation=True"]
        PromptDataset["PromptDataset"]
    end
    
    subgraph "Model Components"
        PretrainedModel["Pretrained Model<br/>(from_pretrained)"]
        TextEncoder["text_encoder<br/>(CLIPTextModel)"]
        UNet["unet<br/>(UNet2DConditionModel)"]
        VAE["vae<br/>(AutoencoderKL)"]
        Scheduler["noise_scheduler<br/>(DDPMScheduler)"]
    end
    
    subgraph "Training Loop"
        Collate["collate_fn<br/>(concat instance + class)"]
        EncodeText["encode_prompt"]
        EncodeImg["VAE encode to latents"]
        AddNoise["Add noise at timestep t"]
        Predict["UNet forward pass"]
        Loss["Compute MSE loss"]
        BackProp["Optimizer step"]
    end
    
    subgraph "Validation & Saving"
        LogVal["log_validation<br/>(generate images)"]
        SaveModel["save_pretrained"]
        ModelCard["save_model_card"]
    end
    
    InstImg --> DBDataset
    InstPrompt --> DBDataset
    ClassPrompt --> GenClass
    GenClass --> ClassImg
    ClassImg --> DBDataset
    ClassPrompt --> DBDataset
    
    DBDataset --> Collate
    
    PretrainedModel --> TextEncoder
    PretrainedModel --> UNet
    PretrainedModel --> VAE
    PretrainedModel --> Scheduler
    
    Collate --> EncodeText
    Collate --> EncodeImg
    TextEncoder --> EncodeText
    VAE --> EncodeImg
    
    EncodeImg --> AddNoise
    Scheduler --> AddNoise
    AddNoise --> Predict
    EncodeText --> Predict
    UNet --> Predict
    
    Predict --> Loss
    Loss --> BackProp
    BackProp --> UNet
    BackProp --> TextEncoder
    
    UNet --> LogVal
    TextEncoder --> LogVal
    VAE --> LogVal
    
    UNet --> SaveModel
    TextEncoder --> SaveModel
    SaveModel --> ModelCard
```

**Workflow: DreamBooth Training Pipeline**

Sources: [examples/dreambooth/train_dreambooth.py:807-1456]()

## Core Concepts

### Instance vs Class Images

| Concept | Description | Example |
|---------|-------------|---------|
| **Instance Images** | Photos of the specific subject to personalize | 3-5 images of your dog |
| **Instance Prompt** | Prompt with unique identifier for the subject | `"a photo of sks dog"` |
| **Class Images** | Images representing the general class | 100+ images of various dogs |
| **Class Prompt** | Generic prompt for the class | `"a photo of dog"` |
| **Unique Identifier** | Rare token to represent the subject | `sks`, `V`, `xyz123` |

The unique identifier should be a rare token (checked via `tokenizer.encode()`) to avoid colliding with existing concepts in the model's vocabulary.

Sources: [examples/dreambooth/train_dreambooth.py:260-302]()

### Prior Preservation Loss

Prior preservation prevents catastrophic forgetting by including class images in training. The total loss combines instance and class losses:

```
total_loss = instance_loss + prior_loss_weight * prior_loss
```

When `--with_prior_preservation` is enabled:
1. Class images are generated if fewer than `--num_class_images` exist in `--class_data_dir` [examples/dreambooth/train_dreambooth.py:860-906]().
2. Class images are generated using the base model with `--class_prompt` [examples/dreambooth/train_dreambooth.py:745-759]().
3. During training, each batch contains both instance and class images concatenated [examples/dreambooth/train_dreambooth.py:710-742]().
4. Loss is computed separately for instance and class predictions [examples/dreambooth/train_dreambooth.py:1387-1422]().
5. The `--prior_loss_weight` (default 1.0) balances the two objectives [examples/dreambooth/train_dreambooth.py:291]().

Sources: [examples/dreambooth/train_dreambooth.py:860-906](), [examples/dreambooth/train_dreambooth.py:1387-1422]()

## Training Scripts

### Full DreamBooth Training

```mermaid
graph LR
    subgraph "train_dreambooth.py"
        ParseArgs["parse_args"]
        LoadModel["Load pretrained models<br/>UNet, VAE, TextEncoder"]
        CreateDataset["DreamBoothDataset"]
        SetupAccel["Accelerator setup<br/>(mixed precision, distributed)"]
        TrainLoop["Training loop"]
        Validation["log_validation"]
        Save["save_model / push_to_hub"]
    end
    
    ParseArgs --> LoadModel
    LoadModel --> CreateDataset
    CreateDataset --> SetupAccel
    SetupAccel --> TrainLoop
    TrainLoop --> Validation
    Validation --> TrainLoop
    TrainLoop --> Save
```

**Script: train_dreambooth.py Structure**

The main script [examples/dreambooth/train_dreambooth.py]() trains by:
- Freezing VAE parameters: `vae.requires_grad_(False)` [examples/dreambooth/train_dreambooth.py:1009]().
- Optionally training text encoder with `--train_text_encoder` [examples/dreambooth/train_dreambooth.py:329-332]().
- Using `Accelerator` for distributed training and mixed precision [examples/dreambooth/train_dreambooth.py:818-823]().
- Implementing gradient checkpointing to save memory [examples/dreambooth/train_dreambooth.py:1043-1047]().

Sources: [examples/dreambooth/train_dreambooth.py:807-1456]()

### LoRA DreamBooth Training

The LoRA variant [examples/dreambooth/train_dreambooth_lora.py]() reduces memory and compute by training low-rank adapter matrices.

**Key Differences from Full Training:**

| Aspect | Full Training | LoRA Training |
|--------|---------------|---------------|
| **Parameters trained** | All UNet/TextEncoder weights | Low-rank adapter matrices |
| **Memory usage** | ~24GB VRAM | ~12GB VRAM |
| **Training speed** | Slower | Faster |
| **Output format** | Full model checkpoint | Adapter weights only |
| **Learning rate** | `5e-6` (default) | `5e-4` (default) |
| **Rank parameter** | N/A | `--rank` (default 4) |

The LoRA integration uses the PEFT library [examples/dreambooth/train_dreambooth_lora.py]() [cite: examples/dreambooth/train_dreambooth_lora.py:38-39](). It injects LoRA layers into target modules such as `to_k`, `to_q`, `to_v`.

Sources: [examples/dreambooth/train_dreambooth_lora.py:38-39]()

## DreamBoothDataset

```mermaid
graph TB
    subgraph "DreamBoothDataset Class"
        Init["__init__<br/>(paths, prompts, tokenizer)"]
        GetItem["__getitem__<br/>(returns dict)"]
        Len["__len__"]
    end
    
    subgraph "Instance Data"
        InstRoot["instance_data_root"]
        InstImages["instance_images_path<br/>(list of paths)"]
        InstPrompt["instance_prompt"]
    end
    
    subgraph "Class Data (optional)"
        ClassRoot["class_data_root"]
        ClassImages["class_images_path"]
        ClassPrompt["class_prompt"]
    end
    
    subgraph "Processing"
        ImgTransform["image_transforms<br/>(Resize, Crop, Normalize)"]
        Tokenize["tokenize_prompt"]
    end
    
    subgraph "Output"
        OutDict["Dictionary:<br/>instance_images<br/>instance_prompt_ids<br/>instance_attention_mask<br/>class_images (if prior preservation)<br/>class_prompt_ids (if prior preservation)"]
    end
    
    InstRoot --> Init
    InstPrompt --> Init
    ClassRoot --> Init
    ClassPrompt --> Init
    
    Init --> InstImages
    Init --> ClassImages
    
    GetItem --> ImgTransform
    GetItem --> Tokenize
    
    InstImages --> ImgTransform
    ClassImages --> ImgTransform
    InstPrompt --> Tokenize
    ClassPrompt --> Tokenize
    
    ImgTransform --> OutDict
    Tokenize --> OutDict
```

**Dataset: DreamBoothDataset Structure**

The `DreamBoothDataset` class [examples/dreambooth/train_dreambooth.py:611-707]() handles:

1. **Instance Image Loading**: Reads images from `instance_data_root`, applies EXIF transpose [examples/dreambooth/train_dreambooth.py:652-653]().
2. **Image Transforms**: Resize to `--resolution`, center/random crop, normalize to [-1, 1] [examples/dreambooth/train_dreambooth.py:633-640]().
3. **Prompt Tokenization**: Tokenizes prompts with optional custom `tokenizer_max_length` [examples/dreambooth/train_dreambooth.py:688-701]().
4. **Prior Preservation**: If enabled, includes class images by cycling through class data [examples/dreambooth/train_dreambooth.py:674-678]().
5. **Dataset Length**: Maximum of instance and class image counts when using prior preservation [examples/dreambooth/train_dreambooth.py:666-669]().

The `collate_fn` [examples/dreambooth/train_dreambooth.py:710-742]() concatenates instance and class examples into a single batch for efficient training.

Sources: [examples/dreambooth/train_dreambooth.py:611-742]()

## Class Image Generation

When prior preservation is enabled and insufficient class images exist:

```mermaid
sequenceDiagram
    participant Script
    participant DiffusionPipeline
    participant PromptDataset
    participant DataLoader
    participant Accelerator
    
    Script->>Script: Check class_data_dir image count
    alt cur_class_images < num_class_images
        Script->>DiffusionPipeline: from_pretrained(pretrained_model)
        Script->>PromptDataset: Create with class_prompt
        Script->>DataLoader: Wrap PromptDataset
        Script->>Accelerator: Prepare DataLoader
        
        loop For each batch
            Script->>DiffusionPipeline: Generate images
            DiffusionPipeline-->>Script: Generated images
            Script->>Script: Save to class_data_dir
        end
        
        Script->>Script: Delete pipeline, free memory
    end
```

**Sequence: Class Image Generation**

The generation process [examples/dreambooth/train_dreambooth.py:860-906]():
1. Instantiates a `DiffusionPipeline` with the base model [examples/dreambooth/train_dreambooth.py:873-879]().
2. Creates a `PromptDataset` with `class_prompt` repeated `num_new_images` times [examples/dreambooth/train_dreambooth.py:745-759]().
3. Generates images in batches using `sample_batch_size` [examples/dreambooth/train_dreambooth.py:887-891]().
4. Saves images with SHA1 hash in filename to prevent duplicates [examples/dreambooth/train_dreambooth.py:898-902]().
5. Cleans up pipeline to free GPU memory before training [examples/dreambooth/train_dreambooth.py:904-906]().

Sources: [examples/dreambooth/train_dreambooth.py:860-906](), [examples/dreambooth/train_dreambooth.py:745-759]()

## Training Loop

### Main Training Step

```mermaid
graph TB
    subgraph "Forward Pass"
        Batch["Batch<br/>(pixel_values, input_ids)"]
        EncText["Text Encoding"]
        EncLatent["VAE Encoding"]
        SampleT["Sample timestep t"]
        AddN["Add noise"]
        UNetFwd["UNet forward"]
    end
    
    subgraph "Loss Computation"
        Target["Get target<br/>(epsilon or v_prediction)"]
        InstLoss["Instance loss"]
        PriorLoss["Prior loss (if enabled)"]
        TotalLoss["total_loss = instance_loss<br/>+ prior_loss_weight * prior_loss"]
    end
    
    subgraph "Backward Pass"
        SNR["Apply SNR gamma weighting<br/>(if snr_gamma set)"]
        GradAccum["Gradient accumulation"]
        ClipGrad["Gradient clipping"]
        OptStep["Optimizer step"]
        EMA["Update EMA weights<br/>(if use_ema)"]
    end
    
    Batch --> EncText
    Batch --> EncLatent
    EncLatent --> AddN
    SampleT --> AddN
    AddN --> UNetFwd
    EncText --> UNetFwd
    
    UNetFwd --> Target
    Target --> InstLoss
    Target --> PriorLoss
    InstLoss --> TotalLoss
    PriorLoss --> TotalLoss
    
    TotalLoss --> SNR
    SNR --> GradAccum
    GradAccum --> ClipGrad
    ClipGrad --> OptStep
    OptStep --> EMA
```

**Diagram: Training Step Components**

The training loop [examples/dreambooth/train_dreambooth.py:1228-1422]() implements:

1. **Text Encoding**: `encode_prompt()` generates prompt embeddings [examples/dreambooth/train_dreambooth.py:789-804]().
2. **VAE Encoding**: Converts pixel values to latent space, scaled by `vae.config.scaling_factor` [examples/dreambooth/train_dreambooth.py:1309-1311]().
3. **Noise Addition**: Samples timestep `t` and adds noise via `noise_scheduler.add_noise()` [examples/dreambooth/train_dreambooth.py:1326-1330]().
4. **Prediction**: UNet predicts noise residual or velocity based on `prediction_type` [examples/dreambooth/train_dreambooth.py:1345-1350]().
5. **Loss Calculation**:
   - With prior preservation: Split predictions and compute separate losses [examples/dreambooth/train_dreambooth.py:1387-1422]().
   - SNR gamma weighting: Rebalances loss across timesteps [examples/dreambooth/train_dreambooth.py:1356-1363]().
   - Offset noise: Improves dark/light image generation [examples/dreambooth/train_dreambooth.py:1335-1343]().

Sources: [examples/dreambooth/train_dreambooth.py:1228-1422]()

### Prior Preservation Loss Implementation

```python
# Split batch into instance and class parts
model_pred, model_pred_prior = torch.chunk(model_pred, 2, dim=0)
target, target_prior = torch.chunk(target, 2, dim=0)

# Compute instance loss
loss = F.mse_loss(model_pred.float(), target.float(), reduction="mean")

# Compute prior loss
prior_loss = F.mse_loss(model_pred_prior.float(), target_prior.float(), reduction="mean")

# Combine with weight
loss = loss + args.prior_loss_weight * prior_loss
```

Sources: [examples/dreambooth/train_dreambooth.py:1387-1422]()

## Command Line Arguments

### Essential Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--pretrained_model_name_or_path` | str | required | Base model from Hub or local path |
| `--instance_data_dir` | str | required | Folder with subject images |
| `--instance_prompt` | str | required | Prompt with unique identifier |
| `--output_dir` | str | `"dreambooth-model"` | Output directory for checkpoints |
| `--resolution` | int | 512 | Training image resolution |
| `--train_batch_size` | int | 4 | Batch size per device |
| `--learning_rate` | float | 5e-6 | Learning rate for optimizer |
| `--max_train_steps` | int | None | Total training steps (overrides epochs) |
| `--num_train_epochs` | int | 1 | Number of training epochs |

Sources: [examples/dreambooth/train_dreambooth.py:232-345]()

### Prior Preservation Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--with_prior_preservation` | flag | False | Enable prior preservation loss |
| `--class_data_dir` | str | None | Folder for class images |
| `--class_prompt` | str | None | Generic class prompt |
| `--num_class_images` | int | 100 | Minimum class images to generate |
| `--prior_loss_weight` | float | 1.0 | Weight for prior preservation loss |
| `--sample_batch_size` | int | 4 | Batch size for class image generation |

Sources: [examples/dreambooth/train_dreambooth.py:287-302]()

## Validation and Monitoring

### Validation During Training

The `log_validation()` function [examples/dreambooth/train_dreambooth.py:116-205]() generates sample images during training.

```mermaid
graph LR
    subgraph "Validation Process"
        CreatePipe["Create DiffusionPipeline<br/>with trained weights"]
        SetScheduler["Set validation_scheduler<br/>(DPMSolver/DDPM)"]
        Generate["Generate num_validation_images"]
        Log["Log to TensorBoard/WandB"]
        Cleanup["Delete pipeline, free cache"]
    end
    
    CreatePipe --> SetScheduler
    SetScheduler --> Generate
    Generate --> Log
    Log --> Cleanup
```

**Validation Flow**

Configuration:
- `--validation_prompt`: Prompt for generating validation images [examples/dreambooth/train_dreambooth.py:470]().
- `--num_validation_images`: Number of images to generate (default 4) [examples/dreambooth/train_dreambooth.py:474]().
- `--validation_steps`: Run validation every N steps (default 100) [examples/dreambooth/train_dreambooth.py:479]().
- `--validation_scheduler`: Scheduler for inference (default `"DPMSolverMultistepScheduler"`) [examples/dreambooth/train_dreambooth.py:484]().

The validation temporarily creates a pipeline with current training weights, generates images, logs them to experiment trackers, and cleans up to free memory.

Sources: [examples/dreambooth/train_dreambooth.py:116-205](), [examples/dreambooth/train_dreambooth.py:470-490]()

## Model Saving and Checkpointing

### Checkpoint Saving

```mermaid
graph TB
    subgraph "Checkpoint Strategy"
        CheckSteps["Every checkpointing_steps"]
        SaveState["accelerator.save_state"]
        SaveHooks["Custom save hooks"]
    end
    
    subgraph "Saved Components"
        UNetWeights["UNet state_dict"]
        TextEncWeights["TextEncoder state_dict<br/>(if train_text_encoder)"]
        OptimizerState["Optimizer state"]
        SchedulerState["LR scheduler state"]
        RNG["Random states"]
    end
    
    subgraph "Checkpoint Management"
        TotalLimit["checkpoints_total_limit<br/>(delete old checkpoints)"]
        Resume["resume_from_checkpoint<br/>(restart training)"]
    end
    
    CheckSteps --> SaveState
    SaveState --> SaveHooks
    SaveHooks --> UNetWeights
    SaveHooks --> TextEncWeights
    SaveHooks --> OptimizerState
    SaveHooks --> SchedulerState
    SaveHooks --> RNG
    
    SaveHooks --> TotalLimit
    TotalLimit --> Resume
```

**Checkpoint Management**

The script uses custom save/load hooks [examples/dreambooth/train_dreambooth.py:954-988]():

```python
def save_model_hook(models, weights, output_dir):
    for model in models:
        sub_dir = "unet" if isinstance(model, type(unwrap_model(unet))) else "text_encoder"
        model.save_pretrained(os.path.join(output_dir, sub_dir))
        weights.pop()
```

Sources: [examples/dreambooth/train_dreambooth.py:954-988]()

### Final Model Saving

After training completes, the script:

1. **Unwraps models** from Accelerator wrappers [examples/dreambooth/train_dreambooth.py:1456]().
2. **Saves components separately**:
   - UNet: `unet.save_pretrained(os.path.join(output_dir, "unet"))` [examples/dreambooth/train_dreambooth.py:1456]().
   - Text Encoder: `text_encoder.save_pretrained(os.path.join(output_dir, "text_encoder"))` [examples/dreambooth/train_dreambooth.py:1456]().
3. **Creates pipeline**: Uses `DiffusionPipeline.from_pretrained()` to verify and save a complete pipeline [examples/dreambooth/train_dreambooth.py:1456]().
4. **Generates model card**: `save_model_card()` records training info and sample images [examples/dreambooth/train_dreambooth.py:72-113]().
5. **Pushes to Hub**: If `--push_to_hub` is enabled [examples/dreambooth/train_dreambooth.py:1456]().

Sources: [examples/dreambooth/train_dreambooth.py:1456]()

## Usage Examples

### Basic DreamBooth Training

```bash
accelerate launch examples/dreambooth/train_dreambooth.py \
  --pretrained_model_name_or_path="runwayml/stable-diffusion-v1-5" \
  --instance_data_dir="./my_dog" \
  --instance_prompt="a photo of sks dog" \
  --output_dir="./dreambooth-sks-dog" \
  --resolution=512 \
  --train_batch_size=1 \
  --gradient_accumulation_steps=1 \
  --learning_rate=5e-6 \
  --max_train_steps=400
```

### Advanced Models (SDXL & SD3)

For SDXL models, use [examples/dreambooth/train_dreambooth_lora_sdxl.py](). It supports advanced features like dual text encoders and high resolution [examples/dreambooth/train_dreambooth_lora_sdxl.py:1-61]().

For SD3, use [examples/dreambooth/train_dreambooth_lora_sd3.py](). It manages multiple text encoders (CLIP-L, CLIP-G, T5) [examples/dreambooth/train_dreambooth_lora_sd3.py:173-183]() and uses `compute_loss_weighting_for_sd3` [examples/dreambooth/train_dreambooth_lora_sd3.py:60]().

Sources: [examples/dreambooth/train_dreambooth_lora_sdxl.py:1-61](), [examples/dreambooth/train_dreambooth_lora_sd3.py:173-183]()

## Memory Optimization Techniques

| Technique | Flag | Memory Savings | Speed Impact |
|-----------|------|----------------|--------------|
| **Gradient Checkpointing** | `--gradient_checkpointing` | ~30-40% | -20% slower |
| **Mixed Precision (fp16)** | `--mixed_precision="fp16"` | ~50% | Faster |
| **xformers Attention** | `--enable_xformers_memory_efficient_attention` | ~20% | Faster |
| **Gradient Accumulation** | `--gradient_accumulation_steps=4` | Allows larger effective batch | Neutral |
| **8-bit Adam** | `--use_8bit_adam` | ~20% optimizer memory | Slightly slower |
| **Pre-compute Embeddings** | `--pre_compute_text_embeddings` | Removes text encoder from memory | Faster |

Sources: [examples/dreambooth/train_dreambooth.py:384-387](), [examples/dreambooth/train_dreambooth.py:514-515](), [examples/dreambooth/train_dreambooth.py:1043-1047]()

---

# Page: LoRA Training

# LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/consistency_distillation/train_lcm_distill_lora_sdxl.py](examples/consistency_distillation/train_lcm_distill_lora_sdxl.py)
- [examples/dreambooth/train_dreambooth_lora_bria_fibo2.py](examples/dreambooth/train_dreambooth_lora_bria_fibo2.py)
- [examples/dreambooth/train_dreambooth_lora_bria_fibo2_img2img.py](examples/dreambooth/train_dreambooth_lora_bria_fibo2_img2img.py)
- [examples/dreambooth/train_dreambooth_lora_flux3_klein.py](examples/dreambooth/train_dreambooth_lora_flux3_klein.py)
- [examples/dreambooth/train_dreambooth_lora_flux3_klein_img2img.py](examples/dreambooth/train_dreambooth_lora_flux3_klein_img2img.py)
- [examples/dreambooth/train_dreambooth_lora_sdxl.py](examples/dreambooth/train_dreambooth_lora_sdxl.py)
- [examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image_lora.py](examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image_lora.py)
- [examples/text_to_image/train_text_to_image_lora.py](examples/text_to_image/train_text_to_image_lora.py)

</details>



This page covers Low-Rank Adaptation (LoRA) training across various diffusion model architectures within the `diffusers` codebase, including Stable Diffusion, Stable Diffusion XL (SDXL), SD3, Flux, Flux3, and Bria Fibo2. LoRA enables parameter-efficient fine-tuning by injecting low-rank trainable weight matrices (`lora_A` and `lora_B`) into frozen backbone models, reducing memory overhead and storage requirements.

For inference and weight loading mechanisms, see [LoRA System (#6.1)]. For general infrastructure, see [Training Infrastructure (#5.5)].

## LoRA Training Scripts Across Architectures

The `diffusers` library maintains specialized training scripts under `examples/` for each diffusion family. These scripts utilize the `peft` library to configure and inject LoRA parameters into target modules such as attention projections and transformer blocks.

| Architecture / Model | Script Path | Key Modules / Classes |
|----------------------|-------------|-----------------------|
| Stable Diffusion (T2I) | `examples/text_to_image/train_text_to_image_lora.py` [examples/text_to_image/train_text_to_image_lora.py:1-60]() | `UNet2DConditionModel`, `LoraConfig` |
| Stable Diffusion XL | `examples/dreambooth/train_dreambooth_lora_sdxl.py` [examples/dreambooth/train_dreambooth_lora_sdxl.py:1-76]() | `StableDiffusionXLPipeline`, `UNet2DConditionModel` |
| Flux.3 / Klein | `examples/dreambooth/train_dreambooth_lora_flux3_klein.py` [examples/dreambooth/train_dreambooth_lora_flux3_klein.py:1-101]() | `Flux3Transformer2DModel`, `Flux3LoraLoaderMixin` |
| Bria Fibo2 | `examples/dreambooth/train_dreambooth_lora_bria_fibo2.py` [examples/dreambooth/train_dreambooth_lora_bria_fibo2.py:1-100]() | `BriaFibo2Pipeline`, `BriaFibo2Transformer2DModel` |

Sources: 
[examples/text_to_image/train_text_to_image_lora.py:38-54](), 
[examples/dreambooth/train_dreambooth_lora_sdxl.py:41-76](), 
[examples/dreambooth/train_dreambooth_lora_flux3_klein.py:57-76](), 
[examples/dreambooth/train_dreambooth_lora_bria_fibo2.py:57-76]()

## Natural Language Space to Code Entity Mapping: Model Scripts

The following diagram bridges model family concepts in natural language to their concrete training scripts and core model classes in the codebase.

```mermaid
flowchart TD
    NL_SD[""Stable Diffusion / SDXL""] --> ScriptSD[""examples/text_to_image/train_text_to_image_lora.py""]
    NL_SDXL_DB[""SDXL DreamBooth""] --> ScriptSDXL[""examples/dreambooth/train_dreambooth_lora_sdxl.py""]
    NL_FLUX3[""Flux.3 Transformer""] --> ScriptFlux[""examples/dreambooth/train_dreambooth_lora_flux3_klein.py""]
    NL_BRIA[""Bria Fibo2""] --> ScriptBria[""examples/dreambooth/train_dreambooth_lora_bria_fibo2.py""]

    ScriptSD --> ClassUNet[""diffusers.UNet2DConditionModel""]
    ScriptSDXL --> ClassUNetSDXL[""diffusers.UNet2DConditionModel""]
    ScriptFlux --> ClassFlux[""diffusers.Flux3Transformer2DModel""]
    ScriptBria --> ClassBria[""diffusers.BriaFibo2Transformer2DModel""]
```

Sources: 
[examples/text_to_image/train_text_to_image_lora.py:46-46](), 
[examples/dreambooth/train_dreambooth_lora_sdxl.py:53-60](), 
[examples/dreambooth/train_dreambooth_lora_flux3_klein.py:69-76](), 
[examples/dreambooth/train_dreambooth_lora_bria_fibo2.py:69-76]()

## Training Architecture and PEFT Integration

LoRA training relies on `peft.LoraConfig` to configure rank, scaling alpha, and target modules. The base model components are frozen (`requires_grad = False`), while the injected adapter weights maintain `requires_grad = True`.

```mermaid
flowchart TB
    SubModel[""Base Model<br/>(UNet / Transformer)""] --> Config[""peft.LoraConfig<br/>(r, lora_alpha, target_modules)""]
    Config --> Inject[""peft.get_peft_model_state_dict()""]
    Inject --> Layers[""Trainable Adapters:<br/>lora_A & lora_B""]
    Layers --> Optimizer[""torch.optim.AdamW<br/>(Only LoRA Parameters)""]
```

Sources: 
[examples/text_to_image/train_text_to_image_lora.py:39-40](), 
[examples/dreambooth/train_dreambooth_lora_sdxl.py:41-42](), 
[examples/dreambooth/train_dreambooth_lora_bria_fibo2.py:55-58]()

## Natural Language Space to Code Entity Mapping: Training Components

This diagram maps runtime optimization components to their corresponding classes and utility functions in the codebase.

```mermaid
flowchart TB
    NL_OPT[""Optimizer Setup""] --> CodeOpt[""torch.optim.AdamW""]
    NL_SCHED[""Learning Rate Scheduler""] --> CodeSched[""diffusers.optimization.get_scheduler()""]
    NL_CAST[""Precision Casting""] --> CodeCast[""diffusers.training_utils.cast_training_params()""]
    NL_STATE[""State Dict Conversion""] --> CodeState[""peft.utils.get_peft_model_state_dict()""]

    CodeOpt --> Accelerator[""accelerate.Accelerator""]
    CodeSched --> Accelerator
    CodeCast --> Accelerator
    CodeState --> SaveCheckpoint[""huggingface_hub.upload_folder()""]
```

Sources: 
[examples/text_to_image/train_text_to_image_lora.py:33-40](), 
[examples/dreambooth/train_dreambooth_lora_sdxl.py:35-42](), 
[examples/dreambooth/train_dreambooth_lora_bria_fibo2.py:51-58]()

## Training Data Flow and Forward Pass

The training iteration pipeline handles variable prompt encoding, latent preparation, noise addition, and loss computation across different architectures. For instance, advanced models like Bria Fibo2 use specialized patchification and VAE batch-norm normalization helpers (`patchify_latents`, `normalize_latents`) before computing the flow-matching loss.

```mermaid
sequenceDiagram
    participant Dataset as Dataset / DataLoader
    participant Pipeline as Pipeline Encoders / VAE
    participant Model as UNet / Transformer (with LoRA)
    participant Loss as Loss & Backward

    Dataset->>Pipeline: Provide images & captions/instructions
    Pipeline->>Pipeline: Encode latents (`vae.encode()`) & text prompts
    Pipeline->>Model: Forward pass with noisy latents & timesteps
    Model->>Loss: Compute MSE / Flow-matching loss
    Loss->>Model: Backward pass (`accelerator.backward()`)
    Model->>Model: Optimizer step on LoRA weights only
```

Sources: 
[examples/dreambooth/train_dreambooth_lora_bria_fibo2.py:115-137](), 
[examples/dreambooth/train_dreambooth_lora_flux3_klein.py:127-145]()

---

# Page: Textual Inversion

# Textual Inversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom_diffusion/train_custom_diffusion.py](examples/custom_diffusion/train_custom_diffusion.py)

</details>



Textual Inversion is a parameter-efficient training technique designed to teach diffusion models new concepts by learning custom token embeddings within the text encoder's vocabulary. Instead of fine-tuning entire model weights, as with DreamBooth [5.2]() or LoRA [5.3]() training, Textual Inversion updates only a small set of embedding vectors corresponding to new placeholder tokens while keeping all other model parameters frozen. This makes training exceptionally fast and memory-efficient.

With as few as 3-5 example images per new concept, this method allows users to personalize text-to-image models to recognize new objects, styles, or individuals. The learned embeddings are compact and portable, enabling reuse across compatible models.

---

## Purpose and Scope

This page details the implementation of textual inversion training within the diffusers codebase. It covers:

- How custom token embeddings are introduced and trained.
- The training data flow and dataset handling.
- Key classes and functions enabling optimization of embeddings.
- Integration of placeholder and initializer tokens.
- Strategies for memory efficiency.
- Saving/loading learned embeddings and resulting models.
- Flax/JAX support status.

For shared training utilities and infrastructure, refer to [5.5](). For alternative fine-tuning methods, see DreamBooth [5.2]() and LoRA [5.3]().

Sources: [examples/textual_inversion/textual_inversion.py:1-50]()

---

## Core Concepts

### Placeholder and Initializer Tokens

Textual Inversion operates by expanding the tokenizer’s vocabulary with a new **placeholder token** representing the novel concept the user wants to teach the model. This token acts as a unique identifier for the learned concept in prompts.

The embedding for this placeholder token is initialized from an existing **initializer token** in the vocabulary. This initializer token is typically semantically related to the concept, providing a meaningful starting point for optimization.

#### Natural Language to Code Entity Space - Token Initialization

```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept["New Concept: 'my_toy'"]
        BaseConcept["Base Concept: 'toy'"]
    end

    subgraph "Code Entity Space (examples/textual_inversion/textual_inversion.py)"
        PlaceholderToken["args.placeholder_token"]
        InitializerToken["args.initializer_token"]
        Tokenizer["CLIPTokenizer"]
        TextEncoder["CLIPTextModel"]

        PlaceholderToken -->|"Added to vocabulary"| Tokenizer
        InitializerToken -->|"Mapped to token ID"| Tokenizer
        Tokenizer -->|"Converts tokens to input_ids"| TextEncoder
    end

    Concept -.-> PlaceholderToken
    BaseConcept -.-> InitializerToken
```
Sources: [examples/textual_inversion/textual_inversion.py:239-247](), [examples/textual_inversion/textual_inversion.py:664-688]()

### Multiple Embedding Vectors per Token

To enhance expressive capacity, the script supports learning multiple embedding vectors per placeholder token using the `--num_vectors` argument. When `num_vectors > 1`, multiple token vectors are introduced for a single concept as `{placeholder_token}`, `{placeholder_token}_1`, `{placeholder_token}_2`, etc. All specified vectors are initialized identically from the initializer token's embeddings.

This mechanism allows the embedding to capture more nuanced semantic information for the concept.

Sources: [examples/textual_inversion/textual_inversion.py:204-208](), [examples/textual_inversion/textual_inversion.py:667-674]()

---

## Training Architecture

### What Components Are Trained vs. Frozen

In textual inversion training, **only the placeholder token embeddings** in the text encoder’s input embedding layer are updated via backpropagation. All other model parameters—including the U-Net, VAE, standard token embeddings, and the rest of the text encoder—are frozen with gradients disabled.

This training design reduces memory usage and computational cost drastically, as only a small embedding subset is optimized.

#### Data Flow and Component Mutability

```mermaid
graph TB
    subgraph Frozen_Components
        VAE["AutoencoderKL vae"]
        UNet["UNet2DConditionModel unet"]
        TextEncoderLayers["CLIPTextModel text_encoder"]
        StdEmbeddings["Standard token embeddings"]
    end

    subgraph Trainable_Component
        PlaceholderEmbedding["Placeholder token embedding vectors"]
    end
    
    Images["Training Images"] --> VAE
    VAE --> Latents["Latents"]
    
    Prompts["Prompts with placeholder tokens"] --> TextEncoderLayers
    PlaceholderEmbedding --> TextEncoderLayers
    StdEmbeddings --> TextEncoderLayers
    
    TextEncoderLayers --> Conditioning["Latent conditioning"]
    Latents --> UNet
    Conditioning --> UNet
    
    UNet --> Loss["MSE loss on noise prediction"]
    Loss -.->|"Backprop gradients to placeholder"| PlaceholderEmbedding
```
Sources: [examples/textual_inversion/textual_inversion.py:689-731](), [examples/textual_inversion/textual_inversion.py:844-891]()

### Template-Based Prompt Generation

Training uses template prompts containing the placeholder token to ensure the embedding captures the concept in diverse linguistic contexts. Templates vary based on whether learning an object or style.

At each training iteration, a template is randomly sampled and the placeholder token is inserted, e.g., `"a photo of a {}"`. This diversity helps the model ground the embedding robustly.

Sources: [examples/textual_inversion/textual_inversion.py:454-504](), [examples/textual_inversion/textual_inversion.py:557-558]()

---

## Dataset and Data Loading

### `TextualInversionDataset` Class

This class implements the dataset interface for textual inversion training, with features:

| Feature | Description | Role in Training |
|---------|-------------|------------------|
| Repetition via `repeats` | Repeats small datasets multiple times to match desired training steps | Compensates for typically small training sets (3-5 images) |
| Image Loading & Resizing | Uses PIL with dynamic interpolation settings to resize images to training resolution | Standardizes input image size |
| Augmentations | Random horizontal flips enabled optionally (e.g., for style learning) | Augments data diversity |
| Prompt Encoding | Tokenizes randomly selected training templates with placeholder token | Generates input IDs for the text encoder |

The dataset returns image tensors and tokenized input IDs suitable for the model.

Sources: [examples/textual_inversion/textual_inversion.py:507-590]()

---

## Training Process

### Controlled Embedding Updates

Critical to textual inversion is restricting gradient updates *only* to the placeholder token embeddings. The script:

1. Stores a copy of the original embeddings before the optimizer step.
2. Performs the optimizer step that updates embeddings globally.
3. Restores the original embeddings for all tokens **except** the placeholder token IDs, ensuring only those embeddings change.

This guards against accidental changes to other embeddings due to optimizer operations.

#### Training Loop Overview

```mermaid
sequenceDiagram
    participant Data as TextualInversionDataset
    participant TextEnc as CLIPTextModel
    participant UNet as UNet2DConditionModel
    participant Opt as Adam
    
    Data->>TextEnc: input_ids with placeholder tokens
    TextEnc->>UNet: encoder_hidden_states
    UNet->>UNet: noise prediction and loss computation
    UNet->>Opt: backward()
    Opt->>TextEnc: step() updates embeddings
    Note over TextEnc: Restore original embeddings except placeholder IDs
```
Sources: [examples/textual_inversion/textual_inversion.py:897-915](), [examples/textual_inversion/textual_inversion.py:987-996]()

### Memory Optimization Techniques

To enable training large models on limited hardware, several memory-saving strategies are employed:

- **Gradient Checkpointing**: Both U-Net and text encoder use gradient checkpointing (`unet.enable_gradient_checkpointing()`, `text_encoder.gradient_checkpointing_enable()`).
- **Mixed Precision**: Supports `fp16` or `bf16` mixed precision via `accelerate` for faster training with reduced memory footprint.
- **XFormers**: Optionally enables efficient attention (`unet.enable_xformers_memory_efficient_attention()`) to lower VRAM usage.

Sources: [examples/textual_inversion/textual_inversion.py:603-608](), [examples/textual_inversion/textual_inversion.py:749](), [examples/textual_inversion/textual_inversion.py:756-758]()

---

## Saving and Loading Embeddings

Textual inversion outputs are saved as minimal embedding files or full pipelines:

| Saving Method | Implementation Details | Usage/Benefits |
|---------------|------------------------|----------------|
| **Safetensors binary** | `safetensors.torch.save_file` with embedding tensors keyed by placeholder token | Secure, fast loading, recommended for lightweight embedding files |
| **PyTorch .bin** | `torch.save` for legacy compatibility | Older standard serialization |
| **Full Pipeline Save** | `pipeline.save_pretrained()` stores all components including modified text encoder | Enables easy reuse of the entire model with learned concepts integrated |

The helper function `save_progress` handles embedding extraction and serialization.

Sources: [examples/textual_inversion/textual_inversion.py:175-188](), [examples/textual_inversion/textual_inversion.py:1024]()

---

## Flax/JAX Implementation

Note that JAX/Flax support for textual inversion was removed in diffusers version 0.40.0. The older `textual_inversion_flax.py` script used Flax models (`FlaxCLIPTextModel`, `FlaxAutoencoderKL`, `FlaxUNet2DConditionModel`) and leveraged `jax.pmap` and `flax.jax_utils.replicate` to distribute training across accelerators.

Users wanting to experiment with JAX must use diffusers versions <= 0.39.x.

Sources: [examples/textual_inversion/textual_inversion_flax.py:1-681](), [examples/textual_inversion/README.md:123-156]()

---

## Summary Diagram: From NLP Concept to Code Entities in Textual Inversion Training

```mermaid
graph TD
    subgraph "Natural Language Space"
        NewConcept["New Concept 'my_toy'"]
        InitConcept["Initializer Concept 'toy'"]
    end

    subgraph "Code Entities Space"
        ArgsPlaceholder["args.placeholder_token"]
        ArgsInitializer["args.initializer_token"]
        TokenizerCLIP["CLIPTokenizer add_tokens"]
        TextEncoderCLIP["CLIPTextModel text_encoder"]
        DatasetTI["TextualInversionDataset"]
        ModelUNet["UNet2DConditionModel unet"]
        ModelVAE["AutoencoderKL vae"]
        Optimizer["torch.optim.Adam"]
        TrainingLoop["Training loop embedding constraint"]
        SaveFn["save_progress()"]
    end

    NewConcept --> ArgsPlaceholder
    InitConcept --> ArgsInitializer
    ArgsPlaceholder --> TokenizerCLIP
    ArgsInitializer --> TokenizerCLIP
    TokenizerCLIP --> TextEncoderCLIP
    DatasetTI --> TextEncoderCLIP
    TextEncoderCLIP --> ModelUNet
    ModelVAE --> ModelUNet
    ModelUNet --> Optimizer
    Optimizer --> TrainingLoop
    TrainingLoop --> SaveFn
```
Sources: [examples/textual_inversion/textual_inversion.py:180-1024]()

---

## Summary Diagram: Textual Inversion Training Data Flow and Control Logic

```mermaid
graph LR
    subgraph "Input Data"
        Images["Training Images with Captions"]
        Templates["Prompt Templates with placeholder token"]
    end

    subgraph "Tokenizer and Dataset"
        Tokenizer["CLIPTokenizer"]
        Dataset["TextualInversionDataset"]
    end

    subgraph "Models"
        VAE["AutoencoderKL vae"]
        TE["CLIPTextModel text_encoder"]
        UNet["UNet2DConditionModel unet"]
        LearnedEmbeds["Learned Placeholder Token Embedding"]
    end

    subgraph "Training Logic"
        Optimizer["Adam Optimizer"]
        EmbeddingConstraint["Restore Non-placeholder Embeddings Post-Update"]
    end

    Images --> VAE
    VAE --> Latents["Latents"]
    Templates --> Tokenizer
    Tokenizer --> Dataset
    Dataset --> TE
    LearnedEmbeds --> TE
    TE --> UNet
    Latents --> UNet
    UNet --> Loss["Noise Prediction Loss"]
    Loss -.-> Optimizer
    Optimizer --> EmbeddingConstraint
    EmbeddingConstraint --> LearnedEmbeds
```
Sources: [examples/textual_inversion/textual_inversion.py:507-996]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/training/cogvideox.md](docs/source/en/training/cogvideox.md)
- [docs/source/en/training/create_dataset.md](docs/source/en/training/create_dataset.md)
- [examples/consistency_distillation/train_lcm_distill_sdxl_wds.py](examples/consistency_distillation/train_lcm_distill_sdxl_wds.py)
- [examples/research_projects/instructpix2pix_lora/train_instruct_pix2pix_lora.py](examples/research_projects/instructpix2pix_lora/train_instruct_pix2pix_lora.py)
- [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py](examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py)
- [examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py](examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py)

</details>



## Purpose and Scope

This page documents the core infrastructure components supporting training and fine-tuning workflows across the `diffusers` library. This includes hardware abstraction via the Accelerate framework, robust data loading pipelines (such as Hugging Face `Datasets` and `WebDataset`), monitoring and validation loops, Exponential Moving Average (EMA) parameter tracking, consistency distillation (LCM) support, and distributed training configurations. For specific fine-tuning strategies like DreamBooth, LoRA, and Textual Inversion, see pages 5.2, 5.3, and 5.4.

Sources: `[src/diffusers/training_utils.py:1-50]()`, `[examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:1-70]()`

---

## Accelerate Framework Integration

Training scripts across the library rely on the `accelerate` library to handle hardware placement, distributed scaling, mixed precision, and gradient accumulation.

### Core Classes and Setup

- `ProjectConfiguration`: Manages project directory structures and logging folders [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:34]().
- `Accelerator`: Serves as the central control runtime managing gradient accumulation steps, mixed precision (`fp16` or `bf16`), and distributed backend initialization [examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py:32-35]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["CommandLineArguments"]
    end
    subgraph "CodeEntitySpace"
        B["ProjectConfiguration"]
        C["Accelerator"]
        D["AcceleratorState"]
    end
    A -->|"parse_args()"| B
    B -->|"project_dir"| C
    C -->|"initialize"| D
```
*Diagram 1: Accelerate Configuration Flow from Arguments to Runtime State.*

Sources: `[examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:31-34]()`, `[examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py:32-35]()`

---

## Distributed Training and Hardware Optimization

To scale training for large diffusion models, the infrastructure incorporates several distributed primitives and hardware optimizations:

- **Fully Sharded Data Parallel (FSDP):** Shards optimizer states, gradients, and model parameters across devices [src/diffusers/training_utils.py:17-25]().
- **DeepSpeed ZeRO-3:** Optimizes memory usage for large transformer architectures [src/diffusers/training_utils.py:45-46]().
- **Optimized Precision Backends:** Supports bitsandbytes 8-bit optimizers and ONNX Runtime (`ORTModule`) training loops [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:37-38]().

Sources: `[examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:37-38]`, `[examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:32-42]()`

---

## Data Loading System

Data ingestion handles a wide variety of dataset structures, from local folders to large-scale sharded datasets.

### Core Dataset Architectures

- `load_dataset()`: Standard entry point for Hugging Face Hub datasets [docs/source/en/training/create_dataset.md:41-44]().
- `ImageFolder`: Automatically builds image datasets from local directories [docs/source/en/training/create_dataset.md:15]().
- `SDXLText2ImageDataset`: Custom WebDataset iterator class handling tar-file streaming, sample grouping, and filtering for large-scale training [examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:130-188]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        DS["load_dataset"]
        SDXL["SDXLText2ImageDataset"]
        TF["torchvision.transforms"]
        DL["torch.utils.data.DataLoader"]
    end
    DS -->|"ImageFolder"| SDXL
    SDXL -->|"resize_and_crop"| TF
    TF -->|"collate_fn"| DL
```
*Diagram 2: Data Ingestion Pipeline Architecture.*

Sources: `[docs/source/en/training/create_dataset.md:15-44]()`, `[examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:150-188]()`, `[docs/source/en/training/cogvideox.md:26-80]()`

---

## Logging and Monitoring

Training scripts integrate monitoring hooks for TensorBoard and Weights & Biases via `accelerator.trackers`.

### Validation Workflow

- `log_validation()`: Instantiates a pipeline using unwrapped model components (`accelerator.unwrap_model()`), runs inference on validation prompts, and logs the resulting images to active trackers [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:67-113]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        LV["log_validation"]
        GP["StableDiffusionPipeline"]
        AC["accelerator.trackers"]
        TB["TensorBoard / WandB"]
    end
    LV -->|"unwrap_model"| GP
    GP -->|"generate_images"| AC
    AC --> TB
```
*Diagram 3: Validation and Logging Flow.*

Sources: `[examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:67-113]`, `[examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py:140-191]`, `[examples/research_projects/instructpix2pix_lora/train_instruct_pix2pix_lora.py:120-161]()`

---

## Training Utilities and EMA

The `diffusers.training_utils` module supplies foundational math and parameter-tracking utilities.

- `EMAModel`: Maintains a shadow exponential moving average of model weights to stabilize evaluation metrics [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:47-48]().
- `compute_snr()`: Calculates signal-to-noise ratios for min-SNR loss weighting strategies [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:48]().
- `set_seed()`: Enforces determinism across libraries [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:34]().
- `resolve_interpolation_mode()`: Maps string names to torchvision interpolation modes [examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:66]().

Sources: `[examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:47-48]`, `[examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:66-66]()`

---

## Consistency Distillation (LCM) and Research Projects

Specialized training flows such as Latent Consistency Models utilize custom schedulers (`LCMScheduler`) combined with specialized student-teacher objectives [examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:61](). Webdataset filters (`WebdatasetFilter`) drop malformed or low-resolution samples during iteration [examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:130-148]().

Sources: `[examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:61-61]`, `[examples/consistency_distillation/train_lcm_distill_sdxl_wds.py:130-148]()`

---

## Checkpoint and Model Card Management

Training pipelines automatically package trained weights and generate model documentation (`README.md`) upon completion.

- `save_model_card()`: Formats hyperparameters, base model paths, and validation grids into a standardized markdown model card for the Hugging Face Hub [examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py:68-138]().
- `upload_folder()`: Pushes checkpoints and logs to remote repositories [examples/research_projects/onnxruntime/text_to_image/train_text_to_image.py:36]().

Sources: `[examples/research_projects/scheduled_huber_loss_training/text_to_image/train_text_to_image.py:68-138]`, `[examples/research_projects/instructpix2pix_lora/train_instruct_pix2pix_lora.py:78-117]()`

---

# Page: Extensions and Adapters

# Extensions and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dreambooth/README_bria_fibo2.md](examples/dreambooth/README_bria_fibo2.md)
- [examples/dreambooth/requirements_bria_fibo2.txt](examples/dreambooth/requirements_bria_fibo2.txt)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2.py)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py)
- [src/diffusers/loaders/__init__.py](src/diffusers/loaders/__init__.py)
- [src/diffusers/loaders/lora_pipeline.py](src/diffusers/loaders/lora_pipeline.py)
- [src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py](src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py)
- [tests/pipelines/marigold/test_marigold_intrinsics.py](tests/pipelines/marigold/test_marigold_intrinsics.py)

</details>



This document covers the adapter and extension systems in Diffusers that enable parameter-efficient fine-tuning and model customization. These systems allow users to modify model behavior by loading small adapter weights (typically <200MB) instead of full model checkpoints (typically multiple GBs).

**Purpose**: Document the various extension mechanisms for customizing and adapting pretrained models without full retraining, linking to child pages for each adapter type.

---

## Overview

Extensions and adapters in Diffusers provide infrastructure for customizing pretrained models efficiently and flexibly, avoiding the computational cost of full retraining. The key mechanisms currently supported include:

- **LoRA (Low-Rank Adaptation):** Allows loading and managing low-rank weight matrices that adapt pretrained models, targeting UNet, transformer denoisers, and text encoders. This system supports multi-adapter fusion, unloading, and hotswapping across an extensive array of architectures (Stable Diffusion, SDXL, SD3, Flux, Bria Fibo2, HunyuanVideo, etc.).  
  _For details, see [LoRA System](#6.1)._

- **IP-Adapter:** Implements image-based prompt conditioning by injecting specialized image projection layers and corresponding attention processors into model architectures (`IPAdapterMixin`, `FluxIPAdapterMixin`, `SD3IPAdapterMixin`, `ModularIPAdapterMixin`).  
  _For details, see [IP-Adapter System](#6.2)._

- **Format Conversion:** Supports seamless conversion between Diffusers native adapter formats and popular community formats (Kohya-ss, Fal, ComfyUI, etc.) via dedicated conversion utilities.  
  _For details, see [Checkpoint Conversion](#6.3)._

- **PEFT Integration:** Leverages the external PEFT library for parameter-efficient fine-tuning by integrating via `PeftAdapterMixin`, managing adapter activation and hotswapping.  
  _For details, see [PEFT Integration](#6.4)._

- **Single File Loading:** Enables loading of models and adapters directly from single checkpoint files (`.ckpt`, `.safetensors`), auto-detecting formats via `FromSingleFileMixin` and `FromOriginalModelMixin`.  
  _For details, see [Single File Loading](#6.5)._

- **Memory and Device Management:** Provides strategies for memory optimization during loading and inference, including quantization support (GGUF, bitsandbytes), CPU/disk offloading, and group offloading.  
  _For details, see [Memory and Device Management](#6.6)._

```mermaid
graph TB
    subgraph "User Interface"
        Pipeline["Pipeline (e.g., BriaFibo2Pipeline, StableDiffusionPipeline)"]
        LoadLoRAWeights["load_lora_weights()"]
        UnloadLoRAWeights["unload_lora_weights()"]
        FuseLora["fuse_lora()"]
        SetAdapters["set_adapters()"]
    end
    
    subgraph "LoRA Loader Mixins"
        LoraBaseMixin["LoraBaseMixin<br/>lora_base.py"]
        SDLoraLoader["StableDiffusionLoraLoaderMixin"]
        SDXLLoraLoader["StableDiffusionXLLoraLoaderMixin"]
        FluxLoraLoader["FluxLoraLoaderMixin"]
        BriaLoraLoader["BriaFibo2LoraLoaderMixin"]
    end
    
    subgraph "PEFT Integration"
        PeftAdapterMixin["PeftAdapterMixin"]
        LoadLoraAdapter["load_lora_adapter()"]
    end
    
    subgraph "Format Conversion"
        FetchStateDict["_fetch_state_dict()"]
        ConvertNonDiffusers["_convert_non_diffusers_lora_to_diffusers()"]
        ConvertKohya["_convert_kohya_flux_lora_to_diffusers()"]
    end
    
    subgraph "Target Models"
        UNet["UNet2DConditionModel"]
        Transformer["Transformer2DModel variants"]
        TextEncoder["Text Encoders (CLIP, T5, Qwen3-VL)"]
    end
    
    Pipeline --> LoadLoRAWeights
    LoadLoRAWeights --> SDLoraLoader
    SDLoraLoader --> LoraBaseMixin
    SDXLLoraLoader --> LoraBaseMixin
    FluxLoraLoader --> LoraBaseMixin
    BriaLoraLoader --> LoraBaseMixin
    
    LoraBaseMixin --> FetchStateDict
    FetchStateDict --> ConvertNonDiffusers
    FetchStateDict --> ConvertKohya
    
    SDLoraLoader --> PeftAdapterMixin
    PeftAdapterMixin --> LoadLoraAdapter
    
    LoadLoraAdapter --> UNet
    LoadLoraAdapter --> Transformer
    LoadLoraAdapter --> TextEncoder
```

**Diagram: High-level adapter system architecture**

Sources: [src/diffusers/loaders/__init__.py:1-63](), [src/diffusers/loaders/lora_pipeline.py:138-166](), [src/diffusers/loaders/lora_base.py:37-48]()

---

## LoRA Loading System Architecture

The core extension mechanism in Diffusers for adapting pretrained models is the LoRA system. LoRA allows inserting and fine-tuning low-rank matrices that modify key model modules, enabling lightweight and efficient adaptations.

### Base Mixin Hierarchy

The foundational class is `LoraBaseMixin` [src/diffusers/loaders/lora_base.py:37-48](), which provides common methods for loading weights, fusing and unfusing layers, managing multiple adapters, and hotswapping. Specialized loader mixins extend this base to handle specific model architectures and pipeline variants, including `StableDiffusionLoraLoaderMixin`, `StableDiffusionXLLoraLoaderMixin`, `FluxLoraLoaderMixin`, `SD3LoraLoaderMixin`, and `BriaFibo2LoraLoaderMixin` [src/diffusers/loaders/__init__.py:18-52]().

```mermaid
graph TB
    LoraBaseMixin["LoraBaseMixin<br/>lora_base.py"]
    
    SDLoraLoader["StableDiffusionLoraLoaderMixin<br/>lora_pipeline.py"]
    SDXLLoraLoader["StableDiffusionXLLoraLoaderMixin<br/>lora_pipeline.py"]
    FluxLoraLoader["FluxLoraLoaderMixin<br/>lora_pipeline.py"]
    BriaLoraLoader["BriaFibo2LoraLoaderMixin<br/>lora_pipeline.py"]
    
    LoraBaseMixin --> SDLoraLoader
    LoraBaseMixin --> SDXLLoraLoader
    LoraBaseMixin --> FluxLoraLoader
    LoraBaseMixin --> BriaLoraLoader
    
    subgraph "Common Methods (LoraBaseMixin)"
        FuseMethod["fuse_lora()"]
        UnfuseMethod["unfuse_lora()"]
        UnloadMethod["unload_lora_weights()"]
        SetAdaptersMethod["set_adapters()"]
    end
    
    LoraBaseMixin -.-> FuseMethod
    LoraBaseMixin -.-> UnfuseMethod
    LoraBaseMixin -.-> UnloadMethod
    LoraBaseMixin -.-> SetAdaptersMethod
```

**Diagram: LoRA mixin class hierarchy**

Sources: [src/diffusers/loaders/__init__.py:18-52](), [src/diffusers/loaders/lora_base.py:37-48](), [src/diffusers/loaders/lora_pipeline.py:138-147]()

---

## Format Conversion and Checkpoint Loading

Diffusers supports loading LoRA weights from various community formats through a comprehensive format conversion system:

- Conversion utilities automatically transform non-Diffusers LoRA checkpoints (such as Kohya, Fal, X-Labs, Musubi, and numerous architecture-specific variants) to the Diffusers format [src/diffusers/loaders/lora_pipeline.py:42-69]().
- The single-file loading mechanism (`FromSingleFileMixin`, `FromOriginalModelMixin`) supports loading weights directly from `.ckpt` or `.safetensors` files [src/diffusers/loaders/__init__.py:11-17]().

Sources: [src/diffusers/loaders/__init__.py:11-17](), [src/diffusers/loaders/lora_pipeline.py:42-69]()

---

## PEFT Integration

The PEFT library is integrated into Diffusers via `PeftAdapterMixin` [src/diffusers/loaders/__init__.py:61](), providing utilities to load LoRA adapters saved or trained with PEFT, manage multiple adapters, and handle low-memory loading and scale adjustments.

Sources: [src/diffusers/loaders/__init__.py:61-61]()

---

## Image Conditioning and IP-Adapter

IP-Adapter provides an alternative extension mechanism focused on image-based prompt conditioning:

- `IPAdapterMixin`, `FluxIPAdapterMixin`, `SD3IPAdapterMixin`, and `ModularIPAdapterMixin` encapsulate methods to load multiple IP-Adapters [src/diffusers/loaders/__init__.py:54-59]().
- These adapters inject learnable image projection embeddings and specialized attention processors into model layers to incorporate image conditioning signals.

Sources: [src/diffusers/loaders/__init__.py:54-59]()

---

## Memory and Device Management

Efficient memory and device resource management is essential when loading and using adapters. Diffusers includes features such as:

- **Quantization-Aware Loading:** Automatic detection and dequantization of weights quantized with bitsandbytes (4-bit, 8-bit) or GGUF formats during LoRA loading [src/diffusers/loaders/lora_pipeline.py:89-135]().
- **Low CPU Memory Usage Mode:** Optimizes loading by initializing adapter weights without unnecessary random parameter creation.
- **Group and Offloading Strategies:** Distributes model components and adapters across devices or memory hierarchies to balance resource utilization.

Sources: [src/diffusers/loaders/lora_pipeline.py:89-135]()

---

This page serves as the top-level overview of extensions and adapters in Diffusers. Each major extension mechanism has its dedicated child page covering technical details, usage patterns, and API documentation:

- [LoRA System](#6.1) — Deep dive into LoRA loading, fusion, multi-adapter support, format conversion, and PEFT integration  
- [IP-Adapter System](#6.2) — Document IP-Adapter for image-based prompt conditioning and its integration with pipelines  
- [Checkpoint Conversion](#6.3) — Explain conversion utilities and the scripts/ directory for transforming between model formats  
- [PEFT Integration](#6.4) — Document PEFT library integration, PeftAdapterMixin, and parameter-efficient fine-tuning patterns  
- [Single File Loading](#6.5) — Explain loading models from single checkpoint files (.ckpt, .safetensors) and format detection  
- [Memory and Device Management](#6.6) — Document group offloading, CPU/disk offloading, quantization (GGUF, BitsAndBytes, TorchAO), and memory optimization strategies

Please refer to these child pages for all implementation specifics and user guides.

---

# End of Extensions and Adapters

---

# Page: LoRA System

# LoRA System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dreambooth/README_bria_fibo2.md](examples/dreambooth/README_bria_fibo2.md)
- [examples/dreambooth/requirements_bria_fibo2.txt](examples/dreambooth/requirements_bria_fibo2.txt)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2.py)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py)
- [src/diffusers/loaders/__init__.py](src/diffusers/loaders/__init__.py)
- [src/diffusers/loaders/lora_base.py](src/diffusers/loaders/lora_base.py)
- [src/diffusers/loaders/lora_conversion_utils.py](src/diffusers/loaders/lora_conversion_utils.py)
- [src/diffusers/loaders/lora_pipeline.py](src/diffusers/loaders/lora_pipeline.py)
- [src/diffusers/loaders/peft.py](src/diffusers/loaders/peft.py)
- [src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py](src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py)
- [src/diffusers/utils/peft_utils.py](src/diffusers/utils/peft_utils.py)
- [tests/lora/test_peft_utils.py](tests/lora/test_peft_utils.py)
- [tests/models/testing_utils/lokr.py](tests/models/testing_utils/lokr.py)
- [tests/models/transformers/test_models_transformer_z_image.py](tests/models/transformers/test_models_transformer_z_image.py)
- [tests/pipelines/marigold/test_marigold_intrinsics.py](tests/pipelines/marigold/test_marigold_intrinsics.py)
- [tests/pipelines/testing_utils/lora.py](tests/pipelines/testing_utils/lora.py)

</details>



The LoRA (Low-Rank Adaptation) System provides infrastructure for loading, managing, and applying parameter-efficient fine-tuning (PEFT) adapters to diffusion models within the Diffusers library. This system enables users to load compact LoRA weight files (typically ~3-100MB) that modify model behavior without replacing the entire base model. It supports multiple adapter formats, simultaneous multi-adapter usage, fusion of LoRA weights, hotswapping for compiled models, and PEFT integration to leverage efficient training and inference mechanisms.

Sources: [src/diffusers/loaders/lora_base.py:1-1131](), [src/diffusers/loaders/lora_pipeline.py:1-7725]()

---

## Architecture Overview

The LoRA system architecture is organized using mixins, integration with the PEFT library, and a conversion layer to handle multiple LoRA formats. Pipeline classes incorporate LoRA loading capabilities via dedicated mixins, while LoRA layers are managed internally by PEFT's components.

### LoRA System Entity Mapping

This diagram connects the natural language concepts and user-facing pipeline classes with the underlying code entities, illustrating the responsibilities and data flow in the LoRA system:

```mermaid
graph TB
    subgraph "Pipeline Layer (Natural Language Space)"
        SD_PIPE["StableDiffusionPipeline"]
        SDXL_PIPE["StableDiffusionXLPipeline"]
        FLUX_PIPE["FluxPipeline"]
        SD3_PIPE["StableDiffusion3Pipeline"]
        BRIA_PIPE["BriaFibo2Pipeline"]
    end
    
    subgraph "LoRA Loader Mixins (Code Entity Space)"
        SD_LORA["StableDiffusionLoraLoaderMixin"]
        SDXL_LORA["StableDiffusionXLLoraLoaderMixin"]
        FLUX_LORA["FluxLoraLoaderMixin"]
        SD3_LORA["SD3LoraLoaderMixin"]
        BRIA_LORA["BriaFibo2LoraLoaderMixin"]
        BASE_LORA["LoraBaseMixin"]
    end
    
    subgraph "Component Loaders (Implementation Space)"
        PEFT_MIXIN["PeftAdapterMixin"]
        UNET_LOADER["UNet2DConditionLoadersMixin"]
        TRANSFORMER_LOADER["FluxTransformer2DLoadersMixin"]
    end
    
    subgraph "Data Flow & State Dict (Logic Space)"
        FETCH["_fetch_state_dict"]
        CONVERT["lora_conversion_utils"]
        PEFT_UTILS["get_peft_kwargs"]
    end
    
    subgraph "PEFT Integration (Backend Space)"
        INJECT["inject_adapter_in_model"]
        SET_STATE["set_peft_model_state_dict"]
        TUNER["BaseTunerLayer"]
        LORA_CONFIG["LoraConfig"]
    end
    
    SD_PIPE --> SD_LORA
    SDXL_PIPE --> SDXL_LORA
    FLUX_PIPE --> FLUX_LORA
    SD3_PIPE --> SD3_LORA
    BRIA_PIPE --> BRIA_LORA
    
    SD_LORA --> BASE_LORA
    SDXL_LORA --> BASE_LORA
    FLUX_LORA --> BASE_LORA
    SD3_LORA --> BASE_LORA
    BRIA_LORA --> BASE_LORA
    
    BASE_LORA --> FETCH
    SD_LORA --> PEFT_UTILS
    
    SD_LORA -.-> PEFT_MIXIN
    UNET_LOADER --> PEFT_MIXIN
    TRANSFORMER_LOADER --> PEFT_MIXIN
    
    PEFT_MIXIN --> INJECT
    PEFT_MIXIN --> SET_STATE
    INJECT --> TUNER
    SET_STATE --> TUNER
    INJECT --> LORA_CONFIG
    
    FETCH --> CONVERT
```

**Explanation:**
- Pipeline classes (`StableDiffusionPipeline`, `FluxPipeline`, `BriaFibo2Pipeline`, etc.) inherit from architecture-specific LoRA loader mixins.
- LoRA loader mixins inherit from `LoraBaseMixin` to provide shared utilities across pipelines [src/diffusers/loaders/lora_pipeline.py:138](), [src/diffusers/loaders/lora_base.py:37]().
- Data flow starts from fetching state dicts via `_fetch_state_dict`, parsing parameter ranks and alphas via `get_peft_kwargs` [src/diffusers/utils/peft_utils.py:182](), and converting formats using `lora_conversion_utils` [src/diffusers/loaders/lora_conversion_utils.py:1-158]().
- Model components utilize `PeftAdapterMixin` to inject adapters and manage parameters through PEFT's `BaseTunerLayer` [src/diffusers/loaders/peft.py:62]().

Sources: [src/diffusers/loaders/lora_base.py:34-48](), [src/diffusers/loaders/lora_pipeline.py:133-1175](), [src/diffusers/loaders/peft.py:62-140]()

---

## Core Classes and Their Roles

This section outlines the key classes and their primary responsibilities in the LoRA system.

| Class | Purpose | Module Location |
|-------|---------|-----------------|
| `LoraBaseMixin` | Base mixin providing shared utilities for fusing, unfusing, enabling, disabling, unloading, and managing multiple LoRA adapters within a pipeline. | [src/diffusers/loaders/lora_base.py:37-1119]() |
| `StableDiffusionLoraLoaderMixin` | Handles loading, injecting, saving LoRA weights for Stable Diffusion (`UNet2DConditionModel` and text encoders). | [src/diffusers/loaders/lora_pipeline.py:138-592]() |
| `StableDiffusionXLLoraLoaderMixin` | Specialized loader mixin for SDXL with dual text encoders and broader denoiser layer mappings. | [src/diffusers/loaders/lora_pipeline.py:590-670]() |
| `SD3LoraLoaderMixin` | Loader mixin for Stable Diffusion 3 pipelines leveraging Transformer-based denoisers and three text encoders. | [src/diffusers/loaders/lora_pipeline.py:890-920]() |
| `FluxLoraLoaderMixin` | Loader mixin designed for Flux pipelines integrating transformer and adapted text encoders. | [src/diffusers/loaders/lora_pipeline.py:1175-1215]() |
| `BriaFibo2LoraLoaderMixin` | Specialized loader mixin for Bria Fibo 2 pipelines with multimodal Qwen3-VL text encoders and transformer components. | [src/diffusers/loaders/lora_pipeline.py:25]() |
| `PeftAdapterMixin` | Direct integration with the PEFT library for managing LoRA adapters, including loading, activating, hotswapping, and saving adapters on individual models. | [src/diffusers/loaders/peft.py:62-520]() |

### Key Methods and Responsibilities

#### LoraBaseMixin
- `fuse_lora()`: Permanently merges LoRA adapter weights into the base model's original weights, enhancing inference speed by removing adapter overhead [src/diffusers/loaders/lora_base.py:810-887]().
- `unfuse_lora()`: Reverts fusion, restoring original model weights by subtracting fused LoRA contributions [src/diffusers/loaders/lora_base.py:889-933]().
- `unload_lora_weights()`: Completely removes all loaded LoRA adapters from the model [src/diffusers/loaders/lora_base.py:614-656]().
- `enable_lora()` / `disable_lora()`: Enable or disable LoRA effect in loaded adapters without unloading [src/diffusers/loaders/lora_base.py:725-776]().
- `set_adapters(adapter_names)`: Activates a specific subset of loaded adapters by name, allowing multi-adapter interpolation and selective enabling [src/diffusers/loaders/lora_base.py:689-753]().

#### PeftAdapterMixin
- `load_lora_adapter(pretrained_model_name_or_path_or_dict, prefix="transformer", hotswap=False, ...)`: Loads LoRA weights into a single model component via PEFT backend injection [src/diffusers/loaders/peft.py:85-141]().
- `save_lora_adapter(output_dir, adapter_name="default", ...)`: Saves the LoRA adapter state dict and configuration from the component [src/diffusers/loaders/peft.py:383-477]().

Sources: [src/diffusers/loaders/lora_base.py:37-1119](), [src/diffusers/loaders/peft.py:62-520]()

---

## LoRA Loading Workflow and Data Flow

The LoRA loading pipeline involves multiple stages from raw checkpoint sourcing through format conversion, to PEFT adapter injection.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "Pipeline.load_lora_weights()"
    participant StateDictLoader as "_fetch_state_dict()"
    participant Converter as "lora_conversion_utils"
    participant PeftUtils as "get_peft_kwargs()"
    participant Loader as "Model / Component Loaders"
    participant PeftBackend as "PEFT (inject_adapter_in_model)"
    
    User->>Pipeline: load_lora_weights(path_or_dict, adapter_name, ...)
    Pipeline->>StateDictLoader: fetch checkpoint + metadata
    StateDictLoader-->>Pipeline: raw LoRA state_dict
    
    alt Non-Diffusers / Legacy Format
        Pipeline->>Converter: _convert_non_diffusers_lora_to_diffusers()
        Converter-->>Pipeline: converted state_dict, network_alphas
    end
    
    Pipeline->>PeftUtils: get_peft_kwargs(rank_dict, alphas, state_dict)
    PeftUtils-->>Pipeline: PEFT LoraConfig parameters
    
    Pipeline->>Loader: load_lora_into_unet / transformer / text_encoder
    Loader->>PeftBackend: inject_adapter_in_model + set_peft_model_state_dict
    PeftBackend-->>User: Adapter successfully injected and active
```

### State Dict Conversion and Format Detection
- Checkpoints from diverse training frameworks (Kohya, A1111, X-Labs, BFL, Musubi, etc.) use distinct naming conventions.
- Conversion functions like `_convert_non_diffusers_lora_to_diffusers` and block mapping handlers (`_maybe_map_sgm_blocks_to_diffusers`) map legacy UNet and Transformer naming schemes to Diffusers architecture keys [src/diffusers/loaders/lora_conversion_utils.py:31-158]().
- Utility `get_peft_kwargs()` processes rank and alpha patterns to build robust configuration parameters for PEFT [src/diffusers/utils/peft_utils.py:182]().

Sources: [src/diffusers/loaders/lora_pipeline.py:149-280](), [src/diffusers/loaders/lora_conversion_utils.py:31-168](), [src/diffusers/utils/peft_utils.py:182-250]()

---

## Adapter Management and Multi-Adapter Support

The system tracks multiple LoRA adapters simultaneously, allowing activation, deactivation, fusion, and querying.
- Each loaded adapter is identified by a unique `adapter_name`, defaulting to `default_{i}`.
- Loaders maintain adapter metadata including scaling alphas and rank information.
- Users can switch or combine adapters using `set_adapters(adapter_names)` [src/diffusers/loaders/lora_base.py:689-753]().
- Backend PEFT handles multi-adapter runtime through named adapter layers (`BaseTunerLayer`).

Sources: [src/diffusers/loaders/lora_base.py:689-810]()

---

## Fusion and Unfusion of LoRA Weights

To optimize inference latency, LoRA adapters can be **fused** into base model parameters permanently.
- `fuse_lora()` merges adapter weights into the base weights [src/diffusers/loaders/lora_base.py:810-887]().
- Text encoder lora fusion is handled via `fuse_text_encoder_lora()` which iterates over `BaseTunerLayer` modules and calls `.merge()` [src/diffusers/loaders/lora_base.py:68-103]().
- `unfuse_lora()` reverses this operation by subtracting the weights [src/diffusers/loaders/lora_base.py:889-933]().

Sources: [src/diffusers/loaders/lora_base.py:68-116](), [src/diffusers/loaders/lora_base.py:810-933]()

---

## Hotswapping LoRA Adapters in Compiled Models

The LoRA system supports **hotswapping** adapters efficiently for compiled execution environments (e.g., `torch.compile`):
- Call `pipeline.enable_lora_hotswap(target_rank)` to prepare internal buffers.
- Load new adapters with `hotswap=True` to replace existing adapter weights in-place without triggering model recompilation [src/diffusers/loaders/peft.py:79-141]().

Sources: [src/diffusers/loaders/lora_pipeline.py:149-195](), [src/diffusers/loaders/peft.py:79-141]()

---

## Memory Optimizations and Quantized Weight Support

- **Low CPU Memory Usage**: Setting `low_cpu_mem_usage=True` avoids instantiating redundant random weights during loading [src/diffusers/loaders/peft.py:128-130]().
- **Quantization Compatibility**: `_maybe_dequantize_weight_for_expanded_lora()` detects bitsandbytes (4-bit/8-bit) or GGUF quantized parameters and handles runtime dequantization during expanded weight operations [src/diffusers/loaders/lora_pipeline.py:89-135]().
- **Device Offloading**: Accelerate hooks (`CpuOffload`, `AlignDevicesHook`) are temporarily removed during weight injection and reinstated afterward to avoid device mismatch issues [src/diffusers/loaders/peft.py:27-47]().

Sources: [src/diffusers/loaders/lora_pipeline.py:89-135](), [src/diffusers/loaders/peft.py:27-47]()

---

## Saving LoRA Weights

- **Pipeline-Level Saving**: `save_lora_weights(save_directory, adapter_name=None, ...)` aggregates all component LoRA state dicts, prefixes them appropriately, and writes them to disk in safetensors or bin format [src/diffusers/loaders/lora_pipeline.py:472-532]().
- **Component-Level Saving**: `PeftAdapterMixin.save_lora_adapter()` saves adapter weights and configuration files for individual model components [src/diffusers/loaders/peft.py:383-477]().

Sources: [src/diffusers/loaders/lora_pipeline.py:472-532](), [src/diffusers/loaders/peft.py:383-477]()

---

# Page: IP-Adapter System

# IP-Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dreambooth/README_bria_fibo2.md](examples/dreambooth/README_bria_fibo2.md)
- [examples/dreambooth/requirements_bria_fibo2.txt](examples/dreambooth/requirements_bria_fibo2.txt)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2.py)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py)
- [src/diffusers/loaders/__init__.py](src/diffusers/loaders/__init__.py)
- [src/diffusers/loaders/lora_pipeline.py](src/diffusers/loaders/lora_pipeline.py)
- [src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py](src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py)
- [tests/pipelines/marigold/test_marigold_intrinsics.py](tests/pipelines/marigold/test_marigold_intrinsics.py)

</details>



The IP-Adapter system enables image-based prompt conditioning within diffusion pipelines by integrating lightweight adapter modules that inject image feature conditioning alongside conventional text embeddings during the denoising process. These adapters introduce additional cross-attention layers inside the model (UNet or Transformer) to process features extracted from reference images, allowing generation to be guided by images without full model retraining.

Sources: [`src/diffusers/loaders/__init__.py:54-59`]()

---

## Architecture Overview

IP-Adapters operate within the diffusion pipeline in two main phases:
- **Loading Phase:** IP-Adapter weights are loaded via mixin classes (`IPAdapterMixin`, `FluxIPAdapterMixin`, `SD3IPAdapterMixin`, `ModularIPAdapterMixin`), extracting image projection weights and attention processor adjustments.
- **Runtime Phase:** The adapter processes input images into image embeddings using an image encoder (`CLIPVisionModelWithProjection` or `SiglipVisionModel`), which are then injected via modified attention processors (`IPAdapterAttnProcessor2_0`) alongside text embeddings during cross-attention steps.

### Diagram: IP-Adapter System Architecture

```mermaid
graph TB
    subgraph "PipelineLayer"
        Pipeline["DiffusionPipeline"]
        Mixin["IPAdapterMixin"]
    end
    
    subgraph "Loading"
        LoadMethod["load_ip_adapter()"]
        StateDict["state_dicts['image_proj'] + state_dicts['ip_adapter']"]
    end
    
    subgraph "ModelComponents"
        UNet["UNet2DConditionModel"]
        EncoderHidProj["encoder_hid_proj (ImageProjection)"]
        AttnProcessors["IPAdapterAttnProcessor2_0"]
    end
    
    subgraph "RuntimeFlow"
        InputImage["ip_adapter_image"]
        ImageEncoder["image_encoder"]
        ImageEmbeds["Image Embeddings"]
        TextEmbeds["Text Embeddings"]
        CrossAttn["Cross Attention"]
    end
    
    Pipeline --> Mixin
    Mixin --> LoadMethod
    LoadMethod --> StateDict
    
    StateDict -->|"image_proj"| EncoderHidProj
    StateDict -->|"ip_adapter"| AttnProcessors
    
    EncoderHidProj --> UNet
    AttnProcessors --> UNet
    
    InputImage --> ImageEncoder
    ImageEncoder --> ImageEmbeds
    ImageEmbeds --> CrossAttn
    TextEmbeds --> CrossAttn
    CrossAttn --> UNet
```

Sources: [`src/diffusers/loaders/__init__.py:54-59`]()

---

## Mixin Classes for IP-Adapter Support

The IP-Adapter system is modularized into several pipeline mixin classes defined across loaders:

| Class Name | Pipeline Type | Code Entities & Role |
|------------|--------------|----------------------|
| `IPAdapterMixin` | Standard SD / SDXL | `load_ip_adapter()`, `set_ip_adapter_scale()`, `unload_ip_adapter()`. Manages core weight loading and image encoder registration. |
| `SD3IPAdapterMixin` | Stable Diffusion 3 | Uses `SD3IPAdapterJointAttnProcessor2_0` for joint attention integration. |
| `FluxIPAdapterMixin` | Flux Family | Custom mapping for double/single stream blocks and `SiglipVisionModel` support. |
| `ModularIPAdapterMixin` | Modular Pipelines | Integrates IP-Adapter blocks into modular block systems. |

Sources: [`src/diffusers/loaders/__init__.py:54-59`]()

---

## Loading Workflow and State Dict Processing

The primary entry point for loading adapters is `load_ip_adapter()` provided by the mixin classes. It normalizes inputs, reads `.safetensors` or `.bin` checkpoints, extracts `image_proj` and `ip_adapter` weight dicts, optionally loads an image encoder model, and attaches attention processors.

### Diagram: load_ip_adapter() Execution Flow

```mermaid
graph TB
    Start["load_ip_adapter()"]
    
    subgraph "InputNormalization"
        NormalizeInputs["Normalize weight_name and subfolder to lists"]
        ValidateLengths["Validate input parameter lengths"]
    end
    
    subgraph "StateDictLoading"
        IterateWeights["Iterate over pretrained weights"]
        CheckFormat{"Is .safetensors?"}
        LoadSafetensors["safe_open() / extract namespaces"]
        LoadPickle["torch.load() state dict"]
    end
    
    subgraph "EncoderRegistration"
        CheckEncoder{"image_encoder_folder provided?"}
        LoadCLIP["CLIPVisionModelWithProjection.from_pretrained()"]
        RegisterModules["register_modules(image_encoder=...)"]
    end
    
    subgraph "WeightInjection"
        LoadToUNet["_load_ip_adapter_weights()"]
        LoadLoras["_load_ip_adapter_loras()"]
    end
    
    Start --> NormalizeInputs
    NormalizeInputs --> ValidateLengths
    ValidateLengths --> IterateWeights
    IterateWeights --> CheckFormat
    CheckFormat -->|Yes| LoadSafetensors
    CheckFormat -->|No| LoadPickle
    LoadSafetensors --> CheckEncoder
    LoadPickle --> CheckEncoder
    CheckEncoder -->|Yes| LoadCLIP
    CheckEncoder -->|No| LoadToUNet
    LoadCLIP --> RegisterModules
    RegisterModules --> LoadToUNet
    LoadToUNet --> LoadLoras
```

Sources: [`src/diffusers/loaders/__init__.py:54-59`]()

---

## Attention Processor Injection and Replacement

During weight loading, standard attention processors (such as `AttnProcessor2_0`) inside UNet or transformer blocks are replaced with IP-Adapter aware processors (`IPAdapterAttnProcessor2_0`, `SD3IPAdapterJointAttnProcessor2_0`, or `FluxIPAdapterAttnProcessor`).

### Diagram: Attention Processor Transformation

```mermaid
graph TB
    subgraph "OriginalModel"
        OrigProc["AttnProcessor2_0"]
        TextOnly["Standard text cross-attention"]
    end
    
    subgraph "TransformationLogic"
        CreateIPProj["Initialize ImageProjection (encoder_hid_proj)"]
        CreateIPProc["Initialize IPAdapterAttnProcessor2_0 (to_k_ip, to_v_ip)"]
        ReplaceAttn["Replace attn_processors in UNet/Transformer"]
    end
    
    subgraph "InferenceExecution"
        IPProc["IPAdapterAttnProcessor2_0.forward()"]
        DualAttn["Compute text Q @ K_t^T @ V_t and image Q @ K_i^T @ V_i"]
        WeightedSum["Combine via processor.scale"]
    end
    
    OrigProc --> CreateIPProj
    CreateIPProj --> CreateIPProc
    CreateIPProc --> ReplaceAttn
    ReplaceAttn --> IPProc
    IPProc --> DualAttn
    DualAttn --> WeightedSum
```

Sources: [`src/diffusers/loaders/__init__.py:54-59`]()

---

## Scaling Control and Regional Masking

- **Scaling Control:** `set_ip_adapter_scale()` adjusts the influence of image conditioning per block or globally via `processor.scale`.
- **Regional Masking:** `IPAdapterMaskProcessor` prepares spatial binary masks passed through `cross_attention_kwargs['ip_adapter_masks']` to enable localized image prompt conditioning.

Sources: [`src/diffusers/loaders/__init__.py:54-59`]()

---

# References to Code

- IP-Adapter Mixins: [`src/diffusers/loaders/__init__.py:54-59`]()

---

# Page: Checkpoint Conversion

# Checkcoin Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/pan2_transformer3d.md](docs/source/en/api/models/pan2_transformer3d.md)
- [docs/source/en/api/models/transformer_bria_fibo2.md](docs/source/en/api/models/transformer_bria_fibo2.md)
- [docs/source/en/api/pipelines/bria_fibo2.md](docs/source/en/api/pipelines/bria_fibo2.md)
- [docs/source/en/api/pipelines/pan2.md](docs/source/en/api/pipelines/pan2.md)
- [scripts/convert_bria_fibo2_to_diffusers.py](scripts/convert_bria_fibo2_to_diffusers.py)
- [scripts/convert_pan2_to_diffusers.py](scripts/convert_pan2_to_diffusers.py)
- [src/diffusers/hooks/_helpers.py](src/diffusers/hooks/_helpers.py)
- [src/diffusers/hooks/mag_cache.py](src/diffusers/hooks/mag_cache.py)
- [src/diffusers/models/transformers/transformer_bria_fibo2.py](src/diffusers/models/transformers/transformer_bria_fibo2.py)
- [src/diffusers/models/transformers/transformer_pan2.py](src/diffusers/models/transformers/transformer_pan2.py)
- [src/diffusers/pipelines/__init__.py](src/diffusers/pipelines/__init__.py)
- [src/diffusers/pipelines/bria_fibo2/__init__.py](src/diffusers/pipelines/bria_fibo2/__init__.py)
- [src/diffusers/pipelines/bria_fibo2/image_processor.py](src/diffusers/pipelines/bria_fibo2/image_processor.py)
- [tests/pipelines/flux2/test_pipeline_flux2.py](tests/pipelines/flux2/test_pipeline_flux2.py)
- [tests/pipelines/flux2/test_pipeline_flux2_klein.py](tests/pipelines/flux2/test_pipeline_flux2_klein.py)

</details>



## Purpose and Scope

This document details the checkpoint conversion utilities and scripts within the Diffusers library, focusing on translating between different model checkpoint formats—such as Latent Diffusion Model (LDM), Stable Diffusion, ComfyUI, ONNX, and modern architectures like Fibo 2.0—into the standardized Diffusers pipeline-compatible format.

The coverage includes:
- Conversion core functions and utilities for LDM and VAE checkpoints (`src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py` [src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:10-192]()).
- Bidirectional conversion between original Stable Diffusion checkpoints and Diffusers format (`scripts/convert_original_stable_diffusion_to_diffusers.py` [scripts/convert_original_stable_diffusion_to_diffusers.py:1-181]() and `scripts/convert_diffusers_to_original_stable_diffusion.py` [scripts/convert_diffusers_to_original_stable_diffusion.py:1-206]()).
- Modern transformer and pipeline checkpoint conversion scripts (e.g., `scripts/convert_bria_fibo2_to_diffusers.py` [scripts/convert_bria_fibo2_to_diffusers.py:1-170]()).
- ONNX export and pipeline adaptations (`scripts/convert_stable_diffusion_checkpoint_to_onnx.py` [scripts/convert_stable_diffusion_checkpoint_to_onnx.py:1-183]()).

For adapters and parameter-efficient fine-tuning format conversions, please see [LoRA System (6.1)](6.1).

Sources: 
[src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:10-192](), 
[scripts/convert_original_stable_diffusion_to_diffusers.py:1-181](), 
[scripts/convert_bria_fibo2_to_diffusers.py:1-170]()

## Overview

Model checkpoints across diffusion use cases exist in various formats:
- **LDM/CompVis (`.ckpt`, `.safetensors`)**: Monolithic checkpoint files containing combined UNet, VAE, and CLIP text encoder weights used in original Stable Diffusion releases.
- **Diffusers format**: Modular format separating model components into directories with explicit naming conventions such as `unet/diffusion_pytorch_model.safetensors` or `transformer/diffusion_pytorch_model.safetensors`.
- **ONNX format**: Serialized ONNX models optimized for inference with ONNX Runtime.
- **Custom/Community formats**: Specialized formats (e.g., Kohya, ComfyUI, Fibo 2.0) used for training and fine-tuning.

The conversion system provides:
- Utilities to map state dictionary keys between formats.
- Configuration inference and generation from original metadata or YAML files.
- Wrappers supporting `.ckpt`, `.safetensors`, PyTorch, or remote Hub downloads.
- Scripts to automate and customize conversion workflows.

Sources: 
[src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:160-228](), 
[scripts/convert_bria_fibo2_to_diffusers.py:71-120]()

## Architecture Overview

The following diagram bridges the natural language conceptual space of model checkpoints to specific code entities within the Diffusers codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        OriginalCheckpoint["OriginalCheckpointFile"]
        ModularDiffusersPipeline["ModularDiffusersPipeline"]
    end

    subgraph "CodeEntitySpace"
        Loader["download_from_original_stable_diffusion_ckpt"]
        FiboLoader["convert_bria_fibo2_transformer_to_diffusers"]
        ConvUNet["convert_ldm_unet_checkpoint"]
        ConvVAE["convert_ldm_vae_checkpoint"]
        ConvCLIP["convert_ldm_clip_checkpoint"]
        Assign["assign_to_checkpoint"]
    end

    OriginalCheckpoint --> Loader
    OriginalCheckpoint --> FiboLoader
    Loader --> ConvUNet
    Loader --> ConvVAE
    Loader --> ConvCLIP
    ConvUNet --> Assign
    ConvVAE --> Assign
    ConvCLIP --> Assign
    Assign --> ModularDiffusersPipeline
    FiboLoader --> ModularDiffusersPipeline
```

Sources: 
[src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:10-192](), 
[scripts/convert_bria_fibo2_to_diffusers.py:123-135]()

## Conversion Process and Core Functions

### Core Conversion Functions

The core checkpoint conversion functions transform state dictionaries from legacy and modern checkpoints into the Diffusers format with correctly renamed keys and updated hierarchical structures:
- `convert_ldm_unet_checkpoint` handles renaming and reshaping for UNet model weights (`src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py` [src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:393-641]()).
- `convert_ldm_vae_checkpoint` processes VAE encoder and decoder weights (`src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py` [src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:644-748]()).
- `convert_ldm_clip_checkpoint` converts CLIP text encoder weights (`src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py` [src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:801-862]()).
- `convert_bria_fibo2_transformer_to_diffusers` translates custom transformer architectures such as Fibo 2.0 (`scripts/convert_bria_fibo2_to_diffusers.py` [scripts/convert_bria_fibo2_to_diffusers.py:123-135]()).

### Key Utility Functions for Path Renaming

- `shave_segments(path, n)` trims prefix or suffix segments in dot-delimited state dictionary keys.
- `renew_resnet_paths(old_list)` maps UNet ResNet blocks from legacy names to Diffusers names (`in_layers.0` $\rightarrow$ `norm1`, `skip_connection` $\rightarrow$ `conv_shortcut`, etc.).
- `renew_vae_resnet_paths(old_list)` performs similar renaming for VAE ResNet blocks.
- `renew_attention_paths(old_list)` and `renew_vae_attention_paths(old_list)` adapt attention layer parameter names.

These utilities return mappings from old keys to new keys, which are then assigned via `assign_to_checkpoint`.

Sources: 
[src/diffusers/pipelines/stable_diffusion/convert_from_ckpt.py:70-192](), 
[scripts/convert_bria_fibo2_to_diffusers.py:123-135]()

## Bidirectional Conversion

Diffusers supports exporting converted pipelines back to the original monolithic checkpoint format to maintain compatibility with legacy tools and workflows. This reverse conversion is implemented in scripts like `scripts/convert_diffusers_to_original_stable_diffusion.py` [scripts/convert_diffusers_to_original_stable_diffusion.py:1-206]().

- `convert_unet_state_dict()` maps Diffusers UNet keys back to LDM counterparts using fixed mapping lists and hierarchical renaming (`scripts/convert_diffusers_to_original_stable_diffusion.py` [scripts/convert_diffusers_to_original_stable_diffusion.py:92-109]()).
- `convert_vae_state_dict()` handles VAE key remapping similarly (`scripts/convert_diffusers_to_original_stable_diffusion.py` [scripts/convert_diffusers_to_original_stable_diffusion.py:179-206]()).

Sources: 
[scripts/convert_diffusers_to_original_stable_diffusion.py:1-206]()

## ONNX Conversion Utilities

The script `scripts/convert_stable_diffusion_checkpoint_to_onnx.py` [scripts/convert_stable_diffusion_checkpoint_to_onnx.py:1-183]() enables exporting Diffusers pipelines into ONNX format for accelerated inference with ONNX Runtime.

Key capabilities include:
- Exporting text encoders, UNet models, and VAE components to ONNX.
- Supporting dynamic input axes for variable batch sizes and sequence lengths.
- Exporting in half-precision (`float16`) on CUDA devices.
- Integrating with ONNX-based pipeline classes located in `src/diffusers/pipelines/stable_diffusion/pipeline_onnx_stable_diffusion.py` [src/diffusers/pipelines/stable_diffusion/pipeline_onnx_stable_diffusion.py:1-143]().

Sources: 
[scripts/convert_stable_diffusion_checkpoint_to_onnx.py:1-183](), 
[src/diffusers/pipelines/stable_diffusion/pipeline_onnx_stable_diffusion.py:1-143]()

## Conversion Scripts Summary

The repository includes several user-facing scripts in the `scripts/` directory:

| Script Name | Code Entity / Purpose | File Reference |
|---|---|---|
| `convert_original_stable_diffusion_to_diffusers.py` | Converts original SD `.ckpt`/`.safetensors` to Diffusers pipeline format | `[scripts/convert_original_stable_diffusion_to_diffusers.py:1-181]()` |
| `convert_diffusers_to_original_stable_diffusion.py` | Converts Diffusers pipelines back to legacy LDM format | `[scripts/convert_diffusers_to_original_stable_diffusion.py:1-206]()` |
| `convert_stable_diffusion_checkpoint_to_onnx.py` | Exports Diffusers models to ONNX format | `[scripts/convert_stable_diffusion_checkpoint_to_onnx.py:1-183]()` |
| `convert_vae_pt_to_diffusers.py` | Converts standalone VAE `.pt` checkpoints to `AutoencoderKL` | `[scripts/convert_vae_pt_to_diffusers.py:1-141]()` |
| `convert_original_controlnet_to_diffusers.py` | Converts ControlNet-only checkpoints to `ControlNetModel` | `[scripts/convert_original_controlnet_to_diffusers.py:1-109]()` |
| `convert_bria_fibo2_to_diffusers.py` | Converts Fibo 2.0 checkpoints to Diffusers | `[scripts/convert_bria_fibo2_to_diffusers.py:1-170]()` |

Sources: 
[scripts/convert_original_stable_diffusion_to_diffusers.py:1-181](), 
[scripts/convert_bria_fibo2_to_diffusers.py:1-170](), 
[scripts/convert_vae_pt_to_diffusers.py:1-141]()

---

# Page: PEFT Integration

# PEFT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/loaders/lora_conversion_utils.py](src/diffusers/loaders/lora_conversion_utils.py)
- [src/diffusers/loaders/peft.py](src/diffusers/loaders/peft.py)
- [src/diffusers/utils/peft_utils.py](src/diffusers/utils/peft_utils.py)
- [tests/lora/test_peft_utils.py](tests/lora/test_peft_utils.py)
- [tests/models/testing_utils/lokr.py](tests/models/testing_utils/lokr.py)
- [tests/models/transformers/test_models_transformer_z_image.py](tests/models/transformers/test_models_transformer_z_image.py)

</details>



## Purpose and Scope

This page documents the integration of the PEFT (Parameter-Efficient Fine-Tuning) library within the Diffusers codebase. The PEFT integration provides a standardized, efficient mechanism for loading, managing, and utilizing LoRA and LoKr (LyCORIS Kronecker product) adapters in Diffusers models, enabling parameter-efficient fine-tuning and inference.

The integration is built around the `PeftAdapterMixin` class (`[src/diffusers/loaders/peft.py:62]()`), which equips model classes—such as UNet or Transformer modules—with advanced adapter functionality including multi-adapter loading, fusion, enabling/disabling adapters, and low-memory loading optimizations.

PEFT integration requires the `peft` library and sets up seamless interoperability between Diffusers and PEFT state dict formats and configuration.

Sources:
[src/diffusers/loaders/peft.py:62-141](), [src/diffusers/utils/peft_utils.py:15-184](), [tests/models/testing_utils/lokr.py:26-30]()

---

## Architecture Overview

PEFT integration acts as a bridge connecting Diffusers model components to the PEFT adapter mechanisms. It exposes mixins that inject adapter management logic at the model level, while pipeline-level loader mixins delegate LoRA loading to these model methods.

### Main Components and Data Flow

```mermaid
graph TB
  subgraph "Pipeline Layer"
    SDLoraLoaderMixin["StableDiffusionLoraLoaderMixin"]
    FluxLoraLoaderMixin["FluxLoraLoaderMixin"]
    SD3LoraLoaderMixin["SD3LoraLoaderMixin"]
  end

  subgraph "Model Layer"
    UNetModel["UNet2DConditionModel"]
    TransformerModel["FluxTransformer2DModel"]
    TextEncoder["CLIPTextModel / T5EncoderModel"]
  end

  subgraph "PEFT Integration"
    PeftAdapterMixin["PeftAdapterMixin"]
    load_lora_adapter["load_lora_adapter()"]
    save_lora_adapter["save_lora_adapter()"]
    set_adapters["set_adapters()"]
  end

  subgraph "PEFT Library"
    inject_adapter["inject_adapter_in_model()"]
    set_state_dict["set_peft_model_state_dict()"]
    LoraConfig["peft.LoraConfig"]
    BaseTunerLayer["BaseTunerLayer"]
  end

  subgraph "State Dict Conversion and Utils"
    convert_unet_to_peft["convert_unet_state_dict_to_peft()"]
    get_peft_kwargs["get_peft_kwargs()"]
    recurse_remove_peft_layers["recurse_remove_peft_layers()"]
  end

  SDLoraLoaderMixin --> load_lora_adapter
  FluxLoraLoaderMixin --> load_lora_adapter
  SD3LoraLoaderMixin --> load_lora_adapter

  UNetModel -.-> PeftAdapterMixin
  TransformerModel -.-> PeftAdapterMixin
  TextEncoder -.-> PeftAdapterMixin

  PeftAdapterMixin --> load_lora_adapter
  PeftAdapterMixin --> save_lora_adapter
  PeftAdapterMixin --> set_adapters

  load_lora_adapter --> convert_unet_to_peft
  load_lora_adapter --> get_peft_kwargs
  load_lora_adapter --> inject_adapter
  load_lora_adapter --> set_state_dict

  get_peft_kwargs --> LoraConfig
  inject_adapter --> BaseTunerLayer
  set_state_dict --> BaseTunerLayer
```

Sources:
[src/diffusers/loaders/peft.py:55-141](), [src/diffusers/utils/peft_utils.py:1-184]()

---

## Core Component: `PeftAdapterMixin`

The `PeftAdapterMixin` class (`[src/diffusers/loaders/peft.py:62]`) encapsulates all PEFT-related functionality making a model PEFT-capable.

### Key Responsibilities

- Load and save LoRA adapters with support for different formats.
- Enable activation and deactivation of adapters at runtime.
- Fuse adapters into base model weights for inference speedup.
- Manage multiple adapters and their scale weights concurrently.
- Support hotswapping adapters to avoid recompilation in `torch.compile`.
- Provide device management for adapter parameters (`set_lora_device`).

### Important Attributes and Methods

| Attribute / Method | Description |
|---|---|
| `_hf_peft_config_loaded` (`[src/diffusers/loaders/peft.py:76]()`) | Flag indicating if a PEFT adapter has been loaded. |
| `_prepare_lora_hotswap_kwargs` (`[src/diffusers/loaders/peft.py:78]()`) | Args used for preparing hotswap in compiled contexts. |
| `load_lora_adapter()` (`[src/diffusers/loaders/peft.py:85]()`) | Loads a LoRA adapter from various sources and injects it. |
| `save_lora_adapter()` | Saves adapter weights to disk using safe serialization. |
| `set_adapters()` | Activate specific adapters and set their weights. |

Sources:
[src/diffusers/loaders/peft.py:62-141]()

---

## Adapter Loading Flow

Loading a LoRA adapter with `PeftAdapterMixin.load_lora_adapter()` (`[src/diffusers/loaders/peft.py:85]()`) involves several key stages:

```mermaid
sequenceDiagram
    participant Pipeline as StableDiffusionLoraLoaderMixin
    participant Model as PeftAdapterMixin
    participant Fetch as _fetch_state_dict()
    participant Convert as convert_unet_state_dict_to_peft()
    participant Config as get_peft_kwargs()
    participant PEFTLib as PEFT Library

    Pipeline->>Model: load_lora_adapter(pretrained_model_name_or_path_or_dict)
    Model->>Fetch: Retrieve state dict and metadata
    Fetch-->>Model: state_dict, metadata

    alt State dict requires conversion
        Model->>Convert: convert_unet_state_dict_to_peft(state_dict)
        Convert-->>Model: converted state_dict
    end

    Model->>Config: get_peft_kwargs(rank_dict, alpha_dict, ...)
    Config-->>Model: LoraConfig parameters

    Model->>PEFTLib: inject_adapter_in_model(model, LoraConfig)
    Model->>PEFTLib: set_peft_model_state_dict(model, state_dict)
    PEFTLib-->>Model: Adapted model ready
    Model-->>Pipeline: Success
```

Sources:
[src/diffusers/loaders/peft.py:85-150](), [src/diffusers/utils/peft_utils.py:182-220]()

---

## PEFT Utilities and State Dict Mapping

The `src/diffusers/utils/peft_utils.py` module provides helper functions for configuring and manipulating PEFT models:

- `get_peft_kwargs()` (`[src/diffusers/utils/peft_utils.py:182]()`): Computes PEFT configuration keyword arguments, such as `rank_pattern` and `alpha_pattern`, handling mixed ranks and scaling factors.
- `_text_encoder_alpha_pattern_key()` (`[src/diffusers/utils/peft_utils.py:170]()`): Derives the PEFT `alpha_pattern` key from a text-encoder network alpha key (e.g. mapping `.to_q_lora.down.weight.alpha` to `.q_proj`).
- `recurse_remove_peft_layers()` (`[src/diffusers/utils/peft_utils.py:36]()`): Recursively replaces instances of `LoraLayer` or `BaseTunerLayer` (`[src/diffusers/utils/peft_utils.py:40]`) back with base layers.
- `scale_lora_layers()` (`[src/diffusers/utils/peft_utils.py:107]()`) and `unscale_lora_layers()` (`[src/diffusers/utils/peft_utils.py:127]()`): Adjusts or removes the weights given to LoRA layers dynamically.

Sources:
[src/diffusers/utils/peft_utils.py:36-184]()

---

## Advanced Features and Testing

### LoKr (LyCORIS Kronecker Product) Adapters
Through `PeftAdapterMixin`, Diffusers also supports loading Kronecker product adapters (LoKr). Testing utilities such as `LoKrTesterMixin` (`[tests/models/testing_utils/lokr.py:61]()`) validate exact Kronecker delta weights and ensure un-loading restores the base model output correctly (`[tests/models/testing_utils/lokr.py:107-131]()`).

### Hotswapping and Compilation
When models are compiled with `torch.compile`, `load_lora_adapter` supports `hotswap=True` (`[src/diffusers/loaders/peft.py:86]()`), replacing existing adapter weights in-place to avoid expensive model recompilation.

Sources:
[src/diffusers/loaders/peft.py:85-140](), [tests/models/testing_utils/lokr.py:61-139]()

---

## Appendix: Summary Diagram Bridging Natural Language to Code Entities

```mermaid
graph TD
  NLP_PEFT["PEFT Integration Concept"] --> Code_Mixin["PeftAdapterMixin (src/diffusers/loaders/peft.py)"]
  Code_Mixin --> Code_Load["load_lora_adapter()"]
  Code_Load --> Code_Utils["get_peft_kwargs() (src/diffusers/utils/peft_utils.py)"]
  Code_Utils --> Code_PeftLib["inject_adapter_in_model() (peft)"]
  Code_PeftLib --> Code_Tuner["BaseTunerLayer (peft.tuners.tuners_utils)"]
```

Sources:
[src/diffusers/loaders/peft.py:62-100](), [src/diffusers/utils/peft_utils.py:40-182]()

---

# Page: Single File Loading

# Single File Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dreambooth/README_bria_fibo2.md](examples/dreambooth/README_bria_fibo2.md)
- [examples/dreambooth/requirements_bria_fibo2.txt](examples/dreambooth/requirements_bria_fibo2.txt)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2.py)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py)
- [src/diffusers/loaders/__init__.py](src/diffusers/loaders/__init__.py)
- [src/diffusers/loaders/lora_pipeline.py](src/diffusers/loaders/lora_pipeline.py)
- [src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py](src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py)
- [tests/pipelines/marigold/test_marigold_intrinsics.py](tests/pipelines/marigold/test_marigold_intrinsics.py)

</details>



## Purpose and Scope

Single File Loading enables loading diffusion models from standalone checkpoint files (`.ckpt`, `.safetensors`, `.gguf`) rather than from the standard Diffusers directory structure with separate component files. This system automatically detects the model type, converts checkpoint state dicts from original formats to Diffusers format, and resolves configuration requirements.

For information about loading from Diffusers-format directories with `model_index.json`, see [Loading and Saving](#2.5). For checkpoint conversion between formats, see [Checkpoint Conversion](#6.3).

Sources: [src/diffusers/loaders/single_file.py:266-531](), [src/diffusers/loaders/single_file_model.py:231-531]()

---

## System Architecture

Title: Architecture Overview of Single File Loading Components
```mermaid
graph TB
    subgraph "Entry_Points"
        FSF["FromSingleFileMixin.from_single_file"]
        FOM["FromOriginalModelMixin.from_single_file"]
    end
    
    subgraph "File_Loading"
        LSF["load_single_file_checkpoint"]
        LoadState["load_state_dict"]
        SafeTensors["safetensors.torch.load_file"]
        PyTorchLoader["torch.load"]
    end
    
    subgraph "Model_Detection"
        IDM["infer_diffusers_model_type"]
        FDC["fetch_diffusers_config"]
        KeyNames["CHECKPOINT_KEY_NAMES"]
    end
    
    subgraph "Conversion"
        ConvertUNet["convert_ldm_unet_checkpoint"]
        ConvertVAE["convert_ldm_vae_checkpoint"]
        ConvertCLIP["create_diffusers_clip_model_from_ldm"]
        ConvertSD3["convert_sd3_transformer_checkpoint_to_diffusers"]
        ConvertFlux["convert_flux_transformer_checkpoint_to_diffusers"]
        ConvertWan["convert_wan_transformer_to_diffusers"]
    end
    
    subgraph "Configuration"
        DefaultPaths["DIFFUSERS_DEFAULT_PIPELINE_PATHS"]
        LoadConfig["load_config"]
    end
    
    FSF --> LSF
    FOM --> LSF
    LSF --> LoadState
    LoadState --> SafeTensors
    LoadState --> PyTorchLoader
    
    LSF --> IDM
    IDM --> KeyNames
    IDM --> FDC
    FDC --> DefaultPaths
    
    FOM --> ConvertUNet
    FOM --> ConvertVAE
    FOM --> ConvertSD3
    FOM --> ConvertFlux
    FOM --> ConvertWan
    FSF --> ConvertCLIP
    
    FDC --> LoadConfig
```

**System Components:**
- **Entry Points**: `FromSingleFileMixin` for pipelines [src/diffusers/loaders/single_file.py:266-531](), `FromOriginalModelMixin` for individual models [src/diffusers/loaders/single_file_model.py:231-531]().
- **File Loading**: Handles `.ckpt`, `.safetensors`, and `.gguf` formats via `load_single_file_checkpoint()` [src/diffusers/loaders/single_file_utils.py:453-531]().
- **Model Detection**: Inspects checkpoint keys to determine model architecture using `CHECKPOINT_KEY_NAMES` [src/diffusers/loaders/single_file_utils.py:62-157]().
- **Conversion**: Translates original checkpoint formats to Diffusers state dicts using specific mapping functions like `convert_ldm_unet_checkpoint()` [src/diffusers/loaders/single_file_model.py:88-89]() and `convert_wan_transformer_to_diffusers()` [src/diffusers/loaders/single_file_model.py:155-157]().
- **Configuration**: Resolves model configs from checkpoints or default repositories in `DIFFUSERS_DEFAULT_PIPELINE_PATHS` [src/diffusers/loaders/single_file_utils.py:159-240]().

Sources: [src/diffusers/loaders/single_file.py:266-531](), [src/diffusers/loaders/single_file_model.py:231-531](), [src/diffusers/loaders/single_file_utils.py:62-240]()

---

## Model Type Detection

The system uses a key-based detection mechanism to identify the model architecture from checkpoint contents:

Title: Model Type Detection Flow using infer_diffusers_model_type
```mermaid
graph LR
    Checkpoint["CheckpointStateDict"] --> CheckKeys["CheckForSpecificKeys"]
    CheckKeys --> KeyMatch["MatchAgainstCHECKPOINT_KEY_NAMES"]
    KeyMatch --> InferType["infer_diffusers_model_type"]
    InferType --> ModelType["ModelTypeString"]
    ModelType --> FetchConfig["FetchDefaultConfigPath"]
    
    KeyMatch --> |"xl_base"| SDXL["xl_base"]
    KeyMatch --> |"sd3"| SD3["sd3"]
    KeyMatch --> |"flux"| Flux["flux"]
    KeyMatch --> |"wan"| Wan["wan"]
    KeyMatch --> |"v2"| SD2["v2"]
    KeyMatch --> |"default"| SD1["v1"]
```

**Detection Process:**

1. **Key Inspection**: Function checks for presence of specific keys in the checkpoint state dict [src/diffusers/loaders/single_file_utils.py:583-818]().
2. **Pattern Matching**: Keys are compared against `CHECKPOINT_KEY_NAMES` dictionary mapping model types to identifying keys [src/diffusers/loaders/single_file_utils.py:62-157]().
3. **Type Inference**: `infer_diffusers_model_type()` returns a string identifier (e.g., `"xl_base"`, `"sd3"`, `"flux"`, `"wan"`) [src/diffusers/loaders/single_file_utils.py:583-818]().
4. **Config Resolution**: Type string maps to default Diffusers repository path in `DIFFUSERS_DEFAULT_PIPELINE_PATHS` [src/diffusers/loaders/single_file_utils.py:159-240]().

**Key Detection Dictionary Structure (Partial):**

| Model Type | Detection Key Examples |
|------------|----------------|
| `v2` | `model.diffusion_model.input_blocks.2.1.transformer_blocks.0.attn2.to_k.weight` [src/diffusers/loaders/single_file_utils.py:64-64]() |
| `xl_base` | `conditioner.embedders.1.model.transformer.resblocks.9.mlp.c_proj.bias` [src/diffusers/loaders/single_file_utils.py:65-65]() |
| `sd3` | `joint_blocks.0.context_block.adaLN_modulation.1.bias` [src/diffusers/loaders/single_file_utils.py:88-88]() |
| `flux` | `double_blocks.0.img_attn.norm.key_norm.scale` [src/diffusers/loaders/single_file_utils.py:107-107]() |
| `wan` | `model.diffusion_model.head.modulation` [src/diffusers/loaders/single_file_utils.py:136-136]() |
| `cosmos-1.0` | `net.x_embedder.proj.1.weight` [src/diffusers/loaders/single_file_utils.py:142-142]() |
| `ltx-video` | `model.diffusion_model.patchify_proj.weight` [src/diffusers/loaders/single_file_utils.py:111-111]() |

Sources: [src/diffusers/loaders/single_file_utils.py:62-157](), [src/diffusers/loaders/single_file_utils.py:583-818]()

---

## Pipeline Loading: FromSingleFileMixin

The `FromSingleFileMixin` provides single file loading capability for pipeline classes. It manages the full process of loading a single checkpoint file, detecting the model type, resolving configuration, and loading each component into the pipeline.

Title: Pipeline Loading Control Flow in FromSingleFileMixin
```mermaid
graph TB
    subgraph "FromSingleFileMixin_Methods"
        Input["pretrained_model_link_or_path"]
        LoadChkpt["load_single_file_checkpoint"]
        InferConfig["InferOrFetchConfig"]
        DownloadConfigs["DownloadComponentConfigs"]
        LoadComponents["LoadIndividualComponents"]
        AssemblePipe["AssemblePipeline"]
    end
    
    subgraph "Component_Loading"
        LSSM["load_single_file_sub_model"]
        CheckType["CheckComponentType"]
        UseSingleFile["UseFromSingleFile"]
        UsePretrained["UseFromPretrained"]
        CreateCLIP["create_diffusers_clip_model_from_ldm"]
        CreateT5["create_diffusers_t5_model_from_checkpoint"]
    end
    
    Input --> LoadChkpt
    LoadChkpt --> InferConfig
    InferConfig --> |"No config"| DownloadConfigs
    InferConfig --> |"Config path"| LoadComponents
    DownloadConfigs --> LoadComponents
    
    LoadComponents --> LSSM
    LSSM --> CheckType
    CheckType --> |"FromOriginalModelMixin"| UseSingleFile
    CheckType --> |"CLIP in checkpoint"| CreateCLIP
    CheckType --> |"T5 in checkpoint"| CreateT5
    CheckType --> |"Standard component"| UsePretrained
    
    UseSingleFile --> AssemblePipe
    CreateCLIP --> AssemblePipe
    CreateT5 --> AssemblePipe
    UsePretrained --> AssemblePipe
```

**Loading Flow:**

1. **Checkpoint Loading**: Loads single file checkpoint data using `load_single_file_checkpoint()` [src/diffusers/loaders/single_file.py:314-314]().
2. **Config Resolution**:
   - If no explicit config is given, infer config type from checkpoint using `fetch_diffusers_config()` [src/diffusers/loaders/single_file.py:384-390]().
   - Downloads or retrieves individual component configs from the Hub repository or local path [src/diffusers/loaders/single_file.py:406-413]().
3. **Component Processing**: Iterates over each pipeline component required by the pipeline class [src/diffusers/loaders/single_file.py:481-483]().
4. **Component Loading Strategies**:
   - For components inheriting `FromOriginalModelMixin`, calls their `from_single_file()` method [src/diffusers/loaders/single_file.py:96-113]().
   - For CLIP models embedded in the checkpoint, calls `create_diffusers_clip_model_from_ldm()` [src/diffusers/loaders/single_file.py:115-124]().
   - For T5 models embedded, calls `create_diffusers_t5_model_from_checkpoint()` [src/diffusers/loaders/single_file.py:126-134]().
   - Other components are loaded using the standard `from_pretrained()` method [src/diffusers/loaders/single_file.py:175-176]().
5. **Pipeline Assembly**: Constructs the pipeline object by combining loaded components [src/diffusers/loaders/single_file.py:527-527]().

Sources: [src/diffusers/loaders/single_file.py:273-531](), [src/diffusers/loaders/single_file.py:52-178]()

---

## Model Loading: FromOriginalModelMixin

Individual model classes support single file loading through the `FromOriginalModelMixin`. This Mixin manages loading models from single checkpoint files by handling conversion and configuration internally.

Title: Model Loading Architecture via FromOriginalModelMixin
```mermaid
graph TB
    subgraph "Model_Classes"
        UNet2D["UNet2DConditionModel"]
        VAE["AutoencoderKL"]
        ControlNet["ControlNetModel"]
        SD3Trans["SD3Transformer2DModel"]
        FluxTrans["FluxTransformer2DModel"]
        WanTrans["WanTransformer3DModel"]
    end
    
    subgraph "FromOriginalModelMixin_Logic"
        LoadCkpt["LoadCheckpoint"]
        GetMapping["RetrieveMappings"]
        ConfigPath["ResolveConfig"]
        ConvertState["ConvertStateDict"]
        CreateModel["InstantiateModel"]
        LoadWeights["LoadWeights"]
    end
    
    UNet2D -.->|"inherits"| FromOM["FromOriginalModelMixin"]
    VAE -.->|"inherits"| FromOM
    ControlNet -.->|"inherits"| FromOM
    SD3Trans -.->|"inherits"| FromOM
    FluxTrans -.->|"inherits"| FromOM
    WanTrans -.->|"inherits"| FromOM
    
    FromOM --> LoadCkpt
    LoadCkpt --> GetMapping
    GetMapping --> ConfigPath
    ConfigPath --> CreateModel
    GetMapping --> ConvertState
    ConvertState --> LoadWeights
    LoadWeights --> CreateModel
```

**Supported Model Classes (Partial List):**

| Model Class               | Checkpoint Mapping Function                           | Default Subfolder |
|---------------------------|------------------------------------------------------|-------------------|
| `UNet2DConditionModel`    | `convert_ldm_unet_checkpoint()` [src/diffusers/loaders/single_file_model.py:88-89]()      | `unet`            |
| `AutoencoderKL`           | `convert_ldm_vae_checkpoint()` [src/diffusers/loaders/single_file_model.py:96-96]()       | `vae`             |
| `ControlNetModel`         | `convert_controlnet_checkpoint()` [src/diffusers/loaders/single_file_model.py:101-101]()  | -                 |
| `SD3Transformer2DModel`   | `convert_sd3_transformer_checkpoint_to_diffusers()` [src/diffusers/loaders/single_file_model.py:105-106]() | `transformer`     |
| `FluxTransformer2DModel`  | `convert_flux_transformer_checkpoint_to_diffusers()` [src/diffusers/loaders/single_file_model.py:115-117]()    | `transformer`     |
| `WanTransformer3DModel`   | `convert_wan_transformer_to_diffusers()` [src/diffusers/loaders/single_file_model.py:163-165]()               | `transformer`     |
| `CosmosTransformer3DModel`| `convert_cosmos_transformer_checkpoint_to_diffusers()` [src/diffusers/loaders/single_file_model.py:186-188]() | `transformer`     |
| `LTXVideoTransformer3DModel` | `convert_ltx_transformer_checkpoint_to_diffusers()` [src/diffusers/loaders/single_file_model.py:127-129]() | `transformer`     |

**Loading Process:**

1. **Validation**: Checks the model class is registered in the `SINGLE_FILE_LOADABLE_CLASSES` dictionary [src/diffusers/loaders/single_file_model.py:284-290]().
2. **Checkpoint Loading**: Loads raw checkpoint with `load_single_file_checkpoint()` [src/diffusers/loaders/single_file_model.py:347-347]().
3. **Configuration**:
   - Uses `original_config` parameter if provided, invoking a config mapping function to generate a Diffusers config [src/diffusers/loaders/single_file_model.py:410-413]().
   - Otherwise fetches default config repository path inferred from checkpoint via `fetch_diffusers_config()` [src/diffusers/loaders/single_file_model.py:384-392]().
4. **Checkpoint Conversion**: Applies the model-specific conversion function to translate original checkpoint keys and tensor shapes to Diffusers format [src/diffusers/loaders/single_file_model.py:465-465]().
5. **Model Instantiation**: Creates an instance of the model with the resolved config [src/diffusers/loaders/single_file_model.py:475-485]().
6. **Weights Loading**: Loads the converted state dict into the model, handling device mapping, emptying caches, and quantization instrumentation [src/diffusers/loaders/single_file_model.py:513-524]().

Sources: [src/diffusers/loaders/single_file_model.py:83-198](), [src/diffusers/loaders/single_file_model.py:238-531]()

---

## Checkpoint Conversion System

A key subsystem of Single File Loading is the checkpoint conversion system. Different original checkpoint formats use different key names and tensor layouts that must be translated into the Diffusers state dict format before loading.

**Attention Weight Reshaping:**

- The function `conv_attn_to_linear()` converts Conv2D 1x1 attention weights commonly used in some LDM models into 2D Linear layer weights expected by Diffusers.
- It ensures tensor dimensions conform to the expected input shape for transformers.

**Example Key Mapping Highlights:**

| Model Family              | Detection Key Example                                            |
|---------------------------|------------------------------------------------------------------|
| Stable Diffusion v1       | `model.diffusion_model.output_blocks.11.0.skip_connection.weight` [src/diffusers/loaders/single_file_utils.py:63-63]() |
| SDXL Base                 | `conditioner.embedders.1.model.transformer.resblocks.9.mlp.c_proj.bias` [src/diffusers/loaders/single_file_utils.py:65-65]() |
| SD3                       | `joint_blocks.0.context_block.adaLN_modulation.1.bias` [src/diffusers/loaders/single_file_utils.py:88-88]() |
| Flux                      | `double_blocks.0.img_attn.norm.key_norm.scale` [src/diffusers/loaders/single_file_utils.py:107-107]() |
| Wan                       | `model.diffusion_model.head.modulation` [src/diffusers/loaders/single_file_utils.py:136-136]() |

These keys provide evidence to identify model type and inform how to convert checkpoint weights correctly.

Sources: [src/diffusers/loaders/single_file_utils.py:62-157](), [src/diffusers/loaders/single_file_utils.py:838-850]()

---

## Configuration Resolution

When loading from a single checkpoint, the system manages configuration in these scenarios:

- **Original Config Provided**: The loader uses the `original_config` parameter to load a legacy or original format config file (YAML/JSON) and then converts it into the Diffusers config format using mapping functions.
- **Auto-Detection**: Without original config, the loader infers the model type from the checkpoint keys via `infer_diffusers_model_type()`, then retrieves a default Diffusers config from the relevant Hugging Face repository.
- **Explicit Config Path**: If a `config` path or directory is provided, it is used directly for loading component configuration.

The `DIFFUSERS_DEFAULT_PIPELINE_PATHS` dictionary maps detected model types to canonical Diffusers config repositories:

| Detected Type | Default Diffusers Repository                           |
|---------------|-------------------------------------------------------|
| `v1`          | `stable-diffusion-v1-5/stable-diffusion-v1-5`         |
| `v2`          | `stabilityai/stable-diffusion-2-1-base`                |
| `xl_base`     | `stabilityai/stable-diffusion-xl-base-1.0`             |
| `sd3`         | `stabilityai/stable-diffusion-3-medium-diffusers`      |
| `flux`        | `black-forest-labs/FLUX.1-dev`                         |
| `wan`         | `Wan-Video/Wan2.1-T2V-14B-Diffusers`                   |

This mapping allows components to be loaded with consistent and up-to-date configuration by default.

Sources: [src/diffusers/loaders/single_file_utils.py:159-240](), [src/diffusers/loaders/single_file_model.py:376-428](), [src/diffusers/loaders/single_file.py:384-471]()

---

## Special Cases and Format Support

### URL Loading

The loading system supports loading checkpoints directly from URLs pointing to Hugging Face Hub files:

- A regular expression extracts the repository ID and filename from the URL [src/diffusers/loaders/single_file_utils.py:394-436]().
- The checkpoint file is downloaded with `_get_model_file()` and cached locally [src/diffusers/loaders/single_file_utils.py:461-464]().
- The checkpoint is then loaded from cache, enabling transparent use of URLs as single file inputs [src/diffusers/loaders/single_file_utils.py:482-482]().

This allows users to directly load checkpoints hosted online without manual download.

Sources: [src/diffusers/loaders/single_file_utils.py:394-436](), [src/diffusers/loaders/single_file_utils.py:453-491]()

---

## Usage Examples

### Loading Pipeline from Single File

```python
from diffusers import StableDiffusionPipeline
import torch

# Load a pipeline directly from a .safetensors checkpoint with fp16 dtype
pipe = StableDiffusionPipeline.from_single_file(
    "path/to/model.safetensors",
    torch_dtype=torch.float16
)
```

### Loading Individual Model

```python
from diffusers import UNet2DConditionModel

# Load UNet from checkpoint file and provide original config path for conversion
unet = UNet2DConditionModel.from_single_file(
    "path/to/checkpoint.ckpt",
    original_config="path/to/config.yaml"
)
```

Sources: [src/diffusers/loaders/single_file.py:323-343](), [src/diffusers/loaders/single_file_model.py:294-299]()

---

## Error Handling

The single file loading system includes precise error handling for common loading errors:

| Error Type       | Trigger Condition                                                   | Exception Class / Behavior               |
|------------------|--------------------------------------------------------------------|-----------------------------------------|
| Missing Component | Component weights missing in checkpoint for requested submodel    | Raises `SingleFileComponentError` [src/diffusers/loaders/single_file.py:171-173]() |
| Invalid Model    | Model class not registered in `SINGLE_FILE_LOADABLE_CLASSES`       | Raises `ValueError` [src/diffusers/loaders/single_file_model.py:284-290]()  |
| Config Conflict  | Both `config` and `original_config` arguments are provided        | Raises `ValueError` [src/diffusers/loaders/single_file_model.py:304-307]()  |
| Missing Config   | No config provided and unable to infer config from checkpoint type | Raises `ValueError` [src/diffusers/loaders/single_file.py:320-323]()        |

This ensures user errors and unsupported scenarios are reported clearly for troubleshooting.

Sources: [src/diffusers/loaders/single_file_utils.py:397-401](), [src/diffusers/loaders/single_file_model.py:304-307](), [src/diffusers/loaders/single_file.py:171-323]()

---

# Summary

The Single File Loading system in Diffusers provides an integrated mechanism to load diffusion model components from standalone checkpoint files, covering official `.ckpt` and `.safetensors` formats. It automatically detects model type by key inspection within checkpoints, applies conversion functions to translate legacy or variant checkpoint formats to the Diffusers modular format, and reconciles configuration requirements by inferring or downloading the correct config files. This design supports both entire pipeline loading via `FromSingleFileMixin` and individual model component loading via `FromOriginalModelMixin`. It significantly eases the transition from non-Diffusers checkpoint formats, enabling users to transparently load models within the Diffusers ecosystem.

Sources: [src/diffusers/loaders/single_file.py](), [src/diffusers/loaders/single_file_model.py](), [src/diffusers/loaders/single_file_utils.py]()

---

# Page: Memory and Device Management

# Memory and Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/parallel.md](docs/source/en/api/parallel.md)
- [docs/source/en/api/pipelines/helios.md](docs/source/en/api/pipelines/helios.md)
- [docs/source/en/hybrid_inference/overview.md](docs/source/en/hybrid_inference/overview.md)
- [docs/source/en/optimization/context_parallelism.md](docs/source/en/optimization/context_parallelism.md)
- [docs/source/en/optimization/data_parallelism.md](docs/source/en/optimization/data_parallelism.md)
- [docs/source/en/optimization/device_map.md](docs/source/en/optimization/device_map.md)
- [docs/source/en/optimization/memory.md](docs/source/en/optimization/memory.md)
- [docs/source/en/optimization/speed-memory-optims.md](docs/source/en/optimization/speed-memory-optims.md)
- [docs/source/en/optimization/tensor_parallelism.md](docs/source/en/optimization/tensor_parallelism.md)
- [docs/source/en/quantization/nunchaku.md](docs/source/en/quantization/nunchaku.md)
- [src/diffusers/quantizers/torchao/torchao_quantizer.py](src/diffusers/quantizers/torchao/torchao_quantizer.py)

</details>



This page documents memory and device management in Diffusers, covering techniques to efficiently run diffusion models under memory constraints and across different hardware accelerators. Topics include device placement, CPU/disk offloading, quantization (GGUF, BitsAndBytes, TorchAO, Nunchaku Lite), device mapping (`device_map`), and memory optimization strategies.

For model loading mechanisms, see [Loading and Saving](#2.5). For training-specific memory optimizations, see [Training Infrastructure](#5.5).

---

## Overview of Memory and Device Management

Diffusers provides multiple strategies for managing memory and device placement, ranging from simple device movement to sophisticated offloading and quantization techniques. These strategies enable running large models on consumer hardware and optimizing inference performance.

### Memory Management Architecture

```mermaid
graph TB
    subgraph "User Interface"
        Pipeline["DiffusionPipeline<br/>src/diffusers/pipelines/pipeline_utils.py:184"]
        Model["ModelMixin<br/>src/diffusers/models/modeling_utils.py:586"]
    end
    
    subgraph "Device Management"
        ToMethod["to() method<br/>src/diffusers/pipelines/pipeline_utils.py:372-574"]
        DeviceProperty["device property<br/>src/diffusers/pipelines/pipeline_utils.py:576-589"]
        DtypeProperty["dtype property<br/>src/diffusers/pipelines/pipeline_utils.py:591-604"]
    end
    
    subgraph "Offloading Strategies"
        SeqOffload["enable_sequential_cpu_offload<br/>AlignDevicesHook"]
        ModelOffload["enable_model_cpu_offload<br/>CpuOffload"]
        GroupOffload["enable_group_offloading<br/>src/diffusers/hooks/group_offloading.py:1-112"]
        DiskOffload["Disk Offloading<br/>ModuleGroup._offload_to_disk<br/>src/diffusers/hooks/group_offloading.py:242-256"]
    end
    
    subgraph "Quantization"
        GGUFQuant["GGUF Quantization<br/>src/diffusers/quantizers/gguf/gguf_quantizer.py"]
        BnBQuant["BitsAndBytes Quantization<br/>src/diffusers/quantizers/quantization_config.py:171-240"]
        TorchAOQuant["TorchAO Quantization<br/>src/diffusers/quantizers/torchao/torchao_quantizer.py"]
        NunchakuQuant["Nunchaku Lite Quantization<br/>docs/source/en/quantization/nunchaku.md:90-123"]
    end
    
    subgraph "Device Mapping"
        DeviceMap["_determine_device_map<br/>model_loading_utils.py:68"]
        BalancedMap["Balanced strategy"]
        CustomMap["Custom device maps"]
    end
    
    subgraph "Optimization"
        LayerwiseCast["enable_layerwise_casting<br/>src/diffusers/models/modeling_utils.py:435"]
        LowMemUsage["_LOW_CPU_MEM_USAGE_DEFAULT<br/>src/diffusers/models/modeling_utils.py:120"]
    end
    
    Pipeline --> ToMethod
    Pipeline --> SeqOffload
    Pipeline --> ModelOffload
    Model --> ToMethod
    Model --> GroupOffload
    Model --> LayerwiseCast
    
    ToMethod --> DeviceProperty
    ToMethod --> DtypeProperty
    
    GroupOffload --> DiskOffload
    
    DeviceMap --> BalancedMap
    DeviceMap --> CustomMap
    
    GGUFQuant --> LowMemUsage
    BnBQuant --> LowMemUsage
    TorchAOQuant --> LowMemUsage
    NunchakuQuant --> LowMemUsage
```

**Key Components and Device Management Flow**

This diagram shows the main entry points for memory and device management and how they relate to different strategies.

Sources: [src/diffusers/pipelines/pipeline_utils.py:184-604](), [src/diffusers/models/modeling_utils.py:120-586](), [src/diffusers/hooks/group_offloading.py:1-112](), [docs/source/en/quantization/nunchaku.md:90-123]()

---

## Device Management and Device Mapping

Device management controls where model components are placed and how they are moved between devices (CPU, CUDA, XPU, NPU, HPU, MPS, etc.).

### The `to()` Method

The primary interface for device placement is the `to()` method, available on both `DiffusionPipeline` and `ModelMixin`. It supports moving model components across devices and casts dtypes when necessary.

```mermaid
graph LR
    subgraph "to() Method Signature"
        Input["pipeline.to(device, dtype)<br/>src/diffusers/pipelines/pipeline_utils.py:372"]
    end
    
    subgraph "Validation Checks"
        CheckOffload["Check sequential offload<br/>src/diffusers/pipelines/pipeline_utils.py:442"]
        CheckDeviceMap["Check hf_device_map<br/>src/diffusers/pipelines/pipeline_utils.py:471"]
        CheckBnB["_check_bnb_status<br/>src/diffusers/pipelines/pipeline_utils.py:439"]
    end
    
    subgraph "Device-Specific Logic"
        HPUSetup["is_hpu_available<br/>src/diffusers/pipelines/pipeline_utils.py:496"]
        BnBHandling["BitsAndBytes Move<br/>src/diffusers/pipelines/pipeline_utils.py:548"]
    end
    
    subgraph "Module Iteration"
        GetModules["_get_signature_keys<br/>src/diffusers/pipelines/pipeline_utils.py:516"]
        MoveModules["module.to(device, dtype)<br/>src/diffusers/pipelines/pipeline_utils.py:521"]
    end
    
    subgraph "Warnings"
        Float16CPU["float16 on CPU warning<br/>src/diffusers/pipelines/pipeline_utils.py:561"]
    end
    
    Input --> CheckOffload
    Input --> CheckDeviceMap
    Input --> CheckBnB
    CheckOffload --> GetModules
    CheckDeviceMap --> GetModules
    CheckBnB --> HPUSetup
    CheckBnB --> BnBHandling
    HPUSetup --> GetModules
    BnBHandling --> GetModules
    GetModules --> MoveModules
    MoveModules --> Float16CPU
```

**Device Movement Flow in `to()` Method**

The method validates the target device/dtype, checks for incompatible configurations, handles device-specific setup, and moves all modules accordingly.

Sources: [src/diffusers/pipelines/pipeline_utils.py:372-574]()

### Device Mapping (`device_map`)

The `device_map` argument distributes model components or individual sub-modules across multiple GPUs, CPU, or disk [docs/source/en/optimization/memory.md:67-118](). 
- **Pipeline Level**: Strategies like `device_map="balanced"` automatically distribute pipeline components (e.g., text encoders, UNet, transformer, VAE) across available devices [docs/source/en/optimization/memory.md:69-89]().
- **Model Level**: Setting `device_map="auto"` or providing custom dictionaries assigns specific model layers (e.g., transformer blocks) across devices or offloads inactive blocks to `"cpu"` or `"disk"` [docs/source/en/optimization/memory.md:92-127]().

Sources: [src/diffusers/pipelines/pipeline_utils.py:372-604](), [docs/source/en/optimization/memory.md:67-127]()

---

## Memory Offloading Strategies

Offloading enables moving parts of a model between devices dynamically to reduce peak memory use, allowing large model inference on limited resources.

### Offloading Strategy Comparison

| Strategy                | Implementation          | Behavior                                                                   | Resource Usage          |
|-------------------------|-------------------------|----------------------------------------------------------------------------|------------------------|
| **Sequential CPU Offload** | `AlignDevicesHook`       | Moves model modules one at a time during forward pass                      | Lowest GPU memory, Slow |
| **Model CPU Offload**      | `CpuOffload`             | Offloads full large modules (e.g., UNet) after computation                 | Medium GPU memory, Fast |
| **Group Offloading**       | `GroupOffloadingConfig`  | Groups model blocks or leaves to offload batches                           | Highly configurable     |
| **Disk Offloading**        | `_offload_to_disk`       | Offloads parameters to disk in safetensors file, trades speed for low RAM   | Lowest RAM, Very Slow   |

Sources: [src/diffusers/pipelines/pipeline_utils.py:442-493](), [src/diffusers/hooks/group_offloading.py:100-256]()

### Group Offloading Implementation

Group offloading manages device placement for sets of modules grouped as "blocks" or "leaf nodes" with efficient non-blocking transfers using CUDA streams.

```mermaid
graph TB
    subgraph "Configuration"
        Config["GroupOffloadingConfig<br/>src/diffusers/hooks/group_offloading.py:100-113"]
        Type["GroupOffloadingType<br/>BLOCK_LEVEL / LEAF_LEVEL<br/>src/diffusers/hooks/group_offloading.py:94-97"]
    end
    
    subgraph "Module Grouping"
        ModuleGroup["ModuleGroup Class<br/>src/diffusers/hooks/group_offloading.py:115-175"]
        IdentifyBlocks["_identify_blocks<br/>src/diffusers/hooks/group_offloading.py:610-659"]
    end
    
    subgraph "Execution Hooks"
        PreHook["GroupOffloadingPreHook<br/>src/diffusers/hooks/group_offloading.py:370-410"]
        PostHook["GroupOffloadingPostHook<br/>src/diffusers/hooks/group_offloading.py:423-463"]
    end
    
    subgraph "Memory Operations"
        Onload["_onload_module_to_device<br/>src/diffusers/hooks/group_offloading.py:148-174"]
        Offload["_offload_module_from_device<br/>src/diffusers/hooks/group_offloading.py:175-215"]
        DiskOps["_offload_to_disk<br/>src/diffusers/hooks/group_offloading.py:242-256"]
    end
    
    Config --> Type
    IdentifyBlocks --> ModuleGroup
    ModuleGroup --> PreHook
    ModuleGroup --> PostHook
    PreHook --> Onload
    PostHook --> Offload
    Offload --> DiskOps
```

**Group Offloading Architecture**

- `GroupOffloadingConfig` defines onload/offload devices, offload types (block or leaf level), non-blocking semantics, and disk paths [src/diffusers/hooks/group_offloading.py:100-113]().
- `ModuleGroup` aggregates modules, parameters, buffers, and manages CUDA streams for background prefetching [src/diffusers/hooks/group_offloading.py:115-175]().
- Pre/post forward hooks (`GroupOffloadingPreHook` and `GroupOffloadingPostHook`) load modules to device just-in-time and offload after usage.
- Disk offloading (`_offload_to_disk`) persists parameters to safetensors on disk when RAM is constrained [src/diffusers/hooks/group_offloading.py:242-256]().

Sources: [src/diffusers/hooks/group_offloading.py:94-789](), [src/diffusers/models/modeling_utils.py:520-586]()

---

## Quantization Systems

Quantization reduces model size and memory use by lowering numeric precision of weight tensors. Diffusers supports multiple quantization backends managed through config classes.

### Quantization Backends Overview

| Backend          | Description                                          | Key Config Class                  | Main Quantizer Class                |
|------------------|------------------------------------------------------|---------------------------------|------------------------------------|
| GGUF             | LLaMA .gguf format quantization & dequant in CPU   | `GGUFQuantizationConfig`         | `GGUFDiffusersQuantizer` (gguf_quantizer.py) |
| BitsAndBytes      | 4-bit/8-bit quantization using bitsandbytes library  | `BitsAndBytesConfig` (transformers compatible) | Custom Linear Layer Replacements     |
| TorchAO          | PyTorch AO (torchao) weight-only & dynamic quant    | `TorchAoConfig`                  | `TorchAoHfQuantizer` (torchao_quantizer.py)    |
| Nunchaku Lite    | Prequantized NVFP4 / INT4 checkpoints via SVDQ       | `NunchakuLiteQuantizationConfig` | Nunchaku Quantization Runtime      |

---

### GGUF (GGML Unified Format)

- GGUF provides quantization formats for transformer-based models.
- Diffusers includes `GGUFLinear`, a custom linear layer that performs on-the-fly dequantization in the forward pass and seamlessly replaces `torch.nn.Linear` layers on loading.
- `GGUFParameter` wraps quantized tensors with meta-information.

Sources: [src/diffusers/quantizers/gguf/gguf_quantizer.py](), [src/diffusers/quantizers/gguf/utils.py]()

---

### BitsAndBytes Quantization

- Controlled via `BitsAndBytesConfig` dataclass.
- Supports 8-bit (`load_in_8bit=True`) and 4-bit (`load_in_4bit=True`) quantization with types like `"nf4"` and compute dtypes like `torch.bfloat16` [docs/source/en/optimization/speed-memory-optims.md:56-60]().
- Replaces standard linear layers with bitsandbytes custom linear layers for low-memory inference and compatibility with `torch.compile` [docs/source/en/optimization/speed-memory-optims.md:42-75]().

Sources: [src/diffusers/quantizers/quantization_config.py:171-240](), [docs/source/en/optimization/speed-memory-optims.md:42-75]()

---

### TorchAO Quantization

- Integration with PyTorch's `torchao` library provides weight-only and weight+activation quantization configs (int4, int8, float8, etc.).
- `TorchAoConfig` wraps base configs and integrates with special Tensor representations (`.qdata`, `.scale`).
- Handled via `TorchAoHfQuantizer`, supporting device offloading, group offloading, and `torch.compile` acceleration [src/diffusers/quantizers/torchao/torchao_quantizer.py]().

Sources: [src/diffusers/quantizers/torchao/torchao_quantizer.py](), [src/diffusers/hooks/group_offloading.py:38-85]()

---

### Nunchaku Lite Quantization

- Nunchaku Lite is a quantization backend for loading prequantized checkpoints (created with `diffuse-compressor`) into Diffusers pipelines [docs/source/en/quantization/nunchaku.md:14-20]().
- Uses `NunchakuLiteQuantizationConfig` defined in `config.json`, supporting `compute_dtype` and specific quantization methods like `svdq_w4a4` (`precision: nvfp4` or `int4`) and `awq_w4a16` [docs/source/en/quantization/nunchaku.md:90-123]().
- Requires optimized CUDA kernels from `rootonchair/nunchaku-lite-kernels` and setting `DIFFUSERS_TRUST_REMOTE_KERNELS=true` [docs/source/en/quantization/nunchaku.md:22-31]().
- Compatible with `torch.compile` for accelerated inference on supported NVIDIA architectures (Turing, Ampere, Ada, Blackwell) [docs/source/en/quantization/nunchaku.md:70-83, 142-149]().

Sources: [docs/source/en/quantization/nunchaku.md:14-152]()

---

## Memory Optimization Techniques

### Layerwise Casting

- Layers can be stored in low precision (e.g., float16), then cast to higher precision (e.g., float32) selectively during computation.
- Diffusers supports attaching hooks to modules via `enable_layerwise_casting` to manage precision transitions automatically [src/diffusers/models/modeling_utils.py:435]().

### Low CPU Memory Usage

- Setting `low_cpu_mem_usage=True` during loading initializes models with empty weights and loads parameters directly to the target device or splits shards via memory mapping, avoiding CPU RAM duplication [src/diffusers/models/modeling_utils.py:120]().

Sources: [src/diffusers/models/modeling_utils.py:120-435](), [src/diffusers/hooks/group_offloading.py:100-144]()

---

# Summary

Diffusers implements a comprehensive memory and device management framework involving:

- Flexible `to()` methods for device/dtype movement [src/diffusers/pipelines/pipeline_utils.py:372-574]().
- Device mapping (`device_map`) for distributing models across multiple GPUs and CPU/disk [docs/source/en/optimization/memory.md:67-127]().
- Multiple offloading strategies: sequential CPU offload, model CPU offload, group offloading with CUDA streams, and disk offload [src/diffusers/hooks/group_offloading.py:1-789]().
- Support for advanced quantization backends including GGUF, BitsAndBytes, TorchAO, and Nunchaku Lite [src/diffusers/quantizers/torchao/torchao_quantizer.py](), [docs/source/en/quantization/nunchaku.md:14-152]().
- Memory optimizations such as layerwise casting and low CPU memory usage initialization [src/diffusers/models/modeling_utils.py:120-435]().

Sources:  
[src/diffusers/pipelines/pipeline_utils.py:372-604](),  
[src/diffusers/models/modeling_utils.py:120-586](),  
[src/diffusers/hooks/group_offloading.py:1-789](),  
[src/diffusers/quantizers/gguf/gguf_quantizer.py](),  
[src/diffusers/quantizers/gguf/utils.py](),  
[src/diffusers/quantizers/quantization_config.py:171-240](),  
[src/diffusers/quantizers/torchao/torchao_quantizer.py](),  
[docs/source/en/quantization/nunchaku.md:14-152](),  
[docs/source/en/optimization/memory.md:67-127]()

---

# Page: Scheduler Deep Dive

# Scheduler Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py](examples/community/pipeline_stable_diffusion_xl_differential_img2img.py)
- [examples/community/pipeline_zero1to3.py](examples/community/pipeline_zero1to3.py)
- [src/diffusers/pipelines/README.md](src/diffusers/pipelines/README.md)
- [src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py](src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py)
- [src/diffusers/schedulers/scheduling_pndm.py](src/diffusers/schedulers/scheduling_pndm.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the scheduler system in the `diffusers` library. Schedulers control the diffusion process by managing noise schedules, timestep sequences, and the iterative denoising steps during both training and inference. This page covers scheduler architecture, common interfaces, noise schedule types, and the mathematical foundations of different sampling algorithms.

For details on specific scheduler families, see the following child pages:

- [Scheduler Base and Interface](#7.1) — Document `SchedulerMixin`, the common interface, and the scheduler compatibility system.
- [DDPM and DDIM](#7.2) — Explain the foundational DDPM and DDIM schedulers, including their forward and reverse diffusion processes.
- [Advanced Schedulers](#7.3) — Document advanced schedulers including DPM-Solver, UniPC, Euler variants, and flow matching schedulers.
- [Noise Schedules and Timesteps](#7.4) — Explain beta schedules, timestep spacing strategies, sigma transformations (Karras, exponential), flow matching, and noise addition for training.

---

## Scheduler System Architecture

The scheduler system is structured around a robust base class hierarchy designed to provide common capabilities while enabling varied scheduler behaviors for different diffusion sampling strategies.

### Core Class Hierarchy and Scheduler Families

All schedulers inherit from two foundational classes:

- `ConfigMixin` (from `diffusers.configuration_utils`): Manages configuration persistence using the `@register_to_config` decorator to store hyperparameters transparently [src/diffusers/schedulers/scheduling_pndm.py:23-24]().
- `SchedulerMixin` (from `diffusers.schedulers.scheduling_utils`): Implements common functionality such as loading from pretrained configurations, saving, and compatibility management [src/diffusers/schedulers/scheduling_pndm.py:24]().

This inheritance ensures a consistent and extensible scheduler interface across the library.

The high-level view of main scheduler classes and their organization in code is illustrated below:

**Code Entity Space: Scheduler Classes**

```mermaid
graph TB
    ConfigMixin["ConfigMixin<br/>(diffusers.configuration_utils)"]
    SchedulerMixin["SchedulerMixin<br/>(diffusers.schedulers.scheduling_utils)"]

    subgraph "Core Schedulers"
        DDPM["DDPMScheduler<br/>(scheduling_ddpm.py)"]
        DDIM["DDIMScheduler<br/>(scheduling_ddim.py)"]
        PNDM["PNDMScheduler<br/>(scheduling_pndm.py)"]
    end

    subgraph "Discrete/Karras Schedulers"
        Euler["EulerDiscreteScheduler<br/>(scheduling_euler_discrete.py)"]
        EulerA["EulerAncestralDiscreteScheduler<br/>(scheduling_euler_ancestral_discrete.py)"]
        LMS["LMSDiscreteScheduler<br/>(scheduling_lms_discrete.py)"]
    end

    subgraph "Advanced Solvers"
        DPMSolverMulti["DPMSolverMultistepScheduler<br/>(scheduling_dpmsolver_multistep.py)"]
        DPMSolverSingle["DPMSolverSinglestepScheduler<br/>(scheduling_dpmsolver_singlestep.py)"]
        UniPC["UniPCMultistepScheduler<br/>(scheduling_unipc_multistep.py)"]
        DEIS["DEISMultistepScheduler<br/>(scheduling_deis_multistep.py)"]
    end

    ConfigMixin --> SchedulerMixin
    SchedulerMixin --> DDPM
    SchedulerMixin --> DDIM
    SchedulerMixin --> PNDM
    SchedulerMixin --> Euler
    SchedulerMixin --> EulerA
    SchedulerMixin --> LMS
    SchedulerMixin --> DPMSolverMulti
    SchedulerMixin --> DPMSolverSingle
    SchedulerMixin --> UniPC
    SchedulerMixin --> DEIS
```

**Sources:**  
[src/diffusers/schedulers/scheduling_utils.py:33-49](), [src/diffusers/schedulers/scheduling_utils.py:74-93](), [src/diffusers/configuration_utils.py:88-103]()

---

## Base Classes and Common Interface

### SchedulerMixin and ConfigMixin

The core scheduler functionality stems from `SchedulerMixin` which provides:

- Loading and saving methods for scheduler configurations using the Hugging Face Hub.
- Compatibility declarations for interchangeable scheduler implementations within pipelines.
- Integration with `ConfigMixin` for configuration management (e.g., storing `num_train_timesteps`, `beta_schedule` values) [src/diffusers/schedulers/scheduling_pndm.py:80-114]().

Schedulers register constructor parameters for easy serialization and deserialization using the decorator pattern (`@register_to_config`). This allows user-facing APIs to manipulate scheduler settings transparently while ensuring all important parameters are saved in `scheduler_config.json`.

Many schedulers specify compatibility with the `KarrasDiffusionSchedulers` enum, aiding pipeline interoperability [src/diffusers/schedulers/scheduling_pndm.py:116]().

For more in-depth interface details, see the child page: [Scheduler Base and Interface](#7.1).

**Sources:**  
[src/diffusers/schedulers/scheduling_utils.py:74-153](), [src/diffusers/configuration_utils.py:143-159](), [src/diffusers/schedulers/scheduling_pndm.py:116-117](), [src/diffusers/schedulers/scheduling_ddpm.py:137-150]()

---

### The Step Interface

The scheduler's primary functional interface is its `step()` method. This method:

- Accepts the model's current output (commonly predicted noise or velocity).
- Accepts the current latent sample and timestep.
- Computes the previous sample in the diffusion chain (often denoted as \( x_{t-1} \)).
- Returns a structured output (e.g., `DDPMSchedulerOutput` or a generic `SchedulerOutput`) encapsulating the new latent and optionally the denoised predicted sample \( x_0 \) [src/diffusers/schedulers/scheduling_utils.py:61-73]().

This interface allows the scheduler to implement a denoising step for various diffusion algorithms, abstracting sampling details away from the pipeline.

**Natural Language to Code Entity Mapping: Sampling Loop**

```mermaid
graph LR
    subgraph "Inference Loop"
        LatentSample["Latent Sample (x_t)"]
        Model["UNet/Transformer<br/>__call__()"]
        SchedulerStep["Scheduler<br/>step()"]
        LatentPrevSample["Latent Sample (x_t-1)"]
    end

    subgraph "Code Entities"
        ModelOutput["model_output"]
        CurrentTimestep["timestep"]
        PrevSampleOutput["prev_sample"]
        StepOutputObj["DDPMSchedulerOutput / SchedulerOutput"]
    end

    LatentSample --> Model
    Model --> ModelOutput
    ModelOutput --> SchedulerStep
    CurrentTimestep --> SchedulerStep
    SchedulerStep --> StepOutputObj
    StepOutputObj --> PrevSampleOutput
    PrevSampleOutput --> LatentPrevSample
```

The `step()` method implementation differs per scheduler depending on the underlying sampling algorithm.

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:31-46](), [src/diffusers/schedulers/scheduling_ddpm.py:462-568](), [src/diffusers/schedulers/scheduling_ddim.py:384-514](), [src/diffusers/schedulers/scheduling_utils.py:61-73]()

---

## Scheduler Families

### Foundational Schedulers: DDPM and DDIM

- **DDPMScheduler**: Implements the original diffusion process and reverse denoising as presented in Denoising Diffusion Probabilistic Models (DDPMs). It uses a Markovian forward process with a predefined beta schedule and a corresponding reverse denoising sampler [src/diffusers/schedulers/scheduling_ddpm.py:137-181]().

- **DDIMScheduler**: Extends DDPM by allowing non-Markovian sampling, enabling deterministic and faster sampling through skipping steps while maintaining sample quality. It offers an alternative interpretation of the forward and reverse process and interacts with beta schedules similarly to DDPM [src/diffusers/schedulers/scheduling_ddim.py:139-195]().

Both schedulers compute beta schedules via discretizing a continuous function \(\alpha_{\bar{t}}\) representing the cumulative noise reduction over diffusion steps using `betas_for_alpha_bar` [src/diffusers/schedulers/scheduling_ddpm.py:48-71]().

For detailed workings, see the child page: [DDPM and DDIM](#7.2).

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:48-97](), [src/diffusers/schedulers/scheduling_ddpm.py:137-181](), [src/diffusers/schedulers/scheduling_ddim.py:139-195]()

---

### Advanced Solvers

Modern schedulers leverage numerical methods optimized for fast and accurate solving of diffusion ODEs or SDEs:

- **DPMSolverMultistepScheduler** and **DPMSolverSinglestepScheduler**: High-order solver variants offering faster sampling with fewer steps via multistep or single-step methods based on dedicated mathematical solvers for diffusion processes [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-170](), [src/diffusers/schedulers/scheduling_dpmsolver_singlestep.py:88-136]().

- **UniPCMultistepScheduler**: A recent framework providing highly efficient, training-free sampling, improving accuracy by using polynomial correction terms in the multistep method [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-170]().

- **DEISMultistepScheduler**: Implements a fast, high-order multistep solver designed for ODE-based diffusion models to achieve high fidelity with fewer function evaluations [src/diffusers/schedulers/scheduling_deis_multistep.py:86-140]().

These advanced schedulers commonly support varying algorithm and solver types, prediction modes, and thresholding techniques to optimize sampling quality and speed.

For comprehensive details, see the child page: [Advanced Schedulers](#7.3).

**Sources:**  
[src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-170](), [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-170](), [src/diffusers/schedulers/scheduling_deis_multistep.py:86-140]()

---

## Noise Schedules and Timesteps

Schedulers critically depend on noise distributions and timestep management to control how noise is added and removed during diffusion.

Key aspects include:

- **Beta Schedules:** Define stepwise noise variances, with common presets like `"linear"`, `"scaled_linear"`, and `"squaredcos_cap_v2"` (cosine schedule). These can be computed using the `betas_for_alpha_bar` function, which discretizes continuous alpha curves representing cumulative noise decay [src/diffusers/schedulers/scheduling_ddpm.py:48-71]().

- **Timestep Spacing Strategies:** Methods for selecting sub-sequences of timesteps during inference. Strategies include `"linspace"` (uniform spacing), `"leading"`, and `"trailing"`. How timesteps are spaced influences the tradeoff between inference speed and quality [src/diffusers/schedulers/scheduling_euler_discrete.py:177-180]().

- **Sigma Transformations:** Continuous noise levels ("sigmas") used in some schedulers (like Karras-based ones) transform discrete beta schedules into noise magnitudes via functions like exponential or Karras sigmas. This is crucial for certain sampling procedures and enables noise schedules adapted to the model's noise scales [src/diffusers/schedulers/scheduling_lms_discrete.py:122-125]().

- **Zero Terminal SNR Rescaling:** Some schedulers apply `rescale_zero_terminal_snr` to beta schedules to ensure the final timestep has zero signal-to-noise ratio, improving numerical stability and sampling quality, based on recent research [src/diffusers/schedulers/scheduling_ddim.py:103-136]().

For extensive explanations and implementations, see the child page: [Noise Schedules and Timesteps](#7.4).

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:48-97](), [src/diffusers/schedulers/scheduling_ddim.py:103-136](), [src/diffusers/schedulers/scheduling_lms_discrete.py:144-160](), [src/diffusers/schedulers/scheduling_euler_discrete.py:177-180]()

---

## Summary of Core Methods in Schedulers

| Method            | Role                                                                 | Primary File Reference                          |
|-------------------|----------------------------------------------------------------------|------------------------------------------------|
| `set_timesteps`   | Configures the sequence of timesteps used for sampling based on the number of inference steps | [scheduling_ddim.py:334-382]()                  |
| `scale_model_input` | Optionally scales the model input (e.g., for noise normalization)   | [scheduling_euler_discrete.py:440-457]()        |
| `step`            | Generates the previous latent sample \(x_{t-1}\) given model output and current sample | [scheduling_ddpm.py:462-568]()                   |
| `add_noise`       | Adds noise to a clean sample during training at a specified timestep | [scheduling_ddpm.py:570-610]()                   |

These methods define the interaction pattern between diffusion models and their schedulers, enabling flexible execution of diverse diffusion sampling algorithms.

**Sources:**  
[src/diffusers/schedulers/scheduling_ddpm.py:462-610](), [src/diffusers/schedulers/scheduling_ddim.py:334-382](), [src/diffusers/schedulers/scheduling_euler_discrete.py:440-457]()

---

This parent page introduces the key components and architectural layout of the scheduler system. For detailed descriptions, mathematical formulations, and code deep-dives, refer to the respective child pages listed upfront.

---

# Page: Scheduler Base and Interface

# Scheduler Base and Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py](examples/community/pipeline_stable_diffusion_xl_differential_img2img.py)
- [examples/community/pipeline_zero1to3.py](examples/community/pipeline_zero1to3.py)
- [src/diffusers/pipelines/README.md](src/diffusers/pipelines/README.md)
- [src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py](src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py)
- [src/diffusers/schedulers/scheduling_pndm.py](src/diffusers/schedulers/scheduling_pndm.py)

</details>



This document covers the base classes, interfaces, and common patterns that all schedulers in the Diffusers library share. It explains the `SchedulerMixin` base class, standard interface methods (`set_timesteps`, `scale_model_input`, `step`, `add_noise`), configuration management, and how schedulers integrate with pipelines.

For detailed information about specific scheduler implementations and their mathematical formulations, see [DDPM and DDIM](#7.2) and [Advanced Schedulers](#7.3). For noise schedule configuration details, see [Noise Schedules and Timesteps](#7.4).

---

## Scheduler Architecture Overview

All schedulers in Diffusers inherit from two base classes: `SchedulerMixin` and `ConfigMixin`. This dual inheritance provides both scheduler-specific functionality (loading/saving, compatibility checks) and configuration management (parameter storage, serialization).

### Class Hierarchy and Relationships

The following diagram maps the logical components of the scheduler system to their corresponding code entities:

```mermaid
graph TB
    subgraph "Base Classes"
        SchedulerMixin["SchedulerMixin<br/>(scheduling_utils.py:79-152)"]
        ConfigMixin["ConfigMixin<br/>(configuration_utils.py:87-173)"]
    end
    
    subgraph "Concrete Scheduler Classes"
        DDPMScheduler["DDPMScheduler<br/>(scheduling_ddpm.py:137-669)"]
        DDIMScheduler["DDIMScheduler<br/>(scheduling_ddim.py:139-596)"]
        PNDMScheduler["PNDMScheduler<br/>(scheduling_pndm.py:80-150)"]
        EulerDiscreteScheduler["EulerDiscreteScheduler<br/>(scheduling_euler_discrete.py:143-907)"]
        DPMSolverMultistepScheduler["DPMSolverMultistepScheduler<br/>(scheduling_dpmsolver_multistep.py:123-1354)"]
    end
    
    subgraph "Required Interface Methods"
        set_timesteps["set_timesteps(num_inference_steps, device)"]
        scale_model_input["scale_model_input(sample, timestep)"]
        step["step(model_output, timestep, sample)"]
        add_noise["add_noise(original_samples, noise, timesteps)"]
    end
    
    SchedulerMixin --> DDPMScheduler
    SchedulerMixin --> DDIMScheduler
    SchedulerMixin --> PNDMScheduler
    SchedulerMixin --> EulerDiscreteScheduler
    SchedulerMixin --> DPMSolverMultistepScheduler
    
    ConfigMixin --> DDPMScheduler
    ConfigMixin --> DDIMScheduler
    ConfigMixin --> PNDMScheduler
    ConfigMixin --> EulerDiscreteScheduler
    ConfigMixin --> DPMSolverMultistepScheduler
    
    PNDMScheduler -.implements.-> set_timesteps
    PNDMScheduler -.implements.-> scale_model_input
    PNDMScheduler -.implements.-> step
    PNDMScheduler -.implements.-> add_noise
```

Sources: [src/diffusers/schedulers/scheduling_utils.py:79-152](), [src/diffusers/schedulers/scheduling_pndm.py:80-150](), [src/diffusers/configuration_utils.py:87-173]()

---

## SchedulerMixin Base Class

The `SchedulerMixin` class provides foundational functionality shared by all schedulers. It handles serialization, deserialization, and compatibility management between different scheduler implementations.

### Key Attributes

| Attribute        | Type           | Description                                                                          |
|------------------|----------------|--------------------------------------------------------------------------------------|
| `config_name`    | `str`          | Filename for scheduler configuration file (`"scheduler_config.json"`).              |
| `_compatibles`   | `List[str]`    | List of compatible scheduler class names to enable flexible loading/swapping.       |
| `has_compatibles`| `bool`         | Whether compatibility checking is enabled (typically `True`).                       |

### Loading and Saving

- `SchedulerMixin.from_pretrained()` loads a scheduler from a pretrained configuration (local or Hub).
- This method supports arguments for cache control, subfolder selection, and unused keyword arguments.
- Internally it uses `from_config` and `load_config` utilities to instantiate the scheduler.
- This supports loading any compatible scheduler indicated by `_compatibles`.

### Compatibility System

Schedulers declare compatibility to allow switching between schedulers with shared noise schedule assumptions. This is done via the `_compatibles` class attribute, typically populated from the `KarrasDiffusionSchedulers` enum.

Example:

```python
class PNDMScheduler(SchedulerMixin, ConfigMixin):
    _compatibles = [e.name for e in KarrasDiffusionSchedulers]
```

This design allows pipelines to seamlessly switch schedulers or validate configuration parameters upon initialization (e.g., checking `steps_offset` or `clip_sample` as observed in [examples/community/pipeline_zero1to3.py:111-137]()).

Sources: [src/diffusers/schedulers/scheduling_utils.py:34-52](), [src/diffusers/schedulers/scheduling_pndm.py:116-117](), [examples/community/pipeline_zero1to3.py:111-137]()

---

## Standard Interface Methods

All schedulers implement a consistent interface to interact with pipelines. The main methods are:

- `set_timesteps(num_inference_steps, device=None)`: To configure the discrete timesteps for sampling.
- `scale_model_input(sample, timestep)`: Optionally scales the input sample before passing to the model.
- `step(model_output, timestep, sample, ...)`: Computes the denoised sample for the previous timestep.
- `add_noise(original_samples, noise, timesteps)`: Adds noise to samples following the forward diffusion process.

### Denoising Loop Integration

This diagram maps the scheduler methods to typical diffusion pipeline inference loop steps:

```mermaid
graph LR
    subgraph "Pipeline Inference Loop"
        Init["1. Initialize Latents<br/>randn_tensor"]
        SetT["2. scheduler.set_timesteps()"]
        Loop["3. For t in scheduler.timesteps:"]
        Scale["4. scheduler.scale_model_input(sample, t)"]
        Model["5. model(sample, t)"]
        Step["6. scheduler.step(model_output, t, sample)"]
        Done["7. Final Latent Sample"]
    end
    
    Init --> SetT
    SetT --> Loop
    Loop --> Scale
    Scale --> Model
    Model --> Step
    Step --> Loop
    Loop --> Done
```

Sources: [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:117-158](), [src/diffusers/schedulers/scheduling_pndm.py:80-150]()

---

### `set_timesteps`

- Configures the discrete time steps (`self.timesteps`) for the denoising process.
- Supports different `timestep_spacing` options (e.g., `"linspace"`, `"leading"`, `"trailing"`).
- Handles mapping from the full training timestep set to the inference steps.
- Must be called prior to the inference loop.

Sources: [src/diffusers/schedulers/scheduling_pndm.py:109-114]()

---

### `scale_model_input`

- Defines how to preprocess the input noisy sample before feeding it into the model.
- For many schedulers, this is a no-op and returns the sample unmodified.
- For others, especially sigma-based schedulers, this scales the sample by factors dependent on timestep or noise level.

Sources: [src/diffusers/schedulers/scheduling_utils.py:79-152]()

---

### `step`

`step` is the core denoising function:

1. Takes current model output, current timestep, and current sample.
2. Converts the model output to predict the original clean sample (`x_0`) or noise depending on `prediction_type`.
3. Uses the scheduler's noise schedule (`alphas`, `betas`) to compute the mean and variance of the posterior distribution for the previous timestep.
4. Optionally performs dynamic thresholding for numerical stability.
5. Returns the previous timestep sample (`prev_sample`), usually wrapped in a `SchedulerOutput` dataclass.

The schematic flow for `step`:

```mermaid
graph TB
    Input["Input:<br/>model_output, timestep, sample"]
    GetAlphas["Get alpha_t, alpha_{t-1}<br/>from self.alphas_cumprod"]
    ConvertPred["Convert model_output to x_0<br/>based on prediction_type"]
    Threshold["Optional: Dynamic thresholding"]
    ComputeMean["Compute mean mu_t"]
    ComputeVar["Compute variance sigma_t"]
    AddNoise["Add noise:<br/>x_{t-1} = mu_t + sigma_t * noise"]
    Output["Output:<br/>SchedulerOutput(prev_sample)"]
    
    Input --> GetAlphas --> ConvertPred --> Threshold --> ComputeMean --> ComputeVar --> AddNoise --> Output
```

Sources: [src/diffusers/schedulers/scheduling_utils.py:24-25](), [src/diffusers/schedulers/scheduling_pndm.py:80-150]()

---

### `add_noise`

- Performs the forward diffusion process: adds noise to clean samples per the noise schedule.
- Usually called during training data preparation or noisy sample generation.
- Implements the formula: `noisy_sample = sqrt(alpha_prod) * original_sample + sqrt(1 - alpha_prod) * noise`.

Sources: [src/diffusers/schedulers/scheduling_pndm.py:80-150]()

---

## Configuration Management

Schedulers leverage the `ConfigMixin` system to manage and serialize configuration parameters.

- The `@register_to_config` decorator on a scheduler's `__init__` automatically records the constructor parameters.
- Configuration is stored in a `FrozenDict` accessible via `scheduler.config`.
- Supports saving and loading via JSON config files (`scheduler_config.json`).
- Enables reproducibility and switching between schedulers or their variants.

Sources: [src/diffusers/configuration_utils.py:87-173](), [src/diffusers/schedulers/scheduling_pndm.py:119-132]()

---

### Noise Schedule Initialization Pattern

Almost all schedulers calculate their noise schedules (`betas`, `alphas`, `alphas_cumprod`) at initialization, controlled by parameters like `num_train_timesteps`, `beta_start`, `beta_end`, and the chosen `beta_schedule`.

Common beta schedules include:

- **Linear**: linearly spaced between `beta_start` and `beta_end`.
- **Scaled Linear**: linear in sqrt-space, squared afterwards for smoother interpolation.
- **Squared Cosine (squaredcos_cap_v2)**: based on a cosine function for the cumulative noise schedule.

The following flow captures this schedule initialization:

```mermaid
graph LR
    BetaSchedule["beta_schedule param"] -->|linear| Linear["torch.linspace(beta_start, beta_end)"]
    BetaSchedule -->|scaled_linear| ScaledLinear["torch.linspace(sqrt(beta_start), sqrt(beta_end))^2"]
    BetaSchedule -->|squaredcos_cap_v2| Cosine["betas_for_alpha_bar() function"]
    
    Linear --> Betas["self.betas"]
    ScaledLinear --> Betas
    Cosine --> Betas
    
    Betas --> Alphas["self.alphas = 1 - betas"]
    Alphas --> Cumprod["self.alphas_cumprod = torch.cumprod(alphas)"]
```

Sources: [src/diffusers/schedulers/scheduling_pndm.py:28-77,133-150]()

---

## Structured Output Types

Schedulers return information from their `step` functions in structured dataclasses derived from `BaseOutput`. This enables standardized access to the key output elements.

| SchedulerOutput Type         | File                            | Fields                                  |
|-----------------------------|--------------------------------|-----------------------------------------|
| `SchedulerOutput`            | `scheduling_utils.py`           | `prev_sample`                           |
| `DDPMSchedulerOutput`        | `scheduling_ddpm.py`            | `prev_sample`, `pred_original_sample`  |
| `DDIMSchedulerOutput`        | `scheduling_ddim.py`            | `prev_sample`, `pred_original_sample`  |

Sources: [src/diffusers/schedulers/scheduling_utils.py:24-25]()

---

## Summary Diagram: Natural Language to Code Entities

This sequence diagram maps the natural language scheduler interface to code entities and files.

```mermaid
sequenceDiagram
    participant User as "User/Pipeline"
    participant Scheduler as "SchedulerMixin Instance"
    participant Concrete as "PNDMScheduler<br/>(scheduling_pndm.py)"
    participant Config as "ConfigMixin"

    User->>Scheduler: call set_timesteps(num_inference_steps)
    Scheduler->>Concrete: implements set_timesteps(num_inference_steps)
    Concrete-->>Scheduler: updates self.timesteps

    User->>Scheduler: call scale_model_input(sample, timestep)
    Scheduler->>Concrete: implements scale_model_input(sample, timestep)
    Concrete-->>Scheduler: returns scaled sample

    User->>Scheduler: call step(model_output, timestep, sample)
    Scheduler->>Concrete: implements step(...)
    Concrete->>Concrete: perform denoising computations
    Concrete-->>Scheduler: returns SchedulerOutput(prev_sample)

    User->>Scheduler: optionally call add_noise(original_samples, noise, timesteps)
    Scheduler->>Concrete: implements add_noise(...)
    Concrete-->>Scheduler: returns noisy samples

    User->>Config: accesses scheduler.config for parameters
    Config-->>User: returns configuration dict (FrozenDict)
```

Sources: [src/diffusers/schedulers/scheduling_utils.py:79-152](), [src/diffusers/schedulers/scheduling_pndm.py:80-150](), [src/diffusers/configuration_utils.py:87-173]()

---

## References and Sources

- Base scheduler utilities and mixin: [src/diffusers/schedulers/scheduling_utils.py:79-152]()
- PNDM Scheduler and beta schedule helpers: [src/diffusers/schedulers/scheduling_pndm.py:28-150]()
- ConfigMixin and configuration utilities: [src/diffusers/configuration_utils.py:87-173]()
- Pipeline utility integration for schedulers: [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:117-158]()

---

# Page: DDPM and DDIM

# DDPM and DDIM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py](examples/community/pipeline_stable_diffusion_xl_differential_img2img.py)
- [examples/community/pipeline_zero1to3.py](examples/community/pipeline_zero1to3.py)
- [src/diffusers/pipelines/README.md](src/diffusers/pipelines/README.md)
- [src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py](src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py)
- [src/diffusers/schedulers/scheduling_pndm.py](src/diffusers/schedulers/scheduling_pndm.py)

</details>



## Purpose and Scope

This document covers the foundational schedulers `DDPMScheduler` and `DDIMScheduler`, which implement the original diffusion probabilistic models. These schedulers form the basis for most other schedulers in the Diffusers library.

**Key Topics:**
- DDPM (Denoising Diffusion Probabilistic Models) - stochastic Markovian sampling `[src/diffusers/schedulers/scheduling_ddpm.py:137-254]()`
- DDIM (Denoising Diffusion Implicit Models) - deterministic non-Markovian sampling `[src/diffusers/schedulers/scheduling_ddim.py:139-229]()`
- Shared beta scheduling functions: `betas_for_alpha_bar()`, `rescale_zero_terminal_snr()` `[src/diffusers/schedulers/scheduling_ddpm.py:48-134]()`
- Forward process: `add_noise()`, `get_velocity()` `[src/diffusers/schedulers/scheduling_ddpm.py:535-609]()`
- Reverse process: `step()` with variance computation `[src/diffusers/schedulers/scheduling_ddpm.py:462-568]()`

**Related Pages:**
- Advanced schedulers (DPM-Solver, UniPC, Euler): see page 7.3
- Noise schedules and timestep strategies: see page 7.4
- Scheduler base classes and interface: see page 7.1

---

## Mathematical Foundation

Both DDPM and DDIM are based on the diffusion probabilistic model framework, which consists of a forward diffusion process that gradually adds noise to data and a learned reverse denoising process for image generation.

### Forward Diffusion Process

The forward (noising) process for timestep \(t\) is modeled as a Gaussian transition:

\[
q(x_t | x_{t-1}) = \mathcal{N}(x_t; \sqrt{1-\beta_t} x_{t-1}, \beta_t I)
\]

The marginal distribution at timestep \(t\) conditioned on clean data \(x_0\) is:

\[
q(x_t | x_0) = \mathcal{N}(x_t; \sqrt{\bar{\alpha}_t} x_0, (1-\bar{\alpha}_t) I)
\]

where \(\bar{\alpha}_t = \prod_{s=1}^t (1-\beta_s)\) is the cumulative product of \(\alpha\) values.

The noise \(\epsilon\) added at each step is standard Gaussian:

\[
x_t = \sqrt{\bar{\alpha}_t} x_0 + \sqrt{1-\bar{\alpha}_t} \epsilon
\]

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:228-229]()`

### Beta Schedules

Diffusion noise schedules define the sequence of \(\beta_t\) controlling the noise variance at each step. Supported schedules include linear, scaled linear, cosine, and sigmoid.

```mermaid
graph LR
    subgraph "Beta Schedule Types"
        Linear["Linear\nβ_start → β_end"]
        ScaledLinear["Scaled Linear\n√β_start → √β_end"]
        Cosine["Cosine (squaredcos_cap_v2)\nBased on alpha_bar function"]
        Sigmoid["Sigmoid\nApplied to linear space"]
    end
    
    subgraph "Common Parameters"
        NumSteps["num_train_timesteps\nDefault: 1000"]
        BetaStart["beta_start\nDefault: 0.0001"]
        BetaEnd["beta_end\nDefault: 0.02"]
    end
    
    NumSteps --> Linear
    BetaStart --> Linear
    BetaEnd --> Linear
    NumSteps --> ScaledLinear
    BetaStart --> ScaledLinear
    BetaEnd --> ScaledLinear
    NumSteps --> Cosine
    NumSteps --> Sigmoid
    BetaStart --> Sigmoid
    BetaEnd --> Sigmoid
    
    Linear --> Betas["self.betas tensor"]
    ScaledLinear --> Betas
    Cosine --> Betas
    Sigmoid --> Betas
    
    Betas --> Alphas["self.alphas = 1 - betas"]
    Alphas --> AlphasCumprod["self.alphas_cumprod = torch.cumprod(alphas)"]
```

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:48-91]()`, `[src/diffusers/schedulers/scheduling_ddim.py:51-94]()`

---

## DDPMScheduler Implementation

### Class Structure and Initialization

The `DDPMScheduler` class inherits the basic scheduler interface and configuration system. It encapsulates noise schedule parameters and inference state.

```mermaid
graph TB
    subgraph "DDPMScheduler"
        Class["class DDPMScheduler\n(SchedulerMixin, ConfigMixin)"]
        Init["__init__()\n@register_to_config"]
    end
    
    subgraph "Config Parameters"
        NumTrain["num_train_timesteps: int = 1000"]
        BetaStart["beta_start: float = 0.0001"]
        BetaEnd["beta_end: float = 0.02"]
        BetaSchedule["beta_schedule:\nlinear | scaled_linear |\nsquaredcos_cap_v2 | sigmoid"]
        VarType["variance_type:\nfixed_small | fixed_small_log |\nfixed_large | fixed_large_log |\nlearned | learned_range"]
        PredType["prediction_type:\nepsilon | sample | v_prediction"]
        ClipSample["clip_sample: bool = True"]
        Threshold["thresholding: bool = False"]
        TimestepSpace["timestep_spacing:\nlinspace | leading | trailing"]
        ZeroSNR["rescale_betas_zero_snr:\nbool = False"]
    end
    
    subgraph "Instance Attributes"
        Betas["self.betas: Tensor"]
        Alphas["self.alphas: Tensor"]
        AlphasCumprod["self.alphas_cumprod: Tensor"]
        One["self.one: Tensor(1.0)"]
        InitSigma["self.init_noise_sigma = 1.0"]
        Timesteps["self.timesteps: Tensor"]
        NumInference["self.num_inference_steps: int"]
        CustomTimesteps["self.custom_timesteps: bool"]
    end
    
    Init --> NumTrain
    Init --> BetaStart
    Init --> BetaEnd
    Init --> BetaSchedule
    Init --> VarType
    Init --> PredType
    Init --> ClipSample
    Init --> Threshold
    Init --> TimestepSpace
    Init --> ZeroSNR
    
    BetaSchedule --> Betas
    Betas --> Alphas
    Alphas --> AlphasCumprod
    Init --> One
    Init --> InitSigma
    Init --> Timesteps
    Init --> NumInference
    Init --> CustomTimesteps
```

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:137-254]()`

### Variance Computation

DDPM uses stochastic reverse diffusion. The variance for noise addition in each step is calculated in `_get_variance()`. The scheduler supports multiple `variance_type` modes:

| Variance Type      | Formula / Description                                  | Use Case                                 |
|--------------------|-------------------------------------------------------|------------------------------------------|
| `fixed_small`      | \(\frac{1-\bar{\alpha}_{t-1}}{1-\bar{\alpha}_t} \beta_t\) | Default, numerical stability              |
| `fixed_small_log`  | \(\exp(0.5 \log(\text{variance}))\)                   | Used in RL-Diffuser                       |
| `fixed_large`      | \(\beta_t\)                                           | Larger noise injection                    |
| `fixed_large_log`  | \(\log(\beta_t)\)                                     | Glide implementation                      |
| `learned`          | Model directly predicts variance                       | For learned variance                      |
| `learned_range`    | Interpolates log variance between min and max         | Learned mixing weights                    |

```mermaid
graph TD
    Input["_get_variance(t, predicted_variance, variance_type)"]
    
    GetPrevT["prev_t = previous_timestep(t)"]
    
    ComputeAlphas["alpha_prod_t = alphas_cumprod[t]\nalpha_prod_t_prev = alphas_cumprod[prev_t]\ncurrent_beta_t = 1 - alpha_prod_t / alpha_prod_t_prev"]
    
    BaseVariance["variance = (1 - alpha_prod_t_prev) /\n(1 - alpha_prod_t) * current_beta_t\nvariance = clamp(variance, min=1e-20)"]
    
    CheckType{"variance_type?"}
    
    FixedSmall["variance (no change)"]
    FixedSmallLog["torch.exp(0.5 * torch.log(variance))"]
    FixedLarge["variance = current_beta_t"]
    FixedLargeLog["variance = torch.log(current_beta_t)"]
    Learned["return predicted_variance"]
    LearnedRange["min_log = log(variance)\nmax_log = log(current_beta_t)\nfrac = (predicted_variance + 1) / 2\nvariance = frac * max_log + (1-frac) * min_log"]
    
    Output["return variance"]
    
    Input --> GetPrevT
    GetPrevT --> ComputeAlphas
    ComputeAlphas --> BaseVariance
    BaseVariance --> CheckType
    
    CheckType -->|"fixed_small"| FixedSmall
    CheckType -->|"fixed_small_log"| FixedSmallLog
    CheckType -->|"fixed_large"| FixedLarge
    CheckType -->|"fixed_large_log"| FixedLargeLog
    CheckType -->|"learned"| Learned
    CheckType -->|"learned_range"| LearnedRange
    
    FixedSmall --> Output
    FixedSmallLog --> Output
    FixedLarge --> Output
    FixedLargeLog --> Output
    Learned --> Output
    LearnedRange --> Output
```

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:348-417]()`

### Core DDPM Step Function

The main reverse denoising step performs:
1. Predict \(x_0\) from model output according to `prediction_type`.
2. Clip or threshold \(x_0\) for numerical stability/dynamic thresholding.
3. Compute the mean of \(x_{t-1}\) as a linear combination of predicted \(x_0\) and noisy input \(x_t\).
4. Add noise with computed variance if timestep > 0.

```mermaid
sequenceDiagram
    participant Pipeline
    participant step["DDPMScheduler.step()"]
    participant helpers["Helper Methods"]
    
    Pipeline->>step: step(model_output, timestep, sample, generator)
    
    Note over step: 1. Get previous timestep
    step->>helpers: previous_timestep(t)
    helpers->>step: prev_t
    
    Note over step: 2. Compute alpha products
    step->>step: alpha_prod_t = alphas_cumprod[t]
    step->>step: alpha_prod_t_prev = alphas_cumprod[prev_t]
    
    Note over step: 3. Predict x_0 based on prediction_type
    alt config.prediction_type == "epsilon"
        step->>step: pred_original_sample = (sample - √(1-ᾱ_t) * model_output) / √ᾱ_t
    else config.prediction_type == "sample"
        step->>step: pred_original_sample = model_output
    else config.prediction_type == "v_prediction"
        step->>step: pred_original_sample = √ᾱ_t * sample - √(1-ᾱ_t) * model_output
    end
    
    Note over step: 4. Clip or threshold pred_original_sample
    alt config.thresholding == True
        step->>helpers: _threshold_sample(pred_original_sample)
        helpers->>step: thresholded x_0
    else config.clip_sample == True
        step->>step: Clamp pred_original_sample between ±clip_sample_range
    end
    
    Note over step: 5. Compute mean of prev sample
    step->>step: Compute coefficients
    step->>step: pred_prev_sample = coeff_0 * pred_original_sample + coeff_1 * sample
    
    Note over step: 6. Add variance noise if t > 0
    alt t > 0
        step->>helpers: _get_variance(t, predicted_variance)
        helpers->>step: variance
        step->>step: prev_sample += √variance * noise
    end
    
    step->>Pipeline: DDPMSchedulerOutput(
    prev_sample=pred_prev_sample,
    pred_original_sample=pred_original_sample
    )
```

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:462-568]()`

---

## DDIMScheduler Implementation

### Key Differences: Non-Markovian Forward Process & Deterministic Sampling

`DDIMScheduler` extends the DDPM formulation by enabling a non-Markovian diffusion process that allows deterministic sampling via the \(\eta\) parameter:
- \(\eta = 0\): fully deterministic DDIM sampling
- \(\eta = 1\): recovers stochastic DDPM sampling
- \(0 < \eta < 1\): interpolates between deterministic and stochastic processes

Sources: `[src/diffusers/schedulers/scheduling_ddim.py:139-181]()`

### DDIMScheduler Configuration

```mermaid
graph TB
    subgraph "DDIMScheduler Unique Parameters"
        Eta["eta: float\nControls stochasticity\n(passed to step())"]
        SetAlphaOne["set_alpha_to_one: bool = True\nAlpha for final step"]
        UseClipped["use_clipped_model_output: bool = False\nRecompute ε from clipped x_0"]
    end
    
    subgraph "Shared Parameters"
        NumTrain["num_train_timesteps: int = 1000"]
        BetaConfig["beta_start, beta_end, beta_schedule"]
        PredType["prediction_type: str = 'epsilon'"]
        Threshold["thresholding, clip_sample"]
        TimestepSpace["timestep_spacing: str = 'leading'"]
        ZeroSNR["rescale_betas_zero_snr: bool = False"]
    end
    
    subgraph "DDIM-Specific State"
        FinalAlpha["self.final_alpha_cumprod\n= 1.0 or alphas_cumprod[0]"]
    end
    
    SetAlphaOne --> FinalAlpha
```

Sources: `[src/diffusers/schedulers/scheduling_ddim.py:186-229]()`

---

## Shared Components and Utilities

### Beta Schedule Functions

Both DDPM and DDIM share the `betas_for_alpha_bar()` function, creating noise schedules from a continuous alpha-bar function \(\bar{\alpha}(t)\).

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:48-97]()`, `[src/diffusers/schedulers/scheduling_ddim.py:51-94]()`

### Zero Terminal SNR Rescaling

`rescale_zero_terminal_snr()` rescales betas to ensure zero final signal-to-noise ratio in the schedule.

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py:101-134]()`, `[src/diffusers/schedulers/scheduling_ddim.py:103-136]()`

---

## Mapping Natural Language to Code Entities

```mermaid
graph LR
  NL["Natural Language Concepts"] -->|Implemented by| DDPM["DDPMScheduler (scheduling_ddpm.py)"]
  NL -->|Implemented by| DDIM["DDIMScheduler (scheduling_ddim.py)"]

  DDPM -->|Callable Step| DDPM_step["step()"]
  DDPM -->|Parameters| DDPM_config["Config Parameters: beta_start, beta_end, beta_schedule, prediction_type, variance_type"]
  DDPM -->|Utilities| DDPM_utils["betas_for_alpha_bar(), rescale_zero_terminal_snr()"]

  DDIM -->|Callable Step| DDIM_step["step()"]
  DDIM -->|Parameters| DDIM_config["Config Parameters + eta, set_alpha_to_one"]
  DDIM -->|Utilities| DDIM_utils["betas_for_alpha_bar(), rescale_zero_terminal_snr()"]

  DDPM_step -->|Forward Process| AddNoise["add_noise()"]
  DDIM_step -->|Forward Process| AddNoise

  AddNoise -->|Based on| Alphas["alphas_cumprod tensor"]

  DDPM_step -->|Variance| VarComputation["_get_variance()"]

  DDPM_config ---|shares with| DDIM_config
```

Sources: `[src/diffusers/schedulers/scheduling_ddpm.py]()`, `[src/diffusers/schedulers/scheduling_ddim.py]()`

---

## Mapping Pipeline Integration

Both schedulers integrate into pipelines such as `DDPMPipeline` and DDIM equivalents.

```mermaid
graph TD
    NL["User Request: Generate Image"] --> Pipeline["DDPMPipeline (pipeline_ddpm.py)"]
    Pipeline --> Scheduler["Scheduler (DDPMScheduler or DDIMScheduler)"]
    Scheduler --> UNet["UNet2DModel (unet.py)"]

    Pipeline -->|set_timesteps()| Scheduler
    Pipeline -->|step()| Scheduler
    Pipeline -->|predict noise| UNet
    Scheduler -->|add_noise(), get_velocity()| InternalUtils["Internal methods"]

    Scheduler -->|outputs| Pipeline
```

Sources: `[src/diffusers/pipelines/ddpm/pipeline_ddpm.py:33-145]()`, `[src/diffusers/schedulers/scheduling_ddpm.py]()`, `[src/diffusers/schedulers/scheduling_ddim.py]()`

---

# Page: Advanced Schedulers

# Advanced Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoderkl.md](docs/source/en/api/models/autoencoderkl.md)
- [docs/source/en/api/models/bria_transformer.md](docs/source/en/api/models/bria_transformer.md)
- [docs/source/en/api/models/ltx2_diffusion_decoder.md](docs/source/en/api/models/ltx2_diffusion_decoder.md)
- [docs/source/en/api/pipelines/bria_3_2.md](docs/source/en/api/pipelines/bria_3_2.md)
- [docs/source/en/api/pipelines/controlnet_sdxl.md](docs/source/en/api/pipelines/controlnet_sdxl.md)
- [docs/source/en/api/pipelines/cosmos3.md](docs/source/en/api/pipelines/cosmos3.md)
- [docs/source/en/api/pipelines/flux3.md](docs/source/en/api/pipelines/flux3.md)
- [docs/source/en/api/pipelines/minimax_h3_image.md](docs/source/en/api/pipelines/minimax_h3_image.md)
- [docs/source/en/api/pipelines/prx.md](docs/source/en/api/pipelines/prx.md)
- [docs/source/en/api/pipelines/sana_video.md](docs/source/en/api/pipelines/sana_video.md)
- [docs/source/en/api/pipelines/stable_diffusion/overview.md](docs/source/en/api/pipelines/stable_diffusion/overview.md)

</details>



This page documents advanced schedulers that extend beyond the foundational DDPM and DDIM schedulers. These schedulers offer higher-order solvers, enhanced noise schedules, and other optimizations that accelerate inference and improve sample quality.

**Scope**: This page covers advanced schedulers including DPM-Solver variants, UniPC multistep, Euler-based methods, the EDM Euler scheduler, Linear Consistency Models (LCM/TCD), and Flow Matching schedulers. For foundational material, see [Scheduler Base and Interface](7.1) and [DDPM and DDIM](7.2). For noise schedule details, see [Noise Schedules and Timesteps](7.4).

---

## Overview of Advanced Schedulers

Advanced schedulers typically improve over DDPM/DDIM by incorporating:

- **High-order ODE/SDE solvers:** Reduce the number of sampling steps by leveraging multistep numerical methods.
- **Specialized noise schedules:** Support for Karras, exponential, beta, and flow matching sigma transformations.
- **Multistep methods with state history:** Use multiple past model outputs for better integration accuracy.
- **Stochastic sampling components:** Variants add controlled noise to enhance diversity.
- **Innovative algorithms:** Variants like dpmsolver++, sde-dpmsolver++, and unified predictor-corrector methods.

All advanced schedulers subclass `SchedulerMixin` and `ConfigMixin` for uniform interface support such as `set_timesteps()`, `step()`, and `scale_model_input()` [src/diffusers/schedulers/scheduling_utils.py:1-100]().

### Taxonomy of Advanced Schedulers

```mermaid
graph TB
  Base["SchedulerMixin + ConfigMixin"]

  subgraph "High-Order ODE Solvers"
    DPMMulti["DPMSolverMultistepScheduler"]
    DPMSingle["DPMSolverSinglestepScheduler"]
    UniPC["UniPCMultistepScheduler"]
    DEIS["DEISMultistepScheduler"]
  end

  subgraph "Euler-Based Methods"
    Euler["EulerDiscreteScheduler"]
    EulerAnc["EulerAncestralDiscreteScheduler"]
    Heun["HeunDiscreteScheduler"]
    FlowEuler["FlowMatchEulerDiscreteScheduler"]
  end

  subgraph "Linear Multistep Methods"
    LMS["LMSDiscreteScheduler"]
    PNDM["PNDMScheduler"]
  end

  subgraph "Karras DPM2 Methods"
    KDPM2["KDPM2DiscreteScheduler"]
    KDPM2Anc["KDPM2AncestralDiscreteScheduler"]
  end

  subgraph "SDE-Based Methods"
    DPMSDE["DPMSolverSDEScheduler"]
    ScoreSDE["ScoreSdeVeScheduler"]
  end

  Base --> DPMMulti
  Base --> DPMSingle
  Base --> UniPC
  Base --> DEIS
  Base --> Euler
  Base --> EulerAnc
  Base --> LMS
  Base --> PNDM
  Base --> DPMSDE
  Base --> FlowEuler
  Base --> ScoreSDE
```

Sources: [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-209](), [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-193](), [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-169]()

---

## High-Order ODE Solvers

These solvers minimize inference steps by implementing advanced numerical methods.

### DPM-Solver Family

The DPM-Solver family implements fast, dedicated high-order ODE solvers for diffusion. They maintain a cache of previous model outputs, enabling higher-order updates.

#### DPMSolverMultistepScheduler

- **Description:** Multistep numerical ODE solver using cached history of model predictions [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-209]().
- **Key params:**

| Parameter       | Type   | Default      | Description                                    |
|-----------------|--------|--------------|------------------------------------------------|
| `solver_order`  | int    | 2            | Order of solver (1, 2, or 3)                    |
| `algorithm_type`| str    | "dpmsolver++"| Algorithm variant: `dpmsolver`, `dpmsolver++`, `sde-dpmsolver`, `sde-dpmsolver++` |
| `solver_type`   | str    | "midpoint"   | Solver for 2nd order: `midpoint` or `heun`     |
| `prediction_type`| str   | "epsilon"    | Model prediction type: `epsilon`, `sample`, `v_prediction`, `flow_prediction` |
| `thresholding`  | bool   | False        | Dynamic thresholding for pixel-space diffusion |
| `lower_order_final`| bool | True         | Use low-order solver final steps for stability |

- **Key functions:**  
  - `step()`: Performs a solver step using current and cached derivatives [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:300-450]().  
  - `scale_model_input()`: Adjust input scaling based on sigma [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:250-290]().  
  - `set_timesteps()`: Configures inference step schedule [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:210-249]().

Sources: [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-209]()

#### DPMSolverSinglestepScheduler

Single-step variant of DPM-Solver computing each step directly without caching [src/diffusers/schedulers/scheduling_dpmsolver_singlestep.py:88-159]().

Sources: [src/diffusers/schedulers/scheduling_dpmsolver_singlestep.py:88-159]()

### UniPCMultistepScheduler

- Implements a training-free unified predictor-corrector sampling framework [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-193]().
- Efficiently combines predictor with a corrector step for accuracy.
- Recommended to use `solver_order=2` for guided and `solver_order=3` for unconditional sampling.

**Predictor-Corrector Data Flow:**

```mermaid
graph TB
    Start["Input: x_t, timestep t"]
    Predict["UniPCMultistepScheduler.step(): Predictor step"]
    Check["disable_corrector?"]
    Correct["UniC Corrector step"]
    Output["Output: prev_sample"]

    Start --> Predict
    Predict --> Check
    Check -->|No| Correct
    Check -->|Yes| Output
    Correct --> Output
```

Sources: [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-193]()

---

## Euler-Based Schedulers

These schedulers implement Euler-style methods, often used as baselines or building blocks for more advanced solvers.

### EulerDiscreteScheduler

- **Description:** Implements the first-order Euler method in the EDM noise scheduling framework [src/diffusers/schedulers/scheduling_edm_euler.py:49-156]().
- Supports multiple sigma transforms — Karras, exponential, and beta.
- Provides `scale_model_input()` to normalize inputs for the model based on sigma scale at the current timestep.
- Maintains `timesteps` and `sigmas` tensors for inference.

Sources: [src/diffusers/schedulers/scheduling_edm_euler.py:49-156]()

### EulerAncestralDiscreteScheduler

- Extends EulerDiscreteScheduler by adding stochasticity with ancestral sampling [src/diffusers/schedulers/scheduling_euler_ancestral_discrete.py:1-189]().
- Adds Gaussian noise at each step to improve sample diversity.

Sources: [src/diffusers/schedulers/scheduling_euler_ancestral_discrete.py:1-189]()

### FlowMatchEulerDiscreteScheduler

- Implements a flow matching variant of the Euler scheduler [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-169]().
- Uses a shifted timestep schedule with options for dynamic shifting based on image resolution.
- Provides specialized attributes like `shift`, `use_dynamic_shifting`, and options for different sigma schedule modes.
- Outputs a `FlowMatchEulerDiscreteSchedulerOutput` with `prev_sample`.

**Key Attributes:**

| Attribute            | Description                               |
|----------------------|-------------------------------------------|
| `shift`              | Float controlling timestep schedule shift |
| `use_dynamic_shifting` | Whether to adjust shift based on resolution |
| `base_shift` and `max_shift` | Parameters to stabilize or encourage variation |
| `use_karras_sigmas`, `use_exponential_sigmas`, `use_beta_sigmas` | Flags for sigma schedule types |

Sources: [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-169]()

---

## Linear Multistep and Consistency Models

### LCMScheduler

- Extends DDPM denoising with non-Markovian guidance for consistency distillation [src/diffusers/schedulers/scheduling_lcm.py:30-166]().
- Supports custom beta schedules with various transforms (`cosine`, `exp`, `laplace`).
- Provides `betas_for_alpha_bar()` utility to compute noise schedules discretizing alpha_bar function.
- Outputs `LCMSchedulerOutput` which includes predicted previous sample and optionally denoised sample.
- Supports dynamic configuration of inference steps and guided sampling parameters.

Sources: [src/diffusers/schedulers/scheduling_lcm.py:30-166]()

### TCDScheduler

- Implements trajectory consistency distillation (TCD), an extension of multistep consistency sampling [src/diffusers/schedulers/scheduling_tcd.py:141-166]().
- Supports `beta_schedule` and other parameters similar to LCMScheduler.
- Includes stochastic sampling methods.
- Outputs include predicted previous sample and optionally predicted noised sample.

Sources: [src/diffusers/schedulers/scheduling_tcd.py:141-166]()

---

## EDM DPMSolverMultistepScheduler

- Combines DPMSolver multistep with EDM formulation [src/diffusers/schedulers/scheduling_edm_dpmsolver_multistep.py:28-123]().
- Supports Karras and exponential sigma schedules with noise levels spanning multiple orders of magnitude.
- Configurable solver parameters such as `solver_order`, `algorithm_type`, `solver_type`, and thresholding options.
- Supports 1st, 2nd, and 3rd order solvers with options for dynamic thresholding.

Sources: [src/diffusers/schedulers/scheduling_edm_dpmsolver_multistep.py:28-123]()

---

## Flow Matching Schedulers

### FlowMatchHeunDiscreteScheduler

- Implements a flow matching variant of the classical second-order Heun method (improved Euler) [src/diffusers/schedulers/scheduling_flow_match_heun_discrete.py:43-179]().
- Used for flow matching diffusion models where deterministic trajectories are estimated.
- Supports shift parameter for timestep schedule.
- Includes methods for scaling noise for forward diffusion and computing previous samples.

Sources: [src/diffusers/schedulers/scheduling_flow_match_heun_discrete.py:43-179]()

---

## Sigma Schedule Transformations

Advanced schedulers employ various transformations on sigma/noise scales to improve sample quality and stability, including:

| Transformation      | Description                                                                |
|---------------------|----------------------------------------------------------------------------|
| **Karras Sigmas**   | Power-law used in EDM for balanced noise schedules [src/diffusers/schedulers/scheduling_edm_euler.py:107-110]() |
| **Exponential Sigmas** | Exponential noise scaling used in some EDM configurations              |
| **Beta Sigmas**     | Utilizes beta distributions for noise scales [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:109-110]() |

Sources: [src/diffusers/schedulers/scheduling_edm_euler.py:107-110](), [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:109-110]()

---

## Code Entity Association Diagram

The following diagram bridges the conceptual scheduler names to their actual Python class and method entities within the codebase.

```mermaid
graph LR
    subgraph "Code Classes"
      DPMMulti["DPMSolverMultistepScheduler<br/>src/diffusers/schedulers/scheduling_dpmsolver_multistep.py"]
      UniPC["UniPCMultistepScheduler<br/>src/diffusers/schedulers/scheduling_unipc_multistep.py"]
      FlowEuler["FlowMatchEulerDiscreteScheduler<br/>src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py"]
      LCM["LCMScheduler<br/>src/diffusers/schedulers/scheduling_lcm.py"]
    end
    subgraph "Core Methods"
      Step["step()"]
      SetSteps["set_timesteps()"]
      ScaleInput["scale_model_input()"]
    end

    DPMMulti --> Step
    DPMMulti --> SetSteps
    DPMMulti --> ScaleInput
    UniPC --> Step
    UniPC --> SetSteps
    FlowEuler --> Step
    FlowEuler --> SetSteps
    LCM --> Step
    LCM --> SetSteps
```

Sources: [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-209](), [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-193](), [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-169](), [src/diffusers/schedulers/scheduling_lcm.py:30-166]()

---

## Summary Table of Key Advanced Scheduler Classes

| Scheduler Class                     | Type                          | Order | Goal / Characteristic                                | Key File (Lines)                                   |
|-----------------------------------|-------------------------------|-------|----------------------------------------------------|---------------------------------------------------|
| `DPMSolverMultistepScheduler`     | High-order multistep solver    | 1–3   | Fast and accurate multistep ODE solver              | [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-209]() |
| `DPMSolverSinglestepScheduler`    | Single-step solver             | 1–3   | Single-step variant of DPMSolver                     | [src/diffusers/schedulers/scheduling_dpmsolver_singlestep.py:88-159]() |
| `UniPCMultistepScheduler`          | Predictor-corrector multistep  | 2–3   | Fast sampling with unified corrector                 | [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-193]() |
| `EDMDPMSolverMultistepScheduler`   | EDM formulation solver          | 1–3   | Integrates EDM noise schedules                        | [src/diffusers/schedulers/scheduling_edm_dpmsolver_multistep.py:28-123]() |
| `EulerDiscreteScheduler`           | Euler method                   | 1     | Basic deterministic Euler method with sigma options | [src/diffusers/schedulers/scheduling_edm_euler.py:49-156]() |
| `EulerAncestralDiscreteScheduler` | Stochastic Euler               | 1     | Adds stochasticity to Euler method                    | [src/diffusers/schedulers/scheduling_euler_ancestral_discrete.py:1-189]() |
| `FlowMatchEulerDiscreteScheduler` | Euler flow matching            | 1     | Flow matching variant of Euler schedule              | [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-169]() |
| `FlowMatchHeunDiscreteScheduler`  | Heun flow matching             | 2     | Flow matching variant of Heun second-order method    | [src/diffusers/schedulers/scheduling_flow_match_heun_discrete.py:43-179]() |
| `LCMScheduler`                    | Linear consistency model       | -     | Incorporates non-Markovian guidance for distillation | [src/diffusers/schedulers/scheduling_lcm.py:30-166]() |
| `TCDScheduler`                    | Trajectory consistency distill.| -     | Enables trajectory sampling with stochastic elements | [src/diffusers/schedulers/scheduling_tcd.py:141-166]() |

Sources: [src/diffusers/schedulers/scheduling_dpmsolver_multistep.py:123-209](), [src/diffusers/schedulers/scheduling_unipc_multistep.py:123-193](), [src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py:48-169](), [src/diffusers/schedulers/scheduling_lcm.py:30-166]()

---

# Page: Noise Schedules and Timesteps

# Noise Schedules and Timesteps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py](examples/community/pipeline_stable_diffusion_xl_differential_img2img.py)
- [examples/community/pipeline_zero1to3.py](examples/community/pipeline_zero1to3.py)
- [src/diffusers/pipelines/README.md](src/diffusers/pipelines/README.md)
- [src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py](src/diffusers/pipelines/deprecated/text_to_video_synthesis/pipeline_text_to_video_zero_sdxl.py)
- [src/diffusers/schedulers/scheduling_pndm.py](src/diffusers/schedulers/scheduling_pndm.py)

</details>



This document provides a technical overview of noise schedules, timestep spacing strategies, sigma transformations, flow matching, and noise addition during training within the Diffusers library. These concepts govern how diffusion models progressively add and remove noise, impacting training dynamics and sampling quality.

---

## Core Concepts

Diffusion models add noise to data according to a noise schedule during training and denoise progressively during sampling. The core of this schedule is the **beta schedule** ($\beta_t$), defining per-timestep noise variances. From betas, various noise-related parameters are computed to control the signal-to-noise ratio at each step.

Sources: [src/diffusers/schedulers/scheduling_pndm.py:28-77]()

---

## Beta Schedules

### Purpose

Beta schedules define the amount of noise introduced at each timestep during the diffusion process. Different functional forms result in distinct noise shapes, impacting model behavior and training stability.

### Supported Beta Schedule Types

The beta schedule is controlled in schedulers by the `beta_schedule` parameter. The main types include:

| Schedule Type       | Formula / Description                                                                              | Code Implementation Reference                                                |
|---------------------|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| `linear`            | Linearly spaced betas between `beta_start` and `beta_end`                                        | `torch.linspace(beta_start, beta_end, num_train_timesteps)` <br/>[src/diffusers/schedulers/scheduling_pndm.py:135-136]() |
| `scaled_linear`     | Linearly spaced squared betas (scaled linearly in sqrt space)                                    | `torch.linspace(beta_start**0.5, beta_end**0.5, num_train_timesteps) ** 2` <br/>[src/diffusers/schedulers/scheduling_pndm.py:137-139]() |
| `squaredcos_cap_v2` | Uses a cosine-based alpha bar schedule, calculated by `betas_for_alpha_bar`                      | `betas_for_alpha_bar(num_train_timesteps)` <br/>[src/diffusers/schedulers/scheduling_pndm.py:140-142]()      |

Sources: [src/diffusers/schedulers/scheduling_pndm.py:28-145]()

---

### Beta Schedule Initialization Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        ConfigParam["Scheduler Config: beta_schedule & beta range"]
        FnLinear["torch.linspace() in PNDMScheduler.__init__"]
        FnScaled["torch.linspace() ** 2 in PNDMScheduler.__init__"]
        FnCosine["betas_for_alpha_bar() in scheduling_pndm.py"]
        BetasTensor["self.betas (torch.Tensor)"]
        AlphasTensor["self.alphas = 1.0 - self.betas"]
        CumprodTensor["self.alphas_cumprod = torch.cumprod()"]
    end

    ConfigParam --> FnLinear
    ConfigParam --> FnScaled
    ConfigParam --> FnCosine
    
    FnLinear --> BetasTensor
    FnScaled --> BetasTensor
    FnCosine --> BetasTensor
    
    BetasTensor --> AlphasTensor
    AlphasTensor --> CumprodTensor
```
Sources: [src/diffusers/schedulers/scheduling_pndm.py:28-148]()

---

### The `betas_for_alpha_bar()` Utility Function

The `squaredcos_cap_v2` schedule relies on `betas_for_alpha_bar()` [src/diffusers/schedulers/scheduling_pndm.py:28-32](), which generates betas to discretize a smooth alpha-bar function ($\bar{\alpha}_t$), representing cumulative noise reduction.

The function supports three types of `alpha_transform_type`:
- **Cosine**: maps normalized time using cosine squared [src/diffusers/schedulers/scheduling_pndm.py:52-56]().
- **Laplace**: uses an SNR-based laplace transformation [src/diffusers/schedulers/scheduling_pndm.py:57-63]().
- **Exponential**: uses an exponential decay function [src/diffusers/schedulers/scheduling_pndm.py:64-67]().

Sources: [src/diffusers/schedulers/scheduling_pndm.py:28-77]()

---

## Derived Noise Parameters

From betas, schedulers compute several parameters that convert between signal and noise domains at each timestep:

| Parameter          | Definition / Role                                    | Code Entity Reference                         |
|--------------------|-----------------------------------------------------|---------------------------------------------|
| `alphas`           | Signal retention per step ($\alpha_t = 1 - \beta_t$) | [src/diffusers/schedulers/scheduling_pndm.py:146]() |
| `alphas_cumprod`   | Cumulative retention ($\bar{\alpha}_t$)             | [src/diffusers/schedulers/scheduling_pndm.py:147]() |
| `final_alpha_cumprod` | Final alpha cumprod value or `1.0` if `set_alpha_to_one` | [src/diffusers/schedulers/scheduling_pndm.py:149]() |

Sources: [src/diffusers/schedulers/scheduling_pndm.py:146-149]()

---

## Timestep Spacing Strategies

During inference, schedulers select a subset of timesteps for use, controlled by `timestep_spacing`. Common strategies include `leading`, `linspace`, and `trailing`. Furthermore, helper functions like `retrieve_timesteps` [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:116-158]() standardise how custom or default timesteps are invoked on the scheduler instance via `scheduler.set_timesteps()`.

Sources: [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:116-158](), [src/diffusers/schedulers/scheduling_pndm.py:109-114]()

---

## Advanced Sigma Transformations and Scheduling

### Karras Sigmas (Power Law Noise Scaling)
Certain schedulers support Karras noise scheduling, which spaces sigmas according to a power law controlled by $\rho$ (`use_karras_sigmas`).

### Exponential and Beta Sigmas
Schedulers also implement exponential and beta-distributed sigmas (`use_exponential_sigmas`, `use_beta_sigmas`) to refine noise distribution across inference steps.

Sources: [src/diffusers/schedulers/scheduling_pndm.py]()

---

## Zero Terminal SNR Rescaling

To achieve zero terminal signal-to-noise ratio (SNR) at the final timestep—important for v-prediction models—the beta schedule can be rescaled using utilities that adjust cumulative alphas such that $\sqrt{\bar{\alpha}_T} = 0$.

Sources: [src/diffusers/schedulers/scheduling_pndm.py]()

---

## Flow Matching Schedulers

Flow matching-based schedulers (e.g., `FlowMatchEulerDiscreteScheduler`) frame diffusion as flow ODEs where noise and signal magnitudes vary linearly over $[0,1]$, using continuous-time flows instead of classical discrete Markov chains.

Sources: [src/diffusers/schedulers/scheduling_pndm.py]()

---

## Noise Addition for Training

Schedulers expose an `add_noise` method that implements the forward noising process $q(x_t \mid x_0)$ by combining original samples and Gaussian noise scaled by $\sqrt{\bar{\alpha}_t}$ and $\sqrt{1 - \bar{\alpha}_t}$ respectively.

Sources: [src/diffusers/schedulers/scheduling_pndm.py]()

---

## Configuration Parameters Overview

| Parameter                  | Type          | Default    | Description                                                       | References                                               |
|----------------------------|---------------|------------|-------------------------------------------------------------------|----------------------------------------------------------|
| `num_train_timesteps`       | `int`         | 1000       | Total diffusion steps during training                             | [src/diffusers/schedulers/scheduling_pndm.py:122]()      |
| `beta_start`                | `float`       | 0.0001     | Initial beta value                                                 | [src/diffusers/schedulers/scheduling_pndm.py:123]()      |
| `beta_end`                  | `float`       | 0.02       | Final beta value                                                 | [src/diffusers/schedulers/scheduling_pndm.py:124]()      |
| `beta_schedule`             | `str`         | "linear"   | Beta schedule type (`linear`, `scaled_linear`, `squaredcos_cap_v2`) | [src/diffusers/schedulers/scheduling_pndm.py:125]()     |
| `prediction_type`           | `str`         | "epsilon"  | Model prediction target type (`epsilon`, `v_prediction`)          | [src/diffusers/schedulers/scheduling_pndm.py:129]()     |
| `timestep_spacing`          | `str`         | "leading"  | Timestep spacing strategy (`linspace`, `leading`, `trailing`)     | [src/diffusers/schedulers/scheduling_pndm.py:130]()     |

Sources: [src/diffusers/schedulers/scheduling_pndm.py:120-132]()

---

## Integration with Codebase

### Timestep Retrieval and Scheduler Flow

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserPrompt["User requests inference with N steps"]
    end

    subgraph "Code Entity Space"
        Retrieve["retrieve_timesteps() <br/> [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:116]"]
        SetSteps["scheduler.set_timesteps()"]
        SchedulerClass["PNDMScheduler <br/> [src/diffusers/schedulers/scheduling_pndm.py:80]"]
        TimeTensor["scheduler.timesteps (torch.Tensor)"]
    end

    UserPrompt --> Retrieve
    Retrieve --> SetSteps
    SetSteps --> SchedulerClass
    SchedulerClass --> TimeTensor
```
Sources: [examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:116-158](), [src/diffusers/schedulers/scheduling_pndm.py:80-150]()

---

# Summary

Noise schedules and timestep spacing are fundamental components within Diffusers schedulers. They govern the forward noising process during training via utility functions like `betas_for_alpha_bar` and parameter initializations inside classes such as `PNDMScheduler`, while supporting flexible inference spacing strategies and advanced sigma transforms.

---

# Sources

- `src/diffusers/schedulers/scheduling_pndm.py:28-150`
- `examples/community/pipeline_stable_diffusion_xl_differential_img2img.py:116-158`

---

# Page: Advanced Pipeline Systems

# Advanced Pipeline Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoderkl.md](docs/source/en/api/models/autoencoderkl.md)
- [docs/source/en/api/models/bria_transformer.md](docs/source/en/api/models/bria_transformer.md)
- [docs/source/en/api/models/ltx2_diffusion_decoder.md](docs/source/en/api/models/ltx2_diffusion_decoder.md)
- [docs/source/en/api/pipelines/bria_3_2.md](docs/source/en/api/pipelines/bria_3_2.md)
- [docs/source/en/api/pipelines/controlnet_sdxl.md](docs/source/en/api/pipelines/controlnet_sdxl.md)
- [docs/source/en/api/pipelines/cosmos3.md](docs/source/en/api/pipelines/cosmos3.md)
- [docs/source/en/api/pipelines/flux3.md](docs/source/en/api/pipelines/flux3.md)
- [docs/source/en/api/pipelines/minimax_h3_image.md](docs/source/en/api/pipelines/minimax_h3_image.md)
- [docs/source/en/api/pipelines/prx.md](docs/source/en/api/pipelines/prx.md)
- [docs/source/en/api/pipelines/sana_video.md](docs/source/en/api/pipelines/sana_video.md)
- [docs/source/en/api/pipelines/stable_diffusion/overview.md](docs/source/en/api/pipelines/stable_diffusion/overview.md)
- [src/diffusers/modular_pipelines/cosmos/modular_pipeline.py](src/diffusers/modular_pipelines/cosmos/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline.py](src/diffusers/modular_pipelines/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline_utils.py](src/diffusers/modular_pipelines/modular_pipeline_utils.py)
- [tests/modular_pipelines/test_conditional_pipeline_blocks.py](tests/modular_pipelines/test_conditional_pipeline_blocks.py)

</details>



Purpose and scope: This page provides a high-level overview of advanced pipeline systems, modern transformer and diffusion families, modular pipeline composition, advanced guidance strategies, and inference optimization frameworks in `diffusers`. For full technical details and implementation specifics, refer to the respective child pages.

---

## Flux Pipelines

The **Flux** pipelines leverage large-scale Rectified Flow Transformers, implementing the MMDiT (Multimodal Diffusion Transformer) architecture via the `FluxTransformer2DModel`. These pipelines support a rich variety of generation tasks including text-to-image, image-to-image, inpainting, conditional control, and special use cases:

- Core text-to-image pipeline employing dual text encoders (e.g., CLIP and T5).
- Variants for image modification such as `FluxImg2ImgPipeline`, `FluxInpaintPipeline`, and a focused `FluxFillPipeline`.
- Conditional generation through specialized control mechanisms: `FluxControlNetPipeline` for external spatial conditioning, integrated `FluxControlPipeline`, and combined control-inpainting/image-to-image pipelines.
- Contextual and prior-conditioning variants like `FluxKontextPipeline` and `FluxPriorReduxPipeline`, providing enhanced compositional control, alongside newer Flux2 and Flux3 variants (e.g. `Flux3Transformer2DModel`) [docs/source/en/api/pipelines/flux3.md:17-40]().

For full details, see [Flux Pipelines](#8.1).

Sources: [src/diffusers/pipelines/flux/pipeline_flux.py:146-171](), [src/diffusers/pipelines/flux/pipeline_flux_img2img.py:169-172](), [src/diffusers/pipelines/flux/pipeline_flux_fill.py:168-174](), [src/diffusers/pipelines/flux/pipeline_flux_controlnet.py:180-182](), [src/diffusers/pipelines/flux/pipeline_flux_control.py:159-162](), [src/diffusers/pipelines/flux/pipeline_flux_kontext.py:188-190](), [src/diffusers/pipelines/flux/pipeline_flux_prior_redux.py:118-120](), [docs/source/en/api/pipelines/flux3.md:17-40]()

---

## Stable Diffusion 3 and DiT Pipelines

The Stable Diffusion 3 (SD3) pipelines incorporate a triple text encoder setup with the MMDiT architecture, enabling richer multimodal latent representations. This family includes the flagship SD3 pipelines plus a variety of Diffusion Transformer (DiT) based models such as AuraFlow, PixArt-alpha, Sana, Lumina, Qwen-Image, Z-Image, Bria, PRX, and others [docs/source/en/api/pipelines/bria_3_2.md:13-25]().

This collection focuses on transformer-based denoising backends with advanced cross-attention and conditioning mechanisms, unified under the SD3 and DiT architectural framework.

For comprehensive documentation, see [Stable Diffusion 3 and DiT Pipelines](#8.2).

Sources: [src/diffusers/models/transformers/transformer_cosmos.py:1-173](), [src/diffusers/pipelines/cosmos/__init__.py:25-59](), [docs/source/en/api/pipelines/bria_3_2.md:13-25]()

---

## Video and Audio Generation Pipelines

Video and audio generation models in the library deploy spatio-temporal architectures, 3D causal transformers, and unified world foundation models to enable text-to-video, image-to-video, audio-visual, and video-to-world synthesis. Supported frameworks include:

- **AnimateDiff** and **Stable Video Diffusion (SVD)**, targeting high-quality frame-coherent generation using spatio-temporal UNets.
- Transformer-based systems like **CogVideoX**, **HunyuanVideo**, the **Wan** model family, **LTX/LTX2** [docs/source/en/api/models/ltx2_diffusion_decoder.md:14-25](), **Cosmos/Cosmos3** [docs/source/en/api/pipelines/cosmos3.md:15-38](), **Sana-Video** [docs/source/en/api/pipelines/sana_video.md:22-28](), and audio generation pipelines.
- Modularized pipelines such as `WanModularPipeline` and `Wan22ModularPipeline` [src/diffusers/modular_pipelines/modular_pipeline.py:144-152]() exemplify the shift towards modular design in video pipelines.

For a detailed walkthrough, see [Video and Audio Generation Pipelines](#8.3).

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:89-152](), [src/diffusers/pipelines/cosmos/pipeline_cosmos2_5_predict.py:1-138](), [src/diffusers/pipelines/cosmos/pipeline_cosmos2_5_transfer.py:1-130](), [docs/source/en/api/pipelines/cosmos3.md:15-38](), [docs/source/en/api/models/ltx2_diffusion_decoder.md:14-25](), [docs/source/en/api/pipelines/sana_video.md:22-28]()

---

## Modular Pipeline System

The **Modular Pipeline System** introduces an experimental architecture that breaks down pipelines into reusable and composable blocks (`PipelineBlocks`) rather than monolithic scripts. This system manages component loading through `ComponentsManager`, maintains pipeline state using `BlockState`, and orchestrates execution flow via `ModularPipeline` [src/diffusers/modular_pipelines/modular_pipeline.py:52-72]().

### Code Entity Mapping: Modular Pipeline System
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Modular Pipeline"]
        B["Component Management"]
        C["Execution State"]
    end

    subgraph "Code Entity Space"
        A --- D["ModularPipeline"]
        D --- E["ModularPipelineBlocks"]
        B --- F["ComponentsManager"]
        C --- G["BlockState"]
    end

    E --> H["SequentialPipelineBlocks"]
    E --> I["ConditionalPipelineBlocks"]
    E --> J["LoopSequentialPipelineBlocks"]
    G --> K["values: dict"]
    G --> L["kwargs_mapping: dict"]
```

This modular system encourages extensibility and easier pipeline customization for advanced models like MiniMax-H3-Image [docs/source/en/api/pipelines/minimax_h3_image.md:12-28]().

For full architectural details, see [Modular Pipeline System](#8.4).

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:52-164](), [src/diffusers/modular_pipelines/modular_pipeline_utils.py:60-91](), [docs/source/en/api/pipelines/minimax_h3_image.md:12-28]()

---

## Guidance Techniques

Guidance in `diffusers` has evolved beyond classic Classifier-Free Guidance (CFG) and now includes several advanced algorithms implemented as modular "guider" objects. The guidance framework supports:

- Standard Classifier-Free Guidance as a base.
- Advanced guidance algorithms such as Perturbed Attention Guidance (PAG), Skip Layer Guidance (SLG), and specialized guider pipelines integrated into modern transformer architectures.
- These guiders can be composed or swapped to fine-tune generation steering without rewriting pipeline logic.

This approach enables flexible and powerful control over model outputs and sampling dynamics.

For detailed information, see [Guidance Techniques](#8.5).

Sources: [src/diffusers/pipelines/flux/pipeline_flux.py:40-80](), [src/diffusers/pipelines/flux/pipeline_flux_controlnet.py:70-90]()

---

## Inference Optimization Hooks and Caching

To enable efficient inference on large models, the library provides an extensible hooks system offering multiple caching and optimization strategies:

- **Caching hooks** such as `FasterCache`, `FirstBlockCache`, `MagCache`, `SeaCache`, `TextKVCache`, and `TaylorSeer` reduce redundant computations.
- **Memory optimizations** including group offloading, disk offloading, and layerwise mixed precision casting.
- **Compute shortcuts** like `PyramidAttentionBroadcast` improve attention mechanism efficiency.

### Code Entity Mapping: Inference Optimization Hooks
```mermaid
graph LR
    subgraph "Optimization Strategies"
        Cache["Caching Mechanisms"]
        Memory["Memory Management"]
        Compute["Compute Shortcuts"]
    end

    subgraph "Implementation Entities"
        Cache --> FC["FasterCache"]
        Cache --> FBC["FirstBlockCache"]
        Cache --> MC["MagCache"]
        Cache --> TSC["TaylorSeer"]
        Memory --> GO["group_offloading"]
        Compute --> PAB["PyramidAttentionBroadcast"]
    end
```

These hooks transparently boost inference throughput and reduce VRAM footprint without modifying pipeline APIs.

For implementation details, see [Inference Optimization Hooks and Caching](#8.6).

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:1-60]()

---

## Legacy and Multi-Stage Pipelines

A collection of legacy and multi-stage pipelines remains supported to facilitate transitions and cater to specialized domains:

- Kandinsky prior and decoder pipelines chain multiple stages for image synthesis.
- DeepFloyd IF cascades employ multi-model superresolution stages for ultra-high quality.
- Latent Consistency Models (LCM) enhance training and sampling consistency.
- unCLIP and deprecated or legacy pipeline families preserve backward compatibility.

These pipelines preserve important research milestones and specialized utilities.

For details, see [Legacy and Multi-Stage Pipelines](#8.7).

Sources: [src/diffusers/pipelines/flux/pipeline_flux.py:146-171]()

---

## Summary Table of Advanced Systems

| System                         | Key Classes / Concepts                                  | Purpose / Highlights                                                |
|-------------------------------|--------------------------------------------------------|--------------------------------------------------------------------|
| **Flux Pipelines**             | `FluxTransformer2DModel`, `FluxPipeline`, variants    | Rectified flow transformers for multi-task, controlled generation |
| **Stable Diffusion 3 & DiT**  | SD3 pipelines, MMDiT architecture, triple encoders     | Multimodal transformer latent denoisers                            |
| **Video & Audio Pipelines**    | `WanModularPipeline`, `AnimateDiff`, `Cosmos3OmniPipeline` | Spatio-temporal and 3D transformer video/audio synthesis        |
| **Modular Pipeline System**   | `ModularPipeline`, `ComponentsManager`, `BlockState`   | Pipeline component reuse and composable execution                   |
| **Guidance Techniques**        | `ClassifierFreeGuidance`, PAG, SLG                      | Modular, advanced guidance algorithms for generation steering     |
| **Inference Optimization Hooks**| `FasterCache`, `FirstBlockCache`, `group_offloading` | Memory and speed optimizations during inference                     |
| **Legacy & Multi-Stage**       | Kandinsky, DeepFloyd IF cascades, unCLIP, LCM          | Specialized and legacy pipeline families                           |

---

This page outlines the landscape of advanced pipeline systems in `diffusers`, bridging state-of-the-art model architectures with flexible, reusable components and efficient optimized inference. Explore detailed child pages for comprehensive technical information.

# References

- `src/diffusers/pipelines/flux/pipeline_flux.py:40-171`
- `src/diffusers/pipelines/flux/pipeline_flux_img2img.py:169-172`
- `src/diffusers/pipelines/flux/pipeline_flux_fill.py:168-174`
- `src/diffusers/pipelines/flux/pipeline_flux_controlnet.py:70-182`
- `src/diffusers/pipelines/flux/pipeline_flux_control.py:159-162`
- `src/diffusers/pipelines/flux/pipeline_flux_kontext.py:188-190`
- `src/diffusers/pipelines/flux/pipeline_flux_prior_redux.py:118-120`
- `src/diffusers/models/transformers/transformer_cosmos.py:1-173`
- `src/diffusers/pipelines/cosmos/__init__.py:25-59`
- `src/diffusers/modular_pipelines/modular_pipeline.py:14-164`
- `src/diffusers/modular_pipelines/modular_pipeline_utils.py:60-91`
- `docs/source/en/api/pipelines/flux3.md:17-40`
- `docs/source/en/api/pipelines/cosmos3.md:15-38`
- `docs/source/en/api/pipelines/sana_video.md:22-28`
- `docs/source/en/api/models/ltx2_diffusion_decoder.md:14-25`
- `docs/source/en/api/pipelines/minimax_h3_image.md:12-28`
- `docs/source/en/api/pipelines/bria_3_2.md:13-25`

---

# Page: Flux Pipelines

# Flux Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoderkl.md](docs/source/en/api/models/autoencoderkl.md)
- [docs/source/en/api/models/bria_transformer.md](docs/source/en/api/models/bria_transformer.md)
- [docs/source/en/api/models/ltx2_diffusion_decoder.md](docs/source/en/api/models/ltx2_diffusion_decoder.md)
- [docs/source/en/api/pipelines/bria_3_2.md](docs/source/en/api/pipelines/bria_3_2.md)
- [docs/source/en/api/pipelines/controlnet_sdxl.md](docs/source/en/api/pipelines/controlnet_sdxl.md)
- [docs/source/en/api/pipelines/cosmos3.md](docs/source/en/api/pipelines/cosmos3.md)
- [docs/source/en/api/pipelines/flux3.md](docs/source/en/api/pipelines/flux3.md)
- [docs/source/en/api/pipelines/minimax_h3_image.md](docs/source/en/api/pipelines/minimax_h3_image.md)
- [docs/source/en/api/pipelines/prx.md](docs/source/en/api/pipelines/prx.md)
- [docs/source/en/api/pipelines/sana_video.md](docs/source/en/api/pipelines/sana_video.md)
- [docs/source/en/api/pipelines/stable_diffusion/overview.md](docs/source/en/api/pipelines/stable_diffusion/overview.md)
- [src/diffusers/models/transformers/transformer_qwenimage21.py](src/diffusers/models/transformers/transformer_qwenimage21.py)
- [src/diffusers/modular_pipelines/flux3/decoders.py](src/diffusers/modular_pipelines/flux3/decoders.py)
- [src/diffusers/modular_pipelines/flux3/encoders.py](src/diffusers/modular_pipelines/flux3/encoders.py)
- [src/diffusers/modular_pipelines/flux3/image_processor.py](src/diffusers/modular_pipelines/flux3/image_processor.py)
- [src/diffusers/modular_pipelines/flux3/inputs.py](src/diffusers/modular_pipelines/flux3/inputs.py)
- [src/diffusers/modular_pipelines/flux3/modular_blocks_flux3.py](src/diffusers/modular_pipelines/flux3/modular_blocks_flux3.py)
- [src/diffusers/modular_pipelines/flux3/modular_blocks_flux3_distilled.py](src/diffusers/modular_pipelines/flux3/modular_blocks_flux3_distilled.py)
- [src/diffusers/modular_pipelines/flux3/prompt_upsampler.py](src/diffusers/modular_pipelines/flux3/prompt_upsampler.py)
- [tests/models/testing_utils/__init__.py](tests/models/testing_utils/__init__.py)
- [tests/models/transformers/test_models_transformer_flux.py](tests/models/transformers/test_models_transformer_flux.py)
- [tests/models/transformers/test_models_transformer_flux2.py](tests/models/transformers/test_models_transformer_flux2.py)
- [tests/models/transformers/test_models_transformer_qwenimage.py](tests/models/transformers/test_models_transformer_qwenimage.py)
- [tests/models/transformers/test_models_transformer_qwenimage21.py](tests/models/transformers/test_models_transformer_qwenimage21.py)
- [tests/modular_pipelines/flux3/test_modular_pipeline_flux3.py](tests/modular_pipelines/flux3/test_modular_pipeline_flux3.py)

</details>



Flux, Flux2, and Flux3 constitute a family of state-of-the-art image generation and editing pipelines developed by Black Forest Labs. These models utilize advanced Multimodal Diffusion Transformer (MMDiT) architectures, joint text-image modeling, flow-matching objectives, and modern modular pipeline frameworks. This page covers the architectural design, core component interactions, transformer variants (`FluxTransformer2DModel`, `Flux2Transformer2DModel`, and `Flux3Transformer2DModel`), pipeline variants (including text-to-image, inpainting, ControlNet, and modular Flux 3 pipelines), and key technical implementations such as dynamic timestep shifting and KV caching.

---

## Flux System Architecture & Modular Design

Unlike traditional Stable Diffusion architectures that rely on isolated UNets and single-modality text encoders, Flux pipelines employ joint multimodal attention mechanisms where text tokens and latent image patches interact directly throughout the denoising process. With Flux.3, the pipeline structure transitions to a fully modularized format (`ModularPipeline`), decoupling prompt upsampling, text encoding, transformation, and VAE decoding into discrete execution blocks.

### Core Components Across Generations

| Component | Flux.1 | Flux.2 / Flux.3 | Code Entity / Description |
| :--- | :--- | :--- | :--- |
| **Transformer** | `FluxTransformer2DModel` | `Flux2Transformer2DModel`, `Flux3Transformer2DModel` | Multimodal Diffusion Transformer processing joint tokens [docs/source/en/api/pipelines/flux3.md:17-18](), [tests/models/transformers/test_models_transformer_flux2.py:19-26]() |
| **Scheduler** | `FlowMatchEulerDiscreteScheduler` | `FlowMatchEulerDiscreteScheduler` | Flow-matching discrete scheduler controlling noise scaling and sigmas [pipeline_flux.py:161-163]() |
| **VAE** | `AutoencoderKL` | `AutoencoderKLFlux2` | Encodes/decodes pixel images to/from latent space [docs/source/en/api/pipelines/flux3.md:17-18]() |
| **Text Conditioning** | CLIP-L + T5-XXL | Qwen-based / Qwen3-VL | Generates semantic text embeddings and multi-modal prompts [docs/source/en/api/pipelines/flux3.md:17-18]() |

---

### High-Level Data Flow and Code Entities

The following diagram bridges natural language inputs to the underlying code entities across the Flux pipeline families.

```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
    P["Prompt String / User Request"]
    REF["Reference Images (Optional)"]
  end

  subgraph "CodeEntitySpace"
    direction TB
    PUP["Prompt Upsampler Block (Flux.3)"]
    TOK["Tokenizer / Processor"]
    TE["Text Encoder (T5 / Qwen3-VL)"]
    TRANS["Flux / Flux2 / Flux3 Transformer2DModel"]
    SCHED["FlowMatchEulerDiscreteScheduler"]
    VAE["AutoencoderKL / AutoencoderKLFlux2"]
    IMG["Output Image"]
  end

  P --> PUP
  REF --> PUP
  PUP -->|Expanded Scene Caption| TOK
  TOK --> TE
  TE -->|Encoder Hidden States| TRANS
  SCHED -->|Sigmas / Timesteps| TRANS
  TRANS -->|Denoised Latents| SCHED
  SCHED -->|Final Latent State| VAE
  VAE -->|Decoded Pixels| IMG
```

Sources: `docs/source/en/api/pipelines/flux3.md:17-48`, `tests/models/transformers/test_models_transformer_flux2.py:19-26`

---

## Transformer Architectures

The backbone of each Flux generation system is its specialized transformer model.

### 1. `FluxTransformer2DModel` (Flux.1)
Operates on 2D latent patches using joint attention blocks and single transformer blocks. It integrates multi-dimensional Rotary Positional Embeddings (RoPE) to retain spatial awareness across varying resolutions [src/diffusers/models/transformers/transformer_flux.py:34-116]().

### 2. `Flux2Transformer2DModel` (Flux.2)
Introduces advanced memory and attention capabilities, including specialized key-value caching (`Flux2KVCache`, `Flux2KVAttnProcessor`) designed for interactive visual intelligence and cached token reuse [tests/models/transformers/test_models_transformer_flux2.py:20-26]().

### 3. `Flux3Transformer2DModel` (Flux.3 Image Klein)
A 5.6B parameter single transformer that handles text conditioning from Qwen3-VL alongside packed VAE latents from `AutoencoderKLFlux2` [docs/source/en/api/pipelines/flux3.md:17-18]().

---

### Transformer Internal Data Flow

```mermaid
flowchart LR

subgraph "Inputs"
  LAT["hidden_states (Image Latent Patches)"]
  TXT["encoder_hidden_states (Text / Qwen Embeddings)"]
  TIM["timestep & guidance embeddings"]
  POOL["pooled_text_embeds"]
end

subgraph "FluxTransformerCore"
  direction TB
  PE["Patch Projection Layer"]
  
  subgraph "Blocks"
    JB["Joint Transformer Blocks"]
    SB["Single Transformer Blocks"]
  end
  
  ROPE["Multi-Dimensional RoPE"]
  OUTPROJ["Final Layer Norm & Linear Projection"]
end

LAT --> PE
PE --> JB
TXT --> JB
TIM --> JB
POOL --> JB
JB --> SB
SB --> ROPE
ROPE --> OUTPROJ
OUTPROJ --> RES["Transformer2DModelOutput"]
```

Sources: `tests/models/transformers/test_models_transformer_flux2.py:102-140`, `docs/source/en/api/pipelines/flux3.md:17-18`

---

## Pipeline Variants and Ecosystem

### Flux.1 Pipelines
- **`FluxPipeline`**: Standard text-to-image generation supporting both timestep-distilled (`-schnell`) and guidance-distilled (`-dev`) checkpoints [pipeline_flux.py:146-167]().
- **`FluxImg2ImgPipeline` & `FluxInpaintPipeline`**: Image-to-image and masked editing pipelines [pipeline_flux_img2img.py:157-168](), [pipeline_flux_inpaint.py:55-75]().
- **`FluxControlNetPipeline`**: Adds structural condition control via auxiliary `FluxControlNetModel` integration [pipeline_flux_controlnet.py:170-180]().

### Flux.2 & Flux.3 Modular Pipelines
Flux.3 Image Klein ships as a modular pipeline (`ModularPipeline`) where components like prompt upsamplers (`prompt_upsampler`), text encoders, transformers, and decoders can be independently initialized, offloaded, or served [docs/source/en/api/pipelines/flux3.md:17-40]().

- **Prompt Upsampling**: Flux.3 relies on an integrated prompt expansion model (`black-forest-labs/flux-3-image-klein-pup`) that translates brief user prompts into comprehensive 240+ word scene captions before feeding them into the text encoder [docs/source/en/api/pipelines/flux3.md:44-63]().

Sources: `docs/source/en/api/pipelines/flux3.md:17-108`, `tests/models/transformers/test_models_transformer_flux2.py:19-50`

---

## Technical Implementation Details

### Dynamic Timestep Shifting
Flux pipelines scale noise schedules dynamically based on input sequence length using interpolation functions (`calculate_shift` or `compute_empirical_mu`). This ensures generation stability across arbitrary resolutions [pipeline_flux.py:73-83](), [pipeline_flux2_klein.py:63-78]().

### KV Caching and Attention Processors
Flux.2 and Flux.3 leverage customized attention processors (`Flux2KVAttnProcessor`, `Flux2KVParallelSelfAttnProcessor`) that manage KV caching layers (`Flux2KVCache`, `Flux2KVLayerCache`) to accelerate multi-turn or reference-conditioned inference without memory bloat [tests/models/transformers/test_models_transformer_flux2.py:20-26]().

Sources: `tests/models/transformers/test_models_transformer_flux2.py:20-26`, `docs/source/en/api/pipelines/flux3.md:17-40`

---

# Page: Stable Diffusion 3 and DiT Pipelines

# Stable Diffusion 3 and DiT Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/transformer_bria_fibo2.md](docs/source/en/api/models/transformer_bria_fibo2.md)
- [docs/source/en/api/pipelines/bria_fibo2.md](docs/source/en/api/pipelines/bria_fibo2.md)
- [docs/source/en/api/pipelines/qwenimage21.md](docs/source/en/api/pipelines/qwenimage21.md)
- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_3.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_3.md)
- [scripts/convert_bria_fibo2_to_diffusers.py](scripts/convert_bria_fibo2_to_diffusers.py)
- [src/diffusers/models/transformers/transformer_bria_fibo2.py](src/diffusers/models/transformers/transformer_bria_fibo2.py)
- [src/diffusers/models/transformers/transformer_z_image.py](src/diffusers/models/transformers/transformer_z_image.py)
- [src/diffusers/modular_pipelines/qwenimage21/__init__.py](src/diffusers/modular_pipelines/qwenimage21/__init__.py)
- [src/diffusers/modular_pipelines/qwenimage21/before_denoise.py](src/diffusers/modular_pipelines/qwenimage21/before_denoise.py)
- [src/diffusers/modular_pipelines/qwenimage21/decoders.py](src/diffusers/modular_pipelines/qwenimage21/decoders.py)
- [src/diffusers/modular_pipelines/qwenimage21/encoders.py](src/diffusers/modular_pipelines/qwenimage21/encoders.py)
- [src/diffusers/modular_pipelines/qwenimage21/inputs.py](src/diffusers/modular_pipelines/qwenimage21/inputs.py)
- [src/diffusers/modular_pipelines/qwenimage21/modular_blocks_qwenimage21.py](src/diffusers/modular_pipelines/qwenimage21/modular_blocks_qwenimage21.py)
- [src/diffusers/pipelines/__init__.py](src/diffusers/pipelines/__init__.py)
- [src/diffusers/pipelines/bria_fibo2/__init__.py](src/diffusers/pipelines/bria_fibo2/__init__.py)
- [src/diffusers/pipelines/bria_fibo2/image_processor.py](src/diffusers/pipelines/bria_fibo2/image_processor.py)
- [src/diffusers/pipelines/z_image/pipeline_z_image.py](src/diffusers/pipelines/z_image/pipeline_z_image.py)
- [src/diffusers/pipelines/z_image/pipeline_z_image_controlnet.py](src/diffusers/pipelines/z_image/pipeline_z_image_controlnet.py)
- [src/diffusers/pipelines/z_image/pipeline_z_image_controlnet_inpaint.py](src/diffusers/pipelines/z_image/pipeline_z_image_controlnet_inpaint.py)
- [src/diffusers/pipelines/z_image/pipeline_z_image_img2img.py](src/diffusers/pipelines/z_image/pipeline_z_image_img2img.py)
- [src/diffusers/pipelines/z_image/pipeline_z_image_inpaint.py](src/diffusers/pipelines/z_image/pipeline_z_image_inpaint.py)
- [src/diffusers/pipelines/z_image/pipeline_z_image_omni.py](src/diffusers/pipelines/z_image/pipeline_z_image_omni.py)
- [tests/pipelines/z_image/test_z_image.py](tests/pipelines/z_image/test_z_image.py)

</details>



This page documents the implementation of **Stable Diffusion 3 (SD3)** and advanced **Diffusion Transformer (DiT)** based pipelines in the diffusers library. These architectures process latent image representations as patch sequences using transformer backbones rather than traditional U-Net convolutions. This section covers MMDiT architectures, triple text encoder integration, control mechanisms, and modern DiT family models including AuraFlow, PixArt, Sana, Lumina, Qwen-Image/2.1, Z-Image, and Bria Fibo 2.0.

---

## 1. Stable Diffusion 3 Architecture

Stable Diffusion 3 centers around the `SD3Transformer2DModel` implementing the Multimodal Diffusion Transformer (MMDiT) formulation, which applies joint multi-head attention between textual and visual latent tokens [src/diffusers/models/transformers/transformer_sd3.py:79-167]().

### Core Transformer Model: `SD3Transformer2DModel`

- **Patch Embedding** (`pos_embed`): Converts input latents into patch tokens with spatial positional encodings [src/diffusers/models/transformers/transformer_sd3.py:79-167]().
- **Combined Timestep and Text Embedding** (`time_text_embed`): Fuses timestep encodings with text projection parameters [src/diffusers/models/transformers/transformer_sd3.py:79-167]().
- **Context Linear Layer** (`context_embedder`): Projects pooled text representations to the transformer hidden dimension [src/diffusers/models/transformers/transformer_sd3.py:79-167]().
- **Transformer Blocks** (`transformer_blocks`): A sequence of `JointTransformerBlock` modules executing joint attention and feed-forward operations over text and image streams [src/diffusers/models/transformers/transformer_sd3.py:79-167]().

```mermaid
graph TD
    subgraph "SD3Transformer2DModel Data Flow"
        Latent["InputLatent [B, C, H, W]"] --> PatchEmbed["PatchEmbed (\"pos_embed\")"]
        PatchEmbed --> Blocks["JointTransformerBlock[] (\"transformer_blocks\")"]
        Time["Timestep"] --> TimeEmb["TimestepEmbedder (\"time_text_embed\")"]
        TimeEmb --> Blocks
        TextCtx["Context Embeddings"] --> ContextLin["Linear (\"context_embedder\")"]
        ContextLin --> Blocks
        Blocks --> FinalNorm["AdaLayerNormZero (\"norm_out\")"]
        FinalNorm --> FinalLinear["Linear (\"out\")"]
        FinalLinear --> Output["Output Latent"]
    end
```
Sources: [src/diffusers/models/transformers/transformer_sd3.py:79-167]()

---

### Triple Text Encoders

SD3 uses three independent text encoders to process prompts, capturing fine-grained syntax and deep semantic features [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3.py:148-169]():

1. `text_encoder` (`CLIPTextModelWithProjection`): ViT-L/14 CLIP encoder.
2. `text_encoder_2` (`CLIPTextModelWithProjection`): ViT-bigG/14 CLIP encoder.
3. `text_encoder_3` (`T5EncoderModel`): Large T5 text encoder.

```mermaid
graph LR
    subgraph "Text Encoding Space"
        Prompt["Prompt String"] --> TE1["CLIPTextModelWithProjection (\"text_encoder\")"]
        Prompt --> TE2["CLIPTextModelWithProjection (\"text_encoder_2\")"]
        Prompt --> TE3["T5EncoderModel (\"text_encoder_3\")"]
        TE1 --> Trans["SD3Transformer2DModel (\"transformer\")"]
        TE2 --> Trans
        TE3 --> Trans
    end
```
Sources: [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3.py:148-169]()

---

## 2. Image-to-Image, Inpainting, and ControlNet Pipelines

SD3 and modern DiT pipelines extend the base text-to-image workflow for editing and spatial conditioning:

- **`StableDiffusion3Img2ImgPipeline`**: Encodes reference images via `vae.encode()`, adds noise according to `strength`, and denoises via `SD3Transformer2DModel` [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3_img2img.py:90-167]().
- **`StableDiffusion3InpaintPipeline`**: Accepts masked image inputs and mask tensors to restrict latent updates during flow matching steps [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3_inpaint.py:60-160]().
- **`StableDiffusion3ControlNetPipeline`**: Coordinates `SD3ControlNetModel` instances alongside the primary transformer blocks to integrate spatial conditioning images [src/diffusers/pipelines/controlnet_sd3/pipeline_stable_diffusion_3_controlnet.py:143-185]().

Sources: [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3_img2img.py:90-167](), [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3_inpaint.py:60-160](), [src/diffusers/pipelines/controlnet_sd3/pipeline_stable_diffusion_3_controlnet.py:143-185]()

---

## 3. Advanced DiT Models: Qwen-Image 2.1 and Bria Fibo 2.0

### Qwen-Image 2.1 Pipeline

`QwenImage21Pipeline` and its modular counterpart (`QwenImage21ModularPipeline`) integrate a Qwen3-VL vision-language encoder with a single-stream block-causal transformer [docs/source/en/api/pipelines/qwenimage21.md:12-105](). 

- **Text & Vision Integration**: The prompt and condition images are processed together by `Qwen3VLForConditionalGeneration` [src/diffusers/modular_pipelines/qwenimage21/encoders.py:48-137]().
- **Attention Backends**: Supports standard attention processors (`QwenImage21AttnProcessor`) and compiled fast attention (`QwenImage21FlexAttnProcessor`) [docs/source/en/api/pipelines/qwenimage21.md:48-64]().

Sources: [docs/source/en/api/pipelines/qwenimage21.md:12-105](), [src/diffusers/modular_pipelines/qwenimage21/encoders.py:48-137]()

### Bria Fibo 2.0 Pipeline

`BriaFibo2Pipeline` provides text-to-image and editing capabilities using structured JSON captions and freeform prompts [docs/source/en/api/pipelines/bria_fibo2.md:13-101]().
- **Transformer Architecture**: Built on `BriaFibo2Transformer2DModel`, using a Perceiver resampler to condense Qwen3-VL hidden states into gist tokens [docs/source/en/api/models/transformer_bria_fibo2.md:13-15]().
- **Image Preprocessing**: `BriaFibo2ImageProcessor` handles resolution scaling, aspect ratio matching, and mask grey-out operations [src/diffusers/pipelines/bria_fibo2/image_processor.py:23-121]().

Sources: [docs/source/en/api/pipelines/bria_fibo2.md:13-101](), [docs/source/en/api/models/transformer_bria_fibo2.md:13-15](), [src/diffusers/pipelines/bria_fibo2/image_processor.py:23-121]()

---

## 4. Summary Table of DiT Pipelines

| Pipeline Class | Transformer Model | Text Encoder(s) | Scheduler | Notable Features |
| -------------- | ----------------- | --------------- | --------- | ---------------- |
| `StableDiffusion3Pipeline` | `SD3Transformer2DModel` | 2x CLIP + T5-XXL | `FlowMatchEulerDiscreteScheduler` | MMDiT joint attention, IP-Adapter |
| `QwenImage21Pipeline` | `QwenImage21Transformer2DModel` | `Qwen3VLForConditionalGeneration` | Flow Match / Custom Sigmas | Block-causal attention, VLM conditioning |
| `BriaFibo2Pipeline` | `BriaFibo2Transformer2DModel` | `Qwen3VLForConditionalGeneration` | `FlowMatchEulerDiscreteScheduler` | Perceiver resampler, JSON structuring |
| `AuraFlowPipeline` | `AuraFlowTransformer2DModel` | `UMT5EncoderModel` | `FlowMatchEulerDiscreteScheduler` | Linear patch embedding, T5 conditioning |
| `SanaPipeline` | `SanaTransformer2DModel` | `Gemma2PreTrainedModel` | `DPMSolverMultistepScheduler` | Linear attention variant, efficient large scale |

Sources: [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_3.md:40-63](), [docs/source/en/api/pipelines/qwenimage21.md:12-105](), [docs/source/en/api/pipelines/bria_fibo2.md:13-22]()

---

## 5. Natural Language to Code Entity Space Mappings

### Stable Diffusion 3 Entity Mapping

```mermaid
flowchart TD
    Prompt["User Prompt Text"] --> CLIP1["CLIPTextModelWithProjection (\"text_encoder\")"]
    Prompt --> CLIP2["CLIPTextModelWithProjection (\"text_encoder_2\")"]
    Prompt --> T5["T5EncoderModel (\"text_encoder_3\")"]
    
    CLIP1 --> MMDiT["SD3Transformer2DModel (\"transformer\")"]
    CLIP2 --> MMDiT
    T5 --> MMDiT
    
    Latent["Input Latent Tensor"] --> MMDiT
    MMDiT --> VAE["AutoencoderKL (\"vae\")"]
    Scheduler["FlowMatchEulerDiscreteScheduler (\"scheduler\")"] --- MMDiT
    VAE --> Image["Final Generated Image"]
```
Sources: [src/diffusers/pipelines/stable_diffusion_3/pipeline_stable_diffusion_3.py:148-169](), [src/diffusers/models/transformers/transformer_sd3.py:79-167]()

### Qwen-Image 2.1 Entity Mapping

```mermaid
flowchart TD
    UserPrompt["Prompt & Condition Images"] --> Processor["Qwen3VLProcessor"]
    Processor --> VLM["Qwen3VLForConditionalGeneration (\"text_encoder\")"]
    VLM --> Transformer["QwenImage21Transformer2DModel (\"transformer\")"]
    Latents["Preprocessed Latents"] --> Transformer
    Transformer --> VAE["AutoencoderKLQwenImage21 (\"vae\")"]
    VAE --> Output["Generated Image Output"]
```
Sources: [docs/source/en/api/pipelines/qwenimage21.md:12-35](), [src/diffusers/modular_pipelines/qwenimage21/encoders.py:48-137]()

---

# Page: Video and Audio Generation Pipelines

# Video and Audio Generation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoder_kl_hunyuan_video15.md](docs/source/en/api/models/autoencoder_kl_hunyuan_video15.md)
- [docs/source/en/api/models/autoencoder_same.md](docs/source/en/api/models/autoencoder_same.md)
- [docs/source/en/api/models/autoencoderkl_cogvideox.md](docs/source/en/api/models/autoencoderkl_cogvideox.md)
- [docs/source/en/api/models/cogvideox_transformer3d.md](docs/source/en/api/models/cogvideox_transformer3d.md)
- [docs/source/en/api/models/hunyuan_video15_transformer_3d.md](docs/source/en/api/models/hunyuan_video15_transformer_3d.md)
- [docs/source/en/api/models/stable_audio_3_transformer.md](docs/source/en/api/models/stable_audio_3_transformer.md)
- [docs/source/en/api/pipelines/ltx2.md](docs/source/en/api/pipelines/ltx2.md)
- [docs/source/en/api/pipelines/pika_h3_flex.md](docs/source/en/api/pipelines/pika_h3_flex.md)
- [docs/source/en/api/pipelines/pix2pix.md](docs/source/en/api/pipelines/pix2pix.md)
- [docs/source/en/optimization/pruna.md](docs/source/en/optimization/pruna.md)
- [docs/source/en/quantization/torchao.md](docs/source/en/quantization/torchao.md)
- [scripts/convert_pika_h3_flex_to_diffusers.py](scripts/convert_pika_h3_flex_to_diffusers.py)
- [src/diffusers/modular_pipelines/ltx2/before_denoise.py](src/diffusers/modular_pipelines/ltx2/before_denoise.py)
- [src/diffusers/modular_pipelines/ltx2/encoders.py](src/diffusers/modular_pipelines/ltx2/encoders.py)
- [src/diffusers/modular_pipelines/ltx2/modular_blocks_ltx2.py](src/diffusers/modular_pipelines/ltx2/modular_blocks_ltx2.py)
- [src/diffusers/modular_pipelines/ltx2/modular_blocks_ltx25.py](src/diffusers/modular_pipelines/ltx2/modular_blocks_ltx25.py)
- [src/diffusers/modular_pipelines/pika_h3_flex/__init__.py](src/diffusers/modular_pipelines/pika_h3_flex/__init__.py)
- [src/diffusers/pipelines/ltx2/pipeline_ltx2.py](src/diffusers/pipelines/ltx2/pipeline_ltx2.py)
- [src/diffusers/pipelines/ltx2/pipeline_ltx2_condition.py](src/diffusers/pipelines/ltx2/pipeline_ltx2_condition.py)
- [src/diffusers/pipelines/ltx2/pipeline_ltx2_ic_lora.py](src/diffusers/pipelines/ltx2/pipeline_ltx2_ic_lora.py)
- [src/diffusers/pipelines/ltx2/pipeline_ltx2_image2video.py](src/diffusers/pipelines/ltx2/pipeline_ltx2_image2video.py)
- [src/diffusers/pipelines/ltx2/utils.py](src/diffusers/pipelines/ltx2/utils.py)

</details>



Video and audio generation pipelines in `diffusers` extend the diffusion framework from 2D image synthesis to multi-modal spatio-temporal and audio waveform synthesis. These pipelines manage the complex orchestration of temporal autoencoders, multimodal text/image encoders, and 3D transformers or UNets to produce coherent video sequences and synchronized audio tracks.

## Architecture Overview

Video and audio pipelines typically process data in high-dimensional tensor formats (such as 5D video tensors `(batch, num_frames, channels, height, width)` and audio latent sequences). Unlike standard image pipelines, these workflows utilize specialized components:

- **Temporal / 3D VAEs and Vocoders**: Decoders handling frame-to-frame consistency and audio waveform synthesis, such as `AutoencoderKLTemporalDecoder`, `AutoencoderKLCogVideoX`, `AutoencoderKLHunyuanVideo15`, and `LTX2Vocoder` [src/diffusers/pipelines/ltx2/pipeline_ltx2.py:34-59]().
- **3D Transformers/UNets**: Models with causal 3D convolutions, multi-head temporal attention, and rotary position embeddings (RoPE), as implemented in Wan, CogVideoX, HunyuanVideo, and LTX-2.
- **Multimodal Conditioners**: Advanced text and vision encoders such as UMT5, Gemma3/4, and CLIP encoders providing rich joint conditioning.

### T2V System to Code Entity Mapping (Wan Pipeline Example)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["'A cat and a dog baking a cake'"]
        NegPrompt["'low quality, blurry'"]
    end

    subgraph "CodeEntitySpace_WanPipeline"
        Tokenizer["AutoTokenizer (UMT5)"]
        TextEncoder["UMT5EncoderModel"]
        Transformer["WanTransformer3DModel"]
        Scheduler["FlowMatchEulerDiscreteScheduler"]
        VAE["AutoencoderKLWan"]
        Processor["VideoProcessor"]
    end

    Prompt --> Tokenizer
    Tokenizer --> TextEncoder
    TextEncoder -->|prompt_embeds| Transformer
    NegPrompt --> Tokenizer
    
    Transformer -->|denoised_latents| Scheduler
    Scheduler -->|loop| Transformer
    
    Scheduler -->|final_latents| VAE
    VAE -->|video_tensor| Processor
    Processor --> Output["export_to_video()"]
```

Sources:  
[src/diffusers/pipelines/wan/pipeline_wan.py:96-156]()  
[src/diffusers/pipelines/wan/pipeline_wan_i2v.py:47-92]()

---

## AnimateDiff Pipeline

AnimateDiff enables text-to-video generation by inserting a `MotionAdapter` into a stable diffusion UNet architecture. This approach allows motion generation without needing per-model tuning, leveraging a motion-aware adapter to enhance the UNet.

### Implementation

- The core class is `AnimateDiffPipeline`, inheriting from `DiffusionPipeline` and multiple mixins such as `StableDiffusionMixin`, `TextualInversionLoaderMixin`, and `IPAdapterMixin` for extensible conditioning [src/diffusers/pipelines/animatediff/pipeline_animatediff.py:78-87]().
- The pipeline converts a standard `UNet2DConditionModel` into a `UNetMotionModel` by injecting the `MotionAdapter` [src/diffusers/pipelines/animatediff/pipeline_animatediff.py:137-138]().
- It employs the `AnimateDiffFreeNoiseMixin` to handle longer videos via free noise windowing attention mechanisms [src/diffusers/pipelines/animatediff/pipeline_animatediff.py:85]().
- Variants include:
  - `AnimateDiffVideoToVideoPipeline` for video-to-video generation.
  - `AnimateDiffControlNetPipeline` supports spatial conditioning with ControlNet.

**Pipeline Class Relation:**

```mermaid
graph LR
    AnimateDiffPipeline["AnimateDiffPipeline"]
    MotionAdapter["MotionAdapter"]
    UNet2DConditionModel["UNet2DConditionModel"]
    UNetMotionModel["UNetMotionModel"]

    UNet2DConditionModel -->|wrap with| UNetMotionModel
    MotionAdapter -->|injected into| UNetMotionModel
    AnimateDiffPipeline --> MotionAdapter
    AnimateDiffPipeline --> UNetMotionModel
```

Sources:  
[src/diffusers/pipelines/animatediff/pipeline_animatediff.py:78-151]()  
[src/diffusers/pipelines/animatediff/pipeline_animatediff_video2video.py:39-40]()

---

## CogVideoX

CogVideoX focuses on high-resolution video generation through a 3D causal VAE and an expert transformer:

### Key Components

- **Causal VAE**: `AutoencoderKLCogVideoX` enforces causal ordering in frames using `CogVideoXCausalConv3d`, preventing temporal flickering via masked convolutions [docs/source/en/api/models/autoencoderkl_cogvideox.md:12-29]().
- **Transformer Architecture**: Uses `CogVideoXTransformer3DModel` as an expert diffusion transformer for 3D spatio-temporal modeling [docs/source/en/api/models/cogvideox_transformer3d.md:12-26]().

Sources:  
[docs/source/en/api/models/autoencoderkl_cogvideox.md:1-37]()  
[docs/source/en/api/models/cogvideox_transformer3d.md:1-30]()

---

## HunyuanVideo and HunyuanVideo 1.5

HunyuanVideo is a large-scale diffusion transformer designed with a "dual-stream to single-stream" architecture, separately processing video and text tokens before fusion. HunyuanVideo 1.5 introduces upgraded 3D VAEs and transformer variants.

### Characteristics and Optimization

- **AutoencoderKLHunyuanVideo15**: The 3D variational autoencoder with KL loss used in HunyuanVideo 1.5, supporting tiling (`enable_tiling`) to prevent out-of-memory errors on high-resolution video latents [docs/source/en/api/models/autoencoder_kl_hunyuan_video15.md:12-25]().
- **HunyuanVideo15Transformer3DModel**: The 3D diffusion transformer model powering HunyuanVideo 1.5 [docs/source/en/api/models/hunyuan_video15_transformer_3d.md:12-23]().

Sources:  
[docs/source/en/api/models/autoencoder_kl_hunyuan_video15.md:1-36]()  
[docs/source/en/api/models/hunyuan_video15_transformer_3d.md:1-30]()

---

## LTX-Video and LTX-2 Pipelines

LTX-Video and LTX-2 utilize highly compressed 3D Video-VAE architectures and support joint video-and-audio generation.

### Pipeline Variants Overview

| Pipeline Class               | Purpose                   | Notable Feature                              |
|-----------------------------|---------------------------|----------------------------------------------|
| `LTXPipeline`               | Text-to-Video generation  | Standard text-to-video diffusion             |
| `LTXImageToVideoPipeline`   | Image-conditioned video   | Takes an input image as a conditioning source|
| `LTX2Pipeline`              | Joint Video & Audio T2V   | Generates synchronized video and stereo audio|
| `LTX2ImageToVideoPipeline`  | Joint Video & Audio I2V   | Image conditioning with audio generation     |

- **LTX-2 Integration**: The `LTX2Pipeline` and `LTX2ImageToVideoPipeline` integrate `AutoencoderKLLTX2Video`, `AutoencoderKLLTX2Audio`, `LTX2VideoTransformer3DModel`, and `LTX2Vocoder` to output synchronized video tensors and audio waveforms [src/diffusers/pipelines/ltx2/pipeline_ltx2.py:34-59](), [src/diffusers/pipelines/ltx2/pipeline_ltx2_image2video.py:34-59]().

Sources:  
[src/diffusers/pipelines/ltx2/pipeline_ltx2.py:34-105]()  
[src/diffusers/pipelines/ltx2/pipeline_ltx2_image2video.py:34-110]()

---

## Wan Transformer Family (Wan2.1)

Wan pipelines include Text-to-Video, Image-to-Video (I2V), and Video-to-Video (V2V) support using a state-of-the-art 3D transformer.

### Image-to-Video Pipeline Data Flow

```mermaid
graph LR
    Img["Input Image (PIL Image)"]
    Txt["Prompt String"]
    CLIP["CLIPVisionModel"]
    T5["UMT5EncoderModel"]
    Transformer["WanTransformer3DModel"]
    Scheduler["FlowMatchEulerDiscreteScheduler"]
    VAE["AutoencoderKLWan"]
    VideoOut["VideoProcessor and export"]

    Img --> CLIP
    Txt --> T5
    CLIP -->|image_embeds| Transformer
    T5 -->|prompt_embeds| Transformer

    Transformer <--> Scheduler
    Scheduler -->|Final Latents| VAE
    VAE --> VideoOut
```

Sources:  
[src/diffusers/pipelines/wan/pipeline_wan_i2v.py:127-155]()  
[src/diffusers/pipelines/wan/pipeline_wan.py:96-125]()  
[src/diffusers/models/transformers/transformer_wan.py:68-162]()

---

## Stable Video Diffusion (SVD)

Stable Video Diffusion is an image-to-video pipeline that uses a spatio-temporal UNet conditioned on an input image's features extracted by a frozen CLIP vision encoder.

### Key Details

- The pipeline uses a `CLIPVisionModelWithProjection` as image encoder to condition the UNet during sampling [src/diffusers/pipelines/stable_video_diffusion/pipeline_stable_video_diffusion.py:157-159]().
- The `AutoencoderKLTemporalDecoder` VAE decodes latents into video frames, maintaining temporal consistency [src/diffusers/pipelines/stable_video_diffusion/pipeline_stable_video_diffusion.py:155]().
- Employs `EulerDiscreteScheduler` with custom timestep/sigma retrieval via `retrieve_timesteps` [src/diffusers/pipelines/stable_video_diffusion/pipeline_stable_video_diffusion.py:74-130]().

Sources:  
[src/diffusers/pipelines/stable_video_diffusion/pipeline_stable_video_diffusion.py:147-178]()  
[src/diffusers/models/autoencoders/vae.py:30]()

---

## Audio Generation Pipelines

Audio generation models in `diffusers` extend the flow-matching and diffusion transformer architectures to audio waveform and stereo music generation.

### Stable Audio 3 Architecture

- **StableAudio3DiTModel**: A rectified-flow velocity-prediction Diffusion Transformer (DiT) for audio generation [docs/source/en/api/models/stable_audio_3_transformer.md:13-16](). Each `StableAudio3DiTBlock` performs self-attention (with RoPE), cross-attention (attending to T5Gemma text tokens), and SwiGLU feed-forward projections [docs/source/en/api/models/stable_audio_3_transformer.md:18-22]().
- **AutoencoderSAME**: The Semantically-Aligned Music Encoder (SAME) compresses stereo audio waveforms into a compact latent sequence and reconstructs them via `SAMETransformerResamplingBlock` modules [docs/source/en/api/models/autoencoder_same.md:13-20]().

Sources:  
[docs/source/en/api/models/stable_audio_3_transformer.md:1-39]()  
[docs/source/en/api/models/autoencoder_same.md:1-42]()

---

## Modular and Multi-Task Pipelines: Pika H3 Flex

Pika H3 Flex post-trains MiniMax-H3 into a six-step video-and-audio generator using modular pipeline blocks and PEFT adapters (`fl2va` and `ref2va` adapters) [docs/source/en/api/pipelines/pika_h3_flex.md:20-28]().

- **Modular Integration**: Managed via `ModularPipeline` and `ComponentsManager`, allowing component sharing and offloading across models [docs/source/en/api/pipelines/pika_h3_flex.md:36-80]().

Sources:  
[docs/source/en/api/pipelines/pika_h3_flex.md:1-101]()

---

# Summary Diagram Connecting Natural Language Pipelines to Key Code Entities

```mermaid
graph TB
    subgraph "NLSpace"
        AnimateDiff_Txt["AnimateDiff Text Prompt"]
        CogVideoX_Txt["CogVideoX Text Prompt"]
        HunyuanVideo_Txt["HunyuanVideo Text Prompt"]
        Wan_Txt["Wan Text Prompt and Image"]
        LTX2_Txt["LTX-2 Video/Audio Prompt"]
        Audio_Txt["Stable Audio Prompt"]
    end

    subgraph "CodeEntities"
        AnimateDiff_Pipe["AnimateDiffPipeline (pipeline_animatediff.py)"]
        CogVideoX_Pipe["CogVideoXPipeline (pipeline_cogvideox.py)"]
        HunyuanVideo_Pipe["HunyuanVideoPipeline (pipeline_hunyuan_video.py)"]
        Wan_T2V_Pipe["WanPipeline (pipeline_wan.py)"]
        LTX2_Pipe["LTX2Pipeline (pipeline_ltx2.py)"]
        Audio_Model["StableAudio3DiTModel (transformer_stable_audio3.py)"]
    end

    AnimateDiff_Txt --> AnimateDiff_Pipe
    CogVideoX_Txt --> CogVideoX_Pipe
    HunyuanVideo_Txt --> HunyuanVideo_Pipe
    Wan_Txt --> Wan_T2V_Pipe
    LTX2_Txt --> LTX2_Pipe
    Audio_Txt --> Audio_Model
```

Sources: Aggregated from referenced pipeline and model files across diffusers codebase.

---

# Page: Modular Pipeline System

# Modular Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/references/modular.md](.ai/references/modular.md)
- [docs/source/en/installation.md](docs/source/en/installation.md)
- [docs/source/en/modular_diffusers/modular_pipeline.md](docs/source/en/modular_diffusers/modular_pipeline.md)
- [docs/source/en/modular_diffusers/quickstart.md](docs/source/en/modular_diffusers/quickstart.md)
- [docs/source/en/using-diffusers/callback.md](docs/source/en/using-diffusers/callback.md)
- [docs/source/en/using-diffusers/loading.md](docs/source/en/using-diffusers/loading.md)
- [src/diffusers/modular_pipelines/anima/encoders.py](src/diffusers/modular_pipelines/anima/encoders.py)
- [src/diffusers/modular_pipelines/anima/modular_pipeline.py](src/diffusers/modular_pipelines/anima/modular_pipeline.py)
- [src/diffusers/modular_pipelines/components_manager.py](src/diffusers/modular_pipelines/components_manager.py)
- [src/diffusers/modular_pipelines/cosmos/modular_pipeline.py](src/diffusers/modular_pipelines/cosmos/modular_pipeline.py)
- [src/diffusers/modular_pipelines/ltx/decoders.py](src/diffusers/modular_pipelines/ltx/decoders.py)
- [src/diffusers/modular_pipelines/modular_pipeline.py](src/diffusers/modular_pipelines/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline_utils.py](src/diffusers/modular_pipelines/modular_pipeline_utils.py)
- [tests/modular_pipelines/anima/test_modular_pipeline_anima.py](tests/modular_pipelines/anima/test_modular_pipeline_anima.py)
- [tests/modular_pipelines/minimax_h3/test_modular_pipeline_minimax_h3.py](tests/modular_pipelines/minimax_h3/test_modular_pipeline_minimax_h3.py)
- [tests/modular_pipelines/test_components_manager.py](tests/modular_pipelines/test_components_manager.py)
- [tests/modular_pipelines/test_conditional_pipeline_blocks.py](tests/modular_pipelines/test_conditional_pipeline_blocks.py)
- [tests/modular_pipelines/testing_utils/common.py](tests/modular_pipelines/testing_utils/common.py)

</details>



The **Modular Pipeline System** in the `diffusers` library provides a highly decomposable, lazy-loading, and reusable pipeline architecture [docs/source/en/modular_diffusers/modular_pipeline.md:13-18](). It departs from monolithic pipeline classes by structuring complex diffusion workflows as compositions of discrete, reusable functional blocks called `ModularPipelineBlocks` [docs/source/en/modular_diffusers/quickstart.md:15](). This system supports diverse tasks including text-to-image, video generation, image-to-image, inpainting, and multi-modal conditional flows by flexibly wiring modular components and dynamically switching workflows [docs/source/en/modular_diffusers/quickstart.md:84-118]().

---

## Core Architecture and Data Flow

The modular pipeline system centers around three key abstractions that together enable modular composition, component isolation, and dynamic execution:

- **`ModularPipelineBlocks`**: The building blocks representing functional pipeline steps, responsible for defining expected components, inputs, intermediate outputs, and computation logic [docs/source/en/modular_diffusers/modular_pipeline.md:15-21]().
- **`PipelineState` and `BlockState`**: Global and block-scoped data containers managing pipeline inputs, typed parameters, and intermediate outputs [docs/source/en/modular_diffusers/modular_pipeline.md:107-123]().
- **`ComponentsManager`**: The lifecycle and memory manager for model components (e.g., UNets, VAEs, Transformers), handling lazy loading and GPU/CPU memory offloading [docs/source/en/modular_diffusers/quickstart.md:26-42]().

### Modular Pipeline Execution Architecture

```mermaid
graph TD
    subgraph "ModularPipeline [src/diffusers/modular_pipelines/modular_pipeline.py]"
        MP_CALL["ModularPipeline.__call__"]
        PS["PipelineState"]
        BLOCKS["ModularPipelineBlocks"]
    end

    subgraph "Execution Logic [runtime]"
        B1["SubBlock 1: TextEncoderStep"]
        B2["SubBlock 2: DenoiseStep"]
        B3["SubBlock 3: VaeDecoderStep"]
    end

    subgraph "Component Management [src/diffusers/modular_pipelines/components_manager.py]"
        CM["ComponentsManager"]
        MODELS["Model Components (Transformer, VAE, Schedulers)"]
    end

    MP_CALL -->|"1. Initialize PipelineState"| PS
    MP_CALL -->|"2. Execute block sequence"| BLOCKS
    BLOCKS --> B1
    B1 -->|"Read/Write BlockState"| PS
    B1 -->|"Access model components via"| CM
    CM -->|"CustomOffloadHook / AutoOffloadStrategy"| MODELS
    PS --> B2
    B2 --> B3
    B3 --> MP_CALL["Return generated images"]
```

Sources: `[src/diffusers/modular_pipelines/modular_pipeline.py:1-52]()`, `[src/diffusers/modular_pipelines/components_manager.py:44-122]()`

---

## Modular Pipeline Classes and Component Specification

[`ModularPipeline`] wraps [`~modular_pipelines.ModularPipelineBlocks`] into an executable pipeline that loads models and executes the computational steps defined in the blocks [docs/source/en/modular_diffusers/modular_pipeline.md:13-16](). Unlike [`DiffusionPipeline`] which loads all models immediately upon instantiation, `ModularPipeline` uses **lazy loading**: `from_pretrained` reads the configuration and component specifications without loading model weights into memory until [`~ModularPipeline.load_components`] is explicitly invoked [docs/source/en/modular_diffusers/modular_pipeline.md:17]().

### Component Specification (`ComponentSpec`)

Components are declared using `ComponentSpec` [src/diffusers/modular_pipelines/modular_pipeline_utils.py:97-126](), specifying their expected type, subfolder, revision, and pretrained source path:

| Attribute | Description |
|---|---|
| `name` | Identifier key for the component in the component dictionary [src/diffusers/modular_pipelines/modular_pipeline_utils.py:106]() |
| `type_hint` | Expected class type for validation (e.g., `UNet2DConditionModel`, `PreTrainedModel`) [src/diffusers/modular_pipelines/modular_pipeline_utils.py:107]() |
| `pretrained_model_name_or_path` | Repository ID or local path to load weights or config from [src/diffusers/modular_pipelines/modular_pipeline_utils.py:121]() |
| `subfolder` | Subdirectory inside repository [src/diffusers/modular_pipelines/modular_pipeline_utils.py:122]() |
| `default_creation_method` | Instantiation mode: `"from_pretrained"` or `"from_config"` [src/diffusers/modular_pipelines/modular_pipeline_utils.py:125]() |

Sources: `[src/diffusers/modular_pipelines/modular_pipeline.py:84-109](), [src/diffusers/modular_pipelines/modular_pipeline_utils.py:97-126]()`

---

## State Management: PipelineState and BlockState

Data exchange between blocks relies on two hierarchical state containers:

- **`PipelineState`**: A global key-value store holding all named data passed across pipeline blocks. It tracks input/output parameter mappings and stores intermediate tensors.
- **`BlockState`**: A block-scoped view of `PipelineState`. It filters and exposes only the inputs and outputs declared by the specific block as attributes, improving encapsulation and type safety [docs/source/en/modular_diffusers/quickstart.md:141-148]().

Blocks read their required inputs from `BlockState`, perform computations, write updated attributes back to `BlockState`, and sync changes back into the global `PipelineState`.

### State Management Code-to-Logic Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        PS["PipelineState (src/diffusers/modular_pipelines/modular_pipeline.py)"]
        BS["BlockState (src/diffusers/modular_pipelines/modular_pipeline.py)"]
        IP["InputParam (src/diffusers/modular_pipelines/modular_pipeline_utils.py)"]
        OP["OutputParam (src/diffusers/modular_pipelines/modular_pipeline_utils.py)"]
    end

    subgraph "Logical Function"
        GlobalStore["Global Key-Value Store Across Pipeline Execution"]
        ScopedView["Block-Scoped Filtered View for Individual Steps"]
        DeclInput["Typed Input Parameter Declaration & Defaults"]
        DeclOutput["Typed Intermediate Output Declaration"]
    end

    PS --- GlobalStore
    BS --- ScopedView
    IP --- DeclInput
    OP --- DeclOutput
```

Sources: `[src/diffusers/modular_pipelines/modular_pipeline.py:1-68](), [src/diffusers/modular_pipelines/modular_pipeline_utils.py:97-178]()`

---

## Components Manager and Memory Offload

The `ComponentsManager` orchestrates the lifecycle and memory placement of model components across different workflows [src/diffusers/modular_pipelines/components_manager.py:44-174](). It integrates with PyTorch and Accelerate hooks to enable automated CPU offloading and VRAM conservation [docs/source/en/modular_diffusers/quickstart.md:26-42]().

### Key Memory Management Classes

- **`CustomOffloadHook`**: A `ModelHook` subclass that offloads a model to CPU until its `forward` pass is called, ensuring the model and its inputs reside on the execution device [src/diffusers/modular_pipelines/components_manager.py:44-121]().
- **`UserCustomOffloadHook`**: Wraps a model and its `CustomOffloadHook`, providing clean `.attach()`, `.remove()`, and `.offload()` APIs [src/diffusers/modular_pipelines/components_manager.py:123-148]().
- **`AutoOffloadStrategy`**: Monitors available device VRAM and calculates the optimal combination of resident models to offload when an incoming model requires memory [src/diffusers/modular_pipelines/components_manager.py:162-174]().

### Components Manager Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        CM["ComponentsManager (src/diffusers/modular_pipelines/components_manager.py)"]
        COH["CustomOffloadHook (src/diffusers/modular_pipelines/components_manager.py)"]
        UCOH["UserCustomOffloadHook (src/diffusers/modular_pipelines/components_manager.py)"]
        AOS["AutoOffloadStrategy (src/diffusers/modular_pipelines/components_manager.py)"]
    end

    subgraph "Logical Function"
        Manager["Central Component Lifecycle & Device Orchestration"]
        PreForward["Pre-Forward Hook Triggering Device Placement"]
        HookWrapper["Module Attachment and Offload Control API"]
        VRAMCalc["Dynamic VRAM Freeing & Least-Cost Offload Selection"]
    end

    CM --- Manager
    COH --- PreForward
    UCOH --- HookWrapper
    AOS --- VRAMCalc
```

Sources: `[src/diffusers/modular_pipelines/components_manager.py:44-174]()`

---

## Per-Model Modular Block Families and Workflows

The `MODULAR_PIPELINE_MAPPING` registry maps model repository types and checkpoints to specific modular pipeline classes and block families [src/diffusers/modular_pipelines/modular_pipeline.py:112-197](). Different model architectures implement custom block pipelines to handle unique text encoders, diffusion transformers (DiTs), video conditioning, and specialized sampling schedulers.

### Supported Modular Block Families

- **Stable Diffusion XL & SD3**: Uses `StableDiffusionXLModularPipeline` and `StableDiffusion3ModularPipeline` for dual text encoding, VAE encoding/decoding, and DiT/UNet denoising [src/diffusers/modular_pipelines/modular_pipeline.py:186-187]().
- **Flux & Flux2 / Flux3**: Implements `FluxModularPipeline`, `Flux2ModularPipeline`, and `Flux3ModularPipeline` families with specialized transformer blocks and flow-matching schedulers [src/diffusers/modular_pipelines/modular_pipeline.py:193-197]().
- **Wan & WanAnimate**: Supports `WanModularPipeline`, `WanImage2VideoModularPipeline`, `WanAnimate2ModularPipeline`, and distilled variants via mapping functions like `_wan_map_fn` and `_wan_i2v_map_fn` [src/diffusers/modular_pipelines/modular_pipeline.py:144-162, 188-192]().
- **Cosmos Omni**: Implements `Cosmos3OmniModularPipeline` and `Cosmos3DistilledModularPipeline`, handling multimodal audio, video generation, and text-vision segmentation steps [src/diffusers/modular_pipelines/cosmos/modular_pipeline.py:7-130]().
- **Anima & Qwen-Image**: Provides `AnimaModularPipeline` and `QwenImage21ModularPipeline` with auto-resolution block variants supporting text-to-image, image-to-image, and inpainting workflows [tests/modular_pipelines/anima/test_modular_pipeline_anima.py:23-26, 110-112]().

Sources: `[src/diffusers/modular_pipelines/modular_pipeline.py:112-197](), [src/diffusers/modular_pipelines/cosmos/modular_pipeline.py:7-130](), [tests/modular_pipelines/anima/test_modular_pipeline_anima.py:23-57]()`

---

# References and Sources

- Modular pipeline base class and mapping registry: `[src/diffusers/modular_pipelines/modular_pipeline.py:1-197]()`
- Component specifications and helper utilities: `[src/diffusers/modular_pipelines/modular_pipeline_utils.py:60-126]()`
- Components manager and auto-offload hooks: `[src/diffusers/modular_pipelines/components_manager.py:44-174]()`
- Modular pipeline quickstart guide: `[docs/source/en/modular_diffusers/quickstart.md:1-110]()`
- Cosmos 3 modular pipeline implementation: `[src/diffusers/modular_pipelines/cosmos/modular_pipeline.py:7-130]()`
- Anima modular pipeline tests and workflow structures: `[tests/modular_pipelines/anima/test_modular_pipeline_anima.py:23-72]()`

---

# Page: Guidance Techniques

# Guidance Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/loaders/lora.md](docs/source/en/api/loaders/lora.md)
- [docs/source/en/api/pipelines/animatediff.md](docs/source/en/api/pipelines/animatediff.md)
- [docs/source/en/api/pipelines/audioldm2.md](docs/source/en/api/pipelines/audioldm2.md)
- [docs/source/en/api/pipelines/aura_flow.md](docs/source/en/api/pipelines/aura_flow.md)
- [docs/source/en/api/pipelines/latte.md](docs/source/en/api/pipelines/latte.md)
- [docs/source/en/api/pipelines/lumina.md](docs/source/en/api/pipelines/lumina.md)
- [docs/source/en/api/pipelines/pag.md](docs/source/en/api/pipelines/pag.md)
- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_xl.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_xl.md)
- [docs/source/en/conceptual/contribution.md](docs/source/en/conceptual/contribution.md)
- [docs/source/en/conceptual/ethical_guidelines.md](docs/source/en/conceptual/ethical_guidelines.md)
- [docs/source/en/using-diffusers/controlling_generation.md](docs/source/en/using-diffusers/controlling_generation.md)

</details>



This page provides an in-depth technical overview of guidance techniques in `diffusers`, covering the modular **Guiders System**, Classifier-Free Guidance (CFG), Perturbed-Attention Guidance (PAG), SkipLayerGuidance, PAG pipelines, and other advanced guidance algorithms. It details their implementation, data flow, and integration into modern pipeline designs.

---

## 1. The Guiders System

The guiders system abstracts guidance logic away from pipeline internals, encapsulating algorithms within independent objects in the `diffusers.guiders` module. This design provides a uniform interface to implement, reuse, and extend different guidance strategies.

### Core Guidance Classes

The following classes represent the major guiders implemented as first-class objects:

| Class Name                     | Description                                                                                         | Location                                   |
|-------------------------------|-------------------------------------------------------------------------------------------------|--------------------------------------------|
| `BaseGuidance`                | Abstract base class for all guiders, defining the core interface for guidance computation.         | [src/diffusers/__init__.py:175-189]()     |
| `ClassifierFreeGuidance`      | Classic CFG implementation blending conditional and unconditional noise predictions via a scale. | [src/diffusers/__init__.py:189-197]()     |
| `PerturbedAttentionGuidance` | Implements Perturbed Attention Guidance (PAG) by perturbing self-attention maps during denoising.| [src/diffusers/__init__.py:198-205]()     |
| `SkipLayerGuidance`           | Applies guidance by selectively skipping layers during denoising to influence generation results.| [src/diffusers/__init__.py:206-213]()     |
| `SmoothedEnergyGuidance`      | Employs energy-based smoothing for guiding sampling decisions.                                    | [src/diffusers/__init__.py:214-221]()     |
| `AutoGuidance`                | A unified interface that manages automatic selection or combination of guidance strategies.       | [src/diffusers/__init__.py:172-175]()     |

### Additional Guidance Variants

- `AdaptiveProjectedGuidance` / `AdaptiveProjectedMixGuidance`: Advanced guidance variants projecting guidance signals adaptively for enhanced stability and control.
- `TangentialClassifierFreeGuidance`: A geometric variant of CFG.
- `ClassifierFreeZeroStarGuidance`: Specialized CFG variant tailored for zero-shot tasks.
- `FrequencyDecoupledGuidance`: Applies guidance selectively across specific frequency components.

All classes maintain a standardized interface supporting methods like `from_config()`, `from_pretrained()`, and a primary guidance computation function that modifies or combines raw noise predictions from the underlying model.

Sources: [src/diffusers/__init__.py:170-203](), [src/diffusers/utils/dummy_pt_objects.py:5-183]()

---

## 2. Guidance Data Flow

Guidance is applied during the iterative denoising inference loop. The diffusion pipeline (`DiffusionPipeline`) invokes the model (UNet or Transformer variant) to generate predictions for the next noise latent.

These raw predictions are passed to a `Guider` object (`BaseGuidance` subclasses), which modifies or combines them based on the specific guidance algorithm (e.g., conditioning scale, perturbed attention maps, layer skipping). The refined prediction is subsequently used by the scheduler (`SchedulerMixin`) to compute the next latent in the reverse diffusion process.

### Diagram: Guidance Execution Flow and Code Mapping

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        DP["DiffusionPipeline"]
        UNET["UNet / Transformer Model"]
        GUIDER["BaseGuidance & Subclasses"]
        SCHED["SchedulerMixin"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        direction TB
        PRED["Model's Raw Predictions"]
        CALC["Guidance Computation"]
        STEP["Scheduler Step"]
    end

    DP -- "invokes __call__()" --> UNET
    UNET -- "generates noise_pred/sample" --> GUIDER
    GUIDER -- "compute_guidance()" --> DP
    DP -- "calls step()" --> SCHED
    SCHED -- "updates sample" --> DP

    PRED -.-> UNET
    CALC -.-> GUIDER
    STEP -.-> SCHED
```

This architecture cleanly separates:
1. The model forward pass producing raw noise predictions.
2. Guider objects applying guidance algorithms.
3. The scheduler controlling diffusion timestep progression.

Sources: [src/diffusers/pipelines/pipeline_utils.py:50-59](), [src/diffusers/__init__.py:170-203](), [src/diffusers/schedulers/__init__.py:39-84]()

---

## 3. Perturbed-Attention Guidance (PAG)

Perturbed-Attention Guidance (PAG) is a sampling guidance technique that improves sample quality across unconditional and conditional settings without requiring additional training or external modules [docs/source/en/api/pipelines/pag.md:13-25](). It works by perturbing self-attention maps in the diffusion U-Net or transformer internal layers, substituting them with identity matrices to generate intermediate degraded samples, and guiding the solver to move away from those degraded states.

### Key Concepts and Implementation

- **No Additional Training**: PAG operates entirely during inference [docs/source/en/api/pipelines/pag.md:19-25]().
- **Layer Perturbation**: Selected self-attention layers are perturbed to temporarily degrade structural coherence [docs/source/en/api/pipelines/pag.md:25]().
- **Guidance Signal**: The denoising process is nudged away from the degraded sample to progressively enhance structure [docs/source/en/api/pipelines/pag.md:25]().

Users specify target layers via `pag_applied_layers` during pipeline instantiation [docs/source/en/api/pipelines/pag.md:27-32](). This argument accepts exact layer string identifiers, regular expressions, or lists of strings/regex [docs/source/en/api/pipelines/pag.md:27-32]().

Example layer identifier formatting:
- Full identifier: `"down_blocks.2.attentions.0.transformer_blocks.0.attn1.processor"` [docs/source/en/api/pipelines/pag.md:29]()
- Regex pattern: `"down_blocks.2.(attentions|motion_modules).0.transformer_blocks.0.attn1.processor"` [docs/source/en/api/pipelines/pag.md:30]()

### Supported PAG Pipelines

PAG is integrated into specialized pipeline variants across major model families:

| PAG Pipeline Class                 | Base Pipeline / Model Family             | Reference (AutoPipeline)                      |
|----------------------------------|-----------------------------------------|-----------------------------------------------|
| `StableDiffusionPAGPipeline`     | Stable Diffusion 1.x / 2.1               | [src/diffusers/pipelines/auto_pipeline.py:171-172]() |
| `StableDiffusionXLPAGPipeline`   | Stable Diffusion XL                      | [src/diffusers/pipelines/auto_pipeline.py:173-174]() |
| `StableDiffusion3PAGPipeline`    | Stable Diffusion 3                       | [src/diffusers/pipelines/auto_pipeline.py:92-94]()   |
| `HunyuanDiTPAGPipeline`          | Hunyuan DiT Transformer                  | [src/diffusers/pipelines/auto_pipeline.py:89-90]()   |
| `PixArtSigmaPAGPipeline`         | PixArt Sigma                            | [src/diffusers/pipelines/auto_pipeline.py:90-91]()   |
| `SanaPAGPipeline`                | Sana                                   | [src/diffusers/pipelines/auto_pipeline.py:91-92]()   |

Enabling PAG via `AutoPipelineForText2Image`:

```python
from diffusers import AutoPipelineForText2Image
import torch

pipeline = AutoPipelineForText2Image.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0",
    enable_pag=True,
    pag_applied_layers=["mid"],
    dtype=torch.float16,
)
```

Sources: [docs/source/en/api/pipelines/pag.md:13-60](), [src/diffusers/pipelines/auto_pipeline.py:88-104](), [src/diffusers/pipelines/pag/__init__.py:12-35]()

---

## 4. Modular Integration of Guidance

The modular pipeline system treats guiders as configurable components managed through `ComponentsManager` and invoked explicitly within pipeline blocks (`PipelineBlock`). This design allows swapping or stacking guidance strategies with minimal modifications to pipeline classes.

### Diagram: Modular Guidance Components Mapping

```mermaid
graph LR
    subgraph ModularSystem["Modular Pipeline System"]
        MP["ModularPipeline"]
        CM["ComponentsManager"]
        PB["PipelineBlock"]
    end

    subgraph GuidanceComponents["Guidance Components"]
        CFG["ClassifierFreeGuidance"]
        PAG["PerturbedAttentionGuidance"]
        SLG["SkipLayerGuidance"]
    end

    CM -- "instantiates/configures" --> CFG
    CM -- "instantiates/configures" --> PAG
    CM -- "instantiates/configures" --> SLG
    MP -- "uses" --> CM
    PB -- "calls compute_guidance()" --> CFG
    PB -- "calls compute_guidance()" --> PAG
    PB -- "calls compute_guidance()" --> SLG
```

Most guiders accept scaling parameters like `guidance_scale` or `pag_scale` to control guidance strength. Furthermore, guidance components integrate with memory management systems, allowing offloading to CPU or quantization for memory-constrained environments.

Sources: [src/diffusers/pipelines/auto_pipeline.py:146-182](), [src/diffusers/utils/dummy_pt_objects.py:170-264](), [src/diffusers/__init__.py:170-202]()

---

## Summary Table of Key Classes and Pipelines

| Category          | Names / Classes                      | Location / Example Pipeline                  |
|-------------------|------------------------------------|----------------------------------------------|
| Base Guidance     | `BaseGuidance`                     | `diffusers.guiders`                          |
| Classic CFG       | `ClassifierFreeGuidance`           | `diffusers.guiders`                          |
| PAG Guidance      | `PerturbedAttentionGuidance`       | `diffusers.guiders`                          |
| Skip-Layer        | `SkipLayerGuidance`                 | `diffusers.guiders`                          |
| Automated Guidance| `AutoGuidance`                    | `diffusers.guiders`                          |
| PAG Pipelines     | `StableDiffusionPAGPipeline`, `StableDiffusionXLPAGPipeline`, ... | `diffusers.pipelines.auto_pipeline`         |

Sources: [src/diffusers/__init__.py:170-203](), [src/diffusers/pipelines/auto_pipeline.py:88-104]()

---

# Page: Inference Optimization Hooks and Caching

# Inference Optimization Hooks and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/_redirects.yml](docs/source/en/_redirects.yml)
- [docs/source/en/api/cache.md](docs/source/en/api/cache.md)
- [docs/source/en/api/models/pan2_transformer3d.md](docs/source/en/api/models/pan2_transformer3d.md)
- [docs/source/en/api/pipelines/hunyuandit.md](docs/source/en/api/pipelines/hunyuandit.md)
- [docs/source/en/api/pipelines/marigold.md](docs/source/en/api/pipelines/marigold.md)
- [docs/source/en/api/pipelines/pan2.md](docs/source/en/api/pipelines/pan2.md)
- [docs/source/en/conceptual/philosophy.md](docs/source/en/conceptual/philosophy.md)
- [docs/source/en/index.md](docs/source/en/index.md)
- [docs/source/en/optimization/attention_backends.md](docs/source/en/optimization/attention_backends.md)
- [docs/source/en/optimization/cache.md](docs/source/en/optimization/cache.md)
- [docs/source/en/optimization/overview.md](docs/source/en/optimization/overview.md)
- [scripts/convert_pan2_to_diffusers.py](scripts/convert_pan2_to_diffusers.py)
- [src/diffusers/hooks/_helpers.py](src/diffusers/hooks/_helpers.py)
- [src/diffusers/hooks/mag_cache.py](src/diffusers/hooks/mag_cache.py)
- [src/diffusers/models/transformers/transformer_pan2.py](src/diffusers/models/transformers/transformer_pan2.py)
- [tests/pipelines/flux2/test_pipeline_flux2.py](tests/pipelines/flux2/test_pipeline_flux2.py)
- [tests/pipelines/flux2/test_pipeline_flux2_klein.py](tests/pipelines/flux2/test_pipeline_flux2_klein.py)

</details>



The inference optimization hooks system in `diffusers` provides a modular and extensible framework for integrating advanced memory management and computational speedup techniques directly into the model execution lifecycle. Operating primarily at the submodule granularity (such as transformer blocks and attention processors), this framework enables caching intermediate activations, adaptive layer skipping, group offloading across devices, and dynamic layerwise precision casting.

Sources: [src/diffusers/hooks/hooks.py:15-184](), [src/diffusers/models/cache_utils.py:23-117]()

---

## Hook System Architecture

The core of the optimization hooks system relies on hooking into model forward passes at the submodule level and managing these hooks centrally via registries and mixins.

### Core Components

| Code Entity | Description | Source |
|-------------|-------------|--------|
| `ModelHook` | Abstract base class defining the interface for hooks with lifecycle callbacks: `initialize_hook`, `pre_forward`, `post_forward`, `reset_state`, etc. | [src/diffusers/hooks/hooks.py:95-170]() |
| `HookRegistry` | Manages multiple `ModelHook` instances attached to a `torch.nn.Module`. Ensures execution order of hooks on forward calls. | [src/diffusers/hooks/hooks.py:160-345]() |
| `CacheMixin` | A mixin for models to enable/disable caching techniques cleanly. Calls caching application/removal utilities based on the provided config. | [src/diffusers/models/cache_utils.py:23-117]() |
| `apply_group_offloading` | Registers group offloading hooks on model groups (e.g., blocks or leaves) to manage device and memory transfers during inference. | [src/diffusers/hooks/group_offloading.py:22-175]() |

Sources: [src/diffusers/hooks/hooks.py:95-345](), [src/diffusers/models/cache_utils.py:23-117](), [src/diffusers/hooks/group_offloading.py:22-175]()

### Natural Language to Code Entity Space Bridge

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Cache[""Caching Intermediates""]
        NL_Offload[""Group Offloading""]
        NL_Hooks[""Model Submodule Hooking""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Mixin[""CacheMixin\n(src/diffusers/models/cache_utils.py)""]
        CE_Group[""apply_group_offloading\n(src/diffusers/hooks/group_offloading.py)""]
        CE_Registry[""HookRegistry\n(src/diffusers/hooks/hooks.py)""]
        CE_ModelHook[""ModelHook\n(src/diffusers/hooks/hooks.py)""]
    end

    NL_Cache --> CE_Mixin
    NL_Offload --> CE_Group
    NL_Hooks --> CE_Registry
    CE_Registry --> CE_ModelHook
```
Sources: [src/diffusers/hooks/hooks.py:95-345](), [src/diffusers/models/cache_utils.py:23-117](), [src/diffusers/hooks/group_offloading.py:22-175]()

---

## Caching Mechanisms

Caching techniques accelerate inference by storing intermediate outputs of transformer layers (attention maps, hidden states, K/V projections) and reusing them across denoising steps, exploiting temporal redundancy.

These techniques are exposed via the `CacheMixin.enable_cache(config)` method, dispatching to specific application functions based on the configuration type.

### Summary of Supported Cache Techniques

| Cache Hook / Technique | Use Case | Key Config Class | Application Function | Source |
|-----------------------|----------|------------------|----------------------|--------|
| **TextKVCache** | NucleusMoE image models, reuse text K/V projections across steps | `TextKVCacheConfig` | `apply_text_kv_cache` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/text_kv_cache.py]() |
| **SeaCache** | Cosmos 3 video generation, spectral evolution monitoring | `SeaCacheConfig` | `apply_sea_cache` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/sea_cache.py]() |
| **FirstBlockCache** | Monitor early layer changes to skip later layers in a transformer block | `FirstBlockCacheConfig` | `apply_first_block_cache` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/first_block_cache.py]() |
| **MagCache** | Magnitude-based residual error budget checks for selective block skipping | `MagCacheConfig` | `apply_mag_cache` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/mag_cache.py]() |
| **TaylorSeerCache** | Predict later activations from earlier steps using Taylor expansions | `TaylorSeerCacheConfig` | `apply_taylorseer_cache` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/taylorseer_cache.py]() |
| **PyramidAttentionBroadcast** | Video attention reuse across spatial/temporal/cross attention blocks | `PyramidAttentionBroadcastConfig` | `apply_pyramid_attention_broadcast` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/pyramid_attention_broadcast.py]() |
| **FasterCache** | Attention caching plus optional CFG unconditional branch skipping | `FasterCacheConfig` | `apply_faster_cache` | [docs/source/en/optimization/cache.md:20-29](), [src/diffusers/hooks/faster_cache.py]() |

Sources: [docs/source/en/optimization/cache.md:1-117](), [src/diffusers/models/cache_utils.py:16-117]()

### Caching Architecture and Code Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Config[""Cache Configuration Objects""]
        NL_Apply[""Cache Application Function""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_CacheMixin[""CacheMixin.enable_cache()\n(src/diffusers/models/cache_utils.py)""]
        CE_FirstBlock[""apply_first_block_cache\n(src/diffusers/hooks/first_block_cache.py)""]
        CE_PAB[""apply_pyramid_attention_broadcast\n(src/diffusers/hooks/pyramid_attention_broadcast.py)""]
        CE_Faster[""apply_faster_cache\n(src/diffusers/hooks/faster_cache.py)""]
        CE_Sea[""apply_sea_cache\n(src/diffusers/hooks/sea_cache.py)""]
    end

    NL_Config --> CE_CacheMixin
    NL_Apply --> CE_FirstBlock
    NL_Apply --> CE_PAB
    NL_Apply --> CE_Faster
    NL_Apply --> CE_Sea
    CE_CacheMixin --> CE_FirstBlock
    CE_CacheMixin --> CE_PAB
    CE_CacheMixin --> CE_Faster
    CE_CacheMixin --> CE_Sea
```
Sources: [src/diffusers/models/cache_utils.py:16-117](), [docs/source/en/optimization/cache.md:1-117]()

---

## Memory Management Hooks

### Group Offloading

Group offloading moves groups of modules (e.g., transformer blocks) between devices (GPU, CPU, disk) to maximize VRAM availability while minimizing PCIe overhead.

- Divides model layers into discrete `ModuleGroup` units.
- Supports `block_level` and `leaf_level` granularities.
- Supports asynchronous, non-blocking transfers using CUDA streams.
- Integrates with quantized tensors (`torchao`) to preserve parameter identities.

#### Key Classes

| Class | Role | Source |
|-------|------|--------|
| `ModuleGroup` | Represents a group of modules with parameters and buffers managed as an offloadable unit. | [src/diffusers/hooks/group_offloading.py:115-175]() |
| `GroupOffloadingConfig` | Configuration dataclass specifying onload/offload devices, granularity, and streams. | [src/diffusers/hooks/group_offloading.py:100-112]() |

Sources: [src/diffusers/hooks/group_offloading.py:22-175]()

#### Execution Flow for Group Offloading

```mermaid
sequenceDiagram
    participant Block as "TransformerBlock"
    participant Hook as "GroupOffloadingHook"
    participant Group as "ModuleGroup"
    participant GPU as "GPUDevice"

    Block->>Hook: "pre_forward()"
    Hook->>Group: "onload() - transfer params to GPU"
    Group->>GPU: "non-blocking copy"
    Hook->>Block: "execute forward()"
    Block->>Hook: "post_forward()"
    Hook->>Group: "offload() - transfer params to CPU/disk"
```
Sources: [src/diffusers/hooks/group_offloading.py:22-175]()

---

### Layerwise Casting

Layerwise casting dynamically alters numerical precision for specific submodules during inference to trade off precision for memory and throughput.

- Intercepts forward passes using `ModelHook` callbacks to cast layer parameters and buffers to a target dtype (e.g., `float16`, `bfloat16`, or `float8`) on entry and restore them on exit.

Sources: [src/diffusers/hooks/hooks.py:95-170]()

---

## Summary Table of Inference Optimization Hooks

| Hook Name | Config Class | Main Target | Description |
|-----------|--------------|-------------|-------------|
| **FasterCache** | `FasterCacheConfig` | Attention & CFG | Skip redundant attention and unconditional branches |
| **FirstBlockCache** | `FirstBlockCacheConfig` | Transformer Blocks | Monitor early layer differences and skip later layers |
| **PyramidAttentionBroadcast** | `PyramidAttentionBroadcastConfig` | Attention Blocks | Broadcast attention outputs across denoising timesteps |
| **TaylorSeerCache** | `TaylorSeerCacheConfig` | Block Outputs | Use Taylor expansions to predict activations |
| **MagCache** | `MagCacheConfig` | Residuals | Magnitude-based residual checking for block skipping |
| **SeaCache** | `SeaCacheConfig` | Video Transformers | Spectral evolution aware caching for video models |
| **TextKVCache** | `TextKVCacheConfig` | Text Projections | Reuse text K/V projections across steps |
| **Group Offloading** | `GroupOffloadingConfig` | Module Groups | Asynchronous module movement between GPU/CPU/disk |
| **Layerwise Casting** | N/A | Submodules | Dynamic mixed-precision casting per layer |

Sources: [src/diffusers/hooks/hooks.py:95-345](), [src/diffusers/models/cache_utils.py:16-117](), [src/diffusers/hooks/group_offloading.py:22-175](), [docs/source/en/optimization/cache.md:1-117]()

---

# Page: Legacy and Multi-Stage Pipelines

# Legacy and Multi-Stage Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/pipelines/stable_unclip.md](docs/source/en/api/pipelines/stable_unclip.md)
- [src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl_img2img.py](src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl_img2img.py)
- [src/diffusers/pipelines/cosmos/pipeline_cosmos_video2world.py](src/diffusers/pipelines/cosmos/pipeline_cosmos_video2world.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_img2img.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_img2img.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_inpaint.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_inpaint.py)
- [src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py](src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet_img2img.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_controlnet_img2img.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_img2img.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_img2img.py)
- [src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_inpainting.py](src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_inpainting.py)

</details>



## Purpose and Scope
This page documents legacy and multi-stage pipelines in the Diffusers library (`https://github.com/huggingface/diffusers`). These pipelines combine multiple model stages, cascades, or specialized prior/decoder modules to execute complex generation workflows beyond simple single-stage diffusion. The scope covers:
- Kandinsky prior/decoder multi-stage pipelines (`KandinskyCombinedPipeline`, `KandinskyPriorPipeline`, `KandinskyV22CombinedPipeline`) [`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py:113-176`](), [`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py:135-178`](), [`src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py:107-164`]().
- Stable unCLIP pipelines (`StableUnCLIPPipeline`, `StableUnCLIPImg2ImgPipeline`) [`docs/source/en/api/pipelines/stable_unclip.md:19-121`]().
- DeepFloyd IF superresolution cascades (`IFSuperResolutionPipeline`, `IFPipeline`) [`src/diffusers/pipelines/deepfloyd_if/pipeline_if_superresolution.py:1-193`]().
- Latent Consistency Models (`LatentConsistencyModelImg2ImgPipeline`) [`src/diffusers/pipelines/latent_consistency_models/pipeline_latent_consistency_img2img.py:1-162`]().
- Audio pipelines (`AudioLDM2Pipeline`) [`src/diffusers/pipelines/audioldm2/pipeline_audioldm2.py:149-178`]().
- Deprecated legacy pipelines and migration strategies.

---

## 1. Kandinsky Prior/Decoder Pipelines
The Kandinsky pipeline family splits text-to-image generation into two distinct stages: a prior diffusion model (`PriorTransformer` combined with `UnCLIPScheduler`) that translates text prompts into CLIP image embeddings, and a decoder diffusion model (`UNet2DConditionModel` with `VQModel` / MoVQ decoder) that denoises latents conditioned on those image embeddings.

### Architecture and Implementation
- `KandinskyCombinedPipeline` in [`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py:113-176`]() registers both prior components (`prior_prior`, `prior_image_encoder`, `prior_text_encoder`, `prior_tokenizer`, `prior_scheduler`) and decoder components (`unet`, `scheduler`, `movq`, `text_encoder`, `tokenizer`).
- `KandinskyPriorPipeline` in [`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py:135-178`]() handles embedding approximation and interpolation (`interpolate()` method).
- `KandinskyV22CombinedPipeline` in [`src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py:107-164`]() implements version 2.2 combining `KandinskyV22PriorPipeline` and `KandinskyV22Pipeline`.
- Memory offloading is managed via `model_cpu_offload_seq = "text_encoder->unet->movq->prior_prior->prior_image_encoder->prior_text_encoder"` [`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py:145-145`]().

### Data Flow Diagram (Natural Language to Code Entity Space)

Title: "Kandinsky Multi-Stage Pipeline Execution Flow"
```mermaid
flowchart TD
    Prompt["User Text Prompt"] --> PriPipe["KandinskyPriorPipeline.from_pretrained()"]
    PriPipe --> PriorTrans["PriorTransformer / prior_scheduler"]
    PriorTrans --> Emb["CLIP Image Embeddings (image_embeds)"]
    Emb --> DecPipe["KandinskyCombinedPipeline / KandinskyV22CombinedPipeline"]
    DecPipe --> UnetDec["UNet2DConditionModel / scheduler"]
    UnetDec --> MoVQ["VQModel (movq decode)"]
    MoVQ --> OutputImg["Image Output (PIL.Image / Tensor)"]

    subgraph CodeClasses ["Code Entity Space"]
        PriPipe
        PriorTrans
        DecPipe
        UnetDec
        MoVQ
    end
```
Sources:
[`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py:113-176`](),
[`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_prior.py:135-178`](),
[`src/diffusers/pipelines/kandinsky2_2/pipeline_kandinsky2_2_combined.py:107-164`]()

---

## 2. Stable unCLIP Pipelines
Stable unCLIP models are fine-tuned from Stable Diffusion checkpoints to condition generation directly on CLIP image embeddings alongside text embeddings.

### Architecture and Implementation
- `StableUnCLIPPipeline` in [`docs/source/en/api/pipelines/stable_unclip.md:104-104`]() integrates a prior model (such as Karlo / `PriorTransformer`) with a modified Stable Diffusion decoder pipeline (`UnCLIPScheduler`).
- `StableUnCLIPImg2ImgPipeline` in [`docs/source/en/api/pipelines/stable_unclip.md:114-114`]() accepts initial images and a `noise_level` parameter to control variation strength.
- Key modules include `PriorTransformer`, `UnCLIPScheduler`, and standard Stable Diffusion UNet and VAE components.

### Data Flow Diagram

Title: "Stable unCLIP Text-to-Image and Variation Architecture"
```mermaid
flowchart LR
    Text["Text Prompt / Image Input"] --> P["Prior / Encoder Stage"]
    P --> Embeds["CLIP Image Embeddings + noise_level"]
    Embeds --> Dec["StableUnCLIPPipeline / StableUnCLIPImg2ImgPipeline"]
    Dec --> Unet["UNet2DConditionModel"]
    Dec --> Sched["UnCLIPScheduler / DDPMScheduler"]
    Dec --> Vae["AutoencoderKL"]
    Vae --> Out["Generated Image Output"]

    subgraph CodeSpace ["StableUnCLIP Code Entities"]
        Dec
        Unet
        Sched
        Vae
    end
```
Sources:
[`docs/source/en/api/pipelines/stable_unclip.md:19-121`]()

---

## 3. DeepFloyd IF Superresolution Cascades
DeepFloyd IF pipelines implement a multi-stage cascade architecture for text-to-image generation at scale, utilizing T5 text encoders and cascaded UNet superresolution modules.

### Architecture and Implementation
- Stage I: `IFPipeline` generates low-resolution base images (e.g., 64x64) from T5 text embeddings (`T5EncoderModel`).
- Stage II & III: `IFSuperResolutionPipeline` in [`src/diffusers/pipelines/deepfloyd_if/pipeline_if_superresolution.py:1-193`]() scales images up (e.g., 256x256, 1024x1024) using specialized superresolution UNets and `image_noising_scheduler`.
- Variants include `IFInpaintingSuperResolutionPipeline` [`src/diffusers/pipelines/deepfloyd_if/pipeline_if_inpainting_superresolution.py:1-193`]() and `IFImg2ImgSuperResolutionPipeline` [`src/diffusers/pipelines/deepfloyd_if/pipeline_if_img2img_superresolution.py:1-196`]().

### Data Flow Diagram (Natural Language to Code Entity Space)

Title: "DeepFloyd IF Cascade and Super-Resolution Flow"
```mermaid
flowchart TD
    Prompt["Text Prompt"] --> T5["T5EncoderModel / T5Tokenizer"]
    T5 --> IFBase["IFPipeline (Base Generation)"]
    IFBase --> LowRes["Base Image (64x64)"]
    LowRes --> IFSR["IFSuperResolutionPipeline / IFImg2ImgSuperResolutionPipeline"]
    IFSR --> UNetSR["UNet2DConditionModel (Super-Res)"]
    IFSR --> NoiseSch["image_noising_scheduler (DDPMScheduler)"]
    UNetSR --> HighRes["High-Resolution Output Image"]

    subgraph DeepFloydCode ["DeepFloyd Code Entities"]
        T5
        IFBase
        IFSR
        UNetSR
        NoiseSch
    end
```
Sources:
[`src/diffusers/pipelines/deepfloyd_if/pipeline_if_superresolution.py:1-193`](),
[`src/diffusers/pipelines/deepfloyd_if/pipeline_if_inpainting_superresolution.py:1-193`](),
[`src/diffusers/pipelines/deepfloyd_if/pipeline_if_img2img_superresolution.py:1-196`]()

---

## 4. Latent Consistency Models (LCM)
Latent Consistency Models enable rapid multi-step image-to-image and text-to-image generation by distilling diffusion trajectories into consistency functions.

### Architecture and Implementation
- `LatentConsistencyModelImg2ImgPipeline` in [`src/diffusers/pipelines/latent_consistency_models/pipeline_latent_consistency_img2img.py:1-162`]() implements latent consistency inference.
- Utilizes `LCMScheduler` to jump across timesteps in very few steps.
- Combines `UNet2DConditionModel`, `AutoencoderKL`, and text encoding mixins.
- Tested in [`tests/pipelines/latent_consistency_models/test_latent_consistency_models_img2img.py:1-192`]().

### Data Flow Diagram

Title: "Latent Consistency Model Execution Flow"
```mermaid
flowchart TD
    InputImg["Init Image / Prompt"] --> VAE["AutoencoderKL.encode()"]
    VAE --> Latents["Latent Tensors"]
    Latents --> Denoiser["UNet2DConditionModel"]
    Denoiser --> Sched["LCMScheduler.step()"]
    Sched --> Loop["Iterative Latent Update"]
    Loop --> Denoiser
    Loop --> Decoder["AutoencoderKL.decode()"]
    Decoder --> FinalImg["Output Image"]

    subgraph LCMCode ["LCM Code Entities"]
        VAE
        Denoiser
        Sched
        Decoder
    end
```
Sources:
[`src/diffusers/pipelines/latent_consistency_models/pipeline_latent_consistency_img2img.py:1-162`](),
[`tests/pipelines/latent_consistency_models/test_latent_consistency_models_img2img.py:1-192`]()

---

## 5. Audio Pipelines: AudioLDM2
AudioLDM2 provides text-to-audio generation by combining multi-modal text encoders, projection models, autoregressive language models, and audio spectrogram diffusion.

### Architecture and Implementation
- `AudioLDM2Pipeline` in [`src/diffusers/pipelines/audioldm2/pipeline_audioldm2.py:149-178`]() integrates:
  - `ClapModel` (`CLAPTextEncoder`) for audio-text alignment.
  - `T5EncoderModel` or VITS for linguistic features.
  - `AudioLDM2ProjectionModel` in [`src/diffusers/pipelines/audioldm2/modeling_audioldm2.py:40-161`]() to project text embeddings into joint hidden states.
  - `GPT2LMHeadModel` autoregressive language model.
  - `AudioLDM2UNet2DConditionModel` for spectrogram denoising with Karras schedulers.
  - `AutoencoderKL` for encoding/decoding mel-spectrograms to waveforms.

### Data Flow Diagram

Title: "AudioLDM2 Multi-Encoder and Generation Architecture"
```mermaid
flowchart LR
    Prompt["Text Prompt"] --> CLAP["ClapModel (CLAPTextEncoder)"]
    Prompt --> T5["T5EncoderModel"]
    CLAP --> Proj["AudioLDM2ProjectionModel"]
    T5 --> Proj
    Proj --> GPT["GPT2LMHeadModel"]
    GPT --> UNet["AudioLDM2UNet2DConditionModel"]
    UNet --> Sched["KarrasDiffusionScheduler"]
    Sched --> VAE["AutoencoderKL (Waveform Decoder)"]
    VAE --> Audio["Generated Audio Waveform"]

    subgraph AudioCode ["AudioLDM2 Code Entities"]
        CLAP
        T5
        Proj
        GPT
        UNet
        VAE
    end
```
Sources:
[`src/diffusers/pipelines/audioldm2/pipeline_audioldm2.py:149-178`](),
[`src/diffusers/pipelines/audioldm2/modeling_audioldm2.py:40-161`]()

---

## 6. Deprecated Pipelines and Migration Strategies
Certain legacy pipelines have been superseded by modular pipeline blocks (`ModularPipelineBlocks`, `ComponentsManager`) or unified auto-pipelines (`AutoPipelineForText2Image`, `AutoPipelineForImage2Image`, `AutoPipelineForInpainting`).

- Kandinsky combined pipelines are maintained for backward compatibility, but users are encouraged to utilize modular components or standalone prior/decoder pairs.
- DeepFloyd IF pipelines require specialized CPU offload sequences and T5 dependencies.
- Refer to library deprecation warnings and migration guides when upgrading legacy codebase scripts.

---
Sources:
[`src/diffusers/pipelines/kandinsky/pipeline_kandinsky_combined.py:113-176`](),
[`docs/source/en/api/pipelines/stable_unclip.md:19-121`](),
[`src/diffusers/pipelines/deepfloyd_if/pipeline_if_superresolution.py:1-193`](),
[`src/diffusers/pipelines/latent_consistency_models/pipeline_latent_consistency_img2img.py:1-162`](),
[`src/diffusers/pipelines/audioldm2/pipeline_audioldm2.py:149-178`]()

---

# Page: Development and Infrastructure

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/translate.md](.github/ISSUE_TEMPLATE/translate.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_labeler.yml](.github/workflows/pr_labeler.yml)
- [.github/workflows/pr_tests.yml](.github/workflows/pr_tests.yml)
- [.github/workflows/pr_tests_gpu.yml](.github/workflows/pr_tests_gpu.yml)
- [.github/workflows/push_tests.yml](.github/workflows/push_tests.yml)
- [.github/workflows/push_tests_fast.yml](.github/workflows/push_tests_fast.yml)
- [.github/workflows/push_tests_mps.yml](.github/workflows/push_tests_mps.yml)
- [.github/workflows/release_tests_fast.yml](.github/workflows/release_tests_fast.yml)
- [docker/diffusers-pytorch-cpu/Dockerfile](docker/diffusers-pytorch-cpu/Dockerfile)
- [utils/remind_link_issue.py](utils/remind_link_issue.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the development workflow, infrastructure, and maintenance practices used in the Diffusers library repository. It outlines key components such as the package setup, testing framework, import system, code quality tools, and AI agent guidelines. The goal is to orient contributors with the architecture and practices that underpin the project while linking to more detailed child pages for each topic.

This is a PARENT page. For detailed guidance, see the child pages:
- **[Package Setup and Distribution](#9.1)** — Setup scripts, dependencies, Docker images, and release process.
- **[Testing Framework](#9.2)** — Test types, utilities, test matrix creation, Docker environments, and CI workflows.
- **[Import and Backend Management](#9.3)** — Lazy module loading, backend detection, dummy object mechanism, import utilities.
- **[Code Quality and Maintenance](#9.4)** — Linters and checks, utility scripts, documentation workflows, AI contribution guidelines.
- **[Benchmarking](#9.5)** — Infrastructure for performance and memory benchmarking.
- **[Diffusers CLI](#9.6)** — CLI commands and their codebase implementation.
- **[Documentation System](#9.7)** — Documentation layout, navigation, translations, and doc-builder conventions.

---

## Repository Structure Overview

The Diffusers repository employs a `src`-layout following modern Python best practices to isolate package code from development tools. The core source code lives under `src/diffusers/` with well-defined sub-packages and an import system relying on lazy loading.

```mermaid
graph TB
    subgraph "Repository Root"
        Makefile["Makefile<br/>quality, style, test targets"]
        SetupPy["setup.py<br/>package metadata"]
        PyProject["pyproject.toml<br/>ruff config"]
    end
    
    subgraph "src/diffusers/"
        InitPy["__init__.py<br/>_LazyModule & import_structure"]
        Pipelines["pipelines/<br/>DiffusionPipeline classes"]
        Models["models/<br/>ModelMixin and model implementations"]
        Schedulers["schedulers/<br/>SchedulerMixin classes"]
        Utils["utils/<br/>import_utils, testing_utils, helper scripts"]
    end
    
    subgraph "Development Tools"
        Tests["tests/<br/>Model & pipeline tests"]
        Examples["examples/<br/>Training and usage scripts"]
        UtilsDev["utils/check_*.py<br/>consistency & style checks"]
        Docker["docker/<br/>CPU, CUDA images"]
    end
    
    Makefile -->|"runs checks and tests"| UtilsDev
    SetupPy -->|Package metadata| InitPy
    InitPy --> Pipelines
    InitPy --> Models
    InitPy --> Schedulers
```

**Key entities:**

- `setup.py` defines package properties and dependency versions [setup.py:275-303]().
- `src/diffusers/__init__.py` defines the `_import_structure` dictionary used by the lazy loading `_LazyModule` to selectively import submodules on-demand [src/diffusers/__init__.py:1-65]().
- Utility scripts like `utils/check_dummies.py` and `utils/check_copies.py` ensure import consistency and code quality [utils/check_dummies.py:1-175]().
- The `Makefile` aggregates common commands (`make quality`, `make test`) to simplify developer workflows.

For details, see [Package Setup and Distribution](#9.1) and [Code Quality and Maintenance](#9.4).

Sources: [setup.py:275-303](), [src/diffusers/__init__.py:1-65](), [utils/check_dummies.py:1-175]()

---

## Dependency Management Architecture

Dependency management is centralized and version-locked to ensure compatibility and reproducibility. The cornerstone is the dependency specification list in `setup.py` which enumerates all package requirements with version constraints.

```mermaid
graph TB
    subgraph "setup.py"
        _deps["_deps list<br/>all requirements and versions"]
        _deps_dict["_deps_dict dict<br/>parsed _deps for lookup"]
        deps_list["deps_list() function<br/>returns dependency lists"]
        DepsTableCmd["DepsTableUpdateCommand<br/>generates dependency_versions_table.py"]
    end
    
    subgraph "Generated Version Table"
        DepsTable["src/diffusers/dependency_versions_table.py<br/>deps = {...}"]
    end
    
    subgraph "Package Setup"
        install_requires["install_requires list<br/>minimal base dependencies"]
        extras_require["extras_require dict<br/>optional dependency groups such as 'torch', 'flax', 'training'"]
    end
    
    _deps --> _deps_dict
    _deps_dict --> deps_list
    deps_list --> install_requires
    deps_list --> extras_require
    DepsTableCmd --> DepsTable
```

- `setup.py` specifies dependencies such as `torch`, `transformers`, `flax`, and utility libraries with pinned versions.
- `install_requires` defines the minimal dependencies needed to use Diffusers, typically including `numpy` and basic image libraries.
- `extras_require` enumerates optional groups like `[torch]`, `[flax]`, and `[training]` that users can selectively install.
- `DepsTableUpdateCommand` generates `dependency_versions_table.py`, a version-locked dictionary utilized by training scripts and consistency checks.

For details, see [Package Setup and Distribution](#9.1).

Sources: [setup.py:97-271]()

---

## Import and Backend Management

Diffusers supports multiple backends (PyTorch, Flax, JAX) and implements a lazy import system to optimize import time and memory usage.

### Lazy Loading and Dummy Objects

- The package uses `_LazyModule` (in `src/diffusers/__init__.py`) which overrides Python's import mechanism. Submodules are loaded only when accessed.
- Backend availability (`is_torch_available()`, etc.) is evaluated eagerly in `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:50-126]().
- When a requested class requires an unavailable backend, `DummyObject` instances are returned. Accessing one raises a clear `ImportError` instructing users how to install the missing backend [src/diffusers/utils/import_utils.py:592-668]().

For details, see [Import and Backend Management](#9.3).

Sources: [src/diffusers/utils/import_utils.py:50-126](), [src/diffusers/utils/import_utils.py:592-668]()

---

## Testing Infrastructure

Testing is extensive and covers CPU/GPU compatibility, multiple backends, performance tiers, and modular pipeline components. The framework utilizes `pytest` with supporting utilities for rich environment detection and conditional skipping.

```mermaid
graph TB
    subgraph "testing_utils.py"
        DetectDevice["torch_device detection:<br/>cuda > xpu > mps > cpu"]
        EnvFlags["Environment flags:<br/>RUN_SLOW, RUN_NIGHTLY"]
    end
    
    subgraph "Test Decorators"
        ReqTorch["@require_torch"]
        ReqGPU["@require_torch_gpu"]
        SlowTest["@slow"]
    end
    
    subgraph "CI Test Workflows"
        PRTests["PR Fast Tests<br/>pr_tests.yml"]
        GPUPushTests["GPU Push Tests<br/>push_tests.yml"]
        NightlySlowTests["Nightly Slow Tests<br/>nightly_tests.yml"]
    end
    
    DetectDevice --> ReqGPU
    EnvFlags --> SlowTest
    ReqTorch --> PRTests
    ReqGPU --> GPUPushTests
    SlowTest --> NightlySlowTests
```

Key aspects:

- **Test Types:** Unit tests, integration tests, performance slow tests, and modular pipeline tests.
- **Decorators:** `@require_torch` and `@require_torch_gpu` guard tests based on hardware; `@slow` marks slow tests.
- **Matrix Generation:** `utils/fetch_torch_cuda_pipeline_test_matrix.py` creates test batches for GPU/CPU combinations to optimize CI parallelism [.github/workflows/push_tests.yml:30-40]().
- **CI Pipelines:** GitHub Actions define workflows for fast PR testing (`.github/workflows/pr_tests.yml`), push GPU testing (`.github/workflows/push_tests.yml`), and nightly comprehensive tests [.github/workflows/pr_tests.yml:88-150](), [.github/workflows/push_tests.yml:65-115]().
- **Docker Support:** Dockerfiles (e.g., `docker/diffusers-pytorch-cpu/Dockerfile`) support CPU, CUDA, and minimum dependency environments [docker/diffusers-pytorch-cpu/Dockerfile:1-39]().

For details, see [Testing Framework](#9.2) and [Package Setup and Distribution](#9.1).

Sources: [.github/workflows/pr_tests.yml:88-150](), [.github/workflows/push_tests.yml:30-115](), [docker/diffusers-pytorch-cpu/Dockerfile:1-39]()

---

## Maintenance and AI-Assisted Development Guidelines

Maintaining code quality and facilitating contributions are supported through scripts, strict workflows, issue templates, and AI agent guidelines.

- **Code Quality Checks:**
  - `utils/check_copies.py` verifies that copied code segments marked with `# Copied from` comments remain consistent across related files [.github/workflows/pr_tests.yml:77]().
  - `utils/check_dummies.py` validates that dummy classes correctly mirror real classes to maintain backend import consistency [.github/workflows/pr_tests.yml:78]().
- **Issue and PR Templates:**
  - Standardized templates like `.github/ISSUE_TEMPLATE/bug-report.yml` and `.github/PULL_REQUEST_TEMPLATE.md` guide contributors to provide sufficient reproduction details and link relevant issues [.github/ISSUE_TEMPLATE/bug-report.yml:1-58](), [.github/PULL_REQUEST_TEMPLATE.md:1-33]().
  - Automation scripts such as `utils/remind_link_issue.py` and GitHub labeler workflows enforce PR standards and prompt unlinked PR authors [utils/remind_link_issue.py:15-38](), [.github/workflows/pr_labeler.yml:1-52]().
- **Contribution Workflow:**
  - AI-assisted contributions must follow strict guidelines, including self-reviews using dedicated skills and human verification before submission.

For details, see [Code Quality and Maintenance](#9.4) and [Diffusers CLI](#9.6).

Sources: [.github/workflows/pr_tests.yml:77-78](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-58](), [.github/PULL_REQUEST_TEMPLATE.md:1-33](), [utils/remind_link_issue.py:15-38](), [.github/workflows/pr_labeler.yml:1-52]()

---

## Mapping Development Concepts to Code Entities

### Diagram 1: From Development Concepts to Code Entities

```mermaid
graph TB
    subgraph "Development Concepts"
        PackageSetup["Package Setup and Distribution"]
        Testing["Testing Infrastructure"]
        ImportSystem["Import and Backend Management"]
        CodeQuality["Code Quality and Maintenance"]
    end
    
    subgraph "Code Entities"
        SetupPy["setup.py"]
        Makefile["Makefile"]
        LazyModule["src/diffusers/__init__.py (_LazyModule)"]
        ImportUtils["src/diffusers/utils/import_utils.py"]
        CheckCopies["utils/check_copies.py"]
        CheckDummies["utils/check_dummies.py"]
        PrTestsWorkflow[".github/workflows/pr_tests.yml"]
        PushTestsWorkflow[".github/workflows/push_tests.yml"]
        IssueTemplate[".github/ISSUE_TEMPLATE/bug-report.yml"]
        PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
        RemindScript["utils/remind_link_issue.py"]
    end
    
    PackageSetup --> SetupPy
    PackageSetup --> Makefile
    
    Testing --> PrTestsWorkflow
    Testing --> PushTestsWorkflow
    
    ImportSystem --> LazyModule
    ImportSystem --> ImportUtils
    ImportSystem --> CheckDummies
    
    CodeQuality --> CheckCopies
    CodeQuality --> CheckDummies
    CodeQuality --> IssueTemplate
    CodeQuality --> PRTemplate
    CodeQuality --> RemindScript
```

---

### Diagram 2: Development Workflow Overview

```mermaid
flowchart LR
    DevEnv["Developer Environment"]
    CodeEdit["Write Code / Tests / Docs"]
    LocalChecks["Run Local Checks:\nmake style, make quality"]
    Commit["Git Commit"]
    PushPR["Push and Open PR"]
    CI["GitHub Actions CI\n(pr_tests.yml, push_tests.yml)"]
    PRLabeler["PR Labeler & Issue Check\n(pr_labeler.yml, remind_link_issue.py)"]
    HumanReview["Human Review & Approval"]
    Merge["Merge to main"]
    
    DevEnv --> CodeEdit
    CodeEdit --> LocalChecks
    LocalChecks --> Commit
    Commit --> PushPR
    PushPR --> CI
    PushPR --> PRLabeler
    CI --> HumanReview
    PRLabeler --> HumanReview
    HumanReview --> Merge
```

- Developers write code and run local style and quality checks.
- Once committed and pushed, automated GitHub workflows execute tests in parallel environments.
- Automated workflows and scripts (such as PR labelers and issue reminders) check repository consistency and link validation.
- Human maintainers review and approve changes before merging.

For details, see [Code Quality and Maintenance](#9.4) and [Testing Framework](#9.2).

---

## Summary

The Diffusers development infrastructure leverages:

1. A modular, lazy-loading package design with robust multi-backend support.
2. Centralized dependency versioning with a verification infrastructure to maintain consistency.
3. A comprehensive testing framework spanning fast unit tests to GPU tests using CI and Docker environments.
4. Code quality automation invoking linter fixes, copy consistency checks, and dummy object validations.
5. Standardized issue and pull request templates paired with automation scripts to enforce project standards.

For full details please consult the linked child pages:

- [Package Setup and Distribution](#9.1)
- [Testing Framework](#9.2)
- [Import and Backend Management](#9.3)
- [Code Quality and Maintenance](#9.4)
- [Benchmarking](#9.5)
- [Diffusers CLI](#9.6)
- [Documentation System](#9.7)

---

# References

- [setup.py:97-303]()
- [src/diffusers/__init__.py:1-65]()
- [utils/check_dummies.py:1-175]()
- [src/diffusers/utils/import_utils.py:50-126]()
- [src/diffusers/utils/import_utils.py:592-668]()
- [.github/workflows/pr_tests.yml:39-150]()
- [.github/workflows/push_tests.yml:1-115]()
- [docker/diffusers-pytorch-cpu/Dockerfile:1-39]()
- [.github/ISSUE_TEMPLATE/bug-report.yml:1-58]()
- [.github/PULL_REQUEST_TEMPLATE.md:1-33]()
- [.github/workflows/pr_labeler.yml:1-52]()
- [utils/remind_link_issue.py:15-38]()

---

# Page: Package Setup and Distribution

# Package Setup and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bot_pytest.yml](.github/workflows/bot_pytest.yml)
- [.github/workflows/build_docker_images.yml](.github/workflows/build_docker_images.yml)
- [.github/workflows/claude_review.yml](.github/workflows/claude_review.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/issue_labeler.yml](.github/workflows/issue_labeler.yml)
- [.github/workflows/mirror_community_pipeline.yml](.github/workflows/mirror_community_pipeline.yml)
- [.github/workflows/notify_slack_about_release.yml](.github/workflows/notify_slack_about_release.yml)
- [setup.py](setup.py)
- [src/diffusers/dependency_versions_table.py](src/diffusers/dependency_versions_table.py)

</details>



This page documents the package setup, dependency management, and distribution system for the Diffusers library. It covers how the package is configured via `setup.py`, how dependencies are declared and versioned, the extras installation profiles available, Docker images, and the build/release workflow.

For information about runtime import management and backend detection, see [Import and Backend Management](9.3). For the overall package structure and module organization, see [Package Structure and Dependencies](1.3).

## Purpose and Scope

This document explains:  
- Core package configuration in `setup.py` and dependency declaration.  
- The dependency version management system and auto-generation of version tables [setup.py:95](), [src/diffusers/dependency_versions_table.py:1-4]().  
- Installation extras groups for different use cases (training, quantization, backends).  
- Build, test, and release workflows orchestrated via `setup.py` commands and GitHub Actions [.github/workflows/build_docker_images.yml:1-133]().  
- Docker images provided for consistent deployment environments [.github/workflows/build_docker_images.yml:51-57]().

---

## Core Setup Configuration

### Package Metadata and Structure

The package is configured via the `setup.py` script using `setuptools`. Key metadata and configuration parameters are:

| Field             | Value                         | Purpose                                  |
|-------------------|-------------------------------|------------------------------------------|
| `name`            | `"diffusers"`                 | PyPI package name [setup.py:1]()      |
| `version`         | Imported from `src/diffusers/__init__.py` | Current package version [src/diffusers/__init__.py:1]() |
| `package_dir`     | `{"": "src"}`                 | Source directory root [setup.py:90]()  |
| `packages`        | `find_packages("src")`        | Automatically discovers Python packages [setup.py:90]() |
| `python_requires` | `">=3.11.0"`                  | Minimum Python version supported [setup.py:122]() |

The CLI entry point enables command-line tools that provide utility commands and environment inspection at runtime.

**Sources:** [setup.py:1-149](), [src/diffusers/dependency_versions_table.py:1-56]()

---

### Dependency Declaration System

Dependencies are declared centrally in the `_deps` list in `setup.py`, which enumerates all required and optional packages with their version constraints [setup.py:96-149](). This list acts as the single source of truth for dependency and version information.

The `_deps` list is parsed into a dictionary called `deps` mapping package names to version requirements. This lookup makes programmatic management easier, for example:

```python
deps = {b: a for a, b in (re.findall(r"^(([^!=<>~]+)(?:[!=<>~].*)?$)", x)[0] for x in _deps)}
```

This regex extracts package names (keys) and corresponding full requirements (values) [setup.py:157]().

**Diagram: From Natural Language Requirements to Code Entities**

```mermaid
graph LR
    subgraph "Natural-Language-Space"
        req["Requirement: 'I need PyTorch 2.6+'"]
        extra_req["Requirement: 'I want to train models'"]
    end

    subgraph "Code-Entity-Space"
        _deps["_deps list<br/>setup.py:96-149"]
        deps_dict["deps dict<br/>setup.py:157"]
        install_reqs["install_requires list<br/>setup.py"]
        extras_dict["extras_require dict<br/>setup.py"]
    end

    req --> _deps
    _deps --> deps_dict
    deps_dict --> install_reqs
    extra_req --> extras_dict
    extras_dict --> |"Uses"| deps_list["deps list lookup<br/>setup.py:157"]
```

**Sources:** [setup.py:96-158]()

---

### Required Dependencies

The `install_requires` list enumerates essential runtime dependencies of the package, installed in all default installations. These include core libraries for file locking, HTTP requests, numerical operations, and model hub integration.

| Package            | Version Constraint        | Purpose                  |
|--------------------|---------------------------|--------------------------|
| `importlib_metadata`| None                     | Metadata access [setup.py:105]() |
| `filelock`         | None                      | File locking [setup.py:100]() |
| `huggingface-hub`  | `>=1.32.0,<3.0`           | Integration with model hub [setup.py:103]() |
| `numpy`            | None                      | Numerical computation [setup.py:115]() |
| `regex`            | `!=2019.12.17`            | Regex matching [setup.py:136]() |
| `requests`         | None                      | HTTP client [setup.py:137]() |
| `safetensors`      | `>=0.8.0`                 | Safe tensor serialization [setup.py:124]() |
| `Pillow`           | None                      | Image processing [setup.py:97]() |
| `torch`            | `>=2.6`                   | PyTorch tensor backend [setup.py:140]() |
| `transformers`     | `>=4.41.2`                | Transformers integration [setup.py:142]() |

**Sources:** [setup.py:96-149]()

---

### Optional Dependency Extras

To support specialized features and workflows, `extras_require` groups dependencies into "extras" for easier optional installation. Notable extras groups include:

| Extra Group     | Key Dependencies                                                         | Purpose                                |
|-----------------|--------------------------------------------------------------------------|--------------------------------------|
| `training`      | `accelerate`, `datasets`, `peft`, `timm`                               | Training and fine-tuning ecosystem    |
| `test`          | `pytest`, `pytest-timeout`, `pytest-xdist`, `parameterized`             | Unit tests and test infrastructure    |
| `quality`       | `black`, `ruff`, `isort`, `hf-doc-builder`                             | Code style and documentation          |
| `torchao`       | `torchao>=0.15.0`                                                       | TorchAO quantization support [setup.py:132]() |
| `bitsandbytes`  | `bitsandbytes>=0.43.3`                                                  | 8-bit quantization library [setup.py:133]() |
| `gguf`          | `gguf>=0.10.0`                                                          | GGUF model format support [setup.py:130]() |

These extras simplify installation scenarios. For example, installing `diffusers[training]` pulls all dependencies needed for training pipelines.

**Sources:** [setup.py:96-149]()

---

## Dependency Version Management

### Auto-Generated Version Table

Because the `_deps` list in `setup.py` contains the definitive dependency versions, the project auto-generates a Python dictionary in `src/diffusers/dependency_versions_table.py` that mirrors this information [src/diffusers/dependency_versions_table.py:1-4](). This allows runtime access to dependency versions without importing `setup.py`.

The generation is handled via `make deps_table_update`, which parses `setup.py` and updates the dependency version table file [src/diffusers/dependency_versions_table.py:1-3]().

**Diagram: Dependency Versions Synchronization Pipeline**

```mermaid
graph TD
    subgraph "Source (setup.py)"
        S_DEPS["_deps: List[str]<br/>setup.py:96-149"]
    end

    subgraph "Generated Artifact (src/diffusers/)"
        TABLE["dependency_versions_table.py<br/>src/diffusers/dependency_versions_table.py"]
    end

    subgraph "Consumers"
        IU["import_utils.py<br/>src/diffusers/utils/import_utils.py"]
    end

    S_DEPS --> |"make deps_table_update"| TABLE
    TABLE --> IU
```

This approach ensures that dependency versions are consistent, centralized, and accessible programmatically at runtime.

**Sources:** [setup.py:95-149](), [src/diffusers/dependency_versions_table.py:1-56]()

---

## Distribution and Release Process

### Release Workflow

The officially documented release process in `setup.py` provides a step-by-step guide for maintainers to create releases and upload packages to PyPI [setup.py:15-85]().

The major steps include:

1. **Preparation**  
   Run `make pre-release` (or `make pre-patch` for patches) and fix doc copies with `make fix-copies` [setup.py:20-21]().

2. **Version Unpinning**  
   Unpin specific versions from setup.py that use a git install [setup.py:26]().

3. **Branch and Commit**  
   Checkout the release branch (`v<RELEASE>-release`), commit changes with message `"Release: <RELEASE>"` and push [setup.py:28-29]().

4. **Test Running**  
   Manually trigger the nightly and release tests workflow on the release branch [setup.py:31-32]().

5. **Tagging the Release**  
   Create a git tag named `v<RELEASE>` and push the tags to the remote repository [setup.py:36-37]().

6. **Building Distributions**  
   Build both the wheel and source distributions via `python setup.py bdist_wheel && python setup.py sdist` [setup.py:51]().

7. **Test PyPI Upload and Validation**  
   Upload artifacts to TestPyPI via twine and verify installation [setup.py:55-61]().

8. **Publish to Official PyPI**  
   Upload final files to the main PyPI index using twine [setup.py:74]().

9. **Release Notes and Post-Release**  
   Publish GitHub release notes and run `make post-release` or `make post-patch` [setup.py:76-84]().

**Sources:** [setup.py:15-85]()

---

## Docker Infrastructure

Docker images are configured and automatically validated or built via GitHub Actions workflows [.github/workflows/build_docker_images.yml:1-133](). These ensure consistent test and runtime environments for CUDA and CPU backends.

| Environment               | Image Identifier             | Purpose / Overview                                                   | Workflow Source                  |
|---------------------------|------------------------------|----------------------------------------------------------------------|----------------------------------|
| `pytorch-cuda`            | `diffusers-pytorch-cuda`     | Full PyTorch CUDA runtime image for testing and pipeline validation   | [.github/workflows/build_docker_images.yml:53]() |
| `pytorch-cpu`             | `diffusers-pytorch-cpu`      | CPU-only execution environment                                       | [.github/workflows/build_docker_images.yml:52]() |
| `minimum-cuda`            | `diffusers-pytorch-minimum-cuda`| Lightweight CUDA image for minimal dependency testing              | [.github/workflows/build_docker_images.yml:54]() |
| `doc-builder`             | `diffusers-doc-builder`      | Documentation building environment                                   | [.github/workflows/build_docker_images.yml:55]() |
| `cli-cuda`                | `diffusers-cli-cuda`         | CUDA-enabled environment for diffusers-cli tool tests                 | [.github/workflows/build_docker_images.yml:56]() |

The automated workflow uses Docker Buildx to build changed contexts or push tagged images daily and on releases [.github/workflows/build_docker_images.yml:10-11,117]().

**Sources:** [.github/workflows/build_docker_images.yml:1-133]()

---

## Maintenance and Quality Control

### Repository Consistency

- The command `make deps_table_update` must be run after modifying dependencies in `_deps` to keep `src/diffusers/dependency_versions_table.py` synchronized [setup.py:95](), [src/diffusers/dependency_versions_table.py:1-3]().
- Automated workflows like `.github/workflows/build_docker_images.yml` and container-based tests (e.g., [.github/workflows/bot_pytest.yml:56-58]()) maintain structural and environment integrity across PRs.

**Sources:** [setup.py:95](), [src/diffusers/dependency_versions_table.py:1-3](), [.github/workflows/build_docker_images.yml:1-133]()

---

# Summary

This page covered the Diffusers package setup and distribution system focusing on:  
- The central `setup.py` configuration script and version management [setup.py:1-149]().  
- Auto-generated dependency tables for runtime safety [src/diffusers/dependency_versions_table.py:1-56]().  
- Dependency extras groups for specialized features.  
- Release processes and multi-architecture Docker image pipelines [.github/workflows/build_docker_images.yml:1-133]().

For related developer tools and testing infrastructure, please consult [Testing Framework](9.2) and [Import and Backend Management](9.3).

---

**Sources:**

- `setup.py:1-149`
- `src/diffusers/dependency_versions_table.py:1-57`
- `.github/workflows/build_docker_images.yml:1-134`
- [.github/workflows/bot_pytest.yml:56-58]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/references/testing.md](.ai/references/testing.md)
- [.ai/skills/model-integration/SKILL.md](.ai/skills/model-integration/SKILL.md)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_tests.yml](.github/workflows/pr_tests.yml)
- [.github/workflows/pr_tests_gpu.yml](.github/workflows/pr_tests_gpu.yml)
- [.github/workflows/push_tests.yml](.github/workflows/push_tests.yml)
- [.github/workflows/push_tests_fast.yml](.github/workflows/push_tests_fast.yml)
- [.github/workflows/push_tests_mps.yml](.github/workflows/push_tests_mps.yml)
- [.github/workflows/release_tests_fast.yml](.github/workflows/release_tests_fast.yml)
- [docker/diffusers-pytorch-cpu/Dockerfile](docker/diffusers-pytorch-cpu/Dockerfile)
- [src/diffusers/models/model_loading_utils.py](src/diffusers/models/model_loading_utils.py)
- [src/diffusers/models/transformers/transformer_minimax_h3.py](src/diffusers/models/transformers/transformer_minimax_h3.py)
- [src/diffusers/modular_pipelines/cosmos/before_denoise.py](src/diffusers/modular_pipelines/cosmos/before_denoise.py)
- [src/diffusers/modular_pipelines/cosmos/denoise.py](src/diffusers/modular_pipelines/cosmos/denoise.py)
- [src/diffusers/modular_pipelines/cosmos/modular_blocks_cosmos3.py](src/diffusers/modular_pipelines/cosmos/modular_blocks_cosmos3.py)
- [src/diffusers/modular_pipelines/krea2/denoise.py](src/diffusers/modular_pipelines/krea2/denoise.py)
- [src/diffusers/modular_pipelines/ltx/before_denoise.py](src/diffusers/modular_pipelines/ltx/before_denoise.py)
- [src/diffusers/modular_pipelines/ltx/denoise.py](src/diffusers/modular_pipelines/ltx/denoise.py)
- [src/diffusers/modular_pipelines/ltx2/decoders.py](src/diffusers/modular_pipelines/ltx2/decoders.py)
- [src/diffusers/modular_pipelines/ltx2/denoise.py](src/diffusers/modular_pipelines/ltx2/denoise.py)
- [src/diffusers/modular_pipelines/minimax_h3/before_denoise.py](src/diffusers/modular_pipelines/minimax_h3/before_denoise.py)
- [src/diffusers/modular_pipelines/p_h3_image/before_denoise.py](src/diffusers/modular_pipelines/p_h3_image/before_denoise.py)
- [src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py](src/diffusers/modular_pipelines/pika_h3_flex/before_denoise.py)
- [tests/models/test_modeling_common.py](tests/models/test_modeling_common.py)
- [tests/models/testing_utils/common.py](tests/models/testing_utils/common.py)
- [tests/models/transformers/test_models_transformer_minimax_h3.py](tests/models/transformers/test_models_transformer_minimax_h3.py)
- [tests/models/unets/test_models_unet_2d_condition.py](tests/models/unets/test_models_unet_2d_condition.py)
- [utils/generate_model_tests.py](utils/generate_model_tests.py)

</details>



The Diffusers testing framework provides a comprehensive infrastructure to ensure the correctness, performance, and reliability of the diffusers library. It integrates standardized reusable test mixins, dynamic test matrix generation, specialized Docker environments, and well-structured CI/CD workflows to automate testing at scale.

---

## Overview and Scope

This page documents the testing infrastructure of the Diffusers library, covering:

- Types of tests and their execution context
- Shared reusable mixins and utils driving test code reuse
- Dynamic test matrix generation mechanisms
- Docker-based testing environments for reproducibility and performance
- CI/CD workflows orchestrating tests and quality checks on GitHub Actions

---

## Test Organization and Core Infrastructure

The testing framework is architected around reusable components primarily defined in `tests/testing_utils.py`, `tests/pipelines/testing_utils.py`, and their counterparts in `src/diffusers/utils/testing_utils.py`. These provide essential utilities for device detection, environment flags, test decorators, assertions, and helper context managers.

### Core Testing Utilities

Key utilities include:

- `torch_all_close(a, b, ...)`: Robust floating-point tensor closeness check across CPU/GPU devices
- `numpy_cosine_similarity_distance(a, b)`: Measures similarity/distance between numpy arrays for deep comparisons
- `print_tensor_test(tensor)`: Debugging printer generating expected slice outputs for tests
- Device detection variables like `torch_device`, `IS_CUDA_SYSTEM`, `IS_XPU_SYSTEM`, auto-selecting CUDA/XPU/CPU environments
- Environment flag parsing for selectively enabling slow, nightly, or compile tests

```mermaid
flowchart TD
    subgraph "Core Test Utilities [testing_utils.py]"
        torch_all_close["torch_all_close(a, b, *args, **kwargs)\nLines 130-135"]
        numpy_cosine_similarity_distance["numpy_cosine_similarity_distance(a, b)\nLines 138-142"]
        print_tensor_test["print_tensor_test(tensor, ...)\nGenerates expected_slice\nLines 168-191"]
    end
    
    subgraph "Device Detection"
        torch_device["torch_device variable\nLines 113-125"]
        IS_CUDA_SYSTEM["IS_CUDA_SYSTEM\nLine 61"]
        IS_XPU_SYSTEM["IS_XPU_SYSTEM\nLine 62"]
    end
    
    subgraph "Environment Flags"
        _run_slow_tests["_run_slow_tests = parse_flag_from_env('RUN_SLOW')\nLine 301"]
        _run_nightly_tests["_run_nightly_tests = parse_flag_from_env('RUN_NIGHTLY')\nLine 302"]
        _run_compile_tests["_run_compile_tests = parse_flag_from_env('RUN_COMPILE')\nLine 303"]
    end
    
    subgraph "Helper Functions"
        get_tests_dir["get_tests_dir(append_path=None)\nLines 194-212"]
        CaptureLogger["CaptureLogger context manager\nLines 633-653"]
    end
    
    torch_device --> torch_all_close
    _run_slow_tests --> torch_device
```

Sources: `[src/diffusers/utils/testing_utils.py:61-63]()`, `[src/diffusers/utils/testing_utils.py:113-135]()`, `[src/diffusers/utils/testing_utils.py:138-142]()`, `[src/diffusers/utils/testing_utils.py:168-191]()`, `[src/diffusers/utils/testing_utils.py:194-212]()`, `[src/diffusers/utils/testing_utils.py:301-303]()`, `[src/diffusers/utils/testing_utils.py:633-653]()`

---

### Test Mixin Classes and Reuse

Diffusers employs a mixin-based testing architecture. This design allows for modular, reusable test logic that can be shared across model and pipeline tests. The test base classes enable coverage of common features such as memory checks, inference correctness, and caching behavior.

#### Pipeline Testing Mixins

Some central mixins specialized for pipelines:

- `PipelineTesterMixin`: Foundation for pipeline tests including loading, saving, CPU/GPU handling
- `MemoryTesterMixin`: Measures memory consumption during tests to detect leaks or regressions
- Cache-testing mixins like `FasterCacheTesterMixin`, `FirstBlockCacheTesterMixin`, `MagCacheTesterMixin`, `TaylorSeerCacheTesterMixin`, and `PyramidAttentionBroadcastTesterMixin` validate specific inference optimization hooks

#### Example: Mixins in Flux Pipeline Tests

The `TestFluxPipeline` class integrates many mixins to comprehensively test features of the Flux pipeline:

```mermaid
flowchart TD
    subgraph "Pipeline Mixins [tests/pipelines/testing_utils.py]"
        PipelineTesterMixin["PipelineTesterMixin\nBase for pipeline logic"]
        MemoryTesterMixin["MemoryTesterMixin\nChecks memory usage"]
        FasterCacheTesterMixin["FasterCacheTesterMixin\nValidates cache hooks"]
        FirstBlockCacheTesterMixin["FirstBlockCacheTesterMixin"]
        MagCacheTesterMixin["MagCacheTesterMixin"]
        TaylorSeerCacheTesterMixin["TaylorSeerCacheTesterMixin"]
        PyramidAttentionBroadcastTesterMixin["PyramidAttentionBroadcastTesterMixin"]
    end
    
    subgraph "Specialized Mixins [tests/pipelines/test_pipelines_common.py]"
        SDFunctionTesterMixin["SDFunctionTesterMixin\nvae_slicing, vae_tiling, freeu"]
    end

    subgraph "Concrete Implementation [test_pipeline_flux.py]"
        TestFluxPipeline["TestFluxPipeline\nInherits multiple mixins"]
    end
    
    PipelineTesterMixin --> TestFluxPipeline
    MemoryTesterMixin --> TestFluxPipeline
    SDFunctionTesterMixin -.-> TestFluxPipeline
    FasterCacheTesterMixin --> TestFluxPipeline
```

| Mixin Class                      | Responsibility                                | Source                                      |
|---------------------------------|----------------------------------------------|---------------------------------------------|
| `PipelineTesterMixin`            | Standard pipeline lifecycle validations      | `[tests/pipelines/flux/test_pipeline_flux.py:132]()` |
| `FasterCacheTesterMixin`         | Testing `FasterCache` optimization            | `[tests/pipelines/flux/test_pipeline_flux.py:33]()`  |
| `MemoryTesterMixin`              | Memory footprint measurement                   | `[tests/pipelines/flux/test_pipeline_flux.py:36]()`  |
| `SDFunctionTesterMixin`          | SD-specific features like `vae_slicing`       | `[tests/pipelines/test_pipelines_common.py:111]()`   |
| `PyramidAttentionBroadcastTesterMixin` | Validates pyramid attention broadcast hook  | `[tests/pipelines/flux/test_pipeline_flux.py:38]()`  |

Sources: `[tests/pipelines/flux/test_pipeline_flux.py:31-40]()`, `[tests/pipelines/flux/test_pipeline_flux.py:132]()`, `[tests/pipelines/test_pipelines_common.py:111-116]()`

---

## CI/CD Infrastructure and Workflow

The Diffusers project employs a set of well-organized GitHub Actions workflows to automate testing for PRs, pushes to main, nightly runs, and releases. These workflows utilize strategic matrix testing to optimize coverage without excessive runtime.

### Workflow Summary

```mermaid
flowchart TD
    subgraph "Trigger Events"
        pr["Pull Request\n(pr_tests.yml)"]
        push_main["Push to Main\n(push_tests.yml)"]
        nightly["Nightly Schedule\n(nightly_tests.yml)"]
    end
    
    subgraph "Matrix Generation"
        fetch_matrix["utils/fetch_torch_cuda_pipeline_test_matrix.py\n(dynamic pipeline test selector)\n(push_tests.yml:54)"]
    end
    
    subgraph "Test Jobs"
        fast_cpu["run_fast_tests\nCPU tests\n(pr_tests.yml:84)"]
        gpu_tests["torch_cuda_tests\nGPU CUDA tests\n(push_tests.yml:116)"]
        compile_tests["run_torch_compile_tests\nTorch compile tests\n(push_tests.yml:173)"]
    end
    
    subgraph "Docker Environments"
        pytorch_cpu["diffusers/diffusers-pytorch-cpu\nCPU test Docker image"]
        pytorch_cuda["diffusers/diffusers-pytorch-cuda\nCUDA test Docker image"]
        pytorch_min_cuda["diffusers-pytorch-minimum-cuda\nMinimum CUDA version Docker"]
    end
    
    pr --> fast_cpu
    push_main --> fetch_matrix
    fetch_matrix --> gpu_tests
    nightly --> compile_tests
    
    fast_cpu --> pytorch_cpu
    gpu_tests --> pytorch_cuda
    compile_tests --> pytorch_cuda
```

Sources: `[.github/workflows/pr_tests.yml:84-93]()`, `[.github/workflows/push_tests.yml:54-75]()`, `[.github/workflows/push_tests.yml:116-173]()`, `[.github/workflows/nightly_tests.yml:1-128]()`

---

### Dynamic Test Matrix Generation

To efficiently test a large set of pipelines, Diffusers generates test matrices dynamically based on recent pipeline usage trends and coverage needs.

- The matrix list is generated by the Python script `utils/fetch_torch_cuda_pipeline_test_matrix.py`, which returns JSON list entries for pipelines to test.
- The matrix is configured per workflow with environment variables controlling which pipelines to include:
  - `PIPELINE_USAGE_CUTOFF` controls the minimal usage count for inclusion
  - Examples:
    - Push tests use cutoff of 50000, balancing coverage and runtime
    - PR fast GPU tests set it extremely high to limit to always-tested, small subset
    - Nightly tests run all pipelines with cutoff 0 for exhaustive coverage

**Matrix parallelization:**

- GPU tests use `max-parallel: 8` with 1 worker per pipeline module to avoid GPU resource contention.
- CPU tests for PRs and push tests often use pytest's parallelization options (`-n 4`, `-n 8`) for speed.

Sources: `[.github/workflows/push_tests.yml:22-56]()`, `[.github/workflows/pr_tests_gpu.yml:30-160]()`, `[.github/workflows/nightly_tests.yml:19]()`

---

### Docker-based Environments for Testing

The project relies on Docker images to ensure reproducible testing environments aligned with supported PyTorch versions and CUDA setups.

| Docker Image                     | Description                                      | Key Characteristics                                                 |
|---------------------------------|------------------------------------------------|--------------------------------------------------------------------|
| `diffusers/diffusers-pytorch-cpu`  | CPU-only environment for fast CI tests          | Pre-configured with torch+CPU deps for rapid CPU pipeline testing `[.github/workflows/pr_tests.yml:93]()`. |
| `diffusers/diffusers-pytorch-cuda` | Full CUDA environment supporting all CUDA tests | Base: `nvidia/cuda:12.9.1-runtime` with torch 2.10.0 and uv package manager for fast installs `[.github/workflows/push_tests.yml:75]`, `[docker/diffusers-pytorch-cpu/Dockerfile:1-39]()`. |
| `diffusers-pytorch-minimum-cuda`    | Minimal supported CUDA for version compatibility | Runs on PyTorch minimum supported CUDA version. Used in release tests `[.github/workflows/release_tests_fast.yml:178]()`. |

The CUDA Docker images use `uv` to pin versions and speed up dependency installation with baked-in overrides for `torch`, `torchvision`, and `torchaudio` to prevent ABI incompatibilities.

Sources: `[.github/workflows/push_tests.yml:22-60]()`, `[.github/workflows/pr_tests_gpu.yml:30-175]()`, `[.github/workflows/release_tests_fast.yml:178-191]()`, `[docker/diffusers-pytorch-cpu/Dockerfile:1-39]()`

---

## Test Types and Execution Details

### Fast vs. Slow Tests

#### Fast Tests

- Executed on every pull request and push to main.
- Use minimal model and pipeline configurations via `get_dummy_components` and `get_dummy_inputs` to optimize test runtime.
- Parallelized across multiple CPU cores or GPU workers.

#### Slow Tests

- Marked explicitly with the `@slow` decorator.
- Generally excluded during PR runs to maintain CI speed.
- Run during nightly builds or when `RUN_SLOW` environment variable is set to `yes`.
- Include more exhaustive pipelines or configurations with larger weights.

This variable gating is implemented in `tests/testing_utils.py` via environment flags:

```python
_run_slow_tests = parse_flag_from_env("RUN_SLOW")
_run_nightly_tests = parse_flag_from_env("RUN_NIGHTLY")
```

Sources: `[src/diffusers/utils/testing_utils.py:300-305]()`, `[.github/workflows/nightly_tests.yml:15-17]()`

---

### Specialized Test Suites

1. **Torch Compile Tests**  
   - Exercise `torch.compile()` support for models and pipelines.
   - Run in dedicated workflows with selective strategy `[.github/workflows/push_tests.yml:173-200]()`.

2. **Modular Pipeline Tests**  
   - Target modular pipeline system codebases in `src/diffusers/modular_pipelines`.
   - Triggered on changes to modular pipeline core/modules `[.github/workflows/pr_modular_tests.yml:2-165]()`.

3. **Benchmarking Tests**  
   - Scheduled bi-monthly to measure latency and memory of core models on CUDA GPUs.
   - Publishes results and reports to dashboards `[.github/workflows/benchmark.yml:1-78]()`.

4. **Hub Staging Tests**  
   - Verify integration with the Hugging Face Hub model repository.
   - Run against staging environments to catch integration regressions `[.github/workflows/pr_tests.yml:170-211]()`.

---

### Repository Quality and Consistency Checks

Before running functional tests, the CI workflows execute a suite of static quality and consistency checks to ensure the codebase integrity:

- `check_copies.py`  
  Checks code duplication consistency between variants (e.g., SD and SDXL) and updates accordingly.

- `check_dummies.py`  
  Validates dummy object definitions to ensure no missing dependencies or broken dummies.

- `check_forward_call_docstrings.py`  
  Ensures `forward()` method docstrings fully document input parameters.

- `make quality`  
  Runs formatters, linters, and static code analysis tools.

Failures in these quality checks stop downstream tests and prompt contributors to fix issues before merging.  

Sources: `[.github/workflows/pr_tests.yml:74-81]()`, `[.github/workflows/pr_tests.yml:53-59]()`

---

## Test Implementation Guidelines

### Writing a New Pipeline Test

To add tests for a new pipeline (e.g., a Flux pipeline), one implements a tester config class with minimal components and inputs:

```python
class FluxPipelineTesterConfig(BasePipelineTesterConfig):
    pipeline_class = FluxPipeline
    
    def get_dummy_components(self, num_layers: int = 1):
        transformer = FluxTransformer2DModel(...)
        vae = AutoencoderKL(...)
        scheduler = FlowMatchEulerDiscreteScheduler()
        return {
            "transformer": transformer,
            "vae": vae,
            "scheduler": scheduler,
            # other components
        }

    def get_dummy_inputs(self):
        return {
            "prompt": "A painting of a squirrel",
            "num_inference_steps": 2,
            "guidance_scale": 5.0,
            # ...
        }
```

This minimal setup supports rapid automated checks validating core pipeline functionality, API consistency, and inference correctness.

Sources: `[tests/pipelines/flux/test_pipeline_flux.py:43-130]()`

---

### Numerical and Output Assertions

The testing framework provides utilities to facilitate reliable numerical comparisons between floating-point outputs across devices.

- `torch_all_close`: checks closeness with configurable tolerance, accounting for PyTorch/CUDA numeric variance.
- `numpy_cosine_similarity_distance`: measures cosine similarity for NumPy arrays providing robust numerical distance metrics.

Example usage in pipeline tests validating VAE outputs:

```python
assert np.abs(output_2[0].flatten() - output_1[0].flatten()).max() < 1e-2
```

These assertions ensure reproducibility and correctness of critical model components through continuous integration.

Sources: `[src/diffusers/utils/testing_utils.py:130-142]()`, `[tests/pipelines/test_pipelines_common.py:140]()`

---

# Summary

Diffusers testing leverages a modular mixin-based test design combined with dynamic matrix-driven CI workflows. The infrastructure uses dedicated Docker images for environment consistency and balances fast PR checks with exhaustive nightly regressions. Robust utilities and quality checks maintain code reliability and numerical correctness, enabling scalable development of new diffusion models and pipelines.

# Mermaid Diagram "Natural Language to Code Entities: Testing Components Mapping"

```mermaid
flowchart TD

  subgraph "Natural Language Concepts"
    Tests["Tests"]
    Mixins["Test Mixins"]
    CI_CD["CI/CD Workflows"]
    Docker["Docker Environments"]
  end

  subgraph "Code Entities"
    testing_utils["testing_utils.py\n(Core utils and flags)"]
    pipeline_mixins["testing_utils.py & test_pipelines_common.py\n(Pipeline Mixins)"]
    flux_test["test_pipeline_flux.py\n(Flux Pipeline Tests)"]
    fetch_matrix_script["utils/fetch_torch_cuda_pipeline_test_matrix.py\n(Matrix Generator)"]
    pr_workflow[".github/workflows/pr_tests.yml\n(PR Tests)"]
    push_workflow[".github/workflows/push_tests.yml\n(Push Tests)"]
    nightly_workflow[".github/workflows/nightly_tests.yml\n(Nightly Tests)"]
    docker_cpu["diffusers-pytorch-cpu Docker Image"]
    docker_cuda["diffusers-pytorch-cuda Docker Image"]
  end

  Tests --> testing_utils
  Mixins --> pipeline_mixins
  pipeline_mixins --> flux_test
  CI_CD --> pr_workflow
  CI_CD --> push_workflow
  CI_CD --> nightly_workflow
  CI_CD --> fetch_matrix_script
  Docker --> docker_cpu
  Docker --> docker_cuda
```
Sources: `[src/diffusers/utils/testing_utils.py:1-653]()`, `[tests/pipelines/testing_utils.py:1-100]()`, `[tests/pipelines/flux/test_pipeline_flux.py:1-150]()`, `[utils/fetch_torch_cuda_pipeline_test_matrix.py:1-50]()`, `[.github/workflows/pr_tests.yml:1-211]()`, `[.github/workflows/push_tests.yml:1-200]()`, `[.github/workflows/nightly_tests.yml:1-128]()`, `[docker/diffusers-pytorch-cpu/Dockerfile:1-39]()`

# Mermaid Diagram "Natural Language to Code Entities: CI/CD Test Matrix Flow"

```mermaid
flowchart TD
  subgraph "User Actions"
    PR["Pull Request"]
    PUSH["Push to main branch"]
    NIGHTLY["Scheduled Nightly"]
  end

  subgraph "Matrix Generation"
    MatrixScript["fetch_torch_cuda_pipeline_test_matrix.py\n(Dynamic Test Matrix)"]
  end

  subgraph "Test Jobs"
    FastTests["Fast tests\nCPU & GPU"]
    TorchCUDA["Comprehensive CUDA Tests"]
    TorchCompile["Torch Compile Tests"]
  end

  subgraph "Docker Environments"
    CPUImage["diffusers-pytorch-cpu"]
    CUDAImage["diffusers-pytorch-cuda"]
  end

  PR --> FastTests
  PUSH --> MatrixScript --> TorchCUDA
  NIGHTLY --> TorchCompile

  FastTests --> CPUImage
  TorchCUDA --> CUDAImage
  TorchCompile --> CUDAImage
```
Sources: `[.github/workflows/pr_tests.yml:1-211]()`, `[.github/workflows/push_tests.yml:1-200]()`, `[.github/workflows/nightly_tests.yml:1-128]()`, `[utils/fetch_torch_cuda_pipeline_test_matrix.py:1-50]()`, `[docker/diffusers-pytorch-cpu/Dockerfile:1-39]()`

---

Sources summary:  
`.github/workflows/pr_tests.yml`, `.github/workflows/push_tests.yml`, `.github/workflows/nightly_tests.yml`, `.github/workflows/pr_modular_tests.yml`, `.github/workflows/release_tests_fast.yml`, `src/diffusers/utils/testing_utils.py`, `tests/pipelines/testing_utils.py`, `tests/pipelines/test_pipelines_common.py`, `tests/pipelines/flux/test_pipeline_flux.py`, `utils/fetch_torch_cuda_pipeline_test_matrix.py`, `docker/diffusers-pytorch-cpu/Dockerfile`

---

# Page: Import and Backend Management

# Import and Backend Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/__init__.py](src/diffusers/__init__.py)
- [src/diffusers/models/__init__.py](src/diffusers/models/__init__.py)
- [src/diffusers/models/transformers/__init__.py](src/diffusers/models/transformers/__init__.py)
- [src/diffusers/modular_pipelines/__init__.py](src/diffusers/modular_pipelines/__init__.py)
- [src/diffusers/pipelines/pipeline_loading_utils.py](src/diffusers/pipelines/pipeline_loading_utils.py)
- [src/diffusers/pipelines/pipeline_utils.py](src/diffusers/pipelines/pipeline_utils.py)
- [src/diffusers/pipelines/stable_diffusion/__init__.py](src/diffusers/pipelines/stable_diffusion/__init__.py)
- [src/diffusers/utils/accelerate_utils.py](src/diffusers/utils/accelerate_utils.py)
- [src/diffusers/utils/dummy_pt_objects.py](src/diffusers/utils/dummy_pt_objects.py)
- [src/diffusers/utils/dummy_torch_and_transformers_objects.py](src/diffusers/utils/dummy_torch_and_transformers_objects.py)
- [src/diffusers/utils/import_utils.py](src/diffusers/utils/import_utils.py)
- [tests/models/test_models_auto.py](tests/models/test_models_auto.py)
- [tests/modular_pipelines/test_modular_pipelines_custom_blocks.py](tests/modular_pipelines/test_modular_pipelines_custom_blocks.py)
- [tests/others/test_utils.py](tests/others/test_utils.py)
- [tests/pipelines/test_pipelines.py](tests/pipelines/test_pipelines.py)

</details>



## Purpose and Scope

The Import and Backend Management system in Diffusers provides an infrastructure to support conditional dependency handling, lazy loading, backend detection, and graceful degradation for optional external libraries. It is designed to enable the seamless integration of multiple backend frameworks (e.g., PyTorch and ONNX) and optional features while minimizing import overhead and avoiding mandatory installation of all dependencies.

This system includes:

- **Backend detection**: Automatic runtime checks to determine which backends and optional libraries are installed and available via `_is_package_available()` [src/diffusers/utils/import_utils.py:78-125]().
- **Dummy objects**: Placeholder classes using `DummyObject` and `requires_backends()` that raise informative errors when accessed if required backends are missing [src/diffusers/utils/dummy_pt_objects.py:2-2]() [src/diffusers/utils/import_utils.py:627-668]().
- **Lazy loading**: Deferring actual imports via `_LazyModule` until symbols are requested, reducing initial import cost [src/diffusers/utils/import_utils.py:972-1023]().
- **Import utilities**: Utility functions and classes in `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:14-16]() for all of the above.

This page explains their architecture, data flow, key classes/functions, and illustrates the mechanisms involved.

Sources: [src/diffusers/utils/import_utils.py:14-125](), [src/diffusers/utils/dummy_pt_objects.py:2-2]()

---

## Backend Detection Architecture

Diffusers performs backend detection early during import using `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:14-16](). The system checks environment variables, queries `importlib.util.find_spec()` and `importlib.metadata`, and fetches package versions to determine availability [src/diffusers/utils/import_utils.py:78-125](). This detection defines utility functions like `is_torch_available()`, `is_transformers_available()`, and `is_accelerate_available()`, which are consumed throughout the library for conditional imports and runtime feature gating.

### Detection Flow

Title: "Backend Detection Flow"
```mermaid
flowchart TD
    Start["Module Import: diffusers.utils.import_utils"] --> CheckEnv["Check Environment Variables<br/>USE_TORCH, USE_TF, USE_SAFETENSORS"]

    CheckEnv --> EnvTorch{"USE_TORCH in<br/>ENV_VARS_TRUE_AND_AUTO_VALUES?"}
    EnvTorch -->|Yes| DetectTorch["Call _is_package_available('torch')"]
    EnvTorch -->|No| DisableTorch["Set _torch_available = False"]

    DetectTorch --> FindSpec["importlib.util.find_spec('torch')"]
    FindSpec --> SpecExists{Spec exists?}
    SpecExists -->|Yes| GetVersion["importlib_metadata.version('torch')"]
    SpecExists -->|No| NotFound["_torch_available = False<br/>_torch_version = 'N/A'"]

    GetVersion --> Success["_torch_available = True<br/>_torch_version = version_string"]

    CheckEnv --> DetectONNX["Detect ONNX<br/>Check onnxruntime variants"]
    CheckEnv --> DetectOthers["Detect other packages:<br/>transformers, accelerate, peft,<br/>xformers, safetensors, etc."]

    Success --> ExportFuncs["Export is_xxx_available() functions"]
    DisableTorch --> ExportFuncs
    NotFound --> ExportFuncs
    DetectONNX --> ExportFuncs
    DetectOthers --> ExportFuncs

    ExportFuncs --> Ready["Backend detection complete<br/>Available for import checks"]
```
Sources: [src/diffusers/utils/import_utils.py:47-154]()

### Notable Environment Variables

| Variable            | Values                                        | Purpose                                           |
|---------------------|-----------------------------------------------|--------------------------------------------------|
| `USE_TORCH`         | `AUTO` (default), `1`, `ON`, `YES`, `TRUE`   | Enables or disables PyTorch backend detection    |
| `USE_TF`            | Same as above                                 | Enables or disables TensorFlow backend detection |
| `USE_SAFETENSORS`   | Same as above                                 | Enables or disables safetensors support          |
| `DIFFUSERS_SLOW_IMPORT` | `FALSE` (default), `1`, `ON`, `YES`, `TRUE` | Disables lazy loading — imports all eagerly      |

These are handled in `src/diffusers/utils/import_utils.py` around lines 47-56 [src/diffusers/utils/import_utils.py:47-56]().

Sources: [src/diffusers/utils/import_utils.py:47-56]()

### Core Detection Function: `_is_package_available`

The core backend detection uses the function `_is_package_available(pkg_name: str, get_dist_name: bool = False)` defined in `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:78-125](). This function performs:

- Checks if the package spec can be found using `importlib.util.find_spec()` [src/diffusers/utils/import_utils.py:81-81]().
- Builds or uses a cached map (`_package_map`) between top-level package names and PyPI distributions [src/diffusers/utils/import_utils.py:79-110]().
- Queries package version via `importlib_metadata.version()` [src/diffusers/utils/import_utils.py:107-107]().
- Compares against pinned versions in `deps` from `src/diffusers/dependency_versions_table.py` [src/diffusers/utils/import_utils.py:112-123]().
- Returns a tuple `(pkg_exists: bool, pkg_version: str)` [src/diffusers/utils/import_utils.py:125-125]().

Title: "Package Availability Detection Data Flow"
```mermaid
flowchart TD
    Call["_is_package_available(pkg_name, get_dist_name)"] --> FindSpec["importlib.util.find_spec(pkg_name)"]
    FindSpec --> SpecCheck{Spec found?}

    SpecCheck -->|No| ReturnFalse["return (False, 'N/A')"]
    SpecCheck -->|Yes| LoadPackageMap["Load or create _package_map<br/>mapping package names to distributions"]

    LoadPackageMap --> MapCheck{_package_map<br/>is None?}
    MapCheck -->|Yes| BuildMap["Iterate importlib_metadata.distributions() to<br/>build mapping"]
    MapCheck -->|No| UseCache["Use cached _package_map"]

    BuildMap --> GetDistName{get_dist_name?}
    UseCache --> GetDistName

    GetDistName -->|Yes| MapLookup["Look up dist name in _package_map[pkg_name]"]
    GetDistName -->|No| UsePkgName["Use pkg_name directly"]

    MapLookup --> GetVersion["Get version via importlib_metadata.version(dist_name)"]
    UsePkgName --> GetVersion

    GetVersion --> VersionCheck{Version found?}
    VersionCheck -->|Yes| ReturnTrue["return (True, version_string)"]
    VersionCheck -->|No| ReturnFalseVersion["return (False, 'N/A')"]
```
Sources: [src/diffusers/utils/import_utils.py:78-125]()

---

## Conditional Import System

The Diffusers library employs a two-phase import strategy combining static type checking imports (under `TYPE_CHECKING`) and runtime conditional imports guarded by backend availability checks [src/diffusers/__init__.py:3-27](), [src/diffusers/pipelines/__init__.py]().

### Import Resolution Process

Title: "Conditional Import Resolution Flow"
```mermaid
flowchart TD
    UserImport["User: import diffusers"] --> InitFile["Load src/diffusers/__init__.py"]

    InitFile --> TypeCheck{"TYPE_CHECKING (static analysis)?"}

    TypeCheck -->|Yes| ImportAll["Import all objects for type checking and IDEs"]

    TypeCheck -->|No| RuntimeCheck["Runtime import control"]

    RuntimeCheck --> BackendCheck["Check backend availability<br/>is_torch_available()"]

    BackendCheck --> |Yes| ImportReal["Import actual PyTorch modules<br/>e.g. from .models import AutoencoderKL"]

    BackendCheck --> |No| ImportDummy["Import dummy placeholder objects"]

    ImportReal --> OptionalDeps["Check optional dependencies<br/>is_transformers_available(), etc."]

    ImportDummy --> OptionalDeps

    OptionalDeps --> OptAvailable{"Optional dependencies<br/>available?"}
    OptAvailable --> |Yes| ImportOptional["Import optional modules"]

    OptAvailable --> |No| ImportOptDummy["Import dummy objects for optional features"]

    ImportOptional --> LazyCheck{"DIFFUSERS_SLOW_IMPORT == False?"}
    ImportOptDummy --> LazyCheck

    LazyCheck --> |True| UseLazy["Replace sys.modules[__name__]<br/>with _LazyModule for lazy loading"]

    LazyCheck --> |False| DirectImport["Import all objects eagerly"]

    UseLazy --> DoneLazy["Deferred imports until attribute access"]

    DirectImport --> DoneEager["All objects imported eagerly"]
```
Sources: [src/diffusers/__init__.py:3-190](), [src/diffusers/utils/import_utils.py:55-56]()

---

## Dummy Objects System

When a backend or optional library is not installed, Diffusers provides dummy objects via modules like `src/diffusers/utils/dummy_pt_objects.py` [src/diffusers/utils/dummy_pt_objects.py:1-3]() to avoid immediate import errors while raising clear `ImportError` exceptions upon usage.

### Dummy Object Architecture

Title: "Dummy Object Metaclass and Backend Validation"
```mermaid
flowchart TD
    MissingBackend["Missing backend or library<br/>e.g. torch not installed"] --> GenerateDummies["Run `make fix-copies` generates dummy classes"]

    GenerateDummies --> DummyFile["File: dummy_pt_objects.py,<br/>class ClassifierFreeGuidance(metaclass=DummyObject):<br/>  _backends = ['torch']<br/>  def __init__(self, *args, **kwargs):<br/>    requires_backends(self, ['torch'])"]

    DummyFile --> RuntimeImport["Import dummy objects on missing backend:<br/>from .utils.dummy_pt_objects import *"]

    RuntimeImport --> UserCode["User: guidance = ClassifierFreeGuidance()"]

    UserCode --> MetaclassIntercept["DummyObject Metaclass intercepts attribute access"]

    MetaclassIntercept --> CheckBackends["calls requires_backends(ClassifierFreeGuidance,['torch'])"]

    CheckBackends --> BackendCheck["Checks each backend availability"]

    BackendCheck -->|Missing| RaiseError["Raises ImportError with detailed install instructions"]
```
Sources: [src/diffusers/utils/dummy_pt_objects.py:1-18](), [src/diffusers/utils/import_utils.py:627-668]()

### `DummyObject` Metaclass and `requires_backends`

The `DummyObject` metaclass intercepts attribute access and method invocation, invoking `requires_backends()` (defined in `src/diffusers/utils/import_utils.py`) to verify that the required backend is present [src/diffusers/utils/import_utils.py:627-668](). If absent, it formats an informative error message using backend error mappings.

Sources: [src/diffusers/utils/import_utils.py:627-668]()

---

## Lazy Module System

Diffusers speeds up imports by replacing module namespaces with `_LazyModule`, a proxy class defined in `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:972-1023]() that defers actual submodule importing until an attribute is accessed.

### `_LazyModule` Resolution Flow

Title: "Lazy Module Resolution Architecture"
```mermaid
flowchart TD
    Init["import diffusers"] --> CheckSlow{DIFFUSERS_SLOW_IMPORT is True?}

    CheckSlow -->|Yes| DirectImport["Import all objects eagerly"]

    CheckSlow -->|No| CreateLazy["Replace sys.modules[__name__] with _LazyModule(...)"]

    CreateLazy --> LazyActive["_LazyModule in sys.modules"]

    LazyActive --> UserAccess["User code accesses attribute like DiffusionPipeline"]

    UserAccess --> GetAttr["_LazyModule.__getattr__('DiffusionPipeline')"]

    GetAttr --> Lookup["Look up DiffusionPipeline → 'pipelines.pipeline_utils' in _import_structure"]

    Lookup --> ImportNow["importlib.import_module('.pipelines.pipeline_utils', __name__)"]

    ImportNow --> GetObject["getattr(module, 'DiffusionPipeline')"]

    GetObject --> Cache["Cache object in self.__dict__"]

    Cache --> Return["Return DiffusionPipeline class"]
```
Sources: [src/diffusers/utils/import_utils.py:972-1023](), [src/diffusers/__init__.py:33-35]()

---

## Dependency Management

The Diffusers library maintains dependency specifications and extras groups in `setup.py` and centralizes version synchronization via `src/diffusers/dependency_versions_table.py` [src/diffusers/utils/import_utils.py:33-33]().

### Dependency Workflow

Title: "Dependency Table Synchronization Workflow"
```mermaid
flowchart TD
    Developer["Developer modifies setup.py _deps list"] --> MakeCommand["Run: make deps_table_update"]

    MakeCommand --> RunSetup["python setup.py deps_table_update"]

    RunSetup --> ParseDeps["Parse _deps list from setup.py"]

    ParseDeps --> CreateDict["Construct deps dict mapping package names to versions"]

    CreateDict --> GenerateFile["Generate src/diffusers/dependency_versions_table.py"]

    GenerateFile --> CI["Continuous Integration checks consistency"]
```
Sources: [src/diffusers/utils/import_utils.py:33-33]()

---

## Summary Diagram: Relation between Backend Detection, Dummy, and Lazy Modules

Title: "Import and Backend Management Component Integration"
```mermaid
graph LR
    A["Natural Language: Backend Availability"] -->|Check| B[is_torch_available]
    B --> C{Torch Available?}
    C -->|Yes| D[Import Real Modules: AutoencoderKL, DiffusionPipeline]
    C -->|No| E[Import Dummy Objects: dummy_pt_objects]

    D --> F[_LazyModule Enabled?]
    E --> F

    F -->|True| G[_LazyModule replaces diffusers namespace]
    F -->|False| H[Import all eagerly]

    G --> I[Deferred import until symbol access]

    H --> J[All symbols imported eagerly]

    E -.-> K["DummyObject raises ImportError when used"]

    style A fill:#ffffff,stroke:#000,stroke-width:1px
    style B fill:#ffffff,stroke:#000,stroke-width:1px
    style C fill:#ffffff,stroke:#000,stroke-width:1px
    style D fill:#ffffff,stroke:#000,stroke-width:1px
    style E fill:#ffffff,stroke:#000,stroke-width:1px
    style F fill:#ffffff,stroke:#000,stroke-width:1px
    style G fill:#ffffff,stroke:#000,stroke-width:1px
    style H fill:#ffffff,stroke:#000,stroke-width:1px
    style I fill:#ffffff,stroke:#000,stroke-width:1px
    style J fill:#ffffff,stroke:#000,stroke-width:1px
    style K fill:#ffffff,stroke:#000,stroke-width:1px,dasharray: 5 5
```
Sources: [src/diffusers/utils/import_utils.py:78-125](), [src/diffusers/__init__.py:30-63]()

---

## Code Entity Architecture Map

Title: "Code Entity Space Mapping for Import Management"
```mermaid
graph TD
    subgraph "src/diffusers/utils/import_utils.py"
        IU1["_is_package_available"] 
        IU2["BACKENDS_MAPPING"]
        IU3["DummyObject"]
        IU4["_LazyModule"]
        IU5["requires_backends"]
    end

    subgraph "src/diffusers/__init__.py"
        I1["_import_structure"]
        I2["Conditional imports logic"]
        I3["Lazy loading setup"]
    end

    subgraph "src/diffusers/utils/dummy_pt_objects.py"
        D1["Dummy classes for missing backends"]
    end

    subgraph "Environment Variables"
        E1["USE_TORCH, USE_TF, DIFFUSERS_SLOW_IMPORT"]
    end

    E1 --> IU1
    IU1 --> I2
    IU1 --> IU3
    IU3 --> D1
    I2 --> I3
    I3 --> IU4
```
Sources: [src/diffusers/utils/import_utils.py:47-668](), [src/diffusers/__init__.py:30-181](), [src/diffusers/utils/dummy_pt_objects.py:1-150]()

---

## References

- Backend detection and package availability: `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:78-125]()
- Conditional import, lazy loading, and dummy objects system: `src/diffusers/__init__.py` [src/diffusers/__init__.py:30-181](), `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:627-1023]()
- Pipeline example conditional imports: `src/diffusers/pipelines/__init__.py`
- Dummy PyTorch objects example: `src/diffusers/utils/dummy_pt_objects.py` [src/diffusers/utils/dummy_pt_objects.py:1-18]()
- Dependency version table integration: `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:33-33]()
- Environment variables and constants: `src/diffusers/utils/import_utils.py` [src/diffusers/utils/import_utils.py:47-56]()

Sources: [src/diffusers/utils/import_utils.py:33-125](), [src/diffusers/__init__.py:30-181](), [src/diffusers/utils/dummy_pt_objects.py:1-18]()

---

# Page: Code Quality and Maintenance

# Code Quality and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/references/models.md](.ai/references/models.md)
- [.ai/references/pipelines.md](.ai/references/pipelines.md)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/translate.md](.github/ISSUE_TEMPLATE/translate.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/bot_style.yml](.github/workflows/bot_style.yml)
- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/build_pr_documentation.yml](.github/workflows/build_pr_documentation.yml)
- [.github/workflows/pr_dependency_test.yml](.github/workflows/pr_dependency_test.yml)
- [.github/workflows/pr_labeler.yml](.github/workflows/pr_labeler.yml)
- [.github/workflows/pr_modular_tests.yml](.github/workflows/pr_modular_tests.yml)
- [.github/workflows/pr_torch_dependency_test.yml](.github/workflows/pr_torch_dependency_test.yml)
- [.github/workflows/pypi_publish.yaml](.github/workflows/pypi_publish.yaml)
- [.github/workflows/update_metadata.yml](.github/workflows/update_metadata.yml)
- [.github/workflows/upload_pr_documentation.yml](.github/workflows/upload_pr_documentation.yml)
- [docker/diffusers-cli-cuda/Dockerfile](docker/diffusers-cli-cuda/Dockerfile)
- [docker/diffusers-doc-builder/Dockerfile](docker/diffusers-doc-builder/Dockerfile)
- [docs/source/en/api/loaders/lora.md](docs/source/en/api/loaders/lora.md)
- [docs/source/en/api/pipelines/animatediff.md](docs/source/en/api/pipelines/animatediff.md)
- [docs/source/en/api/pipelines/audioldm2.md](docs/source/en/api/pipelines/audioldm2.md)
- [docs/source/en/api/pipelines/aura_flow.md](docs/source/en/api/pipelines/aura_flow.md)
- [docs/source/en/api/pipelines/latte.md](docs/source/en/api/pipelines/latte.md)
- [docs/source/en/api/pipelines/lumina.md](docs/source/en/api/pipelines/lumina.md)
- [docs/source/en/api/pipelines/pag.md](docs/source/en/api/pipelines/pag.md)
- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_xl.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_xl.md)
- [docs/source/en/conceptual/contribution.md](docs/source/en/conceptual/contribution.md)
- [docs/source/en/conceptual/ethical_guidelines.md](docs/source/en/conceptual/ethical_guidelines.md)
- [utils/remind_link_issue.py](utils/remind_link_issue.py)

</details>



This page documents the code quality checks, linting, formatting, consistency utilities, and maintenance infrastructure of the `diffusers` library. It covers the automation and tooling used to maintain a large-scale, multi-backend codebase, including dummy object management, repository consistency checks, documentation build workflows, AI agent guidelines from the `.ai/` directory, and the contribution workflow.

For testing infrastructure and CI/CD details, see [Testing Framework](#9.2). For import and backend management, see [Import and Backend Management](#9.3).

---

## Code Quality Infrastructure

The `diffusers` library leverages a `Makefile` to centralize and orchestrate code quality tasks. These include linting, formatting, repository consistency checks, and auto-generating parts of the codebase.

### Quality and Style Enforcement

Code style is maintained primarily using:

- **Ruff:** For linting and reformatting Python source files.
- **Doc-Builder:** For enforcing style in documentation and docstrings.
- **Custom Utilities:** For updating auto-generated files such as dependency version tables.

| Command | Purpose | Tools Used | Details |
|---------|---------|------------|---------|
| `make quality` | Runs lint checks and style validations in check-only mode. | `ruff check`, `ruff format --check`, `doc-builder style`, `utils/check_doc_toc.py`, `utils/check_ai.py` | Validates code style without modifying files. |
| `make style` | Automatically fixes linting issues and formatting, updates autogenerated code. | `ruff check --fix`, `ruff format`, `doc-builder style`, `setup.py deps_table_update` | Applies style fixes and updates dependency version tables. |
| `make fixup` | Fast fix only on files modified since the branch point, combining lint fixes and consistency checks. | `utils/get_modified_files.py`, `ruff`, `utils/check_dummies.py`, `utils/check_repo.py` | Improves turnaround time by only working on changed files. |

These commands ensure changes conform to project style both in code and documentation. Running `make quality` will surface remaining issues without changing files, while `make style` attempts to resolve them automatically where possible.

Sources: [Makefile:43-63](), [Makefile:66-67]()

### Repository Consistency Checks

To enforce structural and semantic consistency, several custom scripts in `utils/` are employed, which are run collectively under the target `make repo-consistency` or related commands.

```mermaid
graph TD
    subgraph Consistency_Suite
        Dummies["utils/check_dummies.py"]
        Repo["utils/check_repo.py"]
        Inits["utils/check_inits.py"]
        Copies["utils/check_copies.py"]
        Forward["utils/check_forward_call_docstrings.py"]
        Support["utils/check_support_list.py"]
        Modular["utils/modular_auto_docstring.py"]
    end

    Makefile["Makefile Targets"]
    Makefile -->|runs| Dummies
    Makefile -->|runs| Repo
    Makefile -->|runs| Inits
    Makefile -->|runs| Forward
    Makefile -->|runs| Support

    FixCopies["make fix-copies"] -->|runs| Copies
    FixCopies -->|runs| Dummies

    ModularDocs["make modular-autodoctrings"] -->|runs| Modular
```

#### Key Consistency Utilities

- **`check_dummies.py`**: Verifies that for every optional backend-imported object, a dummy alternative exists raising an informative error if the backend is unavailable. Ensures users receive clear feedback on missing dependencies. Updates dummy definitions if needed. [utils/check_dummies.py:21-23](), [utils/check_dummies.py:67-102](), [utils/check_dummies.py:132-168]()
- **`check_repo.py`**: Validates the general repository structure and metadata such as proper documentation of modules, correct file placements, and manifest files. [Makefile:37-38]()
- **`check_inits.py`**: Checks that `__init__.py` files properly export public API components consistent with the `_import_structure` lazy loading declarations. [Makefile:38-39]()
- **`check_copies.py`**: Manages `# Copied from` code blocks to ensure that code snippets copied from upstream sources remain exact and synchronized, enforcing the Single File Policy across the repo. [Makefile:71-73]()
- **`check_forward_call_docstrings.py`**: Ensures that the arguments of `forward()` or `__call__()` methods are properly documented in method docstrings, improving API usability and correctness. [Makefile:79-81]()
- **`modular_auto_docstring.py`**: Auto-generates docstrings for modular pipeline blocks based on their component declarations, aiding maintainability of modular pipeline code. [utils/modular_auto_docstring.py:1-20]()

Sources: [Makefile:35-40](), [Makefile:70-73](), [utils/check_dummies.py:1-23]()

---

## Automated Maintenance Utilities

### The Dummy Object System (`check_dummies.py`)

`diffusers` adopts a lightweight install philosophy where most deep learning backend dependencies (like PyTorch or ONNX Runtime) are optional. If a user tries to use functionality dependent on a missing backend, a **dummy object** is provided that raises an informative error guiding the user on how to install the missing backend.

**Implementation Highlights:**

- `read_init()` scans `src/diffusers/__init__.py` for components guarded by guards like `if not is_torch_available():`. [utils/check_dummies.py:31-55]()
- For each conditional component, it generates dummy classes or functions:
  - **`DUMMY_CLASS`** for classes
  - **`DUMMY_FUNCTION`** for functions
  - **`DUMMY_CONSTANT`** for constants
- These dummy definitions are dumped into backend-specific files like `src/diffusers/utils/dummy_pt_objects.py` for PyTorch-related dummies. [utils/check_dummies.py:67-112]()
- The `check_dummies.py` script verifies the presence and correctness of these dummy objects and can fix missing or incorrect dummy stubs automatically with the `--fix_and_overwrite` flag. [utils/check_dummies.py:132-168]()

This system guarantees that users without heavy dependencies still get clear runtime errors with install instructions rather than hard import failures.

Sources: [utils/check_dummies.py:31-55](), [utils/check_dummies.py:67-112](), [utils/check_dummies.py:132-168]()

---

## Documentation Build Workflows

Documentation is continuously built and tested via GitHub workflows to ensure docs are up-to-date and free from broken links.

### Main Documentation Build Workflow

Located in `.github/workflows/build_documentation.yml`, this workflow triggers on pushes to main branches and includes:

- Installing required dependencies (`libgl1`, `transformers` pre-release builds). [.github/workflows/build_documentation.yml:23-28]()
- Running the HuggingFace `doc-builder` tool for generating and verifying documentation from source code and markdown. [.github/workflows/build_documentation.yml:20]()
- Building documentation in multiple languages (English, Korean, Chinese, Japanese, Portuguese). [.github/workflows/build_documentation.yml:27]()
- Securely pushing documentation updates using stored secrets. [.github/workflows/build_documentation.yml:29-31]()

This workflow ensures documentation consistently matches the codebase and includes recent language translations.

Sources: [.github/workflows/build_documentation.yml:1-31]()

### Pull Request Docs Preview Workflow

The `.github/workflows/build_pr_documentation.yml` runs on pull requests touching source code, examples, or docs. It performs:

- Link checking via `doc-builder check-links`. [.github/workflows/build_pr_documentation.yml:43]()
- Builds documentation previews. [.github/workflows/build_pr_documentation.yml:45-55]()
- Runs in a separate concurrency group to cancel outdated runs on rapid PR updates. [.github/workflows/build_pr_documentation.yml:10-12]()

These steps safeguard that documentation remains valid as code evolves on feature branches.

Sources: [.github/workflows/build_pr_documentation.yml:1-55]()

---

## AI Agent Guidelines (`.ai/` directory)

The repository provides explicit configuration, reference guides, and rules to ensure AI agents (such as Claude by Anthropic) assist responsibly in code review and contribution while respecting the project's design philosophy.

### Agent Setup and Usage

The `.ai/AGENTS.md` guide explains how to set up virtual environments, install agent "skills", refresh skills, and run checks like `utils/check_ai.py` to verify skill and guide consistency.

Agents must adhere to the repository style and architectural guidance found in:

- `.ai/references/code_style.md`
- `.ai/references/models.md`
- `.ai/references/pipelines.md`
- `.ai/review-rules.md`

### Pull Request Labeling and Check Workflows

The `.github/workflows/pr_labeler.yml` automates PR categorization, diff sizing, missing test detection via `utils/check_test_missing.py`, and link verification for closing issues. [.github/workflows/pr_labeler.yml:1-109]()

### Philosophical and Architectural Enforcement

Agents ensure compliance with key repository design principles, including the Single File Policy (SFP) for models [.ai/references/models.md:20-22](), mandatory use of the `Attention` class and processors rather than ad-hoc code [.ai/references/models.md:28-30](), and avoidance of dead or unreachable code [.ai/references/models.md:18]().

```mermaid
graph LR
    subgraph Philosophy_and_Guidelines
        PHIL["PHILOSOPHY.md"]
        AGENTS_MD[".ai/AGENTS.md"]
        MODELS_MD[".ai/references/models.md"]
        REVIEW_RULES[".ai/review-rules.md"]
    end

    subgraph Code_Entities
        MOD_MIXIN["ModelMixin"]
        ATTN["Attention"]
        DISPATCH_ATTN["dispatch_attention_fn"]
        FIX_COPIES["make fix-copies"]
        MOD_DOCS["modular_auto_docstring.py"]
    end

    AGENTS_MD -->|Enforces| MOD_MIXIN
    AGENTS_MD -->|Requires| FIX_COPIES
    MODELS_MD -->|Defines| ATTN
    MODELS_MD -->|Requires| DISPATCH_ATTN
    PHIL -->|Defines| SFP["Single_File_Policy"]
    REVIEW_RULES -->|Focuses| Correctness["Python Correctness"]
```

**Agent Coding Style Rules:**

- Inline significant logic inside `forward()` methods; avoid unnecessary helper functions that obscure `nn.Module` usage [.ai/references/models.md:7]().
- Use the repository-defined `Attention` class and dispatch functions explicitly (`dispatch_attention_fn`); do not call `torch.nn.functional.scaled_dot_product_attention` directly [.ai/references/models.md:30]().
- Analyze call graphs starting from pipeline `__call__` to identify dead code paths hidden under default configs.
- Prohibit defensive, fallback code paths not required by the design.

Sources: [.ai/references/models.md:1-76](), [PHILOSOPHY.md:47-51]()

---

# Summary Diagram: Natural Language to Code Entity Bridge

```mermaid
graph LR

    %% Natural Language Entities
    A["Code Quality Tasks"] -->|Invoke| B["Makefile Targets"]
    C["Automated Checks"] -->|Implemented by| D["utils/ Scripts"]
    E["AI Agent Guidelines"] -->|Config & Rules| F[".ai/ Directory"]
    G["Documentation Build"] -->|Configured in| H[".github/workflows/*.yml"]

    %% Code Entities
    B -->|Runs| I["ruff, doc-builder"]
    B -->|Runs| D

    D -->|Includes| J["check_dummies.py"]
    D -->|Includes| K["check_copies.py"]
    D -->|Includes| L["check_repo.py"]
    D -->|Includes| M["modular_auto_docstring.py"]

    F -->|Includes| N["AGENTS.md"]
    F -->|Includes| O["review-rules.md"]
    F -->|Includes| P["skills/"]

    H -->|Runs| Q["doc-builder style"]
    H -->|Runs| R["doc-builder check-links"]

    %% Links between entities and specific code concepts
    J -->|Defines| S["DUMMY_CLASS, DUMMY_FUNCTION"]
    M -->|Autogenerates| T["Docstrings for Modular Pipelines"]
    O -->|Specifies| U["Agent Code Review Constraints"]
```

Sources: [Makefile:35-67](), [utils/check_dummies.py:1-168](), [.ai/references/models.md:1-76]()

---

# Summary Table: Key Utilities and Their Roles

| Utility / Entity              | Purpose                                           | Location                        |
|------------------------------|-------------------------------------------------|--------------------------------|
| `make quality`                | Runs lint and doc style checks                    | `Makefile`                     |
| `make style`                 | Auto-fix linting and formatting                   | `Makefile`                     |
| `make fix-copies`             | Synchronize copied code blocks                     | `Makefile` & `utils/check_copies.py` |
| `check_dummies.py`            | Verify dummy objects for optional backends        | `utils/check_dummies.py`       |
| `check_copies.py`             | Verify `# Copied from` snippet consistency         | `utils/check_copies.py`       |
| `modular_auto_docstring.py`  | Auto-generate modular pipeline docstrings          | `utils/modular_auto_docstring.py` |
| PR Labeler Workflow           | Automated checks for missing tests and sizing     | `.github/workflows/pr_labeler.yml` |
| Bug Report Template           | Structured bug reports                             | `.github/ISSUE_TEMPLATE/bug-report.yml` |
| PR Template                  | Standardized PR checklist and instructions          | `.github/PULL_REQUEST_TEMPLATE.md` |
| Doc Build Workflow           | Continuous documentation build and link check      | `.github/workflows/build_documentation.yml` |

Sources: [Makefile:35-67](), [utils/check_dummies.py:1-168](), [.github/workflows/pr_labeler.yml:1-109](), [.github/workflows/build_documentation.yml:1-31]()

---

This infrastructure ensures that the diffusers codebase remains high quality, consistent, well-documented, and manageable despite its scale and complexity.

Sources:  
- [.github/workflows/build_documentation.yml:1-31]()  
- [.github/workflows/build_pr_documentation.yml:1-55]()  
- [.github/workflows/pr_labeler.yml:1-109]()  
- [Makefile:35-67]()  
- [utils/check_dummies.py:1-168]()  
- [.ai/references/models.md:1-76]()  
- [.github/ISSUE_TEMPLATE/bug-report.yml:1-110]()  
- [.github/PULL_REQUEST_TEMPLATE.md:1-33]()  
- [PHILOSOPHY.md:47-51]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_tests.yml](.github/workflows/pr_tests.yml)
- [.github/workflows/pr_tests_gpu.yml](.github/workflows/pr_tests_gpu.yml)
- [.github/workflows/push_tests.yml](.github/workflows/push_tests.yml)
- [.github/workflows/push_tests_fast.yml](.github/workflows/push_tests_fast.yml)
- [.github/workflows/push_tests_mps.yml](.github/workflows/push_tests_mps.yml)
- [.github/workflows/release_tests_fast.yml](.github/workflows/release_tests_fast.yml)
- [docker/diffusers-pytorch-cpu/Dockerfile](docker/diffusers-pytorch-cpu/Dockerfile)
- [examples/research_projects/flux_lora_quantization/compute_embeddings.py](examples/research_projects/flux_lora_quantization/compute_embeddings.py)

</details>



The `diffusers` library equips developers with a comprehensive benchmarking infrastructure designed to measure and track the performance of diffusion models, specifically focusing on **latency** (inference speed) and **memory usage** (VRAM consumption). This infrastructure is integrated into continuous integration (CI) workflows to validate performance improvements and detect regressions across various optimization configurations and hardware backends [.github/workflows/benchmark.yml:1-79]().

---

## Purpose and Scope

Benchmarking within the Diffusers repository serves three main objectives:

- **Quantify Latency**: Measure the time required for model forward passes or pipeline invocations.
- **Assess Memory Usage**: Track peak VRAM allocation during inference to evaluate memory efficiency using tools like `torch.accelerator.max_memory_allocated()` [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]().
- **Ensure Performance Consistency**: Integrate latency and memory benchmarks into scheduled CI pipelines to detect performance regressions immediately [.github/workflows/benchmark.yml:1-7]; [.github/workflows/benchmark.yml:52-57]().

This page details the benchmarking infrastructure, including code organization, data flow, key components, and how benchmarking results are reported and utilized within the project.

Sources: [.github/workflows/benchmark.yml:1-79](), [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]()

---

## Infrastructure Overview

Benchmarking is orchestrated through dedicated scripts under the `benchmarks/` directory accompanied by automated workflows defined in GitHub Actions YAML files [.github/workflows/benchmark.yml:1-57](). The benchmarks exercise model forward passes under different optimization scenarios such as `torch.compile`, quantization, or memory-efficient attention, and support multiple devices including CUDA GPUs and Apple Silicon (MPS).

### Key Benchmark Metrics

| Metric   | Description                                                  | Measurement Tool                    |
|----------|--------------------------------------------------------------|-----------------------------------|
| Latency  | Time taken for pipeline or model `__call__`/`forward` pass   | Python timing utilities and pytest |
| Memory   | Peak VRAM (device memory) usage during execution             | Platform-specific memory tracking utilities (e.g., `torch.accelerator.max_memory_allocated()`) [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]() |

Sources: [.github/workflows/benchmark.yml:1-57](), [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]()

---

## Benchmarking Data Flow and System Architecture

The benchmarking process is initiated by CI/CD workflows that trigger a benchmarking runner script. The runner loads various pipelines/models, applies optimization scenarios, runs multiple iterations to measure time and memory usage, and saves results as CSV files [.github/workflows/benchmark.yml:52-63](). These results are then pushed to the Hugging Face Hub and optionally reported via Slack notifications [.github/workflows/benchmark.yml:58-79]().

### Bridge: Natural Language Space to Code Entity Space (Orchestration & Reporting)

```mermaid
graph TD
    Workflow[".github/workflows/benchmark.yml"] -->|triggers| Runner["benchmarks/run_all.py"]
    Runner -->|executes pipeline| Pipeline["DiffusionPipeline / ModelMixin"]
    Pipeline -->|measures VRAM| Profiler["torch.accelerator.max_memory_allocated()"]
    Profiler -->|outputs CSV| CSV["Benchmark CSV Files"]
    CSV -->|pushes data| Pusher["benchmarks/push_results.py"]
    Pusher -->|uploads to Hub| Hub["Hugging Face Hub Repository"]
    CSV -->|reports status| Notifier["utils/notify_benchmarking_status.py"]
    Notifier -->|posts status| Slack["Slack Webhook"]
```

**Explanation:**
- **`.github/workflows/benchmark.yml`**: GitHub Actions schedule/dispatch config that sets up the environment and executes the benchmark suite [.github/workflows/benchmark.yml:1-57]().
- **`benchmarks/run_all.py`**: The core Python script responsible for iterating through models and executing latency/memory sweeps [.github/workflows/benchmark.yml:56]().
- **`benchmarks/push_results.py`**: Utility script that serializes and pushes benchmark artifacts to the Hugging Face Hub [.github/workflows/benchmark.yml:62]().
- **`utils/notify_benchmarking_status.py`**: Sends success or failure reports to a Slack channel [.github/workflows/benchmark.yml:73-78]().

Sources: [.github/workflows/benchmark.yml:1-79](), [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]()

---

## Memory and Latency Profiling Implementation

During benchmark execution, profiling hooks capture peak memory and execution duration. Below is a structural flow of how memory allocation is tracked during batched encoding and inference steps:

### Bridge: Natural Language Space to Code Entity Space (Profiling & Execution)

```mermaid
graph LR
    Input["Prompt / Dataset Input"] --> Encode["DiffusionPipeline.encode_prompt()"]
    Encode --> Forward["Model Forward Pass"]
    Forward --> Track["torch.accelerator.max_memory_allocated()"]
    Track --> Compute["Compute Peak VRAM (GB)"]
    Compute --> Serial["Serialize to Parquet / CSV"]
```

**Explanation:**
- **`DiffusionPipeline.encode_prompt()`**: Encodes prompts into text embeddings, serving as a primary workload block [examples/research_projects/flux_lora_quantization/compute_embeddings.py:55-59]().
- **`torch.accelerator.max_memory_allocated()`**: Queries the active accelerator backend for peak VRAM usage in bytes, scaled down to gigabytes [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]().

Sources: [examples/research_projects/flux_lora_quantization/compute_embeddings.py:50-66]()

---

## Result Persistence and Reporting

### Data Lifecycle for Benchmark Results

- Benchmark runs generate individual CSV files containing raw latency and memory data [.github/workflows/benchmark.yml:63]().
- Results are uploaded to a public dataset or repository on the Hugging Face Hub via `benchmarks/push_results.py` to enable historical tracking and visualization [.github/workflows/benchmark.yml:62]().
- A notification script (`utils/notify_benchmarking_status.py`) reports the success or failure status of benchmarks to a Slack channel [.github/workflows/benchmark.yml:73-78]().

### Artifacts

- Benchmark CSV files are saved as GitHub Action artifacts under the name `benchmark_test_reports` for offline analysis [.github/workflows/benchmark.yml:67-70]().
- Slack notifications ensure immediate visibility of performance regressions or improvements [.github/workflows/benchmark.yml:73-78]().

Sources: [.github/workflows/benchmark.yml:58-79]()

---

## Summary

The Diffusers benchmarking infrastructure combines automated workflows, precise latency and memory profiling (`torch.accelerator.max_memory_allocated()`), and integration with reporting platforms to enable robust performance measurement for diffusion models [.github/workflows/benchmark.yml:1-79](), [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65](). It supports various hardware backends and optimization strategies, fostering continuous performance improvement as the codebase evolves.

---

# References to Key Files

| File / Code Entity                        | Role / Description                              |
|------------------------------------------|------------------------------------------------|
| `.github/workflows/benchmark.yml`        | GitHub Actions workflow that triggers benchmark runs regularly and stores results [.github/workflows/benchmark.yml:1-79]() |
| `benchmarks/run_all.py`                   | Main benchmarking script that runs performance tests [.github/workflows/benchmark.yml:56]() |
| `benchmarks/push_results.py`              | Script responsible for pushing benchmark CSV results to Hugging Face Hub [.github/workflows/benchmark.yml:62]() |
| `utils/notify_benchmarking_status.py`   | Script that sends success/failure messages to Slack [.github/workflows/benchmark.yml:75-78]() |
| `examples/research_projects/flux_lora_quantization/compute_embeddings.py` | Example profiling implementation tracking VRAM allocation [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]() |

Sources: [.github/workflows/benchmark.yml:1-79](), [examples/research_projects/flux_lora_quantization/compute_embeddings.py:64-65]()

---

# Page: Diffusers CLI

# Diffusers CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/skills/custom-blocks/SKILL.md](.ai/skills/custom-blocks/SKILL.md)
- [docs/source/en/using-diffusers/cli.md](docs/source/en/using-diffusers/cli.md)
- [src/diffusers/commands/custom_blocks.py](src/diffusers/commands/custom_blocks.py)
- [tests/others/test_cli_commands.py](tests/others/test_cli_commands.py)

</details>



This page documents the `diffusers-cli` command-line interface (CLI) provided by the Diffusers library, located in `src/diffusers/commands`. It covers core commands (`env`, `schema`, `run`, `custom_blocks`, `fp16_safetensors`, and `skills`) enabling environment diagnostics, pipeline schema introspection, end-to-end execution, modular block packaging, checkpoint conversion, and AI agent skill installation.

---

## 1. CLI Entrypoint and Command Registration

The CLI is structured around an extensible command pattern where each subcommand inherits from `BaseDiffusersCLICommand`. The main entrypoint script sets up the argument parser, registers all available subcommands, and dispatches control based on the chosen command.

```mermaid
flowchart TD
  A["main()"] --> B["argparse.ArgumentParser"]
  B --> C["subparsers = parser.add_subparsers()"]
  C --> D["EnvironmentCommand.register_subcommand"]
  C --> E["SchemaCommand.register_subcommand"]
  C --> F["RunCommand.register_subcommand"]
  C --> G["CustomBlocksCommand.register_subcommand"]
  C --> H["FP16SafetensorsCommand.register_subcommand"]
  C --> I["SkillsCommand.register_subcommand"]
  B --> J["args = parser.parse_args()"]
  J --> K["service = args.func(args)"]
  K --> L["service.run()"]
```

Sources: [src/diffusers/commands/diffusers_cli.py:1-69]()

---

## 2. `env` Command — Environment Inspection

The `env` command prints detailed runtime diagnostics, including Python, PyTorch, Diffusers, and optional dependency versions, along with GPU/accelerator detection (via `nvidia-smi` or `system_profiler`).

- **Implementation:** Defined in `src/diffusers/commands/env.py`.
- **Purpose:** Collects diagnostic information to include in bug reports.

Sources: [src/diffusers/commands/env.py:54-185]()

---

## 3. `schema` Command — Pipeline Schema Introspection

The `schema` command inspects a pipeline's `__call__` signature and inputs without downloading heavy weight tensors. 

- **Behavior:** It fetches only index files (`model_index.json` for standard pipelines, `modular_model_index.json` for modular pipelines, or `modular_config.json` for custom-block repositories).
- **Remote Code:** Supports `--trust-remote-code` for custom repos.

Sources: [docs/source/en/using-diffusers/cli.md:40-49]()

---

## 4. `run` Command — Pipeline Execution

The `run` command executes a pipeline end-to-end. It auto-detects standard versus modular repositories, loads media inputs (images, videos, audio) from local paths or URLs, handles batching, applies adapter weights like LoRA, and manages memory offloading.

### Media Input and Argument Processing

- **Media Loading:** Handled by `_resolve_media_inputs` [tests/others/test_cli_commands.py:72-101]().
  - Images (`image`, `mask_image`, etc.) load via `load_image`.
  - Videos load via `load_video`.
  - Audio loads via `torchaudio.load`.
- **Pipeline Arguments:** Parsed from JSON via `_parse_pipeline_kwargs` [tests/others/test_cli_commands.py:61-66]().

```mermaid
flowchart TD
  A["UserRunCommand"] --> B["_parse_pipeline_kwargs"]
  B --> C["_resolve_media_inputs"]
  C --> D["_load_pipeline"]
  D --> E["_load_lora"]
  E --> F["pipeline(**kwargs)"]
  F --> G["_unwrap_pipeline_output"]
  G --> H["_save_output"]
```

Sources: [docs/source/en/using-diffusers/cli.md:51-129](), [tests/others/test_cli_commands.py:32-47]()

---

## 5. `custom_blocks` Command — Packaging Modular Pipeline Blocks

The `custom_blocks` command packages a local `ModularPipelineBlocks` subclass into a Hub-ready directory structure.

### Implementation Details

- **Class:** `CustomBlocksCommand` [src/diffusers/commands/custom_blocks.py:45-155]().
- **AST Scanning:** Scans the target module for classes inheriting from `ModularPipelineBlocks`, `SequentialPipelineBlocks`, `AutoPipelineBlocks`, `ConditionalPipelineBlocks`, or `LoopSequentialPipelineBlocks` using `_get_class_names` [src/diffusers/commands/custom_blocks.py:126-147]().
- **Saving:** Dynamically imports the module, instantiates the block class without arguments, calls `.save_pretrained(os.getcwd())`, and generates pipeline metadata via `.init_pipeline().save_pretrained(os.getcwd())` [src/diffusers/commands/custom_blocks.py:107-118]().

```mermaid
flowchart TD
  A["diffusers-cli custom_blocks"] --> B["_get_class_names (AST parse)"]
  B --> C["Choose ModularPipelineBlocks subclass"]
  C --> D["importlib.util.spec_from_file_location"]
  D --> E["Instantiate block class"]
  E --> F["block.save_pretrained()"]
  F --> G["block.init_pipeline().save_pretrained()"]
```

Sources: [src/diffusers/commands/custom_blocks.py:38-155](), [.ai/skills/custom-blocks/SKILL.md:1-157]()

---

## 6. `fp16_safetensors` Command — Checkpoint Conversion

- **Purpose:** Converts model checkpoints to FP16 precision and/or `safetensors` format and creates a pull request on the Hugging Face Hub.
- **Status:** Deprecated in favor of direct utility functions.

Sources: [src/diffusers/commands/fp16_safetensors.py:35-144]()

---

## 7. `skills` Command — Agent Skill Installation

- **Purpose:** Installs AI coding agent skill bundles (conforming to the Agent Skills standard) from the Diffusers repository into local agent directories (`.claude/skills/` or `.agents/skills/`).
- **Features:** Fetches metadata and guides via the GitHub Content API, tracks managed installs with `.diffusers-skill-managed` markers, and supports updates.

Sources: [src/diffusers/commands/skills.py:1-170]()

---

## 8. Natural Language to Code Entity Mapping

The following diagram bridges natural language CLI operations to their underlying Python code entities.

```mermaid
graph TD
  CLIUser["User Command Line"] -->|"diffusers-cli env"| EnvCmd[EnvironmentCommand]
  CLIUser -->|"diffusers-cli schema"| SchemaCmd[SchemaCommand]
  CLIUser -->|"diffusers-cli run"| RunCmd[RunCommand]
  CLIUser -->|"diffusers-cli custom_blocks"| CustomCmd[CustomBlocksCommand]
  CLIUser -->|"diffusers-cli fp16_safetensors"| Fp16Cmd[FP16SafetensorsCommand]
  CLIUser -->|"diffusers-cli skills"| SkillsCmd[SkillsCommand]

  subgraph CodeEntities ["Code Entities in src/diffusers/commands/"]
    EnvCmd -.->|env.py| EnvironmentCommand
    SchemaCmd -.->|schema.py| SchemaCommand
    RunCmd -.->|run.py| RunCommand
    CustomCmd -.->|custom_blocks.py| CustomBlocksCommand
    Fp16Cmd -.->|fp16_safetensors.py| FP16SafetensorsCommand
    SkillsCmd -.->|skills.py| SkillsCommand
  end
```

Sources: [src/diffusers/commands/diffusers_cli.py:1-69](), [src/diffusers/commands/custom_blocks.py:45-155]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/_redirects.yml](docs/source/en/_redirects.yml)
- [docs/source/en/_toctree.yml](docs/source/en/_toctree.yml)
- [docs/source/en/api/cache.md](docs/source/en/api/cache.md)
- [docs/source/en/api/pipelines/hunyuandit.md](docs/source/en/api/pipelines/hunyuandit.md)
- [docs/source/en/api/pipelines/marigold.md](docs/source/en/api/pipelines/marigold.md)
- [docs/source/en/conceptual/philosophy.md](docs/source/en/conceptual/philosophy.md)
- [docs/source/en/index.md](docs/source/en/index.md)
- [docs/source/en/optimization/attention_backends.md](docs/source/en/optimization/attention_backends.md)
- [docs/source/en/optimization/cache.md](docs/source/en/optimization/cache.md)
- [docs/source/en/optimization/neuron.md](docs/source/en/optimization/neuron.md)
- [docs/source/en/optimization/overview.md](docs/source/en/optimization/overview.md)
- [docs/source/en/optimization/tpu.md](docs/source/en/optimization/tpu.md)

</details>



## Purpose and Scope
The documentation system in `diffusers` governs how user guides, API references, tutorials, and conceptual overviews are authored, structured, navigated, and built. Powered by Hugging Face's `doc-builder` toolchain, the documentation resides entirely under the `docs/source/` directory. This page details the directory layout, the `_toctree.yml` navigation schema, redirect rules, translation handling, and syntax conventions (such as `[[autodoc]]` directives and callout blocks).

Sources: `docs/source/en/_toctree.yml:1-210`(), `docs/source/en/_redirects.yml:1-3`()

---

## Directory Layout and Source Organization

The documentation source tree separates content by language (primarily English under `docs/source/en/`) and groups files into thematic subdirectories matching the library's architecture.

```mermaid
graph TD
    Root["docs/source/"] --> En["en/"]
    En --> Toctree["_toctree.yml"]
    En --> Redirects["_redirects.yml"]
    En --> GuideDirs["Subdirectories: optimization/, training/, modular_diffusers/, api/"]
    GuideDirs --> MdFiles["Markdown Files (.md / .mdx)"]
    Root --> Imgs["imgs/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Documentation source layout mapping directories to structural configurations.*

Key directories and file patterns:
- `docs/source/en/`: Contains the primary English documentation source files.
- `docs/source/en/_toctree.yml`: Defines the hierarchical table of contents and sidebar navigation.
- `docs/source/en/_redirects.yml`: Maps legacy or moved documentation paths to current URLs.
- Subdirectories (`optimization/`, `training/`, `modular_diffusers/`, `api/`, etc.): Group Markdown documents by functional domains matching the codebase modules.
- `docs/source/imgs/`: Stores static images, diagrams, and architecture graphics.

Sources: `docs/source/en/_toctree.yml:1-210`(), `docs/source/en/_redirects.yml:1-3`()

---

## Navigation and Table of Contents (`_toctree.yml`)

Sidebar navigation is controlled exclusively by `docs/source/en/_toctree.yml`. The YAML file defines top-level categories, nested collapsible sections, and local file references (`local: ...`) pointing to Markdown documents.

```mermaid
graph TD
    TCM["_toctree.yml"] --> Section["Section Entry"]
    Section --> Exp["isExpanded: true / false"]
    Section --> LocalTarget["local: path/to/page"]
    LocalTarget --> MdSource["Markdown File in docs/source/en/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Navigation mapping from `_toctree.yml` entries to Markdown source entities.*

An excerpt from `docs/source/en/_toctree.yml` demonstrates how sections are structured, expanded, and mapped to local documents:

```yaml
- sections:
  - local: index
    title: Diffusers
  - local: installation
    title: Installation
  - local: quicktour
    title: Quickstart
  - local: using-diffusers/cli
    title: Command line interface
  title: Get started
- isExpanded: true
  sections:
  - isExpanded: false
    sections:
    - local: using-diffusers/loading
      title: DiffusionPipeline
    - local: tutorials/autopipeline
      title: AutoPipeline
    - local: using-diffusers/automodel
      title: AutoModel
    title: Using diffusion pipelines
```

Sources: `docs/source/en/_toctree.yml:1-39`()

---

## Redirects System

When pages are reorganized or renamed, broken links are prevented by specifying mapping rules in `docs/source/en/_redirects.yml`. The file uses a simple `old_local: new_local` syntax.

```yaml
# old_local: new_local
stable_diffusion: optimization/overview
```

When the documentation builder compiles the site, requests to `stable_diffusion.html` are automatically redirected to `optimization/overview.html`.

Sources: `docs/source/en/_redirects.yml:1-3`()

---

## Doc-Builder Conventions and Syntax

The documentation uses custom extensions and conventions processed by `doc-builder`:

### Autodoc Directives
To automatically pull docstrings and signatures from Python classes and functions into the API reference, use the `[[autodoc]]` directive followed by the object name and configuration flags:

```markdown
## CacheMixin

[[autodoc]] CacheMixin

## PyramidAttentionBroadcastConfig

[[autodoc]] PyramidAttentionBroadcastConfig

[[autodoc]] apply_pyramid_attention_broadcast
```

Sources: `docs/source/en/api/cache.md:16-25`()

### Callouts, Tips, and Warnings
Markdown files support special callout blocks rendered as styled alert boxes in the built documentation:

```markdown
> [!NOTE]
> The attention dispatcher is an experimental feature. Please open an issue if you have any feedback or encounter any problems.
```

```markdown
> [!TIP]
> Make sure to check out the Schedulers guide to learn how to explore the tradeoff between scheduler speed and quality.
```

Sources: `docs/source/en/optimization/attention_backends.md:14-16`(), `docs/source/en/api/pipelines/hunyuandit.md:31-33`()

---

## Translations and Localization

While English (`docs/source/en/`) serves as the canonical source of truth for all documentation files, the framework supports community translations. Localized versions reside in parallel directories (e.g., `docs/source/zh/` or `docs/source/ja/`), maintaining identical file structures and `_toctree.yml` hierarchies translated into the target language. The `doc-builder` package manages translation synchronization and warns when English source files diverge significantly from their localized counterparts.

Sources: `docs/source/en/_toctree.yml:1-10`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/_redirects.yml](docs/source/en/_redirects.yml)
- [docs/source/en/api/cache.md](docs/source/en/api/cache.md)
- [docs/source/en/api/pipelines/hunyuandit.md](docs/source/en/api/pipelines/hunyuandit.md)
- [docs/source/en/api/pipelines/marigold.md](docs/source/en/api/pipelines/marigold.md)
- [docs/source/en/conceptual/philosophy.md](docs/source/en/conceptual/philosophy.md)
- [docs/source/en/index.md](docs/source/en/index.md)
- [docs/source/en/optimization/attention_backends.md](docs/source/en/optimization/attention_backends.md)
- [docs/source/en/optimization/cache.md](docs/source/en/optimization/cache.md)
- [docs/source/en/optimization/overview.md](docs/source/en/optimization/overview.md)
- [docs/source/en/training/distributed_inference.md](docs/source/en/training/distributed_inference.md)
- [src/diffusers/hooks/context_parallel.py](src/diffusers/hooks/context_parallel.py)
- [src/diffusers/hooks/tensor_parallel.py](src/diffusers/hooks/tensor_parallel.py)
- [src/diffusers/models/_modeling_parallel.py](src/diffusers/models/_modeling_parallel.py)
- [src/diffusers/models/modeling_utils.py](src/diffusers/models/modeling_utils.py)
- [src/diffusers/modular_pipelines/cosmos/modular_pipeline.py](src/diffusers/modular_pipelines/cosmos/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline.py](src/diffusers/modular_pipelines/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline_utils.py](src/diffusers/modular_pipelines/modular_pipeline_utils.py)
- [tests/models/test_parallelism_conditional_layers.py](tests/models/test_parallelism_conditional_layers.py)
- [tests/models/testing_utils/parallelism.py](tests/models/testing_utils/parallelism.py)
- [tests/modular_pipelines/test_conditional_pipeline_blocks.py](tests/modular_pipelines/test_conditional_pipeline_blocks.py)

</details>



This page defines technical terms, architectural patterns, and domain-specific jargon used within the `diffusers` library. It connects conceptual language to specific implementation details and code pointers across the codebase.

---

## Core Abstractions

### Pipeline
A high-level class that bundles multiple components (models, schedulers, processors) into a single end-to-end inference or training workflow.

- **Implementation**: All traditional monolithic pipelines inherit from `DiffusionPipeline` [src/diffusers/pipelines/pipeline_utils.py:56-120]().
- **Component Management**: Components are registered via the class constructor signature and their metadata is stored/retrieved from a `model_index.json` file in the model repository.
- **Auto-Selection**: The `AutoPipeline` system automatically maps a model checkpoint to the correct pipeline class based on `model_index.json` configurations [src/diffusers/pipelines/auto_pipeline.py:43-48]().
- **Modular Pipelines**: An alternative composition system (`ModularPipeline`) uses block-based component composition and workflows [src/diffusers/modular_pipelines/modular_pipeline.py:1-72]().

Sources: [src/diffusers/pipelines/pipeline_utils.py:56-120](), [src/diffusers/pipelines/auto_pipeline.py:43-48](), [src/diffusers/modular_pipelines/modular_pipeline.py:1-72]()

### Scheduler
An algorithm managing the noise schedule and how model outputs transform the sample at each step of diffusion (both forward noise addition and reverse denoising).

- **Base Class**: `SchedulerMixin` defines the common scheduler interface [src/diffusers/schedulers/scheduling_utils.py:20-50]().
- **Key Method**: `step()` computes the denoised sample at the previous timestep given the current noisy input and model prediction [src/diffusers/schedulers/scheduling_ddpm.py:432-462]().
- **Configuration**: Schedulers inherit from `ConfigMixin` and use the `@register_to_config` decorator for hyperparameter persistence [src/diffusers/schedulers/scheduling_ddpm.py:137-170]().

Sources: [src/diffusers/schedulers/scheduling_utils.py:20-50](), [src/diffusers/schedulers/scheduling_ddpm.py:137-170, 432-462]()

### Mixin
A design pattern used to inject modular functionality (such as LoRA adapters, configuration loading, or tensor parallelism) into classes without deep inheritance hierarchies.

- **Examples**:
  - `ModelMixin`: Base model class providing parameter loading, saving, and parallelization hooks [src/diffusers/models/modeling_utils.py:80-120]().
  - `ConfigMixin`: Provides configuration persistence and parsing utilities [src/diffusers/configuration_utils.py:140-180]().

Sources: [src/diffusers/models/modeling_utils.py:80-120](), [src/diffusers/configuration_utils.py:140-180]()

---

## Code-to-Entity Mapping

### Pipeline Inference Architecture

The diagram below illustrates the execution flow from a natural language prompt to a generated output, bridging conceptual stages to core classes and methods:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["Text Prompt"]
        DenoisingLoop["Denoising Loop"]
        LatentSpace["Latent Space"]
        ImageOutput["Final Image"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        PipelineCall["DiffusionPipeline.__call__"]
        TextEncoder["CLIPTextModel / T5EncoderModel"]
        UNetModel["UNet2DConditionModel / FluxTransformer2DModel"]
        SchedulerStep["SchedulerMixin.step()"]
        AEDecode["AutoencoderKL.decode()"]
    end

    Prompt --> PipelineCall
    PipelineCall --> TextEncoder
    TextEncoder -- "Prompt Embeddings" --> UNetModel
    UNetModel -- "Noise Prediction" --> SchedulerStep
    SchedulerStep -- "Update Latents" --> DenoisingLoop
    DenoisingLoop --> UNetModel
    SchedulerStep -- "Final Latents" --> AEDecode
    AEDecode --> LatentSpace
    LatentSpace --> ImageOutput
```

Sources: [src/diffusers/pipelines/pipeline_utils.py:56-120](), [src/diffusers/models/modeling_utils.py:80-120](), [src/diffusers/schedulers/scheduling_utils.py:20-50]()

---

### Distributed Parallelism Architecture

The diagram below connects high-level distributed execution strategies (Tensor Parallelism and Context Parallelism) with their underlying configuration and hook entities:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DistributedInference["Distributed Inference Workload"]
        ActivationMemory["Activation Memory Splitting"]
        WeightMemory["Weight Matrix Sharding"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        ParallelConfig["ParallelConfig / ContextParallelConfig"]
        TensorParallel["TensorParallelConfig & TPShardSpec"]
        ModelEnable["ModelMixin.enable_parallelism()"]
        PackedParallel["PackedColwiseParallel / PackedRowwiseParallel"]
    end

    DistributedInference --> ParallelConfig
    ActivationMemory --> ModelEnable
    WeightMemory --> TensorParallel
    ParallelConfig --> ModelEnable
    TensorParallel --> PackedParallel
```

Sources: [src/diffusers/models/_modeling_parallel.py:40-90](), [src/diffusers/hooks/tensor_parallel.py:28-95]()

---

## Technical Jargon & Abbreviations

| Term                      | Definition                                                                                                            | Code Pointer                                                        |
|---------------------------|-----------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|
| **Latents**               | The compressed latent-space representation of inputs (images/video/audio) processed internally by models.              | `AutoencoderKL` [src/diffusers/models/autoencoders/autoencoder_kl.py:10-70]() |
| **CFG**                   | Classifier-Free Guidance: Mixing conditional and unconditional model outputs to improve prompt adherence.             | Guidance mixins and guiders system [src/diffusers/__init__.py:175-190]() |
| **LoRA**                  | Low-Rank Adaptation: A parameter-efficient fine-tuning method inserting trainable low-rank matrices into layers.         | `LoraBaseMixin` [src/diffusers/loaders/lora_base.py:30-80]()      |
| **TP / CP**               | Tensor Parallelism and Context Parallelism: Distributed strategies sharding weights or sequence dimensions across devices. | `ContextParallelConfig` [src/diffusers/models/_modeling_parallel.py:40-90]() |
| **DDUF**                  | Distributed Diffusion Universal Format: A standardized checkpoint format supporting distributed model loading.         | Model loading utilities [src/diffusers/pipelines/pipeline_utils.py:30-80]() |
| **PAB**                   | Pyramid Attention Broadcast: Caching and reusing attention outputs across timesteps and blocks to accelerate video generation. | Optimization configs [docs/source/en/optimization/cache.md:30-50]() |
| **DiT**                   | Diffusion Transformer: A denoiser architecture built entirely from transformer blocks rather than UNet convolutions.  | Transformer implementations [src/diffusers/models/transformers/transformer_2d.py:1-50]() |

Sources: [src/diffusers/models/autoencoders/autoencoder_kl.py:10-70](), [src/diffusers/loaders/lora_base.py:30-80](), [src/diffusers/models/_modeling_parallel.py:40-90]()

---

## Domain Concepts

### Attention Backends and Dispatcher
Diffusers routes multi-head attention computations through an attention dispatcher, allowing dynamic switching between optimized backend implementations without changing model definitions.

- **Backends**: Supports FlashAttention, SageAttention, FlexAttention, xFormers, and PyTorch native scaled dot-product attention [docs/source/en/optimization/attention_backends.md:20-30]().
- **API**: Controlled via `ModelMixin.set_attention_backend()` and temporary context managers [docs/source/en/optimization/attention_backends.md:32-62]().

Sources: [docs/source/en/optimization/attention_backends.md:12-78]()

### Inference Optimization Hooks and Caching
A collection of hooks designed to reduce latency by caching intermediate layer outputs, attention maps, or skipping redundant execution branches across denoising steps.

- **FirstBlockCache**: Reuses later layer outputs when early block representations exhibit minimal change between successive timesteps [docs/source/en/optimization/cache.md:100-115]().
- **SeaCache**: Spectral Evolution Aware caching for video generation models like Cosmos 3 [docs/source/en/optimization/cache.md:78-95]().
- **FasterCache**: Combines attention caching with conditional/unconditional branch skipping under classifier-free guidance [docs/source/en/optimization/cache.md:53-76]().

Sources: [docs/source/en/optimization/cache.md:12-115]()

### Modular Pipeline System
A block-based composition framework that allows users and developers to assemble pipelines dynamically from discrete component specs, input parameters, and execution workflows.

- **ComponentsManager**: Manages sub-models and helper configs within modular pipelines [src/diffusers/modular_pipelines/modular_pipeline.py:52-53]().
- **ComponentSpec**: Declarative specification for initializing and loading individual pipeline components [src/diffusers/modular_pipelines/modular_pipeline_utils.py:97-126]().

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:32-72](), [src/diffusers/modular_pipelines/modular_pipeline_utils.py:97-126]()