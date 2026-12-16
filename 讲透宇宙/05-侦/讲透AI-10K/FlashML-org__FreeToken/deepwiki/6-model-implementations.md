<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 6 Model Implementations · fetched 2026-11-19 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [python/freetoken/layers/quantization/configs/compressed_tensors.py](python/freetoken/layers/quantization/configs/compressed_tensors.py)
- [python/freetoken/layers/quantization/configs/fp8.py](python/freetoken/layers/quantization/configs/fp8.py)
- [python/freetoken/layers/quantization/configs/mxfp4.py](python/freetoken/layers/quantization/configs/mxfp4.py)
- [python/freetoken/layers/quantization/linear/nvfp4.py](python/freetoken/layers/quantization/linear/nvfp4.py)
- [python/freetoken/layers/quantization/names.py](python/freetoken/layers/quantization/names.py)
- [python/freetoken/models/gemma4/__init__.py](python/freetoken/models/gemma4/__init__.py)
- [python/freetoken/models/gemma4/weight.py](python/freetoken/models/gemma4/weight.py)
- [python/freetoken/models/glm4_moe/weight.py](python/freetoken/models/glm4_moe/weight.py)
- [python/freetoken/models/loader.py](python/freetoken/models/loader.py)
- [python/freetoken/models/qwen3_5_moe/__init__.py](python/freetoken/models/qwen3_5_moe/__init__.py)
- [python/freetoken/models/qwen3_vl/__init__.py](python/freetoken/models/qwen3_vl/__init__.py)
- [python/freetoken/models/qwen3_vl/weight.py](python/freetoken/models/qwen3_vl/weight.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/models/weight.py](python/freetoken/models/weight.py)
- [python/freetoken/models/weight_stream.py](python/freetoken/models/weight_stream.py)

</details>



The Model Implementation layer in FreeToken provides a unified interface for diverse LLM architectures, ranging from dense models like Llama to complex hybrid architectures like DeepSeek-V4, Qwen3.8-Flash-Next, and Muse-Glimmer. This layer abstracts the hardware-specific details of quantization and weight loading, allowing the inference engine to interact with a consistent `BaseLLMModel` interface across all supported model families `[python/freetoken/models/register.py:1-35]()`.

### Model Registry and Architecture Mapping

FreeToken uses a centralized registry to map HuggingFace `architecture` strings to internal model implementations. This registry enables the engine to resolve the correct class and loading logic based on the checkpoint's configuration `[python/freetoken/models/register.py:19-133]`.

The registry tracks model specifications via `ModelSpec` and multimodal encoder specifications via `EncoderSpec`, handling complex variants such as routed Mixture-of-Experts (MoE) architectures, multimodal wrappers, and GGUF-format checkpoints `[python/freetoken/models/register.py:11-35]`, `[python/freetoken/models/register.py:88-145]()`.

**Architecture Resolution and Initialization**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["config.json architecture"]
    end

    subgraph "Code Entity Space (Registry)"
        B["_MODEL_REGISTRY"]
        C["ModelSpec"]
        D["get_model_class()"]
        F["_load_attr()"]
    end

    subgraph "Model Implementation"
        E["BaseLLMModel Instance"]
    end

    A -->|"Lookup"| B
    B -->|"Retrieves"| C
    C -->|"Import"| F
    F -->|"Instantiate"| `D`
    `D` -->|"Returns"| E
```
Sources: `[python/freetoken/models/register.py:19-145]()`

### Shared Weight Loading Infrastructure

FreeToken provides a robust loading infrastructure to handle various checkpoint formats and sharding strategies. The `ShardReader` class serves as the primary interface for accessing tensors across multiple `.safetensors` files, handling lazy file opening, device placement, and O_DIRECT parallel reads `[python/freetoken/models/loader.py:155-190]`, `[python/freetoken/models/weight.py:39-65]()`.

Key components of the loading pipeline include:
*   **Tensor Sharding**: `shard_tensor` handles tensor-parallel (TP) splitting of projections across `dim=0` (Q/K/V/Gate/Up) or `dim=1` (O/Down), as well as KV-head partitioning `[python/freetoken/models/loader.py:25-48]()`.
*   **Tensor Merging**: `iter_merged_tensors` fuses separate weights (e.g., Q, K, and V projections) into a single contiguous tensor during loading according to model-specific `MergeRule` definitions `[python/freetoken/models/loader.py:119-151]()`.
*   **Compressed Tensors**: Integration with `CompressedTensorsConfig` to parse quantization schemes like NVFP4 and FP8 block/tensor quantization from model configuration metadata `[python/freetoken/layers/quantization/configs/compressed_tensors.py:13-51]()`.

**Weight Loading and Quantization Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Checkpoint)"
        A["safetensors files & config.json"]
    end

    subgraph "Code Entity Space (Loader)"
        B["ShardReader"]
        C["iter_merged_tensors()"]
        D["shard_tensor()"]
        E["CompressedTensorsConfig"]
    end

    subgraph "Runtime Representation"
        F["Quantized Linear Buffers"]
    end

    A -->|"Read shards"| B
    B -->|"Stream tensors"| C
    C -->|"Apply merge rules"| D
    D -->|"Partition TP"| E
    E -->|"Configure scales"| F
```
Sources: `[python/freetoken/models/loader.py:25-190]`, `[python/freetoken/layers/quantization/configs/compressed_tensors.py:13-51]()`

### Model Family Child Pages

To explore architecture-specific implementations, weight loading routines, and multimodal integrations, refer to the following child pages:

*   **[DeepSeek-V4, GLM, and gpt-oss Models](#6.1)** — Architecture and weight loading for DeepSeek-V4 (MLA, DSV4-sparse, FP8/NVFP4), GLM-4.7/GLM-MoE-DSA, and gpt-oss dense MoE (NVFP4/MXFP4).
*   **[GLM-5.3-Flash (glm5_next) Model](#6.2)** — The glm5_next architecture: 34 KDA linear-attention layers + 11 DSA sparse layers, MLA with NoPE, mHC residual streams, 288 routed experts with clamped SwiGLU, NVFP4/compressed-tensors weight loading, and the integrated vision tower.
*   **[Qwen Family Models (Qwen2/3, Qwen3-MoE, Qwen3.5-MoE, Qwen3-VL)](#6.3)** — Architecture and weight-loading details for Qwen2/Qwen3 dense, Qwen3-MoE, Qwen3.5-MoE (compressed-tensors, modelopt mixed precision, FP8 per-tensor kernels) and the Qwen3-VL multimodal variant.
*   **[Qwen3.8-Flash-Next (qwen4_exp) Model](#6.4)** — Hyper-connection residual blocks, GDN linear-attention layers, QSA compressed-sparse attention layers, Per-Layer Embedding (PLE) n-gram table and its disk store, NVFP4 routed experts, and the FP8/NVFP4 weight-loading pipeline.
*   **[MiniMax-M3, MiniMax-M2.5, Muse-Glimmer, and Gemma4 Models](#6.5)** — MiniMax-M3 (hybrid dense/sparse MoE, MXFP8 dense + NVFP4 experts, BSA attention, vision tower), MiniMax-M2.5, Muse-Glimmer (SWA/NoPE, GemmaPlusOneRMSNorm, vision tower), and Gemma4 (attention, vision, config).

Sources: `[docs/models.md:1-37]`, `[python/freetoken/models/register.py:1-145]()`

---

