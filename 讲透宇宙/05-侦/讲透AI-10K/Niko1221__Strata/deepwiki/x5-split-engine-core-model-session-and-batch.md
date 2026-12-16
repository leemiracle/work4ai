<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · extra page Split Engine Core: Model, Session and Batch · fetched 2026-11-19 -->

# Split Engine Core: Model, Session and Batch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/amd_split_report.yml](.github/ISSUE_TEMPLATE/amd_split_report.yml)
- [packaging/build_split_hip.sh](packaging/build_split_hip.sh)
- [serve/test_split_fallback.py](serve/test_split_fallback.py)
- [src/split/CMakeLists.txt](src/split/CMakeLists.txt)
- [src/split/src/batch.cpp](src/split/src/batch.cpp)
- [src/split/src/engine.cu](src/split/src/engine.cu)
- [src/split/src/engine.hpp](src/split/src/engine.hpp)
- [src/split/src/engine_common.cu](src/split/src/engine_common.cu)
- [src/split/src/engine_impl.hpp](src/split/src/engine_impl.hpp)
- [src/split/src/gdn_prompt.cuh](src/split/src/gdn_prompt.cuh)
- [src/split/src/gguf.cpp](src/split/src/gguf.cpp)
- [src/split/src/gguf.hpp](src/split/src/gguf.hpp)
- [src/split/src/hip/mma.h](src/split/src/hip/mma.h)
- [src/split/src/hip/selftest_policy.hpp](src/split/src/hip/selftest_policy.hpp)
- [src/split/src/model.cpp](src/split/src/model.cpp)
- [src/split/src/moe_mma.cu](src/split/src/moe_mma.cu)
- [src/split/src/moe_mma.cuh](src/split/src/moe_mma.cuh)
- [src/split/src/moe_mma_iq.cuh](src/split/src/moe_mma_iq.cuh)
- [src/split/src/selftest.cu](src/split/src/selftest.cu)
- [src/split/src/selftest.hpp](src/split/src/selftest.hpp)
- [src/split/src/session.cpp](src/split/src/session.cpp)
- [src/split/src/tensor_convert.hpp](src/split/src/tensor_convert.hpp)
- [src/split/tools/convert_dump.cpp](src/split/tools/convert_dump.cpp)
- [src/split/tools/selftest_main.cpp](src/split/tools/selftest_main.cpp)
- [src/split/tools/selftest_policy_test.cpp](src/split/tools/selftest_policy_test.cpp)
- [tests/split/convert_check.py](tests/split/convert_check.py)

</details>



The `src/split/` directory implements the opt-in **all-cards split engine** (derived from sFNX) [src/split/CMakeLists.txt:1-12](). Unlike traditional pipeline parallelism where consecutive layers reside on distinct physical devices, the split engine partitions **every single layer** across all available CUDA or HIP devices (2 to 4 cards). This document covers its build configuration, GGUF model ingestion, hardware topology validation, engine session lifecycle, and batch slot scheduling.

---

## 1. Build Architecture and Platform Compilation

The split engine builds as a standalone set of executables (`strata-split-2`, `strata-split-3`, `strata-split-4`) [src/split/CMakeLists.txt:92-97]() compiled explicitly for Linux under CUDA (`sm_86` or higher) [src/split/CMakeLists.txt:4-15]() or HIP (targeting AMD architectures like `gfx1201` for the Radeon AI PRO R9700 / RX 9070, `gfx1200`, and generic RDNA3 targets) [packaging/build_split_hip.sh:3-5]().

A defining constraint of the split engine architecture is that **no card ever writes directly into another card's VRAM** [src/split/CMakeLists.txt:9-11](). Instead, intermediate reductions and sum exchanges pass through page-locked host memory buffers [src/split/src/engine_common.cu:44-50](). Consequently, peer-to-peer access (`p2p`) is completely disabled, verified by static checks in build scripts and test suites [src/split/CMakeLists.txt:9-11](), [packaging/build_split_hip.sh:45-48]().

```mermaid
graph TD
    sub561_CMake["src/split/CMakeLists.txt"] -->|Defines| sub561_Bin[strata-split-N Executables]
    sub561_Bin -->|Compiles via Kparts| sub561_Kernels[src/split/src/kernels.cu]
    sub561_Bin -->|Links Engine Common| sub561_Common[src/split/src/engine_common.cu]
    sub561_Bin -->|Links Model Core| sub561_Model[src/split/src/model.cpp]
    sub561_Hip["packaging/build_split_hip.sh"] -->|Configures HIP| sub561_Bin
```
*Sources: [src/split/CMakeLists.txt:1-114](), [packaging/build_split_hip.sh:1-60]()*

---

## 2. Model Parsing and GGUF Ingestion

Model weights are read from standard GGUF files via `src/split/src/gguf.cpp` and `src/split/src/model.cpp` [src/split/CMakeLists.txt:66](). The model loader verifies structural metadata, validates tensor types (refusing unsupported types such as unhandled routed expert encodings), and handles tensor conversion layouts suitable for split tensor-core execution [serve/test_split_fallback.py:81-82]().

The ingestion workflow maps tensor shards across the designated card vector (`CardW`), setting up model hyper-parameters like vocabulary size, attention layers, rotary embedding bounds (`yarn_factor`, `yarn_orig`), and routed expert topologies [src/split/src/engine.cu:40-61]().

```mermaid
graph TD
    GGUFFile["GGUF Shard File"] -->|Parsed by| GgufCpp["src/split/src/gguf.cpp"]
    GgufCpp -->|Loads Tensors| ModelCpp["src/split/src/model.cpp"]
    ModelCpp -->|Allocates Shards| CardBuffers["CardW / CardBuf Arrays"]
```
*Sources: [src/split/CMakeLists.txt:66](), [src/split/src/model.cpp:1-149]*()

---

## 3. Hardware Topology and Card Validation

Before loading any model weights into device memory, `check_cards()` executes a strict validation sequence [src/split/src/model.cpp:100-147](). This prevents hard-to-diagnose downstream GPU faults by asserting compatibility early:

1. **Architecture Compatibility**: Verifies that device properties (`prop.major`, `prop.minor`, or AMD `gcnArchName`) match the compile-time target (`FNX_ARCH` or allowed HIP targets) [src/split/src/model.cpp:106-120]().
2. **IOMMU Domain Verification**: Under Linux sysfs (`/sys/bus/pci/devices/`), the engine reads the IOMMU group type for every participating device [src/split/src/model.cpp:42-76](). It requires an `identity` domain (e.g., booting with `iommu=pt`) to guarantee that host staging memory operations do not fault due to translation restrictions [src/split/src/model.cpp:72-76]().
3. **BAR1 Window Limits**: Asserts that BAR1 aperture sizes correctly cover device global memory thresholds unless explicitly bypassed via `FNX_SKIP_BAR1_CHECK` [src/split/src/model.cpp:79-102]().

```mermaid
graph TD
    CheckCards["check_cards() src/split/src/model.cpp"] -->|Probe Props| ArchCheck[Compute Capability / GCN Arch Match]
    CheckCards -->|Read Sysfs BDF| IOMMUCheck[Require Identity IOMMU Domain iommu=pt]
    CheckCards -->|Read Resource| Bar1Check[Verify BAR1 Memory Coverage]
    ArchCheck -->|Fail| RefuseRun[Throw std::runtime_error]
    IOMMUCheck -->|Fail| RefuseRun
    Bar1Check -->|Fail| RefuseRun
```
*Sources: [src/split/src/model.cpp:41-128]()*

---

## 4. Engine Lifecycle and Multi-Card Core

The main execution engine class `Engine` is defined in `src/split/src/engine.hpp` and implemented across `src/split/src/engine.cu` and `src/split/src/engine_common.cu` [src/split/CMakeLists.txt:65-67](), [src/split/src/engine.hpp:41-45](). 

### Sessions, Lanes, and Staging
- **Lanes**: The K/V cache paged pool supports multiple concurrent execution lanes (`add_lane()`, `use_lane()`) [src/split/src/engine_common.cu:175-190](). Switching lanes swaps context history, positions, and tags without reloading static weights [src/split/src/engine_common.cu:175-190]().
- **Staging Buffers**: Staging blocks (`STAGE_BYTES = 32 MiB`) manage asynchronous transfers between card VRAM and page-locked host memory halves [src/split/src/engine_common.cu:44-50]().
- **Graph Capture**: Execution graphs (`GraphSlot`) are captured per window layout size (`MAXT`) and updated in-place via `cudaGraphExecUpdate()` or reinstantiated when input geometries change [src/split/src/engine_common.cu:52-67](), [src/split/src/engine_impl.hpp:85-90]().

```mermaid
graph TD
    EngineInit["Engine::Engine() src/split/src/engine.cu"] -->|Allocates Streams & Events| CardBufAlloc["CardBuf Structures"]
    CardBufAlloc -->|Manages Paged K/V Pool| KVPages["KvPages / Paged Pool"]
    EngineWindow["Engine::window() / verify()"] -->|Selects Lane| LaneSwitch["Engine::use_lane()"]
    LaneSwitch -->|Executes Graph Slot| GraphExec["cudaGraphExecUpdate / Instantiate"]
```
*Sources: [src/split/src/engine_common.cu:52-190](), [src/split/src/engine.cu:31-126](), [src/split/src/engine_impl.hpp:18-90]()*

---

## 5. Slot Scheduling and Batch Decoding

Batch processing and speculative decoding slot management are handled by `src/split/src/batch.cpp` [src/split/CMakeLists.txt:67](). 

### BatchDecoder and Acceptance Statistics
- **`BatchDecoder`**: Coordinates multi-lane batched windows (`window()`) and tracks acceptance probabilities across speculation steps [src/split/src/batch.cpp:64-86]().
- **`reach_of()`**: Evaluates historical acceptance rates (`tried` vs `stood` vectors) using exponential decay smoothing (`DECAY = 0.99`) and fallback priors (`CHAIN_PRIOR = 0.7`, `LOOKUP_PRIOR = 0.8`) to dynamically scale speculative rollout depths [src/split/src/batch.cpp:12-37]().
- **Parameters**: Reads environment controls like `FNX_BATCH_DRAFTS`, `FNX_BATCH_HORIZON`, `FNX_BATCH_FIXED`, and `FNX_DRAFT_PEN` during initialization to adapt sampling and penalty applications [src/split/src/batch.cpp:70-85]().

```mermaid
graph TD
    BatchStart["BatchDecoder::window()"] -->|Collects Lane Rows| RowAssembly["Build Token & Row Arrays"]
    RowAssembly -->|Calls Engine Verification| EngineVerify["Engine::verify_rows()"]
    EngineVerify -->|Returns Accepted Tokens| AcceptanceEval["reach_of() / Slot Updates"]
```
*Sources: [src/split/src/batch.cpp:12-38](), [src/split/src/batch.cpp:64-144]()*

---

## 6. Storage and Kernel Self-Tests

- **Persistence (`store.cpp`)**: Manages model state persistence and session checkpoints [src/split/CMakeLists.txt:66]().
- **Kernel Self-Tests (`selftest.cu`)**: For HIP builds (e.g., AMD platforms), `selftest.cu` executes a micro-benchmark suite covering WMMA tensor emulation, routed expert tiles (`moe_mma.cuh`), dense GEMMs, dot-products (`dp4a`), and recurrent GDN steps against scalar reference implementations on the host [src/split/src/selftest.cu:1-145](). Any divergence exceeding tolerance bounds (`1e-4`) aborts initialization [src/split/src/selftest.cu:97]().

```mermaid
graph TD
    SelftestInit["selftest.cu / selftest_card()"] -->|Test WMMA| WMMATest[Tensor Core Emulation Check]
    SelftestInit -->|Test Expert| ExpertTest[Routed Expert Q8_0 Tile Check]
    SelftestInit -->|Test GDN| GDNTest[Recurrent State Step Check]
    WMMATest -->|Verify Tolerance| PassFail[Pass or Abort Initialization]
    ExpertTest -->|Verify Tolerance| PassFail
    GDNTest -->|Verify Tolerance| PassFail
```
*Sources: [src/split/src/selftest.cu:1-145]()*

---

