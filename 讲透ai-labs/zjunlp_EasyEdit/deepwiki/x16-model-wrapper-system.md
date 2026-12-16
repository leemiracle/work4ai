<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Model Wrapper System · fetched 2026-11-19 -->

# Model Wrapper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hparams/Steer/caa_hparams/apply_caa.yaml](hparams/Steer/caa_hparams/apply_caa.yaml)
- [hparams/Steer/caa_hparams/generate_caa.yaml](hparams/Steer/caa_hparams/generate_caa.yaml)
- [hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml](hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml)
- [hparams/Steer/merge_hparams/apply_merge_vector.yaml](hparams/Steer/merge_hparams/apply_merge_vector.yaml)
- [hparams/Steer/sae_feature_hparams/apply_sae_feature.yaml](hparams/Steer/sae_feature_hparams/apply_sae_feature.yaml)
- [hparams/Steer/sae_feature_hparams/generate_sae_feature.yaml](hparams/Steer/sae_feature_hparams/generate_sae_feature.yaml)
- [hparams/Steer/sta_hparams/apply_sta.yaml](hparams/Steer/sta_hparams/apply_sta.yaml)
- [hparams/Steer/vector_prompt_hparams/apply_vector_prompt.yaml](hparams/Steer/vector_prompt_hparams/apply_vector_prompt.yaml)
- [steer/models/model_wrapper.py](steer/models/model_wrapper.py)
- [steer/utils/hparams.py](steer/utils/hparams.py)
- [steer/vector_appliers/vector_applier.py](steer/vector_appliers/vector_applier.py)

</details>



This document describes the Model Wrapper System used in the EasyEdit2 steering framework to intercept and modify model activations during inference. This system provides the foundational infrastructure that enables steering methods to influence model behavior without permanently modifying weights.

**Scope**: This page covers the wrapper architecture, activation interception mechanism, and model-specific implementations. For information about how steering vectors are generated, see [Vector Generation Pipeline](#3.1). For details on how vectors are applied through this wrapper system, see [BaseVectorApplier](#3.2.1).

---

## Architecture Overview

The Model Wrapper System uses a hierarchical wrapper architecture that intercepts activations at both the block level and module level (attention and MLP). The system supports multiple model architectures and provides both standard HuggingFace generation and vLLM-accelerated generation.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Application Layer"
        VA["BaseVectorApplier"]
    end
    
    subgraph "Model Wrapper Layer"
        BMW["BaseModelWrapper<br/>(Abstract Base)"]
        LW["LlamaWrapper"]
        GW["GPTWrapper"]
        GemW["GemmaWrapper"]
        QW["QwenWrapper"]
    end
    
    subgraph "Block Wrapper Layer"
        BOW["BlockOutputWrapper<br/>(Per-layer wrapper)"]
        AW["AttnWrapper<br/>(Attention module)"]
        MW["MLPWrapper<br/>(MLP module)"]
    end
    
    subgraph "Underlying Model"
        HF["HuggingFace Model<br/>(AutoModelForCausalLM)"]
        VLLM["vLLM Model<br/>(LLM instance)"]
    end
    
    VA --> BMW
    BMW --> LW
    BMW --> GW
    BMW --> GemW
    BMW --> QW
    
    LW --> BOW
    GW --> BOW
    GemW --> BOW
    QW --> BOW
    
    BOW --> AW
    BOW --> MW
    
    LW -.->|"wraps"| HF
    LW -.->|"or wraps"| VLLM
    GW -.->|"wraps"| HF
    
    style BMW fill:#f9f9f9
    style BOW fill:#f0f0f0
```

**Sources**: [steer/models/model_wrapper.py:248-329](), [steer/models/model_wrapper.py:543-768]()

---

## Core Wrapper Classes

### BlockOutputWrapper

The `BlockOutputWrapper` class wraps individual transformer blocks (layers) to intercept activations and apply steering interventions. Each layer in the model is wrapped with its own `BlockOutputWrapper` instance.

#### Key Responsibilities

```mermaid
graph LR
    subgraph "BlockOutputWrapper Functions"
        direction TB
        F1["forward()<br/>Intercept activations"]
        F2["add()<br/>Store steering vectors"]
        F3["set_intervention()<br/>Set intervention objects"]
        F4["reset()<br/>Clear stored state"]
    end
    
    subgraph "Storage Dictionaries"
        AD["add_activations_dict<br/>{method_name: vector}"]
        ID["intervention_dict<br/>{method_name: intervention}"]
    end
    
    subgraph "Sub-Wrappers"
        AW["AttnWrapper<br/>self_attn wrapper"]
        MW["MLPWrapper<br/>mlp wrapper"]
    end
    
    F1 --> AD
    F1 --> ID
    F2 --> AD
    F3 --> ID
    
    F1 --> AW
    F1 --> MW
```

**Key Attributes** [steer/models/model_wrapper.py:61-114]():

| Attribute | Type | Purpose |
|-----------|------|---------|
| `block` | `nn.Module` | The original transformer block being wrapped |
| `unembed_matrix` | `nn.Linear` | The model's language model head for token decoding |
| `norm` | `nn.Module` | Layer normalization module |
| `tokenizer` | `AutoTokenizer` | Tokenizer for decoding activations |
| `model_type` | `str` | Model architecture type ('gpt', 'llama', 'gemma', 'qwen', 'qwq') |
| `activations` | `Tensor` | Stored block output activations |
| `add_activations_dict` | `dict` | Steering vectors indexed by method name |
| `intervention_dict` | `dict` | Intervention objects indexed by method name |
| `layer_id` | `int` | Layer index in the model |

**Model Type Detection** [steer/models/model_wrapper.py:73-95]():

The wrapper automatically detects the model architecture from the model name and adapts its behavior:

- **GPT models**: Access attention via `block.attn`, post-attention norm via `block.ln_2`
- **Llama/Gemma/Qwen models**: Access attention via `block.self_attn`, post-attention norm via `block.post_attention_layernorm`

**Sources**: [steer/models/model_wrapper.py:61-114]()

#### Forward Pass with Intervention

The `forward()` method orchestrates activation capture and modification:

```mermaid
sequenceDiagram
    participant Input as "Input Activations"
    participant BOW as "BlockOutputWrapper"
    participant Block as "Transformer Block"
    participant ActDict as "add_activations_dict"
    participant IntDict as "intervention_dict"
    participant Output as "Output Activations"
    
    Input->>BOW: forward(*args, **kwargs)
    BOW->>Block: Execute original forward pass
    Block->>BOW: Return output
    
    alt save_activations enabled
        BOW->>BOW: Store activations
    end
    
    alt add_activations_dict not empty
        loop for each method in dict
            ActDict->>BOW: Get steering vector
            BOW->>BOW: add_vector_from_position()
        end
    end
    
    alt intervention_dict not empty
        loop for each intervention
            IntDict->>BOW: Get intervention object
            BOW->>BOW: intervention.forward()
        end
    end
    
    BOW->>Output: Return modified activations
```

**Implementation Details** [steer/models/model_wrapper.py:124-206]():

1. **Activation Storage**: If `save_activations=True`, the block output is stored in `self.activations`
2. **Activation Addition**: Iterates through `add_activations_dict` and adds each steering vector using `add_vector_from_position()` utility
3. **Intervention Application**: Iterates through `intervention_dict` and applies each intervention's forward method
4. **Internal Decoding**: If `save_internal_decodings=True`, unembeds attention/MLP outputs for analysis

**Sources**: [steer/models/model_wrapper.py:124-206]()

#### Multi-Method Support

The wrapper supports multiple steering methods simultaneously through dictionary-based storage:

```python
# add_activations_dict structure
{
    "caa": tensor([...]),          # CAA steering vector
    "vector_prompt": tensor([...]), # Vector Prompt steering
    "sta": tensor([...]),          # STA steering vector
}

# intervention_dict structure
{
    "reps": <RepsIntervention object>,  # RePS intervention
}
```

Methods are managed through [steer/models/model_wrapper.py:208-243]():

- `add(activations, method_name)`: Store activation vector for a method
- `set_intervention(intervention, method_name)`: Store intervention object for a method
- `reset(method_name)`: Clear state for specific method or all methods

**Sources**: [steer/models/model_wrapper.py:208-243]()

### AttnWrapper and MLPWrapper

These lightweight wrappers intercept activations from attention and MLP modules within each block.

```mermaid
graph TB
    subgraph "AttnWrapper"
        AW_FWD["forward(*args, **kwargs)"]
        AW_STORE["activations = output[0]"]
        AW_OUT["return output"]
    end
    
    subgraph "MLPWrapper"
        MW_FWD["forward(*args, **kwargs)"]
        MW_STORE["activations = output"]
        MW_OUT["return output"]
    end
    
    AW_FWD --> AW_STORE --> AW_OUT
    MW_FWD --> MW_STORE --> MW_OUT
```

**AttnWrapper** [steer/models/model_wrapper.py:23-41]():
- Wraps attention mechanism (`block.attn` or `block.self_attn`)
- Stores attention output in `self.activations`
- Supports adding attention-specific activations (not commonly used)

**MLPWrapper** [steer/models/model_wrapper.py:42-59]():
- Wraps MLP module (`block.mlp`)
- Stores MLP output in `self.activations`
- Supports adding MLP-specific activations (not commonly used)

**Sources**: [steer/models/model_wrapper.py:23-59]()

---

## BaseModelWrapper

The `BaseModelWrapper` class provides the high-level interface for model management, initialization, and steering vector application.

### Initialization and Model Loading

```mermaid
graph TB
    Init["__init__(hparams)"]
    CheckVLLM{"vllm_enable<br/>and VLLM_AVAILABLE?"}
    LoadVLLM["Load vLLM LLM instance"]
    ExtractModel["extract_vllm_model()<br/>Extract PyTorch model"]
    LoadHF["Load HuggingFace model<br/>AutoModelForCausalLM"]
    Adapt["_adapt_model_layers()<br/>Wrap each layer"]
    
    Init --> CheckVLLM
    CheckVLLM -->|Yes| LoadVLLM
    CheckVLLM -->|No| LoadHF
    LoadVLLM --> ExtractModel
    ExtractModel --> Adapt
    LoadHF --> Adapt
    
    subgraph "Per-Layer Wrapping"
        Adapt --> BOW1["Layer 0: BlockOutputWrapper"]
        Adapt --> BOW2["Layer 1: BlockOutputWrapper"]
        Adapt --> BOW3["..."]
        Adapt --> BOWN["Layer N: BlockOutputWrapper"]
    end
```

**Initialization Parameters** [steer/models/model_wrapper.py:248-297]():

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model_name_or_path` | `str` | HuggingFace model identifier or local path |
| `torch_dtype` | `torch.dtype` | Model precision (float32, float16, bfloat16) |
| `device` | `str` | Device placement ('cuda', 'cpu') |
| `use_chat` | `bool` | Whether to use chat-based generation |
| `use_cache` | `bool` | Enable KV cache for faster generation |
| `hparams` | `HyperParams` | Hyperparameter configuration object |

**vLLM Integration** [steer/models/model_wrapper.py:269-316]():

When `hparams.vllm_enable=True` and vLLM is available:
1. Creates `LLM` instance with enforce_eager mode for activation interception
2. Extracts the underlying PyTorch model via `extract_vllm_model()`
3. Wraps layers with `BlockOutputWrapper` (without lm_head reference for vLLM)

**Sources**: [steer/models/model_wrapper.py:248-316]()

### Layer Adaptation

The `_adapt_model_layers()` method wraps each transformer layer with `BlockOutputWrapper`:

```python
# For Llama/Gemma/Qwen models [steer/models/model_wrapper.py:318-330]
for i, layer in enumerate(self.model.model.layers):
    self.model.model.layers[i] = BlockOutputWrapper(
        layer, 
        self.model.lm_head,           # unembed matrix
        self.model.model.norm,        # normalization
        self.tokenizer,               # tokenizer
        i,                            # layer id
        self.model_name_or_path       # model name for type detection
    )
```

**Model-Specific Implementations**:

| Model Family | Layer Path | Norm Path | Attention Name |
|--------------|-----------|-----------|----------------|
| Llama/Gemma/Qwen | `model.model.layers` | `model.model.norm` | `self_attn` |
| GPT | `model.transformer.h` | `model.transformer.ln_f` | `attn` |

**Sources**: [steer/models/model_wrapper.py:318-330](), [steer/models/model_wrapper.py:629-639]()

### Steering Vector Management

#### Setting Activations

The wrapper provides methods to apply steering vectors to specific layers:

```python
# Method signature [steer/models/model_wrapper.py:366-371]
def set_add_activations(self, layer, activations, method_name="default"):
    """Set activation addition for a specific layer and method"""
    if hasattr(self.model, 'model') and isinstance(self.model.model, Hack_no_grad):
        self.model.model.module.layers[layer].add(activations, method_name)
    else:
        self.model.model.layers[layer].add(activations, method_name)
```

The method handles two cases:
- **Standard mode**: Direct access to `model.model.layers`
- **LM-Steer mode**: Access through `model.model.module.layers` when model is wrapped in `Hack_no_grad`

#### Setting Interventions

For methods like RePS that use intervention objects:

```python
# Method signature [steer/models/model_wrapper.py:373-378]
def set_intervention(self, layer, intervention, method_name):
    """Set intervention object for a specific layer and method"""
    if hasattr(self.model, 'model') and isinstance(self.model.model, Hack_no_grad):
        self.model.model.module.layers[layer].set_intervention(intervention, method_name)
    else:
        self.model.model.layers[layer].set_intervention(intervention, method_name)
```

**Sources**: [steer/models/model_wrapper.py:366-378]()

### Reset Mechanisms

The wrapper provides multiple reset methods for cleaning up steering state:

```mermaid
graph TB
    ResetAll["reset_all()<br/>Clear all methods"]
    Reset["reset(method_name)<br/>Clear specific method"]
    ResetLM["reset_lm_steer()<br/>Restore LM head"]
    
    ResetAll --> LoopLayers["Loop all layers"]
    LoopLayers --> LayerReset["layer.reset('all')"]
    ResetAll --> CheckPrompt["Check and delete prompt"]
    ResetAll --> ResetLM
    
    Reset --> CheckMethod{"Method type?"}
    CheckMethod -->|"caa, sta, reps, etc"| LayerReset2["layer.reset(method_name)"]
    CheckMethod -->|"lm_steer"| ResetLM
    CheckMethod -->|"prompt"| DelPrompt["Delete prompt attribute"]
```

**Reset All** [steer/models/model_wrapper.py:390-401]():
- Clears all activation dictionaries and intervention dictionaries from all layers
- Removes prompt attributes if present
- Restores original LM head if LM-Steer was applied

**Method-Specific Reset** [steer/models/model_wrapper.py:413-429]():
- Clears only the specified method's state from all layers
- Handles special cases for `lm_steer` and `prompt` methods

**Sources**: [steer/models/model_wrapper.py:390-429]()

---

## Model-Specific Wrappers

### Llama/Gemma/Qwen Wrappers

These wrappers inherit directly from `BaseModelWrapper` without overriding methods, as the base implementation handles their architecture through the `model_type` detection mechanism.

```python
# LlamaWrapper [steer/models/model_wrapper.py:543-562]
class LlamaWrapper(BaseModelWrapper):
    def __init__(self, torch_dtype=t.float32, use_chat: bool = False, 
                 device: str = "cuda", model_name_or_path: Optional[str] = None,
                 use_cache: bool = True, override_model_weights_path: Optional[str] = None,
                 hparams: HyperParams = None):
        super().__init__(torch_dtype, use_chat, device, model_name_or_path,
                        use_cache, override_model_weights_path, hparams)
```

**Supported Models**:
- `LlamaWrapper`: Llama 2, Llama 3, and compatible models
- `GemmaWrapper`: Gemma models with right-side padding
- `QwenWrapper`: Qwen and QwQ models

**Sources**: [steer/models/model_wrapper.py:543-605]()

### GPTWrapper

The `GPTWrapper` requires custom implementations due to different model structure (`transformer.h` instead of `model.layers`).

#### Layer Adaptation

```python
# GPT-specific layer adaptation [steer/models/model_wrapper.py:629-639]
def _adapt_model_layers(self):
    if self.VLLM_model is not None:
        for i, layer in enumerate(self.model.transformer.h):
            self.model.transformer.h[i] = BlockOutputWrapper(
                layer, None, self.model.transformer.ln_f, 
                self.tokenizer, i, self.model_name_or_path
            )
    else:
        for i, layer in enumerate(self.model.transformer.h):
            self.model.transformer.h[i] = BlockOutputWrapper(
                layer, self.model.lm_head, self.model.transformer.ln_f,
                self.tokenizer, i, self.model_name_or_path
            )
```

#### Method Overrides

All layer access methods are overridden to use `transformer.h` instead of `model.layers`:

| Method | Base Path | GPT Path |
|--------|-----------|----------|
| `set_add_activations` | `model.model.layers[layer]` | `model.transformer.h[layer]` |
| `set_intervention` | `model.model.layers[layer]` | `model.transformer.h[layer]` |
| `get_last_activations` | `model.model.layers[layer]` | `model.transformer.h[layer]` |
| `set_from_positions` | `model.model.layers` | `model.transformer.h` |

**Sources**: [steer/models/model_wrapper.py:607-767]()

---

## Activation Addition Mechanism

### Position-Based Vector Addition

The system uses the `add_vector_from_position()` utility function to add steering vectors from specific token positions:

```mermaid
graph LR
    Input["Input Activations<br/>[batch, seq_len, hidden_dim]"]
    Vector["Steering Vector<br/>[hidden_dim]"]
    Position["from_position<br/>(token index)"]
    
    AddVec["add_vector_from_position()"]
    
    Output["Augmented Activations<br/>[batch, seq_len, hidden_dim]"]
    
    Input --> AddVec
    Vector --> AddVec
    Position --> AddVec
    AddVec --> Output
```

**Function Behavior** [steer/models/utils.py]():
- Adds the steering vector to activations starting from the specified position
- If `from_position=None`, adds to all positions
- If `from_position=N`, adds only to positions N onward
- Supports batched operations with proper broadcasting

**Usage in Forward Pass** [steer/models/model_wrapper.py:148-161]():

```python
if self.add_activations_dict:
    augmented_output = output[0]
    for activations in self.add_activations_dict.values():
        if activations is not None:
            position_ids = kwargs.get("position_ids", None)
            augmented_output = add_vector_from_position(
                matrix=augmented_output,
                vector=activations,
                position_ids=position_ids,
                from_pos=self.from_position,
            )
    output = (augmented_output,) + output[1:]
```

**Sources**: [steer/models/model_wrapper.py:148-161]()

---

## vLLM Integration

The wrapper system supports vLLM for accelerated inference while maintaining steering capabilities.

### vLLM Model Extraction

```mermaid
graph TB
    Check["VLLM_model exists?"]
    TryV1["Try vLLM v1 structure"]
    HasEngine{"llm_engine exists?"}
    HasExecutor{"model_executor exists?"}
    HasWorker{"driver_worker exists?"}
    ExtractWorker["model = driver_worker.<br/>model_runner.model"]
    TryDirect["Try direct model access"]
    HasModel{"model attribute exists?"}
    ExtractDirect["model = VLLM_model.model"]
    Error["Raise ValueError"]
    Success["Return PyTorch model"]
    
    Check -->|Yes| TryV1
    TryV1 --> HasEngine
    HasEngine -->|Yes| HasExecutor
    HasExecutor -->|Yes| HasWorker
    HasWorker -->|Yes| ExtractWorker
    ExtractWorker --> Success
    
    HasWorker -->|No| TryDirect
    TryDirect --> HasModel
    HasModel -->|Yes| ExtractDirect
    ExtractDirect --> Success
    HasModel -->|No| Error
```

**Implementation** [steer/models/model_wrapper.py:299-316]():

The `extract_vllm_model()` method navigates vLLM's internal structure to access the underlying PyTorch model:

1. **vLLM v1 path**: `VLLM_model.llm_engine.model_executor.driver_worker.model_runner.model`
2. **Direct access path**: `VLLM_model.model`
3. **Error handling**: Raises detailed error if extraction fails

**Sources**: [steer/models/model_wrapper.py:299-316]()

### vLLM Generation

The wrapper provides specialized generation methods for vLLM:

```python
# vLLM generation method [steer/models/model_wrapper.py:496-541]
def ori_vllm_generate(self, input_batch, vllm_sampling_params):
    """Generate without steering for comparison"""
    # 1. Save current steering state
    saved_activations = {}
    for i, layer in enumerate(model_layers):
        if layer.add_activations_dict:
            saved_activations[i] = copy.deepcopy(layer.add_activations_dict)
            layer.add_activations_dict = {}
    
    # 2. Generate with vLLM
    output = self.VLLM_model.generate(
        prompts=input_batch,
        sampling_params=vllm_sampling_params
    )
    
    # 3. Restore steering state
    for i, activations_dict in saved_activations.items():
        model_layers[i].add_activations_dict = activations_dict
    
    return output
```

**Key Features**:
- Temporarily clears steering state for unsteered generation
- Preserves steering state for subsequent steered generation
- Supports batch processing for efficiency

**Sources**: [steer/models/model_wrapper.py:496-541]()

---

## LM-Steer Special Handling

LM-Steer modifies the final layer (language model head) rather than internal activations, requiring special wrapper logic.

### Final Layer Replacement

```mermaid
graph TB
    Original["Original LM Head<br/>Linear(hidden_dim, vocab_size)"]
    Freeze["Freeze all model parameters"]
    WrapModel["Wrap model.model in Hack_no_grad"]
    CreateSteer["Create Projected_Adaptor"]
    ReplaceHead["Replace LM head with steer"]
    
    Original --> Freeze
    Freeze --> WrapModel
    WrapModel --> CreateSteer
    CreateSteer --> ReplaceHead
    
    subgraph "Projected_Adaptor"
        PA_LM["lm_head (frozen)"]
        PA_Proj["Projector layers"]
        PA_Steer["Steer values (learnable)"]
    end
    
    CreateSteer --> PA_LM
    CreateSteer --> PA_Proj
    CreateSteer --> PA_Steer
```

**Implementation** [steer/models/model_wrapper.py:332-353]():

```python
def replace_final_layer(self, hparams):
    embed_dim = self.model.lm_head.weight.shape[1]
    vocab_size = self.model.lm_head.weight.shape[0]
    
    # Freeze all parameters
    for _param in self.model.parameters():
        _param.requires_grad_(False)
    
    if hparams.adapted_component == "final_layer":
        # Wrap model in Hack_no_grad to prevent gradient computation
        self.model.model = Hack_no_grad(self.model.model)
        
        # Create projected adaptor
        self.steer = Projected_Adaptor(
            self.model.lm_head, hparams.adaptor_class, hparams.num_steers,
            embed_dim, vocab_size, hparams.rank, hparams.epsilon, 
            hparams.init_var, "output"
        )
        
        # Replace output embeddings
        self.model.set_output_embeddings(self.steer)
```

**Adaptor Types**:
- `multiply`: Applies multiplicative projection
- `add`: Applies additive offset
- `offset`: Applies direct offset vector

**Restoration** [steer/models/model_wrapper.py:403-411]():

When resetting LM-Steer:
1. Retrieves original LM head from `steer.lm_head`
2. Restores it via `model.set_output_embeddings(original_lm_head)`
3. Unwraps `Hack_no_grad` wrapper
4. Re-enables gradients for all parameters

**Sources**: [steer/models/model_wrapper.py:332-353](), [steer/models/model_wrapper.py:403-411]()

---

## Usage Patterns

### Typical Initialization Flow

```python
# From BaseVectorApplier [steer/vector_appliers/vector_applier.py:22-26]
from steer.models import get_model

# Load model with wrapper
model, tokenizer = get_model(config)

# Model is automatically wrapped with BlockOutputWrapper on all layers
# Ready to accept steering vectors
```

### Applying Steering Vectors

```python
# From vector application methods [steer/vector_appliers/vector_applier.py:32-49]
# Apply CAA vectors to layers
for layer_idx in hparams.layers:
    model.set_add_activations(
        layer=layer_idx,
        activations=steering_vector * multiplier,
        method_name="caa"
    )

# Apply RePS intervention
for layer_idx in hparams.layers:
    model.set_intervention(
        layer=layer_idx,
        intervention=reps_intervention_object,
        method_name="reps"
    )
```

### Generation with Steering

```python
# Standard HuggingFace generation [steer/vector_appliers/vector_applier.py:264-273]
with torch.no_grad():
    # Optional: Set from_position for position-specific steering
    if config.steer_from_end_position:
        instr_pos = find_instruction_end_position(input_ids)
        model.set_from_positions(instr_pos)
    
    # Generate with steering applied
    output = model.model.generate(**inputs, **generation_params)

# vLLM generation [steer/vector_appliers/vector_applier.py:196-199]
from vllm import SamplingParams
outputs = model.VLLM_model.generate(
    prompts=input_batch,
    sampling_params=SamplingParams(...)
)
```

### Cleanup and Reset

```python
# Reset specific method [steer/models/model_wrapper.py:413-429]
model.reset("caa")  # Remove CAA steering only

# Reset all steering [steer/models/model_wrapper.py:390-401]
model.reset_all()  # Clear all steering vectors and interventions
```

**Sources**: [steer/vector_appliers/vector_applier.py:22-282](), [steer/models/model_wrapper.py:390-429]()

---

## Configuration Integration

The wrapper system integrates with the hyperparameter configuration system. Key configuration parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `save_activations` | `bool` | `True` | Whether to store activations during forward pass |
| `vllm_enable` | `bool` | `False` | Whether to use vLLM for generation |
| `steer_from_end_position` | `bool` | `False` | Apply steering from instruction end position |
| `torch_dtype` | `str` | `'fp32'` | Model precision ('fp32', 'fp16', 'bf16') |

**Configuration Files**:
- [hparams/Steer/caa_hparams/apply_caa.yaml]() - CAA application settings
- [hparams/Steer/sta_hparams/apply_sta.yaml]() - STA application settings
- [hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml]() - LM-Steer settings
- [hparams/Steer/vector_prompt_hparams/apply_vector_prompt.yaml]() - Vector Prompt settings

All configuration files specify `save_activations: True` to enable activation interception.

**Sources**: [hparams/Steer/caa_hparams/apply_caa.yaml](), [hparams/Steer/sta_hparams/apply_sta.yaml](), [hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml](), [steer/utils/hparams.py:6-40]()

---

## Summary

The Model Wrapper System provides a flexible, architecture-agnostic infrastructure for intercepting and modifying model activations. Key design features include:

1. **Hierarchical Wrapping**: Three-level architecture (model → block → module) enables fine-grained control
2. **Multi-Method Support**: Dictionary-based storage allows multiple steering methods simultaneously
3. **Architecture Flexibility**: Automatic model type detection and model-specific wrappers support GPT, Llama, Gemma, and Qwen families
4. **vLLM Compatibility**: Maintains steering capabilities while leveraging vLLM's optimized generation
5. **Clean State Management**: Comprehensive reset mechanisms prevent method interference

The system serves as the foundational layer that enables all steering methods in the EasyEdit2 framework to modify model behavior without permanent weight changes.

---

