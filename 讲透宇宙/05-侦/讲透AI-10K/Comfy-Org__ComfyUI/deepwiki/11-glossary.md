<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [api_server/routes/internal/internal_routes.py](api_server/routes/internal/internal_routes.py)
- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/comfy_types/node_typing.py](comfy/comfy_types/node_typing.py)
- [comfy/extra_samplers/uni_pc.py](comfy/extra_samplers/uni_pc.py)
- [comfy/float.py](comfy/float.py)
- [comfy/k_diffusion/sa_solver.py](comfy/k_diffusion/sa_solver.py)
- [comfy/k_diffusion/sampling.py](comfy/k_diffusion/sampling.py)
- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/lora.py](comfy/lora.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/model_management.py](comfy/model_management.py)
- [comfy/model_patcher.py](comfy/model_patcher.py)
- [comfy/ops.py](comfy/ops.py)
- [comfy/quant_ops.py](comfy/quant_ops.py)
- [comfy/sample.py](comfy/sample.py)
- [comfy/samplers.py](comfy/samplers.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy/utils.py](comfy/utils.py)
- [comfy_api/latest/_io.py](comfy_api/latest/_io.py)
- [comfy_extras/nodes_ar_video.py](comfy_extras/nodes_ar_video.py)
- [comfy_extras/nodes_camera.py](comfy_extras/nodes_camera.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_custom_sampler.py](comfy_extras/nodes_custom_sampler.py)
- [comfy_extras/nodes_gaussian_splat.py](comfy_extras/nodes_gaussian_splat.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [nodes.py](nodes.py)
- [requirements.txt](requirements.txt)
- [server.py](server.py)
- [tests-unit/comfy_api_test/io_dynamic_group_test.py](tests-unit/comfy_api_test/io_dynamic_group_test.py)
- [tests-unit/comfy_quant/test_mixed_precision.py](tests-unit/comfy_quant/test_mixed_precision.py)
- [tests-unit/execution_test/dynamic_group_test.py](tests-unit/execution_test/dynamic_group_test.py)

</details>



## Purpose and scope

This page defines core ComfyUI terms and maps user-facing concepts to code entities. It focuses on concepts visible in the supplied source excerpts; pointers identify the relevant implementation locations. [nodes.py:58-79](), [execution.py:57-80](), [comfy/model_management.py:45-61]()

Sources: [nodes.py:58-79](), [execution.py:57-80](), [comfy/model_management.py:45-61]()

## Core Domain Concepts

### Conditioning

**Conditioning** is guidance data supplied to a model during sampling. The built-in `CLIPTextEncode` node tokenizes text with `clip.tokenize(text)` and encodes the tokens with `clip.encode_from_tokens_scheduled(tokens)`, returning an `IO.CONDITIONING` value. [nodes.py:58-79]()

The conditioning-transform nodes demonstrate common operations:

- `ConditioningCombine.combine` concatenates the two conditioning lists. [nodes.py:82-94]()
- `ConditioningAverage.addWeighted` interpolates embedding tensors and, when present, pooled outputs according to `conditioning_to_strength`. [nodes.py:96-134]()
- `ConditioningConcat.concat` appends the source embedding tensor along its sequence dimension. [nodes.py:136-162]()
- `ConditioningMultiply.multiply` scales embedding and pooled-output values; its implementation continues beyond the supplied excerpt, so this page does not describe its full behavior. [nodes.py:164-183]()

At sampling time, `get_area_and_mult` reads optional timestep bounds, spatial `area`, `strength`, and `mask` metadata, then constructs a conditioning object containing processed model conditions and related control data. [comfy/samplers.py:33-116]()

Sources: [nodes.py:58-79](), [nodes.py:82-94](), [nodes.py:96-134](), [nodes.py:136-162](), [nodes.py:164-183](), [comfy/samplers.py:33-116]()

### Latent

A **latent** is a tensor representation used as model input or output instead of directly operating on image pixels. The available excerpts show that `BaseModel` stores a model configuration’s `latent_format`, and that the SD15 model configuration selects `latent_formats.SD15`. [comfy/model_base.py:171-180](), [comfy/supported_models.py:54-69]()

Sampling-side area and mask handling operates on dimensions of the input tensor and can narrow the tensor to a specified conditioning area. [comfy/samplers.py:33-79]()

Sources: [comfy/model_base.py:171-180](), [comfy/supported_models.py:54-69](), [comfy/samplers.py:33-79]()

### ModelPatcher

`ModelPatcher` is the model-management abstraction imported by the execution and model code. Its supplied definition excerpt shows helper functions and state-management machinery around patching, but does not include the class declaration itself. [comfy/model_patcher.py:34-52]()

`load_lora_for_models` demonstrates its use: it clones the model patcher and applies loaded patches with `add_patches`; the CLIP object is cloned and patched separately. [comfy/sd.py:110-142]() A separate bypass path identifies `WeightAdapterBase` patches and routes them through `BypassInjectionManager`, while other patch types use regular patching. [comfy/sd.py:145-197]()

Sources: [comfy/model_patcher.py:34-52](), [comfy/sd.py:110-142](), [comfy/sd.py:145-197]()

## Codebase Entities & Systems

### Memory and Device Management

`VRAMState` names memory operating modes: `DISABLED`, `NO_VRAM`, `LOW_VRAM`, `NORMAL_VRAM`, `HIGH_VRAM`, and `SHARED`. The module initializes the current state to `NORMAL_VRAM`; this excerpt does not show the later logic that determines or changes the state. [comfy/model_management.py:45-64]()

`CPUState` distinguishes GPU, CPU, and MPS modes. `get_torch_device()` returns the configured DirectML device when enabled, otherwise selects MPS or CPU where configured, and checks XPU, NPU, and MLU before falling back to the current CUDA device. [comfy/model_management.py:53-56](), [comfy/model_management.py:195-214]()

`get_all_torch_devices()` documents that both NVIDIA and AMD/ROCm GPUs are exposed through `torch.cuda`, and enumerates devices for CUDA, XPU, and NPU in the shown implementation. [comfy/model_management.py:215-230]()

The operations module delegates weight casting to `comfy.model_management.cast_to` through `cast_to_input`; it also contains `cast_modules_with_vbar` for module casting with VBar-related buffer handling. [comfy/ops.py:122-145]()

Sources: [comfy/model_management.py:45-64](), [comfy/model_management.py:195-230](), [comfy/ops.py:122-145]()

### Model Types and Sampling

`ModelType` is an enum used to distinguish prediction and sampling families, including `EPS`, `V_PREDICTION`, `EDM`, `FLOW`, `FLUX`, `FLOW_COSMOS`, and `FLOW_AV`. [comfy/model_base.py:102-115]()

`model_sampling(model_config, model_type)` maps those enum values to sampling and prediction classes, then creates a `ModelSampling` class combining the selected sampling implementation and prediction class. For example, `FLOW` selects `ModelSamplingDiscreteFlow` with `CONST`, while `FLUX` selects `ModelSamplingFlux` with `CONST`. [comfy/model_base.py:118-159]()

`BaseModel` stores its `model_config`, `latent_format`, manual-cast dtype, device, and current patcher reference. [comfy/model_base.py:171-180]()

Sources: [comfy/model_base.py:102-115](), [comfy/model_base.py:118-159](), [comfy/model_base.py:171-180]()

### Attention and GQA

**SDPA** means scaled dot-product attention in this code: `scaled_dot_product_attention` ultimately delegates to PyTorch’s `torch.nn.functional.scaled_dot_product_attention`. On supported CUDA configurations, the module sets a backend priority that includes Flash, cuDNN, efficient, and math attention. [comfy/ops.py:58-63](), [comfy/ops.py:66-105]()

**GQA** means grouped-query attention in the helper names and validation logic. `gqa_repeat_factor` checks key/value head agreement and whether query heads are divisible by key heads; `repeat_kv_for_gqa` repeats key/value tensors when required. [comfy/ops.py:42-56]()

Sources: [comfy/ops.py:42-63](), [comfy/ops.py:66-105]()

### Execution and Caching

`DynamicPrompt` and `ExecutionList` are graph-execution entities imported by `execution.py`; `get_input_data` inspects node inputs and resolves linked inputs against execution context. [execution.py:36-44](), [execution.py:164-184]()

`CacheSet` groups output and object caches. It can initialize a null cache, hierarchical cache, LRU output cache, or RAM-pressure output cache; the default branch initializes the classic hierarchical caches. [execution.py:114-160]()

`IsChangedCache` consults a node’s `fingerprint_inputs` override or legacy `IS_CHANGED` method when available, and stores the result per node. [execution.py:65-106]()

Sources: [execution.py:36-44](), [execution.py:65-106](), [execution.py:114-160](), [execution.py:164-184]()

### Node API and Input Types

`CLIPTextEncode` illustrates a node using `ComfyNodeABC`, `InputTypeDict`, and `IO` symbols imported by `nodes.py`. It declares its input schema with `INPUT_TYPES`, its output type with `RETURN_TYPES`, and its execution method with `FUNCTION = "encode"`. [nodes.py:29-33](), [nodes.py:58-79]()

The execution engine identifies a V3 node by checking whether its class derives from `_ComfyNodeInternal`; for such nodes, it finalizes inputs through `_io.get_finalized_class_inputs`. [execution.py:164-171]()

Sources: [nodes.py:29-33](), [nodes.py:58-79](), [execution.py:48-50](), [execution.py:164-171]()

## Technical Architecture Diagrams

### Workflow Submission: Natural Language Space to Code Entity Space

The diagram maps a user-submitted workflow and its node connections to the server and execution symbols shown in the supplied excerpts. The `/prompt` route is named in the supplied wiki scope, but the route’s handler is not included in the excerpts; the diagram therefore treats `/prompt` as the user-facing submission concept, not as a verified call-site detail. [server.py:8-15](), [execution.py:36-44](), [execution.py:121-160]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        Workflow["Workflow JSON"]
        Connections["Node connections"]
        Submit["Submit prompt"]
    end

    subgraph "Code Entity Space"
        Server["server.py: PromptServer context"]
        Graph["execution.py: DynamicPrompt"]
        List["execution.py: ExecutionList"]
        Inputs["execution.py: get_input_data"]
        Cache["execution.py: CacheSet"]
    end

    Workflow --> Connections
    Connections --> Submit
    Submit --> Server
    Server --> Graph
    Graph --> List
    List --> Inputs
    List --> Cache
```

**Sources:** [server.py:8-15](), [execution.py:36-44](), [execution.py:121-160](), [execution.py:164-184]()

### Prompt Encoding: Natural Language Space to Code Entity Space

This diagram connects a prompt string to the node methods that tokenize and encode it, then to the conditioning type consumed by the sampling subsystem. [nodes.py:58-79](), [comfy/samplers.py:33-116]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        Text["Prompt text"]
        Guidance["Guidance for generation"]
    end

    subgraph "Code Entity Space"
        Encode["nodes.py: CLIPTextEncode.encode"]
        Tokenize["clip.tokenize"]
        Scheduled["clip.encode_from_tokens_scheduled"]
        Type["IO.CONDITIONING"]
        Sampling["comfy/samplers.py: get_area_and_mult"]
    end

    Text --> Encode
    Encode --> Tokenize
    Tokenize --> Scheduled
    Scheduled --> Type
    Type --> Sampling
    Sampling --> Guidance
```

**Sources:** [nodes.py:58-79](), [comfy/samplers.py:33-116]()

### Model and LoRA Patching Lifecycle

The diagram associates model and LoRA concepts with the concrete classes and functions visible in the supplied excerpts. `BaseModel` is shown as the model abstraction; the excerpt establishes that `ModelPatcher` is used to clone and patch models, but does not show the complete checkpoint-loading pipeline. [comfy/model_base.py:171-180](), [comfy/sd.py:110-142](), [comfy/sd.py:145-197]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        Model["Base model"]
        Adapter["LoRA adapter"]
        Patched["Model with adapter behavior"]
    end

    subgraph "Code Entity Space"
        Base["comfy/model_base.py: BaseModel"]
        Load["comfy/sd.py: load_lora_for_models"]
        Convert["comfy.lora_convert.convert_lora"]
        LoadWeights["comfy.lora.load_lora"]
        Patcher["ModelPatcher.clone"]
        Add["ModelPatcher.add_patches"]
        Bypass["load_bypass_lora_for_models"]
        AdapterType["WeightAdapterBase"]
    end

    Model --> Base
    Adapter --> Load
    Load --> Convert
    Convert --> LoadWeights
    LoadWeights --> Patcher
    Patcher --> Add
    Add --> Patched
    Adapter --> Bypass
    Bypass --> AdapterType
```

**Sources:** [comfy/model_base.py:171-180](), [comfy/sd.py:110-142](), [comfy/sd.py:145-197]()

## Glossary Table

| Term | Definition | Code pointer |
|---|---|---|
| **BaseModel** | Model abstraction that stores model configuration, latent format, device, and a current patcher reference. | [comfy/model_base.py:171-180]() |
| **CacheSet** | Execution cache coordinator that selects cache implementations for outputs and objects. | [execution.py:114-160]() |
| **Conditioning** | Encoded guidance data represented by the `IO.CONDITIONING` node type and processed by sampling code. | [nodes.py:58-79](), [comfy/samplers.py:33-116]() |
| **DynamicPrompt** | Runtime graph abstraction imported by the execution engine. | [execution.py:36-44]() |
| **ExecutionList** | Execution scheduling abstraction imported by the execution engine. | [execution.py:36-44]() |
| **GQA** | Grouped-query attention helper logic that validates and expands key/value heads as needed. | [comfy/ops.py:42-56]() |
| **Latent format** | Model-family-specific latent representation selected through a model configuration. | [comfy/model_base.py:171-180](), [comfy/supported_models.py:54-69]() |
| **ModelPatcher** | Model patching abstraction used by LoRA-loading code to clone models and add patches. | [comfy/sd.py:110-142]() |
| **ModelType** | Enum identifying prediction or flow families used to select sampling implementations. | [comfy/model_base.py:102-159]() |
| **SDPA** | Scaled-dot-product attention implementation delegated to PyTorch, with CUDA backend selection where supported. | [comfy/ops.py:58-105]() |
| **V3 node** | Node recognized by the execution engine through `_ComfyNodeInternal`, with inputs finalized through `_io.get_finalized_class_inputs`. | [execution.py:164-171]() |
| **VRAMState** | Enum for memory modes such as `LOW_VRAM`, `NORMAL_VRAM`, and `SHARED`. | [comfy/model_management.py:45-52]() |
| **WeightAdapterBase** | Adapter base type used by the bypass-LoRA path to distinguish adapter patches from regular patches. | [comfy/sd.py:164-179]() |

Sources: [comfy/model_base.py:102-180](), [comfy/supported_models.py:54-69](), [execution.py:36-44](), [execution.py:114-160](), [nodes.py:58-79](), [comfy/samplers.py:33-116](), [comfy/ops.py:42-105](), [comfy/model_management.py:45-52](), [comfy/sd.py:110-179]()

## Additional Notes

- **Execution context:** The engine imports graph, validation, progress, and current-node-context utilities. The supplied excerpts show `get_input_data` resolving links and `IsChangedCache` checking node fingerprints or `IS_CHANGED`; they do not establish the complete execution lifecycle. [execution.py:36-50](), [execution.py:65-106](), [execution.py:164-184]()
- **Node compatibility:** The supplied code includes both an `INPUT_TYPES`-based node declaration and a V3 path that finalizes inputs for `_ComfyNodeInternal` subclasses. [nodes.py:58-79](), [execution.py:164-171]()
- **Model-family coverage:** `supported_models.py` defines model-family classes such as `SD15`; `model_base.py` provides model-type and sampling selection abstractions. [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159]()

Sources: [execution.py:36-50](), [execution.py:65-106](), [execution.py:164-184](), [nodes.py:58-79](), [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159]()