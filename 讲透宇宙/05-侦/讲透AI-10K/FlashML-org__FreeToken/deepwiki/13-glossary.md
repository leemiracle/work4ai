<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/desktop-console.png](assets/desktop-console.png)
- [docs/ftw-hotfix.md](docs/ftw-hotfix.md)
- [docs/models.md](docs/models.md)
- [docs/quickstart.md](docs/quickstart.md)
- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/mm/processor.py](python/freetoken/mm/processor.py)
- [python/freetoken/mm/processors/glm5_next.py](python/freetoken/mm/processors/glm5_next.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/glm5_next/__init__.py](python/freetoken/models/glm5_next/__init__.py)
- [python/freetoken/models/glm5_next/config.py](python/freetoken/models/glm5_next/config.py)
- [python/freetoken/models/glm5_next/mlp.py](python/freetoken/models/glm5_next/mlp.py)
- [python/freetoken/models/glm5_next/model.py](python/freetoken/models/glm5_next/model.py)
- [python/freetoken/models/glm5_next/vision.py](python/freetoken/models/glm5_next/vision.py)
- [python/freetoken/models/glm5_next/weight.py](python/freetoken/models/glm5_next/weight.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [scripts/ftw_hotfix.py](scripts/ftw_hotfix.py)
- [tests/models/test_glm5_next_config.py](tests/models/test_glm5_next_config.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



This glossary provides technical definitions and codebase pointers for terms, abbreviations, and architectural concepts specific to the **FreeToken** engine, including the latest Qwen3.8-Flash-Next (qwen4_exp) architecture.

---

## System Architecture Overview

The following diagram maps high-level system concepts to their primary implementing entities in the codebase.

### Natural Language Space to Code Entity Space: Core Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["API Request"]
        B["Engine Startup"]
        C["Weight Loading"]
        D["Token Generation"]
    end

    subgraph "Code Entity Space"
        A -->|"api_server.py"| E["FrontendManager"]
        B -->|"engine.py"| F["Engine"]
        C -->|"ftw.py"| G["FTWReader"]
        G -->|"expert_banks.py"| H["ExpertBanks"]
        D -->|"scheduler.py"| I["Scheduler"]
        I -->|"generation.py"| J["GenEvent"]
    end

    E -.->|"ZMQ Message"| I
    F -->|"owns"| I
    F -->|"init"| G
```
Sources: [python/freetoken/server/api_server.py:132-170](), [python/freetoken/engine/engine.py:15-18](), [python/freetoken/checkpoint/ftw.py:1-31](), [python/freetoken/moe/expert_banks.py:35-53]()

---

## Definitions

### A
*   **Admission Control**: The mechanism in `api_server.py` that limits the number of concurrent active requests via `--max-running-requests`. It prevents KV cache exhaustion and OOMs.
    *   *Implementation*: [python/freetoken/server/accounting.py:40-41](), [python/freetoken/server/api_server.py:180-185]()
*   **Attention Backend**: Pluggable implementations for computing MHA/MLA/QSA attention. Examples include `fa` (FlashAttention), `fi` (FlashInfer), and `qsa_sparse`.
    *   *Selection Logic*: [python/freetoken/engine/engine.py:117-151]()

### B
*   **Bandwidth-Adaptive Policy ($q^\star$)**: An execution strategy that dynamically decides whether to fetch MoE experts from host RAM over PCIe or compute them on the CPU based on measured hardware bandwidth. This policy is a core feature of FreeToken's edge-native runtime.
    *   *Profiling*: Calibrated via `ft bench bw`. [README.md:20-20](), [python/freetoken/moe/offload_cache.py:136-137]()
*   **BSA (Block-Sparse Attention)**: A type of sparse attention used in models like MiniMax-M3, which processes attention in blocks rather than individual tokens.
    *   *Model Example*: MiniMax-M3 uses BSA. [python/freetoken/models/register.py:134-137]()

### C
*   **Chunked Prefill**: Dividing long input prompts into smaller "chunks" (default 8192 tokens) to prevent long GPU stalls and allow interleaving with decode steps of other requests.
    *   *Configuration*: `--max-prefill-length`. [python/freetoken/engine/engine.py:73-79]()
*   **CUDA Graph**: Pre-recorded sequences of CUDA kernels that reduce CPU-side overhead during the decode phase.
    *   *Control*: `GraphRunner` manages capture and replay. [python/freetoken/engine/graph.py:1-22]()

### D
*   **Decode Phase**: The autoregressive generation phase where the model produces one token at a time.
*   **DSA (DeepSeek-V4 Sparse Attention)**: A sparse attention mechanism used in DeepSeek-V4-Flash and GLM-5.3-Flash models. It often involves an indexer and kpool for efficient key-value retrieval.
    *   *Model Example*: GLM-5.3-Flash uses 11 DSA layers. [tests/models/test_glm5_next_config.py:22-23]()
*   **DSV4 (DeepSeek-V4)**: A frontier MoE model family supported with specific optimizations like MLA (Multi-Head Latent Attention) and sparse MoE kernels.
    *   *Parser*: [python/freetoken/server/generation.py:38-42]()

### E
*   **EncoderSpec**: A dataclass used in `ModelSpec` to define the properties of a multimodal encoder (e.g., vision, audio). It specifies the kind of encoder, the configuration key in the checkpoint, and the modalities it handles.
    *   *Definition*: [python/freetoken/models/register.py:12-15]()
*   **Expert Bank**: A host-RAM resident collection of MoE expert weights, often pinned for fast PCIe transfers.
    *   *Loading*: Managed by `ExpertBanks` class and `build_expert_banks`. [python/freetoken/moe/expert_banks.py:35-53](), [python/freetoken/moe/host_banks.py:74-82]()

### F
*   **FrontendManager**: The FastAPI-based state machine that coordinates protocol adapters (OpenAI/Anthropic) and communicates with the engine via ZMQ.
    *   *Definition*: [python/freetoken/server/api_server.py:132-170]()
*   **FTW (FreeToken Weight)**: A custom, self-contained fast-load checkpoint format that supports `O_DIRECT` for high-speed loading from NVMe. It aligns tensors to 4096-byte boundaries for efficient direct I/O.
    *   *Specification*: [python/freetoken/checkpoint/ftw.py:1-31]()

### G
*   **GDN (Gated Delta Network)**: A linear-attention mechanism used in hybrid models like Qwen3.8-Flash-Next and Muse-Glimmer for efficient long-context processing. Its state geometry is similar to KDA.
    *   *Usage*: 36 layers in Qwen4_exp. [python/freetoken/attention/qsa_sparse.py:5-7]()
*   **GenEvent**: A protocol-neutral semantic event (e.g., `ContentDelta`, `ToolCallStart`) produced by the generation core.
    *   *Definition*: [python/freetoken/server/generation.py:65-116]()
*   **`grid_thw`**: A tuple `(T, H, W)` representing the temporal, height, and width dimensions of an image grid after processing by a multimodal encoder. This is used for M-RoPE position generation.
    *   *Usage*: Used in multimodal processors like `QwenVLMMProcessor`. [python/freetoken/mm/processor.py:100-101]()

### H
*   **HC (Hyper-Connection)**: A 4-stream residual architecture used in Qwen3.8-Flash-Next (`qwen4_exp`). It uses gated mixtures and injections to combine streams.
    *   *Kernels*: `hc_gate_mix`, `hc_combine`, `hc_silu`. [python/freetoken/kernel/triton/hc.py:4-7](), [python/freetoken/kernel/triton/hc.py:174-196]()
*   **HostResidency**: A concept related to where expert weights reside. It refers to experts being loaded into pinned host RAM, ready for transfer to the GPU or computation on the CPU.
    *   *Usage*: `build_expert_banks` uses `HostResidency` values. [python/freetoken/moe/expert_banks.py:42-42]()

### K
*   **KDA (Kernelized Dynamic Attention)**: A linear attention mechanism used in GLM-5.3-Flash. It features fused input projections and a merged depthwise convolution.
    *   *Model Example*: GLM-5.3-Flash uses 34 KDA layers. [tests/models/test_glm5_next_config.py:22-23]()
    *   *Weight Loading*: KDA `in_proj` fuses six input projections. [python/freetoken/models/glm5_next/weight.py:95-96]()
*   **KV Cache**: Paged memory storage for Key and Value tensors. FreeToken supports `radix` caching for prefix reuse and specialized pools like `QSAPool`.
    *   *Stats*: [python/freetoken/server/stats.py:33-34](), [python/freetoken/server/stats.py:138-142]()

### M
*   **mHC (Multi-Head Hyper-Connection)**: A variant of Hyper-Connection used in GLM-5.3-Flash, referring to its residual streams.
    *   *Configuration*: `mhc` flag in GLM-5.3-Flash config. [tests/models/test_glm5_next_config.py:77-77]()
*   **ModelSpec**: A dataclass that registers model architectures with FreeToken. It defines the module and class names, weight iteration methods, checkpoint root mappings, and multimodal processor details.
    *   *Definition*: [python/freetoken/models/register.py:18-34]()
*   **MoE Strategies**: Different execution strategies for Mixture-of-Experts layers:
    *   **`fused`**: Experts resident on GPU (requires sufficient VRAM).
    *   **`offload`**: Experts live in host RAM, with an LRU cache of expert slots on GPU; misses stream over PCIe.
    *   **`cpu`**: Misses are computed on the CPU instead of fetched.
    *   **`hybrid`**: Per step, fetches some misses over PCIe and computes the rest on CPU, overlapped. This strategy uses the $q^\star$ policy.
    *   **`auto`**: Automatically selects the best strategy based on model type and `ft bench bw` profiles.
    *   *Configuration*: `ft serve --moe-strategy {auto,fused,offload,cpu,hybrid}`. [docs/models.md:39-49]()
*   **M-RoPE (Multimodal Rotary Position Embedding)**: A mechanism for generating positional embeddings for multimodal inputs, often used in conjunction with `grid_thw` for vision inputs.
    *   *Usage*: Used in `QwenVLMMProcessor` for position generation. [python/freetoken/mm/processors/qwen_vl.py:95]()
*   **MXFP8**: A quantization format for 8-bit floating point numbers, often used for dense layers or shared experts in hybrid MoE models.
    *   *Model Example*: MiniMax-M3 uses MXFP8 for dense layers. [python/freetoken/models/register.py:134-137]()

### N
*   **NoPE (No Positional Embedding)**: An attention mechanism where the main attention layers do not carry rotary dimensions, relying on other parts of the model (e.g., indexer geometry) for positional information.
    *   *Model Example*: GLM-5.3-Flash uses NoPE. [tests/models/test_glm5_next_config.py:46-50]()
*   **NVFP4**: A 4-bit floating point quantization format, specifically optimized for NVIDIA hardware, commonly used for MoE experts due to its efficiency.
    *   *Model Example*: GLM-5.3-Flash uses NVFP4 for routed experts. [python/freetoken/models/glm5_next/weight.py:60-61]()

### P
*   **PLE (Per-Layer Embedding)**: An n-gram embedding table used in Qwen3.8-Flash-Next to improve small-model performance. This table can be quite large (e.g., 47.7 GiB).
    *   *Implementation*: [python/freetoken/kernel/triton/ple.py:1-10]()
    *   *Disk Storage*: Qwen3.8-Flash-Next keeps the PLE table pinned in host RAM. [docs/models.md:62-62]()
*   **`pin-after-fill`**: A strategy for managing host memory where buffers are filled with data first and then pinned to prevent them from being swapped out, ensuring faster access for GPU transfers.
    *   *Implementation*: `PinPipeline` in `freetoken.moe.host_banks`. [python/freetoken/moe/host_banks.py:100-101]()
*   **Prefill Phase**: The initial phase where the model processes the input prompt and populates the KV cache.

### Q
*   **QSA (Quick-Sparse Attention)**: A compressed-block sparse attention mechanism. It uses a compressed index-key slab and a pending ring buffer.
    *   *Implementation*: `QSASparseAttnBackend`. [python/freetoken/attention/qsa_sparse.py:1-30]()

### R
*   **Radix Cache**: A type of KV cache that stores common prefixes of sequences, allowing for efficient reuse and reduced recomputation for requests sharing initial tokens.
    *   *Usage*: Mentioned as a KV cache pool type. [python/freetoken/engine/engine.py:104-114]()
*   **RequestRing**: An in-memory bounded buffer of recent API requests used for telemetry and the `/v1/requests` endpoint.
    *   *Implementation*: [python/freetoken/server/request_ring.py:29-54]()

### S
*   **Scheduler**: The core logic that determines which requests to process in the next step, managing transitions between prefill and decode.
*   **StatsTracker**: A sliding-window metrics collector for system throughput (TPS), VRAM usage, and request latencies.
    *   *Implementation*: [python/freetoken/server/stats.py:13-84]()
*   **SWA (Sliding Window Attention)**: An attention mechanism that restricts attention to a fixed-size window of preceding tokens, improving efficiency for long sequences.
    *   *Model Example*: Muse-Glimmer uses SWA. [python/freetoken/models/register.py:290-293]()

---

## Memory & Inference Flow

### Natural Language Space to Code Entity Space: Memory Pools
```mermaid
graph LR
    subgraph "Memory Concepts"
        M1["GPU VRAM"]
        M2["Host RAM"]
    end

    subgraph "Code Implementation"
        M1 -->|"Engine._startup_kv_budget"| P1["KV Cache Pool"]
        M1 -->|"OffloadMoeCache"| P2["Expert GPU Cache"]
        M2 -->|"HostBank"| P3["Pinned Host Memory"]
    end

    subgraph "Usage Stats"
        P1 -->|"StatsTracker"| S1["kv_used_pages"]
        P2 -->|"StatsTracker"| S2["vram_bytes"]
    end
```
Sources: [python/freetoken/engine/engine.py:66-70](), [python/freetoken/moe/offload_cache.py:107-137](), [python/freetoken/moe/host_banks.py:74-82]()

### Quantization Reference Table

| Format | Description | Target Layers | Hardware Support |
| :--- | :--- | :--- | :--- |
| **FP8 (e4m3)** | 8-bit per-tensor scale | Dense projections (QKV, MLP) | SM 89+ (RTX 40/50) |
| **NVFP4** | 4-bit NVIDIA Microscaling | MoE Experts | SM 100+ (Blackwell) |
| **DS_FP4** | DeepSeek-V4 FP4 | DSV4 Experts | SM 90+ |
| **BF16** | 16-bit Brain Float | Activations, Model Norms | Most Modern GPUs |

Sources: [python/freetoken/moe/offload_cache.py:51-78](), [python/freetoken/moe/expert_banks.py:97-106](), [python/freetoken/engine/engine.py:104-114]()

### Qwen3.8-Flash-Next (qwen4_exp) Specific Terms

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **index_ratio** | `QSASparseAttnBackend.ratio` | Compression factor for the QSA index slab (tokens per block). |
| **ring_capacity** | `QSASparseAttnBackend.ring_capacity` | Size of the per-request pending ring for open QSA groups. |
| **hc_count** | `hc_gate_mix` parameter | Number of parallel streams in the Hyper-Connection block. |
| **PLE** | `ple_lookup` kernel | Per-Layer Embedding table used to augment token representations. |

Sources: [python/freetoken/attention/qsa_sparse.py:113-114](), [python/freetoken/kernel/triton/hc.py:174-177](), [python/freetoken/kernel/triton/ple.py:1-10]()