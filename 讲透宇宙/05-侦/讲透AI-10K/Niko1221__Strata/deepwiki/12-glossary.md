<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/SPLIT_ENGINE.md](docs/SPLIT_ENGINE.md)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [packaging/build_split_cuda.sh](packaging/build_split_cuda.sh)
- [serve/server.py](serve/server.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [src/dsv41/ds4_evt.hpp](src/dsv41/ds4_evt.hpp)
- [src/dsv41/ds4_main.cpp](src/dsv41/ds4_main.cpp)
- [src/dsv41/ds4_model.cu](src/dsv41/ds4_model.cu)
- [src/dsv41/ds4_model.hpp](src/dsv41/ds4_model.hpp)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/modelstate.py](strata_cli/launch/modelstate.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_cli/launch/screens.py](strata_cli/launch/screens.py)
- [strata_cli/launch/settings.py](strata_cli/launch/settings.py)
- [strata_control/drafting.py](strata_control/drafting.py)
- [strata_control/drafting_fetch.py](strata_control/drafting_fetch.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/dsv41/evt_test.cpp](tests/dsv41/evt_test.cpp)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_drafting.py](tests/terminal/test_drafting.py)
- [tests/terminal/test_drafting_hardware.py](tests/terminal/test_drafting_hardware.py)
- [tests/terminal/test_drafting_selector_q4.py](tests/terminal/test_drafting_selector_q4.py)
- [tests/terminal/test_drafting_single.py](tests/terminal/test_drafting_single.py)
- [tests/terminal/test_drafting_switch.py](tests/terminal/test_drafting_switch.py)
- [tests/terminal/test_split_engine_flag.py](tests/terminal/test_split_engine_flag.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)
- [third_party/project-maya/NOTICE.md](third_party/project-maya/NOTICE.md)

</details>



This page provides detailed definitions for Strata-specific terms, focusing on their implementation, data flow, key code functions/classes, and relevant file references within the codebase.

---

## GGUF

**Definition:**  
GGUF (GGML Universal File Format) is Strata’s primary file format for storing model weights and accompanying metadata. It standardizes weight encoding, quantization metadata, and shard layout for large models.

**Implementation and Data Flow:**  
- Implementation resides in `src/artifact/gguf_reader.cpp` and header `include/strata/artifact/gguf_reader.hpp` [src/artifact/gguf_reader.cpp:1-67](), [include/strata/artifact/gguf_reader.hpp:1-150]().  
- GGUF files contain model data shards with weights quantized in formats such as Q2_0, IQ2_XS, IQ3_XXS, NVFP4, etc. The reader parses these shards and quantization metadata, converts weights to appropriate in-memory buffers, and exposes a `WeightTable` for later planning phases.  

**Key Classes/Functions:**  
- `strata::artifact::read_gguf()` reads and validates GGUF files.  
- `WeightTable` structures hold parsed weights for model layers.  

```mermaid
graph TD
  file["GGUF File on Disk"] --> reader["strata::artifact::read_gguf()"]
  reader --> meta["Quantization Metadata"]
  reader --> shards["Model Shards"]
  meta --> planner["strata_plan Layout Engine"]
  shards --> wt["WeightTable"]
  wt --> session["strata::core::Session"]
```
*Title: GGUF Ingestion and Parsing Flow*

Sources:  
* [src/artifact/gguf_reader.cpp:1-67]()  
* [include/strata/artifact/gguf_reader.hpp:1-150]()  
* [CMakeLists.txt:80-91]()

---

## IQ / K-quants

**Definition:**  
IQ (Importance Quantization) and K-quants represent advanced quantization tiers for model weights, trading off precision, size, and inference speed:
- **IQ2_XS / IQ3_XXS / IQ3_S:** Importance-matrix-based i-quants providing superior perplexity at low bitrates by preserving sensitive weights.
- **K-quants (Q4_K, Q5_K, Q6_K):** Block-wise quantization formats (such as Unsloth's UD-Q4_K_XL) that mix block precisions across weights and down-projections.

**Implementation:**  
- Dequantization and specialized kernel execution are implemented in `src/artifact/dequant.cpp` and kernel files such as `include/strata/kernels/iq_kernels.hpp` [src/artifact/dequant.cpp:10-120](), [include/strata/kernels/iq_kernels.hpp:10-88]().
- Prompt processing utilizes MMQ prompt kernels (`strata_kq`) to accelerate K-quant and i-quant matrix multiplications during prefill.

Sources:  
* [src/artifact/dequant.cpp:10-120]()  
* [include/strata/kernels/iq_kernels.hpp:10-88]()  

---

## NVFP4

**Definition:**  
NVFP4 is a 4-bit floating point quantization format optimized by NVIDIA hardware (such as RTX 50 series) for inference. It encodes weights in a 4-bit float format rather than integer quantization.

**Implementation:**  
- Utilized primarily on NVIDIA GPUs supporting fp16/float4 operations [src/artifact/dequant.cpp:30-60]().  
- Dequantization and kernel support are provided in respective CUDA kernel files and prefixed in the GGUF reader.  

Sources:  
* [src/artifact/dequant.cpp:30-60]()  
* [src/prefill/prefill.cpp:40-80]()

---

## TQK / Trellis

**Definition:**  
TQK (Trellis Quantization) refers to high-compression trellis-coded quantization formats used in specialized model packs (such as DeepSeek-V4.1-Flash and Gyro sets) to minimize memory footprint while maintaining high fidelity.

**Implementation:**  
- Conversion and unpacking utilities reside in `tools/trellis/` and `src/dsv41/`.  
- Special kernels decode Trellis-quantized weights on-the-fly or load pre-converted layouts during engine initialization [src/dsv41/ds4_model.cu:1-40]().

Sources:  
* [CMakeLists.txt:95-102]()  
* [src/dsv41/ds4_model.cu:1-40]()

---

## S2

**Definition:**  
S2 is a specialized 2-bit quantization format used internally for key codes and scales in the PLE block and expert kernels.

**Implementation:**  
- Used in expert weight matrices and PLE lookup keys.  
- Efficient GPU kernels `s2_gemv` implement multiplication of S2 quantized weight blobs by activation vectors [include/strata/kernels/ple.hpp:40-50](), [src/prefill/kernels.cu:20-80]().  

Sources:  
* [include/strata/kernels/ple.hpp:40-50]()  
* [src/prefill/kernels.cu:20-80]()  

---

## GEMV / MMVQ

**Definition:**  
GEMV (General Matrix-Vector Multiplication) and MMVQ (Multi-Matrix Vector Quantization) are core linear algebra routines used for token decode and quantized weight-activation dot products.

**Implementation:**  
- Optimized GEMV kernels (`s2_gemv`, `bf16_gemv`, `s_gemv`) and MMVQ interleave paths (`native_mmvq`, `mmvq_il`) execute weight-matrix operations efficiently across CUDA, HIP, and CPU backends [src/prefill/gemm.cu:1-150](), [include/strata/kernels/qsa.hpp:10-50]().

Sources:  
* [src/prefill/gemm.cu:1-150]()  
* [include/strata/kernels/qsa.hpp:10-50]()  

---

## MoE (Mixture of Experts)

**Definition:**  
MoE is a neural network architecture variant where multiple expert subnetworks exist per layer. A router selects a subset of experts based on input to efficiently scale model capacity.

**Implementation:**  
- Strata's large MoE models feature hundreds of experts per layer distributed hierarchically across VRAM, RAM, and SSD tiers.  
- Routing decisions (top-K experts and weights) are computed via `native_router` [src/core/expert_source.cpp:1-320]().  
- Expert evaluation uses specialized kernels (`native_moe`, `shared_expert`, `s2_expert_grouped`) [src/core/layer.cpp:460-500]().  

Sources:  
* [src/core/expert_source.cpp:1-320]()  
* [src/core/layer.cpp:460-500]()  

---

## Expert Arena

**Definition:**  
A large block of page-locked pinned host RAM that holds the entirety of the experts across all layers, facilitating efficient transfers and memory sharing across GPUs.

**Implementation:**  
- `PinnedArena` in `include/strata/core/pinned.hpp` provides allocation, registration, and management of pinned host memory [include/strata/core/pinned.hpp:5-70]().  

Sources:  
* [include/strata/core/pinned.hpp:5-70]()  

---

## PLE (Pipelined Layer Embedding)

**Definition:**  
A sub-block of the model embedding layers implementing grouped normalization, n-gram embedding lookups, sigmoid gating, convolution, and post-processing for embeddings.

**Implementation:**  
- The PLE block inputs include n-gram embedding vectors, prior normalized residuals, and PLE weights [include/strata/kernels/ple.hpp:1-120]().  
- `ple_block()` performs embedding operations, gating, and produces intermediate states like `key`, `value`, and `gate`.

```mermaid
graph TD
  emb["2560-wide n-gram emb."]
  hidden["HC-dim residual stack"]
  hist["NG_HIST previous normalized rows"]
  weights["PleWeights"]
  emb --> ple_block["ple_block()"]
  hidden --> ple_block
  hist --> ple_block
  weights --> ple_block
  ple_block --> output["PleOut (key, value, gate, gated, norm, conv, result)"]
  ple_block --> scratch["Scratch workspace"]
```
*Title: PLE Block Data Flow*

Sources:  
* [include/strata/kernels/ple.hpp:1-120]()

---

## Engram

**Definition:**  
Engram refers to the n-gram memory subsystem (utilized in architectures like DeepSeek-V4.1-Flash) that stores precomputed n-gram rows and embedding lookup tables in FP8 tables for direct retrieval [src/dsv41/ds4_model.cu:1-40]().

**Implementation:**  
- Engram readers fetch rows from dedicated SSD/RAM stores to supplement hidden states at layers 1 and 14 without full model computation.

Sources:  
* [src/dsv41/ds4_model.cu:1-40]()
* [src/dsv41/ds4_engram_io.hpp:1-50]()

---

## QSA (Quantized Self-Attention)

**Definition:**  
QSA represents the quantized self-attention block responsible for attention scoring and context aggregation on quantized key/value caches [include/strata/kernels/qsa.hpp:1-98]().

**Implementation:**  
- Supports operations such as `kv_append`, `qsa_index`, `topk_512`, `kv_gather`, and `qsa_attend`.

```mermaid
graph TD
subgraph QSA_Decode_Layer ["QSA Decode Layer"]
  K["New Token Key/Value"] --> kv_append["kv_append"]
  I["Indexer Tail"] --> indexer_key_append["indexer_key_append"]
  Q["Query"] --> qsa_index["qsa_index"]
  qsa_index --> topk_512["topk_512"]
  topk_512 --> kv_gather["kv_gather"]
  kv_gather --> qsa_attend["qsa_attend"]
  qsa_attend --> qsa_gate_apply["qsa_gate_apply"]
  qsa_gate_apply --> Out["Attention Output"]
end
```
*Title: QSA Layer Components and Data Flow*

Sources:  
* [include/strata/kernels/qsa.hpp:1-98]()

---

## GDN (Gated Data Normalization)

**Definition:**  
GDN is a normalization technique used inside the model, particularly in gated recurrence and PLE blocks, combining feature normalization with gating.

**Implementation:**  
- Implemented as fused kernels (`fused_gdn`, `gdn_chunk`, `gdn_tc`) and native kernels across backends [src/prefill/kernels.cu:70-140]().

Sources:  
* [src/prefill/kernels.cu:70-140]()  

---

## GR (Gated Recurrence)

**Definition:**  
GR is a gated recurrent unit specialized for sequences within the transformer, facilitating gating, normalization, and state updates.

**Implementation:**  
- Implemented with fused and native CUDA kernels (`fused_gr`, `native_gr_postops`) optimized for performance [src/prefill/kernels.cu:70-140]().

Sources:  
* [src/prefill/kernels.cu:70-140]()  

---

## MTP (Multi-Tier Paging / Multi-Token Prediction)

**Definition:**  
In Strata, MTP serves dual roles: multi-tier paging for expert offloading/fetching (`src/core/mtp.cpp`) and multi-token prediction as a speculative drafting mechanism [src/core/mtp.cpp:1-150]().

**Implementation:**  
- MTP drafters execute lightweight auxiliary head passes to propose subsequent tokens during speculative decoding.

Sources:  
* [src/core/mtp.cpp:1-150]()  
* [include/strata/core/mtp.hpp:1-60]()  

---

## DSpark

**Definition:**  
DSpark is a specialized speculative decoding or acceleration subsystem integrated within Project Maya / DeepSeek V4.1 engines to optimize proposal acceptance rates.

**Implementation:**  
- Coordinates multi-token candidate generation and validation alongside model steps in `src/dsv41/` [src/dsv41/ds4_model.cu:1-40]().

Sources:  
* [src/dsv41/ds4_model.cu:1-40]()

---

## DFlash2

**Definition:**  
DFlash2 is an advanced flash-decoding and speculation optimization kernel module (`src/core/dflash2.hpp`) used for high-speed speculative verification passes.

**Implementation:**  
- Conditionally compiled via `STRATA_HAVE_DFLASH2` to accelerate draft verification and attention loops [src/program/generate.cpp:74-77]().

Sources:  
* [src/program/generate.cpp:74-77]()
* [src/kernels/dflash2.hpp:1-50]()

---

## sFNX / All-Cards Split

**Definition:**  
Derived from sFNX, the all-cards split engine (`src/split/`) gives every GPU card a slice of *every* layer instead of splitting layers sequentially across cards. Cards exchange layer sums via page-locked host memory.

**Implementation:**  
- Controlled by `strata_control/split_engine.py` which decides when auto-start is appropriate [strata_control/split_engine.py:1-40]().
- Uses standard protocols (`--serve` stdio protocol with commands like `GEN`, `BGEN`, `BT`, `BDONE`) [src/dsv41/ds4_main.cpp:5-23]().

Sources:  
* [strata_control/split_engine.py:1-40]()
* [src/split/src/engine.cu:1-100]()

---

## pf_ring

**Definition:**  
`pf_ring` (`pf_common.cuh`) implements chunked distributed prefill ring collectives (reduce-scatter and all-gather operations) for the all-cards split engine.

**Implementation:**  
- Plans ring operations (`PACK`, `ADD`, `SEND`, `PASS`, `SIGNAL`, `WAIT`, `OUT`, `GADD`) to coordinate multi-card parallel chunked prefill phases [src/split/src/prefill.cu:1-80]().

Sources:  
* [src/split/src/prefill.cu:1-80]()

---

## spec_accept (Speculative Acceptance)

**Definition:**  
Ratio of drafted tokens accepted from the speculative decoding process relative to drafts generated, indicating quality and throughput efficiency.

**Implementation:**  
- Calculated during speculative decoding controllers in `src/spec/controller.cpp` [src/spec/controller.cpp:20-73]().

Sources:  
* [src/spec/controller.cpp:20-73]()

---

## vram_slots

**Definition:**  
Conceptual allocation units defining how many expert slots (fixed-size memory blobs) reside in GPU VRAM for expert execution.

**Implementation:**  
- Governs VRAM budgeting for experts, adapting dynamically based on available GPU VRAM and quantization blob sizes [src/prefill/prefill.cpp:100-150]().

Sources:  
* [src/prefill/prefill.cpp:100-150]()

---

## Prefill vs Decode

**Definition:**  
Two fundamental phases in the inference pipeline:
- **Prefill:** Batch processing of the entire input prompt, producing initial model states; high-throughput, GPU-intensive [src/prefill/prefill.cpp:10-150]().  
- **Decode:** Autoregressive generation phase producing tokens one at a time following prefill [src/program/generate.cpp:1-140]().

Sources:  
* [src/prefill/prefill.cpp:10-150]()  
* [src/program/generate.cpp:1-140]()  

---

## Pinned Memory

**Definition:**  
Page-locked host memory that cannot be paged out, allowing direct DMA access by the GPU resulting in lower latency transfers [src/core/pinned.cu:1-100]().

**Implementation:**  
- Managed by `PinnedArena` in `include/strata/core/pinned.hpp` to reduce CPU overhead during memory copies.

Sources:  
* [src/core/pinned.cu:1-100]()  
* [include/strata/core/pinned.hpp:20-70]()

---

## CUDA Graph

**Definition:**  
A recorded graph of CUDA kernel launches and memory operations that can be executed repeatedly to reduce runtime CPU overhead.

**Implementation:**  
- Captured in `src/core/graph.cpp` to enable low-overhead replay of token generation steps [src/core/graph.cpp:1-146]().

Sources:  
* [src/core/graph.cpp:1-146]()  

---

## HIP / gfx

**Definition:**  
HIP is AMD’s GPU platform API; `gfx` is the naming scheme for AMD GPU architectures (e.g., gfx906, gfx1100).

**Implementation:**  
- Implemented via compatibility layers in `include/strata/platform/hip_compat.hpp` and `src/hip/` [docs/AMD_HIP.md:1-60]().

Sources:  
* [docs/AMD_HIP.md:1-60]()  
* [src/prefill/gemm.cu:40-140]()

---

## RCCL

**Definition:**  
ROCm Communication Collectives Library (RCCL) is AMD's equivalent of NCCL, used for multi-GPU communication and collectives in AMD HIP builds.

**Implementation:**  
- Dynamically loaded and utilized during multi-card split engine ring operations [src/split/src/prefill.cu:1-80]().

Sources:  
* [src/split/src/prefill.cu:1-80]()

---

## SYCL / XMX / ESIMD

**Definition:**  
SYCL is a cross-vendor C++ parallel programming standard, XMX is Intel's matrix accelerator extension, and ESIMD is explicit SIMD programming for Intel GPUs.

**Implementation:**  
- Living in the `sycl/` subtree, utilizing oneAPI and specialized MoE kernels for Intel Arc hardware [sycl/src/prefill/prefill.cpp:1-140]().

Sources:  
* [sycl/src/prefill/prefill.cpp:1-140]()  

---

## Metal / MTLBuffer

**Definition:**  
Apple Metal is the GPU low-level API for Apple Silicon; `MTLBuffer` represents GPU buffer resources in Metal.

**Implementation:**  
- Managed in the `metal/` subtree and `metal/src/engine/window.cpp` for prompt streaming and decoding windows [metal/src/engine/window.cpp:1-120]().

Sources:  
* [metal/src/engine/window.cpp:1-120]()  
* [include/strata/core/pinned.hpp:40-70]()  

---

## sm_120

**Definition:**  
Denotes NVIDIA compute capability 12.0 architecture (e.g., RTX 50 series “Blackwell”), targeted for advanced CUDA kernel features and optimizations.

**Implementation:**  
- Enforced and configured within `CMakeLists.txt` to enable advanced tensor core features [CMakeLists.txt:7-20]().

Sources:  
* [CMakeLists.txt:7-20]()  

---

## Parity Test

**Definition:**  
Automated tests that compare GPU/accelerated kernels against reference scalar CPU implementations to validate correctness and numerical parity.

**Implementation:**  
- Implemented across `tests/` and kernel verification binaries (`src/kernels/verify_kernels.cu`) [src/kernels/verify_kernels.cu:1-80]().

Sources:  
* [src/kernels/verify_kernels.cu:1-80]()  
* [tests/cuda/prefill_mmq_kquant_test.cpp:1-80]()

---

## Layer Split

**Definition:**  
A pipeline parallelism technique splitting the model’s layers across multiple GPUs, each responsible for a subset of layers and their experts [docs/MULTI_GPU.md:1-50]().

**Implementation:**  
- Intermediate states pass between GPUs at verify window boundaries while sharing the global expert arena.

```mermaid
graph TD
  InputTokens["Input Token(s)"] --> GPU1["GPU #1: Layers 0..K-1"]
  GPU1 --> GPU2["GPU #2: Layers K..N-1"]
  GPU2 --> GPU3["GPU #N: Layers N..Last"]
  GPU3 --> OutputHead["Output Head + Draft Layer"]

  subgraph Per_GPU_Memory ["Per-GPU Memory"]
    GPU1Mem["Dense Weights, KV Cache, Expert Cache"]
    GPU2Mem["Dense Weights, KV Cache, Expert Cache"]
    GPU3Mem["Dense Weights, KV Cache, Expert Cache"]
  end

  subgraph Shared_Host_Memory ["Shared Host Memory"]
    ExpertArena["Expert Arena (All Experts)"]
  end

  ExpertArena -.-> GPU1
  ExpertArena -.-> GPU2
  ExpertArena -.-> GPU3
```
*Title: Multi-GPU Layer Split Architecture*

Sources:  
* [docs/MULTI_GPU.md:1-50]()  
* [src/core/expert_source.cpp:80-120]()

---

## Conversation Cache

**Definition:**  
Mechanism to cache conversation state snapshots, including prompt tokens and partial model states, enhancing reuse and speed for long-context interactions.

**Implementation:**  
- Managed via `conversation_cache`, `conversation_snapshot`, and related classes in `src/core/` [src/core/conversation_snapshot.cpp:1-100]().

Sources:  
* [src/core/conversation_snapshot.cpp:1-100]()  

---

## Replicas

**Definition:**  
Data-parallel replicas of the Strata engine serving concurrent requests across multiple GPUs or GPU groups, with affinity and prompt cache mechanisms.

**Implementation:**  
- Implemented in `serve/replicas.py` using `Router` and `ReplicaEngine` abstractions [serve/replicas.py:1-180]().

Sources:  
* [serve/replicas.py:1-180]()

---

## MCP

**Definition:**  
Model Context Protocol (or Master Control Program interface) enabling external AI assistants and client software to interact with Strata's tools and server endpoints.

**Implementation:**  
- Implemented in `serve/mcp.py` and `tools/strata_mcp.py`, providing structured JSON-RPC control tools [serve/mcp.py:1-100](), [tools/strata_mcp.py:1-50]().

Sources:  
* [serve/mcp.py:1-100]()  
* [tools/strata_mcp.py:1-50]()

---

## Harness / DSH

**Definition:**  
Refers to the DeepSeek Harness (DSH) and agent integration bridge (`apps/host/server/agent/*`) that manages evaluation sessions, mode presets, and streaming chat APIs.

**Implementation:**  
- Controls agent turns, timeskip forks, web search integration, and strata-gate approvals.

Sources:  
* [apps/host/server/native-control.mjs:1-50]()

---

## Strata Control

**Definition:**  
The underlying Python control plane (`strata_control/`) responsible for hardware detection, auto-tuning, engine lifecycle management, and feeds [setup.py:65-75]().

**Implementation:**  
- Bridge modules (`apps/host/server/native-control.mjs`) communicate with Strata Control via JSON-RPC.

Sources:  
* [setup.py:65-75]()
* [strata_cli/launch/runner.py:1-25]()

---

## Preset

**Definition:**  
A pre-configured set of performance, memory, and runtime arguments stored in the shared presets store, applied during startup or auto-tuning.

**Implementation:**  
- Managed by tuning modules in `strata_control/` and selected via the TUI or run config generator [strata_cli/launch/runner.py:1-25]().

Sources:  
* [strata_cli/launch/runner.py:1-25]()

---

## Verdict

**Definition:**  
The fit evaluation outcome computed during hardware probing and catalog checks (e.g., whether a model tier fits comfortably, requires SSD offload, or is unsupported).

**Implementation:**  
- Displayed in setup flows and TUI catalog screens (`strata_cli/launch/catalog.py`) [strata_cli/launch/catalog.py:1-35]().

Sources:  
* [strata_cli/launch/catalog.py:1-35]()

---

## Packaged Mode

**Definition:**  
An operational mode (`STRATA_CONTROL_INSTALL=1`) where the desktop application runs using a bundled Python environment and isolated user data directories without requiring local source compilation [setup.py:75-85]().

**Implementation:**  
- Configures paths relative to user home directories and delegates execution to prebuilt engine components.

Sources:  
* [setup.py:75-85]()

---

# Summary

This glossary comprehensively details central Strata terminology, emphasizing memory management, quantization formats, expert systems, kernel execution, and cross-platform backend support. It links conceptual terms to critical codebase locations for development and troubleshooting.