<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 26 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/core/loader/config.py](diffsynth/core/loader/config.py)
- [diffsynth/core/loader/file.py](diffsynth/core/loader/file.py)
- [diffsynth/diffusion/training_module.py](diffsynth/diffusion/training_module.py)
- [diffsynth/models/z_image_text_encoder.py](diffsynth/models/z_image_text_encoder.py)
- [docs/en/Research_Tutorial/train_from_scratch.md](docs/en/Research_Tutorial/train_from_scratch.md)
- [docs/en/Research_Tutorial/train_from_scratch.py](docs/en/Research_Tutorial/train_from_scratch.py)
- [docs/en/Training/Understanding_Diffusion_models.md](docs/en/Training/Understanding_Diffusion_models.md)
- [docs/zh/Research_Tutorial/train_from_scratch.md](docs/zh/Research_Tutorial/train_from_scratch.md)
- [docs/zh/Research_Tutorial/train_from_scratch.py](docs/zh/Research_Tutorial/train_from_scratch.py)

</details>



The Developer Guide provides a technical overview for engineers looking to extend DiffSynth-Studio with new model architectures, customized inference pipelines, or advanced training workflows. The framework is designed around a modular abstraction layer that separates model logic from pipeline orchestration and VRAM management.

### System Architecture Overview

DiffSynth-Studio utilizes a decoupled architecture where models are registered as components and orchestrated by a pipeline. The following diagram illustrates the relationship between core code entities.

**Architecture Flow: From Configuration to Execution**

```mermaid
graph TD
    subgraph "Configuration Space"
        A["ModelConfig"] -->|defines| B["model_id / path"]
        A -->|specifies| C["VRAM States"]
    end

    subgraph "Code Entity Space"
        D["BasePipeline"] -->|contains| E["ModelPool"]
        E -->|manages| F["Model Components"]
        D -->|executes| G["PipelineUnitRunner"]
        G -->|iterates| H["PipelineUnit"]
        H -->|calls| I["model_fn"]
    end

    A -.->|instantiated in| D
    F -.->|passed to| I
```

**Sources:** [diffsynth/core/loader/config.py:9-26](), [diffsynth/diffusion/base_pipeline.py:111-128]() (derived from logic in `AAAImagePipeline` example).

---

### Integrating New Models

Integrating a new model involves defining the architecture in `diffsynth/models`, creating a state dict converter to map weights from original formats (e.g., HuggingFace or ModelScope), and registering the model in the loading system.

Key components for model integration:
* **Model Definition**: Implement the model as a `torch.nn.Module`.
* **State Dict Conversion**: Use `diffsynth.core.load_state_dict` to handle `.safetensors` or `.bin` files [diffsynth/core/loader/file.py:5-23]().
* **Model Configuration**: Use the `ModelConfig` class to define how the model should be downloaded and loaded [diffsynth/core/loader/config.py:9-26]().

For details, see [Integrating New Models](#26.1).

**Sources:** [diffsynth/core/loader/config.py:9-26](), [diffsynth/core/loader/file.py:5-23](), [docs/en/Research_Tutorial/train_from_scratch.md:93-128]().

---

### Building Custom Pipelines

Pipelines in DiffSynth-Studio are subclasses of `BasePipeline` that orchestrate multiple models (VAE, Text Encoder, DiT/UNet) through a sequence of `PipelineUnit` objects.

**Pipeline Execution Logic**

```mermaid
sequenceDiagram
    participant P as BasePipeline
    participant R as PipelineUnitRunner
    participant U as PipelineUnit
    participant M as ModelPool

    P->>M: download_and_load_models(configs)
    P->>R: run(units, inputs)
    loop For each unit
        R->>U: process(pipe, inputs)
        U->>M: fetch_model(model_name)
        U->>U: model_fn(model, ...)
        U-->>R: updated_params
    end
    R-->>P: final_output
```

* **`BasePipeline`**: The foundation class providing VRAM management and model loading utilities [diffsynth/diffusion/base_pipeline.py:111-128]().
* **`PipelineUnit`**: Atomic processing steps (e.g., prompt encoding, noise initialization) that allow for granular control over the generation loop [diffsynth/diffusion/training_module.py:8-15]().
* **VRAM Management**: Pipelines automatically handle the transition of models between `offload`, `onload`, `preparing`, and `computation` states based on `ModelConfig` [diffsynth/core/loader/config.py:109-119]().

For details, see [Building Custom Pipelines](#26.2).

**Sources:** [diffsynth/diffusion/base_pipeline.py:111-128](), [diffsynth/diffusion/training_module.py:8-15](), [diffsynth/core/loader/config.py:109-119]().

---

### Training Framework Extension

The training framework is built around `DiffusionTrainingModule`, which provides infrastructure for LoRA injection, gradient checkpointing, and distributed training via Accelerate.

* **`DiffusionTrainingModule`**: Base class for training wrappers. It includes methods for adding LoRA adapters [diffsynth/diffusion/training_module.py:94-105]() and exporting trainable state dicts [diffsynth/diffusion/training_module.py:119-129]().
* **Loss Functions**: Implements specialized losses like `FlowMatchSFTLoss` for modern DiT architectures [docs/en/Research_Tutorial/train_from_scratch.md:29-29]().
* **Data Handling**: Uses `UnifiedDataset` to manage multi-modal inputs for training [docs/en/Research_Tutorial/train_from_scratch.md:28-28]().

For details, see [Training Framework](#21).

**Sources:** [diffsynth/diffusion/training_module.py:72-129](), [docs/en/Research_Tutorial/train_from_scratch.md:28-29]().

---

### Diffusion Templates Framework

The Diffusion Templates framework is a controllable generation plugin system. It allows developers to inject custom logic into existing pipelines without modifying the base classes.

* **`TemplatePipeline`**: A wrapper that enables template-based control.
* **`TemplateModel`**: Defines the forward pass and input processing for the template [diffsynth/diffusion/training_module.py:45-45]().
* **Integration**: Templates interact with pipelines through specific units like `GeneralUnit_TemplateForward` [diffsynth/diffusion/training_module.py:49-58]().

For details, see [Diffusion Templates Framework](#26.3).

**Sources:** [diffsynth/diffusion/training_module.py:31-70]().

---

