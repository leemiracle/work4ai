<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/engine/sequence.hpp](csrc/engine/sequence.hpp)
- [deepinfer/environ.py](deepinfer/environ.py)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions, implementation context, and codebase pointers for key terms, architectural concepts, data structures, and kernel primitives specific to the DeepInfer framework. It serves as a reference manual for developers navigating the codebase across model execution, KV cache memory layouts, speculative decoding pipelines, and TileLang kernel implementations.

---

## 1. Core Attention & Model Architecture

### MLA (Multi-head Latent Attention)
* **Definition**: DeepSeek's compressed attention mechanism that projects key and value vectors into a shared low-rank latent space, drastically reducing KV cache memory footprint during prefill and decode stages.
* **Implementation**: Supported via optimized FlashMLA integration and model execution layers [README.md:23]().

### MQA Indexer (Multi-Query Attention Indexer)
* **Definition**: A sparse indexing subsystem that selects candidate blocks via MQA/sparse scoring to accelerate attention over long contexts.
* **Implementation**: Configured and bounded by environment limits like `DEEPINFER_INDEX_ATTN_MEMORY_LIMIT` [deepinfer/environ.py:133]().

### SWA (Sliding Window Attention)
* **Definition**: A localized attention pattern restricting token interactions to a fixed recent window size, reducing computational complexity for long sequence generation.
* **Implementation**: Configured via SWA block sizing and bounded replay modes [README.md:25]().

### CA (Causal/Context Attention)
* **Definition**: Standard causal triangular attention mask enforcement or chunked context attention modes used in prefill and decode kernel dispatches.
* **Implementation**: Managed via runtime sequence length configurations and prefill sum-sequence limits [deepinfer/environ.py:131-132]().

### YoCo (You Only Cache Once / Bounded SWA Replay)
* **Definition**: An optimization technique minimizing decoder prefill workload by retaining and replaying only a bounded suffix (covering the SWA window plus backtracking length).
* **Implementation**: Configured through `DEEPINFER_YOCO_PREFILL_TRUNCATION_MODE` and `DEEPINFER_YOCO_PREFILL_KEEP_TOKENS` [README.md:25]().

### Engram
* **Definition**: An external memory subsystem and token gathering pipeline that supplies n-gram history to support auxiliary prediction and caching layers.
* **Implementation**: Configured via padding tokens and GPU storage toggles in `deepinfer/environ.py` [deepinfer/environ.py:153-154]().

### Diagram: Core Attention & Memory Flow
Title: "CoreAttentionDataFlow"
```mermaid
graph TD
    A["YoCo_Prefill_Suffix"] --> B["SWA_Bounded_Replay"]
    B --> C["MLA_Attention_Kernel"]
    D["Engram_Subsystem"] --> E["ZOS_Token_Gatherer"]
    E --> F["MTP_Verification"]

    subsource1["Sources: README.md:23-25, deepinfer/environ.py:153-154"]
```
*Sources: README.md:23-25, deepinfer/environ.py:153-154*

---

## 2. Speculative Decoding & Scheduling

### MTP (Multi-Token Prediction)
* **Definition**: Speculative decoding architecture predicting multiple future tokens simultaneously using auxiliary prediction heads and state tracking (e.g., `MtpState` in `csrc/engine/sequence.hpp`) [csrc/engine/sequence.hpp:118-166]().
* **Implementation**: Controlled by `DEEPINFER_USE_NEXTN_DECODE` and variable-length scheduling flags [deepinfer/environ.py:136-140]().

### DFlash
* **Definition**: Draft Flash model runner and CUDA graph acceleration pipeline used for fast speculative token generation and verification scheduling.
* **Implementation**: Configured with confidence head temperatures and eager execution overrides [deepinfer/environ.py:142-150,163-164]().

### ZOS (Zero-Overhead Scheduling)
* **Definition**: An asynchronous scheduling and token gathering mechanism that minimizes control overhead between CPU request admission and GPU execution loops.
* **Implementation**: Enabled via asynchronous scheduling settings [README.md:15]().

### FTP (First Token Position / Fixed-Stride Draft-Token Inputs)
* **Definition**: An indexing tensor tracking base token offsets for draft token generation.
* **Implementation**: Managed within sequence request scheduling structures [csrc/engine/sequence.hpp:168-177]().

### Padding Request
* **Definition**: Inactive or dummy request rows injected into batched execution kernels to maintain uniform tensor dimensions and hardware occupancy.
* **Implementation**: Tracked via sequence status definitions such as waiting or finished states [csrc/engine/sequence.hpp:30-41]().

### Batch Invariance
* **Definition**: A determinism guarantee ensuring that model outputs remain bit-identical regardless of batch composition, concurrent requests, or padding layout.
* **Implementation**: Enabled via `DEEPINFER_BATCH_INVARIANT=1` [README.md:27]().

### Diagram: Speculative Scheduling Pipeline
Title: "SpeculativeSchedulingPipeline"
```mermaid
graph TD
    A["Request_Admission"] --> B["ZOS_Scheduler"]
    B --> C["MTP_Varlen_Batching"]
    C --> D["FTP_Padding_Handler"]
    D --> E["DFlash_Graph_Runner"]

    subsource2["Sources: README.md:27, csrc/engine/sequence.hpp:30-41,118-166, deepinfer/environ.py:136-150"]
```
*Sources: README.md:27, csrc/engine/sequence.hpp:30-41,118-166, deepinfer/environ.py:136-150*

---

## 3. KV Cache & Memory Management

### Slot Mapping
* **Definition**: A 1D tensor mapping sequence token positions to physical memory storage offsets in the KV cache pool.
* **Implementation**: Supported through optimized memory management kernels [README.md:23]().

### Block Tables
* **Definition**: Paged memory redirection tables mapping logical block indices to physical block indices for non-contiguous KV cache allocation.
* **Implementation**: Managed via high-performance paged KV cache primitives [README.md:23]().

### Candidate Blocks
* **Definition**: Selected subsets of KV blocks evaluated during sparse or MQA attention indexing to avoid full-context memory bandwidth overhead.
* **Implementation**: Accelerated via custom TileLang indexing routines [README.md:23]().

### State Slots
* **Definition**: Allocated extra KV cache storage slots beyond active sequence lengths used to maintain speculative draft states and context padding.
* **Implementation**: Governed by `DEEPINFER_NUM_STATE_SLOTS_RATIO` and prefill extra size settings [deepinfer/environ.py:169-172]().

### KVCacheFormat
* **Definition**: A dataclass describing the logical structure, quantized data types, scale factor arrangements, and interleaving rules for tokens in a KV cache.
* **Implementation**: Defined across custom hardware acceleration layouts [README.md:23]().

### ue8m0
* **Definition**: An unsigned exponent 8, mantissa 0 scale factor format used for quantized floating-point scaling in compressed KV caches.
* **Implementation**: Utilized in quantized KV formats [README.md:23]().

### TMA-aligned SF
* **Definition**: Tensor Memory Accelerator aligned Scale Factor layouts ensuring hardware-friendly memory boundaries for asynchronous copy operations on modern accelerators.
* **Implementation**: Enforced across cache storage layers [README.md:23]().

### Diagram: Memory Layout Hierarchy
Title: "MemoryLayoutHierarchy"
```mermaid
graph TD
    A["Logical_Token_Index"] --> B["Block_Tables"]
    B --> C["Slot_Mapping"]
    C --> D["Physical_KV_Cache_Slot"]
    D --> E["KVCacheFormat_ue8m0_TMA_SF"]

    subsource3["Sources: README.md:23, deepinfer/environ.py:169-172"]
```
*Sources: README.md:23, deepinfer/environ.py:169-172*

---

## 4. Distributed, Execution & Kernel Runtime

### TileLang
* **Definition**: A domain-specific language and compiler framework used in DeepInfer to write platform-agnostic, highly optimized GPU and NPU hardware kernels.
* **Implementation**: Integrated across core layers and model execution modules [README.md:23]().

### SimdVF
* **Definition**: Ascend vector-functional SIMD extension namespace utilized within TileLang prim-funcs for vectorized arithmetic and gather/scatter operations.
* **Implementation**: Supported via multi-backend kernel architectures [README.md:23]().

### Userbuffer
* **Definition**: High-performance inter-process communication (IPC) and ring-buffer communication primitive used for low-latency tensor exchanges across distributed ranks.
* **Implementation**: Configured via `DEEPINFER_USERBUFFER_COMM_SMS` [deepinfer/environ.py:116]().

### Graph Timer Ping-Pong
* **Definition**: A profiling and synchronization mechanism employing alternating event buffers to measure CUDA graph execution latency without stream stalls.
* **Implementation**: Supported through CUDA graph capture and replay performance caches [README.md:23]().

### EPLB (Expert Parallel Load Balancing)
* **Definition**: A dynamic load balancing policy that reorders and replicates Mixture-of-Experts (MoE) experts across parallel ranks to mitigate workload imbalance.
* **Implementation**: Configured via expert count windows and rearrangement step intervals in `deepinfer/environ.py` [deepinfer/environ.py:121-129]().

### Diagram: Distributed Runtime Components
Title: "DistributedRuntimeComponents"
```mermaid
graph TD
    A["TileLang_IR"] --> B["SimdVF_Ascend_Backend"]
    A --> C["CUDA_JIT_Target"]
    D["Distributed_Ranks"] --> E["Userbuffer_IPC"]
    F["MoE_Layers"] --> G["EPLB_Load_Balancer"]

    subsource4["Sources: README.md:23, deepinfer/environ.py:116,121-129"]
```
*Sources: README.md:23, deepinfer/environ.py:116,121-129*