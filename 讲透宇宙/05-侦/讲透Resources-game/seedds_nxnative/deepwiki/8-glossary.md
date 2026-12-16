<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [dm/games/0100A00019DE0000/README.md](dm/games/0100A00019DE0000/README.md)
- [dm/games/0100A00019DE0000/game.tsv](dm/games/0100A00019DE0000/game.tsv)
- [dm/games/0100A00019DE0000/patches.py](dm/games/0100A00019DE0000/patches.py)
- [dm/games/0100A7C01B792000/README.md](dm/games/0100A7C01B792000/README.md)
- [dm/games/0400486024DEC000/README.md](dm/games/0400486024DEC000/README.md)
- [dm/games/README.md](dm/games/README.md)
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
- [dm/gfx/tools/shader_split.py](dm/gfx/tools/shader_split.py)
- [dm/host/probe.c](dm/host/probe.c)
- [dm/tools/docs_patches.py](dm/tools/docs_patches.py)
- [dm/tools/nso_match.py](dm/tools/nso_match.py)
- [dm/tools/patch_nso.py](dm/tools/patch_nso.py)
- [dm/tools/sdk_patches.py](dm/tools/sdk_patches.py)
- [dm/tools/tests/test_jump_copies.py](dm/tools/tests/test_jump_copies.py)
- [dm/tools/tests/test_nso_match.py](dm/tools/tests/test_nso_match.py)
- [dm/tools/tests/test_nsp_incremental.py](dm/tools/tests/test_nsp_incremental.py)
- [dm/tools/tests/test_patches.py](dm/tools/tests/test_patches.py)
- [docs/agents/01-extract.md](docs/agents/01-extract.md)
- [docs/agents/02-survey.md](docs/agents/02-survey.md)
- [docs/agents/03-bringup.md](docs/agents/03-bringup.md)
- [docs/agents/04-graphics.md](docs/agents/04-graphics.md)
- [docs/agents/05-debugging.md](docs/agents/05-debugging.md)
- [docs/agents/README.md](docs/agents/README.md)
- [docs/agents/game-patches.md](docs/agents/game-patches.md)
- [docs/agents/symptoms.md](docs/agents/symptoms.md)
- [docs/development.md](docs/development.md)
- [docs/env_switches.tsv](docs/env_switches.tsv)
- [docs/reference/frame-rate.md](docs/reference/frame-rate.md)
- [docs/reference/memory.md](docs/reference/memory.md)
- [docs/reference/nvn-objects.md](docs/reference/nvn-objects.md)
- [docs/reference/rendering.md](docs/reference/rendering.md)
- [docs/reference/rewriter.md](docs/reference/rewriter.md)
- [docs/reference/shaders.md](docs/reference/shaders.md)
- [scripts/build_ipa_from_nsp.py](scripts/build_ipa_from_nsp.py)

</details>



## Purpose and Scope

This document serves as the formal technical glossary for `nxnative`. It defines domain-specific terms, architectural concepts, file formats, and hardware abstractions used across the codebase. Each entry details the concept's role, underlying implementation mechanisms, and primary code pointers within the repository.

---

## 1. File Formats and Packaging

* **NSP (Nintendo Submission Package)**: The standard container format for Nintendo Switch titles, updates, and DLCs. Processed via `dm/tools/nx_extract` using LibHac to extract underlying NCAs [README.md:17]().
* **NCA (Nintendo Content Archive)**: Encrypted and structured container archives inside an NSP holding RomFS, ExeFS, or control data. Handled by `dm/tools/nx_extract` [README.md:17]().
* **ExeFS (Executable Filesystem)**: A subdirectory within an NCA containing executable modules (`main`, `sdk`, `subsdk*`) in NSO format, along with metadata files like `SdkAddonVersion`.
* **RomFS (Read-Only Filesystem)**: The asset filesystem of a game containing textures, models, scripts, and media archives. Mounted directly by the host runtime (`hle_fs.c`) or unpacked during IPA packaging (`build_ipa.sh`) [docs/development.md:10]().
* **AOC (Add-On Content)**: Downloadable content or expansion passes layered over the base game RomFS and save partitions during extraction and execution (`hle_fs.c`).
* **NACP (Nintendo Application Control Property)**: Metadata binary within the control NCA storing the application's name, display version, icon, and title ID (`dm/games/game.py`) [dm/games/README.md:29]().
* **IPA (iOS App Archive)**: The deployment package format for iOS/iPadOS, assembled by `scripts/build_ipa_from_nsp.py` and `dm/ios/tools/build_ipa.sh` [README.md:3](), containing the host binary (`dmhost`), rewritten modules, compiled Metal libraries (`.metallib`), and the RomFS directory.

Sources: [README.md:17](), [dm/games/README.md:29](), [docs/development.md:10]()

---

## 2. Binaries and Execution Environment

* **NSO (Nintendo Shared Object)**: The native aarch64 ELF-like binary format used for Switch application code (`main`, `sdk`, `subsdk0`, etc.). Stripped of standard relocations and processed by the rewriter (`patch_nso.py`) [docs/agents/03-bringup.md:6]().
* **Build ID**: A unique identifier (hash) assigned to each compiled NSO module version. Used to verify binary compatibility, resolve function maps (`fixups.tsv`), and match rewriter cuts [dm/games/README.md:17]().
* **Horizon**: The proprietary microkernel operating system of the Nintendo Switch. In `nxnative`, Horizon OS services, IPC channels, and kernel primitives are replaced by the host runtime (`dmhost` under `dm/host/`) [README.md:13]().
* **SVC (Supervisor Call)**: Switch kernel system calls invoked by guest code. Intercepted and dispatched by the host implementation in `dm/host/hle_svc.c` [docs/agents/03-bringup.md:32]().
* **Key Page**: A specialized virtual memory page set up during module loading and rewriting to support architecture-specific context registers (`patch_nso.py`, `loader.c`).
* **Cuts / Gates / Obs**: Code transformation classifications and site tables inside `patch_nso.py` used to patch incompatible aarch64 instructions (such as thread pointer reads `tpidr_el0`, system register reads, and atomic operations) [dm/games/README.md:17]().
* **Big Stack**: A large, preallocated contiguous stack region assigned to guest execution threads to accommodate deep call stacks and translation frames (`nvn_entry.S`, `loader.c`).
* **Alias Region**: A large contiguous range of virtual memory reserved in the guest address space to satisfy virtual memory allocations and application heaps (`hle_svc.c`) [docs/agents/03-bringup.md:32]().
* **APP_POOL**: The guest application memory pool partition size defined in the game profile (`game.tsv`) and enforced by the host memory manager (`hle_svc.c`) [dm/games/README.md:38]().

Sources: [docs/agents/03-bringup.md:6](), [docs/agents/03-bringup.md:32](), [dm/games/README.md:38](), [dm/games/README.md:17]()

---

## Diagram: Natural Language to Code Entity Space (Kernel & Memory)

```mermaid
graph TD
    HorizonOS["HorizonOS"] --> HostHLE["hle.c"]
    HostHLE --> SVCDispatcher["hle_svc.c"]
    SVCDispatcher --> MemoryManager["loader.c"]
    MemoryManager --> AliasRegion["mem_alias"]
    HostHLE --> ThreadEngine["hle_thr.c"]

    subgraph CodeEntitySpace
        HostHLE
        SVCDispatcher
        MemoryManager
        AliasRegion
        ThreadEngine
    end

    subgraph NaturalLanguageSpace
        HorizonOS
    end
    
    style HostHLE fill:none
    style SVCDispatcher fill:none
    style MemoryManager fill:none
    style AliasRegion fill:none
    style ThreadEngine fill:none
    style HorizonOS fill:none
```

Sources: [docs/agents/03-bringup.md:32](), [dm/games/README.md:38]()

---

## 3. Graphics, Shaders, and Rendering

* **NVN**: Nintendo's low-overhead graphics API. Reimplemented in `nxnative` via an HLE recording layer (`dm/gfx/nvn/hle_nvn.c`) and a Metal 4 execution backend (`dm/gfx/nvn/nvn_mtl.m`) [docs/agents/04-graphics.md:3]().
* **Maxwell / Ampere SASS**: NVIDIA's GPU architectures and native assembly instruction sets (`SASS`). Decoded via components under `dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Decoders/DecoderAmpere.cs` and translated into SPIR-V [README.md:14]().
* **BNSH / BAHS / MSHD**: Native shader container formats. BNSH represents Nintendo binary shaders (`bfsha`), BAHS represents agl utility shader caches, and MSHD represents MercurySteam engine shader containers (`shader_split.py`) [docs/agents/04-graphics.md:11]().
* **MSL / metallib**: Metal Shading Language (`.metal`) and compiled Metal shader libraries (`.metallib`), generated via `spirv-cross` and Apple's `metal` compiler in the offline shader chain [docs/agents/04-graphics.md:3]().
* **Residency Set**: Metal memory residency management tracking GPU-allocated resource pools to ensure buffers and textures are resident before command buffer submission (`nvn_mtl.m`) [docs/agents/03-bringup.md:22]().
* **Deswizzle**: The algorithm converting Tegra block-linear texture layouts into linear arrangement readable by host graphics hardware (CPU and GPU compute implementations in `dm/gfx/tex/nvn_deswizzle.h`) [README.md:19]().
* **PSO Manifest**: Prewarm seed list (`pso_manifest.tsv`) defining pipeline state objects to compile on startup, avoiding runtime stutter [dm/games/README.md:8]().
* **c1_full**: A comprehensive constant table or guard file (`c1_full.tsv`) generated by `c1_guard.py` to validate shader constant usage across builds [dm/games/README.md:20]().
* **fstep**: Frame stepping mechanism managing synchronization and pacing between guest frames and host display links (`dm/gfx/nvn/nvn_fstep.h`, `hle_nvn.c`) [dm/gfx/nvn/hle_nvn.c:18]().
* **dmsh chain**: The offline shader translation chain versioning and validation mechanism (`dm/gfx/tools/dmsh_chain.py`, `dmsh_chain.h`) ensuring binary compatibility between precompiled shader libraries and the host runtime [AGENTS.md:9]().

Sources: [README.md:14](), [docs/agents/04-graphics.md:3](), [dm/games/README.md:8](), [dm/games/README.md:20]()

---

## Diagram: Natural Language to Code Entity Space (Graphics & Shaders)

```mermaid
graph TD
    ShaderContainers["ShaderContainers"] --> Splitter["shader_split.py"]
    Splitter --> Translator["dmsh_xlate"]
    Translator --> SPIRV["SPIRV"]
    SPIRV --> Metallib["host_msl_lib"]
    Metallib --> NVNBackend["nvn_mtl.m"]
    NVNBackend --> ResidencyManager["nvn_deswizzle.h"]

    subgraph CodeEntitySpace
        Splitter
        Translator
        Metallib
        NVNBackend
        ResidencyManager
    end

    subgraph NaturalLanguageSpace
        ShaderContainers
        SPIRV
    end
    
    style Splitter fill:none
    style Translator fill:none
    style Metallib fill:none
    style NVNBackend fill:none
    style ResidencyManager fill:none
    style ShaderContainers fill:none
    style SPIRV fill:none
```

Sources: [README.md:14](), [docs/agents/04-graphics.md:3](), [dm/gfx/tex/nvn_deswizzle.h:1]()

---

## 4. Game Profiles and Test Harnesses

* **Game Profile**: A directory-based configuration structure located under `dm/games/<title_id>/` containing `game.tsv`, shader tables, and build properties (`dm/games/game.py`) [AGENTS.md:4]().
* **smoke.tsv**: Regression smoke test suite manifest defining core validation routes and expected outputs for continuous integration regression checks (`scripts/regress.py`).

Sources: [AGENTS.md:4](), [scripts/build_ipa_from_nsp.py:1]()