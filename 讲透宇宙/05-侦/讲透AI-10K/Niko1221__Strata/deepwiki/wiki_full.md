# Page: Overview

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

# Page: Getting Started and Setup

# Getting Started and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/tests/update-cache.test.mjs](apps/host/tests/update-cache.test.mjs)
- [docs/DEEPSEEK_MAC.md](docs/DEEPSEEK_MAC.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/SAFETY.md](docs/SAFETY.md)
- [packaging/ENGINE-COMPONENT.md](packaging/ENGINE-COMPONENT.md)
- [packaging/README.md](packaging/README.md)
- [packaging/UPDATES.md](packaging/UPDATES.md)
- [packaging/build_cuda_linux_aarch64.sh](packaging/build_cuda_linux_aarch64.sh)
- [packaging/feed_tool.py](packaging/feed_tool.py)
- [packaging/install.sh](packaging/install.sh)
- [packaging/lock_wheels.py](packaging/lock_wheels.py)
- [packaging/locks/runtime-linux-aarch64-cp312.txt](packaging/locks/runtime-linux-aarch64-cp312.txt)
- [packaging/package_terminal.py](packaging/package_terminal.py)
- [setup.py](setup.py)
- [strata_cli/launch/catalog.py](strata_cli/launch/catalog.py)
- [strata_control/dsv41_fit.py](strata_control/dsv41_fit.py)
- [strata_control/dsv41_sets.py](strata_control/dsv41_sets.py)
- [strata_control/models.py](strata_control/models.py)
- [strata_control/targets.py](strata_control/targets.py)
- [tests/terminal/engine_flow.sh](tests/terminal/engine_flow.sh)
- [tests/terminal/test_dsv41_import_preview.py](tests/terminal/test_dsv41_import_preview.py)
- [tests/terminal/test_dsv41_mac_unsloth.py](tests/terminal/test_dsv41_mac_unsloth.py)
- [tests/terminal/test_dsv41_mac_vision.py](tests/terminal/test_dsv41_mac_vision.py)
- [tests/terminal/test_install_scripts_env.py](tests/terminal/test_install_scripts_env.py)
- [tests/terminal/test_launch.py](tests/terminal/test_launch.py)
- [tests/terminal/test_launch_dsv41.py](tests/terminal/test_launch_dsv41.py)
- [tests/terminal/test_linux_aarch64.py](tests/terminal/test_linux_aarch64.py)
- [tests/terminal/test_release_matrix.py](tests/terminal/test_release_matrix.py)
- [tests/terminal/update_model_flow.sh](tests/terminal/update_model_flow.sh)
- [tools/strata_mcp.py](tools/strata_mcp.py)
- [tools/test_setup_dsv41.py](tools/test_setup_dsv41.py)
- [tools/test_strata_mcp.py](tools/test_strata_mcp.py)

</details>



## Purpose and Scope
This page details the installation, bootstrap flow, and configuration architecture for Strata. The bootstrap workflow provides fully automated setup across Windows, macOS, and Linux environments for NVIDIA, AMD, Intel Arc, and Apple Silicon graphics hardware. It transitions raw release archives or source checkouts into a running HTTP server (`serve/server.py`) [setup.py:7-9]() or terminal CLI launcher (`strata launch`) through platform-specific bootstrap scripts (`install.sh`, `install.ps1`, `START-HERE.bat`) [setup.py:4]() that delegate to the core Python orchestrator (`setup.py`) [setup.py:38]().

The scope covers:
- Terminal and desktop bootstrap launchers (`install.sh`, `install.ps1`, `START-HERE.bat`) [setup.py:4]().
- Python detection, virtual environment (`.venv`) initialization, and dependency management [setup.py:15]().
- Hardware discovery and validation (NVIDIA driver checks, AMD KFD topology probes, Intel Arc runtimes, Apple Silicon Metal support) [setup.py:11-17]().
- Setup orchestration via `setup.py`, handling model families, quantization tiers (`IQ3_XXS`, `UD-Q4_K_XL`), context lengths, and vision modules [setup.py:23-32]().
- Resumable model artifact downloads with pinned Hugging Face revisions and SHA-256 integrity verification [setup.py:96-105]().
- The `bin/strata` command-line launcher, first-run interactive flows, update scripts, and rollback mechanisms.

---

## Bootstrap and Install Launchers (`install.sh`, `install.ps1`, `START-HERE.bat`)

Strata provides automated entry points tailored to each operating system to acquire runtime components, configure Python environments, and establish shell links.

### Terminal Installers (`install.sh` and `install.ps1`)
For headless systems, Linux, macOS, and Windows PowerShell users, one-line install scripts automate the bootstrap sequence.
- **`install.sh` (Linux/macOS)**: Fetches the latest release bootstrap payload, provisions a local Python virtual environment, installs core dependencies, and registers the `strata` executable launcher under `~/.local/bin/strata`.
- **`install.ps1` (Windows PowerShell)**: Downloads the release harness using `irm` (Invoke-RestMethod), sets up `%LOCALAPPDATA%\Strata`, provisions Python dependencies, and registers the `strata` command in the user environment path.

### Windows GUI Bootstrap (`START-HERE.bat`)
For Windows environments running local workspace checkouts, `START-HERE.bat` inspects local Python installations, installs Python 3.10+ via `winget` or official redistributables if missing, instantiates a `.venv` virtual environment, and invokes the setup orchestrator [setup.py:4]().

```mermaid
flowchart TD
    UserInput["User runs install script"]
    PlatformCheck{"Platform?"}
    UnixBootstrap["install.sh / setup.sh"]
    WinPowerShell["install.ps1 (PowerShell)"]
    WinBatch["START-HERE.bat"]
    
    UnixBootstrap --> FindPythonUnix["Detect Python 3 + venv"]
    WinPowerShell --> FindPythonPS["Detect / Install Python"]
    WinBatch --> FindPythonWin["Locate py launcher or python.exe"]
    
    FindPythonUnix --> CreateVenv["Create Virtual Environment (.venv)"]
    FindPythonPS --> CreateVenv
    FindPythonWin --> CreateVenv
    
    CreateVenv --> ExecSetup["Execute setup.py Orchestrator"]
    ExecSetup --> RegisterBin["Link strata Executable in Path / bin/"]

    style UserInput fill:#fff,stroke:#000,stroke-width:1px
    style PlatformCheck fill:#fff,stroke:#000,stroke-width:1px
    style UnixBootstrap fill:#fff,stroke:#000,stroke-width:1px
    style WinPowerShell fill:#fff,stroke:#000,stroke-width:1px
    style WinBatch fill:#fff,stroke:#000,stroke-width:1px
    style CreateVenv fill:#fff,stroke:#000,stroke-width:1px
    style ExecSetup fill:#fff,stroke:#000,stroke-width:1px
    style RegisterBin fill:#fff,stroke:#000,stroke-width:1px
```
*Natural Language to Code Entity Mapping:*
- `install.sh` / `install.ps1` -> Remote bootstrap entry points.
- `START-HERE.bat` -> Windows local repository bootstrap script [setup.py:4]().
- `setup.py` -> Core Python orchestrator invoked by bootstrap scripts [setup.py:2]().

Sources: [setup.py:2-4]()

---

## Setup Orchestration and Python Bootstrap (`setup.py`)

`setup.py` acts as the central orchestration script responsible for environment validation, hardware probing, dependency synchronization, model selection, engine acquisition, and configuration generation [setup.py:11-21]().

### Hardware Inspection and Compatibility
- **NVIDIA Systems**: Queries driver capabilities to verify compliance for CUDA packages [setup.py:15-17]().
- **AMD Systems**: Inspects KFD topology and DRM render nodes to extract target versions, compute unit counts, and VRAM capacities [setup.py:17-19]().
- **Apple Silicon and Intel Arc**: Verifies macOS version constraints and Metal framework readiness [setup.py:17-19](), or validates Intel oneAPI SYCL runtime configurations.

### Configuration and Model Data Structures
`setup.py` defines configuration maps including `HF_REVISIONS` (pinning repositories to immutable commit hashes for reproducible artifact fetching) [setup.py:96-105]() and model variant selectors.

```mermaid
flowchart TD
    SetupEntry["setup.py main()"] --> ProbeHardware["Hardware Probe (Drivers / KFD)"]
    ProbeHardware --> ParseConfig["Parse CLI Flags & Config Profiles"]
    ParseConfig --> VenvSync["Provision .venv & Install Dependencies"]
    VenvSync --> AcquireEngine["Retrieve Prebuilt Engine Binary"]
    AcquireEngine --> FetchModel["Download GGUF Shards & Verify SHA-256"]
    FetchModel --> WriteConfig["Generate runconfig JSON & Startup Scripts"]
    WriteConfig --> LaunchServer["Launch strata_control / HTTP Server"]

    style SetupEntry fill:#fff,stroke:#000,stroke-width:1px
    style ProbeHardware fill:#fff,stroke:#000,stroke-width:1px
    style ParseConfig fill:#fff,stroke:#000,stroke-width:1px
    style VenvSync fill:#fff,stroke:#000,stroke-width:1px
    style AcquireEngine fill:#fff,stroke:#000,stroke-width:1px
    style FetchModel fill:#fff,stroke:#000,stroke-width:1px
    style WriteConfig fill:#fff,stroke:#000,stroke-width:1px
    style LaunchServer fill:#fff,stroke:#000,stroke-width:1px
```
*Natural Language to Code Entity Mapping:*
- `setup.py` -> Main orchestration script executing setup workflows [setup.py:2]().
- `home()` -> Resolves installation target paths [setup.py:86-88]().
- `hf()` -> Resolves Hugging Face download endpoints at pinned revisions [setup.py:117-119]().
- `allow_unpinned()` -> Controls validation exceptions for unpinned revisions [setup.py:130-132]().

Sources: [setup.py:1-132]()

---

## Model Variants, Quantization Tiers, and Downloads

Model acquisition handles multi-shard GGUF files, checksum validation, and quantization tier selection based on system memory budgets.

### Shard Detection and Downloading
`setup.py` automatically detects multi-shard model layouts. It queries Hugging Face at pinned commit revisions (`HF_REVISIONS`) [setup.py:96-105]() and supports resumable HTTP data transfers.

### Integrity Verification and Finish Marks
Downloaded shards are validated against embedded SHA-256 checksums and file size constraints [setup.py:95](). If file corruption or a mismatched hash occurs, the download sequence halts or purges the invalid artifact unless overridden.

Sources: [setup.py:96-105]()

---

## Terminal CLI Launcher (`bin/strata`) and First-Run Flows

Once installed, the `strata` command-line utility (backed by `strata_cli/` and `strata_control/`) manages runtime lifecycles, configuration planning, and agent integration.

### First-Run and Planning Flows
Users initiate interactive setup or unattended deployments via launch arguments:
- `strata launch`: Triggers the interactive TUI or guided setup wizard to select model families, quant tiers, context sizes, and storage directories.
- `strata launch --plan`: Inspects hardware compatibility, missing model shards, and memory budgets without downloading or altering system files [tests/terminal/test_dsv41.py:33-35]().
- `strata launch --family unsloth --model UD-Q4_K_XL --yes --no-tui`: Executes non-interactive bootstrap, spins up the background engine process, and exposes the OpenAI-compatible HTTP endpoint on port 8080.

Sources: [tests/terminal/test_dsv41.py:33-36]()

---

## Update Scripts and Maintenance

Maintaining Strata's binaries and python environment is handled by update entry points that invoke setup orchestrations [setup.py:21]().

### Update Workflow
1. **Python Dependencies**: Upgrades internal packages within `.venv` to match requirements [setup.py:15]().
2. **Engine Component Replacement**: Fetches updated prebuilt engine zips for the target hardware platform, replacing the active binary only after validating integrity.
3. **Rollback Support**: Retains previous engine generations in backup paths, allowing administrators or automated recovery scripts to revert breaking updates via control modules.

Sources: [setup.py:11-22]()

---

# Page: Model Variants and Quantization Tiers

# Model Variants and Quantization Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/src/components/NativeSettings.tsx](apps/host/src/components/NativeSettings.tsx)
- [apps/host/src/lib/deepseek-speed.ts](apps/host/src/lib/deepseek-speed.ts)
- [apps/host/tests/deepseek-speed.test.mjs](apps/host/tests/deepseek-speed.test.mjs)
- [apps/host/tests/native-fit.test.mjs](apps/host/tests/native-fit.test.mjs)
- [apps/host/tests/tune-outcome.test.mjs](apps/host/tests/tune-outcome.test.mjs)
- [data/dsv41/coder-set.json](data/dsv41/coder-set.json)
- [data/dsv41/profile-coder.bin](data/dsv41/profile-coder.bin)
- [data/dsv41/profile-coder.bin.sha256](data/dsv41/profile-coder.bin.sha256)
- [docs/DEEPSEEK41.md](docs/DEEPSEEK41.md)
- [docs/MODELS.md](docs/MODELS.md)
- [include/strata/core/native_head.hpp](include/strata/core/native_head.hpp)
- [include/strata/core/spill_gate.hpp](include/strata/core/spill_gate.hpp)
- [src/core/layer.cpp](src/core/layer.cpp)
- [src/core/native_head.cpp](src/core/native_head.cpp)
- [strata_control/vram_fit.py](strata_control/vram_fit.py)
- [tests/terminal/test_download_dedup.py](tests/terminal/test_download_dedup.py)
- [tests/terminal/test_dsv41_fit.py](tests/terminal/test_dsv41_fit.py)
- [tests/terminal/test_dsv41_own_files_and_mmproj.py](tests/terminal/test_dsv41_own_files_and_mmproj.py)
- [tests/terminal/test_dsv41_tui_items.py](tests/terminal/test_dsv41_tui_items.py)
- [tests/terminal/test_launch_speed.py](tests/terminal/test_launch_speed.py)
- [tests/terminal/test_pack_gguf_engram.py](tests/terminal/test_pack_gguf_engram.py)
- [tests/terminal/test_vram_fit.py](tests/terminal/test_vram_fit.py)
- [tools/dsv41/pack_gguf.py](tools/dsv41/pack_gguf.py)
- [tools/test_setup_coder.py](tools/test_setup_coder.py)
- [tools/test_setup_golden.json](tools/test_setup_golden.json)
- [tools/test_setup_model_pins.py](tools/test_setup_model_pins.py)
- [tools/test_setup_qwen36.py](tools/test_setup_qwen36.py)
- [tools/test_setup_risk.py](tools/test_setup_risk.py)
- [tools/test_setup_unsloth.py](tools/test_setup_unsloth.py)

</details>



## Purpose and Scope
This page details the supported model packs, quantization tiers (including `Q2_0`, `IQ2_XS`, `IQ3_XXS`, Unsloth `UD-Q4_K_XL`/`UD-IQ4_XS`, NVFP4, ISTA-DASLab DeepSeek-V4.1-Flash sets, and Trellis TQK / Gyro quants), RAM/VRAM offload requirements, coder versus base model distinctions, context tiers, and hardware fit verdicts in Strata. Strata runs massive Mixture-of-Experts (MoE) architectures on consumer hardware via tiered offloading.

Sources:
- [docs/DEEPSEEK41.md:1-10]()
- [docs/MODELS.md:1-10]()
- [strata_control/vram_fit.py:1-15]()

---

## Supported Model Packs and Families

Strata supports multiple model families, each customized for particular parameter counts, quantization compression, and execution environments.

### Qwen3.8-Flash-Next (Base Model)
The primary model family, offering standard scalar and i-quant variants (`Q2_0`, `IQ2_XS`, `IQ3_XXS`, `IQ3_S`) [docs/MODELS.md:36-44](). It supports multimodal input (vision) via projection weights and specialized speed profiles [tools/test_setup_golden.json:30-51]().

### ISTA-DAS Coder (DeepSeek-V4.1-Flash Coder Variant)
A specialized coding model variant (`ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-GGUF`) that prunes half of each layer's routed experts, keeping 192 out of 384 experts per layer (reducing model weight size to ~72 GB while retaining high coding benchmark performance) [data/dsv41/coder-set.json:1-10](), [tools/test_setup_coder.py:1-35]().
* **Quantization & Shards:** Stored across 5 shards using `IQ2_XXS` subdirs alongside the shared Engram n-gram table [data/dsv41/coder-set.json:11-23]().
* **Validation:** Verified via setup tests enforcing strict SHA-256 integrity and file size constraints [tools/test_setup_coder.py:32-45]().

### Gyro Quants (Gyro-S and Gyro-M)
Quantizations by agentionai where routed experts are stored as trellis-coded blocks (`TQ1_0`, `TQ2_T`, `TQK6`, `TQK7`) in a Hadamard-rotated basis [docs/GYRO.md:3-8]().
* **Gyro-S:** Uses `Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` (~58.5 GB download), requiring ~27.6 GB system memory [docs/GYRO.md:33-35]().
* **Gyro-M:** Uses `Qwen3.8-Flash-Next-Gyro-M-TQ2_0.gguf` (~92.0 GB download), requiring ~35 GB system memory [docs/GYRO.md:33-35]().

### Unsloth Dynamic Quants (UD-IQ4_XS & UD-Q4_K_XL)
High-precision dynamic 4-bit quants (`UD-IQ4_XS` and experimental `UD-Q4_K_XL` at ~111.3 GB download across four shards) designed for systems with 48 GB+ RAM and high-speed NVMe SSD offload [docs/UNSLOTH_Q4.md:1-8]().
* **Structure:** Routed experts use `Q4_K`, `Q5_K`, and `Q5_1`/`Q8_0` for down projections, while the 28.8 GB PLE table uses `IQ4_NL` [docs/UNSLOTH_Q4.md:9-15]().

Sources:
- [data/dsv41/coder-set.json:1-23]()
- [docs/DEEPSEEK41.md:27-45]()
- [docs/GYRO.md:3-35]()
- [docs/UNSLOTH_Q4.md:1-15]()
- [tools/test_setup_coder.py:1-45]()
- [tools/test_setup_unsloth.py:36-50]()

---

## Quantization Tiers and Hardware Requirements

Strata relies on GGUF scalar, i-quant, and trellis-coded formats. The table below outlines supported selections and their hardware footprints:

| Model Tier | Family | Download Size | System RAM | Arena / Shard Footprint | Speed Profile | Quality / Notes |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **ISTA-DAS 1.75bpw** | DeepSeek-V4.1 | ~239 GB | 46 GB+ | 121 GB (Model) + 111 GB (Engram) | Fast | Lower prose quality; strong code/agent perf [docs/DEEPSEEK41.md:29-33]() |
| **ISTA-DAS 2.00bpw** | DeepSeek-V4.1 | ~257 GB | 64 GB | 138 GB (Model) + 111 GB (Engram) | Balanced | Standard balanced recommendation [docs/DEEPSEEK41.md:29-33]() |
| **ISTA-DAS 2.25bpw** | DeepSeek-V4.1 | ~274 GB | 64 GB+ | 155 GB (Model) + 111 GB (Engram) | Slower | High fidelity code/agent set [docs/DEEPSEEK41.md:29-33]() |
| **IQ1_M (Coder)** | Coder | ~191 GB | 32 GB+ | ~72 GB (Model) + 111 GB (Engram) | Fast | Pruned expert architecture (192 experts) [docs/DEEPSEEK41.md:63]() |
| **Q2_0** | Base | ~66.4 GB | 48 GB | ~34.0 GB | Fastest | Standard Qwen baseline [docs/MODELS.md:38-40]() |
| **IQ2_XS** | Base | ~68.0 GB | 48 GB | ~35.5 GB | Fast | Recommended balanced base [docs/MODELS.md:41]() |
| **IQ3_XXS**| Base | ~75.8 GB | 60 GB | ~42.9 GB | Slower | High fidelity base [docs/MODELS.md:42]() |
| **IQ3_S** | Base | ~83.6 GB | 62 GB | ~50.3 GB | Slowest | Maximum base quality [docs/MODELS.md:43]() |
| **UD-Q4_K_XL**| Unsloth | 111.3 GB | 48 GB+ | ~71.7 GB (Experts) | Slow | Experimental high quality [docs/UNSLOTH_Q4.md:4-12]() |

Sources:
- [docs/DEEPSEEK41.md:27-65]()
- [docs/MODELS.md:38-44]()
- [docs/UNSLOTH_Q4.md:4-12]()

---

## Architecture-to-Code Entity Mapping (Natural Language to Code)

To bridge high-level model requests to low-level runtime execution paths, the following diagrams associate natural language configuration options with specific code entities.

Diagram: "Model Family Selection to Engine Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_Launch["strata launch --family deepseek41 --model ist-das-2.00bpw"]
        Setup_Script["setup.py FAMILIES & REPO_PINS"]
        Model_Fit["strata_control/dsv41_fit.py PLANNER"]
    end

    subgraph "CodeEntitySpace"
        DS4_Model["strata::ds4::Model load/step/feed"]
        VRAM_Plan["strata_control/vram_fit.py plan()"]
        Native_Head["strata::core::NativeHead load()"]
        Expert_Store["strata::ds4::ExpertStore IoQueue"]
    end

    CLI_Launch --> Setup_Script
    Setup_Script --> Model_Fit
    Model_Fit --> VRAM_Plan
    VRAM_Plan --> DS4_Model
    DS4_Model --> Native_Head
    DS4_Model --> Expert_Store
```
Sources:
- [docs/DEEPSEEK41.md:4-21]()
- [src/core/native_head.hpp:1-10]()
- [strata_control/vram_fit.py:1-25]()
- [tools/test_setup_coder.py:40-52]()

Diagram: "Quantization Tier Routing and Memory Allocation"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Quant_Tier["IQ2_XS / IQ3_XXS / UD-Q4_K_XL / TQ2_T"]
        Config_JSON["strata-<model>.json"]
    end

    subgraph "CodeEntitySpace"
        MMQ_Support["strata::prefill::mmq::supported(int t)"]
        Native_MMVQ["src/kernels/native_mmvq.cpp"]
        Spill_Gate["strata::spill_allowed()"]
        Expert_Arena["strata::core::ExpertCache / PinnedArena"]
    end

    Quant_Tier --> Config_JSON
    Config_JSON --> MMQ_Support
    MMQ_Support --> Native_MMVQ
    Config_JSON --> Spill_Gate
    Spill_Gate --> Expert_Arena
```
Sources:
- [include/strata/core/spill_gate.hpp:1-16]()
- [src/core/native_head.cpp:32-60]()
- [strata_control/vram_fit.py:1-30]()
- [tools/test_setup_golden.json:1-35]()

---

## RAM, VRAM, and Fit Verdicts

Strata shards large MoE models across hardware tiers using dedicated fitting heuristics [strata_control/vram_fit.py:1-35]():
1. **GPU VRAM:** Stores attention and DeltaNet mixers, gated-residual weights, routers, shared experts, output head, MTP draft layer, and resident expert slots [strata_control/vram_fit.py:18-30]().
2. **System RAM:** Holds expert arena weights (pinned memory), servicing CPU-dispatched experts via AVX2/AVX-512 kernels when VRAM cache misses occur [docs/UNSLOTH_Q4.md:27-32]().
3. **SSD Storage:** Retains large lookup structures (such as the 111 GB n-gram Engram table) accessed via direct file I/O [docs/DEEPSEEK41.md:17-39]().

### Fit Verdicts and Auto-Tuning
The control plane calculates slack and determines fit verdicts (`fits`, `tight`, `spills`) via `strata_control/vram_fit.py` [strata_control/vram_fit.py:1-45](), [tests/terminal/test_dsv41_fit.py:23-55]():
* **Context Preservation:** Fit adjustments never reduce user-requested context lengths or request limits; instead, work is moved off the GPU (lowering KV-resident windows, shrinking prompt chunk size `--prefill`, or adjusting VRAM reserve floors) [strata_control/vram_fit.py:1-10]().
* **Unified Memory (Strix Halo):** On systems with unified memory architectures (e.g., AMD Ryzen AI Max gfx1151), VRAM and system RAM share a single pool, which is counted once by the execution planner [tests/terminal/test_dsv41_fit.py:13-40]().

Sources:
- [docs/DEEPSEEK41.md:17-39]()
- [docs/UNSLOTH_Q4.md:27-32]()
- [strata_control/vram_fit.py:1-45]()
- [tests/terminal/test_dsv41_fit.py:13-55]()

---

## Context Tiers

Context sizing scales token capacities based on available hardware memory profiles configured during bootstrap:
* **8,192 tokens (8K):** Standard base context tier for DeepSeek-V4.1-Flash and lower-VRAM configurations [docs/DEEPSEEK41.md:93]().
* **32,768 tokens (32K):** Recommended baseline for GPUs with `< 14 GB VRAM` and standard Qwen models [tests/terminal/test_vram_fit.py:23-38]().
* **131,072 to 524,288 tokens (128K-512K):** High-end tiers (`>= 24 GB VRAM` and 64 GB+ RAM), utilizing dynamic KV cache offloading to system RAM (`--kv-resident`) for extended windows [tools/test_setup_golden.json:25-29]().

Sources:
- [docs/DEEPSEEK41.md:93]()
- [tests/terminal/test_vram_fit.py:23-38]()
- [tools/test_setup_golden.json:25-29]()

---

# Page: Tiered Execution Architecture

# Tiered Execution Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/VRAM_ELASTIC.md](docs/VRAM_ELASTIC.md)
- [include/strata/core/expert_source.hpp](include/strata/core/expert_source.hpp)
- [include/strata/core/ple_residency.hpp](include/strata/core/ple_residency.hpp)
- [include/strata/kernels/ngram.hpp](include/strata/kernels/ngram.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [serve/test_vision_elastic.py](serve/test_vision_elastic.py)
- [src/core/expert_cache.cpp](src/core/expert_cache.cpp)
- [src/core/expert_source.cpp](src/core/expert_source.cpp)
- [src/core/ple_residency_test.cpp](src/core/ple_residency_test.cpp)
- [src/dsv41/ds4_vision.cuh](src/dsv41/ds4_vision.cuh)
- [src/kernels/ngram.cpp](src/kernels/ngram.cpp)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [strata_control/vision_reader.py](strata_control/vision_reader.py)
- [tests/core/file_expert_source_test.cpp](tests/core/file_expert_source_test.cpp)
- [tools/test_vision_reader.py](tools/test_vision_reader.py)

</details>



This page documents the end-to-end tiered execution architecture of Strata. The system enables running large Mixture-of-Experts (MoE) models like Qwen3.x-Flash-Next and DeepSeek-V4.1-Flash on consumer hardware by distributing memory and compute dynamically across VRAM, system RAM, and SSD storage, coordinated via asynchronous host-device pipelines, batched prefill/decode dispatch, and speculative decoding.

Sources: [src/program/generate.cpp:1-16](), [include/strata/core/expert_cache.hpp:25-30]()

---

## 1. Memory Hierarchy and Tier Allocation

Strata splits model weights, states, and computation across three hardware tiers:

*   **VRAM Tier**: Houses base dense layers, attention mechanisms, KV caches, and a high-frequency subset of MoE experts managed by `ExpertCache` [include/strata/core/expert_cache.hpp:25-30]().
*   **RAM Tier**: Holds the complete set of experts on the host via `FileExpertSource` [src/core/expert_source.cpp:1-50](). The CPU expert pool (`strata::kernels::cpu::ExpertPool`) computes expert feed-forward blocks for routing misses concurrently while the GPU processes adjacent layers. Pinned host memory is managed through `PinnedArena` [include/strata/core/pinned.hpp:25-30]().
*   **SSD Tier**: Stores offloaded weights and large lookup tables for the Predictive Layer Expansion (PLE) / N-gram subsystem [src/prefill/prefill.cpp:23-24](). It serves as the backing store for `FileExpertSource` when expert blobs are neither in VRAM nor resident in RAM [include/strata/core/expert_source.hpp:115-120]().

### Diagram: Tiered Execution Pipeline & Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""UserPromptGenerationRequest"" --> B[""TokenStreamAndSpeculativeDrafter""]
    end

    subgraph "CodeEntitySpace"
        B --> C[""strata::core::session_token""]
        C --> D[""strata::core::SessionState""]
        D --> E[""strata::core::ExpertCache""]
        D --> F[""strata::core::FileExpertSource""]
        E -->|""VRAMHit""| G[""GPU MoE Grouped Kernel""]
        F -->|""RAMTierPinnedArena""| H[""strata::kernels::cpu::ExpertPool""]
        F -->|""SSDTierFileIO""| H
        H -->|""CPUExpertCompute""| G
    end
```
Sources: [src/program/generate.cpp:38](), [include/strata/core/expert_cache.hpp:25-30](), [include/strata/core/expert_source.hpp:34-120](), [src/core/expert_source.cpp:1-50](), [include/strata/core/pinned.hpp:25-30](), [src/prefill/prefill.cpp:23-24]()

---

## 2. MoE Expert Placement and Residency

With dozens of layers and thousands of experts, global allocation policies can cause early positional bias to starve deeper layers. Strata implements per-layer slot allocation quotas and residency verifications to guarantee uniform coverage.

### Key Classes and Functions

*   `ExpertCache`: Allocates and tracks VRAM residency for expert blobs, maintaining a residency table mapping `(layer, expert)` pairs to VRAM slot indices [include/strata/core/expert_cache.hpp:57-90]().
*   `ExpertCache::admit()`: Claims or assigns a VRAM slot under per-layer partitioning quotas [include/strata/core/expert_cache.hpp:90-124]().
*   `FileExpertSource`: Implements `ExpertSource` to manage host RAM caching and direct SSD disk reads [src/core/expert_source.cpp:1-50]().
*   `clamp_resident_budget()`: Restricts resident host allocations based on available system physical memory, commit limits, and safety headroom [src/core/expert_source.cpp:89-95]().
*   `arena_ram_verdict()`: Assesses whether system RAM can accommodate the expert arena or if it must fall back to mmap-based expert reading (`ArenaRamVerdict::Load`, `FallBack`, `Warn`, `Refuse`) [include/strata/core/ple_residency.hpp:48-63]().

### Diagram: Expert Residency & Fetch Routing

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceAndEngineRouting"
        I[""RoutingDecisionAndSessionState"" --> J[""ExpertCache::slot_of""]]
    end

    subgraph "CodeEntitySpace"
        J --> K{"IsResidentInVRAM"}
        K -->|""YesVRAMSlotIndex""| L[""GPULocalExecutionViaResidentPlan""]
        K -->|""NotResidentNegativeOne""| M[""FileExpertSource::blob""]
        M --> N{"IsResidentInRAM"}
        N -->|""YesPinnedArena""| O[""strata::kernels::cpu::ExpertPool::run""]
        N -->|""NoDiskRead""| P[""strata::core::PinnedArena::load_experts_ranges""]
        P --> O
        O --> Q[""CombineViaMoeCombine""]
    end
```
Sources: [include/strata/core/expert_cache.hpp:57-124](), [include/strata/core/expert_source.hpp:34-120](), [src/core/expert_source.cpp:1-95](), [include/strata/core/ple_residency.hpp:48-63]()

---

## 3. Prefill vs. Decode Execution Paths

Execution diverges between prompt processing (prefill) and token generation (decode) to optimize hardware utilization across the engines.

*   **Prefill Pipeline**: Processes large token batches via cuBLAS/WMMA tensor-core GEMMs, MMQ expert routing, and fused attention kernels (`src/prefill/prefill.cpp`) [src/prefill/prefill.cpp:1-50](). It maximizes GPU compute throughput and populates the QSA KV cache (`strata::prefill::kva`) in bulk, supported by `Prefill::init()` and `Prefill::draft_kv()` [include/strata/prefill/prefill.hpp:56-82]().
*   **Decode Loop**: Operates token-by-token using optimized GEMV kernels, memory-bandwidth-bound expert routing, and asynchronous host-device doorbell protocols. Misses in VRAM trigger CPU-side expert pools via `FileExpertSource` [include/strata/core/expert_source.hpp:1-10]() and `PinnedArena`.

Sources: [src/prefill/prefill.cpp:1-50](), [include/strata/prefill/prefill.hpp:56-114](), [include/strata/core/expert_source.hpp:1-10]()

---

## 4. Speculative Decoding and Window Rules

Strata accelerates generation by coupling the execution engine with specialized draft sources (such as MTP drafters and DFlash2) and window selection logic.

*   `WindowRuleIn` & `choose_window()`: Dynamically evaluates token verification windows based on draft probabilities, cost-aware MTP constraints (`STRATA_SPEC_COST`), and minimum probability thresholds (`--spec-min-p`) [include/strata/spec/window_rule.hpp:15-70]().
*   `MtpDrafter::draft()`: Proposes candidate tokens per round by combining model residuals with internal QSA attention and grouped expert feed-forward blocks [include/strata/core/mtp.hpp:95-107]().
*   Coupled Draft Sampling: Aligns sampling parameters between the draft network and target verifier using shared pseudorandom draws [include/strata/core/mtp.hpp:103-107]().

Sources: [include/strata/spec/window_rule.hpp:15-70](), [include/strata/core/mtp.hpp:36-107](), [src/spec/window_rule_test.cpp:45-70]()

---

# Page: Repository Conventions and Third-Party Deps

# Repository Conventions and Third-Party Deps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/host/src/lib/i18n.ts](apps/host/src/lib/i18n.ts)
- [apps/host/tests/agent-os-line.test.mjs](apps/host/tests/agent-os-line.test.mjs)
- [apps/host/tests/locale-gaps.test.mjs](apps/host/tests/locale-gaps.test.mjs)
- [docs/AI_REFERENCE.md](docs/AI_REFERENCE.md)
- [docs/INTEL_ARC.md](docs/INTEL_ARC.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [docs/STRIX_HALO_WINDOWS.md](docs/STRIX_HALO_WINDOWS.md)
- [docs/release-notes-0.2.7.md](docs/release-notes-0.2.7.md)
- [metal/include/strata/gpu/runtime.hpp](metal/include/strata/gpu/runtime.hpp)
- [metal/src/engine/stubs_ds4.cpp](metal/src/engine/stubs_ds4.cpp)
- [spark/build_engine.sh](spark/build_engine.sh)
- [src/dsv41/ds4_gg_cpu.cpp](src/dsv41/ds4_gg_cpu.cpp)
- [src/dsv41/ds4_tq_cpu.cpp](src/dsv41/ds4_tq_cpu.cpp)
- [src/dsv41/vendor/exl3.cu](src/dsv41/vendor/exl3.cu)
- [src/dsv41/vendor/exl3_cpu.cpp](src/dsv41/vendor/exl3_cpu.cpp)
- [src/kernels/cpu/portable.cpp](src/kernels/cpu/portable.cpp)
- [tests/terminal/test_intel_prepare.py](tests/terminal/test_intel_prepare.py)
- [tests/terminal/test_tui2_023_old_launcher.py](tests/terminal/test_tui2_023_old_launcher.py)
- [tests/terminal/test_tui2_023_versions.py](tests/terminal/test_tui2_023_versions.py)

</details>



This page details repository hygiene standards, git attributes configuration for byte-exact prompt hashing, artifact exclusion rules, expert profile blob structures (`tools/make_profile.py`), `AGENTS.md` conventions, integration boundaries for third-party `ggml`, `llama.cpp`, `ggml-tq`, `sfnx`, and project-maya overlays, `.github` workflows and issue templates, and the `docs/` map.

---

## 1. Git Attributes and Line Ending Enforcements

Strata enforces strict line-ending and normalization rules via `.gitattributes` to ensure that prompt hashes remain stable across operating systems and that platform-specific launcher scripts execute cleanly without syntax errors caused by carriage returns (`\r\n`) `[.gitattributes:1-12]`.

Prompt files used for benchmarking and evaluation are hashed byte-for-byte to generate manifest checksums. The `.gitattributes` file marks these as binary (`-text`) to prevent git from altering line endings `[.gitattributes:1-3]`:

```text
# Frozen prompts are hashed byte for byte (manifest sha256): never convert their line endings.
bench/prompts/** -text

# launchers keep their platform line endings wherever the repository is cloned
*.sh text eol=lf
*.bat text eol=crlf
```

### Natural-to-Code Entity Mapping: Git Attributes

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    sub5 -->|PromptFiles| A["bench/prompts/**"]
    sub5 -->|BashLaunchers| B["*.sh"]
    sub5 -->|WindowsLaunchers| C["*.bat"]

    A -->|"Attributes:-text"| D[".gitattributes:2"]
    B -->|"Attributes:text_eol=lf"| E[".gitattributes:5"]
    C -->|"Attributes:text_eol=crlf"| F[".gitattributes:6"]

    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

Sources: `[.gitattributes:1-6]()`

---

## 2. Artifact and Build Exclusion Rules

The `.gitignore` configuration isolates the workspace from generated build products, intermediate profiling files, temporary diagnostic dumps, and localized runtime installations (`setup.py` outputs) `[.gitignore:1-19]`. 

Key categories of excluded paths include:
- **Build and Output Directories:** `build*/`, `pack/`, `build-release*/`, `dist/`, `build-vision*/` `[.gitignore:12-13,46,52-53]()`.
- **Generated Models and Binaries:** `bench/tiny-*.gguf`, `bench/wide-*.gguf`, `bench/micro/*.exe`, `bench/micro/*.obj` `[.gitignore:4-7]()`.
- **Diagnostic and Profiler Dumps (P1 Hygiene):** `*.nsys-rep`, `*.sqlite`, `*.npz`, `*.occ1`, `td.log` `[.gitignore:20-26]()`.
- **Local Environment and Third-Party Clones:** `/.venv/`, `/third_party/llama.cpp`, `/models/`, `/packs/`, `/mtp/` `[.gitignore:29-34]()`.

### Natural-to-Code Entity Mapping: Gitignore Architecture

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]

    sub7 -->|TinyModels| G["bench/tiny-*.gguf"]
    sub7 -->|ProfilerArtifacts| H["*.nsys-rep"]
    sub7 -->|LocalEnvironment| I["/.venv/"]
    sub7 -->|ThirdPartyCaches| J["/third_party/llama.cpp"]

    G --> K[".gitignore:4"]
    H --> L[".gitignore:20"]
    I --> M[".gitignore:29"]
    J --> N[".gitignore:31"]

    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
```

Sources: `[.gitignore:1-63]()`

---

## 3. Third-Party Integration: `ggml`, `llama.cpp`, `ggml-tq`, and Overlays

Strata integrates core quantization layouts, dequantization routines, block formats, and codebook grids originating from `llama.cpp` (`ggml-common.h`, `ggml-cuda/vecdotq.cuh`, `ggml-cuda/dequantize.cuh`), distributed under the MIT license `[include/strata/kernels/iq_kernels.hpp:1-6]`.

### 3.1 I-Quant and Q2_0 Formats on GPU
The runtime implements low-bit quantization formats (`IQ1_M`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, `IQ3_XXS`, `IQ3_S`, `IQ4_NL`, and `Q2_0`) directly on the GPU to support memory-constrained MoE weight tiers `[include/strata/kernels/iq_kernels.hpp:1-5]`. Activations follow the `q8_1` contract (32 values per block, containing an `fp16` scale and an `fp16` sum) `[include/strata/kernels/iq_kernels.hpp:5-6]`.

### 3.2 Dynamic K-Quant Prompt Kernels (`strata_kq`)
To prevent the engine binary from bloating with statically linked K-quant prompt kernels (`Q4_K`, `Q5_K`, `Q5_1`, `Q6_K`), Strata utilizes an opt-in shared library (`strata_kq`) defined via `include/strata/prefill/mmq_kq_abi.hpp` `[include/strata/prefill/mmq_kq_abi.hpp:1-6]`. 

- **ABI Definition:** `strata_kq_abi()` verifies version compatibility and struct sizes (`mmq_args`) between the engine and the runtime library `[src/prefill/mmq_kq_lib.cu:32-34]`.
- **Loader Subsystem:** `src/prefill/mmq_kq_loader.cpp` opens `strata_kq.dll` (Windows) or `libstrata_kq.so` (Linux) adjacent to the engine executable when `STRATA_MMQ_KQ=1` is requested `[src/prefill/mmq_kq_loader.cpp:35-65]`.
- **Initialization & Execution:** `strata_kq_init()` initializes device contexts with `CUDA_MODULE_LOADING=EAGER`, and `strata_kq_run()` delegates prompt batch matrix-multiplications to llama.cpp's `mul_mat_q_case` implementations `[src/prefill/mmq_kq_lib.cu:35-60]`.

### 3.3 `ggml-tq`, `sfnx`, and Project Maya Overlays
For models utilizing trellis quantization (such as Gyro variants under `docs/GYRO.md`), the build system applies `cmake/strata_ggml_tq_overlay.cmake` `[docs/GYRO.md:95-101]`. This overlay injects `third_party/ggml-tq/` headers (`tq.cuh`) and custom quantization types (`TQ2_T`, `TQK6`, `TQK7`) into the compilation pipeline without requiring modifications to upstream `llama.cpp` sources `[docs/GYRO.md:95-101, src/prefill/moe_mmq.cu:20-30]`. Similarly, the `sfnx` all-cards split engine architecture and Project Maya overlays (`src/dsv41/`) integrate specialized DeepSeek-V4.1-Flash kernels and distributed ring collective routines in parallel architecture branches.

### Natural-to-Code Entity Mapping: K-Quant and TQ Overlay Integration

```mermaid
graph TD
    sub9["NaturalLanguageSpace"]
    sub10["CodeEntitySpace"]

    sub9 -->|ABIHeader| O["include/strata/prefill/mmq_kq_abi.hpp"]
    sub9 -->|DynamicLoader| P["src/prefill/mmq_kq_loader.cpp"]
    sub9 -->|TrellisOverlay| Q["cmake/strata_ggml_tq_overlay.cmake"]
    sub9 -->|TrellisKernels| R["third_party/ggml-tq/tq.cuh"]

    O --> S["include/strata/prefill/mmq_kq_abi.hpp:6"]
    P --> T["src/prefill/mmq_kq_loader.cpp:58"]
    Q --> U["cmake/strata_ggml_tq_overlay.cmake:1"]
    R --> V["third_party/ggml-tq/tq.cuh:1"]

    style S fill:none,stroke:#000,stroke-width:1px
    style T fill:none,stroke:#000,stroke-width:1px
    style U fill:none,stroke:#000,stroke-width:1px
    style V fill:none,stroke:#000,stroke-width:1px
```

Sources: `[include/strata/prefill/mmq_kq_abi.hpp:1-30]`, `[src/prefill/mmq_kq_loader.cpp:1-125]`, `[cmake/strata_ggml_tq_overlay.cmake:1-35]`, `[docs/GYRO.md:95-101]`

---

## 4. Licensing and Attribution

Strata is open-source under the MIT License `[LICENSE:1-21]`. This license covers the core codebase.

However, several components carry their own licenses:
- **Model Files:** The Qwen3.8-Flash-Next model and its variants (Coder, Swift 1.5, Unsloth UD-Q4/Q5/Q6_K_XL) are not part of the Strata repository itself. Their respective licenses apply to the model files `[data/quant_quality/v1/docs.txt:39-46]`.
- **`llama.cpp / ggml`:** Parts of `llama.cpp / ggml` are used and are under the MIT license `[data/quant_quality/v1/docs.txt:47-49]`.
- **Packaged Windows Components:** The `tools/hip/package_windows.py` script includes a `NOTICE.txt` detailing shipped AMD ROCm component licenses (rocBLAS, hipBLAS, hipBLASLt, rocm-core, rocSOLVER, amd_comgr) and redistributable Microsoft Visual C++ runtimes `[tools/hip/package_windows.py:41-51]`.

Sources: `[LICENSE:1-21]`, `[data/quant_quality/v1/docs.txt:37-49]`, `[tools/hip/package_windows.py:41-51]()`

---

## 5. `AGENTS.md` Conventions

The `AGENTS.md` file serves as a guide for AI coding assistants, detailing how to install and set up Strata for a user, and providing guidelines for working on the codebase `[AGENTS.md:1-17]`.

Key conventions for agents include:
- **Server Security:** Never expose the server beyond `127.0.0.1` without an API key (`--api-key <secret>`) `[AGENTS.md:11-12]`.
- **System Changes:** Agents should not modify system paths outside the Strata folder and its localized data directories `[AGENTS.md:13-14]`.
- **Documentation Style:** Maintain plain words, measured numbers with context, and no unsubstantiated claims `[AGENTS.md:22-23]`.
- **Testing Backends:** Build and test every target backend a file touches (CUDA, HIP, SYCL) before requesting review `[AGENTS.md:31]`.

Sources: `[AGENTS.md:1-36]()`

---

## 6. Data Profiles and Expert Caching Blobs

Runtime expert caching relies on pre-computed profile blobs stored in `data/expert-profile.bin` and `data/expert-profile-coder.bin` `[tools/make_profile.py:1-26]`. These binaries rank every `(layer, expert)` pair to determine which experts reside in VRAM slots initially.

The ranking utility `tools/make_profile.py` parses routing traces generated via `--dump-routing` and constructs custom profile blobs:
- **`read_profile` / `read_trace`**: Loads binary expert-profile and trace records `[tools/make_profile.py:37-58]`.
- **`rank_profile`**: Merges base profile rankings with trace frequencies to prioritize frequently accessed experts `[tools/make_profile.py:73-98]`.
- **`write_profile`**: Serializes the ranked pair sequence into the binary format consumed by the core runtime engine `[tools/make_profile.py:61-71]`.

### Natural-to-Code Entity Mapping: Expert Profile Pipeline

```mermaid
graph TD
    sub11["NaturalLanguageSpace"]
    sub12["CodeEntitySpace"]

    sub11 -->|ReadProfileBlob| AA["read_profile"]
    sub11 -->|ReadRoutingTrace| BB["read_trace"]
    sub11 -->|RankExpertPairs| CC["rank_profile"]
    sub11 -->|WriteBinaryBlob| DD["write_profile"]

    AA --> EE["tools/make_profile.py:37"]
    BB --> FF["tools/make_profile.py:47"]
    CC --> GG["tools/make_profile.py:73"]
    DD --> HH["tools/make_profile.py:61"]

    style EE fill:none,stroke:#000,stroke-width:1px
    style FF fill:none,stroke:#000,stroke-width:1px
    style GG fill:none,stroke:#000,stroke-width:1px
    style HH fill:none,stroke:#000,stroke-width:1px
```

Sources: `[tools/make_profile.py:1-127]`, `[tools/test_make_profile.py:1-105]`, `[data/expert-profile.bin]()`

---

## 7. GitHub Workflows, Issue Templates, and Documentation Map

### 7.1 GitHub Workflows and Issue Templates
Strata utilizes standardized GitHub issue templates and CI configurations to triage bug reports, feature requests, and benchmarks:
- **Issue Templates:** YAML-based templates under `.github/ISSUE_TEMPLATE/` (such as `feature_request.yml`, `question.yml`, `benchmark.yml`, and `config.yml`) enforce structured inputs for user reports.
- **Workflows:** Automation scripts under `.github/workflows/` (e.g., `title-area.yml`) manage PR metadata validation and integration sanity checks.

### 7.2 Documentation Map (`docs/`)
The `docs/` folder houses all user-facing and developer guides, structured around specific product surfaces and backends:
- **Core Guides:** `docs/README.md` `[docs/README.md:1-41]`, `INSTALL.md`, `MODELS.md`, `TERMINAL_LAUNCH.md` `[docs/TERMINAL_LAUNCH.md:1-10]`.
- **Hardware Backends:** `AMD_HIP.md`, `INTEL_ARC.md`, `MAC.md`, `STRIX_HALO.md`, `MULTI_GPU.md`.
- **Developer Documentation:** `SOURCE_INSTALL.md` `[docs/SOURCE_INSTALL.md:1-10]`, `DETAILS.md`, `BENCHMARK_PROTOCOL.md`.

Sources: `[docs/README.md:1-41]`, `[docs/TERMINAL_LAUNCH.md:1-10]`, `[.github/ISSUE_TEMPLATE/config.yml:1-10]`, `[.github/workflows/title-area.yml:1-10]`

---

# Page: Desktop App and Host Server

# Desktop App and Host Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/index.html](apps/host/index.html)
- [apps/host/server/index.mjs](apps/host/server/index.mjs)
- [apps/host/server/native-control.mjs](apps/host/server/native-control.mjs)
- [apps/host/server/native-parallel.mjs](apps/host/server/native-parallel.mjs)
- [apps/host/server/native-settings.mjs](apps/host/server/native-settings.mjs)
- [apps/host/src/components/NativeModels.tsx](apps/host/src/components/NativeModels.tsx)
- [apps/host/src/lib/drafting.ts](apps/host/src/lib/drafting.ts)
- [apps/host/src/lib/native.ts](apps/host/src/lib/native.ts)
- [apps/host/tests/drafting.test.mjs](apps/host/tests/drafting.test.mjs)
- [apps/host/tests/window-title.test.mjs](apps/host/tests/window-title.test.mjs)

</details>



The `apps/` directory houses the user-facing product surfaces of Strata, combining a cross-platform Tauri desktop shell (`apps/desktop`) with a self-contained Node.js host server [apps/host/server/index.mjs:24-32](). The host server (`apps/host/server/index.mjs`) manages hardware detection, the model library, engine lifecycles, agent sessions, and serves the React Web UI [apps/host/server/index.mjs:24-32](). 

This parent page provides a high-level overview of the desktop application and host server subsystems. Detailed technical specifications are organized into the child sections below.

```mermaid
title "Desktop Architecture to Code Entity Space"
graph TD
  subgraph DesktopShell["Desktop Shell (Rust/Tauri)"]
    TauriMain["main.rs"] --> TauriSupervisor["supervisor.rs"]
    TauriSupervisor --> TauriUpdater["updater.rs"]
  end
  subgraph HostServer["Host Server (Node.js)"]
    HttpServer["index.mjs"] --> NativeControl["native-control.mjs"]
    HttpServer --> AgentBridge["agent-bridge.mjs"]
    HttpServer --> AppStore["store.ts"]
  end
  TauriSupervisor -->|"Spawns and Monitors"| HttpServer
```
Sources: `apps/host/server/index.mjs:1-50`, `apps/host/server/native-control.mjs:1-40`

---

## 2.1. Native Control Plane

The native control plane provides a JSON-RPC bridge to Python-based Strata Control binaries, supporting packaged deployment modes, job persistence via `native-jobs.json`, auto-tuning, resource profiling, hardware probing, and engine installation or rollback [apps/host/server/native-control.mjs:1-57](). It governs configuration modules like `native-settings.mjs`, `native-parallel.mjs`, and `native-resources.mjs` [apps/host/server/native-control.mjs:1-11]().

For details, see [Native Control Plane](#2.1).
Sources: `apps/host/server/native-control.mjs:1-57`, `apps/host/server/native-settings.mjs:1-28`, `apps/host/server/native-parallel.mjs:1-22`

---

## 2.2. Agent Bridge and Harness Integration

The agent subsystem integrates DeepSeek Harness sessions with execution mode presets (manual, plan, and bypass), `strata-gate` permissions, turn projector events, timeskip version forks, web search integration, custom skills, and model providers [apps/host/server/index.mjs:13-21](). It exposes a chat streaming HTTP API for real-time interaction [apps/host/server/index.mjs:51-64]().

For details, see [Agent Bridge and Harness Integration](#2.2).
Sources: `apps/host/server/index.mjs:13-21`, `apps/host/server/index.mjs:51-64`

---

## 2.3. Host Web UI (React)

The React-based frontend (`apps/host/src`) provides screens for Chat, ModelRun, Monitor, Serving, Setup, and Skills. Reusable components include `NativeModels`, `NativeTune`, `GuidedSetup`, `PcFitCard`, and Markdown renderers, backed by synchronization libraries like `native.ts`, polling routines, localization files, and styling frameworks [apps/host/src/components/NativeModels.tsx:1-38]().

For details, see [Host Web UI (React)](#2.3).
Sources: `apps/host/src/components/NativeModels.tsx:1-38`, `apps/host/src/lib/native.ts:1-25`

---

## 2.4. Monitoring, Telemetry and Storage

The host server implements monitoring dashboards, system telemetry collectors, device sensor probes, polling loops for Windows environments, serving performance metrics, state persistence via `store.mjs`, model directory managers, and local port-sharing mechanisms [apps/host/server/index.mjs:33-50]().

For details, see [Monitoring, Telemetry and Storage](#2.4).
Sources: `apps/host/server/index.mjs:33-50`

---

## 2.5. Desktop Shell, Packaging and Updates

The `apps/desktop` directory contains the Tauri and Rust desktop shell (`main.rs`, `updater.rs`, `supervisor.rs`), build configurations for NSIS installers, DMG packages, macOS code-signing utilities, and host-side bundled engine update workflows [apps/host/server/index.mjs:65-75]().

For details, see [Desktop Shell, Packaging and Updates](#2.5).
Sources: `apps/host/server/index.mjs:65-75`

---

```mermaid
title "Request and Event Flow Entity Map"
graph TD
  ReactUI["NativeModels.tsx"] -->|"HTTP /api/native"| ExpressServer["index.mjs"]
  ExpressServer -->|"JSON-RPC"| NativeCtl["native-control.mjs"]
  ExpressServer -->|"Harness RPC"| AgentB["agent-bridge.mjs"]
  AgentB -->|"NDJSON Stream and Events"| ReactUI
```
Sources: `apps/host/server/index.mjs:1-50`, `apps/host/server/native-control.mjs:1-35`, `apps/host/src/components/NativeModels.tsx:20-30`

---

# Page: Native Control Plane

# Native Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/native-control.mjs](apps/host/server/native-control.mjs)
- [apps/host/server/native-gateway.mjs](apps/host/server/native-gateway.mjs)
- [apps/host/server/native-parallel.mjs](apps/host/server/native-parallel.mjs)
- [apps/host/server/native-resources.mjs](apps/host/server/native-resources.mjs)
- [apps/host/server/native-settings.mjs](apps/host/server/native-settings.mjs)
- [apps/host/src/components/NativeModels.tsx](apps/host/src/components/NativeModels.tsx)
- [apps/host/src/lib/drafting.ts](apps/host/src/lib/drafting.ts)
- [apps/host/src/lib/native.ts](apps/host/src/lib/native.ts)
- [apps/host/tests/drafting.test.mjs](apps/host/tests/drafting.test.mjs)
- [apps/host/tests/native-gateway.test.mjs](apps/host/tests/native-gateway.test.mjs)
- [apps/host/tests/packaged-control.test.mjs](apps/host/tests/packaged-control.test.mjs)
- [apps/host/tests/resource-ram.test.mjs](apps/host/tests/resource-ram.test.mjs)
- [metal/CMakeLists.txt](metal/CMakeLists.txt)
- [metal/src/engine/stubs_0291.cpp](metal/src/engine/stubs_0291.cpp)
- [packaging/build_dsv41_hip_linux.sh](packaging/build_dsv41_hip_linux.sh)
- [packaging/build_hip_linux.sh](packaging/build_hip_linux.sh)
- [strata_control/journal.py](strata_control/journal.py)
- [strata_control/management.py](strata_control/management.py)
- [tests/terminal/test_runtime.py](tests/terminal/test_runtime.py)

</details>



## Purpose and Scope

The Native Control Plane acts as the infrastructural bridge between the Node.js host server (`apps/host/server/native-control.mjs`) and the underlying Python Strata Control runtime (`apps/host/server/control-runtime.mjs`) [apps/host/server/native-control.mjs:1-16](), [apps/host/server/control-runtime.mjs:1-10](). It coordinates hardware probing, model library state, engine lifecycle management, automated resource tuning, and asynchronous job execution (`native-jobs.json`) within both development and packaged distribution modes [apps/host/server/native-control.mjs:35-57]().

Sources: apps/host/server/native-control.mjs, apps/host/server/control-runtime.mjs

---

## Control Runtime and Component Discovery

The module `apps/host/server/control-runtime.mjs` manages the discovery, environment sanitization, and execution interface for the bundled Python Strata Control distribution.

### Key Functions and Execution Rules
* **`findControl()`**: Locates the Strata Control component directory by inspecting the `STRATA_CONTROL_DIR` environment variable, scanning adjacent installation folders relative to the host directory, or falling back to the user's components directory [apps/host/tests/packaged-control.test.mjs:27-50]().
* **`controlEnvironment()`**: Sanitizes the execution environment for Python child processes by stripping inherited user-site site packages, virtual environments, and external interpreter variables (`PYTHONHOME`, `PYTHONPATH`, `VIRTUAL_ENV`, `STRATA_PYTHON`), while enforcing `PYTHONNOUSERSITE='1'` and `STRATA_NO_ACQUIRE='1'` to prevent automatic package installation in packaged mode [apps/host/tests/packaged-control.test.mjs:52-70]().
* **`runCli()`**: Executes Strata CLI subcommands directly against the Python control entry point (`strata.py`) without invoking a shell, ensuring reliable JSON output streaming and `windowsHide` process management [apps/host/tests/packaged-control.test.mjs:72-87]().

```mermaid
graph TD
    A["findControl"] --> B["Locate Component Dir"]
    B --> C["controlEnvironment"]
    C --> D["Sanitize Env Vars"]
    D --> E["runCli"]
    E --> F["Spawn Python CLI Process"]

    sub5["Sources: apps/host/server/control-runtime.mjs"]
    style sub5 fill:none,stroke:none
```
Sources: apps/host/server/control-runtime.mjs, apps/host/tests/packaged-control.test.mjs

---

## JSON-RPC Bridge and Job Persistence

The core orchestration engine is instantiated via `createNativeControl()` in `apps/host/server/native-control.mjs` [apps/host/server/native-control.mjs:35-57](). It maintains state maps for active instances, background processes, and asynchronous jobs persisted to `native-jobs.json` [apps/host/server/native-control.mjs:39-42]().

### Job State Recovery and App Updates
When the host initializes, it reads `native-jobs.json` and evaluates pending or running jobs against the current application lifecycle. Using `settledByAppUpdate()` and `appProgramNewerThan()`, it detects whether a job interrupted by an application update completed successfully via the installer or failed due to an abrupt shutdown [apps/host/server/native-control.mjs:42-48]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["App Launch & Job Recovery"]
        NL2["Job Status Evaluation"]
        NL3["Spawn Engine Process"]
    end

    subgraph "Code Entity Space"
        CE1["readJson(native-jobs.json)"]
        CE2["settledByAppUpdate() & appProgramNewerThan()"]
        CE3["spawnProcess() in native-control.mjs"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 --> CE3
    CE2 --> CE3

    sub6["Sources: apps/host/server/native-control.mjs"]
    style sub6 fill:none,stroke:none
```
Sources: apps/host/server/native-control.mjs

---

## Resource Profiles, Auto-Tuning, and Parallel Execution

Native control integrates specialized resource handlers (`native-resources.mjs`, `native-parallel.mjs`, `native-settings.mjs`) and an automated calibration subsystem (`native-autotune.mjs`) to match model requirements with physical host capabilities [apps/host/server/native-control.mjs:4-19]().

### Subsystem Roles
* **`native-parallel.mjs`**: Computes GPU parallelism parameters, managing fallback notes and multi-GPU routing matrices (`chooseParallel`, `applyParallel`, `withoutParallel`) [apps/host/server/native-parallel.mjs:1-10]().
* **`native-resources.mjs`**: Handles resource allocation profiles, VRAM reservations (`--vram-reserve-mib`), and safe startup guards (`resourceSettings`, `saferStart`, `reserveChoice`) [apps/host/server/native-resources.mjs:1-15]().
* **`native-settings.mjs`**: Defines editable native fields (`NATIVE_FIELDS`), environment flags (`ENV_FLAG`), and performance speed switches (`SPEED_SWITCHES`) [apps/host/server/native-settings.mjs:1-54]().
* **`native-autotune.mjs`**: Coordinates with Strata Control's autotuner (`strata tune auto`) via `createAutoTune()` to benchmark and generate optimized run configurations in the `native-tune` working directory [apps/host/server/native-control.mjs:54-57]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["Resource Calibration"]
        NL_B["Parallel Slot Allocation"]
        NL_C["Auto-Tune Benchmark"]
    end

    subgraph "Code Entity Space"
        CE_A["resourceSettings() in native-resources.mjs"]
        CE_B["chooseParallel() in native-parallel.mjs"]
        CE_C["createAutoTune() in native-autotune.mjs"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_C

    sub7["Sources: apps/host/server/native-control.mjs, apps/host/server/native-autotune.mjs, apps/host/server/native-parallel.mjs, apps/host/server/native-resources.mjs"]
    style sub7 fill:none,stroke:none
```
Sources: apps/host/server/native-control.mjs, apps/host/server/native-parallel.mjs, apps/host/server/native-resources.mjs, apps/host/server/native-autotune.mjs, apps/host/server/native-settings.mjs

---

# Page: Agent Bridge and Harness Integration

# Agent Bridge and Harness Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/scripts/agent-lost-e2e.mjs](apps/host/scripts/agent-lost-e2e.mjs)
- [apps/host/server/agent/README.md](apps/host/server/agent/README.md)
- [apps/host/server/agent/agent-bridge.mjs](apps/host/server/agent/agent-bridge.mjs)
- [apps/host/server/agent/events.mjs](apps/host/server/agent/events.mjs)
- [apps/host/server/agent/plugins/strata-context.mjs](apps/host/server/agent/plugins/strata-context.mjs)
- [apps/host/server/agent/reply-cut.mjs](apps/host/server/agent/reply-cut.mjs)
- [apps/host/server/artifacts.mjs](apps/host/server/artifacts.mjs)
- [apps/host/src/components/ArtifactCard.tsx](apps/host/src/components/ArtifactCard.tsx)
- [apps/host/src/lib/store.ts](apps/host/src/lib/store.ts)
- [apps/host/src/lib/types.ts](apps/host/src/lib/types.ts)
- [apps/host/tests/agent-lost.test.mjs](apps/host/tests/agent-lost.test.mjs)
- [apps/host/tests/agent-tools.test.mjs](apps/host/tests/agent-tools.test.mjs)
- [apps/host/tests/chat-shell.test.mjs](apps/host/tests/chat-shell.test.mjs)
- [apps/host/tests/helpers/scripted-worker.mjs](apps/host/tests/helpers/scripted-worker.mjs)

</details>



The purpose of this page is to document the implementation of the agent bridge (`apps/host/server/agent/*`), which translates Strata chat threads into managed DeepSeek Harness (DSH) sessions. This subsystem encompasses Harness process pinning, gateway communication, mode presets (`manual`/`plan`/`bypass`), approval interception via `strata-gate.mjs`, session state restoration, timeskip experimental forks, and turn event projection.

Sources: `[apps/host/server/agent/README.md:1-23]()`

---

## 1. Harness Runtime and Gateway Integration

The host manages a single, pinned DeepSeek Harness process (`dsh --profile web`) via `apps/host/server/agent/harness-runtime.mjs`. The `HarnessProcess` class discovers the component installation directory, scrubs ambient credentials from the environment, starts the process on a loopback port, and ensures dangling child processes are reclaimed when the host exits.

Communication with the running Harness occurs over HTTP RPC and a multiplexed WebSocket connection (`remote.mux`) implemented in `apps/host/server/agent/gateway-client.mjs`. This client handles subscriptions to `$events` and individual session follow streams (`session/follow`).

### Diagram: Harness Architecture to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Harness Process Supervisor"]
        B["WebSocket Event Multiplexer"]
        C["Environment Credential Scrubber"]
    end

    subgraph "Code Entity Space"
        D["HarnessProcess @ apps/host/server/agent/harness-runtime.mjs:1-120"]
        E["GatewayClient @ apps/host/server/agent/gateway-client.mjs:1-95"]
        F["agentEnvironment @ apps/host/server/agent/harness-runtime.mjs:62-64"]
    end

    A --> D
    B --> E
    C --> F
```
*Sources: `[apps/host/server/agent/harness-runtime.mjs:1-120]()`, `[apps/host/server/agent/gateway-client.mjs:1-95]()`*

---

## 2. Session Mapping and Turn Execution

The agent bridge (`apps/host/server/agent/agent-bridge.mjs`) maintains a stable mapping between Strata chat identifiers and Harness session IDs, persisted in `<data>/agent/sessions.json`. 

When a chat turn initiates, `createSessionWhenReady` handles cases where the Harness plugins (such as sandbox or workflow engine) are still booting up. It retries creation over a specified window (`readyMs = 60000`, `retryMs = 1500`) before raising an `AgentUnavailable` error [apps/host/server/agent/agent-bridge.mjs:71-92].

```mermaid
sequenceDiagram
    participant UI as "Chat UI"
    participant Bridge as "AgentBridge @ agent-bridge.mjs"
    participant Gateway as "GatewayClient @ gateway-client.mjs"
    participant Harness as "DeepSeek Harness"

    UI->>Bridge: "POST /api/chat/stream (chatId, prompt)"
    Bridge->>Gateway: "session/create or resume"
    alt Plugins Starting Up
        Gateway--xBridge: "waiting for sandbox/shell"
        Note over Bridge: Retry every 1.5s up to 60s
    end
    Gateway-->>Bridge: "Session Active (sessionId)"
    Bridge->>Gateway: "session/follow (stream)"
    Gateway-->>Bridge: "NDJSON Frames & Events"
    Bridge-->>UI: "Projected Turn Frames"
```
*Sources: `[apps/host/server/agent/agent-bridge.mjs:71-110]()`, `[apps/host/server/agent/gateway-client.mjs:1-50]()`*

Sources: `[apps/host/server/agent/agent-bridge.mjs:1-110]()`

---

## 3. Mode Presets and Strata-Gate Approvals

Chat behavior is governed by three strict mode presets (`manual`, `plan`, `bypass`) defined in `apps/host/server/agent/profile.mjs:39-43`. Each mode sets a sandbox boundary and an approval policy:

| Mode | Preset Key | Sandbox | Approval Policy | Behavior |
| --- | --- | --- | --- | --- |
| **Manual** | `strata-manual` | `danger-full-access` | `ask` | Intercepted by `strata-gate.mjs`; prompts user before mutating files or executing non-read-only commands. |
| **Plan** | `strata-plan` | `read-only` | `never` | Disallows mutations entirely without prompting. |
| **Bypass** | `strata-bypass` | `danger-full-access` | `never` | Full access without approval checks. |

### Diagram: Mode and Gate Mapping to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Manual Mode Rules"]
        B["Read-Only Shell Filter"]
        C["Approval Gate Plugin"]
    end

    subgraph "Code Entity Space"
        D["MODE_PRESETS @ apps/host/server/agent/profile.mjs:39-43"]
        E["isReadOnlyShell @ apps/host/server/agent/plugins/strata-gate.mjs:10-50"]
        F["GATE_PLUGIN @ apps/host/server/agent/profile.mjs:57"]
    end

    A --> D
    B --> E
    C --> F
```
*Sources: `[apps/host/server/agent/profile.mjs:39-57]()`, `[apps/host/server/agent/plugins/strata-gate.mjs:10-50]()`*

Sources: `[apps/host/server/agent/profile.mjs:39-67]()`, `[apps/host/server/agent/plugins/strata-gate.mjs:1-100]()`

---

## 4. Event Projection and Streaming API

Raw events from `session/follow` streams and `assistant-stream` chunks are converted by `TurnProjector` (`apps/host/server/agent/events.mjs`) into the NDJSON frames expected by the chat UI (`queued`, `start`, `reasoning`, `delta`, `agent-tool`, `done`, `error`) [apps/host/server/agent/README.md:24-28].

Tool calls are mapped to user-friendly terminology via `VERBS` and scoped classifiers (`toolScope`) so that internal names like `pwsh` or `write` present cleanly as "Running a command" or "Writing a file" [apps/host/server/agent/events.mjs:22-92].

Sources: `[apps/host/server/agent/events.mjs:1-111]()`

---

## 5. Timeskip Forks

Managed under `apps/host/server/timeskip-fork.mjs`, the time-skip feature executes A/B trial forks of a project workspace:
1. Dissects a request into a read-only plan (`plan.mjs`).
2. Evaluates the single most impactful step (lever) via `leverPrompt` and `parseLever`.
3. Runs Agent A through the full plan.
4. Forks the workspace directory to Agent B at the checkpoint preceding the lever, applying an improved plan.
5. Presents side-by-side results for user selection ("Keep A" / "Keep B").

Sources: `[apps/host/server/timeskip-fork.mjs:1-108]()`

---

## 6. Model Providers and Tool Configuration

External API connections and credentials are handled by `apps/host/server/model-providers.mjs`, which persists configurations securely in `model-providers.json` with strict file permissions (`0o600`) [apps/host/server/model-providers.mjs:53-69]. 

The agent profile generator (`apps/host/server/agent/profile.mjs`) aggregates ready local Strata engines and active external providers into the `llm-pi-ai` configuration structure consumed by the Harness, mapping credential variable names (`apiKeyEnv`) without exposing secrets in logs or profile dumps [apps/host/server/agent/profile.mjs:1-103].

Sources: `[apps/host/server/model-providers.mjs:1-92]`, `[apps/host/server/agent/profile.mjs:1-103]()`

---

# Page: Host Web UI (React)

# Host Web UI (React)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/scripts/make-pick-locales.py](apps/host/scripts/make-pick-locales.py)
- [apps/host/scripts/make-r3-locales.py](apps/host/scripts/make-r3-locales.py)
- [apps/host/scripts/make-ui-locales.py](apps/host/scripts/make-ui-locales.py)
- [apps/host/scripts/ui-do-drive.mjs](apps/host/scripts/ui-do-drive.mjs)
- [apps/host/server/native-ds-args.mjs](apps/host/server/native-ds-args.mjs)
- [apps/host/server/native-vision.mjs](apps/host/server/native-vision.mjs)
- [apps/host/server/run-config-check.mjs](apps/host/server/run-config-check.mjs)
- [apps/host/src/components/EngineUpdateCard.tsx](apps/host/src/components/EngineUpdateCard.tsx)
- [apps/host/src/components/GuidedSetup.tsx](apps/host/src/components/GuidedSetup.tsx)
- [apps/host/src/components/NativeTune.tsx](apps/host/src/components/NativeTune.tsx)
- [apps/host/src/components/TuneRunView.tsx](apps/host/src/components/TuneRunView.tsx)
- [apps/host/src/components/VersionPicker.tsx](apps/host/src/components/VersionPicker.tsx)
- [apps/host/src/lib/default-context.ts](apps/host/src/lib/default-context.ts)
- [apps/host/src/lib/native-catalog.ts](apps/host/src/lib/native-catalog.ts)
- [apps/host/src/lib/native-fit.ts](apps/host/src/lib/native-fit.ts)
- [apps/host/src/lib/tune-outcome.ts](apps/host/src/lib/tune-outcome.ts)
- [apps/host/src/locales/fix-de.json](apps/host/src/locales/fix-de.json)
- [apps/host/src/locales/fix-en.json](apps/host/src/locales/fix-en.json)
- [apps/host/src/locales/fix-es.json](apps/host/src/locales/fix-es.json)
- [apps/host/src/locales/fix-fr.json](apps/host/src/locales/fix-fr.json)
- [apps/host/src/locales/fix-ja.json](apps/host/src/locales/fix-ja.json)
- [apps/host/src/locales/fix-ko.json](apps/host/src/locales/fix-ko.json)
- [apps/host/src/locales/fix-pt.json](apps/host/src/locales/fix-pt.json)
- [apps/host/src/locales/fix-ru.json](apps/host/src/locales/fix-ru.json)
- [apps/host/src/locales/fix-zh.json](apps/host/src/locales/fix-zh.json)
- [apps/host/src/locales/pick-de.json](apps/host/src/locales/pick-de.json)
- [apps/host/src/locales/pick-en.json](apps/host/src/locales/pick-en.json)
- [apps/host/src/locales/pick-es.json](apps/host/src/locales/pick-es.json)
- [apps/host/src/locales/pick-fr.json](apps/host/src/locales/pick-fr.json)
- [apps/host/src/locales/pick-ja.json](apps/host/src/locales/pick-ja.json)
- [apps/host/src/locales/pick-ko.json](apps/host/src/locales/pick-ko.json)
- [apps/host/src/locales/pick-pt.json](apps/host/src/locales/pick-pt.json)
- [apps/host/src/locales/pick-ru.json](apps/host/src/locales/pick-ru.json)
- [apps/host/src/locales/pick-zh.json](apps/host/src/locales/pick-zh.json)
- [apps/host/src/locales/r3-de.json](apps/host/src/locales/r3-de.json)
- [apps/host/src/locales/r3-en.json](apps/host/src/locales/r3-en.json)
- [apps/host/src/locales/r3-es.json](apps/host/src/locales/r3-es.json)
- [apps/host/src/locales/r3-fr.json](apps/host/src/locales/r3-fr.json)
- [apps/host/src/locales/r3-ja.json](apps/host/src/locales/r3-ja.json)
- [apps/host/src/locales/r3-ko.json](apps/host/src/locales/r3-ko.json)
- [apps/host/src/locales/r3-pt.json](apps/host/src/locales/r3-pt.json)
- [apps/host/src/locales/r3-ru.json](apps/host/src/locales/r3-ru.json)
- [apps/host/src/locales/r3-zh.json](apps/host/src/locales/r3-zh.json)
- [apps/host/src/locales/ui-de.json](apps/host/src/locales/ui-de.json)
- [apps/host/src/locales/ui-en.json](apps/host/src/locales/ui-en.json)
- [apps/host/src/locales/ui-es.json](apps/host/src/locales/ui-es.json)
- [apps/host/src/locales/ui-fr.json](apps/host/src/locales/ui-fr.json)
- [apps/host/src/locales/ui-ja.json](apps/host/src/locales/ui-ja.json)
- [apps/host/src/locales/ui-ko.json](apps/host/src/locales/ui-ko.json)
- [apps/host/src/locales/ui-pt.json](apps/host/src/locales/ui-pt.json)
- [apps/host/src/locales/ui-ru.json](apps/host/src/locales/ui-ru.json)
- [apps/host/src/locales/ui-zh.json](apps/host/src/locales/ui-zh.json)
- [apps/host/src/styles/app.css](apps/host/src/styles/app.css)
- [apps/host/tests/deepseek-context.test.mjs](apps/host/tests/deepseek-context.test.mjs)
- [apps/host/tests/guided-setup-empty-catalog.test.mjs](apps/host/tests/guided-setup-empty-catalog.test.mjs)
- [apps/host/tests/native-ds-args.test.mjs](apps/host/tests/native-ds-args.test.mjs)
- [apps/host/tests/native-onboarding.test.mjs](apps/host/tests/native-onboarding.test.mjs)
- [apps/host/tests/ui-do.test.mjs](apps/host/tests/ui-do.test.mjs)
- [apps/host/tests/version-picker.test.mjs](apps/host/tests/version-picker.test.mjs)
- [strata_control/default_context.py](strata_control/default_context.py)

</details>



## Purpose and Scope
This wiki page details the architecture, implementation, and data flow of the React-based Host Web UI located in `apps/host/src/` and its supporting server-side bridges under `apps/host/server/`. The UI serves as the primary interactive control surface for Strata, managing model execution, hardware telemetry, serving configuration, agent integration via chat, and prompt/skill management.

For details on chat transcripts, task boards, and artifact panels, see [Chat, Tasks and Artifacts Surfaces](#2.3.1).

Sources: `apps/host/src/lib/types.ts:1-2` [apps/host/src/lib/types.ts]()

---

## 1. UI Architecture and Component Topology

The Host Web UI is organized into distinct screens (`Chat`, `ModelRun`, `Monitor`, `Serving`, `Setup`, `Skills`, `Tuning`) and modular components (`NativeModels`, `NativeTune`, `GuidedSetup`, `PcFitCard`, `VersionPicker`, `Markdown`) [apps/host/src/screens/ModelRun.tsx:1-30](). State flows unidirectionally from the Node.js host server polling loop through state stores (`apps/host/src/lib/store.ts`) and native bridge bindings (`apps/host/src/lib/native.ts`) down to React functional components.

```mermaid
graph TD
    subgraph "Natural_Language_Space_Host_Presentation_Layer"
        A["ModelRunScreen"]
        B["ServingScreen"]
        C["ChatScreen"]
    end
    subgraph "Code_Entity_Space_Implementation_Files"
        D["apps/host/src/screens/ModelRun.tsx"]:::file
        E["apps/host/src/screens/Serving.tsx"]:::file
        F["apps/host/src/screens/Chat.tsx"]:::file
        G["apps/host/src/lib/store.ts"]:::file
        H["apps/host/src/lib/native.ts"]:::file
    end
    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> H
```
*Figure 1: Bridging user-facing screens to code entities.*

Sources: `apps/host/src/screens/ModelRun.tsx:1-30` [apps/host/src/screens/ModelRun.tsx:1-30](), `apps/host/src/screens/Serving.tsx:1-15` [apps/host/src/screens/Serving.tsx:1-15]()

---

## 2. State Management and Native Polling Subsystems

The UI maintains reactivity via external store subscriptions and native RPC polling bindings. The native subsystem (`apps/host/src/lib/native.ts`) synchronizes jobs, backend catalog definitions, and model states with the Python Strata Control plane.

```mermaid
graph TD
    subgraph "State_Synchronization_Pipeline"
        I["Node.js Host Server"] -->|JSON-RPC_Poll| J["apps/host/src/lib/native.ts"]
        J -->|subscribeNative| K["useSyncExternalStore"]
        K --> L["ModelRunScreen apps/host/src/screens/ModelRun.tsx"]
        K --> M["NativeModels apps/host/src/components/NativeModels.tsx"]
    end
```
*Figure 2: Native polling loop and subscription flow.*

Sources: `apps/host/src/screens/ModelRun.tsx:36-49` [apps/host/src/screens/ModelRun.tsx:36-49]()

---

## 3. Core Screens: Model Management and Serving

### Model Run Screen (`ModelRun.tsx`)
The `ModelRunScreen` routes between legacy parameter configurations and the modern `NativeModels` / `NativeLocalModel` interfaces [apps/host/src/screens/ModelRun.tsx:36-49](). It tracks device choices (`auto`, custom GPU masks), execution modes, profile state persistence (`run-profiles.ts`), and issue diagnostics [apps/host/src/screens/ModelRun.tsx:56-114]().

### Serving Screen (`Serving.tsx`)
The `ServingScreen` exposes API base URLs, model identifiers, protocol selectors (`openai`, `responses`, `anthropic`), and active request inspection [apps/host/src/screens/Serving.tsx:13-62](). It compiles live `curl` command strings for testing [apps/host/src/screens/Serving.tsx:79-80]() and controls Cloudflare tunnel dialogs [apps/host/src/screens/Serving.tsx:25-26]() and API key generation [apps/host/src/screens/Serving.tsx:35-35]().

Sources: `apps/host/src/screens/ModelRun.tsx:36-114` [apps/host/src/screens/ModelRun.tsx:36-114](), `apps/host/src/screens/Serving.tsx:13-80` [apps/host/src/screens/Serving.tsx:13-80]()

---

## 4. Rich Components and Subsystem Utilities

### Markdown Renderer (`Markdown.tsx`)
The `Markdown` component (`apps/host/src/components/Markdown.tsx`) handles safe, dependency-free parsing of LLM markdown output [apps/host/src/components/Markdown.tsx:1-3](). It splits inline marks [apps/host/src/components/Markdown.tsx:10-38](), handles LaTeX math blocks via `MathView` [apps/host/src/components/Markdown.tsx:40-50](), renders syntax-highlighted code blocks with copy actions [apps/host/src/components/Markdown.tsx:80-88](), and builds responsive tables and image cards [apps/host/src/components/Markdown.tsx:115-123]().

### Local GGUF Import (`NativeLocalModel.tsx`)
`NativeLocalModel` allows users to import unmanaged local GGUF directories or individual `.gguf` files [apps/host/src/components/NativeLocalModel.tsx:28-30](). The client issues preview checks via `/api/native/local/preview` [apps/host/src/components/NativeLocalModel.tsx:44-44](), runs diagnostic classifiers (`problem()`) on invalid files [apps/host/src/components/NativeLocalModel.tsx:15-26](), and triggers preparation jobs [apps/host/src/components/NativeLocalModel.tsx:58-69]().

Sources: `apps/host/src/components/Markdown.tsx:1-123` [apps/host/src/components/Markdown.tsx:1-123](), `apps/host/src/components/NativeLocalModel.tsx:15-69` [apps/host/src/components/NativeLocalModel.tsx:15-69]()

---

## 5. Styling, Localization, and QA Test Harnesses

### Styling Constraints (`app.css`)
UI layout adjustments, fluid geometry tokens, motion curves (`--st-ease-standard`), composer heights, and responsive layout variables are defined in `apps/host/src/styles/app.css` [apps/host/src/styles/app.css:32-66]().

### Localization Catalogs
Interface translations across supported languages (`en`, `zh`, `ja`, `de`, `es`, `ru`, `pt`, `ko`, `fr`) are maintained via dedicated catalogs (`apps/host/src/locales/ui-<lang>.json`) validated through test runners like `apps/host/tests/ui-do.test.mjs` [apps/host/tests/ui-do.test.mjs:19-36]().

Sources: `apps/host/src/styles/app.css:32-66` [apps/host/src/styles/app.css:32-66](), `apps/host/tests/ui-do.test.mjs:19-36` [apps/host/tests/ui-do.test.mjs:19-36]()

---

# Page: Chat, Tasks and Artifacts Surfaces

# Chat, Tasks and Artifacts Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/scripts/chat-growth-proxy.mjs](apps/host/scripts/chat-growth-proxy.mjs)
- [apps/host/scripts/chat-growth.mjs](apps/host/scripts/chat-growth.mjs)
- [apps/host/server/artifacts.mjs](apps/host/server/artifacts.mjs)
- [apps/host/src/components/ArtifactCard.tsx](apps/host/src/components/ArtifactCard.tsx)
- [apps/host/src/components/ArtifactPanel.tsx](apps/host/src/components/ArtifactPanel.tsx)
- [apps/host/src/components/ChatToolbar.tsx](apps/host/src/components/ChatToolbar.tsx)
- [apps/host/src/components/CloudflareDialog.tsx](apps/host/src/components/CloudflareDialog.tsx)
- [apps/host/src/components/CopyBtn.tsx](apps/host/src/components/CopyBtn.tsx)
- [apps/host/src/components/Deliverables.tsx](apps/host/src/components/Deliverables.tsx)
- [apps/host/src/components/SubagentRow.tsx](apps/host/src/components/SubagentRow.tsx)
- [apps/host/src/components/TaskBoard.tsx](apps/host/src/components/TaskBoard.tsx)
- [apps/host/src/lib/deliverables.ts](apps/host/src/lib/deliverables.ts)
- [apps/host/src/lib/draft-view.ts](apps/host/src/lib/draft-view.ts)
- [apps/host/src/lib/use-copy.ts](apps/host/src/lib/use-copy.ts)
- [apps/host/src/screens/Chat.tsx](apps/host/src/screens/Chat.tsx)
- [apps/host/src/screens/Tasks.tsx](apps/host/src/screens/Tasks.tsx)
- [apps/host/src/styles/annotation-fixes.css](apps/host/src/styles/annotation-fixes.css)
- [apps/host/src/styles/board.css](apps/host/src/styles/board.css)
- [apps/host/src/styles/liquid.css](apps/host/src/styles/liquid.css)
- [apps/host/tests/answer-text.test.mjs](apps/host/tests/answer-text.test.mjs)
- [apps/host/tests/chat-details.test.mjs](apps/host/tests/chat-details.test.mjs)
- [apps/host/tests/chat-render-memo.test.mjs](apps/host/tests/chat-render-memo.test.mjs)
- [apps/host/tests/chat-shell.test.mjs](apps/host/tests/chat-shell.test.mjs)
- [apps/host/tests/clipboard-copy.test.mjs](apps/host/tests/clipboard-copy.test.mjs)
- [apps/host/tests/new-chat-button.test.mjs](apps/host/tests/new-chat-button.test.mjs)
- [apps/host/tests/reliability.test.mjs](apps/host/tests/reliability.test.mjs)
- [apps/host/tests/ui-r3.test.mjs](apps/host/tests/ui-r3.test.mjs)

</details>



## Purpose and Scope
This page details the implementation of the three core product interaction surfaces within the Strata Host Web UI (`apps/host/src`): the **Chat Transcript and Composer** (`Chat.tsx`, `ChatToolbar.tsx`), the **Tasks and Board Management** (`Tasks.tsx`, `TaskBoard.tsx`), and the **Deliverables and Artifacts Panel** (`ArtifactPanel.tsx`, `Deliverables.tsx`). It also documents **TimeSkip panels**, the **Liquid Glass and Board styling layers** (`liquid.css`, `board.css`), and the regression test suites (`ui-r3.test.mjs`).

Sources: `[apps/host/src/screens/Chat.tsx:1-830]`, `[apps/host/src/screens/Tasks.tsx:1-96]`, `[apps/host/tests/ui-r3.test.mjs:1-83]()`

---

## 1. Chat Transcript Rendering and Memoization Architecture

The chat interface is hosted in `ChatScreen` (`[apps/host/src/screens/Chat.tsx:52]()`), which monitors active sessions, streaming tokens, user selection text for quoting [`[apps/host/src/screens/Chat.tsx:77-94]()`], parked messages [`[apps/host/src/screens/Chat.tsx:95-102]()`], and persisted drafts [`[apps/host/src/screens/Chat.tsx:103-110]()`].

To prevent excessive main-thread work and DOM garbage collection overhead during high-frequency token streaming (where 10+ turns would otherwise re-render the entire chat history), message rows are wrapped in React's `memo` [`[apps/host/tests/chat-render-memo.test.mjs:11-14]()`]:

```typescript
const Message = memo(MessageView);
```

Furthermore, event handlers passed down to message rows are stabilized using `useMemo` with empty dependency arrays [`[apps/host/tests/chat-render-memo.test.mjs:16-21]()`]:

```typescript
const messageHandlers = useMemo(() => ({
  onEditPrompt,
  onPreview,
  onOpenTimeSkip,
  onOpenLink
}), []);
```

### Natural Language to Code Entity Space: Chat Streaming & Rendering

```mermaid
graph TD
    UserQuery["User Natural Language Prompt"] -->|Streamed SSE/HTTP| StoreQueue[store.ts queueText]
    StoreQueue -->|Batched 90ms Frame| ChatScreen["Chat.tsx (ChatScreen)"]
    ChatScreen -->|Props & Stable Handlers| MemoMessage["MessageView (memo)"]
    MemoMessage -->|Incremental DOM Patch| Transcripts["Chat Transcript Surface"]
```
Sources: `[apps/host/src/screens/Chat.tsx:52-830]`, `[apps/host/tests/chat-render-memo.test.mjs:1-33]()`

---

## 2. Chat Toolbar, Composer, and Subagents

The top of the chat surface is managed by `ChatToolbar` (`[apps/host/src/components/ChatToolbar.tsx:16]()`), which exposes session titles, model selection via `ChatModelPicker` [`[apps/host/src/components/ChatToolbar.tsx:40]()`], a live subagent counter [`[apps/host/src/components/ChatToolbar.tsx:32-35]()`], and access to session options [`[apps/host/src/components/ChatToolbar.tsx:43-46]()`].

- **Subagent Popover**: Displays running vs completed subagents using `SubagentRow` components [`[apps/host/src/components/ChatToolbar.tsx:42]()`], reacting to live state changes (`working`, `completed`, `failed`) [`[apps/host/src/styles/annotation-fixes.css:109-115]()`].
- **Response Settings Drawer**: Accessible via the chat options menu, loading `SamplingDrawer` (`[apps/host/src/components/ChatToolbar.tsx:45]()`) to override parameters like temperature and top-p on a per-session basis.

Sources: `[apps/host/src/components/ChatToolbar.tsx:1-48]`, `[apps/host/src/styles/annotation-fixes.css:100-115]()`

---

## 3. Approval Dock and Safety Gates

Interactive permission prompts are coordinated through `ApprovalDock` and `ApprovalCard` (`[apps/host/src/screens/Chat.tsx:34]()`). When agents attempt restricted operations (file writes outside the workspace, terminal execution, or network requests), the approval dock intercedes, presenting a granular scope selector (`SCOPE`) to allow or deny the transaction before execution resumes.

Sources: `[apps/host/src/screens/Chat.tsx:34]()`

---

## 4. Tasks Surface and TaskBoard

The tasks surface (`TasksScreen` in `[apps/host/src/screens/Tasks.tsx:15]()`) supports two interchangeable presentation views managed via query parameters (`#/tasks?view=board`): the **Schedule view** and the **TaskBoard view** [`[apps/host/src/screens/Tasks.tsx:71-73]()`].

- **Polling and Synchronization**: Polls `/api/tasks` every 3,000 milliseconds and listens to window-level custom events (`strata:tasks`) to keep task states synchronized with background execution [`[apps/host/src/screens/Tasks.tsx:29-44]()`].
- **Execution Controls**: Supports pausing, resuming, deleting, editing, and immediate forced execution (`/api/tasks/{id}/run`) or termination (`/api/tasks/{id}/stop`) [`[apps/host/src/screens/Tasks.tsx:76-82]()`].

### Natural Language to Code Entity Space: Task Management & Background Polling

```mermaid
graph TD
    UserUI["Task Schedule / Board UI"] -->|HTTP GET/PATCH| APIEndpoint["/api/tasks"]
    APIEndpoint -->|JSON Task List| TasksScreen["Tasks.tsx (TasksScreen)"]
    TasksScreen -->|setInterval & strata:tasks| SyncLoop["Background Polling Loop"]
    SyncLoop -->|State Refresh| TaskBoard["TaskBoard.tsx (TaskBoard)"]
```
Sources: `[apps/host/src/screens/Tasks.tsx:15-96]`, `[apps/host/tests/ui-r3.test.mjs:1-83]()`

---

## 5. Deliverables, Artifact Panel, and Cards

Generated assets, source files, and code changes are structured as `Deliverable` and `ActivityGroup` records (`[apps/host/src/lib/deliverables.ts:11-19]()`).

- **ArtifactPanel** (`[apps/host/src/components/ArtifactPanel.tsx:14]()`): A side-by-side preview container supporting Markdown, code snippets, CSV tables, PDFs, and images. It handles asynchronous content fetching with an `AbortController` [`[apps/host/src/components/ArtifactPanel.tsx:40-63]()`] and features exit transition animations governed by the motion system [`[apps/host/tests/chat-details.test.mjs:56-61]()`].
- **FilesSummary** (`[apps/host/src/components/Deliverables.tsx:63]()`): Used when tool runs produce massive file counts (exceeding `COMPACT_FILES_FROM`), aggregating deliveries into folder chips and collapsible summary lists rather than rendering individual cards for hundreds of files.

Sources: `[apps/host/src/components/ArtifactPanel.tsx:1-171]`, `[apps/host/src/lib/deliverables.ts:1-103]`, `[apps/host/src/components/Deliverables.tsx:1-156]()`

---

## 6. TimeSkip Panels and Branching

TimeSkip integration (`TimeSkipPanel`, `TimeSkipWorking` in `[apps/host/src/screens/Chat.tsx:5-7]`) allows users to inspect historical checkpoints, branch conversations from past turns (`branchFrom`), or fast-forward execution states [`[apps/host/src/screens/Chat.tsx:45]()`].

Sources: `[apps/host/src/screens/Chat.tsx:5-7, 45]()`

---

## 7. Styling Systems: `liquid.css` and `board.css`

The visual presentation relies on two primary stylesheet overlays:
- **`liquid.css`** (`[apps/host/src/styles/liquid.css:1-163]()`): Establishes the "liquid glass" design language. It defines ambient warm/cool gradients (`--st-ambient-warm`, `--st-ambient-cool`) [`[apps/host/src/styles/liquid.css:41-49]()`], frosted sidebar navigation panes (`.nav`) with backdrop filtering [`[apps/host/src/styles/liquid.css:82-87]()`], and subtle hover/active interaction washes.
- **`board.css`**: Defines layout geometry, column wrapping, and card drop targets for the `TaskBoard` component.

Sources: `[apps/host/src/styles/liquid.css:1-163]`, `[apps/host/src/styles/board.css:1-1]`

---

## 8. Regression and Test Suites (`ui-r3`)

The `ui-r3` test suite (`[apps/host/tests/ui-r3.test.mjs:1-83]()`) validates core host GUI requirements and component invariants:
1. **Model Page Layout**: Confirms deprecated paragraphs (such as explicit DFlash2 text or picture-reader notes) are absent while maintaining drafting dropdowns [`[apps/host/tests/ui-r3.test.mjs:16-21]()`].
2. **Context Defaults**: Verifies that conversation context defaults to 128K (`DEFAULT_CONTEXT = 131072`) with hardware-tightness warning checks rather than silent refusals [`[apps/host/tests/ui-r3.test.mjs:40-69]()`].
3. **Subagent Empty States**: Asserts correct rendering when zero subagents are recorded [`[apps/host/tests/ui-r3.test.mjs:79-83]()`].

Sources: `[apps/host/tests/ui-r3.test.mjs:1-83]`, `[apps/host/tests/chat-render-memo.test.mjs:1-33]()`

---

# Page: Monitoring, Telemetry and Storage

# Monitoring, Telemetry and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/folder-dialog.mjs](apps/host/server/folder-dialog.mjs)
- [apps/host/server/monitor.mjs](apps/host/server/monitor.mjs)
- [apps/host/server/temperature-telemetry.mjs](apps/host/server/temperature-telemetry.mjs)
- [apps/host/src/components/PcComputer.tsx](apps/host/src/components/PcComputer.tsx)
- [apps/host/src/components/PcFitCard.tsx](apps/host/src/components/PcFitCard.tsx)
- [apps/host/tests/deepseek-card.test.mjs](apps/host/tests/deepseek-card.test.mjs)
- [apps/host/tests/folder-dialog.test.mjs](apps/host/tests/folder-dialog.test.mjs)
- [apps/host/tests/native-two-models.test.mjs](apps/host/tests/native-two-models.test.mjs)
- [apps/host/tests/pc-card.test.mjs](apps/host/tests/pc-card.test.mjs)
- [apps/host/tests/plain-errors.test.mjs](apps/host/tests/plain-errors.test.mjs)
- [apps/host/tests/qa1-downloads.test.mjs](apps/host/tests/qa1-downloads.test.mjs)
- [apps/host/tests/sensor-pace.test.mjs](apps/host/tests/sensor-pace.test.mjs)
- [apps/host/tests/ui4-fixes.test.mjs](apps/host/tests/ui4-fixes.test.mjs)
- [apps/host/tests/ui5-live.test.mjs](apps/host/tests/ui5-live.test.mjs)

</details>



## Purpose and Scope
This page details the implementation of monitoring, telemetry, persistence, native folder dialogs, and networking within the Strata host server (`apps/host/server/`) and desktop web user interface (`apps/host/src/`). It covers host hardware detection, real-time metrics collection via device probes, sensor pacing, temperature sampling, Windows performance and drive-temperature polling, persistent JSON state management (`store.mjs`), robust model folder layout logic, native cross-platform folder dialogs (`folder-dialog.mjs`), and the isolated key-protected local network sharing service.

---

## 1. Host Monitor Dashboard and Device Probes
The host monitor dashboard provides real-time visibility into system load, hardware resource utilization, GPU memory distribution, and inference throughput [apps/host/src/screens/Monitor.tsx:60-71](). 

The frontend `MonitorScreen` component polls the host API endpoint `/api/monitor` on a dynamic interval (every 3 seconds when the document visibility state is active, slowing down or pausing otherwise) [apps/host/src/screens/Monitor.tsx:60-71](). Hardware device inventories and live metrics are normalized via utility libraries such as `gpuMetric`, `gpuCapacity`, and `gpuReported` to handle unified vs. dedicated memory allocation correctly without double-counting [apps/host/src/lib/monitor-hardware.ts:5-44]().

```mermaid
graph TD
    subgraph "Frontend UI Layer"
        MS["MonitorScreen apps/host/src/screens/Monitor.tsx"]
        GM["gpuMetric apps/host/src/lib/monitor-hardware.ts"]
    end

    subgraph "Host Server Layer"
        HM["detect apps/host/server/hardware.mjs"]
        DP["detectGpus apps/host/server/device-probes.mjs"]
        ST["createSystemSampler apps/host/server/system-telemetry.mjs"]
    end

    MS -->|"GET /api/monitor"| HM
    HM --> DP
    HM --> ST
    MS --> GM
```
*Sources: `apps/host/src/screens/Monitor.tsx:60-71` [apps/host/src/screens/Monitor.tsx:60-71](), `apps/host/src/lib/monitor-hardware.ts:5-44` [apps/host/src/lib/monitor-hardware.ts:5-44](), `apps/host/server/hardware.mjs:42-95` [apps/host/server/hardware.mjs:42-95]()*.

Hardware detection is handled by `detect()` in `apps/host/server/hardware.mjs`, which probes system memory, CPU topology, and GPU adapters across macOS, Linux, and Windows platforms [apps/host/server/hardware.mjs:42-95](). To prevent blocking synchronous execution paths, cached hardware profiles are maintained alongside fallback logic for restricted sandbox environments [apps/host/server/hardware.mjs:24-34]().

---

## 2. System Telemetry, Sensor Pacing and Windows Polling
Host counters are gathered continuously through platform-specific samplers implemented in `apps/host/server/system-telemetry.mjs`, `apps/host/server/sensor-pace.mjs`, and `apps/host/server/temperature-telemetry.mjs`.

### Sensor Pacing and Activity Profiles
To minimize idle resource overhead, `sensorPace` determines sampling intervals based on whether a model is running or the Monitor screen is actively viewed (`ACTIVE_MS` vs `IDLE_MS`) [apps/host/tests/sensor-pace.test.mjs:7-22](). When the Monitor is out of sight and no engine is active, polling drops to low-frequency background rates (`IDLE_MS`), while opening the Monitor triggers immediate high-frequency sampling (`WATCH_MS`) [apps/host/server/monitor.mjs:66-70]().

### System & Thermal Samplers
The `createSystemSampler` function computes CPU utilization per core/socket, memory pressure (`ramUsedGb`, `ramTotalGb`), and cumulative disk read/write throughput (`diskReadGbs`, `diskWriteMbs`) [apps/host/server/system-telemetry.mjs:87-104](). Temperature telemetry is handled by `readTemperatures()` in `apps/host/server/temperature-telemetry.mjs`, which queries Linux `hwmon` sysfs paths (`coretemp`, `k10temp`, `nvme`) or spawns an unprivileged background PowerShell loop on Windows (`createWindowsSsdReader`) to fetch physical drive temperatures via `IOCTL_STORAGE_QUERY_PROPERTY` or `Get-StorageReliabilityCounter` [apps/host/server/temperature-telemetry.mjs:12-108]().

```mermaid
graph TD
    subgraph "Code Entity Space: Telemetry & Polling"
        MON["monitor.mjs tick()"]
        PAC["sensorPace() apps/host/server/sensor-pace.mjs"]
        SYS["createSystemSampler() apps/host/server/system-telemetry.mjs"]
        GPU["readGpuTelemetry() apps/host/server/device-probes.mjs"]
        TMP["readTemperatures() apps/host/server/temperature-telemetry.mjs"]
        WIN["createWindowsSsdReader() apps/host/server/windows-poll.mjs"]
    end

    MON --> PAC
    PAC -->|"Active / Idle"| SYS
    PAC -->|"Transfer flag"| GPU
    MON --> TMP
    TMP -->|"Windows Win32 IOCTL"| WIN
```
*Sources: `apps/host/server/monitor.mjs:125-139` [apps/host/server/monitor.mjs:125-139](), `apps/host/server/sensor-pace.mjs` [apps/host/server/sensor-pace.mjs:1-16](), `apps/host/server/temperature-telemetry.mjs:12-124` [apps/host/server/temperature-telemetry.mjs:12-124]()*.

---

## 3. Host State Persistence and Native Folder Dialogs
Persistent configuration and application state for the host server are managed via `apps/host/server/store.mjs`. The module resolves a writable data directory (`STRATA_HOME` defaulting to `~/.strata`) and maintains a single `state.json` file containing setup progress, installed model variant registries, serving configuration, and advanced user parameters [apps/host/server/store.mjs:14-48]().

### Native Folder Dialogs
The host exposes robust native folder selection through `apps/host/server/folder-dialog.mjs`. Depending on the host platform, `chooseFolder()` invokes:
- **macOS**: `osascript` with `choose folder with prompt` [apps/host/server/folder-dialog.mjs:13-13]()
- **Windows**: An encoded PowerShell command (`windowsFolderArgs`) launching a topmost STA `FolderBrowserDialog` with fallback routines for missing root folders or restricted profiles [apps/host/server/folder-dialog.mjs:15-41]()
- **Linux**: Desktop file dialog utilities (`zenity`, `kdialog`, or portal gdbus) [apps/host/server/folder-dialog.mjs:105-105]()

```mermaid
graph TD
    subgraph "Natural Language to Code Entity Space"
        REQ["Choose Folder Action\n chooseFolder()"]
        MAC["macOS osascript\n chooseFolder Mac Script"]
        WIN["Windows PowerShell STA\n windowsFolderArgs()"]
        LIN["Linux zenity / kdialog\n chooseLinuxFolder()"]
        RES["Cleaned Chosen Path\n cleanChosenPath()"]
    end

    REQ -->|"platform === 'darwin'"| MAC
    REQ -->|"platform === 'win32'"| WIN
    REQ -->|"platform === 'linux'"| LIN
    MAC --> RES
    WIN --> RES
    LIN --> RES
```
*Sources: `apps/host/server/folder-dialog.mjs:1-106` [apps/host/server/folder-dialog.mjs:1-106]()*.

---

## 4. Serving Metrics, Local Sharing and Ports
The host application exposes inference serving capabilities and metrics via Express/HTTP gateways, alongside an isolated secondary listener dedicated to network sharing (`apps/host/server/local-share.mjs`).

The `createLocalShare` function spins up a dedicated lightweight HTTP server on a configurable port (defaulting to `8792`) that proxies inference requests (`/v1/models`, `/v1/chat/completions`, `/v1/messages`) independently from the main host control plane UI [apps/host/server/local-share.mjs:8-35](). When API key protection is enabled (`hasKey()`), CORS headers (`access-control-allow-origin`, methods, and custom headers) are injected to support browser-based SDK integrations securely [apps/host/server/local-share.mjs:23-30]().

*Sources: `apps/host/server/local-share.mjs:8-45` [apps/host/server/local-share.mjs:8-45](), `apps/host/src/screens/Serving.tsx:13-83` [apps/host/src/screens/Serving.tsx:13-83]()*.

---

# Page: Desktop Shell, Packaging and Updates

# Desktop Shell, Packaging and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src-tauri/Cargo.lock](apps/desktop/src-tauri/Cargo.lock)
- [apps/desktop/src-tauri/Cargo.toml](apps/desktop/src-tauri/Cargo.toml)
- [apps/host/package-lock.json](apps/host/package-lock.json)
- [apps/host/package.json](apps/host/package.json)
- [apps/host/scripts/make-engine-locales.py](apps/host/scripts/make-engine-locales.py)
- [apps/host/scripts/make-update-locales.py](apps/host/scripts/make-update-locales.py)
- [apps/host/server/engine-library.mjs](apps/host/server/engine-library.mjs)
- [apps/host/server/supervisor.mjs](apps/host/server/supervisor.mjs)
- [apps/host/server/updates.mjs](apps/host/server/updates.mjs)
- [apps/host/src/components/EngineUpdateDialog.tsx](apps/host/src/components/EngineUpdateDialog.tsx)
- [apps/host/src/components/EngineWarning.tsx](apps/host/src/components/EngineWarning.tsx)
- [apps/host/src/components/NativeOperations.tsx](apps/host/src/components/NativeOperations.tsx)
- [apps/host/src/components/SettingsEngine.tsx](apps/host/src/components/SettingsEngine.tsx)
- [apps/host/src/components/SettingsUpdates.tsx](apps/host/src/components/SettingsUpdates.tsx)
- [apps/host/src/locales/upd-de.json](apps/host/src/locales/upd-de.json)
- [apps/host/src/locales/upd-en.json](apps/host/src/locales/upd-en.json)
- [apps/host/src/main.tsx](apps/host/src/main.tsx)
- [apps/host/src/styles/onboarding.css](apps/host/src/styles/onboarding.css)
- [apps/host/tests/engine-tab.test.mjs](apps/host/tests/engine-tab.test.mjs)
- [apps/host/tests/qa1-storage.test.mjs](apps/host/tests/qa1-storage.test.mjs)
- [strata_cli/__init__.py](strata_cli/__init__.py)

</details>



## Purpose and Scope
This page details the implementation of the Tauri-based desktop shell (`apps/desktop`), the build-time staging mechanisms (`apps/desktop/scripts/stage-control.py`, `apps/desktop/scripts/make-tester-readme.sh`), bundled engine management (`apps/host/server/bundled-engine.mjs`), engine library controls (`apps/host/server/engine-library.mjs`), and host-side UI update components (`apps/host/src/components/SettingsUpdates.tsx`, `apps/host/src/components/EngineUpdateDialog.tsx`). It defines how the desktop application encapsulates a Python control plane runtime, coordinates hardware-specific native engines, manages offline updates, and packages artifacts across Windows, macOS, and Linux targets.

Sources: `apps/desktop/src-tauri/tauri.conf.json:1-76]`, `apps/desktop/scripts/stage-control.py:1-46]`, `apps/host/server/bundled-engine.mjs:1-25]`, `apps/host/server/engine-library.mjs:1-42]`, `apps/host/src/components/SettingsUpdates.tsx:1-89]`, `apps/host/src/components/EngineUpdateDialog.tsx:1-40]()`

---

## Tauri Desktop Shell and Rust Supervision
The desktop application is structured as a Tauri v2 container (`apps/desktop/src-tauri/tauri.conf.json`) wrapping a Node.js host server and a bundled Python runtime. The Rust backend coordinates process execution via Tauri plugins, managing the lifecycle of the host server (`supervisor.rs`) and application updates (`updater.rs`).

```mermaid
graph TD
    DesktopLauncher["Desktop Launcher"] -->|"Invocations"| MainRust["MainRust[main.rs]"]
    MainRust -->|"Spawns and monitors"| Supervisor["Supervisor[supervisor.rs]"]
    Supervisor -->|"Manages"| NodeHostServer["NodeHostServer[apps/host/server]"]
    NodeHostServer -->|"JSON-RPC / HTTP"| PythonControl["PythonControl[control-runtime.mjs]"]
    MainRust -->|"Checks signatures"| AppUpdater["AppUpdater[updater.rs]"]
```
*Figure 1: Tauri Shell Initialization and Process Supervision Architecture.*

Sources: `apps/desktop/src-tauri/tauri.conf.json:1-76]`, `apps/desktop/src-tauri/src/supervisor.rs:1-30]()`

---

## Control Staging and Bundle Resources
The application bundle includes a pinned CPython environment, pre-downloaded locked wheels, and control plane scripts inside `src-tauri/resources/control`. The build script `apps/desktop/scripts/stage-control.py` constructs this resource tree from the terminal package specification.

To prevent filesystem bloat from duplicated interpreter binaries across platform targets, `stage-control.py` implements a duplication reduction pass (`dedupe_python`) that replaces auxiliary interpreter names (`python`, `python3`) with POSIX shell launchers pointing to the primary version-specific binary (`python3.12`).

```python
#!/bin/sh
# Strata: this name only starts the real interpreter beside it
case "$0" in */*) dir=${0%%/*} ;; *) dir=. ;; esac
here=$(cd "$dir" && pwd)
exec "$here/%s" "$@"
```
*(Reference: `apps/desktop/scripts/stage-control.py:92-97`)*

```mermaid
graph TD
    PackageTerminal["PackageTerminal[package_terminal.py]"] -->|"Builds archive"| ArchiveBuilder["ArchiveBuilder[build_archive]"]
    ArchiveBuilder -->|"Extracts to scratch"| Extractor["Extractor[extract]"]
    Extractor -->|"Adds installer assets"| InstallerStager["InstallerStager[add_installer]"]
    InstallerStager -->|"Deduplicates binaries"| PythonDeduplicator["PythonDeduplicator[dedupe_python]"]
    PythonDeduplicator -->|"Writes bundle record"| BundleManifest["BundleManifest[BUNDLE.json]"]
```
*Figure 2: Staging Pipeline for the Embedded Control Plane.*

Sources: `apps/desktop/scripts/stage-control.py:46-143]()`

---

## Bundled Engine Management and Hardware Matching
The Tauri installer ships with a prebuilt engine package located at `<install>/engine-bundle/<package folder>`. When the desktop app starts, `apps/host/server/bundled-engine.mjs` verifies whether the local system has a compatible engine package installed in `<components>/engine/`.

If no engine exists or the installed version is older, the bundled package is validated against its `engine-component.json` manifest via SHA-256 integrity checks and atomically copied into place. Engine library utilities (`apps/host/server/engine-library.mjs`) expose APIs (`listEngines`, `changeEngine`) to switch or remove installed engine variants via underlying control CLI commands (`strata components engines | use | remove`).

Sources: `apps/host/server/bundled-engine.mjs:20-126]`, `apps/host/server/engine-library.mjs:1-42]`, `apps/host/tests/bundled-engine.test.mjs:1-48]()`

---

## Host-Side Update Flows, UI, and Dialogs
The application delegates release checks and component installation tasks to Python control via JSON-RPC, exposing status indicators through `apps/host/server/updates.mjs`. 

Frontend update logic is managed in `apps/host/src/components/SettingsUpdates.tsx`, which triggers asynchronous version fetches (`fetchUpdateCheck`) and invokes native operations (`nativeAction`). When updating an engine with an active model instance, `apps/host/src/components/EngineUpdateDialog.tsx` coordinates a graceful interruption workflow: warning the user, stopping loaded model instances, performing the component upgrade, and offering to restart the model instances under identical configuration parameters.

```mermaid
graph TD
    SettingsUpdates["SettingsUpdates[SettingsUpdates.tsx]"] -->|"Requests update check"| FetchUpdateCheck["FetchUpdateCheck[fetchUpdateCheck]"]
    SettingsUpdates -->|"Invokes operation"| NativeAction["NativeAction[nativeAction]"]
    NativeAction -->|"Triggers engine update"| EngineUpdateDialog["EngineUpdateDialog[EngineUpdateDialog.tsx]"]
    EngineUpdateDialog -->|"Stops models and updates"| ControlPlane["ControlPlane[updateCheck]"]
```
*Figure 3: Host-Side Update Flow and Dialog Coordination.*

Sources: `apps/host/src/components/SettingsUpdates.tsx:1-89]`, `apps/host/src/components/EngineUpdateDialog.tsx:1-40]`, `apps/host/server/updates.mjs:47-94]()`

---

## Packaging, Signing, and Tester Verifications
Distribution bundles are built using Tauri target configurations (`tauri.conf.json`) supporting NSIS installer creation (`nsis`), DMG generation for macOS (`make-dmg.sh`), code signing (`sign-and-notarize.sh`), and AppImage bundles for Linux.

To guarantee that QA release documentation never contains stale cryptographic checksums or incorrect file sizing metrics, the build pipeline enforces automated template rendering via `apps/desktop/scripts/make-tester-readme.sh`. This script parses template files, substitutes placeholders with real values computed from generated binaries, and validates verification hashes before publishing.

| Placeholder Pattern | Resolution Source | Target Output |
| :--- | :--- | :--- |
| `@APP_VERSION@` | `apps/desktop/src-tauri/Cargo.toml` | Semantic version string |
| `@APPIMAGE@` | Build target parameter | AppImage file name |
| `@SHA256:<name>@` | Filesystem calculation via `sha256sum` | 64-character hex digest |
| `@SIZE_GB:<name>@` | File byte length converted with 1 decimal | Storage size footprint |

Sources: `apps/desktop/src-tauri/tauri.conf.json:16-64]`, `apps/desktop/scripts/make-tester-readme.sh:1-56]()`

---

# Page: Terminal CLI and Control Plane

# Terminal CLI and Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strata_cli/cli.py](strata_cli/cli.py)
- [strata_cli/launch/access.py](strata_cli/launch/access.py)
- [strata_cli/launch/app.py](strata_cli/launch/app.py)
- [strata_cli/launch/cmd.py](strata_cli/launch/cmd.py)
- [strata_cli/launch/params.py](strata_cli/launch/params.py)
- [strata_control/doctor.py](strata_control/doctor.py)
- [strata_control/dsv41_flags.py](strata_control/dsv41_flags.py)
- [strata_control/dsv41_parallel.py](strata_control/dsv41_parallel.py)
- [strata_control/gpu_fit.py](strata_control/gpu_fit.py)
- [strata_control/gpu_roles.py](strata_control/gpu_roles.py)
- [strata_control/tuning.py](strata_control/tuning.py)
- [tests/terminal/test_backend_choice.py](tests/terminal/test_backend_choice.py)
- [tests/terminal/test_issues_022.py](tests/terminal/test_issues_022.py)
- [tests/terminal/test_launch_dsv41_parallel.py](tests/terminal/test_launch_dsv41_parallel.py)
- [tests/terminal/test_packaged_setup_028.py](tests/terminal/test_packaged_setup_028.py)
- [tests/terminal/test_strix_q4_note.py](tests/terminal/test_strix_q4_note.py)

</details>



The terminal interface and control plane comprise two primary packages: `strata_cli/`, which implements the `strata` command-line interface [strata_cli/cli.py:40-111](), interactive Textual TUI workflows [strata_cli/launch/app.py:1-35](), and real-time monitoring views; and `strata_control/`, which provides underlying execution management, hardware discovery, drafting capability detection, auto-tuning routines, and update verification. Together, they bridge user intent from command-line flags or guided screens into background service orchestration, process supervision, and safe model execution.

For detailed breakdowns of specific subsystems, refer to the child pages:
- [strata launch: Runner, TUI and Presets](#3.1)
- [Runtime, Discovery and Monitoring Commands](#3.2)
- [Auto-Tuning and Calibration](#3.3)
- [Updates, Feeds and Release Packaging](#3.4)
- [Drafting Selection and Fetch](#3.5)

---

## Launch Pipeline, Interactive TUI, and Configuration State

The `strata launch` command orchestrates model deployment through a six-stage execution pipeline managed by `Runner` (`strata_cli/launch/runner.py`), handling engine acquisition, model path resolution, run-configuration generation, auto-tuning application, background process startup, and client access exposure [strata_cli/launch/runner.py:1-12]. When executed without arguments, it instantiates a Textual-based asynchronous TUI application (`strata_cli/launch/app.py`) that steps users through model variants, memory constraints, context sizes, and access policies.

The catalog subsystem (`strata_cli/launch/catalog.py`) evaluates local hardware capabilities against model profiles to output fit verdicts (`fits`, `spills`, or `tight`), while the settings framework (`strata_cli/launch/settings.py`) validates user choices and persists them into shared preset stores (`strata_cli/launch/store.py`).

Diagram: Launch Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive Guided Setup"] --> B["Select Quant Tier & Context"]
        B --> C["Fit Verdict Evaluation"]
        C --> D["Start Background Server"]
    end

    subgraph "Code Entity Space"
        E["strata_cli/launch/app.py:App"] --> F["strata_cli/launch/screens.py:Base"]
        F --> G["strata_cli/launch/catalog.py:Catalog"]
        G --> H["strata_cli/launch/runner.py:Runner"]
        H --> I["strata_control/runtime.py"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `strata_cli/launch/runner.py:1-12`, `strata_cli/launch/app.py:1-30`, `strata_cli/launch/screens.py:1-35`

For details, see [strata launch: Runner, TUI and Presets](#3.1).

---

## Runtime Management, Hardware Discovery, and Monitoring

The control plane backend handles the runtime lifecycle through `strata_control/runtime.py` and `strata_control/procs.py`, managing background serving instances, loopback validation checks, and secure process termination. Discovery utilities (`strata_control/discovery.py`) inspect the host environment for installed models, sidecar binaries, and tokenizers, while `strata_control/doctor.py` and `strata_control/gguf_preflight.py` perform deep validation of run configurations and component inventories [strata_control/doctor.py:1-40].

Complementing the background runtime, `strata_cli/monitor_commands.py` and associated render widgets provide real-time telemetry dashboards within the terminal, tracking GPU memory pressure, decoding token speeds, queue depths, and slot allocation.

Diagram: Runtime and Monitoring Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Check System Health"] --> B["Inspect Installed Engine Components"]
        B --> C["Monitor Live Token Speed & VRAM"]
    end

    subgraph "Code Entity Space"
        D["strata_control/doctor.py:inspect"] --> E["strata_control/components.py"]
        E --> F["strata_control/runtime.py"]
        F --> G["strata_cli/monitor_commands.py"]
        G --> H["strata_cli/launch/widgets.py"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
Sources: `strata_control/doctor.py:1-40`, `strata_control/runtime.py:1-50`, `strata_cli/cli.py:105-115`

For details, see [Runtime, Discovery and Monitoring Commands](#3.2).

---

## Auto-Tuning and Calibration

To maximize inference throughput across heterogeneous GPU, CPU, and unified memory configurations, `strata_control/` includes automated calibration modules. Driven by scripts such as `tools/calibrate.py`, the engine evaluates batch sizes, memory thresholds, and layer splitting parameters through empirical benchmarks.

The tuning framework coordinates through components like `strata_control/autotune.py`, `tune_session.py`, and `tune_knobs.py`, generating optimized run configurations and applying preset performance switches (such as speed presets for DeepSeek models) without manual user intervention.

Sources: `strata_control/gpu_fit.py:1-40`, `strata_control/doctor.py:1-20`

For details, see [Auto-Tuning and Calibration](#3.3).

---

## Updates, Feeds, and Release Packaging

Distribution and maintenance of the Strata command-line tools and engine binaries are governed by `strata_control/updater.py`, `feed.py`, and `engine_component.py`, working alongside the CLI entrypoint `strata_cli/update_cmd.py`. These modules parse cryptographically signed remote release feeds, manage local component caches, and execute safe rolling upgrades.

Packaging scripts located in `packaging/` (including `package_terminal`, `package_engine`, and installer scripts `install.sh`/`install.ps1`) construct verifiable artifact bundles, enforce file permission locks, and execute release matrix validation tests.

Sources: `strata_control/doctor.py:1-40`, `strata_cli/cli.py:100-110`

For details, see [Updates, Feeds and Release Packaging](#3.4).

---

## Drafting Selection and Fetch

The control plane maintains hardware capability detection and policy resolution for speculative decoding through `strata_control/drafting.py`. Serving as the single source of truth for drafter choice (`auto`, `dflash2`, `mtp`, or `off`), it inspects hardware accelerators across CUDA, HIP, Metal, and SYCL backends.

When required, `drafting_fetch` handles downloading, verification, and packing of auxiliary drafters, integrating with launch screens and model states, while maintaining synchronization with the host-side `drafting.ts` mirror.

Sources: `strata_control/doctor.py:45-55`, `strata_cli/launch/app.py:114-125`

For details, see [Drafting Selection and Fetch](#3.5).

---

# Page: strata launch: Runner, TUI and Presets

# strata launch: Runner, TUI and Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DEEPSEEK_MAC.md](docs/DEEPSEEK_MAC.md)
- [setup.py](setup.py)
- [strata_cli/launch/app.py](strata_cli/launch/app.py)
- [strata_cli/launch/catalog.py](strata_cli/launch/catalog.py)
- [strata_cli/launch/cmd.py](strata_cli/launch/cmd.py)
- [strata_control/dsv41_fit.py](strata_control/dsv41_fit.py)
- [strata_control/dsv41_flags.py](strata_control/dsv41_flags.py)
- [strata_control/dsv41_parallel.py](strata_control/dsv41_parallel.py)
- [strata_control/dsv41_sets.py](strata_control/dsv41_sets.py)
- [strata_control/gpu_fit.py](strata_control/gpu_fit.py)
- [strata_control/models.py](strata_control/models.py)
- [tests/terminal/launch_support.py](tests/terminal/launch_support.py)
- [tests/terminal/test_backend_choice.py](tests/terminal/test_backend_choice.py)
- [tests/terminal/test_bundle_imports.py](tests/terminal/test_bundle_imports.py)
- [tests/terminal/test_cloudflared_find.py](tests/terminal/test_cloudflared_find.py)
- [tests/terminal/test_dsv41_context.py](tests/terminal/test_dsv41_context.py)
- [tests/terminal/test_dsv41_engine.py](tests/terminal/test_dsv41_engine.py)
- [tests/terminal/test_dsv41_import_preview.py](tests/terminal/test_dsv41_import_preview.py)
- [tests/terminal/test_dsv41_mac_unsloth.py](tests/terminal/test_dsv41_mac_unsloth.py)
- [tests/terminal/test_dsv41_mac_vision.py](tests/terminal/test_dsv41_mac_vision.py)
- [tests/terminal/test_home_hermetic.py](tests/terminal/test_home_hermetic.py)
- [tests/terminal/test_launch.py](tests/terminal/test_launch.py)
- [tests/terminal/test_launch_dsv41.py](tests/terminal/test_launch_dsv41.py)
- [tests/terminal/test_launch_dsv41_parallel.py](tests/terminal/test_launch_dsv41_parallel.py)
- [tests/terminal/test_launch_tui.py](tests/terminal/test_launch_tui.py)
- [tests/terminal/test_strix_q4_note.py](tests/terminal/test_strix_q4_note.py)
- [tests/terminal/test_tui3.py](tests/terminal/test_tui3.py)
- [tools/strata_mcp.py](tools/strata_mcp.py)
- [tools/test_setup_dsv41.py](tools/test_setup_dsv41.py)
- [tools/test_strata_mcp.py](tools/test_strata_mcp.py)

</details>



This page documents the architecture and implementation of `strata launch`, covering the six-stage execution pipeline (`Runner`), the Textual-based interactive terminal user interface (TUI) and screens, the configuration settings system (`LaunchSettings`), the preset storage layer, model state assessment, and connection utilities for coding agents.

---

## 1. The Six-Stage Runner Pipeline

The core execution orchestrator for starting Strata is the `Runner` class located in `strata_cli/launch/runner.py`. Rather than performing actions inline, `Runner` executes a deterministic six-stage pipeline: **engine**, **model**, **config**, **tune**, **start**, and **access`. 

Every step communicates progress and errors through a single unified callback function (`emit`), ensuring that the Textual TUI progress screen, standard terminal output (`--no-tui`), and automated test harnesses process identical event structures (`Event`).

### Pipeline Stages and Execution Flow

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 --> sub1

    sub1 --> A["Engine Stage<br>strata_cli/launch/runner.py:Runner.run"]
    A --> B["Model Stage<br>strata_cli/launch/modelstate.py:assess"]
    B --> C["Config Stage<br>strata_cli/launch/runner.py:derive_config"]
    C --> D["Tune Stage<br>strata_control/tuning.py"]
    D --> E["Start Stage<br>strata_control/runtime.py:start"]
    E --> F["Access Stage<br>strata_cli/launch/access.py"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Runner Pipeline mapping conceptual launch stages to code entities.*

1. **Engine**: Resolves and verifies the execution engine package via the signed feed (`strata update`), ensuring compatible features (e.g., checking `GYRO_METAL_ENGINE` versions) [strata_cli/launch/runner.py:1-135]().
2. **Model**: Assesses whether model weights are installed or require downloading via `modelstate.assess()`, handling user prompts or automatic fetching [strata_cli/launch/runner.py:1-135]().
3. **Config**: Derives private run configurations by combining base installed templates with command-line or TUI overrides [strata_cli/launch/runner.py:1-135]().
4. **Tune**: Invokes calibration routines (`strata tune auto`), storing results in the shared preset store [strata_cli/launch/runner.py:1-135]().
5. **Start**: Delegates to `strata runtime start` to spawn the background service ensuring persistence after terminal closure [strata_cli/launch/runner.py:1-135]().
6. **Access**: Configures network boundaries (`local`, `lan`, `cloudflare`, `tailscale`) and validates API key requirements [strata_cli/launch/settings.py:1-122]().

Errors encountered during pipeline execution are encapsulated in `LaunchError`, which distinguishes between failure descriptions and actionable remediation advice (`next`) [strata_cli/launch/runner.py:1-135]().

Sources: [strata_cli/launch/runner.py:1-135](), [strata_cli/launch/settings.py:1-122]()

---

## 2. TUI Application and Screens (Textual)

The interactive user interface for `strata launch` is implemented as a Textual application (`LaunchApp`) housed in `strata_cli/launch/app.py` and `screens.py`. It presents a guided, multi-screen wizard where each screen captures a single configuration decision.

### TUI Architecture and Screen Routing

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 --> sub1

    sub1 --> LA["LaunchApp<br>strata_cli/launch/app.py"]
    LA --> SSTART["StartScreen<br>strata_cli/launch/screens.py"]
    LA --> FLOW["flow_for()<br>strata_cli/launch/screens.py"]
    FLOW --> MS["ModelScreen<br>strata_cli/launch/screens.py"]
    FLOW --> CS["ContextScreen<br>strata_cli/launch/screens.py"]
    FLOW --> PS["ParallelScreen<br>strata_cli/launch/screens.py"]
    FLOW --> TS["TuningScreen<br>strata_cli/launch/screens.py"]
    FLOW --> AS["AccessScreen<br>strata_cli/launch/screens.py"]
    LA --> RUNS["RunScreen / Monitor<br>strata_cli/launch/screens.py"]

    style LA fill:none,stroke:#333,stroke-width:2px
    style SSTART fill:none,stroke:#333,stroke-width:2px
    style FLOW fill:none,stroke:#333,stroke-width:2px
    style MS fill:none,stroke:#333,stroke-width:2px
    style CS fill:none,stroke:#333,stroke-width:2px
    style PS fill:none,stroke:#333,stroke-width:2px
    style TS fill:none,stroke:#333,stroke-width:2px
    style AS fill:none,stroke:#333,stroke-width:2px
    style RUNS fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Textual application layout and screen navigation classes.*

The navigation flow is dynamically generated by `flow_for(ctx)` [strata_cli/launch/app.py:1-55](), which inspects hardware capabilities (e.g., omitting the multi-card `CardsScreen` if fewer than two GPUs are usable) and model architecture constraints [strata_cli/launch/screens.py:37-62]().

### Catalog and Fit Verdicts

The catalog subsystem (`Catalog` in `strata_cli/launch/catalog.py`) parses setup tables to evaluate whether a specific model variant fits the host hardware [tests/terminal/test_launch.py:102-118](). Fit verdicts include:
* `fits`: Hardware resources (VRAM + RAM) fully accommodate model weights, context caches, and execution buffers [strata_cli/launch/catalog.py:61-87]().
* `spills`: Exceeds optimal VRAM limits, necessitating SSD memory offloading or CPU expert fallback [tests/terminal/test_setup_dsv41.py:117-127]().
* `no_card`: Indicates headless or unsupported GPU environments, relying purely on CPU execution tiers [tests/terminal/test_setup_dsv41.py:132-136]().

Sources: [strata_cli/launch/app.py:1-55](), [strata_cli/launch/screens.py:37-62](), [strata_cli/launch/catalog.py:61-87](), [tests/terminal/test_launch.py:102-118](), [tests/terminal/test_setup_dsv41.py:117-136]()

---

## 3. Settings, Parameters, and Preset Store

To ensure absolute parity between command-line flags and interactive TUI selections, all launch configurations are modeled as a unified plain-data structure (`LaunchSettings`) defined in `strata_cli/launch/settings.py`.

### `LaunchSettings` Data Structure

`LaunchSettings` is a dataclass containing explicit fields for every runtime option. `None` values instruct the runner to apply hardware-specific default recommendations [strata_cli/launch/settings.py:1-122]().

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str \| None` | `None` | Saved preset identifier |
| `family` | `str \| None` | `None` | Model family ID (`qwen`, `swift`, `coder`, `deepseek41`, etc.) |
| `model` | `str \| None` | `None` | Model quantization tier (`IQ3_XXS`, `Q2_0`, `UD-Q4_K_XL`, etc.) |
| `context` | `int \| None` | `None` | Context length in tokens (parsed via `parse_context`) |
| `kv` | `str \| None` | `None` | KV cache quantization format (`int8`, `q4_0`, `k8v4`, `fp16`) |
| `parallel` | `int \| None` | `None` | Concurrent request concurrency slots (1 to 8) |
| `tune` | `str` | `"skip"` | Calibration mode (`quick`, `thorough`, `skip`) |
| `access` | `str` | `"local"` | Network exposure (`local`, `lan`, `cloudflare`, `tailscale`) |
| `extra` | `dict[str, str]` | `{}` | Advanced CLI flags and `STRATA_*` environment overrides |

### Parsing and Validation Rules

* **Context Parsing**: `parse_context()` converts shorthand strings (`128k`, `64K`) or raw integers into absolute token counts, validating against minimum thresholds [strata_cli/launch/settings.py:1-122]().
* **Parallelism Fitting**: `fit_parallel()` automatically scales default concurrency levels based on detected VRAM availability [strata_cli/launch/settings.py:1-122]().
* **Preset Persistence**: Presets are serialized to JSON and stored within the shared profile directories managed by `strata_cli/launch/store.py`, allowing synchronization between the terminal CLI, the Python control plane, and the Desktop application.

Sources: [strata_cli/launch/settings.py:1-122](), [tests/terminal/test_launch.py:20-101]()

---

## 4. ModelState, Adoption, and Agent Connections

Before launching a model, Strata evaluates its local file presence and offers mechanisms to adopt existing artifacts or wire the runtime directly into coding assistants.

### ModelState Assessment

The `modelstate` module (`strata_cli/launch/modelstate.py`) inspects target directories to verify file integrity, check for missing auxiliary helper files, and calculate download size deltas [strata_cli/launch/app.py:109-131](). 

When users supply pre-existing model directories or single `.gguf` files via `--model-path`, `modelstate` inspects beside paths to register local discovery metadata without forcing redundant downloads [strata_cli/launch/app.py:109-131]().

### Agent Bridge and Connection Configurations

To integrate Strata with external coding agents (such as Claude Code, Cursor, VS Code, or OpenCode), the CLI provides connection helpers via `strata connect` [strata_cli/launch/cmd.py:1-31]() and automated Model Context Protocol (MCP) server integration (`tools/strata_mcp.py`) [tools/strata_mcp.py:1-21](). 

The MCP server runs as a zero-dependency JSON-RPC 2.0 service over standard input/output, translating assistant intents (`strata_install`, `strata_start`, `strata_status`, `strata_connect_info`) into validated engine operations while maintaining strict security boundaries [tools/strata_mcp.py:11-18]().

Sources: [strata_cli/launch/app.py:109-131](), [strata_cli/launch/cmd.py:1-31](), [tools/strata_mcp.py:1-21]()

---

# Page: Runtime, Discovery and Monitoring Commands

# Runtime, Discovery and Monitoring Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/tests/packaged-control.test.mjs](apps/host/tests/packaged-control.test.mjs)
- [serve/test_speed_average.py](serve/test_speed_average.py)
- [serve/web/app.js](serve/web/app.js)
- [serve/web/monitor.html](serve/web/monitor.html)
- [serve/web/monitor.js](serve/web/monitor.js)
- [strata_cli/cli.py](strata_cli/cli.py)
- [strata_cli/launch/access.py](strata_cli/launch/access.py)
- [strata_cli/launch/params.py](strata_cli/launch/params.py)
- [strata_cli/overview.py](strata_cli/overview.py)
- [strata_control/doctor.py](strata_control/doctor.py)
- [strata_control/gpu_roles.py](strata_control/gpu_roles.py)
- [strata_control/journal.py](strata_control/journal.py)
- [strata_control/management.py](strata_control/management.py)
- [strata_control/tuning.py](strata_control/tuning.py)
- [tests/terminal/test_issues_022.py](tests/terminal/test_issues_022.py)
- [tests/terminal/test_overview.py](tests/terminal/test_overview.py)
- [tests/terminal/test_packaged_setup_028.py](tests/terminal/test_packaged_setup_028.py)
- [tests/terminal/test_runtime.py](tests/terminal/test_runtime.py)

</details>



## Purpose and Scope
This page details the implementation of the Strata control plane and terminal monitoring commands, covering runtime management, process supervision, owner-private state enforcement, component health inspection, model config discovery, and CLI monitoring dashboard widgets. It documents how `strata_control` and `strata_cli` interact to maintain secure local execution, verify components pre-flight, and render live telemetry.

---

## 1. Runtime Supervisory Core and Process Lifecycle

The runtime supervisor (`strata_control/runtime.py`) manages the lifecycle of a saved Strata serving profile. It controls the `subprocess.Popen` handle for the background server, tracks operational status via secure state files, and coordinates graceful termination or forced cleanup [strata_control/runtime.py:1-172]().

### Platform-Specific Transport and Isolation
- **POSIX Systems:** Uses an owner-private `AF_UNIX` socket, `fcntl` file locks (`_lock_file`), and process-group signal routing (`SIGTERM`) [strata_control/runtime.py:37-72]().
- **Windows Systems:** Uses a loopback-only TCP listener authorized by a 256-bit control token (`owner_transport.py`), byte-range locks (`winproc.py`), a protected DACL on the state directory, and job objects to kill the entire server process tree on close [strata_control/runtime.py:8-13]().

### Key Functions and Data Flow
- `runtime_dir()`: Resolves, creates, and validates the owner-private runtime state directory (`STRATA_RUNTIME_DIR` or `paths.state_base() / "runtime"`), enforcing `0700` permissions or Windows equivalent access controls [strata_control/runtime.py:101-130]().
- `_read_state()` / `_write_state()`: Serializes active server PIDs, ports, and verification tokens into profile-named JSON state files under the runtime directory.
- `procs.py`: Wraps process control primitives, verifying process liveness via creation time checks on Windows to prevent PID reuse vulnerabilities [strata_control/procs.py:1-100]().

```mermaid
graph TD
    A["cli.py:main()"] --> B["strata_control.runtime.runtime_dir()"]
    B --> C["strata_control.private_files.private_mkdir()"]
    C --> D["strata_control.runtime._lock_file()"]
    D --> E["strata_control.procs.spawn()"]
    E --> F["subprocess.Popen"]
```
*Figure 1: Runtime Supervisory Launch Flow bridging command-line entry to process spawning.*

Sources: `strata_control/runtime.py:1-172](), [strata_control/procs.py:1-100](), [tests/terminal/test_runtime.py:1-90]()`

---

## 2. Security and Owner-Private State

Strata ensures that runtime state files, control tokens, and logs remain inaccessible to other user accounts on the host machine.

### Implementation Details
- **POSIX Enforcement:** State directories and lock files are explicitly initialized with `0700` and `0600` permissions via `os.chmod()` [strata_control/private_files.py:118-119]().
- **Windows ACL Enforcement:** Because NTFS lacks POSIX mode bits, `strata_control/private_files.py` uses `ctypes` bindings against `advapi32.dll` (`SetNamedSecurityInfoW`, `GetNamedSecurityInfoW`) to construct a protected, non-inherited DACL granting Full Control exclusively to the current user's SID (`current_user_sid()`) [strata_control/private_files.py:16-137]().
- **Offender Checks:** `unshared_offenders()` inspects security descriptors to flag unwanted trustee SIDs (such as `BU` for Users or `WD` for Everyone) and triggers automatic permission remediation where possible [tests/terminal/test_issues_022.py:101-145]().

```mermaid
graph TD
    A["strata_control.runtime.runtime_dir()"] --> B["strata_control.private_files.is_unshared()"]
    B -->|False / Unprotected| C["strata_control.private_files.restrict_to_current_user()"]
    C --> D["advapi32.dll:SetNamedSecurityInfoW()"]
    D --> E["Protected DACL (User Only)"]
    B -->|True| F["Proceed with Runtime State"]
```
*Figure 2: Owner-private security enforcement pipeline on Windows and POSIX.*

Sources: `strata_control/private_files.py:1-137](), [tests/terminal/test_issues_022.py:101-145]()`

---

## 3. Component Inventory, Doctor and GGUF Preflight

Before executing an inference session, Strata verifies that all required engine binaries, tokenizer files, GGUF model shards, and auxiliary weights are present and well-formed.

### Component Inspection (`doctor.py`)
- `doctor.inspect()`: Performs a read-only inventory check of paths mapped in a run configuration [strata_control/doctor.py:1-151]().
- Validates flags defined in `PATH_FLAGS` (e.g., `--pack`, `--native`, `--ple-gguf`, `--expert-profile`, `--mtp`) [strata_control/doctor.py:20-27]().
- Handles edge cases such as numeric arguments incorrectly parsed as paths (e.g., `--mtp 2` indicating draft depth rather than a directory) [tests/terminal/test_issues_022.py:15-68]().

### GGUF Preflight (`gguf_preflight.py`)
- `inspect_metadata()`: Parses GGUF binary headers to extract model tensor dimensions, architecture parameters, and quantization identifiers [strata_control/gguf_preflight.py:1-50]().
- `real_model_file()`: Resolves sharded GGUF references to ensure integrity prior to graph planning.

```mermaid
graph TD
    A["strata_cli.cli:doctor"] --> B["strata_control.doctor.inspect()"]
    B --> C["strata_control.doctor._location()"]
    C --> D["strata_control.doctor._item()"]
    D --> E["strata_control.gguf_preflight.inspect_metadata()"]
    E --> F["Component Status Report (JSON)"]
```
*Figure 3: Doctor inspection and GGUF preflight verification flow connecting code entities.*

Sources: `strata_control/doctor.py:1-151](), [strata_control/gguf_preflight.py:1-50](), [tests/terminal/test_issues_022.py:15-68]()`

---

## 4. Discovery of Model Configs and Installs

The discovery subsystem (`strata_control/discovery.py` and `strata_control/models.py`) locates model run configurations across multiple directories without copying or migrating files [strata_control/models.py:1-13]().

### Search Order and Resolution
- `resolve_install()` checks:
  1. Explicit overrides (`STRATA_INSTALL_DIR` environment variable or command-line option) [strata_control/models.py:63-74]().
  2. Local Terminal archive folder (`here=ROOT`) [strata_control/discovery.py:1-120]().
  3. Remembered installations listed in the user settings file (`settings_path()`) [strata_control/models.py:43-55]().
  4. Desktop application default paths [strata_control/models.py:63-74]().
- `_paths()` discovers valid model config files matching `strata-*.json`, enforcing a hard cap of 128 configurations and 1 MiB per config file to prevent resource exhaustion [strata_control/models.py:97-120]().

Sources: `strata_control/models.py:1-148](), [strata_control/discovery.py:1-120]()`

---

## 5. CLI Monitoring, Dashboard, Overview, Nav and Render Widgets

The terminal interface provides real-time oversight of serving metrics, token throughput, and GPU utilization via Textual-based TUI components (`strata_cli/monitor.py`, `overview.py`, `nav.py`, `render.py`).

### Key Modules and Widgets
- `monitor_commands.py` & `monitor.py`: Implement polling routines that query the active serving instance endpoint for throughput, queue depth, and memory consumption [strata_cli/monitor_commands.py:1-50]() [strata_cli/monitor.py:1-100]().
- `overview.py`: Renders system metrics summaries, token-weighted running averages (`run_average_speed`), geometry, and hardware utilization tiles [strata_cli/overview.py:1-80]().
- `nav.py`: Provides breadcrumbs and navigation views across terminal screens.
- `render.py`: Formats terminal text blocks, progress bars, and status badges with automatic fallbacks between Unicode glyphs and plain ASCII (`glyphs="ascii"`) to ensure compatibility with strict legacy code pages (`cp437`, `cp852`, `cp932`) [tests/terminal/test_overview.py:48-67]().
- Batch telemetry can be optionally enabled via `--batch-telemetry` to sample actual engine decode-window rows for fine-grained performance analysis [strata_cli/cli.py:57-58]().

```mermaid
graph TD
    A["strata_cli.monitor.MonitorApp"] --> B["strata_cli.monitor_commands.poll_status()"]
    B --> C["Client HTTP Endpoint (/v1/metrics)"]
    C --> B
    B --> D["strata_cli.overview.build()"]
    B --> E["strata_cli.render.render()"]
    D --> F["Textual Terminal Screen"]
    E --> F
```
*Figure 4: Terminal monitoring dashboard loop and rendering pipeline.*

Sources: `strata_cli/monitor.py:1-100](), [strata_cli/overview.py:1-80](), [strata_cli/nav.py:1-50](), [strata_cli/render.py:1-100](), [strata_cli/cli.py:57-58]()`

---

# Page: Auto-Tuning and Calibration

# Auto-Tuning and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/native-ds-args.mjs](apps/host/server/native-ds-args.mjs)
- [apps/host/server/native-vision.mjs](apps/host/server/native-vision.mjs)
- [apps/host/server/run-config-check.mjs](apps/host/server/run-config-check.mjs)
- [apps/host/src/components/GuidedSetup.tsx](apps/host/src/components/GuidedSetup.tsx)
- [apps/host/src/components/NativeTune.tsx](apps/host/src/components/NativeTune.tsx)
- [apps/host/src/components/TuneRunView.tsx](apps/host/src/components/TuneRunView.tsx)
- [apps/host/src/lib/default-context.ts](apps/host/src/lib/default-context.ts)
- [apps/host/src/lib/native-catalog.ts](apps/host/src/lib/native-catalog.ts)
- [apps/host/src/lib/tune-outcome.ts](apps/host/src/lib/tune-outcome.ts)
- [apps/host/tests/deepseek-context.test.mjs](apps/host/tests/deepseek-context.test.mjs)
- [apps/host/tests/guided-setup-empty-catalog.test.mjs](apps/host/tests/guided-setup-empty-catalog.test.mjs)
- [apps/host/tests/native-ds-args.test.mjs](apps/host/tests/native-ds-args.test.mjs)
- [apps/host/tests/native-ds-cards.test.mjs](apps/host/tests/native-ds-cards.test.mjs)
- [apps/host/tests/native-onboarding.test.mjs](apps/host/tests/native-onboarding.test.mjs)
- [include/strata/core/native_head.hpp](include/strata/core/native_head.hpp)
- [include/strata/core/spill_gate.hpp](include/strata/core/spill_gate.hpp)
- [src/core/layer.cpp](src/core/layer.cpp)
- [src/core/native_head.cpp](src/core/native_head.cpp)
- [strata_control/default_context.py](strata_control/default_context.py)
- [strata_control/gpu_pick.py](strata_control/gpu_pick.py)
- [strata_control/vram_fit.py](strata_control/vram_fit.py)
- [tests/terminal/test_vram_fit.py](tests/terminal/test_vram_fit.py)
- [tools/test_setup_amd_cards.py](tools/test_setup_amd_cards.py)
- [tools/test_setup_choices.py](tools/test_setup_choices.py)
- [tools/test_setup_stale_stamp.py](tools/test_setup_stale_stamp.py)

</details>



This page covers the sub-system responsible for benchmarking, adapting, and tailoring engine execution parameters to specific consumer hardware setups. The auto-tuning and calibration pipeline matches model characteristics against hardware topology (PCIe link speeds, CPU core topology, VRAM/RAM constraints, GPU vendor architectural quirks, and multi-card slot allocation).

Sources: `tools/calibrate.py`, `strata_control/autotune.py`, `strata_control/vram_fit.py`

---

## 1. Overview and Architecture

The auto-tuning and calibration framework spans low-level physical probing, control-plane test runners, constraint evaluation, and configuration persistence. It guarantees that models execute safely and efficiently across diverse hardware profiles without manual intervention.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Auto-Tune Session"]
        NL2["VRAM Fit Verification"]
        NL3["Speed Switch Toggles"]
    end
    subgraph "CodeEntitySpace"
        CE1["strata_control.autotune.Tuner"]
        CE2["strata_control.vram_fit.plan"]
        CE3["strata_control.speed_switches"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    style NL1 fill:none,stroke:#000,stroke-width:2px
    style CE1 fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.3.1: Bridging Natural Language Concepts to Code Entities in Auto-Tuning*

Sources: `strata_control/autotune.py`, `strata_control/vram_fit.py`, `strata_control/speed_switches.py`

---

## 2. Calibration Mechanics (`tools/calibrate.py`)

`tools/calibrate.py` runs a multi-stage physical sweep to determine optimal hardware settings before or during the setup sequence [tools/calibrate.py:1-35](). 

* **PCIe Offload Fraction (`--pcie-frac`)**: Determines the ratio of missing experts copied across PCIe to be computed on the GPU versus executed on CPU threads [tools/calibrate.py:3-8]().
* **Draft Verification Floor (`--spec-min-p`)**: Threshold governing speculative decoding window extensions based on CPU compute overhead per verification token [tools/calibrate.py:8-10]().
* **Expert Pool Worker Thread Allocation (`--pool-workers`)**: Prevents performance degradation from efficiency-core starvation on hybrid architectures [tools/calibrate.py:9-11]().
* **Adaptive Expert Caching (`--adapt-every`, `--adapt-swaps`, `--adapt-decay`)**: Manages how quickly the VRAM resident cache shifts its focus across tokens in long-form generation [tools/calibrate.py:11-16]().
* **Prefill Pipeline Chunking (`--prefill-pipe`)**: Optimizes prompt batch read boundaries to balance fixed chunk overhead against token execution costs [tools/calibrate.py:16-20]().

To offset single-measurement OS jitter, candidate metrics are evaluated using multi-round rotations (`SWEEP_ROUNDS = 3`) with a required minimum gain threshold (`MIN_GAIN = 0.03`) [tools/calibrate.py:31-33]().

Sources: `tools/calibrate.py`

---

## 3. Control Plane Autotuning Pipeline (`strata_control/`)

The `strata_control` sub-package manages tuning sessions via a modular structure that separates session harness execution, knob rule enforcement, and parameter application.

```mermaid
graph TD
    subgraph "ControlPlaneCodeSpace"
        Tuner["strata_control.autotune.Tuner"] -->|Spawns| Session["strata_control.tune_session.WorkerSession"]
        Tuner -->|Validates| Knobs["strata_control.tune_knobs.check_setting"]
        Session -->|Executes Engine| Engine["serve.server"]
        Tuner -->|Applies Results| Apply["strata_control.tune_apply.apply"]
        Apply -->|Persists| Presets["strata_control.presets"]
    end

    style Tuner fill:none,stroke:#000,stroke-width:2px
    style Session fill:none,stroke:#000,stroke-width:2px
    style Engine fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.3.2: Control Plane Execution and Validation Flow*

Sources: `strata_control/autotune.py`, `strata_control/tune_session.py`, `strata_control/tune_knobs.py`, `strata_control/tune_apply.py`, `strata_control/presets.py`

### Module Responsibility Breakdown

| Module | Core Class / Function | Responsibility |
| :--- | :--- | :--- |
| `strata_control/autotune.py` | `Tuner` | Orchestrates quick/thorough search loops, round scheduling, and noise filtering [strata_control/autotune.py:1-21](). |
| `strata_control/tune_session.py` | `WorkerSession` / `Engine` | Manages subprocess lifecycles for test models, streams requests, and parses `timings` JSON metrics [strata_control/tune_session.py:1-11](). |
| `strata_control/tune_knobs.py` | `Arm` / `check_setting` | Holds declarative rules defining safe boundaries, dependency constraints, and answer classes (`exact`, `placement`, `quality`, `nonrepeatable`) [strata_control/tune_knobs.py:1-16](). |
| `strata_control/tune_apply.py` | `apply` | Merges validated tuning deltas back into run configurations safely. |
| `strata_control/tune_api.py` | JSON-RPC Interface | Exposes tuning operations to the desktop app and terminal UI. |

Sources: `strata_control/autotune.py`, `strata_control/tune_session.py`, `strata_control/tune_knobs.py`, `strata_control/tune_apply.py`, `strata_control/tune_api.py`

---

## 4. VRAM Fitting, Hardware Roles, and GPU Pick

The fit calculation engine (`strata_control/vram_fit.py`) evaluates whether a default model configuration fits on available hardware without altering user-defined context lengths or request concurrency limits (`strata_control/vram_fit.py:1-10]`).

### Fit Mathematics and Slack Calculation
The available VRAM headroom (slack) is determined by subtracting fixed base requirements, session context buffers, draft heads, and prompt buffers from usable VRAM:

$$\text{slack} = \text{card} - \text{gap} - \text{base} - \text{session}(ctx) - \text{head} - \text{reserve} - \text{prompt\_buffers}(\text{chunk})$$

* **`gap`**: Driver-reserved memory overhead (`471 MiB` on Intel Arc, `250 MiB` on CUDA/HIP) [strata_control/vram_fit.py:52-53]().
* **`base`**: Dense weights, draft layers, and engine base allocations (`5945 MiB` for Gyro-M, `4720 MiB` for Gyro-S) [strata_control/vram_fit.py:56]().
* **`session(ctx)`**: KV cache and session state scaling linearly with token counts (e.g., int8 KV consumes 234, 347, and 573 MiB at 8K, 16K, and 32K tokens) [strata_control/vram_fit.py:21]().
* **Fallback Strategy**: If `slack` falls below required cache thresholds, the planner moves work off the GPU systematically: reducing the `--kv-resident` window, shrinking prompt chunks (`--prefill`), and scaling back reserves within safety limits (`RESERVE_FLOOR_MIB = 100`) [strata_control/vram_fit.py:6-7, 41]().

Multi-card selection and role assignment (`strata_control/gpu_pick.py`, `strata_control/gpu_roles.py`) inspect vendor topology, architectural feature flags (such as integrated APUs vs. discrete GPUs), and compute capability manifests to select optimal devices [tests/terminal/test_vram_fit.py:1-20]().

Sources: `strata_control/vram_fit.py`, `strata_control/gpu_pick.py`, `tests/terminal/test_vram_fit.py`

---

## 5. Presets, Persistence, and Speed Switches

Tuning profiles are stored as deterministic JSON artifacts inside the local `presets/` configuration store [strata_control/presets.py:1-18](). Each preset binds specific engine arguments, environment flags, and performance thresholds to a unique machine, model, and quantization context hash [strata_control/presets.py:128-133]().

### Staleness Classifications
* **Fresh**: Exact match with current hardware identity, engine version, and model fingerprint. Applied instantly on startup.
* **Soft**: Minor drift (e.g., graphics driver update or `tuning_epoch` bump). The preset remains valid, but a brief background re-check is suggested [strata_control/presets.py:158-161]().
* **Hard**: Major drift (e.g., model file replacement or GPU swap). Settings are discarded to prevent invalid boot sequences [strata_control/presets.py:158-161]().

User-facing speed switches (`strata_control/speed_switches.py`) map high-level toggles (such as *"Faster long prompts"* or *"DeepSeek speed-ups"*) to specific engine environment parameters (`STRATA_KVA`, `STRATA_ROUTE_PRIOR`, `DS4_DEFAULTS`, etc.) [strata_control/speed_switches.py:23-57]().

Sources: `strata_control/presets.py`, `strata_control/speed_switches.py`

---

## 6. RunConfig Generation and Tuning Tests

RunConfigurations are generated dynamically by combining base model manifests, user overrides, hardware profile detections, and validated tuning parameters. 

Tuning test suites (`tests/tuning/test_autotune.py`, `tests/terminal/test_vram_fit.py`, and host integration tests like `apps/host/tests/native-onboarding.test.mjs`) validate the tuning engine under simulated resource constraints [tests/terminal/test_vram_fit.py:1-40](), ensuring that:
1. Context lengths are never forcibly shortened during memory fitting [tests/terminal/test_vram_fit.py:41-60]().
2. Cancellation during tuning gracefully retains preset backup files (`.bak`) without leaving orphaned model instances [apps/host/tests/native-onboarding.test.mjs:81-92]().
3. Quick setup routines apply appropriate resource defaults without invoking multi-minute calibration sweeps [apps/host/tests/native-onboarding.test.mjs:51-59]().

Sources: `tests/terminal/test_vram_fit.py`, `apps/host/tests/native-onboarding.test.mjs`

---

# Page: Updates, Feeds and Release Packaging

# Updates, Feeds and Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packaging/build_cuda_linux_aarch64.sh](packaging/build_cuda_linux_aarch64.sh)
- [packaging/feed_tool.py](packaging/feed_tool.py)
- [packaging/install.sh](packaging/install.sh)
- [packaging/lock_wheels.py](packaging/lock_wheels.py)
- [packaging/locks/runtime-linux-aarch64-cp312.txt](packaging/locks/runtime-linux-aarch64-cp312.txt)
- [packaging/make_local_feed.py](packaging/make_local_feed.py)
- [packaging/package_terminal.py](packaging/package_terminal.py)
- [strata_cli/launch/monitor_ext.py](strata_cli/launch/monitor_ext.py)
- [strata_cli/monitor.py](strata_cli/monitor.py)
- [strata_cli/update_cmd.py](strata_cli/update_cmd.py)
- [strata_control/cfg_paths.py](strata_control/cfg_paths.py)
- [strata_control/dsv41_engine.py](strata_control/dsv41_engine.py)
- [strata_control/dsv41_paths.py](strata_control/dsv41_paths.py)
- [strata_control/engine_component.py](strata_control/engine_component.py)
- [strata_control/engine_update.py](strata_control/engine_update.py)
- [strata_control/feed.py](strata_control/feed.py)
- [strata_control/profiles.py](strata_control/profiles.py)
- [strata_control/runtime.py](strata_control/runtime.py)
- [strata_control/targets.py](strata_control/targets.py)
- [strata_control/updater.py](strata_control/updater.py)
- [tests/terminal/conftest.py](tests/terminal/conftest.py)
- [tests/terminal/cutserver.py](tests/terminal/cutserver.py)
- [tests/terminal/test_archive_gaps.py](tests/terminal/test_archive_gaps.py)
- [tests/terminal/test_cfg_paths.py](tests/terminal/test_cfg_paths.py)
- [tests/terminal/test_dsv41_update_path.py](tests/terminal/test_dsv41_update_path.py)
- [tests/terminal/test_dsv41_upgrade.py](tests/terminal/test_dsv41_upgrade.py)
- [tests/terminal/test_engine_component.py](tests/terminal/test_engine_component.py)
- [tests/terminal/test_feed_aarch64.py](tests/terminal/test_feed_aarch64.py)
- [tests/terminal/test_feed_skips_unknown.py](tests/terminal/test_feed_skips_unknown.py)
- [tests/terminal/test_launch_install.py](tests/terminal/test_launch_install.py)
- [tests/terminal/test_linux_aarch64.py](tests/terminal/test_linux_aarch64.py)
- [tests/terminal/test_packaging_pins.py](tests/terminal/test_packaging_pins.py)
- [tests/terminal/test_release_matrix.py](tests/terminal/test_release_matrix.py)
- [tests/terminal/test_tui_stress.py](tests/terminal/test_tui_stress.py)
- [tests/terminal/test_update_feed.py](tests/terminal/test_update_feed.py)
- [tests/terminal/test_update_feed_memory.py](tests/terminal/test_update_feed_memory.py)
- [tests/terminal/test_update_probe_hint.py](tests/terminal/test_update_probe_hint.py)
- [tests/terminal/test_update_test_start_model.py](tests/terminal/test_update_test_start_model.py)
- [tests/terminal/test_update_with_model.py](tests/terminal/test_update_with_model.py)
- [tests/terminal/test_update_with_model_ds.py](tests/terminal/test_update_with_model_ds.py)
- [tests/terminal/test_updater.py](tests/terminal/test_updater.py)
- [tests/terminal/update_model_flow_ds.sh](tests/terminal/update_model_flow_ds.sh)

</details>



This leaf page details the update subsystem, cryptographic verification pipelines, component manifests, model-gate orchestration, release packaging scripts, and distribution tooling for Strata. The update plane is strictly decoupled from runtime execution: core processes and model serving enforce `STRATA_NO_ACQUIRE` and never initiate network downloads, while control processes handle feed acquisition, signature validation, atomic staging, test-starting, and rollbacks.

---

## 1. Signed Update Feeds and Cryptographic Verification

The update feed (`strata-feed.json`) and its detached Ed25519 signature (`strata-feed.json.sig`) form the root of trust for updates [strata_control/feed.py:1-20](). The signature covers the exact bytes of the feed file without canonicalization [strata_control/feed.py:1-4]().

### Feed Structure and Data Contracts

The feed document defines release channels, sequence numbers, application update pointers, control runtimes, engine binaries, and DeepSeek components [strata_control/feed.py:148-159]().

| Feed Component | Class / Data Structure | Purpose |
| :--- | :--- | :--- |
| `app` | `feed.AppRelease` | Static Tauri updater JSON containing platform targets, download URLs, signatures, and SHA-256 digests [strata_control/feed.py:137-145]() |
| `control` | `feed.ControlPackage` | Python runtime, `strata_control` packages, and CLI entry points per target platform [strata_control/feed.py:121-135]() |
| `engine` | `feed.EnginePackage` | GPU-specific engine binaries, manifest digests (`manifest_sha256`), architecture requirements (`archs`), driver constraints (`min_driver`), and archive hashes [strata_control/feed.py:92-118]() |
| `dsv41` | `feed.EnginePackage` | DeepSeek-V4.1 extension engine packages, separate download fetched during setup [strata_control/feed.py:158-159]() |

### Security Checks and Downgrade Protection

When `feed.py` processes an update feed, it enforces strict validation rules in order:
1. **Signature Verification**: Validates the detached Ed25519 signature against trusted public keys stored in `strata_control/update_keys.json` or overridden via `STRATA_UPDATE_TRUSTED_KEYS` [tests/terminal/test_updater.py:55-66]().
2. **Channel & Expiry Checks**: Asserts that `channel` matches expectations and that `expires_at` (if present) has not passed [strata_control/feed.py:148-152]().
3. **Sequence Replay Protection**: Enforces that the feed's `sequence` number is strictly greater than or equal to the last accepted feed stored in local state [strata_control/feed.py:55-61]().
4. **Target Selection**: `feed.select_engine()` matches the local hardware platform, backend (`cuda`, `hip`, `sycl`, `metal`), CUDA compute capabilities (`archs`), and minimum driver version (`min_driver`) [strata_control/feed.py:1-30]().

```mermaid
graph TD
    A["RawFeedBytes"] --> B["signing.verify_bytes()"]
    B --> C{"Signature Valid?"}
    C -- "No" --> D["FeedError_Exit5"]
    C -- "Yes" --> E["feed.Feed Parser"]
    E --> F["Check Sequence & Expiry"]
    F --> G["feed.select_engine()"]
    G --> H["EnginePackage Match"]

    subnote1["Sources: strata_control/feed.py, strata_control/signing.py"]
    style A fill:none,stroke:#333,stroke-width:2px
```
*Diagram 1: Feed Verification & Selection Flow (Code Entity Mapping)*  
*Sources: [strata_control/feed.py:1-30](), [strata_control/signing.py:1-50](), [tests/terminal/test_updater.py:55-66]()*

---

## 2. Engine Component Management and Manifests

Engines are versioned independently from the CLI and Desktop app [strata_control/engine_component.py:1-7](). Each engine installation occupies an isolated directory inside the components root [strata_control/engine_component.py:8-15]().

### Manifest Structure (`engine-component.json`)

Schema 2 manifests declare executable paths, architectural targets, minimum runtimes, driver constraints, and cryptographic file hashes [strata_control/engine_component.py:16-35]().

```json
{
  "schema_version": 2,
  "id": "strata-engine",
  "name": "strata-engine",
  "version": "0.1.45",
  "platform": "linux-x86_64",
  "backend": "cuda",
  "archs": ["sm_86"],
  "min_driver": {"nvidia": "580.65"},
  "build_id": "be885026f9-cuda13.0",
  "entrypoint": "strata",
  "files": [{"path": "strata", "sha256": "...", "bytes": 1}],
  "signature": null
}
```
*Sources: [strata_control/engine_component.py:16-35]()*

### Integrity and Validation Failures

Before execution, Control runs strict pre-flight integrity checks via `engine_component.py` [strata_control/engine_component.py:24-34](). If validation fails, execution halts without fallback to unverified binaries:
* `EngineMissing`: Raised when no compatible engine component matches the host GPU or directory [strata_control/engine_component.py:70-89]().
* `EngineIntegrityError`: Raised when file presence, file size, or SHA-256 hashes do not match the manifest [strata_control/engine_component.py:91-108]().

### DeepSeek Engine Packages (`dsv41_engine.py`)

DeepSeek-V4.1 maintains a separate package feed member (`dsv41`) located in `engine-dsv41/` [strata_control/dsv41_engine.py:1-7](). It tracks vision capabilities on Mac (`reads_mac_vision` checking `MARK_MAC_VISION`) and verifies AMD architecture architecture lists against host hardware [strata_control/dsv41_engine.py:20-130]().

*Sources: [strata_control/engine_component.py:1-1142](), [strata_control/dsv41_engine.py:1-138]()*

---

## 3. The Component Updater and Model-Gate Pipeline

The component updater (`strata_control/updater.py`, `strata_control/engine_update.py`, and `strata_cli/update_cmd.py`) orchestrates downloads, atomic staging, test execution, and model-aware pausing [strata_control/updater.py:1-22](), [strata_control/engine_update.py:1-20](), [strata_cli/update_cmd.py:1-12]().

### 8-Step Update Lifecycle

1. **Feed Acquisition**: Parses and verifies the signed feed using `feed.py` and `signing.py` [strata_control/updater.py:8-9]().
2. **Hardware Selection**: Picks the best matching engine package for the target GPU via `feed.select_engine()` [strata_control/updater.py:9-10]().
3. **Activity Lock Check**: Refuses execution if an engine is actively serving unless `--wait` or `ModelGate` handles active model interactions [strata_control/updater.py:10](), [strata_control/updater.py:71-83]().
4. **Resumable Download**: Downloads the archive with progress tracking and SHA-256 validation [strata_control/updater.py:11]().
5. **Staging Unpack**: Unpacks the archive into a staging directory (`.updates/staging/<id>/engine/<name>`) via extended-length path handlers [strata_control/updater.py:12-13]().
6. **Manifest & Integrity Check**: Validates package signature, manifest hashes, and platform constraints [strata_control/updater.py:13-14]().
7. **Test-Start Verification**: Boots the engine from the staging folder with an isolated runtime configuration and runs a one-token diagnostic probe via `TestStartFailed` [strata_control/updater.py:15](), [strata_control/updater.py:86-125]().
8. **Atomic Switch & Rollback Record**: Renames the staging folder into the live `engine/` directory, updates pointer states, and records the previous version for manual rollbacks (`strata components rollback`) [strata_control/updater.py:16-20]().

### Model-Gate Orchestration (`engine_update.py`)

An engine update never starts autonomously while a model is loaded [strata_control/engine_update.py:1-12](). `ModelGate` intercepts updates:
* **Consent**: Asks the user (or reads `--stop-model`) before downloading or modifying active states [strata_control/engine_update.py:12-16]().
* **Staged Download**: Downloads the update while the model continues serving [strata_control/engine_update.py:8-10]().
* **Clean Stop & Restart**: Stops the model cleanly, applies the update, and optionally restarts the model with identical configuration parameters (`--start-again`) [strata_control/engine_update.py:8-11]().

```mermaid
graph TD
    A["strata_cli/update_cmd.py"] --> B["strata_control/engine_update.py"]
    B --> C["ModelGate.consent()"]
    C --> D{"Model Loaded?"}
    D -- "Yes" --> E["Download New Engine in Background"]
    E --> F["engine_update.stop_model()"]
    D -- "No" --> G["updater.update()"]
    F --> G
    G --> H["updater.py: Stage & Test-Start"]
    H --> I{"Test Start OK?"}
    I -- "No" --> J["Keep Old Engine active"]
    I -- "Yes" --> K["Atomic Rename to Live Engine Dir"]
    K --> L["Restart Model with Same RunConfig"]

    subnote2["Sources: strata_control/updater.py, strata_control/engine_update.py, strata_cli/update_cmd.py"]
    style A fill:none,stroke:#333,stroke-width:2px
```
*Diagram 2: Model-Aware Update Lifecycle (Code Entity Mapping)*  
*Sources: [strata_control/updater.py:1-126](), [strata_control/engine_update.py:1-38](), [strata_cli/update_cmd.py:1-22]()*

---

## 4. Release Packaging and Distribution

Release tooling under `packaging/` builds self-contained distributions, signs components, and generates signed feeds [packaging/README.md:1-20]().

### Terminal Self-Contained Bundles (`package_terminal.py`)

`packaging/package_terminal.py` builds standalone terminal distributions for Windows, Linux, and macOS without requiring system Python or external pip installations.
* **Pinned CPython**: Integrates a pinned standalone CPython interpreter verified against release SHA-256 sums.
* **Locked Dependencies**: Installs Python wheel locks (`packaging/locks/runtime-<target>-cp312.txt`) with strict hash verification (`--require-hashes --only-binary=:all:`).

### Feed Tooling and Key Management (`feed_tool.py`, `make_local_feed.py`)

`packaging/feed_tool.py` manages offline key generation, package signing, and feed compilation on release hosts [packaging/feed_tool.py:1-22]().
* `keygen`: Generates secure Ed25519 secret/public key pairs stored outside git checkouts [packaging/feed_tool.py:65-81]().
* `sign-package`: Injects valid cryptographic signatures into `engine-component.json` manifests [packaging/feed_tool.py:84-95]().
* `build-feed`: Compiles archives, calculates manifest hashes, and outputs a signed `strata-feed.json` [packaging/feed_tool.py:14-16]().
* `make_local_feed.py`: Builds local test feeds used by integration suites like `tests/terminal/test_launch_install.py` [tests/terminal/test_launch_install.py:20-88]().

### One-Line Installers (`install.sh` / `install.ps1`)

The shell bootstrap scripts (`packaging/install.sh` and `packaging/install.ps1`) identify the host platform, fetch release installation manifests, download terminal archives, verify SHA-256 sums, unpack distributions into user-local data directories (`~/.local/share/strata`), and run initial trust verifications [packaging/install.sh:1-115](), [tests/terminal/test_launch_install.py:30-55]().

*Sources: [packaging/package_terminal.py:1-566](), [packaging/feed_tool.py:1-376](), [packaging/install.sh:1-141](), [tests/terminal/test_launch_install.py:1-122]*

---

# Page: Drafting Selection and Fetch

# Drafting Selection and Fetch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/scripts/make-df2-locales.py](apps/host/scripts/make-df2-locales.py)
- [apps/host/src/locales/df2-de.json](apps/host/src/locales/df2-de.json)
- [apps/host/src/locales/df2-en.json](apps/host/src/locales/df2-en.json)
- [apps/host/src/locales/df2-es.json](apps/host/src/locales/df2-es.json)
- [apps/host/src/locales/df2-fr.json](apps/host/src/locales/df2-fr.json)
- [apps/host/src/locales/df2-ja.json](apps/host/src/locales/df2-ja.json)
- [apps/host/src/locales/df2-ko.json](apps/host/src/locales/df2-ko.json)
- [apps/host/src/locales/df2-pt.json](apps/host/src/locales/df2-pt.json)
- [apps/host/src/locales/df2-ru.json](apps/host/src/locales/df2-ru.json)
- [apps/host/src/locales/df2-zh.json](apps/host/src/locales/df2-zh.json)
- [strata_cli/launch/modelstate.py](strata_cli/launch/modelstate.py)
- [strata_cli/launch/screens.py](strata_cli/launch/screens.py)
- [strata_control/drafting.py](strata_control/drafting.py)
- [strata_control/drafting_fetch.py](strata_control/drafting_fetch.py)
- [tests/terminal/test_drafting.py](tests/terminal/test_drafting.py)
- [tests/terminal/test_drafting_hardware.py](tests/terminal/test_drafting_hardware.py)
- [tests/terminal/test_drafting_selector_q4.py](tests/terminal/test_drafting_selector_q4.py)
- [tests/terminal/test_drafting_single.py](tests/terminal/test_drafting_single.py)
- [tests/terminal/test_drafting_switch.py](tests/terminal/test_drafting_switch.py)

</details>



This page details the speculative drafting subsystem in Strata, centered around `strata_control/drafting.py` [strata_control/drafting.py:1-21]() and `strata_control/drafting_fetch.py` [strata_control/drafting_fetch.py:1-10](). It covers the single source of truth for drafter choice (`auto`/`dflash2`/`mtp`/`off`), cross-backend hardware capability detection (CUDA, HIP, Metal, SYCL), secure download and verification, Selector Q4 VRAM optimization, and integration with the terminal launch TUI, model state tracking, and host-side web UI mirrors.

---

## 1. Drafter Modes and Single-Source Architecture

Strata enforces a strict **one drafter per run** invariant [strata_control/drafting.py:3-5](). The engine is initialized with either the DFlash2 block drafter or the multi-token prediction (MTP) layer, but never both. Unselected drafters are omitted from loading, freeing graphics memory for the expert cache [strata_control/drafting.py:3-5]().

The user choice is stored in the model configuration under `"drafting"` [strata_control/drafting.py:6-9]() and normalized into four distinct modes:

| Mode | Identifier | Description | Engine Flags Generated |
| :--- | :--- | :--- | :--- |
| **Auto** | `auto` | Automatically picks DFlash2 where supported by backend/family, MTP elsewhere [strata_control/drafting.py:16](). | Depends on resolved backend capability. |
| **DFlash2** | `dflash2` | Forces the DFlash2 block drafter (`--draft dflash2`) [strata_control/drafting.py:11-13](). | `--draft dflash2 --draft-model <path> --draft-fallback none --mtp-draft-vocab <file> --spec 6 --draft-conf 0.35` [strata_control/drafting.py:11-13]() |
| **MTP** | `mtp` | Forces the native MTP layer (`--mtp <folder>`) with no DFlash2 flags [strata_control/drafting.py:14](). | `--mtp <folder>` and associated MTP parameters. |
| **Off** | `off` | Disables explicit draft layers entirely (`--mtp: false`), relying solely on lookahead speculative search if active [strata_control/drafting.py:15](). | None (aside from base spec flags). |

Memory footprints vary by drafter selection on models such as `Qwen3.8-Flash-Next` (measured at graph capture) [strata_control/drafting.py:43-48]():
* `mtp`: 1,082 MiB (`1.08 GB`) [strata_control/drafting.py:48]()
* `dflash2`: 890 MiB (`0.89 GB`) [strata_control/drafting.py:48]()
* `dflash2_selq4` (Q4 selector conversion): 715 MiB (`0.72 GB`) [strata_control/drafting.py:45-48]()
* `off`: 0 MiB (`0.0 GB`) [strata_control/drafting.py:48]()

```mermaid
graph TD
    subcode["Natural Language & CLI Space"]
    CLI["strata launch --drafting auto"] --> DECIDE["strata_control/drafting.py: decide()"]
    APP["Host UI / native-parallel.mjs"] --> DECIDE
    
    subcode2["Code Entity Space"]
    DECIDE --> CHECK_BK["detect_hardware()"]
    CHECK_BK --> IS_SUPPORTED{"Is DFlash2 Backend?"}
    IS_SUPPORTED -->|Yes| RES_DF["dflash2"]
    IS_SUPPORTED -->|No| RES_MTP["mtp"]
    RES_DF --> APPLY["apply() -> engine_args()"]
    RES_MTP --> APPLY
    APPLY --> FINAL["Launch Engine Process"]

    style DECIDE fill:#f9f,stroke:#333,stroke-width:2px
    style CHECK_BK fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [strata_control/drafting.py:1-50](), [tests/terminal/test_drafting.py:1-86]()

---

## 2. Hardware Capability Detection and Backend Matrix

Hardware capability detection evaluates the active compute backend and hardware architecture to determine whether DFlash2 can run [strata_control/drafting.py:39-66](). DFlash2 is compiled into engines supporting `DFLASH2_BACKENDS` (`cuda`, `hip`, `metal`, `sycl`) [strata_control/drafting.py:39-41]().

### Architecture Classification & Support Levels
Architectures are mapped via regular expression matching in `card_class()` [strata_control/drafting.py:52-66]():
* `sm_12\d` $\rightarrow$ `blackwell` [strata_control/drafting.py:55]()
* `gfx1151` $\rightarrow$ `strix_halo` [strata_control/drafting.py:53]()
* `gfx120[01]` $\rightarrow$ `rdna4` [strata_control/drafting.py:54]()
* `sm_86` $\rightarrow$ `ampere` [strata_control/drafting.py:56]()

Support levels (`Support` dataclass) define user-facing guidance [strata_control/drafting.py:89-94]():
* `tested`: Verified performance superiority (e.g., Blackwell `sm_120/121`, Strix Halo `gfx1151`, RDNA4 `gfx1201`, Intel Arc A-series `arc_a`) [strata_control/drafting.py:96]().
* `slower`: Supported by code, but benchmarked slower than MTP in specific tiers (e.g., Ampere `sm_86`) [strata_control/drafting.py:97]().
* `untested`: Engine includes backend support, but lacks empirical benchmark records [strata_control/drafting.py:76]().

For Intel SYCL devices where device architecture strings are absent, cards are identified via Windows display adapter names or Linux sysfs PCI IDs (e.g., recognizing Alchemist `arc_a` vs Battlemage `arc_b`) [tests/terminal/test_drafting_hardware.py:28-78]().

```mermaid
graph TD
    HW["detect_hardware()"] --> BACKEND{"Backend Type?"}
    BACKEND -->|CUDA/HIP| ARCH["Extract Compute Capability / GFX ID"]
    BACKEND -->|SYCL| SYCL_PROBE["sycl_archs_present() via Win/Sysfs"]
    BACKEND -->|Metal| METAL["Apple Silicon Default"]
    
    ARCH --> CLASS["card_class()"]
    CLASS --> EVAL["hardware_support()"]
    SYCL_PROBE --> EVAL
    METAL --> EVAL
    
    EVAL --> RES_LEVEL{"Support Level"}
    RES_LEVEL -->|tested| L1["Faster / Validated"]
    RES_LEVEL -->|slower| L2["Slower than MTP"]
    RES_LEVEL -->|untested| L3["No benchmark history"]

    style HW fill:#f9f,stroke:#333,stroke-width:2px
    style EVAL fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [strata_control/drafting.py:52-105](), [tests/terminal/test_drafting_hardware.py:1-107]()

---

## 3. Drafting Fetch, Verification, and Selector Q4 Conversion

The `strata_control/drafting_fetch.py` module manages acquiring, verifying, and packing the DFlash2 weights [strata_control/drafting_fetch.py:1-10](). Network activity occurs exclusively through explicit commands (e.g., `strata drafting fetch`), never during automatic engine startup [strata_control/drafting_fetch.py:6-7]().

### Fetch & Verification Pipeline
1. **Plan & Check**: `drafting_fetch.plan()` checks local file presence and computes required storage [strata_control/drafting_fetch.py:32-44]().
2. **Online Reachability**: `online()` performs a lightweight `HEAD` request with timeout protection (`REACH_SECONDS = 6.0`) to avoid stalled progress indicators [strata_control/drafting_fetch.py:58-74]().
3. **Cache Discovery**: Checks Hugging Face Hub caches (`HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, `HF_HOME`) for existing snapshot revisions [strata_control/drafting_fetch.py:76-86]().
4. **Integrity Verification**: Files are validated against pinned file sizes and SHA-256 hashes [strata_control/drafting_fetch.py:88-100]().

### Selector Q4 Conversion
To minimize VRAM consumption, `convert_selector()` transforms the unpacked Q4_0 safetensors checkpoint into a optimized runtime package [strata_control/drafting_fetch.py:103-122](). 
* The selector's two codebooks (`candidate_selector.predecessor_codebook`, `candidate_selector.successor_codebook`) [tests/terminal/test_drafting_selector_q4.py:97]() are converted from `bf16` (2 bytes/value) to `q4_0` (18 bytes per 32 values) [tests/terminal/test_drafting_selector_q4.py:37-40]().
* This reduces the packaged binary size and saves ~174 MiB of active VRAM during engine execution [strata_control/drafting_fetch.py:103]().
* If conversion fails or checksums mismatch, the engine gracefully falls back to the standard Q4_0 pack [tests/terminal/test_drafting_selector_q4.py:107-126]().

Sources: [strata_control/drafting_fetch.py:1-122](), [tests/terminal/test_drafting_selector_q4.py:1-127]()

---

## 4. Terminal Launch and ModelState Integration

The terminal runner (`strata_cli/launch/screens.py`) [strata_cli/launch/screens.py:1-6]() and model state manager (`strata_cli/launch/modelstate.py`) [strata_cli/launch/modelstate.py:1-6]() integrate drafter selection directly into the setup wizard and execution flows.

### Conditional Screen Flow
The `drafting` configuration step is dynamically inserted into the setup flow only when specific criteria are met [strata_cli/launch/screens.py:55-76](). It is restricted to `Qwen3.8-Flash-Next` families (`qwen`, `gyro`, `unsloth`) on hosts where the active engine build supports DFlash2 (`drafting_choice_available()`) [strata_cli/launch/screens.py:55-63]().

```python
def drafting_choice_available(ctx) -> bool:
    from strata_control import drafting
    if getattr(getattr(ctx, "settings", None), "family", None) not in drafting.SUPPORTED_FAMILIES or not drafting.ENGINE_SERVES_DFLASH2:
        return False
    backend, archs = drafting.detect_hardware()
    return drafting.hardware_support(backend, archs).can_run
```
*(Cited from [strata_cli/launch/screens.py:55-63]())*

### Model State Resolution
`modelstate.py` tracks helper files (such as MTP layers and multimodal projector weights) alongside core model weights [strata_cli/launch/modelstate.py:1-33](). 
* `resolved_drafting()` maps user preferences to actual engine runtime targets based on hardware probes [strata_cli/launch/modelstate.py:84-93]().
* `drafting_for_family()` ensures that drafter selections do not persist improperly when switching between incompatible model families (e.g., migrating from Qwen to DeepSeek, which utilizes DSpark instead of MTP/DFlash2) [strata_cli/launch/modelstate.py:95-100]().

Sources: [strata_cli/launch/screens.py:55-76](), [strata_cli/launch/modelstate.py:1-133]()

---

## 5. Host-Side Mirror (`drafting.ts`)

To maintain parity between the Python control plane and the TypeScript host environment (`apps/host`), configuration rules, memory profiles, and explanation strings are mirrored in host-side libraries (such as `apps/host/server/native-parallel.mjs` and `apps/host/src/lib/native-fit.ts`) [strata_control/drafting.py:43-47](). 

Localization bundles across languages (`df2-en.json`, `df2-ja.json`, `df2-ru.json`, `df2-de.json`, `df2-fr.json`) ensure that technical explanations, hardware limit notes, and fallback warnings presented in the React UI match the terminal control plane verbatim.

Sources: [strata_control/drafting.py:43-48](), [apps/host/src/locales/df2-en.json](), [apps/host/src/locales/df2-ja.json:1-19]()

---

# Page: Serving and Clients

# Serving and Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [serve/frontend.py](serve/frontend.py)
- [serve/server.py](serve/server.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



This page provides a high-level overview of how Strata exposes its language model capabilities to users through the user-facing HTTP server, web-based user interface, and terminal chat client. These components coordinate to accept requests via standard AI APIs, interactive client applications, and tool integrations, passing them to the underlying resident Strata engine process [serve/server.py:1-25]().

As a parent page, this document outlines the architecture at a macro level. For deep technical implementation details, see the child pages:
- [HTTP Server and API Compatibility](#4.1) — OpenAI and Anthropic endpoints, structured outputs, replicas, and reasoning/tool calling (`serve/server.py`, `serve/frontend.py`, `serve/responses.py`, `serve/structured.py`, `serve/replicas.py`).
- [Web UI and Terminal Chat](#4.2) — Browser-based interface (`serve/web/app.js`, `serve/web/index.html`) and the terminal chat client.
- [MCP Integration and Process Control](#4.3) — Model Control Protocol hub (`serve/mcp.py`, `tools/strata_mcp.py`) and Windows job object process containerization.
- [Vision, Images and Multimodal Input](#4.4) — Multimodal input processing via `tools/vision/strata_vision.cpp` and image generation endpoints (`serve/ds_pictures.py`).

Sources:
- [serve/server.py:1-25]()
- [serve/frontend.py:1-25]()

---

## HTTP Server and API Compatibility

The Strata server implementation in `serve/server.py` exposes standard AI service endpoints, including OpenAI's `/v1/chat/completions` and Anthropic's `/v1/messages` APIs, supporting streaming and non-streaming completions [serve/server.py:1-10](). Additional management endpoints cover model discovery (`/v1/models`), runtime properties (`/props`, `/slots`), health checks (`/health`), and MCP tools (`/mcp`) [serve/server.py:6-7](). 

The HTTP server coordinates with `serve/frontend.py` to normalize request formats, render Jinja-based chat templates consistent with Hugging Face configurations, and incrementally parse streamed outputs into reasoning blocks (`<think>`), tool calls, and text content [serve/frontend.py:1-15](). Advanced features such as logit bias enforcement, batch routing via `serve/replicas.py`, and structured schema-constrained decoding via `serve/structured.py` are managed directly within the serving layer.

For details, see [HTTP Server and API Compatibility](#4.1).

Sources:
- [serve/server.py:1-25]()
- [serve/frontend.py:1-15]()

---

## Web UI and Terminal Chat

Strata offers graphical and command-line user surfaces for interactive inference. The web UI is served using static files residing in `serve/web/` (`app.js`, `index.html`, and localized CSS files), providing a browser interface that communicates with the HTTP endpoints for chat, serving telemetry, and configuration management [serve/web/app.js:1-50](). 

The terminal chat client provides an interactive command-line interface supporting runtime commands, managing distinct content streams and token usage metrics directly in the terminal environment.

For details, see [Web UI and Terminal Chat](#4.2).

### Client-Server Interaction Diagram

```mermaid
graph TD
    User["User"] --> WebUI["serve_web_app_js"]
    User --> TermClient["Terminal_Chat"]

    WebUI -- "HTTP" --> HTTPServer["serve_server_py"]
    TermClient -- "HTTP" --> HTTPServer

    subgraph Endpoints ["API_Router"]
        HTTPServer --> OpenAI["v1_chat_completions"]
        HTTPServer --> Anthropic["v1_messages"]
        HTTPServer --> Models["v1_models"]
    end

    OpenAI --> Engine["StrataEngine"]
    Anthropic --> Engine

    Engine -- "stdio" --> CoreProcess["strata_serve"]
    Engine -- "stdio" --> VisionProcess["tools_vision_strata_vision_cpp"]
```

Sources:
- [serve/server.py:1-25]()

---

## MCP Integration and Process Control

Strata integrates with the Model Control Protocol (MCP) via `serve/mcp.py`, allowing external assistant platforms and tools to dynamically discover and execute backend functions [serve/server.py:11-12](). MCP tools are exposed conditionally when requested via the API configuration (`"strata_mcp": true`) [serve/server.py:11-12]().

For process reliability and sandboxing, particularly on Windows hosts, server execution utilizes job object management wrappers to supervise child processes, enforce resource limits, and handle cleanup upon termination.

For details, see [MCP Integration and Process Control](#4.3).

Sources:
- [serve/server.py:11-15]()

---

## Vision, Images and Multimodal Input

Multimodal processing is natively supported for prompts containing images. Incoming `image_url` payload blocks or Anthropic-style base64 partitions are routed through a dedicated encoder subprocess instantiated from `tools/vision/strata_vision.cpp` [serve/server.py:13-16](). 

The vision subsystem reads standard image formats (JPEG, PNG, BMP, GIF) directly or converts unsupported formats via Pillow, projecting visual features into text-aligned token embeddings (`GENI`) that feed directly into the execution engine.

For details, see [Vision, Images and Multimodal Input](#4.4).

Sources:
- [serve/server.py:13-20]()

---

## Natural Language Space to Code Entity Space Bridge

The following diagram maps high-level user interface actions and API formats to specific internal Python and C++ code entities in the repository.

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural_Language_Space"]
        ChatReq["OpenAI_v1_chat_completions"]
        AnthropicReq["Anthropic_v1_messages"]
        VisionReq["Multimodal_image_url"]
        MCPCall["MCP_Tool_Request"]
    end

    subgraph CodeEntitySpace ["Code_Entity_Space"]
        ServerPy["serve_server_py"]
        FrontendPy["serve_frontend_py"]
        VisionCpp["tools_vision_strata_vision_cpp"]
        McpPy["serve_mcp_py"]
        EngineProxy["StrataEngine"]
    end

    ChatReq -->|Dispatched| ServerPy
    AnthropicReq -->|Dispatched| ServerPy
    VisionReq -->|Parsed| ServerPy
    MCPCall -->|Handled| McpPy

    ServerPy --> FrontendPy
    ServerPy --> VisionCpp
    McpPy --> ServerPy
    FrontendPy --> EngineProxy
```

Sources:
- [serve/server.py:1-25]()
- [serve/frontend.py:1-25]()
- [serve/mcp.py:1-20]()

---

# Page: HTTP Server and API Compatibility

# HTTP Server and API Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/BATCHING.md](docs/BATCHING.md)
- [docs/LOGIT_BIAS.md](docs/LOGIT_BIAS.md)
- [include/strata/program/batch_groups.hpp](include/strata/program/batch_groups.hpp)
- [serve/frontend.py](serve/frontend.py)
- [serve/logit_bias.py](serve/logit_bias.py)
- [serve/server.py](serve/server.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_logit_bias.py](serve/test_logit_bias.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)
- [src/program/batch_groups_test.cpp](src/program/batch_groups_test.cpp)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/split/test_split_gen_keys.py](tests/split/test_split_gen_keys.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



This page serves as a high-level overview of Strata's HTTP server infrastructure and API compatibility layer (`serve/server.py` and `serve/frontend.py`). The server exposes model capabilities via industry-standard AI APIs, including OpenAI `/v1/chat/completions` and Anthropic `/v1/messages` endpoints [serve/server.py:1-10](). It handles engine process management, prompt rendering via Jinja templates, security and host checks, request hardening, owner guards, lifelines, and logit bias configuration [serve/server.py:6-26,81-84]().

This is a parent documentation page. Detailed discussions of specific sub-topics are covered in the following child pages:
- [Responses API and Structured Output](#4.1.1) — `serve/responses.py` and `structured.py`: `/v1/responses` shape, JSON-schema/grammar-constrained decoding, detokenization and plain-span handling, tokenizer tooling.
- [Replicas, Batching and Slots](#4.1.2) — `serve/replicas.py` Router/ReplicaEngine data parallelism and cache-affinity routing, `docs/BATCHING.md`, batch_groups, slot allocation, parallel and pressure tests.
- [Reasoning and Tool Calling](#4.1.3) — OutputParser reasoning spans (`<think>`), `reasoning_effort` mapping, tool-call rescue and name aliasing, parser tracks, rcall specimen fixtures, DeepSeek chat template handling.

---

## Frontend Request Processing and Chat Templates

The frontend layer (`serve/frontend.py`) handles text-level protocol normalization and streaming output parsing independently of model weights or hardware execution [serve/frontend.py:1-15]().

- **Normalization:** Translates incoming requests from OpenAI and Anthropic formats into a uniform chat template message structure using `openai_to_messages()` and `anthropic_to_messages()` [serve/frontend.py:1-8]().
- **Chat Template Rendering:** Renders model prompts using an `ImmutableSandboxedEnvironment` in `ChatTemplate` with the model's `chat_template.jinja` file, replicating transformers-compatible behavior [serve/frontend.py:40-66]().
- **Incremental Output Parsing:** Parses streaming output text from the engine on-the-fly into distinct reasoning blocks (`<think>`), content deltas, and XML-structured tool calls without exposing partial tags [serve/frontend.py:8-10]().

Sources:
- `[serve/frontend.py:1-15]()`
- `[serve/frontend.py:40-66]()`

---

## HTTP Server Architecture and Engine Management

Strata's HTTP server is built on Python's `ThreadingHTTPServer` to support concurrent client requests while serializing execution through a FIFO queue [serve/server.py:6-7,52](). It features built-in support for optional image generation (`/v1/images/generations`) via Stable Diffusion integration (`serve/images.py`) and multimodal inputs processed through `strata-vision` [serve/server.py:8-16](). 

```mermaid
graph TD
    Client["APIClient"] -->|HTTP /v1| HTTPServer["ThreadingHTTPServer<br/>serve/server.py:52"]
    HTTPServer -->|Normalize| Frontend["Frontend<br/>serve/frontend.py"]
    Frontend -->|Render Prompt| ChatTemplate["ChatTemplate<br/>serve/frontend.py:40"]
    ChatTemplate -->|Token IDs| EngineInterface["EngineInterface<br/>serve/server.py:23"]
    EngineInterface -->|Subprocess IPC| StrataEngine["StrataEngine / MockEngine<br/>serve/server.py:24"]
    StrataEngine -->|Tokens| OutputParser["OutputParser<br/>serve/frontend.py"]
    OutputParser -->|Stream Chunks| HTTPServer
```
**Diagram: HTTP Server and Engine Interaction**

### Engine Subprocess Interface

The server interacts with the underlying inference runtime via an `Engine` abstraction (`Engine.generate(...)`), which streams token IDs [serve/server.py:20-23](). Two primary implementations exist:
- **`StrataEngine`**: Maintains a resident `strata --serve` subprocess, allowing weights and VRAM expert arenas to remain loaded across multiple requests [serve/server.py:24-26]().
- **`MockEngine`**: A scriptable mock implementation used for unit testing API paths without GPU dependencies [serve/server.py:24-26]().

Subprocesses are managed via robust helpers such as `lifeline.py` to ensure orphaned processes do not outlive the server, and `owner_guard.py` to coordinate exclusive ownership [serve/server.py:81-84]().

Sources:
- `[serve/server.py:1-26]()`
- `[serve/server.py:52]()`
- `[serve/server.py:81-84]()`

---

## Security, Lifecycle, and Logit Bias

To maintain stability and security in production and developer environments, the server incorporates several subsystem guards and feature modules:

- **Host and Origin Checks:** Inspects incoming `Host` and `Origin` headers to guard against DNS rebinding and unauthorized cross-site API usage [serve/server.py:6-7]().
- **Lifecycle & Lifeline:** Monitors process health, handles graceful shutdown signals, and manages unexpected engine exits by returning HTTP 503 errors while coordinating clean restarts [serve/server.py:81-85]() [serve/lifeline.py]().
- **Logit Bias Integration:** Supports request-scoped token bias configurations (`serve/logit_bias.py`) to manipulate token selection probabilities dynamically during generation with efficient caching of normalized weights [serve/logit_bias.py:1-113]().

Sources:
- `[serve/server.py:6-7]()`
- `[serve/server.py:81-85]()`
- `[serve/logit_bias.py:1-113]()`
- `[serve/lifeline.py]()`

---

## Child Pages

For detailed information on specific functional areas, refer to the child pages:

| Child Page Title | Scope & Description | Link |
|------------------|---------------------|------|
| Responses API and Structured Output | `/v1/responses` endpoint, JSON-schema constraints, grammar-decoding, and tokenizers | [Responses API and Structured Output](#4.1.1) |
| Replicas, Batching and Slots | Data parallelism, cache-affinity routing, slot allocation, and batch groups | [Replicas, Batching and Slots](#4.1.2) |
| Reasoning and Tool Calling | Reasoning span parsing, reasoning effort mapping, tool-call rescue, and name aliasing | [Reasoning and Tool Calling](#4.1.3) |

---

This page has outlined the HTTP server and API compatibility layer, bridging standard client requests with Strata's execution engines.

Sources:
- `[serve/server.py:1-92]()`
- `[serve/frontend.py:1-114]()`
- `[serve/logit_bias.py:1-113]()`

---

# Page: Responses API and Structured Output

# Responses API and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [serve/frontend.py](serve/frontend.py)
- [serve/server.py](serve/server.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



### Purpose and Scope

This page details the implementation and data flow of the OpenAI-compatible Responses API (`POST /v1/responses`) and structured output handling in Strata. It specifically covers the transformation and validation of response data, grammar-constrained decoding hints, tokenizer-level detokenization, and handling of plain (protected) spans within input text. The key modules are `serve/responses.py` [serve/server.py:88-88]() and `serve/structured.py` [serve/server.py:86-86](), complemented by tokenizer utilities in `tools/strata_tokenizer.py`. This page explains how requests are parsed and normalized, how response structure and JSON schema validation are enforced, and how tokenization manages special literals and detokenization for client streaming.

Sources: [serve/server.py:86-88](), [serve/responses.py:1-21](), [serve/structured.py:1-9]()

---

### 1. Responses API Endpoint Shape and Parsing

The `/v1/responses` endpoint provides a stateless interface for chat-style completions where the client sends the entire conversation with each request, including intermediate reasoning or tool call items. This design follows Codex CLI's `store:false` approach, obviating server-side conversation state storage [serve/responses.py:1-21]().

#### Key Components

- **`input_messages(req: dict) -> list[dict]`**  
  Converts a Requests API format (with `instructions`, `input`, reasoning, tools, etc.) into a canonical list of chat messages suitable for the chat completion template [serve/responses.py:128-135]().

- **Content Normalization (`_content(content, param)`)**  
  Validates message or tool output content, permitting strings or arrays of parts. Supported parts include various text types and only images passed as `image_url` references [serve/responses.py:57-86]().

- **Reasoning Text Extraction (`_reasoning_text(item, param)`)**  
  Extracts the model’s thought process embedded as `reasoning_text` parts or via an internally encoded `"encrypted_content"` string prefixed with `strata.r1:` and base64-encoded JSON [serve/responses.py:88-102]().

- **Function Call Arguments Parsing (`_arguments(raw, param)`)**  
  Converts a call's raw arguments JSON string to a dictionary for template rendering [serve/responses.py:105-119]().

#### Data Flow Diagram: Request Parsing to Engine Invocation

```mermaid
graph TD
    Client["ClientHttpPostV1Responses"] --> Parse["serve_responses_py:input_messages"]
    Parse --> Content["serve_responses_py:_content"]
    Parse --> Reasoning["serve_responses_py:_reasoning_text"]
    Parse --> Arguments["serve_responses_py:_arguments"]
    Content --> ChatTpl["serve_frontend_py:ChatTemplate"]
    Reasoning --> ChatTpl
    Arguments --> ChatTpl
    ChatTpl --> Engine["serve_server_py:Service.run"]
```
Sources: [serve/responses.py:1-135](), [serve/server.py:23-26]()

---

### 2. Structured Output and Schema Validation

Strata supports enforcing structured output via JSON Schema. The underlying engine does not have a grammar decoder; thus, any generation failing to produce valid JSON objects is rejected as an error at the response layer [serve/structured.py:1-9]().

#### Core Functionality

- **`prepare_format(response_format, messages, with_tools=False)`**  
  Analyses the desired output format declared by the client, supporting `"text"`, `"json_object"`, and `"json_schema"`. It inspects the schema to verify it accepts only JSON objects at the root and recursively prohibits remote `$ref` references [serve/structured.py:83-148]().

- **`_only_objects(node, root, refs=())`**  
  A helper that recursively validates that all branches of a schema accept strictly JSON objects [serve/structured.py:54-81]().

- **Optional `jsonschema` integration**  
  Strata dynamically imports `jsonschema` and `referencing` package modules on first use via `jsonschema_modules()` [serve/structured.py:75-92]().

#### Data Flow Diagram: Structured Output Preparation and Validation

```mermaid
graph TD
    Req["IncomingHttpRequestResponseFormat"] --> Prepare["serve_structured_py:prepare_format"]
    Prepare --> CheckObjects["serve_structured_py:_only_objects"]
    CheckObjects --> JsonSchemaInstalled{"jsonschemaInstalled"}
    JsonSchemaInstalled -- Yes --> UseJsonSchema["jsonschema_validators_validator_for"]
    JsonSchemaInstalled -- No --> UseBasicValidator["serve_structured_py:_ObjectOnly"]
    UseJsonSchema --> InjectDirective["InjectSystemMessageDirective"]
    UseBasicValidator --> InjectDirective
    InjectDirective --> RunEngine["serve_server_py:Service.run"]
```
Sources: [serve/structured.py:1-148](), [serve/server.py:23-26]()

---

### 3. Tokenizer-Side Detokenization and Plain-Span Handling

Strata’s tokenizer system, implemented in `tools/strata_tokenizer.py`, ensures lossless roundtrip between UTF-8 text and token IDs using a byte-level BPE with special token handling [tools/strata_tokenizer.py:1-128]().

#### Highlights

- **Byte-to-Unicode Mapping (`bytes_to_unicode()`)**  
  Maps raw bytes (0-255) to 256 printable Unicode codepoints reversibly [tools/strata_tokenizer.py:25-46]().

- **`Tokenizer` Class**  
  Manages vocabulary tokens, token type metadata (control tokens vs user-defined special tokens), and BPE merge ranks [tools/strata_tokenizer.py:67-118]().

- **Plain Span Handling**  
  The tokenizer accepts a `plain` parameter to skip BPE and special token parsing for specified character spans [tools/strata_tokenizer.py:67-118]().

- **Incremental Detokenization**  
  The streaming detokenizer (`Detokenizer` in `serve/server.py`) incrementally converts token IDs back into text, holding incomplete UTF-8 byte sequences in a buffer [serve/server.py:1-26]().

Sources: [tools/strata_tokenizer.py:1-128](), [serve/server.py:1-26]()

---

### 4. Integration: Bridging Natural Language Space to Code Entity Space

To connect abstract client request concepts to the underlying execution entities, the following architecture mappings tie natural language inputs and output formats directly to their processing functions within `serve/` and `tools/`.

#### System-to-Code Mapping Diagram

```mermaid
graph TD
    NLInput["NaturalLanguagePromptOrResponsesInput"] --> ParseRoute["serve_responses_py:input_messages"]
    SchemaRule["JsonSchemaStructuredOutput"] --> SchemaRoute["serve_structured_py:prepare_format"]
    TokenizerStream["TokenStreamBytes"] --> DetokRoute["serve_server_py:ByteTokenizer"]
    ParseRoute --> EngineCore["serve_server_py:StrataEngine"]
    SchemaRoute --> EngineCore
    DetokRoute --> EngineCore
```
Sources: [serve/responses.py:128-135](), [serve/structured.py:83-148](), [serve/server.py:23-26]()

---

# Page: Replicas, Batching and Slots

# Replicas, Batching and Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/BATCHING.md](docs/BATCHING.md)
- [docs/LOGIT_BIAS.md](docs/LOGIT_BIAS.md)
- [include/strata/core/pinned.hpp](include/strata/core/pinned.hpp)
- [include/strata/program/batch_groups.hpp](include/strata/program/batch_groups.hpp)
- [serve/logit_bias.py](serve/logit_bias.py)
- [serve/replicas.py](serve/replicas.py)
- [serve/server.py](serve/server.py)
- [serve/test_logit_bias.py](serve/test_logit_bias.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_replicas.py](serve/test_replicas.py)
- [src/core/pinned.cu](src/core/pinned.cu)
- [src/core/pinned_alias_test.cpp](src/core/pinned_alias_test.cpp)
- [src/core/pinned_shared_win_test.cpp](src/core/pinned_shared_win_test.cpp)
- [src/program/batch_groups_test.cpp](src/program/batch_groups_test.cpp)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/replica_profile.py](strata_control/replica_profile.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/split/test_split_gen_keys.py](tests/split/test_split_gen_keys.py)
- [tests/terminal/test_replica_profile.py](tests/terminal/test_replica_profile.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



This page details the implementation of multi-GPU-group data parallelism, prompt-block-hash cache affinity routing via `serve/replicas.py`, replica profiles via `strata_control/replica_profile.py`, batch slot allocation (`docs/BATCHING.md`), pipelined slot groups (`include/strata/program/batch_groups.hpp`), and parallel/pressure testing harnesses (`serve/test_parallel.py`, `serve/test_replicas.py`).

---

## Overview and Purpose

Strata supports serving multiple concurrent requests and scaling across multiple GPU groups or independent instances. By default, Strata handles a single request at a time with others waiting in a FIFO queue [serve/server.py:7](). When configured with parallel slots (`"parallel": N` or `--batch N`), the engine keeps up to $N$ conversations open and decodes them together in batch windows [docs/BATCHING.md:3-6](). 

The scope of this page covers:
- Data parallelism and replica management via `Router` and `ReplicaEngine` (`serve/replicas.py`).
- Replica profile heuristics and opt-in setup via `strata_control/replica_profile.py`.
- Prompt-block-hash cache affinity routing to maximize prefix cache hits across replicas.
- Batch slot allocation, concurrency management, and parallel execution tests (`serve/test_parallel.py`, `serve/test_replicas.py`).
- Pipelined slot groups through layer splits (`include/strata/program/batch_groups.hpp`).

Sources:
- [docs/BATCHING.md:1-15]()
- [serve/replicas.py:1-40]()
- [serve/test_parallel.py:1-10]()
- [strata_control/replica_profile.py:1-35]()

---

## ReplicaEngine and Router Data Parallelism

Strata enables scaling across multiple physical GPU groups by spinning up independent `StrataEngine` subprocesses ("replicas"). The Python routing layer (`serve/replicas.py`) distributes incoming HTTP requests across these replicas while maintaining cache affinity and balanced load.

### Code-to-System Mapping: Replica & Routing Architecture

```mermaid
graph TD
    A["HTTP Request /v1/chat/completions"] -->|serve/server.py| B["Router.route(prompt_ids)"]
    B -->|Compute hash prefix matches| C["ReplicaEngine.route(ids)"]
    C -->|Select replica with min load & max match| D["StrataEngine Replica 0 (gpu_groups)"]
    C -->|Select replica with min load & max match| E["StrataEngine Replica 1 (gpu_groups)"]
    
    subgraph "serve/replicas.py"
        B
        C
    end
    subgraph "Subprocess Group"
        D
        E
    end
```
*Sources: [serve/replicas.py:1-50](), [serve/test_replicas.py:80-140]()*

The `Router` computes prompt-block hashes (grouping tokens into blocks of fixed size, e.g., `BLOCK = 64` tokens) and tracks which replica has cached prefix blocks [serve/replicas.py:45-75](). The routing cost function balances token cache misses against current in-flight load (`LOAD_TOKENS = 3000` equivalent penalty per active request) [serve/replicas.py:45-48,serve/test_replicas.py:89-112]().

Sources:
- [serve/replicas.py:45-120]()
- [serve/test_replicas.py:57-123]()

---

## Replica Profile Heuristics (`replica_profile.py`)

When running on multi-GPU hardware (such as 4x AMD Radeon AI PRO R9700 or multi-GPU NVIDIA setups), running independent single-card engines with a shared expert arena outperforms a monolithic layer split [strata_control/replica_profile.py:1-15]().

The `strata_control/replica_profile.py` module manages this opt-in profile:
- **Opt-in Rules**: Enabled via `setup.py --replica-profile`, `STRATA_REPLICA_PROFILE=1`, or `"replica_profile": true` in the run config [strata_control/replica_profile.py:16-19]().
- **Shared Arena**: Backs the expert memory of all replica subprocesses with a single shared memory object (`"replica_shared_arena": true`), reducing memory consumption from scaled copies down to a single copy plus small per-replica overhead (`PER_REPLICA_GB = 8.0`) [strata_control/replica_profile.py:14-16,30-33]().
- **Validation**: Checks card count (`MIN_REPLICAS = 2`), VRAM minimums (`MIN_CARD_GB = 24.0`), and available host RAM [strata_control/replica_profile.py:33-36,77-99]().

### Code-to-System Mapping: Replica Profile Resolution

```mermaid
graph TD
    A["Config/Environment Input"] --> B["replica_profile.requested()"]
    B -->|True| C["replica_profile.applies(cards, cfg, ram_gb)"]
    C -->|Valid Hardware & RAM| D["replica_profile.apply()"]
    D -->|Set cfg.replicas & replica_shared_arena| E["spawn ReplicaEngine Replicas"]

    subgraph "strata_control/replica_profile.py"
        B
        C
        D
    end
    subgraph "serve/replicas.py"
        E
    end
```
*Sources: [strata_control/replica_profile.py:44-123](), [serve/replicas.py:1-35]()*

Sources:
- [strata_control/replica_profile.py:1-123]()
- [serve/replicas.py:20-35]()

---

## Batching Mechanics and Slot Allocation

When `"parallel": N` is set in the model configuration (`strata-<model>.json`) or passed via `--batch N`, the engine handles multiple conversations simultaneously [docs/BATCHING.md:3-8]().

### Batch Window Execution
Every verify window processes one token from each active conversation slot [docs/BATCHING.md:3-6](). This means:
- Dense model weights, shared experts, and attention heads are read once per window for all active slots.
- Conversations share execution phases, reducing memory bandwidth pressure.
- Slot states map back to specific conversation histories so that subsequent turns return to the correct slot [serve/test_parallel.py:1-7]().

```mermaid
flowchart TD
    A["Incoming Request"] --> B{"Free Slot Available?"}
    B -->|Yes| C["Admit to Batch Slot BGEN"]
    B -->|No| D["Queue Request / Wait for Slot"]
    C --> E["Execute Batch Window BT / Window Step"]
    E -->|Token generated| F{"Finished or Stop Token?"}
    F -->|No| E
    F -->|Yes| G["Emit BDONE & Free Slot"]
```
*Sources: [docs/BATCHING.md:1-15](), [serve/test_parallel.py:23-90]()*

Sources:
- [docs/BATCHING.md:1-25]()
- [serve/test_parallel.py:23-90]()

---

## Batch Groups and Pipelined Stage Execution

When executing with a layer split across multiple GPUs (e.g., `"layer_split": "24"`), slots can either be processed in serial windows or pipelined across the stages using `--batch-groups` [docs/BATCHING.md:3-42]().

### Resolving Batch Groups
The header `include/strata/program/batch_groups.hpp` defines how many pipelined slot groups are executed:
- `--batch-groups N` pipelines $N$ groups of slots through the stages of a layer split [include/strata/program/batch_groups.hpp:3-5]().
- `--batch-groups auto` dynamically selects the maximum number of groups (at most one per stage) that evenly divide the total number of slots [include/strata/program/batch_groups.hpp:3-5]().
- Features like `--batch-mtp` (Multi-Token Prediction drafts per slot) interact with group choices. By default, pipelines prefer pipelined slot groups without multi-serial MTP unless `STRATA_BATCH_MTP_SERIAL=1` or `--batch-groups 1` is explicitly requested [include/strata/program/batch_groups.hpp:5-11]().

```mermaid
graph LR
    subgraph "include/strata/program/batch_groups.hpp"
        A["Input struct: batch, layer_stages, batch_mtp"] --> B["resolve function"]
        B -->|auto_groups calculation| C["Result struct: groups, serial, mtp_dropped"]
    end
```
*Sources: [include/strata/program/batch_groups.hpp:50-116](), [src/program/batch_groups_test.cpp:30-65]()*

Sources:
- [docs/BATCHING.md:25-45]()
- [include/strata/program/batch_groups.hpp:1-116]()
- [src/program/batch_groups_test.cpp:1-128]()

---

## Parallel and Pressure Tests

Strata maintains dedicated testing frameworks to validate parallel execution correctness, slot management, and resilience under pressure.

- **`serve/test_parallel.py`**: Uses a mock Python engine speaking raw engine communication protocols (`GEN`, `BGEN`, `BT`, `BDONE`, `BSTOP`) to verify multi-slot queuing, token routing history, and prompt-yielding behaviors [serve/test_parallel.py:1-10]().
- **`serve/test_replicas.py`**: Validates configuration parsing (`gpu_groups`, `replica_cfg`), routing decisions with load and cache affinity (`RouteChoice`), and non-finite error cleanup in `ReplicaEngine` [serve/test_replicas.py:20-158]().
- **`tools/batch_test.py`**: Runs comparative benchmarks between solo generation (`GEN`) and batched generation (`BGEN`) to verify token bit-equality and measure aggregate throughput [tools/batch_test.py:1-10]().

Sources:
- [serve/test_parallel.py:1-40]()
- [serve/test_replicas.py:1-158]()
- [tools/batch_test.py:1-20]()

---

# References and Sources

- [docs/BATCHING.md]()
- [serve/replicas.py]()
- [serve/test_replicas.py]()
- [serve/test_parallel.py]()
- [strata_control/replica_profile.py]()
- [include/strata/program/batch_groups.hpp]()
- [src/program/batch_groups_test.cpp]()
- [tools/batch_test.py]()

---

# Page: Reasoning and Tool Calling

# Reasoning and Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve/frontend.py](serve/frontend.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)

</details>



## Purpose and Scope

This page documents the reasoning and tool-calling mechanisms within the Strata serving layer (section 4.1.3). It details how `serve/frontend.py` recognizes, tracks, and processes structured reasoning spans (``), tool calls (`<tool_call><function=NAME><parameter=P>VALUE</parameter>...</function></tool_call>`), markdown-fenced code rules, history-backed tool resolution, and DeepSeek chat template rendering.

Sources: [serve/frontend.py:1-125](), [serve/test_tool_search.py:1-43]()

---

## OutputParser and Reasoning Spans

The `OutputParser` class defined in [serve/frontend.py:40-125]() processes streamed text tokens incrementally. It parses incoming chunks without emitting partial tags or malformed XML fragments to API clients.

### Key Mechanisms
- **Stateful Buffer Tracking**: The parser maintains an internal buffer and tracks line structures, fences, and backticks via `_track` in [serve/frontend.py]() to ensure token chunking boundaries do not corrupt parsing state.
- **Reasoning Isolation**: Content enclosed within `` is routed into reasoning channels or specialized event streams, separating internal deliberation from final outputs.

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Engine Stream (Text Tokens)"] --> B["Token ID Detokenization"]
    end
    subgraph "Code Entity Space"
        B --> C["serve/frontend.py:OutputParser.feed(text)"]
        C --> D{{"Tag Matcher"}}
        D -->|""| E["Emit reasoning Event"]
        D -->|"<tool_call>..."| F["Emit tool_call Event"]
        D -->|Plain Text| G["Emit content Event"]
        E --> H["serve/frontend.py:OutputParser.finish()"]
        F --> H
        G --> H
    end
    H --> I["Streaming HTTP Response"]
```

Sources: [serve/frontend.py:40-125](), [serve/test_parser_track.py:13-41]()

---

## Reasoning Effort Mapping

API clients can request varying degrees of reasoning effort or budget via parameters like OpenAI's effort configurations or Anthropic's reasoning budget tokens and explicit thinking flags.

### Implementation Details
- Normalization functions such as `anthropic_to_messages` and `openai_to_messages` in [serve/frontend.py]() convert client parameters into template rendering directives.
- System prompt adjustments and deliberation depth modifiers are coordinated through prompt template wrappers.

### Data Flow Diagram: Effort Parameter Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client API Request with effort/budget"] --> B["Request Normalization"]
    end
    subgraph "Code Entity Space"
        B --> C["serve/frontend.py:anthropic_to_messages"]
        C --> D["serve/frontend.py:ChatTemplate.render()"]
        D --> E["serve/server.py:Service"]
        E --> F["serve/server.py:MockEngine.generate()"]
    end
```

Sources: [serve/frontend.py:40-125](), [serve/server.py:57-68]()

---

## Tool-Call Rescue, Validation, Name Aliasing, and History Tools

Models emit tool calls in structured XML tags. The parsing pipeline implements rescue rules, deferred tool loading (Tool Search), history preservation, and aliasing to handle formatting deviations gracefully.

### Rescue Logic and Aliasing
- **Rescue Rules**: Tool calls inside a `<think>` block are rescued and treated as genuine tool calls if matching declared client tools exist [serve/test_tool_search.py:91-94]().
- **History Tools**: Utilities like `with_history_tools` in [serve/server.py]() ensure that a call to a tool previously invoked in conversation history remains recognized as a tool call even if omitted from the current turn's tool declaration list [serve/test_history_tools.py:1-31]().
- **Tool Search & Deferred Loading**: Supports Anthropic's `defer_loading` and `ToolSearch` patterns where MCP tools are loaded dynamically via reference blocks [serve/test_tool_search.py:1-43]().
- **Name Aliasing & Prefixes**: Handles prefixed names like `tools.write` or `functions.write` mapped to declared tool definitions [serve/test_history_tools.py:73-104]().

### Diagram: Tool-Call Processing and Rescue Decision

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Token Stream with <tool_call>"] --> B["Incremental Text Buffer"]
    end
    subgraph "Code Entity Space"
        B --> C["serve/frontend.py:OutputParser.feed()"]
        C --> D{{"Declared or History Tool?"}}
        D -->|Yes| E["serve/frontend.py:Emit tool_call Event"]
        D -->|No / Unresolved| F["serve/frontend.py:Fall back to content/reasoning"]
        E --> G["serve/mcp.py:McpServer Tool Execution"]
    end
```

Sources: [serve/frontend.py:40-125](), [serve/test_tool_search.py:1-43](), [serve/test_history_tools.py:1-31]()

---

## Parameter End Options and Markdown Code Fences

To prevent ordinary documentation, markdown blocks, or source code examples from being incorrectly parsed as active tool calls, `OutputParser` enforces strict structural guardrails.

### Guardrail Rules
- **Markdown Fences (`#4702`, `#4703`)**: Tool calls embedded within 3- or 4-backtick markdown blocks or indented code blocks (4 spaces after a blank line) are treated as literal text rather than executable tool calls [serve/test_parser_markdown_code.py:1-77]().
- **Parameter Closing (`#4701`)**: Closing tags like `</parameter>`, `</function>`, and `</tool_call>` settle parameter values unless followed by prose and a subsequent closing sequence without an intervening opener [serve/test_param_end_options.py:1-47](). Lookahead is bounded by `CLOSE_LOOKAHEAD_CHARS`.

Sources: [serve/test_param_end_options.py:1-47](), [serve/test_parser_markdown_code.py:1-77]()

---

## Parser Tracks, Loop Recovery, and Test Fixtures

Strata relies on a test suite and parsing tracks to ensure resilience against streaming fragmentation and malformed outputs.

- **Parser Track Tests (`serve/test_parser_track.py`)**: Validate that splitting engine output into varying chunk sizes produces invariant parsing and state tracking results [serve/test_parser_track.py:43-75]().
- **Call Scan Parity (`serve/test_parser_call_scan.py`)**: Compares wrapped-call prechecks against structural text scans.
- **Quoted Call Values (`serve/test_quoted_call_values.py`)**: Verifies that string arguments containing quoted tool transcripts or heredocs remain intact [serve/test_quoted_call_values.py:28-54]().

Sources: [serve/test_parser_track.py:43-75](), [serve/test_parser_call_scan.py:1-44](), [serve/test_quoted_call_values.py:28-54]()

---

## DeepSeek Chat Template Handling

DeepSeek model variants utilize specialized chat templates, reasoning tags, and DSML (DeepSeek Model Language) tool-calling specifications.

### Template Integration
- Managed via `ChatTemplate` in [serve/frontend.py:40-115](), which initializes an `ImmutableSandboxedEnvironment` with custom JSON filters and exception handling [serve/frontend.py:40-56]().
- Tested via specialized harnesses like `serve/test_dsv41.py`, verifying tokenizers, DSML tool translation, and golden prompt compatibility [serve/test_dsv41.py:1-138]().

Sources: [serve/frontend.py:40-115](), [serve/test_dsv41.py:1-138]()

---

# Summary Table of Key Files and Roles

| File Path | Role Description | Lines / Section |
|---|---|---|
| `serve/frontend.py` | Implements `OutputParser`, `ChatTemplate`, reasoning/tool extraction, and capability detection | [serve/frontend.py:1-1961]() |
| `serve/server.py` | Service lifecycle, stop matching, history tools integration, and engine wrapping | [serve/server.py:1-150]() |
| `serve/test_tool_search.py` | Tests Anthropic tool search, deferred loading, and placeholder tool resolution | [serve/test_tool_search.py:1-148]() |
| `serve/test_history_tools.py` | Validates retention of conversation history tool calls and namespace prefixes | [serve/test_history_tools.py:1-106]() |
| `serve/test_param_end_options.py` | Tests parameter closing options, lookahead limits, and streaming chunk resilience | [serve/test_param_end_options.py:1-97]() |
| `serve/test_parser_track.py` | Validates parser state tracking invariance across varied chunk sizes | [serve/test_parser_track.py:1-136]() |
| `serve/test_dsv41.py` | Tests DeepSeek-V4.1 tokenization, chat template rendering, and DSML integration | [serve/test_dsv41.py:1-793]() |

Sources: [serve/frontend.py:1-1961](), [serve/server.py:1-150](), [serve/test_tool_search.py:1-148](), [serve/test_history_tools.py:1-106](), [serve/test_param_end_options.py:1-97](), [serve/test_parser_track.py:1-136](), [serve/test_dsv41.py:1-793]()

---

# Page: Web UI and Terminal Chat

# Web UI and Terminal Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [serve/server.py](serve/server.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_speed_average.py](serve/test_speed_average.py)
- [serve/web/app.js](serve/web/app.js)
- [serve/web/monitor.html](serve/web/monitor.html)
- [serve/web/monitor.js](serve/web/monitor.js)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_cli/overview.py](strata_cli/overview.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_overview.py](tests/terminal/test_overview.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



This page details the implementation of the Strata web user interface, telemetry subsystem, runtime configuration, keepawake utilities, i18n tooling, and the terminal chat/monitor interfaces. It covers how users interact with models through both modern browser-based single-page applications and terminal-based TUI clients.

---

## Web UI Architecture and Frontend Assets (`serve/web/`)

The Strata web UI is a lightweight, framework-less browser application providing chat, image generation, a telemetry-driven monitor, and configuration/about views. It communicates directly with the Strata HTTP server (`serve/server.py`), managing theme preferences, data persistence, and internationalization catalogs locally via `localStorage`.

### HTML Structure and Views (`serve/web/index.html`)

The main entry point defines the structural layout and tab panels:
- **Header & Navigation**: Displays the Strata brand, tab navigation buttons (Chat, Images, Monitor, About), a connection status pill (`#pill`), an unload button, and a theme switcher toggle [serve/web/index.html:21-39]().
- **Tab Panels (`role="tabpanel"`)**:
  - Chat (`#view-chat`): Includes an optional sidebar for saved chats, the message scroll container, empty state messages, and a message composer with file attachment support, export buttons, sampling drawers, and action buttons [serve/web/index.html:43-93]().
  - Images (`#view-images`): Image generation prompt form with size, seed controls, and generated results container [serve/web/index.html:95-99]().
  - Monitor (`#view-monitor`): System state, progress indicators, metric cards, and telemetry graphs.
  - About (`#view-about`): Displays and edits run configuration values and server metadata.

Sources:
[serve/web/index.html:1-122]()

### Styling System (`serve/web/tokens.css`, `serve/web/components.css`, `serve/web/app.css`)

Styling is organized around a design token system:
- `tokens.css`: Loads web fonts (Outfit variable WOFF2 formats) and defines core CSS custom properties for colors, spacing, typography scales, and border radii.
- `components.css`: Reusable UI element primitives including buttons (`.st-btn`), badges, cards, icons, toasts, and form controls.
- `app.css`: App-specific layout rules managing flex containers, chat bubble formatting, markdown element styling, collapsible tool-call blocks (`.tool-call`), attachment chips, monitor grids, and dynamic dark/light theme switching driven by the root `[data-theme]` attribute [serve/web/app.css:1-95]().

Sources:
[serve/web/tokens.css:1-87](), [serve/web/app.css:1-95]()

### JavaScript Logic and Core Utilities (`serve/web/app.js`, `serve/web/monitor.js`)

The client-side logic manages interaction state, API requests, telemetry polling, and client-side storage:
- **Core Helpers**: DOM selection shorthand (`$()`), SVG sprite icon rendering (`icon()`), HTML escaping (`esc()`), and numeric/context formatters (`fmt()`, `kfmt()`, `ctxfmt()`, `gb()`). `store` provides a robust wrapper around `localStorage` with error handling fallbacks [serve/web/app.js:1-18]().
- **Notifications & Clipboard**: `toast()` generates auto-dismissing notification banners with icons and actions. `copyText()` handles clipboard writes with HTTP/HTTPS fallback mechanisms and visual feedback [serve/web/app.js:20-54]().
- **Theme and Tab Navigation**: `setTheme()` persists and applies light/dark themes, listening to system color scheme media queries. `showTab()` controls view visibility, hash state changes, and triggers tab-specific data loaders (`loadMcp()`, `loadConfig()`) [serve/web/app.js:56-87]().
- **Health & Capabilities**: `loadHealth()` polls the `/health` endpoint to determine model metadata, image generation support, and updates UI prompts dynamically [serve/web/app.js:110-126]().
- **Speed Averaging**: `averageDecodeSpeed()` in `serve/web/monitor.js` computes token-weighted average decode speeds over finished requests [tests/test_speed_average.py:72-87]().

Sources:
[serve/web/app.js:1-129](), [tests/test_speed_average.py:70-110]()

### Internationalization (i18n) Tooling (`tools/web_i18n.py`)

Translation catalogs are validated and managed via the `tools/web_i18n.py` utility script, which scans JavaScript source files for `tr()` calls and HTML templates for `data-i18n` attributes to ensure catalog completeness and placeholder parity.
- `english()` extracts all base strings from `serve/web/*.js` and `serve/web/index.html` [tools/web_i18n.py:120-130]().
- `check_catalog()` validates localization catalogs against missing keys, plural forms (`PLURAL_CATEGORIES`), and placeholder signature mismatches [tools/web_i18n.py:144-169]().

Sources:
[tools/web_i18n.py:1-175]()

---

## Hardware Telemetry Subsystem (`serve/telemetry.py`)

The telemetry backend gathers and caches live hardware readings to power the Monitor tab and API metrics endpoints:
- **Background Sampling**: A daemon thread runs once per second, maintaining rolling windows (e.g., last 60 samples) of metric series for sparkline visualization [serve/telemetry.py:1-25]().
- **NVIDIA NVML (`_Nvml`)**: Interacts directly with `nvml.dll` or `libnvidia-ml.so` via `ctypes` without external pip dependencies to query GPU utilization, VRAM allocation, temperature, power draw, and PCIe throughput [serve/telemetry.py:29-108]().
- **AMD GPUs (`_Amd`)**: Reads Linux sysfs nodes under `/sys/class/drm/renderD*/device` and hwmon sensors to extract GPU busy percentage, VRAM usage, edge temperature, and power consumption [serve/telemetry.py:111-155]().
- **CPU, RAM, and Disk**: Utilizes `psutil` when available, falling back to OS-specific primitives (e.g., Windows memory status calls or Linux `/proc` files).

Sources:
[serve/telemetry.py:1-158]()

---

## Run Configuration and Keepawake Utilities

### Run Configuration (`serve/runconfig.py`)
Exposes editable runtime configuration keys to the web UI and CLI:
- Manages curated keys including sampling parameters (temperature, `top_p`, `top_k`), reasoning budgets, unload timeouts, lazy loading toggles, and VRAM reserves.
- Provides type checking, value range validation, and structured GET/POST endpoints via `/config`.

### Keepawake (`serve/keepawake.py`)
Prevents the host operating system from entering sleep mode during active model inference:
- Invokes Windows API `SetThreadExecutionState` via `ctypes` in `kernel32.dll`.
- Maintains an active request counter (`_count`); sets `ES_SYSTEM_REQUIRED` when requests are active and resets to `ES_CONTINUOUS` upon completion.

Sources:
[serve/server.py:1-128]()

---

## Terminal Monitor and CLI Chat

The Strata CLI provides robust terminal-based monitoring (`strata monitor`) and interactive chat clients (`strata_cli/monitor.py`, `strata_cli/overview.py`).

### Terminal Monitor (`LaunchMonitor`, `MonitorApp`)
The Textual-based TUI (`strata_cli/monitor.py`) supports multiple views (Overview, Serving, Requests, Engine, Hardware, Logs, and Connect in launch mode) with keybindings for navigation, filtering, and live metric rendering (`strata_cli/overview.py`). `overview.build()` processes `/metrics` payloads to compute aggregate states, token-weighted run averages via `overview.run_average_speed()`, and context occupancy [strata_cli/overview.py:64-143]().

Sources:
[strata_cli/monitor.py:1-144](), [strata_cli/overview.py:1-143](), [serve/telemetry.py:1-158]()

---

## Technical Diagrams and Data Flow

### Web UI and Telemetry Architecture

```mermaid
graph TD
    Browser["User Browser"] -- "GET /index.html, app.js, CSS" --> Server["Strata HTTP Server serve/server.py"]

    subgraph WebUI ["Web UI Single Page App serve/web/"]
        direction LR
        HTML["index.html"]
        JS["app.js"]
        CSS["app.css / tokens.css"]
        HTML --> JS
        HTML --> CSS
    end

    subgraph ServerBackend ["Server Backend & Subsystems"]
        ServerPy["serve/server.py"]
        TelemetryPy["serve/telemetry.py"]
        RunConfigPy["serve/runconfig.py"]
        KeepAwakePy["serve/keepawake.py"]

        ServerPy -- "Serves static assets" --> WebUI
        ServerPy -- "GET /metrics" --> TelemetryPy
        ServerPy -- "GET/POST /config" --> RunConfigPy
        ServerPy -- "Manages request lifecycle" --> KeepAwakePy
    end

    TelemetryPy -- "Polls NVML / sysfs / psutil" --> Hardware["OS / Hardware Devices"]
    KeepAwakePy -- "Calls SetThreadExecutionState" --> WinAPI["Windows Kernel32"]

    Browser --> WebUI
    WebUI -- "API requests /v1/chat/completions, /metrics" --> ServerBackend
```

*Diagram 1: Bridging natural language browser views and static assets in `serve/web/` to Python server modules (`serve/server.py`, `serve/telemetry.py`, `serve/runconfig.py`, `serve/keepawake.py`).*

Sources:
[serve/web/app.js:1-129](), [serve/web/index.html:1-122](), [serve/telemetry.py:1-158]()

### Terminal Chat and Monitor Flow

```mermaid
graph TD
    CLIUser["Terminal User"] --> CLICommand["strata_cli command strata monitor / chat"]
    CLICommand --> MonitorApp["Textual MonitorApp strata_cli/monitor.py"]
    MonitorApp -- "Polls /metrics & /health" --> StrataServer["Strata Server serve/server.py"]
    
    subgraph TUIViews ["Textual TUI Views strata_cli/"]
        OverviewView["Overview View overview.py"]
        ServingView["Serving & Hardware Views"]
        ConnectView["Connect View monitor_ext.py"]
        MonitorApp --> OverviewView
        MonitorApp --> ServingView
        MonitorApp --> ConnectView
    end

    OverviewView -- "Renders sparklines & metrics via overview.build()" --> Terminal["Terminal Screen"]
    ConnectView -- "Generates app integration configs" --> Terminal
```

*Diagram 2: Bridging terminal commands and TUI components (`strata_cli/monitor.py`, `overview.py`, `monitor_ext.py`) with backend telemetry processing.*

Sources:
[strata_cli/monitor.py:75-144](), [strata_cli/overview.py:1-87](), [strata_cli/overview.py:64-143]()

---

# Page: MCP Integration and Process Control

# MCP Integration and Process Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/DEEPSEEK_MAC.md](docs/DEEPSEEK_MAC.md)
- [serve/server.py](serve/server.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [setup.py](setup.py)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/catalog.py](strata_cli/launch/catalog.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/dsv41_fit.py](strata_control/dsv41_fit.py)
- [strata_control/dsv41_sets.py](strata_control/dsv41_sets.py)
- [strata_control/models.py](strata_control/models.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_dsv41_import_preview.py](tests/terminal/test_dsv41_import_preview.py)
- [tests/terminal/test_dsv41_mac_unsloth.py](tests/terminal/test_dsv41_mac_unsloth.py)
- [tests/terminal/test_dsv41_mac_vision.py](tests/terminal/test_dsv41_mac_vision.py)
- [tests/terminal/test_launch.py](tests/terminal/test_launch.py)
- [tests/terminal/test_launch_dsv41.py](tests/terminal/test_launch_dsv41.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)
- [tools/strata_mcp.py](tools/strata_mcp.py)
- [tools/test_setup_dsv41.py](tools/test_setup_dsv41.py)
- [tools/test_strata_mcp.py](tools/test_strata_mcp.py)

</details>



This page details Strata's integration with the Model Context Protocol (MCP) to provide a comprehensive system for external AI tooling calls and process management. It focuses on:

- The MCP client hub in `serve/mcp.py`, which manages MCP servers to expose external tools to the Strata model [serve/server.py:66-66]().
- The MCP server script `tools/strata_mcp.py`, enabling external AI assistants to install, start, stop, and query Strata instances [tools/strata_mcp.py:1-21]().
- Windows process control using Job Objects in `serve/winjob.py` and process utilities in `strata_control/winproc.py`, ensuring subprocess lifetime management.
- Integration harnesses and profile management under `integrations/` and launcher controllers.

Sources: `serve/server.py:66-66](), `tools/strata_mcp.py:1-21]()

---

## Strata as an MCP Client — `serve/mcp.py`

The `serve/mcp.py` module implements the integration point where the Strata model can invoke external MCP servers for augmented functionalities. It acts as a central hub that manages one or more MCP servers, handling their lifecycles and translating their exposed tools into OpenAI-compatible function definitions within Strata’s chat and API pipelines [serve/server.py:11-12]().

### Overview and Architecture

- MCP servers are configured through Strata's runtime configuration (`"mcp_servers"` field) or via an explicit MCP config file passed through command-line parameters [serve/server.py:11-12]().
- Each configured server uses either **stdio transport** (launched as a managed subprocess) or **streamable HTTP transport** (communicating over network endpoints).
- The `McpHub` class owns the lifecycle and communication protocol for all active MCP servers, recovering from faults by restarting crashed servers on-demand.
- Tool call responses are routed back to the model, with output truncation applied to protect the context window.

### Key Classes and Functions

- `McpHub`: Manages server registries, client initialization, JSON-RPC message framing, and tool dispatching.
- `StdioTransport`: Manages subprocess execution, piping, asynchronous stdout/stderr reading, and platform-specific isolation settings.

### Data Flow Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Model["StrataModelEngine"] -->|"Requests Tool"| ExtTool["ExternalToolCall"]
    end

    subgraph CodeEntitySpace["Code Entity Space: serve/mcp.py"]
        McpHub[McpHub] -->|"manages"| StdioTransport[StdioTransport]
        McpHub -->|"dispatches"| HttpTransport[StreamableHttpTransport]
        StdioTransport -->|"spawns"| McpSubprocess[McpServerProcess]
    end

    subgraph OSExecutionSpace["OS Execution Space"]
        McpSubprocess -->|"winjob.contain"| WinJob[WindowsJobObject]
        McpSubprocess -->|"JSON-RPC"| ToolServer[ExternalToolServer]
    end

    ExtTool --> McpHub
```
*Diagram 1: MCP Client Hub Integration Flow*

Sources: `serve/server.py:11-12](), `serve/mcp.py:1-120]()

---

## Strata as an MCP Server — `tools/strata_mcp.py`

`tools/strata_mcp.py` acts as an MCP-compliant server allowing external AI assistants (such as Claude Code, VS Code, Cursor, and Codex) to control the Strata runtime lifecycle [tools/strata_mcp.py:1-20]().

### Scope and Toolset

The server implements JSON-RPC 2.0 over standard input and output using exclusively the Python standard library, enabling execution prior to virtual environment bootstrapping [tools/strata_mcp.py:7-11](). It exposes a fixed set of operational tools:

- `strata_status`: Reports current runtime state, memory consumption, active models, and log locations [tools/strata_mcp.py:10-15]().
- `strata_models`: Enumerates available model families, quants, download sizes, and hardware compatibility profiles [tools/strata_mcp.py:54-99]().
- `strata_install`: Orchestrates model installation using `setup.py` with parameter validation [tools/strata_mcp.py:12-16]().
- `strata_start`: Boots up the Strata server instance as a background process [tools/strata_mcp.py:12-16]().
- `strata_stop`: Unloads active models and terminates server processes [tools/strata_mcp.py:12-16]().
- `strata_logs`: Reads diagnostic output from setup, engine, and server logs [tools/strata_mcp.py:10-10]().
- `strata_benchmark`: Executes performance evaluation scripts [tools/strata_mcp.py:10-10]().
- `strata_connect_info`: Returns API endpoints and compatibility settings [tools/strata_mcp.py:10-10]().

### Interaction Flow Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Assistant["ExternalAIAssistant"] -->|"JSON-RPC over stdio"| McpServer[tools/strata_mcp.py]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        McpServer -->|"invokes"| InstallTool[Tools.strata_install]
        McpServer -->|"invokes"| StartTool[Tools.strata_start]
        McpServer -->|"invokes"| StopTool[Tools.strata_stop]
        InstallTool -->|"executes"| SetupPy[setup.py]
        StartTool -->|"spawns"| ServerPy[serve/server.py]
        StopTool -->|"signals HTTP API"| ServerPy
    end
```
*Diagram 2: MCP Server Assistant Tooling Flow*

Sources: `tools/strata_mcp.py:1-174](), `tools/test_strata_mcp.py:1-50]()

---

## Windows Process Control and Job Objects — `serve/winjob.py`

On Windows platforms, Strata implements process containment using Windows Job Objects to prevent orphaned subprocesses when parent control planes terminate unexpectedly.

### Implementation Details

- `contain(proc: subprocess.Popen)`: Associates a running subprocess handle with a Windows Job Object via `AssignProcessToJobObject` [serve/winjob.py:20-55]().
- `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`: Configures the job object to automatically terminate all assigned child processes when the parent handle is closed [serve/winjob.py:25-60]().
- `no_throttle()`: Opts out of background power management policies for performance consistency [serve/winjob.py:70-95]().

Sources: `serve/winjob.py:1-97](), `strata_control/winproc.py:1-80]()

---

## Harness Profiles and Integration Hubs

Strata integrates with third-party testing and agent harnesses via configuration profiles stored under `integrations/harness`. These profiles standardize prompt formatting, turn projections, and execution constraints across different orchestration frameworks.

Sources: `strata_cli/launch/runner.py:1-40](), `strata_cli/launch/app.py:1-50]()

---

# Page: Vision, Images and Multimodal Input

# Vision, Images and Multimodal Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DETAILS.md](docs/DETAILS.md)
- [docs/VRAM_ELASTIC.md](docs/VRAM_ELASTIC.md)
- [metal/include/metal_compat/ds4_vision_metal.h](metal/include/metal_compat/ds4_vision_metal.h)
- [metal/src/engine/ds4_vision_metal.cpp](metal/src/engine/ds4_vision_metal.cpp)
- [metal/src/engine/msl/ds4_vision.metal](metal/src/engine/msl/ds4_vision.metal)
- [metal/src/engine/msl/ds4_vision_mpp.metal](metal/src/engine/msl/ds4_vision_mpp.metal)
- [packaging/mac/build_dsv41_engine.sh](packaging/mac/build_dsv41_engine.sh)
- [serve/test_vision_elastic.py](serve/test_vision_elastic.py)
- [src/core/expert_cache.cpp](src/core/expert_cache.cpp)
- [src/dsv41/ds4_vision.cu](src/dsv41/ds4_vision.cu)
- [src/dsv41/ds4_vision.cuh](src/dsv41/ds4_vision.cuh)
- [strata_control/vision_reader.py](strata_control/vision_reader.py)
- [tests/terminal/test_dsv41_vision_reserve.py](tests/terminal/test_dsv41_vision_reserve.py)
- [third_party/antirez-ds4/LICENSE](third_party/antirez-ds4/LICENSE)
- [third_party/antirez-ds4/NOTICE.md](third_party/antirez-ds4/NOTICE.md)
- [tools/test_vision_reader.py](tools/test_vision_reader.py)

</details>



This page documents the vision, image processing, and multimodal input subsystem in Strata. It covers the implementation of the standalone vision encoder process (`tools/vision/strata_vision.cpp`), vision reader selection and token management (`strata_control/vision_reader.py`), elastic VRAM allocation and idle unloading (`serve/test_vision_elastic.py`), DeepSeek-V4.1 multimodal towers (`src/dsv41/ds4_vision.cu`, `metal/src/engine/ds4_vision_metal.cpp`), and localized `ds_pictures` asset workflows.

---

## 1. Vision Encoder Process (`tools/vision/strata_vision.cpp`)

The vision encoder is implemented as a standalone binary (`strata-vision`, with vendor variants like `strata-vision-hip` and `strata-vision-sycl`) that ingests image files and produces token embeddings consumable by multimodal LLMs.

### 1.1 Interface and Protocol

The encoder receives command-line flags pointing to vision projection GGUF files (`--mmproj`) and text models (`--model`), running backends via `--gpu` or thread counts via `--threads` [tools/vision/strata_vision.cpp:7-8](). Upon initialization, it emits a startup handshake on stdout:
```
READY <n_embd>
```
It processes line-oriented commands:
- `ENC <image_path> <output_path>`: Reads the image, computes patch representations, and writes binary embedding outputs, responding with `OK <n_tokens> <nx> <ny> <ms>` or `ERR <message>`.
- `QUIT`: Terminates the encoder subprocess cleanly.

### 1.2 Output Embedding Format (`SVE1`)

The output file uses the `SVE1` binary layout:
- **Header (`int32` array of 5 elements)**:
  1. Magic tag: `0x31455653` (`'SVE1'`)
  2. `n_tokens`: Total token count (flattened $nx \times ny$ spatial grid)
  3. `nx`: Token grid width
  4. `ny`: Token grid height
  5. `n_embd`: Text model embedding dimension
- **Payload (`float32` array)**:
  - Flattened embedding matrix of dimensions `[n_tokens][n_embd]`, arranged for 2D M-RoPE positional indexing by the inference engine.

Sources: `tools/vision/strata_vision.cpp:1-15` [tools/vision/strata_vision.cpp:1-15]()

---

## 2. Vision Reader Selection and Token Limits (`strata_control/vision_reader.py`)

Strata dynamically selects between CPU-based and GPU-accelerated vision readers depending on hardware capabilities and VRAM headroom.

### 2.1 Reader Discovery and Selection Logic

The module `strata_control/vision_reader.py` implements selection heuristics via `choose()` and `default_mode()` [strata_control/vision_reader.py:46-112]():
- **VRAM Thresholds**: Cards with less than `GPU_MIN_VRAM_GB` (23.5 GB) default to the CPU reader (`strata-vision`) to preserve expert cache VRAM, whereas cards with $\ge 23.5$ GB VRAM default to GPU readers (`strata-vision-hip`, `strata-vision-sycl`, or Metal-integrated `strata-vision`) [strata_control/vision_reader.py:33-38]().
- **Unified Memory (Macs)**: Apple Silicon devices use a single reader binary (`strata-vision`) with Metal built in, running on the GPU via `--gpu` unless explicitly requested otherwise, given that CPU fallback takes significantly longer due to lack of ARM BF16 vector kernels [strata_control/vision_reader.py:13-15,46-51]().
- **Automatic Fallback**: If a GPU reader fails to initialize (e.g. driver mismatch or insufficient VRAM), the server falls back to the CPU reader variant (`cpu_exe`) [strata_control/vision_reader.py:1-21]().

Sources: `strata_control/vision_reader.py:1-120` [strata_control/vision_reader.py:1-120]()

---

## 3. Elastic VRAM for Vision and Idle Unloading (`serve/test_vision_elastic.py`)

When running large mixture-of-experts models, reserving VRAM for vision encoders can constrain expert caching. Strata implements elastic VRAM management for vision components.

### 3.1 Elastic Allocation Lifecycle

- **On-Demand Startup**: The encoder starts when the first multimodal request arrives, freeing required VRAM in the expert cache beforehand [serve/test_vision_elastic.py:21-42]().
- **Idle Reclamation**: If no images are processed within a configurable timeout (`elastic_idle_s`, default 120 seconds), the encoder unloads automatically, returning its reserved VRAM (`elastic_mib`) back to the expert cache [serve/test_vision_elastic.py:72-86]().
- **Reserve Stacking**: Additional VRAM requests via `/v1/vram` stack cleanly on top of the encoder's VRAM allocation [serve/test_vision_elastic.py:87-96]().

```mermaid
graph TD
    Request["Incoming Multimodal Request"] --> CheckState{Encoder Running?}
    CheckState -- No --> FreeCache["Shrink Expert Cache VRAM"]
    FreeCache --> StartEncoder["Start Vision Encoder Subprocess"]
    CheckState -- Yes --> Encode["Process Image / Encode Patches"]
    StartEncoder --> Encode
    Encode --> IdleTimer["Start Idle Countdown Timer"]
    IdleTimer -- Timeout Exceeded --> UnloadEncoder["Unload Encoder & Release VRAM"]
    UnloadEncoder --> RestoreCache["Restore Expert Cache Capacity"]

    subgraph CodeEntitySpace
        FreeCache
        StartEncoder
        UnloadEncoder
        RestoreCache
    end

    subgraph NaturalLanguageSpace
        Request
        Encode
    end
```
Sources: `serve/test_vision_elastic.py:1-147` [serve/test_vision_elastic.py:1-147](), `docs/VRAM_ELASTIC.md` [docs/VRAM_ELASTIC.md:1-1]()

Sources: `serve/test_vision_elastic.py:1-147` [serve/test_vision_elastic.py:1-147]()

---

## 4. DeepSeek-V4.1 Vision Tower and Hardware Backends

DeepSeek-V4.1 incorporates a specialized native vision tower (`src/dsv41/ds4_vision.cu`, `metal/src/engine/ds4_vision_metal.cpp`) rather than external helper binaries [packaging/mac/build_dsv41_engine.sh:11-13]().

### 4.1 Architecture and Streaming Weight Buffer

- **Patch Embedding & Bi-directional Attention**: Ingests 14x14 RGB patches, applies patch embedding (`Linear 588 -> 1024`), and passes through 32 attention blocks with 2D rotary position embeddings (M-RoPE) on queries and keys [src/dsv41/ds4_vision.cuh:3-10]().
- **Host Streaming Buffer**: BF16 weights stream to the GPU in double-buffered slots (`slot_[2]`) block-by-block, reducing tower memory overhead to ~350 MB [src/dsv41/ds4_vision.cuh:11-12]().
- **Metal Backend Integration**: On Apple Silicon, `metal/src/engine/ds4_vision_metal.cpp` and MSL shaders (`metal/src/engine/msl/ds4_vision.metal`, `ds4_vision_mpp.metal`) execute the tower operations directly via Metal Performance Primitives (`matmul2d`) without separate encoder processes [metal/src/engine/ds4_vision_metal.cpp:1-10](), [metal/src/engine/msl/ds4_vision_mpp.metal:1-15]().
- **Reserve Adjustments**: Setup routines dynamically adjust per-card reserves (`--reserve-mib`) on discrete GPUs when vision is enabled to accommodate tower buffer allocations [tests/terminal/test_dsv41_vision_reserve.py:1-30]().

Sources: `src/dsv41/ds4_vision.cu:1-131` [src/dsv41/ds4_vision.cu:1-131](), `src/dsv41/ds4_vision.cuh:1-115` [src/dsv41/ds4_vision.cuh:1-114](), `metal/src/engine/ds4_vision_metal.cpp:1-158` [metal/src/engine/ds4_vision_metal.cpp:1-158](), `tests/terminal/test_dsv41_vision_reserve.py:1-44` [tests/terminal/test_dsv41_vision_reserve.py:1-43]()

---

## 5. `ds_pictures` and Image Generation Endpoints

Strata manages attached and generated visual assets through localized scratch folders:
- **`ds_pictures` Indexing**: Image assets supplied in chat sessions or generated via multimodal endpoints are indexed under model-specific scratch directories (`ds_pictures`), ensuring persistence across turn replays and agent Harness sessions.
- **API Endpoints**: Serving layers integrate image preprocessing hooks into OpenAI/Anthropic-compatible chat routes, translating incoming base64 data URIs or URLs into staged files processed by the active vision reader.

```mermaid
graph TD
    API["API Endpoint (/v1/chat/completions)"] --> Normalizer["Image URL / Base64 Extractor"]
    Normalizer --> Scratch["ds_pictures Local Scratch Directory"]
    Scratch --> Staging["Temporary PNG Staging File"]
    Staging --> Encoder["Vision Encoder (strata-vision / ds4_vision)"]
    Encoder --> Tokens["Multimodal Embedding Tokens"]
    Tokens --> Engine["Strata Inference Engine Session"]

    subgraph CodeEntitySpace
        API
        Scratch
        Staging
        Encoder
        Engine
    end

    subgraph NaturalLanguageSpace
        Normalizer
        Tokens
    end
```
Sources: `tools/vision/strata_vision.cpp:1-25` [tools/vision/strata_vision.cpp:1-25](), `serve/test_vision_elastic.py:21-62` [serve/test_vision_elastic.py:21-62]()

Sources: `tools/vision/strata_vision.cpp:1-25` [tools/vision/strata_vision.cpp:1-25]()

---

## Sources

- `docs/DETAILS.md:1-1616` [docs/DETAILS.md:1-1615]()
- `packaging/mac/build_dsv41_engine.sh:1-78` [packaging/mac/build_dsv41_engine.sh:1-77]()
- `tests/terminal/test_dsv41_vision_reserve.py:1-44` [tests/terminal/test_dsv41_vision_reserve.py:1-43]()
- `metal/src/engine/ds4_vision_metal.cpp:1-358` [metal/src/engine/ds4_vision_metal.cpp:1-357]()
- `src/dsv41/ds4_vision.cu:1-679` [src/dsv41/ds4_vision.cu:1-678]()
- `serve/test_vision_elastic.py:1-308` [serve/test_vision_elastic.py:1-307]()
- `third_party/antirez-ds4/NOTICE.md:1-15` [third_party/antirez-ds4/NOTICE.md:1-14]()
- `metal/src/engine/msl/ds4_vision.metal:1-314` [metal/src/engine/msl/ds4_vision.metal:1-313]()
- `src/dsv41/ds4_vision.cuh:1-115` [src/dsv41/ds4_vision.cuh:1-114]()
- `strata_control/vision_reader.py:1-174` [strata_control/vision_reader.py:1-173]()
- `metal/src/engine/msl/ds4_vision_mpp.metal:1-60` [metal/src/engine/msl/ds4_vision_mpp.metal:1-59]()

---

# Page: Qwen Core Runtime Engine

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

# Page: Session and Layer Execution

# Session and Layer Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/arch_defaults.hpp](include/strata/core/arch_defaults.hpp)
- [include/strata/core/bw_dense_defaults.hpp](include/strata/core/bw_dense_defaults.hpp)
- [include/strata/core/dispatch_stats.hpp](include/strata/core/dispatch_stats.hpp)
- [include/strata/core/gfx12_extra.hpp](include/strata/core/gfx12_extra.hpp)
- [include/strata/core/native_head.hpp](include/strata/core/native_head.hpp)
- [include/strata/core/spill_gate.hpp](include/strata/core/spill_gate.hpp)
- [include/strata/core/verify.hpp](include/strata/core/verify.hpp)
- [include/strata/kernels/pdl.hpp](include/strata/kernels/pdl.hpp)
- [include/strata/kernels/verify_kernels.hpp](include/strata/kernels/verify_kernels.hpp)
- [include/strata/kernels/window_limits.hpp](include/strata/kernels/window_limits.hpp)
- [src/core/arch_defaults.cpp](src/core/arch_defaults.cpp)
- [src/core/arch_defaults_test.cpp](src/core/arch_defaults_test.cpp)
- [src/core/gfx12_extra_test.cpp](src/core/gfx12_extra_test.cpp)
- [src/core/layer.cpp](src/core/layer.cpp)
- [src/core/native_head.cpp](src/core/native_head.cpp)
- [src/core/verify.cpp](src/core/verify.cpp)
- [src/core/window_limits_test.cpp](src/core/window_limits_test.cpp)
- [src/kernels/cuda/native_bf16.cu](src/kernels/cuda/native_bf16.cu)
- [src/kernels/cuda/native_mmvq.cu](src/kernels/cuda/native_mmvq.cu)
- [src/kernels/cuda/verify_kernels.cu](src/kernels/cuda/verify_kernels.cu)
- [strata_control/vram_fit.py](strata_control/vram_fit.py)
- [tests/terminal/test_vram_fit.py](tests/terminal/test_vram_fit.py)

</details>



## Overview and Scope

This page describes the core runtime engine components responsible for orchestrating model inference token-by-token, including session state management, layered execution of transformer operations (`session.cpp`, `layer.cpp`), native projection execution paths (`native_dense`, `native_head`), weight layout management (`weights.cpp`), multi-token prediction (`mtp.cpp`), speculative verification windows and GPU graph capture (`verify.cpp`), as well as architecture default dispatching (`arch_defaults.cpp`, `nv_defaults`), the CPU thread pool, and pool planning subsystem (`pool.cpp`, `pool_plan`).

Sources: `[src/core/session.cpp:1-144]`, `[src/core/layer.cpp:1-102]`, `[src/core/arch_defaults.cpp:1-100]`, `[include/strata/core/arch_defaults.hpp:1-79]`, `[src/core/verify.cpp:1-150]`

---

## Session Orchestration and State Management

The session acts as the top-level orchestrator managing per-query state across tokens and transformer layers. It coordinates stepwise execution while maintaining residual activations, KV caches, recurrent states, and position-length encodings.

### `SessionState`

The central `SessionState` structure encapsulates all buffers and states required for token decoding:
- **Residual Stream (`R`)**: Contiguous device memory array representing GDN residual states for tokens in flight, accessed and updated by transformer layers.
- **QSA and GDN Layer States**: Caches maintaining KV pairs, indexer info for QSA layers, and convolution/recurrent states for GDN layers.
- **MoE and Block Buffers**: Temporary allocation structures (`MoEBuffers`, `BlockBuffers`) for expert routing and activation dispatch.
- **Layer Partitioning**: Ranges (`layer_lo`, `layer_hi`) supporting multi-GPU inference splits and layer ordering vectors (`qsa_ord0`, `gdn_ord0`).
- **Doorbell Pointer**: Coordinates host-CPU expert pool execution concurrently with GPU tasks.

### Token Execution Loop

The CPU-hosted decode loop sequentially invokes per-layer block execution routines:
1. The host calls session token handlers (`session_token()`).
2. Each layer executes via block dispatch primitives that coordinate kernels and memory buffers.
3. Concurrently, the host monitors the doorbell mechanism, triggering the CPU expert pool to compute routed experts for routing misses.

```mermaid
graph TD
    subgraph "HostControlSpace"
      A["session_token()"] --> B["LayerLoop"]
      B --> C["block_layer()"]
      C --> D["DoorbellRing()"]
    end
    subgraph "DeviceComputeSpace"
      D --> E["gdn_layer / qsa_layer (kernels)"]
      E --> F["MoERouter / NativeMoE Expert Kernels"]
      F --> G["Residual Activation Update"]
    end
    G --> B
```

*Figure 1: Session and Layer Execution Flow bridging Host Control Space to Device Compute Space*

Sources: `[src/core/session.cpp:1-144]`, `[src/kernels/cpu/pool.hpp:1-28]`

---

## Layer Composition and Buffer Management

Individual transformer layers are composed in `layer.cpp` by stitching together GDN, QSA, routing, and expert kernels under strict arithmetic ordering and quantization constraints.

### GDN Layer Execution and Planes

The Gated Dynamic Network mixer layer fuses FFN with gated recurrence:
1. **QKV Projection**: Computes query, key, and value projections as a fused matrix multiply (`wqkv @ x`).
2. **Convolution and SiLU**: Applies convolution over QKV output followed by SiLU activation.
3. **Normalization**: RMS normalization selectively applied to Q and K.
4. **Gating and Recurrence**: Scaling via sigmoid/softplus gates and recurrent integration.

Tensor quantization planes are verified via `plane_ptrs()` and `sform_of()` to guarantee that code, scale, and offset byte layouts match expected GGUF/manifest specs:

```cpp
bool plane_ptrs(const WeightRef& r, const std::string& name, Planes& out, std::string& err) {
    if (r.code_bits != 2 && r.code_bits != 4 && r.code_bits != 8) { ... }
    const uint64_t end = r.codes_bytes + r.scales_bytes + r.offset_bytes;
    ...
}
```

Sources: `[src/core/layer.cpp:1-102]`

---

## Native Projection Adapters (`native_dense`, `native_head`)

For performance-critical projections, Strata uploads GGUF weight blocks directly into device memory via native adapters.

### `NativeDense` and Memory Granulation

`NativeDense` loads projection matrices as native GGUF blocks. To prevent driver-level fragmentation overhead from small allocations, memory sizing uses granule-based allocation (`alloc_bytes()`):

```cpp
constexpr uint64_t kAllocGranule = 2ull << 20;
constexpr uint64_t kSmallAlloc = 1ull << 20;
uint64_t alloc_bytes(uint64_t bytes) {
    return bytes < kSmallAlloc ? bytes : (bytes + kAllocGranule - 1) / kAllocGranule * kAllocGranule;
}
```

It also supports hyper-connection Q8 quantization (`hc_q8_env()`, `q8_0_of_bf16()`) for RDNA4/Strix Halo platforms to accelerate decode projections.

### `NativeHead`

Implements native output head projections using multi-column `native_mmvq` kernels supporting Q5_K and IQ4_XS formats for efficient logit generation. When running low on VRAM, `NativeHead` can fall back to mapped pinned host memory via `cudaHostAlloc` (`STRATA_HEAD_HOST=1`), allowing execution to proceed over PCIe where device memory is exhausted `[src/core/native_head.cpp:61-84]()`.

Sources: `[src/core/native_dense.cpp:1-141]`, `[src/core/native_head.cpp:31-115]`, `[src/kernels/cuda/native_mmvq.cu:1-184]`

---

## Architecture Defaults and Environment Dispatch (`arch_defaults`, `nv_defaults`)

Strata dispatches architecture-specific optimization flags and environment configurations via `arch_default_env()` and associated functions in `arch_defaults.cpp` and `include/strata/core/arch_defaults.hpp`.

- **Per-Architecture Tables**: Different GPU architectures (e.g., AMD RDNA3.5 `gfx1151`, RDNA4 `gfx1200/gfx1201`) receive specific bit-exact or performance-tuning flags `[src/core/arch_defaults.cpp:15-62]()`. For example, `gfx1151` enables switches like `STRATA_GDN_HEAD`, `STRATA_Q8_PACKED`, and `STRATA_SH_STREAM` conditionally based on the operating system and platform constraints `[src/core/arch_defaults.cpp:67-98]()`.
- **Integrated GPU and Parallel Stacks**: Handlers such as `igpu_default_env()` and `parallel_default_env()` configure multi-slot processing stacks and architectural overrides for integrated devices (like Strix Halo or Radeon 780M) `[include/strata/core/arch_defaults.hpp:58-71]()`.

Sources: `[src/core/arch_defaults.cpp:1-116]`, `[include/strata/core/arch_defaults.hpp:1-79]`, `[src/core/arch_defaults_test.cpp:1-130]`

---

## CPU Thread Pool and Pool Planning (`pool.cpp`, `pool_plan`)

The CPU expert pool (`pool.cpp`) dispatches and computes routed experts on host cores concurrently with GPU execution.

### Worker Management and Affinity

- **Logical Topology**: `logical_cpu_layout()` scans system cores and packages (via Win32 `GetLogicalProcessorInformationEx` or Linux sysfs) to map thread affinity correctly.
- **Experimental UMWAIT (`umwait_cycles`)**: On supported x86 systems (WAITPKG), parked workers wait in light C0.1/C0.2 power states on epoch cache lines instead of active spinning, returning power budget to the GPU.
- **Quota Awareness**: `fill_plan_fields()` checks container CPU quotas and active processor counts to size worker pools.

```mermaid
graph TD
    subgraph "HostPoolSpace"
      A["logical_cpu_layout()"] --> B["fill_plan_fields()"]
      B --> C["SpawnWorkerThreads()"]
      C --> D["ParkedWait (umwait_cycles / Spin)"]
    end
    subgraph "ExecutionSpace"
      D --> E["DoorbellTrigger"]
      E --> F["ComputeCpuExperts()"]
    end
```

*Figure 2: CPU Thread Pool Topology and Worker Lifecycle*

Sources: `[src/kernels/cpu/pool.cpp:1-156]`

---

## Multi-Token Prediction (`MtpDrafter`)

`MtpDrafter` executes multi-token prediction drafts on the GPU to accelerate speculative decoding.

- **Initialization (`load`)**: Parses dense manifests, allocates memory for up to `max_t` draft tokens.
- **Prefill and Drafting**: Initializes draft windows via prompt encoding, then runs batched expert/dense passes (`draft_first()`, `draft()`) using CUDA streams and captured graphs to minimize launch overhead.

Sources: `[include/strata/core/mtp.hpp:1-107]`, `[src/core/mtp.cpp:1-174]`

---

## Speculative Verification Window and GPU Graph Capture (`Verifier`)

The **Verifier** executes $T$ tokens simultaneously in a captured CUDA graph across all model layers, maintaining bit-for-bit exactness with greedy decode.

- **Graph Capture**: `init()` captures the entire multi-layer inference pass into a reusable CUDA graph `[include/strata/core/verify.hpp:102-109]()`.
- **Execution & CPU Integration**: `run()` executes the verification window, invoking the CPU expert pool callback (`PoolMultiFn`) for missing experts `[include/strata/core/verify.hpp:106-107]()`.
- **Hardware-Specific Defaults**: Integrates with performance switches (`sm120_series.hpp`) to optimize throughput on Blackwell and other architectures.

```mermaid
graph TD
    A["Verifier::init()"] --> B["CaptureCudaGraph()"]
    B --> C["Verifier::run()"]
    C --> D["ProcessTokensThroughAllLayers()"]
    D --> E["InvokeCpuExpertPool(PoolMultiFn)"]
    E --> F["ComputePerTokenArgmaxes()"]
    F --> G["Verifier::commit()"]
    G --> H["AdvanceRecurrentIndicesAndPLEState()"]
```

*Figure 3: Verifier Workflow and GPU Graph Capture*

Sources: `[include/strata/core/verify.hpp:1-116]`, `[src/core/verify.cpp:1-150]`, `[src/core/arch_defaults_test.cpp:1-130]`

---

# Summary Diagram

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
      NL_Session["Session Orchestration"] --> NL_Layers["Layer & Native Projections"]
      NL_Layers --> NL_Arch["Arch & NV Defaults Dispatch"]
      NL_Layers --> NL_Pool["CPU Expert Pool & Thread Plan"]
      NL_Layers --> NL_Verify["Speculative Verification & Graph Capture"]
    end

    subgraph "CodeEntitySpace"
      CE_Session["strata::core::SessionState\n(src/core/session.cpp)"] --> CE_Layer["strata::core::Layer\n(src/core/layer.cpp)"]
      CE_Layer --> CE_Dense["NativeDense / NativeHead\n(src/core/native_dense.cpp)"]
      CE_Layer --> CE_Arch["arch_default_env\n(src/core/arch_defaults.cpp)"]
      CE_Layer --> CE_Pool["CpuPool Workers\n(src/kernels/cpu/pool.cpp)"]
      CE_Layer --> CE_Verifier["Verifier Graph Capture\n(src/core/verify.cpp)"]
    end

    NL_Session --> CE_Session
    NL_Layers --> CE_Layer
    NL_Arch --> CE_Arch
    NL_Pool --> CE_Pool
    NL_Verify --> CE_Verifier
```

*Figure 4: Bridge from Natural Language Concepts to Code Entities*

Sources: `[src/core/session.cpp:1-144]`, `[src/core/layer.cpp:1-102]`, `[src/core/arch_defaults.cpp:1-100]`, `[src/kernels/cpu/pool.cpp:1-156]`, `[src/core/verify.cpp:1-150]`

---

# References

- `session.cpp`: Session orchestration and state management.
- `layer.cpp`: Layer composition, GDN mixer, and plane validation (`plane_ptrs`).
- `native_dense.cpp`: Native dense projection adapter and memory granulation (`alloc_bytes`).
- `native_head.cpp`: Output head with VRAM and host memory fallback paths.
- `arch_defaults.cpp`: Per-architecture default environment tables and tuning dispatch.
- `pool.cpp`: CPU expert thread pool, affinity topology, and `umwait` mechanisms.
- `verify.cpp`: Speculative verification window and CUDA graph capture.

---

# End of 5.1 Session and Layer Execution

---

# Page: Expert Cache and Streaming

# Expert Cache and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VRAM_ELASTIC.md](docs/VRAM_ELASTIC.md)
- [include/strata/core/expert_source.hpp](include/strata/core/expert_source.hpp)
- [include/strata/core/ple_residency.hpp](include/strata/core/ple_residency.hpp)
- [include/strata/kernels/ngram.hpp](include/strata/kernels/ngram.hpp)
- [serve/test_vision_elastic.py](serve/test_vision_elastic.py)
- [src/core/expert_cache.cpp](src/core/expert_cache.cpp)
- [src/core/expert_source.cpp](src/core/expert_source.cpp)
- [src/core/ple_residency_test.cpp](src/core/ple_residency_test.cpp)
- [src/dsv41/ds4_vision.cuh](src/dsv41/ds4_vision.cuh)
- [src/kernels/ngram.cpp](src/kernels/ngram.cpp)
- [strata_control/vision_reader.py](strata_control/vision_reader.py)
- [tests/core/file_expert_source_test.cpp](tests/core/file_expert_source_test.cpp)
- [tools/test_vision_reader.py](tools/test_vision_reader.py)

</details>



This page details the technical implementation of Strata's expert cache and streaming subsystem, which manages the tiered placement and retrieval of Mixture of Experts (MoE) weights across GPU VRAM, host RAM, pinned arenas, and secondary storage.

---

## 1. Expert Profiling, Static Residency Plans, and Adaptive Learning

To avoid dynamic cache eviction latency during token generation, Strata loads precomputed static residency profiles that map routing frequencies to specific VRAM slots.

### Profile Storage and Parsing
Profiles are stored in binary format (`expert-profile.bin`), starting with the magic header `STRP`, version numbers, layer/expert counts, and ranked pairs ordered by descending routing frequency. The function `read_expert_profile` parses this binary structure and initializes the residency plan.

```cpp
bool read_expert_profile(const std::string& path, int64_t n_layers, int64_t n_expert,
                         std::vector<std::pair<int32_t, int32_t>>& ranked, int64_t& slots, std::string& err);
```
[include/strata/core/expert_cache.hpp:54-55]()

### Adaptive Profiles
The runtime can update rankings using learned routing heat maps combined with prior residency data via `rank_learned_profile`, persisting updated states across sessions using atomic file swaps [include/strata/core/expert_cache.hpp:63-66](), [include/strata/core/expert_cache.hpp:71-73]().

Diagram: Profile Pipeline Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space: Profile Pipeline"
        PR["Static Routing Frequencies"] --> PF["tools/make_profile.py"]
        PF --> EP["expert-profile.bin"]
        EP --> RP["read_expert_profile()"]
        RP --> RL["rank_learned_profile()"]
    end
    subgraph "Code Entity Space"
        EP --> FN_read["read_expert_profile()"]
        RP --> FN_rank["rank_learned_profile()"]
        RL --> FN_write["write_expert_profile()"]
    end
```
Sources:  
- `include/strata/core/expert_cache.hpp:42-73`  
- `src/core/expert_cache.cpp:72-149`  

---

## 2. VRAM Slot Allocation, Partitioning, and Device Memory Bounds (`ExpertCache`)

`ExpertCache` manages VRAM-resident expert slots and resolves lookup requests.

### Partitioning and Residency
To prevent early layers from monopolizing VRAM slots, slots are partitioned evenly per layer within `[l * q, (l + 1) * q)` where `q = slots / n_layers`. Unmapped or missing experts return `kNotResident = -1` [include/strata/core/expert_cache.hpp:38](). Device memory availability checks integrate UMA memory counters via `device_free_bytes()` [include/strata/core/expert_cache.hpp:81](), [src/core/expert_cache.cpp:98-137](). Additionally, with `"vram_elastic": true` configured via `--vram-elastic`, the expert cache can dynamically resize segments using CUDA Virtual Memory Management (`cuMem*`) to accommodate external processes or vision encoders without dropping model state [docs/VRAM_ELASTIC.md:1-21]().

Sources:  
- `include/strata/core/expert_cache.hpp:35-99`  
- `src/core/expert_cache.cpp:98-150`  
- `docs/VRAM_ELASTIC.md:1-35`

---

## 3. Expert Source Adapter and Dispatch Contract (`ExpertSource`)

The `ExpertSource` interface bridges model weight delivery to the execution loop [include/strata/core/expert_source.hpp:1-15]().

### Contract Rules
1. **Constant Pinned Buffer (`x_f`)**: The normed activation buffer address remains invariant across layers; layer-specific quantization must be computed per pass rather than cached by pointer [include/strata/core/expert_source.hpp:11-14]().
2. **Router Weight Exclusion**: The pool does not apply routing weights; weights are combined on-device by `moe_combine` [include/strata/core/expert_source.hpp:15-18]().
3. **Fixed Geometry**: Dimension mismatches are strictly refused rather than mis-indexed [include/strata/core/expert_source.hpp:18-21]().

Sources:  
- `include/strata/core/expert_source.hpp:1-1357`  
- `src/core/expert_source.cpp:1-50`  

---

## 4. Pinned Host Arenas, Page Backing, and NUMA Placement (`PinnedArena`)

`PinnedArena` allocates page-locked host memory to sustain high-bandwidth PCIe DMA transfers [include/strata/core/pinned.hpp:1-14]().

### Page Backing and NUMA
Arenas attempt allocation via large pages (2 MiB huge pages or Windows large pages), falling back to 4 KiB pages if privileges or resources are constrained [src/core/pinned.cu:88-148](). On multi-socket NUMA systems, available memory is bounded per node via `numa_pin_free` to prevent driver exhaustion on isolated sockets [include/strata/core/expert_source.hpp:113-118]().

Diagram: Pinned Memory Strategy Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space: Pinned Memory Strategy"
        PA["PinnedArena Allocation"] --> LP["Large Pages (2MB / Hugepages)"]
        PA --> NP["Normal Pages (4KB Fallback)"]
        PA --> NM["NUMA Node Free Check"]
        LP --> REG["CUDA Driver Register"]
        NP --> REG
    end
    subgraph "Code Entity Space"
        PA --> FN_res["reserve()"]
        NM --> FN_numa["numa_pin_free()"]
        REG --> FN_pin["register_slices()"]
    end
```
Sources:  
- `include/strata/core/pinned.hpp:25-99`  
- `src/core/pinned.cu:1-160`  
- `include/strata/core/expert_source.hpp:113-118`  

---

## 5. Foresight Swap, Router Lookahead, and Streaming

Foresight lookahead mechanisms (`foresight_swap.hpp`) inspect token routing trajectories in advance to pre-stage expert blobs before execution reaches target layers, hiding transfer latency across pipeline boundaries.

Sources:  
- `src/core/expert_source.cpp:4`  
- `include/strata/core/foresight_swap.hpp`  

---

## 6. Direct File I/O, DMA Batching, and Host Memory Limits

### Direct File I/O and Batching
Large secondary files bypass OS page caches using direct IO (`O_DIRECT` on Linux, `FILE_FLAG_NO_BUFFERING` on Windows) [src/core/expert_source.cpp:58-63](). Individual weight transfers are grouped into DMA batch descriptors to saturate PCIe bus bandwidth [include/strata/core/dma_batch.hpp]().

### Host Memory Limits and Cgroups
The subsystem enforces safety bounds on host memory consumption by parsing cgroup-v2 limits and `/proc/meminfo` via `cgroup_available_bytes` and `clamp_resident_budget` [include/strata/core/expert_source.hpp:63-111](), [src/core/expert_source.cpp:78-101](). Additionally, residency checks evaluate whether memory allows caching structures like PLE tables via `ple_resident_admit` and computes verdicts on whether to fall back to memory-mapped experts under memory pressure via `arena_ram_verdict` [include/strata/core/ple_residency.hpp:23-63]().

Sources:  
- `include/strata/core/expert_source.hpp:57-112`  
- `src/core/expert_source.cpp:78-125`  
- `include/strata/core/dma_batch.hpp`
- `include/strata/core/ple_residency.hpp:11-64`

---

# Page: Device, Memory and CUDA Graphs

# Device, Memory and CUDA Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/native_head.hpp](include/strata/core/native_head.hpp)
- [include/strata/core/pinned.hpp](include/strata/core/pinned.hpp)
- [include/strata/core/spill_gate.hpp](include/strata/core/spill_gate.hpp)
- [serve/replicas.py](serve/replicas.py)
- [serve/test_replicas.py](serve/test_replicas.py)
- [src/core/layer.cpp](src/core/layer.cpp)
- [src/core/native_head.cpp](src/core/native_head.cpp)
- [src/core/pinned.cu](src/core/pinned.cu)
- [src/core/pinned_alias_test.cpp](src/core/pinned_alias_test.cpp)
- [src/core/pinned_shared_win_test.cpp](src/core/pinned_shared_win_test.cpp)
- [strata_control/replica_profile.py](strata_control/replica_profile.py)
- [strata_control/vram_fit.py](strata_control/vram_fit.py)
- [tests/terminal/test_replica_profile.py](tests/terminal/test_replica_profile.py)
- [tests/terminal/test_vram_fit.py](tests/terminal/test_vram_fit.py)
- [tools/check_cuda_spills.py](tools/check_cuda_spills.py)

</details>



This page covers the core platform, hardware interaction, memory management, and CUDA graph execution layers of Strata. Specifically, it details the VRAM bump-allocation strategy (`DeviceArena`), hardware diagnostics (`device.cu`, `device_main`), host-side page-locked memory and streaming (`pinned.cu`, `PinnedArena`), OS-level residency locking (`lock_resident`), memory guards and host limits (`conversation_memory.hpp`, `memory_guard_test.cpp`), the spill gate (`spill_gate.hpp`), unbuffered direct file I/O for SSD-backed components (`DirectFile`), elastic VRAM via Virtual Memory Management (`vmm.cpp`), capture-replay overhead reduction via `GraphRegistry` and `CapturedGraph` (`graph.cpp`), and binary verification of CUDA register spills (`check_cuda_spills.py`).

Sources:
- `include/strata/core/device.hpp` [include/strata/core/device.hpp:1-71]()
- `src/core/device.cu` [src/core/device.cu:1-105]()
- `include/strata/core/pinned.hpp` [include/strata/core/pinned.hpp:1-95]()
- `src/core/pinned.cu` [src/core/pinned.cu:1-160]()
- `include/strata/core/graph.hpp` [include/strata/core/graph.hpp:1-117]()
- `include/strata/platform/direct_file.hpp` [include/strata/platform/direct_file.hpp:1-59]()
- `include/strata/platform/memory.hpp` [include/strata/platform/memory.hpp:1-80]()
- `include/strata/core/vmm.hpp` [include/strata/core/vmm.hpp:1-76]()
- `src/core/vmm.cpp` [src/core/vmm.cpp:1-170]()
- `include/strata/core/spill_gate.hpp` [include/strata/core/spill_gate.hpp:1-16]()
- `src/core/native_head.cpp` [src/core/native_head.cpp:61-84]()
- `tools/check_cuda_spills.py` [tools/check_cuda_spills.py:1-46]()

---

## Device Arena, VRAM Budgeting and Diagnostics

The VRAM budget is a binding constraint of the runtime architecture, dividing space between the KV cache and expert caches while leaving expert weights in DRAM [include/strata/core/device.hpp:8-11](). To eliminate fragmentation and unexpected allocation failures during inference, `DeviceArena` performs a single allocation per planner region at startup with bump sub-allocation below it and no individual frees [include/strata/core/device.hpp:3-6]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VRAMBudgetConstraint["VRAM Budget Constraint"] --> SingleAllocation["Single Allocation"]
        SingleAllocation --> BumpSubAllocation["Bump Sub-Allocation"]
    end
    subgraph "CodeEntitySpace"
        DeviceArena["strata::core::DeviceArena"] --> AllocBytes["alloc_bytes()"]
        DeviceArena --> BasePtr["base_ptr"]
        DeviceArena --> PoisonNaN["poison_nan()"]
    end
    VRAMBudgetConstraint -.-> DeviceArena
```
Sources: 
- `include/strata/core/device.hpp` [include/strata/core/device.hpp:1-71]()
- `src/core/device.cu` [src/core/device.cu:1-105]()

The `DeviceInfo` struct queries hardware attributes via `device_info()` to ensure compatibility with target architectures, throwing a `CudaError` if constraints are violated [include/strata/core/device.hpp:21-43](). Debug builds can optionally initialize allocations with a NaN-ish pattern via `poison_kernel` in `src/core/device.cu` to catch uninitialized memory reads deterministically [include/strata/core/device.hpp:45-48](), [src/core/device.cu:22-25]().

On Windows HIP builds, `device.cu` and `include/strata/hip_compat/cuda_runtime.h` override `cudaMemGetInfo` with `strata::hip_compat::mem_get_info` to query the Windows video memory budget via DXGI (`IDXGIAdapter3`) [src/core/device.cu:88-169](), [include/strata/hip_compat/cuda_runtime.h:86-93](). This prevents WDDM from overfilling the GPU when desktop usage is unaccounted for by raw ROCclr figures.

| Class / Function | Role | File Location |
| :--- | :--- | :--- |
| `DeviceInfo` | Stores GPU metadata (`ordinal`, `name`, compute capability, byte capacity) | `include/strata/core/device.hpp:21-29` |
| `device_info()` | Queries current CUDA device parameters | `include/strata/core/device.hpp:34` |
| `CudaError` | Exception wrapper for CUDA error codes | `include/strata/core/device.hpp:36-43` |
| `DeviceArena` | Single-allocation bump allocator with alignment and poison modes | `include/strata/core/device.hpp:48-69` |
| `poison_kernel` | CUDA kernel initializing memory with NaN pattern for debugging | `src/core/device.cu:22-25` |
| `mem_get_info()` | Windows/HIP adapter memory budget correction via DXGI | `src/core/device.cu:141-169` |

Sources:
- `include/strata/core/device.hpp` [include/strata/core/device.hpp:1-71]()
- `src/core/device.cu` [src/core/device.cu:1-171]()
- `include/strata/hip_compat/cuda_runtime.h` [include/strata/hip_compat/cuda_runtime.h:85-96]()

---

## Host Memory and Pinned Arenas

Because expert weights cannot all fit into consumer VRAM, they reside in host memory inside `PinnedArena` and are streamed dynamically [include/strata/core/pinned.hpp:7-8]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HostMemoryArena["Host Memory Arena"] --> PageLocking["Page Locking"]
        PageLocking --> LargePagesVsNormalPages["Large Pages vs Normal Pages"]
    end
    subgraph "CodeEntitySpace"
        PinnedArena["strata::core::PinnedArena"] --> PageBacking["PageBacking"]
        PinnedArena --> LoadExperts["load_experts()"]
        PinnedArena --> StreamBandwidth["stream_bandwidth"]
    end
    HostMemoryArena -.-> PinnedArena
```
Sources: 
- `include/strata/core/pinned.hpp` [include/strata/core/pinned.hpp:1-96]()
- `src/core/pinned.cu` [src/core/pinned.cu:1-160]()

`PinnedArena` attempts to secure large pages (2 MB chunks via `MAP_HUGETLB` on Linux or `VirtualAlloc(MEM_LARGE_PAGES)` on Windows) to minimize Translation Lookaside Buffer (TLB) misses across expert weight blocks [include/strata/core/pinned.hpp:8-14](). If large pages are unavailable due to privilege limitations, it falls back to normal pages or slice-based registration [include/strata/core/pinned.hpp:11-36]().

`PinnedArena` also supports shared-file backing on Linux, where a file-backed `MAP_SHARED` mapping is used instead of anonymous memory, and named section mappings via `CreateFileMappingW` on Windows [src/core/pinned.cu:44-51](), [src/core/pinned.cu:146-172](). Parallel loading of expert blobs is implemented via `load_experts` and `load_experts_ranges` [include/strata/core/pinned.hpp:101-104](). FNV-1a checksums (`fnv1a64`) validate integrity per layer [include/strata/core/pinned.hpp:79]().

Sources:
- `include/strata/core/pinned.hpp` [include/strata/core/pinned.hpp:1-107]()
- `src/core/pinned.cu` [src/core/pinned.cu:1-160]()

---

## Platform Memory, Spill Gate, and Host Limits

To prevent the host operating system from trimming large allocations under memory pressure, `lock_resident` explicitly pins physical host memory regions into the working set [include/strata/platform/memory.hpp:1-6](). This uses `VirtualLock` on Windows and `mlock` on Linux [src/platform/memory.cpp:23-60]().

Additionally, memory guards (`conversation_memory.hpp`, `memory_guard_test.cpp`) sample available host memory, cgroup limits (`/proc/meminfo`, `/proc/self/cgroup`, `/sys/fs/cgroup`), and operator-defined host limits to ensure the engine gracefully bounds its caches without triggering OOM killers [tests/core/memory_guard_test.cpp:1-135](). The `sample_host_memory` function in `src/core/conversation_memory.cpp` reads `/proc/meminfo` for `MemAvailable` and parses cgroup v1/v2 limits from `memory.max`, `memory.high`, and `memory.current` files, while factoring in reclaimable file cache pages (`reclaimable_cache`) [src/core/conversation_memory.cpp:31-146]() [tests/core/memory_guard_test.cpp:62-135]().

### The Spill Gate
The spill gate mechanism (`include/strata/core/spill_gate.hpp`) determines which components may be offloaded from VRAM to host memory under memory pressure [include/strata/core/spill_gate.hpp:2-5](). Offloading is restricted to discrete GPUs because their VRAM represents a distinct budget separated by PCIe lanes [include/strata/core/spill_gate.hpp:3-4](). On unified-memory or integrated hardware (such as Apple Silicon or Strix Halo APUs), VRAM and host RAM share a single pool, meaning offloading yields no resource gain [include/strata/core/spill_gate.hpp:4-5]().

```cpp
inline constexpr bool spill_allowed(bool metal_build, bool integrated_gpu) { 
    return !metal_build && !integrated_gpu; 
}
```
[include/strata/core/spill_gate.hpp:14-14]()

When an inference start is short of VRAM, components like `NativeHead` can spill their weight tensors into mapped pinned host memory via `to_host()` [src/core/native_head.cpp:61-84]().

Sources:
- `include/strata/platform/memory.hpp` [include/strata/platform/memory.hpp:1-80]()
- `src/platform/memory.cpp` [src/platform/memory.cpp:23-103]()
- `include/strata/core/conversation_memory.hpp` [include/strata/core/conversation_memory.hpp:1-50]()
- `src/core/conversation_memory.cpp` [src/core/conversation_memory.cpp:31-146]()
- `tests/core/memory_guard_test.cpp` [tests/core/memory_guard_test.cpp:1-135]()
- `include/strata/core/spill_gate.hpp` [include/strata/core/spill_gate.hpp:1-16]()
- `src/core/native_head.cpp` [src/core/native_head.cpp:61-84]()

---

## Virtual Memory Management (VMM) Elastic VRAM

For KV cache growth (`--kv-grow`), Strata utilizes CUDA Virtual Memory Management (`cuMemAddressReserve`, `cuMemCreate`, `cuMemMap`) where available [src/core/vmm.cpp:12-67](). On ROCm 6+ HIP builds, elastic ranges are similarly established via `hipMemAddressReserve` / `hipMemCreate` / `hipMemMap` [src/core/vmm.cpp:155-191]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ElasticVRAMRequest["Elastic VRAM Request"] --> AddressReservation["Address Reservation"]
        AddressReservation --> ChunkMapping2MiB["Chunk Mapping (2 MiB)"]
    end
    subgraph "CodeEntitySpace"
        VmmRange["strata::core::VmmRange"] --> Reserve["reserve()"]
        VmmRange --> MapRange["map_range()"]
        VmmRange --> VmmChunkNew["vmm_chunk_new()"]
    end
    ElasticVRAMRequest -.-> VmmRange
```
Sources:
- `include/strata/core/vmm.hpp` [include/strata/core/vmm.hpp:1-76]()
- `src/core/vmm.cpp` [src/core/vmm.cpp:1-191]()

`VmmRange` reserves a virtual address range once without immediately committing physical memory [include/strata/core/vmm.hpp:23-32](). Physical memory is mapped and unmapped dynamically in chunks of device granularity (typically 2 MiB) as the context grows [include/strata/core/vmm.hpp:2-5](). The `vmm_available()` function checks for VMM support and resolves necessary entry points dynamically [src/core/vmm.cpp:40-67]().

Sources:
- `include/strata/core/vmm.hpp` [include/strata/core/vmm.hpp:1-76]()
- `src/core/vmm.cpp` [src/core/vmm.cpp:1-191]()

---

## Direct File I/O Subsystem

The n-gram lookup table resides on SSD storage and bypasses the OS file cache to avoid memory bloat [include/strata/platform/direct_file.hpp:1-6](). The `DirectFile` class provides unbuffered asynchronous file operations using `FILE_FLAG_NO_BUFFERING` on Windows and `O_DIRECT` on Linux [include/strata/platform/direct_file.hpp:1-6](). All offsets, lengths, and buffer allocations must align to `alignment()` (4096 bytes) [include/strata/platform/direct_file.hpp:7-9]().

Sources:
- `include/strata/platform/direct_file.hpp` [include/strata/platform/direct_file.hpp:1-59]()

---

## CUDA Graph Capture and Replay

To bypass host submission overhead incurred when launching individual kernels, repeated layer execution paths are captured into CUDA graphs via `GraphRegistry` and `CapturedGraph` [include/strata/core/graph.hpp:29-32]().

```mermaid
graph TD
    subgraph "ExecutionSpace"
        HostLoopLayerInvocation["Host Loop Layer Invocation"] --> GraphRegistryRecord["GraphRegistry::record()"]
        GraphRegistryRecord --> CapturedGraphBegin["CapturedGraph::begin()"]
        CapturedGraphBegin --> KernelLaunches["Kernel Launches"]
        KernelLaunches --> CapturedGraphEnd["CapturedGraph::end()"]
        CapturedGraphEnd --> CapturedGraphLaunch["CapturedGraph::launch()"]
    end
    subgraph "SyncMechanism"
        CapturedGraphLaunch --> CapturedGraphWaitMs["CapturedGraph::wait_ms()"]
        CapturedGraphWaitMs --> DriverEventPolling["Driver Event Polling"]
    end
```
Sources: 
- `include/strata/core/graph.hpp` [include/strata/core/graph.hpp:1-117]()

### Key Captured Graph Rules
1. **Driver Polling for Synchronization:** `wait_ms()` polls a completion event rather than performing a blocking host sync [include/strata/core/graph.hpp:10-16]().
2. **Static Arguments:** Kernel arguments are copied into nodes during capture and are never re-read on replay [include/strata/core/graph.hpp:18-23]().
3. **Fixed Memory Addresses:** All buffers touched by captured graph bodies must be allocated prior to recording and remain stationary across replays [include/strata/core/graph.hpp:25-27]().

The `cuda_runtime.h` compatibility shim provides mapping for HIP builds, allowing graph capture logic to function across backends [include/strata/hip_compat/cuda_runtime.h:58-64, 136-141]().

Sources:
- `include/strata/core/graph.hpp` [include/strata/core/graph.hpp:1-117]()
- `include/strata/hip_compat/cuda_runtime.h` [include/strata/hip_compat/cuda_runtime.h:58-64, 136-141]()

---

## CUDA Spill Checks and Diagnostics

To ensure performance in tight inference loops, Strata includes an automated check (`tools/check_cuda_spills.py`) that inspects compiled static libraries (`.a`) for CUDA register spilling and local memory usage [tools/check_cuda_spills.py:1-27](). 

Because `ptxas` only reveals register pressure reports when invoked with `-Xptxas -v`, the verification script uses `cuobjdump --dump-resource-usage` to read compiled object files directly without requiring a live GPU at build time [tools/check_cuda_spills.py:5-10](). 

- **Compliance Rules:** Every Strata-written kernel must register `STACK: 0` and `LOCAL: 0` across all target architectures (`sm_86`, `sm_120`, etc.), unless explicitly cataloged in the `ALLOWED` dictionary with strict maximum allowances for permitted per-thread local arrays [tools/check_cuda_spills.py:11-18]().
- **Exclusions:** Kernels vendored from upstream projects like `llama.cpp` (such as `mmq.cuh` and `quantize.cu`) are identified by having no namespace (`::`) and are skipped from strict validation [tools/check_cuda_spills.py:15-18]().

Sources:
- `tools/check_cuda_spills.py` [tools/check_cuda_spills.py:1-46]()

---

# Page: Multi-GPU and Remote Experts

# Multi-GPU and Remote Experts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/arch_defaults.hpp](include/strata/core/arch_defaults.hpp)
- [include/strata/core/gfx12_extra.hpp](include/strata/core/gfx12_extra.hpp)
- [include/strata/core/verify.hpp](include/strata/core/verify.hpp)
- [src/core/arch_defaults.cpp](src/core/arch_defaults.cpp)
- [src/core/arch_defaults_test.cpp](src/core/arch_defaults_test.cpp)
- [src/core/gfx12_extra_test.cpp](src/core/gfx12_extra_test.cpp)
- [src/core/verify.cpp](src/core/verify.cpp)
- [src/split/src/engine_parts.hpp](src/split/src/engine_parts.hpp)
- [src/split/src/hip/cuda.h](src/split/src/hip/cuda.h)
- [src/split/src/hip/fnx_hip.h](src/split/src/hip/fnx_hip.h)
- [src/split/src/hip/peer.h](src/split/src/hip/peer.h)
- [src/split/src/kernels.cu](src/split/src/kernels.cu)
- [src/split/src/kernels.hpp](src/split/src/kernels.hpp)
- [src/split/src/qsa.cuh](src/split/src/qsa.cuh)
- [src/split/src/rope.hpp](src/split/src/rope.hpp)
- [src/split/src/store.cpp](src/split/src/store.cpp)
- [src/split/src/topk.cuh](src/split/src/topk.cuh)
- [src/split/tools/peer_policy_test.cpp](src/split/tools/peer_policy_test.cpp)

</details>



This page details Strata's capabilities for distributing model execution across multiple GPUs, covering pipeline layer splitting, peer experts, remote experts, handoff buffers, and split-stage verification. It explains technical implementations, data flow, key functions, and classes involved.

Sources:
- [docs/MULTI_GPU.md:1-5]()
- [docs/SECOND_GPU.md:1-10]()

---

## Pipeline Layer Splitting Across GPUs

Strata enables running a single large model distributed over multiple NVIDIA or AMD GPUs in a single PC via **pipeline parallelism**. Model layers are partitioned into contiguous ranges and assigned to different GPUs. For example, the first GPU processes layers 0 to $K-1$, the next GPU handles layers from $K$ onward, and so on. The last GPU also runs the output head and the MTP draft (speculative decoding) layer [docs/MULTI_GPU.md:2-5]().

Each GPU maintains its *own expert cache* for experts relevant only to its assigned layers. This approach approximately doubles the resident expert capacity across multiple GPUs, reducing load on the CPU expert cache and increasing decode speed [docs/MULTI_GPU.md:5-7]().

### Key Implementation Details

- The layer split is configured by the list `"layer_split"` in the JSON config or via command-line flags.
- Layer ownership determines which weights each GPU loads: weights for layers outside the GPU’s assigned range are skipped.
- Filtering by layer is done by matching tensor names of the form `blk.N.` where `N` is the layer index. `NativeDense::set_layer_range(int lb, int le)` sets inclusive layer start `lb` and exclusive layer end `le`. Then `NativeDense::weight_bytes_for(...)` returns 0 for tensors outside the range, causing those weights to be ignored during loading [src/core/native_dense.cpp:34-39]().

Sources:
- [docs/MULTI_GPU.md:2-100]()
- [src/core/native_dense.cpp:34-39]()

---

## Peer Experts

The peer expert cache tier is an alternative multi-GPU mode to pipeline splitting, enabled with the argument `--peer-device N` where $N \ge 1$. It adds a secondary adaptive expert cache on a separate GPU device to hold frequently routed experts that the main GPU cache lacks. Both decode and prompt chunks can access these peer experts via peer-to-peer transfers [docs/SECOND_GPU.md:87-91]().

Key characteristics:
- Cannot be combined with `--layer-split` or explicit expert cache device flags.
- Peer experts have tunable parameters for VRAM reservation (`--peer-reserve-mib`), number of experts (`--peer-slots`), adaptive swap aggressiveness (`--peer-adapt-swaps`), and prompt chunk row share (`--peer-prefill-rows`) [docs/SECOND_GPU.md:94-105]().

Sources:
- [docs/SECOND_GPU.md:87-112]()

---

## Remote Experts

Strata implements layer-split remote experts through the `RemoteExperts` class [include/strata/core/remote_experts.hpp:27-45](). This facility assigns a static set of profiled experts to secondary GPU devices (CUDA 1–3), while CUDA 0 retains all dense layers, KV cache, and speculative decoding layers. Each expert has a single owner: a GPU card or the CPU pool.

Secondary GPUs compute assigned expert rows and send results back via pinned host buffers before CUDA 0 continues with the following layers [docs/SECOND_GPU.md:3-7]().

### Core Methods and Data Flow

| Method | Role |
| --- | --- |
| `RemoteExperts::preflight` | Runs initial device checks and reports free memory before heavy host allocations [include/strata/core/remote_experts.hpp:27-30]() |
| `RemoteExperts::open` | Opens and prepares the ranked list of non-primary experts in the remote GPU cache [include/strata/core/remote_experts.hpp:31-35]() |
| `RemoteExperts::begin` | Prepares inputs (token embedding slices, routing data) for remote GPU computation [include/strata/core/remote_experts.hpp:36-40]() |
| `RemoteExperts::finish` | Waits for and collects the computed remote expert outputs [include/strata/core/remote_experts.hpp:41-45]() |

Sources:
- [include/strata/core/remote_experts.hpp:27-45]()
- [src/core/remote_experts.cpp:66-147]()
- [docs/SECOND_GPU.md:1-44]()

---

## Handoff Buffers and `add_inplace`

### Handoff Buffers

For inter-GPU layer boundaries, Strata uses pinned host memory buffers to transfer intermediate model state. The `Verifier` and `Prefill` classes each provide:
- `handoff_out`: The buffer where the producing GPU writes the state.
- `handoff_in`: The buffer where the consuming GPU reads the state.

This pinning enables efficient DMA without requiring hardware peer-to-peer links or NVLink [docs/MULTI_GPU.md:100-112]().

### `add_inplace` Kernel

When expert computation results are split between GPU and CPU (remote experts and CPU fallback), the final output activations are combined using the `add_inplace` kernel [include/strata/kernels/elementwise.hpp:46-52]().

Sources:
- [include/strata/core/verify.hpp:109-112]()
- [include/strata/prefill/prefill.hpp:113-116]()
- [include/strata/kernels/elementwise.hpp:46-52]()

---

## AMD HIP Backend and Multi-GPU

Strata's HIP backend enables multi-GPU support on AMD Radeon GPUs. Setup scripts detect AMD hardware and support layer splits across HIP-compatible devices by specifying `--backend hip --gpus 1,0` [docs/AMD_HIP.md:43-47]().

Sources:
- [docs/AMD_HIP.md:11-47]()

---

## Code Entity Space Bridges

### Diagram 1: Layer Split and Execution Flow
```mermaid
graph TD
    SubLayerSplitting["NativeDense::set_layer_range"] --> SubWeightCheck["NativeDense::weight_bytes_for"]
    SubWeightCheck --> SubVerifierInit["Verifier::init"]
    SubVerifierInit --> SubHandoffOut["handoff_out Buffer"]
    SubHandoffOut --> SubTransfer["Pinned RAM Transfer"]
    SubTransfer --> SubHandoffIn["handoff_in Buffer"]
    SubHandoffIn --> SubVerifierRun["Verifier::run"]
```
*Title: "Layer Split Execution and Verifier Data Flow"*

Sources:
- [src/core/native_dense.cpp:34-39]()
- [include/strata/core/verify.hpp:109-112]()

### Diagram 2: Remote Experts and Elementwise Combination
```mermaid
graph TD
    SubRemotePre["RemoteExperts::preflight"] --> SubRemoteOpen["RemoteExperts::open"]
    SubRemoteOpen --> SubRemoteBegin["RemoteExperts::begin"]
    SubRemoteBegin --> SubRemoteFinish["RemoteExperts::finish"]
    SubRemoteFinish --> SubAddInplace["add_inplace Kernel"]
```
*Title: "Remote Experts Lifecycle and Activation Combination"*

Sources:
- [include/strata/core/remote_experts.hpp:27-45]()
- [include/strata/kernels/elementwise.hpp:46-52]()

---

## Summary Diagram: Natural Language Multi-GPU Concepts to Strata Code Entities

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Multi-GPU Concepts"]
        L1["LayerSplitting"]
        L2["PeerExpertCaches"]
        L3["RemoteExperts"]
        L4["HandoffBuffersAndTransfer"]
        L5["SplitStageVerification"]
    end

    subgraph CodeEntitySpace["Strata Code Entities"]
        C1["NativeDense::set_layer_range"]
        C2["NativeDense::weight_bytes_for"]
        C3["Verifier::handoff_in / out"]
        C4["RemoteExperts"]
        C5["RemoteExperts::begin / finish"]
        C6["add_inplace"]
        C7["docs/MULTI_GPU.md"]
    end

    L1 --> C1
    L1 --> C2
    L4 --> C3
    L3 --> C4
    L3 --> C5
    L4 --> C6
    L2 --> C4
    L5 --> C3
    L5 --> C6
    C7 --> L1
```
*Title: "Mapping Multi-GPU Concepts to Strata Code Entities"*

Sources:
- [docs/MULTI_GPU.md]()
- [docs/SECOND_GPU.md]()
- [src/core/native_dense.cpp:34-39]()
- [include/strata/core/verify.hpp:109-112]()
- [include/strata/core/remote_experts.hpp:27-45]()
- [src/core/remote_experts.cpp:66-147]()
- [include/strata/kernels/elementwise.hpp:46-52]()

---

# Page: Conversation Cache and Snapshots

# Conversation Cache and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/dflash2.hpp](include/strata/core/dflash2.hpp)
- [include/strata/core/expert_source.hpp](include/strata/core/expert_source.hpp)
- [include/strata/core/mtp.hpp](include/strata/core/mtp.hpp)
- [include/strata/core/ple_residency.hpp](include/strata/core/ple_residency.hpp)
- [include/strata/kernels/dflash2.hpp](include/strata/kernels/dflash2.hpp)
- [include/strata/kernels/ngram.hpp](include/strata/kernels/ngram.hpp)
- [src/core/conversation_memory.cpp](src/core/conversation_memory.cpp)
- [src/core/dflash2.cpp](src/core/dflash2.cpp)
- [src/core/dflash2_attn_bench.cpp](src/core/dflash2_attn_bench.cpp)
- [src/core/dflash2_gemm_bench.cpp](src/core/dflash2_gemm_bench.cpp)
- [src/core/dflash2_q4_parity.cpp](src/core/dflash2_q4_parity.cpp)
- [src/core/expert_source.cpp](src/core/expert_source.cpp)
- [src/core/mtp.cpp](src/core/mtp.cpp)
- [src/core/ple_residency_test.cpp](src/core/ple_residency_test.cpp)
- [src/kernels/cuda/dflash2.cu](src/kernels/cuda/dflash2.cu)
- [src/kernels/ngram.cpp](src/kernels/ngram.cpp)
- [tests/core/file_expert_source_test.cpp](tests/core/file_expert_source_test.cpp)
- [tools/dflash2_pack.py](tools/dflash2_pack.py)
- [tools/test_dflash2_pack.py](tools/test_dflash2_pack.py)

</details>



## Purpose and Scope
The conversation cache and snapshot subsystem in Strata provides efficient context reuse, reduces redundant prefill computations, and manages memory resources across tiered storage (`[include/strata/core/conversation_cache.hpp:1-15]()`). It allows the runtime to park conversation states—including KV caches, recurrence buffers (`GDN`), PLE history, and QSA indexer tails—and restore them when a client continues or revisits a session. 

This leaf page documents CPU-only ownership, matching policies, snapshot validation routines, the eviction and prompt cache tail strategies, memory-managed copying, and test harnesses.

Sources:
* `[include/strata/core/conversation_cache.hpp:1-15]()`

---

## Core Components and Structures

### ConversationBuffer
`ConversationBuffer` manages segmented host memory for snapshot-owned storage, optimized for appending data without relocating existing payloads (`[include/strata/core/conversation_buffer.hpp:16-19]()`).

- **Segmented Storage:** Divides allocations into 16 MiB segments (`segment_bytes`) to avoid massive reallocations (`[include/strata/core/conversation_buffer.hpp:21-46]()`).
- **Growth Strategy:** Appends extend the final segment or allocate geometrically expanding segments capped at one-eighth of existing buffer size (`[include/strata/core/conversation_buffer.hpp:64-93]()`).
- **Allocation Peak Estimation:** `allocation_peak()` predicts maximum memory required including transient directory overhead before resizing (`[include/strata/core/conversation_buffer.hpp:50-64]()`).
- **Safety and Equality:** Provides `visit()` methods for traversing segments and an equality operator comparing contents regardless of segmentation boundaries (`[include/strata/core/conversation_buffer.hpp:104-130]()`).

```mermaid
classDiagram
    class ConversationBuffer {
        +static constexpr size_t segment_bytes = 16777216
        +size_t size() const
        +bool empty() const
        +size_t bytes() const
        +size_t allocation_peak(size_t n) const
        +void resize(size_t n, uint8_t value)
        +bool visit(size_t offset, size_t count, Fn fn)
        +bool operator==(const ConversationBuffer& other) const
    }
    ConversationBuffer --> "segments_" Segment
    class Segment {
        std_vector_uint8 data
    }
```
**Title: ConversationBuffer Segmented Storage Layout**

Sources:
* `[include/strata/core/conversation_buffer.hpp:16-152]()`
* `[src/core/conversation_cache_test.cpp:25-96]()`

---

### ConversationCheckpoint and ConversationKv
- **ConversationCheckpoint:** Holds token arrays (`ids`), image keys (`imgs`), and segmented runtime buffers (`gdn`, `ple`, `tails`, `dead`, `block_pos`) (`[include/strata/core/conversation_cache.hpp:24-57]()`).
- **Pinned Flag:** Checkpoints feature a `pinned` flag to keep shared root prefixes resident against standard LRU eviction (`[include/strata/core/conversation_cache.hpp:32-36]()`).
- **ConversationKv:** Encapsulates format metadata, cell counts, head dimensions, and key/value storage buffers (`k`, `v`, `k_scale`, `v_scale`, `pooled`) (`[include/strata/core/conversation_kv.hpp:1-50]()`, `[include/strata/core/conversation_cache.hpp:61-76]()`).
- **Layer-Split Support:** `ConversationCheckpointSplit` splits and merges stage parts for multi-GPU layer-distributed executions (`[include/strata/core/conversation_cache.hpp:101-132]()`).

```mermaid
classDiagram
    class ConversationCheckpoint {
        +std_vector_int32 ids
        +std_vector_ConversationImageKey imgs
        +ConversationBuffer gdn
        +ConversationBuffer ple
        +ConversationBuffer tails
        +bool pinned
        +PromptPlan plan
    }
    class ConversationKv {
        int format
        int64_t cells
        int64_t heads
        ConversationBuffer k
        ConversationBuffer v
    }
    class ConversationKvReuse {
        +std_vector_ConversationKv kv
        +int64_t captured_tokens
        +int64_t unchanged_tokens
    }
    ConversationCheckpoint --> ConversationBuffer : "owns"
    ConversationKvReuse --> "many" ConversationKv : "reuses"
```
**Title: Checkpoint and KV Structures**

Sources:
* `[include/strata/core/conversation_cache.hpp:23-132]()`
* `[include/strata/core/conversation_kv.hpp:1-50]()`

---

## Snapshot Validation and Restoration

Validation executes entirely on the host without initializing device contexts or running CUDA kernels, allowing early error detection for malformed states or model mismatches (`[src/core/conversation_state.cpp:62-101]()`).

- `conversation_kv_validate()`: Checks key-value layer snapshot bounds and formats (`[include/strata/core/conversation_snapshot.hpp:24-25]()`).
- `conversation_checkpoint_validate()`: Validates token prefixes and associated buffer dimensions (`[include/strata/core/conversation_snapshot.hpp:69-70]()`).
- `conversation_snapshot_validate()`: Verifies full view consistency across checkpoints and images (`[include/strata/core/conversation_snapshot.hpp:71-95]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_Prompt["PromptContinuationRequest"]
        NL_Restore["SessionRestorationTask"]
    end

    subgraph CodeEntitySpace
        CE_Val["conversation_checkpoint_validate"]
        CE_KVVal["conversation_kv_validate"]
        CE_State["SessionState"]
        CE_Err["ValidationError"]
    end

    NL_Prompt --> CE_Val
    NL_Restore --> CE_KVVal
    CE_Val --> CE_State
    CE_KVVal --> CE_State
    CE_Val --> CE_Err
```
**Title: Snapshot Validation Bridge from Intent to Code Entities**

Sources:
* `[include/strata/core/conversation_snapshot.hpp:11-95]()`
* `[src/core/conversation_state.cpp:62-101]()`

---

## Eviction Policy and Prompt Cache Tail

The conversation cache retention policy (implemented in `include/strata/program/conv_cache.hpp`) manages slot budgeting and eviction priorities (`[include/strata/program/conv_cache.hpp:1-25]()`):
- **Pinned Root:** The root node (deepest shared system prompt prefix) is pinned to prevent expensive re-prefill penalties (`[include/strata/program/conv_cache.hpp:17-21]()`).
- **LRU Rotation:** Leaf nodes rotate based on least recent usage stamps (`[include/strata/program/conv_cache.hpp:32-41]()`).
- **Prompt Cache Tail (`--prompt-cache-tail`):** Identifies and evicts short-lived branch checkpoints near the end of the prompt before touching stable prefixes (`[include/strata/program/conv_cache.hpp:46-55]()`).
- **Spread Policy (`--prompt-cache-spread`):** Thins out checkpoints geometrically relative to the newest entry for balanced coverage (`[include/strata/program/conv_cache.hpp:99-113]()`).

Sources:
* `[include/strata/program/conv_cache.hpp:1-121]()`

---

## Memory, Pinned Pools, and Copying

Snapshot transfers utilize non-blocking CUDA streams via thread-local handles to prevent legacy stream pipeline stalls during concurrent graph operations (`[src/core/conversation_copy.hpp:71-104]()`):
- **CopyHandlePool:** Manages process-wide reuse of CUDA streams and events across transient threads (`[src/core/conversation_copy.hpp:32-70]()`).
- **Async Stage Transfers:** Supports `STRATA_CKPT_ASYNC` and `STRATA_PARK_ASYNC` to overlap PCIe staging copies with subsequent token generation (`[include/strata/core/conversation_snapshot.hpp:73-87]()`).

Sources:
* `[src/core/conversation_copy.hpp:15-144]()`
* `[include/strata/core/conversation_snapshot.hpp:71-88]()`

---

## Testing Harnesses and Parity Checks

The subsystem is validated via unit tests, growth scenarios, and soak suites (`[tools/conversation_cache_growth.py:1-170]()`):
- `tools/conversation_cache_disabled.py`: Baseline correctness comparisons (`[tools/conversation_cache_disabled.py:1-196]()`).
- `tools/conversation_cache_growth.py`: Tests prompt elongation and incremental rewinds (`[tools/conversation_cache_growth.py:1-170]()`).
- `src/core/conversation_file_test.cpp`: Validates disk serialization formatting and file round-trips (`[src/core/conversation_file_test.cpp:1-171]()`).
- `src/program/conv_cache_test.cpp`: Exercises eviction victim selection rules (`[src/program/conv_cache_test.cpp:1-123]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_Soak["LongRunSoakTest"]
        NL_Eviction["EvictionPolicyScenario"]
    end

    subgraph CodeEntitySpace
        CE_SoakPy["tools/conversation_cache_soak.py"]
        CE_ParityPy["tools/conversation_cache_parity.py"]
        CE_ConvTest["src/program/conv_cache_test.cpp"]
        CE_FileTest["src/core/conversation_file_test.cpp"]
    end

    NL_Soak --> CE_SoakPy
    NL_Soak --> CE_ParityPy
    NL_Eviction --> CE_ConvTest
    NL_Eviction --> CE_FileTest
```
**Title: Harness Testing Bridge to Code Execution Entities**

Sources:
* `[tools/conversation_cache_soak.py:1-120]()`
* `[tools/conversation_cache_parity.py:1-110]()`
* `[src/program/conv_cache_test.cpp:1-123]()`
* `[src/core/conversation_file_test.cpp:1-171]()`

---

# Page: All-Cards Split Engine (sFNX)

# All-Cards Split Engine (sFNX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/SPLIT_ENGINE.md](docs/SPLIT_ENGINE.md)
- [packaging/build_split_cuda.sh](packaging/build_split_cuda.sh)
- [serve/server.py](serve/server.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_split_fallback.py](serve/test_split_fallback.py)
- [src/split/src/session.cpp](src/split/src/session.cpp)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_cli/launch/settings.py](strata_cli/launch/settings.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_split_engine_flag.py](tests/terminal/test_split_engine_flag.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



## Purpose and Scope

This wiki page covers section 5.6 of the Strata codebase, focusing on the All-Cards Split Engine (`strata-split`), which is derived from sFNX [docs/SPLIT_ENGINE.md:1-5](). Unlike the traditional vertical layer-split architecture where different GPUs process separate sequential blocks of layers, the split engine shards *every* layer across all available cards [docs/SPLIT_ENGINE.md:3-4](). 

This page provides a high-level overview of the decision pipeline (`strata_control/split_engine.py`) [strata_control/split_engine.py:1-29](), the `sfnx --serve` stdio protocol (`src/split/tools/sfnx.cpp`) [src/split/tools/sfnx.cpp:1-20](), hardware auto-start rules, and the fallback mechanics (`serve/server.py`) [tests/split_fallback.py:1-3](). 

For deep technical details, refer to the child pages:
- [Split Engine Core: Model, Session and Batch](#5.6.1) — covers `engine.cu`, `model.cpp`, session lifecycle, and batch slot scheduling.
- [Split Prefill, Ring Collectives and Kernels](#5.6.2) — covers `prefill.cu`, ring collectives (`pf_ring_run`), and device kernels (`moe_mma`, `qsa`, etc.).

---

## 1. Architecture Overview and Host-Memory Exchange

The all-cards split engine divides every model layer across all participant GPUs simultaneously [docs/SPLIT_ENGINE.md:3-4](). Because consumer GPUs (such as NVIDIA GeForce/RTX cards) and standard consumer motherboards do not support reliable peer-to-peer (P2P) access or require strict IOMMU identity modes, sFNX was adapted for Strata to use **page-locked host memory** for layer sum exchanges [docs/SPLIT_ENGINE.md:50-56]().

```mermaid
graph TD
    subgraph "Host Memory Space"
        A["Page-Locked Exchange Buffers"]
    end
    subgraph "GPU 0"
        B["Layer Slice 0..N (Card 0)"]
    end
    subgraph "GPU 1"
        C["Layer Slice 0..N (Card 1)"]
    end
    B -- "Ordinary Loads / Stores" --> A
    C -- "Ordinary Loads / Stores" --> A
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Host-memory synchronization topology between split GPUs.*

**Sources:** `docs/SPLIT_ENGINE.md` [docs/SPLIT_ENGINE.md:1-57](), `src/split/tools/sfnx.cpp` [src/split/tools/sfnx.cpp:1-20]()

---

## 2. Decision Pipeline and Auto-Start Rules

The launcher decides whether to invoke the all-cards split engine using `strata_control/split_engine.py` [strata_control/split_engine.py:1-30](). By default, `split_engine` operates in `"auto"` mode, enabling itself transparently when hardware conditions match known tested profiles [strata_control/split_engine.py:1-16]().

| Vendor | Supported Architectures | Card Count | Expert Quant Types | Auto-Start Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **NVIDIA** | `sm_86` (e.g., RTX A6000), `sm_120` | `2` | Q4_K, Q5_K, Q5_1, Q8_0 | Automatic (`auto`) |
| **AMD** | `gfx1201` (e.g., Radeon AI PRO R9700) | `4` | Q4_K, Q5_K, Q5_1, Q8_0 | Automatic (`auto`) |
| **Other** | Arbitrary or mismatched | Any | Any (or untuned IQ sets) | Opt-in via `--split-engine on` |

```mermaid
graph TD
    Start([Start Launch Decision]) --> CheckMode["strata_control/split_engine.py: decide()"]
    CheckMode --> CheckOS{"OS is Linux?"}
    CheckOS -- No --> FallbackLayer["Use Normal Layer Split"]
    CheckOS -- Yes --> CheckCards{"Card Count & Make Match?"}
    CheckCards -- No --> FallbackLayer
    CheckCards -- Yes --> CheckExperts{"Routed Experts Fit & Supported?"}
    CheckExperts -- No --> FallbackLayer
    CheckExperts -- Yes --> UseSplit["Run strata-split Engine"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Decision flow for activating the split engine.*

**Sources:** `strata_control/split_engine.py` [strata_control/split_engine.py:1-69](), `tests/split/test_split_engine.py` [tests/split/test_split_engine.py:30-85]()

---

## 3. The `sfnx --serve` Stdio Protocol

The split engine binary communicates with the Strata HTTP server via a line-oriented stdin/stdout protocol [src/split/tools/sfnx.cpp:1-20](). The server sends generation requests and batch controls; the engine streams back token identifiers and status updates.

```mermaid
sequenceDiagram
    participant Server as serve/server.py
    participant Engine as sfnx --serve (src/split)

    Server->>Engine: GEN <max_new> <ids...>
    Engine->>Server: PP <done> <total> (prefill progress)
    loop Decoding Window
        Engine->>Server: T <token_id>
    end
    Engine->>Server: DONE <generated> <prompt_tokens> ...
    Note over Server,Engine: Batched Mode (--batch N)
    Server->>Engine: BGEN <slot> <max_new> <ids...>
    Engine->>Server: BT <slot> <token_id>
    Engine->>Server: BDONE <slot> <produced> <finish> ...
```
*Sequence 1: Interaction flow over the sfnx stdio control channel.*

### Protocol Command Summary
- `GEN <max_new> <ids>`: Initiates a single sequence generation request [src/split/tools/sfnx.cpp:1-122]().
- `BGEN <slot> <max_new> <ids>`: Initiates or resumes a request in a specific batch slot (`--batch N`) [src/split/tools/sfnx.cpp:1-20]().
- `BT <slot> <token>`: Emits a generated token for a batched slot [src/split/tools/sfnx.cpp:1-20]().
- `BYIELD <slot>` / `BSTOP <slot>`: Yields or halts execution on a prompt or active slot [src/split/tools/sfnx.cpp:1-20]().

**Sources:** `src/split/tools/sfnx.cpp` [src/split/tools/sfnx.cpp:1-115](), `serve/test_parallel.py` [serve/test_parallel.py:27-140]()

---

## 4. Fallback Mechanism and Server Integration

If the all-cards split engine fails to initialize or encounters a hardware/quantization mismatch during startup, the server automatically catches the exit and falls back to the standard layer-split engine without terminating the server daemon [serve/test_split_fallback.py:1-78]().

```python
# Conceptual representation of start_engine_or_fallback in serve/server.py
def start_engine_or_fallback(cfg, exe, args, env, ...):
    try:
        return StrataEngine(exe, args, env=env, ...)
    except EngineDied as e:
        if "split_fallback" in cfg:
            print("all-cards split engine could not start; falling back to normal layer split")
            return StrataEngine(cfg["split_fallback"]["exe"], ...)
        raise
```

**Sources:** `serve/server.py` [serve/server.py:23-26](), `tests/split/test_split_fallback.py` [tests/split/test_split_fallback.py:56-78]()

---

## 5. Child Pages Reference

For further implementation details, consult the following child pages:
- **[Split Engine Core: Model, Session and Batch](#5.6.1)** — Details regarding `src/split/src/engine.cu`, tensor conversion (`gguf.cpp`), session state (`session.cpp`), and slot scheduling (`batch.cpp`).
- **[Split Prefill, Ring Collectives and Kernels](#5.6.2)** — Details regarding distributed chunked prefill (`prefill.cu`), ring reduce-scatter/all-gather routines (`pf_common.cuh`), and device-specific kernels.

---

# Page: Split Engine Core: Model, Session and Batch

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

# Page: Split Prefill, Ring Collectives and Kernels

# Split Prefill, Ring Collectives and Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/split/src/engine_parts.hpp](src/split/src/engine_parts.hpp)
- [src/split/src/gguf.cpp](src/split/src/gguf.cpp)
- [src/split/src/gguf.hpp](src/split/src/gguf.hpp)
- [src/split/src/hip/cuda.h](src/split/src/hip/cuda.h)
- [src/split/src/hip/fnx_hip.h](src/split/src/hip/fnx_hip.h)
- [src/split/src/hip/peer.h](src/split/src/hip/peer.h)
- [src/split/src/hip/peer_policy.hpp](src/split/src/hip/peer_policy.hpp)
- [src/split/src/hip/rccl.h](src/split/src/hip/rccl.h)
- [src/split/src/hip/rccl_dl.hpp](src/split/src/hip/rccl_dl.hpp)
- [src/split/src/kernels.cu](src/split/src/kernels.cu)
- [src/split/src/kernels.hpp](src/split/src/kernels.hpp)
- [src/split/src/moe_mma.cu](src/split/src/moe_mma.cu)
- [src/split/src/moe_mma_iq.cuh](src/split/src/moe_mma_iq.cuh)
- [src/split/src/pf_common.cuh](src/split/src/pf_common.cuh)
- [src/split/src/pf_ring_plan.hpp](src/split/src/pf_ring_plan.hpp)
- [src/split/src/prefill.cu](src/split/src/prefill.cu)
- [src/split/src/qsa.cuh](src/split/src/qsa.cuh)
- [src/split/src/rope.hpp](src/split/src/rope.hpp)
- [src/split/src/store.cpp](src/split/src/store.cpp)
- [src/split/src/tensor_convert.hpp](src/split/src/tensor_convert.hpp)
- [src/split/src/topk.cuh](src/split/src/topk.cuh)
- [src/split/tools/convert_dump.cpp](src/split/tools/convert_dump.cpp)
- [src/split/tools/peer_policy_test.cpp](src/split/tools/peer_policy_test.cpp)
- [src/split/tools/rccl_policy_test.cpp](src/split/tools/rccl_policy_test.cpp)
- [tests/split/convert_check.py](tests/split/convert_check.py)

</details>



This page documents the distributed chunked prefill subsystem, ring communication planning, dynamic RCCL loading, peer execution policies, and platform-specific device kernels located in `src/split/src/`. It details how multi-card setups process prompt tokens through tensor-core GEMMs, ring-based reduce-scatter/all-gather collectives, hyper-connection mixing, recurrent GDN steps, and HIP/CUDA compatibility shims.

---

## 1. Chunked Distributed Prefill Architecture

Prompt evaluation (`prefill.cu`) splits incoming token rows into chunks of up to `FNX_PF_ROWS` (default `4096`) [src/split/src/prefill.cu:1-6](). Dense matrices are dequantized to `f16` and multiplied via cuBLAS tensor cores (`f16 x f16` with `fp32` accumulation). Router and indexer projections execute as `f32` SGEMMs, and routed experts run through decode-style arithmetic kernels in batches of up to `PF_JOB` rows per expert [src/split/src/prefill.cu:1-6]().

Memory allocation for the prompt pipeline is managed via custom device and pinned host allocators (`Arena`, `palloc`, `hpalloc`) that track byte consumption against available VRAM [src/split/src/prefill.cu:44-55](), [src/split/src/pf_common.cuh:41-74]().

```mermaid
graph TD
    PromptInput["PromptInputTokens"] --> ChunkSplit["ChunkSplitter(FNX_PF_ROWS)"]
    ChunkSplit --> ArenaAlloc["fnx::Arena & fnx::palloc()"]
    ArenaAlloc --> DenseDeq["Dequantize Dense to f16"]
    DenseDeq --> CublasGemm["cuBLAS Tensor-Core GEMM"]
    CublasGemm --> HcbPrep["k_hcb_prep / k_hcb_lo"]
    HcbPrep --> RingCollect["Ring Collectives (pf_ring_run)"]
    RingCollect --> StateOut["Residuals, KV, QSA, Recurrent States"]

    subgraph CodeSpace["Code Entities"]
        ArenaAlloc -.->|uses| ArenaStruct["fnx::Arena [src/split/src/prefill.cu:44-55]()"]
        DenseDeq -.->|calls| DeqKernel["k_q8s_f16 [src/split/src/pf_common.cuh:80-83]()"]
        HcbPrep -.->|executes| HcbKernel["k_hcb_prep [src/split/src/prefill.cu:97-145]()"]
    end
```

**Sources:** `src/split/src/prefill.cu:1-120]`, `src/split/src/pf_common.cuh:1-87]()`

---

## 2. Ring Collectives and Execution Planning

To sum chunk additions across multiple accelerator cards without centralized bottlenecks, Strata utilizes a ring-based reduce-scatter and all-gather strategy planned statically via `pf_ring_plan.hpp` [src/split/src/pf_ring_plan.hpp:1-12](). 

The prompt token states are partitioned into `n` parts across `n` cards. Each card executes a sequence of `PfRingOp` operations.

```mermaid
graph TD
    PlanGen["fnx::pf_ring_plan(n, g)"] --> OpSeq["Sequence of PfRingOp"]
    OpSeq --> OpPack["PfRingOp::PACK (Pack local addend)"]
    OpPack --> OpSend["PfRingOp::SEND / PASS (Transfer chunk)"]
    OpSend --> OpWait["PfRingOp::WAIT (Sync on flag)"]
    OpWait --> OpAdd["PfRingOp::ADD / GADD (Accumulate sum)"]
    OpAdd --> OpOut["PfRingOp::OUT (Write finished rows)"]

    subgraph CodeMapping["Code Entity Space"]
        OpPack -.->|kernel| PackKernel["k_pfr_pack [src/split/src/pf_common.cuh:91-97]()"]
        OpAdd -.->|kernel| AddKernel["k_pfr_add [src/split/src/pf_common.cuh:98-107]()"]
        OpWait -.->|driver op| WaitOp["cuStreamWaitValue32 / fnx_memop_wait [src/split/src/hip/cuda.h:30-37]()"]
    end
```

### Ring Operations (`PfRingOp::Kind`)
- `PACK`: Packs local addend rows into `f16` send buffers [src/split/src/pf_ring_plan.hpp:18]().
- `ADD`: Adds incoming remote slice to local addend [src/split/src/pf_ring_plan.hpp:19-20]().
- `SEND` / `PASS`: Forwards chunks around the ring [src/split/src/pf_ring_plan.hpp:21-22]().
- `SIGNAL` / `WAIT`: Synchronizes stream progress using 32-bit flags [src/split/src/pf_ring_plan.hpp:23-24]().
- `GADD`: Direct gather accumulation used in `pf_ring_plan_direct` [src/split/src/pf_ring_plan.hpp:28-30]().

**Sources:** `src/split/src/pf_ring_plan.hpp:1-108]`, `src/split/src/pf_common.cuh:88-131]()`

---

## 3. RCCL Dynamic Loading and Peer Policy Decisions

To optimize multi-GPU/multi-HIP performance on AMD platforms, Strata dynamically loads AMD's RCCL library (`librccl.so.1`) at runtime via `dlopen`, avoiding hard linking dependencies [src/split/src/hip/rccl_dl.hpp:1-4]().

### Runtime Loading and Peer Policy Flow
- **`rccl_load()`**: Resolves symbols (`ncclCommInitAll`, `ncclAllReduce`, `ncclGroupStart`, etc.) from the shared object [src/split/src/hip/rccl_dl.hpp:33-59]().
- **`rccl_decide()`**: Evaluates environment variables (`FNX_PF_RCCL`) and peer-push availability to determine if RCCL should handle prompt reduction sums [src/split/src/hip/rccl_dl.hpp:63-83]().
- **`rccl_open()`**: Initializes communicators and executes a rigorous 4-card `fp16` all-reduce self-test [src/split/src/hip/rccl.h:40-125](). If validation fails, Strata seamlessly falls back to the host memory exchange path with a single log warning.
- **`peer_decide()`**: Probes directed peer-to-peer memory access between cards governed by `FNX_PEER` [src/split/src/hip/peer_policy.hpp:1-41]().

**Sources:** `src/split/src/hip/rccl_dl.hpp:1-85]`, `src/split/src/hip/rccl.h:1-127]`, `src/split/src/hip/peer_policy.hpp:1-43]()`

---

## 4. Device Kernels, Shims and Platform Compatibility

The split engine relies on specialized device kernels for matrix vector multiplication (`mmvq`), quantized GEMV (`q8s_gemv`), hyper-connection setup (`k_hcb_prep`), MoE routing (`route`, `moe_combine`), and recurrent chunk processing (`gdn_core`) [src/split/src/kernels.hpp:40-112]().

For AMD HIP compilation targets, a compatibility layer maps CUDA driver stream memory operations and execution constraints to HIP equivalents:

- **Stream Memory Operations (`cuda.h`)**: Implements `cuStreamWriteValue32` and `cuStreamWaitValue32` using custom kernel spinners (`fnx_memop_write`, `fnx_memop_wait`) or native runtime calls depending on `FNX_HIP_MEMOP` [src/split/src/hip/cuda.h:1-53]().
- **Side Streams and Memory Shims (`fnx_hip.h`)**: Provides asynchronous non-blocking stream allocation for `cudaMemcpy` and `cudaMemset` to avoid deadlocks during CUDA graph capture [src/split/src/hip/fnx_hip.h:44-85]().

**Sources:** `src/split/src/kernels.hpp:1-404]`, `src/split/src/hip/cuda.h:1-55]`, `src/split/src/hip/fnx_hip.h:1-86]()`

---

# Page: Compute Kernels

# Compute Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERTDEC.md](docs/EXPERTDEC.md)
- [include/strata/core/bw_dense_defaults.hpp](include/strata/core/bw_dense_defaults.hpp)
- [include/strata/core/dispatch_stats.hpp](include/strata/core/dispatch_stats.hpp)
- [include/strata/hip_compat/cuda_runtime.h](include/strata/hip_compat/cuda_runtime.h)
- [include/strata/kernels/iq_kernels.hpp](include/strata/kernels/iq_kernels.hpp)
- [include/strata/kernels/pdl.hpp](include/strata/kernels/pdl.hpp)
- [include/strata/kernels/verify_kernels.hpp](include/strata/kernels/verify_kernels.hpp)
- [include/strata/kernels/window_limits.hpp](include/strata/kernels/window_limits.hpp)
- [src/core/window_limits_test.cpp](src/core/window_limits_test.cpp)
- [src/kernels/cuda/elementwise.cu](src/kernels/cuda/elementwise.cu)
- [src/kernels/cuda/iq_kernels.cu](src/kernels/cuda/iq_kernels.cu)
- [src/kernels/cuda/native_bf16.cu](src/kernels/cuda/native_bf16.cu)
- [src/kernels/cuda/native_mmvq.cu](src/kernels/cuda/native_mmvq.cu)
- [src/kernels/cuda/quantize_act.cu](src/kernels/cuda/quantize_act.cu)
- [src/kernels/cuda/s2_expert_grouped.cu](src/kernels/cuda/s2_expert_grouped.cu)
- [src/kernels/cuda/shared_expert.cu](src/kernels/cuda/shared_expert.cu)
- [src/kernels/cuda/verify_kernels.cu](src/kernels/cuda/verify_kernels.cu)

</details>



The compute kernel layer forms the core execution primitives powering Strata’s tiered runtime system. It connects model artifacts like quantized weight tensors and activation buffers to the actual computations needed during inference. This layer supplies highly optimized CUDA kernels for GPU execution alongside specialized AVX2 and AVX-512 assembly and intrinsic-based kernels for efficient CPU evaluation of offloaded experts `[src/kernels/cuda/native_bf16.cu:1-15]()`.

This page provides a high-level overview of the kernel subsystems including quantized GEMV (general matrix-vector multiplication) and dequantization, MoE routing and expert evaluation, attention and KV cache management, gated recurrence and elementwise operators, CPU kernels optimized by instruction sets, and the parity testing infrastructure that validates kernel correctness. Detailed descriptions with code-level information reside in the linked child pages.

---

## Diagram: High-Level Kernel Architecture in Strata

```mermaid
graph TD
    subgraph "Natural Language Space: Model Kernel Types"
        Q["Quantized GEMV"] -->|weight tensors + activations| R["s2_gemv, s_gemv, bf16_gemv, native_mmvq"]
        M["MoE Routing & Expert Kernels"] -->|top-k, expert dispatch| N["router_top10, native_router, native_moe, grouped experts"]
        A["Attention & RoPE/KV Cache"] --> B["qsa family, native_flash_attn, rope, kv_q8/q4"]
        G["Gated Recurrence, GDN, Elementwise"] --> H["fused_gr, native_gr_norm, gdn, elementwise"]
        C["CPU AVX Kernels"] --> D["iq_avx*, kq_avx2, nvfp4_avx2/512, native_expert"]
        P["Parity & Verification"] --> S["verify_kernels, parity binaries, tests harness"]
    end

    subgraph "Code Entity Space: Files & Functions"
        R -->|Definitions & kernels| S1["include/strata/kernels/s2_gemv.hpp"]
        N -->|Routing / gating| S2["include/strata/kernels/iq_kernels.hpp"]
        B -->|Attn kernels| S3["include/strata/kernels/verify_kernels.hpp"]
        H -->|GR, GDN & elementwise kernels| S4["include/strata/kernels/fused_gr.hpp"]
        D -->|CPU ISA kernels & layout| S5["src/kernels/cpu/iq_avx2.cpp"]
        S -->|Parity tests & verification| S6["src/kernels/native_expert_parity.cpp"]
    end
```

**Figure 1**: Mapping natural language categories of compute kernels to specific code artifacts.

Sources:
- `include/strata/kernels/s2_gemv.hpp`
- `include/strata/kernels/iq_kernels.hpp`
- `include/strata/kernels/verify_kernels.hpp`
- `include/strata/kernels/fused_gr.hpp`
- `src/kernels/cpu/iq_avx2.cpp`
- `src/kernels/native_expert_parity.cpp`

---

## 6.1 Quantized GEMV and Dequant Kernels

Quantized GEMV kernels perform efficient matrix-vector multiplications where weights are stored in very low bit-depth formats (such as Q2_0, IQ2_XS, IQ3_XXS) and activations may be in Q8 or FP16 formats `[include/strata/kernels/iq_kernels.hpp:1-12]()`. The `s2_gemv` family encodes weights with 4 codes per byte and uses one FP32 scale per 64 elements, optimizing throughput on modern GPUs `[src/kernels/cuda/iq_kernels.cu:85-106]()`. For BF16 weights, distinct `bf16_gemv` CUDA kernels handle ordinary contiguous BF16 matrices and multi-row token combinations `[src/kernels/cuda/native_bf16.cu:15-30]()`.

These kernels are responsible for decoding quantized weights, applying scales, and performing fused multiply-add reduction operations. Activation quantization and dequantization utilities complement these GEMV kernels, facilitating seamless conversion between float representations and quantized formats `[include/strata/kernels/iq_kernels.hpp:20-42]()`.

For details, see [Quantized GEMV and Dequant Kernels](#6.1).

Sources:
- `include/strata/kernels/iq_kernels.hpp`
- `src/kernels/cuda/iq_kernels.cu`
- `src/kernels/cuda/native_bf16.cu`

---

## 6.2 MoE Routing and Expert Kernels

The MoE routing subsystem dynamically selects expert sub-networks for each token through learned gating mechanisms. Routing kernels compute gating probabilities, select the top-k experts per token, and dispatch token batches to grouped per-expert kernels `[include/strata/kernels/iq_kernels.hpp:80-95]()`. Shared expert components execute parallel feed-forward projections combined with scalar gating `[src/kernels/cuda/shared_expert.cu:1-22]()`, while grouped native paths like `native_expert_grouped` compute matrix-vector products using optimized int8 dot instructions `[src/kernels/cuda/s2_expert_grouped.cu:1-20]()`.

This subsystem is critical to scale large MoE transformer models, balancing GPU and CPU resource utilization via selective expert evaluation.

For details, see [MoE Routing and Expert Kernels](#6.2).

Sources:
- `include/strata/kernels/iq_kernels.hpp`
- `src/kernels/cuda/shared_expert.cu`
- `src/kernels/cuda/s2_expert_grouped.cu`

---

## 6.3 Attention, RoPE and KV Cache Kernels

Attention kernels implement the core mechanisms for transformer self-attention, including query-key scoring, softmax, and context value accumulation. This subsystem supports multiple innovations such as FlashAttention, Rotary Position Embeddings (RoPE), Multi-RoPE (M-RoPE), and various quantized key-value cache (KV) formats (e.g., KV_Q8 and KV_Q4) `[include/strata/kernels/verify_kernels.hpp:1-25]()`. The `qsa` family of kernels covers query selection, score computation, and indexing needed in prompt-attention and decode-time attention windows.

For details, see [Attention, RoPE and KV Cache Kernels](#6.3).

Sources:
- `include/strata/kernels/verify_kernels.hpp`
- `include/strata/kernels/window_limits.hpp`

---

## 6.4 Gated Recurrence, GDN and Elementwise

This kernel group handles recurrent and normalization layers including Gated Recurrence (GR) and Gated Depthwise Normalization (GDN), alongside elementwise operations and coupled draft sampling used within speculative decoding `[include/strata/kernels/verify_kernels.hpp:30-65]()`. Strata implements multi-token fused verification kernels (`gdn_conv_l2_multi`, `gdn_step_norm_multi`) that process verification windows without altering underlying recurrent states until acceptance is committed.

Similarly, GDN operations and elementwise post-ops have multi-token fused CUDA kernels optimized for persistent states and token batch processing.

For details, see [Gated Recurrence, GDN, Elementwise and Sampling](#6.4).

Sources:
- `include/strata/kernels/verify_kernels.hpp`
- `src/core/window_limits_test.cpp`

---

## 6.5 CPU Kernels (AVX2/AVX-512)

Strata makes extensive use of highly optimized CPU kernels to evaluate offloaded MoE experts with minimal latency. These kernels are carefully handcrafted and compiled with AVX2 and AVX-512 instruction sets based on runtime CPU feature checks `[include/strata/core/bw_dense_defaults.hpp:1-12]()`. They employ instructions like `vpdpbusd` for int8 multiply-accumulate and SIMD intrinsics for unpacking 2-bit quant codes across CPU worker pools.

---

## Diagram: CPU VNNI Expert Execution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space: CPU Expert Execution"
        M["Runtime CPU Feature Check"] --> N["Quantize Activation to Q8_0 act_quant_q8_1"]
        N --> O["Execute AVX-512 VNNI Dot Products s2_expert_vnni"]
        O --> P["Row-wise Accumulator Reduction ExpertScratch"]
    end

    subgraph "Code Entity Space"
        M --> Q["strata::kernels::cpu::CpuFeatures"]
        N --> R["strata::kernels::cpu::act_quant_q8_1"]
        O --> S["strata::kernels::cpu::s2_expert_vnni"]
        P --> T["strata::kernels::cpu::ExpertScratch"]
    end
```

**Figure 2**: CPU offload path for expert evaluation using AVX-512 VNNI instructions and aligned memory buffers.

For details, see [CPU Kernels (AVX2/AVX-512)](#6.5).

Sources:
- `include/strata/core/bw_dense_defaults.hpp`
- `src/core/window_limits_test.cpp`

---

## 6.6 Parity Tests and Verification Kernels

To ensure numerical correctness and bitwise parity between GPU and CPU kernel implementations, Strata employs a rigorous parity testing suite using specialized verification kernels `[src/kernels/cuda/verify_kernels.cu:1-15]()`. These kernels run on the speculative verify window with multiple tokens in parallel, comparing GPU outputs bitwise to scalar reference CPU computations. The verification utilities include various CUDA kernels optimized for checking fused-dense layers, MoE experts, attention, and other critical primitives `[include/strata/kernels/verify_kernels.hpp:60-90]()`.

For details, see [Parity Tests and Verification Kernels](#6.6).

Sources:
- `src/kernels/cuda/verify_kernels.cu`
- `include/strata/kernels/verify_kernels.hpp`

---

This parent-level overview summarizes the compute kernel subsystems of Strata. For technical details, algorithmic explanations, and low-level code analysis, consult the individual child pages linked above.

---

# Page: Quantized GEMV and Dequant Kernels

# Quantized GEMV and Dequant Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERTDEC.md](docs/EXPERTDEC.md)
- [include/strata/core/bw_dense_defaults.hpp](include/strata/core/bw_dense_defaults.hpp)
- [include/strata/core/dispatch_stats.hpp](include/strata/core/dispatch_stats.hpp)
- [include/strata/hip_compat/cuda_runtime.h](include/strata/hip_compat/cuda_runtime.h)
- [include/strata/kernels/iq_kernels.hpp](include/strata/kernels/iq_kernels.hpp)
- [include/strata/kernels/pdl.hpp](include/strata/kernels/pdl.hpp)
- [include/strata/kernels/verify_kernels.hpp](include/strata/kernels/verify_kernels.hpp)
- [include/strata/kernels/window_limits.hpp](include/strata/kernels/window_limits.hpp)
- [src/core/window_limits_test.cpp](src/core/window_limits_test.cpp)
- [src/kernels/cuda/elementwise.cu](src/kernels/cuda/elementwise.cu)
- [src/kernels/cuda/iq_kernels.cu](src/kernels/cuda/iq_kernels.cu)
- [src/kernels/cuda/native_bf16.cu](src/kernels/cuda/native_bf16.cu)
- [src/kernels/cuda/native_mmvq.cu](src/kernels/cuda/native_mmvq.cu)
- [src/kernels/cuda/quantize_act.cu](src/kernels/cuda/quantize_act.cu)
- [src/kernels/cuda/s2_expert_grouped.cu](src/kernels/cuda/s2_expert_grouped.cu)
- [src/kernels/cuda/shared_expert.cu](src/kernels/cuda/shared_expert.cu)
- [src/kernels/cuda/verify_kernels.cu](src/kernels/cuda/verify_kernels.cu)

</details>



## Purpose and Scope
This section comprehensively covers the compute kernel subsystem tasked with quantized matrix-vector multiplication (GEMV and MMVQ), activation quantization, and weight dequantization. These kernels underpin the heaviest arithmetic operations in Strata, particularly for the large Q2_0 routed Mixture-of-Experts (MoE) tensors and dense layers, crucial for efficient model execution on GPUs.

Sources: `[include/strata/kernels/native_mmvq.hpp:7-25]()`, `[src/kernels/cuda/native_mmvq.cu:1-12]()`

---

## Bit Converters and Precision Helpers
Strata implements exact bit-level conversions for Brain Float 16 (bf16) and IEEE Float 16 (fp16) types to maintain numerical parity with upstream references, avoiding silent deviations present in CUDA's intrinsic conversions.

- **bf16 conversions** (`bf16_from_f32`, `f32_from_bf16`) perform round-to-nearest-even, preserving correctness in GPU kernels.
- **fp16 conversions** (`f16_from_f32`, `f32_from_f16`) handle normal, subnormal, and overflow regimes with explicit tie-breaking rounding.

### Mermaid Diagram: Bit Conversion Mappings

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["BrainFloat16Conversion"]
        B["Float16PrecisionRounding"]
    end
    subgraph CodeEntitySpace
        C["f32_from_bf16"]
        D["bf16_from_f32"]
        E["f16_from_f32"]
        F["f32_from_f16"]
    end
    A --> C
    A --> D
    B --> E
    B --> F
```
Sources: `[include/strata/kernels/bf16_bits.hpp:38-59]()`, `[include/strata/kernels/f16_bits.hpp:37-94]()`

---

## S-Family and S2 GEMV Kernels
Strata's S-family kernels consolidate quantized formats such as S2, S4, and S8 into uniform code widths and attributes for efficient GPU GEMV:

- **`s2_gemv`** is an optimized non-split GEMV kernel for S2-quantized weights paired with FP16 activations.
- **`s_gemv`** offers a generalized parameter-driven implementation supporting affine and nonlinear codebooks.
- **`s_gemv_split`** partitions the reduction across thread blocks, independent of output width.
- **`s2_gemv_fast`** stages activations in shared memory with constant-memory codebook lookups, accelerating throughput.
- **`s_gemv_q8k`** specializes GEMV over Q8_K quantized activations, leveraging a shared-memory codebook copy to avoid inefficient constant memory divergence.
- **`s2_gemv_q8`** processes GEMV on Q8_0-quantized activation blocks.
- **`s2_expert_grouped`** is a grouped GEMV kernel for GPU expert computation using fused DP4A (dot product 4 byte) instructions over Q2_0 weights and Q8_0 activations.

### Mermaid Diagram: S-Family Kernel Hierarchy and GPU Expert Execution

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        G["GroupedGPUExpertExecution"]
        H["OptimizedS2GEMV"]
    end
    subgraph CodeEntitySpace
        I["gu_kernel"]
        J["row_dot_s2_q8"]
        K["s2_gemv_fast"]
        L["s2_gemv_q8"]
    end
    G --> I
    G --> J
    H --> K
    H --> L
```
Sources: `[include/strata/kernels/s2_gemv.hpp:19-23]()`, `[include/strata/kernels/s2_gemv_q8.hpp:15-20]()`, `[src/kernels/cuda/s2_expert_grouped.cu:1-15]()`, `[src/kernels/cuda/s_gemv.cu:95-100]()`

---

## Native MMVQ, IQ Kernels, and Q8_1 Interleaving
Strata offers native GPU kernels matching llama.cpp’s multi-column quantized matrix-vector operators and integer quantization (i-quant) formats (`IQ1_M`, `IQ2_XXS`, `IQ3_XXS`, `IQ4_NL`). These support efficient multi-token batched execution with:

- **`native_quantize_q8_1`** kernel pre-quantizes FP32 activation vectors into `Q81Block` layouts, recording warp-level max and sum statistics to preserve dynamic range and enable correct dequantization `[src/kernels/cuda/native_mmvq.cu:158-172]()`.
- **`native_q8_1_interleave`** performs a multi-column reordering (fork F4) of Q8_1 activation blocks, optimizing cache locality and throughput for simultaneous token reductions `[src/kernels/mmvq_il_parity.cpp:1-11]()`.
- **`native_mmvq`** dispatches across GGUF-encoded weight formats (Q2_0, Q4_0, Q5_0, Q8_0, Q3_K, Q4_K, Q5_K, Q6_K, IQ4_NL) with stable CUDA kernels supporting multiple columns.
- **`vec_dot_*_q8_1`** are inner dot product routines using fused dot-product instructions (`STRATA_DP4A`), adapted from llama.cpp's vectorized quant routines to handle i-quant codebooks and activation blocks `[src/kernels/cuda/iq_kernels.cu:82-132]()`.
- **`native_mmvq_il`** variants execute interleaved activation rows across warp threads, configured via tuning tables like `mmvq_il_89_resolve` for Ada architectures `[include/strata/core/sm120_series.hpp:89-95]()`.

### Mermaid Diagram: Native MMVQ and Activation Interleaving System

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        M["ActivationQuantizationAndInterleave"]
        N["MultiColumnMatrixVectorMult"]
    end
    subgraph CodeEntitySpace
        O["native_quantize_q8_1"]
        P["native_q8_1_interleave"]
        Q["native_mmvq"]
        R["iq_mmvq"]
    end
    M --> O
    M --> P
    N --> Q
    N --> R
```
Sources: `[include/strata/kernels/native_mmvq.hpp:26-125]()`, `[src/kernels/cuda/native_mmvq.cu:158-172]()`, `[src/kernels/cuda/iq_kernels.cu:82-132]()`, `[src/kernels/mmvq_il_parity.cpp:1-11]()`, `[include/strata/core/sm120_series.hpp:89-95]()`

---

## Dequantization and Activation Quantization
Strata provides utilities to bridge quantized GGUF weights and float32 activations, enabling forward and backward compatibility:

- **Dequantization** calls translate GGUF block formats into FP32 or BF16 buffers usable by GPU kernels:
  - `dequant_s2`: Host-call or GPU-call dequantizer for S2 block-encoded quantization.
  - `dequant_bf16`, `dequant_f16`, `dequant_f32`: Convert various GGUF formats into BF16, FP16, or FP32 arrays.
- **Activation Quantization** kernels:
  - `quantize_q8_0` and `quantize_q8_0_scaled` convert FP32 activations into Q8_0 blocks with optional CPU-matching floating scales.
  - `quantize_q8_1_rows` performs row-wise batch quantization for multi-token inputs, used before `native_mmvq`.
  
These conversions maintain fidelity with the original stored formats, supporting quantized model execution without reconstruction loss.

Sources: `[include/strata/kernels/dequant_bf16.hpp:14-26]()`, `[include/strata/kernels/dequant_s2.hpp:16-16]()`, `[src/kernels/cuda/quantize_act.cu:47-115]()`, `[src/kernels/mmvq_il_parity.cpp:122-123]()`

---

## BF16 GEMV and MMVF Kernels
Strata supports FP16-bf16 fused matrix-vector kernels for dense layers and small projections (e.g., SSM, indexer weights) that do not require quantization, featuring:

- **`bf16_gemv`**: A straightforward GEMV implementation accumulating FP32 outputs from bf16 weights and FP32 activations.
- **`bf16_gemv_split`**: A row-split variant allowing thread block parallelism across output rows.
- **`bf16_f32_mmvf_kernel`** and **`bf16_f32_mmvf_multi_kernel`**: CUDA kernels processing batch MMVF with bf16 weights and FP32 multi-token activations, preserving ordered floating point accumulation and warp reductions for numerical reproducibility.

### Key details:
- The bf16 GEMV kernels match the style and accuracy of llama.cpp’s original kernels.
- Multi-token MMVF reuses a weight row once with multiple activation rows, improving data locality and throughput.

Sources: `[include/strata/kernels/bf16_gemv.hpp:27-46]()`, `[src/kernels/cuda/native_bf16.cu:46-134]()`

---

## SM60 / SM75 Legacy Paths and Fallback Implementations
For older hardware generations (such as Pascal `sm_60`, Volta `sm_70`, and Turing `sm_75`), Strata retains specialized legacy and compatibility execution paths:
- **`STRATA_Q8_SM60`** and related options emulate or optimize vector dot-product instructions (`__dp4a`) on devices lacking native fast hardware support `[docs/OLDER_GPUS.md:25-26]()`.
- BF16 projections are dynamically channeled through FP32 conversion wrappers when native BF16 tensor core instructions are unavailable (e.g., on Pascal and Maxwell architectures) `[docs/OLDER_GPUS.md:24-26]()`.
- Architecture-specific defaults handle feature gating using helpers defined in `[include/strata/core/sm120_series.hpp:31-43]()` and `[src/core/arch_defaults.cpp:13-23]()`.

Sources: `[docs/OLDER_GPUS.md:22-30]()`, `[include/strata/core/sm120_series.hpp:31-43]()`, `[src/core/arch_defaults.cpp:13-23]()`

---

# Overview Diagram: From Natural Language Concepts to Strata Quantized Compute Kernels

```mermaid
graph LR
    subgraph NaturalLanguageConcepts
        A["QuantizedMatrixVectorMultiply"]
        B["ActivationQuantization"]
        C["Dequantization"]
        D["PrecisionHandling"]
        E["MultiTokenExecution"]
    end

    subgraph StrataCodeEntities
        F["s2_gemv / s_gemv / s2_gemv_fast"]
        G["native_quantize_q8_1"]
        H["native_q8_1_interleave"]
        I["native_mmvq and iq_kernels"]
        J["dequant_s2 / dequant_bf16 / quantize_act"]
        K["bf16_gemv / bf16_f32_mmvf_kernel"]
        L["bf16_bits.hpp / f16_bits.hpp (bit converters)"]
    end

    A --> F
    A --> I
    B --> G
    B --> H
    C --> J
    D --> L
    E --> I
    E --> K
```
Sources: Aggregate from all cited source files in this page.

---

# Summary
Strata’s compute kernel suite combines carefully adapted llama.cpp primitives with native optimizations for heterogeneous quantized models, focusing on:

- Precise bit-level float16 and bf16 conversions.
- S-family GEMVs supporting quantized weight and activation formats.
- Multi-column quantized matrix-vector multiplies (MMVQ) with interleaved activation layouts.
- Comprehensive dequantization routines translating GGUF formats to GPU consumable memory.
- BF16 MMVF kernels handling critical dense layer computations directly.
- Compatibility fallback and legacy paths for older microarchitectures (`sm_60`, `sm_70`, `sm_75`).

This infrastructure maximizes throughput and numerical fidelity for large-scale models on consumer GPUs.

---

# References

- Native MMVQ, IQ kernel definitions and dispatch: `[include/strata/kernels/native_mmvq.hpp:1-125]()`
- CUDA MMVQ kernel implementations: `[src/kernels/cuda/native_mmvq.cu:1-184]()`
- IQ kernels and dot product implementations: `[src/kernels/cuda/iq_kernels.cu:1-143]()`
- S-family GEMV kernels: `[include/strata/kernels/s2_gemv.hpp:10-25]()`, `[src/kernels/cuda/s_gemv.cu:95-100]()`
- Dequantization utilities: `[include/strata/kernels/dequant_bf16.hpp:14-26]()`
- Quantize activation CUDA kernels: `[src/kernels/cuda/quantize_act.cu:47-115]()`
- BF16 GEMV and MMVF kernels: `[include/strata/kernels/bf16_gemv.hpp:27-46]()`, `[src/kernels/cuda/native_bf16.cu:46-134]()`
- MMVQ interleave parity and benchmarking: `[src/kernels/mmvq_il_parity.cpp:1-138]()`
- Legacy GPU support and fallback considerations: `[docs/OLDER_GPUS.md:22-30]()`
- SM120 and hardware-specific default resolution rules: `[include/strata/core/sm120_series.hpp:31-95]()`

Sources: Combined from all the above files.

---

# Page: MoE Routing and Expert Kernels

# MoE Routing and Expert Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERTDEC.md](docs/EXPERTDEC.md)
- [include/strata/core/nv_defaults.hpp](include/strata/core/nv_defaults.hpp)
- [include/strata/core/sm120_series.hpp](include/strata/core/sm120_series.hpp)
- [include/strata/hip_compat/cuda_runtime.h](include/strata/hip_compat/cuda_runtime.h)
- [include/strata/kernels/iq_kernels.hpp](include/strata/kernels/iq_kernels.hpp)
- [include/strata/prefill/pf_fused_override.hpp](include/strata/prefill/pf_fused_override.hpp)
- [src/core/nv_defaults.cpp](src/core/nv_defaults.cpp)
- [src/core/nv_defaults_test.cpp](src/core/nv_defaults_test.cpp)
- [src/kernels/cuda/elementwise.cu](src/kernels/cuda/elementwise.cu)
- [src/kernels/cuda/iq_kernels.cu](src/kernels/cuda/iq_kernels.cu)
- [src/kernels/cuda/quantize_act.cu](src/kernels/cuda/quantize_act.cu)
- [src/kernels/cuda/s2_expert_grouped.cu](src/kernels/cuda/s2_expert_grouped.cu)
- [src/kernels/cuda/shared_expert.cu](src/kernels/cuda/shared_expert.cu)
- [src/prefill/moe_fused.cu](src/prefill/moe_fused.cu)
- [src/prefill/moe_fused_iq.cu](src/prefill/moe_fused_iq.cu)

</details>



## Purpose and Scope
This page documents the Mixture of Experts (MoE) routing and expert kernels used in Strata, focusing on the implementation of routing algorithms (`router_top10`, `native_router`), native MoE combination (`native_moe`), the shared expert (`shared_expert`), efficient grouped S2 expert execution (`s2_expert_grouped`), and fused / MMQ expert paths (`moe_fused`, `moe_fused_iq`). These components collectively enable scalable routing and efficient computation across hundreds of experts, optimized for GPU execution and model variants like Qwen3.x-Flash-Next and DeepSeek-V4.1-Flash.

---

## 1. Routing Subsystem and Top-10 Selection

The routing subsystem handles selecting the top-$k$ experts per token based on routing logits, normalizing their weights for downstream expert computation.

### Router Top-10 Kernel (`router_top10`)
- Defined by the contract in `include/strata/kernels/router_top10.hpp` [include/strata/kernels/router_top10.hpp:1-20]().
- Accepts logits for 512 experts per token, selects the top 10 experts and normalizes their scores.
- Implemented in `src/kernels/cuda/router_top10.cu`, using one CUDA block per token.
- Uses warp-level reductions to compute the softmax maximum and sum for numerical stability [src/kernels/cuda/router_top10.cu:39-65]().

### Native Router Optimization (`native_router`)
- An enhanced pinned CUDA implementation for routing found in `include/strata/kernels/native_router.hpp` and defined in `src/kernels/cuda/native_router.cu` [include/strata/kernels/native_router.hpp:1-27](), [src/kernels/cuda/native_router.cu:1-159]().
- Supports both single-token (`native_router_top10`) and multi-token batched execution (`native_router_top10_multi`).
- Implements efficient warp-scan based softmax computation and repeated top-k selection within warps.

```mermaid
---
title: "Router Top-10 Data Flow"
---
graph TD
    L["logits [n_tokens, 512]"] --> RT["router_top10_kernel"]
    RT --> SOFTMAX["Softmax(logits)"]
    SOFTMAX --> TOPK["Top-10 Indices and Scores"]
    TOPK --> RENORM["Renormalize weights with lower clamp"]
    RENORM --> OUT["Outputs: ids (int32), weights (float32)"]
```
Sources:  
`include/strata/kernels/router_top10.hpp:1-20`  
`src/kernels/cuda/router_top10.cu:10-70`  
`include/strata/kernels/native_router.hpp:1-27`  
`src/kernels/cuda/native_router.cu:1-159`  

---

## 2. MoE Combination and Native MoE Routing Kernel

Selected expert outputs must be combined, weighted by router probabilities, and optionally aggregated with a shared expert output.

### Native MoE Combine (`native_moe_combine`)
- Declared in `include/strata/kernels/native_moe.hpp` and defined in `src/kernels/cuda/native_moe.cu` [include/strata/kernels/native_moe.hpp:1-37](), [src/kernels/cuda/native_moe.cu:30-150]().
- Combines up to $k=15$ expert outputs per token.
- Weighted sum computed with each partial product rounded separately and accumulated with FMAs in expert order.
- One-dimensional kernel launches with one block per token, threading over embedding dimensions.
- Supports a gated combine variant where the shared expert output is scaled by a sigmoid gate logit during combination.
- Vectorized `float4` kernel variants (`combine_k10_vec4`, `combine_k10_vec4_hits`) exist for 10-expert combinations for better memory coalescing [src/kernels/cuda/native_moe.cu:66-140]().

```mermaid
---
title: "Native MoE Combination and Expert Aggregation"
---
graph LR
    parts["Expert outputs parts [k, n_embd]"] --> COMB["native_moe_combine_kernel"]
    weights["Router weights [k]"] --> COMB
    shared["Shared expert output n_embd (optional)"] --> COMB
    COMB --> out["Combined output [n_embd]"]
```
Sources:  
`include/strata/kernels/native_moe.hpp:1-38`  
`src/kernels/cuda/native_moe.cu:30-150`  

---

## 3. Shared Expert Pipeline

Every token independently accesses the shared expert, which applies a SwiGLU gating mechanism and a scalar gate.

### Algorithm and Mechanics
- Compute:
  1. \( h = \text{silu}(x \cdot W_{\text{gate\_shexp}}^T) \odot (x \cdot W_{\text{up\_shexp}}^T) \) where silu acts on gate input, not up.
  2. \( h = h \cdot W_{\text{down\_shexp}}^T \).
  3. Compute scalar gate: \( g = \sigma(x \cdot w_{\text{gate\_inp\_shexp}}) \) where \(w_{\text{gate\_inp\_shexp}}\) is a vector \((n_{\text{embd}})\) producing a scalar per token.
  4. Output: \( y = h \cdot g \).

### Implementation Details
- Implemented in CUDA in `src/kernels/cuda/shared_expert.cu` [src/kernels/cuda/shared_expert.cu:1-129]() using:
  - `swiglu_kernel` and `native_swiglu_kernel`: apply silu gating and elementwise multiplication [src/kernels/cuda/shared_expert.cu:56-71]().
  - `scalar_gate_kernel`: computes the scalar gate using a warp-level double-precision reduction for numeric accuracy [src/kernels/cuda/shared_expert.cu:112-127]().
- The scalar gate kernel uses BF16 weights and BF16 input activations internally to match CPU activation precision [src/kernels/cuda/shared_expert.cu:97-105]().

```mermaid
---
title: "Shared Expert Execution Pipeline"
---
graph TD
    x["Input tokens x [nt, n_embd]"] --> GATE_PROJ["x @ W_gate_shexp^T"]
    x --> UP_PROJ["x @ W_up_shexp^T"]
    GATE_PROJ --> SILU["Silu Activation"]
    SILU --> ELEM_MUL["Elementwise Multiply with UP_PROJ output"]
    ELEM_MUL --> DOWN_PROJ["Multiply by W_down_shexp^T"]
    x --> SCALAR_GATE["x @ w_gate_inp_shexp"]
    SCALAR_GATE --> SIGMOID["Sigmoid Scalar Gate g"]
    DOWN_PROJ --> SCALE["Scale by gate g per token"]
    SCALE --> OUTPUT["Shared Expert Output"]
```
Sources:  
`src/kernels/cuda/shared_expert.cu:1-129`  

---

## 4. Grouped S2 Expert Kernel Engine (`s2_expert_grouped`)

The S2 expert kernel synthesizes grouped execution of multiple tokens' experts together to optimize throughput and exploit warp-level parallelism on GPU.

### Motivation and Implementation Highlights
- Defined in `include/strata/kernels/s2_expert_grouped.hpp` and `src/kernels/cuda/s2_expert_grouped.cu` [include/strata/kernels/s2_expert_grouped.hpp:1-120](), [src/kernels/cuda/s2_expert_grouped.cu:1-122]().
- Uses INT8 dot products via `STRATA_DP4A` instructions combined with FP16 scales for weights and activations [src/kernels/cuda/s2_expert_grouped.cu:68-107]().
- Computes separate sums for gate and up rows before applying SwiGLU multiplication.
- Reduces partial sums with warp-level shuffle instructions (`warp_sum`) [src/kernels/cuda/s2_expert_grouped.cu:109-113]().

```mermaid
---
title: "Grouped S2 Expert Execution Space"
---
graph TD
    MH["moe_hit_select: token-expert pairs"] --> IDX["slot and destination indexing"]
    IDX --> S2_KERNEL["moe_hit_grouped_s2_dev kernel"]
    S2_KERNEL --> GU["Gate and Up weighted GEMV via DP4A"]
    GU --> SWIGLU["SwiGLU elementwise multiply"]
    SWIGLU --> QUANTIZE["Quantize activation (Q8_0)"]
    QUANTIZE --> DOWN["Down projection GEMV"]
    DOWN --> HIT_ADD["moe_hit_add Scatter-Add results"]
```
Sources:  
`include/strata/kernels/s2_expert_grouped.hpp:1-120`  
`src/kernels/cuda/s2_expert_grouped.cu:1-122`  

---

## 5. Fused and MMQ Expert Paths

Strata supports specialized fused kernels for expert prefill and hit quantization (`moe_fused`, `moe_fused_iq`), enhancing throughput by leveraging tensor-core operations and fused quantization.

### Arithmetic and Architecture
- Evaluates sums of the form \(\sum_j w_j x_j = d_w \cdot d_x \cdot \sum_j q_j a_j\) where \(d_w, d_x\) are FP16 scales for weights and activations.
- Uses a magic scale bias constant `0x4B400000` (`1.5 * 2^23`) to convert int32 dot products into float directly without intermediate rounding [src/prefill/moe_fused_iq.cu:4-13](), [src/prefill/moe_fused.cu:5-13]().
- Quantizes activations in parallel with `quant_act_kernel` (`src/prefill/moe_fused.cu`) and `quantize_act_native` (`src/prefill/moe_fused_iq.hpp`) [src/prefill/moe_fused.cu:83-107](), [include/strata/prefill/moe_fused_iq.hpp:33-40]().
- `src/prefill/moe_fused.cu` implements fused Q2_0 expert paths with GPU-side grouping [src/prefill/moe_fused.cu:1-142]().
- `src/prefill/moe_fused_iq.cu` implements fused i-quant (IQ2, IQ3, IQ4, Q4_K, etc.) expert paths [src/prefill/moe_fused_iq.cu:1-118]().

Sources:  
`src/prefill/moe_fused.cu:1-142`  
`src/prefill/moe_fused_iq.cu:1-118`  
`include/strata/prefill/moe_fused.hpp:1-82`  
`include/strata/prefill/moe_fused_iq.hpp:1-48`  

---

## Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
---
title: "Natural Language to Code Entity Mapping for MoE Kernels"
---
graph TD
    NL_ROUTING["Top-k MoE Routing"] --> CTL1["router_top10 (include/strata/kernels/router_top10.hpp)"]
    NL_ROUTING --> CUDA_ROUTER["native_router (src/kernels/cuda/native_router.cu)"]
    NL_COMBINE["Weighted Expert Combination"] --> NATIVE_MOE["native_moe_combine (src/kernels/cuda/native_moe.cu)"]
    NL_SHARED["Shared Expert SIMD Path"] --> SHARED_EXP["shared_expert (src/kernels/cuda/shared_expert.cu)"]
    NL_S2_GROUPED["Grouped S2 Expert Execution"] --> S2_GROUPED["s2_expert_grouped (src/kernels/cuda/s2_expert_grouped.cu)"]
    NL_FUSED["Fused/MMQ Expert Paths"] --> MOE_FUSED["moe_fused_iq/moe_fused (src/prefill/*moe_fused*.cu)"]
```
Sources:  
`include/strata/kernels/router_top10.hpp:1-20`  
`src/kernels/cuda/router_top10.cu:10-70`  
`include/strata/kernels/native_router.hpp:1-27`  
`src/kernels/cuda/native_router.cu:1-159`  
`include/strata/kernels/native_moe.hpp:1-38`  
`src/kernels/cuda/native_moe.cu:30-150`  
`src/kernels/cuda/shared_expert.cu:1-129`  
`include/strata/kernels/s2_expert_grouped.hpp:1-120`  
`src/kernels/cuda/s2_expert_grouped.cu:1-122`  
`src/prefill/moe_fused.cu:1-142`  
`src/prefill/moe_fused_iq.cu:1-118`  

---

## Summary Table: Key Functions and Their Roles

| Component                  | Key Function(s)/Class                | Source File                             | Role                                                      |
|----------------------------|------------------------------------|---------------------------------------|-----------------------------------------------------------|
| Router Top-10              | `router_top10`, `router_top10_kernel` | `src/kernels/cuda/router_top10.cu`    | Selects top 10 experts per token with normalized weights. |
| Native Router              | `native_router_top10`, `route_topk` | `src/kernels/cuda/native_router.cu`   | Optimized pinned CUDA router with multi-token support.    |
| Native MoE Combine         | `native_moe_combine`, `combine`    | `src/kernels/cuda/native_moe.cu`      | Weighted reduction of expert outputs with optional gating.|
| Shared Expert              | `swiglu_kernel`, `scalar_gate_kernel` | `src/kernels/cuda/shared_expert.cu`   | Independent SwiGLU gating and scalar gating per token.    |
| Grouped S2 Expert          | `row_dot_s2_q8`, `moe_hit_grouped_s2_dev` | `src/kernels/cuda/s2_expert_grouped.cu` | Efficient grouped execution of S2 experts on GPU using DP4A.|
| Fused/MMQ Expert Paths     | `experts`, `experts_native`         | `src/prefill/moe_fused*.cu`           | Fused quantization and dot products for fast expert eval. |

Sources:  
`include/strata/kernels/router_top10.hpp:1-20`  
`src/kernels/cuda/router_top10.cu:10-70`  
`include/strata/kernels/native_router.hpp:1-27`  
`src/kernels/cuda/native_router.cu:1-159`  
`include/strata/kernels/native_moe.hpp:1-38`  
`src/kernels/cuda/native_moe.cu:30-150`  
`src/kernels/cuda/shared_expert.cu:1-129`  
`include/strata/kernels/s2_expert_grouped.hpp:1-120`  
`src/kernels/cuda/s2_expert_grouped.cu:1-122`  
`src/prefill/moe_fused.cu:1-142`  
`src/prefill/moe_fused_iq.cu:1-118`

---

# Page: Attention, RoPE and KV Cache Kernels

# Attention, RoPE and KV Cache Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AMD_HIP.md](docs/AMD_HIP.md)
- [include/strata/core/amd_community.hpp](include/strata/core/amd_community.hpp)
- [include/strata/hip_compat/intrinsics.hpp](include/strata/hip_compat/intrinsics.hpp)
- [include/strata/kernels/qsa_prompt_attn.hpp](include/strata/kernels/qsa_prompt_attn.hpp)
- [include/strata/prefill/gemm.hpp](include/strata/prefill/gemm.hpp)
- [src/core/amd_community_test.cpp](src/core/amd_community_test.cpp)
- [src/kernels/cuda/qsa_prompt_attn.cu](src/kernels/cuda/qsa_prompt_attn.cu)
- [src/kernels/cuda/qsa_select.cu](src/kernels/cuda/qsa_select.cu)
- [src/prefill/gemm.cu](src/prefill/gemm.cu)
- [tests/cuda/pa_bench.cpp](tests/cuda/pa_bench.cpp)
- [tools/hip/gfx1030-rocblas-5.2.0.dabb6df2b98-dirty.txt](tools/hip/gfx1030-rocblas-5.2.0.dabb6df2b98-dirty.txt)
- [tools/hip/gfx1030-rocblas-5.4.0.ad84daa81c.txt](tools/hip/gfx1030-rocblas-5.4.0.ad84daa81c.txt)

</details>



This page provides a detailed technical overview of the core attention computation kernels within Strata, focusing on the Query-Selected Attention (QSA) family (including select, score, indexer, prompt_attn, decode_attn), the native FlashAttention adapter, Rotary Position Embeddings (RoPE, M-RoPE, rope scaling), quantized KV cache schemes (`kv_q8`, `kv_q4`, and `kv_stream`), KVA planning (`STRATA_KVA`), and the `dflash2` subsystem. These kernels support large-scale transformer models with very long contexts (up to 262K tokens) on consumer hardware via memory-optimized data flows.

---

## 1. QSA Family: Select, Score, Indexer, Prompt Attention, Decode Attention

### Overview and Geometry

The QSA family implements a sparse query-selected attention mechanism optimized for long contexts, where queries attend only to a subset of relevant token keys. The mechanism first scores blocks of pooled keys, then selects the top-K scoring cells to attend, reducing memory and computation complexity substantially.

**Core shapes and parameters** are encapsulated in the `QsaShapes` struct, with constants from `include/strata/kernels/qsa.hpp` [include/strata/kernels/qsa.hpp:1-40]():
- `n_head = 24`: Total query attention heads.
- `n_head_kv = 2`: Key/value heads.
- `head_dim = 256`: Dimension per attention head.
- `n_rot = 64`: Number of rotary dimensions.
- `idx_dim = 128`, `idx_block = 4`: Dimensions and block sizes relevant to indexer scoring and selection.

### Step State and CUDA Graphs

Strata accommodates changing sequence state per token (position, active KV cells, completed blocks, selection width) using a device-resident single-step array (`steps`) with fixed layout indices:
```cpp
step[0] = pos;    // Absolute token position
step[1] = n_kv;   // Number of active cached KV cells (pos+1)
step[2] = n_bid;  // Number of completed indexer blocks
step[3] = width;  // Selection width (top-K)
```
This array is passed to kernels to avoid host scalar argument dependencies inside CUDA graph captures [include/strata/kernels/qsa.hpp:28-46]().

### Key Kernels and Functions

- **Weighted RMSNorm**: `native_qsa_rms_norm_weighted` executes per-row RMS normalization with weighting and gamma scaling [include/strata/kernels/native_qsa.hpp:18-27]().
- **Gate Application**: Split heads are gated by a sigmoid after attention via `native_qsa_gate_apply` [include/strata/kernels/native_qsa.hpp:26-32]().
- **Indexer Append & RoPE Application**:
  * `native_qsa_indexer_append` stores raw keys in tail slots, pools block keys applying weighted RMSNorm, and applies rotary positional encoding [include/strata/kernels/native_qsa_indexer.hpp:21-33]().
  * The CUDA implementation (`append_kernel`) executes pooling and RoPE concurrently per-token and per-block [src/kernels/cuda/native_qsa_indexer.cu:45-113]().
- **Block Scoring and Top-K Selection**:
  * `qsa_block_scores` calculates per-block attention scores by summing ReLU of dot products between query index vectors and pooled keys [include/strata/kernels/qsa_select.hpp:25-31](), implemented in CUDA via `block_scores_kernel` [src/kernels/cuda/qsa_select.cu:35-62]().
  * `qsa_block_topk` performs a 4-pass radix select using `block_topk_kernel` [src/kernels/cuda/qsa_select.cu:64-160]().
  * Tensor core optimized scoring (`qsa_block_scores_tc`) leverages TF32 MMAs [include/strata/kernels/qsa_select.hpp:55-60]().
- **Prompt Attention and Decode Attention**:
  * `qsa_prompt_attn_batch` uses tensor cores and MMA instructions for prompt-time attention across int8, fp16, or q4_0 KV formats [include/strata/kernels/qsa_prompt_attn.hpp:25-30](), implemented via `prompt_attn_kernel` [src/kernels/cuda/qsa_prompt_attn.cu:119-132]() utilizing aligned `mma16816` routines [src/kernels/cuda/qsa_prompt_attn.cu:57-73]().
  * `qsa_decode_attn_batch` reads from KV pools directly without gather copies, handling overlapping partial sums with softmax rescaling [include/strata/kernels/qsa_decode_attn.hpp:1-14]().

### Diagram: QSA Attention Pipeline — Natural Language to Code Entity Space
```mermaid
graph TD
    QueryProj[""Query Projections""] --> NativeRMSNorm["include/strata/kernels/native_qsa.hpp\nnative_qsa_rms_norm_weighted"]
    IndexerTail[""Indexer Tail Storage & Pooling""] --> NativeIndexerAppend["include/strata/kernels/native_qsa_indexer.hpp\nnative_qsa_indexer_append"]
    NativeIndexerAppend --> AppendKernel["src/kernels/cuda/native_qsa_indexer.cu\nappend_kernel"]

    BlockScoring[""Block Scores (ReLU sum)""] --> QsaBlockScores["include/strata/kernels/qsa_select.hpp\nqsa_block_scores"]
    QsaBlockScores --> BlockScoresKernel["src/kernels/cuda/qsa_select.cu\nblock_scores_kernel"]
    QsaBlockScores --> QsaBlockScoresTc["include/strata/kernels/qsa_select.hpp\nqsa_block_scores_tc"]

    TopKSelection[""Top-K Block Selection""] --> QsaBlockTopk["include/strata/kernels/qsa_select.hpp\nqsa_block_topk"]
    QsaBlockTopk --> BlockTopkKernel["src/kernels/cuda/qsa_select.cu\nblock_topk_kernel"]

    GateApp[""Gate Application""] --> NativeGateApply["include/strata/kernels/native_qsa.hpp\nnative_qsa_gate_apply"]

    PromptAttn[""Prompt Attention (Tensor Cores)""] --> PromptKernel["src/kernels/cuda/qsa_prompt_attn.cu\nprompt_attn_kernel"]
    DecodeAttn[""Decode Attention (Split-K)""] --> DecodeKernel["src/kernels/cuda/qsa_decode_attn.cu\nattn_chunk_kernel"]
```
Sources: [include/strata/kernels/qsa.hpp](), [include/strata/kernels/native_qsa.hpp](), [include/strata/kernels/native_qsa_indexer.hpp](), [include/strata/kernels/qsa_select.hpp](), [src/kernels/cuda/qsa_select.cu](), [src/kernels/cuda/native_qsa_indexer.cu](), [include/strata/kernels/qsa_prompt_attn.hpp](), [src/kernels/cuda/qsa_prompt_attn.cu](), [src/kernels/cuda/qsa_decode_attn.cu]()

---

## 2. Native FlashAttention Kernel

Strata includes a short-context FlashAttention adapter that avoids the memory and synchronization overheads of traditional attention kernels.
- `native_flash_attn_short_step` provides a pinned CUDA kernel for FP16 attention over prompt queries and KV caches of shape `Q24x256`, `KV2x256` [include/strata/kernels/native_flash_attn.hpp:11-16]().
- Operates without intermediate memory allocation or rewriting KV cache data, supporting optional mask broadcasting.

Sources: [include/strata/kernels/native_flash_attn.hpp]()

---

## 3. RoPE, M-RoPE and RoPE Scaling

### NEOX-Style RoPE & Scaling
Strata implements a partial NEOX-style rotary positional encoding where only the first `n_rot` channels (usually 64 of 256) are rotated:
```cpp
(a, b) -> (a * c - b * s, a * s + b * c)
```
over pairs `(i, i + n_rot/2)` [include/strata/kernels/rope.hpp:21-37](). Cosine/sine lookup tables (`RopeTab`) are precomputed at session initialization. RoPE scaling parameters (such as YaRN or linear frequency scaling factors) are applied dynamically via `rope_scaled_angle`.

### Multimodal M-RoPE
Multimodal rotary (M-RoPE) supports interleaved sectors of dimensions using types like `LLAMA_ROPE_TYPE_IMROPE` [include/strata/kernels/mrope.hpp:3-14](). Spatial coordinates expand to independent streams (`h = p + y`, `w = p + x`), and device-resident GMP tables map each cell to its rotary sectors.

Sources: [include/strata/kernels/rope.hpp](), [include/strata/kernels/native_rope.hpp](), [include/strata/kernels/mrope.hpp](), [src/kernels/cuda/native_rope.cu]()

---

## 4. Quantized KV Cache (`kv_q8`, `kv_q4`)

### Format and Hybrid Mode
- **`kv_q8`**: Compresses 256-element K/V vectors into `int8_t` codes with an FP16 scale factor per 64 values, reducing storage from 2048 bytes to ~1056 bytes per token [include/strata/kernels/kv_q8.hpp:3-9]().
- **`kv_q4`**: Implements `Q4_0` 4-bit quantization, storing 32 elements per block with an FP16 scale `d` and packed 4-bit codes (`block_q4_0`) [include/strata/kernels/kv_q4.hpp:16-19]().
- **Hybrid K8V4**: Combines int8 for K and Q4_0 for V for optimized memory consumption without significant accuracy loss.

Sources: [include/strata/kernels/kv_q8.hpp](), [include/strata/kernels/kv_q4.hpp](), [src/kernels/kv_hybrid_parity.cpp]()

---

## 5. KV Stream Kernels

The KV streaming subsystem handles continuous streaming of KV data, cache entry replacement, page table management, and clock-sweep sweeps.
- `kv_stream_q8_prefill` and `kv_stream_q4_prefill` manage quantized streaming [include/strata/kernels/kv_stream.hpp:11-17]().
- `resolve_kernel` handles block resolution for prefill/decode, LRU/clock-sweep replacement, and page table address updates [src/kernels/cuda/kv_stream.cu:89-155]().

Sources: [include/strata/kernels/kv_stream.hpp](), [src/kernels/cuda/kv_stream.cu]()

---

## 6. KVA Planning (Approximate Late-Layer State)

KVA ("approximate late-layer state", enabled via `STRATA_KVA=1`) is an opt-in optimization for long cold prompts [docs/KVA.md:1-8]().
- **Mechanism**: Reads a long prompt exactly through early layers, but for late layers (default starting at layer 36 of 48, configured via `STRATA_KVA_SPLIT`), it builds **only their recurrent state** (GDN recurrence, convolution history, QSA K/V pages, and indexer keys) while skipping attention output, output projection, and MoE expert transfers [include/strata/prefill/kva.hpp:1-21]().
- **Tail Preservation**: The final `suffix` positions (default 2048 tokens, configured via `STRATA_KVA_SUFFIX`) are always read fully and exactly [docs/KVA.md:60-62]().
- **Guard Rails**: KVA is restricted to specific measured model shapes (e.g., 48 layers / 512 experts), single-GPU executions without batch slots or peer devices, and cold prompts exceeding `STRATA_KVA_MIN_PROMPT` (4096 tokens) [docs/KVA.md:43-55]().

Sources: [docs/KVA.md](), [include/strata/prefill/kva.hpp](), [src/prefill/kva_test.cpp]()

---

## 7. DFlash2 Subsystem

The `dflash2` subsystem coordinates advanced speculative decoding and auxiliary draft token generation routines.
- It interfaces with draft policies and speculative verification loops to accelerate token throughput per verification round.
- Manages specialized device buffers and launch configurations for speculative proposal generation.

Sources: [include/strata/core/dflash2.hpp](), [src/core/dflash2.cpp]()

---

### Diagram: Attention, RoPE and KV Cache System Relationships
```mermaid
graph TB
    subgraph "QSA Pipeline"
        A1["native_qsa_indexer_append\n(src/kernels/cuda/native_qsa_indexer.cu)"]
        A2["qsa_block_scores\n(include/strata/kernels/qsa_select.hpp)"]
        A3["qsa_block_topk\n(include/strata/kernels/qsa_select.hpp)"]
        A4["qsa_prompt_attn_batch\n(include/strata/kernels/qsa_prompt_attn.hpp)"]
        A5["qsa_decode_attn_batch\n(include/strata/kernels/qsa_decode_attn.hpp)"]
    end

    subgraph "RoPE & KV Cache"
        B1["native_rope_apply\n(src/kernels/cuda/native_rope.cu)"]
        C1["kv_append_q8_step\n(include/strata/kernels/kv_q8.hpp)"]
        C2["kv_append_q4_step\n(include/strata/kernels/kv_q4.hpp)"]
        C3["resolve_kernel\n(src/kernels/cuda/kv_stream.cu)"]
    end

    subgraph "KVA & Speculation"
        D1["kva_config_from_env\n(include/strata/prefill/kva.hpp)"]
        D2["dflash2 execution\n(include/strata/core/dflash2.hpp)"]
    end

    B1 --> A1
    C1 --> A4
    C2 --> A4
    C3 --> C1
    C3 --> C2
    D1 --> A4
```
Sources: [include/strata/kernels/qsa.hpp](), [src/kernels/cuda/native_qsa_indexer.cu](), [include/strata/kernels/qsa_select.hpp](), [include/strata/kernels/qsa_prompt_attn.hpp](), [include/strata/kernels/qsa_decode_attn.hpp](), [src/kernels/cuda/native_rope.cu](), [include/strata/kernels/kv_q8.hpp](), [include/strata/kernels/kv_q4.hpp](), [src/kernels/cuda/kv_stream.cu](), [include/strata/prefill/kva.hpp](), [include/strata/core/dflash2.hpp]()

---

# Page: Gated Recurrence, GDN, Elementwise and Sampling

# Gated Recurrence, GDN, Elementwise and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/gdn_chunk_bench.cpp](bench/gdn_chunk_bench.cpp)
- [docs/GDN_CONTRACT.md](docs/GDN_CONTRACT.md)
- [include/strata/kernels/fused_gr.hpp](include/strata/kernels/fused_gr.hpp)
- [include/strata/prefill/gdn_probe.hpp](include/strata/prefill/gdn_probe.hpp)
- [src/kernels/cpu/native_hadamard_test.cpp](src/kernels/cpu/native_hadamard_test.cpp)
- [src/kernels/cuda/fused_gr.cu](src/kernels/cuda/fused_gr.cu)
- [src/kernels/gdn_chunk_parity.cpp](src/kernels/gdn_chunk_parity.cpp)
- [src/kernels/gr_v3_screen.cpp](src/kernels/gr_v3_screen.cpp)
- [src/kernels/hc_persist_parity.cpp](src/kernels/hc_persist_parity.cpp)
- [src/kernels/mmvq_il_parity.cpp](src/kernels/mmvq_il_parity.cpp)
- [src/prefill/gdn_harness.cu](src/prefill/gdn_harness.cu)
- [src/prefill/gdn_tc.cuh](src/prefill/gdn_tc.cuh)
- [src/prefill/kernels.cu](src/prefill/kernels.cu)
- [tests/gdn/gdn_fixture.hpp](tests/gdn/gdn_fixture.hpp)
- [tools/test_func_attr_scope.py](tools/test_func_attr_scope.py)

</details>



This page details the implementation of Gated Recurrence (GR), Gated Delta-Net (GDN) including fused, chunked, and tensor-core variants, elementwise arithmetic glue kernels, the sampler chain, and coupled draft sampling within Strata’s kernel layer. These components bridge compute-heavy projection engines with execution graphs, recurrence states, and token selection.

---

## 1. Gated Residual (GR) and Hyper-Connection Subsystems

The Gated Residual subsystem implements Qwen-style hyper-connections (`hc`), managing a stack of residual streams rather than a single residual vector. It collapses streams via RMS normalization and gating in `gr_read`, followed by projection reads (`down`) and writes (`up`), recombining outputs with residual injections using learned scaled sigmoid gates.

### Key Data Structures and Configuration

- **`FusedGrArgs`** specifies the arguments for fused hyper-connection reads, holding pointers for state `R`, residuals, mixing outputs (`mixed`), workspaces (`lo`, `rs`), and optional Q8/quantized weight variants (`q8_down`, `q8_up`, `q8_inject`, `s_down`, `s_up`):
  [include/strata/kernels/fused_gr.hpp:26-54]()

- **Warp-Level Reductions (`warp_sum8`)**: Optimizes parallel sums across 8 independent values per lane using bitwise butterfly shuffling (`__shfl_xor_sync`), reducing instruction overhead during stream reduction:
  [src/kernels/cuda/fused_gr.cu:59-77]()

- **Weight-Prefetch Screening (`gr_v3_screen.cpp`)**: Evaluates v3 hyper-connection read variants with L2 cache flushing (`sets` copies of 13 MB layers) to benchmark cold-cache read latency under distinct prefetch masks:
  [src/kernels/gr_v3_screen.cpp:1-50]()

### Implementation Highlights

- **Activation conversions** between float32 and BF16 ensure precise numerical matching with reference Python arithmetic.
- **Weighted RMSNorm** computes per-stream normalization, reducing over embedding dimensions to produce normalized activations scaled by learned weights.
- **Projection reads (`down`)** use BF16 / quantized GEMV with optimized warp allocation to preserve row layout and memory coalescing.
- **Fused GR kernels (`fused_gr_read`)** combine down-projection, SiLU activation, and gate calculations to minimize kernel launch overhead and memory bandwidth.

### Dataflow Summary

- Input residual streams undergo weighted RMSNorm → BF16 conversion → down-projection (GEMV) → SiLU gating with scaled sigmoid on gate activations → gated summation to produce `mixed` outputs.
- Mixed outputs combine with residual injections for subsequent layers.

Sources: `include/strata/kernels/fused_gr.hpp`, `src/kernels/cuda/fused_gr.cu`, `src/kernels/gr_v3_screen.cpp`

---

## 2. Gated Delta-Net (GDN) Non-Projection, Chunked, and Tensor-Core Recurrence

The GDN subsystem handles stateful recurrences over query/key/value-like token states separate from attention. It performs rank-1 updates and causal 4-tap convolution recurrences on GPU with dedicated native, fused, and preprocessing kernels.

### Core Geometry and Layout

- Shapes and dimensions follow model defaults: $S = 128$ (head size), $H_K = 16$ (key heads), $H_V = 48$ (value heads), with channels $C = 2 \cdot H_K \cdot S + H_V \cdot S = 10240$:
  [tests/gdn/gdn_fixture.hpp:26-27](), [docs/GDN_CONTRACT.md:7-12]()

### Tensor-Core GDN Recurrence (`gdn_tc.cuh`)

- **Tensor-Core Scan (`STRATA_GDN_TC=1`)**: Evaluates chunked DeltaNet recurrence on tensor cores ($sm\_80+$), mapping state slices to MMA `A` operands and keeping them in registers across tokens:
  [src/prefill/gdn_tc.cuh:1-37]()

- **Scratch and Memory Planning**: `GtcScratch` allocates device-resident buffers (`gdn_tc_scratch()`) for staging $T$, $P$, $K$, and $Q$ images in FP16 alongside scaling factors:
  [src/prefill/gdn_tc.cuh:62-91]()

### Dispatch and Probing (`gdn_probe.hpp`)

- **`GdnProbe` Struct**: Allows tests and benchmarks to force specific GDN execution paths (`kGdnKeyHead`, `kGdnChunked`, `kGdnTc`, `kGdnTcSplit`) or inspect the fallback reason when an ineligible path is requested:
  [include/strata/prefill/gdn_probe.hpp:29-44]()

- **Production Dispatch**: Dynamically selects between tensor-core scan (`gdn_rec_tc`), chunked scan (`gdn_rec_chunked`), key-head kernels (`gdn_rec_kh_kernel`), or pipelined column kernels based on architecture capability flags and sequence length $T$:
  [docs/GDN_CONTRACT.md:62-73]()

Sources: `src/prefill/kernels.cu`, `src/prefill/gdn_tc.cuh`, `include/strata/prefill/gdn_probe.hpp`, `docs/GDN_CONTRACT.md`, `tests/gdn/gdn_fixture.hpp`

---

## 3. Elementwise Operations and Layer Glue Kernels

Strata provides elementwise kernels that serve as compute glue between dense projection layers and per-token gating/activation layers.

### Notable Elementwise Functions

- **`embedding_gather()`**: Asynchronously gathers quantized embedding rows from device memory buffers.
- **`gdn_gate()`**: Computes gating function as softplus plus scaling: `softplus(alpha + dt) * ssm_a`.
- **`scale_inplace()`**: Scales a float array by a scalar multiplier in-place.
- **`add_inplace()`**: Accumulates GPU expert outputs and CPU offload misses atomically and concurrently (`dst[i] += src[i]`).
- **`f32_to_f16_bulk()` and `f32_to_bf16_bulk()`**: Bulk conversions with round-to-nearest-even semantics from float32 to half-precision and BF16.
- **`silu_inplace()`**: Applies SiLU activation function $x / (1 + \exp(-x))$ in-place.
- **`rms_norm_weighted()`**: Performs root-mean-square weighted normalization reducing over the last dimension.

### Stream Synchronization Primitives

- **`doorbell_ring()`** and **`doorbell_wait()`** perform lightweight host-device synchronization over mapped pinned host memory, avoiding expensive driver overheads and enabling asynchronous work handoff among CUDA streams.
- The generic **`elementwise_kernel`** launched on CUDA applies arbitrary elementwise transformations written as device lambdas or function pointers.

Sources: `include/strata/kernels/elementwise.hpp`, `src/kernels/cuda/elementwise.cu`

---

## 4. Sampler Chain and Coupled Draft Sampling

Sampling runs as a post-processing kernel over logits to produce final token choices following a defined pipeline:

    penalties → top_k → top_p → min_p → temperature → pick

### Sampler Parameters and Pipeline

- **`SamplerParams`** contain tuning parameters for sampling including `top_k`, `top_p`, `min_p`, `temperature`, repetition penalties, and PRNG counter states:
  [include/strata/kernels/sampler.hpp:15-30]()

- **`sample_tokens()`** launches the sampling kernel chain on device memory:
  [include/strata/kernels/sampler.hpp:40-45]()

### Key Sampling Implementation Details

- **Philox Counter-based PRNG** produces reproducible uniform draws used for stochastic sampling.
- Penalties adjust logits based on token history counts and frequency.
- A Gumbel-max pick alternative aligns draft and target stochasticity to improve coupled sampling agreement.

### Coupled Draft Sampling (`STRATA_SPEC_COUPLED`)

- The `MtpDrafter` class enables coupled draft sampling where draft proposals use the target model’s own sampling distribution with synchronized uniform draws.
- This correlates drafts and target picks, increasing speculative decoding acceptance rates.
- The system maintains device ring buffers aligned to draft and verify windows.

Sources: `include/strata/kernels/sampler.hpp`, `src/kernels/cuda/sampler.cu`, `include/strata/core/mtp.hpp`

---

## 5. Architectural Dataflow and System Mapping

These diagrams bridge Strata’s natural language level descriptions of layers and sampling with concrete code symbols and GPU kernels.

### Diagram 1: Natural Language to Code Entity Space (GR and GDN Subsystems)

```mermaid
graph TD
    NL_GR["Hyper-Connection Stack Mix"] --> CC_GR["strata::kernels::fused_gr_read"]
    NL_NORM["Weighted RMS Normalization"] --> CC_NORM["strata::kernels::native_gr_rms_norm_weighted"]
    NL_GDN["Delta-Rule Recurrence Step"] --> CC_GDN["strata::kernels::gdn_step"]
    NL_TC["Tensor-Core GDN Scan"] --> CC_TC["strata::kernels::gdn_rec_tc"]
    
    CC_GR --> WS["strata::kernels::FusedGrArgs"]
    CC_GDN --> SH["strata::prefill::GdnProbe"]

    style NL_GR fill:#fff,stroke:#000,stroke-width:1px
    style NL_NORM fill:#fff,stroke:#000,stroke-width:1px
    style NL_GDN fill:#fff,stroke:#000,stroke-width:1px
    style NL_TC fill:#fff,stroke:#000,stroke-width:1px
    style CC_GR fill:#fff,stroke:#000,stroke-width:1px
    style CC_NORM fill:#fff,stroke:#000,stroke-width:1px
    style CC_GDN fill:#fff,stroke:#000,stroke-width:1px
    style CC_TC fill:#fff,stroke:#000,stroke-width:1px
    style WS fill:#fff,stroke:#000,stroke-width:1px
    style SH fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `include/strata/kernels/fused_gr.hpp`, `src/kernels/cuda/fused_gr.cu`, `include/strata/prefill/gdn_probe.hpp`, `src/prefill/gdn_tc.cuh`

---

### Diagram 2: Natural Language to Code Entity Space (Elementwise Glue and Sampler Chain)

```mermaid
graph TD
    NL_GLUE["Asynchronous Stream Handoff / Doorbell"] --> CC_RING["strata::kernels::doorbell_ring"]
    NL_WAIT["Host-Device Stream Synchronization"] --> CC_WAIT["strata::kernels::doorbell_wait"]
    NL_SUM["Concurrent Expert Result Summation"] --> CC_ADD["strata::kernels::add_inplace"]
    NL_SMP["Logits Token Sampling Pipeline"] --> CC_SMP["strata::kernels::sample_tokens"]
    NL_CDRAFT["Coupled Draft Sampling"] --> CC_CDRAFT["strata::core::MtpDrafter"]

    CC_RING --> PAR["strata::kernels::SamplerParams"]
    CC_SMP --> PAR
    CC_CDRAFT --> PAR

    style NL_GLUE fill:#fff,stroke:#000,stroke-width:1px
    style NL_WAIT fill:#fff,stroke:#000,stroke-width:1px
    style NL_SUM fill:#fff,stroke:#000,stroke-width:1px
    style NL_SMP fill:#fff,stroke:#000,stroke-width:1px
    style NL_CDRAFT fill:#fff,stroke:#000,stroke-width:1px
    style CC_RING fill:#fff,stroke:#000,stroke-width:1px
    style CC_WAIT fill:#fff,stroke:#000,stroke-width:1px
    style CC_ADD fill:#fff,stroke:#000,stroke-width:1px
    style CC_SMP fill:#fff,stroke:#000,stroke-width:1px
    style CC_CDRAFT fill:#fff,stroke:#000,stroke-width:1px
    style PAR fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `include/strata/kernels/elementwise.hpp`, `include/strata/kernels/sampler.hpp`, `include/strata/core/mtp.hpp`

---

## References

- Gated Residual and fused kernels: `include/strata/kernels/fused_gr.hpp`(), `src/kernels/cuda/fused_gr.cu`(), `src/kernels/gr_v3_screen.cpp`()
- Gated Delta-Net and tensor-core recurrence: `src/prefill/kernels.cu`(), `src/prefill/gdn_tc.cuh`(), `include/strata/prefill/gdn_probe.hpp`(), `docs/GDN_CONTRACT.md`(), `tests/gdn/gdn_fixture.hpp`()
- Elementwise kernels and synchronization: `include/strata/kernels/elementwise.hpp`(), `src/kernels/cuda/elementwise.cu`()
- Sampler chain and coupled draft code: `include/strata/kernels/sampler.hpp`(), `src/kernels/cuda/sampler.cu`(), `include/strata/core/mtp.hpp`()

---

# Page: CPU Kernels (AVX2/AVX-512)

# CPU Kernels (AVX2/AVX-512)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bench/gdn_chunk_bench.cpp](bench/gdn_chunk_bench.cpp)
- [include/strata/kernels/fused_gr.hpp](include/strata/kernels/fused_gr.hpp)
- [metal/include/strata/gpu/runtime.hpp](metal/include/strata/gpu/runtime.hpp)
- [metal/src/engine/stubs_ds4.cpp](metal/src/engine/stubs_ds4.cpp)
- [spark/build_engine.sh](spark/build_engine.sh)
- [src/dsv41/ds4_gg_cpu.cpp](src/dsv41/ds4_gg_cpu.cpp)
- [src/dsv41/ds4_tq_cpu.cpp](src/dsv41/ds4_tq_cpu.cpp)
- [src/dsv41/vendor/exl3.cu](src/dsv41/vendor/exl3.cu)
- [src/dsv41/vendor/exl3_cpu.cpp](src/dsv41/vendor/exl3_cpu.cpp)
- [src/kernels/cpu/native_hadamard_test.cpp](src/kernels/cpu/native_hadamard_test.cpp)
- [src/kernels/cpu/portable.cpp](src/kernels/cpu/portable.cpp)
- [src/kernels/cuda/fused_gr.cu](src/kernels/cuda/fused_gr.cu)
- [src/kernels/gdn_chunk_parity.cpp](src/kernels/gdn_chunk_parity.cpp)
- [src/kernels/gr_v3_screen.cpp](src/kernels/gr_v3_screen.cpp)
- [src/kernels/hc_persist_parity.cpp](src/kernels/hc_persist_parity.cpp)
- [src/kernels/mmvq_il_parity.cpp](src/kernels/mmvq_il_parity.cpp)
- [tools/test_func_attr_scope.py](tools/test_func_attr_scope.py)

</details>



This page details the expert CPU kernels, thread pool orchestration, CPU affinity, and ISA guard validation mechanisms implemented in `src/kernels/cpu/` with their corresponding headers in `include/strata/kernels/cpu/`. These components enable efficient Mixture of Experts (MoE) model inference on CPU cores using AVX2, AVX-512, and portable fallback implementations, supporting multiple quantization formats, layout types, and thread scheduling policies.

---

## 1. Overview and Scope

The CPU kernel layer supports native GGUF neural expert formats, quantized expert blobs, and trellis/hadamard-folded structures through platform-optimized AVX2, AVX-512, and portable implementations. Key source files and headers include:

- `src/kernels/cpu/native_expert.cpp`: CPU-native expert kernels, handling GGUF slice blobs with `ggml-cpu` dot products or specialized AVX kernels [src/kernels/cpu/native_expert.cpp:1-128]().
- `src/kernels/cpu/portable.cpp`: Non-x86 (aarch64/Grace/Spark) fallback routines substituting for AVX-specific modules [src/kernels/cpu/portable.cpp:1-40]().
- `src/kernels/cpu/iq_avx2.cpp` and `src/kernels/cpu/iq_avx512.cpp`: Multi-token i-quant expert row dot products [src/kernels/cpu/iq_avx2.cpp:1-121](), [src/kernels/cpu/iq_avx512.cpp:1-53]().
- `src/kernels/cpu/q2_avx2.cpp` and `src/kernels/cpu/nvfp4_avx2.cpp` / `nvfp4_avx512.cpp`: Q2_0 and NVFP4 quantized expert rows optimized for AVX2/AVX-512.
- `src/kernels/cpu/pool.cpp`: CPU thread pool management, worker affinity, parking protocols, and progress synchronization [src/kernels/cpu/pool.cpp:1-156]().
- `src/kernels/cpu/expert_layout.cpp`: Expert layout parsing and CPU ISA capability detection [src/kernels/cpu/expert_layout.cpp:1-143]().
- `src/dsv41/vendor/exl3_cpu.cpp`: EXL3 routed expert vector kernels for CPU execution tiers [src/dsv41/vendor/exl3_cpu.cpp:1-61]().
- `tools/check_isa_guard.py`: ISA guard verification ensuring wide instructions do not leak into AVX2-only code paths [tools/check_isa_guard.py:1-76]().

Sources: `src/kernels/cpu/native_expert.cpp`, `src/kernels/cpu/portable.cpp`, `src/kernels/cpu/iq_avx2.cpp`, `src/kernels/cpu/iq_avx512.cpp`, `src/kernels/cpu/pool.cpp`, `src/kernels/cpu/expert_layout.cpp`, `src/dsv41/vendor/exl3_cpu.cpp`, `tools/check_isa_guard.py`

---

## 2. Native Expert Kernels, Formats, and Hadamard Folding

### 2.1. Native Expert Support and Format Detection

`src/kernels/cpu/native_expert.cpp` orchestrates activation quantization and expert computations by leveraging `ggml-cpu` type traits and runtime dispatch to AVX2 or AVX-512 multi-token kernels.

- **Activation Quantizers:** Functions such as `native_quant_act` and `native_quant_h` dispatch quantization to optimized AVX routines or fall back to scalar references [src/kernels/cpu/native_expert.cpp:113-123]().
- **Format Validation:** The `native_fmt` function validates GGUF type combinations (`gu_type`, `d_type`) and tensor geometry (`n_embd`, `n_ff`), ensuring block alignments and quantizer availability [src/kernels/cpu/native_expert.cpp:51-94]().
- **Trellis & Hadamard Integration:** Supports folded trellis and Fast Walsh-Hadamard Transform (FWHT) layers where weight matrices are rotated and quantized with block signs (`had_block`, `had_gu`, `had_d`), verified via `src/kernels/cpu/native_hadamard_test.cpp` [src/kernels/cpu/native_hadamard_test.cpp:1-106]().

Sources: `src/kernels/cpu/native_expert.cpp`, `src/kernels/cpu/native_hadamard_test.cpp`

### 2.2. Multi-Token Gate/Up Rows Computation

Multi-token gate/up row computations (`native_gu_rows`) select the optimal execution path based on detected CPU instruction set architecture (ISA):

- If AVX-512 kernels are available, `iq512_gu_rows` is invoked [src/kernels/cpu/native_expert.cpp:78-114]().
- Otherwise, AVX2 kernels (`iq256_gu_rows` or `kq256_gu_rows`) execute.
- Fallbacks perform single-token `ggml` dot products sequentially per token.

Sources: `src/kernels/cpu/native_expert.cpp`

---

## 3. SIMD Quantization Kernels (IQ, Q2, NVFP4, Trellis)

### 3.1. IQ-Format and EXL3 Kernels

The AVX2 and AVX-512 i-quant kernels (`src/kernels/cpu/iq_avx2.cpp` and `src/kernels/cpu/iq_avx512.cpp`) implement multi-token dot products for formats IQ2_XXS, IQ2_XS, IQ2_S, IQ3_XXS, IQ3_S, and IQ4_XS against Q8_K activations. Additionally, EXL3 CPU expert paths (`src/dsv41/vendor/exl3_cpu.cpp`) use cross-lane permutes and per-lane funnel shifts to evaluate tile rows with F32 activations and FP16/quantized weight bands [src/dsv41/vendor/exl3_cpu.cpp:7-16]().

- Expert weights are decoded once per 32 or 64 value chunk and reused across all tokens in the verify window.
- In `src/kernels/cpu/iq_avx2.cpp`, compile-time tables like `EvenSigns` avoid static constructors at namespace scope, preventing startup illegal instructions on older x86 hardware [src/kernels/cpu/iq_avx2.cpp:98-120]().
- In `src/kernels/cpu/iq_avx512.cpp`, optional gather instructions (`gather64`) and software prefetching optimize throughput for memory-bound DRAM loads [src/kernels/cpu/iq_avx512.cpp:39-53]().

Sources: `src/kernels/cpu/iq_avx2.cpp`, `src/kernels/cpu/iq_avx512.cpp`, `src/dsv41/vendor/exl3_cpu.cpp`

### 3.2. Q2_0, NVFP4 and Unsloth Q4_K Kernels

- `src/kernels/cpu/q2_avx2.cpp` implements Q2_0 expert rows and activation quantizers optimized for AVX2 and AVX-VNNI (`vpdpwssd` / `vpdpbusd`) instructions.
- `src/kernels/cpu/nvfp4_avx2.cpp` and `src/kernels/cpu/nvfp4_avx512.cpp` provide SIMD pathways for NVFP4 block-quantized weights.
- `src/kernels/cpu/kq_avx2.cpp` implements Unsloth Q4_K expert kernels for multi-token evaluation, matching `ggml-cpu` dot products bit-for-bit while amortizing weight decoding.

Sources: `src/kernels/cpu/q2_avx2.cpp`, `src/kernels/cpu/kq_avx2.cpp`, `src/kernels/cpu/portable.cpp`

---

## 4. ISA Capability Detection and Guard Checks

### 4.1. ISA Capability Detection and Portable Fallbacks

`src/kernels/cpu/expert_layout.cpp` detects CPU features (`cpu_avx2_ok()`, `cpu_avx512_ok()`, `cpu_avxvnni_ok()`, `cpu_gather_fast()`) using `cpuid` and OS save state (`xgetbv`) checks [src/kernels/cpu/expert_layout.cpp:74-185](). It also honors the `STRATA_FORCE_ISA` environment variable [src/kernels/cpu/expert_layout.cpp:26-40](). For non-x86 architectures (such as ARM64/Grace/DGX Spark), `src/kernels/cpu/portable.cpp` supplies scalar/NEON stub implementations and traps unsupported AVX paths gracefully [src/kernels/cpu/portable.cpp:1-40]().

Sources: `src/kernels/cpu/expert_layout.cpp`, `src/kernels/cpu/portable.cpp`

### 4.2. ISA Guard Verification Tool

To prevent runtime crashes from illegal instructions on CPUs lacking wide-ISA support, `tools/check_isa_guard.py` disassembles binaries and static libraries, scanning for EVEX-encoded instructions or wide mnemonics (`vpdp`, `vaes`, `sha256`, etc.) [tools/check_isa_guard.py:50-57](). It fails if wide instructions appear outside designated public entry points (`WIDE_PUBLIC`) or anonymous namespaces in specific object files (`WIDE_OBJECTS`) [tools/check_isa_guard.py:32-48]().

Sources: `tools/check_isa_guard.py`

---

## 5. CPU Thread Pool, Topology, Affinity and Scheduling

### 5.1. Thread Pool Architecture

Expert evaluation is memory-bandwidth bound and concurrent. `src/kernels/cpu/pool.cpp` and `include/strata/kernels/cpu/pool.hpp` implement a lock-free Single-Producer Multi-Consumer (SPMC) scheduler for layer-level expert batches.

- **Completion Protocol:** Workers claim jobs atomically via a combined 64-bit epoch and counter (`head`), preventing late-waking workers from corrupting subsequent batches [include/strata/kernels/cpu/pool.hpp:19-27]().
- **Worker Types:** `ExpertJob` handles single-token evaluations [include/strata/kernels/cpu/pool.hpp:49-55](), while `ExpertJobMulti` manages verify-window multi-token batches (`MAXT`) [include/strata/kernels/cpu/pool.hpp:59-69]().

Sources: `src/kernels/cpu/pool.cpp`, `include/strata/kernels/cpu/pool.hpp`

### 5.2. Topology Detection, Core Affinity, and Power Parking

- **Topology Sizing:** `include/strata/kernels/cpu/pool_plan.hpp` and `src/kernels/cpu/pool.cpp` determine default worker counts using `plan_pool_workers()`, capping workers to avoid diminishing returns past memory bandwidth saturation while accounting for performance/efficiency core topologies [include/strata/kernels/cpu/pool_plan.hpp:26-65]().
- **Host Core Placement:** `set_host_core()` configures whether the main engine loop runs on the first core (`First`), last core (`Last`), or an SMT sibling (`Sibling`) to minimize interrupt contention from hardware drivers [src/kernels/cpu/pool.cpp:82-83]().
- **UMWAIT Parking:** Experimental `STRATA_POOL_UMWAIT` uses x86 `UMONITOR`/`UMWAIT` instructions to park idle workers in low-power C0.1/C0.2 states rather than busy spinning [src/kernels/cpu/pool.cpp:38-71]().

Sources: `src/kernels/cpu/pool.cpp`, `include/strata/kernels/cpu/pool_plan.hpp`, `include/strata/kernels/cpu/pool.hpp`

---

## 6. Code Entity Mappings and Architecture Diagrams

### Diagram: Expert SIMD Execution and Kernel Dispatch Architecture

```mermaid
graph TD
    A["ExpertModule Layer"] --> B["ExpertLayout parser expert_layout.cpp"]
    B --> C{Architecture Check}
    C -- "x86 AVX-512" --> D["iq_avx512.cpp: iq512_gu_rows()"]
    C -- "x86 AVX2" --> E["iq_avx2.cpp: iq256_gu_rows()"]
    C -- "x86 Q2_0" --> F["q2_avx2.cpp: q2_0_gguf_rows_multi()"]
    C -- "Non-x86 / ARM" --> G["portable.cpp: unsupported() or NEON fallback"]
    D --> H["NativeFmt execution struct native_expert.hpp"]
    E --> H
    F --> H
    G --> H
```
Sources: `src/kernels/cpu/expert_layout.cpp`, `src/kernels/cpu/native_expert.cpp`, `src/kernels/cpu/iq_avx2.cpp`, `src/kernels/cpu/iq_avx512.cpp`, `src/kernels/cpu/q2_avx2.cpp`, `src/kernels/cpu/portable.cpp`, `include/strata/kernels/cpu/native_expert.hpp`

### Diagram: Thread Pool Scheduling and Core Affinity Control

```mermaid
graph TD
    P["Session decode loop session.cpp"] -->|Publishes batch epoch| Pool["ExpertPool class pool.cpp"]
    Pool -->|Atomic CAS claim| Workers["Worker threads pool.cpp"]
    Workers -->|Pinned via OS affinity| PhysicalCores["LogicalCpuInfo / logical_cpu_layout()"]
    HostCtrl["HostCore setting set_host_core()"] -->|Affinity assignment| HostThread["Host thread loop"]
    ParkCtrl["UMWAIT monitoring umwait_cycles()"] -->|C0.1/C0.2 power state| IdleWorkers["Parked worker threads"]
```
Sources: `src/core/session.cpp`, `src/kernels/cpu/pool.cpp`, `include/strata/kernels/cpu/pool.hpp`

---

# Page: Parity Tests and Verification Kernels

# Parity Tests and Verification Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/bw_dense_defaults.hpp](include/strata/core/bw_dense_defaults.hpp)
- [include/strata/core/dispatch_stats.hpp](include/strata/core/dispatch_stats.hpp)
- [include/strata/kernels/pdl.hpp](include/strata/kernels/pdl.hpp)
- [include/strata/kernels/verify_kernels.hpp](include/strata/kernels/verify_kernels.hpp)
- [include/strata/kernels/window_limits.hpp](include/strata/kernels/window_limits.hpp)
- [include/strata/prefill/kernels.hpp](include/strata/prefill/kernels.hpp)
- [include/strata/prefill/moe_fused_iq.hpp](include/strata/prefill/moe_fused_iq.hpp)
- [include/strata/prefill/share_rules.hpp](include/strata/prefill/share_rules.hpp)
- [src/core/window_limits_test.cpp](src/core/window_limits_test.cpp)
- [src/kernels/cuda/native_bf16.cu](src/kernels/cuda/native_bf16.cu)
- [src/kernels/cuda/native_mmvq.cu](src/kernels/cuda/native_mmvq.cu)
- [src/kernels/cuda/verify_kernels.cu](src/kernels/cuda/verify_kernels.cu)
- [src/prefill/gdn_wmma12.inc](src/prefill/gdn_wmma12.inc)
- [src/prefill/pf_cover_test.cu](src/prefill/pf_cover_test.cu)
- [src/prefill/qsa_nr_parity.cu](src/prefill/qsa_nr_parity.cu)
- [tests/hip/gdn_chunked.cpp](tests/hip/gdn_chunked.cpp)
- [tests/hip/gdn_stage_bench.cpp](tests/hip/gdn_stage_bench.cpp)
- [tests/prefill/share_rules_test.cpp](tests/prefill/share_rules_test.cpp)

</details>



The parity tests and verification kernels in Strata form a critical subsystem dedicated to ensuring exact numerical correctness and bitwise parity of GPU-accelerated kernel implementations with trusted scalar CPU references. This functionality underpins the speculative decode verification windows which run multi-token batches through the transformer layers and verify that each decoded token agrees exactly with a canonical single-token decode.

This page describes in full technical detail the architecture, data flow, and implementation of:

- The **speculative verify engine** (`strata::core::Verifier`),
- The **multi-token verification kernels** executing atomic and recurrent steps for multiple tokens simultaneously (`include/strata/kernels/verify_kernels.hpp`),
- The comprehensive **parity test binaries** (`*_parity`) that test GPU kernel outputs against scalar references,
- The **test suite organization** categorizing functional test areas (`tests/`),
- The **ISA guard checks** ensuring proper architectural constraints on CPU instruction sets (`tools/check_isa_guard.py`).

---

## 1. Speculative Verification Engine (`Verifier`)

The speculative verification engine manages the processing of multi-token speculative decode windows, ensuring that the arithmetic for the window matches bit for bit a single-token decode repeated for each token in the window.

### Overview

- A window of `T` tokens (`T <= kVerifyMaxT`, typically 8 to 16), including the last accepted token and `T-1` drafts, are processed through all layers at once in a **single captured CUDA graph**.
- The kernels for this path are carefully transcribed from their single-token counterparts (`verify_kernels.cu`), ensuring identical operation order and bitwise parity.
- After the window run, tokens accepted by the greedy decode are committed, advancing the underlying recurrent state (`GDN` state), while rejected tokens do not alter the state.
- This method avoids costly full state snapshots (which can be 113MB large) by keeping only necessary inputs and replaying the commit stage selectively.

### Key Class: `Verifier`

Defined in `include/strata/core/verify.hpp` and implemented in `src/core/verify.cpp`, `Verifier` encapsulates:

- Initialization of the verification window given weight tables, model geometry, session state, and expert residency (`init()`).
- Running the multi-token window (`run()`) capturing or replaying the CUDA graph for performance.
- Diagnostics and logging including watchdog state, trace dumps, and NaN/Infinity guards.
- Interaction with remote experts optimization, flag signaling, and GPU synchronization.

### Implementation Notes

- The verification kernels live in the `strata::kernels` namespace and are invoked by `Verifier::run()` iteratively across layers.
- The verification window reads token embeddings, computes convolution and recurrent updates, and finally compares the argmax outputs to the single-token reference.
- The recurrent state updates (`commit`) run only on accepted tokens.
- The GPU kernels are structured so that all inputs, including tokens, `n_keep`, and expert hit results, reside in device memory, enabling graph capture without host-device synchronization overhead.

```mermaid
graph TD
    InputTokens["InputTokens_T"]
    EmbeddingGather["embedding_gather_dev"]
    GDNConv["gdn_conv_l2_multi"]
    GDNStepNorm["gdn_step_norm_multi"]
    ArgmaxOutput["VerifyArgmaxOutput"]
    TokenAccepted{"TokenAccepted"}
    CommitState["gdn_conv_commit"]
    DiscardStateChanges["DiscardSpeculatedUpdates"]

    InputTokens --> EmbeddingGather
    EmbeddingGather --> GDNConv
    GDNConv --> GDNStepNorm
    GDNStepNorm --> ArgmaxOutput
    ArgmaxOutput --> TokenAccepted
    TokenAccepted -- Yes --> CommitState
    TokenAccepted -- No --> DiscardStateChanges
```
*Figure 1: Data flow inside `strata::core::Verifier` during a multi-token speculation verify pass.*

Sources: `include/strata/core/verify.hpp:79-111](), [src/core/verify.cpp:1-105]()`

---

## 2. Multi-Token Verification Kernels (`verify_kernels.hpp` / `verify_kernels.cu`)

The verification kernels implement the per-token arithmetic exactly as in the standard decode path but process multiple tokens simultaneously. This multi-token approach enables batch verification of speculative drafts in a unified kernel launch.

### Kernel Split: Verify vs Commit

- **Verify phase:** Reads states and histories, runs the arithmetic for all T tokens in order, writes outputs but **does not modify recurrent states**.
- **Commit phase:** After token acceptance decisions, the commit kernel replays only the accepted prefix of tokens, updating the recurrent convolution and recurrence state exactly once per accepted token.

This design avoids maintaining huge checkpoints by using replay semantics, where rejected tokens never affect state.

### Important Kernels and Functions

- `gdn_conv_l2_multi(...)`: Performs convolution over a multi-token window, reading history and QKV inputs for tokens `[t_begin ... t_begin+T)`, performing SiLU and L2 normalizations as in `include/strata/kernels/verify_kernels.hpp` and `src/kernels/cuda/verify_kernels.cu`.
- `gdn_conv_commit(...)`: Updates the convolution history with the last accepted tokens’ actual values, committing the state (`src/kernels/cuda/verify_kernels.cu:81-96]`).
- `gdn_step_norm_multi(...)`: Runs the GDN recurrence and output normalization for multiple tokens, with commit and verify modes (`include/strata/kernels/verify_kernels.hpp:65-67]`).
- `gdn_step_norm_groups(...)`: Supports multi-slot batch window grouping using `GdnGroups` structures (`include/strata/kernels/verify_kernels.hpp:53-64]`).
- Spin/wait kernels (`wait_flag_ge`, `wait_copy_i32_from_mapped`) synchronize the graph around GPU signals (`include/strata/kernels/verify_kernels.hpp:81-86]`).

### Data Flow

```mermaid
graph TD
    Tokens["TokensT"]
    Embeddings["embedding_gather_dev"]
    ConvL2["gdn_conv_l2_multi"]
    FusedGR["fused_gr_read_multi"]
    StepNorm["gdn_step_norm_multi"]
    Outputs["VerifyArgmaxOutput"]
    Commit["gdn_conv_commit"]

    Tokens --> Embeddings
    Embeddings --> ConvL2
    ConvL2 --> FusedGR
    FusedGR --> StepNorm
    StepNorm --> Outputs
    Outputs -->|AcceptedTokens| Commit
```
*Figure 2: Execution pipeline mapping verification token inputs through `gdn_conv_l2_multi` and `gdn_step_norm_multi` to commit gates.*

Sources: `include/strata/kernels/verify_kernels.hpp:20-88](), [src/kernels/cuda/verify_kernels.cu:1-100](), [include/strata/kernels/fused_gr.hpp:96]()`

---

## 3. Parity Binaries and Verification Methodology

The Strata codebase provides a suite of parity test binaries (`*_parity`) that exhaustively test GPU kernel implementations against trusted scalar CPU references or older kernels with known correctness. These binaries play a critical role for correctness validation during development and continuous integration.

### General Workflow

| Step | Description |
|-|-|
| 1. Scalar Reference | Compute kernel outputs with scalar CPU code or known-good implementations to produce reference outputs. |
| 2. GPU Kernel Run | Execute the GPU kernel under test with the same inputs (quantized tensors, embeddings, weights). |
| 3. Compare Outputs | Bitwise or numerically compare the GPU output buffers against reference outputs, using tight tolerances or exact equality where applicable. |
| 4. Report Result | Error counts or relative errors are reported; zero difference means parity confirmed. |

```mermaid
graph TD
    InputTensors["InputTensors"]
    ScalarRef["ScalarCPUReference"]
    GPUKernel["GPUKernelExecution"]
    Comparator["BitwiseNumericalComparator"]
    ParityTestResult["TestPassFail"]

    InputTensors --> ScalarRef
    InputTensors --> GPUKernel
    ScalarRef --> Comparator
    GPUKernel --> Comparator
    Comparator --> ParityTestResult
```
*Figure 3: Parity validation pipeline comparing GPU execution results against scalar CPU references.*

### Notable Parity Tests

- **IQ Parity (`iq_parity`)**
  - Validates integer-quantized (IQ) kernels’ dequantization and MMVQ dot product kernels.
  - Checks relative errors <1e-6 for dequantization and bitwise equality for multi-column dot products.
  - Uses fixtures deterministically generated by `tools/iq_fixture.py` that create `.bin` (raw bytes) and `.f32` (reference floats) files.
- **MMVQ Multi-Column Parity (`mmvq_multi_parity`)**
  - Verifies that the `native_mmvq` kernel's multi-column execution is bitwise identical to the sequential single-column calls.
  - The `multi_exact` kernel contract guarantees exact arithmetic for the speculative verify window.
- **IQ Multi Parity (`iq_multi_parity`)**
  - Compares newer IQ kernels that decode weight parts once for multiple entries against older ones decoding per column.
  - Covers `iq_mmvq` and grouped expert kernels with various gate/up/down formats.
- **Gated Recurrence Parity (`gr_parity`)**
  - Ensures that forward and fused GR kernels match scalar computations (`src/kernels/gr_parity.cpp:1-50]`).
- **PLE Parity (`ple_parity`)**
  - Tests the PLE lookup and post-ops kernels against reference CPU implementations (`src/kernels/ple_parity.cpp:1-50]`).
- **HIP Prefill Batch Tests**
  - HIP backend test harnesses (e.g., `tests/hip/gdn_chunked.cpp`, `tests/hip/gdn_stage_bench.cpp`) verify native QSA and embedding gather parity in batched calls.

Sources: `src/kernels/iq_parity.cpp:1-100](), [src/kernels/iq_multi_parity.cpp:1-120](), [src/kernels/gr_parity.cpp:1-50](), [src/kernels/ple_parity.cpp:1-50](), [tests/hip/gdn_chunked.cpp:1-100]()`

---

## 4. Test Suite Layout (`tests/`)

Strata organizes its tests into multiple subdirectories aligned with functional responsibilities:

| Directory      | Purpose                                                                       | Notable Contents                                        |
|----------------|-------------------------------------------------------------------------------|--------------------------------------------------------|
| `tests/core/`  | Core runtime logic, memory guards, conversation cache, session management     | `memory_guard_test.cpp`, `window_limits_test.cpp` (`src/core/window_limits_test.cpp:1-68]`) |
| `tests/cuda/`  | CUDA kernel validations and kernel graph capture tests                        | CUDA kernel parity binaries                             |
| `tests/hip/`   | HIP backend, interoperability, and parity tests                              | `gdn_chunked.cpp`, `gdn_stage_bench.cpp` (`tests/hip/gdn_stage_bench.cpp:1-110]`) |
| `tests/platform/` | Platform IO and OS integrations                                            | `direct_file_async.cpp` asynchronous file tests         |
| `tests/prefill/` | Prefill pipeline tests, workload correctness                               | `share_rules_test.cpp` (`tests/prefill/share_rules_test.cpp:1-63]`) |
| `tests/program/` | Full program integration tests, orchestration, smoke tests                 | End-to-end program sequences (`src/program/generate.cpp`) |

The test layout ensures focused, modular validation of hardware backends, platform layers, and high-level orchestration independently.

```mermaid
graph TD
    TestsRoot["tests/"]
    CoreTests["tests/core/"]
    CudaTests["tests/cuda/"]
    HipTests["tests/hip/"]
    PlatformTests["tests/platform/"]
    PrefillTests["tests/prefill/"]
    ProgramTests["tests/program/"]

    TestsRoot --> CoreTests
    TestsRoot --> CudaTests
    TestsRoot --> HipTests
    TestsRoot --> PlatformTests
    TestsRoot --> PrefillTests
    TestsRoot --> ProgramTests
```
*Figure 4: Structural layout of the `tests/` directory across subsystem test modules.*

Sources: `src/core/window_limits_test.cpp:1-68](), [tests/prefill/share_rules_test.cpp:1-63](), [tests/hip/gdn_stage_bench.cpp:1-110]()`

---

## 5. ISA Guard Checks

The Strata build system enforces rigorous instruction set architecture (ISA) guard checks to ensure that:

- No CPU code path reachable without explicit CPU feature detection contains instructions from newer ISAs (AVX512, AVX-VNNI, etc.).
- Separate source files compiled under different ISA targets (e.g., `nvfp4_avx512.cpp`) contain the correct guards, and no cross-contamination occurs.
- Static initializers using wide instructions are properly isolated or guarded to prevent illegal instruction traps on older CPUs.

### Tool: `tools/check_isa_guard.py`

- Analyzes object files or binaries (Linux `libstrata_kernels_cpu.a`; Windows EXE + map) via disassembly tools (`objdump`, `nm`, or pefile/capstone).
- Detects any function containing wide ISA instructions by searching EVEX/VEX encodings and named mnemonics.
- Flags functions lacking the necessary compile-time guards or declared weak symbols that could replace baseline ISA code unexpectedly.
- Known safe public wide functions and object files (`WIDE_PUBLIC`, `WIDE_OBJECTS`) are whitelisted because callers detect CPU features before use.

### Test Suite: `tools/test_check_isa_guard.py`

- Provides unit tests to validate the correctness and false positive/negative rates of the ISA guard checker.

```mermaid
graph TD
    SourceCodeFiles["SourceAndHeaderFiles"]
    ISAGuardCheck["tools/check_isa_guard.py"]
    GuardDecision{"ISAGuardValid"}
    BuildPass["BuildPasses"]
    BuildFail["BuildFailsLintError"]
    ISAUnitTests["tools/test_check_isa_guard.py"]

    SourceCodeFiles --> ISAGuardCheck
    ISAGuardCheck --> GuardDecision
    GuardDecision -- Yes --> BuildPass
    GuardDecision -- No --> BuildFail
    ISAUnitTests --> ISAGuardCheck
```
*Figure 5: Build-time verification data flow for `tools/check_isa_guard.py` and unit test harness.*

Sources: `tools/check_isa_guard.py:1-100](), [tools/test_check_isa_guard.py:1-50]()`

---

# Summary

The parity tests and verification kernels form the bedrock of correctness assurance in Strata’s GPU acceleration layers. The `Verifier` class (`include/strata/core/verify.hpp`) and its multi-token verification kernels (`verify_kernels.cu`) guarantee exact reproduction of scalar decode results for speculative draft tokens. The rich set of parity test binaries systematically exercise GPU kernels against scalar references to detect any deviations. The comprehensive test suite layout (`tests/`) supports isolated and integrated testing of all engine subsystems. Finally, the ISA guard system (`tools/check_isa_guard.py`) ensures build-time enforcement of CPU architecture constraints, maintaining broad hardware compatibility.

---

# Page: Prefill, PLE and Speculative Decoding

# Prefill, PLE and Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/GDN_CONTRACT.md](docs/GDN_CONTRACT.md)
- [include/strata/prefill/gdn_probe.hpp](include/strata/prefill/gdn_probe.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/prefill/gdn_harness.cu](src/prefill/gdn_harness.cu)
- [src/prefill/gdn_tc.cuh](src/prefill/gdn_tc.cuh)
- [src/prefill/kernels.cu](src/prefill/kernels.cu)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [tests/gdn/gdn_fixture.hpp](tests/gdn/gdn_fixture.hpp)

</details>



This page provides a high-level overview of Strata's throughput-oriented optimization paths: batched prompt prefill processing, SSD-backed Predictive Lookup Engine (PLE) operations, and speculative decoding controllers. These subsystems collectively ensure high token generation rates and efficient utilization of the tiered GPU, CPU, and SSD hardware architecture [src/program/generate.cpp:1-12]().

For deep technical details, implementation specifics, and kernel-level code, refer to the child pages:
- [Prefill Pipeline](#7.1)
- [PLE and N-gram Subsystem](#7.2)
- [Speculative Decoding](#7.3)
- [DFlash2 Block Drafter](#7.4)

---

## Prefill Pipeline

The prefill pipeline is responsible for the initial processing of prompt tokens across all model layers in large chunks. This path emphasizes throughput by batching tokens and leveraging highly optimized GEMM operations, including cuBLAS/hipBLASLt calls and specialized WMMA tensor-core kernels for efficient matrix multiplications [src/prefill/gemm.cu:1-12](), [include/strata/prefill/prefill.hpp:1-11](). 

Weights are often stored in compressed quantized formats (e.g., BF16, Q2_0), and are dequantized on the fly into device buffers for the GEMM operations. Shared expert and MoE fused paths allow optimized routing and expert computation [include/strata/prefill/kernels.hpp:1-84](). Throughout prefill, recurrent states such as Gated Recurrent Network (GR) norm, Gated Dense Network (GDN), and key-value caches are updated in bulk [src/prefill/kernels.cu:108-141](). Expert loading is done asynchronously from RAM or SSD tiers using pinned memory buffers, facilitating constant GPU saturation and low-latency streaming of large models.

The core class handling these processes is `strata::prefill::Prefill`, which orchestrates batched GEMMs, kernel launches, and memory management [include/strata/prefill/prefill.hpp:56-114](). The interaction with GEMM engines is encapsulated to manage multiple backends and specialized kernels for different GPU architectures [include/strata/prefill/prefill.hpp:48-54]().

Title: Prefill Pipeline Execution Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        Prompt[("Input Prompt")]
        Tokenizer["Tokenizer"]
    end
    subgraph Code_Entity_Space
        PrefillClass["strata::prefill::Prefill"]
        GemmModule["strata::prefill GEMM kernels (gemm.cu)"]
        KernelsCU["strata::prefill kernels (kernels.cu:108-141)"]
        ExpertStream["Expert Cache & Streaming"]
    end

    Prompt --> Tokenizer
    Tokenizer --> PrefillClass
    PrefillClass --> GemmModule
    PrefillClass --> ExpertStream
    PrefillClass --> KernelsCU

    classDef default stroke:#000,fill:#fff;
```

Sources:  
[src/program/generate.cpp:1-12](), [src/prefill/prefill.cpp:1-31](), [include/strata/prefill/prefill.hpp:1-114](), [src/prefill/gemm.cu:1-12](), [src/prefill/kernels.cu:108-141]()

For full details on chunking loops, fused expert paths, and logits selection, see [Prefill Pipeline](#7.1).

---

## PLE and N-gram Subsystem

The Predictive Lookup Engine (PLE) subsystem accelerates decoding by exploiting repeated n-gram patterns in the token history [src/program/generate.cpp:60](). PLE maintains normalized history buffers representing token embeddings from prior context, enabling a deterministic, property-testable forward pass that computes candidate token distributions [src/prefill/prefill.cpp:30-31]().

This subsystem implements a series of operations constituting the PLE block: key and query projections, signed square-root gating, 1D convolutions with SiLU activations, and residual stack updates that refine token likelihoods.

PLE benefits from SSD-backed lookup tables that store large n-gram embeddings compressed (e.g., fp8, q5 formats) and efficient direct I/O via auxiliary CPU threads [src/program/generate.cpp:57](). These allow rapid asynchronous fetching and unpacking of lookup data during decode steps without blocking the GPU.

Title: PLE and N-gram Subsystem Data Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        TokenHistory[("Normalized Token History Embeddings")]
    end
    subgraph Code_Entity_Space
        PleCU["strata::kernels::ple (kernels/ple.hpp)"]
        NgramModule["strata::kernels::ngram (kernels/ngram.hpp)"]
        PleReader["strata::ngram::PleReader"]
        AuxCpus["strata::platform::aux_cpus"]
    end

    TokenHistory --> PleCU
    PleCU --> NgramModule
    PleCU --> PleReader
    PleReader --> AuxCpus

    classDef default stroke:#000,fill:#fff;
```

Sources:  
[src/program/generate.cpp:57](), [src/program/generate.cpp:60](), [src/prefill/prefill.cpp:30-31]()

For details on SSD packing, n-gram lookup tables, and post-op fusion, see [PLE and N-gram Subsystem](#7.2).

---

## Speculative Decoding

Strata’s speculative decoding subsystem improves throughput by predicting probable token sequences ahead of the verify step during generation [src/program/generate.cpp:79-82](). This is especially valuable for large models where single-token decode steps limit token-per-second throughput.

The subsystem includes a dynamic policy controller that selects among:  
- MTP (Multi-Token Prediction) drafts, which produce multiple token candidates sampled heuristically [src/program/generate.cpp:79]();  
- suffix (lookup) drafts, which exploit repeated suffix patterns from an n-gram suffix drafter [src/program/generate.cpp:111]();  
- window rules for optimal verify boundary selection [include/strata/spec/window_rule.hpp:1-70]();  
- no speculation (regular decode).

The `choose_window` utility function manages statistical acceptance rates and round-trip costs per speculation window size by tracking probability thresholds [include/strata/spec/window_rule.hpp:56-70](). It adapts window sizes dynamically to maximize throughput and ensure parity across execution passes [src/spec/window_rule_test.cpp:1-108]().

Title: Speculative Decoding and Policy Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space
        DecoderState[("Current Generation State")]
    end
    subgraph Code_Entity_Space
        SpecController["strata::spec Controller & Policy"]
        WindowRule["strata::spec::choose_window (window_rule.hpp:56-70)"]
        SuffixDrafter["strata::spec::SuffixDrafter"]
        MtpDrafter["strata::core::MtpDrafter (mtp.hpp)"]
    end

    DecoderState --> SpecController
    SpecController --> WindowRule
    WindowRule --> SuffixDrafter
    WindowRule --> MtpDrafter

    classDef default stroke:#000,fill:#fff;
```

Sources:  
[src/program/generate.cpp:79-82](), [src/program/generate.cpp:111](), [include/strata/spec/window_rule.hpp:1-70](), [src/spec/window_rule_test.cpp:1-108]()

For details on controller algorithms, suffix and MTP drafting strategies, coupled sampling, acceptance rate statistics, and tokens-per-round tuning, see [Speculative Decoding](#7.3).

---

Each of these throughput-oriented subsystems integrates closely with the tiered execution architecture described in the earlier pages, especially in resource placement across GPU, CPU RAM, and SSD tiers, ensuring Strata’s ability to serve large MoE models efficiently on consumer hardware [src/program/generate.cpp:4-8]().

# Child Pages

- [Prefill Pipeline](#7.1) — Details on batched prompt processing, cuBLAS and WMMA kernels, expert routing, and fused expert paths.  
- [PLE and N-gram Subsystem](#7.2) — Covers SSD-backed n-gram embedding lookup, PLE block computations, fp8/q5 compressed packing, and auxiliary CPU roles.  
- [Speculative Decoding](#7.3) — Explains the spec controller, suffix and MTP drafters, draft vocabularies, policy tuning, and acceptance feedback.
- [DFlash2 Block Drafter](#7.4) — The DFlash2 drafter end to end: core/dflash2.cpp and include/strata/core/dflash2.hpp, the CUDA kernels (src/kernels/cuda/dflash2.cu), layer taps and ring buffer lineage, Q4_0 selector packing, GEMM/attention benches and q4 parity, plus the Metal and SYCL ports.

---

This overview bridges Strata's functional design and corresponding core source code entities, aiding developers in locating relevant implementations for throughput optimization topics [src/program/generate.cpp:1-16]().

---

# Page: Prefill Pipeline

# Prefill Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/GDN_CONTRACT.md](docs/GDN_CONTRACT.md)
- [include/strata/core/nv_defaults.hpp](include/strata/core/nv_defaults.hpp)
- [include/strata/core/sm120_series.hpp](include/strata/core/sm120_series.hpp)
- [include/strata/prefill/gdn_probe.hpp](include/strata/prefill/gdn_probe.hpp)
- [include/strata/prefill/moe_fused_iq.hpp](include/strata/prefill/moe_fused_iq.hpp)
- [include/strata/prefill/pf_fused_override.hpp](include/strata/prefill/pf_fused_override.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/prefill/share_rules.hpp](include/strata/prefill/share_rules.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/core/nv_defaults.cpp](src/core/nv_defaults.cpp)
- [src/core/nv_defaults_test.cpp](src/core/nv_defaults_test.cpp)
- [src/prefill/gdn_harness.cu](src/prefill/gdn_harness.cu)
- [src/prefill/gdn_tc.cuh](src/prefill/gdn_tc.cuh)
- [src/prefill/kernels.cu](src/prefill/kernels.cu)
- [src/prefill/moe_fused.cu](src/prefill/moe_fused.cu)
- [src/prefill/moe_fused_iq.cu](src/prefill/moe_fused_iq.cu)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [tests/gdn/gdn_fixture.hpp](tests/gdn/gdn_fixture.hpp)
- [tests/prefill/share_rules_test.cpp](tests/prefill/share_rules_test.cpp)

</details>



## Purpose and Scope
The Prefill Pipeline in Strata is a high-throughput, batched prompt processing path that forms the first phase of GPU execution before token-by-token decoding begins. It processes input tokens in configurable chunks, computes batched Transformer feed-forward operations including Mixture-of-Experts (MoE) layers, and prepares the model state for the decode stage. This pipeline utilizes a blend of cuBLAS, hipBLASLt, and specialized WMMA tensor-core GEMMs, supports multiple expert execution strategies (MMQ, fused expert paths, `moe_mmq` resident sort), coordinates expert staging via share rules and pinned arenas, manages GDN chunking and tensor-core scans (`gdn_tc`, `gdn_probe`), and handles selective logits emission [src/prefill/prefill.cpp:1-148](), [include/strata/prefill/prefill.hpp:20-73]().

---

## 1. Prefill Execution Architecture

The Prefill pipeline is orchestrated by the class `strata::prefill::Prefill` defined in `include/strata/prefill/prefill.hpp`. It manages:

- Chunked prompt processing over $T$ tokens per chunk.
- Ring-buffered staging of expert activations for streaming from CPU host memory to GPU.
- Scheduling expert projections via multiple kernel backends dependent on hardware and quantization.
- Coordination of GPU resources including VRAM slot borrowing and multi-stream scheduling.
- Emitting logits selectively for prompt tokens based on configured strides.
- Invoking user-supplied callbacks after each chunk completes.

### Data Diagram: Prompt Processing & Code Entities

```mermaid
graph TD
    PromptTokens["PromptInputTokens"] -->|Chunking| PrefillInit["strata::prefill::Prefill::init"]
    PrefillInit --> PrefillRun["strata::prefill::Prefill::run"]
    PrefillRun --> ResidentSort["Resident Sort mmq_resident_sort.hpp"]
    ResidentSort -->|Expert Activations| GemmExec["strata::prefill::Gemm::bf16 / native"]
    PrefillRun -->|Recurrences & GDN| KernelExec["strata::prefill::gr_norm & gdn_recurrence"]
    PrefillRun --> LogitsSel["Logits Selection logits_selection::selected"]
    PrefillRun --> ChunkCB["Prefill::on_chunk Callback"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Figure 1: Architectural mapping of prompt chunk processing functions and core classes within the Prefill Pipeline.*

Sources:  
- `include/strata/prefill/prefill.hpp:20-73`  
- `src/prefill/prefill.cpp:100-148`  
- `src/prefill/kernels.cu:1-125`  

---

## 2. Tensor-Core GEMMs (`strata::prefill::Gemm`)

The `Gemm` class encapsulates batched matrix multiplication operations required during prompt processing. It evaluates operations of the form:

\[
Y_{T \times N} = X_{T \times K} \cdot W_{N \times K}^\top
\]

where weights $W$ are stored in row-major native GGUF blocks and activations $X$, outputs $Y$ are FP32/BF16/FP16 matrices [include/strata/prefill/gemm.hpp:1-51]().

### Backend Implementations:

- **cuBLAS (NVIDIA CUDA):** Used for tensor-core accelerated BF16 GEMMs.
- **hipBLASLt (AMD ROCm):** Supports BF16 operations on AMD hardware.
- **RDNA3 WMMA Tensor-Core GEMM:** Custom kernel `strata_pf_gemm_f16` exploits AMD RDNA3 WMMA units for grouped FP16 GEMMs [src/prefill/wmma_gemm.h:1-47]().
- **Asynchronous Side-Stream Dequantization:** `set_dequant_side` allows a secondary dequantization scratchpad on a side stream, overlapping weight dequantization with execution [include/strata/prefill/gemm.hpp:69-75]().

### Data Flow Diagram: Dequantization & GEMM Execution Architecture

```mermaid
graph TD
    GGUFBlocks["GGUF Blocks (Q2_0, IQ2_XS, etc.)"] -->|Gemm::native| DequantScratch["Gemm Scratch / side_scratch_"]
    ActivationX["ActivationMatrix X [T, K]"] --> GemmKernel["strata::prefill::Gemm::bf16 / native"]
    DequantScratch --> GemmKernel
    GemmKernel --> CublasLib["cuBLAS / hipBLASLt / WMMA"]
    CublasLib --> OutputY["OutputMatrix Y [T, N] (FP32)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Figure 2: Data flow of GGUF weight dequantization and dispatch through `strata::prefill::Gemm` methods.*

Sources:  
- `include/strata/prefill/gemm.hpp:1-113`  
- `src/prefill/gemm.cu:1-171`  
- `src/prefill/wmma_gemm.h:1-47`  

---

## 3. Expert Paths: MMQ, Fused, and Resident Sort

Prompt experts execute through distinct specialized paths depending on build flags, hardware support, and expert quantization formats.

### 3.1 MMQ (Mixed-Precision Matrix Quantization)
- Activated via `STRATA_PREFILL_MMQ` [src/prefill/moe_mmq.cu:1-20]()
- Implements mixed-precision MMQ kernels keeping weights quantized (Q4_K, Q5_K) [include/strata/prefill/moe_mmq.hpp:1-18]().
- Activations are quantized to Q8_1 format (via `strata::prefill::mmq::quantize`) and processed with INT8 tensor-core dot products [include/strata/prefill/moe_mmq.hpp:33-55]().

### 3.2 Fused Expert Kernels
- Enabled by `STRATA_PREFILL_FUSED` (CUDA-only) [tests/cuda/prefill_fused_iq_test.cpp:1-18]().
- Uses custom fused INT8 tensor-core kernels for Q2_0 (`src/prefill/moe_fused.cu`) and i-quantized experts (`src/prefill/moe_fused_iq.cu`).
- Handles activation quantization, expert grouping (`Tables`), staging, and execution entirely on GPU using magic offsets (`0x4B400000`) for exact integer dot products [src/prefill/moe_fused.cu:43-80](), [src/prefill/moe_fused_iq.cu:59-80]().

### 3.3 Resident Sorting and Streaming (`mmq_resident_sort.hpp`)
- Experts are dynamically sorted by residency on VRAM vs host RAM using `mmq_resident_sort.hpp`.
- Non-resident expert blocks are streamed from host memory via pinned arena rings managed on dedicated copy streams.

Sources:  
- `src/prefill/moe_mmq.cu:1-141`  
- `include/strata/prefill/moe_mmq.hpp:1-120`  
- `src/prefill/moe_fused.cu:1-80`  
- `src/prefill/moe_fused_iq.cu:1-118`  

---

## 4. GDN Recurrences, Chunking, and Probing

Stateful temporal layers, including gated recurrent units (GDN) and hyper-connections, are executed via custom CUDA kernels declared in `include/strata/prefill/kernels.hpp` and implemented in `src/prefill/kernels.cu`.

### Tensor-Core GDN Scan (`gdn_tc.cuh` & `gdn_probe.hpp`)
- Chunked DeltaNet recurrence scans execute on tensor cores via `STRATA_GDN_TC=1` (`src/prefill/gdn_tc.cuh`) [src/prefill/gdn_tc.cuh:1-35]().
- The `GdnProbe` struct (`include/strata/prefill/gdn_probe.hpp`) makes GDN recurrence path selection observable and testable, allowing diagnostics and forced path checks (`kGdnKeyHead`, `kGdnTc`, `kGdnTcSplit`) [include/strata/prefill/gdn_probe.hpp:15-45]().

Sources:  
- `src/prefill/kernels.cu:1-141`  
- `include/strata/prefill/kernels.hpp:1-166`  
- `include/strata/prefill/gdn_probe.hpp:1-61`  
- `src/prefill/gdn_tc.cuh:1-95`  

---

## 5. Expert Staging, Share Rules, and Logits Selection

- **Share Rules (`share_rules.hpp`):** Dictate how prompt chunks share staged expert buffers between layers to minimize PCIe transfer overhead.
- **Logits Selection (`logits_selection.hpp`):** Controls per-token logit emission using stride parameters to limit host-device memory bandwidth consumption.
- **Draft KV Integration (`Prefill::draft_kv`):** Passes final residual rows and token IDs to MTP draft layers for prompt speculative verification [include/strata/prefill/prefill.hpp:56-70]().

Sources:  
- `include/strata/prefill/prefill.hpp:44-70`  
- `src/prefill/prefill.cpp:100-148`  
- `tests/prefill/share_rules_test.cpp:1-40`  

---

# Summary

The Prefill Pipeline delivers high-throughput batched prompt processing through optimized cuBLAS/WMMA GEMMs (`strata::prefill::Gemm`), mixed-precision MMQ kernels, and fused INT8 expert paths. Stateful recurrences leverage chunked tensor-core GDN routines (`gdn_tc`) with runtime probing (`gdn_probe`), while resident sorting (`mmq_resident_sort.hpp`) and share rules coordinate efficient VRAM/host memory staging.

---

# References and Source Files

- `src/prefill/prefill.cpp:1-148`  
- `include/strata/prefill/prefill.hpp:1-73`  
- `src/prefill/gemm.cu:1-171`  
- `include/strata/prefill/gemm.hpp:1-113`  
- `src/prefill/wmma_gemm.h:1-47`  
- `src/prefill/moe_mmq.cu:1-141`  
- `include/strata/prefill/moe_mmq.hpp:1-176`  
- `src/prefill/moe_fused.cu:1-142`  
- `src/prefill/moe_fused_iq.cu:1-118`  
- `include/strata/prefill/kernels.hpp:1-166`  
- `src/prefill/kernels.cu:1-141`  
- `include/strata/prefill/gdn_probe.hpp:1-61`  
- `src/prefill/gdn_tc.cuh:1-95`

---

# Page: PLE and N-gram Subsystem

# PLE and N-gram Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/expert_source.hpp](include/strata/core/expert_source.hpp)
- [include/strata/core/ple_residency.hpp](include/strata/core/ple_residency.hpp)
- [include/strata/kernels/ngram.hpp](include/strata/kernels/ngram.hpp)
- [src/core/expert_source.cpp](src/core/expert_source.cpp)
- [src/core/ple_residency_test.cpp](src/core/ple_residency_test.cpp)
- [src/kernels/ngram.cpp](src/kernels/ngram.cpp)
- [tests/core/file_expert_source_test.cpp](tests/core/file_expert_source_test.cpp)

</details>



The Pattern Layer Extension (PLE) and N-gram subsystem in Strata handles the computation, retrieval, quantization formatting, and host/device residency policies for large-scale n-gram embedding tables required by models such as Qwen and DeepSeek architectures. It integrates host-side token history hashing (`include/strata/kernels/ngram.hpp` [include/strata/kernels/ngram.hpp:1-112](), `src/kernels/ngram.cpp` [src/kernels/ngram.cpp:1-164]()), asynchronous SSD-based direct I/O for sparse tables (`src/ngram/ple_reader.cpp` [src/ngram/ple_reader.cpp:32-180]()), quantization formats (`IQ4_NL`, `FP8 E4M3`, `Q5`, `BF16`, `NVFP4`), host residency policies (`include/strata/core/ple_residency.hpp` [include/strata/core/ple_residency.hpp:1-129]()), and GPU post-operations (`src/kernels/cuda/ple.cu`).

---

## 1. Host-Side N-gram Hash and Row Generation

To decode token context history into precise PLE table addresses, the host runs the n-gram hashing due to its dependence on 64-bit XOR and modulo operations.

### N-gram Table Geometry and Constants

Defined in `include/strata/kernels/ngram.hpp`, the subsystem operates with:
- `NGRAM_SIZE = 3`: trigram context windows [include/strata/kernels/ngram.hpp:33-33](),
- `HEADS_PER_NGRAM = 8`: heads per n-gram order [include/strata/kernels/ngram.hpp:34-34](),
- `PLE_N_HEADS = 16`: total heads (bigram + trigram) [include/strata/kernels/ngram.hpp:35-35](),
- `PLE_HEAD_DIM = 160`: dimensions per head [include/strata/kernels/ngram.hpp:32-32](),
- `TOKEN_NULL = -1` for missing context tokens [include/strata/kernels/ngram.hpp:41-41](),
- `PLE_EOS_TOKEN_ID = 248044` for EOS detection [include/strata/kernels/ngram.hpp:37-37](),
- `PLE_TABLE_ROWS = 320001536`: rows in the PLE lookup table [include/strata/kernels/ngram.hpp:46-46]().

Multipliers and vocabulary sizes (`mult`, `vocab[]`) are hardcoded to prime-like sizes per head [src/kernels/ngram.cpp:45-64]().

### Hashing Logic

The function `ngram_mixed(const int64_t* ctx, const uint64_t* mult, int n)` computes the 64-bit XOR hash:

```c++
uint64_t mixed = (uint64_t) ctx[0] * mult[0];
for (int j = 1; j < n; ++j) mixed ^= (uint64_t) ctx[j] * mult[j];
return mixed;
```

Sources: `include/strata/kernels/ngram.hpp:1-112`, `src/kernels/ngram.cpp:63-74`

### Row Indices Computation — `ngram_rows()`

For a given token batch, `ngram_rows()` constructs a context window of `NGRAM_SIZE` tokens, propagating EOS tokens forward, and computes 16 row indices per token [src/kernels/ngram.cpp:75-102]():
- The row index for head `h` is `(mixed_hash % vocab[h]) + offset[h]` [src/kernels/ngram.cpp:92-98]().

### Diagram: Host Token Context to 16 PLE Table Row Indices

```mermaid
graph TD
    Input["TokenAndPredecessorContextArrays"] --> ngram_rows["strata::kernels::ngram_rows()"]
    ngram_rows --> ngram_mixed["strata::kernels::ngram_mixed()"]
    ngram_mixed --> consts["strata::kernels::PleConsts"]
    consts --> Output["RowIndicesOutputArray"]

    style Input fill:#fff,stroke:#000,stroke-width:1px
    style ngram_rows fill:#fff,stroke:#000,stroke-width:1px
    style ngram_mixed fill:#fff,stroke:#000,stroke-width:1px
    style consts fill:#fff,stroke:#000,stroke-width:1px
    style Output fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `include/strata/kernels/ngram.hpp:1-112`, `src/kernels/ngram.cpp:63-102`

---

## 2. PLE Lookup Table, Formats, and Asynchronous SSD Access (`PleReader`)

### Table Formats and Dequantization

The PLE table contains ~320 million rows of 160 elements each, stored in quantized formats [include/strata/kernels/ngram.hpp:44-54]():

| Format | Row Bytes | Description |
|---|---|---|
| `IQ4_NL` | 90 bytes | 5 blocks of 32 float4 packed at 18 bytes each with `IQ4_NL` codebook [include/strata/kernels/ngram.hpp:47-47]() |
| `F8_E4M3` | 160 bytes | FP8 E4M3 quantization with a global scale factor [include/strata/kernels/ngram.hpp:48-48]() |
| `Q5_0` / `Q5_1` | 120 bytes | 5-bit quantized rows [include/strata/kernels/ngram.hpp:49-49]() |
| `Q8_0` | 170 bytes | Q8 format [include/strata/kernels/ngram.hpp:50-50]() |
| `BF16` | 320 bytes | Little-endian bfloat16 [include/strata/kernels/ngram.hpp:51-51]() |
| `NVFP4` | 90 bytes | E2M1 codes + E4M3 block scales [include/strata/kernels/ngram.hpp:52-52]() |

Helper functions (`iq4nl_dequant_row`, `fp8_e4m3_dequant_row`, `bf16_dequant_row`, `nvfp4_row_dequant`) dequantize rows to float32 [src/kernels/ngram.cpp:100-164]().

Sources: `include/strata/kernels/ngram.hpp:44-79`, `src/kernels/ngram.cpp:100-164`

### Asynchronous SSD I/O (`PleReader`)

`PleReader` (`include/strata/ngram/ple_reader.hpp`, `src/ngram/ple_reader.cpp`) manages unbuffered asynchronous reads using 4 KiB direct I/O pages (`platform::DirectFile`):
- `issue()`: Submits asynchronous requests for multiple rows.
- `collect()`: Blocks until rows are loaded into caller-supplied buffers.
- Row caching and deduplication minimize SSD I/O.

Sources: `include/strata/ngram/ple_reader.hpp:1-85`, `src/ngram/ple_reader.cpp:32-180`

---

## 3. PLE Residency Policy and Memory Budgeting

The PLE table and expert arenas require strict RAM budgeting to prevent OS working set quota failures or OOM kills on consumer hardware (e.g., 64 GB/128 GB PCs) [include/strata/core/ple_residency.hpp:1-129]().

### Residency Admission Policies

- `ple_resident_admit(...)`: Determines whether the PLE table can be locked in RAM alongside the expert arena and required headroom [include/strata/core/ple_residency.hpp:23-28]().
- `ple_auto_ram_allowed(...)`: Evaluates environment overrides (`STRATA_PLE_AUTO_RAM`) and compatibility defaults (`v026`) [include/strata/core/ple_residency.hpp:32-35]().
- `ple_lock_blocks_cache(...)`: Checks whether locking the PLE table starves the automatic conversation cache of necessary free RAM [include/strata/core/ple_residency.hpp:43-46]().
- `ArenaRamVerdict` (`Load`, `FallBack`, `Warn`, `Refuse`): Evaluates verdicts when host RAM is short at expert arena load time, permitting graceful fallback to memory-mapped expert sources (`--mmap-experts`) rather than crashing [include/strata/core/ple_residency.hpp:48-63]().

Sources: `include/strata/core/ple_residency.hpp:1-130`, `src/core/ple_residency_test.cpp:1-158`

---

## 4. GPU PLE Block Kernel: `ple.cu`

The PLE GPU kernel consumes gathered embedding rows and residual states to apply normalization, gating, 1D convolution, and residual addition.

### Core Computational Steps

1. **Key Projection & Grouped Norm**: Compute `key = grouped_norm(ple_key @ emb)` [src/kernels/cuda/ple.cu:1-60]().
2. **Query Norm**: Compute `query = grouped_norm(hidden, ple_norm_query)`.
3. **Value Projection**: Compute `value = ple_value @ emb`.
4. **Dot Product & Gate**: Compute score, signed sqrt, and sigmoid gate scalar.
5. **Gated Multiply & Conv**: Apply gate, update history, execute 1D convolution, and apply `silu`.
6. **Residual Add**: `out = hidden + gated + silu(conv)`.

Sources: `include/strata/kernels/ple.hpp:1-112`, `src/kernels/cuda/ple.cu:1-127`

---

## 5. Native PLE Post-Operations: `native_ple_postops`

The `native_ple_postops` module provides fused CUDA kernels executing post-embedding projections, normalization, gating, and convolution in a single CUDA stream chain [src/kernels/cuda/ple.cu:20-43]().

- Control APIs: `ple_set_native_postops(bool)` and `ple_native_postops_enabled()` [include/strata/kernels/native_ple_postops.hpp:1-30]().

Sources: `include/strata/kernels/native_ple_postops.hpp:1-30`, `src/kernels/cuda/ple.cu:20-43`

---

## 6. Auxiliary Threads and Direct File I/O

- **Auxiliary CPUs (`aux_cpus`)**: Pins background SSD I/O and n-gram caching threads to isolated logical CPUs to avoid contention with main execution threads [include/strata/platform/aux_cpus.hpp:1-160]().
- **Direct File I/O (`DirectFile`)**: Manages unbuffered 4 KiB aligned random access reads from SSD across platforms [src/platform/direct_file.cpp:50-199](), [include/strata/platform/direct_file.hpp:1-60]().

Sources: `include/strata/platform/aux_cpus.hpp:1-160`, `src/platform/direct_file.cpp:50-199`

---

## Summary Diagram: Natural Language to Code Entity Bridge

```mermaid
graph LR
    NL_Context["TokenContextAndHistoryNaturalLanguage"] --> HostHash["strata::kernels::ngram_rows()"]
    HostHash --> RowIndices["PleTableRowIndicesArray"]

    RowIndices --> PleReaderIssue["strata::ngram::PleReader::issue()"]
    PleReaderIssue --> RowCache["RowCacheSetAssociativeLookup"]
    RowCache -->|Miss| DirectFileIO["platform::DirectFile::issue()"]
    DirectFileIO --> PleReaderCollect["strata::ngram::PleReader::collect()"]

    PleReaderCollect --> GpuBuffer["AlignedOutputBufferForGpu"]

    GpuBuffer --> PLEKernel["ple_block CUDA Kernel"]
    PLEKernel --> NativePostOps["native_ple_postops CUDA Kernels"]
    NativePostOps --> Output["ResidualOutputVector"]

    style NL_Context fill:#fff,stroke:#000,stroke-width:1px
    style HostHash fill:#fff,stroke:#000,stroke-width:1px
    style RowIndices fill:#fff,stroke:#000,stroke-width:1px
    style PleReaderIssue fill:#fff,stroke:#000,stroke-width:1px
    style RowCache fill:#fff,stroke:#000,stroke-width:1px
    style DirectFileIO fill:#fff,stroke:#000,stroke-width:1px
    style PleReaderCollect fill:#fff,stroke:#000,stroke-width:1px
    style GpuBuffer fill:#fff,stroke:#000,stroke-width:1px
    style PLEKernel fill:#fff,stroke:#000,stroke-width:1px
    style NativePostOps fill:#fff,stroke:#000,stroke-width:1px
    style Output fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `include/strata/kernels/ngram.hpp:1-112`, `src/kernels/ngram.cpp:63-102`, `include/strata/ngram/ple_reader.hpp:1-85`, `src/ngram/ple_reader.cpp:32-180`, `src/platform/direct_file.cpp:50-199`, `include/strata/kernels/ple.hpp:1-112`, `src/kernels/cuda/ple.cu:1-127`

---

# References

| Component | File(s) | Line Range / Description |
|-----------|---------|--------------------------|
| N-gram Hash and Rows | `include/strata/kernels/ngram.hpp` | 1-112 |
| | `src/kernels/ngram.cpp` | 63-102 |
| PLE Formats & Dequant | `include/strata/kernels/ngram.hpp` | 44-79 |
| | `src/kernels/ngram.cpp` | 100-164 |
| PleReader Async SSD | `include/strata/ngram/ple_reader.hpp` | 1-85 |
| | `src/ngram/ple_reader.cpp` | 32-180 |
| PLE Residency Policy | `include/strata/core/ple_residency.hpp` | 1-130 |
| | `src/core/ple_residency_test.cpp` | 1-158 |
| PLE GPU Kernel & Math | `include/strata/kernels/ple.hpp` | 1-112 |
| | `src/kernels/cuda/ple.cu` | 1-127 |
| Native PLE Postops | `include/strata/kernels/native_ple_postops.hpp` | 1-30 |
| | `src/kernels/cuda/ple.cu` | 20-43 |
| Aux CPUs (thread pinning) | `include/strata/platform/aux_cpus.hpp` | 1-160 |
| DirectFile I/O | `src/platform/direct_file.cpp` | 50-199 |

Sources: `include/strata/kernels/ngram.hpp:1-112`, `src/kernels/ngram.cpp:63-164`, `include/strata/ngram/ple_reader.hpp:1-85`, `src/ngram/ple_reader.cpp:32-180`, `include/strata/core/ple_residency.hpp:1-130`, `src/core/ple_residency_test.cpp:1-158`, `src/platform/direct_file.cpp:50-199`, `include/strata/kernels/ple.hpp:1-112`, `src/kernels/cuda/ple.cu:1-127`, `include/strata/kernels/native_ple_postops.hpp:1-30`, `include/strata/platform/aux_cpus.hpp:1-160`

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/strata/core/dflash2.hpp](include/strata/core/dflash2.hpp)
- [include/strata/core/mtp.hpp](include/strata/core/mtp.hpp)
- [include/strata/kernels/dflash2.hpp](include/strata/kernels/dflash2.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/draft_policy.hpp](include/strata/spec/draft_policy.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/core/conversation_memory.cpp](src/core/conversation_memory.cpp)
- [src/core/dflash2.cpp](src/core/dflash2.cpp)
- [src/core/dflash2_attn_bench.cpp](src/core/dflash2_attn_bench.cpp)
- [src/core/dflash2_gemm_bench.cpp](src/core/dflash2_gemm_bench.cpp)
- [src/core/dflash2_q4_parity.cpp](src/core/dflash2_q4_parity.cpp)
- [src/core/mtp.cpp](src/core/mtp.cpp)
- [src/kernels/cuda/dflash2.cu](src/kernels/cuda/dflash2.cu)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/draft_policy.cpp](src/spec/draft_policy.cpp)
- [src/spec/draft_policy_test.cpp](src/spec/draft_policy_test.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [tools/dflash2_pack.py](tools/dflash2_pack.py)
- [tools/test_dflash2_pack.py](tools/test_dflash2_pack.py)

</details>



Purpose and scope: Speculative decoding in Strata accelerates token generation for large Mixture-of-Experts (MoE) models by proposing candidate tokens in batches via specialized draft sources (`src/spec` controller, suffix drafter, MTP drafter) and then verifying them bit-for-bit against the full model in a single capture window (`src/core/verify.cpp`) [src/program/generate.cpp:107-112](), [include/strata/core/verify.hpp:1-22]().

This page covers the technical architecture of the speculative decoding subsystem: controller orchestration, draft policy, suffix drafter, Multi-Token Prediction (MTP) drafter, window rules and `choose_window`, coupled and gated proposals, speculative probability admission (`spec_prob`), acceptance rate tracking, and tokens-per-round tuning.

---

## Purpose and Scope

Speculative decoding relies on lightweight generation steps to guess upcoming tokens cheaply, leveraging cached resident expert layouts and multi-token verify kernels. The subsystem encompasses:
- **Draft token proposal sources**: Suffix drafter, DFlash2 block drafter, and MTP drafter (`src/core/mtp.cpp`, `include/strata/core/mtp.hpp`).
- **Adaptive draft policy and controller**: Dynamically selecting draft sources, window sizes, and managing acceptance statistics (`src/spec/draft_policy.cpp`, `include/strata/spec/draft_policy.hpp`).
- **Window Rules and Decision Logic**: Determining verification window sizes based on cost models, probability thresholds, and lookup states (`include/strata/spec/window_rule.hpp`).
- **Coupled and gated proposals**: Ensuring exact stochastic alignment between drafts and verification using Philox PRNG and gated proposal logic (`src/core/gated_proposal.hpp`, `include/strata/core/coupled_draft.hpp`).
- **Probability admission (`spec_prob`)**: Controlling acceptance thresholds and token validation [src/core/verify.cpp:16-17]().

Sources: `src/spec/controller.cpp`, `include/strata/spec/controller.hpp`, `src/core/mtp.cpp`, `include/strata/core/mtp.hpp`, `src/core/verify.cpp`, `include/strata/core/verify.hpp`, `src/spec/draft_policy.cpp`, `include/strata/spec/draft_policy.hpp`, `include/strata/spec/window_rule.hpp`

---

## Speculative Decoding Controller and Draft Policy

The speculative decoding controller governs token generation steps by evaluating available draft paths and deciding whether to engage speculation or fall back to plain decoding [src/program/generate.cpp:107-112]().

### Data Structures and Statistics
- **Acceptance Rates (`mtp_p_`, `lookup_q_`)**: Exponentially smoothed tracking of accept frequencies for MTP and suffix lookup bins.
- **Cost Models**: Estimates latencies for prompt prefill, draft generation, and verification passes across different window lengths $T$.
- **Min Gain Threshold**: Ensures speculation is only engaged if expected throughput (tokens per millisecond) exceeds plain decode by a margin.

### Draft Choice Algorithm
- The controller method `choose` calculates expected token throughput for candidate sources.
- For MTP, window lengths scale up to a configured maximum (`K_MAX`).
- Following token verification in `Verifier::run`, the controller updates observation metrics via its feedback loop.

Sources: `src/spec/controller.cpp`, `include/strata/spec/controller.hpp`, `include/strata/core/verify.hpp`, `src/spec/draft_policy.cpp`, `include/strata/spec/draft_policy.hpp`

---

## Window Rules and `choose_window`

The window rule component (`include/strata/spec/window_rule.hpp`) determines the verify window size $T$ based on the active draft source, cost rules, and probability thresholds [include/strata/spec/window_rule.hpp:1-70]().

### Key Functions and Structures
- `WindowRuleIn`: Input struct capturing flags such as `use_mtp`, `draft_on`, `df2_active`, `spec_cost`, `first_window`, `chain_rows`, `cap`, `spec_min_p`, `draft_conf`, and draft probabilities `dprob` [include/strata/spec/window_rule.hpp:15-27]().
- `cost_window_applies(...)`: Evaluates whether the cost-aware MTP window rule should override default sizing [include/strata/spec/window_rule.hpp:30-32]().
- `mtp_q_applies(...)`: Checks whether MTP probability lists (`STRATA_SPEC_PROB`) apply to candidate admission [include/strata/spec/window_rule.hpp:35-37]().
- `skip_draft_for_lookup(...)`: Determines if a long suffix match allows skipping a redundant draft round [include/strata/spec/window_rule.hpp:43-45]().
- `choose_window(const WindowRuleIn& in)`: Computes the final window size $T$ by evaluating cost constraints, minimum probability cutoffs (`spec_min_p`), and chain confidence bounds (`draft_conf`) [include/strata/spec/window_rule.hpp:56-70]().

Sources: `include/strata/spec/window_rule.hpp`, `src/spec/window_rule_test.cpp`

---

## Suffix Drafter and Draft Vocabulary

### Suffix Drafter
The suffix drafter (`src/spec/suffix_drafter.cpp`) scans conversation history for repeating suffix sequences [src/program/generate.cpp:107-112](). Tokens following repeated context windows offer high probability matches at negligible computational cost.

### Draft Vocabulary
MTP generation is restricted to a compact draft vocabulary subset loaded from `rt/draft_vocab.bin` (managed via `tools/draft_vocab.py`). Restricting vocabulary size controls VRAM footprint (~20 MB per 10,000 tokens) and speeds up draft output sampling.

Sources: `src/spec/suffix_drafter.cpp`, `src/program/generate.cpp`

---

## MTP Drafter

The Multi-Token Prediction (MTP) drafter (`src/core/mtp.cpp`, `include/strata/core/mtp.hpp`) is a GPU-accelerated draft layer utilizing quantized weight blobs and resident expert profiles [src/program/generate.cpp:79-79]().

### Implementation Details
- **K/V Caching**: Allocates and manages K/V caches for up to `max_t` rows to support multi-token residual processing.
- **Execution Streams**: Uses dedicated asynchronous CUDA streams (`cs_`, `side_`) to overlap drafting with main engine steps.
- **Key Functions**:
  - `MtpDrafter::prefill`: Consumes prompt residuals and tokens to initialize the MTP attention window.
  - `MtpDrafter::draft`: Generates $T-1$ draft tokens and probabilities in a single pass.
- **Quantization Support**: Supports 4-bit and 8-bit projection quantization (`STRATA_MTP_Q8_SM60`) to reduce memory pressure [src/core/mtp.cpp:71-87]().

Sources: `src/core/mtp.cpp`, `include/strata/core/mtp.hpp`, `src/program/generate.cpp`

---

## Coupled and Gated Proposals

Speculative consistency requires tight alignment between draft generation and verification sampling.

### Coupled Draft Sampling
Coupled sampling (`include/strata/core/coupled_draft.hpp`) synchronizes counter-based Philox PRNG seeds (`src/kernels/cuda/sampler.cu`) across draft steps and verification windows. This removes stochastic discrepancies that lead to draft rejections.

### Gated Proposals
Gated proposal logic (`src/core/gated_proposal.hpp`) coordinates coupled proposals with model router states, validating expert selection paths before verification.

Sources: `include/strata/core/coupled_draft.hpp`, `src/core/gated_proposal.hpp`, `src/kernels/cuda/sampler.cu`

---

## Speculative Probability Admission (`spec_prob`)

Token admission and verification are managed by probability thresholds defined in `src/core/spec_prob.hpp` and executed within the verification engine (`src/core/verify.cpp`) [src/core/verify.cpp:16-17]().

- **Bit-for-Bit Exactness**: Each drafted token is checked against the full model's logits computed in the captured multi-token graph.
- **Acceptance Criteria**: Drafts are accepted if their sampling criteria match greedy or constrained stochastic bounds evaluated by `Verifier::run`.

Sources: `src/core/spec_prob.hpp`, `src/core/verify.cpp`, `include/strata/core/verify.hpp`

---

## Acceptance Rates and Tokens-Per-Round

The `DraftPolicy` class (`src/spec/draft_policy.cpp`, `include/strata/spec/draft_policy.hpp`) implements the adaptive decision engine for speculative parameters [src/program/generate.cpp:107-112]().

- **Moving Averages**: Maintains Exponential Moving Averages (EMAs) of acceptance rates categorized by window size and draft source.
- **Cost-Benefit Modeling**: Balances prompt prefill, draft computation, and verification overheads to select optimal tokens-per-round.
- **Exploration**: Probes unvisited window sizes periodically to adapt to changing text generation dynamics.

Sources: `src/spec/draft_policy.cpp`, `include/strata/spec/draft_policy.hpp`, `src/program/generate.cpp`

---

## Data Flow: From Natural Language Space to Code Entity Space

Title: "SpecDataFlowMapping"
```mermaid
graph TD
    NaturalInput["Natural Language Prompt"] --> ConversationState["SessionState / Token History"]
    ConversationState --> SuffixController["SuffixDrafter src/spec/suffix_drafter.cpp"]
    ConversationState --> MtpEngine["MtpDrafter src/core/mtp.cpp"]
    DraftVocab["Draft Vocabulary rt/draft_vocab.bin"] --> MtpEngine
    SuffixController --> SpecController["Controller src/spec/controller.cpp"]
    MtpEngine --> SpecController
    SpecController --> WindowRule["WindowRule include/strata/spec/window_rule.hpp"]
    WindowRule --> VerifyWin["Verifier src/core/verify.cpp"]
    CoupledSampling["CoupledDraft include/strata/core/coupled_draft.hpp"] --> MtpEngine
    VerifyWin --> AcceptanceDecision["Accepted Tokens Output"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NaturalInput,ConversationState,SuffixController,MtpEngine,DraftVocab,SpecController,WindowRule,VerifyWin,CoupledSampling,AcceptanceDecision default;
```
Sources: `src/spec/controller.cpp`, `src/spec/suffix_drafter.cpp`, `src/core/mtp.cpp`, `src/core/verify.cpp`, `include/strata/core/coupled_draft.hpp`, `include/strata/spec/window_rule.hpp`

---

## Verification and Sampling Pipeline Code Mapping

Title: "VerificationPipelineMapping"
```mermaid
graph TD
    DraftTokens["Draft Tokens Generation"] --> PhiloxPRNG["SamplerKernel src/kernels/cuda/sampler.cu"]
    PhiloxPRNG --> CoupledState["CoupledDraftState include/strata/core/coupled_draft.hpp"]
    CoupledState --> WindowRuleChoose["choose_window include/strata/spec/window_rule.hpp"]
    WindowRuleChoose --> VerifierRun["Verifier::run include/strata/core/verify.hpp"]
    VerifierRun --> LogitVerification["VerifyKernel src/kernels/cuda/verify_kernels.cu"]
    LogitVerification --> SpecAdmission["SpecProbAdmission src/core/spec_prob.hpp"]
    SpecAdmission --> CommitStage["SessionState::commit strata/core/session.hpp"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class DraftTokens,PhiloxPRNG,CoupledState,WindowRuleChoose,VerifierRun,LogitVerification,SpecAdmission,CommitStage default;
```
Sources: `include/strata/core/verify.hpp`, `src/core/verify.cpp`, `include/strata/core/coupled_draft.hpp`, `src/core/spec_prob.hpp`, `src/kernels/cuda/sampler.cu`, `include/strata/spec/window_rule.hpp`

---

# Page: DFlash2 Block Drafter

# DFlash2 Block Drafter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/core/dflash2.hpp](include/strata/core/dflash2.hpp)
- [include/strata/core/mtp.hpp](include/strata/core/mtp.hpp)
- [include/strata/kernels/dflash2.hpp](include/strata/kernels/dflash2.hpp)
- [metal/src/engine/dflash2.inc](metal/src/engine/dflash2.inc)
- [metal/src/engine/msl/dflash2.metal](metal/src/engine/msl/dflash2.metal)
- [metal/src/engine/stubs_df2.cpp](metal/src/engine/stubs_df2.cpp)
- [metal/src/engine/window.cpp](metal/src/engine/window.cpp)
- [metal/tests/df2_bench.cpp](metal/tests/df2_bench.cpp)
- [src/core/conversation_memory.cpp](src/core/conversation_memory.cpp)
- [src/core/dflash2.cpp](src/core/dflash2.cpp)
- [src/core/dflash2_attn_bench.cpp](src/core/dflash2_attn_bench.cpp)
- [src/core/dflash2_gemm_bench.cpp](src/core/dflash2_gemm_bench.cpp)
- [src/core/dflash2_q4_parity.cpp](src/core/dflash2_q4_parity.cpp)
- [src/core/mtp.cpp](src/core/mtp.cpp)
- [src/kernels/cuda/dflash2.cu](src/kernels/cuda/dflash2.cu)
- [strata_cli/launch/modelstate.py](strata_cli/launch/modelstate.py)
- [strata_cli/launch/screens.py](strata_cli/launch/screens.py)
- [strata_control/drafting.py](strata_control/drafting.py)
- [strata_control/drafting_fetch.py](strata_control/drafting_fetch.py)
- [sycl/include/strata/core/dflash2.hpp](sycl/include/strata/core/dflash2.hpp)
- [sycl/src/core/dflash2.cpp](sycl/src/core/dflash2.cpp)
- [sycl/src/core/dflash2_ring_test.cpp](sycl/src/core/dflash2_ring_test.cpp)
- [sycl/src/kernels/cuda/dflash2.dp.cpp](sycl/src/kernels/cuda/dflash2.dp.cpp)
- [sycl/src/kernels/dflash2_bench.cpp](sycl/src/kernels/dflash2_bench.cpp)
- [tests/terminal/test_drafting.py](tests/terminal/test_drafting.py)
- [tests/terminal/test_drafting_hardware.py](tests/terminal/test_drafting_hardware.py)
- [tests/terminal/test_drafting_selector_q4.py](tests/terminal/test_drafting_selector_q4.py)
- [tests/terminal/test_drafting_single.py](tests/terminal/test_drafting_single.py)
- [tests/terminal/test_drafting_switch.py](tests/terminal/test_drafting_switch.py)
- [tools/dflash2/check_metal_dump.py](tools/dflash2/check_metal_dump.py)
- [tools/dflash2_pack.py](tools/dflash2_pack.py)
- [tools/test_dflash2_pack.py](tools/test_dflash2_pack.py)

</details>



This document covers the end-to-end architecture, implementation, and cross-platform porting of the DFlash2 block drafter (`Dflash2Drafter`) used for speculative decoding with Qwen3.8-Flash-Next models in Strata.

---

## 1. Overview and Architecture

The DFlash2 block drafter is a specialized speculative decoding module designed for Qwen3.8-Flash-Next [include/strata/core/dflash2.hpp:1-6](). Unlike standard Multi-Token Prediction (MTP) heads that extend the main model with token-prediction layers, DFlash2 operates as a separate 5-layer transformer block with hidden dimension 2560 [include/strata/core/dflash2.hpp:3-6](). 

It consumes mean-pooled hyper-connection streams from layers 5, 15, 25, 35, and 45 of the target model as context taps [include/strata/core/dflash2.hpp:3-5](). From the last accepted token and 7 mask tokens, it produces 7 draft tokens in a single forward pass via a candidate selector [include/strata/core/dflash2.hpp:3-6]().

```mermaid
graph TD
    subgraph "TargetModel"
        A["HyperConnection Streams (Layers 5, 15, 25, 35, 45)"] -->|Verifier::gather_taps| B["Landing Buffer (float*)"]
    end
    subgraph "Dflash2Drafter"
        B --> C["FC Projection (12800 -> 2560)"]
        C --> D["Hidden Norm & K/V Ring Buffer"]
        D --> E["5 Transformer Layers (Dynamic 2-Tap Conv & Ring Attention)"]
        E --> F["Draft Vocabulary Head & Top-16 Selector"]
        F --> G["7 Draft Tokens"]
    end
    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

Sources: `include/strata/core/dflash2.hpp:1-16`, `src/core/dflash2.cpp:1-24`

---

## 2. Core Implementation (`Dflash2Drafter`)

The core C++ runtime for DFlash2 is defined in `include/strata/core/dflash2.hpp` and implemented in `src/core/dflash2.cpp`. The `Dflash2Drafter` class manages memory allocation, weight binding, CUDA graph capture, and deferred execution state.

### Key Classes and Functions
* `Dflash2Drafter`: Primary state machine managing ring buffers, streams, execution graphs, and weight tensors [include/strata/core/dflash2.hpp:37-96]().
* `load()`: Parses the `DF2P v1` pack format, maps weights to the target device, and allocates approximately 0.8 GB of VRAM [include/strata/core/dflash2.hpp:50](), [src/core/dflash2.cpp:130-161]().
* `bind()`: Links the target model's embedding, head weights, and optional vocabulary filtering files [include/strata/core/dflash2.hpp:54]().
* `defer_rows()` / `catch_up()`: Handles deferred context updates for batch slots when spare window rows are unavailable [include/strata/core/dflash2.hpp:80-91]().

Sources: `include/strata/core/dflash2.hpp:37-96`, `src/core/dflash2.cpp:40-161`

---

## 3. CUDA Kernels (`dflash2.cu`)

The low-level CUDA execution logic resides in `src/kernels/cuda/dflash2.cu` and `include/strata/kernels/dflash2.hpp`. These kernels perform customized arithmetic designed for low-latency block drafting.

```mermaid
graph TD
    subgraph "CUDA Kernels (src/kernels/cuda/dflash2.cu)"
        H1["conv_kernel"] -->|Dynamic 2-Tap Convolution| H2["norm_rope_kernel"]
        H2 -->|RMSNorm + RoPE & Ring Write| H3["attn_part_kernel"]
        H3 -->|Flash-style Chunked Attention| H4["copy_rows_kernel"]
    end
    style H1 fill:none,stroke:#000,stroke-width:1px
    style H4 fill:none,stroke:#000,stroke-width:1px
```

### Critical Kernel Implementations
* `conv_kernel`: Performs a grouped dynamic 2-tap convolution across block rows [src/kernels/cuda/dflash2.cu:35-49]().
* `norm_rope_kernel`: Fuses RMSNorm, scaling, and Rotary Position Embeddings (RoPE) while writing directly into ring slot layouts [src/kernels/cuda/dflash2.cu:83-106]().
* `attn_part_kernel`: Executes tiled attention over the ring buffer and block-local keys using shared memory reductions and online softmax [src/kernels/cuda/dflash2.cu:120-141]().

Sources: `src/kernels/cuda/dflash2.cu:1-141`, `include/strata/kernels/dflash2.hpp:1-25`

---

## 4. Selector Packing and Quantization

To minimize memory overhead, `tools/dflash2_pack.py` converts safetensors packs into optimized GGUF-compatible formats (`Q8_0` or `Q4_0` selector codebooks) [include/strata/core/dflash2.hpp:3-6](), [strata_control/drafting_fetch.py:107-109]().

| Drafter Tier | VRAM Usage (IQ3_S base) | Description |
| :--- | :--- | :--- |
| `dflash2` (Standard) | 890 MiB | Full precision codebooks / Q8_0 weights [strata_control/drafting.py:48]() |
| `dflash2_selq4` (Converted) | 715 MiB | Q4_0 selector packing reducing memory by ~175 MiB [strata_control/drafting.py:45-48](), [strata_control/drafting_fetch.py:103-114]() |
| `mtp` (Reference) | 1082 MiB | Built-in Multi-Token Prediction layer [strata_control/drafting.py:44-48]() |

Sources: `strata_control/drafting.py:43-50`, `strata_control/drafting_fetch.py:103-122`

---

## 5. Benchmarks, Parity, and Verification

Strata includes test harnesses to validate numerical parity and kernel execution speeds across quantization tiers:
* `src/core/dflash2_gemm_bench.cpp`: Measures GEMV throughput across variant tile configurations.
* `src/core/dflash2_attn_bench.cpp`: Profiles attention chunking performance.
* `src/core/dflash2_q4_parity.cpp`: Asserts bitwise or floating-point parity between reference scalar paths and optimized Q4_0 GPU kernels.

Sources: `src/core/dflash2_gemm_bench.cpp:1-10`, `src/core/dflash2_attn_bench.cpp:1-10`, `src/core/dflash2_q4_parity.cpp:1-10`

---

## 6. Platform Ports: Metal and SYCL

The DFlash2 drafter architecture has been ported to non-CUDA runtimes via dedicated Metal and SYCL backend integrations.

### Metal Port
Implemented in `metal/src/engine/window.cpp`, `metal/src/engine/dflash2.inc`, and `metal/src/engine/msl/dflash2.metal` [metal/src/engine/window.cpp:1-23](), [metal/src/engine/dflash2.inc:1-15](), [metal/src/engine/msl/dflash2.metal:1-15](). It shares the public API with the CUDA implementation but utilizes unified memory buffers and Metal Shading Language (MSL) compute pipelines for `df2_tap`, `df2_conv`, and `df2_norm_rope` [metal/src/engine/dflash2.inc:4-16](), [metal/src/engine/msl/dflash2.metal:4-13]().

### SYCL Port
Implemented for Intel Arc (Alchemist/Battlemage) GPUs in `sycl/src/core/dflash2.cpp` and `sycl/src/kernels/cuda/dflash2.dp.cpp` [sycl/src/kernels/cuda/dflash2.dp.cpp:1-12](). It adapts CUDA warp intrinsics to SYCL sub-group APIs (`sycl::sub_group`, `permute_group_by_xor`) and instantiates explicit column counts (`NC = 1..8`) to prevent register spilling on Intel hardware architectures [sycl/src/kernels/cuda/dflash2.dp.cpp:5-11]().

Sources: `metal/src/engine/window.cpp:1-25`, `metal/src/engine/dflash2.inc:1-20`, `metal/src/engine/msl/dflash2.metal:1-20`, `sycl/src/kernels/cuda/dflash2.dp.cpp:1-20`

---

## 7. Control Plane and Acquisition Integration

The control plane module `strata_control/drafting.py` acts as the single source of truth for selecting between `auto`, `mtp`, `dflash2`, and `off` modes [strata_control/drafting.py:1-21](). 

```mermaid
graph TD
    subgraph "Control Plane (strata_control/drafting.py)"
        M1["user setting: auto / dflash2 / mtp / off"] --> M2["choice_of() evaluation"]
        M2 --> M3{"Engine & Hardware Capable?"}
        M3 -->|Yes| M4["DFlash2 Runtime Flags"]
        M3 -->|No| M5["Fallback to MTP / Off"]
    end
    style M1 fill:none,stroke:#000,stroke-width:1px
    style M5 fill:none,stroke:#000,stroke-width:1px
```

Acquisition and downloading of remote drafter weights are governed by `strata_control/drafting_fetch.py`, which validates SHA-256 signatures against pinned release configurations before invoking conversion utilities [strata_control/drafting_fetch.py:1-44]().

Sources: `strata_control/drafting.py:1-50`, `strata_control/drafting_fetch.py:1-45`

---

# Page: DeepSeek-V4.1 Engine (maya-ds4)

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

# Page: ds4 Model, Kernels and Serving

# ds4 Model, Kernels and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metal/include/metal_compat/ds4_metal_host.h](metal/include/metal_compat/ds4_metal_host.h)
- [metal/src/engine/msl/ds4_init.metal](metal/src/engine/msl/ds4_init.metal)
- [metal/tests/ds4_dq_parity.cpp](metal/tests/ds4_dq_parity.cpp)
- [metal/tests/ds4_route_guard_parity.cpp](metal/tests/ds4_route_guard_parity.cpp)
- [src/dsv41/ds4_evt.hpp](src/dsv41/ds4_evt.hpp)
- [src/dsv41/ds4_experts_rule.hpp](src/dsv41/ds4_experts_rule.hpp)
- [src/dsv41/ds4_kernels.cu](src/dsv41/ds4_kernels.cu)
- [src/dsv41/ds4_kernels.cuh](src/dsv41/ds4_kernels.cuh)
- [src/dsv41/ds4_main.cpp](src/dsv41/ds4_main.cpp)
- [src/dsv41/ds4_model.cu](src/dsv41/ds4_model.cu)
- [src/dsv41/ds4_model.hpp](src/dsv41/ds4_model.hpp)
- [tests/dsv41/ds4_route_guard_test.cu](tests/dsv41/ds4_route_guard_test.cu)
- [tests/dsv41/evt_test.cpp](tests/dsv41/evt_test.cpp)
- [tests/dsv41/experts_rule_test.cpp](tests/dsv41/experts_rule_test.cpp)
- [tests/terminal/test_bundle_imports.py](tests/terminal/test_bundle_imports.py)
- [tests/terminal/test_cloudflared_find.py](tests/terminal/test_cloudflared_find.py)
- [tests/terminal/test_dsv41_context.py](tests/terminal/test_dsv41_context.py)
- [tests/terminal/test_dsv41_engine.py](tests/terminal/test_dsv41_engine.py)
- [tests/terminal/test_launch_tui.py](tests/terminal/test_launch_tui.py)
- [tests/terminal/test_tui3.py](tests/terminal/test_tui3.py)
- [third_party/project-maya/NOTICE.md](third_party/project-maya/NOTICE.md)

</details>



## Purpose and Scope
This section details the implementation of the DeepSeek-V4.1-Flash inference engine (`maya-ds4`) within Strata. It covers the core `strata::ds4::Model` lifecycle (`load`, `step`, `feed`, `sample`, `draft`, `verify`) [src/dsv41/ds4_model.cu:1-166](), `ds4_main` command-line interface and its interactive `--serve` process protocol using the `ds4_evt.hpp` event engine [src/dsv41/ds4_main.cpp:1-135](), underlying architectural elements (hyper-connections, attention split, route guards [src/dsv41/ds4_kernels.cuh](), and expert routing rules [src/dsv41/ds4_experts_rule.hpp]()), vision processing [src/dsv41/ds4_vision.cuh](), backend finishers for CUDA, HIP, and Metal [metal/src/engine/ds4_finish.cpp](), as well as test suites like `serve/test_dsv41.py` and `serve/dsml.py`.

---

## 1. Core Model Lifecycle and Engine API (`strata::ds4::Model`)
The runtime execution of DeepSeek-V4.1-Flash is orchestrated by `strata::ds4::Model`, which manages layer evaluation, multi-head latent combinations (hyper-connections), expert routing, and speculative verification [src/dsv41/ds4_model.cu:5-14].

The primary operational methods exposed by the model engine include:
- `load()`: Initializes model weights, memory arenas, embedding tables, and expert store partitions from GGUF and packed expert files [src/dsv41/ds4_model.cu:1-166]().
- `step()`: Executes a single forward inference pass across stacked attention and mixture-of-experts layers for active token positions.
- `feed()`: Ingests prompt token arrays, populates the KV cache, and processes prefill chunks.
- `sample()`: Applies temperature, top-k/top-p filtering, and quantization bounds to generate output token probabilities via `strata::ds4::sampler` [src/dsv41/ds4_model.hpp:85-94]().
- `draft()`: Generates speculative candidate tokens using suffix or MTP/DSpark drafters.
- `verify()`: Evaluates speculative candidate tokens against the main model pass in a single parallel validation window.

```mermaid
graph TD
    A["ds4_main CLI (ds4_main.cpp)"] -->|Calls| B["strata::ds4::Model::feed"]
    B -->|Populates KV & Embeds| C["strata::ds4::Model::step"]
    C -->|Evaluates Layers| D["strata::ds4::Model::draft"]
    C -->|Evaluates Layers| E["strata::ds4::Model::verify"]
    D -->|Candidate Tokens| E
    E -->|Verified Tokens| F["strata::ds4::Model::sample"]
    F -->|Output Token ID| A
```
*Figure 1: Natural Language Space to Code Entity Space mapping for engine execution.*

Sources: `src/dsv41/ds4_model.cu:1-36`, `src/dsv41/ds4_model.hpp:1-77`

---

## 2. Terminal CLI and Inter-Process Serving Protocol (`ds4_main.cpp`)
The `maya-ds4` executable (`ds4_main.cpp`) acts as a standalone runner or a managed subprocess for `serve/server.py`. When launched with `--serve`, it reads from standard input and writes to standard output, utilizing an event queue (`ds4_evt.hpp`) to coordinate engine lifecycles, context sharing, parallel conversations (`--parallel N`), and streaming generation [src/dsv41/ds4_main.cpp:1-135]().

The protocol interactions follow a rigid state machine:
- `INFO`: Emitted upon startup detailing model parameters and maximum context.
- `READY <context> stop`: Signals that the engine has initialized model weights and is ready to accept execution commands.
- `GEN <max_new> [key=value ...] <id,id,...>`: Requests token generation for a comma-separated list of prompt token IDs.
- `T <id>`: Streams generated token IDs back to the host server in real-time.
- `DONE <generated> <prompt> <prompt ms> <decode ms> ...`: Concludes a request stream.
- `STOP` / `QUIT`: Interrupts current generation or terminates the subprocess handler.
- `GENI`: Handles multimodal input prompts carrying image references (`ds_pictures`) [src/dsv41/ds4_main.cpp:1-24]().

```mermaid
graph TD
    A["serve/server.py"] -->|Writes 'GEN ...'| B["struct Lines in ds4_main.cpp"]
    B -->|Notifies via ds4_evt.hpp| C["strata::ds4::Model::step"]
    C -->|Streams tokens| D["Stdout 'T <id>'"]
    D -->|Captured by| A
    C -->|Completes pass| E["Stdout 'DONE ...'"]
    E -->|Captured by| A
```
*Figure 2: Data flow between the Python serving layer and the C++ engine protocol handler.*

Sources: `src/dsv41/ds4_main.cpp:1-145`, `third_party/project-maya/NOTICE.md:55-66`

---

## 3. Kernels, Hyper-Connections, Route Guards, and Backend Finishers
DeepSeek-V4.1 utilizes hyper-connections (`hc_mixes`), where hidden states across previous layers are combined dynamically prior to RMS normalization and attention routing [src/dsv41/ds4_model.cu:5-14].

The attention subsystem employs low-rank projections (`wq_a`, `wq_b`) alongside a shared KV ring window and compressed routing slots [src/dsv41/ds4_model.cu:8-11]. Compute kernels reside in `ds4_kernels.cu` and `ds4_kernels.cuh`, implementing primitive operations such as `embed_kernel` and `finish_kernel`, alongside robust route guard kernels (`route`, `route_publish`) designed to handle non-finite gate logits safely without reading past expert table bounds [src/dsv41/ds4_kernels.cu:130-167]`:

```cuda
__global__ void embed_kernel(const uint16_t* __restrict__ rows, float* __restrict__ h, int dim, int hc);
template <bool kPack>
__global__ void __launch_bounds__(kThreads) finish_kernel(float* x, int len, long long stride, Finish f);
```

For Apple Silicon and AMD HIP deployments, backend finishers implement host-side dispatch wrappers and MSL shader implementations (e.g., `ds4_init.metal`, `ds4_route_guard_parity.cpp`), translating CUDA cooperative group operations into Metal Shading Language SIMD primitives [metal/tests/ds4_route_guard_parity.cpp:1-76] or RDNA3 WMMA dense GEMM routines [src/dsv41/ds4_model.cu:42-44].

Sources: `src/dsv41/ds4_model.cu:5-44`, `src/dsv41/ds4_kernels.cu:130-167`, `tests/dsv41/ds4_route_guard_test.cu:1-124`, `metal/tests/ds4_route_guard_parity.cpp:1-76`

---

## 4. Expert Routing Rules and Quantization Tiers
Model execution behavior is further optimized via rules defined in `ds4_experts_rule.hpp`. DeepSeek-V4.1 routes tokens to a subset of routed experts (defaulting to top-6 in the full model). However, on resource-constrained consumer hardware (e.g., VRAM $\le 16\text{ GiB}$ or integrated/single RDNA4 setups), `experts_per_word()` dynamically selects a faster mode utilizing 5 experts, renormalizing weights while preserving model quality [src/dsv41/ds4_experts_rule.hpp:30-51]:

```cpp
inline int experts_per_word(int requested, uint64_t vram_bytes, int model_k, bool integrated = false, bool multi_rdna4 = false,
                            bool v026 = false, bool single_rdna4 = false);
```

Additional optimizations include prefill chunk size selection (`prefill_chunk_default`), expert profile size validation, and memory-mapped expert backing (`mmap_experts`).

Sources: `src/dsv41/ds4_experts_rule.hpp:1-82`, `tests/dsv41/experts_rule_test.cpp:26-108`

---

## 5. Integration Testing, Tokenization and DSML Parsing (`serve/test_dsv41.py`)
To validate prompt structures, chat templates, and tool invocation formats without requiring active GPU acceleration, Strata uses test harnesses like `tests/terminal/test_dsv41_engine.py`. These suites verify feed resumability, signed package verification, and robust subprocess management against mock and real fixtures [tests/terminal/test_dsv41_engine.py:1-140].

Key validation layers include:
- **Package Verification & Resumption**: Tests feed tool signature checks, cryptographic key trust validation, and partial download resumption [tests/terminal/test_dsv41_engine.py:85-132].
- **DeepSeek Structured Markup Language (DSML)**: Uses output parsers and translators to parse tool calls and reasoning spans (`<think>`) from streaming assistant outputs.

Sources: `tests/terminal/test_dsv41_engine.py:1-140`, `third_party/project-maya/NOTICE.md:1-47`

---

# Page: Expert Store, Engram and I/O Tiers

# Expert Store, Engram and I/O Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/strata/dsv41/sampler.hpp](include/strata/dsv41/sampler.hpp)
- [include/strata/platform/commit.hpp](include/strata/platform/commit.hpp)
- [src/dsv41/ds4_evt.hpp](src/dsv41/ds4_evt.hpp)
- [src/dsv41/ds4_gguf.cuh](src/dsv41/ds4_gguf.cuh)
- [src/dsv41/ds4_gguf_cpu.hpp](src/dsv41/ds4_gguf_cpu.hpp)
- [src/dsv41/ds4_iq_cpu.cpp](src/dsv41/ds4_iq_cpu.cpp)
- [src/dsv41/ds4_main.cpp](src/dsv41/ds4_main.cpp)
- [src/dsv41/ds4_model.cu](src/dsv41/ds4_model.cu)
- [src/dsv41/ds4_model.hpp](src/dsv41/ds4_model.hpp)
- [src/dsv41/ds4_os.hpp](src/dsv41/ds4_os.hpp)
- [src/dsv41/ds4_pcie.cuh](src/dsv41/ds4_pcie.cuh)
- [src/dsv41/ds4_pcie.hpp](src/dsv41/ds4_pcie.hpp)
- [src/dsv41/ds4_pool.hpp](src/dsv41/ds4_pool.hpp)
- [src/dsv41/ds4_store.hpp](src/dsv41/ds4_store.hpp)
- [tests/dsv41/evt_test.cpp](tests/dsv41/evt_test.cpp)
- [third_party/project-maya/NOTICE.md](third_party/project-maya/NOTICE.md)

</details>



This page details the implementation of expert caching, direct input/output (I/O) tiers, OS platform bindings, Engram memory retrieval structures, and packaging telemetry for the DeepSeek-V4.1 engine (`maya-ds4`) within Strata [third_party/project-maya/NOTICE.md:1-5]().

---

## 1. Direct I/O and OS Abstraction Layers

The runtime bypasses standard buffered filesystem caches where beneficial to maximize read throughput from NVMe storage for routed Mixture-of-Experts (MoE) weights. The OS abstraction layer [src/dsv41/ds4_os.hpp]() implements unified primitives across Linux, Windows, and macOS.

### Key OS Primitives and Functions
* **`open_direct()`**: Opens files with `O_DIRECT` on Linux, `FILE_FLAG_NO_BUFFERING | FILE_FLAG_OVERLAPPED` on Windows, and applies `F_NOCACHE` via `fcntl` on macOS [src/dsv41/ds4_os.hpp:82-104](). This prevents system page cache thrashing when reading multi-gigabyte expert weight blocks.
* **`pread_direct()`**: Executes aligned asynchronous/direct block reads [src/dsv41/ds4_os.hpp:114-161](). It computes 4096-byte alignment offsets (`kDirectAlign`) [src/dsv41/ds4_os.hpp:108-112]() and handles Win32 `OVERLAPPED` structures and event handles [src/dsv41/ds4_os.hpp:115-148]() or POSIX `pread` [src/dsv41/ds4_os.hpp:153-160]().

```mermaid
graph TD
    subgraph "OS Binding Layer [src/dsv41/ds4_os.hpp]"
      A["open_direct(path)"] -->|Linux| B["open(O_RDONLY | O_DIRECT)"]
      A -->|Windows| C["CreateFileW(FILE_FLAG_NO_BUFFERING)"]
      A -->|macOS| D["open(O_RDONLY) + fcntl(F_NOCACHE)"]
      
      E["pread_direct(fd, dst, n, off)"] -->|Linux| F["pread() aligned"]
      E -->|Windows| G["ReadFile() + GetOverlappedResult()"]
    end
```

Sources: [src/dsv41/ds4_os.hpp:70-161]()

---

## 2. Expert Store (`ExpertStore`) and Memory Tiers

The `ExpertStore` class defined in [src/dsv41/ds4_store.hpp]() acts as the host RAM tier for routed MoE experts that cannot fit within VRAM allocations.

### Architecture and Data Flow
* **Blob Layout**: Experts are organized into blocks containing gate, up, and down projection matrices at explicit layer geometry offsets (`LayerGeo`) [src/dsv41/ds4_store.hpp:40-47]().
* **Zero-Copy PCIe Registration**: The arena can be registered with the GPU device runtime (`map_chunk` / `unmap_chunk` callbacks) [src/dsv41/ds4_store.hpp:66-68](), allowing device kernels to read CPU-tier expert weights directly across PCIe at line rates.
* **Replacement Policies**: Manages fixed slot budgets using either Least Recently Used (`kLru = 0`) or Least Frequently Used (`kLfu = 1`) replacement heuristics [src/dsv41/ds4_store.hpp:48]().

```mermaid
graph TD
    subgraph "ExpertStore and IoQueue Architecture"
      EE["Router / Lookahead Prediction"] -->|Ensure Expert| ES["strata::ds4::ExpertStore"]
      ES -->|Cache Miss| IQ["strata::ds4::IoQueue"]
      IQ -->|Unbuffered Read| OD["os::pread_direct"]
      OD -->|NVMe Storage| NV["Model Weight Files"]
      ES -->|Arena Slot Ready| GPU["GPU / CPU Kernel Execution"]
    end
```

Sources: [src/dsv41/ds4_store.hpp:38-120](), [src/dsv41/ds4_model.cu:1-120]()

---

## 3. Engram Readers and Row Caches

DeepSeek-V4.1 utilizes an n-gram memory tier (Engram) composed of large FP8 hash tables to augment hidden states across specific layers (e.g., layers 1 and 14) [src/dsv41/ds4_model.cu:6](). 

* **Row Caching**: The engine maintains a specialized row cache that tracks hit counts, total requested rows, disk read latency (`eg_io_ms`), and cache capacities (`eg_cached`, `eg_cache_cap`) [src/dsv41/ds4_model.hpp:80-83]().
* **Integration**: Engram gate and value lookups are dispatched asynchronously during the decode cycle, balancing cache residency against direct disk retrieval bounds.

Sources: [src/dsv41/ds4_model.cu:6](), [src/dsv41/ds4_model.hpp:80-83]()

---

## 4. Pack Geometry, Inspection, and Conversion

Models are prepared for the engine via packaging scripts that parse GGUF files and establish tensor layout mappings without rewriting raw weights [third_party/project-maya/NOTICE.md:3-5]().

### Pack Validation (`pack_info`)
The `pack_info` utility inspects `ds4.txt` and `tensors.txt` to verify physical file presence, size constraints, and device kernel compatibility for every tensor type [src/dsv41/ds4_packinfo.hpp:1]().

```mermaid
graph TD
    subgraph "Pack Inspection Flow [src/dsv41/ds4_packinfo.hpp]"
      A["pack_info(dir, out)"] --> B["Read ds4.txt metadata"]
      A --> C["Parse tensors.txt layout"]
      B & C --> D["Verify tensor dtypes vs device_type()"]
      D --> E["Check file lengths against max offsets"]
      E -->|Short / Missing| F["Report Missing / Short error"]
      E -->|Valid| G["Report Expert Geo & Tier Sizes"]
    end
```

Sources: [third_party/project-maya/NOTICE.md:3-5](), [src/dsv41/ds4_packinfo.hpp:1]()

---

## 5. Store Tests and Hardware Simulators

Validation of memory replacement and I/O scheduling behavior is performed via dedicated test suites and discrete Python simulators located in the tools directory.

* **Store Unit Tests**: [tests/dsv41/evt_test.cpp]() exercises event queue primitives and scheduling behavior related to worker run loops [tests/dsv41/evt_test.cpp:1-40]().
* **Simulators**: 
  * Memory and cache hit/miss profile simulation models.
  * Bandwidth bottleneck and latency simulations for hybrid host/device layouts.

Sources: [tests/dsv41/evt_test.cpp:1-65]()

---

# Page: DS4 Quantization: IQ, Trellis and Packing Tools

# DS4 Quantization: IQ, Trellis and Packing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dsv41/coder-set.json](data/dsv41/coder-set.json)
- [data/dsv41/profile-coder.bin](data/dsv41/profile-coder.bin)
- [data/dsv41/profile-coder.bin.sha256](data/dsv41/profile-coder.bin.sha256)
- [docs/DEEPSEEK41.md](docs/DEEPSEEK41.md)
- [include/strata/dsv41/exl3.hpp](include/strata/dsv41/exl3.hpp)
- [metal/kernels/moe_mm.metal](metal/kernels/moe_mm.metal)
- [metal/src/engine/msl/ds4_iq.metal](metal/src/engine/msl/ds4_iq.metal)
- [metal/src/engine/msl/ds4_mm.metal](metal/src/engine/msl/ds4_mm.metal)
- [metal/src/ref_quant.cpp](metal/src/ref_quant.cpp)
- [metal/src/ref_quant.h](metal/src/ref_quant.h)
- [metal/tests/dsu_job.metal](metal/tests/dsu_job.metal)
- [metal/tests/dsu_parity.cpp](metal/tests/dsu_parity.cpp)
- [metal/tests/dsu_ref_vs_ggml.cpp](metal/tests/dsu_ref_vs_ggml.cpp)
- [src/dsv41/ds4_gguf.cu](src/dsv41/ds4_gguf.cu)
- [src/dsv41/ds4_iq.cu](src/dsv41/ds4_iq.cu)
- [src/dsv41/ds4_iq.cuh](src/dsv41/ds4_iq.cuh)
- [tests/dsv41/ds4_gguf_test.cu](tests/dsv41/ds4_gguf_test.cu)
- [tests/terminal/test_download_dedup.py](tests/terminal/test_download_dedup.py)
- [tests/terminal/test_dsv41_own_files_and_mmproj.py](tests/terminal/test_dsv41_own_files_and_mmproj.py)
- [tests/terminal/test_dsv41_tui_items.py](tests/terminal/test_dsv41_tui_items.py)
- [tests/terminal/test_pack_gguf_engram.py](tests/terminal/test_pack_gguf_engram.py)
- [tools/dsv41/pack_gguf.py](tools/dsv41/pack_gguf.py)
- [tools/dsv41/pin_coder.py](tools/dsv41/pin_coder.py)
- [tools/test_setup_coder.py](tools/test_setup_coder.py)

</details>



## Purpose and Scope

This page details the quantization schemes, device and host kernels, packing tools, and experimental laboratories supporting low-bit routed experts within the DeepSeek-V4.1-Flash runtime (`maya-ds4`). It covers the implementation of GGUF i-quant device kernels (`src/dsv41/ds4_iq.cu`, `src/dsv41/ds4_iq.cuh`) [src/dsv41/ds4_iq.cu:3-6](), Metal backend finishers (`metal/src/engine/msl/ds4_iq.metal`), CPU and AVX trellis quantization paths (`include/strata/kernels/cpu/tq_cpu.hpp`, `src/kernels/cpu/tq_cpu.cpp`, `src/kernels/cpu/tq_avx2.cpp`), EXL3 device kernels (`include/strata/dsv41/exl3.hpp`) [include/strata/dsv41/exl3.hpp:3-6](), and host-side model packing, pinning, and engram folding pipelines (`tools/dsv41/pack_gguf.py`, `tools/dsv41/pin_coder.py`, `tools/dsv41/engram_fold.py`, `tools/tqenc.py`).

---

## 1. IQ Kernels and Low-Bit Device Quantization

The runtime executes low-bit routed experts stored in GGUF format using specialized device kernels. These kernels map block-quantized weight matrices to activation rows quantized to `int8` with per-sub-block `F32` scales (`ds4_iq.cuh`) [src/dsv41/ds4_iq.cuh:1-12]().

### Quantization Types and Block Layouts
The device backend supports various sub-byte and K-quant types, organized into 256-value blocks (or 32-value blocks for `IQ4_NL` and `MXFP4`):
* **IQ2 Series**: `IQ2_XXS` ($B=66$, tab=512), `IQ2_XS` ($B=74$, tab=1024), `IQ2_S` ($B=82$, tab=2048) [src/dsv41/ds4_iq.cu:40-42]().
* **IQ3 Series**: `IQ3_XXS` ($B=98$, tab=256), `IQ3_S` ($B=110$, tab=512) [src/dsv41/ds4_iq.cu:43-44]().
* **IQ4 Series**: `IQ4_XS` ($B=136$, tab=4), `IQ4_NL` ($B=18$, tab=16, 32 values/block) [src/dsv41/ds4_iq.cu:45-51]().
* **IQ1 Series**: `IQ1_S` ($B=50$, tab=2048), `IQ1_M` ($B=56$, tab=2048) [src/dsv41/ds4_iq.cu:49-50]().
* **K-Quants**: `Q2_K` ($B=84$), `Q3_K` ($B=110$), `Q4_K` ($B=144$) [src/dsv41/ds4_iq.cu:52-53]().

Weights are decoded using ggml-compatible block layout definitions [src/dsv41/ds4_iq.cu:3-4](). Codebooks are loaded into shared memory via `load_tab<T>()` [src/dsv41/ds4_iq.cu:73-89]().

### Execution Entry Points and Cross-Backend Parity
* **Token & Window Path**: `gate_up()` and `down()` execute single-token or grouped window expert steps using block threads [src/dsv41/ds4_iq.cuh:69-71]().
* **Prompt Path**: `set_gate_up()` and `set_down()` process batched prompt activation sets, utilizing matrix-core tiles for larger expert row counts or light kernels for small rows ($\le 16$) [src/dsv41/ds4_iq.cuh:103-113]().
* **Metal Backend Parity**: `metal/src/engine/msl/ds4_iq.metal` mirrors the CUDA block decoding logic (`ds4_iq_mv`) across Apple Silicon execution buffers [metal/src/engine/msl/ds4_iq.metal:20-27]().
* **Verification Harnesses**: `tests/dsv41/ds4_gguf_test.cu` and `metal/tests/dsu_parity.cpp` cross-validate device kernels against double-precision reference implementations [tests/dsv41/ds4_gguf_test.cu:3-8](), [metal/tests/dsu_parity.cpp:1-6]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Model Quantization & Inference Space"]
        A["GGUF Shard / IQ/TQK Weight Blocks"] --> B["Host Pack Tool pack_gguf.py"]
        B --> C["Runtime Expert Dispatch ds4_gguf.cu"]
    end

    subgraph CodeEntitySpace["Code Entity Implementation Space"]
        C --> D["Device IQ Kernel ds4_iq.cu"]
        C --> E["Metal Backend Kernel ds4_iq.metal"]
        D --> F["Gate Up Path gate_up"]
        E --> G["Metal MV Path ds4_iq_mv"]
    end

    style NaturalLanguageSpace fill:#f9f,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: `src/dsv41/ds4_iq.cu`, `src/dsv41/ds4_iq.cuh`, `metal/src/engine/msl/ds4_iq.metal`, `tests/dsv41/ds4_gguf_test.cu`, `tools/dsv41/pack_gguf.py`

---

## 2. Trellis Quantization (TQK / TQ2_T) and CPU Paths

Trellis quantization formats (`TQ2_T`, `TQK6`, `TQK7`, and experimental `TQK5X`/`TQK4X`/`TQK5T`/`TQK4T`) store 128-weight blocks as an `fp16` scale followed by a bitstream of steps [include/strata/kernels/cpu/tq_cpu.hpp:1-6]().

### The Trellis Arithmetic and State Tables
Each block contains 32 steps of $K$ bits. A 15-bit state hash indexes a precomputed table of 4-weight `int16` values scaled by $2^{13}$ [include/strata/kernels/cpu/tq_cpu.hpp:9-17]().
* **State Table Initialization**: `tq_state_table()` initializes a $32768 \times 4$ `int16` lookup table thread-safely [src/kernels/cpu/tq_cpu.cpp:126-130]().
* **Computed Codebooks**: `tq_state_table_computed()` manages algorithmic codebooks for `TQK5X` and `TQK4X` without large static arrays [src/kernels/cpu/tq_cpu.cpp:132-136]().

### ISA-Specific Kernels
The runtime selects the optimal CPU SIMD pipeline dynamically via `tq_isa()` [src/kernels/cpu/tq_cpu.cpp:167-175]().
* **Scalar Reference**: `tq_rows_scalar()` implements sequential inner products with `std::fma` [src/kernels/cpu/tq_cpu.cpp:58-87]().
* **AVX2 Path**: `src/kernels/cpu/tq_avx2.cpp` uses `VPMADDWD`, broadcast state table gathering (`rows4`), and `VPHADDD` trees to achieve high throughput [src/kernels/cpu/tq_avx2.cpp:24-76]().
* **Python Encoder (`tools/tqenc.py`)**: Interfaces with `libtqenc.so` (`tools/trellis/tqenc.cpp`) to encode unquantized float tensors into trellis format via dynamic programming [tools/tqenc.py:38-61]().

Sources: `src/kernels/cpu/tq_cpu.cpp`, `src/kernels/cpu/tq_avx2.cpp`, `include/strata/kernels/cpu/tq_cpu.hpp`, `tools/tqenc.py`, `tools/trellis/tqenc.cpp`

---

## 3. EXL3 (ExllamaV3) Device Kernels

The engine supports EXL3 quantized weight blocks for specialized high-performance fallback paths (`include/strata/dsv41/exl3.hpp`) [include/strata/dsv41/exl3.hpp:3-5]().

### Tail-Biting Trellis Structure
EXL3 stores $16 \times 16$ weight tiles as tail-biting trellises of 256 $K$-bit steps read MSB-first [include/strata/dsv41/exl3.hpp:7-10](). 
* **Hadamard Transform**: Weights undergo a 128-point Sylvester Hadamard transform over $\sqrt{128}$ [include/strata/dsv41/exl3.hpp:16-18]().
* **Core Structures**:
  * `Mat`: Represents a quantized matrix view with trellis pointers, input scale `suh`, output scale `svh`, and bit-width $K$ [include/strata/dsv41/exl3.hpp:33-45]().
  * `MvJob`: Manages matrix-vector multiplication jobs across multiple activation columns (`ncol <= 16`) [include/strata/dsv41/exl3.hpp:57-69]().
  * `MoeArgs` / `WinArgs`: Execute routed expert gate/up and down operations for individual tokens or fused verify windows [include/strata/dsv41/exl3.hpp:97-116]().

Sources: `include/strata/dsv41/exl3.hpp`

---

## 4. Packing, Pinning and Conversion Tools

Model artifacts are prepared using Python tooling in `tools/dsv41/` and `data/dsv41/`.

### GGUF Packing (`pack_gguf.py`)
`tools/dsv41/pack_gguf.py` extracts metadata and tensor maps from DeepSeek GGUF shards without duplicating weights, creating the `maya-ds4` directory layout (`ds4.txt`, `tensors.txt`, `engram.bin`, and tokenizer configs) [tools/dsv41/pack_gguf.py:3-20]().

| Output File | Contents / Description |
| :--- | :--- |
| `ds4.txt` | Configuration geometry translating GGUF keys to runtime names |
| `tensors.txt` | Checkpoint tensor locations, offsets, data types (`BF16`, `MXFP4`, `Q2_K`–`Q6_K`, `TQK6`), and dimensions |
| `engram.bin` | Engram hash tables parsed directly from model metadata |
| `tokenizer/` | Vocabulary, merges, and chat template files |

### Coder Set Pinning (`pin_coder.py` and `coder-set.json`)
`tools/dsv41/pin_coder.py` queries the Hugging Face Hub via range requests to inspect model headers, verify LFS hashes, and pin specific revisions (such as the ISTA-DAS Coder set recorded in `data/dsv41/coder-set.json`) [tools/dsv41/pin_coder.py:8-17](), [data/dsv41/coder-set.json:1-8]().

### Engram Folding (`engram_fold.py`)
`tools/dsv41/engram_fold.py` reshapes per-layer GGUF Engram tensors (`blk.N.engram_k`, `engram_q`, `engram_wkv`) into the runtime's required layout (`engram.gate` and `engram.wkv`) [tools/dsv41/engram_fold.py:3-12]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Command & Conversion Flow"]
        H["Hugging Face Hub Repositories"] --> I["pin_coder.py --check"]
        J["Raw GGUF Model Shards"] --> K["pack_gguf.py --model"]
        L["IST-DAS Shards / Engram tensors"] --> M["engram_fold.py --model"]
    end

    subgraph CodeEntitySpace["Generated Engine Artifacts"]
        I --> N["data/dsv41/coder-set.json (Pinned Manifest)"]
        K --> O["ds4.txt & tensors.txt (Geometry & Index)"]
        M --> P["dense.bin (Folded Gate & WKV)"]
    end

    style NaturalLanguageSpace fill:#f9f,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: `tools/dsv41/pack_gguf.py`, `tools/dsv41/pin_coder.py`, `tools/dsv41/engram_fold.py`, `data/dsv41/coder-set.json`, `tools/test_setup_coder.py`

---

## Summary of Cited Files
* `src/dsv41/ds4_iq.cu`
* `src/dsv41/ds4_iq.cuh`
* `src/dsv41/ds4_gguf.cu`
* `metal/src/engine/msl/ds4_iq.metal`
* `src/kernels/cpu/tq_cpu.cpp`
* `src/kernels/cpu/tq_avx2.cpp`
* `include/strata/kernels/cpu/tq_cpu.hpp`
* `include/strata/dsv41/exl3.hpp`
* `tools/dsv41/pack_gguf.py`
* `tools/dsv41/pin_coder.py`
* `tools/dsv41/engram_fold.py`
* `tools/tqenc.py`
* `tools/trellis/tqenc.cpp`
* `data/dsv41/coder-set.json`
* `tools/test_setup_coder.py`
* `tests/dsv41/ds4_gguf_test.cu`
* `metal/tests/dsu_parity.cpp`

Sources: `src/dsv41/ds4_iq.cu`, `src/dsv41/ds4_iq.cuh`, `src/dsv41/ds4_gguf.cu`, `metal/src/engine/msl/ds4_iq.metal`, `src/kernels/cpu/tq_cpu.cpp`, `src/kernels/cpu/tq_avx2.cpp`, `include/strata/kernels/cpu/tq_cpu.hpp`, `include/strata/dsv41/exl3.hpp`, `tools/dsv41/pack_gguf.py`, `tools/dsv41/pin_coder.py`, `tools/dsv41/engram_fold.py`, `tools/tqenc.py`, `tools/trellis/tqenc.cpp`, `data/dsv41/coder-set.json`, `tools/test_setup_coder.py`, `tests/dsv41/ds4_gguf_test.cu`, `metal/tests/dsu_parity.cpp`

---

# Page: DS4 Fitting, Tuning and Engine Install

# DS4 Fitting, Tuning and Engine Install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/src/components/NativeSettings.tsx](apps/host/src/components/NativeSettings.tsx)
- [apps/host/src/lib/deepseek-speed.ts](apps/host/src/lib/deepseek-speed.ts)
- [apps/host/tests/deepseek-speed.test.mjs](apps/host/tests/deepseek-speed.test.mjs)
- [data/dsv41/coder-set.json](data/dsv41/coder-set.json)
- [data/dsv41/profile-coder.bin](data/dsv41/profile-coder.bin)
- [data/dsv41/profile-coder.bin.sha256](data/dsv41/profile-coder.bin.sha256)
- [docs/DEEPSEEK41.md](docs/DEEPSEEK41.md)
- [docs/DEEPSEEK_MAC.md](docs/DEEPSEEK_MAC.md)
- [docs/MODELS.md](docs/MODELS.md)
- [setup.py](setup.py)
- [strata_cli/launch/catalog.py](strata_cli/launch/catalog.py)
- [strata_cli/update_cmd.py](strata_cli/update_cmd.py)
- [strata_control/cfg_paths.py](strata_control/cfg_paths.py)
- [strata_control/dsv41_engine.py](strata_control/dsv41_engine.py)
- [strata_control/dsv41_fit.py](strata_control/dsv41_fit.py)
- [strata_control/dsv41_paths.py](strata_control/dsv41_paths.py)
- [strata_control/dsv41_sets.py](strata_control/dsv41_sets.py)
- [strata_control/engine_component.py](strata_control/engine_component.py)
- [strata_control/models.py](strata_control/models.py)
- [strata_control/profiles.py](strata_control/profiles.py)
- [strata_control/runtime.py](strata_control/runtime.py)
- [strata_control/updater.py](strata_control/updater.py)
- [tests/terminal/test_cfg_paths.py](tests/terminal/test_cfg_paths.py)
- [tests/terminal/test_download_dedup.py](tests/terminal/test_download_dedup.py)
- [tests/terminal/test_dsv41_fit.py](tests/terminal/test_dsv41_fit.py)
- [tests/terminal/test_dsv41_import_preview.py](tests/terminal/test_dsv41_import_preview.py)
- [tests/terminal/test_dsv41_mac_unsloth.py](tests/terminal/test_dsv41_mac_unsloth.py)
- [tests/terminal/test_dsv41_mac_vision.py](tests/terminal/test_dsv41_mac_vision.py)
- [tests/terminal/test_dsv41_own_files_and_mmproj.py](tests/terminal/test_dsv41_own_files_and_mmproj.py)
- [tests/terminal/test_dsv41_tui_items.py](tests/terminal/test_dsv41_tui_items.py)
- [tests/terminal/test_dsv41_update_path.py](tests/terminal/test_dsv41_update_path.py)
- [tests/terminal/test_launch.py](tests/terminal/test_launch.py)
- [tests/terminal/test_launch_dsv41.py](tests/terminal/test_launch_dsv41.py)
- [tests/terminal/test_launch_speed.py](tests/terminal/test_launch_speed.py)
- [tests/terminal/test_pack_gguf_engram.py](tests/terminal/test_pack_gguf_engram.py)
- [tests/terminal/test_update_probe_hint.py](tests/terminal/test_update_probe_hint.py)
- [tests/terminal/test_update_test_start_model.py](tests/terminal/test_update_test_start_model.py)
- [tools/dsv41/pack_gguf.py](tools/dsv41/pack_gguf.py)
- [tools/strata_mcp.py](tools/strata_mcp.py)
- [tools/test_setup_coder.py](tools/test_setup_coder.py)
- [tools/test_setup_dsv41.py](tools/test_setup_dsv41.py)
- [tools/test_strata_mcp.py](tools/test_strata_mcp.py)

</details>



This page covers the end-to-end mechanisms for fitting, tuning, installing, and managing the DeepSeek-V4.1-Flash engine (`strata-dsv41`) within Strata. It details the memory geometry calculations in `strata_control/dsv41_fit.py`, package management and upgrades via `strata_control/dsv41_engine.py`, the TUI integration in `strata_cli/launch/` and `strata_control/dsv41_sets.py`, auto-tuning workflows in `tools/dsv41/tune.py`, and platform-specific operational notes from `docs/DEEPSEEK41.md` and `docs/DEEPSEEK_MAC.md`.

---

## 1. Fitting Architecture and Memory Geometry (`dsv41_fit.py`)

DeepSeek-V4.1-Flash is a mixture-of-experts model structured across 40 layers, with 384 routed experts per layer (6 active per token), alongside a massive 202.8 GB n-gram table (*Engram*) [docs/DEEPSEEK41.md:3-5, strata_control/dsv41_fit.py:6-9]. 

The module `strata_control/dsv41_fit.py` calculates precise memory budgets without enforcing hard blocks on hardware, providing fit verdicts (`fits`, `spills`, `no_card`) and warnings [strata_control/dsv41_fit.py:17-103]. 

### Key Constants and Geometry
* **Total Routed Experts:** 15,360 total across 40 layers (`LAYERS` * `EXPERTS_PER_LAYER`) [strata_control/dsv41_fit.py:31-33].
* **Expert Storage Size:** 288.8 GB for MXFP4 quantized experts (~18.8 MB per expert) [docs/DEEPSEEK41.md:15, strata_control/dsv41_fit.py:30].
* **Dense Attention Weights:** 16.8 GB (BF16/F32), residing in VRAM grouped by layer-block splits [docs/DEEPSEEK41.md:16, strata_control/dsv41_fit.py:37].
* **Engram Table:** 202.8 GB (MXFP8 / IQ4_NL), streamed directly from the SSD page cache rather than residing permanently in host RAM [docs/DEEPSEEK41.md:17, strata_control/dsv41_fit.py:8,57].

The core planning routine `plan()` analyzes available GPUs via `gpu_fit`, total system RAM, and disk availability to output optimal Tensor Parallelism (`--tp`) configurations and layer allocations [strata_control/dsv41_fit.py:27-109, tests/terminal/test_setup_dsv41.py:90-108].

### Diagram: Fitting Calculation Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        H1["Computer.usable_gpus"] --> P["dsv41_fit.plan()"]
        S1["dsv41_sets.tables()"] --> P
        GPU["gpu_fit.usable_cards()"] --> P
    end

    subgraph "Natural Language Space"
        NC["Hardware & Model Space"] --> H1
        MC["Model Shards & Engram"] --> S1
        
        P --> V["Verdict: fits / spills / no_card"]
        P --> TP["Tensor Parallelism (--tp)"]
        P --> LM["Layer-to-Card Allocation"]
    end

    style P fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
```
*Sources: strata_control/dsv41_fit.py:27-109, strata_cli/launch/catalog.py:115-135, tests/terminal/test_setup_dsv41.py:79-110*

---

## 2. Engine Package Lifecycle and Management (`dsv41_engine.py`)

The DeepSeek engine (`strata-dsv41`) is managed distinctly from the core Qwen runtime engines. `strata_control/dsv41_engine.py` handles manifest resolution, package verification, installation paths, and automated rollback/upgrade tests alongside `strata_control/updater.py`.

### Implementation and Flow
When an engine installation or upgrade is triggered via CLI or the desktop native control plane, `dsv41_engine.py` coordinates with `feed.py` and `updater.py`:
1. **Manifest Validation:** Inspects signed release feeds for compatible `strata-dsv41` builds targeting the current platform (`sm_86`, `sm_89`, `sm_120`, or Apple Metal/AMD HIP).
2. **Hash Verification:** Ensures downloaded archives (`.tar.gz` or `.zip`) match SHA-256 integrity checks.
3. **Smoke Testing:** Executes a lightweight verification step ensuring the runtime successfully loads weights and outputs expected responses [docs/DEEPSEEK41.md:67].

### Diagram: DS4 Engine Update and Verification Pipeline
```mermaid
sequenceDiagram
    participant CLI as strata_cli / TUI
    participant Eng as strata_control/dsv41_engine.py
    participant Feed as strata_control/feed.py
    participant Disk as Local Engine Dir

    CLI->>Eng: request_engine_install(version)
    Eng->>Feed: fetch_manifest()
    Feed--json-->Eng: package URL & SHA-256 hash
    Eng->>Disk: download_archive() with resume
    Eng->>Disk: verify_hash_and_unpack()
    Eng->>Disk: run_smoke_test()
    Disk--ok-->CLI: Engine Ready
```
*Sources: strata_control/dsv41_engine.py:1-120, strata_control/updater.py:1-50, docs/DEEPSEEK41.md:64-70*

---

## 3. Launch TUI and CLI Integration for DS4

The launch subsystem integrates DeepSeek-V4.1-Flash parameters directly into the `strata launch` TUI screens and CLI flags (`strata_cli/launch/cmd.py`, `screens.py`, `app.py`, `catalog.py`) [strata_cli/launch/catalog.py:111-135, tests/terminal/test_launch_dsv41.py:37-48].

### Specialized Options and Flags
* **`--dsv41-package FILE`:** Bypasses feed fetching by accepting a pre-downloaded engine package archive for manual verification and installation [tests/terminal/test_launch_dsv41.py:50-80].
* **Speed Screen:** Conditionally injected into the TUI flow when launching DeepSeek-V4.1-Flash with engine versions supporting `--experts` configuration [tests/terminal/test_launch_speed.py]. Allows toggling between `faster` (5 of 6 experts per token) and `full` quality [docs/DEEPSEEK_MAC.md:66-70].
* **Context Scaling:** Supports extended context tiers up to 131K+ tokens with specialized chunking configuration (`--prefill-chunk`) [docs/DEEPSEEK41.md:46-50, tests/terminal/test_launch_dsv41.py:85-94].

*Sources: strata_cli/launch/catalog.py:111-135, strata_cli/launch/runner.py:1-40, tests/terminal/test_launch_dsv41.py:1-121*

---

## 4. DS4 Auto-Tuning and Calibration (`tools/dsv41/tune.py`)

Automated calibration for the DeepSeek engine is handled by `tools/dsv41/tune.py`. This script benchmarks prompt processing speeds and decode throughput across various chunk sizes (`--prefill-chunk`), threading pools, and async mailbox timeouts (`DS4_ASYNC_T` or `STRATA_DSV41_ASYNC_T`) [docs/DEEPSEEK41.md:46-49].

### Tuning Workflow
1. **Knob Iteration:** Evaluates hardware response profiles under test workloads.
2. **Preset Application:** Writes optimized parameter sets into the local run configuration store (`launch-<name>`), balancing VRAM offload efficiency with SSD n-gram query latencies.

*Sources: tools/dsv41/tune.py, tests/terminal/test_launch_speed.py*

---

## 5. Platform Deployment Profiles and Notes (`DEEPSEEK41.md`, `DEEPSEEK_MAC.md`)

Comprehensive hardware profiling guidelines are maintained in `docs/DEEPSEEK41.md` and `docs/DEEPSEEK_MAC.md`.

### Hardware Tiers and Observations
* **High-End Multi-GPU:** Validated on systems such as 4× Radeon AI PRO R9700 (32 GB each) with 251 GB RAM, achieving high throughput on the 508 GB Unsloth set (`UD-Q8_K_XL`) [docs/DEEPSEEK41.md:8-19].
* **Unified Memory APUs (Strix Halo):** On Windows systems like the Ryzen AI Max+ 395 (128 GB unified memory allocation), the engine treats VRAM and RAM as a single pool, running the 2.00 bpw ISTA set efficiently with custom async mailbox settings (`STRATA_DSV41_ASYNC_T=8`) [docs/DEEPSEEK41.md:42-50].
* **Apple Silicon (macOS):** Covered under `docs/DEEPSEEK_MAC.md`, detailing Metal backend finishers, unified memory allocation bounds, and expert streaming arenas on M5 Max configurations [docs/DEEPSEEK_MAC.md:3-19, tests/terminal/test_dsv41_mac_unsloth.py:70-80].

*Sources: docs/DEEPSEEK41.md:1-199, docs/DEEPSEEK_MAC.md:1-99, tests/terminal/test_dsv41_mac_unsloth.py:1-157*

---

# Page: Build System and Platform Backends

# Build System and Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [apps/host/server/native-resources.mjs](apps/host/server/native-resources.mjs)
- [apps/host/tests/resource-ram.test.mjs](apps/host/tests/resource-ram.test.mjs)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [metal/CMakeLists.txt](metal/CMakeLists.txt)
- [metal/src/engine/stubs_0291.cpp](metal/src/engine/stubs_0291.cpp)
- [packaging/build_dsv41_hip_linux.sh](packaging/build_dsv41_hip_linux.sh)
- [packaging/build_hip_linux.sh](packaging/build_hip_linux.sh)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)

</details>



This page provides a high-level overview of the Strata build system, CMake target boundaries, configuration flags, and the modular platform backends (CUDA, HIP, SYCL, and Metal) as well as containerized deployment paths. Strata's build infrastructure is designed to cleanly separate platform-independent parsing and planning logic from hardware-accelerated execution runtimes [CMakeLists.txt:1-11]().

For detailed technical specifications, refer to the following child pages:
- [CMake Targets and Libraries](#9.1) — Detailed breakdown of `strata_artifact`, `strata_plan`, `strata_core`, `strata_kernels`, `strata_engine`, `strata_prefill`, `strata_kernels_cpu`, `strata_spec`, parity binaries, `sm_80`/`sm_120` constraints, `STRATA_PORTABLE`, and `ggml-tq` overlay.
- [AMD HIP Backend](#9.2) — AMD ROCm / HIP support via `cmake/hip_backend.cmake`, `hip_compat` shims, `gfx` architecture defaults, WMMA/matrix-core kernels, Strix Halo / Radeon 780M hardware, and hipBLASLt/rocBLAS tuning tables.
- [Intel Arc / SYCL Port](#9.3) — The `sycl/` subtree, oneAPI build (`setup_intel.py`, `tools/build.sh`), migrated `.dp.cpp` units, `sycl_queue` abstractions, XMX/ESIMD MoE kernels, and Arc benchmarks.
- [Apple Silicon / Metal Backend](#9.4) — The `metal/` subtree, `setup_mac.py`, Window decode controller, `strata::gpu` runtime over Metal, MSL kernels (`moe_mm`, `qsa`, `gdn`, `gemv`, `gr`, `dense_mm`, `sample`), and packaging.
- [Docker, CI and Other Platforms](#9.5) — `Dockerfile`(s), `docker/` entrypoint, compose files, GitHub Actions workflows, DGX Spark Linux tooling, and older-GPU / V100 setup paths.

---

## Build System Architecture and Target Boundaries

The top-level `CMakeLists.txt` orchestrates target creation, enforcing minimal toolchain requirements (CMake 3.24+, C++20) and applying strict architecture capability guards (such as requiring compute capability `sm_80` or newer for advanced CUDA kernels) [CMakeLists.txt:10-11](). 

The build pipeline isolates pure parsing and layout planning from hardware-specific kernels through explicit library boundaries, mapping natural architecture concepts directly into compiled core and execution components.

Title: "Strata Build Target Topology"
```mermaid
graph TD
    Root["CMakeLists.txt"] --> Artifact["strata_artifact\n(include/strata/artifact/gguf_reader.hpp)"]
    Root --> Plan["strata_plan\n(src/core/weights.cpp, layout.cpp)"]
    Plan --> Core["strata_core\n(src/core/session.cpp, layer.cpp)"]
    Core --> Kernels["strata_kernels\n(CUDA/HIP/Metal/SYCL)"]
    Core --> CPUKernels["strata_kernels_cpu\n(src/kernels/cpu/expert.hpp)"]
    Core --> Prefill["strata_prefill\n(src/prefill/prefill.cpp)"]
    Core --> Spec["strata_spec\n(include/strata/spec/window_rule.hpp)"]
    Kernels --> Engine["strata_engine\n(src/program/generate.cpp)"]
    CPUKernels --> Engine
    Prefill --> Engine
    Spec --> Engine
```

Sources:
- [CMakeLists.txt:1-11]()
- [src/program/generate.cpp:1-179]()
- [include/strata/spec/window_rule.hpp:1-27]()

---

## Platform Backends and Configuration Flags

Strata supports multiple hardware backends controlled via CMake options and environment configurations. The build system supports native NVIDIA CUDA, AMD HIP (both wave32 RDNA and wave64 gfx906 via `STRATA_HIP_GFX906`), Intel SYCL (`STRATA_ENABLE_SYCL`), and Apple Metal (`STRATA_GPU_METAL`) [CMakeLists.txt:12-93]().

Title: "Platform Backend Compilation Flags"
```mermaid
graph TD
    Config["CMake Configuration Flags"] --> CUDA["STRATA_ENABLE_CUDA\n(CMakeLists.txt)"]
    Config --> HIP["STRATA_ENABLE_HIP\n(cmake/hip_backend.cmake)"]
    Config --> GFX906["STRATA_HIP_GFX906\n(Compat Layer)"]
    Config --> SYCL["STRATA_ENABLE_SYCL\n(sycl/CMakeLists.txt)"]
    Config --> Metal["STRATA_GPU_METAL\n(metal/CMakeLists.txt)"]

    CUDA --> NvTarget["NVIDIA Ampere/Ada/Blackwell"]
    HIP --> HipTarget["AMD ROCm / RDNA"]
    GFX906 --> Gfx9Target["AMD MI50 / gfx906"]
    SYCL --> SyclTarget["Intel Arc / oneAPI"]
    Metal --> MetalTarget["Apple Silicon / mtl_rt"]
```

Sources:
- [CMakeLists.txt:12-93]()
- [metal/CMakeLists.txt:1-40]()

---

## 9.1 CMake Targets and Libraries

Strata defines distinct static and shared library boundaries to separate header-only GGUF parsing (`strata_artifact`), arithmetic weight planning (`strata_plan`), core session execution (`strata_core`), and compute implementations (`strata_kernels`, `strata_kernels_cpu`) [CMakeLists.txt:3-11](). 

For full details on target dependencies, compiler constraints (`sm_80`/`sm_120`), release portability flags (`STRATA_PORTABLE`), and the `ggml-tq` CMake overlay, see [CMake Targets and Libraries](#9.1).

Sources:
- [CMakeLists.txt:3-11]()
- [CMakeLists.txt:34-49]()

---

## 9.2 AMD HIP Backend

The AMD HIP backend compiles CUDA-shaped execution paths for AMD ROCm hardware via compatibility headers (`include/strata/hip_compat/`) and `cmake/hip_backend.cmake` [CMakeLists.txt:80-93](). It supports wave32 RDNA architectures (`gfx1100`, `gfx1201`) and wave64 legacy MI cards [CMakeLists.txt:93]().

For detailed documentation on arch defaults, WMMA kernel support, Strix Halo optimization, and tuning tables, see [AMD HIP Backend](#9.2).

Sources:
- [CMakeLists.txt:80-93]()
- [packaging/build_hip_linux.sh:1-40]()

---

## 9.3 Intel Arc / SYCL Port

The experimental Intel Arc backend (`sycl/`) leverages oneAPI (`icpx`), oneMKL, and specialized queue abstractions (`sycl_queue`) to run XMX/ESIMD MoE kernels [CMakeLists.txt:12-22](). 

For configuration scripts, migrated `.dp.cpp` modules, and benchmark tools, see [Intel Arc / SYCL Port](#9.3).

Sources:
- [CMakeLists.txt:12-22]()

---

## 9.4 Apple Silicon / Metal Backend

The Apple Silicon backend (`metal/`) implements the `strata::gpu` runtime over Apple Metal, featuring Metal Shading Language (MSL) kernels (`moe_mm`, `qsa`, `gdn`, `gemv`, `gr`, `dense_mm`, `sample`), window decode controllers, and ExpertStream SSD streaming [src/program/generate.cpp:129-131]().

For bootstrap workflows (`setup_mac.py`), notarization, and packaging scripts, see [Apple Silicon / Metal Backend](#9.4).

Sources:
- [metal/CMakeLists.txt:1-40]()
- [src/program/generate.cpp:129-131]()

---

## 9.5 Docker, CI and Other Platforms

Containerized execution, CI/CD pipelines, and enterprise deployment utilities are organized around modular Dockerfiles, docker-compose profiles for NVIDIA, AMD, and Intel hardware, and GitHub Actions workflows.

For instructions on DGX Spark Linux tooling, V100/older-GPU fallback paths, and image distribution, see [Docker, CI and Other Platforms](#9.5).

Sources:
- [CMakeLists.txt:1-11]()

---

# Page: CMake Targets and Libraries

# CMake Targets and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/amd_split_report.yml](.github/ISSUE_TEMPLATE/amd_split_report.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [include/strata/core/nv_defaults.hpp](include/strata/core/nv_defaults.hpp)
- [include/strata/core/sm120_series.hpp](include/strata/core/sm120_series.hpp)
- [include/strata/prefill/pf_fused_override.hpp](include/strata/prefill/pf_fused_override.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [packaging/build_split_hip.sh](packaging/build_split_hip.sh)
- [src/core/nv_defaults.cpp](src/core/nv_defaults.cpp)
- [src/core/nv_defaults_test.cpp](src/core/nv_defaults_test.cpp)
- [src/prefill/moe_fused.cu](src/prefill/moe_fused.cu)
- [src/prefill/moe_fused_iq.cu](src/prefill/moe_fused_iq.cu)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [src/split/CMakeLists.txt](src/split/CMakeLists.txt)
- [src/split/src/hip/mma.h](src/split/src/hip/mma.h)
- [src/split/src/hip/selftest_policy.hpp](src/split/src/hip/selftest_policy.hpp)
- [src/split/src/model.cpp](src/split/src/model.cpp)
- [src/split/src/moe_mma.cuh](src/split/src/moe_mma.cuh)
- [src/split/src/selftest.cu](src/split/src/selftest.cu)
- [src/split/src/selftest.hpp](src/split/src/selftest.hpp)
- [src/split/tools/selftest_main.cpp](src/split/tools/selftest_main.cpp)
- [src/split/tools/selftest_policy_test.cpp](src/split/tools/selftest_policy_test.cpp)

</details>



## Purpose and Scope

This page documents the Strata build system, detailing CMake targets, library boundaries, compilation flags, architecture validation rules, portability settings, and the upstream `ggml-tq` overlay cmake mechanism. Strata separates its build graph into non-CUDA structural components (such as GGUF parsing and execution planning) and hardware-accelerated runtime targets (such as CUDA compute kernels, execution engines, and CPU fallback paths).

The build infrastructure enforces strict GPU architecture constraints to prevent silent performance regressions or runtime compatibility failures on unsupported hardware.

Sources: [`CMakeLists.txt:1-110`](), [`cmake/strata_ggml_tq_overlay.cmake:1-50`]()

---

## Library Boundaries and Target Inventory

Strata organizes its functionality into distinct CMake targets. Some targets are header-only interface libraries to guarantee zero-overhead compilation and avoid symbol duplication bugs, while others are compiled static libraries managing hardware resources, CUDA streams, and execution states.

| Target Name | Target Type | Primary Role | Source Files / Directory |
| :--- | :--- | :--- | :--- |
| `strata_artifact` | INTERFACE | Header-only GGUF file parser and scalar dequantization reference paths. | `include/strata/artifact/` [`CMakeLists.txt:3-5`]() |
| `strata_plan` | INTERFACE | Arithmetic execution planner, weight layouts, and VRAM slot budgeting. | `include/strata/plan/` [`CMakeLists.txt:3-5`]() |
| `strata_core` | STATIC | Core runtime structures, device management, pinned memory, graphs, and weights. | `src/core/` [`CMakeLists.txt:1-110`]() |
| `strata_kernels` | STATIC | CUDA compute kernels for quantized GEMV, MoE routing, and attention. | `src/kernels/` [`CMakeLists.txt:7-9`]() |
| `strata_engine` | STATIC | Orchestrates session execution, expert caching, and tier streaming. | `src/program/generate.cpp:38`() |
| `strata_prefill` | STATIC | Batched prefill pipelines, cuBLAS tensor-core GEMMs, and logits selection. | `src/prefill/` [`CMakeLists.txt:1-110`]() |
| `strata_kernels_cpu` | STATIC | CPU-side fallback kernels (AVX2 / AVX-512) for expert and expert layout processing. | `src/kernels/cpu/` [`CMakeLists.txt:35-38`]() |
| `strata_spec` | STATIC | Speculative decoding controllers, suffix drafters, and token acceptance logic. | `src/spec/` [`CMakeLists.txt:1-110`]() |

### Gyro Trellis Overlay and ggml-tq Integration

The build script incorporates an optional Gyro trellis MMQ prompt kernel overlay over an upstream `llama.cpp` layout through `STRATA_MMQ_TQ_OVERLAY` [`CMakeLists.txt:101`] (or related overlay options). This mechanism writes header overlays at configure time via `cmake/strata_ggml_tq_overlay.cmake` to integrate specialized quantization and trellis structures without modifying core third-party submodule trees directly.

Sources: [`CMakeLists.txt:1-110`](), [`src/program/generate.cpp:38`](), [`cmake/strata_ggml_tq_overlay.cmake:1-50`]()

---

## Architecture Constraints and Portability

Strata is optimized for modern NVIDIA architectures, primarily targeting `sm_120` (RTX 50-series / Blackwell) while maintaining strict requirements for compute capability 8.0 or newer (`sm_80` or higher, such as Ampere, Hopper, and Blackwell series).

### GPU Architecture Validation Logic

When CUDA targets are enabled, the build system inspects target architectures and enforces a strict guard against pre-Ampere hardware (`< sm_80`). Silently building for older architectures would produce binaries that yield incorrect performance characteristics or unsupported instruction failures (such as native bfloat16 math and tensor-float-32 matrix multiply-accumulate operations) [`CMakeLists.txt:7-9`].

Sources: [`CMakeLists.txt:7-9`]()

### Portability Flag (`STRATA_PORTABLE`) and ISA Floors

The `STRATA_PORTABLE` option controls whether binaries are built for distribution across heterogeneous host machines:
* When enabled alongside MSVC (`STRATA_PORTABLE` and `MSVC`), `CMAKE_MSVC_RUNTIME_LIBRARY` is forced to `MultiThreaded`, linking the MSVC runtime statically so that target systems do not require the Visual C++ redistributable [`CMakeLists.txt:47-49`].
* It configures the ggml CPU backend to target an AVX2 baseline rather than relying on host-specific instruction sets [`CMakeLists.txt:31-34`].
* The `STRATA_ISA_FLOOR` option allows building for older CPUs without AVX2, such as "avx" (Sandy/Ivy Bridge: AVX, no FMA/F16C/AVX2) or "none" (SSE4.2 + POPCNT: Nehalem/Westmere). This is mutually exclusive with `STRATA_PORTABLE` [`CMakeLists.txt:39-46`].

Sources: [`CMakeLists.txt:31-49`]()

---

## Executables and Parity Binaries

In addition to core libraries, Strata compiles several standalone executables and diagnostic verification utilities.

*   **`strata-gguf`**: Parses GGUF artifact metadata and validates tensor structures [`CMakeLists.txt:1-110`]().
*   **`strata-dequant`**: Acts as a command-line utility and self-test harness for scalar dequantization routines [`CMakeLists.txt:1-110`]().
*   **`strata-plan`**: Executes arithmetic planning calculations for expert placement and memory budgeting [`CMakeLists.txt:1-110`]().
*   **Parity Binaries (`*_parity`)**: Executables that compare optimized GPU and CPU kernel outputs against reference scalar implementations to guarantee numerical correctness [`CMakeLists.txt:94-98`].
*   **`strata-generate`**: The main driver program that composes components into a token generation pipeline. It handles embedding, layer graphs, `lm_head` sampling, and token generation. It does not include a tokenizer, expecting prompt IDs via `--tokens` for consistency with `llama.cpp` comparisons [`src/program/generate.cpp:2-17`].

Sources: [`CMakeLists.txt:1-110`](), [`src/program/generate.cpp:2-17`]()

---

## Diagram: Natural Language Space to Code Entity Space (Libraries & Targets)

The following diagram bridges conceptual system layers to their exact CMake target definitions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ArtifactParser"]
        B["ExecutionPlanner"]
        C["CoreRuntime"]
        D["ComputeKernels"]
        E["EngineOrchestration"]
        F["PrefillPipeline"]
        G["CPUKernels"]
        H["SpeculativeDecoding"]
        I["MainGeneratorProgram"]
        J["TrellisOverlay"]
    end

    subgraph "CodeEntitySpace"
        T1["strata_artifact\n(INTERFACE)"]
        T2["strata_plan\n(INTERFACE)"]
        T3["strata_core\n(STATIC)"]
        T4["strata_kernels\n(STATIC)"]
        T5["strata_engine\n(STATIC)"]
        T6["strata_prefill\n(STATIC)"]
        T7["strata_kernels_cpu\n(STATIC)"]
        T8["strata_spec\n(STATIC)"]
        T9["strata-generate\n(EXECUTABLE)"]
        T10["ggml_tq_overlay\n(CMAKE)"]
    end

    A --> T1
    B --> T2
    C --> T3
    D --> T4
    E --> T5
    F --> T6
    G --> T7
    H --> T8
    I --> T9
    J --> T10

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [`CMakeLists.txt:1-110`](), [`src/program/generate.cpp:2-17`](), [`cmake/strata_ggml_tq_overlay.cmake:1-50`]()

---

## Diagram: Natural Language Space to Code Entity Space (Build Configuration & Constraints)

This diagram maps build configuration options and hardware constraints to their corresponding CMake validation blocks and flags.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CFG["PortabilityConfiguration"]
        GPU["GPUArchitectureCheck"]
        ISA["ISAFloorSelection"]
        SYCL["IntelArcSYCLBackend"]
        HIP["AMDHIPBackend"]
        OVERLAY["TrellisOverlayConfig"]
    end

    subgraph "CodeEntitySpace"
        O1["STRATA_PORTABLE\nCMakeLists.txt:34"] --> M1["CMAKE_MSVC_RUNTIME_LIBRARY\nMultiThreaded"]
        O2["STRATA_ENABLE_CUDA\nCMakeLists.txt:80"] --> M2["ArchitectureConstraintCheck\n(sm_80+)"]
        O3["STRATA_ISA_FLOOR\nCMakeLists.txt:39"] --> M3["OlderCPUBuildSupport\n(avx, none)"]
        O4["STRATA_ENABLE_SYCL\nCMakeLists.txt:14"] --> M4["SYCLBackendExclusion\n(CUDA/HIP off)"]
        O5["STRATA_ENABLE_HIP\nCMakeLists.txt:93"] --> M5["HIPBackendExclusion\n(SYCL off)"]
        O6["STRATA_HIP_GFX906\nCMakeLists.txt:86"] --> M6["GFX906CompatLayer\n(enables CUDA)"]
        O7["STRATA_MMQ_TQ_OVERLAY\nCMakeLists.txt:101"] --> M7["ggml_tq_overlay_script\n(cmake/strata_ggml_tq_overlay.cmake)"]
    end

    CFG --> O1
    GPU --> O2
    ISA --> O3
    SYCL --> O4
    HIP --> O5
    HIP --> O6
    OVERLAY --> O7

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [`CMakeLists.txt:1-110`](), [`cmake/strata_ggml_tq_overlay.cmake:1-50`]()

---

# Page: AMD HIP Backend

# AMD HIP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/AI_REFERENCE.md](docs/AI_REFERENCE.md)
- [docs/AMD_HIP.md](docs/AMD_HIP.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [docs/STRIX_HALO_WINDOWS.md](docs/STRIX_HALO_WINDOWS.md)
- [docs/release-notes-0.2.7.md](docs/release-notes-0.2.7.md)
- [include/strata/core/amd_community.hpp](include/strata/core/amd_community.hpp)
- [include/strata/core/arch_defaults.hpp](include/strata/core/arch_defaults.hpp)
- [include/strata/core/gfx12_extra.hpp](include/strata/core/gfx12_extra.hpp)
- [include/strata/core/verify.hpp](include/strata/core/verify.hpp)
- [include/strata/hip_compat/intrinsics.hpp](include/strata/hip_compat/intrinsics.hpp)
- [include/strata/prefill/gemm.hpp](include/strata/prefill/gemm.hpp)
- [include/strata/prefill/kernels.hpp](include/strata/prefill/kernels.hpp)
- [src/core/amd_community_test.cpp](src/core/amd_community_test.cpp)
- [src/core/arch_defaults.cpp](src/core/arch_defaults.cpp)
- [src/core/arch_defaults_test.cpp](src/core/arch_defaults_test.cpp)
- [src/core/gfx12_extra_test.cpp](src/core/gfx12_extra_test.cpp)
- [src/core/verify.cpp](src/core/verify.cpp)
- [src/kernels/cuda/qsa_select.cu](src/kernels/cuda/qsa_select.cu)
- [src/prefill/gdn_wmma12.inc](src/prefill/gdn_wmma12.inc)
- [src/prefill/gemm.cu](src/prefill/gemm.cu)
- [src/prefill/pf_cover_test.cu](src/prefill/pf_cover_test.cu)
- [src/prefill/qsa_nr_parity.cu](src/prefill/qsa_nr_parity.cu)
- [tests/hip/gdn_chunked.cpp](tests/hip/gdn_chunked.cpp)
- [tests/hip/gdn_stage_bench.cpp](tests/hip/gdn_stage_bench.cpp)
- [tools/hip/gfx1030-rocblas-5.2.0.dabb6df2b98-dirty.txt](tools/hip/gfx1030-rocblas-5.2.0.dabb6df2b98-dirty.txt)
- [tools/hip/gfx1030-rocblas-5.4.0.ad84daa81c.txt](tools/hip/gfx1030-rocblas-5.4.0.ad84daa81c.txt)

</details>



This page details the implementation of the AMD HIP backend for Strata, covering its integration into the build system [cmake/hip_backend.cmake:1-119](), compatibility shims (`include/strata/hip_compat`) [include/strata/hip_compat/cuda_runtime.h:1-149](), architecture validation and package mapping [docs/AMD_HIP.md:28-64](), KFD topology detection (`tools/test_setup_amd.py`) [tools/test_setup_amd.py:1-67](), architecture-specific default environment variables (`src/core/arch_defaults.cpp`, `include/strata/core/arch_defaults.hpp`, `include/strata/core/gfx12_extra.hpp`) [src/core/arch_defaults.cpp:1-92](), [include/strata/core/arch_defaults.hpp:1-79](), [include/strata/core/gfx12_extra.hpp:1-63](), memory budgeting on Windows and Linux UMA systems, and `hipBLASLt`/`rocBLAS` tuning infrastructure [docs/AMD_HIP.md:75-96]().

## Build System Integration and Architecture Support

The AMD HIP backend is configured via CMake through `cmake/hip_backend.cmake` [cmake/hip_backend.cmake:1-119](). When `STRATA_USE_HIP` is enabled, the build system discovers compilers, packages, and target architectures. Supported architectures are categorized into validated (`gfx1100`, `gfx1201`), community-validated (`gfx1101`, `gfx1200`), and unvalidated/experimental configurations (`gfx1030`, `gfx1151` Strix Halo, `gfx1103` Radeon 780M) [cmake/hip_backend.cmake:13-15](), [docs/AMD_HIP.md:28-44]().

CMake normalizes `CMAKE_HIP_ARCHITECTURES`, checks them against supported lists, and exposes `STRATA_HIP_ARCHS` to the runtime `src/core/device.cu` for device validation at startup [cmake/hip_backend.cmake:18-44](). The target `strata_hip_runtime` is created as an interface library bundling compatibility directories, compile definitions, and the `hip::host` package [cmake/hip_backend.cmake:95-108]().

Ready-made package variants (`rx9070`, `rdna3`, `rdna2`, `halo`, `rx6000`) carry matching ROCm runtimes (such as TheRock wheels or ROCm 7.x distributions) and architecture-specific kernel binaries [docs/AMD_HIP.md:49-64](). Setup detects connected AMD hardware by inspecting the kernel's KFD topology (`/sys/class/kfd` and `/sys/class/drm`) [tools/test_setup_amd.py:1-34]().

### Diagram: Build System & Architecture Mapping

```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        Config[""CMake HIP Configuration""]
        ArchSel[""Target GPU Architecture Selection""]
        PkgFind[""ROCm Toolkit Discovery""]
        RuntimeCheck[""Startup Device Validation""]
    end

    subgraph CodeSpace["Code Entity Space"]
        CMakeScript[""cmake/hip_backend.cmake""]
        ArchLists[""_strata_hip_validated & _strata_hip_community""]
        FindPkgs[""find_package(hip), find_package(hipblas), find_package(hipblaslt)""]
        DeviceCu[""src/core/device.cu:arch_problem""]
        RuntimeMacro[""STRATA_HIP_ARCHS""]
    end

    Config --> CMakeScript
    ArchSel --> ArchLists
    ArchLists --> RuntimeMacro
    RuntimeMacro --> DeviceCu
    PkgFind --> FindPkgs
    RuntimeCheck --> DeviceCu
```
Sources: [cmake/hip_backend.cmake:1-44](), [src/core/device.cu:27-64](), [tools/test_setup_amd.py:1-34]()

---

## HIP Compatibility Shims and Intrinsics

To avoid maintaining a separate codebase for AMD, Strata maps CUDA runtime API calls and device intrinsics to HIP via headers placed in `include/strata/hip_compat` [include/strata/hip_compat/cuda_runtime.h:1-149]().

### Runtime API Translation

`include/strata/hip_compat/cuda_runtime.h` maps CUDA functions, types, and error codes to their HIP equivalents using preprocessor macros [include/strata/hip_compat/cuda_runtime.h:17-124](). On Windows, `cudaMemGetInfo` is intercepted and mapped to `strata::hip_compat::mem_get_info`, which queries DXGI video memory budgets via adapter probes to prevent over-allocation when desktop compositing consumes VRAM [include/strata/hip_compat/cuda_runtime.h:84-95](), [src/core/device.cu:106-171]().

### Diagram: Compatibility Shim and Memory Budgeting Data Flow

```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        CudaCall[""CUDA Runtime API Call (cudaMemGetInfo)""]
        WinVRAM[""Windows WDDM Video Memory Budgeting""]
        ShimMapping[""Header-based API Translation""]
    end

    subgraph CodeSpace["Code Entity Spaces"]
        HeaderShim[""include/strata/hip_compat/cuda_runtime.h""]
        MemGetInfoImpl[""strata::hip_compat::mem_get_info""]
        DxgiAdapter[""budget_adapter() / DXGIAdapter3""]
        DeviceCu[""src/core/device.cu""]
    end

    CudaCall --> HeaderShim
    HeaderShim --> MemGetInfoImpl
    WinVRAM --> DxgiAdapter
    DxgiAdapter --> MemGetInfoImpl
    MemGetInfoImpl --> DeviceCu
```
Sources: [include/strata/hip_compat/cuda_runtime.h:17-95](), [src/core/device.cu:106-171]()

### Device Intrinsics

`include/strata/hip_compat/intrinsics.hpp` supplies device-level operations for wave32 architectures:
- `dp4a`: Uses `__builtin_amdgcn_sudot4` on RDNA3/RDNA4 and `__builtin_amdgcn_sdot4` on RDNA2 [include/strata/hip_compat/intrinsics.hpp:17-29]().
- `byte_perm`: Mapped to `__builtin_amdgcn_perm` [include/strata/hip_compat/intrinsics.hpp:60-63]().
- Packed SIMD arithmetic implementing SWAR operations across 32-bit registers [include/strata/hip_compat/intrinsics.hpp:65-97]().

Sources: [include/strata/hip_compat/cuda_runtime.h:1-149](), [include/strata/hip_compat/intrinsics.hpp:1-136]()

---

## Architecture Defaults, Strix Halo, and RDNA4 Support

Expert caching and VRAM budgeting operate across discrete GPUs and unified memory (UMA) architectures such as the Ryzen AI Max "Strix Halo" APU (`gfx1151`) [docs/STRIX_HALO.md:1-12]() and RDNA4 (`gfx1200`, `gfx1201`) [src/core/arch_defaults.cpp:27-54](). 

`src/core/arch_defaults.cpp` and `include/strata/core/arch_defaults.hpp` implement `arch_default_env()` which applies architecture-specific environment defaults at engine startup [src/core/arch_defaults.cpp:13-92](), [include/strata/core/arch_defaults.hpp:15-28](). For Strix Halo (`gfx1151`), these include gated delta net optimizations (`STRATA_GDN_HEAD`, `STRATA_GDN_PP`, `STRATA_GDN_CONVL2`), hyper-connection exact matching (`STRATA_HCD_EXACT`), and stream isolation (`STRATA_SH_STREAM`) [src/core/arch_defaults.cpp:55-81](). On Windows Strix Halo environments, `parallel_default_env()` and `launch_default_env()` inject parallel-request stacks (`STRATA_BATCH_CONCURRENT_READ`) and helper-thread window launches (`STRATA_VERIFY_ASYNC_LAUNCH=1`) to mitigate launch stalls [src/core/arch_defaults_test.cpp:33-56](), [src/core/arch_defaults.cpp:66-77]().

For RDNA4 (`gfx1200`, `gfx1201`), prompt and decode switches are defined in `arch_default_env()` [src/core/arch_defaults.cpp:27-62](), complemented by `include/strata/core/gfx12_extra.hpp` which provides exact extras (`STRATA_HEAD_MIX_MULTI=1`) and value-changing switches (`STRATA_SELECT_WMMA=1`, `STRATA_SELECT_ALT_MIN_TOKENS=28672`) [include/strata/core/gfx12_extra.hpp:1-63]().

Sources: [src/core/arch_defaults.cpp:13-92](), [include/strata/core/arch_defaults.hpp:1-79](), [include/strata/core/gfx12_extra.hpp:1-63](), [src/core/arch_defaults_test.cpp:1-130](), [docs/STRIX_HALO.md:1-50]()

---

## WMMA / Matrix-Core Kernels, Prefill, and GDN Prompt Pipelines

High-throughput prefill GEMM operations and DeltaNet (GDN) recurrence pipelines leverage AMD matrix-core instructions (WMMA) on RDNA3/RDNA4 architectures. `src/prefill/gemm.cu` manages ROCm/hipBLASLt/rocBLAS bindings, including FP16 range monitoring (`gemm_set_f16_range()`, `widen_rows_f16`) and sticky error handling for Windows HIP runtimes (`STRATA_ABSORB_HIPBLAS_STICKY`) [src/prefill/gemm.cu:75-170](). 

Production-linked benchmarking of the GDN prompt stage is implemented in `tests/hip/gdn_stage_bench.cpp`, validating gated delta net blocks, convolution, and fused recurrence across 4K, 16K, and 32K token context tiers [tests/hip/gdn_stage_bench.cpp:1-123]().

Sources: [src/prefill/gemm.cu:1-1488](), [tests/hip/gdn_stage_bench.cpp:1-193]()

---

## `hipBLASLt` and `rocBLAS` Tuning Tables

For high-throughput prefill GEMM operations, Strata integrates `hipBLASLt` (and `rocBLAS` on RDNA2 `gfx103x` targets). Prefill execution consults pre-calibrated tuning tables located in `tools/hip/` (e.g., `tools/hip/gfx1100-hipblaslt-100401.txt`, `tools/hip/gfx1151-hipblaslt-100400.txt`) [docs/AMD_HIP.md:75-84]().

Packaged engines carry matching tuning tables and select them based on user settings (`STRATA_HIPBLASLT_TABLE=on|off`, `STRATA_HIPBLASLT_TUNING=<file>`) [docs/AMD_HIP.md:89-96](). If no matching tuning table is found or loaded, the engine falls back to standard untuned hipBLAS/rocBLAS calls.

Sources: [docs/AMD_HIP.md:75-96](), [cmake/hip_backend.cmake:58-90]()

---

# Page: Intel Arc / SYCL Port

# Intel Arc / SYCL Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/INTEL.md](docs/INTEL.md)
- [packaging/build_sycl_linux.sh](packaging/build_sycl_linux.sh)
- [strata_control/intel_spec.py](strata_control/intel_spec.py)
- [sycl/CMakeLists.txt](sycl/CMakeLists.txt)
- [sycl/include/strata/core/short_cache.hpp](sycl/include/strata/core/short_cache.hpp)
- [sycl/include/strata/core/verify.hpp](sycl/include/strata/core/verify.hpp)
- [sycl/include/strata/kernels/iq4_lut.hpp](sycl/include/strata/kernels/iq4_lut.hpp)
- [sycl/include/strata/kernels/sampler.hpp](sycl/include/strata/kernels/sampler.hpp)
- [sycl/include/strata/sycl_queue.hpp](sycl/include/strata/sycl_queue.hpp)
- [sycl/include/strata/uc_probe.hpp](sycl/include/strata/uc_probe.hpp)
- [sycl/serve/server_intel.py](sycl/serve/server_intel.py)
- [sycl/setup_intel.py](sycl/setup_intel.py)
- [sycl/src/core/short_cache_test.cpp](sycl/src/core/short_cache_test.cpp)
- [sycl/src/core/verify.cpp](sycl/src/core/verify.cpp)
- [sycl/src/core/verify_refusal_test.cpp](sycl/src/core/verify_refusal_test.cpp)
- [sycl/src/kernels/cuda/fused_gr.dp.cpp](sycl/src/kernels/cuda/fused_gr.dp.cpp)
- [sycl/src/kernels/cuda/iq_kernels.dp.cpp](sycl/src/kernels/cuda/iq_kernels.dp.cpp)
- [sycl/src/kernels/cuda/native_mmvq.dp.cpp](sycl/src/kernels/cuda/native_mmvq.dp.cpp)
- [sycl/src/kernels/cuda/qsa_decode_attn.dp.cpp](sycl/src/kernels/cuda/qsa_decode_attn.dp.cpp)
- [sycl/src/kernels/cuda/qsa_select.dp.cpp](sycl/src/kernels/cuda/qsa_select.dp.cpp)
- [sycl/src/kernels/cuda/verify_kernels.dp.cpp](sycl/src/kernels/cuda/verify_kernels.dp.cpp)
- [sycl/src/kernels/fused_gr_bench.cpp](sycl/src/kernels/fused_gr_bench.cpp)
- [sycl/src/kernels/gdn_parity.cpp](sycl/src/kernels/gdn_parity.cpp)
- [sycl/src/kernels/native_expert_bench.cpp](sycl/src/kernels/native_expert_bench.cpp)
- [sycl/src/kernels/qsa_prompt_attn_parity.cpp](sycl/src/kernels/qsa_prompt_attn_parity.cpp)
- [sycl/src/kernels/slot_history_test.cpp](sycl/src/kernels/slot_history_test.cpp)
- [sycl/src/prefill/prefill.cpp](sycl/src/prefill/prefill.cpp)
- [sycl/src/program/generate.cpp](sycl/src/program/generate.cpp)
- [sycl/tools/build.sh](sycl/tools/build.sh)
- [tests/sycl/test_intel_two_card_spec.py](tests/sycl/test_intel_two_card_spec.py)
- [tests/terminal/test_intel_cards_029.py](tests/terminal/test_intel_cards_029.py)

</details>



The purpose and scope of this page document the implementation details of Strata's Intel Arc / SYCL backend (`sycl/` subtree) [docs/INTEL.md:1-10](). This port adapts Strata's native CUDA execution engine to Intel oneAPI / SYCL, enabling large MoE models to run on consumer and professional Intel Arc GPUs (e.g., Arc Pro B70, Pro B60, A770, A750) with tiered offloading, XMX/ESIMD hardware acceleration, and the OpenAI/Anthropic API server unchanged [docs/INTEL.md:1-10]().

---

## 1. oneAPI Build System and Environment

The build system for the SYCL port is maintained as a separate subdirectory (`sycl/`) so that upstream CUDA/HIP codebase files remain untouched [sycl/CMakeLists.txt:1-8](). 

### Build Configuration & Compilation Flow
The primary build configuration is handled by `sycl/CMakeLists.txt`, which wraps standard C++20 targets with `-fsycl`, sets sub-group sizing, and supports ahead-of-time (AOT) compilation via `STRATA_SYCL_AOT` (e.g., `bmg-g31` for Battlemage) or JIT compilation from SPIR-V [sycl/CMakeLists.txt:1-46](). 

Title: "Build Configuration and Code Resolution Flow in strata_sycl"
```mermaid
graph TD
    A["UserBuildInvocation"] --> B["sycl/tools/build.sh"]
    B --> C["sycl/CMakeLists.txt"]
    C -->|Check STRATA_SYCL_AOT| D{"AOT Device Set?"}
    D -->|Yes e.g. bmg-g31| E["ocloc SPIR-V Gen & Target Compilation"]
    D -->|No JIT| F["SPIR-V Runtime JIT Compilation"]
    E --> G["Executable: strata_sycl"]
    F --> G
    
    sub5["Sources: sycl/CMakeLists.txt:1-102, sycl/tools/build.sh:1-40"]
    classDef default stroke:#000,fill:#fff;
```
*Sources: [sycl/CMakeLists.txt:1-102](), [sycl/tools/build.sh:1-40]()*

To prevent numerical drift and kernel mismatch against reference `ggml` implementation values, the build forces correctly-rounded divides and square roots (`-cl-fp32-correctly-rounded-divide-sqrt`) [sycl/CMakeLists.txt:73-85]() and applies stateless 64-bit addressing on JIT builds (`-ze-opt-greater-than-4GB-buffer-required`) to prevent 32-bit offset overflows in large expert caches [sycl/CMakeLists.txt:86-100]().

The installation and wrapper scripts orchestrate containerized builds inside the `strata-sycl-dev` Docker image, while `sycl/setup_intel.py` hooks into the primary `setup.py` framework via `setup as S` to adapt paths, set up VRAM reserves, and configure backend parameters [sycl/setup_intel.py:1-40]().

Title: "Intel Setup Integration and Container Bridge"
```mermaid
graph TD
    A["UserCommand: setup.sh --backend sycl"] --> B["setup.py entry point"]
    B --> C["sycl/setup_intel.py"]
    C --> D["intel_gpus SYSFS Probe"]
    C --> E["sycl/serve/strata-sycl.sh"]
    E --> F["Docker Image: strata-sycl-dev"]
    F --> G["Server Runtime: sycl/serve/server_intel.py"]

    sub5["Sources: sycl/setup_intel.py:1-45, sycl/serve/strata-sycl.sh:1-30"]
    classDef default stroke:#000,fill:#fff;
```
*Sources: [sycl/setup_intel.py:1-45](), [sycl/serve/strata-sycl.sh:1-30]()*

Sources: [sycl/CMakeLists.txt:1-116](), [sycl/setup_intel.py:1-41](), [sycl/tools/build.sh:1-50]()

---

## 2. Core SYCL Abstractions and Memory Management

Because CUDA runtime constructs (streams, memory allocation, caching behavior) do not translate directly to Level Zero or OpenCL backends, `sycl/include/strata/` provides dedicated compatibility abstractions.

### Queue and Polled Host Memory (`sycl_queue.hpp`)
CUDA null streams are translated into default in-order SYCL queues via `strata::q_of()` [sycl/include/strata/sycl_queue.hpp:11-15](). For large memory regions, `strata::big_fill_zero()` breaks multi-gigabyte zero initializations into smaller chunks processed via parallel loops or blitter fallbacks to avoid hardware timeout errors on the `xe` driver [sycl/include/strata/sycl_queue.hpp:18-40]().

To allow device kernels to successfully poll host-mapped memory flags without getting trapped in L3 cache persistence (notably on Alchemist/i915 architectures), `host_malloc_polled()` allocates host USM utilizing Level Zero's `ZE_HOST_MEM_ALLOC_FLAG_BIAS_UNCACHED` flag when available [sycl/include/strata/sycl_queue.hpp:42-92](). The driver environment is interrogated through `intel_gpu_driver()` [sycl/include/strata/sycl_queue.hpp:100-117]() and `intel_gpu_gen()` [sycl/include/strata/sycl_queue.hpp:120-143]().

Title: "Queue, Memory Allocation, and Hardware Probe Code Architecture"
```mermaid
graph TD
    A["strata::q_of"] -->|Translate Stream| B["dpct::get_in_order_queue"]
    C["strata::big_fill_zero"] -->|Chunked Zero Fill| D["sycl::queue::parallel_for / memset"]
    E["strata::host_malloc_polled"] -->|Level Zero Bias| F["zeMemAllocHost with ZE_HOST_MEM_ALLOC_FLAG_BIAS_UNCACHED"]
    E -->|Fallback| G["sycl::malloc_host"]
    H["strata::intel_gpu_gen"] -->|Inspect Architecture| I["sycl::ext::oneapi::experimental::architecture"]

    sub5["Sources: sycl/include/strata/sycl_queue.hpp:11-143"]
    classDef default stroke:#000,fill:#fff;
```
*Sources: [sycl/include/strata/sycl_queue.hpp:11-143]()*

### Doorbell and Cache Bypassing (`sycl_doorbell.hpp`)
Strata's decode loop relies on a bidirectional handshake where the GPU updates ring counters and the host polls them. Standard `volatile` qualifiers do not guarantee cache-bypassing reads on Intel hardware [sycl/include/strata/sycl_doorbell.hpp:1-9](). The port introduces explicit cache control hints using `sycl::ext::oneapi::experimental::annotated_ptr` with `cache_mode::uncached` across L1 and L3 cache levels via `sys_load()` and `sys_store()` [sycl/include/strata/sycl_doorbell.hpp:30-84]().

Title: "Doorbell Handshake and Cache-Bypassing Memory Flow"
```mermaid
graph TD
    A["HostOrDeviceWrite"] --> B["sys_store / sys_store_mapped"]
    B --> C["annotated_ptr with uncached L1/L3 hint"]
    C --> D["System Scope Atomic Fence"]
    D --> E["Physical Memory / Ring Update"]
    E --> F["sys_load with acquire fence & uncached read hint"]
    F --> G["Device Kernel Spin-Poll Success"]

    sub5["Sources: sycl/include/strata/sycl_doorbell.hpp:30-84"]
    classDef default stroke:#000,fill:#fff;
```
*Sources: [sycl/include/strata/sycl_doorbell.hpp:30-84]()*

### Sizing and Short Cache Logic (`short_cache.hpp`)
When VRAM is constrained, `strata::core::size_short_cache()` systematically reduces cache chunks and reserves according to fixed policy tiers, while `pick_kv_resident()` selects the largest KV cache window size that fits within available device memory [sycl/include/strata/core/short_cache.hpp:15-50]().

Sources: [sycl/include/strata/sycl_queue.hpp:1-143](), [sycl/include/strata/sycl_doorbell.hpp:1-116](), [sycl/include/strata/core/short_cache.hpp:1-52]()

---

## 3. Migrated Translation Units and Kernels

Ported CUDA translation units (`.cu`) are migrated to SYCL translation units (`.dp.cpp`) under `sycl/src/`. 

### The Generate Driver (`generate.cpp`)
The main execution driver `strata generate` (`sycl/src/program/generate.cpp`) composes embedding lookups, captured layer graphs behind the doorbell mechanism, language model heads (`lm_head`), and sampling steps into token loops [sycl/src/program/generate.cpp:1-23](). It interfaces directly with probes (`strata::uc_probe`), conversation state handlers, and verification structures [sycl/src/program/generate.cpp:25-95]().

### In-Process Kernel Probing (`uc_probe.hpp`)
To diagnose performance degradation caused by uncached host memory on Arc Alchemist architectures, `uc_probe("tag")` executes a suite of memory-bound GEMVs, ALU-bound FMA loops, and latency tests on the engine queue, supporting injection of deliberate memory poisoning via `ucprobe::poison()` [sycl/include/strata/uc_probe.hpp:1-75]().

### SWAR Optimizations in Quantized Kernels (`iq_kernels.dp.cpp`)
To optimize quantized matrix multiplication and dequantization paths (such as `vec_dot_q2_0_q8_1` and `vec_dot_iq2_xxs_q8_1`), dpct-generated per-byte loops were replaced with SWAR (Simultaneous Word Arithmetic Operations) bit-manipulation helpers (`swar_ne4` and `swar_sub4`) to prevent vector ALU bottlenecks on execution units [sycl/src/kernels/cuda/iq_kernels.dp.cpp:125-143](). Codebook index lookups are executed via `get_int_from_table_16()` [sycl/src/kernels/cuda/iq_kernels.dp.cpp:63-93]().

### Decode and Verify Kernels (`verify_kernels.dp.cpp`, `qsa_decode_attn.dp.cpp`)
The verification window and attention pathways are implemented in `sycl/src/kernels/cuda/verify_kernels.dp.cpp` and `sycl/src/kernels/cuda/qsa_decode_attn.dp.cpp`, mirroring CUDA reference semantics bit-for-bit while incorporating SYCL sub-group arithmetic and `permute_sub_group_by_xor` shuffle primitives [sycl/src/kernels/cuda/verify_kernels.dp.cpp:1-110](), [sycl/src/kernels/cuda/qsa_decode_attn.dp.cpp:27-52]().

### XMX and ESIMD Matrix Multiply Accumulate (`xmx_moe.dp.cpp`, `esimd_moe.dp.cpp`)
For Battlemage and Xe2 architectures (`STRATA_XMX_SG16=1`), mixed-precision matrix operations leverage sub-group 16 `joint_matrix` APIs (`sycl::ext::oneapi::experimental::matrix`) inside `sycl/src/prefill/xmx_moe.dp.cpp` to accelerate Mixture of Experts (MoE) prefill and routing computations. Fused int8 ESIMD expert kernels (`esimd_moe.dp.cpp`) further optimize batch prompt processing when supported by the underlying IGC compiler.

Sources: [sycl/src/program/generate.cpp:1-23](), [sycl/include/strata/uc_probe.hpp:1-75](), [sycl/src/kernels/cuda/iq_kernels.dp.cpp:1-149](), [sycl/src/kernels/cuda/native_mmvq.dp.cpp:1-183](), [sycl/src/kernels/cuda/verify_kernels.dp.cpp:1-110](), [sycl/src/kernels/cuda/qsa_decode_attn.dp.cpp:27-111]()

---

## 4. Expert Sourcing and Prefill Execution

### Streaming Experts from GGUF (`gguf_expert_source.hpp`)
Unlike the standard CUDA engine which pins all expert weights into host RAM, the SYCL port streams experts directly from the GGUF artifact into VRAM (`--stream-experts`) [docs/INTEL.md:21-65](). Non-resident expert weights are fetched dynamically through `gguf_expert_source.cpp`, minimizing system RAM overhead [docs/INTEL.md:22]().

### Prefill Streaming Rings and DMA (`prefill.cpp`)
In `sycl/src/prefill/prefill.cpp`, token prompts exceeding threshold limits stream non-resident experts through a fixed ring-buffer [sycl/src/prefill/prefill.cpp:103-122](). Helper function `dma_direct()` evaluates whether expert buffers reside in host USM memory to determine if direct device-to-host DMA copies can bypass Level Zero staging buffer allocations [sycl/src/prefill/prefill.cpp:125-144]().

### Verification State Machine (`verify.hpp`)
`strata::core::Verifier` orchestrates speculative verification windows across all layers within a single captured graph, supporting snapshot management, sequence commits via `commit(n_keep)`, and DFlash2 layer tapping [sycl/include/strata/core/verify.hpp:1-116]().

Sources: [sycl/src/prefill/prefill.cpp:1-144](), [sycl/include/strata/core/verify.hpp:1-116](), [docs/INTEL.md:1-65]()

---

## 5. Serving Infrastructure and Benchmark Metrics

### Server Integration (`server_intel.py`)
Model execution is exposed via `sycl/serve/server_intel.py`, which subclasses standard FastAPI/OpenAI/Anthropic endpoints from `serve/server.py` while injecting Intel-specific VRAM telemetry, monitor status readings, and container path mappings [docs/INTEL.md:3-10]().

### Performance Profile & Benchmarks
Measured on an **Arc Pro B70 (32 GB)** using the Coder IQ1_M pack, the SYCL port achieves high throughput compared to alternative implementations:

| Metric | Strata SYCL Port (Arc Pro B70) | llama.cpp SYCL Backend |
| :--- | :--- | :--- |
| **Decode Speed (Coder IQ1_M)** | **78.2 tok/s** (19-tok prompt, 256 greedy tokens) <br> **66.6 tok/s** at 128K context | ~23–25 tok/s |
| **Prompt Reading** | **790 tok/s** (2,184 tokens) <br> **888 tok/s** (128K tokens) | ~150 tok/s |
| **Speculative Decoding (MTP)** | Supported (70-85% draft acceptance rate) | Not supported |
| **KV Resident Mode** | Supported (`--kv-resident`: KV in pinned host, active window in VRAM) | Limited |

Sources: [docs/INTEL.md:15-28](), [sycl/setup_intel.py:1-48](), [sycl/include/strata/sycl_queue.hpp:1-40](), [docs/INTEL_ARC.md:1-35](), [sycl/serve/server_intel.py:1-50]()

---

# Page: Apple Silicon / Metal Backend

# Apple Silicon / Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MAC.md](docs/MAC.md)
- [metal/kernels/dense_mm.metal](metal/kernels/dense_mm.metal)
- [metal/kernels/gdn.metal](metal/kernels/gdn.metal)
- [metal/kernels/gdn_prompt.metal](metal/kernels/gdn_prompt.metal)
- [metal/kernels/gdn_tprobe.metal](metal/kernels/gdn_tprobe.metal)
- [metal/kernels/gemv.metal](metal/kernels/gemv.metal)
- [metal/kernels/gemvu.metal](metal/kernels/gemvu.metal)
- [metal/kernels/glue.metal](metal/kernels/glue.metal)
- [metal/kernels/gr.metal](metal/kernels/gr.metal)
- [metal/kernels/hcf.metal](metal/kernels/hcf.metal)
- [metal/kernels/moe.metal](metal/kernels/moe.metal)
- [metal/kernels/moeu.metal](metal/kernels/moeu.metal)
- [metal/kernels/qsa.metal](metal/kernels/qsa.metal)
- [metal/kernels/qsab.metal](metal/kernels/qsab.metal)
- [metal/kernels/quant.metal](metal/kernels/quant.metal)
- [metal/kernels/units.metal](metal/kernels/units.metal)
- [metal/setup_mac.py](metal/setup_mac.py)
- [metal/src/engine/dflash2.inc](metal/src/engine/dflash2.inc)
- [metal/src/engine/ds4_finish.cpp](metal/src/engine/ds4_finish.cpp)
- [metal/src/engine/msl/dflash2.metal](metal/src/engine/msl/dflash2.metal)
- [metal/src/engine/msl/mtp.metal](metal/src/engine/msl/mtp.metal)
- [metal/src/engine/prompt_chain.inc](metal/src/engine/prompt_chain.inc)
- [metal/src/engine/stubs_df2.cpp](metal/src/engine/stubs_df2.cpp)
- [metal/src/engine/window.cpp](metal/src/engine/window.cpp)
- [metal/src/gpu/runtime.cpp](metal/src/gpu/runtime.cpp)
- [metal/src/mtl_rt.h](metal/src/mtl_rt.h)
- [metal/src/mtl_rt.mm](metal/src/mtl_rt.mm)
- [metal/tests/df2_bench.cpp](metal/tests/df2_bench.cpp)
- [metal/tests/expert_parity.cpp](metal/tests/expert_parity.cpp)
- [metal/tests/gdn_chunk_bench.cpp](metal/tests/gdn_chunk_bench.cpp)
- [metal/tests/gdn_layer_bench.cpp](metal/tests/gdn_layer_bench.cpp)
- [metal/tests/gdn_tprobe.cpp](metal/tests/gdn_tprobe.cpp)
- [metal/tests/token_chain.cpp](metal/tests/token_chain.cpp)
- [strata_control/mac_fit.py](strata_control/mac_fit.py)
- [tools/dflash2/check_metal_dump.py](tools/dflash2/check_metal_dump.py)
- [tools/test_setup_mac.py](tools/test_setup_mac.py)

</details>



## Purpose and Scope
The Apple Silicon / Metal backend (`metal/`) enables execution of large MoE models directly on macOS consumer hardware utilizing Apple Silicon unified memory and Metal 4 performance primitives. This leaf wiki page documents the bootstrap and setup routines (`metal/setup_mac.py`, `strata_control/mac_fit.py`), runtime abstractions and `metal_compat` shims (`metal/src/mtl_rt.h`, `metal/src/mtl_rt.mm`), the single-token decode controller, prompt chain, and DFlash2 drafter (`window.cpp`, `prompt_chain.inc`, `dflash2.inc`), the SSD expert streaming engine (`ExpertStream`), and the Metal Shading Language (MSL) compute kernels paired with their verification harnesses, profiling tools, and packaging scripts.

---

## 1. Bootstrap and Mac Environment Setup (`setup_mac.py`)

The initialization workflow is orchestrated by `metal/setup_mac.py` and `strata_control/mac_fit.py`, which validate hardware capabilities, check macOS requirements, select optimal quantization tiers based on unified memory bounds, and compile the Metal engine from source.

### Mac Information and Guard Rails
The system queries chip variants, total memory (`hw.memsize`), and macOS versioning. It requires macOS 15 or newer (`MIN_MACOS`) because the engine manages process resident memory limits through `MTLResidencySet` [strata_control/mac_fit.py:15]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Mac Setup Flow"]
        Start["setup.sh / setup_mac.py"] --> Check["mac_info() & mac_problems()"]
        Check -->|Valid| Rec["recommend_model() by Unified RAM"]
        Check -->|Invalid| Err["Warn: CLT, macOS 15+, Apple Silicon"]
        Rec --> Build["Build metal-cpp & strata"]
        Build --> Prep["Pack Native GGUF & MTP / Experts"]
        Prep --> Run["Emit strata-<model>.json & run script"]
    end
    subgraph CodeEntitySpace ["Code Entities"]
        Check --> CI[metal/setup_mac.py:mac_info]
        Rec --> RM[strata_control/mac_fit.py:recommend_model]
        Build --> MB[metal/setup_mac.py:build_engine]
    end
    style Start fill:#fff,stroke:#333,stroke-width:2px
    style CI fill:#fff,stroke:#333,stroke-width:2px
    style RM fill:#fff,stroke:#333,stroke-width:2px
    style MB fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [metal/setup_mac.py:1-126](), [strata_control/mac_fit.py:1-96](), [tools/test_setup_mac.py:41-67]()*

### Memory Tiering and Resident vs. Streaming Selection
Depending on the physical unified memory size, `setup_mac.py` selects a resident profile or falls back to SSD-streaming [strata_control/mac_fit.py:38](). If model weights plus working memory overhead exceed Metal's working set limits, the engine enables `ExpertStream` and pre-allocates an expert arena [docs/MAC.md:59]().

Sources: [metal/setup_mac.py:1-126](), [strata_control/mac_fit.py:1-236](), [tools/test_setup_mac.py:68-131](), [docs/MAC.md:31-78]()

---

## 2. Runtime Abstraction, Residency Management (`strata::gpu`), and `metal_compat`

The runtime abstraction layer (`metal/src/mtl_rt.mm`, `metal/src/mtl_rt.h`, and `metal/src/gpu/runtime.cpp`) exposes a C++ face over Objective-C Metal APIs. It handles device discovery, pipeline compilation, command buffer encoding, and residency tracking.

### The `metal_compat` Shim Layer
To allow core model execution code shared with CUDA/HIP targets to compile unchanged on macOS, `metal/include/metal_compat/cuda_runtime.h` maps CUDA runtime APIs (`cudaMalloc`, `cudaMemcpy`, `cudaStreamSynchronize`, etc.) directly to `strata::gpu` implementations [metal/src/engine/ds4_finish.cpp:9-12]().

### Buffer Management and Large File Wrapping (`Context::wrap`)
Files exceeding `maxBufferLength` are mapped and wrapped as overlapping no-copy buffers (`Context::wrap`) utilizing chunked layouts, allowing zero-copy weights directly from mmapped GGUF files [metal/src/mtl_rt.h:83-111]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Metal Runtime & Compat Shims"]
        HostCode["Shared Host Source Code"] --> Shim["metal_compat/cuda_runtime.h"]
        Shim --> Runtime["strata::gpu Namespace (runtime.cpp)"]
        MMap["mmap GGUF Shard 1"] --> Wrap["Context::wrap(ptr, bytes)"]
        Wrap --> Check{"Bytes > maxBufferLength?"}
        Check -->|Yes| Split["Create mtl::Buffer chunks"]
        Check -->|No| Single["Single unified MTLBuffer allocation"]
        Split --> Res["MTLResidencySet addBuffer"]
        Single --> Res
    end
    subgraph CodeEntitySpace ["Code Entitiess"]
        Shim --> CR[metal/include/metal_compat/cuda_runtime.h]
        Runtime --> RP[metal/src/gpu/runtime.cpp]
        Wrap --> CW[metal/src/mtl_rt.h:108]
    end
    style HostCode fill:#fff,stroke:#333,stroke-width:2px
    style Shim fill:#fff,stroke:#333,stroke-width:2px
    style Runtime fill:#fff,stroke:#333,stroke-width:2px
    style Wrap fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [metal/src/mtl_rt.h:83-121](), [metal/src/mtl_rt.mm:46-74](), [metal/src/gpu/runtime.cpp]()*

Sources: [metal/src/mtl_rt.h:1-156](), [metal/src/mtl_rt.mm:1-1165](), [metal/src/gpu/runtime.cpp]()

---

## 3. Window Decode Controller, Prompt Chain, and DFlash2 (`window.cpp`)

The single-token decode loop, verification window, prompt chunks, and DFlash2 block drafter are managed by `strata::metal_engine::Window` inside `metal/src/engine/window.cpp`, `metal/src/engine/prompt_chain.inc`, and `metal/src/engine/dflash2.inc`.

### Execution Flow of a Decode Step
The verifier window encodes all layers into a single dependency graph within one Metal command buffer, leveraging M5 chip tile optimizations (`gemm_tile`, `gdn_scan_name`) and half-precision decode windows (`metal_f16`) [metal/src/engine/window.cpp:64-125]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Window Decode & Prompt Processing"]
        RunCall["Window::run(...) or prompt(...)"] --> ShardCheck["Shard 1 mmapped no-copy"]
        ShardCheck --> Layers["Encode layers 0..47 in one MTLCommandBuffer"]
        Layers --> ExpertRouting["Routed Experts (Grouped GEMMs or SSD stream)"]
        ExpertRouting --> QSA["QSA Layer (K/V cache & Indexer)"]
        QSA --> GDN["GDN Recurrence & Conv History"]
        GDN --> DFlash2["DFlash2 Drafter & Candidate Selector"]
        DFlash2 --> Head["Model Head & Sampling"]
    end
    subgraph CodeEntitySpace ["Code Entities"]
        RunCall --> WRun[metal/src/engine/window.cpp:1]
        PromptCall --> PC[metal/src/engine/prompt_chain.inc:49]
        DFlash2 --> DF2[metal/src/engine/dflash2.inc:19]
    end
    style RunCall fill:#fff,stroke:#333,stroke-width:2px
    style WRun fill:#fff,stroke:#333,stroke-width:2px
    style PC fill:#fff,stroke:#333,stroke-width:2px
    style DF2 fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [metal/src/engine/window.cpp:1-130](), [metal/src/engine/prompt_chain.inc:49-112](), [metal/src/engine/dflash2.inc:19-70]()*

### Prompt Processing and DFlash2
For token prompts longer than the threshold, chunks of size `C` are processed using prompt kernels (`metal/src/engine/prompt_chain.inc`), dequantizing dense matrices to `half` precision on the fly [metal/src/engine/prompt_chain.inc:51-110](). The DFlash2 block drafter (`metal/src/engine/dflash2.inc`, `metal/src/engine/msl/dflash2.metal`) evaluates speculative token blocks using windowed attention and candidate selection [metal/src/engine/dflash2.inc:1-125]().

Sources: [metal/src/engine/window.cpp:1-3452](), [metal/src/engine/prompt_chain.inc:1-466](), [metal/src/engine/dflash2.inc:1-1175](), [metal/src/engine/msl/dflash2.metal:1-130]()

---

## 4. SSD-Backed Expert Streaming and Arena (`ExpertStream`)

For hardware tiers where memory cannot accommodate the entire parameter set (e.g., 32 GB or 48 GB Macs), `ExpertStream` streams routed FFN experts from disk [docs/MAC.md:57]().

### Expert Streaming Architecture
* **Dense Tensors:** Read once into a resident buffer (`load_dense`) [docs/MAC.md:37]().
* **Expert Arena:** Fixed memory budget split into LRU slot pools managed across size classes, wired (`mlock`) to avoid compression [docs/MAC.md:63]().
* **Async I/O Threads:** Background threads handle direct file reads (`pread`) into arena slots while the GPU computes the active layer [metal/setup_mac.py:69]().
* **Expert-Contiguous Consolidation:** Setup generates specialized expert files where an expert's three slices (`gate`, `up`, `down`) are grouped adjacently to enable single-request preads [docs/MAC.md:69]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Expert Streaming & Arena Pipeline"]
        Trigger["ExpertStream::wanted(...)"] -->|Exceeds RAM Cap| MakeArena["make_arena() with Profile ranking"]
        MakeArena --> ExecLoop["Decode Window Layer Loop"]
        ExecLoop --> GPUWait["GPU Signals Layer Event"]
        GPUWait --> HostTurn["ExpertStream::at_layer(...)"]
        HostTurn --> ReadAhead["Background I/O Thread: pread expert slices"]
        ReadAhead --> UpdateSmap["Update smap buffer & LRU state"]
    end
    subgraph CodeEntitySpace ["Code Entities"]
        Trigger --> ESW[metal/src/engine/window.cpp:1]
        MakeArena --> EMA[metal/src/engine/arena_budget.h]
        HostTurn --> EAL[metal/src/engine/stream.h]
    end
    style Trigger fill:#fff,stroke:#333,stroke-width:2px
    style ESW fill:#fff,stroke:#333,stroke-width:2px
    style EMA fill:#fff,stroke:#333,stroke-width:2px
    style EAL fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [docs/MAC.md:31-78](), [metal/src/engine/arena_budget.h](), [metal/src/engine/stream.h]()*

Sources: [docs/MAC.md:1-324](), [metal/src/engine/arena_budget.h](), [metal/src/engine/stream.h]()

---

## 5. MSL Compute Kernels, Repacking Tools, and Numerical Parity Tests

The `metal/kernels/` subtree contains specialized MSL compute kernels optimized for Apple Silicon architectures, complemented by profiling and benchmarking suites (`metal/tests/df2_bench.cpp`).

### Core Kernel Subtrees
* `moe_mm.metal`: Grouped GEMM implementations for routed experts during prompt processing and token decode.
* `qsa.metal` / `qsa_prompt.metal`: QSA attention, key-value state indexing, and prompt attention routines.
* `gdn.metal` / `gdn_prompt.metal`: Gated Recurrence Network (GDN) steps and parallel prompt scans [metal/src/engine/window.cpp:57]().
* `gemv.metal`: Quantized matrix-vector products for non-MoE dense layers, including fp16 path optimizations (`metal_f16`) [metal/src/engine/window.cpp:119]().
* `gr.metal`: Gated residual operators and normalization layers.
* `dense_mm.metal`: Dense matrix multiplication primitives and tile configurations.
* `sample.metal` / `dflash2.metal`: Coupled sampling, candidate selection, and verification primitives [metal/src/engine/msl/dflash2.metal:1-15]().

### Repacking and Packaging Tools
* `metal_repack.py`: Handles model weight rearrangement and auxiliary structural transformations specific to Apple Silicon Metal requirements.
* **Mac Packaging / Notarization:** Bundling routines (`packaging/mac/`) handle app signing, DMG creation, and notarization workflows for macOS distribution [docs/MAC.md:19]().

### Parity and Verification Harnesses
Numerical correctness is validated against CPU scalar reference implementations that perform identical precision rounding on activations and weights using test harnesses like `metal/tests/df2_bench.cpp` [metal/tests/df2_bench.cpp:1-12]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Kernel Parity & Benchmark Testing Pipeline"]
        TestMain["df2_bench / moe_mm_parity / token_chain"] --> InitBuffer["Allocate test buffers & random inputs"]
        InitBuffer --> CPURef["CPU Reference with fp16/scalar round"]
        InitBuffer --> MetalExec["Metal Pipeline Execution (dflash2.metal / moe_mm.metal)"]
        CPURef --> Compare["Compare Device Output vs Reference"]
        MetalExec --> Compare
        Compare --> Result{"Max Error < Tolerance?"}
        Result -->|Yes| Pass["Exit 0: Parity Verified"]
        Result -->|No| Fail["Exit 1: Divergence Detected"]
    end
    subgraph CodeEntitySpace ["Code Entities"]
        TestMain --> TBM[metal/tests/df2_bench.cpp:62]
        CPURef --> RQ[metal/src/ref_quant.h]
        MetalExec --> MMKernel[metal/src/engine/msl/dflash2.metal]
    end
    style TestMain fill:#fff,stroke:#333,stroke-width:2px
    style TBM fill:#fff,stroke:#333,stroke-width:2px
    style RQ fill:#fff,stroke:#333,stroke-width:2px
    style MMKernel fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [metal/tests/df2_bench.cpp:1-119](), [metal/src/engine/msl/dflash2.metal:1-15](), [metal/src/ref_quant.h]()*

Sources: [metal/tests/df2_bench.cpp:1-476](), [metal/src/engine/msl/dflash2.metal:1-852](), [metal/src/ref_quant.h]()

---

# Page: Docker, CI and Other Platforms

# Docker, CI and Other Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src-tauri/Cargo.lock](apps/desktop/src-tauri/Cargo.lock)
- [apps/desktop/src-tauri/Cargo.toml](apps/desktop/src-tauri/Cargo.toml)
- [apps/host/package-lock.json](apps/host/package-lock.json)
- [apps/host/package.json](apps/host/package.json)
- [apps/host/src/components/SettingsUpdates.tsx](apps/host/src/components/SettingsUpdates.tsx)
- [apps/host/tests/native-ds-parallel.test.mjs](apps/host/tests/native-ds-parallel.test.mjs)
- [apps/host/tests/qa1-storage.test.mjs](apps/host/tests/qa1-storage.test.mjs)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/AI_SETUP.md](docs/AI_SETUP.md)
- [docs/DGX_SPARK_LINUX.md](docs/DGX_SPARK_LINUX.md)
- [docs/DOCKER.md](docs/DOCKER.md)
- [docs/OLDER_GPUS.md](docs/OLDER_GPUS.md)
- [docs/TERMINAL_LAUNCH.md](docs/TERMINAL_LAUNCH.md)
- [strata_cli/__init__.py](strata_cli/__init__.py)
- [strata_control/driver_floor.py](strata_control/driver_floor.py)
- [tests/terminal/test_driver_floor_028.py](tests/terminal/test_driver_floor_028.py)
- [tools/dgx_128k.py](tools/dgx_128k.py)
- [tools/dgx_bench.py](tools/dgx_bench.py)
- [tools/dgx_compare.py](tools/dgx_compare.py)
- [tools/dgx_concurrent.py](tools/dgx_concurrent.py)
- [tools/dgx_kvresident.py](tools/dgx_kvresident.py)
- [tools/dgx_kvresident2.py](tools/dgx_kvresident2.py)
- [tools/dgx_longctx.py](tools/dgx_longctx.py)
- [tools/dgx_needle.py](tools/dgx_needle.py)
- [tools/dgx_quality.py](tools/dgx_quality.py)
- [tools/dgx_quality24.py](tools/dgx_quality24.py)
- [tools/test_docker_entrypoint.py](tools/test_docker_entrypoint.py)
- [tools/test_setup_older_gpus.py](tools/test_setup_older_gpus.py)

</details>



## Purpose and Scope
This page documents containerization infrastructure, CI/CD automation pipelines, specialized hardware tooling for the NVIDIA DGX Spark (Linux ARM64), issue templates, and setup execution paths for legacy or older GPU architectures (Maxwell, Pascal, Volta / V100). It covers multi-stage Docker builds, entrypoint orchestration via `docker/entrypoint.sh`, multi-vendor Docker Compose deployments, and architectural adjustments required when running Strata outside standard RTX/RDNA environments.

---

## 1. Container Architecture and Dockerfiles
Strata provides multi-stage `Dockerfile` configurations designed around legacy Docker builder compatibility (avoiding advanced BuildKit heredocs and complex mounts to maximize compatibility across enterprise host environments) `[Dockerfile:1-18]`. 

The container image assembly is driven by `docker/build.sh`, which bundles the Terminal environment, pulls pinned dependencies, and integrates precompiled or locally built engine components `[docker/build.sh:1-22]`.

```mermaid
graph TD
    subgraph "Build Phase [docker/build.sh]"
        A["docker/build.sh"] --> B["Dockerfile (engine-build Stage)"]
        B --> C["CMake Build / Strata Binary"]
        A --> D["Dockerfile (terminal Stage)"]
        D --> E["package_terminal.py Archive"]
    end
    subgraph "Runtime Image Assembly"
        B -->|"/engine/ binaries"| F["Final Runtime Image"]
        D -->|"/opt/strata/terminal"| F
        G["docker/entrypoint.sh"] --> F
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Multi-stage container build architecture mapping build scripts to container layers.*
Sources: `Dockerfile` `[Dockerfile:1-113]`, `docker/build.sh` `[docker/build.sh:1-112]`

The multi-stage build uses three primary targets:
1. `engine-build`: Compiles the core engine C++ binary, custom quantization extensions (`libstrata_kq.so`), and optional multimodal vision utilities (`strata-vision`) using targeted CUDA architectures `[Dockerfile:24-68]`.
2. `terminal`: Unpacks Python runtime dependencies, clones or links pinned `llama.cpp` submodules, and packages the CLI interface `[Dockerfile:70-90]`.
3. Final Runtime Image: Combines `tini`, runtime system libraries, the terminal distribution, and the compiled engine component under `/opt/strata/components/engine/` `[Dockerfile:92-99]`.

Sources: `Dockerfile` `[Dockerfile:1-113]`, `docker/build.sh` `[docker/build.sh:1-112]`

---

## 2. Container Entrypoint and Runtime Configuration
The container startup sequence is managed by `docker/entrypoint.sh`. It translates container environment variables into `strata launch` command-line arguments while enforcing safety checks for storage volumes, CPU instruction sets (AVX2), and cgroup memory limits `[docker/entrypoint.sh:1-35]`.

```mermaid
graph TD
    subgraph "Invocation Space [docker/entrypoint.sh]"
        H["docker run ... strata"] --> I["legacy_models_guard()"]
        I --> J["Persistent Volume Check [/data]"]
        J --> K["Environment Mapping"]
        K --> L["strata launch --no-tui"]
    end
    subgraph "Process Management"
        L --> M["tini PID 1"]
        M --> N["strata server process"]
        N -->|SIGTERM| O["launch --stop --preset docker"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Entrypoint orchestration data flow translating environment variables into runtime flags.*
Sources: `docker/entrypoint.sh` `[docker/entrypoint.sh:1-115]`, `tools/test_docker_entrypoint.py` `[tools/test_docker_entrypoint.py:1-98]`

### Key Entrypoint Mechanics:
- **Legacy Model Migration (`legacy_moved`)**: Detects older v0.1.x model layouts in `/data/models`, `/data/packs`, or `/data/mtp` and atomically relocates them into `/data/Strata-data/` to prevent redundant multi-gigabyte downloads `[docker/entrypoint.sh:85-104]`.
- **API Key Protection**: Forces the presence of an `API_KEY` (minimum 16 characters) or auto-generates one, persisting it in `/data/state/api-key` `[docker/entrypoint.sh:22-24, 77-79]`.
- **Signal Forwarding**: Wrapped by `tini`, sending `SIGTERM` (`docker stop`) cleanly terminates the backend server by executing `strata launch --stop` with a 120-second grace period `[docker/entrypoint.sh:3-5, 33-35]`.

Sources: `docker/entrypoint.sh` `[docker/entrypoint.sh:1-115]`, `tools/test_docker_entrypoint.py` `[tools/test_docker_entrypoint.py:1-98]`

---

## 3. Multi-Vendor Docker Compose Environments
Pre-configured deployment profiles reside in `docker/compose/`, covering NVIDIA, AMD (ROCm), and Intel (SYCL) architectures `[docs/DOCKER.md:91-107]`. Each compose manifest enforces container runtime flags essential for heavy inference workloads.

| Vendor Compose File | Device Pass-Through Configuration | Required Host Driver / Toolkit |
| :--- | :--- | :--- |
| `docker-compose.nvidia.yml` | `deploy.resources.reservations.devices: [driver: nvidia, capabilities: [gpu]]` `[tests/terminal/test_docker_files.py:122-125]` | NVIDIA Driver 580+, NVIDIA Container Toolkit `[docs/DOCKER.md:20]` |
| `docker-compose.amd.yml` | Devices: `/dev/kfd`, `/dev/dri`, Groups: `video`, `render` `[docs/DOCKER.md:58-60]` | ROCm / `amdgpu` kernel driver (Linux 6.8+) `[docs/DOCKER.md:22-24]` |
| `docker-compose.intel.yml` | Device: `/dev/dri`, Group: `render`, Mount: Read-only GGUF volumes `[docs/DOCKER.md:68-71]` | `i915` or `xe` kernel driver, pre-prepared GGUF files `[docs/DOCKER.md:25, 82-89]` |

Common service constraints enforced across all vendor compose profiles include:
- `ulimits.memlock: {soft: -1, hard: -1}`: Unlocks memory locking limits so the inference engine can pin weights and expert pages in RAM `[tests/terminal/test_docker_files.py:113]`.
- `shm_size: 2gb`: Allocates shared memory buffers `[tests/terminal/test_docker_files.py:114]`.
- `stop_grace_period: 2m`: Grants large MoE model instances sufficient time to flush context caches and unmap memory maps during shutdown `[tests/terminal/test_docker_files.py:115]`.

Sources: `docs/DOCKER.md` `[docs/DOCKER.md:91-107]`, `tests/terminal/test_docker_files.py` `[tests/terminal/test_docker_files.py:103-125]`

---

## 4. CI/CD Workflows, Engine Fetching and Issue Templates
Automated container publishing, engine component packaging, and reporting structures are managed via GitHub Actions workflows and structured templates under `.github/`.

- **`docker/fetch-engines.py`**: Queries release manifests or local component directories, verifying cryptographic signatures and component version compatibility before container builds.
- **`docker/publish.sh`**: Handles multi-platform manifest list construction and pushes tagged flavors (`cuda13`, `cuda12`, `rocm-gfx120x`, `sycl`) to the GitHub Container Registry (`ghcr.io/niko1221/strata`) `[docs/DOCKER.md:34-38]`.
- **Issue Templates (`.github/ISSUE_TEMPLATE/bug_report.yml`)**: Enforces structured classification by requiring area selectors (`[Engine]`, `[GUI]`, `[TUI]`, `[Benchmark]`, `[Docs]`, `[Other]`), target environment metadata, and diagnostic log collection instructions `[bug_report.yml:1-102]`.

Sources: `docker/fetch-engines.py`, `docker/publish.sh`, `.github/ISSUE_TEMPLATE/bug_report.yml` `[.github/ISSUE_TEMPLATE/bug_report.yml:1-102]`

---

## 5. DGX Spark Linux Tooling (ARM64)
The NVIDIA DGX Spark features a GB10 SoC containing a Blackwell GPU (compute capability 12.1) and 20 ARM CPU cores sharing 121.6 GB of unified memory `[docs/DGX_SPARK_LINUX.md:1-5, 68-71]`. Strata supports native ARM64 Linux deployments via specialized runtime tuning.

### Memory and Execution Adjustments on Spark:
- **Unified Memory Management (`cudaDevAttrIntegrated`)**: Because CPU and GPU memory are unified, model weights and expert pools are mapped once. Expert cache budgeting relies on available host memory (`MemAvailable`) minus a configurable headroom (`STRATA_UMA_HEADROOM_GIB`, defaulting to 6 GiB) rather than isolated `cudaMemGetInfo` VRAM tallies `[src/core/expert_cache.cpp:98-137, docs/DGX_SPARK_LINUX.md:70-87]`.
- **Recommended Spark Run Settings**:
  - `--mmap-experts`: Keeps expert pools mapped directly from disk files, allowing the GPU cache to hold complete expert sets without duplication `[docs/DGX_SPARK_LINUX.md:41-42, 70-71]`.
  - `--prefill auto:32768`: Enlarges prompt chunking window sizes for optimal Blackwell tensor-core utilization `[docs/DGX_SPARK_LINUX.md:43]`.
  - `--mtp-q4 all`: Utilizes 4-bit multi-token prediction draft layers to boost decode speed without compromising generation quality `[docs/DGX_SPARK_LINUX.md:44]`.

Sources: `docs/DGX_SPARK_LINUX.md` `[docs/DGX_SPARK_LINUX.md:1-108]`, `src/core/expert_cache.cpp` `[src/core/expert_cache.cpp:98-137]`

---

## 6. Older GPUs and V100 Setup Paths
Strata provides fallback execution paths and experimental compilation flags for legacy NVIDIA architectures (Maxwell `sm_52`, Pascal `sm_60`/`sm_61`, and Volta `sm_70`) as well as older AMD RDNA1/RDNA2 GPUs `[docs/OLDER_GPUS.md:1-44, docs/NVIDIA_V100.md:1-6]`.

### NVIDIA CUDA 12 Engine Compatibility
Because CUDA 13 completely dropped support for Pascal and Volta architectures, setup routines maintain an auxiliary CUDA 12.9 engine component (`engine-cuda12/`) alongside the default CUDA 13 engine `[docs/OLDER_GPUS.md:62-70]`.

- **Volta (`sm_70`) Specific Optimizations (`docs/NVIDIA_V100.md`)**:
  - BF16 projections are automatically routed through FP16 tensor cores or converted via compile-time switches (`STRATA_BF16_TC=1`) `[docs/NVIDIA_V100.md:39-41]`.
  - Prompt attention utilizes `prompt_attn_v70_kernel` on `mma.m8n8k4` instructions `[docs/NVIDIA_V100.md:43]`.
  - Opt-in performance flags include `STRATA_SM70_TABLE=1` (enabling fused decode kernels), `STRATA_PF_WMMA=1` (FP16 tensor-core prompt experts), and `STRATA_GDN_REC_WARP=2` `[docs/NVIDIA_V100.md:53-66]`.
- **Pascal (`sm_60` / `sm_61`) Specific Overrides**:
  - Emulates `__dp4a` bit-exact instructions and runs FP32 fallback projections where native half-precision or tensor hardware is absent `[docs/OLDER_GPUS.md:25-26]`.
  - Requires explicit opt-in via environment variables or CLI flags (e.g., `STRATA_EXPERIMENTAL_SM60=1`, `--cuda 12`) `[docs/OLDER_GPUS.md:74-86]`.

Sources: `docs/OLDER_GPUS.md` `[docs/OLDER_GPUS.md:1-102]`, `docs/NVIDIA_V100.md` `[docs/NVIDIA_V100.md:1-112]`, `src/kernels/cuda/iq_kernels.cu` `[src/kernels/cuda/iq_kernels.cu:56-82]`

---

# Page: Model Artifacts and Planning

# Model Artifacts and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [tests/terminal/test_own_files.py](tests/terminal/test_own_files.py)
- [tools/gguf_reader.py](tools/gguf_reader.py)
- [tools/test_setup_shard_check.py](tools/test_setup_shard_check.py)

</details>



This section covers how raw GGUF model files are parsed, validated, organized into memory, and budgeted for execution on consumer hardware under tiered offload constraints. Strata avoids external heavy dependencies (such as `ggml`) for artifact ingestion by implementing a dedicated, header-safe GGUF v3 reader and a strict arithmetic memory planner.

For details, see the child pages:
- [GGUF Reader and Dequantization](#10.1)
- [Execution Planner and Weight Layout](#10.2)
- [Packing and Inspection Tools](#10.3)
- [Qwen3.6 Engine and Parity Tooling](#10.4)

---

## 10.1. GGUF Reader and Dequantization

Strata ingests model files via a custom, standalone GGUF v3 parser implemented in `tools/gguf_reader.py` and reflected in `include/strata/artifact/gguf_reader.hpp`. It uses memory mapping and a bounds-checked cursor to safely parse metadata Key-Value pairs, tensor directories, and multi-shard files (`split.*` keys) without relying on external libraries [tools/gguf_reader.py:1-60](). The reader enforces strict shard geometry checks and provides mapping tables for custom quantization formats like PrismML ternary 2-bit encoding (`Q2_0`, 64 elements per block, 18 bytes per block) as well as `IQ2_XS`, `IQ3_XXS`, and trellis types (`TQ2_T`, `TQK6`, `TQK7`) via `BLOCK_GEOMETRY` [tools/gguf_reader.py:42-60]().

For a complete breakdown of GGUF parsing logic, shard splitting, geometry checks, scalar dequantization reference paths, quant formats (`Q2_0`, `IQ2_XS`, `IQ3_XXS`, `NVFP4`, trellis quants), and model family detection, see [GGUF Reader and Dequantization](#10.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw GGUF Model Shards"]
        B["Memory-Mapped Parser"]
        C["Architecture & Geometry Validation"]
        D["Quantization Formats & Trellis Quants"]
    end
    subgraph "Code Entity Space"
        E["GGUFFile"] --> F["tools/gguf_reader.py"]
        F --> G["BLOCK_GEOMETRY"]
        G --> H["TensorInfo"]
        I["tests/terminal/test_own_files.py"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
    
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 10.1: Bridging raw GGUF artifact ingestion to `GGUFFile` and validation utilities.*

Sources: `tools/gguf_reader.py:1-60`, `tests/terminal/test_own_files.py:1-50`

---

## 10.2. Execution Planner and Weight Layout

The execution planner computes exact memory allocations for model geometry, balancing dense weights, KV cache, indexer keys, recurrent state, and dynamic expert-cache slots within a fixed hardware VRAM budget. Because expert weights span tens of gigabytes and must reside partially in host RAM or SSD, the planner treats VRAM allocation as a strict arithmetic constraint [include/strata/prefill/prefill.hpp:1-85]().

For details on arithmetic planning formulas, `weights.cpp`, `layout.cpp`, VRAM slot budgeting, CPU-side expert layout, split rules, and resident plan mirrors, see [Execution Planner and Weight Layout](#10.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hardware VRAM Budget"]
        B["Arithmetic Memory Planning"]
        C["Expert Cache Slots & Resident Plan"]
        D["Dense & Quantized Weight Layouts"]
    end
    subgraph "Code Entity Space"
        E["strata::prefill::Prefill"] --> F["include/strata/prefill/prefill.hpp"]
        G["src/prefill/prefill.cpp"] --> H["PrefillStats"]
        I["include/strata/spec/window_rule.hpp"] --> J["WindowRuleIn"]
        K["src/spec/window_rule_test.cpp"] --> L["choose_window"]
    end
    A --> E
    B --> F
    C --> G
    D --> I
    
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```
*Figure 10.2: Bridging execution planning and window budgeting concepts to core C++ components.*

Sources: `include/strata/prefill/prefill.hpp:1-85`, `src/prefill/prefill.cpp:1-50`, `include/strata/spec/window_rule.hpp:1-40`, `src/spec/window_rule_test.cpp:1-45`

---

## 10.3. Packing and Inspection Tools

Model files undergo offline transformations, packaging, and validation via utilities housed in the `tools/` directory. These scripts and binaries (`strata_pack`, `pack_layer`, `iq_pack`, `mtp_rt/mtp_fetch`, `tokenizer`, `strata_inspect`) prepare indices, compress weights into native binary layouts optimized for GPU streaming, and inspect format integrity [tools/test_setup_shard_check.py:1-40]().

For comprehensive documentation on `strata_pack`, layer serialization, quantization quality bounds, scoping utilities, and local packaging tools, see [Packing and Inspection Tools](#10.3).

Sources: `tools/gguf_reader.py:1-40`, `tools/test_setup_shard_check.py:1-40`

---

## 10.4. Qwen3.6 Engine and Parity Tooling

The Qwen3.6 engine implementation features specialized CUDA kernels (`q36_kernels.cuh`, `q36_engine.cu`) and reference paths (`q36ref.cu`) to support its architecture [src/program/generate.cpp:131-133](). To verify correctness, a suite of parity and comparison tools is provided under `tools/qwen35`, including comparison dumps, KL divergence calculators, multilingual prompt testing, and VRAM refusal probes [CMakeLists.txt:1-30]().

For details on the Qwen3.6 engine, model family detection, and validation harnesses, see [Qwen3.6 Engine and Parity Tooling](#10.4).

Sources: `src/program/generate.cpp:130-135`, `CMakeLists.txt:1-30`

---

# Page: GGUF Reader and Dequantization

# GGUF Reader and Dequantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/split/src/gguf.cpp](src/split/src/gguf.cpp)
- [src/split/src/gguf.hpp](src/split/src/gguf.hpp)
- [src/split/src/moe_mma.cu](src/split/src/moe_mma.cu)
- [src/split/src/moe_mma_iq.cuh](src/split/src/moe_mma_iq.cuh)
- [src/split/src/tensor_convert.hpp](src/split/src/tensor_convert.hpp)
- [src/split/tools/convert_dump.cpp](src/split/tools/convert_dump.cpp)
- [tests/split/convert_check.py](tests/split/convert_check.py)
- [tests/terminal/test_own_files.py](tests/terminal/test_own_files.py)
- [tools/gguf_reader.py](tools/gguf_reader.py)
- [tools/test_setup_shard_check.py](tools/test_setup_shard_check.py)

</details>



### Purpose and Scope
This page details the implementation of GGUF v3 model artifact parsing, multi-shard splitting, file layout verification, load-time tensor conversion, and scalar reference dequantization paths located in `include/strata/artifact`, `src/artifact`, and `src/split/src/`. Strata operates directly on raw GGUF files (including multi-shard sets with pattern `-NNNNN-of-MMMMM` and metadata-only first shards like Unsloth checkpoints) without external dependencies on `ggml`. Special attention is given to the PrismML ternary 2-bit encoding (`Q2_0`), low-bit quantization formats (`IQ2_XS`, `IQ3_XXS`, `Q4_0`, `Q5_0`, `Q6_K`, `IQ4_NL`), and load-time small tensor repacking.

Sources: [src/split/src/gguf.hpp:1-90](), [src/split/src/gguf.cpp:1-112](), [src/split/src/tensor_convert.hpp:1-19]()

---

## GGUF File Parsing and Metadata Architecture

Strata implements a zero-dependency, memory-mapped GGUF v3 parser within `src/split/src/gguf.hpp` and `tools/gguf_reader.py`. The parser is designed for safety and determinism through strict bounds checking, explicit error propagation, and memory mapping via `mmap`.

### The Parsing Data Flow
Files are mmapped into memory, and a bounds-checked cursor/reader parses the header, metadata key-value pairs, and tensor index directory.

```mermaid
graph TD
    A["Disk GGUF File"] --> B["mmap / OS File Descriptor"]
    B --> C["Cur / GgufFile Cursor"]
    C --> D["Header & Version Check"]
    C --> E["Metadata KV Map"]
    C --> F["Tensor Directory Parser"]
    F --> G["std::vector<TensorInfo> / tensors_"]
    E --> H["Architecture Guard check_architecture"]
    
    style A fill:#f9f9f9,stroke:#000,stroke-width:1px
    style B fill:#f9f9f9,stroke:#000,stroke-width:1px
    style C fill:#f9f9f9,stroke:#000,stroke-width:1px
    style D fill:#f9f9f9,stroke:#000,stroke-width:1px
    style E fill:#f9f9f9,stroke:#000,stroke-width:1px
    style F fill:#f9f9f9,stroke:#000,stroke-width:1px
    style G fill:#f9f9f9,stroke:#000,stroke-width:1px
    style H fill:#f9f9f9,stroke:#000,stroke-width:1px
```

Sources: [src/split/src/gguf.cpp:52-96](), [tools/gguf_reader.py:91-152]()

Key parsing components and their roles:
- `Cur` / `GgufFile`: A bounds-checked reader struct providing `get<T>()` and string unpacking with built-in safety checks [src/split/src/gguf.cpp:53-70](), [tools/gguf_reader.py:108-116](). It ensures truncated or corrupt files are gracefully rejected with detailed exceptions.
- `Tensor` / `TensorInfo`: Holds per-tensor metadata including `name`, vector `shape` (`ne`), the tensor `type` (GGML type ID), data `offset`, and row byte sizing [src/split/src/gguf.hpp:35-46](), [tools/gguf_reader.py:63-85]().
- Architecture and Metadata Guard: Validates `general.architecture` and tokenizer metadata, accepting complex structures such as metadata-only first shards produced by `gguf-split` [tests/terminal/test_own_files.py:70-88]().

The set of GGML type IDs and names recognized by Strata covers standard floating point and quantizations used by Qwen models and Unsloth/ISTA-DAS sets:

| GGML Type ID | Type Name | Meaning |
|--------------|------------|---------|
| 0            | F32        | float32 |
| 1            | F16        | float16 |
| 2            | Q4_0       | 4-bit quant (linear) |
| 6            | Q5_0       | 5-bit quant |
| 8            | Q8_0       | 8-bit quant |
| 16           | IQ2_XXS    | Importance quant 2-bit extra-extra-small |
| 17           | IQ2_XS     | Importance quant 2-bit extra-small |
| 18           | IQ3_XXS    | Importance quant 3-bit extra-extra-small |
| 20           | IQ4_NL     | Importance quant 4-bit non-linear |
| 30           | BF16       | Bfloat16 |
| 40           | NVFP4      | NVIDIA's quantization, routed experts |
| 42           | Q2_0       | PrismML ternary 2-bit code (critical path) |

Sources: [src/split/src/gguf.hpp:23-27](), [tools/gguf_reader.py:21-33]()

---

## Shard Splitting and Joint Model Views

Large model checkpoints are frequently distributed across multiple GGUF files (shards). Strata handles multi-shard resolution automatically by parsing filenames matching the `.*-\d{5}-of-\d{5}\.gguf` regex pattern [src/split/src/gguf.cpp:98-110]().

### Shard Resolution Data Flow

```mermaid
graph TD
    A["Input Shard File Path"] --> B["Gguf Constructor regex match"]
    B --> C["Identify Shard Family Pattern"]
    C --> D["Iterate i from 1 to n shards"]
    D --> E["Load each shard via load_shard()"]
    E --> F["Metadata Shard at Index 1 (meta=true)"]
    E --> G["Subsequent Shards (meta=false)"]
    F --> H["Populate keys_, ints_, floats_, strs_"]
    G --> I["Aggregate tensors_ map across all mmaps"]

    style A fill:#f9f9f9,stroke:#000,stroke-width:1px
    style B fill:#f9f9f9,stroke:#000,stroke-width:1px
    style C fill:#f9f9f9,stroke:#000,stroke-width:1px
    style D fill:#f9f9f9,stroke:#000,stroke-width:1px
    style E fill:#f9f9f9,stroke:#000,stroke-width:1px
    style F fill:#f9f9f9,stroke:#000,stroke-width:1px
    style G fill:#f9f9f9,stroke:#000,stroke-width:1px
    style H fill:#f9f9f9,stroke:#000,stroke-width:1px
    style I fill:#f9f9f9,stroke:#000,stroke-width:1px
```

Sources: [src/split/src/gguf.cpp:98-110](), [src/split/src/gguf.cpp:147-187]()

- `Gguf::Gguf(const std::string& first)` detects split naming conventions, formatting zero-padded shard filenames (`%05d`) and loading them sequentially [src/split/src/gguf.cpp:98-110]().
- Unsloth split sets where the first shard contains only metadata and subsequent shards hold tensor data are fully supported and recognized [tests/terminal/test_own_files.py:70-88]().
- `Gguf::t(name)` and `Gguf::find(name)` resolve tensor lookups across the aggregated map.

Sources: [src/split/src/gguf.hpp:52-53](), [tests/terminal/test_own_files.py:70-88]()

---

## Block Geometry and Quantization Formats

Strata's `type_info()` function maps each GGML type ID to its block element count and byte size, essential for memory allocation, layout verification, and tensor row calculations [src/split/src/gguf.cpp:21-45]().

| GGML Type ID | Type Name | Elements per Block | Bytes per Block | Notes |
|--------------|------------|--------------------|-----------------|-------|
| 0            | F32        | 1                  | 4               | Float32 full precision |
| 1 / 30       | F16 / BF16 | 1                  | 2               | Half precision floats |
| 2            | Q4_0       | 32                 | 18              | 4-bit per value quantization |
| 3            | Q4_1       | 32                 | 20              | Variant 4-bit quant |
| 6            | Q5_0       | 32                 | 22              | 5-bit quantization |
| 7            | Q5_1       | 32                 | 24              | 5-bit variant |
| 8            | Q8_0       | 32                 | 34              | 8-bit quantization |
| 10           | Q2_K       | 256                | 84              | K-quant 2-bit format |
| 11           | Q3_K       | 256                | 110             | K-quant 3-bit format |
| 12           | Q4_K       | 256                | 144             | K-quant 4-bit |
| 13           | Q5_K       | 256                | 176             | K-quant 5-bit |
| 14           | Q6_K       | 256                | 210             | K-quant 6-bit |
| 17           | IQ2_XS     | 256                | 74              | Importance Quant 2-bit XS |
| 18           | IQ3_XXS    | 256                | 98              | Importance Quant 3-bit XXS |
| 20           | IQ4_NL     | 32                 | 18              | Non-linear 4-bit quant |
| 21           | IQ3_S      | 256                | 110             | Importance Quant 3-bit S |
| 22           | IQ2_S      | 256                | 82              | Importance Quant 2-bit S |
| 23           | IQ4_XS     | 256                | 136             | Importance Quant 4-bit XS |
| 42           | Q2_0       | 64                 | 18              | PrismML ternary 2-bit encoding |

Sources: [src/split/src/gguf.cpp:21-45](), [tools/gguf_reader.py:44-59]()

---

## Scalar Reference Dequantization Paths & Load-Time Conversion

Strata includes scalar reference implementations in `src/split/src/tensor_convert.hpp` for dequantizing various GGUF formats and handling load-time tensor conversions [src/split/src/tensor_convert.hpp:1-171]().

### Load-Time Tensor Conversion
When loading models with mixed quantization (such as ISTA-DAS or IQ sets where routed experts use IQ types while dense matrices use K-quants or other formats), `Gguf::convert_small_tensors()` converts dense matrices and small tensors to `Q8_0` or `F32` at load time while leaving routed experts untouched [src/split/src/gguf.cpp:118-138](). Similarly, `Q2_0` tensors are repacked to `Q4_0` compatible structures using `conv::repack_q2_0_to_q4_0` [src/split/src/gguf.cpp:125-129]().

```cpp
inline void dequantize(uint32_t type, const uint8_t* src, size_t n, float* y) {
    switch (type) {
    case T_F32: std::memcpy(y, src, n * 4); return;
    case T_Q8_0:
        for (size_t b = 0; b < n / 32; ++b) {
            const uint8_t* p = src + b * 34;
            uint16_t dh; std::memcpy(&dh, p, 2);
            const float d = h2f(dh);
            for (int j = 0; j < 32; ++j) y[b * 32 + j] = d * (float) (int8_t) p[2 + j];
        }
        return;
    // ... additional dequantizer implementations ...
    }
}
```

Sources: [src/split/src/gguf.cpp:118-138](), [src/split/src/tensor_convert.hpp:74-91]()

---

## Validation and Selftest Harnesses

To ensure robust GGUF parsing and dequantization accuracy, Strata provides test suites such as `tests/terminal/test_own_files.py` and `tests/split/convert_check.py`:
- `test_own_files.py` verifies that alternative layouts (Unsloth split sets with metadata-only first shards, symlinked Hugging Face snapshots) are correctly parsed [tests/terminal/test_own_files.py:1-142]().
- `convert_check.py` compares loader tensor conversions against `gguf-py` reference dequantization to within allowed precision limits [tests/split/convert_check.py:1-80]().

Sources: [tests/terminal/test_own_files.py:1-88](), [tests/split/convert_check.py:1-55]()

---

# Summary Diagram: From Natural Language to Code Entity Space

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    N1["GGUF Model Artifacts"]
    N2["Multi-Shard Split Sets"]
    N3["Quant Formats: Q2_0, IQ4_NL, Q8_0"]
    N4["Load-Time Tensor Conversion"]
    N5["Scalar Reference Dequantization"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    C1["fnx::Gguf (src/split/src/gguf.hpp)"]
    C2["Gguf::load_shard() (src/split/src/gguf.cpp)"]
    C3["type_info() (src/split/src/gguf.cpp)"]
    C4["fnx::conv::convert() (src/split/src/tensor_convert.hpp)"]
    C5["fnx::conv::dequantize() (src/split/src/tensor_convert.hpp)"]
  end

  N1 -->|Parsing & mmap| C1
  N2 -->|Shard discovery| C2
  N3 -->|Block geometry lookup| C3
  N4 -->|Small tensor repacking| C4
  N5 -->|Reference float expansion| C5
```

Sources: [src/split/src/gguf.hpp:1-90](), [src/split/src/gguf.cpp:1-187](), [src/split/src/tensor_convert.hpp:1-171]()

# Detailed Data Flow: GGUF Reader and Dequantization Integration

```mermaid
flowchart TD
  DiskGGUF[Disk GGUF Shards] --> mmapFile[mmap shard fd]
  mmapFile --> Cursor[Cur struct reader]
  Cursor --> Header["Check Magic & Version (v3)"]
  Cursor --> Metadata["Parse KV metadata & keys_"]
  Cursor --> TensorDir["Parse Tensor Directory tensors_"]

  TensorDir --> SplitCheck{Multi-Shard Pattern?}
  SplitCheck -->|Yes| LoadMore[Load Shards 1..N]
  SplitCheck -->|No| SingleShard[Single Shard Ready]

  LoadMore --> ConvertCheck{Mixed IQ/K-quants?}
  SingleShard --> ConvertCheck

  ConvertCheck -->|Yes| ConvTensors["Gguf::convert_small_tensors()"]
  ConvertCheck -->|No| Ready[Model Loaded Successfully]

  ConvTensors --> DequantRef["fnx::conv::dequantize() & repacking"]
  DequantRef --> Ready

  classDef coreDep fill:#f9f9f9,stroke:#000,stroke-width:1px
  class Cursor,Header,Metadata,TensorDir,SplitCheck,LoadMore,SingleShard,ConvertCheck,ConvTensors,DequantRef,Ready coreDep
```

Sources: [src/split/src/gguf.cpp:98-138](), [src/split/src/tensor_convert.hpp:74-112]()

---

# References

- GGUF reader and shard indexing: `src/split/src/gguf.hpp` [1-90]() and `src/split/src/gguf.cpp` [1-187]()
- Load-time tensor conversion and scalar dequantization: `src/split/src/tensor_convert.hpp` [1-171]()
- Python GGUF reader tool: `tools/gguf_reader.py` [1-152]()
- Shard validation and own-file tests: `tests/terminal/test_own_files.py` [1-142]() and `tests/split/convert_check.py` [1-80]()

---

---

# Page: Execution Planner and Weight Layout

# Execution Planner and Weight Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/strata/core/native_head.hpp](include/strata/core/native_head.hpp)
- [include/strata/core/spill_gate.hpp](include/strata/core/spill_gate.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/core/layer.cpp](src/core/layer.cpp)
- [src/core/native_head.cpp](src/core/native_head.cpp)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [strata_control/vram_fit.py](strata_control/vram_fit.py)
- [tests/terminal/test_vram_fit.py](tests/terminal/test_vram_fit.py)

</details>



## Purpose and Scope
This page covers the execution planning and weight layout subsystems in Strata, focusing on arithmetic plan computation for VRAM budgeting (`strata_plan`), host-side arena pinning and sizing (`pinned.hpp`, `expert_source.hpp`), dense weight management (`weights.cpp`), model layout validation (`layout.cpp`, `native_dense.cpp`), and CPU-side expert layout (`expert_layout.cpp`). It explains how the engine calculates precise VRAM slots, manages host memory tiers and cgroup limits, validates model geometries, and coordinates split-stage expert routing plans.

Sources: `include/strata/plan/plan.hpp` [include/strata/plan/plan.hpp:1-120](), `include/strata/core/weights.hpp` [include/strata/core/weights.hpp:1-141](), `strata_control/vram_fit.py` [strata_control/vram_fit.py:1-76]()

---

## Arithmetic Planning and VRAM Budgeting

Strata's execution planner computes an exact arithmetic plan of VRAM usage for running large MoE models on consumer GPUs by tallying required allocations instead of relying on heuristic runtime guesses. This allows a single engine binary to adapt to various GPU memory sizes by solving the algebra of all VRAM-demanding components prior to allocation.

### Key Data Structures and Computations

- **Geometry** captures core model parameters: number of layers, QSA attention intervals, GDN state areas, indexer heads, and expert counts, defined in `include/strata/plan/plan.hpp` [include/strata/plan/plan.hpp:23-59]().
- **Costs** aggregates byte usage components required for a session, including expert blobs, dense weights, embedding, MTP, and fixed state bytes [include/strata/plan/plan.hpp:62-69]().
- **Plan** represents the resolved memory allocation and execution parameters, including maximum context size, total KV bytes, required state bytes, cache bytes, cache slots, VRAM budget and used bytes, and resident DRAM experts count [include/strata/plan/plan.hpp:103-113]().
- **VRAM Fit Math and Slack Evaluation (`strata_control/vram_fit.py`):**
  - Evaluates whether a default start will fit on a given card using slack calculations: $\text{slack} = \text{card} - \text{gap} - \text{base} - \text{session}(ctx) - \text{head} - \text{reserve} - \text{buffers}(\text{chunk})$ [strata_control/vram_fit.py:14-16]().
  - Factors in gaps (e.g., driver overhead such as 471 MiB on Intel Arc, or 250 MiB on CUDA/HIP) [strata_control/vram_fit.py:17-18]() and base weights (`BASE_MIB` for Gyro-M/Gyro-S or generic models) [strata_control/vram_fit.py:19-20]().
  - Manages concurrency request slots (`--batch N`), accounting for per-slot session memory overhead taken out of the expert cache budget [strata_control/vram_fit.py:26-29]().
- **Exception Handling:** If the requested context length and fixed costs exceed the VRAM budget, the planner throws `DoesNotClose`, a fatal startup exception, to prevent mid-run failures [include/strata/plan/plan.hpp:115-120]().

### Diagram: Arithmetic Planning Data Flow to Code Entities
```mermaid
graph TD
    Geometry["Geometry struct in plan.hpp"] --> Costs["Costs struct in plan.hpp"]
    Geometry --> state_bytes["state_bytes()"]
    Geometry --> kv_bytes_per_token["kv_bytes_per_token()"]
    state_bytes --> Plan["Plan struct in plan.hpp"]
    kv_bytes_per_token --> Plan
    Costs --> Plan
    Plan --> CheckClose{"DoesItClose()"}
    CheckClose -->|No| Exception["DoesNotClose Exception"]
    CheckClose -->|Yes| Ready["ExecutionReady"]
    VramFit["vram_fit.py slack()"] --> PlanMirror["Resident Plan Mirror"]
```
*Title: Diagram 1: Arithmetic Planning Data Flow to Code Entities*

Sources: `include/strata/plan/plan.hpp` [include/strata/plan/plan.hpp:1-120](), `strata_control/vram_fit.py` [strata_control/vram_fit.py:1-76]()

---

## Host Arena, Pinned Memory, and Resident Plan Mirrors

Because multi-gigabyte expert weights cannot fit inside consumer GPUs, they remain in host memory and are streamed via a page-locked host arena managed by `PinnedArena` (`include/strata/core/pinned.hpp` [include/strata/core/pinned.hpp:1-100](), `src/core/pinned.cu` [src/core/pinned.cu:1-160]()).

### Backing Types and Registration Strategies
- **PageBacking Enum:** Distinguishes between `LargePages` (2 MB hugetlbfs / VirtualAlloc large pages), `NormalPages` (4 KB page fallback), and `PinnedByCuda` [include/strata/core/pinned.hpp:25-26]().
- **Cap and Registration Limits:** Managed by `arena_pin_cap_gib()` and `arena_no_register()` [include/strata/core/pinned.hpp:30-43](). On UMA integrated GPUs (such as Radeon 780M, `gfx1103`), registration is bypassed (`arena_uma_no_register_flag()`) to avoid KFD queue evictions during page migrations.
- **ByNeed and Deferred Modes:** `PinnedArena` supports `ByNeed` registration (pinning only active byte ranges sorted by access priority) and `Deferred` mode where slices are registered asynchronously by worker threads while readers fill already-registered segments [include/strata/core/pinned.hpp:74-90]().

### Host Memory and Cgroup Budgeting
Host memory limits, cgroup v2 bounds, and NUMA node distribution are queried via helper functions in `include/strata/core/expert_source.hpp` [include/strata/core/expert_source.hpp:57-120]() and implemented in `src/core/expert_source.cpp` [src/core/expert_source.cpp:76-149]().
- `host_available_memory()` reads `/proc/meminfo`, self cgroups, and cgroup trees to calculate strict usage ceilings [include/strata/core/expert_source.hpp:83-96]().
- `cgroup_available_bytes()` accounts for reclaimable clean page caches under strict container limits [src/core/expert_source.cpp:78-93]().
- `numa_pin_free()` scales available free memory across multiple NUMA nodes to prevent out-of-memory errors on partitioned sockets [src/core/expert_source.cpp:127-131]().

Sources: `include/strata/core/pinned.hpp` [include/strata/core/pinned.hpp:1-100](), `src/core/pinned.cu` [src/core/pinned.cu:1-160](), `include/strata/core/expert_source.hpp` [include/strata/core/expert_source.hpp:57-120](), `src/core/expert_source.cpp` [src/core/expert_source.cpp:76-149]()

---

## Dense Weight Loading and Arena Management

After planning, dense model weights are uploaded into VRAM arenas using conversion rules defined in `weights.cpp` [src/core/weights.cpp:1-487]() and declared in `weights.hpp` [include/strata/core/weights.hpp:1-141]().

### Key Concepts

- **Tensor Shrinking:** Tensors stored as 32-bit floats in the model pack are down-rounded to BF16 on load to preserve VRAM for the expert cache [include/strata/core/weights.hpp:5-9]().
- **Tensor Growing:** Quantized formats (Q2_0, Q4_0, Q5_0, Q8_0, IQ4_NL) carry per-block scales expanded to `const float*` arrays during loading for kernel compatibility [include/strata/core/weights.hpp:10-15]().
- **WeightKind Enum:** Specifies loading modes such as `Verbatim`, `Bf16InF32`, `F32`, and `F16InF32` [include/strata/core/weights.hpp:41-46]().
- **WeightRef and WeightTable:** `WeightRef` encapsulates device pointers, dimensions (`ne0`, `ne1`), plane offsets (codes, scales, offsets), and residency flags [include/strata/core/weights.hpp:48-96](). `WeightTable` handles bulk loading from tensor index files (`index.txt`) [src/core/weights.cpp:146-487]().

Sources: `include/strata/core/weights.hpp` [include/strata/core/weights.hpp:1-141](), `src/core/weights.cpp` [src/core/weights.cpp:1-487]()

---

## Model Geometry and Tensor Layout Validation

To prevent mismatches between disk geometry and kernel expectations, the layout subsystem validates tensor shapes and service eligibility.

### NativeDense Overrides and PLE Keys
- **NativeDense Class:** `include/strata/core/native_dense.hpp` [include/strata/core/native_dense.hpp:17-66]() provides overrides to serve projection matrices directly from GGUF files when eligible.
- **Eligibility Checking:** `eligible()` [src/core/native_dense.cpp:89-101]() inspects tensor names and types (e.g., hyper-connection weights, GDN states, PLE keys for Q2_0, IQ3_XXS, IQ4_XS, Q8_0).
- **PLE Key Handling:** Quantized PLE keys are served natively via `NativeDense`, whereas unquantized/BF16 variants (e.g. from `tools/iq_pack.py --compat-bf16`) are loaded normally into the dense bin via `keep_unquantized_ple_key()` [include/strata/core/native_dense.hpp:38-42]().

### Diagram: NativeDense Resolution and Tensor Loading Flow
```mermaid
graph TD
    GGUFFile["GGUF Model File"] --> eligible["eligible()"]
    eligible -->|No| CanonicalLoad["Canonical Loader"]
    eligible -->|Yes| native_mmvq_supported["native_mmvq_supported()"]
    native_mmvq_supported -->|No| CanonicalLoad
    native_mmvq_supported -->|Yes| NativeDenseLoad["NativeDense::load()"]
    NativeDenseLoad --> AttachWeightRef["Attach WeightRef"]
    AttachWeightRef --> PleKeyCheck{"Is PLE Key?"}
    PleKeyCheck -->|Yes & unquantized| LoadDenseBin["Load Dense Bin"]
    PleKeyCheck -->|Yes & quantized| ServeGGUF["Serve Natively"]
    LoadDenseBin --> AttachWeightRef
```
*Title: Diagram 2: NativeDense Resolution and Tensor Loading Flow*

### Plane Validation
- **Planes and plane_ptrs:** `src/core/layer.cpp` [src/core/layer.cpp:88-98]() inspects quantized tensor plane structures (codes, scales, offsets) to verify that `codes_bytes + scales_bytes + offset_bytes == r.bytes` before kernels access them.

Sources: `include/strata/core/native_dense.hpp` [include/strata/core/native_dense.hpp:17-66](), `src/core/native_dense.cpp` [src/core/native_dense.cpp:89-101](), `src/core/layer.cpp` [src/core/layer.cpp:88-98](), `include/strata/core/layout.hpp` [include/strata/core/layout.hpp:1-72]()

---

## Expert Layout on the CPU Side

Expert layout on the host side is coordinated by `ExpertLayout` in `include/strata/kernels/cpu/expert_layout.hpp` [include/strata/kernels/cpu/expert_layout.hpp:1-66]() and implemented in `src/kernels/cpu/expert_layout.cpp` [src/kernels/cpu/expert_layout.cpp:1-240]().

### ExpertLayout Structure and Features
- Tracks whether native IQ packs are utilized, storing per-layer format offsets, block sizes, and absolute GGUF shard file offsets.
- Supports split GGUF shard configurations where gate, up, and down weights reside across distinct container files [tests/core/expert_layout_test.cpp:1-14]().
- **CPU ISA Detection:** Functions like `cpu_avx512_ok()`, `cpu_avx2_ok()`, and `cpu_isa_cap()` determine hardware instruction set capabilities at runtime to select optimized scalar and vector paths for GGUF row processing [src/kernels/cpu/expert_layout.cpp:24-86]().

Sources: `include/strata/kernels/cpu/expert_layout.hpp` [include/strata/kernels/cpu/expert_layout.hpp:1-66](), `src/kernels/cpu/expert_layout.cpp` [src/kernels/cpu/expert_layout.cpp:1-240](), `tests/core/expert_layout_test.cpp` [tests/core/expert_layout_test.cpp:1-14]()

---

# Page: Packing and Inspection Tools

# Packing and Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/terminal/test_own_files.py](tests/terminal/test_own_files.py)
- [tools/gguf_reader.py](tools/gguf_reader.py)
- [tools/par/cmp_texts.py](tools/par/cmp_texts.py)
- [tools/par/co_bt.sh](tools/par/co_bt.sh)
- [tools/par/e00.py](tools/par/e00.py)
- [tools/par/e00_probe.cu](tools/par/e00_probe.cu)
- [tools/par/sweep.py](tools/par/sweep.py)
- [tools/par/variants/b_best.txt](tools/par/variants/b_best.txt)
- [tools/par/variants/cnt_2g.txt](tools/par/variants/cnt_2g.txt)
- [tools/par/variants/co_id.txt](tools/par/variants/co_id.txt)
- [tools/par/variants/co_idz.txt](tools/par/variants/co_idz.txt)
- [tools/par/variants/co_lm.txt](tools/par/variants/co_lm.txt)
- [tools/par/variants/co_lm3.txt](tools/par/variants/co_lm3.txt)
- [tools/par/variants/stack_b1.txt](tools/par/variants/stack_b1.txt)
- [tools/par/variants/stack_s0.txt](tools/par/variants/stack_s0.txt)
- [tools/par/variants/stack_s1.txt](tools/par/variants/stack_s1.txt)
- [tools/par_load.py](tools/par_load.py)
- [tools/test_setup_shard_check.py](tools/test_setup_shard_check.py)

</details>



## Purpose and Scope
The offline tooling situated in the `tools/` directory and supported by `data/` profile blobs provides the execution pipeline for converting raw multi-shard GGUF model checkpoints and native vendor weights (such as NVIDIA ModelOpt FP4 local checkpoints and Unsloth/GSQ-RCO sets) into runtime-optimized formats tailored for Strata's tiered execution engine. These utilities handle GGUF v3 parsing (`[tools/gguf_reader.py:1-60]()`), shard preflight and validation (`[tests/terminal/test_own_files.py:1-80]()`, `[tools/test_setup_shard_check.py:1-40]()`), tensor dequantization, bit-exact pack formats (`[tools/strata_pack.py:1-159]()`), importance-quantized expert extraction (`[tools/iq_pack.py:1-90]()`), NVFP4 CSF/MXFP8 unpacking (`[tools/nvfp4_local_pack.py:1-129]()`), multi-token prediction (MTP) head compilation, expert profiling (`[tools/make_profile.py:1-126]()`), dense Q8 GGUF conversions, and parallel sweep testing (`[tools/par/sweep.py:1-48]`, `[tools/par_load.py:1-50]()`). Together, they bridge raw external checkpoints to optimized runtime artifacts executing across GPU, CPU, and SSD tiers.

Sources: `[tools/gguf_reader.py:1-60]`, `[tests/terminal/test_own_files.py:1-80]`, `[tools/test_setup_shard_check.py:1-40]`, `[tools/strata_pack.py:1-21]`, `[tools/iq_pack.py:1-40]`, `[tools/nvfp4_local_pack.py:1-27]`, `[tools/strata_inspect.py:1-30]`, `[tools/par/sweep.py:1-48]`, `[tools/par_load.py:1-50]`

---

## GGUF Reader, Shard Preflight, and Validation
Strata loads large multi-shard GGUF checkpoints lazily via `tools/gguf_reader.py`, which implements a minimal GGUF v3 header and tensor info parser without relying on heavy external bindings like `ggml` or `gguf-py`. This is essential because standard libraries may lack enum entries for newer encodings (e.g., type 42 `Q2_0` or APR trellis expert types).

The shard checking subsystem (`[tests/terminal/test_own_files.py:1-80]()`, `[tools/test_setup_shard_check.py:1-40]()`) validates consistency, checks metadata-only first shards (such as Unsloth split sets), verifies symbolic links in Hugging Face cache snapshots, and ensures tensor data byte lengths align precisely with `BLOCK_GEOMETRY` specifications.

```mermaid
graph TD
    RawShards["Raw GGUF Shards (m-00001-of-...)"] --> GGUFFile["GGUFFile (gguf_reader.py)"]
    GGUFFile --> PlanImport["models.plan_import()"]
    PlanImport --> CheckShards["setup.check_shards()"]
    CheckShards --> OwnGGUF["own_gguf_is_whole()"]
    OwnGGUF --> ValidatedTensors["Validated Tensor Metadata"]

    style RawShards fill:none,stroke:#000,stroke-width:2px
    style ValidatedTensors fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Shard validation pipeline mapping `gguf_reader.py` parsing to `plan_import` and `check_shards` logic.*

Sources: `[tools/gguf_reader.py:1-60]`, `[tests/terminal/test_own_files.py:1-80]`, `[tools/test_setup_shard_check.py:1-40]`

---

## Strata Pack Builder and Layer Packaging (`strata_pack.py`, `pack_layer.py`)
`tools/strata_pack.py` is the reference implementation for building and verifying Strata packs. It reads source GGUF shards, canonically encodes tensors into quantized planes (codes, scales, offsets), packs bit-widths using LSB-first conventions via `pack_codes()`, chooses appropriate scale data types (`choose_scale_dtype()`), and routes expert tensors according to model naming conventions.

`tools/pack_layer.py` packages individual model layers, ensuring expert blobs match exact expert arena size requirements (`1,382,400` bytes in FP16) and enforcing precise block sizes for GPU alignment.

```mermaid
graph TD
    GGUFBytes["GGUF Shard Bytes"] --> Canon["canonicalise(name, tname, raw)"]
    Canon --> Planes["Codes, Scales, Offsets"]
    Planes --> PackCodes["pack_codes(codes, bits)"]
    PackCodes --> ScaleChoice["choose_scale_dtype(scales)"]
    ScaleChoice --> WritePack["Write Pack Artifacts"]
    WritePack --> VerifyFn["verify(pack, source)"]

    style GGUFBytes fill:none,stroke:#000,stroke-width:2px
    style VerifyFn fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Data transformation pipeline from raw GGUF bytes to validated pack artifacts (`tools/strata_pack.py`).*

Sources: `[tools/strata_pack.py:52-159]`, `[tools/pack_layer.py:1-45]`

---

## Importance-Quantized (IQ) Packs (`iq_pack.py`)
For importance-quantized tiers (`IQ2_XS`, `IQ3_XXS`), `tools/iq_pack.py` preserves quantized tensors in their native GGUF structures rather than flattening them into Q2_0 packs:
- `experts.bin`: Stores per-layer expert blobs (`gate rows | up rows | down rows`) extracted directly from GGUF slices.
- `native_experts.txt`: Records layer metadata, quantization types, offsets, blob sizes, and shard indexes.
- `index.txt` & `dense.bin`: Catalogs dense tensor metadata and BF16/F16/F32 tensor blobs.
- `--compat-bf16`: Dequantizes small projections read as BF16 by the runtime using round-to-nearest-even arithmetic.

```mermaid
graph TD
    GGUFModel["GGUF Shards"] --> IQPack["iq_pack.py: index_standalone()"]
    IQPack --> ExpertsBin["experts.bin (Native Slices)"]
    IQPack --> NativeTxt["native_experts.txt"]
    IQPack --> IndexBin["index.txt & dense.bin"]
    NativeTxt --> RuntimeLayout["ExpertLayout (C++ Runtime)"]
    RuntimeLayout --> Dispatch["Expert Dispatch & Execution"]

    style GGUFModel fill:none,stroke:#000,stroke-width:2px
    style Dispatch fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: IQ pack data flow linking Python packaging utilities to C++ runtime expert layout execution (`tools/iq_pack.py`).*

Sources: `[tools/iq_pack.py:1-90]`, `[tools/test_iq_pack.py:55-135]`

---

## NVIDIA FP4 Local Pack (`nvfp4_local_pack.py`)
`tools/nvfp4_local_pack.py` converts NVIDIA ModelOpt FP4 local checkpoints (`Qwen3.8-Flash-Next-FP4-Local`) into formats readable by Strata:
- **Routed Experts**: Decodes E2M1 codes and E4M3 scale blocks from NVIDIA's CSF fixed and exception streams (`.nvfp4_csf_fixed`, `.nvfp4_csf_exceptions`) into standard NVFP4 layouts.
- **Attention & GDN Projections**: Dequantizes MXFP8 (E4M3 with E8M0 scale) matrices to BF16/Q8_0 equivalents.
- **PLE Table**: Packs n-gram lookup tables into structured rows (`ple-nvfp4.gguf`).
- **MTP Head**: Dequantizes multi-token prediction checkpoint weights into directories compatible with `mtp_pack.py`.

Sources: `[tools/nvfp4_local_pack.py:1-129]`

---

## Parallel Sweeps and Load Testing (`tools/par/`)
The `tools/par/` subdirectory provides automation for concurrency and parallelism evaluations:
- `sweep.py`: Iterates over variant definition files (e.g., `tools/par/variants/co_lm3.txt`, `stack_s1.txt`) executing `par_run.py` once per variant configuration with specific environment variables and server extras (`[tools/par/sweep.py:1-47]()`).
- `par_load.py`: Closed-loop and open-loop SLO capacity testing harness supporting concurrency staircases, Poisson arrivals, token usage accounting via OpenAI-compatible endpoints, and ledger generation (`[tools/par_load.py:1-50]()`).
- `cmp_texts.py`: Compares generation ledgers request-by-request across test arms (`[tools/par/cmp_texts.py:1-19]()`).

```mermaid
graph TD
    VariantFile["Variants File (co_lm3.txt)"] --> Sweep["sweep.py"]
    Sweep --> ParRun["par_run.py"]
    ParRun --> ParLoad["par_load.py"]
    ParLoad --> JSONLedger["Run Ledger JSON"]
    JSONLedger --> CmpTexts["cmp_texts.py"]

    style VariantFile fill:none,stroke:#000,stroke-width:2px
    style CmpTexts fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: Parallel sweep and harness evaluation workflow (`tools/par/sweep.py`, `tools/par_load.py`).*

Sources: `[tools/par/sweep.py:1-48]`, `[tools/par_load.py:1-50]`, `[tools/par/cmp_texts.py:1-20]`, `[tools/par/variants/co_lm3.txt:1-4]`

---

## Tokenizer, MTP, Profiling and Inspection Tools
- **Tokenizer & Draft Vocabulary (`draft_vocab.py`, `strata_tokenizer.py`)**: Constructs restricted token subsets (`draft_vocab.bin`) for efficient MTP draft proposals, backed by a Python BPE tokenizer implementation.
- **Expert Profile (`make_profile.py`)**: Reads recorded expert routing traces (`--dump-routing`), computes layer-expert access frequencies, and produces binary ranking profiles (`expert-profile.bin`) used by the C++ engine for VRAM tier residency.
- **Inspection Utilities (`strata_inspect.py`, `quantscope.py`)**: Inspects pack directory structures, GGUF metadata, and evaluates quantization error bounds.

Sources: `[tools/draft_vocab.py:1-96]`, `[tools/strata_tokenizer.py:1-128]`, `[tools/make_profile.py:1-126]`, `[tools/strata_inspect.py:1-40]`

---

# References to Code

| Tool / Script | Primary Code Locations |
|-------------------|---------------------------------------------|
| GGUF Reader | `tools/gguf_reader.py:1-60` |
| Shard Preflight Test | `tests/terminal/test_own_files.py:1-80` |
| Setup Shard Check Test | `tools/test_setup_shard_check.py:1-40` |
| Strata Pack Builder | `tools/strata_pack.py:1-159` |
| Layer Packager | `tools/pack_layer.py:1-45` |
| IQ Pack Builder | `tools/iq_pack.py:1-90` |
| NVFP4 Local Pack | `tools/nvfp4_local_pack.py:1-129` |
| Parallel Sweep Automation | `tools/par/sweep.py:1-48` |
| Parallel Load Harness | `tools/par_load.py:1-50` |
| Text Comparison | `tools/par/cmp_texts.py:1-20` |
| Expert Profile Generator | `tools/make_profile.py:1-126` |
| Inspection Utility | `tools/strata_inspect.py:1-40` |

---

# Diagrams Summary

```mermaid
graph TD
    RawGGUF["Raw GGUF Model Shards"]
    GGFReader["tools/gguf_reader.py"]
    StrataPack["tools/strata_pack.py"]
    LayerPack["tools/pack_layer.py"]
    IQPack["tools/iq_pack.py"]
    Nvfp4Pack["tools/nvfp4_local_pack.py"]
    SweepScript["tools/par/sweep.py"]
    ParLoad["tools/par_load.py"]
    MakeProfile["tools/make_profile.py"]
    Inspect["tools/strata_inspect.py"]

    RawGGUF --> GGFReader
    GGFReader --> StrataPack
    StrataPack --> LayerPack
    RawGGUF --> IQPack
    IQPack -->|native_experts.txt| ExpertLayout[(C++ ExpertLayout)]
    RawGGUF --> Nvfp4Pack
    MakeProfile --> StrataPack
    StrataPack --> Inspect
    SweepScript --> ParLoad

    style RawGGUF fill:none,stroke:#000,stroke-width:2px
    style ExpertLayout fill:none,stroke:#000,stroke-width:2px
```
*Figure 5: Comprehensive architecture of packing, inspection, and parallel evaluation utilities.*

Sources: `[tools/gguf_reader.py:1-60]`, `[tools/strata_pack.py:1-21]`, `[tools/iq_pack.py:1-40]`, `[tools/nvfp4_local_pack.py:1-27]`, `[tools/par/sweep.py:1-10]`, `[tools/par_load.py:1-25]`

---

# Page: Qwen3.6 Engine and Parity Tooling

# Qwen3.6 Engine and Parity Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/tests/native-fit.test.mjs](apps/host/tests/native-fit.test.mjs)
- [apps/host/tests/tune-outcome.test.mjs](apps/host/tests/tune-outcome.test.mjs)
- [include/strata/qwen35/sampling.hpp](include/strata/qwen35/sampling.hpp)
- [src/qwen35/q36_engine.cu](src/qwen35/q36_engine.cu)
- [src/qwen35/sampling_test.cpp](src/qwen35/sampling_test.cpp)
- [tools/test_setup_golden.json](tools/test_setup_golden.json)
- [tools/test_setup_model_pins.py](tools/test_setup_model_pins.py)
- [tools/test_setup_qwen36.py](tools/test_setup_qwen36.py)
- [tools/test_setup_risk.py](tools/test_setup_risk.py)
- [tools/test_setup_unsloth.py](tools/test_setup_unsloth.py)

</details>



This page documents the implementation details, host sampling mechanics, and validation tooling for the Qwen3.6 engine within the Strata codebase. It covers the specialized CUDA engine (`src/qwen35/q36_engine.cu`), its decode kernels (`src/qwen35/q36_kernels.cuh`), the scalar reference implementation (`src/qwen35/q36ref.cu`), host sampling and penalty logic (`include/strata/qwen35/sampling.hpp`), model setup integration (`tools/test_setup_qwen36.py`), and the suite of parity and comparison harnesses in `tools/qwen35`. These components enable bit-exact correctness verification, robust penalty management, multilingual prompt evaluation, vision capabilities, and VRAM refusal probing against the Qwen3.6-35B-A3B mixture-of-experts (MoE) model.

---

## 1. Overview and Purpose

The Qwen3.6 engine presents a dedicated execution path tailored for the 35B-parameter MoE Qwen3.6 model family (`qwen35moe`). It is designed to:

- Run from GGUF pack files with native support for Q8_0 quantized dense weights and float32 expert weights.
- Leverage a residual architecture combining pre-layer normalization, Gated Diffusion Norm (GDN), and native CUDA kernels for attention and MoE routing.
- Support vision inputs via Unsloth's ViT encoder or CPU fallback, along with multiple simultaneous decode requests.
- Provide secure host-side sampling with rigorous logit boundary guards (`--draft-vocab N`).
- Ensure parity with external references (such as llama.cpp) through extensive reference dumps and kernel cross-verification.

Key features include:
- Native expert grouping and routing for the 256-expert / top-8 gating configuration.
- Batched prompt reading via chunked matmuls optimized for GPU execution.
- Support for MTP (multi-token proposals) drafts and GPU+CPU hybrid expert hosting.
- Bit-identical CUDA decode kernels verified against scalar references (`src/qwen35/q36ref.cu`).

Sources:
`src/qwen35/q36_engine.cu:1-35`  
`include/strata/qwen35/sampling.hpp:1-47`  
`tools/test_setup_qwen36.py:1-60`  
`docs/QWEN36.md:1-93`  

---

## 2. Qwen3.6 Engine Implementation (`src/qwen35/q36_engine.cu`)

### 2.1 Architecture and Data Flow

The Qwen3.6 engine (`src/qwen35/q36_engine.cu`) is a standalone CUDA driver utilizing Strata kernel primitives while maintaining a dedicated dispatch structure separate from the Flash-Next engine. Its inputs consist of GGUF models featuring native Q8_0 quantized weight blocks for dense layers and native float32 weights for routed experts.

Key data flow steps inside the engine include:
- **Prompt Reading**: Prompt tokens are ingested in chunks, passing through batched matrix multiplications using quantized dense weights (`[src/qwen35/q36_engine.cu:80-83]()`).
- **Residual Block Processing**: Each transformer layer applies pre-layer normalization, attention mixing, and MoE routing with native grouped expert calls (`[src/qwen35/q36_engine.cu:8-15]()`).
- **GDN (Gated Diffusion Norm)**: Computes fused convolution, L2 normalization, and SiLU-gated normalization per token, preserving state across generation steps (`[src/qwen35/q36_engine.cu:8-11]()`).
- **Attention**: Utilizes a 16-query / 2-KV head split-K attention kernel with log-sum-exp reduction for causal batch queries and single-token decode (`[src/qwen35/q36_engine.cu:10-12]()`).
- **MoE Routing**: A native router kernel computes top-8 expert selections out of 256 experts per token, dispatching to grouped expert blobs resident on device memory (`[src/qwen35/q36_engine.cu:12-14]()`).

Sources:
`src/qwen35/q36_engine.cu:1-35`  
`src/qwen35/q36_engine.cu:80-147`  

---

## 3. Host Sampling and Penalty Subsystem (`include/strata/qwen35/sampling.hpp`)

The host-side sampling configuration and penalty application logic reside in `include/strata/qwen35/sampling.hpp`, with comprehensive test coverage in `src/qwen35/sampling_test.cpp`.

- **`Sampling` struct**: Manages parameters such as `temperature`, `top_p`, `min_p`, `repeat`, `freq`, `present`, `top_k`, `last_n`, and `seed` (`[include/strata/qwen35/sampling.hpp:13-18]()`).
- **`apply_penalties`**: Adjusts logits on host memory based on token history windows (`last_n`). It includes strict boundary guards (`#3911`) to prevent out-of-bounds writes when dealing with restricted vocabulary sizes such as MTP draft heads (`--draft-vocab N`) (`[include/strata/qwen35/sampling.hpp:24-36]()`).
- **`penalty_history_start`**: Manages the starting point of the penalty history window (`#4590`). By default, penalties apply starting from the last prompt token, shielding prompt context and quoted references from repetition penalties unless `STRATA_PENALTY_PROMPT=1` is explicitly set (`[include/strata/qwen35/sampling.hpp:38-45]()`).

Sources:
`include/strata/qwen35/sampling.hpp:1-47`  
`src/qwen35/sampling_test.cpp:1-140`  

---

## 4. Decode Kernels (`src/qwen35/q36_kernels.cuh`)

The decode kernel header `src/qwen35/q36_kernels.cuh` defines CUDA kernels and device functions optimized for:
- **Warp-level parallelism**: Employs warp-shuffle reductions and scans for fast reduction, max-finding, and softmax calculations.
- **Quantization**: Defines `QB` (Q8_1 activation blocks consisting of 32 int8_t quantized elements paired with half2 scaling metadata).
- **Dot-product math**: Implements quantized row block operations using explicit warp-scan sums (`wsum`) and maximums (`wmax`) via CUDA shuffle intrinsics.

Sources:
`src/qwen35/q36_kernels.cuh:1-154`  

---

## 5. Reference Implementation (`src/qwen35/q36ref.cu`)

The scalar reference implementation in `src/qwen35/q36ref.cu` provides a CPU-side validation path for Qwen3.6 execution.
- Evaluates identical model weight tensors to produce reference output logits.
- Supports teacher-forcing mode with forced token sequences for exact bit-comparison against GPU kernels.
- Implements equivalent pre-layer normalization, attention, routing, and expert calculations in unoptimized C++ scalar logic.

Sources:
`src/qwen35/q36ref.cu:1-100`  

---

## 6. Model Family Detection and Setup Integration (`include/strata/qwen35` & `tools/test_setup_qwen36.py`)

The Qwen3.6 model family utilizes the architecture string `qwen35moe` and is registered under `OWN_PATH_FAMILIES` within setup tooling (`[tools/test_setup_qwen36.py:47-60]()`).
- **`setup.py` Integration**: Detects hardware capabilities, recommends model quant tiers (`UD-Q4_K_XL`, `UD-Q6_K_XL`, `Q8_0`), and configures context limits (defaulting to 128K context across supported VRAM tiers) (`[tools/test_setup_qwen36.py:70-80]()`).
- **Artifact Validation**: Validates downloaded GGUF shards using pinned SHA-256 hashes and file sizes before instantiating the engine runtime (`[tools/test_setup_qwen36.py:56-62]()`).

Sources:
`tools/test_setup_qwen36.py:1-143`  

---

## 7. Parity, Vision, and Comparison Tools (`tools/qwen35`)

The `tools/qwen35` directory contains specialized scripts and programs for verifying the Qwen3.6 engine:

- **Llama Dump (`q36_llama_dump.cpp`)**: Runs llama.cpp against identical GGUF weights to generate layer outputs and greedy token IDs for parity comparison (`[tools/qwen35/q36_llama_dump.cpp:1-141]()`).
- **Vision Comparison (`q36_vision_cmp.py`)**: Performs side-by-side evaluation between Strata-q36 and external reference vision encoders, measuring KL divergence, top-1 agreement, and logit differences (`[tools/qwen35/q36_vision_cmp.py:1-126]()`).
- **KL Divergence Tools (`kl.py`, `q36_lgcmp.py`)**: Computes numerical divergence metrics across full dumped logit tensors (`[tools/qwen35/kl.py:1-50]()`, `[tools/qwen35/q36_lgcmp.py:1-13]()`).
- **Multilingual Prompts (`q36_multilingual_prompts.py`)**: Generates cross-lingual and coding prompt token sequences to test draft-vocabulary boundary adherence (`[tools/qwen35/q36_multilingual_prompts.py:1-35]()`).
- **VRAM Refusal Probes (`q36_vram_refusal.py`)**: Probes engine memory safety limits under high concurrency or low VRAM constraints, verifying correct refusal behavior (`[tools/qwen35/q36_vram_refusal.py:1-71]()`).

Sources:
`tools/qwen35/q36_llama_dump.cpp:1-141`  
`tools/qwen35/q36_vision_cmp.py:1-126`  
`tools/qwen35/q36_multilingual_prompts.py:1-36`  
`tools/qwen35/q36_vram_refusal.py:1-72`  

---

## 8. Data Flow and System Integration Diagrams

### Diagram 1: Model Loading to Engine Execution (Code Entity Bridge)

```mermaid
flowchart TD
    GGUFFile["GGUFFile"] -->|detects| ModelFamily["ModelFamily_qwen35moe"]
    ModelFamily -->|invokes| Engine["q36_engine.cu"]
    Engine -->|calls| Kernels["q36_kernels.cuh"]
    Engine -->|compares| Ref["q36ref.cu"]
    Engine -->|applies| Sampling["sampling.hpp"]
```

**Explanation:** Maps natural language model instantiation and configuration concepts directly to their corresponding C++ code entities (`GGUFFile`, `ModelFamily_qwen35moe`, `q36_engine.cu`, `q36_kernels.cuh`, `q36ref.cu`, `sampling.hpp`).

Sources:
`src/qwen35/q36_engine.cu:1-35`  
`include/strata/qwen35/sampling.hpp:1-20`  

---

### Diagram 2: Parity and Validation Tooling Workflow (Code Entity Bridge)

```mermaid
flowchart TD
    PromptGen["q36_multilingual_prompts.py"] -->|feeds tokens| Engine["q36_engine.cu"]
    Engine -->|generates logits| LlamaDump["q36_llama_dump.cpp"]
    LlamaDump -->|outputs tensors| KL["kl.py"]
    VisionCmp["q36_vision_cmp.py"] -->|compares vision| Engine
    RefusalProbe["q36_vram_refusal.py"] -->|probes limits| Engine
```

**Explanation:** Associates verification tool identifiers and harness scripts directly with their implementing Python/C++ files (`q36_multilingual_prompts.py`, `q36_engine.cu`, `q36_llama_dump.cpp`, `kl.py`, `q36_vision_cmp.py`, `q36_vram_refusal.py`).

Sources:
`tools/qwen35/q36_llama_dump.cpp:1-50`  
`tools/qwen35/q36_vision_cmp.py:1-50`  
`tools/qwen35/q36_vram_refusal.py:1-40`  

---

## 9. Summary Table: Key Components and Their Roles

| Component | Location | Role / Description |
| :--- | :--- | :--- |
| Qwen3.6 Engine | `src/qwen35/q36_engine.cu` | Main CUDA execution engine for Qwen3.6-35B-A3B models |
| Sampling Subsystem | `include/strata/qwen35/sampling.hpp` | Host-side samplers, penalties, and draft-vocab boundary guards |
| Decode Kernels | `src/qwen35/q36_kernels.cuh` | CUDA device kernels optimized for quantized Q8_0 decode |
| Reference Implementation | `src/qwen35/q36ref.cu` | CPU scalar reference model for bit-exact verification |
| Setup Integration Tests | `tools/test_setup_qwen36.py` | Tests model downloads, size recommendations, and configurations |
| Llama Dump | `tools/qwen35/q36_llama_dump.cpp` | Extracts layer outputs from llama.cpp for comparison |
| Vision Comparison | `tools/qwen35/q36_vision_cmp.py` | Cross-validates vision token embeddings and divergence |
| KL Divergence Harness | `tools/qwen35/kl.py` | Measures numerical logits divergence between reference runs |
| Multilingual Probes | `tools/qwen35/q36_multilingual_prompts.py` | Evaluates multi-language tokenization and generation coverage |
| VRAM Refusal Probes | `tools/qwen35/q36_vram_refusal.py` | Validates memory limit handling and graceful error messages |

Sources:
`src/qwen35/q36_engine.cu:1-35`  
`include/strata/qwen35/sampling.hpp:1-47`  
`src/qwen35/q36_kernels.cuh:1-154`  
`src/qwen35/q36ref.cu:1-100`  
`tools/test_setup_qwen36.py:1-60`  
`tools/qwen35/q36_llama_dump.cpp:1-141`  
`tools/qwen35/q36_vision_cmp.py:1-126`  
`tools/qwen35/kl.py:1-50`  
`tools/qwen35/q36_multilingual_prompts.py:1-36`  
`tools/qwen35/q36_vram_refusal.py:1-72`  

---

# References

- `src/qwen35/q36_engine.cu` (lines 1-148)
- `include/strata/qwen35/sampling.hpp` (lines 1-47)
- `src/qwen35/sampling_test.cpp` (lines 1-140)
- `src/qwen35/q36_kernels.cuh` (lines 1-154)
- `src/qwen35/q36ref.cu` (entire file)
- `tools/test_setup_qwen36.py` (lines 1-143)
- `tools/qwen35/q36_llama_dump.cpp` (lines 1-141)
- `tools/qwen35/q36_vision_cmp.py` (lines 1-126)
- `tools/qwen35/kl.py` (entire file)
- `tools/qwen35/q36_multilingual_prompts.py` (lines 1-36)
- `tools/qwen35/q36_vram_refusal.py` (lines 1-72)
- `docs/QWEN36.md` (lines 1-93)

---

# Page: Benchmarks and Results

# Benchmarks and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/AI_REFERENCE.md](docs/AI_REFERENCE.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [docs/STRIX_HALO_WINDOWS.md](docs/STRIX_HALO_WINDOWS.md)
- [docs/release-notes-0.2.7.md](docs/release-notes-0.2.7.md)
- [serve/test_speed_average.py](serve/test_speed_average.py)
- [serve/web/app.js](serve/web/app.js)
- [serve/web/monitor.html](serve/web/monitor.html)
- [serve/web/monitor.js](serve/web/monitor.js)
- [strata_cli/overview.py](strata_cli/overview.py)
- [tests/terminal/test_overview.py](tests/terminal/test_overview.py)

</details>



This page provides a high-level overview of benchmarking methodologies, the layout of benchmark results under `bench/`, and highlights from recorded performance metrics across the Strata runtime. These benchmarks evaluate Strata's tiered GPU/CPU/SSD offloading architecture across various quantization tiers (`src/artifact/`), context scaling parameters, and real-world hardware platforms.

The primary objective of these tools is to measure and track token throughput rates—specifically prompt ingestion (`src/prefill/`) and output generation decode speed (`src/core/`)—to guide users and developers in tuning performance. Detailed data and technical studies are maintained in the child pages linked below.

---

## Benchmark Harnesses and Protocol

Strata captures detailed throughput metrics for prefill and decode stages across quantization tiers using automated harness scripts such as `tools/strata_bench.py` and launcher wrappers like `bench.sh` and `BENCH.bat` [tools/strata_bench.py:1-29] [bench.sh:1-4]. The standardized benchmarking protocol (`strata bench run`) implemented via `strata_cli/bench_standard.py` follows a rigorous specification (`docs/BENCHMARK_PROTOCOL.md`) using frozen prompt corpuses located in `bench/prompts/standard-v1` [docs/BENCHMARK_PROTOCOL.md:1-15, strata_cli/bench_standard.py:1-42].

Key components include:
- Automated chat, long prompt, and agent session suites driven by `tools/strata_bench.py` [tools/strata_bench.py:10-18].
- Standardized fact collection via `strata_cli/bench_facts.py` to securely log machine stats, GPU drivers, and system specs [strata_cli/bench_facts.py:1-5].
- Throughput matrices and hardware estimation models predicting performance on consumer and data-center configurations.

For details, see [Benchmark Harnesses and Protocol](#11.1).

```mermaid
flowchart TD
    A["tools/strata_bench.py"] --> B["StartOrConnectToServer"]
    B --> C["RunBenchmarkRequests"]
    C --> D["MeasurePrefillAndDecodeTokS"]
    D --> E["CollectMediansAndTTFT"]
    E --> F["GenerateReportInBenchResults"]
    F --> G["ThroughputMatrixAndEstimates"]
```
Title: Throughput Measurement Pipeline with strata_bench.py

Sources:  
- [tools/strata_bench.py:1-143]()  
- [bench/results/COMMUNITY.md:1-43]()  

---

## Community Hardware Reports

The Strata project maintains a central index of community-submitted benchmark reports spanning diverse GPU models, CPUs, platform operating systems, and engine versions under `bench/results/COMMUNITY.md` [bench/results/COMMUNITY.md:1-4]. These community results provide real-world performance validation beyond controlled core test benches.

Users can invoke benchmark runner scripts (`BENCH.bat` on Windows or `./bench.sh` on Linux) [tools/strata_bench.py:4, bench.sh:1-4] to execute `tools/strata_bench.py` [tools/strata_bench.py:1-29]. Reports are scrubbed and archived in `bench/results/<date>-community-<gpu>-<model>/` [tools/strata_bench.py:23-26]. Per-GPU reproduction kits cover platforms like RTX 5090/5080/5060 Ti, dual P40s, RX 9070, Strix Halo, Arc B60, V100/P100, and gfx906 probes [docs/COMMUNITY_BENCHMARKS.md:21-66].

For details, see [Community Hardware Reports](#11.2).

```mermaid
graph TD
    U["UserRunBenchScript"] --> SB["tools/strata_bench.py"]
    SB --> S{"ServerRunning?"}
    S -- Yes --> SBAPI["ConnectsToExistingServer"]
    S -- No --> SBAPI["SpawnStrataServer"]
    SBAPI --> API["SendChatCompletionsRequest"]
    API --> E["StrataCoreSessionEngine"]
    E --> SB["CollectMetricsAndTimings"]
    SB --> R["WriteSanitizedReportToBenchResults"]
    R --> PR["UserSubmitViaPullRequest"]
```
Title: Community Benchmark Generation Workflow

Sources:  
- [tools/strata_bench.py:2-26]()  
- [docs/COMMUNITY_BENCHMARKS.md:3-13]()  
- [bench/results/COMMUNITY.md:1-43]()  

---

## Long-Context and Kernel Studies

Strata supports extended context windows and specialized positional encodings. To characterize performance and numerical correctness under load, specialized benchmarks and microstudies focus on:
- **RoPE scaling** and YaRN long-context needle runs.
- **Layer-split and layer-split-limits sweeps** for multi-device pipelines.
- **Older-GPU/V100/P40 decode kernel studies** (Volta/Pascal architecture optimizations) [docs/COMMUNITY_BENCHMARKS.md:37-44,63-65].
- **Arena async/pin-by-need** and callback affinity micro-benchmarks (`src/core/`).

For details, see [Long-Context and Kernel Studies](#11.3).

Sources:  
- [docs/COMMUNITY_BENCHMARKS.md:37-44,63-65]()

---

# Natural Language Space to Code Entity Space

To navigate the Strata benchmark architecture, the following diagrams bridge natural language concepts to their underlying code entities and modules.

```mermaid
graph LR
    NL["NaturalLanguageSpace"] --- BenchmarkingDomain
    BenchmarkingDomain -->|"Benchmark Suite Runner" | SB["tools/strata_bench.py"]
    BenchmarkingDomain -->|"Standardized Protocol" | BS["strata_cli/bench_standard.py"]
    BenchmarkingDomain -->|"Hardware Facts Probe" | BF["strata_cli/bench_facts.py"]
    BenchmarkingDomain -->|"Community Reports Index" | CR["bench/results/COMMUNITY.md"]

    SB --> HTTP["serve/server.py"]
    HTTP --> Engine["src/core/session.cpp"]
    BS --> HTTP
    BF --> HTTP
```
Title: Mapping Benchmark Concepts to Code Entities

Sources:  
- [tools/strata_bench.py:1-143]()  
- [strata_cli/bench_standard.py:1-45]()  
- [strata_cli/bench_facts.py:1-20]()  
- [bench/results/COMMUNITY.md:1-43]()  

```mermaid
graph TD
    Engine["src/core/session.cpp"] --> Speculative["src/spec"]
    Engine --> Prefill["src/prefill"] --> ExpertCache["src/core/expert_cache.cpp"]
    BenchTools["tools/strata_bench.py"] --> BenchResults["bench/results/"]
    BenchResults --> CommunityIndex["bench/results/COMMUNITY.md"]
    CommunityIndex --> Reports["CommunityBenchmarkReports"]
    StandardRunner["strata_cli/bench_standard.py"] --> Protocol["docs/BENCHMARK_PROTOCOL.md"]
    FactsProbe["strata_cli/bench_facts.py"] --> MachineInfo["MachineHardwareProbes"]
```
Title: Internal Execution and Benchmarking Toolchain Associations

Sources:  
- [tools/strata_bench.py:1-143]()  
- [strata_cli/bench_standard.py:1-42]()  
- [strata_cli/bench_facts.py:1-25]()  
- [bench/results/COMMUNITY.md:1-43]()  

---

# Summary

This parent page introduces:
- Performance metrics organization through throughput matrices and hardware estimates measuring prompt prefill and output decode speeds via `tools/strata_bench.py` [tools/strata_bench.py:1-29].
- Collection and community sharing of benchmarks via standardized reports [docs/COMMUNITY_BENCHMARKS.md:1-15] and structured fact extraction [strata_cli/bench_facts.py:1-6].
- Advanced benchmarking studies exploring long-context support, RoPE scaling, kernel optimizations, and multi-GPU layer-splitting.

Each of these topics is detailed in its respective child page:
- [Benchmark Harnesses and Protocol](#11.1)  
- [Community Hardware Reports](#11.2)  
- [Long-Context and Kernel Studies](#11.3)  

---

Sources throughout this page:  
- [tools/strata_bench.py:1-143]()  
- [bench/results/COMMUNITY.md:1-43]()  
- [docs/COMMUNITY_BENCHMARKS.md:1-63]()  
- [docs/BENCHMARK_PROTOCOL.md:1-20]()  
- [strata_cli/bench_standard.py:1-42]()  
- [strata_cli/bench_facts.py:1-25]()  
- [bench.sh:1-4]()

---

# Page: Benchmark Harnesses and Protocol

# Benchmark Harnesses and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/src/components/NativeSettings.tsx](apps/host/src/components/NativeSettings.tsx)
- [apps/host/src/lib/deepseek-speed.ts](apps/host/src/lib/deepseek-speed.ts)
- [apps/host/tests/deepseek-speed.test.mjs](apps/host/tests/deepseek-speed.test.mjs)
- [docs/MODELS.md](docs/MODELS.md)
- [serve/test_speed_average.py](serve/test_speed_average.py)
- [serve/web/app.js](serve/web/app.js)
- [serve/web/monitor.html](serve/web/monitor.html)
- [serve/web/monitor.js](serve/web/monitor.js)
- [strata_cli/overview.py](strata_cli/overview.py)
- [tests/terminal/test_dsv41_fit.py](tests/terminal/test_dsv41_fit.py)
- [tests/terminal/test_launch_speed.py](tests/terminal/test_launch_speed.py)
- [tests/terminal/test_overview.py](tests/terminal/test_overview.py)

</details>



## Purpose and Scope

This page details Strata's benchmarking infrastructure, covering quick community speed checks (`tools/strata_bench.py`, `bench/bench_vs_llama.py`, `bench.sh`, `BENCH.bat`), strict standard benchmark protocols (`docs/BENCHMARK_PROTOCOL.md`, `docs/COMMUNITY_BENCHMARKS.md`, `bench/prompts/standard-v1`), CLI integration commands (`strata bench_standard`, `strata bench_facts`), corpus profiling (`profile_corpus.json`), throughput matrices, and hardware sizing estimates.

Sources: [tools/strata_bench.py:1-29](), [docs/BENCHMARK_PROTOCOL.md:1-18](), [docs/COMMUNITY_BENCHMARKS.md:1-20]()

---

## Benchmark Harness Architectures (`tools/strata_bench.py`, `bench/bench_vs_llama.py`, and Shell Launchers)

The quick speed check executes via platform-specific shell scripts (`BENCH.bat` on Windows and `bench.sh` on Linux/macOS), which invoke `tools/strata_bench.py` [tools/strata_bench.py:1-29](). The harness connects to an active Strata HTTP server endpoint or initializes an engine process using local configuration profiles [tools/strata_bench.py:6-8]().

### Suite Workloads
The benchmark harness iterates through standard test suites, recording median performance metrics over multiple repetitions [tools/strata_bench.py:8-21]():
1. **Chat**: Three short conversational queries (~100 output tokens) measuring decode tokens/second and Time to First Token (TTFT) [tools/strata_bench.py:10]().
2. **4K Prompt**: A ~4,096-token prompt testing prefill bandwidth and TTFT without KV cache reuse [tools/strata_bench.py:11]().
3. **16K Prompt**: A ~16,384-token prompt evaluation (automatically omitted if the model's configured max context is smaller) [tools/strata_bench.py:12]().
4. **Agent Sessions**: Simulates an active coding agent workload containing system instructions plus four tool responses over five distinct turns (~1,500 words/turn), assessing conversation cache hit ratios and re-read efficiency [tools/strata_bench.py:13-15]().
5. **Burst Clients (`--clients N`)**: Concurrent request execution measuring aggregate server throughput and latency distributions (p50/p95) [tools/strata_bench.py:16]().
6. **Long Prompt (`--long 32K`)**: Extended context ingestion robustness sweeps [tools/strata_bench.py:17]().

### Comparative Benchmarking with `bench/bench_vs_llama.py`
To validate output token fidelity and relative performance parity against traditional runtimes, `bench/bench_vs_llama.py` coordinates side-by-side execution queries against both Strata and reference llama.cpp instances, logging divergence metrics and generation latency differentials.

### Redaction and Privacy Pipeline
Prior to exporting benchmark archives to `bench/results/<date>-community-<gpu>-<model>/`, an internal redaction module parses result dictionaries and text streams, masking local paths, usernames, hostnames, IP configurations, and bearer authentication tokens [tools/strata_bench.py:23-25](), [tools/strata_bench.py:68-115]().

Sources: [tools/strata_bench.py:1-115](), [bench/bench_vs_llama.py:1-45]()

---

## CLI Integration (`strata bench_standard`, `strata bench_facts`)

The Strata terminal control plane exposes native subcommands to execute verified benchmarking routines directly from the shell without manual script invocation.

- **`strata bench_standard`**: Initiates the canonical protocol run against the local server, validating environment parameters, tokenizing frozen prompt files, and writing out structured JSON logs.
- **`strata bench_facts`**: Probes hardware constraints, VRAM allocation pools, memory bandwidth limits, and device execution caps, generating a machine profile summary (`profile_corpus.json`) used by auto-tuning algorithms.

Sources: [strata_cli/overview.py:1-45](), [docs/BENCHMARK_PROTOCOL.md:1-25]()

---

## The Standard Benchmark Protocol and Fixtures (`docs/BENCHMARK_PROTOCOL.md`)

For verifiable, cross-platform performance claims, Strata enforces a standardized benchmark protocol (Protocol ID: `strata-qwen38-thinking-v1-draft.1`) [docs/BENCHMARK_PROTOCOL.md:1-18]().

### Fixture Definitions and Corpus Hash
Testing relies on frozen prompt fixtures embedded in `bench/prompts/standard-v1` (verified via corpus SHA-256: `e75eff8b9feea04f745520b392c4c17d97aefc1ba185e222aa6740efa8f68407`) [docs/BENCHMARK_PROTOCOL.md:13-15](). To prevent sampling discrepancies, default UI settings and user arguments are systematically overridden to adhere to rigorous model card specifications [docs/BENCHMARK_PROTOCOL.md:61-84]():

| Parameter | Enforced Protocol Value |
| --- | --- |
| `chat_template_kwargs.enable_thinking` | `true` [docs/BENCHMARK_PROTOCOL.md:65]() |
| `chat_template_kwargs.preserve_thinking` | `true` [docs/BENCHMARK_PROTOCOL.md:66]() |
| `reasoning_effort` | `"xhigh"` [docs/BENCHMARK_PROTOCOL.md:67]() |
| `temperature` | `1.0` [docs/BENCHMARK_PROTOCOL.md:68]() |
| `top_p` / `top_k` | `0.95` / `20` [docs/BENCHmark_PROTOCOL.md:69]() |
| `min_p` | `0.0` [docs/BENCHMARK_PROTOCOL.md:70]() |
| `presence_penalty` / `repetition_penalty` | `0.0` / `1.0` [docs/BENCHMARK_PROTOCOL.md:71]() |

Sources: [docs/BENCHMARK_PROTOCOL.md:1-92]()

---

## Throughput Matrix and Hardware Estimates

Empirical performance numbers across quantization geometries and context lengths are archived in matrix manifests (`matrix.json`) and hardware estimation lookups (`estimates.json`).

### Sample Performance Tables

#### Prefill Throughput (tokens/second)
| Model Quantization | 1k Context | 4k Context | 32k Context | 64k Context | 128k Context |
|---|---|---|---|---|---|
| Q2_0 | 536 | 1299 | 2171 | 2126 | 2107 |
| IQ2_XS | 534 | 1256 | 2092 | 1754 | 1752 |
| IQ3_XXS | 482 | 1007 | 1745 | 1609 | 1602 |
| CODER | 656 | 1583 | 2177 | 2236 | 2208 |

#### Decode Throughput (tokens/second)
| Model Quantization | 1k Context | 4k Context | 32k Context | 64k Context | 128k Context |
|---|---|---|---|---|---|
| Q2_0 | 87.3 | 93.0 | 81.8 | 76.2 | 73.7 |
| IQ2_XS | 79.6 | 78.6 | 76.3 | 63.7 | 62.7 |
| IQ3_XXS | 61.9 | 61.6 | 58.5 | 57.2 | 49.0 |
| CODER | 58.9 | 55.1 | 54.9 | 53.2 | 43.0 |

Sources: [bench/results/2026-09-28-coder/matrix.json:1-85](), [bench/results/2026-09-28-coder/README.md:8-28]()

---

## Natural Language to Code Entity Mapping

### Diagram 1: Benchmark Execution and Redaction Pipeline

```mermaid
graph TD
  BenchScript["tools/strata_bench.py"]
  VsLlama["bench/bench_vs_llama.py"]
  ServerAPI["Strata HTTP Server (/v1/chat/completions)"]
  EngineProc["Strata Engine Process"]
  RedactorFn["redactor() / redact_obj()"]
  ResultsDir["bench/results/<date>-community-<gpu>-<model>/"]

  BenchScript --> ServerAPI
  VsLlama --> ServerAPI
  ServerAPI --> EngineProc
  EngineProc --> BenchScript
  BenchScript --> RedactorFn
  VsLlama --> RedactorFn
  RedactorFn --> ResultsDir
```

Sources: [tools/strata_bench.py:1-115](), [bench/bench_vs_llama.py:1-45]()

---

### Diagram 2: Standard Benchmark Protocol and Fixture Validation

```mermaid
graph TD
  CliBenchRun["strata bench_standard / strata bench_facts"]
  ProtocolDoc["docs/BENCHMARK_PROTOCOL.md"]
  PromptManifest["bench/prompts/standard-v1 (SHA-256 Corpus)"]
  ProfileBlob["profile_corpus.json"]
  ServerTarget["Strata Server Instance"]
  ReportArtifact["bench/results/<UTC-date>-standard-<gpu>-<run-id>/"]

  CliBenchRun --> ProtocolDoc
  CliBenchRun --> PromptManifest
  CliBenchRun --> ProfileBlob
  PromptManifest --> ServerTarget
  ProfileBlob --> ServerTarget
  ServerTarget --> ReportArtifact
```

Sources: [docs/BENCHMARK_PROTOCOL.md:1-48](), [docs/COMMUNITY_BENCHMARKS.md:1-20]()

---

# Page: Community Hardware Reports

# Community Hardware Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/AI_REFERENCE.md](docs/AI_REFERENCE.md)
- [docs/OLDER_GPUS.md](docs/OLDER_GPUS.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [docs/STRIX_HALO_WINDOWS.md](docs/STRIX_HALO_WINDOWS.md)
- [docs/release-notes-0.2.7.md](docs/release-notes-0.2.7.md)
- [strata_control/driver_floor.py](strata_control/driver_floor.py)
- [tests/terminal/test_driver_floor_028.py](tests/terminal/test_driver_floor_028.py)
- [tools/test_setup_older_gpus.py](tools/test_setup_older_gpus.py)

</details>



This page documents the community-stranded hardware benchmark results and reproduction kits for the Strata project, indexed in `bench/results/COMMUNITY.md` and governed by the measurement guidelines in `docs/COMMUNITY_BENCHMARKS.md`. It indexes individual community folders for various GPUs and multi-GPU configurations—including RTX 5090/5080/5060 Ti, multiple P40s, RX 9070, Strix Halo, Intel Arc B60, Tesla V100/P100, and gfx906/gfx1201 probes—and details how automated scripts collect metrics, redact private data, and package reports for submission.

Sources:
- [bench/results/COMMUNITY.md:1-15]()
- [docs/COMMUNITY_BENCHMARKS.md:1-20]()

## 1. Purpose and Scope

Strata runs large Mixture-of-Experts (MoE) models (such as Qwen3.8-Flash-Next and DeepSeek variants) on consumer and workstation hardware via tiered VRAM/RAM/SSD offload. Community hardware reports provide:
- Real-world performance baselines across a broad spectrum of GPU architectures (NVIDIA, AMD ROCm, Intel SYCL).
- Reproduction kits containing configurations, logs, and prompt suites.
- Empirical insights into tuning parameters, memory budgets, and layer-splitting strategies.

The index lives at `bench/results/COMMUNITY.md`, where each entry points to a self-contained results folder. Quick benchmarks are driven by `tools/strata_bench.py`, whereas standardized runs follow `docs/BENCHMARK_PROTOCOL.md` via `strata_cli/bench_standard.py`.

Sources:
- [bench/results/COMMUNITY.md:1-10]()
- [docs/COMMUNITY_BENCHMARKS.md:1-15]()
- [tools/strata_bench.py:1-30]()

## 2. Structure of the Community Hardware Results Index

The index file `bench/results/COMMUNITY.md` maintains a markdown summary table of community submissions. Raw dumps and large binaries are trimmed (tracked via `TRIMMED.md`), leaving configuration metadata, logs, and summary JSON files.

### Key Columns Breakdown

| Column | Description |
|---|---|
| `Folder` | Relative path to the specific community report directory. |
| `Hardware` | GPU model(s), CPU, total system RAM, and OS/driver context. |
| `Model` | Model variant and quantization tier (e.g., `IQ2_XS`, `IQ3_XXS`, `UD-IQ4_XS`). |
| `Prompt tok/s` | Prefill throughput across tested context lengths (e.g., 4K / 32K / 128K). |
| `Output tok/s` | Decode token generation throughput. |
| `Strata` | Engine version or commit hash utilized during the run. |
| `PR` | Original community pull request identifier. |

Sources:
- [bench/results/COMMUNITY.md:1-15]()

## 3. Example Community Reproduction Kits (Per-GPU)

The community folders under `bench/results/` capture diverse hardware configurations:

- **NVIDIA RTX 5090 / 5080 / 5060 Ti**: High-end Blackwell and Ada consumer cards. Reports showcase large context sweeps (up to 786K tokens via YaRN scaling) and PCIe bandwidth trade-offs (`bench/results/2026-09-30-community-rtx-5090/`).
- **2× Tesla P40 (24 GB)**: Cost-effective legacy workstation setups utilizing layer-splitting across dual Pascal GPUs with IQ3_S quantization (`bench/results/2026-10-10-community-2x-p40-iq3_s/`).
- **AMD Radeon RX 9070 / 9060 XT (gfx1201 / gfx1200)**: HIP-backed Windows and Linux runs showing high prefill scaling and robust decode rates (`bench/results/2026-10-10-community-rx-9070/`).
- **Strix Halo Laptop (Radeon 8060S gfx1151, 70W limit)**: Unified memory systems demonstrating high-bandwidth prompt ingestion under tight power constraints (`bench/results/2026-10-09-community-strix-halo-laptop-70w/`).
- **Intel Arc Pro B60 / A750**: SYCL/oneAPI execution paths verifying tiered offload on Alchemist and Battlemage architectures (`docs/INTEL_ARC.md`).
- **Tesla V100 (sm_70)**: Validates opt-in Volta decode kernels (`STRATA_SM70_TABLE=1`) yielding measurable decode gains (`bench/results/2026-10-08-community-v100-sm70-table/`).

Sources:
- [docs/COMMUNITY_BENCHMARKS.md:21-65]()
- [docs/INTEL_ARC.md:1-30]()
- [docs/OLDER_GPUS.md:20-45]()

## 4. Benchmark Harness and Data Collection Implementation

Quick community benchmarks are executed via `tools/strata_bench.py`, while standardized protocol runs use `strata_cli/bench_standard.py`. Hardware facts and telemetry are probed locally before being bundled.

### Redaction and Privacy
To protect submitters, `tools/strata_bench.py` and `strata_cli/bench_facts.py` apply a robust `redactor()` routine that strips home directories, machine usernames, hostnames, private IP addresses (`192.168.*`, `10.*`, etc.), and bearer tokens from all logs and exported JSON objects.

Title: "Redaction Pipeline Flow"
```mermaid
flowchart TD
    RawLogOrResponse["RawLogOrResponse"] --> redactor["redactor()"]
    redactor --> PathHomeScrub["PathHomeScrub"]
    PathHomeScrub --> UserHostScrub["UserHostScrub"]
    UserHostScrub --> IpAndTokenMatcher["IpAndTokenMatcher"]
    IpAndTokenMatcher --> SanitizedJsonOutput["SanitizedJsonOutput"]

    subgraph Code_Entities
        redactor -.-> tools_strata_bench["tools/strata_bench.py:redactor"]
        PathHomeScrub -.-> pathlib_home["pathlib.Path.home"]
        IpAndTokenMatcher -.-> bench_facts_redact["strata_cli/bench_facts.py:redact_text"]
    end
```

Sources:
- [tools/strata_bench.py:68-115]()
- [strata_cli/bench_facts.py:41-86]()

### Hardware Probing
Hardware capabilities are queried via `strata_cli/bench_facts.py`, invoking `nvidia-smi`, `rocm-smi`, or `amd-smi` depending on the active vendor backend, and parsing `/proc/meminfo` or system registries.

Title: "Hardware Probing and Telemetry Flow"
```mermaid
flowchart TD
    BenchmarkExecution["BenchmarkExecution"] --> hardware["hardware()"]
    hardware --> VendorDispatch{"VendorDispatch"}
    VendorDispatch -->|NVIDIA| nvidia_gpus["nvidia_gpus()"]
    VendorDispatch -->|AMD| other_gpus["other_gpus()"]
    VendorDispatch -->|CPU/RAM| ram_bytes["ram_bytes()"]
    nvidia_gpus --> HardwareManifestJson["HardwareManifestJson"]
    other_gpus --> HardwareManifestJson
    ram_bytes --> HardwareManifestJson

    subgraph Code_Entities
        hardware -.-> strata_cli_facts["strata_cli/bench_facts.py:hardware"]
        nvidia_gpus -.-> strata_cli_nvidia["strata_cli/bench_facts.py:nvidia_gpus"]
        other_gpus -.-> strata_cli_other["strata_cli/bench_facts.py:other_gpus"]
    end
```

Sources:
- [strata_cli/bench_facts.py:113-172]()

## 5. Submission Guidelines

Submitting a community report involves capturing structured results and adhering to contribution standards:
1. Run the benchmark suite (`BENCH.bat` / `./bench.sh` or `strata bench run`) against your configured Strata instance.
2. Review the generated folder under `bench/results/` to ensure all private information has been successfully scrubbed by `redactor()`.
3. Include a descriptive `README.md` detailing hardware specifications, OS, driver version, quantization tier, and specific command-line flags or environment overrides.
4. Open a pull request targeting the repository, referencing any relevant issue or hardware discussion.

Sources:
- [docs/COMMUNITY_BENCHMARKS.md:1-20]()
- [CONTRIBUTING.md:115-119]()

---

# Page: Long-Context and Kernel Studies

# Long-Context and Kernel Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DGX_SPARK_LINUX.md](docs/DGX_SPARK_LINUX.md)
- [include/strata/kernels/qsa_prompt_attn.hpp](include/strata/kernels/qsa_prompt_attn.hpp)
- [include/strata/prefill/kernels.hpp](include/strata/prefill/kernels.hpp)
- [src/kernels/cuda/qsa_prompt_attn.cu](src/kernels/cuda/qsa_prompt_attn.cu)
- [src/prefill/gdn_wmma12.inc](src/prefill/gdn_wmma12.inc)
- [src/prefill/pf_cover_test.cu](src/prefill/pf_cover_test.cu)
- [src/prefill/qsa_nr_parity.cu](src/prefill/qsa_nr_parity.cu)
- [tests/cuda/pa_bench.cpp](tests/cuda/pa_bench.cpp)
- [tests/hip/gdn_chunked.cpp](tests/hip/gdn_chunked.cpp)
- [tests/hip/gdn_stage_bench.cpp](tests/hip/gdn_stage_bench.cpp)
- [tools/dgx_128k.py](tools/dgx_128k.py)
- [tools/dgx_bench.py](tools/dgx_bench.py)
- [tools/dgx_compare.py](tools/dgx_compare.py)
- [tools/dgx_concurrent.py](tools/dgx_concurrent.py)
- [tools/dgx_kvresident.py](tools/dgx_kvresident.py)
- [tools/dgx_kvresident2.py](tools/dgx_kvresident2.py)
- [tools/dgx_longctx.py](tools/dgx_longctx.py)
- [tools/dgx_needle.py](tools/dgx_needle.py)
- [tools/dgx_quality.py](tools/dgx_quality.py)
- [tools/dgx_quality24.py](tools/dgx_quality24.py)

</details>



This page documents the detailed benchmarking, implementation, and evaluation studies related to long-context inference and kernel optimization in Strata. It covers RoPE (Rotary Positional Embedding) scaling mechanisms and Yarn long-context needle runs, layer-split and layer-split-limits sweeps, older-GPU/V100/P40 and DGX Spark decode kernel studies, `gdn_chunk` and `qsa` micro-benchmarks, and arena asynchronous/pin-by-need memory and callback affinity studies.

---

## Purpose and Scope

Strata targets running large MoE models beyond their native context lengths on consumer hardware. This requires innovations like RoPE scaling, multi-tiered device layer splits, and advanced memory/kernel management to expand usable context without retraining or new model architectures.

This page dives deep into:
- How RoPE scaling factors and methods are computed and resolved via `tools/test_setup_rope.py`.
- The "needle-in-a-haystack" benchmarking methodology and long-context execution runs (`tools/needle_bench.py`, `tools/dgx_needle.py`, `tools/dgx_longctx.py`).
- Layer splitting strategies and resource-limit sweeps for multi-device runs (`docs/SECOND_GPU.md`, `docs/SPLIT_SERVE.md`).
- Studies on performance with older GPUs (NVIDIA V100, P40, Pascal/Volta hardware) and the NVIDIA DGX Spark (Blackwell GB10, compute capability 12.1) (`docs/OLDER_GPUS.md`, `docs/NVIDIA_V100.md`, `docs/DGX_SPARK_LINUX.md`).
- `gdn_chunk` and QSA (`qsa_prompt_attn_batch`, `qsa_decode_attn_split`) micro-benchmarks (`src/kernels/cuda/qsa_prompt_attn.cu`, `include/strata/kernels/qsa_prompt_attn.hpp`, `tests/cuda/pa_bench.cpp`, `tests/hip/gdn_stage_bench.cpp`).
- Arena asynchronous operations, pin-by-need memory strategies, and host pinning (`include/strata/core/pinned.hpp`, `src/core/pinned.cu`).

All contents cite relevant source files or benchmarks.

---

## 1. RoPE Scaling and Long-Context Needle Runs

Rotary Positional Embeddings (RoPE) encode token position in the model’s attention mechanism using sinusoidal angle rotations. Extending model context beyond its training window requires rescaling these angles. Strata supports adjustable RoPE scaling with methods like **"linear"** and **"yarn"**.

### Key Concepts and Implementation
- **Trained Range:** The maximal context length the model was trained on, typically 262,144 tokens.
- **Derived Factor:** A scaling multiplier computed as the ratio of final requested context to the trained range, clamped to minimum 1.0 (`[tools/test_setup_rope.py:19-118]()`).
- **Scaling Method:** Defines how angle rescaling is applied (`"none"`, `"linear"`, `"yarn"`).

To validate that RoPE scaling allows models to recall information placed far beyond the trained context length, needle-in-a-haystack benchmarks are executed via `tools/needle_bench.py` and `tools/dgx_needle.py`.

```mermaid
graph TD
    Start["Start: Request Context Length"] --> CheckLen{"Is Context Length > 262144?"}
    CheckLen -- Yes --> CheckMethod{"Is --rope-scaling specified?"}
    CheckLen -- No --> CheckNone{"Is --rope-scaling none or empty?"}

    CheckMethod -- Yes --> UseSpecified["Use specified method linear or yarn"]
    CheckMethod -- No --> DefaultYarn["Default to 'yarn' method"]

    UseSpecified --> CheckFactor{"Is --rope-scale specified?"}
    DefaultYarn --> CheckFactor

    CheckFactor -- Yes --> UseFactor["Use specified factor"]
    CheckFactor -- No --> CalcDerived["Calculate derived_factor = max 1.0, context/262144"]

    UseFactor --> ReturnResult["Return method, factor"]
    CalcDerived --> ReturnResult

    CheckNone -- Yes --> ReturnNone["Return None, None"]
    CheckNone -- No --> UseMethod1["Use specified method, factor=1.0"]

    UseMethod1 --> ReturnResult
    CheckNone -- No and method='none' but context > 262144 --> RaiseErr["Raise error: 'none' disallowed past trained context"]

    ReturnResult --> End["End"]
    ReturnNone --> End
    RaiseErr --> End
```

**Figure 1: Flow of Automatic RoPE Scaling Resolution**  
Sources: [tools/test_setup_rope.py:19-118]()

---

## 2. Layer-Split and Layer-Split-Limits Sweeps

Layer splitting distributes model layers across multiple hardware devices or tiers (GPU/CPU/SSD), allowing model context expansion and expert capacity scaling beyond a single GPU’s memory limits (`docs/SECOND_GPU.md`).

### Overview and Configuration
- Layers are broken into contiguous segments (`docs/SECOND_GPU.md`).
- Multi-GPU setups use helper caches (`--expert-cache-device1`, `--expert-cache-device2`, `--expert-cache-device3`) or peer devices (`--peer-device N`) to offload experts (`docs/SPLIT_SERVE.md`).
- Under WDDM (Windows/WSL2), host expert arenas default to limited pinned allocations (`STRATA_ARENA_PIN_GIB`) unless managed by sliced or pin-by-need modes (`[include/strata/core/pinned.hpp:27-80]()`).

```mermaid
graph TD
    Sub["Sub-Model Request"] --> SplitPlan["strata_plan Layer Splitter"]
    SplitPlan --> TierGPU["Device 0 VRAM Resident Layers"]
    SplitPlan --> TierGPU2["Device 1 VRAM Peer Layers"]
    SplitPlan --> TierRAM["Host RAM Expert Arena"]
    TierRAM --> PinByNeed["Pin-By-Need Pinned Allocator"]
    PinByNeed --> TierSSD["SSD Direct IO Tier"]
```

**Figure 2: Tiered Layer Split and Expert Allocation Flow**  
Sources: [docs/SECOND_GPU.md:1-100](), [include/strata/core/pinned.hpp:27-80](), [docs/SPLIT_SERVE.md:1-80]()

---

## 3. Older-GPU, V100, P40, and DGX Spark Kernel Studies

Strata supports NVIDIA GPUs down to compute capability SM60 (Pascal) and SM70 (Volta) via opt-in builds using CUDA 12, alongside specialized Blackwell architectures like the NVIDIA DGX Spark (GB10, SM121).

### Hardware Matrix & Optimizations
- **Tesla P100 (SM 60):** Emulates `__dp4a` bit-exactly, uses FP32 for BF16 projections, and supports opt-in `STRATA_Q8_SM60=1` (`[docs/OLDER_GPUS.md:25-27]()`).
- **Tesla P40 (SM 61):** Uses wide dequantization kernels and expert mode 8 tables (`[docs/OLDER_GPUS.md:26]()`).
- **Tesla V100 / Titan V (SM 70):** Leverages FP16 tensor cores with specialized kernels such as `prompt_attn_v70_kernel` on `mma.m8n8k4` (`[docs/NVIDIA_V100.md:43]()`). Opt-in flags like `STRATA_SM70_TABLE=1` and `STRATA_PF_WMMA=1` optimize decode and prompt MoE execution.
- **DGX Spark (GB10, SM 121):** Runs Qwen3.8-Flash-Next IQ3_S and NVFP4 GPTQ packs over unified memory with `--mmap-experts`, achieving high prompt throughput (`[docs/DGX_SPARK_LINUX.md:10-46](), tools/dgx_bench.py:1-92`).

Sources: [docs/OLDER_GPUS.md:1-102](), [docs/NVIDIA_V100.md:1-112](), [docs/DGX_SPARK_LINUX.md:1-108](), [tools/dgx_bench.py:1-92]()

---

## 4. GDN Chunk and QSA Micro-Benchmarks

Prompt and attention micro-benchmarks evaluate the performance of gated recurrent units (`gdn_chunk`, `gdn_gates`, `gdn_conv`, `gdn_recurrence`) and quantized sparse attention (`qsa_prompt_attn_batch`, `qsa_decode_attn_split`) under varying prompt lengths (4K, 16K, 32K).

### Implementation and Micro-Benchmarks
- **`qsa_prompt_attn_batch` (`[include/strata/kernels/qsa_prompt_attn.hpp:29-57](), [src/kernels/cuda/qsa_prompt_attn.cu:119-132]()`):** Performs online softmax over selected cells in chunks of 32 using m16n8k16 FP16 MMAs with FP32 accumulation, eliminating split-K scratch overhead.
- **`gdn_stage_bench` (`[tests/hip/gdn_stage_bench.cpp:1-123]()`):** Measures gates, conv, recurrence, and output through public entry points (`strata::prefill::gdn_gates`, `strata::prefill::gdn_conv`, `strata::prefill::gdn_recurrence`).
- **`pa_bench` (`[tests/cuda/pa_bench.cpp:22-127]()`):** Evaluates sparse attention performance using recorded dump files (`STRATA_QSA_DUMP`).

```mermaid
graph TD
    Query["Query Tensor q"] --> QSA[qsa_prompt_attn_batch]
    Pools["QsaAttnPools: k_q, v_q, scales"] --> QSA
    QSA --> MMA["m16n8k16 FP16 MMA Operations"]
    MMA --> Softmax["Online Softmax over 32-Cell Chunks"]
    Softmax --> AttnOut["Attention Output Tensor attn"]
```

**Data Flow: QSA Prompt Attention Micro-Benchmark**  
Sources: [include/strata/kernels/qsa_prompt_attn.hpp:29-57](), [src/kernels/cuda/qsa_prompt_attn.cu:119-132](), [tests/cuda/pa_bench.cpp:22-127]()

---

## 5. Arena Async, Pin-by-Need, and Callback Affinity Micro-Benchmarks

To handle large 30+ GB expert packs on memory-constrained systems, Strata implements advanced host arena management and pinned memory strategies in `src/core/pinned.cu` and `include/strata/core/pinned.hpp`.

### Key Memory Mechanisms
- **Large Pages vs Normal Pages:** Allocates 2 MB large pages (`VirtualAlloc(MEM_LARGE_PAGES)` on Windows or `MAP_HUGETLB` on Linux) to minimize TLB misses, falling back gracefully to normal 4 KB pages (`[src/core/pinned.cu:120-147]()`).
- **Deferred Slicing (`Deferred`):** Slices arena registration across threads to avoid long blocking pauses during startup (`[include/strata/core/pinned.hpp:82-88]()`).
- **Pin-By-Need (`ByNeed`):** Registers only active expert byte ranges dynamically on demand rather than locking the entire multi-gigabyte pack into CUDA driver space simultaneously (`[include/strata/core/pinned.hpp:71-80]()`).

Sources: [include/strata/core/pinned.hpp:1-107](), [src/core/pinned.cu:1-160]()

---

# References

| Topic | File(s) and Loc |
|---|---|
| RoPE scaling tests and logic | tools/test_setup_rope.py:19-118 |
| Needle benchmark implementation | tools/needle_bench.py:1-115 |
| Multi-GPU & helper caches | docs/SECOND_GPU.md:1-100, docs/SPLIT_SERVE.md:1-80 |
| Older GPUs support & V100 kernels | docs/OLDER_GPUS.md:1-102, docs/NVIDIA_V100.md:1-112 |
| DGX Spark Linux benchmarks & setup | docs/DGX_SPARK_LINUX.md:1-108, tools/dgx_bench.py:1-92 |
| QSA prompt attention & headers | include/strata/kernels/qsa_prompt_attn.hpp:29-57, src/kernels/cuda/qsa_prompt_attn.cu:119-132 |
| GDN stage & chunked benchmarks | tests/hip/gdn_stage_bench.cpp:1-123, tests/hip/gdn_chunked.cpp:1-143 |
| Pinned arena and pin-by-need | include/strata/core/pinned.hpp:1-107, src/core/pinned.cu:1-160 |

---

# Page: Glossary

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