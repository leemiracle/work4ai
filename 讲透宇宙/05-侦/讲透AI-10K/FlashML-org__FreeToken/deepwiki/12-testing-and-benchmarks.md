<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 12 Testing and Benchmarks · fetched 2026-11-19 -->

# Testing and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_decode_moe.py](benchmarks/bench_decode_moe.py)
- [benchmarks/bench_load_weight_generic.py](benchmarks/bench_load_weight_generic.py)
- [benchmarks/bench_offload_cache_copy.py](benchmarks/bench_offload_cache_copy.py)
- [pyproject.toml](pyproject.toml)
- [python/freetoken/checkpoint/__main__.py](python/freetoken/checkpoint/__main__.py)
- [python/freetoken/daemon/app.py](python/freetoken/daemon/app.py)
- [python/freetoken/daemon/serve_manager.py](python/freetoken/daemon/serve_manager.py)
- [python/freetoken/gpu_select.py](python/freetoken/gpu_select.py)
- [python/freetoken/kernel/triton/e4m3_compat.py](python/freetoken/kernel/triton/e4m3_compat.py)
- [tests/README.md](tests/README.md)
- [tests/mm/test_processor.py](tests/mm/test_processor.py)
- [tests/tokenizer/test_mm_tokenize.py](tests/tokenizer/test_mm_tokenize.py)

</details>



This page provides an overview of FreeToken's testing infrastructure and benchmark harnesses. The test suite ensures the correctness and robustness of the codebase, covering everything from low-level kernel functionality to high-level API behavior. The benchmark suite focuses on performance measurement and profiling of key components.

This is a PARENT page. For detailed information on specific testing aspects, refer to the child pages:
- [Testing Guide](#12.1) — Covers the test suite structure, how to run tests (pytest, GPU requirements, `needs_weights` markers), end-to-end benchmark tests, multimodal/model configuration tests, and guidelines for writing new tests.
- [Benchmarks](#12.2) — Details the `benchmarks/` directory, including `bench_decode_moe.py`, `bench_load_weight_generic.py`, `bench_offload_cache_copy.py`, and the `ft bench bw` utility for PCIe/CPU profiling.

## Testing Guide

FreeToken utilizes a comprehensive test suite based on `pytest` to ensure functional correctness across its distributed components, inference engine, and specialized CUDA kernels. The suite covers unit tests for individual modules, integration tests for the ZMQ-based server architecture, and end-to-end (e2e) benchmarks for model performance and accuracy.

### Test Suite Structure

The tests are organized to mirror the codebase structure, separating core logic from server-side protocol handling and hardware-specific kernel verification.

| Directory | Scope | Key Components Tested |
|:---|:---|:---|
| `daemon/` | `freetoken.daemon` | Torch-free supervisor (import safety, serve manager) [tests/README.md:10-10]() |
| `server/` | `freetoken.server` | OpenAI/Anthropic/Responses APIs, streaming, parsers, accounting, maintenance state [tests/README.md:11-11]() |
| `scheduler/` | `freetoken.scheduler` | Chunked prefill, cache manager, commit/window locking, status reporting, KV usage, cost accounting [tests/README.md:12-12]() |
| `kvcache/` | `freetoken.kvcache` | Paged pools (incl. DSV4's), rebuild, cache-cost accounting; the three prefix caches live in `kvcache/radix/` behind a shared reference model [tests/README.md:13-13]() |
| `tokenizer/` | `freetoken.tokenizer` | Tokenize/detokenize request plumbing, thinking-mode resolution [tests/README.md:14-14]() |
| `engine/` | `freetoken.engine` | Cache budget planning, config resolution, backend gating [tests/README.md:15-15]() |
| `kernels/` | `freetoken.kernel` / `freetoken.layers` | Attention, rope, fused ops, JIT cache, pinned memory [tests/README.md:16-16]() |
| `moe/` | `freetoken.moe` | Offload cache, CPU/GPU expert kernels, quantized backends (fp8/nvfp4/mxfp4/q4_0) [tests/README.md:17-17]() |
| `models/` | `freetoken.models` | The registry, and the loading machinery every model shares (sharding, qkv/expert merge, streaming layers into banks) [tests/README.md:18-18]() |
| `e2e/` | Real-server gates | AIME 24/25/26 generation, runtime cache rebuild [tests/README.md:19-19]() |

### Code-to-Entity Mapping: Server Testing
The following diagram illustrates how the `FakeState` and `TestClient` entities in `tests/server/test_openai_api.py` simulate the production `FrontendManager` and network stack.

"Server Testing Environment"
```mermaid
graph TD
    subgraph "Test Space (test_openai_api.py)"
        TC["TestClient (FastAPI)"]
        FS["FakeState (Mock Frontend)"]
        replies["replies: list[UserReply]"]
    end

    subgraph "Production Entities (freetoken.server)"
        OR["register_openai_routes"]
        HCR["handle_chat_completion"]
        GS["GenSpec"]
    end

    TC -- "POST /v1/chat/completions" --> OR
    OR -- "Calls" --> HCR
    HCR -- "Request -> GenSpec" --> GS
    HCR -- "State Interaction" --> FS
    FS -- "Pops Mocks" --> replies
```
Sources: [tests/server/test_openai_api.py:7-40](), [tests/server/test_openai_api.py:120-140]()

### Running Tests

For detailed instructions on running tests, including GPU requirements and `needs_weights` markers, see [Testing Guide](#12.1).

### Multimodal and Model Configuration Tests

Multimodal tests, such as those in `tests/tokenizer/test_mm_tokenize.py` [tests/tokenizer/test_mm_tokenize.py:1-1](), verify image tokenization and placeholder expansion for various models like Qwen-VL, Gemma-4, GLM-5.3, Muse-Glimmer, and MiniMax-M3. These tests often require specific model checkpoints to be present, indicated by environment variables like `FREETOKEN_QWEN36_MODEL` or `FREETOKEN_GEMMA4_MODEL` [tests/tokenizer/test_mm_tokenize.py:13-29](). They check aspects like `mrope_positions` generation, `grid_thw` calculations, and correct handling of `image_max_tokens` [tests/tokenizer/test_mm_tokenize.py:61-95]().

### Engine and Resource Planning

The `tests/engine/test_cache_budget.py` suite validates the complex arithmetic used to partition VRAM between the KV cache and MoE expert cache.

*   **Priority Logic**: Tests verify that `plan_cache_budget` correctly prioritizes MoE expert residency while respecting the `kv_reserve_pages` floor [tests/engine/test_cache_budget.py:14-25](), [tests/engine/test_cache_budget.py:27-38]().
*   **Hardware Caps**: Ensures that for `nvfp4_marlin` kernels, the cache size is clamped to the hardware-supported 992 slots [tests/engine/test_cache_budget.py:40-49](), [tests/engine/test_cache_budget.py:115-123]().
*   **Config Reconciliation**: Validates `_adjust_config` logic for specific models like DeepSeek-V4, ensuring `page_size` is overridden to match the P-token window [tests/engine/test_cache_budget.py:162-171]().

Sources: [tests/engine/test_cache_budget.py:10-123](), [tests/engine/test_cache_budget.py:162-182]()

### Scheduler and Cache Management

Tests in `tests/scheduler/` validate the request lifecycle and the "hybrid" cache management required for recurrent architectures (Mamba/GDN).

#### Hybrid Cache Lifecycle
The `tests/scheduler/test_hybrid_cache_manager.py` file exercises the dual-currency wiring (KV pages + GDN slots) without requiring a full engine.

"Hybrid Cache Management"
```mermaid
graph LR
    subgraph "CacheManager (hybrid_radix)"
        TR["Radix Tree"]
        PT["Page Table (KV)"]
        LSP["LinearStatePool (GDN)"]
    end

    subgraph "Request Entities (fretoken.core)"
        Req["Req Object"]
        LS["linear_slot_idx (Live)"]
        PP["mamba_ping_pong (Snapshots)"]
    end

    Req -- "donate snapshot" --> TR
    TR -- "owns" --> PP
    Req -- "reclaims" --> LSP
```
Sources: [tests/scheduler/test_hybrid_cache_manager.py:31-63](), [tests/scheduler/test_hybrid_cache_manager.py:101-117]()

*   **Idempotency**: `test_free_req_slots_idempotent` ensures that racing abort/finish calls do not double-free GDN slots back to the `LinearStatePool` [tests/scheduler/test_hybrid_cache_manager.py:85-98]().
*   **Alignment**: `test_prefill_chunk_ends_on_a_page_boundary` verifies that hybrid models align prefill chunks to the `page_size` to ensure snapshot consistency [tests/scheduler/test_hybrid_cache_manager.py:119-135]().

### KV Cache Verification and Rebuilds

Tests in `tests/kvcache/test_kv_cache_rebuild.py` ensure that VRAM pools can be resized at runtime (e.g., during `ft ctl` operations) without losing object identity.

*   **Identity Preservation**: Resizing a pool (e.g., `MHAKVCache.rebuild`) refreshes the underlying `_kv_buffer` and views while maintaining the same Python object ID to keep engine references valid [tests/kvcache/test_kv_cache_rebuild.py:23-38]().
*   **Multi-Slab Pools**: Validates that `DSAKVCache` and `MLAKVCache` correctly calculate `unit_bytes()` by summing across latent and index slabs [tests/kvcache/test_kv_cache_rebuild.py:49-66]().
*   **Linear State Rebuild**: Ensures that `LinearStatePool` (GDN) preserves `dtype` (e.g., FP32 for recurrent states, BF16 for convolution states) across resizes [tests/kvcache/test_kv_cache_rebuild.py:146-171]().

Sources: [tests/kvcache/test_kv_cache_rebuild.py:23-47](), [tests/kvcache/test_kv_cache_rebuild.py:146-173]()

### Numerical Alignment Tests

The `tests/moe/test_cpu_moe.py` suite ensures that the `CpuMoeExecutor` (C++ extension) produces results identical to the GPU-based Triton kernels (`fused_experts_decode_impl`) [tests/moe/test_cpu_moe.py:3-10]().

*   **Supported Formats**: BF16, NVFP4, and MXFP4 [tests/moe/test_cpu_moe.py:31-31](), [tests/moe/test_cpu_moe.py:101-101]().
*   **Validation**: Tests compare output tensors across different batch sizes (1, 2, 5, 16) using a tight relative tolerance (typically `< 2e-2`) [tests/moe/test_cpu_moe.py:40-40](), [tests/moe/test_cpu_moe.py:75-75]().
*   **CUDA Graphs**: Replay tests verify that `cudaLaunchHostFunc` nodes correctly track new routing data through pinned buffers rather than baking in stale pointers [tests/moe/test_cpu_moe.py:7-10]().

### Guidelines for New Tests

For guidelines on writing new tests, see [Testing Guide](#12.1).

Sources:
- [tests/server/test_openai_api.py:1-211]()
- [tests/scheduler/test_abort_inflight_prefill.py:1-170]()
- [tests/scheduler/test_hybrid_cache_manager.py:1-155]()
- [tests/kvcache/test_kv_cache_rebuild.py:1-180]()
- [tests/moe/test_cpu_moe.py:1-194]()
- [tests/engine/test_cache_budget.py:1-182]()
- [tests/tokenizer/test_mm_tokenize.py:1-216]()
- [tests/mm/test_processor.py:1-417]()
- [tests/README.md:1-107]()

## Benchmarks

The `benchmarks/` directory contains specialized harnesses for profiling FreeToken's performance-critical components. These benchmarks are distinct from the functional tests and focus on measuring speed, throughput, and resource utilization. For detailed information on each benchmark, see [Benchmarks](#12.2).

### MoE Decode Performance (`bench_decode_moe.py`)

The `bench_decode_moe.py` script measures single-stream (batch size 1) decode performance for MoE models across different offload backends (offload, CPU, hybrid). It operates through the real `ft serve` path, capturing client-side metrics like time-to-first-token (TTFT) and decode tokens per second (tok/s) [benchmarks/bench_decode_moe.py:1-13](). It uses AIME-25 problems as a realistic reasoning workload to ensure representative expert routing [benchmarks/bench_decode_moe.py:20-22]().

"MoE Decode Benchmark Flow"
```mermaid
graph TD
    A[bench_decode_moe.py] --> B{Spawn ft serve};
    B --> C[Send Chat Request (stream=true)];
    C --> D[Receive SSE Events];
    D --> E[Timestamp Events];
    E --> F[Calculate decode_tok_s and TTFT];
    F --> G[Report Metrics];

    subgraph "ft serve process"
        H[Model Loading]
        I[Scheduler]
        J[MoE Backend (offload/cpu/hybrid)]
        K[Detokenizer]
        L[HTTP/SSE Server]
    end

    B -- "configures" --> H;
    C -- "requests generation" --> I;
    I -- "uses" --> J;
    J -- "outputs tokens" --> K;
    K -- "sends deltas" --> L;
    L -- "streams to client" --> D;
```
Sources: [benchmarks/bench_decode_moe.py:1-42]()

### Expert Bank Loading (`bench_load_weight_generic.py`)

The `bench_load_weight_generic.py` benchmark profiles the startup cost associated with loading MoE expert banks. It compares three loading modes: serial (baseline), parallel (multi-threaded `O_DIRECT` read), and FTW (reading from the optimized FreeToken Weight format) [benchmarks/bench_load_weight_generic.py:1-18](). Each mode runs in a separate subprocess to prevent memory interference and measures real disk I/O by evicting the page cache [benchmarks/bench_load_weight_generic.py:20-24](). Checksums are used to verify data integrity across different loading methods [benchmarks/bench_load_weight_generic.py:103-133]().

Sources: [benchmarks/bench_load_weight_generic.py:1-134]()

### Offload Cache Copy Performance (`bench_offload_cache_copy.py`)

The `bench_offload_cache_copy.py` script measures the performance of the MoE offload cache's copy path, specifically the `ensure_experts` and `copy_missing` operations. It sweeps across batch sizes and miss rates to simulate various workload conditions and extrapolates the copy cost per decode token across all MoE layers [benchmarks/bench_offload_cache_copy.py:1-6](). This benchmark uses `OffloadMoeCache` directly, bypassing the full engine to isolate the cache copy overhead [benchmarks/bench_offload_cache_copy.py:100-119]().

Sources: [benchmarks/bench_offload_cache_copy.py:1-119]()

### PCIe/CPU Bandwidth Profiling (`ft bench bw`)

The `ft bench bw` command (exposed via the daemon's `/bench` endpoint [python/freetoken/daemon/app.py:56-59]()) is used to profile PCIe and CPU bandwidth. This profiling is crucial for calibrating the hybrid MoE backend, which dynamically adjusts the fetch-fraction based on the relative speeds of PCIe transfers and CPU compute. The results of this benchmark inform the `hybrid-fetch` parameter in `bench_decode_moe.py` [benchmarks/bench_decode_moe.py:98-101](). The `e4m3_compat.py` module also uses `freetoken.gpu_select.assigned_visible_gpu()` to determine if native FP8 (sm_89+) is available, which can impact benchmark results [python/freetoken/kernel/triton/e4m3_compat.py:61-67]().

Sources: [python/freetoken/daemon/app.py:56-59](), [benchmarks/bench_decode_moe.py:98-101](), [python/freetoken/kernel/triton/e4m3_compat.py:61-67]()

---

