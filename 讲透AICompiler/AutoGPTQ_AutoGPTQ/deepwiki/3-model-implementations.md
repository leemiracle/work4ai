<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 3 Model Implementations · fetched 2026-11-17 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/__init__.py](auto_gptq/modeling/__init__.py)
- [auto_gptq/modeling/_const.py](auto_gptq/modeling/_const.py)
- [auto_gptq/modeling/bloom.py](auto_gptq/modeling/bloom.py)
- [auto_gptq/modeling/decilm.py](auto_gptq/modeling/decilm.py)
- [auto_gptq/modeling/gpt_neox.py](auto_gptq/modeling/gpt_neox.py)
- [auto_gptq/modeling/gptj.py](auto_gptq/modeling/gptj.py)
- [auto_gptq/modeling/llama.py](auto_gptq/modeling/llama.py)
- [auto_gptq/modeling/longllama.py](auto_gptq/modeling/longllama.py)
- [auto_gptq/modeling/minicpm3.py](auto_gptq/modeling/minicpm3.py)
- [auto_gptq/modeling/moss.py](auto_gptq/modeling/moss.py)
- [auto_gptq/modeling/opt.py](auto_gptq/modeling/opt.py)
- [auto_gptq/modeling/qwen2.py](auto_gptq/modeling/qwen2.py)
- [auto_gptq/modeling/stablelmepoch.py](auto_gptq/modeling/stablelmepoch.py)
- [auto_gptq/modeling/xverse.py](auto_gptq/modeling/xverse.py)
- [auto_gptq/modeling/yi.py](auto_gptq/modeling/yi.py)

</details>



## Overview

The Model Implementations component in AutoGPTQ provides specialized classes for different model architectures, enabling efficient quantization and inference across a wide range of language models. These implementations extend the `BaseGPTQForCausalLM` class with architecture-specific configurations that define how the quantization process should be applied to each model's unique structure.

For information about the core architecture and base classes, see [Core Architecture](#2).

Sources: [auto_gptq/modeling/__init__.py:1-29](), [auto_gptq/modeling/_const.py:9-49]()

## Architecture and Organization

The Model Implementations component follows a hierarchical structure where specific model classes inherit from a common base class.

```mermaid
classDiagram
    class BaseGPTQForCausalLM {
        +layer_type: str
        +layers_block_name: str
        +outside_layer_modules: List[str]
        +inside_layer_modules: List[List[str]]
        +fused_attn_module_type: Optional[Type]
        +fused_mlp_module_type: Optional[Type]
        +from_pretrained()
        +from_quantized()
        +quantize()
        +save_quantized()
        +generate()
    }

    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- OPTGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
    BaseGPTQForCausalLM <|-- BloomGPTQForCausalLM
    BaseGPTQForCausalLM <|-- MistralGPTQForCausalLM
    BaseGPTQForCausalLM <|-- YiGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPTNeoXGPTQForCausalLM
    BaseGPTQForCausalLM <|-- Other["Other Model Implementations"]
    
    class AutoGPTQForCausalLM {
        +GPTQ_CAUSAL_LM_MODEL_MAP: Dict
        +from_pretrained()
        +from_quantized()
    }
    
    AutoGPTQForCausalLM --> BaseGPTQForCausalLM : selects appropriate implementation
```

Sources: [auto_gptq/modeling/__init__.py:1-29](), [auto_gptq/modeling/llama.py:17-31](), [auto_gptq/modeling/opt.py:4-21]()

## Supported Model Architectures

The repository supports a wide range of model architectures, with new models being added as they are released. Model support is often tied to specific versions of the Transformers library.

### Core Supported Models

| Model Family | Implementation Class | Initial Support | Transformers Version Required |
|--------------|----------------------|-----------------|------------------------------|
| LLaMA | LlamaGPTQForCausalLM | Base | ≥ v4.28.0 |
| GPT-2 | GPT2GPTQForCausalLM | Base | Any |
| OPT | OPTGPTQForCausalLM | Base | Any |
| BLOOM | BloomGPTQForCausalLM | Base | Any |
| GPT-J | GPTJGPTQForCausalLM | Base | Any |
| GPT-NeoX | GPTNeoXGPTQForCausalLM | Base | Any |
| Mistral | MistralGPTQForCausalLM | Later addition | ≥ v4.34.0 |
| Mixtral | MixtralGPTQForCausalLM | Later addition | ≥ v4.36.0 |
| Yi | YiGPTQForCausalLM | Later addition | ≥ v4.34.0 |
| Baichuan | BaiChuanGPTQForCausalLM | Later addition | Any |
| Qwen | QwenGPTQForCausalLM | Later addition | Any |
| Qwen2 | Qwen2GPTQForCausalLM | Later addition | ≥ v4.37.0 |
| Gemma | GemmaGPTQForCausalLM | Later addition | ≥ v4.38.0 |
| Gemma2 | Gemma2GPTQForCausalLM | Later addition | ≥ v4.43.0.dev0 |
| Phi | PhiGPTQForCausalLM | Later addition | ≥ v4.37.0 |
| Starcoder2 | Starcoder2GPTQForCausalLM | Later addition | ≥ v4.39.0.dev0 |

Sources: [auto_gptq/modeling/_const.py:9-49](), [auto_gptq/modeling/__init__.py:1-29]()

## Model Implementation Structure

Each model implementation class defines key properties that dictate how the quantization process should be applied to that specific model architecture.

```mermaid
flowchart TD
    subgraph "Model Implementation Components"
        A["layer_type"] --> |"Identifies the decoder layer class"| M["Model-Specific Implementation"]
        B["layers_block_name"] --> |"Path to model layers"| M
        C["outside_layer_modules"] --> |"Modules outside decoder blocks"| M
        D["inside_layer_modules"] --> |"Groups of modules to quantize together"| M
        E["fused_attn_module_type"] --> |"Optional: Optimized attention implementation"| M
        F["fused_mlp_module_type"] --> |"Optional: Optimized MLP implementation"| M
    end
```

Sources: [auto_gptq/modeling/llama.py:17-31](), [auto_gptq/modeling/opt.py:4-21](), [auto_gptq/modeling/bloom.py:4-20]()

### Common Attributes

Every model implementation defines these key attributes:

1. **`layer_type`**: String identifying the decoder layer class name for the model
2. **`layers_block_name`**: Path to access the model's layers within the model object
3. **`outside_layer_modules`**: List of module paths that exist outside the decoder layers
4. **`inside_layer_modules`**: Nested list of module paths that should be quantized together within each layer

For example, the LLaMA implementation:

```python
class LlamaGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "LlamaDecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = ["model.embed_tokens", "model.norm"]
    inside_layer_modules = [
        ["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"],
        ["self_attn.o_proj"],
        ["mlp.up_proj", "mlp.gate_proj"],
        ["mlp.down_proj"],
    ]
    
    fused_attn_module_type = FusedLlamaAttentionForQuantizedModel
    fused_mlp_module_type = FusedLlamaMLPForQuantizedModel
```

Sources: [auto_gptq/modeling/llama.py:17-31]()

## Example Model Implementations

Let's examine a few key model implementations to understand their structure and specific configurations.

### LLaMA Implementation

The LLaMA implementation illustrates the standard pattern for a model with optional fused attention and MLP modules for optimization:

```python
class LlamaGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "LlamaDecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = ["model.embed_tokens", "model.norm"]
    inside_layer_modules = [
        ["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"],
        ["self_attn.o_proj"],
        ["mlp.up_proj", "mlp.gate_proj"],
        ["mlp.down_proj"],
    ]

    fused_attn_module_type = FusedLlamaAttentionForQuantizedModel
    fused_mlp_module_type = FusedLlamaMLPForQuantizedModel
```

Sources: [auto_gptq/modeling/llama.py:17-31]()

### OPT Implementation

The OPT implementation has a different structure and doesn't use fused modules:

```python
class OPTGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "OPTDecoderLayer"
    layers_block_name = "model.decoder.layers"
    outside_layer_modules = [
        "model.decoder.embed_tokens",
        "model.decoder.embed_positions",
        "model.decoder.project_out",
        "model.decoder.project_in",
        "model.decoder.final_layer_norm",
    ]
    inside_layer_modules = [
        ["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"],
        ["self_attn.out_proj"],
        ["fc1"],
        ["fc2"],
    ]
```

Sources: [auto_gptq/modeling/opt.py:4-21]()

### BLOOM Implementation

The BLOOM implementation demonstrates yet another architecture with different module paths:

```python
class BloomGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "BloomBlock"
    layers_block_name = "transformer.h"
    outside_layer_modules = [
        "transformer.word_embeddings",
        "transformer.word_embeddings_layernorm",
        "transformer.ln_f",
    ]
    inside_layer_modules = [
        ["self_attention.query_key_value"],
        ["self_attention.dense"],
        ["mlp.dense_h_to_4h"],
        ["mlp.dense_4h_to_h"],
    ]
```

Sources: [auto_gptq/modeling/bloom.py:4-20]()

## Architecture Groups and Patterns

Model implementations can be grouped by architectural similarities, which often follow these patterns:

```mermaid
flowchart TD
    subgraph "Model Architecture Families"
        LLM["Model Architecture Types"]
        
        LLM --> Decoder["Decoder-Only Models"]
        
        Decoder --> LlamaStyle["LLaMA-style\n(LLaMA, Mistral, Yi, etc.)"]
        Decoder --> GPTStyle["GPT-style\n(GPT-2, GPT-J, GPT-NeoX)"]
        Decoder --> OtherStyle["Other Architectures\n(BLOOM, OPT, etc.)"]
        
        LlamaStyle --> |"Common pattern"| LP["- 'model.layers'\n- self_attn.{k,v,q,o}_proj\n- mlp.{up,gate,down}_proj"]
        GPTStyle --> |"Common pattern"| GP["- 'transformer.h'\n- attn.{k,v,q,out}_proj\n- mlp.fc_{in,out}"]
        OtherStyle --> |"Varied patterns"| OP["Architecture-specific\nmodule paths"]
    end
```

Sources: [auto_gptq/modeling/llama.py:17-31](), [auto_gptq/modeling/gptj.py:5-19](), [auto_gptq/modeling/bloom.py:4-20](), [auto_gptq/modeling/yi.py:17-31](), [auto_gptq/modeling/mistral.py]()

## Optimized Implementations

Some model implementations include optimized versions of attention and MLP modules for faster inference:

```mermaid
flowchart TD
    MI["Model Implementation"]
    MI --> |"Optional optimization"| FM["Fused Modules"]
    
    FM --> FAM["Fused Attention Module\n(fused_attn_module_type)"]
    FM --> FMLP["Fused MLP Module\n(fused_mlp_module_type)"]
    
    FAM --> |"Example"| FLAM["FusedLlamaAttentionForQuantizedModel"]
    FMLP --> |"Example"| FLMM["FusedLlamaMLPForQuantizedModel"]
    
    FAM --> |"Example"| FGJAM["FusedGPTJAttentionForQuantizedModel"]
```

Sources: [auto_gptq/modeling/llama.py:7-12](), [auto_gptq/modeling/llama.py:28-29](), [auto_gptq/modeling/gptj.py:1-1](), [auto_gptq/modeling/gptj.py:16-16]()

## Special Case: MiniCPM3

Some models have unique architectures that require specialized implementations. For instance, the MiniCPM3 model has a more complex attention structure:

```python
class MiniCPM3GPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "MiniCPM3DecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = [
        "model.embed_tokens",
    ]
    inside_layer_modules = [
        ["self_attn.q_a_proj","self_attn.kv_a_proj_with_mqa"],
        ["self_attn.q_b_proj","self_attn.kv_b_proj"],
        ["self_attn.o_proj"],
        ["mlp.gate_proj","mlp.up_proj"],
        ["mlp.down_proj"],
    ]
```

This example shows how the framework is flexible enough to accommodate more complex attention mechanisms.

Sources: [auto_gptq/modeling/minicpm3.py:1-15]()

## Integration with AutoGPTQForCausalLM

All model implementations are integrated with the `AutoGPTQForCausalLM` class, which acts as a factory for selecting the appropriate implementation based on the model type. The relationship is managed through `GPTQ_CAUSAL_LM_MODEL_MAP` which maps model types to their implementation classes.

```mermaid
flowchart TD
    AGQ["AutoGPTQForCausalLM"]
    AGQ --> |"contains"| GMAP["GPTQ_CAUSAL_LM_MODEL_MAP"]
    GMAP --> |"maps model types to"| IMPL["Model Implementation Classes"]
    
    User["User Code"] --> |"from_pretrained(model_name)"| AGQ
    AGQ --> |"detects model type"| MT["Model Type Detection"]
    MT --> |"selects implementation"| IMPL
    IMPL --> |"instantiates"| Instance["Model Instance"]
```

Sources: [auto_gptq/modeling/__init__.py:2-2]()

## Adding New Model Support

To add support for a new model architecture:

1. Create a new class that inherits from `BaseGPTQForCausalLM`
2. Define the required attributes (`layer_type`, `layers_block_name`, etc.)
3. Optionally implement fused attention and MLP modules if needed
4. Add the model type to `SUPPORTED_MODELS` in `_const.py`
5. Update the `GPTQ_CAUSAL_LM_MODEL_MAP` to include the new model type and implementation class

This process allows AutoGPTQ to continuously expand support for new model architectures as they are developed.

Sources: [auto_gptq/modeling/_const.py:9-49](), [auto_gptq/modeling/__init__.py:1-29]()

## Transformers Version Dependencies

Support for certain models depends on the installed version of the Transformers library:

```python
if compare_transformers_version("v4.28.0", op="ge"):
    SUPPORTED_MODELS.append("llama")
if compare_transformers_version("v4.30.0", op="ge"):
    SUPPORTED_MODELS.append("longllama")
if compare_transformers_version("v4.33.0", op="ge"):
    SUPPORTED_MODELS.append("falcon")
```

This conditional inclusion ensures compatibility with the available model implementations in the underlying Transformers library.

Sources: [auto_gptq/modeling/_const.py:30-49]()

---

