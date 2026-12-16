<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/AI_REFERENCE.md](docs/AI_REFERENCE.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [docs/STRIX_HALO_WINDOWS.md](docs/STRIX_HALO_WINDOWS.md)
- [docs/release-notes-0.2.7.md](docs/release-notes-0.2.7.md)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [serve/server.py](serve/server.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



Strata is a local AI runtime designed to run very large Mixture-of-Experts (MoE) models (such as Qwen3.x-Flash-Next and DeepSeek-V4.1-Flash) on consumer hardware via a tiered GPU/CPU/SSD offload architecture [README.md:1-12](). By intelligently paging expert parameters and utilizing specialized compute paths across hardware boundaries, Strata makes frontier-scale inference viable on single-GPU desktop setups and multi-card professional rigs [README.md:55-83]().

---

## Core Architecture and Execution Model

Strata overcomes traditional VRAM bottlenecks by distributing model components across three distinct hardware tiers [README.md:57-58]():
- **GPU Tier:** Hosts attention layers, routers, shared experts, output heads, and adaptive expert caches [README.md:55-82]().
- **System RAM Tier:** Stores pinned expert parameters processed concurrently by CPU compute routines [README.md:77-81]().
- **SSD Tier:** Houses auxiliary lookup structures, n-gram tables, and paged expert parameters accessed via direct file I/O [README.md:57-58]().

Diagram: Tiered Execution Architecture Code Mapping
```mermaid
graph TD
    subgraph "HardwareTiers"
        VRAM["GPU_VRAM_Tier"]
        SysRAM["System_RAM_Tier"]
        Disk["SSD_Tier"]
    end
    VRAM -->|"DeviceManagement"| DeviceCu["src/core/device.cu"]
    VRAM -->|"ExpertCaching"| ExpertCache["src/core/expert_cache.cpp"]
    SysRAM -->|"WeightParsing"| ArtifactMod["src/artifact/"]
    Disk -->|"NgramLookup"| PleCu["src/spec/ple.cu"]
```
Sources: `README.md:57-58`, `apps/desktop/src-tauri/src/main.rs:1-28`, `docs/INSTALL.md:1-35`

---

## Repository Layout and Top-Level Directories

The repository is structured into distinct modules separating artifact parsing, core execution logic, hardware backends, product surfaces, and tooling [README.md:1-12]().

Diagram: Top-Level Repository Layout and Code Entities
```mermaid
graph TD
    subgraph "RepositoryStructure"
        RootDir["Root/"]
        Core["src/core/"]
        Kernels["src/kernels/"]
        ServeDir["serve/"]
        CLI["strata_cli/"]
        Control["strata_control/"]
        Apps["apps/"]
        Metal["metal/"]
        Sycl["sycl/"]
        Tools["tools/"]
        Bench["bench/"]
    end
    RootDir --> Core
    RootDir --> Kernels
    RootDir --> ServeDir
    RootDir --> CLI
    RootDir --> Control
    RootDir --> Apps
    RootDir --> Metal
    RootDir --> Sycl
    RootDir --> Tools
    RootDir --> Bench
    Core --> SessionCpp["src/core/session.cpp"]
    Core --> LayerCpp["src/core/layer.cpp"]
    ServeDir --> ServerPy["serve/server.py"]
    Apps --> TauriMain["apps/desktop/src-tauri/src/main.rs"]
```

- `src/`: Core engine implementation, session orchestration (`src/core/session.cpp`), layer execution (`src/core/layer.cpp`), and device management [README.md:1-12]().
- `include/`: Public C++ headers for the core runtime and artifact readers [README.md:1-12]().
- `serve/`: User-facing HTTP server (`serve/server.py`), API compatibility layers, and web UI [README.md:1-12]().
- `strata_cli/`: Terminal command-line interface, TUI launcher, and runner pipeline [README.md:111-136]().
- `strata_control/`: Runtime control plane handling component updates, model discovery, and auto-tuning [docs/INSTALL.md:110-125]().
- `apps/`: Desktop application shell (Tauri/Rust) and Node.js host server [apps/desktop/src-tauri/src/main.rs:1-28]().
- `metal/`: Apple Silicon Metal backend, MSL kernels, and memory streaming buffers [README.md:159-160]().
- `sycl/`: Intel Arc oneAPI build integration and XMX/ESIMD MoE kernels [README.md:158-158]().
- `tools/`: Calibration utilities, model packing, quantization scopes, and vision encoders [README.md:1-12]().
- `bench/`: Benchmarking harnesses, prompts, and community hardware reports [README.md:1-12]().

Sources: `README.md:1-166`, `apps/desktop/src-tauri/src/main.rs:1-28`, `docs/INSTALL.md:1-135`, `src/core/session.cpp:1-50`, `src/core/layer.cpp:1-50`, `serve/server.py:1-50`

---

## Three Product Surfaces

Strata provides three primary interfaces for interacting with models:
1. **Desktop App:** A graphical Tauri desktop shell paired with a Node.js host server managing hardware probes, model libraries, and agent sessions [README.md:95-107]().
2. **Terminal CLI:** A comprehensive command-line interface (`strata launch`, `strata update`) featuring a Textual TUI for live monitoring and configuration [README.md:111-136]().
3. **HTTP Server:** An OpenAI- and Anthropic-compatible API server (`serve/server.py`) supporting structured outputs, replica routing, tool calling, and multi-agent harnesses [README.md:1-12]().

Sources: `README.md:95-136`, `apps/desktop/src-tauri/src/main.rs:1-28`, `docs/INSTALL.md:63-108`, `serve/server.py:1-50`

---

## Child Pages Overview

For comprehensive technical details on each subsystem, refer to the following child pages:

- [Getting Started and Setup](#1.1) — Installation scripts (`install.sh`, `install.ps1`), bootstrap routines, virtual environment creation, model downloads, and first-run workflows [docs/INSTALL.md:1-89]().
- [Model Variants and Quantization Tiers](#1.2) — Supported model packs, quantization tiers (`Q2_0`, `IQ2_XS`, `IQ3_XXS`, Unsloth quants, `NVFP4`, `TQK`), RAM/VRAM requirements, and fit verdicts [README.md:27-85]().
- [Tiered Execution Architecture](#1.3) — VRAM/RAM/SSD tiered offload mechanics, MoE expert placement, prefill versus decode execution, and speculative decoding integration [README.md:55-82]().
- [Repository Conventions and Third-Party Deps](#1.4) — Git attributes, agent guidelines (`AGENTS.md`), third-party dependencies (`ggml`, `project-maya`), profile data blobs, and workflow configurations [README.md:1-12]().

Sources: `README.md:27-85`, `docs/INSTALL.md:1-89`

---

