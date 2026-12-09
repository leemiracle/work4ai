<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 5 Model Management · fetched 2026-11-28 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/models/base.py](hqq/models/base.py)

</details>



## Purpose and Scope

This page documents the model management layer in HQQ, which orchestrates the complete lifecycle of quantized models: quantization, serialization, device placement, and multi-GPU distribution. The primary components are `BaseHQQModel` (handles model operations) and `BasePatch` (handles layer replacement).

For backend-specific optimizations after quantization, see [Backend Selection with prepare_for_inference](#6.1). For details on the core quantization algorithms, see [Core Quantization System](#3). For framework-specific loading (HuggingFace, vLLM, Timm), see [Framework Integration](#4).

---

## Model Lifecycle Overview

```mermaid
stateDiagram-v2
    [*] --> UnquantizedModel: "Load from HF/disk"
    
    UnquantizedModel --> ModelSetup: "setup_model()"
    note right of ModelSetup
        autoname_modules()
        set_auto_linear_tags()
    end note
    
    ModelSetup --> Quantization: "quantize_model()"
    note right of Quantization
        Iterate through linear layers
        Replace nn.Linear with HQQLinear
        Apply device mapping
    end note
    
    Quantization --> QuantizedModel: "model.hqq_quantized = True"
    
    QuantizedModel --> Serialization: "save_quantized()"
    note right of Serialization
        serialize_weights()
        cache_model()
        save_weights()
    end note
    
    Serialization --> Disk: "qmodel.pt + config.json"
    
    Disk --> Loading: "from_quantized()"
    note left of Loading
        create_model()
        load_weights()
        patch_model()
    end note
    
    Loading --> QuantizedModel
    
    QuantizedModel --> SafeTensors: "save_to_safetensors()"
    SafeTensors --> HFFormat: "model.safetensors"
    
    QuantizedModel --> BackendOpt: "prepare_for_inference()"
    BackendOpt --> OptimizedModel: "Ready for inference"
    
    OptimizedModel --> [*]
```

**Sources:** [hqq/models/base.py:224-543]()

---

## Core Components

### BaseHQQModel Class

`BaseHQQModel` is the abstract base class that defines the model management interface. Concrete implementations (e.g., `AutoHQQHFModel` for HuggingFace models) must override the abstract methods.

```mermaid
classDiagram
    class BaseHQQModel {
        <<abstract>>
        +create_model(save_dir, kwargs)* 
        +cache_model(model, save_dir)*
        +quantize_model(model, quant_config, compute_dtype, device)
        +save_quantized(model, save_dir, verbose)
        +from_quantized(save_dir_or_hub, compute_dtype, device, cache_dir, adapter)
        +save_to_safetensors(model, save_dir, num_blocks_per_file, verbose)
        +serialize_weights(model, verbose)
        +load_weights(save_dir, map_location)
        +save_weights(weights, save_dir)
        +setup_model(model)
        +try_snapshot_download(save_dir_or_hub, cache_dir)
        +post_module_load(model, weights)
        +get_config_file(save_dir)
        +get_weight_file(save_dir)
    }
    
    class BasePatch {
        +patch_model(model, patch_nonlinear_fct, patch_linear_fct, patch_params, verbose)
        +patch_linearlayers(model, patch_fct, patch_params, verbose)
        +patch_nonlinearlayers(model, patch_fct, verbose)
        +set_auto_linear_tags(model, ignore)
        +get_linear_tags()
        +get_ignore_layers(model)
        +autoname_modules(model)
        +freeze_model(model)
    }
    
    class AutoHQQHFModel {
        "HuggingFace implementation"
        +create_model(save_dir, kwargs)
        +cache_model(model, save_dir)
    }
    
    BaseHQQModel --|> BasePatch : "inherits"
    AutoHQQHFModel --|> BaseHQQModel : "implements"
```

| Method | Purpose | Abstract |
|--------|---------|----------|
| `create_model` | Create empty model from architecture config | Yes |
| `cache_model` | Save model architecture (without weights) | Yes |
| `quantize_model` | Replace nn.Linear with HQQLinear | No |
| `save_quantized` | Serialize quantized model to disk | No |
| `from_quantized` | Load quantized model from disk/hub | No |
| `save_to_safetensors` | Export to HuggingFace-compatible format | No |
| `setup_model` | Initialize model tags and naming | No |

**Sources:** [hqq/models/base.py:224-238](), [hqq/models/base.py:260-264]()

### BasePatch Class

`BasePatch` provides the layer replacement mechanism. It iterates through the model and applies patching functions to replace layers.

```mermaid
graph TB
    subgraph "BasePatch.patch_model()"
        START["model.eval()<br/>freeze_model(model)"]
        AUTO["autoname_modules(model)"]
        NONLIN["patch_nonlinearlayers()<br/>Iterate non-linear layers"]
        LIN["patch_linearlayers()<br/>Iterate linear layers"]
        CLEAN["cleanup()"]
        
        START --> AUTO
        AUTO --> NONLIN
        NONLIN --> LIN
        LIN --> CLEAN
    end
    
    subgraph "patch_linearlayers() Details"
        IGNORE["get_ignore_layers(model)"]
        MAP["Build tmp_mapping<br/>{name: module}"]
        ITER["for name in tmp_mapping:"]
        TAG["linear_tag = name_to_linear_tag(name)"]
        PARAM["Get patch_param for tag"]
        PATCH["new_module = patch_fct(module, param)"]
        REPLACE["setattr(parent, child_name, new_module)"]
        
        IGNORE --> MAP
        MAP --> ITER
        ITER --> TAG
        TAG --> PARAM
        PARAM --> PATCH
        PATCH --> REPLACE
    end
    
    LIN -.-> IGNORE
```

**Sources:** [hqq/models/base.py:110-222]()

### Layer Identification System

HQQ uses "linear tags" to identify and group layers for quantization configuration. The tag extraction process strips away model structure prefixes.

```mermaid
graph LR
    FULL["Full Layer Name:<br/>model.layers.31.self_attn.k_proj"]
    STRIP["name_to_linear_tag()"]
    TAG["Linear Tag:<br/>self_attn.k_proj"]
    
    FULL --> STRIP
    STRIP --> TAG
    
    subgraph "Tag Extraction Logic"
        SPLIT["Split by '.'"]
        FILTER["Filter out:<br/>- 'model'<br/>- 'layers'<br/>- numeric strings"]
        JOIN["Join remaining parts"]
        
        SPLIT --> FILTER
        FILTER --> JOIN
    end
    
    STRIP -.-> SPLIT
```

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `name_to_linear_tag` | Extract linear tag from full module name | [hqq/models/base.py:61-68]() |
| `get_linear_tags_from_model` | Find all unique linear tags in model | [hqq/models/base.py:81-86]() |
| `get_all_children_from_model` | Get all leaf module names | [hqq/models/base.py:72-77]() |
| `find_parent` | Find parent module for a given name | [hqq/models/base.py:47-52]() |
| `is_leaf_module` | Check if module has no children | [hqq/models/base.py:56-57]() |

**Sources:** [hqq/models/base.py:46-86]()

---

## Quantization Process

### The quantize_model Pipeline

The `quantize_model` method orchestrates the complete quantization process with multi-GPU support.

```mermaid
flowchart TB
    INPUT["quantize_model(model, quant_config, compute_dtype, device)"]
    
    CHECK{"model.hqq_quantized?"}
    SKIP["Print warning<br/>return"]
    
    SETUP["setup_model(model)<br/>- autoname_modules()<br/>- set_auto_linear_tags()"]
    
    CONFIG{"quant_config<br/>structure?"}
    
    PERLAYER["Per-layer config:<br/>patch_params = quant_config<br/>+ fill missing tags with None"]
    UNIFORM["Uniform config:<br/>patch_params = {tag: quant_config}"]
    
    NODES["Get all_nodes from model"]
    BLOCKS["Extract block names<br/>model.layers.0, model.layers.1, ..."]
    
    DEVICE{"device type?"}
    
    STR["Single device string<br/>device_map = {node: device}"]
    LIST["List of devices<br/>Distribute blocks across devices"]
    DICT["Dict of {block: device}<br/>device_map = device"]
    
    NODEMAP["Map each node to block's device<br/>device_map[node] = device_map[node_to_block[node]]"]
    
    PATCH["patch_model(model, _patch_other, _patch_linear, patch_params)"]
    
    MULTI{"num_devices > 1?"}
    
    HOOKS["Insert device hooks:<br/>- Input node forward hook<br/>- Block forward hooks"]
    
    FLAG["model.hqq_quantized = True<br/>model.base_class = cls"]
    
    INPUT --> CHECK
    CHECK -->|True| SKIP
    CHECK -->|False| SETUP
    SETUP --> CONFIG
    CONFIG -->|Has linear tags| PERLAYER
    CONFIG -->|Dict without tags| UNIFORM
    PERLAYER --> NODES
    UNIFORM --> NODES
    NODES --> BLOCKS
    BLOCKS --> DEVICE
    DEVICE -->|str| STR
    DEVICE -->|list| LIST
    DEVICE -->|dict| DICT
    STR --> NODEMAP
    LIST --> NODEMAP
    DICT --> NODEMAP
    NODEMAP --> PATCH
    PATCH --> MULTI
    MULTI -->|Yes| HOOKS
    MULTI -->|No| FLAG
    HOOKS --> FLAG
```

**Sources:** [hqq/models/base.py:266-401]()

### Linear Layer Replacement

During quantization, `nn.Linear` layers are replaced with `HQQLinear` layers. The replacement function (`_patch_linear`) is defined inline within `quantize_model`.

```mermaid
sequenceDiagram
    participant PM as "patch_model"
    participant PL as "_patch_linear"
    participant Linear as "nn.Linear"
    participant HQQ as "HQQLinear"
    
    PM->>PM: Iterate linear layers
    PM->>PL: _patch_linear(linear_layer, quant_config)
    
    alt Already HQQLinear
        PL->>PM: Return unchanged layer
    else quant_config is None
        PL->>Linear: linear_layer.to(device, dtype)
        Linear->>PL: Unquantized layer on device
        PL->>PM: Return unquantized layer
    else Normal quantization
        PL->>HQQ: HQQLinear(linear_layer, quant_config, compute_dtype, device)
        Note over HQQ: Quantize weights<br/>Store W_q, scale, zero
        HQQ->>PL: Quantized layer
        PL->>PM: Return quantized layer
    end
    
    PM->>PM: setattr(parent, child_name, new_module)
```

**Key Code Structure:**

```python
# Defined in quantize_model at line 350-367
def _patch_linear(linear_layer, quant_config):
    if type(linear_layer) is HQQLinear:
        return linear_layer
    
    current_device = device_map[linear_layer.name]
    
    if quant_config is not None:
        out_module = HQQLinear(
            linear_layer,
            quant_config,
            compute_dtype=compute_dtype,
            device=current_device,
        )
    else:
        out_module = linear_layer.to(device=current_device, dtype=compute_dtype)
    
    out_module.device = current_device
    return out_module
```

**Sources:** [hqq/models/base.py:350-367]()

---

## Device Management

### Single Device vs Multi-Device

HQQ supports three device specification modes: single device string, list of devices, or explicit device mapping dictionary.

```mermaid
graph TB
    DEV_INPUT["device parameter"]
    
    subgraph "Device Type Processing"
        STR["type: str<br/>Example: 'cuda'"]
        LIST["type: list<br/>Example: ['cuda:0', 'cuda:1']"]
        DICT["type: dict<br/>Example: {'model.layers.0': 'cuda:0'}"]
    end
    
    subgraph "Device Map Construction"
        SINGLE["Single device map:<br/>device_map = {node: device}"]
        MULTI["Multi-device map:<br/>Distribute blocks evenly"]
        EXPLICIT["Use provided mapping"]
    end
    
    subgraph "Block Distribution Strategy (list mode)"
        BLOCKS["all_blocks = ['model.layers.0', ..., 'model.layers.N']"]
        STEP["step = len(blocks) // num_devices"]
        ASSIGN["for i in range(0, len(blocks), step):<br/>    blocks[i:i+step] -> device[k]"]
        FIRST["First device gets embedding layers"]
        LAST["Last device gets output layers"]
    end
    
    DEV_INPUT --> STR
    DEV_INPUT --> LIST
    DEV_INPUT --> DICT
    
    STR --> SINGLE
    LIST --> MULTI
    DICT --> EXPLICIT
    
    MULTI --> BLOCKS
    BLOCKS --> FIRST
    FIRST --> STEP
    STEP --> ASSIGN
    ASSIGN --> LAST
```

**Device Mapping Logic:**

| Input Type | Example | Behavior |
|------------|---------|----------|
| `str` | `"cuda"` | All nodes on single device |
| `list` | `["cuda:0", "cuda:1"]` | Distribute blocks evenly across devices |
| `dict` | `{"model.layers.0": "cuda:0", ...}` | Use explicit mapping |

**Sources:** [hqq/models/base.py:307-347]()

### Multi-GPU Device Hooks

When `num_devices > 1`, HQQ inserts forward hooks to automatically move tensors to the correct device during the forward pass.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Hook as "forward_device_hooked"
    participant Layer as "Layer/Block"
    participant Device as "Target Device"
    
    User->>Hook: forward(*args, **kwargs)
    Note over Hook: Check each arg/kwarg
    
    loop For each tensor arg
        Hook->>Hook: if isinstance(arg, torch.Tensor)
        Hook->>Device: arg.to(self.device)
        Device->>Hook: Moved tensor
    end
    
    loop For each tensor kwarg
        Hook->>Hook: if isinstance(kwarg[i], torch.Tensor)
        Hook->>Device: kwarg[i].to(self.device)
        Device->>Hook: Moved tensor
    end
    
    Hook->>Layer: self.forward_orig(*args, **kwargs)
    Layer->>Hook: Output tensor
    Hook->>User: Return output
```

**Hook Installation Process:**

1. **Input Node Hook** - Ensures first layer receives data on correct device [hqq/models/base.py:380-386]()
2. **Block Hooks** - Each transformer block automatically moves inputs to its assigned device [hqq/models/base.py:389-394]()

The hook function `forward_device_hooked` is defined at [hqq/models/base.py:89-106]().

**Sources:** [hqq/models/base.py:376-394](), [hqq/models/base.py:89-106]()

---

## Serialization and Deserialization

### Saving Quantized Models

HQQ provides two main serialization formats: HQQ native format and SafeTensors format.

```mermaid
graph TB
    MODEL["Quantized Model"]
    
    subgraph "save_quantized() - Native Format"
        CACHE["cache_model(model, save_dir)<br/>Save architecture config"]
        SERIAL["serialize_weights(model)<br/>Extract state dicts"]
        SAVE["save_weights(weights, save_dir)<br/>torch.save to qmodel.pt"]
    end
    
    subgraph "save_to_safetensors() - HF Compatible"
        CONFIG["config.to_json_file()<br/>Save config.json"]
        STATE["model.state_dict()<br/>Get all tensors"]
        CHUNK{"Chunking needed?"}
        SINGLE["Save to model.safetensors"]
        MULTI["Split into multiple files:<br/>model-00001-of-N.safetensors"]
        INDEX["Create index.json<br/>weight_map + metadata"]
    end
    
    MODEL --> CACHE
    MODEL --> CONFIG
    
    CACHE --> SERIAL
    SERIAL --> SAVE
    
    CONFIG --> STATE
    STATE --> CHUNK
    CHUNK -->|num_chunks <= 1| SINGLE
    CHUNK -->|num_chunks > 1| MULTI
    MULTI --> INDEX
```

**File Outputs:**

| Format | Files Created | Usage |
|--------|---------------|-------|
| Native HQQ | `config.json` + `qmodel.pt` | Load with `from_quantized()` |
| SafeTensors | `config.json` + `model.safetensors` | Load with HF `from_pretrained()` or vLLM |
| SafeTensors (chunked) | `config.json` + `model-XXXXX-of-N.safetensors` + `model.safetensors.index.json` | Load large models |

**Sources:** [hqq/models/base.py:424-434](), [hqq/models/base.py:545-647]()

### Weight Serialization Details

The `serialize_weights` method iterates through all modules and extracts their `state_dict`.

```mermaid
flowchart LR
    START["serialize_weights(model)"]
    WEIGHTS["weights = {}"]
    IGNORE["ignore_keys = get_ignore_layers(model)"]
    
    ITER["for name, module in model.named_modules():"]
    CHECK{"name in ignore_keys?"}
    SKIP["Skip"]
    
    FLAG["module.encoded_state_dict = False"]
    EXTRACT["state_dict = module.state_dict()"]
    
    EMPTY{"len(state_dict) > 0?"}
    ADD["weights[name] = dict(state_dict)"]
    
    RETURN["return weights"]
    
    START --> WEIGHTS
    WEIGHTS --> IGNORE
    IGNORE --> ITER
    ITER --> CHECK
    CHECK -->|Yes| SKIP
    CHECK -->|No| FLAG
    FLAG --> EXTRACT
    EXTRACT --> EMPTY
    EMPTY -->|Yes| ADD
    EMPTY -->|No| ITER
    ADD --> ITER
    ITER --> RETURN
```

**Important Note:** The flag `module.encoded_state_dict = False` at [hqq/models/base.py:413]() disables SafeTensors-specific encoding, which is necessary for HQQ's custom weight format.

**Sources:** [hqq/models/base.py:404-422]()

### Loading Quantized Models

The `from_quantized` method loads a saved quantized model from disk or HuggingFace Hub.

```mermaid
flowchart TB
    INPUT["from_quantized(save_dir_or_hub, compute_dtype, device, cache_dir, adapter)"]
    
    DOWNLOAD["try_snapshot_download()<br/>Download from hub if needed"]
    
    CREATE["create_model(save_dir, kwargs)<br/>Empty model from config"]
    
    SETUP["setup_model(model)<br/>Name layers and set tags"]
    
    LOAD["load_weights(save_dir, device)<br/>torch.load qmodel.pt"]
    
    PATCH["patch_model(model, _load_module, _load_module, ...)"]
    
    subgraph "_load_module logic"
        MOD_CHECK{"module.name in weights?"}
        MOD_EMPTY["Return empty module"]
        
        STATE["state_dict = weights[module.name]"]
        
        HQQ_CHECK{"'W_q' in state_dict?"}
        HQQ_CREATE["Create HQQLinear<br/>load_state_dict(state_dict)"]
        OTHER["Load parameters manually<br/>setattr(module, key, param)"]
    end
    
    POST["post_module_load(model, weights)<br/>Load non-module weights"]
    
    FLAG["model.hqq_quantized = True<br/>model.base_class = cls"]
    
    ADAPTER{"adapter != None?"}
    LORA["PeftUtils.load_lora_weights()<br/>PeftUtils.cast_lora_weights()"]
    
    RETURN["return model"]
    
    INPUT --> DOWNLOAD
    DOWNLOAD --> CREATE
    CREATE --> SETUP
    SETUP --> LOAD
    LOAD --> PATCH
    
    PATCH --> MOD_CHECK
    MOD_CHECK -->|No| MOD_EMPTY
    MOD_CHECK -->|Yes| STATE
    STATE --> HQQ_CHECK
    HQQ_CHECK -->|Yes| HQQ_CREATE
    HQQ_CHECK -->|No| OTHER
    
    HQQ_CREATE --> POST
    OTHER --> POST
    MOD_EMPTY --> POST
    
    POST --> FLAG
    FLAG --> ADAPTER
    ADAPTER -->|Yes| LORA
    ADAPTER -->|No| RETURN
    LORA --> RETURN
```

**Key Features:**

- **Hub Integration**: Automatically downloads from HuggingFace Hub if not found locally [hqq/models/base.py:436-455]()
- **Manual Weight Loading**: Bypasses `load_state_dict()` to work with `init_empty_weights()` [hqq/models/base.py:493-520]()
- **Adapter Support**: Optionally load LoRA weights after base model [hqq/models/base.py:536-541]()

**Sources:** [hqq/models/base.py:463-543]()

---

## SafeTensors Export Strategy

For compatibility with HuggingFace transformers and vLLM, HQQ can export models in SafeTensors format with intelligent chunking.

```mermaid
graph TB
    MODEL["model.state_dict()"]
    
    CALC["Calculate num_layers<br/>from config or by counting"]
    
    CHUNKS["num_chunks = num_layers / num_blocks_per_file"]
    
    SINGLE{"num_chunks <= 1?"}
    
    ONESAVE["save_file(tensors, 'model.safetensors')"]
    
    subgraph "Multi-File Strategy"
        FILES["Generate file list:<br/>model-00001-of-N.safetensors"]
        STEP["chunk_step = num_layers / num_chunks"]
        
        LOOP["for chunk_id in 1..num_chunks:"]
        
        LAST{"chunk_id == num_chunks?"}
        REMAINING["Save all remaining keys"]
        TAGS["Create layer tags:<br/>layers.X. for chunk range"]
        FILTER["Filter tensors by tags"]
        
        SAVECHUNK["save_file(chunk, filename)"]
        BUILDIDX["Build index:<br/>{key: filename}"]
    end
    
    WRITEIDX["Write model.safetensors.index.json"]
    
    MODEL --> CALC
    CALC --> CHUNKS
    CHUNKS --> SINGLE
    SINGLE -->|Yes| ONESAVE
    SINGLE -->|No| FILES
    
    FILES --> STEP
    STEP --> LOOP
    LOOP --> LAST
    LAST -->|Yes| REMAINING
    LAST -->|No| TAGS
    TAGS --> FILTER
    FILTER --> SAVECHUNK
    REMAINING --> SAVECHUNK
    SAVECHUNK --> BUILDIDX
    BUILDIDX --> LOOP
    LOOP --> WRITEIDX
```

**Chunking Strategy:**

1. **Single File**: If model has few layers (`num_chunks <= 1`), save all tensors to `model.safetensors` [hqq/models/base.py:592-594]()
2. **Multi-File**: Split layers across files based on `num_blocks_per_file` parameter [hqq/models/base.py:608-641]()
3. **Index File**: Create `model.safetensors.index.json` with weight-to-file mapping [hqq/models/base.py:645-647]()

The chunking uses layer-based tags (`layers.0.`, `layers.1.`, etc.) to group related tensors together [hqq/models/base.py:623-626]().

**Sources:** [hqq/models/base.py:545-647]()

---

## Configuration Management

### Model Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant QM as "quantize_model"
    participant Model
    participant Tags as "linear_tags"
    
    User->>QM: Pass quant_config dict
    
    QM->>Model: setup_model(model)
    Model->>Tags: set_auto_linear_tags(model)
    Tags->>Model: model.linear_tags = [...]
    
    alt Per-Layer Config
        Note over QM: Config keys match linear_tags
        QM->>QM: patch_params = {key: None} + quant_config
        Note over QM: Missing layers set to None (skip)
    else Uniform Config
        Note over QM: Config is dict without linear tags
        QM->>QM: patch_params = {tag: quant_config for tag in linear_tags}
        Note over QM: All layers use same config
    end
    
    QM->>Model: patch_linearlayers(model, _patch_linear, patch_params)
    
    loop For each linear layer
        Model->>Model: linear_tag = name_to_linear_tag(name)
        Model->>Model: patch_param = patch_params[linear_tag]
        alt patch_param is None
            Model->>Model: Skip quantization (leave as nn.Linear)
        else patch_param is config
            Model->>Model: Replace with HQQLinear(config)
        end
    end
```

**Configuration Examples:**

```python
# Uniform quantization - all layers use same config
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config, ...)

# Per-layer quantization - different configs for different layers
quant_config = {
    'self_attn.q_proj': BaseQuantizeConfig(nbits=4, group_size=64),
    'self_attn.k_proj': BaseQuantizeConfig(nbits=4, group_size=64),
    'mlp.gate_proj': BaseQuantizeConfig(nbits=3, group_size=32),
    'mlp.up_proj': None,  # Skip this layer
}
AutoHQQHFModel.quantize_model(model, quant_config=quant_config, ...)
```

**Sources:** [hqq/models/base.py:282-289]()

---

## Integration with Other Systems

### Relationship to Other Components

```mermaid
graph TB
    subgraph "Users / Entry Points"
        HF["HuggingFace Integration<br/>HqqConfig"]
        LIB["HQQ Library<br/>AutoHQQHFModel"]
        VLLM["vLLM Integration"]
    end
    
    subgraph "Model Management Layer [THIS PAGE]"
        BASE["BaseHQQModel<br/>quantize_model()<br/>save_quantized()<br/>from_quantized()"]
        PATCH["BasePatch<br/>patch_linearlayers()<br/>patch_nonlinearlayers()"]
        TAGS["Layer Tagging<br/>name_to_linear_tag()<br/>get_linear_tags_from_model()"]
    end
    
    subgraph "Core Quantization"
        HQQLIN["HQQLinear<br/>Quantized layer"]
        QUANT["Quantizer<br/>Low-level ops"]
        CONFIG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
    end
    
    subgraph "Backend Optimization"
        PREP["prepare_for_inference<br/>Backend selection"]
        BACKENDS["TorchAO, BitBlas,<br/>GemLite, etc."]
    end
    
    subgraph "PEFT / Fine-Tuning"
        LORA["PeftUtils<br/>add_lora, load_lora"]
        HQQLORA["HQQLinearLoRA"]
    end
    
    HF --> BASE
    LIB --> BASE
    VLLM -.-> BASE
    
    BASE --> PATCH
    PATCH --> TAGS
    PATCH --> HQQLIN
    
    HQQLIN --> QUANT
    HQQLIN --> CONFIG
    
    BASE --> PREP
    PREP --> BACKENDS
    
    BASE --> LORA
    LORA --> HQQLORA
    HQQLORA --> HQQLIN
```

**Sources:** [hqq/models/base.py:1-648](), [Readme.md:1-273]()

---

