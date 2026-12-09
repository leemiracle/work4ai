<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 9 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/engine/base.py](hqq/engine/base.py)
- [hqq/models/base.py](hqq/models/base.py)

</details>



This document covers advanced features and internal systems of HQQ intended for power users, contributors, and developers extending the framework. The material assumes familiarity with basic HQQ concepts covered in earlier sections.

This page provides an overview of three major subsystems:
- **Engine Architecture** - Framework integration and registry patterns (see [9.1](#9.1) for details)
- **Model Patching System** - Layer replacement and model transformation mechanisms (see [9.2](#9.2) for details)
- **Custom Backend Development** - Extending HQQ with new quantization backends (see [9.3](#9.3) for details)

For information about using these systems as an end-user, see [Framework Integration](#4) and [Inference Optimization](#6). This section focuses on the internal architecture and extension points.

---

## System Architecture Overview

HQQ is designed with a layered architecture that separates concerns between framework integration, model management, and quantization execution. Understanding this architecture is essential for extending HQQ or integrating it with new frameworks.

### Architecture Layers

```mermaid
graph TB
    subgraph "Framework Integration Layer"
        HQQWrapper["HQQWrapper<br/>Abstract base class"]
        HQQModelForCausalLM["HQQModelForCausalLM<br/>HuggingFace integration"]
        HQQtimm["HQQtimm<br/>Timm integration"]
        VLLM["vLLM patches<br/>On-the-fly quantization"]
    end
    
    subgraph "Model Management Layer"
        BaseHQQModel["BaseHQQModel<br/>Model lifecycle management"]
        BasePatch["BasePatch<br/>Layer patching logic"]
    end
    
    subgraph "Registry System"
        REGISTRY["_HQQ_REGISTRY<br/>Architecture to implementation mapping"]
    end
    
    subgraph "Core Quantization"
        HQQLinear["HQQLinear<br/>Quantized layers"]
        Quantizer["Quantizer<br/>Low-level operations"]
    end
    
    HQQWrapper --> REGISTRY
    HQQModelForCausalLM --> HQQWrapper
    HQQtimm --> HQQWrapper
    VLLM -.-> HQQWrapper
    
    HQQWrapper --> BaseHQQModel
    BaseHQQModel --> BasePatch
    
    REGISTRY --> BaseHQQModel
    
    BasePatch --> HQQLinear
    HQQLinear --> Quantizer
    
    style HQQWrapper fill:#f9f9f9
    style BaseHQQModel fill:#f9f9f9
    style REGISTRY fill:#f0f0f0
```

**Architecture Layers Explained**

The architecture consists of four primary layers that interact through well-defined interfaces:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Framework Integration** | `HQQWrapper`, `HQQModelForCausalLM`, `HQQtimm` | Provides framework-specific APIs and handles model loading/saving for each framework |
| **Registry System** | `_HQQ_REGISTRY` dictionary | Maps model architectures (e.g., "llama", "mistral") to implementation classes |
| **Model Management** | `BaseHQQModel`, `BasePatch` | Manages model lifecycle, serialization, and layer patching |
| **Core Quantization** | `HQQLinear`, `Quantizer` | Executes low-level quantization and inference operations |

Sources: [hqq/engine/base.py:1-102](), [hqq/models/base.py:1-648]()

---

## The Engine System

The engine system provides a unified interface for integrating HQQ with different ML frameworks. It uses an abstract base class pattern with framework-specific implementations.

### HQQWrapper Base Class

The `HQQWrapper` class [hqq/engine/base.py:13-102]() defines the interface that all framework integrations must implement. It provides three categories of functionality:

**Core Methods**

```mermaid
graph LR
    subgraph "HQQWrapper Interface"
        quantize_model_["quantize_model_()<br/>Quantize a loaded model"]
        save_quantized_["save_quantized_()<br/>Save quantized model"]
        from_quantized["from_quantized()<br/>Load quantized model"]
    end
    
    subgraph "Protected Helpers"
        _get_arch_key["_get_arch_key_from_save_dir()<br/>Extract architecture key"]
        _get_hqq_class["_get_hqq_class()<br/>Lookup implementation"]
        _check_arch_support["_check_arch_support()<br/>Validate architecture"]
    end
    
    subgraph "Registry Access"
        _HQQ_REGISTRY["_HQQ_REGISTRY<br/>Dict mapping arch to class"]
    end
    
    quantize_model_ --> _get_hqq_class
    save_quantized_ --> _get_hqq_class
    from_quantized --> _get_arch_key
    from_quantized --> _check_arch_support
    
    _get_hqq_class --> _HQQ_REGISTRY
    _check_arch_support --> _HQQ_REGISTRY
    
    style _HQQ_REGISTRY fill:#f0f0f0
```

**Method Summary**

| Method | Purpose | Required Override |
|--------|---------|------------------|
| `_get_arch_key_from_save_dir()` | Extract model architecture identifier from saved config | ✓ Yes |
| `_get_hqq_class()` | Retrieve implementation class from registry | ✗ No (provided) |
| `quantize_model_()` | Quantize an already-loaded model | ✗ No (provided) |
| `save_quantized_()` | Save quantized model to disk | ✗ No (provided) |
| `from_quantized()` | Load quantized model from disk or HuggingFace Hub | ✗ No (provided) |

Sources: [hqq/engine/base.py:13-102]()

### Registry Pattern

The engine system uses a registry dictionary (`_HQQ_REGISTRY`) to map model architectures to their corresponding `BaseHQQModel` implementations. This enables runtime polymorphism without hardcoded conditionals.

**Registry Lookup Flow**

```mermaid
flowchart TB
    INPUT["Model or save_dir"]
    
    GET_KEY{"Extract arch_key"}
    GET_KEY -->|"From model object"| MODEL_ATTR["model.arch_key attribute"]
    GET_KEY -->|"From save_dir"| CONFIG["_get_arch_key_from_save_dir()"]
    
    MODEL_ATTR --> LOOKUP["_HQQ_REGISTRY[arch_key]"]
    CONFIG --> LOOKUP
    
    LOOKUP --> VALIDATE{"Architecture<br/>supported?"}
    
    VALIDATE -->|Yes| CLASS["BaseHQQModel subclass<br/>e.g., LlamaHQQ"]
    VALIDATE -->|No| ERROR["Assertion error"]
    
    CLASS --> USE["Use class methods:<br/>quantize_model()<br/>save_quantized()<br/>from_quantized()"]
    
    style LOOKUP fill:#f0f0f0
```

The registry is populated by framework-specific engines when they import their model implementations. For example, `HQQModelForCausalLM` registers all supported HuggingFace architectures.

**Key Methods**

- `_get_hqq_class(arg)` [hqq/engine/base.py:19-21]() - Retrieves implementation class from registry given architecture key or model object
- `_check_arch_support(arg)` [hqq/engine/base.py:37-41]() - Validates that an architecture is registered before proceeding

Sources: [hqq/engine/base.py:13-102]()

---

## The Patching System

The patching system is responsible for transforming a standard neural network model into a quantized model by replacing layers. This system is built around two core abstractions: `BasePatch` for defining patching logic, and `BaseHQQModel` for orchestrating the patching process.

### BasePatch Class

The `BasePatch` class [hqq/models/base.py:110-222]() provides the foundational layer patching functionality. It separates the patching of linear layers (which get quantized) from non-linear layers (which get moved to appropriate devices/dtypes).

**Patching Architecture**

```mermaid
graph TB
    subgraph "Model Structure"
        MODEL["Original Model<br/>nn.Linear layers"]
    end
    
    subgraph "BasePatch Methods"
        SETUP["set_auto_linear_tags()<br/>Identify quantizable layers"]
        AUTONAME["autoname_modules()<br/>Assign .name to all modules"]
        FREEZE["freeze_model()<br/>Set requires_grad=False"]
    end
    
    subgraph "Layer Iteration"
        PATCH_LINEAR["patch_linearlayers()<br/>Process nn.Linear"]
        PATCH_NONLINEAR["patch_nonlinearlayers()<br/>Process other layers"]
    end
    
    subgraph "Patching Functions"
        LINEAR_FCT["patch_linear_fct<br/>nn.Linear → HQQLinear"]
        NONLINEAR_FCT["patch_nonlinear_fct<br/>Move to device/dtype"]
    end
    
    subgraph "Patched Model"
        PATCHED["Patched Model<br/>HQQLinear layers"]
    end
    
    MODEL --> SETUP
    SETUP --> AUTONAME
    AUTONAME --> FREEZE
    
    FREEZE --> PATCH_LINEAR
    FREEZE --> PATCH_NONLINEAR
    
    PATCH_LINEAR --> LINEAR_FCT
    PATCH_NONLINEAR --> NONLINEAR_FCT
    
    LINEAR_FCT --> PATCHED
    NONLINEAR_FCT --> PATCHED
    
    style SETUP fill:#f9f9f9
    style PATCH_LINEAR fill:#f0f0f0
    style LINEAR_FCT fill:#f0f0f0
```

**Core Patching Methods**

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `patch_linearlayers()` | Iterate through linear layers and apply patching function | `patch_fct`, `patch_params` | Modified model |
| `patch_nonlinearlayers()` | Iterate through non-linear layers and apply patching function | `patch_fct` | Modified model |
| `patch_model()` | Main entry point that orchestrates complete patching process | Both patch functions | Fully patched model |

Sources: [hqq/models/base.py:110-222]()

### Linear Tag System

The patching system uses a **linear tag** mechanism to identify and configure quantization on a per-layer basis. Linear tags are canonical identifiers for layer types (e.g., `"self_attn.q_proj"`, `"mlp.up_proj"`).

**Tag Generation Process**

```mermaid
flowchart LR
    FULL["Full module name<br/>model.layers.31.self_attn.q_proj"]
    
    SPLIT["Split by '.'"]
    
    FILTER["Filter out:<br/>• 'model'<br/>• 'layers'<br/>• Numeric strings"]
    
    REJOIN["Rejoin with '.'"]
    
    TAG["Linear tag<br/>self_attn.q_proj"]
    
    FULL --> SPLIT
    SPLIT --> FILTER
    FILTER --> REJOIN
    REJOIN --> TAG
```

The function `name_to_linear_tag()` [hqq/models/base.py:61-68]() performs this transformation. This allows configuration dictionaries to specify quantization parameters per layer type rather than per layer instance.

**Example Tag Usage**

```python
# Instead of specifying each layer individually:
# "model.layers.0.self_attn.q_proj": {...}
# "model.layers.1.self_attn.q_proj": {...}
# ...

# Use tags to configure all instances:
quant_config = {
    "self_attn.q_proj": {"nbits": 4, "group_size": 64},
    "self_attn.k_proj": {"nbits": 4, "group_size": 64},
    "mlp.up_proj": {"nbits": 2, "group_size": 128},  # More aggressive for MLP
}
```

**Key Functions**

- `get_linear_tags_from_model()` [hqq/models/base.py:81-86]() - Extracts all unique linear tags from a model
- `name_to_linear_tag()` [hqq/models/base.py:61-68]() - Converts full module name to canonical tag
- `find_parent()` [hqq/models/base.py:47-52]() - Locates parent module for layer replacement

Sources: [hqq/models/base.py:41-87]()

---

## BaseHQQModel Class

The `BaseHQQModel` class [hqq/models/base.py:224-648]() implements the high-level model management functionality including quantization, serialization, and loading. It works in conjunction with `BasePatch` to provide the complete model lifecycle management.

### Abstract Methods

Framework-specific implementations must override these methods:

| Method | Purpose | Implementation Required |
|--------|---------|------------------------|
| `create_model()` | Create empty model from architecture config | ✓ Yes |
| `cache_model()` | Save model architecture config (not weights) | ✓ Yes |

### Quantization Pipeline

The `quantize_model()` method [hqq/models/base.py:266-401]() orchestrates the complete quantization process:

```mermaid
flowchart TB
    START["quantize_model() called"]
    
    CHECK{"Already<br/>quantized?"}
    CHECK -->|Yes| SKIP["Print warning and return"]
    CHECK -->|No| SETUP["setup_model()<br/>Set linear_tags, autoname"]
    
    SETUP --> CONFIG["Process quant_config<br/>Map tags to params"]
    
    CONFIG --> DEVICE_MAP["Build device_map<br/>Single GPU / Multi-GPU / Dict"]
    
    DEVICE_MAP --> NODES["Get all model nodes<br/>get_all_children_from_model()"]
    
    NODES --> BLOCKS["Extract block structure<br/>model.layers[i]"]
    
    BLOCKS --> MAP["Map nodes to devices"]
    
    MAP --> DEFINE_PATCH["Define patching functions:<br/>_patch_linear()<br/>_patch_other()"]
    
    DEFINE_PATCH --> PATCH["BasePatch.patch_model()"]
    
    PATCH --> MULTI_GPU{"Multi-GPU?"}
    
    MULTI_GPU -->|Yes| HOOKS["Insert device hooks<br/>forward_device_hooked()"]
    MULTI_GPU -->|No| MARK
    
    HOOKS --> MARK["Set model.hqq_quantized=True"]
    
    MARK --> END["Return quantized model"]
    
    style SETUP fill:#f9f9f9
    style PATCH fill:#f0f0f0
```

**Key Features**

1. **Per-Layer Configuration**: Supports different quantization configs per linear tag
2. **Multi-GPU Support**: Automatically distributes model across devices with device hooks
3. **Device Mapping**: Three modes - single device string, device list, or explicit dict
4. **Selective Quantization**: Layers can be skipped by setting config to `None`

Sources: [hqq/models/base.py:266-401]()

### Multi-GPU Device Management

For multi-GPU setups, `quantize_model()` inserts device hooks [hqq/models/base.py:377-394]() that automatically move tensors to the correct device during forward passes.

**Device Hook Mechanism**

```mermaid
graph TB
    subgraph "Original Forward"
        ORIG_FWD["module.forward(*args, **kwargs)"]
    end
    
    subgraph "Modified Forward"
        HOOK["forward_device_hooked()"]
        MOVE_ARGS["Move args to module.device"]
        MOVE_KWARGS["Move kwargs to module.device"]
        CALL_ORIG["Call module.forward_orig()"]
    end
    
    subgraph "Setup Process"
        SAVE["Save original forward:<br/>module.forward_orig = module.forward"]
        REPLACE["Replace forward:<br/>module.forward = partial(forward_device_hooked, module)"]
        ASSIGN["Assign device:<br/>module.device = device_map[name]"]
    end
    
    SAVE --> ASSIGN
    ASSIGN --> REPLACE
    
    REPLACE --> HOOK
    HOOK --> MOVE_ARGS
    MOVE_ARGS --> MOVE_KWARGS
    MOVE_KWARGS --> CALL_ORIG
    
    style HOOK fill:#f0f0f0
```

The `forward_device_hooked()` function [hqq/models/base.py:89-106]() wraps the original forward method and ensures all inputs are on the correct device before calling the original implementation.

Sources: [hqq/models/base.py:89-106](), [hqq/models/base.py:377-394]()

---

## Serialization System

HQQ provides a flexible serialization system that supports multiple formats and loading strategies. The system is built around three core operations: serialization, saving, and loading.

### Serialization Methods

**Weight Serialization Flow**

```mermaid
flowchart TB
    MODEL["Quantized Model"]
    
    SERIALIZE["serialize_weights()<br/>Iterate named_modules()"]
    
    FILTER{"Is module<br/>ignorable?"}
    FILTER -->|Yes| SKIP["Skip module"]
    FILTER -->|No| STATE["module.state_dict()"]
    
    STATE --> ENCODE["Set encoded_state_dict=False"]
    ENCODE --> DICT["Add to weights dict:<br/>weights[name] = state_dict"]
    
    MODEL --> SERIALIZE
    SERIALIZE --> FILTER
    
    DICT --> SAVE_PT["Option 1: save_quantized()<br/>torch.save() → qmodel.pt"]
    DICT --> SAVE_ST["Option 2: save_to_safetensors()<br/>save_file() → *.safetensors"]
    
    style SERIALIZE fill:#f9f9f9
```

**Save Methods Comparison**

| Method | Format | Features | Use Case |
|--------|--------|----------|----------|
| `save_quantized()` | PyTorch `.pt` | Single file, simple | Local development, small models |
| `save_to_safetensors()` | Safetensors | Multi-file chunking, index.json | HuggingFace Hub, large models |

The `serialize_weights()` method [hqq/models/base.py:404-422]() iterates through all named modules, extracts their state dictionaries, and builds a nested dictionary structure. It sets `encoded_state_dict=False` on each module to disable special encoding for safetensors compatibility.

Sources: [hqq/models/base.py:404-435](), [hqq/models/base.py:545-648]()

### Safetensors Format

The `save_to_safetensors()` method [hqq/models/base.py:545-648]() implements HuggingFace-compatible safetensors format with intelligent chunking for large models.

**Chunking Strategy**

```mermaid
graph TB
    COUNT["Count model layers<br/>num_hidden_layers or count manually"]
    
    CALC["Calculate chunks<br/>num_chunks = layers / num_blocks_per_file"]
    
    SINGLE{"num_chunks ≤ 1?"}
    SINGLE -->|Yes| ONE["Save single file:<br/>model.safetensors"]
    SINGLE -->|No| MULTI["Save multiple files:<br/>model-00001-of-N.safetensors"]
    
    MULTI --> ASSIGN["Assign keys to files<br/>by layer number"]
    
    ASSIGN --> INDEX["Generate index.json:<br/>weight_map + metadata"]
    
    COUNT --> CALC
    CALC --> SINGLE
    
    style COUNT fill:#f9f9f9
```

**Index Structure**

The generated `model.safetensors.index.json` contains:
```python
{
    "weight_map": {
        "model.layers.0.self_attn.q_proj.W_q": "model-00001-of-00005.safetensors",
        "model.layers.0.self_attn.q_proj.meta": "model-00001-of-00005.safetensors",
        # ... more mappings
    },
    "metadata": {
        "total_size": 8589934592  # Total bytes
    }
}
```

Sources: [hqq/models/base.py:545-648]()

---

## Loading System

The `from_quantized()` method [hqq/models/base.py:463-543]() implements a sophisticated loading system that supports both local directories and HuggingFace Hub downloads.

### Loading Flow

```mermaid
flowchart TB
    INPUT["save_dir_or_hub path"]
    
    SNAPSHOT["try_snapshot_download()<br/>Local or HF Hub"]
    
    EXISTS{"Local path<br/>exists?"}
    EXISTS -->|Yes| VALIDATE_LOCAL["Verify config and weights"]
    EXISTS -->|No| DOWNLOAD["snapshot_download()<br/>from HuggingFace Hub"]
    
    DOWNLOAD --> VALIDATE_HUB["Verify config and weights"]
    
    VALIDATE_LOCAL --> CREATE["create_model()<br/>Empty model from config"]
    VALIDATE_HUB --> CREATE
    
    CREATE --> SETUP["setup_model()<br/>Name modules, set linear_tags"]
    
    SETUP --> LOAD_WEIGHTS["load_weights()<br/>torch.load(qmodel.pt)"]
    
    LOAD_WEIGHTS --> PATCH["patch_model() with _load_module<br/>Manually load state_dict per module"]
    
    PATCH --> POST["post_module_load()<br/>Load non-module weights"]
    
    POST --> ADAPTER{"adapter param<br/>provided?"}
    
    ADAPTER -->|Yes| LOAD_LORA["PeftUtils.load_lora_weights()"]
    ADAPTER -->|No| MARK["Set model.hqq_quantized=True"]
    
    LOAD_LORA --> MARK
    MARK --> RETURN["Return model"]
    
    style SNAPSHOT fill:#f9f9f9
    style PATCH fill:#f0f0f0
```

### Manual State Dict Loading

The loading system uses a custom patching approach rather than PyTorch's `load_state_dict()` because it needs to handle models initialized with `init_empty_weights()`.

**_load_module Function**

```mermaid
graph TB
    MODULE["Module to load"]
    
    CHECK{"Is module<br/>in weights?"}
    CHECK -->|No| MOVE["Move to device/dtype<br/>Return unchanged"]
    CHECK -->|Yes| STATE["Get state_dict from weights"]
    
    STATE --> HQQ{"Has 'W_q'<br/>key?"}
    
    HQQ -->|Yes| CREATE_HQQ["Create new HQQLinear<br/>HQQLinear(None, None, ...)"]
    HQQ -->|No| CREATE_PARAM["Create nn.Parameters<br/>for each key"]
    
    CREATE_HQQ --> LOAD_HQQ["module.load_state_dict()"]
    CREATE_PARAM --> SET_PARAM["setattr(module, key, param)"]
    
    LOAD_HQQ --> RETURN["Return loaded module"]
    SET_PARAM --> RETURN
    MOVE --> RETURN
    
    MODULE --> CHECK
    
    style CREATE_HQQ fill:#f0f0f0
```

The `_load_module` function [hqq/models/base.py:493-520]() handles two cases:
1. **HQQLinear modules**: Creates a new `HQQLinear` instance and loads its state
2. **Other modules**: Manually creates `nn.Parameter` objects for each weight

Sources: [hqq/models/base.py:463-543]()

---

## Backend Integration Points

HQQ maintains lists of recognized quantized layer types to enable proper handling during patching and serialization.

### Layer Type Registry

**Global Layer Lists**

```mermaid
graph TB
    subgraph "Core Layer Types"
        NN_LINEAR["nn.Linear<br/>Standard PyTorch layer"]
        HQQLinear["HQQLinear<br/>Base quantized layer"]
    end
    
    subgraph "LoRA Extensions"
        LORA_CLASSES["_HQQ_LORA_CLASSES<br/>HQQLinearLoRA variants"]
    end
    
    subgraph "Backend Implementations"
        TORCHAO["HQQLinearTorchWeightOnlynt4"]
        BITBLAS["HQQLinearBitBlas"]
        MARLIN["MarlinLinear"]
        BACKEND_LIST["_HQQ_BACKEND_CLASSES"]
    end
    
    subgraph "Combined Registry"
        QUANT_LAYERS["_QUANT_LAYERS<br/>All quantizable layer types"]
    end
    
    NN_LINEAR --> QUANT_LAYERS
    HQQLinear --> QUANT_LAYERS
    LORA_CLASSES --> QUANT_LAYERS
    
    TORCHAO --> BACKEND_LIST
    BITBLAS --> BACKEND_LIST
    MARLIN --> BACKEND_LIST
    
    BACKEND_LIST --> QUANT_LAYERS
    
    style QUANT_LAYERS fill:#f0f0f0
```

**Layer Type Lists**

The module defines several lists at [hqq/models/base.py:19-43]():

| List | Purpose | Contents |
|------|---------|----------|
| `_HQQ_BACKEND_CLASSES` | Backend-specific layer implementations | `HQQLinearTorchWeightOnlynt4`, `HQQLinearBitBlas`, `MarlinLinear` |
| `_HQQ_LORA_CLASSES` | LoRA-enhanced quantized layers | Imported from `hqq.core.peft` |
| `_QUANT_LAYERS` | All quantizable layer types | Union of above + `nn.Linear` + `HQQLinear` |
| `_IGNORE_LINEAR` | Layers to skip during quantization | `["lm_head"]` by default |

These lists are used by patching functions to identify which layers should be quantized and how to handle different layer types during serialization.

Sources: [hqq/models/base.py:19-43]()

---

## Utility Functions

Several utility functions support the core patching and quantization operations:

### Module Navigation

| Function | Location | Purpose |
|----------|----------|---------|
| `find_parent()` | [hqq/models/base.py:47-52]() | Locate parent module of a named child |
| `is_leaf_module()` | [hqq/models/base.py:56-57]() | Check if module has no submodules |
| `get_all_children_from_model()` | [hqq/models/base.py:72-77]() | Extract all leaf module names |

### Module Inspection

**Module Traversal Pattern**

```mermaid
graph LR
    MODEL["model.named_modules()"]
    
    FILTER["Filter by criteria"]
    
    LEAF{"is_leaf_module?"}
    QUANT{"type in _QUANT_LAYERS?"}
    IGNORE{"name in ignore_tags?"}
    
    COLLECT["Collect matching modules"]
    
    MODEL --> FILTER
    FILTER --> LEAF
    FILTER --> QUANT
    FILTER --> IGNORE
    
    LEAF -->|Yes| COLLECT
    QUANT -->|Yes| COLLECT
    IGNORE -->|No| COLLECT
```

These functions enable the patching system to navigate complex model hierarchies and identify layers for replacement or configuration.

Sources: [hqq/models/base.py:47-77]()

---

## Extension Guidelines

### Adding New Framework Support

To integrate HQQ with a new ML framework:

1. **Create Engine Wrapper**: Subclass `HQQWrapper` and implement `_get_arch_key_from_save_dir()`
2. **Create Model Classes**: For each architecture, subclass `BaseHQQModel` and implement:
   - `create_model()` - Load empty model from config
   - `cache_model()` - Save model architecture config
3. **Define Linear Tags**: Override `BasePatch.get_linear_tags()` if architecture uses custom layer names
4. **Register Architectures**: Populate `_HQQ_REGISTRY` with architecture to class mappings
5. **Handle Patching**: Override `BasePatch.patch_model()` if custom layer replacement logic is needed

**Example Structure**

```python
# my_framework_integration.py
from hqq.engine.base import HQQWrapper
from hqq.models.base import BaseHQQModel, BasePatch

class MyFrameworkHQQ(BaseHQQModel, BasePatch):
    @classmethod
    def create_model(cls, save_dir, kwargs):
        # Load architecture from save_dir/config.json
        # Return empty model
        pass
    
    @classmethod
    def cache_model(cls, model, save_dir):
        # Save config.json without weights
        pass
    
    @classmethod
    def get_linear_tags(cls):
        # Return list of quantizable layer types
        return ["attention.qkv", "ffn.up", "ffn.down"]

class MyFrameworkWrapper(HQQWrapper):
    _HQQ_REGISTRY = {
        "my_arch_v1": MyFrameworkHQQ,
        "my_arch_v2": MyFrameworkHQQ,
    }
    
    @classmethod
    def _get_arch_key_from_save_dir(cls, save_dir):
        # Parse config to extract architecture identifier
        config = json.load(open(f"{save_dir}/config.json"))
        return config["architecture"]
```

### Adding New Backends

To add a custom quantization backend (see [9.3](#9.3) for full details):

1. **Implement Backend Layer**: Create a layer class that inherits from or mimics `HQQLinear` interface
2. **Register Layer Type**: Add to `_HQQ_BACKEND_CLASSES` in [hqq/models/base.py:24-38]()
3. **Implement Patching Function**: Create a function in `prepare_for_inference` or similar that converts `HQQLinear` to your backend
4. **Define Constraints**: Document bit-width, axis, group_size, and dtype requirements

Sources: [hqq/models/base.py:1-648](), [hqq/engine/base.py:1-102]()

---

## Advanced Considerations

### State Management

The quantization system tracks model state through several attributes:

| Attribute | Purpose | Set By |
|-----------|---------|--------|
| `model.hqq_quantized` | Whether model has been quantized | `quantize_model()`, `from_quantized()` |
| `model.base_class` | Reference to `BaseHQQModel` subclass | `quantize_model()`, `from_quantized()` |
| `model.linear_tags` | List of quantizable layer types | `set_auto_linear_tags()` |
| `model.save_dir` | Path where model was loaded from | `from_quantized()` |
| `module.name` | Fully-qualified module name | `autoname_modules()` |
| `module.device` | Target device for multi-GPU | `quantize_model()` |

These attributes enable the system to make decisions about whether a model can be quantized, saved, or needs special handling.

### Memory Management

The patching system includes cleanup operations to free memory during layer replacement:

```python
# From hqq/core/utils.py
def cleanup():
    torch.cuda.empty_cache()
    gc.collect()
```

This is called after major patching operations at [hqq/models/base.py:132](), [hqq/models/base.py:161](), and [hqq/models/base.py:221]() to ensure intermediate tensors are released.

### Error Handling

The engine system uses assertions for validation:

- `_check_arch_support()` - Ensures architecture is registered
- `_check_if_already_quantized()` - Prevents double quantization
- `_check_if_not_quantized()` - Validates model state before operations requiring quantization

These checks prevent common usage errors and provide clear error messages.

Sources: [hqq/models/base.py:1-648](), [hqq/engine/base.py:1-102]()

---

