<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 5 Qwen Core Runtime Engine · fetched 2026-11-19 -->

# Qwen Core Runtime Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/strata/core/arch_defaults.hpp](include/strata/core/arch_defaults.hpp)
- [include/strata/core/gfx12_extra.hpp](include/strata/core/gfx12_extra.hpp)
- [include/strata/core/verify.hpp](include/strata/core/verify.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/core/arch_defaults.cpp](src/core/arch_defaults.cpp)
- [src/core/arch_defaults_test.cpp](src/core/arch_defaults_test.cpp)
- [src/core/gfx12_extra_test.cpp](src/core/gfx12_extra_test.cpp)
- [src/core/verify.cpp](src/core/verify.cpp)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)

</details>



This page provides a high-level overview of the Core Runtime Engine, implemented primarily in the `src/core` directory and exposed via `include/strata/core` headers [include/strata/core/layer.hpp:1-6](). The core runtime engine is central to orchestrating sessions, managing layers, handling device and memory allocations, CUDA graph capture, and expert/conversation caching.

As a *parent* page, this document directs to specialized child pages for in-depth coverage:
- [Session and Layer Execution](#5.1)
- [Expert Cache and Streaming](#5.2)
- [Device, Memory and CUDA Graphs](#5.3)
- [Multi-GPU and Remote Experts](#5.4)
- [Conversation Cache and Snapshots](#5.5)
- [All-Cards Split Engine (sFNX)](#5.6)

---

## 5.1 Session and Layer Execution

At the heart of Strata’s runtime is the session, managed by `SessionState`, controlling sequence execution across model layers [include/strata/core/session.hpp:55-130](). Each token flows through layers handled by `session.cpp`, `layer.cpp`, `native_dense`, `native_head`, and `weights` [src/program/generate.cpp:44-47](). Speculative decoding and verification windows are managed via `Verifier` and `MtpDrafter` [include/strata/core/verify.hpp:79-105](), [include/strata/core/mtp.hpp:35-105](), [src/core/mtp.cpp:1-169]().

```mermaid
%% Diagram 1: Session and Layer Execution Mapping %%
graph TD
    A["Natural Language Space: Session Loop"]
    B["Code Entity Space: SessionState"]
    C["Code Entity Space: Verifier"]
    D["Code Entity Space: MtpDrafter"]
    E["Code Entity Space: native_dense"]

    A -->|Orchestration| B
    B -->|Speculative verify window| C
    B -->|Multi-token prediction| D
    B -->|Dense projections| E
```
*Figure 1: Bridging Session execution to code entities like `SessionState`, `Verifier`, `MtpDrafter`, and `native_dense`.*

Sources: [src/program/generate.cpp:44-47](), [include/strata/core/session.hpp:55-130](), [include/strata/core/verify.hpp:79-105](), [include/strata/core/mtp.hpp:35-105](), [src/core/mtp.cpp:1-169]()

For details on decode loops, native dense/head layers, weights, MTP, verification windows, GPU graph capture, and CPU thread pools, see [Session and Layer Execution](#5.1).

---

## 5.2 Expert Cache and Streaming

The Mixture-of-Experts (MoE) mechanism distributes workloads across experts stored in VRAM, RAM, or SSD. Components like `expert_cache`, `expert_source`, pinned arenas (`pinned.hpp`), expert profiles, direct file IO, DMA batching, NUMA placement, and router lookahead manage residency and expert streaming [src/program/generate.cpp:24-41]().

```mermaid
%% Diagram 2: Expert Caching and Streaming Mapping %%
graph TD
    A["Expert Management Concepts"]
    B["Code Entity Space: expert_cache"]
    C["Code Entity Space: expert_source"]
    D["Code Entity Space: PinnedArena"]
    E["Code Entity Space: dma_batch"]

    A --> B
    B --> C
    B --> D
    B --> E
```
*Figure 2: Mapping expert caching and tiering concepts to `expert_cache`, `expert_source`, `PinnedArena`, and `dma_batch`.*

Sources: [src/program/generate.cpp:24-41](), [include/strata/core/expert_source.hpp:1-120](), [include/strata/core/pinned.hpp:1-72]()

For implementation specifics on expert caching, profiles, direct file IO, DMA batching, NUMA placement, and host memory limits, see [Expert Cache and Streaming](#5.2).

---

## 5.3 Device, Memory and CUDA Graphs

Device and memory management are handled via `device.cu`, `pinned.cu`, and `graph.cpp`. The runtime uses platform memory abstractions, VMM elastic VRAM allocation, `DeviceArena` bump allocators, memory guards, and `device_main` diagnostics to ensure safe, high-performance GPU utilization [src/program/generate.cpp:18-25](), [src/core/verify.cpp:115-132]().

Sources: [src/program/generate.cpp:18-25](), [src/core/verify.cpp:115-132]()

For details on device initialization, VMM elastic VRAM, `DeviceArena`, memory guards, and CUDA graph capture, see [Device, Memory and CUDA Graphs](#5.3).

---

## 5.4 Multi-GPU and Remote Experts

For scaling beyond a single device, Strata supports pipeline layer splitting across multiple GPUs (documented in `docs/MULTI_GPU.md`, `SECOND_GPU.md`, `SPLIT_SERVE.md`), utilizing `peer_experts`, `remote_experts`, handoff buffers, and split-stage verification protocols [src/program/generate.cpp:26-43]().

Sources: [src/program/generate.cpp:26-43](), [src/core/verify.cpp:115-116]()

Refer to [Multi-GPU and Remote Experts](#5.4) for pipeline layer splitting, inter-GPU peer protocols, and remote expert management.

---

## 5.5 Conversation Cache and Snapshots

Prompt reuse and state persistence are managed through conversation caches, snapshots, buffers, and memory structures (`conversation_cache`, `snapshot`, `buffer`, `state`, `file`, `memory`), enabling snapshot validation, soak/parity harnesses, and prompt cache tail management [src/program/generate.cpp:28-32]().

Sources: [src/program/generate.cpp:28-32]()

See [Conversation Cache and Snapshots](#5.5) for design and implementation details.

---

## 5.6 All-Cards Split Engine (sFNX)

Strata features an all-cards split engine architecture derived from sFNX (`src/split/`, `docs/SPLIT_ENGINE.md`), where every graphics card holds a fractional slice of every network layer. This tier relies on specific auto-start rules (such as dual-card compute capability 8.6/12.0 NVIDIA configurations or 4x gfx1201 AMD topologies), operating via the `sfnx --serve` standard I/O protocol (`GEN`, `BGEN`, `BT`, `BDONE`, `BYIELD`, `BSTOP`, `BADM`), driven by `strata_control/split_engine.py` and falling back through `serve/split.py` [CMakeLists.txt:1-106]().

Sources: [CMakeLists.txt:1-106]()

For complete details on split engine core scheduling, ring collectives, reduction paths, and distributed prefill kernels, see [All-Cards Split Engine (sFNX)](#5.6).

---

