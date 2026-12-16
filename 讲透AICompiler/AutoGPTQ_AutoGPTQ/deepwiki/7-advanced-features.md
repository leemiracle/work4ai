<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 7 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/fused_gptj_attn.py](auto_gptq/nn_modules/fused_gptj_attn.py)
- [auto_gptq/nn_modules/fused_llama_attn.py](auto_gptq/nn_modules/fused_llama_attn.py)
- [auto_gptq/nn_modules/qlinear/qlinear_hpu.py](auto_gptq/nn_modules/qlinear/qlinear_hpu.py)
- [auto_gptq/nn_modules/qlinear/qlinear_qigen.py](auto_gptq/nn_modules/qlinear/qlinear_qigen.py)
- [auto_gptq/utils/peft_utils.py](auto_gptq/utils/peft_utils.py)
- [tests/test_hpu_linear.py](tests/test_hpu_linear.py)

</details>



This document describes advanced features of AutoGPTQ that extend functionality beyond basic quantization and inference. These features enable integrating quantized models with fine-tuning frameworks, optimizing attention operations, and utilizing specialized hardware backends. For basic quantization and inference, see [Usage Guide](#6).

## PEFT Integration

AutoGPTQ provides robust integration with Parameter-Efficient Fine-Tuning (PEFT) techniques, allowing you to fine-tune quantized models efficiently without full retraining.

```mermaid
flowchart LR
    subgraph "PEFT Integration Flow"
        QM["Quantized Model"] --> GPEFT["get_gptq_peft_model()"]
        PEFTC["PEFT Config<br>(LoRA/AdaLoRA)"] --> GPEFT
        GPEFT --> PEFTM["PEFT-enabled<br>Quantized Model"]
        PEFTM --> FT["Fine-Tuning"]
        PEFTM --> Inf["Inference"]
        
        subgraph "Config Types"
            GLC["GPTQLoraConfig"] -.-> PEFTC
            GAC["GPTQAdaLoraConfig"] -.-> PEFTC
        end
        
        subgraph "Model Types"
            GLM["GPTQLoraModel"] -.-> PEFTM
            GAM["GPTQAdaLoraModel"] -.-> PEFTM
        end
    end

    classDef main fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class QM,GPEFT,PEFTM,FT,Inf main
```

### LoRA and AdaLoRA Integration

PEFT techniques like LoRA (Low-Rank Adaptation) and AdaLoRA (Adaptive Low-Rank Adaptation) add trainable parameters to frozen quantized models, enabling efficient adaptation to new tasks with minimal memory overhead.

The PEFT integration in AutoGPTQ includes:

1. **Custom LoRA classes for quantized models:**
   - `GPTQLoraConfig` - Extended LoRA configuration for GPTQ models
   - `GPTQLoraModel` - Implementation of LoRA for GPTQ models
   - `GPTQLoraLinear` - Special LoRA layer for quantized linear layers

2. **Custom AdaLoRA classes for quantized models:**
   - `GPTQAdaLoraConfig` - Extended AdaLoRA configuration for GPTQ models
   - `GPTQAdaLoraModel` - Implementation of AdaLoRA for GPTQ models
   - `GPTQSVDLinear` - Special SVD-based layer for quantized linear layers

3. **Utility functions:**
   - `find_all_linear_names` - Automatically identifies linear layers in the model
   - `get_gptq_peft_model` - Main function to add PEFT adapters to quantized models

### Using PEFT with AutoGPTQ Models

```mermaid
sequenceDiagram
    participant User
    participant GPEFTM["get_gptq_peft_model()"]
    participant HijackPeft["hijack_peft_mappings()"]
    participant PEFT["PEFT Library"]
    participant QModel["Quantized Model"]
    
    User->>GPEFTM: Call with model and config
    GPEFTM->>HijackPeft: Register GPTQ PEFT classes
    activate HijackPeft
    GPEFTM->>PEFT: Create PEFT model
    PEFT->>QModel: Replace linear layers
    QModel-->>PEFT: Return adapted model
    PEFT-->>GPEFTM: Return PEFT model
    HijackPeft-->>GPEFTM: Restore original mappings
    deactivate HijackPeft
    GPEFTM-->>User: Return PEFT-enabled model
```

To use PEFT with a quantized model, you would:

1. Create a PEFT configuration (LoRA or AdaLoRA)
2. Use `get_gptq_peft_model()` to wrap your quantized model with PEFT adapters
3. Train the resulting model, which will only update the PEFT parameters

Example usage pattern:

```python
# Create LoRA config
lora_config = GPTQLoraConfig(
    r=8,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
)

# Get PEFT model
peft_model = get_gptq_peft_model(
    model=quantized_model,
    peft_config=lora_config,
    train_mode=True
)

# Train the model
# Only the LoRA parameters will be updated
```

Note that PEFT integration with quantized models has some limitations:
- Merging adapters into the base model is not supported
- When using fused attention, adapter configuration requires special handling

Sources: [auto_gptq/utils/peft_utils.py:43-432]()

## Fused Attention Modules

Fused attention modules optimize transformer models by combining multiple projection operations (query, key, value) into a single operation, reducing memory access and improving efficiency.

```mermaid
flowchart TD
    subgraph "Standard Attention"
        direction LR
        H1["Hidden States"] --> Q1["Q Projection"]
        H1 --> K1["K Projection"]
        H1 --> V1["V Projection"]
        Q1 --> QKV1["QKV Attention<br>Computation"]
        K1 --> QKV1
        V1 --> QKV1
        QKV1 --> O1["Output Projection"]
        O1 --> Out1["Output"]
    end
    
    subgraph "Fused Attention"
        direction LR
        H2["Hidden States"] --> QKV2["Fused QKV<br>Projection"]
        QKV2 --> Split["Split Q,K,V"]
        Split --> Attn["Attention<br>Computation"]
        Attn --> O2["Output Projection"]
        O2 --> Out2["Output"]
    end
```

AutoGPTQ provides fused attention implementations for various model architectures:

### Llama Fused Attention

The `FusedLlamaAttentionForQuantizedModel` class optimizes Llama-style attention by:

1. Combining the Q, K, V projections into a single operation
2. Handling rotary position embeddings 
3. Supporting memory-efficient operations via PyTorch 2.0's `scaled_dot_product_attention`

```mermaid
flowchart TD
    subgraph "Llama Fused Attention Process"
        direction TB
        HS["Hidden States"] --> QKVP["Fused QKV Projection"]
        QKVP --> Split["Split into Q,K,V"]
        Split --> |"Query"| RoPE["Apply Rotary<br>Position Embeddings"]
        Split --> |"Key"| RoPE
        Split --> |"Value"| VA["Value States"]
        RoPE --> SDPA["Scaled Dot-Product<br>Attention"]
        VA --> SDPA
        SDPA --> OP["Output Projection"]
        OP --> Out["Output States"]
    end
```

The fused attention can be injected into a model using the `inject_to_model` static method:

```python
FusedLlamaAttentionForQuantizedModel.inject_to_model(
    model,
    use_triton=False,
    disable_exllama=True
)
```

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:15-233]()

### GPT-J Fused Attention

The `FusedGPTJAttentionForQuantizedModel` class provides similar optimizations for GPT-J models:

1. Fused QKV projection
2. Custom attention pattern with causal masking
3. Support for rotary embeddings in GPT-J style

```mermaid
flowchart TD
    subgraph "GPT-J Fused Attention Process"
        direction TB
        HS["Hidden States"] --> QKVP["Fused QKV Projection"]
        QKVP --> Split["_split_heads()"]
        Split --> Rotary["Apply Rotary<br>Embeddings"]
        Rotary --> |"if PyTorch>=2.0"| SDPA["scaled_dot_product_attention()"]
        Rotary --> |"if PyTorch<2.0"| CAtn["Custom _attn() Implementation"]
        SDPA --> Merge["_merge_heads()"]
        CAtn --> Merge
        Merge --> OP["Output Projection"]
        OP --> RD["Residual Dropout"]
        RD --> Out["Output"]
    end
```

Sources: [auto_gptq/nn_modules/fused_gptj_attn.py:47-313]()

### Injecting Fused Attention

Both fused attention implementations use a consistent pattern for injection:

1. Find attention modules in the model
2. Extract and combine the Q, K, V projection weights and parameters
3. Create a fused quantized linear layer for QKV projection
4. Replace the original attention module with the fused version

Important considerations when using fused attention:
- Act-order quantization (`desc_act=True`) is generally incompatible with Exllama backend for fused attention
- Fused attention injection must be consistent between training and inference when using PEFT

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:137-231](), [auto_gptq/nn_modules/fused_gptj_attn.py:228-311]()

## Specialized Backends

AutoGPTQ supports specialized computation backends beyond the standard CUDA implementation, allowing optimized performance on various hardware platforms.

### QiGen Backend

QiGen (Quantized Inference Generator) is a specialized backend for efficient quantized matrix multiplication operations. It focuses on optimizing memory usage and computation for inference.

```mermaid
flowchart TD
    subgraph "QiGen Backend Architecture"
        direction TB
        Input["Input Tensor"] --> Reduce["compute_reductions()"]
        Reduce --> |"Group Sums"| QMM["QiGen Forward Operation"]
        QW["Quantized Weights"] --> QMM
        S["Scales"] --> QMM
        Z["Zeros"] --> QMM
        QMM --> Result["Output Tensor"]
    end
```

Key features of the QiGen backend:

1. **Memory optimization** - Uses mathematical optimization (GEKKO solver) to find optimal blocking parameters:
   - `mem_model()` determines optimal memory parameters (`mb` and `tb`)
   - Supports 2-bit, 3-bit, and 4-bit quantization

2. **Specialized kernels** for different bit widths and group sizes:
   - `forward4()` and `forward_gs4()` for 4-bit computation
   - `forward2()` and `forward_gs2()` for 2-bit computation
   - `forward3()` and `forward_gs3()` for 3-bit computation

The QiGen backend is selected using the `dynamically_import_QuantLinear` utility with parameter `use_qigen=True`.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_qigen.py:22-377]()

### HPU Backend

HPU (Habana Processor Unit) backend enables running quantized models on Habana Gaudi processors, optimized for AI workloads.

```mermaid
flowchart TD
    subgraph "HPU Backend Flow"
        direction TB
        Input["Input Tensor"] --> Reshape["Reshape Input"]
        QW["Packed Quantized<br>Weights"] --> Convert["convert_from_uint4()"]
        S["Scales"] --> Convert
        Z["Packed Zeros"] --> Convert
        Convert --> |"Unpacked Weights"| MM["Matrix Multiplication"]
        Reshape --> MM
        MM --> AddBias["Add Bias (if present)"]
        AddBias --> Result["Output Tensor"]
    end
```

Key components of the HPU backend:

1. **Data format handling:**
   - `pack_tensor()` for packing quantized weights
   - `unpack_weight_from_cuda_old_format()` and `unpack_zeros_from_cuda_old_format()` for format conversion
   
2. **HPU-specific operations:**
   - `convert_from_uint4()` - HPU operation that efficiently unpacks and dequantizes weights
   - Operations specifically optimized for Habana Gaudi hardware

3. **Initialization flow:**
   - `post_init()` and `_preprocessing()` for preparing quantized weights in the format required by HPU

The HPU backend currently supports 4-bit quantization and is selected when running on Habana hardware.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_hpu.py:24-161]()

## Comprehensive Backend Selection

The AutoGPTQ system uses a dynamic backend selection mechanism that chooses the most appropriate implementation based on hardware availability, quantization parameters, and user preferences.

```mermaid
flowchart TD
    Start["Backend Selection"] --> HWCheck["Check Hardware"]
    HWCheck --> |"HPU Available"| HPUBackend["HPU Backend"]
    HWCheck --> |"CUDA Available"| ParamCheck["Check Parameters"]
    
    ParamCheck --> |"use_qigen=True"| QiGen["QiGen Backend"]
    ParamCheck --> |"use_triton=True"| Triton["Triton Backend"]
    ParamCheck --> |"!disable_exllamav2"| ExlV2["ExllamaV2 Backend"]
    ParamCheck --> |"!disable_exllama"| Exl["Exllama Backend"]
    ParamCheck --> |"use_marlin=True"| Marlin["Marlin Backend"]
    ParamCheck --> |"Default"| Cuda["CUDA Backend"]
    
    HPUBackend --> End["Selected Backend"]
    QiGen --> End
    Triton --> End
    ExlV2 --> End
    Exl --> End
    Marlin --> End
    Cuda --> End
```

Each backend provides the same interface through `QuantLinear` classes but with optimized implementations for specific hardware or scenarios. The selection process is handled by the `dynamically_import_QuantLinear()` utility function.

Sources: All files in the provided context, specifically the backend imports in [auto_gptq/utils/peft_utils.py:12-19]()

---

