<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 8 DeepSeek-V4.1 Engine (maya-ds4) · fetched 2026-11-19 -->

# DeepSeek-V4.1 Engine (maya-ds4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DETAILS.md](docs/DETAILS.md)
- [metal/include/metal_compat/ds4_vision_metal.h](metal/include/metal_compat/ds4_vision_metal.h)
- [metal/src/engine/ds4_vision_metal.cpp](metal/src/engine/ds4_vision_metal.cpp)
- [metal/src/engine/msl/ds4_vision.metal](metal/src/engine/msl/ds4_vision.metal)
- [metal/src/engine/msl/ds4_vision_mpp.metal](metal/src/engine/msl/ds4_vision_mpp.metal)
- [packaging/mac/build_dsv41_engine.sh](packaging/mac/build_dsv41_engine.sh)
- [src/dsv41/ds4_evt.hpp](src/dsv41/ds4_evt.hpp)
- [src/dsv41/ds4_main.cpp](src/dsv41/ds4_main.cpp)
- [src/dsv41/ds4_model.cu](src/dsv41/ds4_model.cu)
- [src/dsv41/ds4_model.hpp](src/dsv41/ds4_model.hpp)
- [src/dsv41/ds4_vision.cu](src/dsv41/ds4_vision.cu)
- [tests/dsv41/evt_test.cpp](tests/dsv41/evt_test.cpp)
- [third_party/antirez-ds4/LICENSE](third_party/antirez-ds4/LICENSE)
- [third_party/antirez-ds4/NOTICE.md](third_party/antirez-ds4/NOTICE.md)
- [third_party/project-maya/NOTICE.md](third_party/project-maya/NOTICE.md)

</details>



The DeepSeek-V4.1 Engine (`src/dsv41` and `tools/dsv41`) implements the Project Maya port running DeepSeek-V4.1-Flash [src/dsv41/ds4_model.cu:1-15](), [third_party/project-maya/NOTICE.md:1-5](). It enables ultra-large Mixture-of-Experts (MoE) models to run efficiently on consumer and workstation hardware through tiered GPU/CPU/SSD offloading, Engram n-gram memory, and DSpark speculative decoding.

This is a parent page providing a high-level architectural overview of the DeepSeek-V4.1 engine integration within Strata. For granular technical details, implementation specifics, and performance tuning, refer to the linked child pages.

---

## 8.1 ds4 Model, Kernels and Serving

The core model orchestrator (`strata::ds4::Model`) manages the complete inference lifecycle including weights loading, state advancement, token feeding, sampling, drafting, and verification passes [src/dsv41/ds4_model.cu:1-20](), [src/dsv41/ds4_model.hpp:24-77](). The `ds4_main` binary provides a command-line interface supporting standalone generation, logit dumping, and a persistent `--serve` protocol compatible with Strata's HTTP server backend [src/dsv41/ds4_main.cpp:1-20]().

Architecturally, the engine handles hyper-connections, attention splitting mechanisms, vision inputs, and backend-specific finishers across CUDA, HIP, and Metal execution targets [src/dsv41/ds4_model.cu:5-15](), [metal/src/engine/ds4_vision_metal.cpp:1-15]().

```mermaid
graph TD
    Client["Client / Server (serve/server.py)"] -->|"stdin/stdout (--serve)"| Main["ds4_main.cpp:ds4_main"]
    Main --> Model["ds4_model.cu:strata::ds4::Model"]
    Model --> StepLoop["ds4_model.cu:step()"]
    StepLoop --> Kernels["ds4_kernels.cuh:ds4_launch"]
    Kernels --> Vision["ds4_vision.cu:encode"]
```

For details, see [ds4 Model, Kernels and Serving](#8.1).

Sources: `src/dsv41/ds4_model.cu:1-20](), `src/dsv41/ds4_main.cpp:1-20](), `src/dsv41/ds4_model.hpp:24-77](), `metal/src/engine/ds4_vision_metal.cpp:1-15]()

---

## 8.2 Expert Store, Engram and I/O Tiers

DeepSeek-V4.1 relies on a tiered memory structure where thousands of routed experts reside on high-speed SSD storage or system RAM, streamed dynamically into GPU memory on demand. The `ExpertStore` and `IoQueue` use direct operating system I/O primitives (`os::open_direct`, `os::pread_direct`) to bypass OS page cache bottlenecks during heavy expert streaming [third_party/project-maya/NOTICE.md:17-27]().

Additionally, the Engram subsystem provides n-gram row caching and fast retrieval tables [src/dsv41/ds4_model.cu:6-7](), working alongside specialized GGUF packaging structures to maximize throughput under memory-constrained environments.

```mermaid
graph TD
    Router["ds4_model.cu:routed_experts"] --> Store["ds4_store.hpp:ExpertStore"]
    Store --> IoQ["ds4_os.hpp:IoQueue"]
    IoQ --> DirectIO["ds4_os.hpp:os::pread_direct"]
    DirectIO --> Pool["ds4_pool.hpp:ds4_pool"]
    Pool --> PCIe["ds4_pcie.cuh:ds4_pcie_stream"]
```

For details, see [Expert Store, Engram and I/O Tiers](#8.2).

Sources: `src/dsv41/ds4_model.cu:6-12](), `third_party/project-maya/NOTICE.md:17-27]()

---

## 8.3 DS4 Quantization: IQ, Trellis and Packing Tools

To fit massive parameter counts into restricted consumer VRAM footprints, the DeepSeek engine implements advanced quantization formats including IQ-quants, Trellis Quantized Kernels (TQK), and EXL3 layouts [src/dsv41/ds4_model.cu:21-30](), [packaging/mac/build_dsv41_engine.sh:1-20](). The `tools/dsv41` utility suite provides conversion, quantization folding, packing, and importance matrix generation (`make_imatrix`) pipelines [packaging/mac/build_dsv41_engine.sh:50-65]().

For details, see [DS4 Quantization: IQ, Trellis and Packing Tools](#8.3).

Sources: `src/dsv41/ds4_model.cu:21-30](), `packaging/mac/build_dsv41_engine.sh:1-65]()

---

## 8.4 DS4 Fitting, Tuning and Engine Install

Hardware auto-detection and runtime fitting heuristics are managed via `strata_control/dsv41_fit.py` and `dsv41_engine.py`. These modules evaluate available VRAM, system memory, and storage bandwidth to establish optimal expert thread allocations, prefill chunk sizes, and top-k expert thresholds via `strata::ds4::experts_per_word` rules [src/dsv41/ds4_model.hpp:30-55](). Tuning scripts (`tools/dsv41/tune.py`) calibrate runtime parameters for specific hardware profiles.

For details, see [DS4 Fitting, Tuning and Engine Install](#8.4).

Sources: `src/dsv41/ds4_model.hpp:30-55]()

---

