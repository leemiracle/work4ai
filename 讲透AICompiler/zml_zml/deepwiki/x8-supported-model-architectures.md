<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page Supported Model Architectures · fetched 2026-11-17 -->

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llm/models/lfm2/model.zig](examples/llm/models/lfm2/model.zig)
- [examples/llm/models/llama/model.zig](examples/llm/models/llama/model.zig)
- [examples/llm/models/qwen3_5/model.zig](examples/llm/models/qwen3_5/model.zig)
- [examples/llm/models/qwen3_5_moe/inference.zig](examples/llm/models/qwen3_5_moe/inference.zig)
- [examples/llm/models/qwen3_5_moe/model.zig](examples/llm/models/qwen3_5_moe/model.zig)
- [examples/llm/models/qwen3_5_moe/session.zig](examples/llm/models/qwen3_5_moe/session.zig)
- [zml/BUILD.bazel](zml/BUILD.bazel)
- [zml/mlirx.zig](zml/mlirx.zig)
- [zml/moe/metal.zig](zml/moe/metal.zig)
- [zml/moe/moe.zig](zml/moe/moe.zig)
- [zml/moe/mosaic_tpu.zig](zml/moe/mosaic_tpu.zig)
- [zml/moe/triton.zig](zml/moe/triton.zig)
- [zml/moe/triton_kernels/triton_kernels.zig](zml/moe/triton_kernels/triton_kernels.zig)

</details>



ZML provides a high-performance framework for Large Language Model (LLM) inference supporting a diversity of architectures. This page details the supported LLM architectures—LLaMA, Qwen3.5, Qwen3.5-MoE, and LFM2—their configuration structures, distinctive model features (e.g., GatedDeltaNet, RoPE variants, ShortConv), and how auto-detection from `config.json` drives model instantiation.

---

## Model Auto-Detection and Initialization

ZML automatically detects the model architecture by inspecting the `model_type` field in the model’s `config.json`. This selection is crucial for instantiating the appropriate model-specific loading, compilation, and execution logic.

The detection mapping is implemented via the function `detectModelType` returning a `ModelType` enum [examples/llm/models.zig:14-31]().

| `model_type` in `config.json` | ZML Architecture       | Implementation Path                      |
|-------------------------------|------------------------|----------------------------------------|
| `llama`                       | LLaMA                  | `examples/llm/models/llama/`            |
| `qwen2` / `qwen2_5`           | Qwen 3.5               | `examples/llm/models/qwen3_5/`          |
| `qwen2_moe`                   | Qwen 3.5 MoE           | `examples/llm/models/qwen3_5_moe/`      |
| `lfm`                         | LFM2                   | `examples/llm/models/lfm2/`              |

The detected model is represented as a union type `LoadedModel` for polymorphic handling. The data flow from raw model files to device buffers is:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Repo["Model Repository (HF/Local)"]
        ConfigJSON["config.json"]
    end

    subgraph "Code Entity Space"
        detect["models.detectModelType"]
        LoadedModel["models.LoadedModel (Union)"]
        TensorStore["zml.io.TensorStore"]
        LoadBuffers["LoadedModel.loadBuffers"]
        DeviceBuffers["models.Buffers (Union)"]
        Loader["zml.io.Loader"]
    end

    Repo --> ConfigJSON
    ConfigJSON --> detect
    detect --> LoadedModel
    Repo --> TensorStore
    TensorStore --> LoadBuffers
    LoadedModel --> LoadBuffers
    LoadBuffers --> Loader
    Loader --> DeviceBuffers
```

This modular design isolates architecture-specific configuration parsing and buffer loading implementations, yet feeds into common runtime execution components.

Sources:  
[examples/llm/models.zig:14-31](), [examples/llm/models/llama/model.zig:35-97](), [examples/llm/models/qwen3_5/model.zig:51-109](), [examples/llm/models/qwen3_5_moe/model.zig:73-135]()

---

## Supported Architectures

### 1. LLaMA (v2/v3/v3.1)

ZML supports LLaMA mainline architectures, including RoPE variants and optional Gated Query Attention (GQA).

- **Configuration Structure:**  
  LLaMA config is encapsulated in `llama.Config`, which includes fields such as token IDs, dimensions, RoPE parameters, RMS norm epsilon, and flags for tied embeddings and HF RoPE implementation toggling [examples/llm/models/llama/model.zig:11-35]().
  
- **Key Features:**
  - **RoPE Variants:**  
    Supports classical and HuggingFace-style RoPE. The config field `rope_theta` defines base rotary frequency, while `rope_scaling` allows custom envelope scaling [examples/llm/models/llama/model.zig:19-27]().
    
  - **Tied Embeddings Support:**  
    Optional flag `tie_word_embeddings` selects if input and output embeddings are tied [examples/llm/models/llama/model.zig:23]().
    
  - **Attention Backends:**  
    Compatible with multiple attention implementations, selectable via `zml.attention.Backend` such as XLA native SDPA, FlashAttention-2, and FlashAttention-3 [examples/llm/models/llama/inference.zig:37-60]().

- **Data Flow for LLaMA:**

```mermaid
graph TD
    Config["LLaMA Config (llama.Config)"]
    LoadedModel["LoadedModel (llama.LoadedModel)"]
    BufferizedModel["Buffers (LLaMA)"]
    Inference["inference.CompiledModel"]
    AttentionBackend["zml.attention.Backend"]
    Execution["KernelRunner"]

    Config --> LoadedModel
    LoadedModel --> BufferizedModel
    BufferizedModel --> Inference
    Inference --> AttentionBackend
    AttentionBackend --> Execution
```

Sources:  
[examples/llm/models/llama/model.zig:11-35](), [examples/llm/models/llama/inference.zig:20-60]()

---

### 2. Qwen 3.5 / Qwen 3.5 MoE

Qwen 3.5 introduces hybrid layer types mixing full self-attention and linear attention, with MoE variants deploying expert routers and fused kernels for acceleration.

- **Configuration Structure:**  
  Configuration is modeled in `qwen3_5.Config` and `qwen3_5_moe.Config` (both share `TextConfig`), describing:
  - Number of layers, hidden size, heads, maximum position embeddings
  - `layer_types` as arrays signaling if a layer uses full or linear attention
  - RoPE parameters, including multi-section RoPE arrays and partial rotary factors [examples/llm/models/qwen3_5/model.zig:11-46](), [examples/llm/models/qwen3_5_moe/model.zig:11-36]()

- **Key Features:**
  - **Layer Heterogeneity:**  
    Supports the enum `LayerType` with `full_attention` (standard transformer) and `linear_attention` (GatedDeltaNet) types [examples/llm/models/qwen3_5/model.zig:36-39]().
  
  - **GatedDeltaNet:**  
    A linear attention mechanism implemented as a variant layer to improve efficiency.
  
  - **MoE Support:**  
    Qwen 3.5 MoE extends Qwen 3.5 by adding Mixture of Experts layers with gating and routing. The system uses `zml.moe` infrastructure for fused kernels and routing operations [examples/llm/models/qwen3_5_moe/inference.zig:10-75]().
  
  - **Multi-section RoPE Parameters:**  
    Complex RoPE parameters supporting up to 3-section partitioning and partial rotary scaling factors [examples/llm/models/qwen3_5/model.zig:41-48]().

- **MoE Backend Selection:**  
  The `zml.moe.Backend.auto` function automatically picks the MoE backend implementation depending on the platform and quantization scheme (e.g., CUDA selects between `triton_mxfp4`, `cute_mxfp4`, or `flashinfer_cutlass`) [zml/moe/moe.zig:55-100]().

- **MoE Dispatch Pipeline Diagram:**

```mermaid
graph TD
    Prompt["Input Tokens"]
    TokenEmbedding["model.EmbedTokens"]
    LayerTypeCheck["LayerType (full vs linear)"]
    FullAttnLayer["TransformerLayer.forwardSelfAttn"]
    LinearAttnLayer["TransformerLayer.forwardLinearAttn (GatedDeltaNet)"]
    MoeRouter["zml.moe.forwardMoe"]
    MoeBackendAuto["zml.moe.Backend.auto"]
    MoEImpl["MoE Backend Implementation (Triton / Mosaic TPU / Metal / Fly)"]

    Prompt --> TokenEmbedding
    TokenEmbedding --> LayerTypeCheck
    LayerTypeCheck --> FullAttnLayer
    LayerTypeCheck --> LinearAttnLayer
    LinearAttnLayer --> MoeRouter
    MoeRouter --> MoeBackendAuto
    MoeBackendAuto --> MoEImpl
```

Sources:  
[examples/llm/models/qwen3_5/model.zig:11-45](), [examples/llm/models/qwen3_5_moe/model.zig:11-140](), [zml/moe/moe.zig:16-140](), [examples/llm/models/qwen3_5_moe/inference.zig:10-94]()

---

### 3. LFM2 (Liquid Foundation Model)

LFM2 is a specialized architecture notable for integrating convolutional layers alongside attention mechanisms, facilitating hybrid modeling.

- **Configuration Structure:**  
  `lfm2.Config` contains extensive layer and kernel parameters including:
  - Layer type array differentiating convolutional or full attention layers
  - Convolution-specific fields (e.g., `conv_L_cache`, kernel dimension, bias flags)
  - Position embedding parameters and RMS norm epsilon [examples/llm/models/lfm2/model.zig:11-48]()

- **Key Features:**
  - **Hybrid Layer Types:**  
    The model creates `DecoderLayer` instances dynamically, either as convolution or attention variants, based on `layer_types` specified in the config [examples/llm/models/lfm2/model.zig:145-165]().
  
  - **ShortConv Kernels:**  
    Leveraging a "short convolution" technique for efficient context fusion in conv layers.
  
  - **Selective Compilation:**  
    Layers are often compiled separately to manage complexity and kernel specialization.

- **Layer Dispatch Flow:**

```mermaid
graph TD
    Config["LFM2 Config"]
    Layers["DecoderLayer array"]
    ConvLayer["ConvLayer with ShortConv"]
    AttentionLayer["AttentionLayer"]
    Model["LFM2 Model Instance"]

    Config --> Layers
    Layers --> ConvLayer
    Layers --> AttentionLayer
    ConvLayer --> Model
    AttentionLayer --> Model
```

Sources:  
[examples/llm/models/lfm2/model.zig:11-48](), [examples/llm/models/lfm2/model.zig:145-165]()

---

## Model Configuration Structure Highlights

| Architecture | Key Configuration Struct | Notable Fields and Concepts |
|--------------|--------------------------|-----------------------------|
| LLaMA        | `llama.Config`           | `rope_theta`, `rope_scaling`, `tie_word_embeddings`, `rms_norm_eps` |
| Qwen 3.5     | `qwen3_5.Config`         | `layer_types` (full/linear), `rope_parameters`, `num_experts` (MoE) |
| Qwen 3.5 MoE | `qwen3_5_moe.Config`     | Adds MoE-specific fields like `num_experts_per_tok`, gating and routing configs |
| LFM2         | `lfm2.Config`            | Hybrid layers, conv kernel params, `conv_L_cache`, various init scales |

---

## Model-Specific Features

### GatedDeltaNet (Qwen 3.5)

- Implements a form of linear attention optimized for throughput.
- Layer type flagged as `linear_attention` in config.
- Compiles to specialized kernels and uses its own forward path distinct from traditional full attention layers [examples/llm/models/qwen3_5/model.zig:36-39]().

### RoPE Variants

- **LLaMA:** classic RoPE with optional HuggingFace HF-style implementation and scaling (online or partial) [examples/llm/models/llama/model.zig:18-27]().
- **Qwen 3.5:** sophisticated multi-section RoPE parameters (`mrope_section`, `partial_rotary_factor`, `rope_theta`) to handle complex rotary embedding schemes [examples/llm/models/qwen3_5/model.zig:44-48]().

### ShortConv (LFM2)

- Specialized convolutional kernel with configurable cache and bias options.
- Configurable `conv_L_cache` for caching state between tokens [examples/llm/models/lfm2/model.zig:24](), [examples/llm/models/lfm2/model.zig:145-157]().

---

## MoE Backend Auto-Detection

MoE backend selected by `zml.moe.Backend.auto(platform, quantization_scheme, dtype)` inspects the hardware platform and quantization scheme:

- CUDA platform selects between `cute_mxfp4`, `triton_mxfp4`, or `flashinfer_cutlass`.
- ROCm selects between `fly` or generic `triton`.
- TPU defaults to `mosaic_tpu`.
- Metal selects a Metal-specific backend.
- Throws errors for unsupported quantization schemes.

This automatic dispatch allows transparent support for diverse quantization and hardware combinations [zml/moe/moe.zig:46-100]().

---

## Summary of Key Code Entities and Their Roles

```mermaid
graph TD
    subgraph "Natural Language Entities"
        ConfigJSON["config.json"]
        ModelTypes["ModelType Enum"]
        ArchitectureNames["Architecture Names"]
    end

    subgraph "Code Entities"
        DetectModel["detectModelType() - examples/llm/models.zig"]
        LoadedModelUnion["LoadedModel union structs (per arch)"]
        ConfigStructs["Config Structs per Architecture"]
        InferenceComp["CompiledModel (inference.zig)"]
        BufferLoading["loadBuffers() via zml.io.Loader"]
        MoeBackendAuto["zml.moe.Backend.auto"]
        AttentionBackend["zml.attention.Backend"]
    end

    ConfigJSON --> DetectModel
    DetectModel --> LoadedModelUnion
    LoadedModelUnion --> ConfigStructs
    LoadedModelUnion --> BufferLoading
    BufferLoading --> InferenceComp
    InferenceComp --> MoeBackendAuto
    InferenceComp --> AttentionBackend
    ArchitectureNames --> LoadedModelUnion
```

---

## Detailed Data Flow: From Model Config to Execution

1. **Config JSON Parsing:**  
   Parsed into architecture-specific config structs (e.g., `llama.Config`, `qwen3_5.Config`) [examples/llm/models/llama/model.zig:11-35](), [examples/llm/models/qwen3_5/model.zig:11-46]().

2. **LoadedModel Init:**  
   Depending on detected `model_type`, the appropriate `LoadedModel` variant is instantiated, parsing the config and preparing layered components [examples/llm/models/llama/model.zig:35-65](), [examples/llm/models/qwen3_5_moe/model.zig:73-135]().

3. **TensorStore and Loader:**  
   Tensors are loaded in parallel and DMA-chunked by `zml.io.Loader`, filling the bufferized model structures resident on the target platform [examples/llm/models/qwen3_5/model.zig:85-110](), [examples/llm/models/llama/model.zig:72-104]().

4. **Compilation:**  
   `inferene.CompiledModel` is created, compiling kernel executables for prefill and decode functions, bound to the platform and the specific attention/MoE backend [examples/llm/models/qwen3_5_moe/inference.zig:54-74](), [examples/llm/models/llama/inference.zig:100-124]().

5. **Inference Execution:**  
   Models run inference through `KernelRunner` structures that execute embedded kernels like self-attention, linear attention, or MoE routing specialized to the selected backend.

---

## Additional Notes

- These model implementations abstract intricate hardware and quantization idiosyncrasies, offering a consistent high-level interface.
- Kernel specialization for quantized MoE layers and high-performance attention schemes ensures optimized runtime performance.
- Integration with ZML's tensor system and PJRT backends abstracts device heterogeneity.

---

# References

- `examples/llm/models.zig` [lines 14-31]  
- `examples/llm/models/llama/model.zig` [11-65], [72-105], [130-198]  
- `examples/llm/models/qwen3_5/model.zig` [11-46], [51-110], [133-185]  
- `examples/llm/models/qwen3_5_moe/model.zig` [11-140], [147-190]  
- `examples/llm/models/qwen3_5_moe/inference.zig` [10-94], [48-95]  
- `examples/llm/models/lfm2/model.zig` [11-48], [145-165]  
- `zml/moe/moe.zig` [16-140]  
- `zml/moe/triton.zig` [18-109]

Sources:  
[examples/llm/models.zig:14-31](), [examples/llm/models/llama/model.zig:11-65](), [examples/llm/models/qwen3_5/model.zig:11-46](), [examples/llm/models/qwen3_5_moe/model.zig:11-140](), [zml/moe/moe.zig:40-100](), [examples/llm/models/qwen3_5_moe/inference.zig:10-94]()

---

