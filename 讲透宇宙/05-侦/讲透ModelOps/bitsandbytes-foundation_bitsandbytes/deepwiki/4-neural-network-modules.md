<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 4 Neural Network Modules · fetched 2026-11-28 -->

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [tests/test_modules.py](tests/test_modules.py)

</details>



This page provides an overview of the quantized `torch.nn.Module` implementations in bitsandbytes. These modules extend PyTorch's standard linear and embedding layers with 8-bit and 4-bit quantization, offering memory-efficient alternatives without requiring manual quantization code. Quantization occurs automatically during device transfer (e.g., `.cuda()` or `.to(device)`), enabling seamless integration into existing PyTorch models.

The module hierarchy is organized around two custom parameter classes (`Params4bit` and `Int8Params`) that encapsulate quantization state and trigger lazy quantization on device transfer. All quantized modules inherit from standard PyTorch base classes (`torch.nn.Linear`, `torch.nn.Embedding`, `torch.nn.Parameter`) to maintain API compatibility.

For detailed documentation, see the child pages below:
- **Page 4.1**: [4-bit Quantized Layers](#4.1) — Document Linear4bit, LinearFP4, LinearNF4, and 4-bit Embedding layers including QLoRA support
- **Page 4.2**: [8-bit Quantized Layers](#4.2) — Document Linear8bitLt and Embedding8bit layers including LLM.int8() implementation
- **Page 4.3**: [Custom Parameter Types](#4.3) — Explain Params4bit and Int8Params custom parameter classes and their lazy quantization behavior
- **Page 4.4**: [CPU Optimizations and Special Cases](#4.4) — Document CPU-specific optimizations including AVX512-BF16 support and weight repacking
- **Page 4.5**: [Parametrization Utilities](#4.5) — Document bitsandbytes/nn/parametrize.py replacement/parametrization helpers for swapping layers into existing models, and their tests

For the underlying quantization primitives, see Page 3 (Core Quantization System).

Sources: [bitsandbytes/nn/modules.py:27-933](), [bitsandbytes/nn/__init__.py:5-19]()

## Module Class Hierarchy

**Class Inheritance and Composition Diagram**

```mermaid
graph TB
    subgraph "PyTorchBaseClasses"
        TorchLinear["torch.nn.Linear"]
        TorchEmbedding["torch.nn.Embedding"]
        TorchParameter["torch.nn.Parameter"]
    end

    subgraph "CustomParameterTypes"
        Int8Params["Int8Params<br/>(lines 637-727)<br/>CB: int8 weights<br/>SCB: scaling factors"]
        Params4bit["Params4bit<br/>(lines 212-403)<br/>data: uint8 quantized<br/>quant_state: QuantState"]
    end

    subgraph "LinearLayerModules"
        Linear8bitLt["Linear8bitLt<br/>(lines 935-1114)<br/>weight: Int8Params<br/>state: MatmulLtState"]
        Linear4bit["Linear4bit<br/>(lines 422-556)<br/>weight: Params4bit<br/>quant_storage: torch.uint8"]
        LinearFP4["LinearFP4<br/>(lines 558-592)<br/>quant_type='fp4'"]
        LinearNF4["LinearNF4<br/>(lines 594-635)<br/>quant_type='nf4'"]
    end

    subgraph "EmbeddingLayerModules"
        StableEmbedding["StableEmbedding<br/>(lines 27-131)<br/>+ LayerNorm"]
        Embedding["Embedding<br/>(lines 133-210)<br/>32-bit optim states"]
        Embedding8bit["Embedding8bit<br/>(lines 750-795)<br/>weight: Int8Params"]
        Embedding4bit["Embedding4bit<br/>(lines 797-895)<br/>weight: Params4bit"]
        EmbeddingFP4["EmbeddingFP4<br/>(lines 897-914)<br/>quant_type='fp4'"]
        EmbeddingNF4["EmbeddingNF4<br/>(lines 916-933)<br/>quant_type='nf4'"]
    end

    TorchLinear -.->|"inherits"| Linear8bitLt
    TorchLinear -.->|"inherits"| Linear4bit
    Linear4bit -.->|"inherits"| LinearFP4
    Linear4bit -.->|"inherits"| LinearNF4
    
    TorchEmbedding -.->|"inherits"| StableEmbedding
    TorchEmbedding -.->|"inherits"| Embedding
    TorchEmbedding -.->|"inherits"| Embedding8bit
    TorchEmbedding -.->|"inherits"| Embedding4bit
    Embedding4bit -.->|"inherits"| EmbeddingFP4
    Embedding4bit -.->|"inherits"| EmbeddingNF4
    
    TorchParameter -.->|"extends"| Int8Params
    TorchParameter -.->|"extends"| Params4bit
    
    Linear8bitLt -->|"self.weight:"| Int8Params
    Linear4bit -->|"self.weight:"| Params4bit
    Embedding8bit -->|"self.weight:"| Int8Params
    Embedding4bit -->|"self.weight:"| Params4bit
```

This hierarchy shows how bitsandbytes modules extend PyTorch base classes while composing custom parameter types. The parameter classes (`Int8Params`, `Params4bit`) handle quantization storage and state management, while the module classes (`Linear8bitLt`, `Linear4bit`, etc.) implement forward passes using quantized weights. All modules maintain compatibility with PyTorch's serialization (`state_dict()`) and device transfer (`.to()`) APIs.

Sources: [bitsandbytes/nn/modules.py:27-933](), [bitsandbytes/nn/__init__.py:5-19]()

---

## 4.1. 4-bit Quantized Layers

Bitsandbytes provides several 4-bit quantized layers including `Linear4bit`, `LinearFP4`, `LinearNF4`, and 4-bit embedding layers (`Embedding4bit`, `EmbeddingFP4`, `EmbeddingNF4`). These layers leverage blockwise 4-bit quantization and support QLoRA workflows where weights are frozen in 4-bit format while low-rank adapters are trained in full precision.

For complete details on 4-bit layer implementations, supported formats (FP4 and Normalized Float 4-bit NF4), and QLoRA integration, see [4-bit Quantized Layers](#4.1).

Sources: [bitsandbytes/nn/modules.py:422-635](), [bitsandbytes/nn/modules.py:797-933]()

---

## 4.2. 8-bit Quantized Layers

The 8-bit quantized layers, primarily `Linear8bitLt` and `Embedding8bit`, implement the `LLM.int8()` algorithm. `Linear8bitLt` provides mixed-precision matrix multiplication where high-magnitude outliers are handled in 16-bit precision while the bulk of weights are quantized to 8-bit vectorwise format.

For complete details on `Linear8bitLt`, outlier thresholds, mixed-precision training support via `has_fp16_weights`, and 8-bit embeddings, see [8-bit Quantized Layers](#4.2).

Sources: [bitsandbytes/nn/modules.py:750-795](), [bitsandbytes/nn/modules.py:935-1114]()

---

## 4.3. Custom Parameter Types

Underpinning the quantized modules are custom `torch.nn.Parameter` subclasses: `Params4bit` for 4-bit blockwise quantized parameters and `Int8Params` for 8-bit vectorwise parameters. These classes encapsulate quantization metadata (`QuantState`, scaling factors) and implement lazy quantization upon device transfer (e.g. `.to(device)`).

For detailed explanations of lazy quantization behavior, internal storage attributes (`CB`, `SCB`, `quant_state`), and serialization handling, see [Custom Parameter Types](#4.3).

Sources: [bitsandbytes/nn/modules.py:212-403](), [bitsandbytes/nn/modules.py:637-727]()

---

## 4.4. CPU Optimizations and Special Cases

Bitsandbytes includes specialized CPU execution paths and weight repacking routines to support quantized inference on CPUs, including AVX512-BF16 acceleration and backend-specific conversion utilities.

For documentation on CPU-specific optimizations, AVX512-BF16 support, and weight repacking functions like `_convert_weight_packed_for_cpu()`, see [CPU Optimizations and Special Cases](#4.4).

Sources: [bitsandbytes/nn/modules.py:14-19](), [bitsandbytes/nn/modules.py:531-538]()

---

## 4.5. Parametrization Utilities

To facilitate swapping standard layers in existing PyTorch models with bitsandbytes quantized equivalents without manual module rewriting, bitsandbytes provides helper utilities in `bitsandbytes/nn/parametrize.py` alongside dedicated test suites.

For details on replacement and parametrization helpers for model conversion, see [Parametrization Utilities](#4.5).

Sources: [bitsandbytes/nn/__init__.py:5-19]()

---

