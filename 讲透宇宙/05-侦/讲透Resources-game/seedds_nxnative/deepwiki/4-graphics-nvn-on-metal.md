<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 4 Graphics: NVN on Metal · fetched 2026-11-16 -->

# Graphics: NVN on Metal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [dm/games/0100A7C01B792000/README.md](dm/games/0100A7C01B792000/README.md)
- [dm/games/0400486024DEC000/README.md](dm/games/0400486024DEC000/README.md)
- [dm/gfx/README.md](dm/gfx/README.md)
- [dm/gfx/msl/deswz.metal](dm/gfx/msl/deswz.metal)
- [dm/gfx/nvn/dmsh_chain.h](dm/gfx/nvn/dmsh_chain.h)
- [dm/gfx/nvn/hle_nvn.c](dm/gfx/nvn/hle_nvn.c)
- [dm/gfx/nvn/nvn_geometry.inc](dm/gfx/nvn/nvn_geometry.inc)
- [dm/gfx/nvn/nvn_mtl.m](dm/gfx/nvn/nvn_mtl.m)
- [dm/gfx/nvn/nvn_obj.h](dm/gfx/nvn/nvn_obj.h)
- [dm/gfx/nvn/nvn_rec.h](dm/gfx/nvn/nvn_rec.h)
- [dm/gfx/tests/.gitignore](dm/gfx/tests/.gitignore)
- [dm/gfx/tests/Makefile](dm/gfx/tests/Makefile)
- [dm/gfx/tests/t_cpu_storage.m](dm/gfx/tests/t_cpu_storage.m)
- [dm/gfx/tests/t_nvn.c](dm/gfx/tests/t_nvn.c)
- [dm/gfx/tests/t_pso_archive.m](dm/gfx/tests/t_pso_archive.m)
- [dm/gfx/tests/t_pso_stall.m](dm/gfx/tests/t_pso_stall.m)
- [dm/gfx/tests/t_readback.m](dm/gfx/tests/t_readback.m)
- [dm/gfx/tests/t_ubc_wait.m](dm/gfx/tests/t_ubc_wait.m)
- [dm/gfx/tests/test_dmsh_ampere_mem.py](dm/gfx/tests/test_dmsh_ampere_mem.py)
- [dm/gfx/tests/test_pso_archive.py](dm/gfx/tests/test_pso_archive.py)
- [dm/gfx/tools/dmsh_build.py](dm/gfx/tools/dmsh_build.py)
- [dm/gfx/tools/dmsh_chain.lock](dm/gfx/tools/dmsh_chain.lock)
- [dm/gfx/tools/dmsh_chain.py](dm/gfx/tools/dmsh_chain.py)
- [docs/agents/symptoms.md](docs/agents/symptoms.md)
- [docs/env_switches.tsv](docs/env_switches.tsv)
- [docs/reference/frame-rate.md](docs/reference/frame-rate.md)
- [docs/reference/nvn-objects.md](docs/reference/nvn-objects.md)
- [docs/reference/rendering.md](docs/reference/rendering.md)
- [docs/reference/shaders.md](docs/reference/shaders.md)

</details>



## Purpose and Scope

The graphics subsystem in `nxnative` intercepts the Nintendo Switch's native `NVN` graphics interface calls and maps them directly onto Apple's `Metal` framework on Apple Silicon [dm/gfx/nvn/hle_nvn.c:1-8](). Rather than running a dynamic runtime JIT emulator for graphics, the host intercepts initialization (`nvnBootstrapLoader`), records NVN commands into host-managed buffers, and replays them using Metal command encoders [dm/gfx/nvn/hle_nvn.c:1-8](), [dm/gfx/nvn/nvn_mtl.m:1-109](). Furthermore, shaders are translated offline into Metal Shading Language (`MSL`) libraries, eliminating on-device driver compilation overhead [dm/gfx/tools/dmsh_build.py:1-15]().

This is a parent page providing an architectural overview of the graphics layer. Detailed technical breakdowns are located in the child pages:
- [NVN HLE Interface Layer](#4.1) — Interception, thunks, object models, and command recording.
- [Metal 4 Execution Backend](#4.2) — `nvn_mtl.m` submission, residency, argument tables, and caches.
- [Textures, Formats and Deswizzling](#4.3) — Tegra block-linear deswizzle, BC decoding, and format mapping.
- [Offline Shader Translation Chain](#4.4) — Container parsing, `dmsh_xlate`, SPIR-V to MSL compilation, and versioning.
  - [Pipeline State Objects and Offline PSO Baking](#4.4.1) — Archive generation, manifests, and stutter avoidance.
  - [Vulkan and OpenGL Guest Backends](#4.4.2) — Non-NVN paths via HLE wrappers and translation tools.
- [Graphics Diagnostics and Tests](#4.5) — `DM_NVN_*` flags, TBDR budgeting, and the `dm/gfx/tests` unit test suite.

Sources: [dm/gfx/nvn/hle_nvn.c:1-8](), [dm/gfx/nvn/nvn_mtl.m:1-109](), [dm/gfx/tools/dmsh_build.py:1-15]()

---

## High-Level Graphics Architecture

The graphics subsystem operates across two major boundaries: a record-time HLE layer running on guest threads, and a replay-time Metal backend executing on the GPU command queue [dm/gfx/nvn/hle_nvn.c:1-15](). 

Graphics Stack Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["NVN API Interception"] --> B["Command & Object Recording"]
        B --> C["Metal Command Replay"]
        D["Offline Shader Chain"] --> C
        E["Texture Deswizzling"] --> C
    end
    subgraph "Code Entity Space"
        A1["hle_nvn.c"] --> B1["nvn_obj.h"]
        B1 --> C1["nvn_mtl.m"]
        D1["dmsh_build.py"] --> C1
        E1["nvn_deswizzle.c"] --> C1
    end
```

Sources: [dm/gfx/nvn/hle_nvn.c:1-15](), [dm/gfx/nvn/nvn_mtl.m:1-109](), [dm/gfx/tools/dmsh_build.py:1-15]()

---

## 4.1 NVN HLE Interface Layer

The host intercepts the game's entry point by overriding `nvnBootstrapLoader`, blocking any execution of the original Switch graphics driver [dm/gfx/nvn/hle_nvn.c:1-8](). Function pointers are resolved across 523 names through generated assembly thunks which track call metrics before delegating to the HLE implementation in `hle_nvn.c` [dm/gfx/nvn/hle_nvn.c:44-60](). 

Objects are stored in-place within memory allocated by the guest according to strict layouts defined in `nvn_obj.h`, validated via compile-time assertions [dm/gfx/nvn/hle_nvn.c:1-15](). Command streams are recorded into guest-provided command memory buffers and processed later during command submission [dm/gfx/nvn/hle_nvn.c:1-8]().

For details, see [NVN HLE Interface Layer](#4.1).

Sources: [dm/gfx/nvn/hle_nvn.c:1-60]()

---

## 4.2 Metal 4 Execution Backend

The replay layer, implemented in `nvn_mtl.m`, consumes the recorded NVN command streams and translates them into Apple Metal operations [dm/gfx/nvn/nvn_mtl.m:1-15](). Memory pools are mapped as zero-copy `MTLBuffer` objects where GPU addresses directly equate to CPU pointers, leveraging unified memory architectures [dm/gfx/nvn/nvn_mtl.m:1-50](). 

Pipelines and depth-stencil states are managed via local caches keyed by state hashes, pre-warmed using PSO manifests at initialization [dm/gfx/nvn/nvn_mtl.m:1-109](). Presentation is driven by drawing swapchain textures into a `CAMetalLayer` managed by the pacing implementation [dm/gfx/nvn/nvn_mtl.m:1-15]().

For details, see [Metal 4 Execution Backend](#4.2).

Sources: [dm/gfx/nvn/nvn_mtl.m:1-109]()

---

## 4.3 Textures, Formats and Deswizzling

Game assets package textures in Tegra block-linear tiling formats. The graphics subsystem implements robust deswizzling routines under `dm/gfx/tex/` to unpack and convert these structures into standard Metal-compatible formats either via CPU routines or GPU compute shaders prior to upload [dm/gfx/nvn/nvn_mtl.m:25-28](). Block compression (BC) decoders and format translation tables handle the impedance mismatch between Switch texture formats and Apple Silicon capabilities.

For details, see [Textures, Formats and Deswizzling](#4.3).

Sources: [dm/gfx/nvn/nvn_mtl.m:25-28]()

---

## 4.4 Offline Shader Translation Chain

Shader binaries from the Nintendo Switch are translated offline through a C# toolchain powered by Ryujinx's translation libraries (`tools/dmsh_xlate`), followed by `spirv-cross` to emit Metal Shading Language (`MSL`), which is compiled into `.metallib` archives using `xcrun metal` [dm/gfx/tools/dmsh_build.py:1-15]().

Shader Translation and Chain Verification Pipeline
```mermaid
graph LR
    subgraph "Offline Translation Space"
        S1["shader_split.py"] --> S2["dmsh_xlate"]
        S2 --> S3["spirv-cross"]
        S3 --> S4["xcrun metal"]
    end
    subgraph "Runtime Verification Space"
        R1["dmsh_chain.lock"] --> R2["dmsh_chain.py"]
        R2 --> R3["dmsh_chain.h"]
    end
```

The pipeline relies on `dmsh_build.py` [dm/gfx/tools/dmsh_build.py:1-10](), shader maps, and shader facts to maintain parameter fidelity. A strict versioning protocol dictated by `dmsh_chain.lock` and `dmsh_chain.h` ensures compiled libraries match the active host binary version [dm/gfx/nvn/dmsh_chain.h:1-3](), [dm/gfx/tools/dmsh_build.py:20-26]().

For details, see [Offline Shader Translation Chain](#4.4).

Sources: [dm/gfx/tools/dmsh_build.py:1-30](), [dm/gfx/nvn/dmsh_chain.h:1-3]()

---

### 4.4.1 Pipeline State Objects and Offline PSO Baking

To eliminate runtime compilation stutter, pipeline state objects (PSOs) are pre-baked using offline archives, state pairs, and manifest files. These caches ensure that hybrid pipelines are fully loaded prior to first launch.

For details, see [Offline Shader Translation Chain](#4.4).

Sources: [dm/gfx/tools/dmsh_build.py:1-20]()

---

### 4.4.2 Vulkan and OpenGL Guest Backends

Non-NVN titles that rely on Vulkan or OpenGL guest APIs are routed through dedicated translation adapters and conversion pathways (`vk_shaders.py` and `gl_shaders.py`).

For details, see [Offline Shader Translation Chain](#4.4).

Sources: [dm/gfx/tools/dmsh_build.py:1-20]()

---

## 4.5 Graphics Diagnostics and Tests

To ensure correctness across complex frame workloads, the subsystem provides extensive diagnostics flags (`DM_NVN_*` switches, pass dumping, and highlight logging) alongside a native unit test suite located under `dm/gfx/tests/` [dm/gfx/tests/Makefile:1-30](). These tests validate memory protection bindings, dirty-slot race conditions, deswizzle correctness, and tile-based deferred rendering (TBDR) memory budgeting [dm/gfx/tests/Makefile:35-90]().

For details, see [Graphics Diagnostics and Tests](#4.5).

Sources: [dm/gfx/tests/Makefile:1-90]()

---

