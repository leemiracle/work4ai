<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 7 Quantization Workflows · fetched 2026-11-28 -->

# Quantization Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/base.py](auto_round/compressors/base.py)
- [auto_round/compressors/shard_writer.py](auto_round/compressors/shard_writer.py)
- [auto_round/special_model_handler.py](auto_round/special_model_handler.py)
- [auto_round/utils/common.py](auto_round/utils/common.py)
- [auto_round/utils/device.py](auto_round/utils/device.py)
- [auto_round/utils/model.py](auto_round/utils/model.py)
- [test/unit/common/utils/test_shard_writer.py](test/unit/common/utils/test_shard_writer.py)

</details>



This page provides a high-level overview of the model-type-specific quantization workflows facilitated by AutoRound. The system supports specialized quantization pipelines tailored for three main model categories:

- **Text-only language models (LLMs)**
- **Multimodal models (MLLMs)**
- **Diffusion models**

Each of these workflows is implemented through dedicated compressor classes that encapsulate the unique data processing, calibration, input handling, and quantization steps relevant to the model type. This approach ensures efficient, accurate quantization tailored to the properties and use cases of each model category.

For detailed guidance and technical depth on any specific model type, please refer to the child pages:

- Text model quantization: see [Text Model Quantization](#7.1)
- Multimodal model quantization: see [Multimodal Model Quantization](#7.2)
- Diffusion model quantization: see [Diffusion Model Quantization](#7.3)

General quantization concepts and configuration details are discussed in [Core Concepts](#4) and the [Quantization Pipeline](#4.4).

---

## Model Type Detection and Workflow Dispatch

AutoRound automatically determines the most suitable quantization workflow by inspecting the provided model and optional extra configurations. This decision is critical for selecting the right compressor class, which governs downstream calibration, tuning, and export behaviors.

The detection and dispatch logic is implemented through a dynamic factory pattern in the `AutoRound` constructor. It considers both the model's architecture and any user-supplied flags to append one or more compressor base classes, resulting in a final compressor type equipped to handle the target model.

```mermaid
flowchart TD
    Input["AutoRound(...) Instantiation"]

    CheckMLLM["is_mllm_model() OR<br/>MLLMExtraConfig specified?"]
    CheckDiffusion["is_diffusion_model() OR<br/>DiffusionExtraConfig specified?"]
    CheckAdam["enable_adam=True?"]

    MLLMPath["Append MLLMCompressor<br/>to model_cls list"]
    DiffusionPath["Append DiffusionCompressor<br/>to model_cls list"]
    LLMPath["Append LLMCompressor<br/>to model_cls list"]

    AdamPath["Append AdamCompressor<br/>to model_cls list"]

    Factory["Create dynamic class:<br/>type('AutoRound', tuple(model_cls), {})"]

    Output["Return instantiated compressor"]

    Input --> CheckMLLM
    CheckMLLM -- "Yes" --> MLLMPath
    CheckMLLM -- "No" --> CheckDiffusion

    CheckDiffusion -- "Yes" --> DiffusionPath
    CheckDiffusion -- "No" --> LLMPath

    MLLMPath --> CheckAdam
    DiffusionPath --> CheckAdam
    LLMPath --> CheckAdam

    CheckAdam -- "Yes" --> AdamPath
    CheckAdam -- "No" --> Factory

    AdamPath --> Factory
    Factory --> Output
```

**Diagram: Model Type Dispatch in AutoRound Factory**

Key dispatch steps:

1. Check if the model qualifies as multimodal (MLLM) either by architecture or `mllm_config` presence.
2. Else, check if it is a diffusion model by architecture or `diffusion_config`.
3. If neither, default to standard language model compressor (`LLMCompressor`).
4. Optionally append `AdamCompressor` for advanced tuning if requested.

This class composition pattern allows flexible combinations like an MLLM with Adam tuning in a clean, DRY architecture.

**Sources:** [auto_round/compressors/base.py:165-185](), [auto_round/compressors/data_driven.py:74-108]()

---

## Model-Type Resolution Utilities

The system uses robust utilities to resolve model types, favoring architecture class names from model configs over `config.model_type` strings to handle exceptional cases like MiMo-Audio models.

| Function                     | Purpose                                                       | File Location                    |
|------------------------------|---------------------------------------------------------------|--------------------------------|
| `resolve_model_type()`        | Resolves effective model type prioritizing architecture class | [auto_round/utils/model.py:48-70]()      |
| `is_moe_model_via_config()`  | Identifies Mixture-of-Experts models from config inspection   | [auto_round/special_model_handler.py:22]() |
| `is_mx_fp()`                 | Determines if backend uses MX floating-point format           | [auto_round/compressors/utils.py:25-31]()    |

**Sources:** [auto_round/utils/model.py:42-70](), [auto_round/special_model_handler.py:24-56](), [auto_round/compressors/utils.py:25-31]()

---

## Compressor Class Hierarchy and Responsibilities

AutoRound's core quantization workflows derive from a base compressor class, specialized into data-driven compressors for different model types. The inheritance graph is approximately:

```mermaid
classDiagram
    class BaseCompressor {
        +model: torch.nn.Module
        +layer_config: dict
        +quant_block_list: list
        +resolve_scheme()
        +quantize()
        +save_pretrained()
    }

    class DataDrivenCompressor {
        +dataset: Union[str, list]
        +iters: int
        +calibrate()
        +cache_inter_data()
    }

    class MLLMCompressor {
        +processor: Any
        +template: Template
        +_get_calibrator_kind() "mllm"
    }

    class DiffusionCompressor {
        +pipe: DiffusionPipeline
        +num_inference_steps: int
        +_get_calibrator_kind() "diffusion"
    }

    BaseCompressor <|-- DataDrivenCompressor
    DataDrivenCompressor <|-- MLLMCompressor
    DataDrivenCompressor <|-- DiffusionCompressor
```

**Diagram: Compressor Classes and Responsibilities**

- `BaseCompressor` defines core quantization interface and model wrapping logic.
- `DataDrivenCompressor` adds dataset-driven calibration and input caching.
- `MLLMCompressor` customizes for multimodal inputs, processor management, and dataset templates.
- `DiffusionCompressor` integrates with diffusion-specific pipelines and inference steps.

**Sources:** [auto_round/compressors/base.py:165-185](), [auto_round/compressors/data_driven.py:74-108](), [auto_round/compressors/diffusion_mixin.py:1-20]()

---

## Workflow Comparison and Distinctions

Though sharing a unified infrastructure and quantization flow, the three workflows differ fundamentally by the input modalities, calibration datasets, batch size constraints, and special model handling.

| Aspect                  | Text (LLM) Workflow                                                 | Multimodal (MLLM) Workflow                                      | Diffusion Workflow                                      |
|-------------------------|-------------------------------------------------------------------|----------------------------------------------------------------|-------------------------------------------------------|
| **Input Type**          | Text token sequences (`input_ids`)                                | Multimodal inputs: text + images/audio/video                   | Text prompts for image/audio generation                |
| **Calibration Module**  | `LLMCalibrator`                                                   | `MLLMCalibrator`                                               | `DiffusionCalibrator`                                  |
| **Default Dataset**     | Typically `NeelNanda/pile-10k`                                   | Often uses `llava_conv_58k` or vision-language datasets       | Commonly `coco2014`, `audiocaps`                       |
| **Batch Size**          | Configurable, often moderate (default 8)                         | Often limited due to memory, sometimes to batch size 1         | Typically batch size 1                                   |
| **Special Handling**    | Support for MoE models: fused/unfused experts, tie_word_embeddings | Processor wrapping for image/text, special input pipelines      | Unique generative pipelines, caching `hidden_states`   |

These distinctions reflect the varying computational demands and input modalities of each model type, guiding calibration and tuning specifics.

**Sources:** [auto_round/compressors/data_driven.py:84-85](), [auto_round/special_model_handler.py:24-34](), [docs/step_by_step.md:6-12]()

---

## Common Workflow Components

Despite differences, the underlying quantization flow shares consistent stages, implemented by all compressors:

```mermaid
flowchart TD
    subgraph "Initialization"
        Init["BaseCompressor.__init__()"]
        Scheme["resolve_scheme()"]
        LayerCfg["Layer Configuration Resolution"]
    end
    
    subgraph "Calibration Preparation"
        GetCal["get_calibrator(kind)"]
        CacheInputs["cache_inter_data()"]
        BlockForward["make_block_forward_func()"]
    end
    
    subgraph "Quantization Loop"
        IterateBlocks["Iterate over model blocks"]
        WrapLayer["Inject & wrap linear modules (WrapperLinear)"]
        TuneParams["Tune via SignRound/AdamRound"]
        UnwrapLayer["Remove wrappers & apply quantization"]
    end
    
    subgraph "Export"
        ImmediatePack["Optionally immediate_pack()"]
        ShardSave["ShardWriter.save_module()"]
        SaveCheckpoints["save_pretrained() final export"]
    end
    
    Init --> Scheme --> LayerCfg
    LayerCfg --> GetCal --> CacheInputs
    CacheInputs --> BlockForward --> IterateBlocks
    IterateBlocks --> WrapLayer --> TuneParams --> UnwrapLayer
    UnwrapLayer --> IterateBlocks
    UnwrapLayer --> ImmediatePack --> ShardSave --> SaveCheckpoints
```

**Diagram: Shared Quantization Workflow Execution Flow**

This flow ensures consistent processes like layer discovery, input caching, tuning epochs, and efficient exporting, while allowing model-specific overrides and calibrations.

### Shared Components Summary

- **ShardWriter**: A singleton utility managing shard-wise checkpoint saving, supporting both binary and `safetensors` formats intelligently [auto_round/compressors/shard_writer.py:42-98]().
- **Special Model Handlers**: Provide hooks for models requiring positional input normalization (e.g., Gemma4) or expert layer fusion/unfusion for MoE models [auto_round/special_model_handler.py:74-92](), [auto_round/special_model_handler.py:21-22]().
- **Block Forward Utilities**: Abstracted functions that wrap block forward calls handling argument normalization across devices and model types [auto_round/compressors/utils.py:109-172]().

**Sources:** [auto_round/compressors/base.py:165-200](), [auto_round/compressors/data_driven.py:125-137](), [auto_round/compressors/shard_writer.py:42-98]()

---

## Workflow-Specific Considerations

### Text Model Quantization

Text-only language models use the standard LLM calibration and quantization procedures. They often benefit from expert handling in MoE architectures with fused expert execution that optimizes memory and compute during quantization. Special cases like `lm_head` sharing or tied embeddings are handled carefully for correct parameter offloading and checkpoint saving.

For comprehensive details and examples, see [Text Model Quantization](#7.1).

### Multimodal Model Quantization

Multimodal models require additional attention to input handling: processors for different data types (vision, audio) and dataset templates suited for multimodal calibration. Models such as `qwen2_vl` and `mllama` have enforced batch size limits during calibration to avoid out-of-memory errors.

For in-depth workflow, processor integration, and calibration dataset usage, see [Multimodal Model Quantization](#7.2).

### Diffusion Model Quantization

Diffusion pipelines necessitate special consideration because of the generative denoising process. Calibration datasets (e.g., COCO, AudioCaps) and `DiffusionMixin` allow integration with popular diffusion frameworks for evaluating and calibrating at the correct inference steps. Unique caching of hidden states and replay inputs are part of their pipeline.

For detailed technical treatment of diffusion model quantization, including replay input handling and denoising loops, see [Diffusion Model Quantization](#7.3).

**Sources:** [auto_round/special_model_handler.py:24-34](), [auto_round/compressors/utils.py:109-172](), [docs/step_by_step.md:6-12]()

---

# Summary

AutoRound provides a modular and extensible quantization system that dynamically selects the appropriate model-specific quantization workflow via a flexible factory pattern. Each specialized compressor balances shared core logic with unique model-type adaptations, optimizing quantization quality and efficiency for text, multimodal, and diffusion models alike.

For workflow implementation details and best practices, please follow the links to the child pages dedicated to each model type.

---

_End of Quantization Workflows (Section 7)_

---

