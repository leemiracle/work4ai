<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 4 Model Support · fetched 2026-11-28 -->

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/models/intervenable_modelcard.py](pyvene/models/intervenable_modelcard.py)
- [pyvene/models/olmo2/__init__.py](pyvene/models/olmo2/__init__.py)
- [pyvene/models/olmo2/modelings_intervenable_olmo2.py](pyvene/models/olmo2/modelings_intervenable_olmo2.py)
- [pyvene/models/qwen3/__init__.py](pyvene/models/qwen3/__init__.py)
- [pyvene/models/qwen3/modelings_intervenable_qwen3.py](pyvene/models/qwen3/modelings_intervenable_qwen3.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the neural network architectures supported by PyVene for intervention. PyVene enables intervention across a diverse range of model architectures through a flexible mapping system that translates abstract intervention points to specific model components. This page explains how model support is implemented, which architectures are currently supported, and how to use them with PyVene's intervention framework.

For information about how to configure interventions, see [Configuration](#2.2).

## Architecture Overview

PyVene's model support system is designed to provide a consistent interface for performing interventions across different model architectures. The system uses a mapping mechanism that translates abstract representations of intervention points (like "block_output" or "mlp_activation") to specific module paths in each model architecture.

```mermaid
graph TD
    A["PyTorch Model"] --> B["IntervenableModel"]
    C["IntervenableConfig"] --> B
    
    subgraph "Model Type Detection"
        B --> D["type_to_module_mapping"]
        B --> E["type_to_dimension_mapping"]
    end
    
    D --> F["Model-Specific Mappings"]
    E --> G["Model-Specific Dimensions"]
    
    F --> H["Concrete Module Paths"]
    G --> I["Activation Dimensions"]
    
    H --> J["Intervention Hooks"]
    I --> K["Intervention Parameters"]
    
    style B fill:#ddd,stroke:#333,stroke-width:2px
    style D fill:#ddd,stroke:#333,stroke-width:2px
    style E fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: PyVene Model Support Architecture**

Sources: [pyvene/models/intervenable_modelcard.py:47-81](), [pyvene/models/intervenable_modelcard.py:86-120]()

The model support system consists of two primary components:

1. **Module Mapping**: Maps abstract intervention points to concrete model module paths
2. **Dimension Mapping**: Provides dimension information for activations at intervention points

When wrapping a model with `IntervenableModel`, PyVene detects the model type and applies the appropriate mappings, allowing the intervention framework to interact with the model's internal components consistently.

## Supported Model Architectures

PyVene supports a wide range of model architectures, primarily focusing on transformer-based models but also including other architectures such as MLPs and GRUs.

```mermaid
graph TD
    A["PyVene Model Support"] --> B["Language Models"]
    A --> C["Vision-Language Models"]
    A --> D["Specialized Models"]
    
    B --> E["GPT Family"]
    B --> F["LLaMA Family"]
    B --> G["Other LLMs"]
    
    E --> E1["GPT-2"]
    E --> E2["GPT-Neo"]
    E --> E3["GPT-NeoX"]
    
    F --> F1["LLaMA"]
    F --> F2["LLaVA"]
    
    G --> G1["Mistral"]
    G --> G2["Gemma/Gemma2"]
    G --> G3["OLMo"]
    G --> G4["Qwen2"]
    
    C --> C1["BLIP"]
    C --> C2["BLIP-ITM"]
    
    D --> D1["ESM (Protein)"]
    D --> D2["MLP"]
    D --> D3["GRU"]
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: Supported Model Architectures**

Sources: [pyvene/models/intervenable_modelcard.py:1-17](), [pyvene/models/intervenable_modelcard.py:47-81]()

The following table provides details on the supported model architectures:

| Model Family | Variants | Description | Helper Function |
|--------------|----------|-------------|----------------|
| GPT-2 | GPT2Model, GPT2LMHeadModel, GPT2ForSequenceClassification | OpenAI's GPT-2 transformer models | `create_gpt2` |
| LLaMA | LlamaModel, LlamaForCausalLM, LlamaForSequenceClassification | Meta's LLaMA models | `create_llama` |
| Mistral | MistralModel, MistralForCausalLM | Mistral AI's language models | None provided |
| Gemma | GemmaModel, GemmaForCausalLM, GemmaForSequenceClassification | Google's Gemma models | None provided |
| Gemma2 | Gemma2Model, Gemma2ForCausalLM | Google's Gemma 2 models | None provided |
| GPT-Neo | GPTNeoModel, GPTNeoForCausalLM | EleutherAI's GPT-Neo models | `create_gpt_neo` |
| GPT-NeoX | GPTNeoXModel, GPTNeoXForCausalLM | EleutherAI's GPT-NeoX models | `create_gpt_neox` |
| OLMo | OlmoModel, OlmoForCausalLM | AllenAI's OLMo models | `create_olmo` |
| Qwen2 | Qwen2Model, Qwen2ForCausalLM, Qwen2ForSequenceClassification | Qwen2 models | `create_qwen2` |
| BLIP | BlipForQuestionAnswering, BlipForImageTextRetrieval | Vision-language models | `create_blip`, `create_blip_itm` |
| ESM | EsmModel, EsmForMaskedLM | Protein language models | None provided |
| MLP | MLPModel, MLPForClassification | Simple multi-layer perceptron | `create_mlp_classifier` |
| GRU | GRUModel, GRULMHeadModel, GRUForClassification | Gated recurrent unit models | `create_gru`, `create_gru_lm`, `create_gru_classifier` |

Sources: [pyvene/models/intervenable_modelcard.py:47-81](), [pyvene/models/llama/modelings_intervenable_llama.py:74-92](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:62-76](), [pyvene/models/blip/modelings_intervenable_blip.py:102-112](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:67-77](), [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:67-75](), [pyvene/models/mlp/modelings_intervenable_mlp.py:38-50](), [pyvene/models/gru/modelings_intervenable_gru.py:72-110](), [pyvene/models/olmo/modelings_intervenable_olmo.py:75-93]()

## Mapping System

PyVene uses a dual mapping system to connect abstract intervention points to concrete model components:

```mermaid
graph LR
    A["Abstract Intervention Point"] --> B["type_to_module_mapping"]
    A --> C["type_to_dimension_mapping"]
    
    B --> D["Module Path Template"]
    B --> E["Hook Type"]
    B --> F["Optional Transform Function"]
    
    C --> G["Dimension Specification"]
    
    D --> H["Concrete Module Path"]
    
    subgraph "Example: 'block_output' in LLaMA"
        I["block_output"] --> J["layers[%s]"]
        I --> K["CONST_OUTPUT_HOOK"]
        J --> L["model.layers[3]"]
    end
    
    subgraph "Example: 'mlp_activation' in GPT-2"
        M["mlp_activation"] --> N["h[%s].mlp.act"]
        M --> O["CONST_OUTPUT_HOOK"]
        N --> P["transformer.h[2].mlp.act"]
    end
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
    style I fill:#ddd,stroke:#333,stroke-width:2px
    style M fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: PyVene Model Mapping System**

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:16-32](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-27](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:16-32]()

### Module Mapping

The `type_to_module_mapping` dictionary maps abstract intervention points to concrete module paths. Each mapping entry typically contains:

1. A template string for the module path (with `%s` placeholders for layer indices)
2. A hook type constant (input or output hook)
3. Optional transformation functions for processing activations

For example, in the LLaMA model:

```python
llama_type_to_module_mapping = {
    "block_input": ("layers[%s]", CONST_INPUT_HOOK),
    "block_output": ("layers[%s]", CONST_OUTPUT_HOOK),
    "mlp_activation": ("layers[%s].mlp.act_fn", CONST_OUTPUT_HOOK),
    # ...more mappings
}
```

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:16-32]()

### Dimension Mapping

The `type_to_dimension_mapping` dictionary provides dimension information for activations at each intervention point. This is used to configure the intervention parameters correctly:

```python
llama_type_to_dimension_mapping = {
    "n_head": ("num_attention_heads",),
    "block_input": ("hidden_size",),
    "mlp_activation": ("intermediate_size",),
    # ...more dimension mappings
}
```

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:35-53]()

## Common Intervention Points

Most transformer model architectures share a common set of intervention points. The table below lists these points and their descriptions:

| Intervention Point | Description | Typical Location |
|--------------------|-------------|-----------------|
| `block_input` | Input to a transformer block | Before the block's computation |
| `block_output` | Output from a transformer block | After the block's computation |
| `mlp_activation` | Activation of the MLP component | After the activation function in the MLP |
| `mlp_input` | Input to the MLP component | Before the MLP's computation |
| `mlp_output` | Output from the MLP component | After the MLP's computation |
| `attention_value_output` | Output from the value projection | After the value projection |
| `attention_input` | Input to the attention mechanism | Before attention computation |
| `attention_output` | Output from the attention mechanism | After attention computation |
| `query_output` | Output from the query projection | After the query projection |
| `key_output` | Output from the key projection | After the key projection |
| `value_output` | Output from the value projection | After the value projection |
| `head_query_output` | Head-specific query outputs | After splitting by attention heads |
| `head_key_output` | Head-specific key outputs | After splitting by attention heads |
| `head_value_output` | Head-specific value outputs | After splitting by attention heads |
| `head_attention_value_output` | Head-specific attention value outputs | After splitting by attention heads |

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:16-32](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:12-27](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:16-32]()

## Model Creation Helper Functions

PyVene provides helper functions for easily creating and loading pretrained models for intervention. These functions typically:

1. Load the model configuration
2. Initialize the tokenizer
3. Load the pretrained model weights
4. Return the config, tokenizer, and model

For example, the `create_llama` function:

```python
def create_llama(name="sharpbai/alpaca-7b-merged", cache_dir=None, dtype=torch.bfloat16, config=None):
    """Creates a LLaMA Causal LM model, config, and tokenizer from the given name and revision"""
    from transformers import LlamaForCausalLM, LlamaTokenizer, LlamaConfig
    
    if config is None:
        config = LlamaConfig.from_pretrained(name, cache_dir=cache_dir)
        llama = LlamaForCausalLM.from_pretrained(
            name,
            config=config,
            cache_dir=cache_dir,
            torch_dtype=dtype,  # save memory
        )
        tokenizer = LlamaTokenizer.from_pretrained(name, cache_dir=cache_dir)
    else:
        llama = LlamaForCausalLM(config)
        tokenizer = LlamaTokenizer.from_pretrained(name, cache_dir=cache_dir)
    
    return config, tokenizer, llama
```

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:74-92]()

Similar helper functions exist for other model architectures. Here's a list of some available functions:

- `create_llama`: Creates a LLaMA model, config, and tokenizer
- `create_qwen2`: Creates a Qwen2 model, config, and tokenizer
- `create_gpt_neo`: Creates a GPT-Neo model, config, and tokenizer
- `create_gpt_neox`: Creates a GPT-NeoX model, config, and tokenizer
- `create_blip`: Creates a BLIP model, config, and processor
- `create_blip_itm`: Creates a BLIP-ITM model, config, and processor
- `create_mlp_classifier`: Creates an MLP classifier model, config, and tokenizer
- `create_gru`, `create_gru_lm`, `create_gru_classifier`: Creates GRU models
- `create_olmo`: Creates an OLMo model, config, and tokenizer

Sources: [pyvene/models/llama/modelings_intervenable_llama.py:74-92](), [pyvene/models/qwen2/modelings_intervenable_qwen2.py:62-76](), [pyvene/models/blip/modelings_intervenable_blip.py:102-112](), [pyvene/models/gpt_neo/modelings_intervenable_gpt_neo.py:67-77](), [pyvene/models/gpt_neox/modelings_intervenable_gpt_neox.py:67-75](), [pyvene/models/mlp/modelings_intervenable_mlp.py:38-50](), [pyvene/models/gru/modelings_intervenable_gru.py:72-110](), [pyvene/models/olmo/modelings_intervenable_olmo.py:75-93]()

## Extending Model Support

To add support for a new model architecture in PyVene, you need to create two mapping dictionaries:

1. A `type_to_module_mapping` dictionary mapping abstract intervention points to module paths
2. A `type_to_dimension_mapping` dictionary specifying dimensions for each intervention point

You also need to register these mappings in the main `type_to_module_mapping` and `type_to_dimension_mapping` dictionaries in `intervenable_modelcard.py`.

```mermaid
graph TD
    A["Create Model Mapping Files"] --> B["Define type_to_module_mapping"]
    A --> C["Define type_to_dimension_mapping"]
    
    B --> D["Register in intervenable_modelcard.py"]
    C --> D
    
    D --> E["Create Helper Function (Optional)"]
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
    style D fill:#ddd,stroke:#333,stroke-width:2px
```

**Diagram: Process for Adding New Model Support**

Sources: [pyvene/models/intervenable_modelcard.py:19-26](), [pyvene/models/intervenable_modelcard.py:47-81](), [pyvene/models/intervenable_modelcard.py:86-120]()

The comments in `intervenable_modelcard.py` provide guidance for this process:

```
Below are functions that you need to modify if you add
a new model arch type in this library.

We put them in front so it is easier to keep track of
things that need to be changed.
```

Sources: [pyvene/models/intervenable_modelcard.py:19-26]()

## Usage Example

To use a supported model with PyVene, you typically:

1. Create or load a model using a helper function
2. Wrap it with `IntervenableModel`
3. Configure intervention points using `IntervenableConfig`
4. Perform interventions

Here's a basic example:

```python
from pyvene.models.llama.modelings_intervenable_llama import create_llama
from pyvene.intervention import IntervenableModel, IntervenableConfig, RepresentationConfig

# Create a LLaMA model
config, tokenizer, model = create_llama("sharpbai/alpaca-7b-merged")

# Configure intervention points
intervenable_config = IntervenableConfig(
    representations=[
        RepresentationConfig(
            module_name="block_output",
            layer_num=5
        )
    ]
)

# Wrap the model
intervenable_model = IntervenableModel(model, intervenable_config)

# Now you can use the model with interventions
```

## Conclusion

PyVene provides extensive support for intervening in a variety of neural network architectures. The flexible mapping system allows for a consistent interface across different model architectures, making it easy to apply the same intervention techniques to different models. The supported architectures range from popular language models like GPT-2 and LLaMA to specialized models like ESM for protein sequences and BLIP for vision-language tasks.

For more information on how to configure and perform interventions, see [Intervention Process](#2.3) and [Intervention Types](#3).

---

