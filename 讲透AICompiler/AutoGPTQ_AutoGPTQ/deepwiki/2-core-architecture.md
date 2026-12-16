<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/_base.py](auto_gptq/modeling/_base.py)
- [auto_gptq/modeling/_utils.py](auto_gptq/modeling/_utils.py)
- [auto_gptq/modeling/auto.py](auto_gptq/modeling/auto.py)
- [auto_gptq/modeling/baichuan.py](auto_gptq/modeling/baichuan.py)

</details>



This page documents the fundamental architecture of AutoGPTQ, explaining the core components that enable efficient quantization and inference of large language models. It covers the central classes, their relationships, and the key processes that make up the system's foundation.

For information about specific model implementations, see [Model Implementations](#3). For details on quantized linear layers and their backends, see [Quantized Linear Layers](#4).

## System Overview

AutoGPTQ is built around a hierarchical architecture that separates model-agnostic quantization logic from model-specific implementations. The system uses a factory pattern to dynamically select the appropriate model implementation based on architecture type.

```mermaid
classDiagram
    class BaseGPTQForCausalLM {
        +quantize(examples)
        +save_quantized()
        +from_pretrained()
        +from_quantized()
        +forward()
        +generate()
    }
    
    class AutoGPTQForCausalLM {
        +from_pretrained()
        +from_quantized()
        +GPTQ_CAUSAL_LM_MODEL_MAP
    }
    
    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
    BaseGPTQForCausalLM <|-- MistralGPTQForCausalLM
    BaseGPTQForCausalLM <|-- OtherModelImplementations
    
    AutoGPTQForCausalLM ..> GPTQ_CAUSAL_LM_MODEL_MAP: "uses"
    GPTQ_CAUSAL_LM_MODEL_MAP ..> BaseGPTQForCausalLM: "maps to implementations"
    
    class QuantLinear {
        +pack()
        +forward()
    }
    
    BaseGPTQForCausalLM ..> QuantLinear: "uses during quantization"
```

Sources:
- [auto_gptq/modeling/_base.py:90-419](auto_gptq/modeling/_base.py:90-419)
- [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66)
- [auto_gptq/modeling/auto.py:69-168](auto_gptq/modeling/auto.py:69-168)

## BaseGPTQForCausalLM

The `BaseGPTQForCausalLM` class is the cornerstone of the system, providing the fundamental functionality for model quantization, loading, and inference. It serves as a base class that all model-specific implementations inherit from.

```mermaid
flowchart TD
    subgraph "BaseGPTQForCausalLM Core Methods"
        A["from_pretrained()"] --> |"Load model"| B["quantize()"]
        B --> |"Apply GPTQ"| C["save_quantized()"]
        D["from_quantized()"] --> |"Load quantized model"| E["forward()/generate()"]
    end

    subgraph "Key Attributes"
        F["layer_type"] 
        G["layers_block_name"]
        H["outside_layer_modules"]
        I["inside_layer_modules"]
    end

    B --> J["find_layers()"]
    J --> K["GPTQ algorithm"]
    K --> L["pack_model()"]

    classDef method fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef attribute fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E method
    class F,G,H,I attribute
```

Sources:
- [auto_gptq/modeling/_base.py:90-169](auto_gptq/modeling/_base.py:90-169)
- [auto_gptq/modeling/_base.py:175-399](auto_gptq/modeling/_base.py:175-399)
- [auto_gptq/modeling/_base.py:502-588](auto_gptq/modeling/_base.py:502-588)
- [auto_gptq/modeling/_base.py:590-689](auto_gptq/modeling/_base.py:590-689)
- [auto_gptq/modeling/_base.py:691-778](auto_gptq/modeling/_base.py:691-778)

### Key Properties

The `BaseGPTQForCausalLM` class defines several essential attributes that must be overridden by model-specific subclasses:

| Attribute | Purpose | Example Value |
|-----------|---------|---------------|
| `layer_type` | The type of layer module for quantization | `"DecoderLayer"` |
| `layers_block_name` | Path to the module containing model layers | `"model.layers"` |
| `outside_layer_modules` | Modules that aren't quantized | `["model.embed_tokens", "model.norm"]` |
| `inside_layer_modules` | Grouped lists of module names to quantize | `[["self_attn.q_proj"], ["mlp.gate_proj"]]` |

Sources:
- [auto_gptq/modeling/_base.py:91-95](auto_gptq/modeling/_base.py:91-95)
- [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

### Loading and Initialization

The class provides two primary class methods for loading models:

1. `from_pretrained()` - Loads an unquantized model for subsequent quantization
2. `from_quantized()` - Loads an already quantized model for inference

The loading process involves:
- Getting the appropriate model configuration
- Ensuring compatibility with GPTQ
- Setting up device mapping for efficient memory usage
- Converting linear layers to quantized linear layers

Sources:
- [auto_gptq/modeling/_base.py:590-689](auto_gptq/modeling/_base.py:590-689)
- [auto_gptq/modeling/_base.py:691-778](auto_gptq/modeling/_base.py:691-778)

## Quantization Process

The quantization process is implemented in the `quantize()` method of `BaseGPTQForCausalLM`. This is the heart of AutoGPTQ's functionality, as it applies the GPTQ algorithm to transform a standard model into a quantized one.

```mermaid
flowchart TD
    A["quantize(examples)"] --> B["Prepare examples"]
    B --> C["Identify layers for quantization"]
    C --> D["Store layer inputs"]
    D --> E["Apply GPTQ to each layer"]
    
    subgraph "GPTQ Process"
        E --> F["Register forward hooks"]
        F --> G["Add batch data"]
        G --> H["Compute quantization parameters"]
        H --> I["fasterquant() - Calculate scales, zeros, group indices"]
    end
    
    I --> J["pack_model() - Replace linear with QuantLinear"]
    J --> K["Quantized Model"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H,I,J,K process
```

Sources:
- [auto_gptq/modeling/_base.py:175-399](auto_gptq/modeling/_base.py:175-399)
- [auto_gptq/modeling/_utils.py:257-324](auto_gptq/modeling/_utils.py:257-324)

### Key Steps

1. **Preparation**: The model is prepared for quantization by setting up hooks to capture layer inputs and outputs during forward passes.

2. **Layer Examination**: The system iterates through model layers, identifying which parts need to be quantized based on the `inside_layer_modules` attribute.

3. **Data Collection**: For each layer, calibration examples are processed to collect activation statistics, which are crucial for the GPTQ algorithm.

4. **Parameter Calculation**: The GPTQ algorithm calculates optimal quantization parameters (scales, zero points, and group indices) for each layer.

5. **Model Packing**: Finally, the `pack_model()` function replaces standard linear layers with their quantized equivalents and packs the quantization parameters into the model.

Sources:
- [auto_gptq/modeling/_base.py:175-277](auto_gptq/modeling/_base.py:175-277)
- [auto_gptq/modeling/_base.py:278-399](auto_gptq/modeling/_base.py:278-399)
- [auto_gptq/modeling/_utils.py:257-324](auto_gptq/modeling/_utils.py:257-324)

## AutoGPTQForCausalLM Factory

The `AutoGPTQForCausalLM` class implements a factory pattern that dynamically selects the appropriate model implementation based on the model architecture type. This allows the system to support a wide range of model architectures while maintaining a consistent API.

```mermaid
flowchart TD
    A["AutoGPTQForCausalLM.from_pretrained()"] --> B["Check model type"]
    B --> C["Lookup in GPTQ_CAUSAL_LM_MODEL_MAP"]
    C --> D["Call specific implementation"]
    
    E["AutoGPTQForCausalLM.from_quantized()"] --> F["Check model type"]
    F --> G["Lookup in GPTQ_CAUSAL_LM_MODEL_MAP"]
    G --> H["Call specific implementation"]
    
    subgraph "GPTQ_CAUSAL_LM_MODEL_MAP"
        I["llama: LlamaGPTQForCausalLM"]
        J["gpt2: GPT2GPTQForCausalLM"]
        K["mistral: MistralGPTQForCausalLM"]
        L["bloom: BloomGPTQForCausalLM"]
        M["Other implementations..."]
    end
    
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
```

Sources:
- [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66)
- [auto_gptq/modeling/auto.py:69-168](auto_gptq/modeling/auto.py:69-168)

### Model Type Mapping

The `GPTQ_CAUSAL_LM_MODEL_MAP` dictionary maps model types to their corresponding implementation classes:

```python
GPTQ_CAUSAL_LM_MODEL_MAP = {
    "bloom": BloomGPTQForCausalLM,
    "gpt_neox": GPTNeoXGPTQForCausalLM,
    "gptj": GPTJGPTQForCausalLM,
    "gpt2": GPT2GPTQForCausalLM,
    "llama": LlamaGPTQForCausalLM,
    "opt": OPTGPTQForCausalLM,
    # ... many more model types
}
```

Each model-specific class inherits from `BaseGPTQForCausalLM` and overrides the attributes needed to correctly identify and process that particular model architecture.

Sources:
- [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66)
- [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

### Factory Methods

The `AutoGPTQForCausalLM` class provides two main factory methods:

1. **from_pretrained()**: Takes a model name or path, loads the unquantized model, and prepares it for quantization.
2. **from_quantized()**: Takes a path to an already quantized model and loads it for inference.

Both methods:
1. Determine the model type from the configuration
2. Look up the appropriate implementation class in `GPTQ_CAUSAL_LM_MODEL_MAP`
3. Call the corresponding method on that class to handle the request

Sources:
- [auto_gptq/modeling/auto.py:77-93](auto_gptq/modeling/auto.py:77-93)
- [auto_gptq/modeling/auto.py:96-168](auto_gptq/modeling/auto.py:96-168)

## Model Initiation and Quantization Flow

The complete flow of loading, quantizing, and using a model involves multiple steps across different components of the system. The following diagram illustrates this process:

```mermaid
sequenceDiagram
    participant User
    participant AutoFactory as AutoGPTQForCausalLM
    participant ModelImpl as Model Implementation
    participant BaseGPTQ as BaseGPTQForCausalLM
    participant GPTQ as GPTQ Algorithm
    participant QL as QuantLinear Backends
    
    User->>AutoFactory: from_pretrained(model_name, config)
    AutoFactory->>AutoFactory: check_and_get_model_type()
    AutoFactory->>ModelImpl: from_pretrained()
    ModelImpl->>BaseGPTQ: from_pretrained()
    BaseGPTQ-->>User: Model ready for quantization
    
    User->>BaseGPTQ: quantize(examples)
    BaseGPTQ->>BaseGPTQ: prepare_examples_for_quantization()
    BaseGPTQ->>BaseGPTQ: find_layers()
    BaseGPTQ->>GPTQ: For each layer, create GPTQ instance
    BaseGPTQ->>BaseGPTQ: Register forward hooks
    BaseGPTQ->>GPTQ: add_batch() for each example
    GPTQ->>GPTQ: fasterquant() calculates quantization parameters
    BaseGPTQ->>BaseGPTQ: pack_model()
    BaseGPTQ->>QL: Create QuantLinear for each layer
    BaseGPTQ->>QL: pack() with quantization parameters
    BaseGPTQ-->>User: Quantized model
    
    User->>BaseGPTQ: save_quantized()
    BaseGPTQ-->>User: Saved model files
    
    User->>AutoFactory: from_quantized(model_path)
    AutoFactory->>AutoFactory: check_and_get_model_type()
    AutoFactory->>ModelImpl: from_quantized()
    ModelImpl->>BaseGPTQ: from_quantized()
    BaseGPTQ->>BaseGPTQ: Convert linear layers to QuantLinear
    BaseGPTQ->>BaseGPTQ: Load quantization parameters
    BaseGPTQ-->>User: Ready for inference
    
    User->>BaseGPTQ: generate()
    BaseGPTQ->>BaseGPTQ: forward()
    BaseGPTQ-->>User: Generated text
```

Sources:
- [auto_gptq/modeling/auto.py:77-93](auto_gptq/modeling/auto.py:77-93)
- [auto_gptq/modeling/auto.py:96-168](auto_gptq/modeling/auto.py:96-168)
- [auto_gptq/modeling/_base.py:175-399](auto_gptq/modeling/_base.py:175-399)
- [auto_gptq/modeling/_base.py:502-588](auto_gptq/modeling/_base.py:502-588)
- [auto_gptq/modeling/_base.py:412-419](auto_gptq/modeling/_base.py:412-419)

## Quantized Linear Layer Selection

A critical component of the AutoGPTQ system is the selection and initialization of the appropriate quantized linear layer implementation. The system supports multiple backends including CUDA, Triton, Exllama, Marlin, ExllamaV2, and QiGen.

```mermaid
flowchart TD
    A["dynamically_import_QuantLinear()"] --> B{"Select Backend"}
    
    B -->|use_triton=True| C["Triton Backend"]
    B -->|disable_exllama=False| D["Exllama Backend"]
    B -->|disable_exllamav2=False| E["ExllamaV2 Backend"]
    B -->|use_marlin=True| F["Marlin Backend"]
    B -->|use_qigen=True| G["QiGen Backend"]
    B -->|use_tritonv2=True| H["TritonV2 Backend"]
    B -->|None of the above| I["CUDA Backend"]
    
    C --> J["QuantLinear Implementation"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|"pack()"| K["Quantized Model"]
```

Sources:
- [auto_gptq/modeling/_utils.py:69-148](auto_gptq/modeling/_utils.py:69-148)
- [auto_gptq/modeling/_utils.py:257-324](auto_gptq/modeling/_utils.py:257-324)

### Backend Selection Logic

The `make_quant()` function in `_utils.py` handles the selection of the appropriate `QuantLinear` implementation based on parameters such as:

- `use_triton`: Whether to use the Triton backend
- `disable_exllama`: Whether to disable the Exllama backend
- `disable_exllamav2`: Whether to disable the ExllamaV2 backend
- `use_marlin`: Whether to use the Marlin backend
- `use_qigen`: Whether to use the QiGen backend
- `bits`: Quantization bit width (typically 2, 3, 4, or 8)
- `group_size`: Size of groups for quantization

The selected `QuantLinear` implementation is then used to replace standard linear layers in the model during the quantization process.

Sources:
- [auto_gptq/modeling/_utils.py:69-102](auto_gptq/modeling/_utils.py:69-102)
- [auto_gptq/modeling/_utils.py:103-148](auto_gptq/modeling/_utils.py:103-148)

## Summary

The core architecture of AutoGPTQ revolves around:

1. **BaseGPTQForCausalLM**: The foundational class that implements quantization and inference logic
2. **AutoGPTQForCausalLM**: A factory class that selects appropriate model implementations
3. **Model-specific implementations**: Classes that inherit from `BaseGPTQForCausalLM` and customize it for specific model architectures
4. **Quantized linear layers**: Various backend implementations that optimize inference for different hardware and scenarios
5. **GPTQ algorithm**: The quantization algorithm that determines optimal quantization parameters

This architecture enables AutoGPTQ to support a wide range of model architectures while providing efficient quantization and inference capabilities.

---

