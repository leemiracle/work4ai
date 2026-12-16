# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [THIRD_PARTY_ATTRIBUTION.md](THIRD_PARTY_ATTRIBUTION.md)
- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/snes/cart.c](runner/src/snes/cart.c)
- [runner/src/snes/cart.h](runner/src/snes/cart.h)
- [runner/src/snes/sdd1.c](runner/src/snes/sdd1.c)
- [runner/src/snes/sdd1.h](runner/src/snes/sdd1.h)
- [runner/src/snes/snes_other.c](runner/src/snes/snes_other.c)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tools/v2_regen.py](tools/v2_regen.py)

</details>



## Purpose and Scope
`snesrecomp` is a general-purpose static recompiler for the Super Nintendo Entertainment System (Super Famicom) `[README.md:9-12]()`. It translates 65816 machine code into C source files, compiles them into a native executable, and links them against a shared runtime that emulates surrounding hardware like the PPU, APU, DSP, DMA, cartridge mappers, and enhancement chips `[README.md:9-18]()`. 

This page provides a high-level architectural view of the system. For hands-on instructions on starting a project, see [Getting Started: Creating a Game Project](#1.1). For details on compilation and distribution pipelines, see [CLI and SDK Tooling](#1.2).

Sources: `README.md:9-18`

---

## Architecture Overview

The system pipeline consists of a Python-based recompiler backend that ingests ROMs and generates C translation units, coupled with a C-based runtime environment (`runner/`) that executes the generated code alongside hardware emulation models.

Title: SNESRecomp System Pipeline Architecture
```mermaid
graph TD
    subgraph PythonRecompiler ["Python Recompiler (recompiler/v2/)"]
        ROM["ROM Image (.sfc/.smc)"] --> Dec[decoder.py]
        Dec --> CFG[cfg.py]
        CFG --> Low[lowering.py]
        Low --> CG[codegen.py]
        CG --> GenC["Generated C Files (bank*_v2.c)"]
    end

    subgraph CRuntime ["C Runtime (runner/src/)"]
        GenC --> CInfra[common_cpu_infra.c]
        CInfra --> RTL[common_rtl.c]
        RTL --> PPU[snes/ppu.c]
        RTL --> APU[snes/apu.c]
        RTL --> Cart[snes/cart.h]
    end

    GenC --> Reg[v2_regen.py]
    Reg --> GenC
```
Sources: `README.md:9-12`, `recompiler/v2/codegen.py:1-24`, `runner/src/common_rtl.c:1-54`, `tools/v2_regen.py:1-21`

---

## System Components and Code Mapping

To bridge natural language descriptions with the underlying codebase, the following diagram maps functional software layers to their concrete implementation modules and primary entry points.

Title: Component-to-Code Mapping Diagram
```mermaid
graph LR
    subgraph CLI ["CLI & Project Tools"]
        CLI_Py["snesrecomp_cli.py"]
        Regen["v2_regen.py"]
    end

    subgraph Compiler ["Recompiler Engine"]
        Dec["v2/decoder.py"]
        Gen["v2/codegen.py"]
        Emit["v2/emit_function.py"]
    end

    subgraph Runtime ["Execution Runtime"]
        RTLCore["common_rtl.c"]
        CpuInfra["common_cpu_infra.c"]
        State["CpuState Struct"]
    end

    CLI_Py --> Regen
    Regen --> Dec
    Dec --> Emit
    Emit --> Gen
    Gen --> RTLCore
    RTLCore --> CpuInfra
    CpuInfra --> State
```
Sources: `recompiler/v2/codegen.py:1-24`, `recompiler/v2/decoder.py:1-28`, `recompiler/v2/emit_function.py:1-18`, `runner/src/common_cpu_infra.c:1-50`, `runner/src/common_rtl.c:1-54`, `tools/v2_regen.py:1-21`

---

## Sub-Topics and Child Pages

### 1.1. Getting Started: Creating a Game Project
Setting up a new recompiled game project involves preparing project structures, verifying ROM hashes against known revisions, configuring bank splits, and establishing a CMake build lifecycle. The workflow utilizes project templates and automated setup scripts to bootstrap compilation targets.

For details, see [Getting Started: Creating a Game Project](#1.1).

Sources: `README.md:33-52`, `tests/v2/run_tests.py:21-76`

### 1.2. CLI and SDK Tooling
The `snesrecomp` ecosystem relies on command-line utilities (`snesrecomp_cli.py`, `build_cli.py`) to manage code generation, orchestrate local development hosts, package assets, and build release-ready distributions. It also handles SDK generation for downstream game repositories.

For details, see [CLI and SDK Tooling](#1.2).

Sources: `THIRD_PARTY_ATTRIBUTION.md:86-97`, `tests/v2/run_tests.py:21-76`

---

# Page: Getting Started: Creating a Game Project

# Getting Started: Creating a Game Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/GAME_PROJECT_SETUP.md](docs/GAME_PROJECT_SETUP.md)
- [runner/cmake/rom_identity.h.in](runner/cmake/rom_identity.h.in)
- [runner/runner.cmake](runner/runner.cmake)
- [runner/src/desktop/config.h](runner/src/desktop/config.h)
- [runner/src/desktop/host_clock.c](runner/src/desktop/host_clock.c)
- [runner/src/desktop/host_clock.h](runner/src/desktop/host_clock.h)
- [runner/src/desktop/host_main.c](runner/src/desktop/host_main.c)
- [runner/src/desktop/mmx23_host_main.inc](runner/src/desktop/mmx23_host_main.inc)
- [runner/src/desktop/mmx_config.c](runner/src/desktop/mmx_config.c)
- [runner/stage_if_missing.cmake](runner/stage_if_missing.cmake)
- [tests/host/host_clock_test.c](tests/host/host_clock_test.c)
- [tests/test_new_project.py](tests/test_new_project.py)
- [tests/test_rom_identity.py](tests/test_rom_identity.py)
- [tests/v2/test_host_clock.py](tests/v2/test_host_clock.py)
- [tools/new_project/README.md](tools/new_project/README.md)
- [tools/new_project/fetch_boxart.py](tools/new_project/fetch_boxart.py)
- [tools/new_project/fetch_metadata.py](tools/new_project/fetch_metadata.py)
- [tools/new_project/setup_project.sh](tools/new_project/setup_project.sh)
- [tools/new_project/templates/CMakeLists.txt.in](tools/new_project/templates/CMakeLists.txt.in)
- [tools/new_project/templates/README.md.in](tools/new_project/templates/README.md.in)
- [tools/new_project/templates/host_contract.c.in](tools/new_project/templates/host_contract.c.in)
- [tools/new_project/templates/main.c.in](tools/new_project/templates/main.c.in)
- [tools/new_project/templates/rom_identity.txt.in](tools/new_project/templates/rom_identity.txt.in)
- [tools/rom_identity.py](tools/rom_identity.py)

</details>



## Purpose and Scope

This page details the initialization, scaffolding, ROM identity verification, and CMake build flow for new SNES recompilation projects. It covers how `tools/new_project/setup_project.sh` instantiates a game repository from templates, how cartridge headers are verified via `tools/new_project/probe_rom.py`, how `rom_identity.txt` enforces strict build-time and runtime validation, and how projects integrate with the framework via `runner/runner.cmake` and CMake target definitions.

Sources: `[tools/new_project/setup_project.sh:1-141]()`, `[docs/GAME_PROJECT_SETUP.md:1-150]()`

---

## Project Scaffolding (`setup_project.sh`)

New game projects are bootstrapped using `tools/new_project/setup_project.sh` (or its PowerShell wrapper `setup_project.ps1`) `[tools/new_project/README.md:1-24]`. The script inspects a legally owned ROM image (`.sfc` / `.smc`), probes its cartridge header using `tools/new_project/probe_rom.py`, populates framework templates using `tools/new_project/fill_tokens.py`, and configures git submodules for `snesrecomp` and optional UI components `[tools/new_project/setup_project.sh:1-141]`, `[docs/GAME_PROJECT_SETUP.md:60-78]`.

### Scaffolding Execution Flow

```mermaid
graph TD
    A["User Input: ROM Path"] --> B["probe_rom.py"]
    B --> C["Extract Header & Compute SHA256/CRC32"]
    C --> D["setup_project.sh"]
    D --> E["fill_tokens.py"]
    E --> F["Templates (*.in)"]
    F --> G["Generated Project Tree"]
    G --> H["git submodule update --init"]
    H --> I["tools/regen.sh"]
    I --> J["CMake Configure & Build"]
    
    subgraph "Code Entity Space"
    B
    E
    D
    end
```
Sources: `[tools/new_project/setup_project.sh:1-141]`, `[tests/test_new_project.py:28-85]`, `[docs/GAME_PROJECT_SETUP.md:60-78]`

---

## ROM Identity Verification and Integrity Checks

Every project locks its compilation pipeline to an exact ROM version via `rom_identity.txt` `[tools/new_project/templates/CMakeLists.txt.in:47-51]`. The probe script `probe_rom.py` reads the SNES cartridge header (located at `0x7FC0` for LoROM or `0xFFC0` for HiROM) to extract the mapping mode, region, coprocessor type, checksum, complement, and reset vectors `[tests/test_new_project.py:28-85]`.

### Verification Pipeline

```mermaid
graph TD
    A["rom_identity.txt"] -->|snesrecomp_rom_identity| B["snesrecomp_rom_identity.h"]
    B --> C["src/main.c"]
    C --> D["DecodeRomIdentity() in host_main.c"]
    E["Runtime ROM File"] --> D
    D -->|Match SHA-256 & CRC32| F["Boot Game"]
    D -->|Mismatch| G["Fatal Error / Refusal"]

    subgraph "Code Entity Space"
    B
    C
    D
    end
```
Sources: `[runner/src/desktop/host_main.c:198-204]`, `[tools/new_project/templates/CMakeLists.txt.in:47-51]`, `[tests/test_new_project.py:143-157]`

The build script invokes `snesrecomp_rom_identity()` in `tools/new_project/templates/CMakeLists.txt.in` to generate `snesrecomp_rom_identity.h` [tools/new_project/templates/CMakeLists.txt.in:47-51](). At runtime, `DecodeRomIdentity()` inside `runner/src/desktop/host_main.c` validates the loaded binary against `expected_sha256_hex` and `expected_crc32_hex` declared in the `SnesDesktopHostGame` structure [runner/src/desktop/host_main.c:198-204](). If `checksum_valid` evaluates to false during probing, the scripter is warned that the image may be over-dumped or patched, preventing subtle divergence bugs `[tests/test_new_project.py:87-103]`, `[docs/GAME_PROJECT_SETUP.md:33-35]`.

Sources: `[runner/src/desktop/host_main.c:198-204]`, `[tests/test_new_project.py:87-157]`, `[docs/GAME_PROJECT_SETUP.md:33-35]`

---

## Repository Layout and Generated Templates

Scaffolding produces a structured directory layout separating build infrastructure, analysis inputs, and host-specific glue code `[tools/new_project/README.md:78-92]`.

| Path | Role / Content |
|---|---|
| `CMakeLists.txt` | Top-level CMake configuration linking runner, generated sources, and desktop host `[tools/new_project/README.md:80]` |
| `VERSION` | Release pin string used for lobby version matching `[tools/new_project/README.md:81]` |
| `recomp/` | Analysis configuration (`bank*.cfg`, `symbols.toml`) [tools/new_project/README.md:83] |
| `rom_identity.txt` | Cryptographic digests and identifiers (`game_id`) [tools/new_project/README.md:84] |
| `src/main.c` | Desktop host shim defining `SnesDesktopHostGame` descriptor `[tools/new_project/templates/main.c.in:45-59]` |
| `src/game_rtl.c` | Game-specific runtime frame loop and interrupt handlers `[docs/GAME_PROJECT_SETUP.md:87-99]` |
| `src/gen/` | Git-ignored directory containing ahead-of-time compiled C files `[tools/new_project/README.md:79]` |
| `snesrecomp/` | Framework submodule hosting runtime, recompiler core, and netplay libraries `[tools/new_project/README.md:91]` |

Sources: `[tools/new_project/README.md:78-92]`, `[tools/new_project/templates/main.c.in:45-59]`

---

## CMake Build Flow and Framework Integration

Game projects integrate with the framework by referencing `runner/runner.cmake` [runner/runner.cmake:1-7](). The top-level `CMakeLists.txt` instantiated from `tools/new_project/templates/CMakeLists.txt.in` defines the executable target, enables mod package management via `SNESRECOMP_ENABLE_MODS`, and links shared infrastructure libraries `[tools/new_project/templates/CMakeLists.txt.in:35-88]`.

Key CMake macros provided by the framework include:
- `snesrecomp_target_sdl(<target>)`: Configures SDL3 (with fallback to SDL2) and handles static/dynamic linkage and sysroot options `[runner/runner.cmake:51-135]`.
- `snesrecomp_target_desktop_host(<target>)`: Attaches the pre-boot launcher, configuration parsing (`config.ini`), window presentation, audio streaming, and save-state browsers `[tools/new_project/templates/CMakeLists.txt.in:95-101]`.
- `snesrecomp_target_generated_code(<target> <dir>)`: Links translated C translation units from `src/gen` `[tools/new_project/templates/CMakeLists.txt.in:61]`.

To prevent header shadowing issues (where case-insensitive filesystems on Windows or macOS confuse standard library headers like `<version>` with repository files such as `VERSION`), the framework guards include directories and rejects configurations that expose the repository root directly `[docs/GAME_PROJECT_SETUP.md:125-142]`.

Sources: `[runner/runner.cmake:1-135]`, `[tools/new_project/templates/CMakeLists.txt.in:1-111]`, `[docs/GAME_PROJECT_SETUP.md:125-142]`

---

# Page: CLI and SDK Tooling

# CLI and SDK Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-release.yml](.github/workflows/cli-release.yml)
- [.github/workflows/native-analyzer.yml](.github/workflows/native-analyzer.yml)
- [LICENSE](LICENSE)
- [docs/LOCAL_CODEGEN_SDK.md](docs/LOCAL_CODEGEN_SDK.md)
- [docs/ci/README.md](docs/ci/README.md)
- [host/snesrecomp_codegen_host.c](host/snesrecomp_codegen_host.c)
- [host/snesrecomp_codegen_host.h](host/snesrecomp_codegen_host.h)
- [recompiler-rs/.cargo/config.toml](recompiler-rs/.cargo/config.toml)
- [recompiler-rs/Cargo.toml](recompiler-rs/Cargo.toml)
- [runner/src/setup_host_dispatch.c](runner/src/setup_host_dispatch.c)
- [snesrecomp_cli.py](snesrecomp_cli.py)
- [tests/v2/test_cli_imports.py](tests/v2/test_cli_imports.py)
- [tests/v2/test_variant_mirror_naming.py](tests/v2/test_variant_mirror_naming.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/build_cli.py](tools/build_cli.py)
- [tools/ci/bundle_runtime_libs.sh](tools/ci/bundle_runtime_libs.sh)
- [tools/ci/record_pins.sh](tools/ci/record_pins.sh)
- [tools/ci/stage_setup_host.sh](tools/ci/stage_setup_host.sh)
- [tools/new_project/templates/package_release.sh.in](tools/new_project/templates/package_release.sh.in)
- [tools/new_project/templates/release.yml.in](tools/new_project/templates/release.yml.in)
- [tools/sdk_generate.py](tools/sdk_generate.py)
- [tools/sdk_progress.py](tools/sdk_progress.py)
- [tools/sdk_rom.py](tools/sdk_rom.py)
- [tools/smoke_cli_package.py](tools/smoke_cli_package.py)
- [tools/smoke_sdk_generate.py](tools/smoke_sdk_generate.py)

</details>



## Overview and Purpose

The `snesrecomp` toolkit provides a self-contained command-line interface and SDK layer designed to transform SNES ROMs into C source projects, verify ROM identities, coordinate headless code generation for UI wrappers, and package native binaries for distribution. 

The primary entry points are `snesrecomp_cli.py` (for direct user and tool interaction), `tools/build_cli.py` (for PyInstaller-based packaging), and `host/snesrecomp_codegen_host.c` (for embedded setup and rebuild workflows).

Sources: `snesrecomp_cli.py:1-41]`, `docs/LOCAL_CODEGEN_SDK.md:1-28]()`

---

## 1. The CLI Frontend (`snesrecomp_cli.py`)

`snesrecomp_cli.py` acts as the unified command-line entry point. It manages path resolution, inspects ROM boundaries, configures native/Python analyzer backends, and delegates commands such as `build`, `generate`, and `verify-rom`.

```mermaid
graph TD
    subgraph "CLI Entry"
        A["snesrecomp_cli.py"] -->|parse arguments| B["argparse"]
    end
    subgraph "Command Handlers"
        B -->|build| C["build_project()"]
        B -->|generate| D["sdk_generate.py:main()"]
        B -->|verify-rom| E["sdk_generate.py:verify_rom()"]
    end
    subgraph "Sub-systems"
        C --> F["read_rom()"]
        C --> G["resolve_analyzer()"]
        C --> H["v2_emit.py"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: CLI invocation and control flow routing inside `snesrecomp_cli.py`.*

Sources: `snesrecomp_cli.py:1-137]`, `docs/LOCAL_CODEGEN_SDK.md:1-55]()`

---

## 2. Headless SDK Contracts and JSONL Progress

The headless contract documented in `docs/LOCAL_CODEGEN_SDK.md` permits external runners, launchers (`recomp-ui`), and automated scripts to interact with `snesrecomp` without embedding UI dependencies.

### Command Structure and Exit Codes
- `verify-rom`: Validates ROM checksums against expected CRC32/SHA256 digests.
- `generate`: Regenerates C source trees (`src/gen`) into an existing project directory using bank configurations (`cfg-dir`).

Exit codes follow a strict contract:
- `0`: Success
- `1`: Runtime or code generation failure
- `2`: Usage or argument parsing error
- `3`: ROM verification or digest mismatch

### JSONL Progress Stream
When invoked with `--json-progress`, stdout streams line-delimited JSON events (`phase`, `rom`, `log`, `result`, `error`), allowing host GUIs to track progress percentages and phase transitions (`verify`, `emit`, `sync_funcs_h`, `done`). Human-readable logs are redirected to stderr.

Sources: `docs/LOCAL_CODEGEN_SDK.md:1-55]`, `tools/smoke_cli_package.py:72-107]()`

---

## 3. Self-Contained CLI Packaging (`build_cli.py`)

`tools/build_cli.py` automates the creation of a redistributable, single-directory CLI bundle using PyInstaller.

```mermaid
graph TD
    subgraph "Build Script"
        A["tools/build_cli.py"] -->|builds analyzer| B["build_native_analyzer.py"]
    end
    subgraph "PyInstaller Staging"
        A -->|invokes| C["PyInstaller"]
        C -->|embeds runner & recompiler| D["runner/"]
        C -->|embeds core modules| E["recompiler/"]
        C -->|embeds SDK scripts| F["tools/sdk_generate.py"]
        C -->|embeds compiled binary| G["snesrecomp-analyze"]
    end
    subgraph "Output Archive"
        C --> H["dist/snesrecomp-cli-<platform>.zip"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Build dependency graph and packaging layout in `tools/build_cli.py`.*

The build script compiles the native analyzer for the host platform, configures PyInstaller options (`--onedir`, `--console`), packages python source modules (`sdk_generate.py`, `sdk_progress.py`, `v2_emit.py`), embeds the `runner/` framework, and packages the result into a zipped archive under `dist/`.

Sources: `tools/build_cli.py:1-143]`, `tools/smoke_cli_package.py:1-112]()`

---

## 4. Local Codegen Host SDK (`host/snesrecomp_codegen_host.c`)

Games integrating `recomp-ui` include `host/snesrecomp_codegen_host.c` and `host/snesrecomp_codegen_host.h` to execute the full setup wizard loop (ROM selection $\rightarrow$ code generation $\rightarrow$ toolchain provisioning $\rightarrow$ CMake rebuild $\rightarrow$ process relaunch).

### Toolchain Provisioning
The codegen host automatically provisions the `cmake-clang-v1` toolchain package from `TechnicallyComputers/retcomm-toolchains`. It searches local environment variables (`RETCOMM_TOOLCHAIN_DIR`), embedded directories (`toolchain/`), and standard user caches (`%LOCALAPPDATA%\retcomm\toolchains` or `$XDG_DATA_HOME/retcomm/toolchains`) before falling back to manual downloads.

### Platform-Specific Rebuild Execution
- **Linux / macOS**: Executes an in-process `cmake --build` followed by an `exec` syscall to replace the running process with the newly compiled executable.
- **Windows**: Writes a deferred command script (`build/recomp_deferred_rebuild.cmd`) that waits for the parent process PID to terminate, triggers `cmake --build`, and launches the updated executable to circumvent file-locking constraints on active PE binaries.

Sources: `host/snesrecomp_codegen_host.c:1-170]`, `docs/LOCAL_CODEGEN_SDK.md:56-131]()`

---

## 5. Release CI and Setup Pack Packaging

Releases are structured as **setup packs**: archives containing the setup host executable (`-DSNESRECOMP_SETUP_HOST=ON`), launcher assets, runtime directories (`mods/`), and the source tree, explicitly excluding any ROM files or generated C output (`src/gen/`).

```mermaid
graph TD
    subgraph "CI Pipeline"
        A["release.yml.in"] -->|triggers| B["stage_setup_host.sh"]
    end
    subgraph "Staging Verification"
        B -->|checks cache| C["CMakeCache.txt"]
        B -->|enumerates sources| D["git ls-files"]
        B -->|copies assets| E["assets/ & mods/"]
        B -->|links shared libs| F["bundle_runtime_libs.sh"]
    end
    subgraph "Artifact"
        B --> G["dist/<zip-prefix>-<version>-<platform>.zip"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Setup pack staging workflow governed by `stage_setup_host.sh` and CI release actions.*

### Key Packaging Utilities
- `tools/ci/stage_setup_host.sh`: Validates that the build directory was configured with `SNESRECOMP_SETUP_HOST=ON`, rejects pre-existing generated source trees, collects tracked Git files, and bundles required runtime assets.
- `tools/ci/bundle_runtime_libs.sh`: Inspects PE import tables on Windows (via fallback Python structural parsing or `objdump`) or ELF/Mach-O dependencies to bundle dependent shared libraries next to the binary.
- `tools/new_project/templates/release.yml.in`: Orchestrates manual-trigger GitHub Actions workflows across multi-platform matrix runners (`ubuntu-24.04`, `windows-2022`, `macos-15`).

Sources: `tools/ci/stage_setup_host.sh:1-167]`, `tools/ci/bundle_runtime_libs.sh:1-166]`, `tools/new_project/templates/release.yml.in:1-173]`, `docs/ci/README.md:1-124]()`

---

# Page: The Recompiler

# The Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tools/v2_regen.py](tools/v2_regen.py)

</details>



## Purpose and Scope

The recompiler subsystem is responsible for statically translating SNES ROM binaries into C source code translation units. Building on the `v2` architecture, it parses bank configurations, decodes 65816 assembly streams while tracking processor register widths (`M` and `X`), constructs control flow graphs (CFGs), lowers instructions into intermediate representation (IR), and emits optimized C functions that mutate a shared `CpuState` structure [recompiler/v2/codegen.py:1-14, recompiler/v2/decoder.py:1-28, recompiler/v2/cfg_loader.py:1-40]. 

This page provides a high-level overview of the translation pipeline. For in-depth technical details, consult the child pages linked below.

```mermaid
graph TD
    subgraph "Ingest & Setup"
        A["RomLoad[snes65816.load_rom]"] --> B["BankCfg[v2.cfg_loader.load_bank_cfg]"]
    end
    subgraph "Pipeline"
        B --> C["Decoder[v2.decoder.decode_function]"]
        C --> D["CfgBuilder[v2.cfg.build_cfg]"]
        D --> E["Lowering[v2.lowering.lower]"]
        E --> F["Codegen[v2.codegen.emit_block]"]
        F --> G["BankEmit[v2.emit_bank.emit_bank]"]
    end
    subgraph "Output"
        G --> H["TranslationUnits[v2.translation_units.write_bank_translation_units]"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

Sources: [recompiler/v2/codegen.py:1-14](), [recompiler/v2/decoder.py:1-28](), [recompiler/v2/cfg_loader.py:1-40](), [recompiler/snes65816.py:100-107]()

---

## 2.1 Decoding, CFG and IR Lowering

The frontend of the translation pipeline ingests raw ROM bytes and converts them into structured representations. Unlike legacy `v1` architectures that treated register widths as linear scalars, the `v2` decoder relies on worklist-driven state tracking keyed by `DecodeKey(pc, m, x)` [recompiler/v2/decoder.py:1-18]. This ensures that control flow convergence paths with differing `M` or `X` widths correctly spawn distinct instruction streams rather than overwriting register states.

Following decoding, control flow graphs (`V2CFG`) are constructed from basic blocks, and instructions are lowered into typed IR blocks (`IRBlock`, `IROp`) [recompiler/v2/emit_function.py:32-53]. Width tracking ensures that immediate operands and register operations correctly reflect current CPU flags.

For details, see [Decoding, CFG and IR Lowering](#2.1).

Sources: [recompiler/v2/decoder.py:1-18](), [recompiler/v2/emit_function.py:32-53]()

---

## 2.2 C Code Emission

Once instructions are lowered into IR, the emission stage transforms them into valid C source files. The emission driver processes functions and banks, mapping IR operations directly to memory reads and writes against the `CpuState *cpu` pointer [recompiler/v2/codegen.py:1-14, recompiler/v2/emit_bank.py:1-17].

```mermaid
graph TD
    subgraph "Emission Pipeline"
        I["BankEntry[v2.emit_bank.BankEntry]"] --> J["EmitFunction[v2.emit_function.emit_function]"]
        J --> K["EmitOp[v2.codegen.emit_op]"]
        K --> L["CpuStateMutation[CpuState *cpu]"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

It manages translation unit sharding, link closure, and dispatches through table lookups, ensuring that generated code maintains strict compatibility with the runtime environment [tools/v2_regen.py:13-21].

For details, see [C Code Emission](#2.2).

Sources: [tools/v2_regen.py:13-21](), [recompiler/v2/codegen.py:1-14](), [recompiler/v2/emit_bank.py:1-17]()

---

## 2.3 Bank Configs, Analysis and Ingest Tools

ROM recompilation relies on configuration metadata and analysis tools to govern pipeline behavior. Bank configuration files (`.cfg`) specify function entry points, data regions, override flags, and forced interpreter boundaries (`force_lle`) [recompiler/v2/cfg_loader.py:57-93].

The analysis phase incorporates program profiling, CFG auditing, and cycle modeling (`snes_cycles`) to compute static instruction costs and dynamic runtime charges [recompiler/v2/emit_function.py:61-82]. Disassembly ingest tools bridge raw ROM analysis with structured project configurations.

For details, see [Bank Configs, Analysis and Ingest Tools](#2.3).

Sources: [recompiler/v2/cfg_loader.py:57-93](), [recompiler/v2/emit_function.py:61-82]()

---

## 2.4 Rust Analyzer (recompiler-rs)

In addition to the Python-based pipeline, the repository features a native high-performance analyzer crate (`recompiler-rs`). Located alongside the core tooling, it provides parallelized ROM parsing, instruction decoding (`rom.rs`, `decoder.rs`), and CFG construction (`cfg.rs`) implemented in Rust.

The `analyze` binary serves as a high-speed verification and program analysis counterpart to the Python pipeline, enabling rapid iteration on large-scale ROM structures and cross-validation of control-flow graphs.

For details, see [Rust Analyzer (recompiler-rs)](#2.4).

Sources: [tests/v2/run_tests.py:65-66]()

---

# Page: Decoding, CFG and IR Lowering

# Decoding, CFG and IR Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/v2/cfg.py](recompiler/v2/cfg.py)
- [recompiler/v2/emitter_helpers.py](recompiler/v2/emitter_helpers.py)
- [recompiler/v2/exit_mx_autoroute.py](recompiler/v2/exit_mx_autoroute.py)
- [recompiler/v2/ir.py](recompiler/v2/ir.py)
- [recompiler/v2/lowering.py](recompiler/v2/lowering.py)
- [recompiler/v2/widths.py](recompiler/v2/widths.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/test_emitter_mask_shape.py](tests/test_emitter_mask_shape.py)
- [tests/v2/test_cfg_mode_split_blocks.py](tests/v2/test_cfg_mode_split_blocks.py)
- [tests/v2/test_codegen_per_op_smoke.py](tests/v2/test_codegen_per_op_smoke.py)
- [tests/v2/test_decoder_cache.py](tests/v2/test_decoder_cache.py)
- [tests/v2/test_emit_bank_smoke.py](tests/v2/test_emit_bank_smoke.py)
- [tests/v2/test_emit_function_smoke.py](tests/v2/test_emit_function_smoke.py)
- [tests/v2/test_exit_mx_autoroute.py](tests/v2/test_exit_mx_autoroute.py)
- [tests/v2/test_lowering_coverage.py](tests/v2/test_lowering_coverage.py)
- [tests/v2/test_lowering_per_op_smoke.py](tests/v2/test_lowering_per_op_smoke.py)
- [tools/lint_codegen_widths.py](tools/lint_codegen_widths.py)

</details>



## Purpose and Scope
This page documents the first stages of the v2 static recompilation pipeline in `snesrecomp`: byte-level decoding of 65816 instructions (`decoder.py`), control flow graph construction with mode-splitting (`cfg.py`), intermediate representation definitions (`ir.py`), and instruction lowering with strict width tracking (`lowering.py`, `widths.py`).

Sources: `recompiler/v2/lowering.py:1-19`, `recompiler/v2/ir.py:1-25`, `tests/run_tests.py:1-13`

---

## 1. The v2 Decoder and `DecodeKey` / `(pc, m, x)` Variants

The 65816 CPU architecture changes instruction operand lengths and register semantics dynamically based on the accumulator/memory width flag ($M$) and the index register width flag ($X$) stored in the processor status register $P$. A static recompiler cannot determine these flags via linear sweeps because control flow branches and merges paths with differing $M$ and $X$ states.

The v2 decoder resolves this by tracking execution contexts using `DecodeKey` tuples containing the 24-bit program counter along with the active $M$ and $X$ flag states (`(pc, m, x)`). Functions are decoded per variant, ensuring that identical program counter addresses reached with different accumulator or index widths produce separate, type-correct CFG blocks.

```mermaid
graph TD
    subcode["Code Entity Space"]
    ROM["ROM Bytes"] -->|decode_function| Dec["v2.decoder.decode_function"]
    Dec -->|DecodeKey(pc,m,x)| Var["Variant Splitter"]
    Var -->|m_flag/x_flag| Insn["Insn Objects (snes65816.py)"]
    Insn -->|lower()| Lower["v2.lowering.lower"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `recompiler/v2/lowering.py:7-10`, `recompiler/v2/exit_mx_autoroute.py:31-54`, `tests/v2/test_emit_function_smoke.py:66-78`

---

## 2. Control Flow Graph Construction (`cfg.py`)

Control flow analysis groups decoded instructions into basic blocks. Unlike traditional static analysers, `cfg.py` and `exit_mx_autoroute.py` perform multi-variant routing to handle subroutines (`JSR`, `JSL`) and subroutine exits (`RTS`, `RTL`). 

* **Mode Splitting:** When two different code paths converge on a target PC with conflicting $M$ or $X$ flags, the CFG duplicates the target block's entry, emitting distinct labels (e.g., `L_800C_M1X1` and `L_800C_M0X0`) in the generated C output.
* **Exit Inference:** The module `exit_mx_autoroute.py` executes monotonic, bounded fixpoint analysis to infer function exit `(M, X)` states across non-leaf functions (including those containing internal `JSR`/`JSL` sequences), avoiding manual configuration hints for complex dispatchers.

```mermaid
graph TD
    subgraph "CFG Analysis and Routing"
        A["BankCfg Entries"] --> B["detect_and_route()"]
        B --> C["_decode_variant_exit()"]
        C --> D["analyze_function_exit_mx()"]
        D -->|Commit per-variant exit| E["BankCfg.exit_mx_at_per_variant"]
    end
```

Sources: `recompiler/v2/exit_mx_autoroute.py:31-64`, `tests/v2/test_exit_mx_autoroute.py:1-26`, `tests/v2/test_emit_function_smoke.py:66-79`

---

## 3. Intermediate Representation (`ir.py`)

Lowered instructions map onto a closed, typed set of intermediate representation operations (`IROp` subclasses). Unlike v1's string-manipulation approach, v2 represents register modifications, memory accesses, and flag updates as explicit IR nodes producing opaque `Value` handles.

### Core IR Data Structures

| Class / Enum | Role | Key Members / Subclasses |
| :--- | :--- | :--- |
| `Reg` | Symbolic CPU registers and flag slots | `A`, `B`, `X`, `Y`, `S`, `D`, `DB`, `PB`, `P`, `M`, `XF`, `E`, `N`, `V`, `ZF`, `C`, `I`, `DF` |
| `SegKind` | Addressing mode resolution types | `DIRECT`, `ABS_BANK`, `LONG`, `STACK`, `DP_INDIRECT`, `ABS_INDIRECT`, etc. |
| `SegRef` | Resolved memory reference | `kind`, `offset`, `bank`, `index` |
| `Value` | Opaque handle for IR-produced values | `vid` (integer unique within a function scope) |
| `IROp` | Base class for all IR operations | `Read`, `Write`, `ReadReg`, `WriteReg`, `ConstI`, `Alu`, `Shift`, `IncReg`, `IncMem`, `BitTest`, `CondBranch`, `Call`, `Return`, etc. |

Sources: `recompiler/v2/ir.py:32-219`, `tests/v2/test_lowering_per_op_smoke.py:7-12`

---

## 4. IR Lowering and Width Tracking (`lowering.py`, `widths.py`)

The lowering phase translates a decoded `Insn` into a sequence of `IROp` instances via `lower(insn, *, value_factory)` [recompiler/v2/lowering.py:12-13]. Addressing modes are resolved into `SegRef` descriptors [recompiler/v2/lowering.py:54-108], and operand widths are derived directly from the instruction's static entry flags `insn.m_flag` and `insn.x_flag` [recompiler/v2/lowering.py:7-10].

### Lowering Data Flow Pipeline

```mermaid
graph TD
    subgraph "Lowering Pipeline"
        I["Insn (from decoder)"] --> L["lowering.lower()"]
        L --> SF["_segref_for()"]
        L --> WF["_width_a() / _width_x()"]
        SF --> IR["List[IROp]"]
        WF --> IR
        IR --> CG["v2.codegen / widths.py Chokepoint"]
    end
```

### Width Enforcement and Chokepoints
To prevent width-mask regression bugs (such as unmasked accumulator reads or missing carry bits), all C code emission for width-dependent operations is strictly channeled through `widths.py`. A mechanical linter (`tools/lint_codegen_widths.py`) parses codegen modules and rejects any raw bitmasks (e.g., `& 0xFF`, `& 0xFFFF`) outside approved chokepoint files.

Sources: `recompiler/v2/lowering.py:1-136`, `recompiler/v2/ir.py:1-25`, `tools/lint_codegen_widths.py:1-80`, `tests/test_emitter_mask_shape.py:1-16`

---

# Page: C Code Emission

# C Code Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_triage/demo_lint_catches_regression.py](_triage/demo_lint_catches_regression.py)
- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [recompiler/v2/link_closure.py](recompiler/v2/link_closure.py)
- [recompiler/v2/program_emit.py](recompiler/v2/program_emit.py)
- [recompiler/v2/translation_units.py](recompiler/v2/translation_units.py)
- [tests/test_program_profile_roots.py](tests/test_program_profile_roots.py)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tests/v2/test_dispatcher_phk_per_jml.py](tests/v2/test_dispatcher_phk_per_jml.py)
- [tests/v2/test_link_closure.py](tests/v2/test_link_closure.py)
- [tests/v2/test_program_emit.py](tests/v2/test_program_emit.py)
- [tests/v2/test_rts_stack_dispatch.py](tests/v2/test_rts_stack_dispatch.py)
- [tests/v2/test_translation_units.py](tests/v2/test_translation_units.py)
- [tests/v2/test_v2_emit_lint.py](tests/v2/test_v2_emit_lint.py)
- [tools/check_link_closure.py](tools/check_link_closure.py)
- [tools/v2_emit.py](tools/v2_emit.py)
- [tools/v2_regen.py](tools/v2_regen.py)
- [tools/v2_sync_funcs_h.py](tools/v2_sync_funcs_h.py)

</details>



## Purpose and Scope
This document details the v2 C code emission pipeline in `snesrecomp`, which translates decoded 65816 SNES ROM instructions through intermediate representation (IR) into structured, stateless C source files. Unlike the legacy v1 recompiler (`recomp.py`) which utilized expression-string manipulation and per-function abstract register state, v2 codegen interacts directly with the `CpuState *cpu` runtime structure [recompiler/v2/codegen.py:1-13](). 

The scope covers per-function compilation (`emit_function.py`), bank-level batching (`emit_bank.py`), manifest-driven program materialization (`program_emit.py`), translation unit sharding (`translation_units.py`), and link closure validation (`link_closure.py`).

Sources: `recompiler/v2/codegen.py:1-24`, `recompiler/v2/emit_function.py:1-18`, `recompiler/v2/emit_bank.py:1-17`

---

## 1. Codegen and Function Emission Architecture
The code emission subsystem converts IR blocks into valid C statements. Every IR value (`Value(vid=N)`) lowers to a distinct C local variable (`_v<N>`), and instruction-level register mutations write directly to `cpu->A`, `cpu->X`, `cpu->Y`, `cpu->S`, and flags [recompiler/v2/codegen.py:11-16]().

### Per-Function Emission Pipeline (`emit_function.py`)
The per-function driver coordinates decoding, control flow graph construction, IR lowering, and block emission [recompiler/v2/emit_function.py:1-18](). Each function variant is indexed by its entry state `(pc, m, x)` to handle variable-length immediate arguments dictated by processor flags.

```mermaid
graph TD
    subgraph "Natural Language Space -> Code Entity Space: Function Pipeline"
    A["DecodeFunctionEntry"] --> B["v2.decoder.decode_function"]
    B --> C["v2.cfg.build_cfg"]
    C --> D["v2.lowering.lower"]
    D --> E["v2.codegen.emit_block"]
    E --> F["emit_function"]
    end
```
Sources: `recompiler/v2/emit_function.py:1-18`, `recompiler/v2/codegen.py:1-24`

### Bank-Level Emission (`emit_bank.py`)
`emit_bank()` iterates over collections of `BankEntry` objects defined in bank configuration files (`BankCfg`), emitting forward declarations for all entry variants (`Foo_M0X0`, `Foo_M1X1`, etc.) followed by their full C bodies [recompiler/v2/emit_bank.py:75-123]().

```mermaid
graph TD
    subgraph "Natural Language Space -> Code Entity Space: Bank Pipeline"
    G["BankCfgEntries"] --> H["emit_bank"]
    H --> I["ForwardDecls"]
    H --> J["emit_function"]
    J --> K["BankCSourceFile"]
    end
```
Sources: `recompiler/v2/emit_bank.py:75-123`, `recompiler/v2/emit_bank.py:38-74`

---

## 2. Program Emission and Manifest Materialization (`program_emit.py`)
`program_emit.py` manages manifest-driven, one-pass ahead-of-time (AOT) materialization [recompiler/v2/program_emit.py:1-7](). Guided by `ProgramManifest`, nodes classified for AOT emission are generated exactly once, while unproven or unreached nodes fall back to low-level emulation (LLE) slots via dispatch tables [recompiler/v2/program_emit.py:1-7]().

The utility coordinates cache validation using input digests and ensures deterministic output paths [tools/v2_emit.py:81-140]().

Sources: `recompiler/v2/program_emit.py:1-7`, `tools/v2_emit.py:81-140`

---

## 3. Translation Units and Sharding (`translation_units.py`)
Large ROM banks can produce monolithic C files that exceed standard compiler optimization thresholds or lead to excessive compilation times. `translation_units.py` parses generated bank output and partitions large banks into stable sub-files (`bankBB_partNN_v2.c`) while maintaining cross-function visibility and link integrity [tools/v2_regen.py:12-21]().

Sources: `recompiler/v2/translation_units.py:1-20`, `tools/v2_regen.py:12-21`

---

## 4. Link Closure and Dispatch Tables (`link_closure.py`)
To guarantee that generated code interfaces correctly with the runtime and other translation units, `link_closure.py` performs strict symbol verification [recompiler/v2/program_emit.py:39-41](). `assert_closed()` checks that every referenced target has a valid definition—either as an emitted AOT function variant or through fallback LLE dispatch tables (`dispatch_v2.c`).

Sources: `recompiler/v2/link_closure.py:1-30`, `tests/v2/test_link_closure.py:1-20`

---

# Page: Bank Configs, Analysis and Ingest Tools

# Bank Configs, Analysis and Ingest Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ANALYZER_GAPS_INVENTORY.md](docs/ANALYZER_GAPS_INVENTORY.md)
- [recompiler-rs/rust-toolchain.toml](recompiler-rs/rust-toolchain.toml)
- [recompiler/snes_cycles.py](recompiler/snes_cycles.py)
- [recompiler/v2/program_analysis.py](recompiler/v2/program_analysis.py)
- [runner/src/snes/snes_cycles.h](runner/src/snes/snes_cycles.h)
- [tests/test_snes_cycles.py](tests/test_snes_cycles.py)
- [tests/v2/test_analysis_tool.py](tests/v2/test_analysis_tool.py)
- [tests/v2/test_indexed_addressing_bank_carry.py](tests/v2/test_indexed_addressing_bank_carry.py)
- [tests/v2/test_ingest_dkc2_disasm.py](tests/v2/test_ingest_dkc2_disasm.py)
- [tests/v2/test_program_analysis.py](tests/v2/test_program_analysis.py)
- [tools/build_native_analyzer.py](tools/build_native_analyzer.py)
- [tools/cfg_apply_audit_fixes.py](tools/cfg_apply_audit_fixes.py)
- [tools/cfg_exclude_range_audit.py](tools/cfg_exclude_range_audit.py)
- [tools/cyc_watch/cyc_ring.c](tools/cyc_watch/cyc_ring.c)
- [tools/cyc_watch/cyc_ring.h](tools/cyc_watch/cyc_ring.h)
- [tools/cyc_watch/cyc_trace.c](tools/cyc_watch/cyc_trace.c)
- [tools/diag/cf_debt_asm_context.py](tools/diag/cf_debt_asm_context.py)
- [tools/diag/cf_debt_report.py](tools/diag/cf_debt_report.py)
- [tools/ingest_dkc2_disasm.py](tools/ingest_dkc2_disasm.py)
- [tools/ingest_zelda3_decomp.py](tools/ingest_zelda3_decomp.py)
- [tools/sneslib/commands/screenshot.py](tools/sneslib/commands/screenshot.py)
- [tools/v2_analyze.py](tools/v2_analyze.py)
- [tools/v2_compare_analysis.py](tools/v2_compare_analysis.py)

</details>



## Purpose and Scope

This page details the configuration systems, static program analysis tools, disassembly ingest pipelines, and cycle accounting models used by the `snesrecomp` compiler toolchain. These components bridge raw SNES ROM images and external assembly disassemblies into the structured, type-variant whole-program representation (`ProgramManifest`) consumed by the recompiler and native analyzer.

Sources: `tools/v2_analyze.py:1-8`, `recompiler/v2/program_analysis.py:1-12`, `recompiler/snes_cycles.py:1-20`

---

## 1. Bank Configurations and CFG Loaders

Bank configuration files (`bank<N>.cfg`) define the architectural boundaries of SNES ROM memory banks. They specify function entry points, explicit data regions (`exclude_range`), and indirect dispatch targets. 

* **`cfg_loader`**: Parses bank configuration files and exposes configuration structures to the decoder and analyzer pipelines.
* **`cfg_exclude_range_audit.py`**: Audits `exclude_range` directives by attempting to decode excluded spans as code; flags ranges that disassemble into clean instruction sequences as potential misclassifications (`CODE_LOOKING`).
* **`cfg_apply_audit_fixes.py`**: Automatically ingests warnings (`RECOMP_WARN`) generated during compilation and updates `cfg` files with missing function bounds (`end:`) or auto-generated stubs.

```mermaid
graph TD
    subgraph "Config Infrastructure"
        A["cfg_loader.py"] --> B["bank<N>.cfg Files"]
        C["cfg_exclude_range_audit.py"] -->| "Heuristic Decode" | B
        D["cfg_apply_audit_fixes.py"] -->| "Inject end: bounds" | B
    end

    Sources: "tools/cfg_apply_audit_fixes.py:1-35", "tools/cfg_exclude_range_audit.py:1-35"
```

Sources: `tools/cfg_apply_audit_fixes.py:1-37`, `tools/cfg_exclude_range_audit.py:1-32`

---

## 2. Whole-Program Analysis and Variant Manifests

The static analysis pipeline reduces transient function decode graphs into compact, deterministic metadata structures without emitting C source code. This is implemented primarily in `recompiler/v2/program_analysis.py` and driven by `tools/v2_analyze.py`.

### Key Components

* **`VariantKey`**: Identifies a unique function variant by its 24-bit program counter (`pc24`), accumulator/memory width flag (`m`), and index register width flag (`x`). Defined in `recompiler/v2/program_analysis.py:52-65`.
* **`ProgramAnalyzer`**: Recursively traverses code starting from entry roots, resolving direct and indirect calls into exact or dynamic demand edges (`DemandEdge`). Defined in `recompiler/v2/program_analysis.py:13-25`.
* **`ProgramManifest`**: Serializes the final state of the whole-program analysis, including node dispositions (`NodeDisposition`), exit modes, and variant graphs, into a stable JSON wire format. Defined in `recompiler/v2/program_analysis.py:99-115`.
* **`v2_analyze.py`**: Provides command-line drivers and bridges to the native Rust analyzer binary (`native_analyzer_path()`). Defined in `tools/v2_analyze.py:58-67`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace to CodeEntitySpace"
        NL_ROM["SNES ROM Image"] --> PY_DECODER["decoder.py:decode_function"]
        PY_DECODER --> PROG_ANALYZER["program_analysis.py:ProgramAnalyzer"]
        PROG_ANALYZER --> VARIANT_KEY["program_analysis.py:VariantKey"]
        VARIANT_KEY --> MANIFEST["program_analysis.py:ProgramManifest"]
        MANIFEST --> NATIVE_ANALYSER["v2_analyze.py:build_manifest_native"]
    end

    Sources: "tools/v2_analyze.py:58-147", "recompiler/v2/program_analysis.py:52-115"
```

Sources: `tools/v2_analyze.py:1-147`, `recompiler/v2/program_analysis.py:1-191`, `tests/v2/test_analysis_tool.py:1-68`

---

## 3. Disassembly Ingest Tools

To support complex game projects (such as *Donkey Kong Country 2* or *The Legend of Zelda: A Link to the Past*), ingest tools extract CFG structures, labels, data spans, and pointer-field dispatch contracts directly from community disassemblies and assembler symbols.

* **`tools/ingest_dkc2_disasm.py`**: Parses Asar/WLA assembly sources and symbol files (`.sym`) to recover global labels, exact data spans, pointer tables, and indirect dispatch routines (`ptrcall`, `ptrtail`). Defined in `tools/ingest_dkc2_disasm.py:1-137`.
* **`tools/ingest_zelda3_decomp.py`**: Performs an analogous function for Zelda 3 disassembly structures.

```mermaid
graph TD
    subgraph "Ingest Bridge"
        DISASM["Asar/WLA Assembly Files"] --> INGEST["ingest_dkc2_disasm.py"]
        SYMS["Symbol Files (.sym)"] --> INGEST
        INGEST --> DATA_REGIONS["collect_data_regions()"]
        INGEST --> DISPATCH_CONTRACTS["collect_indexed_pointer_field_contracts()"]
        DISPATCH_CONTRACTS --> CFG_GEN["emit_cfg()"]
    end

    Sources: "tools/ingest_dkc2_disasm.py:1-137", "tests/v2/test_ingest_dkc2_disasm.py:1-87"
```

Sources: `tools/ingest_dkc2_disasm.py:1-137`, `tests/v2/test_ingest_dkc2_disasm.py:1-85`

---

## 4. Authoritative Cycle Cost Model

The cycle model (`recompiler/snes_cycles.py`) serves as the single source of truth for execution timing, accounting for both 65816 CPU bus cycles and SNES master-clock memory region speeds.

### Two-Layer Architecture

1. **Layer 1 (CPU Cycles)**: Evaluates base opcode costs alongside conditional modifiers (accumulator/index width `m`/`x`, direct page low-byte offset `D.l`, index page crossing, branch taking, and emulation mode `e`). Defined in `recompiler/snes_cycles.py:27-43`.
2. **Layer 2 (Master-Clock Speed Map)**: Maps 24-bit physical addresses (`addr24`) to execution speeds:
   * **Fast (6 master clocks / 3.58 MHz)**: FastROM areas, PPU/APU/I/O registers (`$2000-$3FFF`, `$4200-$5FFF`). Defined in `recompiler/snes_cycles.py:84-127`.
   * **Slow (8 master clocks / 2.68 MHz)**: WRAM, LoROM slow ROM banks, expansion areas. Defined in `recompiler/snes_cycles.py:84-127`.
   * **XSlow (12 master clocks)**: Manual joypad and internal I/O registers (`$4000-$41FF`). Defined in `recompiler/snes_cycles.py:84-127`.

The Python module generates the C header `runner/src/snes/snes_cycles.h` via `--emit-c` to ensure runtime parity between the recompiler emitter and reference engines.

```mermaid
graph TD
    subgraph "Cycle Accounting"
        PY_MODEL["snes_cycles.py"] -->| "--emit-c" | C_HEADER["runner/src/snes/snes_cycles.h"]
        C_HEADER --> RUNTIME["SNES Runtime Execution"]
        PY_MODEL --> TEST_SUITE["tests/test_snes_cycles.py"]
    end

    Sources: "recompiler/snes_cycles.py:1-72", "runner/src/snes/snes_cycles.h:1-20", "tests/test_snes_cycles.py:1-25"
```

Sources: `recompiler/snes_cycles.py:1-137`, `runner/src/snes/snes_cycles.h:1-20`, `tests/test_snes_cycles.py:1-87`

---

# Page: Rust Analyzer (recompiler-rs)

# Rust Analyzer (recompiler-rs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler-rs/README.md](recompiler-rs/README.md)
- [recompiler-rs/rust-toolchain.toml](recompiler-rs/rust-toolchain.toml)
- [recompiler-rs/src/bin/analyze.rs](recompiler-rs/src/bin/analyze.rs)
- [recompiler-rs/src/cfg.rs](recompiler-rs/src/cfg.rs)
- [recompiler-rs/src/decoder.rs](recompiler-rs/src/decoder.rs)
- [recompiler-rs/src/insn.rs](recompiler-rs/src/insn.rs)
- [recompiler-rs/src/rom.rs](recompiler-rs/src/rom.rs)
- [recompiler/v2/program_analysis.py](recompiler/v2/program_analysis.py)
- [tests/v2/test_analysis_tool.py](tests/v2/test_analysis_tool.py)
- [tests/v2/test_cfg_loader.py](tests/v2/test_cfg_loader.py)
- [tests/v2/test_indirect_jsr_dispatch_continuation.py](tests/v2/test_indirect_jsr_dispatch_continuation.py)
- [tests/v2/test_inline_arg_detector.py](tests/v2/test_inline_arg_detector.py)
- [tests/v2/test_program_analysis.py](tests/v2/test_program_analysis.py)
- [tools/build_native_analyzer.py](tools/build_native_analyzer.py)
- [tools/v2_analyze.py](tools/v2_analyze.py)
- [tools/v2_compare_analysis.py](tools/v2_compare_analysis.py)

</details>



The `recompiler-rs` crate is a native Rust implementation of the whole-program analysis and 65816 instruction decoding pipeline. Its primary purpose is to mirror the functionality of the Python analysis engine (`tools/v2_analyze.py`, `program_analysis.py`, and `decoder.py`) with high performance while strictly preserving the JSON wire format for `ProgramManifest`. This allows both analysis engines to be validated interchangeably during the transition to native code generation.

Sources: `recompiler-rs/src/bin/analyze.rs:1-5]`, `tools/v2_analyze.py:1-8]()`

---

## Architecture and Python Pipeline Integration

The native analyzer executable (`snesrecomp-analyze` or `snesrecomp-analyze.exe`) is invoked by the Python wrapper script `tools/v2_analyze.py`. It reads a binary SNES ROM image and a directory of bank configuration files (`.cfg`), performs an LLE-first variant analysis across all reachable execution paths, and serializes a deterministic `ProgramManifest` JSON file.

```mermaid
graph TD
    subgraph "Python Pipeline Space"
        PythonDriver["tools/v2_analyze.py:build_manifest_native()"]
        ManifestConsumer["recompiler/v2/program_analysis.py:ProgramManifest"]
    end

    subgraph "Native Crate Space"
        BinaryEntry["recompiler-rs/src/bin/analyze.rs:main()"]
        RomSubsys["recompiler-rs/src/rom.rs:detect_rom_mapping()"]
        CfgSubsys["recompiler-rs/src/cfg.rs:load_bank_cfg()"]
        DecoderCore["recompiler-rs/src/decoder.rs:decode_function()"]
    end

    PythonDriver -->|"Subprocess CLI Args"| BinaryEntry
    BinaryEntry -->|"Loads ROM"| RomSubsys
    BinaryEntry -->|"Parses Configs"| CfgSubsys
    BinaryEntry -->|"Walks CFG"| DecoderCore
    DecoderCore -->|"Emits JSON"| PythonDriver
    PythonDriver -->|"Deserializes"| ManifestConsumer
```
*Figure 1: Bridge between Python harness code and native `recompiler-rs` structures.*

Sources: `tools/v2_analyze.py:68-147]`, `recompiler-rs/src/bin/analyze.rs:1-122]()`

---

## ROM Subsystem and Address Mapping (`rom.rs`)

The ROM module (`rom.rs`) handles ROM loading, copier header stripping, and address mapping across LoROM, HiROM, and extended mapping modes. Unlike the global state present in the Python pipeline, `recompiler-rs` threads configuration parameters and relocation structures explicitly.

### Key Types and Functions
- **`RomMapping`**: Enum representing `LoRom`, `HiRom`, and `Sdd1ExLoRom` layouts [recompiler-rs/src/rom.rs:11-17]().
- **`detect_rom_mapping()`**: Inspects header scores at `$7FC0` (LoROM) and `$FFC0` (HiROM) to determine the memory map [recompiler-rs/src/rom.rs:41-51]().
- **`RelocRegion`**: Represents a RAM-executed-from-ROM region mapping WRAM execution addresses to physical ROM bytes [recompiler-rs/src/rom.rs:128-146]().
- **`addr_to_rom_offset()`**: Resolves absolute or banked 24-bit addresses to physical file offsets, checking registered `RelocRegion` overlays first [recompiler-rs/src/rom.rs:172-183]().

Sources: `recompiler-rs/src/rom.rs:11-184]()`

---

## Bank Configuration Parser (`cfg.rs`)

The configuration module parses v1/v2 format bank configuration files (`bankXX.cfg`) into structured Rust types. It ignores legacy ABI directives (`sig:`, `ret_y:`, etc.) while strictly parsing executable boundaries, symbol names, data regions, and indirect dispatch authorization rules.

### Parsed Structures
- **`BankCfg`**: Container for a single bank's configuration directives [recompiler-rs/src/cfg.rs:104-128]().
- **`BankEntry`**: Represents a `func` declaration, tracking start PC, exclusive end PC, entry `M`/`X` widths, and exit overrides [recompiler-rs/src/cfg.rs:19-34]().
- **`IndirectDispatch`**: Directives authorizing static recovery of indirect `JMP`, `JML`, or `JSR` target lists (including pointer-sourced calls and jump tables) [recompiler-rs/src/cfg.rs:80-101]().
- **`RamRoutine`**: Defines runtime-generated routines resident in WRAM ($7E/$7F) recompiled via LLE by appending captured bytes to the ROM image [recompiler-rs/src/cfg.rs:71-75]().

Sources: `recompiler-rs/src/cfg.rs:19-128]()`

---

## 65816 Native Decoder (`decoder.rs`)

The decoder module executes a worklist-based control flow graph (CFG) walk starting from initial variant keys. Divergent processor state flags (`M` and `X`) at the same 24-bit program counter yield separate keyed graph nodes.

```mermaid
graph TD
    subgraph "Decoder Data Structures"
        Key["recompiler-rs/src/decoder.rs:DecodeKey"]
        InsnStruct["recompiler-rs/src/decoder.rs:DecodedInsn"]
        Graph["recompiler-rs/src/decoder.rs:FunctionDecodeGraph"]
    end

    subgraph "Analysis Logic"
        Worklist["Worklist Walk over (pc, m, x)"]
        WidthTracking["Width State Tracking (PHP/PLP stack)"]
        EdgeCollection["Successor & Demand Collection"]
    end

    Key --> Worklist
    Worklist --> WidthTracking
    WidthTracking --> InsnStruct
    InsnStruct --> EdgeCollection
    EdgeCollection --> Graph
```
*Figure 2: Data flow inside the native 65816 function decoder.*

### Core Decoder Constructs
- **`DecodeKey`**: Identifies a decoded instruction instance by its 24-bit program counter (`pc`), accumulator width flag (`m`), index width flag (`x`), and `PHP`/`PLP` LIFO stack history (`p_stack`) [recompiler-rs/src/decoder.rs:44-64]().
- **`FunctionDecodeGraph`**: Contains all decoded instructions (`DecodedInsn`) for a function entry point in insertion order, along with side-maps for suppressed calls, indirect mismatches, and structural boundaries [recompiler-rs/src/decoder.rs:128-150]().
- **`DecodeEnv`**: Immutable bundle of decode-affecting inputs threaded explicitly across calls to avoid global state [recompiler-rs/src/decoder.rs:202-210]().

Sources: `recompiler-rs/src/decoder.rs:44-150]`, `recompiler-rs/src/decoder.rs:202-210]()`

---

## Native Binary Analysis Driver (`analyze.rs`)

The binary executable entry point located at `recompiler-rs/src/bin/analyze.rs` coordinates the overall whole-program analysis pass.

### Execution Flow
1. Parses CLI arguments (`--rom`, `--cfg-dir`, `--manifest`, `--roots-file`, `--max-insns`, `--max-nodes`, etc.) [recompiler-rs/src/bin/analyze.rs:124-152]().
2. Loads the ROM image using `load_rom()` and detects the appropriate memory mapping [recompiler-rs/src/rom.rs:41-68]().
3. Parses bank configuration files and expands automatic vectors from the ROM vector table (`I_RESET`, `I_NMI`, `I_IRQ`) [recompiler-rs/src/bin/analyze.rs:177-202]().
4. Performs the whole-program analysis walk, generating `VariantKey` nodes and `DemandEdge` relations.
5. Serializes the final summary structures into the Python-compatible `ProgramManifest` JSON wire format [recompiler-rs/src/bin/analyze.rs:89-103]().

Sources: `recompiler-rs/src/bin/analyze.rs:31-103]`, `recompiler-rs/src/rom.rs:41-68]()`

---

# Page: Runtime (runner/)

# Runtime (runner/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/snes/dsp_regs.h](runner/src/snes/dsp_regs.h)
- [runner/src/snes/snes_regs.h](runner/src/snes/snes_regs.h)
- [runner/src/types.h](runner/src/types.h)
- [runner/src/util.c](runner/src/util.c)
- [runner/src/util.h](runner/src/util.h)

</details>



## Purpose and Scope

The `runner/` directory contains the complete runtime environment that hosts recompiled SNES code. It bridges the gap between statically translated C code and the host operating system by providing the core frame loop (`RtlRunFrame`), CPU execution infrastructure, an interpreter fallback bridge, and cycle-accurate or functional emulation of SNES hardware modules (PPU, APU, DMA, coprocessors). 

For details on specific subsystems, see the child sections below:
- [RTL Core and Frame Loop](#3.1)
- [CPU State and Execution Tiers](#3.2)
- [SNES Hardware Emulation](#3.3)
- [Save States, Rewind and Run-Ahead](#3.4)
- [Mods, Localization and Guarded Patches](#3.5)

```mermaid
graph TD
    subgraph "Host Layer"
        H["host_main.c"] -->|Calls| R["RtlRunFrame"]
    end
    subgraph "runner/ (Runtime)"
        R -->|Drives| C["common_rtl.c / common_cpu_infra.c"]
        C -->|Executes| AOT["Generated AOT Code"]
        C -->|Falls Back| INT["Interpreter / Interp Bridge"]
        C -->|Emulates Bus & HW| HW["runner/src/snes/"]
    end
    HW -->|PPU / DSP| OUT["Host Audio / Video Output"]

    style H fill:#fff,stroke:#000,stroke-width:1px
    style R fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style AOT fill:#fff,stroke:#000,stroke-width:1px
    style INT fill:#fff,stroke:#000,stroke-width:1px
    style HW fill:#fff,stroke:#000,stroke-width:1px
    style OUT fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/src/common_rtl.c:1-42](), [runner/src/common_cpu_infra.c:1-35]()

---

## 3.1 RTL Core and Frame Loop

The RTL (Runtime Library) core orchestrates game initialization via `SnesInit` [runner/src/common_cpu_infra.h:19-19] and manages the primary frame loop through `RtlRunFrame`. It handles game registration via `RtlRegisterGame` [runner/src/common_cpu_infra.h:111-144], tracks execution state, and coordinates audio buffer delivery to the host platform.

For a comprehensive breakdown of register dispatch, frame timing, and initialization hooks, see [RTL Core and Frame Loop](#3.1).

Sources: [runner/src/common_rtl.c:1-150](), [runner/src/common_cpu_infra.c:61-79]()

---

## 3.2 CPU State and Execution Tiers

Generated code interacts with the host through `CpuState`, which models the 65816 CPU registers, flags, and memory banks. The runtime utilizes a multi-tiered execution model consisting of statically recompiled (AOT) functions and an interpreter bridge (`interp_bridge.h`) that handles un-recompiled addresses or dynamic jumps via dispatch tables defined in `types.h` [runner/src/types.h:108-120].

For details on dispatch tables, tier-2 promotion tracking, and the AOT/interpreter bridge, see [CPU State and Execution Tiers](#3.2).

```mermaid
graph TD
    subgraph "Execution Tiers"
        PC["Guest PC / Jump Target"] -->|Lookup| DT["Dispatch Tables (types.h)"]
        DT -->|AOT Match| AOT["Recompiled C Function"]
        DT -->|Miss / Fallback| IB["Interp Bridge (interp_bridge.h)"]
        IB -->|Record Gap| T2["Tier-2 Capture Manifest"]
    end

    style PC fill:#fff,stroke:#000,stroke-width:1px
    style DT fill:#fff,stroke:#000,stroke-width:1px
    style AOT fill:#fff,stroke:#000,stroke-width:1px
    style IB fill:#fff,stroke:#000,stroke-width:1px
    style T2 fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/src/types.h:108-120](), [runner/src/common_cpu_infra.c:48-51]()

---

## 3.3 SNES Hardware Emulation

Hardware modules reside under `runner/src/snes/` and provide cycle-informed or functional emulation for the SNES peripheral set. This includes the system bus, PPU scanline renderer, APU/DSP audio engine, and various enhancement coprocessors.

For detailed documentation on specific hardware components, consult the following sub-topics:
- [System Bus, DMA and Timing](#3.3.1) — Core loop (`snes.c`), master clock, A/B bus, HDMA, and joypad auto-read.
- [PPU and Widescreen Rendering](#3.3.2) — Scanline rendering (`ppu.c`), priority buffers, widescreen margins, and shadow overlays (`ws_shadow.h`).
- [Audio: APU, DSP and MSU-1](#3.3.3) — SPC700 emulation (`apu.c`), DSP sound generation (`dsp.c`), and MSU-1 streaming.
- [Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)](#3.3.4) — Enhancement chip modules, HLE gating, and test harnesses.

Sources: [runner/src/common_rtl.c:17-27](), [runner/src/common_cpu_infra.h:19-26]()

---

## 3.4 Save States, Rewind and Run-Ahead

The runtime includes robust support for snapshot serialization, enabling instant save states, rollback netcode integration, and frame-rewinding rings. Run-ahead execution models leverage speculative frame advancement via `RtlSetSpeculativeFrame` to reduce input latency on supported hosts.

For serialization internals, rollback state management, and fiber integration, see [Save States, Rewind and Run-Ahead](#3.4).

Sources: [runner/src/common_rtl.c:38-46](), [runner/src/common_cpu_infra.h:109-145]()

---

## 3.5 Mods, Localization and Guarded Patches

When compiled with `SNESRECOMP_ENABLE_MODS`, the runtime supports `.snesmod` package ingestion, plugin execution, catalog validation, runtime text translation, and guarded patching mechanisms to safely inject custom game logic or assets without corrupting guest memory integrity.

For mod package structures, plugin APIs, and runtime translation hooks, see [Mods, Localization and Guarded Patches](#3.5).

Sources: [runner/src/common_rtl.c:28-30]()

---

# Page: RTL Core and Frame Loop

# RTL Core and Frame Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/execution_mode.c](runner/src/execution_mode.c)
- [runner/src/execution_mode.h](runner/src/execution_mode.h)

</details>



## Purpose and Scope
This page details the core runtime framework (`runner/`) responsible for hosting recompiled SNES code, managing the primary frame execution loop, coordinating guest-to-host APU synchronization, handling guest port observers, and registering game metadata. The runtime bridges the generated C functions with low-level hardware modules (PPU, APU/DSP, DMA, and memory buses).

Sources: `runner/src/common_rtl.h`, `runner/src/common_cpu_infra.h`

---

## Game Registration and Initialization

The recompiled runtime establishes its execution context through game registration (`RtlRegisterGame`) and initialization routines (`SnesInit`). The `RtlGameInfo` structure defines pointers to game-specific hooks (such as initialization, frame execution, PPU rendering, and enhanced rendering options) alongside serialization and session reset callbacks.

When a game boots, `SnesInit` instantiates the virtual machine state [runner/src/common_cpu_infra.h:19](), and `SnesEnterNativeMode` configures the initial 65816 CPU register layout corresponding to the ROM's reset vector state [runner/src/common_cpu_infra.c:87-95](). Concurrently, `RtlRegisterGame` binds the global `g_rtl_game_info` pointer, arms MSU-1 streaming support if requested, and registers an `atexit` hook to harvest tier-2 interpreter coverage manifests if analysis capture is active [runner/src/common_cpu_infra.c:61-79]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["SnesInit"] --> B["SnesEnterNativeMode"]
    B --> C["RtlRegisterGame"]
    C --> D["g_rtl_game_info"]
    C --> E["msu1_init"]
    C --> F["tier2_capture_set_default_enabled"]

    subgraph "Natural Language Space"
    L1["ROM Data Input"] --> L2["Initialize Virtual Machine"]
    L2 --> L3["Establish 65816 Native Mode Registers"]
    L3 --> L4["Register Game Metadata and Hooks"]
    end

    L1 -.-> A
    L2 -.-> A
    L3 -.-> B
    L4 -.-> C
```
*Figure 1: Game Registration and Initialization Sequence bridging natural language bootstrap semantics to code entities.*

Sources: `runner/src/common_cpu_infra.c:48-95`, `runner/src/common_cpu_infra.h:19-143`

---

## The Frame Loop and Timing Controls

The runtime drives execution cadence through frame-level scheduling hooks. While hosts invoke per-frame routines defined in `RtlGameInfo` [runner/src/common_cpu_infra.h:111-118](), the core runtime manages frame periods via `RtlEnableExtendedFrameTiming` and `RtlLastFramePeriods` [runner/src/common_rtl.h:60-62](). 

During active gameplay, netplay and run-ahead systems control the audio pipeline using `rtl_netplay_locks_audio()` [runner/src/common_rtl.c:122-145](). This function prevents wall-clock APU catch-up fallbacks from artificially distorting time when frames are rewound, replayed, or synchronized across network barriers.

```mermaid
graph TD
    subcode["Code Entity Space"]
    SF["RtlRunFrame"] --> ET["RtlEnableExtendedFrameTiming"]
    ET --> LP["RtlLastFramePeriods"]
    SF --> LK["rtl_netplay_locks_audio"]
    LK --> RC["snes_runahead_active / snes_netplay_active"]

    subgraph "Natural Language Space"
    N1["Host Frame Tick"] --> N2["Check Extended Timing"]
    N2 --> N3["Validate Netplay / Run-ahead Locks"]
    N3 --> N4["Advance Frame Simulation"]
    end

    N1 -.-> SF
    N2 -.-> ET
    N3 -.-> LK
    N4 -.-> RC
```
*Figure 2: Frame execution and synchronization gating pipeline.*

Sources: `runner/src/common_rtl.h:60-63`, `runner/src/common_rtl.c:122-145`

---

## Register Dispatch and APU Port Observers

Guest-to-APU communication occurs across ports `$2140`–`$217F`. The runtime provides observer registration functions (`RtlAddApuPortObserver`, `RtlAddApuPortReadObserver`) allowing trusted host modules—such as sound replacement systems and telemetry—to inspect or intercept CPU-side port transactions before they reach the sound coprocessor [runner/src/common_rtl.c:55-112]().

To prevent APU synchronization drift caused by heavy graphics decompression loops (which hammer hardware registers like `$2118` or `$2122`), APU pacing relies strictly on `g_apu_pace_cycles_estimate` rather than general master cycle counts [runner/src/common_rtl.c:168-176](). 

Execution policies are managed dynamically via `snesrecomp_execution_mode`, which resolves fallback policies, optimization counts, and force-floor overrides (`SNESRECOMP_FORCE_FLOOR`) [runner/src/execution_mode.c:89-153]().

Sources: `runner/src/common_rtl.c:55-176`, `runner/src/execution_mode.c:89-153`, `runner/src/execution_mode.h:28-125`

---

## Snapshots, Save States and Rewind Hooking

State serialization relies on hooks embedded within `RtlGameInfo` [runner/src/common_cpu_infra.h:111-136](). 
* `state_save_extra`: Streams game-specific binary chunks appended after core save-state blobs.
* `state_load_extra`: Restores extra chunks when compatible format versions are detected.
* `on_state_loaded`: Executes post-load reconciliation routines, enabling host components (such as task fibers in recompiled titles) to realign their internal state with the restored guest machine.
* `session_reset`: Clears process-lifetime LLE and execution gates during lobby rematches prior to calling `SnesInit`.

Sources: `runner/src/common_cpu_infra.h:111-136`

---

# Page: CPU State and Execution Tiers

# CPU State and Execution Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [docs/DKC2_BRANCH_MERGE_ACCEPTANCE.md](docs/DKC2_BRANCH_MERGE_ACCEPTANCE.md)
- [docs/LLE_FIRST_ANALYSIS.md](docs/LLE_FIRST_ANALYSIS.md)
- [docs/MULTI_TIER.md](docs/MULTI_TIER.md)
- [runner/src/apu_frame_clock.h](runner/src/apu_frame_clock.h)
- [runner/src/cpu_state.c](runner/src/cpu_state.c)
- [runner/src/cpu_state.h](runner/src/cpu_state.h)
- [runner/src/snes/cpu.c](runner/src/snes/cpu.c)
- [runner/src/snes/cpu.h](runner/src/snes/cpu.h)
- [runner/src/snes/interp816.c](runner/src/snes/interp816.c)
- [runner/src/snes/interp816.h](runner/src/snes/interp816.h)
- [runner/src/snes/interp_bridge.c](runner/src/snes/interp_bridge.c)
- [runner/src/snes/interp_bridge.h](runner/src/snes/interp_bridge.h)
- [runner/src/snes/tier2_capture.c](runner/src/snes/tier2_capture.c)
- [runner/src/snes/tier2_capture.h](runner/src/snes/tier2_capture.h)
- [tests/interp816/bridge_test.c](tests/interp816/bridge_test.c)
- [tests/interp816/interp816_test.c](tests/interp816/interp816_test.c)
- [tests/interp816/run.ps1](tests/interp816/run.ps1)
- [tests/interp816/run.sh](tests/interp816/run.sh)
- [tests/interp816/tier2_capture_test.c](tests/interp816/tier2_capture_test.c)
- [tests/runtime_dispatch/apu_port_guest_time_test.c](tests/runtime_dispatch/apu_port_guest_time_test.c)
- [tests/runtime_dispatch/run.ps1](tests/runtime_dispatch/run.ps1)
- [tools/tier2_ingest.py](tools/tier2_ingest.py)

</details>



## Purpose and Scope
This page documents the runtime architecture of execution tiers and register storage in `snesrecomp`. It covers the mutable `CpuState` structure [runner/src/cpu_state.h:85-153](), the dual-tier execution model combining ahead-of-time (AOT) compiled C functions with the `interp816` interpreter floor [docs/MULTI_TIER.md:118-126](), the AOT/interpreter bridge (`interp_bridge`) [runner/src/snes/interp_bridge.h:2-27](), and the coverage capture loop that feeds runtime discoveries back into static analysis [tools/tier2_ingest.py:3-17]().

---

## 1. The Runtime `CpuState` Container

The execution context of the 65816 guest processor is maintained in a single mutable C structure named `CpuState` [runner/src/cpu_state.h:4-10](). Unlike v1 recompiler architectures that used per-function local variables and decode-time width metadata, v2 recompiled code accepts a pointer to this global state container (`CpuState *cpu`) as its sole parameter [runner/src/cpu_state.h:6-9]().

### Register and Flag Storage
The structure packs all architectural registers, stack pointers, direct page registers, program banks, data banks, and flag bit mirrors:

```c
typedef struct CpuState {
    uint16 A;
    uint16 X;
    uint16 Y;
    uint16 S;
    uint16 D;
    uint8  DB;
    uint8  PB;
    uint8  host_return_valid;
    uint8  P;
    uint8  m_flag;
    uint8  x_flag;
    uint8  emulation;
    uint8  _flag_N;
    uint8  _flag_V;
    uint8  _flag_Z;
    uint8  _flag_C;
    uint8  _flag_I;
    uint8  _flag_D;
    uint8  open_bus;
    uint8* ram;
    // ...
} CpuState;
```
*(See `[runner/src/cpu_state.h:85-153]()` for the complete structure definition.)*

- **Accumulator and Index Registers (`A`, `X`, `Y`)**: Stored as 16-bit values. Their semantic width is governed by the `m_flag` and `x_flag` mirrors during recompiled operations [runner/src/cpu_state.h:85-101]().
- **Flag Mirrors (`m_flag`, `x_flag`, `_flag_N`, etc.)**: Maintained as individual byte fields to eliminate the overhead of bitmasking status register `P` on every memory access or arithmetic flag update [runner/src/cpu_state.h:128-147]().
- **Host Return Frame ABI (`host_return_valid`)**: Tracks whether the current function was entered via a direct generated C call (`JSR`/`JSL`) or via interpreter dispatch/trampolines [runner/src/cpu_state.h:110-125]().

### Memory Addressing & Aliasing
Address routing helpers resolve memory transactions against the flat system RAM map (`g_ram`), SRAM, and hardware registers [runner/src/cpu_state.c:4-28](). The `cpu_wram_offset` helper maps WRAM mirrors deterministically:

```c
static inline int32_t cpu_wram_offset(uint8 bank, uint16 addr) {
    if (bank == 0x7E) return (int32_t)addr;
    if (bank == 0x7F) return 0x10000 + (int32_t)addr;
    if (addr < 0x2000 &&
        (bank <= 0x3F || (bank >= 0x80 && bank <= 0xBF))) {
        return (int32_t)addr;
    }
    return -1;
}
```
*(See `[runner/src/cpu_state.h:40-48]()`)*

Sources: [runner/src/cpu_state.h:1-153](), [runner/src/cpu_state.c:1-50]()

---

## Diagram: CPU State and Memory Routing

```mermaid
graph TD
    subgraph "Code Entity Space"
      CS[CpuState]
      WR[cpu_wram_offset]
      WR8[cpu_write8 / cpu_write16]
      RD8[cpu_read8 / cpu_read16]
      RAM[g_ram / g_sram / MMIO]
    end

    CS -->|"Passes pointer"| WR
    WR -->|"Resolves offset"| WR8
    WR -->|"Resolves offset"| RD8
    WR8 -->|"Routes via HLE bus"| RAM
    RD8 -->|"Reads via HLE bus"| RAM

    subgraph "Natural Language Space"
      A["Global Container"]
      B["Address Aliasing"]
      C["Hardware Bus Router"]
    end
```
Sources: [runner/src/cpu_state.h:40-48](), [runner/src/cpu_state.c:4-28]()

---

## 2. Execution Tiers and Dispatch

`snesrecomp` implements a multi-tier runtime architecture [docs/MULTI_TIER.md:118-126]():

```
Tier 1: Ahead-of-Time (AOT) Compiled C Code (Primary execution path)
Tier 2: LakeSnes Interpreter Floor (interp816 / interp_bridge fallback)
```

### Dispatch Conventions
- **No Live Host PC**: Recompiled C functions execute directly as native code blocks. The guest program counter (`PC`) is maintained implicitly by the call stack and explicit control-flow jumps.
- **Option-1 Stack Frame ABI**: When recompiled functions call each other via direct `JSR`/`JSL` emission, they push return contexts onto `cpu->S` and record entry frames. If control flow encounters an uncompiled target or an indirect jump table miss, execution falls back to Tier 2 via the bridge [runner/src/snes/interp_bridge.h:2-27]().

Sources: [docs/MULTI_TIER.md:1-135](), [runner/src/snes/interp_bridge.h:1-33]()

---

## 3. The AOT/Interpreter Bridge (`interp_bridge`)

When execution reaches an address without an AOT variant, or when processing an unresolvable indirect control transfer, control crosses the AOT/interpreter bridge (`interp_bridge.c`) [runner/src/snes/interp_bridge.h:1-33]().

### Key Bridge Mechanics
1. **Unified Memory Bus**: The interpreter uses the same High-Level Emulation (HLE) bus as recompiled code (`cpu_read8`, `cpu_write8`), ensuring that WRAM, MMIO, and SRAM see identical states [runner/src/cpu_state.c:4-28]().
2. **APU Guest-Time Anchoring**: To prevent audio desynchronization and "chugging" from per-opcode mutex locking, APU catch-up cycles are batched locally and flushed periodically or upon APU port accesses [runner/src/snes/interp_bridge.c:41-118]().
3. **Re-entry Bounces**: If interpreted code executes a `JSR`/`JSL` into a guest address that *does* have a compiled AOT body, the bridge bounces back to Tier 1 via `cpu_dispatch_pc`, resuming interpreter execution upon return [runner/src/snes/interp_bridge.h:8-16]().

Sources: [runner/src/snes/interp_bridge.c:1-145](), [runner/src/snes/interp_bridge.h:1-132]()

---

## Diagram: Bridge and Execution Tier Dataflow

```mermaid
graph TD
    subgraph "Code Entity Space"
      T1[AOT Native Function] -->|Indirect Jump / Miss| TRAP[dispatch_oob / Trap Site]
      TRAP --> BRG[interp_bridge_run]
      BRG --> I816[interp816 Core]
      I816 -->|JSR to Compiled Target| BOUNCE[cpu_dispatch_pc]
      BOUNCE --> T1
      BRG -->|Bus Access| BUS[cpu_read8 / cpu_write8]
      BUS --> HW[SNES Hardware / RAM]
    end

    subgraph "Natural Language Space"
      X["Compiled Tier 1"]
      Y["Interpreter Tier 2 Fallback"]
      Z["Unified Memory Router"]
    end
```
Sources: [runner/src/snes/interp_bridge.h:1-66](), [runner/src/snes/interp_bridge.c:1-145]()

---

## 4. The `interp816` Interpreter Floor

The interpreter tier [runner/src/snes/interp816.c:1-13] is adapted from **LakeSnes** (MIT license) [runner/src/snes/interp816.c:3-6](). 

### Architecture and Shims
- **Callback Memory Bus**: The interpreter communicates with memory via function pointers (`Interp816ReadHandler` and `Interp816WriteHandler`) rather than hardcoded RAM pointers [runner/src/snes/interp816.c:66-72]().
- **State Initialization**: `interp816_init` allocates and configures the interpreter context, while `interp816_reset` sets up registers and vector pointers [runner/src/snes/interp816.c:74-111]().
- **Execution Tracking**: Global counters track interpreter instructions and cycles executed, assisting in coverage analysis [runner/src/snes/interp816.c:151-154]().

Sources: [runner/src/snes/interp816.c:1-179](), [runner/src/snes/interp816.h:1-50]()

---

## 5. Tier 2 Capture, Manifests, and Feedback Loop

Runtime execution paths that fall back to the interpreter are recorded by the tier capture system (`tier2_capture.c`) and serialized into coverage manifests [tools/tier2_ingest.py:3-16]().

### Manifest-Driven Ingest Workflow
1. **Execution Logging**: When running under Tier 2, hit counts and bail counts for uncompiled targets are collected [tools/tier2_ingest.py:137-146]().
2. **Manifest Output**: Upon exit, the runner emits a coverage JSON manifest (default `build/tier2_coverage.json`) [tools/tier2_ingest.py:6-7]().
3. **Audit and Ingest**: The `tools/tier2_ingest.py` utility audits this manifest [tools/tier2_ingest.py:3-4]():
   - **Boundary Discoveries**: Clean returns with no bail hits are identified as coverage gaps and proposed as candidate `func` boundaries [tools/tier2_ingest.py:21-25]().
   - **Investigation Leads**: Bailed executions (e.g., corruption or invalid indirect targets) are flagged as bug leads [tools/tier2_ingest.py:36-39]().
4. **Static Closure**: Human operators review the proposed boundaries and ingest them into configuration files (`recomp/bankXX.cfg`), closing the loop back to static AOT generation [docs/MULTI_TIER.md:123-126]().

Sources: [tools/tier2_ingest.py:1-158](), [docs/MULTI_TIER.md:1-135](), [runner/src/snes/tier2_capture.h:1-23]()

---

# Page: SNES Hardware Emulation

# SNES Hardware Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/snes/dma.c](runner/src/snes/dma.c)
- [runner/src/snes/dma.h](runner/src/snes/dma.h)
- [runner/src/snes/snes.c](runner/src/snes/snes.c)
- [runner/src/snes/snes.h](runner/src/snes/snes.h)
- [tests/dma/hdma_timing_test.c](tests/dma/hdma_timing_test.c)

</details>



## Purpose and Scope

This page provides a high-level overview of the emulated SNES hardware modules implemented under `runner/src/snes`. The runtime hosts recompiled ROM binaries by supplying a fully synchronized hardware environment comprising the system bus, processor states, PPU, APU, and various coprocessors. 

As a parent page, this document outlines how these hardware modules interact within the central execution loop. Detailed technical breakdowns for individual subsystems are delegated to dedicated child pages:
- **System Bus, DMA, and Timing**: See [#3.3.1]()
- **PPU and Widescreen Rendering**: See [#3.3.2]()
- **Audio: APU, DSP, and MSU-1**: See [#3.3.3]()
- **Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)**: See [#3.3.4]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SNES Core Container"] --> B["System Bus and DMA"]
        A --> C["Picture Processing Unit PPU"]
        A --> D["Audio Processing Unit APU"]
        A --> E["Cartridge and Coprocessors"]
    end
    subgraph "Code Entity Space"
        F["struct Snes<br>runner/src/snes/snes.h:20-107"] --> G["struct Dma<br>runner/src/snes/dma.h:41-57"]
        F --> H["struct Ppu<br>runner/src/snes/snes.h:23"]
        F --> I["struct Apu<br>runner/src/snes/snes.h:22"]
        F --> J["struct Cart<br>runner/src/snes/snes.h:25"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: `runner/src/snes/snes.h:20-107`, `runner/src/snes/dma.h:41-57`

---

## Subsystem Architecture Overview

The core state of the emulated machine is aggregated inside `struct Snes`, defined in `runner/src/snes/snes.h:20-107`. Initialization of the container allocates memory for RAM, registers, and sub-modules via `snes_init()` [runner/src/snes/snes.c:71-83]. Reset paths propagate configuration defaults down to individual components through functions like `snes_reset()` [runner/src/snes/snes.c:167-185].

```mermaid
graph TD
    subgraph "Execution Flow"
        K["snes_init<br>runner/src/snes/snes.c:71"] --> L["cpu_init<br>runner/src/snes/snes.c:75"]
        K --> M["apu_init<br>runner/src/snes/snes.c:76"]
        K --> N["dma_init<br>runner/src/snes/snes.c:77"]
        K --> O["ppu_init<br>runner/src/snes/snes.c:78"]
        K --> P["cart_init<br>runner/src/snes/snes.c:79"]
    end
```
Sources: `runner/src/snes/snes.c:71-83`

---

## 3.3.1 System Bus, DMA and Timing

The system bus routing layer manages memory maps, A/B bus transactions, register dispatching, and hardware timers. Raster beam tracking coordinates horizontal (`hPos`) and vertical (`vPos`) scanline positions to fire interrupts through `snes_next_irq_master()` [runner/src/snes/snes.c:29-52]. Direct Memory Access (DMA) and High-Speed DMA (HDMA) channels are handled by `struct Dma` [runner/src/snes/dma.h:41-57] with execution logic residing in `dma.c` [runner/src/snes/dma.c:49-238].

For detailed information on scanline timing, automatic joypad reads, and cart mapping, see [#3.3.1]().

Sources: `runner/src/snes/snes.c:29-52`, `runner/src/snes/snes.h:20-107`, `runner/src/snes/dma.c:49-238`, `runner/src/snes/dma.h:41-57`

---

## 3.3.2 PPU and Widescreen Rendering

The Picture Processing Unit (PPU) is responsible for rendering backgrounds, sprites, and priority buffers. The runner integrates custom widescreen extension handling, margin configurations, shadow masks (`ws_shadow`), and overlay captures alongside legacy rendering paths.

For detailed information on the scanline renderer and widescreen margin implementation, see [#3.3.2]().

Sources: `runner/src/snes/snes.h:20-107`

---

## 3.3.3 Audio: APU, DSP and MSU-1

Audio emulation coordinates the Audio Processing Unit (`apu.c`), the digital signal processor (`dsp.c`), and streaming expansion hardware such as MSU-1 and MOD audio modules. Audio tracing, state shadowing, and timing synchronization keep sample generation aligned with the main CPU execution clock.

For detailed information on audio streaming and synchronization mechanics, see [#3.3.3]().

Sources: `runner/src/snes/snes.h:20-107`

---

## 3.3.4 Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)

Specialized cartridge enhancement chips are encapsulated in modular emulation units. These modules provide High-Level Emulation (HLE) implementations or cycle-approximate routines gated via build options and test harnesses, including S-DD1 decompression support [runner/src/snes/snes.c:17] and memory mapping extensions.

For detailed information on coprocessor integration and testing gates, see [#3.3.4]().

Sources: `runner/src/snes/snes.c:17`, `runner/src/snes/snes.h:20-107`

---

# Page: System Bus, DMA and Timing

# System Bus, DMA and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [THIRD_PARTY_ATTRIBUTION.md](THIRD_PARTY_ATTRIBUTION.md)
- [runner/src/keybinds.c](runner/src/keybinds.c)
- [runner/src/keybinds.h](runner/src/keybinds.h)
- [runner/src/snes/cart.c](runner/src/snes/cart.c)
- [runner/src/snes/cart.h](runner/src/snes/cart.h)
- [runner/src/snes/dma.c](runner/src/snes/dma.c)
- [runner/src/snes/dma.h](runner/src/snes/dma.h)
- [runner/src/snes/joypad.c](runner/src/snes/joypad.c)
- [runner/src/snes/joypad.h](runner/src/snes/joypad.h)
- [runner/src/snes/sdd1.c](runner/src/snes/sdd1.c)
- [runner/src/snes/sdd1.h](runner/src/snes/sdd1.h)
- [runner/src/snes/snes.c](runner/src/snes/snes.c)
- [runner/src/snes/snes.h](runner/src/snes/snes.h)
- [runner/src/snes/snes_other.c](runner/src/snes/snes_other.c)
- [tests/dma/hdma_timing_test.c](tests/dma/hdma_timing_test.c)
- [tests/joypad/auto_joypad_test.c](tests/joypad/auto_joypad_test.c)
- [tests/joypad/keybinds_runner_layout_test.c](tests/joypad/keybinds_runner_layout_test.c)
- [tests/run_c_tests.sh](tests/run_c_tests.sh)

</details>



## Purpose and Scope

This page details the core hardware emulation modules responsible for memory routing, master timing, raster beam positioning, DMA/HDMA transfers, joypad auto-reading, and cartridge mapping within the `snesrecomp` C runtime (`runner/src/snes/`). These systems coordinate the interaction between the recompiled 65816 CPU code, peripheral hardware registers, and memory-mapped storage.

---

## 1. System Bus Architecture & Address Space (A/B Bus)

The SNES memory architecture is split into two primary buses:
- **A-Bus (CPU Bus):** A 24-bit address bus ($00:0000$ to $FF:FFFF$) used by the CPU for general instruction fetch, WRAM access, and cartridge ROM/SRAM mapping.
- **B-Bus (PPU/APU/Register Bus):** An 8-bit secondary bus dedicated to hardware control registers, mapped within banks $00\text{--}3F$ and $80\text{--}BF$ at addresses $2100\text{--}21FF$ (PPU), $4000\text{--}42FF$ (CPU support registers and controllers), and $4300\text{--}43FF$ (DMA control).

Bus routing and dispatch functions are implemented across `snes.c` and `cart.c`, exposing unified read/write primitives for the runner [runner/src/snes/snes.h:113-116]().

```mermaid
graph TD
    CPUCore["CPU Execution (Generated C / interp816)"] -->|24-bit A-Bus Access| BusRouter["snes_read() / snes_write()"]
    BusRouter -->|WRAM $7E-$7F| WRAM["Snes->ram (128KB)"]
    BusRouter -->|Cartridge Banks| CartMap["cart_read() / cart_write()"]
    BusRouter -->|B-Bus Regs $2100-$21FF| BBus["snes_readBBus() / snes_writeBBus()"]
    BBus -->|PPU Registers| PPUMod["ppu.c"]
    BBus -->|APU Ports| APUMod["apu.c"]
    BBus -->|DMA Registers| DMAMod["dma.c"]
```

Sources: [runner/src/snes/snes.h:113-116](), [runner/src/snes/snes.c:54-55]()

---

## 2. Master Clock and Beam Tracking (Timing & Raster Engine)

Timing is anchored to the SNES master clock and raster beam position. The runtime tracks horizontal position (`hPos`) and vertical position (`vPos`) inside the `Snes` struct [runner/src/snes/snes.h:43-44](). 

- **Scanline Metrics:** Each standard NTSC scanline spans $1364$ master clock cycles. A full frame consists of $262$ scanlines.
- **IRQs and Timers:** Raster interrupts are governed by horizontal and vertical timer comparators (`hTimer`, `vTimer`), evaluated by `snes_next_irq_master()` [runner/src/snes/snes.c:29-52]() to schedule precise CPU trip-points and avoid raster split drift.

```mermaid
graph TD
    MasterTick["snes_advance_master_cycles()"] --> UpdateBeam["Advance hPos and vPos"]
    UpdateBeam --> CheckIRQ["snes_next_irq_master()"]
    CheckIRQ -->|Match Found| AssertIRQ["Trigger Raster IRQ / NMI"]
    UpdateBeam --> CheckHDMA["dma_doHdma() / hPos == 1024"]
```

Sources: [runner/src/snes/snes.c:29-52](), [runner/src/snes/snes.h:40-54]()

---

## 3. DMA and HDMA Subsystem

Direct Memory Access (DMA) and Horizontal DMA (HDMA) are managed by `dma.c` and structured via `Dma` and `DmaChannel` descriptors [runner/src/snes/dma.h:19-39]().

### Channels and Data Flow
- Eight independent DMA channels support memory-to-register, register-to-memory, and fixed or incrementing address modes.
- **HDMA Operation:** HDMA initializes at the start of a frame (`dma_initHdma`) and performs scanline-synced table updates during H-Blank (`dma_doHdma`) [runner/src/snes/dma.h:84-85](). The helper `dma_primeHdmaFirstLine()` ensures initial register values are applied before the first visible scanline render [runner/src/snes/dma.h:92-93]().

```mermaid
graph TD
    HDMAInit["dma_initHdma() [Frame Start]"] --> PrimeFirst["dma_primeHdmaFirstLine()"]
    PrimeFirst --> ScanlineLoop["Scanline Rasterization"]
    ScanlineLoop --> HDMATransfer["dma_doHdma() [H-Blank / hPos=1024]"]
    HDMATransfer --> ReadTable["Fetch Table Address from DmaChannel"]
    ReadTable --> WriteBBus["Write B-Bus Target via snes_writeBBus()"]
```

Sources: [runner/src/snes/dma.h:19-94](), [runner/src/snes/dma.c:62-238]()

---

## 4. Joypad Auto-Read and Hardware Polling

Joypad state updating is managed through strobe handling, latched input registers, and automatic read timers (`autoJoyRead`, `autoJoyTimer`) [runner/src/snes/snes.h:98-101](). Controller states for standard gamepads or multitap extensions are sampled by the hardware during V-Blank and exposed to the CPU via memory-mapped registers ($4218\text{--}421F$).

Sources: [runner/src/snes/snes.h:98-101](), [runner/src/snes/snes.c:145-163]()

---

## 5. Cartridge Mapping Subsystem

Cartridge types, ROM banks, and battery-backed RAM configurations are resolved during ROM ingestion in `snes_other.c` and instantiated in `cart.c` [runner/src/snes/cart.c:71-113]() [runner/src/snes/snes_other.c:46-147]().

### Supported Mapping Modes
- **LoROM / FastROM:** Maps banks $00\text{--}7F/80\text{--}FF$ with ROM segments occupying the upper half ($8000\text{--}FFFF$) of banks.
- **HiROM / FastROM:** Maps banks linearly across the upper address space.
- **Coprocessor Mappings:** Detects specialized enhancement chips via header signatures (`coprocessor` and `chips` bytes), instantiating dedicated controller modules such as:
  - **Super FX (`CART_SUPERFX`):** [runner/src/snes/cart.c:95-97]()
  - **Cx4 (`CART_CX4`):** [runner/src/snes/cart.c:98-103]()
  - **DSP-1 / DSP-1B (`CART_DSP1`):** [runner/src/snes/cart.c:104-107]()
  - **SA-1 (`CART_SA1`):** [runner/src/snes/cart.c:110-112]()
  - **S-DD1 (`CART_SDD1`):** [runner/src/snes/cart.c:108-109]()

```mermaid
graph TD
    LoadROM["snes_loadRom()"] --> ReadHdr["readHeader() [snes_other.c]"]
    ReadHdr --> DetectType["Evaluate Coprocessor & Speed Flags"]
    DetectType -->|LoROM / HiROM| StandardCart["cart_load() [CART_LOROM / CART_HIROM]"]
    DetectType -->|Super FX / SA-1 / Cx4 / DSP-1| CoprocCart["cart_load() [Instantiates Coprocessor Core]"]
    StandardCart --> InitMem["Allocate ROM and SRAM Buffers"]
    CoprocCart --> InitMem
```

Sources: [runner/src/snes/cart.c:71-126](), [runner/src/snes/snes_other.c:46-147]()

---

# Page: PPU and Widescreen Rendering

# PPU and Widescreen Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMPROVEMENTS.md](IMPROVEMENTS.md)
- [SNES_COSIM.md](SNES_COSIM.md)
- [cosim/.gitignore](cosim/.gitignore)
- [cosim/gates.sh](cosim/gates.sh)
- [cosim/harness_glue.c](cosim/harness_glue.c)
- [cosim/harness_smw.c](cosim/harness_smw.c)
- [docs/FRAME_MODEL_HOSTS.md](docs/FRAME_MODEL_HOSTS.md)
- [docs/HOST_OVERLAY_EXTRACTION.md](docs/HOST_OVERLAY_EXTRACTION.md)
- [docs/WIDESCREEN_PATTERNS.md](docs/WIDESCREEN_PATTERNS.md)
- [runner/src/framedump.c](runner/src/framedump.c)
- [runner/src/framedump.h](runner/src/framedump.h)
- [runner/src/snes/ppu.c](runner/src/snes/ppu.c)
- [runner/src/snes/ppu.h](runner/src/snes/ppu.h)
- [runner/src/snes/ppu_legacy.c](runner/src/snes/ppu_legacy.c)
- [runner/src/snes/ppu_legacy.h](runner/src/snes/ppu_legacy.h)
- [runner/src/snes/ws_shadow.c](runner/src/snes/ws_shadow.c)
- [runner/src/snes/ws_shadow.h](runner/src/snes/ws_shadow.h)
- [runner/src/spc_player.h](runner/src/spc_player.h)
- [runner/src/widescreen.c](runner/src/widescreen.c)
- [runner/src/widescreen.h](runner/src/widescreen.h)
- [tests/ppu/ppu_elastic_band_test.c](tests/ppu/ppu_elastic_band_test.c)
- [tests/ppu/ppu_sprite_limit_test.c](tests/ppu/ppu_sprite_limit_test.c)
- [tests/ppu/ppu_world_mirror_test.c](tests/ppu/ppu_world_mirror_test.c)
- [tests/ppu/run.ps1](tests/ppu/run.ps1)
- [tests/runtime_dispatch/known_lle_entry_test.c](tests/runtime_dispatch/known_lle_entry_test.c)

</details>



## Purpose and Scope

This page documents the Picture Processing Unit (PPU) emulation and widescreen rendering subsystem within the `snesrecomp` runtime. The subsystem handles SNES scanline rendering, hardware register snapshots, pixel priority buffers, widescreen expansion margins, streaming tilemap management via shadow stores (`ws_shadow`), and renderer-neutral host-overlay extraction. The primary implementation modules reside under `runner/src/snes/ppu.c`, `runner/src/snes/ppu.h`, `runner/src/snes/ppu_legacy.c`, and `runner/src/snes/ws_shadow.c`.

---

## Core Data Structures and Configuration Constants

The PPU state is encapsulated by the `Ppu` struct, which maintains registers, VRAM/CGRAM pointers, mode configuration, and widescreen margins [runner/src/snes/ppu.h:148-202](). 

Widescreen expansion relies on compile-time sizing for priority buffers alongside dynamic runtime margins (`extraLeftCur` and `extraRightCur`). The maximum side expansion is defined by `kPpuExtraLeftRight` [runner/src/snes/ppu.h:32-38]():

```c
enum {
  kPpuXPixels = 256,
  kPpuExtraLeftRight = 272,
  kPpuBufWidth = kPpuXPixels + kPpuExtraLeftRight * 2,
  kPpuWsAnchorBands = 2,
  kPpuWsWorldBands = 2,
  kPpuWsElasticBands = 6,
  kPpuWsElasticSegs = 8,
};
```

Pixel priority and color composition utilize `PpuPixelPrioBufs`, which packs the priority in the upper 8 bits and color data in the lower 8 bits, aligned to 8-byte boundaries for safe vector operations [runner/src/snes/ppu.h:69-79]():

```c
typedef struct PpuPixelPrioBufs {
  PpuZbufType data[kPpuBufWidth];
} __attribute__((aligned(8))) PpuPixelPrioBufs;
```

```mermaid
title "Natural Language Space to Code Entity Space: PPU Subsystem"
graph TD
    subgraph "Natural Language Space"
        A["PPU Initialization"] --> B["Scanline Renderer"]
        B --> C["Legacy Pixel Pipeline"]
        B --> D["Widescreen Shadow Tilemaps"]
        C --> E["Overlay Capture"]
    end

    subgraph "Code Entity Space"
        A --> F["ppu_init / ppu_reset [runner/src/snes/ppu.c:72-101]()"]
        B --> G["PpuBeginDrawing [runner/src/snes/ppu.c:155-166]()"]
        C --> H["ppu_draw_whole_line_legacy [runner/src/snes/ppu_legacy.c:68-77]()"]
        D --> I["WsShadowPrefillTile [runner/src/snes/ws_shadow.h:113-114]()"]
        E --> J["PpuBindOverlaySurface [runner/src/snes/ppu.h:185-186]()"]
    end
```

Sources: `runner/src/snes/ppu.h`, `runner/src/snes/ppu.c`, `runner/src/snes/ppu_legacy.c`, `runner/src/snes/ws_shadow.h`

---

## Scanline Renderer and Pipeline Architecture

The PPU renderer handles active display lines and forced blank states. Drawing context is bound via `PpuBeginDrawing`, which configures render flags, pixel pitch, and target buffer pointers [runner/src/snes/ppu.c:155-166]().

When widescreen extensions are active, rendering expands beyond the native 256-pixel window using either the modern priority buffer composition path or the legacy per-pixel fallback (`ppu_draw_whole_line_legacy`) [runner/src/snes/ppu_legacy.c:68-77]().

```mermaid
title "Widescreen Rendering and Priority Buffer Data Flow"
graph TD
    S["SNES VRAM / CGRAM"] --> R["ppu_runLine / PpuDrawWholeLine [runner/src/snes/ppu.c:65]()"]
    W["ws_shadow.c Margin Sources"] --> R
    R --> PB["PpuPixelPrioBufs [runner/src/snes/ppu.h:69-79]()"]
    PB --> FB["renderBuffer [runner/src/snes/ppu.h:148-202]()"]
    FB --> PR["RtlWidescreenPresent [runner/src/widescreen.h:58-59]()"]
    PR --> Host["Host Framebuffer / SDL / OpenGL"]
```

Sources: `runner/src/snes/ppu.c`, `runner/src/snes/ppu_legacy.c`, `runner/src/widescreen.h`

---

## Widescreen Margins and Shadow Tilemaps (`ws_shadow`)

Streaming games frequently stream tilemaps into VRAM only when content enters the native 256-pixel viewport. To prevent stale history or blank areas in widescreen margins, the runtime provides `ws_shadow`, a presentation-only, world-keyed BG tilemap store [runner/src/snes/ws_shadow.h:7-10]().

Key management functions in `ws_shadow.h` include:
* `WsShadowSetWorld()`: Establishes the true world-space camera origin for tile capture and margins [runner/src/snes/ws_shadow.h:18-22]().
* `WsShadowPrefillTile()`: Seeds off-native columns from the game's CPU-side level data without disturbing the guest simulation [runner/src/snes/ws_shadow.h:113-114]().
* `WsShadowSetPeriodicFold()`: Folds periodic parallax backgrounds into congruent columns within the native 32-column window [runner/src/snes/ws_shadow.h:30-37]().
* `WsShadowGetMarginStats()`: Tracks hit/miss and fallback metrics for margin lookups [runner/src/snes/ws_shadow.h:71-85]().

Sources: `runner/src/snes/ws_shadow.h`, `runner/src/snes/ws_shadow.c`

---

## Overlay Capture System

The PPU features a renderer-neutral host-overlay extraction layer [runner/src/snes/ppu.h:92-96](). Layers correspond directly to PPU background indices (`kPpuOverlaySource_Bg1` through `kPpuOverlaySource_Bg4`), with `kPpuOverlaySource_Obj` representing sprites [runner/src/snes/ppu.h:97-104]().

Each source can own a screen-space capture rectangle and an ARGB destination surface:
* `PpuClearOverlayCaptures()`: Resets active capture bounding boxes [runner/src/snes/ppu.c:175-177]().
* `PpuBindOverlaySurface()`: Associates an external pixel buffer and pitch with a specific overlay source, validating dimension alignment against `kPpuXPixels` and `kPpuBufWidth` [runner/src/snes/ppu.c:185-191]().
* `kPpuOverlayFlag_RemoveFromGame`: Prevents captured pixels from merging back into main or subscreen buffers, allowing host reinsertion [runner/src/snes/ppu.h:107-110]().

Sources: `runner/src/snes/ppu.h`, `runner/src/snes/ppu.c`

---

## Legacy Renderer

For compatibility and diagnostic fallback, `ppu_legacy.c` provides a complete pixel-by-pixel scanline renderer (`ppu_draw_whole_line_legacy`) [runner/src/snes/ppu_legacy.c:68-77](). It evaluates layer priorities, window clipping, offset-per-tile/Mode 7 adjustments, and subscreen color math per column across the widened span `[-extraLeft, 256 + extraRight]` [runner/src/snes/ppu_legacy.c:72-76]().

Sources: `runner/src/snes/ppu_legacy.c`

---

# Page: Audio: APU, DSP and MSU-1

# Audio: APU, DSP and MSU-1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ISSUES.md](ISSUES.md)
- [docs/SHADOW_ENHANCEMENTS.md](docs/SHADOW_ENHANCEMENTS.md)
- [runner/src/audio_trace.c](runner/src/audio_trace.c)
- [runner/src/audio_trace.h](runner/src/audio_trace.h)
- [runner/src/guarded_patch.c](runner/src/guarded_patch.c)
- [runner/src/guarded_patch.h](runner/src/guarded_patch.h)
- [runner/src/mod_audio.c](runner/src/mod_audio.c)
- [runner/src/mod_audio.h](runner/src/mod_audio.h)
- [runner/src/snes/apu.c](runner/src/snes/apu.c)
- [runner/src/snes/apu.h](runner/src/snes/apu.h)
- [runner/src/snes/audio_shadow.c](runner/src/snes/audio_shadow.c)
- [runner/src/snes/audio_shadow.h](runner/src/snes/audio_shadow.h)
- [runner/src/snes/color_lut.c](runner/src/snes/color_lut.c)
- [runner/src/snes/color_lut.h](runner/src/snes/color_lut.h)
- [runner/src/snes/dsp.c](runner/src/snes/dsp.c)
- [runner/src/snes/dsp.h](runner/src/snes/dsp.h)
- [runner/src/snes/dsp_shadow.c](runner/src/snes/dsp_shadow.c)
- [runner/src/snes/dsp_shadow.h](runner/src/snes/dsp_shadow.h)
- [runner/src/snes/msu1.c](runner/src/snes/msu1.c)
- [runner/src/snes/msu1.h](runner/src/snes/msu1.h)
- [tests/guarded_patch/guarded_patch_test.c](tests/guarded_patch/guarded_patch_test.c)
- [tests/guarded_patch/run.ps1](tests/guarded_patch/run.ps1)
- [tests/mod_audio/mod_audio_test.c](tests/mod_audio/mod_audio_test.c)

</details>



This wiki page covers the technical architecture and implementation details of the audio subsystems in `snesrecomp`, located under `runner/src/snes/` and `runner/src/`. This includes the S-SMP/APU core, the S-DSP sound processor, audio trace and forensic observability, the opt-in verification shadow mixer, the MSU-1 streaming coprocessor, and the mod audio overlay mixer.

---

## 1. APU Architecture and Port Queueing (`apu.c`, `apu.h`)

The audio processing unit container (`struct Apu`) houses the SPC700 CPU core emulation (`Spc* spc`) and the S-DSP (`Dsp* dsp`), alongside RAM and communication ports (`runner/src/snes/apu.h:38-62`()). 

Because the recompiled CPU thread and the host audio callback run asynchronously, CPU-to-APU port writes ($2140–$2143 mapping to $F4–$F7) cannot be delivered instantly without causing timing jitter or order inversion. The runner uses a power-of-two ring buffer (`ApuPortWrite portQueue[APU_PORT_QUEUE_LEN]`) to preserve global CPU bus order (`runner/src/snes/apu.h:24-36`()).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["apu_cpuWrite()"] --> B["apu_schedulePortWrite()"]
        B --> C["ApuPortWrite portQueue"]
        C --> D["apu_drainPortQueue()"]
        D --> E["apu_applyPortWrite()"]
        E --> F["apu_writePortNow()"]
    end
    
    subgraph "Natural Language Space"
        CPU["CPU Thread Port Write"] --> Schedule["Timestamped Guest Mapping"]
        Schedule --> Queue["Port Queue FIFO"]
        Queue --> Drain["APU Cycle Synchronization"]
        Drain --> Apply["InPorts Update"]
    end
```

Key functions managing the port scheduling pipeline include:
- `apu_schedulePortWrite()`: Maps a monotonic guest APU cycle timestamp onto the live SPC timeline and enqueues the port write (`[runner/src/snes/apu.c:89-121]()`).
- `apu_drainPortQueue()`: Applies all CPU bus events due before the current SPC cycle executes (`[runner/src/snes/apu.c:124-132]()`).
- `apu_port_sched_save()` / `apu_port_sched_restore()`: Serializes the port queue and its guest-to-target anchor mapping for rollback support (`[runner/src/snes/apu.c:198-219]()`).

Sources: `[runner/src/snes/apu.h:24-87](), [runner/src/snes/apu.c:89-132]()`

---

## 2. S-DSP Emulation, Interpolation, and Rings (`dsp.c`, `dsp.h`)

The S-DSP (`struct Dsp`) models eight independent voices executing Bit-Rate Reduction (BRR) decoding, ADSR envelope generation, Gaussian interpolation, noise, and echo FIR filters (`[runner/src/snes/dsp.h:24-103]()`).

To prevent buffer starvation or clipping during high-frequency catch-up bursts (such as when the CPU thread catches up on APU port access), the DSP feeds a thread-safe circular output buffer (`DSP_SAMPLE_RING`) instead of a fixed 534-sample block (`[runner/src/snes/dsp.h:92-103]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        DS["dsp_cycle()"] --> BRR["dsp_decodeBrr()"]
        BRR --> GAUSS["dsp_getSample()"]
        GAUSS --> RING["sampleBuffer[DSP_SAMPLE_RING]"]
        RING --> GET["dsp_getSamples()"]
    end
    
    subgraph "Natural Language Space"
        Cycle["Voice & Echo Tick"] --> Decode["BRR Block Decoding"]
        Decode --> Interp["Gaussian Interpolation"]
        Interp --> Buffering["Monotonic Ring Buffer"]
        Buffering --> Host["Audio Thread Consumption"]
    end
```

Key S-DSP mechanisms:
- `gaussValues`: The canonical 512-entry Gaussian weight table used for voice pitch reconstruction (`[runner/src/snes/dsp.c:25-58](), [runner/src/snes/dsp.h:150]()`).
- `dsp_getSamples()`: Exact-consume block read at the native rate, replacing legacy fixed-block samplers that caused ring saturation and sample loss (`[runner/src/snes/dsp.h:137]()`).
- `dsp_output_ring_save()`: Snapshots ring state for rollback while preserving host-side read cursor progression (`[runner/src/snes/dsp.c:135-137](), [runner/src/snes/dsp.h:157-170]()`).

Sources: `[runner/src/snes/dsp.h:22-170](), [runner/src/snes/dsp.c:25-137]()`

---

## 3. Audio Observability and Forensics (`audio_trace.c`, `audio_trace.h`)

The audio observability module tracks processing metrics and forensic history continuously from process start, supporting production diagnostics and co-simulation verification (`[runner/src/audio_trace.h:4-24]()`).

Data structures include:
- `AudioTraceEvent`: Records register writes (`AUDIO_TRACE_EV_REG`), output drops, consume calls, and CPU-SPC port traffic (`[runner/src/audio_trace.h:96-139]()`).
- `AudioTraceSnap`: Once-per-second snapshots of production, consumption, drops, and occupancy high-water marks (`[runner/src/audio_trace.h:141-147]()`).
- Producer Attribution: Differentiates samples generated by CPU-thread catch-up (`AUDIO_TRACE_PRODUCER_CPU`) vs. audio-thread top-up (`AUDIO_TRACE_PRODUCER_AUDIO`) (`[runner/src/audio_trace.h:125-130]()`).

Configured via environment variables like `SNESRECOMP_AUDIO_STATS=<path>`, stats are line-buffered and flushed per second to guarantee data persistence even upon unexpected process termination (`[runner/src/audio_trace.c:137-180]()`).

Sources: `[runner/src/audio_trace.h:1-153](), [runner/src/audio_trace.c:1-185]()`

---

## 4. Enhanced Audio Shadow and Verification (`dsp_shadow.c`, `dsp_shadow.h`)

Controlled by `SNESRECOMP_AUDIO_SHADOW` and `SNESRECOMP_DSP_FORENSICS`, the shadow mixer creates a parallel high-fidelity or alternative-interpolation (e.g., Catmull-Rom cubic) mixing path to compare against canonical hardware output (`[runner/src/snes/dsp_shadow.c:11-72]()`).

- `dsp_shadow_create()`: Initializes verifier state if forensics or shadow arming is requested (`[runner/src/snes/dsp_shadow.c:11-26]()`).
- `shadow_render_dry()`: Re-renders the dry voice mix using floating-point arithmetic to isolate rounding and filtering divergences (`[runner/src/snes/dsp_shadow.c:44-72]()`).
- `dsp_shadow_verify_brr()` & `dsp_shadow_verify_echo()`: Independent bit-exact reference checks against blargg's SPC-DSP implementations (`[runner/src/snes/dsp_shadow.c:100-154]()`).

Sources: `[runner/src/snes/dsp_shadow.c:1-154](), [runner/src/snes/dsp_shadow.h]`

---

## 5. MSU-1 Streaming and Coprocessor (`msu1.c`, `msu1.h`)

The MSU-1 coprocessor emulation (`[runner/src/snes/msu1.h:1-18]`) provides data read channels (`<base>.msu`) and streaming 44.1 kHz PCM audio tracks (`<base>-<N>.pcm`) mapped over registers `$2000`–`$2007`.

- `msu1_init()`: Parses `SNESRECOMP_MSU1` to arm the coprocessor and configure track directory search bases (`[runner/src/snes/msu1.h:25-35]()`).
- `msu1_mix()`: Mixed MSU audio into the host output stream by continuously resampling the fixed 44.1 kHz track rate to the active host device rate across arbitrary call chunk sizes (`[runner/src/snes/msu1.h:53-67]()`).

Sources: `[runner/src/snes/msu1.c:1-166](), [runner/src/snes/msu1.h:1-69]()`

---

## 6. Mod Audio Overlay (`mod_audio.h`)

The mod audio subsystem (`runner/src/mod_audio.h`) provides a host-side PCM overlay mixer for statically linked mods, operating independently of the SNES core clock (`[runner/src/mod_audio.h:1-6]()`).

- `snes_mod_audio_register_pcm_s16()`: Copies interleaved mono/stereo signed-16 PCM clips up to 16 MiB (`[runner/src/mod_audio.h:24-26]()`).
- `snes_mod_audio_play_loop()`: Supports looping instances with bounds for engine hums or continuous sound effects (`[runner/src/mod_audio.h:46-49]()`).
- `snes_mod_audio_mix()`: Performs a saturating mix of active voices into destination PCM buffers during host audio callbacks (`[runner/src/mod_audio.h:71-74]()`).

Sources: `[runner/src/mod_audio.h:1-78](), [tests/mod_audio/mod_audio_test.c:1-144]()`

---

# Page: Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)

# Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [THIRD_PARTY_ATTRIBUTION.md](THIRD_PARTY_ATTRIBUTION.md)
- [runner/cmake/mmx_state_tests.cmake](runner/cmake/mmx_state_tests.cmake)
- [runner/src/desktop/host_main.h](runner/src/desktop/host_main.h)
- [runner/src/snes/CX4_NOTES.md](runner/src/snes/CX4_NOTES.md)
- [runner/src/snes/cart.c](runner/src/snes/cart.c)
- [runner/src/snes/cart.h](runner/src/snes/cart.h)
- [runner/src/snes/cx4.c](runner/src/snes/cx4.c)
- [runner/src/snes/cx4.h](runner/src/snes/cx4.h)
- [runner/src/snes/dsp1_hle.c](runner/src/snes/dsp1_hle.c)
- [runner/src/snes/dsp1_hle.h](runner/src/snes/dsp1_hle.h)
- [runner/src/snes/sdd1.c](runner/src/snes/sdd1.c)
- [runner/src/snes/sdd1.h](runner/src/snes/sdd1.h)
- [runner/src/snes/snes_other.c](runner/src/snes/snes_other.c)
- [runner/src/snes/superfx.c](runner/src/snes/superfx.c)
- [runner/src/snes/superfx.h](runner/src/snes/superfx.h)
- [runner/tests/mmx_state_runtime.c](runner/tests/mmx_state_runtime.c)
- [tests/dsp1/dsp1_firmware_test.c](tests/dsp1/dsp1_firmware_test.c)
- [tests/dsp1/dsp1_hle_test.c](tests/dsp1/dsp1_hle_test.c)
- [tests/superfx/enhancement_opt_in_test.c](tests/superfx/enhancement_opt_in_test.c)

</details>



## Purpose and Scope

While `snesrecomp` translates 65816 main CPU machine code into statically compiled C executables, many complex SNES titles rely on dedicated enhancement chips (coprocessors) soldered onto the cartridge. These modules—including the Nintendo Super FX (GSU), SA-1, Capcom Cx4, NEC DSP-1/DSP-1B, and S-DD1—require cycle-accurate or instruction-level hardware emulation, memory-mapping management, and tight synchronization with the shared SNES master-clock timeline. 

This page details the implementation architecture, execution models, high-level emulation (HLE) / low-level emulation (LLE) gating, and test harnesses for each supported coprocessor under `runner/src/snes/`.

---

## 1. Cartridge Lifecycle and Coprocessor Routing (`cart.c`)

Coprocessors are instantiated, reset, serialized, and synchronized via the cart subsystem (`[runner/src/snes/cart.c:23-126]()`). The shared `Cart` struct holds pointers to individual chip state structures (`SuperFx`, `Cx4`, `Dsp1`, `Sa1`, `Sdd1`), routing memory reads/writes and master clock ticks accordingly.

```mermaid
graph TD
    subgraph SnesRuntime ["SNES Runtime Loop"]
      SnesInit["snes_loadRom"] --> Detect["CartHeader Detection"]
      Detect -->|coprocessor=1| CreateSFX["superfx_create"]
      Detect -->|coprocessor=3| CreateSA1["sa1_create"]
      Detect -->|coprocessor=F, ex=10| CreateCX4["cx4_create"]
      Detect -->|NEC DSP map| CreateDSP["dsp1_create"]
      Detect -->|coprocessor=4| CreateSDD["sdd1_create"]
    end

    subgraph CartManagement ["Cartridge Management (cart.c)"]
      CreateSFX --> CartLoad["cart_load"]
      CreateSA1 --> CartLoad
      CreateCX4 --> CartLoad
      CreateDSP --> CartLoad
      CreateSDD --> CartLoad
      CartLoad --> CartSync["cart_sync_coprocessors"]
      CartSync --> TickSFX["superfx_sync"]
      CartSync --> TickCX4["cx4_sync"]
      CartSync --> TickDSP["dsp1_sync"]
      CartSync --> TickSA1["sa1_sync"]
      CartSync --> TickSDD["sdd1_sync"]
    end

    Sources: ["runner/src/snes/cart.c:23-126", "runner/src/snes/snes_other.c:77-142"]
```

During ROM loading (`[runner/src/snes/snes_other.c:46-147]()`), the header parser inspects coprocessor identification bytes (such as `$ffd6` and `$ffbf`) to determine the appropriate `cartType` and invoke `cart_load` (`[runner/src/snes/cart.c:71-113]()`).

Sources: [`runner/src/snes/cart.c:23-126`(), `runner/src/snes/snes_other.c:46-147]()`

---

## 2. Nintendo Super FX / GSU (`superfx.c`)

The Super FX (Graphics Support Unit) is modeled as a correctness-oriented Low-Level Emulation (LLE) core adapted from the ISC-licensed `ares` project (`[runner/src/snes/superfx.c:1-9]()`).

### Architectural State and Clocking
The `SuperFx` state structure (`[runner/src/snes/superfx.h:40-92]()`) tracks 16 working registers (`r`), status flags (`sfr`), program/ROM/RAM bank registers, instruction caches (`cache`), and pixel blitter caches (`pixel`).
- **Clock Credit Synchronization**: The core is advanced from the shared SNES master-clock timeline via `superfx_sync` (`[runner/src/snes/superfx.h:121]`), consuming clock credits based on instruction cycles, ROM buffer wait states (`romcl`), and RAM access wait states (`ramcl`) (`[runner/src/snes/superfx.c:75-92]()`).

### Presentation Enhancements
To support widescreen views and presentation replays without altering authoritative game state, the GSU module exposes opt-in enhancement modes (`[runner/src/snes/superfx.h:31-35]()`). 
- `kSuperFxEnhancement_WidescreenLinearProjection` enables auxiliary pixel framebuffers (`ws_pixels`, `ws_valid`) that project 3D geometry across an extended horizontal range (`[runner/src/snes/superfx.h:74-90]()`).
- Title-specific integration uses `superfx_set_widescreen` and callback hooks (`SuperFxReplayPrepare`, `SuperFxReplayComplete`) to execute bounded secondary passes over task snapshots (`[runner/src/snes/superfx.h:98-110]()`).

Sources: [`runner/src/snes/superfx.h:1-156`(), `runner/src/snes/superfx.c:1-777`()]()

---

## 3. Capcom Cx4 / CX4 (`cx4.c`)

The Capcom Cx4 coprocessor, used in *Mega Man X2* and *Mega Man X3*, is implemented as an instruction-level Hitachi HG51B S169 processor core (`[runner/src/snes/cx4.c:1-29]()`).

### Explicit Width Masking
Because C lacks native bit-precise integer types (such as `ares`'s `n1`, `n5`, `n15`, `n24`), all registers and arithmetic operations in `cx4.c` enforce explicit width masking (`[runner/src/snes/cx4.c:7-15]()`). Macros ranging from `M1` (`0x1u`) to `M48` (`0xFFFFFFFFFFFFull`) prevent silent arithmetic overflows across the 24-bit accumulator, 15-bit page registers, and 48-bit multiplier (`[runner/src/snes/cx4.c:40-52]()`).

```mermaid
graph TD
    subgraph HG51BCore ["Hitachi HG51B S169 Core (cx4.c)"]
      Exec["cx4_execute_opcode"] --> ReadReg["cx4_read_register"]
      Exec --> WriteReg["cx4_write_register"]
      Exec --> ALU["Flag-setting ALU & sx24 / asr24"]
      ALU --> Mask24["Apply M24 / M15 / M48 Masks"]
      Mask24 --> Cache["Two-Page Instruction Cache (programRAM)"]
    end

    subgraph BusWiring ["SNES Bus Wiring"]
      CartSync["cart_sync_coprocessors"] --> Cx4Sync["cx4_sync"]
      Cx4Sync --> RunCore["cx4_run (Budget & Cycles)"]
      RunCore --> Exec
    end

    Sources: ["runner/src/snes/cx4.c:1-136", "runner/src/snes/cart.c:115-126"]
```

### Firmware and Internal Data ROM
The HG51B's internal reciprocal and mathematical constant table (`dataROM`) is loaded via `cx4_load_firmware` (`[runner/src/snes/cart.c:102]()`). If the firmware file is missing or unverified, the runtime reports an error rather than falling back to uninitialized zeros (`[runner/src/snes/cart.c:100-103]()`).

Sources: [`runner/src/snes/cx4.c:1-1254`(), `runner/src/snes/cart.c:98-103`(), `runner/src/snes/CX4_NOTES.md`()]()

---

## 4. Nintendo DSP-1 / DSP-1B (`dsp1.c`, `dsp1_hle.c`)

The NEC uPD7725-based DSP-1 coprocessor (featured in *Super Mario Kart*) supports a dual-backend model: Low-Level Emulation (LLE) using verified firmware ROM images, and a fallback High-Level Emulation (HLE) command processor.

### Dual-Backend Architecture
- **LLE Backend**: Instantiated when valid firmware images (`dsp1b.rom`, `dsp1.rom`, or word-reversed `dsp1.bin`) are provided. The emulator executes uPD7725 microcode instructions while emulating command readiness flags (`kRqm`, `kDrc`) (`[runner/tests/dsp1/dsp1_firmware_test.c:8-31]()`).
- **HLE Backend (`dsp1_hle.c`)**: When no firmware file is found, the runtime invokes firmware-free command implementations for vector sizing, trigonometric calculations (sine/cosine lookup grids with sub-angle interpolation), 2D rotation, and perspective projection (`[runner/src/snes/dsp1_hle.c:9-133]()`).

```mermaid
graph TD
    subgraph DSP1Frontend ["DSP-1 Command Dispatch"]
      IO["dsp1_write / dsp1_read"] --> CheckFW{Firmware Loaded?}
      CheckFW -->|Yes| LLE["NEC uPD7725 LLE Microcode Core (dsp1.c)"]
      CheckFW -->|No| HLE["Stateful HLE Math Engine (dsp1_hle.c)"]
    end

    subgraph HLESubsystems ["HLE Command Implementations"]
      HLE --> Trig["q15_sin_grid & dsp1_sin / dsp1_cos"]
      HLE --> Proj["SMK Perspective Projection & Raster State"]
      HLE --> Inv["Normalized Inverse & Vector Sizing"]
    end

    Sources: ["runner/src/snes/dsp1_hle.c:1-133", "tests/dsp1/dsp1_firmware_test.c:8-31"]
```

Sources: [`runner/src/snes/dsp1.h`(), `runner/src/snes/dsp1_hle.c:1-504`(), `tests/dsp1/dsp1_firmware_test.c:1-182`(), `tests/dsp1/dsp1_hle_test.c:1-132`()]()

---

## 5. Nintendo SA-1 (`sa1.c`)

The Nintendo SA-1 coprocessor (used by titles such as *Super Mario RPG*) incorporates a secondary 65816-compatible CPU core running at a higher clock rate alongside dedicated hardware mapping engines.

### Key Architectural Features
- **Super MMC Banking**: Remaps ROM banks dynamically into the SNES memory map.
- **Memory Windows**: Manages Internal RAM (IRAM), Bit-Rate RAM (BW-RAM), and bitmap conversion windows.
- **Inter-CPU Communication**: Implements mailbox registers, handshake flags, programmable timers, and DMA character conversion logic for rapid transfer between the main S-CPU and the SA-1 coprocessor.

Sources: [`runner/src/snes/sa1.h`(), `runner/src/snes/SA1_NOTES.md`(), `runner/src/snes/cart.c:110-125`()]()

---

## 6. Nintendo S-DD1 (`sdd1.c`)

The S-DD1 coprocessor (utilized in games like *Star Ocean* and *Street Fighter Alpha 2*) provides real-time data decompression for graphics and tile data.
- **MMC Mapping**: Configures cartridge register windows (`$4800-$4807`) to intercept pointer lookups.
- **Decompression Hooks**: Implements the variable-length bit-stream decoding algorithm required to unpack tile data on demand before it reaches the PPU VRAM or CPU data buffers.

Sources: [`runner/src/snes/sdd1.h`(), `runner/src/snes/sdd1.c`(), `runner/src/snes/cart.c:108-121`()]()

---

## 7. Gating, Validation, and Test Suites

Coprocessor integration is continuously verified through dedicated unit tests and differential validation harnesses in the test suite:
- **`dsp1_firmware_test.c`**: Validates command handshaking, readiness flags (`kRqm`, `kDrc`), and mathematical outputs against reference behaviors (`[tests/dsp1/dsp1_firmware_test.c:23-182]()`).
- **`dsp1_hle_test.c`**: Directly tests HLE mathematical primitives (multiplication, sine/cosine, 2D rotation, inverse, and SMK perspective projection states) to ensure parity with hardware results (`[tests/dsp1/dsp1_hle_test.c:14-131]()`).
- **Enhancement Opt-In Gates**: Tests under `tests/superfx/` verify that presentation enhancements remain strictly opt-in and do not perturb authoritative LLE GSU state or native framebuffers (`[runner/src/snes/superfx.h:27-35]()`).

Sources: [`tests/dsp1/dsp1_firmware_test.c:1-260`(), `tests/dsp1/dsp1_hle_test.c:1-132`()]()

---

# Page: Save States, Rewind and Run-Ahead

# Save States, Rewind and Run-Ahead

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/desktop/fiber_compat.c](runner/src/desktop/fiber_compat.c)
- [runner/src/desktop/fiber_compat.h](runner/src/desktop/fiber_compat.h)
- [runner/src/snes_rewind.c](runner/src/snes_rewind.c)
- [runner/src/snes_rewind.h](runner/src/snes_rewind.h)
- [runner/src/snes_runahead.c](runner/src/snes_runahead.c)
- [runner/src/snes_runahead.h](runner/src/snes_runahead.h)
- [runner/src/snes_savestate_menu.c](runner/src/snes_savestate_menu.c)
- [tests/host/fiber_snapshot_test.c](tests/host/fiber_snapshot_test.c)
- [tests/rewind/rewind_test.c](tests/rewind/rewind_test.c)

</details>



## Purpose and Scope
This document details the implementation of snapshot serialization, rollback execution, the local rewind ring buffer, run-ahead latency hiding, cooperative fiber stack checkpointing, and the software-rasterized save-state browser menu within the `runner/` subsystem. These modules share a common foundational infrastructure centered on whole-machine state serialization and timeline rollback.

---

## 1. Snapshot Serialization and Machine State
Snapshot serialization captures the complete state of the SNES hardware (CPU, PPU, APU/DSP, WRAM, VRAM, and expansion chips) into a flat byte buffer. Rather than using isolated state sinks, the runtime leverages `RtlSaveSnapshotToMemory()` to capture the identical binary structure utilized by persistent save-state files [runner/src/snes_rewind.c:7-15]().

Games with extended runtime memory—such as cooperative task schedulers or widescreen renderers—register custom hooks via `RtlGameInfo` (`state_save_extra` and `state_load_extra`) to append domain-specific data blocks to the core snapshot blob [runner/src/common_cpu_infra.h:111-130]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Core Machine State"] --> B["Game-Specific Extra Data"]
        B --> C["Versioned Snapshot Blob"]
    end
    subgraph "CodeEntitySpace"
        D["RtlSaveSnapshotToMemory"] --> E["state_save_extra"]
        E --> F["RtlGameInfo"]
    end
    A --- D
    B --- E
    C --- F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Snapshot Composition Architecture*

Sources:
- `runner/src/snes_rewind.c:7-15`
- `runner/src/common_cpu_infra.h:111-130`

---

## 2. Rollback State and Run-Ahead Execution
Run-ahead hides input latency by advancing the machine multiple times per host frame, displaying the final speculative state while discarding intermediate frames [runner/src/snes_runahead.h:6-14](). 

Run-ahead operations depend on rollback-specific memory functions (`RtlRollbackSaveToMemory` and `RtlRollbackLoadFromMemory`) rather than standard save-state methods. This ensures host-side clocks, APU synchronization counters, and refresh timers are accurately restored alongside guest memory [runner/src/snes_runahead.h:29-34]().

```mermaid
graph TD
    subgraph "Execution Flow"
        A["snes_runahead_run_frame"] -->|1. Real Frame| B["RtlRunFrame"]
        B -->|2. Save Checkpoint| C["RtlRollbackSaveToMemory"]
        C -->|3. Speculate N Frames| D["RtlSetSpeculativeFrame(true)"]
        D --> E["RtlRunFrame (N times)"]
        E -->|4. Capture Final Image| F["SnesRunaheadCapture"]
        F -->|5. Rewind State| G["RtlRollbackLoadFromMemory"]
        G -->|6. Rewind Audio| H["RtlAudioRewindProducer"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Run-Ahead Execution and Rollback Pipeline*

During run-ahead execution, audio samples generated during speculative frames are dropped by rewinding the audio producer cursor via `RtlAudioRewindProducer()`, preventing duplicate audio buffering [runner/src/snes_runahead.c:168-190](). Netplay environments prohibit run-ahead entirely to prevent divergence on shared timelines [runner/src/snes_runahead.h:16-21]().

Sources:
- `runner/src/snes_runahead.h:6-34`
- `runner/src/snes_runahead.c:168-190`

---

## 3. Rewind Ring and Filmstrip History
The local rewind facility maintains a ring buffer of whole-machine snapshots, enabling players to step backward in time [runner/src/snes_rewind.c:7-15](). The ring buffer sizes itself dynamically based on the byte length learned during the initial capture [runner/src/snes_rewind.c:130-140]().

| Parameter | Default | Range | Description |
| :--- | :--- | :--- | :--- |
| `SNESRECOMP_REWIND_DEPTH` | `60` | `4..240` | Total snapshots retained in the ring |
| `SNESRECOMP_REWIND_INTERVAL` | `6` | `1..60` | Guest frames elapsed between ring captures |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Guest Frame Tick"] --> B["Interval Check"]
        B -->|Match| C["RwSlot Allocation"]
        C --> D["Memory Snapshot Capture"]
    end
    subgraph "CodeEntitySpace"
        E["snes_rewind_note_frame"] --> F["snes_rewind_enabled"]
        F --> G["RtlSaveSnapshotToMemory"]
        G --> H["snes_rewind_note_framebuffer"]
    end
    A --- E
    B --- F
    C --- G
    D --- H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Rewind Ring Capture Flow*

Thumbnails are captured asynchronously via `snes_rewind_note_framebuffer()`, downsampling active frames into a fixed 128x112 ARGB buffer (`RW_THUMB_W` / `RW_THUMB_H`) stored alongside each `RwSlot` [runner/src/snes_rewind.c:29-46, 183-194](). Netplay sessions automatically disable local rewind recording [runner/src/snes_rewind.c:170-177]().

Sources:
- `runner/src/snes_rewind.c:7-177`
- `runner/src/snes_rewind.h:26-34`

---

## 4. Fiber Execution State and Cooperative Task Snapshotting
Certain game titles utilize cooperative task schedulers implemented via fibers. Because a game's active call chain lives on its fiber's C stack rather than in SNES RAM, rewinding the machine without resetting the fiber leaves execution out of sync [runner/src/desktop/fiber_compat.h:43-50]().

The POSIX `ucontext_t` backend supports cooperative stack checkpointing [runner/src/desktop/fiber_compat.c:130-150](). When saving a suspended fiber, `FiberSnapshotSave()` calculates the active stack bounds using `suspended_low` and serializes the register context alongside live stack frames [runner/src/desktop/fiber_compat.c:146-165]() :

```c
typedef struct FiberSnapshotHeader {
    uint32_t   magic;
    uint32_t   version;
    void      *stack;        
    size_t     stack_bytes;  
    void      *low;          
    ucontext_t ctx;
} FiberSnapshotHeader;
```

Platforms lacking explicit stack-introspection capabilities (such as Win32 fibers or Android pthreads) report snapshot incompatibility via `FiberSnapshotSupported()`, causing run-ahead and rollback features to safely deactivate [runner/src/desktop/fiber_compat.c:116-128]().

Sources:
- `runner/src/desktop/fiber_compat.h:42-65`
- `runner/src/desktop/fiber_compat.c:130-168`

---

## 5. Save-State Browser Menu and Sidecar Thumbnails
The full-screen save-state browser (`runner/src/snes_savestate_menu.c`) renders a software-rasterized UI directly into an ARGB buffer (`SSM_W` x `SSM_H`) without depending on hardware graphics APIs [runner/src/snes_savestate_menu.c:7-18]().

```mermaid
graph TD
    subgraph "UI Rendering Lifecycle"
        A["Open Gesture (Select + R)"] --> B["snes_savestate_menu.c"]
        B --> C["Scan Slot Metadata & .thumb Sidecars"]
        C --> D["Software Rasterization (snes_ovl_*)"]
        D --> E["Input Guard Arming (snes_input_guard)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 4: Save-State Browser State Machine*

Thumbnails are persisted as sidecar files (`<slot>.sav.thumb`) containing an explicit magic header (`SSM_THUMB_MAGIC` / `"STHB"`), keeping the core save-state binary layout free of cosmetic data [runner/src/snes_savestate_menu.c:16-18, 196-203](). Upon closing the menu, `snes_input_guard` masks out dismissal buttons (such as `B` or `Select+R`) until they are physically released, preventing accidental inputs from leaking into the underlying game loop [runner/src/snes_savestate_menu.c:105-110]().

Sources:
- `runner/src/snes_savestate_menu.c:7-110, 196-203`

---

# Page: Mods, Localization and Guarded Patches

# Mods, Localization and Guarded Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MOD_PACKAGES.md](docs/MOD_PACKAGES.md)
- [docs/RUNTIME_LOCALIZATION.md](docs/RUNTIME_LOCALIZATION.md)
- [runner/snes_check_mod_catalog.cmake](runner/snes_check_mod_catalog.cmake)
- [runner/src/guarded_patch.c](runner/src/guarded_patch.c)
- [runner/src/guarded_patch.h](runner/src/guarded_patch.h)
- [runner/src/mod_audio.c](runner/src/mod_audio.c)
- [runner/src/mod_audio.h](runner/src/mod_audio.h)
- [runner/src/mod_runtime.cpp](runner/src/mod_runtime.cpp)
- [runner/src/mod_runtime.h](runner/src/mod_runtime.h)
- [runner/src/netplay/snes_netplay_rb.c](runner/src/netplay/snes_netplay_rb.c)
- [runner/src/netplay/snes_netplay_rb.h](runner/src/netplay/snes_netplay_rb.h)
- [runner/src/netplay/snes_rb_probe.c](runner/src/netplay/snes_rb_probe.c)
- [runner/src/netplay/snes_rb_probe.h](runner/src/netplay/snes_rb_probe.h)
- [runner/src/snes_text_xlate.cpp](runner/src/snes_text_xlate.cpp)
- [runner/src/snes_text_xlate.h](runner/src/snes_text_xlate.h)
- [tests/cpu/pc24_resumable_test.c](tests/cpu/pc24_resumable_test.c)
- [tests/guarded_patch/guarded_patch_test.c](tests/guarded_patch/guarded_patch_test.c)
- [tests/guarded_patch/run.ps1](tests/guarded_patch/run.ps1)
- [tests/mod_audio/mod_audio_test.c](tests/mod_audio/mod_audio_test.c)
- [tools/rb_loopback.sh](tools/rb_loopback.sh)
- [tools/rb_sweep.sh](tools/rb_sweep.sh)

</details>



## Purpose and Scope
This page details the implementation of game modifications, runtime localization, and guarded patching within `snesrecomp`. It covers the `.snesmod` package ecosystem, trusted static plugin registration, netplay mod-set synchronization, runtime text/asset translation, and explicit content-guarded patching for shared graphic/tilemap regions.

---

## 1. Mod Runtime Architecture and `.snesmod` Packages
The mod subsystem manages installation provenance, option persistence, and trust boundaries through packaged `.snesmod` archives (which are structured ZIP files containing a root `manifest.toml` and data resources) [docs/MOD_PACKAGES.md:21-32](). 

The runtime root directory (typically located at `<exe-dir>/mods/preloaded/`) is initialized via `mod_runtime_initialize()` or its C interface `snes_mod_runtime_initialize_c()` [runner/src/mod_runtime.h:19-22](), [runner/src/mod_runtime.h:51-53](). The manifest format handles target game identification, feature flags, and options (`boolean`, `choice`, bounded `integer`) [docs/MOD_PACKAGES.md:71-122]().

Diagram: Mod Catalog Initialization and Package Resolution Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Load Mod Catalog"] --> B["Validate Game ROM SHA-256"]
        B --> C["Parse manifest.toml Options"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C --> D["SNESRecomp::mod_runtime_initialize(const fs::filesystem::path&, const std::string&, const std::string&, std::string*)"]
        D --> E["SNESRecomp::Runtime::packages"]
        E --> F["SNESRecomp::mod_runtime_commit(...)"]
    end
```
Sources: `docs/MOD_PACKAGES.md:33-49`, `runner/src/mod_runtime.h:19-29`, `runner/src/mod_runtime.cpp:203-213`

---

## 2. Trusted Plugins and Presentation Allowlist
Because `.snesmod` archives contain data only and cannot supply arbitrary native code or dynamic libraries, native behavior enhancements are implemented via **trusted static plugins** compiled directly into the executable [docs/MOD_PACKAGES.md:27-28](). 

Game code registers activation callbacks using `SNES_MOD_CONSTRUCTOR` and helper APIs, linking a plugin identifier string to a function pointer [docs/MOD_PACKAGES.md:140-165]().

```c
static void enable_widescreen(void) {
  GameDisplay_SetWidescreenEnabled(true);
}
```
[docs/MOD_PACKAGES.md:146-148]()

Features may also declare `presentation_only = true` in their metadata if they affect only client-side rendering (such as post-processing filters or Photosensitivity flash guards) rather than guest memory state (CPU, WRAM, VRAM, APU) [runner/src/mod_runtime.cpp:59-88]().

Audio overlays for trusted mods are handled by `runner/src/mod_audio.cpp`, allowing static plugins to register signed-16 PCM clips up to 16 MiB total and mix them deterministically during `RtlRenderAudio` [docs/MOD_PACKAGES.md:123-138](), [runner/src/mod_audio.c:13-16]().

Sources: `docs/MOD_PACKAGES.md:123-167`, `runner/src/mod_runtime.cpp:59-176`, `runner/src/mod_audio.c:13-41`

---

## 3. Netplay Synchronization of Mod Sets
During multiplayer sessions, peers must run identical simulation logic. The mod runtime provides verification callbacks to ensure mutual agreement on active package sets before a match commences [runner/src/netplay/snes_netplay_rb.c:146-154]().

Verdicts returned by `snes_mod_runtime_check_set_c()` correspond directly to netplay protocol error codes [runner/src/mod_runtime.h:59-68]():
* `SNES_MODSET_OK` (0): Package and feature sets match.
* `SNES_MODSET_MISSING` (1): Required package is absent.
* `SNES_MODSET_VERSION` (2): Version mismatch.
* `SNES_MODSET_OPTION` (3): Option/value incompatibility.
* `SNES_MODSET_TOO_BIG` (4): Set exceeds comparison buffer size.

If a peer's set differs, `snes_mod_runtime_adopt_set_c()` can mirror the host's configuration to simplify joining [runner/src/mod_runtime.h:71-78]().

Diagram: Netplay Mod-Set Handshake and Verification
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Peer Connection Established"] --> B["Exchange Active Mod Plans"]
        B --> C["Verify Simulation Parity"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C --> D["s_rb.modset_check(const char* want, char* reason, uint32_t cap)"]
        D --> E{"Verdict Match?"}
        E -- "SNES_MODSET_OK" --> F["snes_netplay_rb_start()"]
        E -- "Mismatch" --> G["snes_mod_runtime_adopt_set_c(...)"]
    end
```
Sources: `runner/src/mod_runtime.h:59-78`, `runner/src/netplay/snes_netplay_rb.c:146-165`

---

## 4. Runtime Localization and Translation Engine
Runtime text replacement and localization are managed via `runner/src/snes_text_xlate.cpp` [runner/src/snes_text_xlate.cpp:1-63](). The engine parses custom translation tables (`.toml`/`.tbl`), maintaining internal mapping structures for `Glyph` definitions and translation `Patch` sets [runner/src/snes_text_xlate.cpp:25-46]().

The text translation flow uses language fallback chains to locate string matches across requested locales [runner/src/snes_text_xlate.cpp:210]():

```cpp
bool encode_text(const std::string& text, std::vector<uint8_t>& out,
                 std::string* error) {
    out.clear();
    for (const std::string& unit : utf8_units(text)) {
        const auto glyph = std::find_if(
            state().glyphs.begin(), state().glyphs.end(),
            [&](const Glyph& item) { return item.utf8 == unit; });
        if (glyph != state().glyphs.end()) {
            out.insert(out.end(), glyph->bytes.begin(), glyph->bytes.end());
            continue;
        }
        ...
```
[runner/src/snes_text_xlate.cpp:189-207]()

Sources: `runner/src/snes_text_xlate.cpp:25-63`, `runner/src/snes_text_xlate.cpp:189-210`

---

## 5. Guarded Patches and Asset Paging
To handle dynamic asset paging (such as multiple dialogue boxes or screens sharing the same font tilemap region), localization patches support explicit content guards [runner/src/snes_text_xlate.cpp:33-40]().

A `Patch` structure contains target addresses, replacement byte vectors, and optional guard fields [runner/src/snes_text_xlate.cpp:25-40]():
* `guard_address`: An auxiliary memory or VRAM location checked before applying the patch.
* `guard`: The exact byte sequence expected at `guard_address`.

If `guard_address` is defined, the patch applies only if the memory contents at the guard location match the expected guard array, bypassing issues where simple payload address checks collide across different game screens [runner/src/snes_text_xlate.cpp:33-40](). Lower-level byte patching primitives are implemented under `runner/src/guarded_patch.c` [runner/src/guarded_patch.c]().

Sources: `runner/src/snes_text_xlate.cpp:25-40`, `runner/src/guarded_patch.c`

---

# Page: Host / Desktop Frontend

# Host / Desktop Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/runner.cmake](runner/runner.cmake)
- [runner/src/desktop/config.h](runner/src/desktop/config.h)
- [runner/src/desktop/host_main.c](runner/src/desktop/host_main.c)
- [runner/src/desktop/mmx23_host_main.inc](runner/src/desktop/mmx23_host_main.inc)
- [runner/src/desktop/mmx_config.c](runner/src/desktop/mmx_config.c)

</details>



## Purpose and Scope

The **Host / Desktop Frontend** provides the native desktop application container for recompiled SNES games. It bridges the platform-agnostic runtime and generated C code with operating system windows, graphics drivers, audio devices, physical inputs, and interactive UI overlays. 

The primary desktop entry point and main loop infrastructure are implemented in `runner/src/desktop/host_main.c` [runner/src/desktop/host_main.c:1-12] and adapted via game-specific modules such as `runner/src/desktop/mmx23_host_main.inc` [runner/src/desktop/mmx23_host_main.inc:1-95]. Build integration and SDL framework discovery are handled via `runner/runner.cmake` [runner/runner.cmake:1-135], while configuration management, hotkey mapping, and persistent settings are governed by `runner/src/desktop/config.h` [runner/src/desktop/config.h:1-190] and `runner/src/desktop/mmx_config.c` [runner/src/desktop/mmx_config.c:1-179].

```mermaid
graph TD
    HostMain["host_main.c"] --> Config["config.h / mmx_config.c"]
    HostMain --> GameAdapter["mmx23_host_main.inc"]
    GameAdapter --> HostGameStruct["SnesDesktopHostGame"]
    RunnerCMake["runner.cmake"] --> BuildTarget["Executable Target"]
    BuildTarget --> HostMain
```
**Sources:** `runner/runner.cmake:1-135`, `runner/src/desktop/host_main.c:1-12`, `runner/src/desktop/config.h:1-10`, `runner/src/desktop/mmx_config.c:1-10`, `runner/src/desktop/mmx23_host_main.inc:1-15`

---

## 4.1 Host Main Loop and Build Integration

The host main loop orchestrates the execution lifecycle of a recompiled project, managing initialization sequences, configuration seeding, real-time audio streaming callbacks, and frame presentation pacing. CMake integration is provided through `runner.cmake`, which handles cross-platform target configuration, sysroot environment detection, and conditional fetching or linking of the pinned SDL backend (SDL3 or SDL2) [runner/runner.cmake:21-125]. 

Post-mortem reporting and crash pipelines capture system state when faults occur during execution. Game projects register metadata, hooks for frame preparation, and rendering dimensions through the `SnesDesktopHostGame` structure passed to the desktop entry routines [runner/src/desktop/mmx23_host_main.inc:71-92].

For details, see [Host Main Loop and Build Integration](#4.1).

**Sources:** `runner/runner.cmake:21-125`, `runner/src/desktop/host_main.c:1-100`, `runner/src/desktop/mmx23_host_main.inc:71-92`

---

## 4.2 Graphics Backends and Overlays

The graphics subsystem supports rendering through SDL surfaces or native OpenGL contexts with custom GLSL shaders [runner/src/desktop/config.h:47-51]. It manages frame presentation timing, VSync options, widescreen aspect ratio adjustments, and visual enhancement features such as frame blending [runner/src/desktop/config.h:97-108]. 

On-Screen Display (OSD), save-state selection menus, rewind filmstrip controls, and UI overlays are drawn over the emulated SNES framebuffer without mutating guest RAM or PPU state registers. The host also handles widescreen background extension flags and HUD alignment anchors [runner/src/desktop/mmx23_host_main.inc:20-60].

For details, see [Graphics Backends and Overlays](#4.2).

**Sources:** `runner/src/desktop/host_main.c:160-177`, `runner/src/desktop/config.h:47-114`, `runner/src/desktop/mmx23_host_main.inc:20-60`

---

## 4.3 Launcher, ROM Verification and Input Binding

Before booting straight into emulation, the frontend can present an integrated graphical launcher for configuration management, ROM file selection, and player profile setup [runner/src/desktop/config.h:79-88]. ROM files are validated against expected cryptographic identities using SHA-256 and CRC-32 checksum structures stored in the game descriptor [runner/src/desktop/host_main.c:198-204].

Input mapping translates raw SDL keyboard events and physical gamepad inputs into emulated controller states. Keyboard hotkeys and gamepad button layouts are parsed from `config.ini` files using hash lookups (`KeyMapHash_Add`, `FindCmdForSdlKey`), supporting deadzone configurations, player slot assignments, and automatic migration of legacy default key bindings [runner/src/desktop/mmx_config.c:36-170].

For details, see [Launcher, ROM Verification and Input Binding](#4.3).

```mermaid
graph TD
    LauncherEntry["Launcher / CLI Args"] --> VerifyRom["DecodeRomIdentity (sha256/crc32)"]
    VerifyRom --> LoadCfg["ParseConfigFile (config.h)"]
    LoadCfg --> InitInput["FindCmdForSdlKey / GamepadInit"]
    InitInput --> RunGameLoop["host_main.c Main Loop"]
```
**Sources:** `runner/src/desktop/host_main.c:198-204`, `runner/src/desktop/config.h:53-138`, `runner/src/desktop/mmx_config.c:36-170`

---

# Page: Host Main Loop and Build Integration

# Host Main Loop and Build Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/GAME_PROJECT_SETUP.md](docs/GAME_PROJECT_SETUP.md)
- [docs/SDL_BACKENDS.md](docs/SDL_BACKENDS.md)
- [runner/runner.cmake](runner/runner.cmake)
- [runner/src/desktop/config.h](runner/src/desktop/config.h)
- [runner/src/desktop/host_clock.c](runner/src/desktop/host_clock.c)
- [runner/src/desktop/host_clock.h](runner/src/desktop/host_clock.h)
- [runner/src/desktop/host_main.c](runner/src/desktop/host_main.c)
- [runner/src/desktop/mmx23_host_main.inc](runner/src/desktop/mmx23_host_main.inc)
- [runner/src/desktop/mmx_config.c](runner/src/desktop/mmx_config.c)
- [runner/src/host_report.c](runner/src/host_report.c)
- [runner/src/host_report.h](runner/src/host_report.h)
- [tests/host/host_clock_test.c](tests/host/host_clock_test.c)
- [tests/v2/test_host_clock.py](tests/v2/test_host_clock.py)
- [tools/new_project/templates/host_contract.c.in](tools/new_project/templates/host_contract.c.in)

</details>



This page documents the host desktop framework, covering build integration via CMake, configuration seeding, the main event and simulation loop, host clock pacing, and post-mortem crash reporting.

---

## 1. Build Integration and Asset Staging (`runner.cmake`)

The build pipeline for `snesrecomp` game projects is managed via `runner/runner.cmake`, which provides a portable source list and target wiring for cross-platform builds [runner/runner.cmake:1-13]. It automatically handles cross-compilation sysroots via `CMAKE_SYSROOT`, setting legacy OpenGL preferences when portable toolchain packs are used [runner/runner.cmake:21-41].

```mermaid
graph TD
    subgraph "CMake Build Flow"
        A["CMakeLists.txt"] -->|include| B["runner/runner.cmake"]
        B --> C["Detect CMAKE_SYSROOT"]
        B --> D["Select SDL Backend (SDL3 / SDL2)"]
        D -->|FetchContent| E["Build pinned SDL3 from source"]
        D -->|find_package| F["Use system SDL3 / SDL2 package"]
        E --> G["snesrecomp_target_sdl"]
        F --> G
    end
```
*Diagram 1: CMake build integration and SDL resolution flow.*

Sources: `runner/runner.cmake` [runner/runner.cmake:1-135]()

---

## 2. Configuration Seeding and State Management (`config.h`, `mmx_config.c`)

Configuration parsing and state management are handled by the shared config subsystem [runner/src/desktop/config.h:1-179] and its parser implementations [runner/src/desktop/mmx_config.c:1-179]. The global `Config` struct (`g_config`) persists user preferences including display scaling, audio parameters, input device selection (`player_src`), and hotkey mappings [runner/src/desktop/config.h:53-138].

Keymap definitions and default key bindings are populated through `ConfigUseStateMenuDefaults()` and resolved via hash lookups (`KeyMapHash_Add`, `KeyMapHash_Find`) to map SDL keycodes and modifiers to internal command identifiers (`kKeys_*`) [runner/src/desktop/mmx_config.c:67-170].

Sources: `runner/src/desktop/config.h` [runner/src/desktop/config.h:1-179](), `runner/src/desktop/mmx_config.c` [runner/src/desktop/mmx_config.c:1-179]()

---

## 3. Host Main Loop and Game Descriptor (`host_main.c`, `mmx23_host_main.inc`)

The desktop host entry point and main loop reside in `runner/src/desktop/host_main.c` [runner/src/desktop/host_main.c:1-12]. Game projects supply a `SnesDesktopHostGame` descriptor defining title metadata, window sizing, region, and game-specific hooks such as `prepare_frame` and `begin_sim_frame` [runner/src/desktop/mmx23_host_main.inc:71-92].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["snesrecomp_desktop_main"] --> B["DecodeRomIdentity"]
        B --> C["ParseConfigFile"]
        C --> D["SDL_CreateWindow"]
        D --> E["Host Main Loop"]
        E -->|simulation due| F["snes_host_clock_simulation_due"]
        F --> G["RtlRunFrame / BeginSimFrame"]
        E -->|presentation due| H["snes_host_clock_presentation_due"]
        H --> I["OpenGLRenderer_Create / Present"]
    end
```
*Diagram 2: Execution flow mapping natural language host initialization to code entities in `host_main.c`.*

Sources: `runner/src/desktop/host_main.c` [runner/src/desktop/host_main.c:1-204](), `runner/src/desktop/mmx23_host_main.inc` [runner/src/desktop/mmx23_host_main.inc:1-94]()

---

## 4. Host Clock Pacing and Synchronization (`host_clock.h`, `host_clock.c`)

The desktop host manages simulation and presentation pacing independently using the `SnesHostClock` structure [runner/src/desktop/host_clock.h:33-37]. 

```mermaid
graph TD
    subgraph "Pacing Control Flow"
        A["snes_host_clock_reset"] --> B["snes_host_clock_simulation_due"]
        B -->|True| C["RtlRunFrame execution"]
        C --> D["snes_host_clock_simulation_done"]
        D -->|Check debt policy| E["Update next_simulation deadline"]
        A --> F["snes_host_clock_presentation_due"]
        F -->|True| G["Present frame to screen"]
        G --> H["snes_host_clock_presentation_done"]
    end
```
*Diagram 3: Host clock pacing lifecycle in `host_clock.c`.*

The clock handles wall-time debt policy: ordinary slow frames drop stale debt so the guest does not burst forward, while loading screens can preserve debt via `preserve_debt` flags [runner/src/desktop/host_clock.c:21-30]. Interpolation weights for high refresh rate displays are computed via `snes_host_clock_alpha()` [runner/src/desktop/host_clock.c:45-47].

Sources: `runner/src/desktop/host_clock.h` [runner/src/desktop/host_clock.h:1-58](), `runner/src/desktop/host_clock.c` [runner/src/desktop/host_clock.c:1-63]()

---

## 5. Post-Mortem Reporting and Crash Capture (`host_report.c`)

The host includes an always-on crash and diagnostic capture module (`host_report.c`) that operates even in production builds [runner/src/host_report.c:1-25]. It maintains a circular breadcrumb ring buffer (`HostBreadcrumb`, `HOST_BC_CAP`) tracking execution boot stages, timestamps via monotonic raw clocks (`mono_ms_raw`), and output directories [runner/src/host_report.c:85-177].

```mermaid
graph TD
    subgraph "Diagnostic Pipeline"
        A["host_report_init"] --> B["host_report_breadcrumb loop"]
        B --> C["mono_ms monotonic timestamp"]
        C --> D["Store in g_bc_ring buffer"]
        D -->|Fatal Exception| E["Generate minidump"]
        E --> F["Write last_run_report.json"]
    end
```
*Diagram 4: Breadcrumb recording and post-mortem report generation.*

Sources: `runner/src/host_report.c` [runner/src/host_report.c:1-580]()

---

# Page: Graphics Backends and Overlays

# Graphics Backends and Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/desktop/glsl_shader.c](runner/src/desktop/glsl_shader.c)
- [runner/src/desktop/glsl_shader.h](runner/src/desktop/glsl_shader.h)
- [runner/src/desktop/opengl.c](runner/src/desktop/opengl.c)
- [runner/src/desktop/opengl.h](runner/src/desktop/opengl.h)
- [runner/src/desktop/post_mortem.c](runner/src/desktop/post_mortem.c)
- [runner/src/desktop/post_mortem.h](runner/src/desktop/post_mortem.h)
- [runner/src/desktop/sdl_compat.h](runner/src/desktop/sdl_compat.h)
- [runner/src/host_mesh.c](runner/src/host_mesh.c)
- [runner/src/host_mesh.h](runner/src/host_mesh.h)
- [runner/src/host_mesh_builder.c](runner/src/host_mesh_builder.c)
- [runner/src/host_mesh_builder.h](runner/src/host_mesh_builder.h)
- [runner/src/netplay/snes_host_session.c](runner/src/netplay/snes_host_session.c)
- [runner/src/netplay/snes_host_session.h](runner/src/netplay/snes_host_session.h)
- [runner/src/snes_osd.c](runner/src/snes_osd.c)
- [runner/src/snes_osd.h](runner/src/snes_osd.h)
- [runner/src/snes_overlay_draw.c](runner/src/snes_overlay_draw.c)
- [runner/src/snes_overlay_draw.h](runner/src/snes_overlay_draw.h)
- [tests/host_mesh/host_mesh_test.c](tests/host_mesh/host_mesh_test.c)
- [tests/host_mesh/run.ps1](tests/host_mesh/run.ps1)
- [tests/osd/osd_test.c](tests/osd/osd_test.c)
- [tests/v2/test_interp_bridge_contract.py](tests/v2/test_interp_bridge_contract.py)
- [third_party/gl_core/gl_core_3_1.c](third_party/gl_core/gl_core_3_1.c)
- [third_party/gl_core/gl_core_3_1.h](third_party/gl_core/gl_core_3_1.h)
- [third_party/stb/stb_image.h](third_party/stb/stb_image.h)

</details>



## Purpose and Scope

This page documents the desktop graphics and UI overlay architecture in `snesrecomp`. It covers the SDL2/SDL3 compatibility layer, the shared OpenGL 3.3 rendering backend, GLSL shader preset loading, the On-Screen Display (OSD) subsystem, shared 2D overlay drawing primitives, and the Host Mesh system for rendering trusted 3D mod assets (`N64MESHB`).

---

## 1. SDL Compatibility Layer (`sdl_compat.h`)

To support building the runner against both legacy SDL2 and modern SDL3 environments without scattering `#if SNESRECOMP_SDL3` guards across game hosts, `sdl_compat.h` provides a unified compile-time boundary `[runner/src/desktop/sdl_compat.h:1-21]()`.

It normalizes event structures, function wrappers, and render driver queries:
- **Event Field Macros**: Macros like `SNESRECOMP_SDL_EVENT_KEY(event)`, `SNESRECOMP_SDL_EVENT_MOD(event)`, and `SNESRECOMP_SDL_EVENT_AXIS(event)` abstract away whether fields reside in `keysym.sym` (SDL2) or direct union fields (SDL3) `[runner/src/desktop/sdl_compat.h:24-44]()`.
- **Initialization & Windows**: `snesrecomp_sdl_init` and `snesrecomp_sdl_create_window` wrap target-specific return values and window placement flags `[runner/src/desktop/sdl_compat.h:46-62]()`.
- **Render Output Size**: Crucially, `snesrecomp_sdl_get_render_output_size` wraps `SDL_GetRendererOutputSize` to retrieve the *true* physical pixel dimensions rather than presentation-scaled logical sizes, preventing widescreen coordinate miscalculations in adaptive rendering games `[runner/src/desktop/sdl_compat.h:168-186]()`.

```mermaid
graph TD
    subgraph HostFrontend ["Host Frontend Code"]
        A["main.c / host_main.c"] --> B["snesrecomp_sdl_create_renderer"]
        A --> C["SNESRECOMP_SDL_EVENT_KEY"]
    end
    subgraph CompatibilityLayer ["sdl_compat.h"]
        B --> D{"SNESRECOMP_SDL3?"}
        C --> E{"SNESRECOMP_SDL3?"}
        D -->|Yes| F["SDL3 SDL_CreateRenderer"]
        D -->|No| G["SDL2 SDL_CreateRenderer"]
        E -->|Yes| H["event.key.key"]
        E -->|No| I["event.key.keysym.sym"]
    end
    
    Sources: [runner/src/desktop/sdl_compat.h:1-189]()
```

Sources: `[runner/src/desktop/sdl_compat.h:1-189]()`

---

## 2. OpenGL Backend & GLSL Shaders (`opengl.c`, `glsl_shader.c`)

The runner supplies a shared desktop OpenGL 3.3 presenter in `opengl.c` that replaces per-game boilerplate `[runner/src/desktop/opengl.c:1-42]()`. It sets up vertex arrays, compiles built-in blit shaders, and manages screenshot captures with a visual flash effect `[runner/src/desktop/opengl.c:85-207]()`.

### VSync and Timing Controls
Vsync behavior is governed by `snesrecomp_opengl_set_vsync()` which overrides automatic config derivation (`disable_frame_delay`) if a host manages its own simulation/presentation pacing clock `[runner/src/desktop/opengl.h:11-18]`, `[runner/src/desktop/opengl.c:58-65]()`.

### GLSL Preset Parsing (`glsl_shader.c`)
RetroArch-style GLSL shader presets (`.glslp`) are parsed via `glsl_shader.c` `[runner/src/desktop/glsl_shader.c:1-14()()()()()()]`:
- **Pass Management**: Multi-pass shaders are configured via `GlslShader_InitializePasses()`, allocating texture slots and render targets based on scale types (`GLSL_SOURCE`, `GLSL_VIEWPORT`, `GLSL_ABSOLUTE`) `[runner/src/desktop/glsl_shader.c:39-43()()()()()(), 119-124]()`.
- **Parameter Extraction**: Uniform parameters and texture bindings (e.g. `filter_linear`, `wrap_mode`, `mipmap_input`) are extracted dynamically from preset text streams `[runner/src/desktop/glsl_shader.c:70-117(), 154-179]()`.

```mermaid
graph TD
    subgraph PresetConfig ["GLSL Preset Pipeline"]
        P["ReadPresetFile()"] -->|Parses passes| I["GlslShader_InitializePasses()"]
        I --> S["ParseScaleType() / ParseWrapMode()"]
        S --> T["ParseTextureKeyValue()"]
        T --> U["OpenGLRenderer_Init()"]
    end
    
    Sources: [runner/src/desktop/opengl.c:1-207](), [runner/src/desktop/glsl_shader.c:1-179]()
```

Sources: `[runner/src/desktop/opengl.c:1-207]`, `[runner/src/desktop/glsl_shader.c:1-179]()`

---

## 3. On-Screen Display (OSD) & 2D Overlays (`snes_osd.c`)

The host OSD (`snes_osd.c`) handles frame-rate readouts, turbo mode notifications, volume indicators, and timed toast messages (e.g., `"Slot 3 saved"`) `[runner/src/snes_osd.c:1-16]()`.

### Design Tenets
1. **Zero Guest Interference**: The OSD never reads guest memory, VRAM, or savestates. It composites purely over the presented host frame buffer *after* PPU rendering completes. Peer synchronization in netplay remains unaffected by local OSD overlays `[runner/src/snes_osd.c:9-16]`, `[runner/src/snes_osd.h:24-28]()`.
2. **Emulated vs. Present FPS**: `snes_osd_note_frame()` must be invoked once per *emulated* frame (rather than present time) so that fast-forward and turbo rates reflect actual emulation throughput via a rolling 64-frame average window `[runner/src/snes_osd.c:33-36]`, `[runner/src/snes_osd.h:52-68]()`.

| OSD Function | Purpose |
| :--- | :--- |
| `snes_osd_toggle_fps()` | Toggles persistent performance HUD (bound to `DisplayPerf` key) `[runner/src/snes_osd.h:47-50]()` |
| `snes_osd_push(msg, ms)` | Queues a timed top-left message toast `[runner/src/snes_osd.h:81-88]()` |
| `snes_osd_image(...)` | Extracts raw ARGB8888 pixel buffer of active OSD elements `[runner/src/snes_osd.h:98-103]()` |
| `snes_osd_draw_sdl(...)` | Direct backend renderer integration helper `[runner/src/snes_osd.h:113-115]()` |

Headless validation of timing, toast expiration, and state transitions is performed by `tests/osd/osd_test.c` `[tests/osd/osd_test.c:1-98]()`.

Sources: `[runner/src/snes_osd.h:1-122]`, `[runner/src/snes_osd.c:1-145]`, `[tests/osd/osd_test.c:1-98]()`

---

## 4. Overlay Drawing Primitives & Blitting (`snes_overlay_draw.c`)

To prevent code duplication across save-state menus and rewind filmstrips, `snes_overlay_draw.c` provides shared 2D rasterization primitives `[runner/src/snes_overlay_draw.h:1-21]()`.

### Core Drawing Utilities
- **Geometric Primitives**: `snes_ovl_fill_rect`, `snes_ovl_stroke_rect`, and `snes_ovl_fill_disc` perform bounds-checked drawing into arbitrary strides and maximum heights `[runner/src/snes_overlay_draw.c:42-72]()`.
- **Text & UI Elements**: `snes_ovl_draw_char` and `snes_ovl_draw_text` render ASCII glyphs using an embedded 8x8 font table with scale factors `[runner/src/snes_overlay_draw.c:74-105]()`.
- **Controller Face Buttons**: `snes_ovl_draw_button` renders Super Famicom color-coded face buttons (`A`, `B`, `X`, `Y`) complete with shaded rings and letter cutouts `[runner/src/snes_overlay_draw.c:107-113]`, `[runner/src/snes_overlay_draw.h:93-102]()`.

### Panel Blitting and Scaling
`snes_ovl_blit_panel` and `snes_ovl_blit_panel_rect` composite ARGB overlay panels onto destination frame buffers using nearest-neighbour scaling and aspect-correct centring `[runner/src/snes_overlay_draw.h:46-68]`, `[runner/src/snes_overlay_draw.c:132-141]()`.

Sources: `[runner/src/snes_overlay_draw.h:1-105]`, `[runner/src/snes_overlay_draw.c:1-141]()`

---

## 5. Host-Side Mesh Presentation (`host_mesh.h`)

The Host Mesh module (`host_mesh.h`) parses and renders N64-style 3D models (`N64MESHB` blobs) for trusted, statically linked runtime mods `[runner/src/host_mesh.h:1-17]()`.

### Architecture and Data Model
- **Blob Structure**: An immutable hierarchical tree consisting of limbs (`HostMeshLimb`), named display lists (`HostMeshDisplayList`), textured triangles (`HostMeshTriangle`), and material flags (`HOST_MESH_MAT_*`) `[runner/src/host_mesh.h:33-136]()`.
- **CPU Rasterizer**: Implements a deterministic CPU-based Z-buffer renderer supporting perspective-correct texture mapping, lighting normals, blending modes, and wrap/mirror tile masks without depending on guest WRAM or PPU state `[runner/src/host_mesh.h:1-17, 56-60]()`.
- **Callbacks**: Callers supply custom projection functions (`HostMeshProjection`) to match specific emulated game camera models (e.g., Super FX coordinate spaces) `[runner/src/host_mesh.h:156-160]()`.

```mermaid
graph TD
    subgraph HostMeshPipeline ["Host Mesh Runtime"]
        Blob["N64MESHB Blob"] -->|host_mesh_load()| Mesh["HostMesh Struct"]
        Mesh --> Limbs["Limb Hierarchy & Rotations"]
        Mesh --> Materials["Material & Texture Flags"]
        Limbs --> Rasterizer["CPU Perspective Rasterizer"]
        Materials --> Rasterizer
        Proj["HostMeshProjection"] --> Rasterizer
        Rasterizer --> Target["BGRA8888 Framebuffer Target"]
    end
    
    Sources: [runner/src/host_mesh.h:1-167]()
```

Sources: `[runner/src/host_mesh.h:1-167]`

---

# Page: Launcher, ROM Verification and Input Binding

# Launcher, ROM Verification and Input Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/host_paths.c](runner/src/host_paths.c)
- [runner/src/host_paths.h](runner/src/host_paths.h)
- [runner/src/keybinds.c](runner/src/keybinds.c)
- [runner/src/keybinds.h](runner/src/keybinds.h)
- [runner/src/launcher.c](runner/src/launcher.c)
- [runner/src/launcher.h](runner/src/launcher.h)
- [runner/src/launcher_cache.c](runner/src/launcher_cache.c)
- [runner/src/launcher_cache.h](runner/src/launcher_cache.h)
- [runner/src/launcher_picker.c](runner/src/launcher_picker.c)
- [runner/src/launcher_picker.h](runner/src/launcher_picker.h)
- [runner/src/rom_image_verify.c](runner/src/rom_image_verify.c)
- [runner/src/rom_image_verify.h](runner/src/rom_image_verify.h)
- [runner/src/sha256.c](runner/src/sha256.c)
- [runner/src/sha256.h](runner/src/sha256.h)
- [runner/src/snes/joypad.c](runner/src/snes/joypad.c)
- [runner/src/snes/joypad.h](runner/src/snes/joypad.h)
- [tests/joypad/auto_joypad_test.c](tests/joypad/auto_joypad_test.c)
- [tests/joypad/keybinds_runner_layout_test.c](tests/joypad/keybinds_runner_layout_test.c)
- [tests/launcher/launcher_test.c](tests/launcher/launcher_test.c)
- [tests/launcher/run.ps1](tests/launcher/run.ps1)
- [tests/run_c_tests.sh](tests/run_c_tests.sh)

</details>



## Purpose and Scope
This page details the implementation of the desktop frontend's ROM launcher subsystem, ROM image verification mechanisms (CRC32 and SHA-256 hashing with SMC header stripping), persistence caching, and the controller input binding architecture (`keybinds.c` and `joypad.c`). 

---

## 1. ROM Resolution and Discovery Policy
The launcher uses a tiered resolution policy implemented in `runner/src/launcher.c` to locate a valid SNES ROM image. It checks command-line arguments, a persistent cache file (`rom.cfg`), and falls back to a native OS file picker.

```mermaid
graph TD
    A["snesrecomp_launcher_resolve_rom()"] --> B{"first_positional_arg() found in argv?"}
    B -->|Yes| C["snesrecomp_abspath() & validate()"]
    B -->|No| D["snesrecomp_rom_cache_read()"]
    D --> E{"Cache path exists?"}
    E -->|Yes| F["validate() cached path"]
    E -->|No| G["snesrecomp_pick_rom_file()"]
    G --> H["validate() picked path"]
    C --> I["snesrecomp_rom_cache_write()"]
    F --> I
    H --> I
    C -->|Failure| J["Warn & continue (positional)"]
    F -->|Failure| K["Clear cache & re-prompt"]
    H -->|Failure| K
```
*Figure 1: ROM Resolution and Validation Flow.*

Sources: `runner/src/launcher.c`, `runner/src/launcher.h`

The resolution sequence is executed by `snesrecomp_launcher_resolve_rom` and `snesrecomp_launcher_resolve_rom_sha256` defined in `runner/src/launcher.c`. Argument parsing relies on `first_positional_arg()` to skip leading flags (`--launcher`) so that positional ROM paths can be supplied in flexible orders across different host executables `[runner/src/launcher.c:32-40]()`.

Sources: `runner/src/launcher.c`, `runner/src/launcher.h`

---

## 2. ROM Verification and Identity Checks
Once a candidate ROM path is obtained, it is verified against expected checksums or identity policies.

```mermaid
graph TD
    A["Candidate ROM Path"] --> B["rom_image_verify.c"]
    B --> C{"Check 512-byte SMC Header"}
    C -->|Present| D["Skip Header Offset (+512)"]
    C -->|Absent| E["Read Raw Payload"]
    D --> F["sha256_compute() / crc32_compute()"]
    E --> F
    F --> G{"Compare against Expected Hash"}
    G -->|Match| H["Accept ROM"]
    G -->|Mismatch| I{"Positional Override?"}
    I -->|Yes| J["Log Warning & Accept"]
    I -->|No| K["Reject & Re-prompt"]
```
*Figure 2: ROM Verification and Header Stripping Pipeline.*

Sources: `runner/src/launcher.c`, `runner/src/rom_image_verify.c`, `runner/src/sha256.c`

### Cryptographic Identity Checks
* **SHA-256**: Implemented via a reference non-streaming block function in `runner/src/sha256.c`, used by `snesrecomp_launcher_resolve_rom_sha256()` `[runner/src/sha256.c:61-95](), [runner/src/launcher.c:148-154]()`.
* **CRC32**: Verified via `snesrecomp_rom_verify_crc32()` for projects using legacy checksums `[runner/src/launcher.c:89-98]()`.
* **Multi-Hash Support**: `snesrecomp_launcher_resolve_rom_sha256_multi()` permits regional variants or ROM hacks against a list of acceptable hashes `[runner/src/launcher.c:115-136]()`.

Sources: `runner/src/launcher.c`, `runner/src/sha256.c`, `runner/src/sha256.h`

---

## 3. Input Binding and INI Configuration
Keyboard inputs are managed via `runner/src/keybinds.c`, which parses or auto-generates a persistent `keybinds.ini` file adjacent to the executable.

```mermaid
graph TD
    A["keybinds_init()"] --> B{"keybinds.ini exists?"}
    B -->|No| C["write_defaults() -> generate keybinds.ini"]
    B -->|Yes| D["Parse INI Sections: [p1], [p2]"]
    C --> D
    D --> E["name_to_scancode() lookup"]
    E --> F["Populate KeyBinds s_binds struct"]
    F --> G["keybinds_read_player_runner()"]
    G --> H["Map SDL Scancodes to SNES 12-bit Button Word"]
```
*Figure 3: Keybind Initialization and Mapping Flow.*

Sources: `runner/src/keybinds.c`, `runner/src/keybinds.h`

### Runner Layout vs. Keyboard-Local Layout
`runner/src/keybinds.h` exposes two distinct 12-bit readers:
1. `keybinds_read_player()`: Returns a keyboard-local layout used for desktop overlays.
2. `keybinds_read_player_runner()`: Returns the exact 12-bit bitmask consumed by `RtlRunFrame` and per-game runners (bits: `0:B, 1:Y, 2:Select, 3:Start, 4:Up, 5:Down, 6:Left, 7:Right, 8:A, 9:X, 10:L, 11:R`) `[runner/src/keybinds.h:59-74]()`.

Sources: `runner/src/keybinds.c`, `runner/src/keybinds.h`, `tests/joypad/keybinds_runner_layout_test.c`

---

## 4. Joypad Emulation and Controller Ports
Physical inputs mapped by the keybind system are fed into the SNES hardware controller port and multitap emulator in `runner/src/snes/joypad.c`.

```mermaid
graph TD
    A["Host SDL Scancode State"] --> B["keybinds_read_player_runner()"]
    B --> C["joypad_set_pad(slot, buttons)"]
    C --> D["SnesJoypads g_jp struct"]
    D --> E["joypad_auto_read() [VBLANK]"]
    E --> F["Latch latched[] array into snes->joypad1Latched"]
    F --> G["Serial shift register / $4016 / $4017 reads"]
```
*Figure 4: Joypad State Data Flow from Host to Guest Bus.*

Sources: `runner/src/snes/joypad.c`, `runner/src/snes/joypad.h`, `runner/src/keybinds.c`

### Hardware Port Handling
* **Multitap Support**: Hudson HUD-101 multitap emulation allows up to 8 players across the two controller ports, gated by IOBit pins controlled via `$4201` writes (`joypad_write_iobit`) `[runner/src/snes/joypad.c:157-168]()`.
* **Automatic Reads**: `joypad_auto_read()` latches active button states into `$4218` through `$421F` registers during vertical blanking intervals `[runner/src/snes/joypad.h:85-88]()`.

Sources: `runner/src/snes/joypad.c`, `runner/src/snes/joypad.h`

---

# Page: Netplay and Lobby

# Netplay and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/LAUNCHER_DESIGN.md](docs/LAUNCHER_DESIGN.md)
- [docs/RECOMP_NET.md](docs/RECOMP_NET.md)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [runner/recomp_net.cmake](runner/recomp_net.cmake)
- [tests/auth/secret_path_test.c](tests/auth/secret_path_test.c)

</details>



The `snesrecomp` multiplayer architecture provides online and LAN netplay capabilities built around modular transport layers, WebSocket-driven lobby matchmaking, and dual-mode execution support (delay-sync and state-rollback). Core networking components are integrated via optional submodules and C runtime wrappers.

For deep technical details, see the child pages:
- [Lobby Client and Host Integration](#5.1)
- [Delay-Sync and Rollback Netcode](#5.2)
- [recomp-net Submodule and Accounts](#5.3)

---

## Netplay Architecture Overview

The following diagram illustrates how the game runtime connects to the underlying netplay subsystems, CMake configuration hooks, and transport modules.

```mermaid
graph TD
    subgraph "Game Target"
        M[MainLoop] -->|Calls| SNP[snes_netplay.h]
        SNP -->|Barrier Admit| HBA[snes_host_barrier_admit]
    end
    subgraph "Build Integration"
        CM[runner/recomp_net.cmake] -->|Adds Submodule| RNET[lib/recomp-net]
        CM -->|Adds Submodule| RB[lib/retcomm-rbengine]
    end
    subgraph "Transports & Lobbies"
        RNET -->|LAN UDP / Direct| LAN[rnet_session_start_lan]
        RNET -->|ICE / libjuice| ICE[rnet_session_start_ice]
        ICE -->|Turn / Stun| COT[Coturn Server]
    end

    SNP -.->|Links| RNET
    HBA -.->|Rollback Probes| RB
```
*Diagram: Netplay system architecture mapping to code components.*

Sources: `docs/RECOMP_NET.md:1-167]`, `runner/recomp_net.cmake:1-158]()`

---

## 5.1 Lobby Client and Host Integration

Lobby integration bridges external matchmaking interfaces (such as the MotK WebSocket lobby protocol or the Dear ImGui UI launcher) with the local game runtime. It manages room creation, seat caps, automatch parameters, mod configuration plans, and LAN discovery mechanisms.

Games interact with the lobby through standardized client routines that handle seat claims, direct UDP handoffs, and rematch signaling without cluttering core game code. For comprehensive protocol specs, room states, and launcher handoffs, see [Lobby Client and Host Integration](#5.1).

Sources: `docs/LAUNCHER_DESIGN.md:1-66]()`, `docs/RECOMP_NET.md:124-139]()`

---

## 5.2 Delay-Sync and Rollback Netcode

Execution synchronization is handled via two primary admittance models: default **delay-sync** and opt-in **state-rollback** (`SNES_NET_MODE=rollback`). The `snes_netplay` engine loop coordinates frame pacing, input staging, and remote lead calculations.

The runtime utilizes barrier admission checks via `snes_host_barrier_admit()` to control simulation ticks, pausing simulation and preserving held frames during starvation events [docs/RECOMP_NET.md:89-122](). Rollback integration (`lib/retcomm-rbengine`) relies on state snapshot digests, boundary rings, and divergence probes to resynchronize states when dropped packets or desyncs occur. For implementation specifics, loop structures, and starvation parameters, see [Delay-Sync and Rollback Netcode](#5.2).

Sources: `docs/RECOMP_NET.md:11-167]`, `runner/recomp_net.cmake:113-135]()`

---

## 5.3 recomp-net Submodule and Accounts

Netplay capabilities are packaged as modular git submodules rooted at `lib/recomp-net` and `lib/retcomm-rbengine` [.gitmodules:1-9](). Projects enable these features declaratively in their build configurations using helper functions defined in CMake scripts [runner/recomp_net.cmake:137-158]().

Network traversal supports both direct LAN configurations and WAN connections via ICE/libjuice with STUN/TURN server integration [docs/RECOMP_NET.md:54-66](). Additionally, account subsystem handlers securely manage credentials, handling persistent path configuration, automatic retry policies during network disconnects, and legacy path migration [tests/auth/secret_path_test.c:1-127](). For complete submodule setup instructions and authentication details, see [recomp-net Submodule and Accounts](#5.3).

Sources: `docs/RECOMP_NET.md:20-66]`, `runner/recomp_net.cmake:1-158]`, `tests/auth/secret_path_test.c:1-127]`, `.gitmodules:1-10]()`

---

# Page: Lobby Client and Host Integration

# Lobby Client and Host Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/lobby/snes_lobby_client.c](runner/src/lobby/snes_lobby_client.c)
- [runner/src/lobby/snes_lobby_client.h](runner/src/lobby/snes_lobby_client.h)
- [runner/src/netplay/snes_host_app.c](runner/src/netplay/snes_host_app.c)
- [runner/src/netplay/snes_host_app.h](runner/src/netplay/snes_host_app.h)
- [runner/src/netplay/snes_host_lobby.c](runner/src/netplay/snes_host_lobby.c)
- [runner/src/netplay/snes_host_lobby.h](runner/src/netplay/snes_host_lobby.h)
- [runner/src/netplay/snes_netplay.c](runner/src/netplay/snes_netplay.c)
- [runner/src/netplay/snes_netplay.h](runner/src/netplay/snes_netplay.h)
- [tests/netplay/lobby_mod_plan_test.c](tests/netplay/lobby_mod_plan_test.c)
- [tests/netplay/mod_presentation_only_test.c](tests/netplay/mod_presentation_only_test.c)

</details>



The Lobby Client and Host Integration module bridges desktop UI frontends (such as `recomp-ui`) with multiplayer network transports (ICE/TURN relay and LAN direct/beacon discovery) via the Masters of the Klingon (MotK) WebSocket lobby protocol. It manages player identification, room lifecycles, slot mappings, spectator galleries, match capabilities, automatch queues, and mod plans (`runner/src/lobby/snes_lobby_client.h` [runner/src/lobby/snes_lobby_client.h:1](), `runner/src/netplay/snes_host_lobby.h` [runner/src/netplay/snes_host_lobby.h:1]()).

---

## 1. Architecture and Module Overview

The lobby system is split into two primary layers: a transport-agnostic client library (`snes_lobby_client`) that talks to the WebSocket server or stubs out when networking is compiled out, and a host adapter (`snes_host_lobby`) that interfaces between the engine-owned state and the desktop launcher framework.

```mermaid
graph TD
    UI["RecompLauncherUI"] -->|Calls Callbacks| HL["snes_host_lobby.c"]
    HL -->|Publishes| LAN["RNetLanLobby / lan_path()"]
    HL -->|Broadcasts| Beacon["RNetLanBeacon"]
    HL -->|Configures Match Caps| LC["snes_lobby_client.c"]
    LC -->|WebSocket Protocol| Server["MotK WebSocket Server"]
    HL -->|Applies Launch| App["snes_host_app.c"]
    App -->|Starts Netplay| Net["snes_netplay.c"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language to Code Entity Space for Lobby and Host Integration.*

Sources:
- `runner/src/lobby/snes_lobby_client.h` [runner/src/lobby/snes_lobby_client.h:1-161]()
- `runner/src/netplay/snes_host_lobby.c` [runner/src/netplay/snes_host_lobby.c:1-172]()
- `runner/src/netplay/snes_host_app.c` [runner/src/netplay/snes_host_app.c:1-64]()

---

## 2. MotK WebSocket Protocol and Client State

The lobby client (`runner/src/lobby/snes_lobby_client.c` [runner/src/lobby/snes_lobby_client.c:1]()) maintains the state of the active connection, room listings, member seating, and chat rings. When compiled without lobby support (`SNES_HAS_LOBBY_CLIENT` undefined), functions degrade safely into inert stubs returning default codes [runner/src/lobby/snes_lobby_client.c:15-147]().

Key data structures defined in `snes_lobby_client.h` include:
* `SnesLobbyRow`: Represents a listed room, containing `lobby_id`, `name`, `game_name`, `game_version`, player/spectator counts, max slots, and GeoIP host country codes [runner/src/lobby/snes_lobby_client.h:40-54]().
* `SnesLobbyOnlinePlayer`: Tracks connected hub users, displaying tags, opaque `account` IDs for ignore/block lists, and targeted game filters [runner/src/lobby/snes_lobby_client.h:57-73]().
* `SnesLobbyChatMsg`: Represents a synchronized chat line with server-assigned message IDs (`mid`) to prevent client spoofing during moderation reports [runner/src/lobby/snes_lobby_client.h:84-104]().
* `SnesLobbyMember`: Tracks seated participants, split across player seats and spectator gallery slots starting at `SNES_LOBBY_SPECTATOR_SLOT_BASE` (default: 64) [runner/src/lobby/snes_lobby_client.h:26-30](), [runner/src/lobby/snes_lobby_client.h:106-118]().

Sources:
- `runner/src/lobby/snes_lobby_client.h` [runner/src/lobby/snes_lobby_client.h:1-161]()
- `runner/src/lobby/snes_lobby_client.c` [runner/src/lobby/snes_lobby_client.c:15-147]()

---

## 3. LAN Discovery and File Registry

When operating off-server or on local networks, `runner/src/netplay/snes_host_lobby.c` implements local file-registry rooms and UDP beacon announcements (`RNetLanBeacon`) [runner/src/netplay/snes_host_lobby.c:54-79]().

```mermaid
graph TD
    Init["snes_host_lobby_init"] --> CheckPath["lan_path()"]
    CheckPath -->|Relative| ExeDir["snesrecomp_exe_dir_path"]
    CheckPath -->|Absolute| DirectPath["Use Absolute Path"]
    ExeDir --> Publish["rnet_lan_lobby_publish"]
    DirectPath --> Publish
    Publish --> BeaconPub["rnet_lan_beacon_open"]
    BeaconPub --> Broadcast["UDP Broadcast (1/sec)"]
    Broadcast --> Listen["RNetLanBeacon (Browsers)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: LAN Room Publication and UDP Beacon Discovery Data Flow.*

The local registry path defaults to `netplay_lan_lobby.txt`, resolved relative to the executable's directory rather than the working directory if specified as a relative path [runner/src/netplay/snes_host_lobby.c:109-122](). While hosting, `rnet_lan_direct_host` manages incoming socket states, while `RNetLanBeacon` broadcasts availability on `RNET_LAN_BEACON_DEFAULT_PORT` once per second [runner/src/netplay/snes_host_lobby.c:59-72]().

Sources:
- `runner/src/netplay/snes_host_lobby.c` [runner/src/netplay/snes_host_lobby.c:50-172]()

---

## 4. Match Caps, Mod Plans, and Presentation Exemption

Lobby rooms serialize requirements through `SnesLobbyMatchCaps`, including input delay bounds, rule sets, forced TURN relays (`force_turn`), server UDP input relays (`force_input_relay`), and mod plans [runner/src/netplay/snes_host_lobby.h:30-86](), [runner/src/netplay/snes_netplay.h:76-81]().

### Mod Plans and JSON Translation
The server validates joining players against a mod requirement list encoded as a JSON array inside `match_caps.mods` (`tests/netplay/lobby_mod_plan_test.c` [tests/netplay/lobby_mod_plan_test.c:1-24]()). Each requirement holds package identifiers and version bounds (`SnesLobbyModPkg`) [runner/src/lobby/snes_lobby_client.h:130-139]().

### Presentation-Only Mods
To support cosmetic or accessibility modifications (such as photosensitivity flash guards) without triggering desync policies, mods can flag `presentation_only = true` in their manifests (`tests/netplay/mod_presentation_only_test.c` [tests/netplay/mod_presentation_only_test.c:1-40]()). 
* Ungranted flags are treated as ordinary simulation-affecting mods.
* Hosts explicitly grant exemptions via `SnesHostLobbyOpts.cosmetic_allow`, publishing allowed package hashes or IDs in `match_caps.mod_cosmetic_allow` [runner/src/netplay/snes_host_lobby.h:70-86]().
* Granted presentation mods are omitted from effective simulation checksum comparisons while remaining active on the local rendering pipeline.

Sources:
- `tests/netplay/lobby_mod_plan_test.c` [tests/netplay/lobby_mod_plan_test.c:1-152]()
- `tests/netplay/mod_presentation_only_test.c` [tests/netplay/mod_presentation_only_test.c:1-166]()
- `runner/src/netplay/snes_host_lobby.h` [runner/src/netplay/snes_host_lobby.h:62-86]()

---

## 5. Host Integration and Launcher Callbacks

Games integrate with the lobby framework by registering `SnesHostLobbyIdentity` and `SnesHostLobbyOpts` structs via `snes_host_lobby_init()`, and wiring `snes_host_lobby_callbacks()` into `RecompLauncherCGameInfo.netplay` [runner/src/netplay/snes_host_lobby.h:23-96]().

When a launch sequence begins, `snes_host_app_apply_launch()` maps launcher structures (`RecompLauncherCNetplayLaunch`) directly into runtime netplay configurations (`SnesNetplayConfig`) [runner/src/netplay/snes_host_app.c:11-39]()`:
1. Sets up session IDs, slot allocations, and spectator flags [runner/src/netplay/snes_host_app.c:20-30]().
2. Applies network modes (forcing rollback by default unless overridden by environment variables or match capabilities) [runner/src/netplay/snes_host_app.c:38-63]().
3. Computes input prediction runways (`P = 4 + D`) to prevent premature prediction exhaustion on high-latency links [runner/src/netplay/snes_host_app.c:45-49]().

Sources:
- `runner/src/netplay/snes_host_app.c` [runner/src/netplay/snes_host_app.c:1-64]()
- `runner/src/netplay/snes_host_lobby.h` [runner/src/netplay/snes_host_lobby.h:23-96]()

---

# Page: Delay-Sync and Rollback Netcode

# Delay-Sync and Rollback Netcode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MOD_PACKAGES.md](docs/MOD_PACKAGES.md)
- [docs/RUNTIME_LOCALIZATION.md](docs/RUNTIME_LOCALIZATION.md)
- [runner/snes_check_mod_catalog.cmake](runner/snes_check_mod_catalog.cmake)
- [runner/src/lobby/snes_lobby_client.c](runner/src/lobby/snes_lobby_client.c)
- [runner/src/lobby/snes_lobby_client.h](runner/src/lobby/snes_lobby_client.h)
- [runner/src/mod_runtime.cpp](runner/src/mod_runtime.cpp)
- [runner/src/mod_runtime.h](runner/src/mod_runtime.h)
- [runner/src/netplay/snes_host_app.c](runner/src/netplay/snes_host_app.c)
- [runner/src/netplay/snes_host_app.h](runner/src/netplay/snes_host_app.h)
- [runner/src/netplay/snes_host_lobby.c](runner/src/netplay/snes_host_lobby.c)
- [runner/src/netplay/snes_host_lobby.h](runner/src/netplay/snes_host_lobby.h)
- [runner/src/netplay/snes_netplay.c](runner/src/netplay/snes_netplay.c)
- [runner/src/netplay/snes_netplay.h](runner/src/netplay/snes_netplay.h)
- [runner/src/netplay/snes_netplay_rb.c](runner/src/netplay/snes_netplay_rb.c)
- [runner/src/netplay/snes_netplay_rb.h](runner/src/netplay/snes_netplay_rb.h)
- [runner/src/netplay/snes_rb_probe.c](runner/src/netplay/snes_rb_probe.c)
- [runner/src/netplay/snes_rb_probe.h](runner/src/netplay/snes_rb_probe.h)
- [runner/src/snes_text_xlate.cpp](runner/src/snes_text_xlate.cpp)
- [runner/src/snes_text_xlate.h](runner/src/snes_text_xlate.h)
- [tests/cpu/pc24_resumable_test.c](tests/cpu/pc24_resumable_test.c)
- [tests/netplay/lobby_mod_plan_test.c](tests/netplay/lobby_mod_plan_test.c)
- [tests/netplay/mod_presentation_only_test.c](tests/netplay/mod_presentation_only_test.c)
- [tools/rb_loopback.sh](tools/rb_loopback.sh)
- [tools/rb_sweep.sh](tools/rb_sweep.sh)

</details>



## Purpose and Scope
This page details the implementation of netplay architectures within `snesrecomp`, covering both traditional lockstep delay-sync and predictive rollback execution. It bridges the runtime loop (`runner/src/netplay/snes_netplay.c` [runner/src/netplay/snes_netplay.c:1]()), host barrier management (`runner/src/netplay/snes_host_app.c` [runner/src/netplay/snes_host_app.c:1]()), and the rollback engine integration (`runner/src/netplay/snes_netplay_rb.c` [runner/src/netplay/snes_netplay_rb.c:1]()).

---

## 1. Netplay Configuration and Architecture

The netplay subsystem is governed by `SnesNetplayConfig` [runner/src/netplay/snes_netplay.h:42](), which configures local slots, total participant slot counts, input delays, prediction windows, and transport selection (LAN vs. ICE via `recomp-net`).

The configuration defaults are seeded via `snes_netplay_config_defaults()` [runner/src/netplay/snes_netplay.c:44]() and modified by environment variable overrides inside `snes_netplay_apply_env()` [runner/src/netplay/snes_netplay.c:70](). 

Pad data transmission uses 4-byte payloads per slot (`SNES_NETPLAY_PAD_BYTES` [runner/src/netplay/snes_netplay.h:37]()):
* Bytes `[0..1]`: Little-endian `uint16_t` holding 12 active-high SNES controller bits (`RB_BUTTON_MASK` [runner/src/netplay/snes_netplay_rb.c:27]()).
* Bytes `[2..3]`: Optional deterministic sync bytes managed via `snes_netplay_set_sync_byte_hooks()` [runner/src/netplay/snes_netplay.c:116]() for states like RNG seeds or game-specific checksums.

```mermaid
graph TD
    subcode["Netplay Configuration Flow"]
    A["snes_netplay_config_defaults"] --> B["SnesNetplayConfig Struct"]
    B --> C["snes_netplay_apply_env"]
    C --> D{{"Transport Mode"}}
    D -->|"LAN"| E["rnet_session_start_lan"]
    D -->|"ICE"| F["rnet_session_start_ice"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `runner/src/netplay/snes_netplay.h` [runner/src/netplay/snes_netplay.h:42-82](), `runner/src/netplay/snes_netplay.c` [runner/src/netplay/snes_netplay.c:44-121]()*

---

## 2. Delay-Sync Netplay Loop and Barrier Admission

Under delay-sync mode, execution follows a strict lockstep contract where the host and guests cannot advance the frame counter without verified remote input. The execution sequence relies on `barrier_poll_admit()` [runner/src/netplay/snes_host_app.c:168]() and `snes_netplay_pump()` [runner/src/netplay/snes_netplay.h:148]().

When network jitter or latency causes remote leads to fall below the required input delay (`D`), starvation logic triggers. The starvation detector computes `starv_runway_ok()` [runner/src/netplay/snes_host_app.c:142]() using `snes_netplay_remote_lead()` [runner/src/netplay/snes_netplay.h:167]() and `snes_netplay_input_delay()` [runner/src/netplay/snes_netplay.h:168]().

```mermaid
graph TD
    subcode["Delay-Sync Barrier Execution"]
    P1["barrier_poll_admit"] --> P2{{"snes_netplay_poll_admit"}}
    P2 -->|"Admitted"| P3["RtlRunFrame"]
    P3 --> P4["snes_netplay_finish_frame"]
    P2 -->|"Starved"| P5["snes_netplay_pump"]
    P5 --> P1

    style P1 fill:#fff,stroke:#000,stroke-width:1px
    style P2 fill:#fff,stroke:#000,stroke-width:1px
    style P3 fill:#fff,stroke:#000,stroke-width:1px
    style P4 fill:#fff,stroke:#000,stroke-width:1px
    style P5 fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `runner/src/netplay/snes_netplay.h` [runner/src/netplay/snes_netplay.h:10-35](), `runner/src/netplay/snes_host_app.c` [runner/src/netplay/snes_host_app.c:101-193]()*

---

## 3. Rollback Engine Integration

When `rollback` is active (`snes_netplay_rollback_active()` [runner/src/netplay/snes_netplay.h:105]()), the runtime delegates input history, state snapshotting, and timeline reconciliation to `retcomm-rbengine` bindings implemented in `runner/src/netplay/snes_netplay_rb.c` [runner/src/netplay/snes_netplay_rb.c:1]().

The core state is tracked in the static `g_rb` structure [runner/src/netplay/snes_netplay_rb.c:55](), which manages session bindings, the snapshot ring (`RbeSnapRing` [runner/src/netplay/snes_netplay_rb.c:58]()), input history (`RbeInputHist` [runner/src/netplay/snes_netplay_rb.c:59]()), and episode stages (`RbEpisodeStage` [runner/src/netplay/snes_netplay_rb.c:35]()).

```mermaid
graph TD
    subcode["Rollback Episode Stage Machine"]
    E0["kRbIdle"] -->|"Inputs Diverge / Correction"| E1["kRbSealing"]
    E1 -->|"Rows Sealed"| E2["kRbReplaying"]
    E2 -->|"Resim Complete"| E3["kRbVerifying"]
    E3 -->|"POST Hash Match"| E4["kRbTipHold"]
    E4 -->|"New Edge / Divergence"| E1

    style E0 fill:#fff,stroke:#000,stroke-width:1px
    style E1 fill:#fff,stroke:#000,stroke-width:1px
    style E2 fill:#fff,stroke:#000,stroke-width:1px
    style E3 fill:#fff,stroke:#000,stroke-width:1px
    style E4 fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `runner/src/netplay/snes_netplay_rb.c` [runner/src/netplay/snes_netplay_rb.c:35-95]()*

---

## 4. Snapshot Digests, Verification and Probes

Rollback verification relies on cryptographic or checksum-based state digests (`SnesStateDigestParts` [runner/src/netplay/snes_netplay_rb.c:85]()) covering master components, WRAM, APU, and PPU memory spaces. During `kRbVerifying`, peers exchange local and remote post-simulation digests. 

If digests fail to match, fork metrics are recorded (`g_rb.fork_mine` and `g_rb.fork_theirs` [runner/src/netplay/snes_netplay_rb.c:121]()), triggering state recovery or session aborts if the divergence exceeds the poisoned snapshot bound (`fork_cap` [runner/src/netplay/snes_netplay_rb.c:129]()).

To validate rollback stability across network anomalies, two-process soak tests are performed via `tools/rb_loopback.sh` [tools/rb_loopback.sh:1](), simulating packet latency, jitter, and loss parameters over local loopback interfaces.

```mermaid
graph TD
    subcode["Digest Verification & Probing"]
    V1["SnesStateDigestParts"] --> V2["Compute Local Post Digest"]
    V2 --> V3["Exchange Peer POST via RNetRbSession"]
    V3 --> V4{{"Digest Match?"}}
    V4 -->|"Yes"| V5["Transition to kRbTipHold"]
    V4 -->|"No"| V6["Trigger Desync / Fork Counter"]
    V6 --> V7["Record fork_mine & fork_theirs"]

    style V1 fill:#fff,stroke:#000,stroke-width:1px
    style V2 fill:#fff,stroke:#000,stroke-width:1px
    style V3 fill:#fff,stroke:#000,stroke-width:1px
    style V4 fill:#fff,stroke:#000,stroke-width:1px
    style V5 fill:#fff,stroke:#000,stroke-width:1px
    style V6 fill:#fff,stroke:#000,stroke-width:1px
    style V7 fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `runner/src/netplay/snes_netplay_rb.c` [runner/src/netplay/snes_netplay_rb.c:63-144](), `tools/rb_loopback.sh` [tools/rb_loopback.sh:1-143]()*

---

# Page: recomp-net Submodule and Accounts

# recomp-net Submodule and Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/LAUNCHER_DESIGN.md](docs/LAUNCHER_DESIGN.md)
- [docs/RECOMP_NET.md](docs/RECOMP_NET.md)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [runner/recomp_net.cmake](runner/recomp_net.cmake)
- [tests/auth/secret_path_test.c](tests/auth/secret_path_test.c)

</details>



## Purpose and Scope

This document details the architecture, build integration, transport mechanics (LAN, ICE, STUN, TURN), and account credential management provided by the vendored networking submodule `lib/recomp-net` and its rollback counterpart `lib/retcomm-rbengine` within `snesrecomp`. Netplay via `recomp-net` is entirely opt-in; single-player builds compile without loading networking dependencies unless explicitly requested via CMake configurations or target helper functions.

Sources: [`docs/RECOMP_NET.md:1-16`]()

---

## 1. Submodule Layout and Architecture

The codebase relies on two primary external repositories vendored as Git submodules under `lib/`:
1. `lib/recomp-net` — Core networking primitives, transport abstractions (LAN and ICE), session management, and lobby client logic.
2. `lib/retcomm-rbengine` — Rollback engine integration utilized when `SNESRECOMP_NET_ROLLBACK` or roll-ahead/rollback modes are active.

```mermaid
graph TD
    subgraph "snesrecomp Repo Root"
        A[".gitmodules"] --> B["lib/recomp-net"]
        A --> C["lib/retcomm-rbengine"]
        D["runner/recomp_net.cmake"] --> B
        D --> C
    end
    
    subgraph "Code Entities"
        B -->|provides| E["recomp_net (STATIC)"]
        C -->|provides| F["retcomm_rbengine"]
    end
```
Sources: [`.gitmodules:1-10`]()

---

## 2. CMake Build Integration

The build system defines optional netplay support via `runner/recomp_net.cmake`. Game projects invoke helper functions to conditionally integrate `recomp_net` and `retcomm_rbengine` targets.

### Key CMake Functions and Options

| Option / Function | File & Line Range | Description |
| :--- | :--- | :--- |
| `SNESRECOMP_ENABLE_NET` | [runner/recomp_net.cmake:32-33]() | Cache option to build and expose recomp-net delay-sync netcode. |
| `SNESRECOMP_NET_ICE` | [runner/recomp_net.cmake:34-35]() | Enables ICE / libjuice transport support (requires network at configure time if not vendored). |
| `SNESRECOMP_NET_FORCE_TURN` | [runner/recomp_net.cmake:36-37]() | Enforces TURN relay-only candidates for ICE testing. |
| `snesrecomp_enable_recomp_net()` | [runner/recomp_net.cmake:138-158]() | Adds `recomp_net` subdirectory, links target, and defines `SNESRECOMP_NET=1`. |
| `snesrecomp_enable_rollback()` | [runner/recomp_net.cmake:113-135]() | Links `retcomm_rbengine`, adds rollback sources (`snes_netplay_rb.c`, `snes_state_digest.c`). |

```mermaid
graph TD
    subgraph "CMake Execution Flow"
        G["Game CMakeLists.txt"] -->|calls| H["snesrecomp_enable_recomp_net(MyGame)"]
        H -->|invokes| I["_snesrecomp_add_recomp_net()"]
        I -->|checks| J["lib/recomp-net/CMakeLists.txt"]
        J -->|adds subdirectory| K["recomp_net (Target)"]
        H -->|links target| L["MyGame"]
    end
```
Sources: [runner/recomp_net.cmake:1-158]()

---

## 3. Transport Layer: LAN, ICE, STUN, and TURN

`recomp-net` implements two primary transport modes:
* **LAN Transport**: Uses `rnet_session_start_lan` and UDP seat-claim mechanisms (`rnet_lan_direct_*`) for direct IP communication across local subnets or same-machine file registries.
* **ICE Transport**: Uses libjuice along with WebSocket signaling (`op:signal`) relay via `snes_lobby_send_signal` and `snes_lobby_poll_signal`.

```mermaid
graph TD
    subgraph "Transport Selection"
        M["SnesNetplayConfig.transport"] -->|0: Auto| N{Online WS Lobby?}
        M -->|1: ICE| O["rnet_session_start_ice()"]
        M -->|2: LAN| P["rnet_session_start_lan()"]
        
        N -->|Yes| O
        N -->|No| P
    end
```

### STUN / TURN Configuration

1. **Default STUN**: Uses Google STUN (`stun.l.google.com:19302`).
2. **WebSocket Lobby Credential Minting**: Clients request temporary Coturn STUN/TURN hosts and credentials via `get_turn_credentials` during session setup.
3. **Environment Overrides**: Configuration variables such as `SNES_NET_TURN_HOST`, `SNES_NET_TURN_USER`, and `SNES_NET_TURN_PASS` override runtime parameters.
4. **Relay Fallback**: If ICE states fail, remain incomplete for ~12 seconds (`RNET_ICE_RELAY_FALLBACK_MS`), or establish a connection without incoming packets for ~6 seconds (`RNET_ICE_RELAY_DEAD_MS`), the session automatically restarts candidate gathering in relay-only mode.

Sources: [`docs/RECOMP_NET.md:124-167`]()

---

## 4. Game Host Integration Loop & Delay-Sync

The game main loop integrates with `snes_netplay.h` to drive frame synchronization, barrier admission, and input pumping.

```c
#include "snes_netplay.h"

// Configuration initialization and startup sequence
SnesNetplayConfig cfg;
snes_netplay_config_defaults(&cfg);
cfg.enabled = 1;
cfg.local_slot = launch.local_slot;
cfg.transport = launch.transport;
snes_netplay_start(&cfg);
```

During execution, the host alternates between barrier admission and simulation bursts:
* **Admission Failure**: Calls `snes_host_barrier_admit()`. If admission fails, the host presents the held framebuffer (`PresentHeldNetplayFrame()`) without advancing emulation ticks via `RtlRunFrame()`.
* **Admission Success**: Runs `RtlRunFrame()` paired with published network inputs, followed by local input staging and peer polling.

```mermaid
graph TD
    subgraph "Game Main Loop Execution"
        Q["snes_host_barrier_admit()"] -->|Admit Fails| R["PresentHeldNetplayFrame()"]
        R --> Q
        Q -->|Admit Success| S["RtlRunFrame()"]
        S --> T["snes_netplay_finish_frame()"]
        T --> U["Poll Admitted Inputs & Optional Burst"]
        U --> Q
    end
```
Sources: [`docs/RECOMP_NET.md:67-122`]()

---

## 5. Account Authentication, Secrets, and Path Migration

Account authentication relies on local token files (`netplay_secret`). Historically, secrets defaulted to a relative path resolved against the current working directory (`CWD`), causing credential loss whenever games were launched from varying directories or build output directories.

### Path Migration and Robustness Fixes

To resolve credential loss without breaking existing installations, `recomp-net` anchors secret files to absolute, host-supplied paths while maintaining a migration sequence:
1. **Legacy Detection**: `rnet_account_set_secret_path()` checks for legacy `netplay_secret` files relative to the working directory.
2. **Migration**: If a legacy file is found while a new absolute path is configured, contents are safely migrated.
3. **Non-destructive Retention**: The original CWD-relative file is preserved until the write is fully confirmed.
4. **Retry Buffers**: Network initialization loops enforce exponential backoff intervals to prevent transient connection failures (`rnet_account_init()`) from wiping out valid user credentials.

```mermaid
graph TD
    subgraph "Secret Path Migration Logic"
        V["rnet_account_init()"] --> W{"Configured Path Exists?"}
        W -->|No| X{"CWD netplay_secret Exists?"}
        X -->|Yes| Y["Migrate Content to Absolute Path"]
        Y --> Z["Proceed with Authentication Pump"]
        W -->|Yes| Z
        X -->|No| Z
    end
```
Sources: [`tests/auth/secret_path_test.c:1-161`]()

---

# Page: Debugging, Tracing and Co-simulation

# Debugging, Tracing and Co-simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRIPWIRES.md](docs/TRIPWIRES.md)
- [runner/src/cpu_trace.c](runner/src/cpu_trace.c)
- [runner/src/cpu_trace.h](runner/src/cpu_trace.h)
- [runner/src/debug_server.c](runner/src/debug_server.c)
- [runner/src/debug_server.h](runner/src/debug_server.h)

</details>



## Purpose and Scope

This wiki page covers the observability, debugging, tracing, and co-simulation infrastructure provided by `snesrecomp`. These systems are designed to detect and diagnose divergences between recompiled code and reference emulators (`snesref`), inspect runtime state in real-time, and catch static analysis or lowering bugs before they cause visual or functional corruption.

Because this is a PARENT page, it provides a high-level architectural overview of the debugging sub-systems. Detailed information on specific tooling, protocols, and harness configurations can be found in the child pages linked below.

```
+-----------------------------------------------------------------+
|                  Debugging and Observability                    |
+-----------------------------------------------------------------+
         |                          |                      |
         v                          v                      v
+------------------+      +------------------+    +------------------+
| Debug Server &   |      | Co-Simulation    |    | Diagnostic       |
| CPU Trace Rings  |      | Against Emulator |    | Scripts & Lua    |
| (Section 6.1)    |      | (Section 6.2)    |    | Bridge           |
+------------------+      +------------------+    +    (Section 6.3) |
                                                  +------------------+
```

## Sub-Topics and Child Pages

- **[Debug Server and CPU Trace Rings](#6.1)** — Covers the embedded TCP debug server (`runner/src/debug_server.c`), ring buffers for backward-tracing (`runner/src/cpu_trace.c`, `runner/src/cpu_trace.h`), watchpoints, tripwires (`docs/TRIPWIRES.md`), and M/X verifiers.
- **[Co-simulation Against a Reference Emulator](#6.2)** — Covers `cosim/` harnesses, `snesref` frontends, trace and align diff scripts, LLE scheduler co-simulation, and cycle watches.
- **[Diagnostic Scripts and Lua Bridge](#6.3)** — Covers `tools/sneslib` commands, `wram_diff`/`align_scan`, Lua TCP bridges, `_triage` scripts, and performance benchmarking.

Sources: 
- `runner/src/debug_server.c`
- `runner/src/cpu_trace.c`
- `runner/src/cpu_trace.h`
- `docs/TRIPWIRES.md`

## Observability Architecture Overview

The observability framework is structured around several layers, gating heavy diagnostic machinery behind build flags like `SNESRECOMP_TRACE` and `SNESRECOMP_REVERSE_DEBUG` [runner/src/debug_server.h:1-28] so that production builds experience zero overhead.

```mermaid
graph TD
    A["Game Execution Main Loop"] --> B["cpu_trace_block"]
    B --> C["CpuTraceEvent Ring Buffer"]
    A --> D["RecompStackPush / Pop"]
    D --> E["Boundary Auditor Ring"]
    A --> F["WRAM / VRAM / OAM Writes"]
    F --> G["Watchpoints & Trace Logs"]
    
    H["Background TCP Server"] -->|Line-based JSON Commands| I["debug_server.c"]
    I -->|Reads/Armes| C
    I -->|Queries| E
    I -->|Exposes| J["Tripwires & Registers"]

    subgraph "Observability Core"
        C
        E
        G
        J
    end

    Sources: runner/src/debug_server.c, runner/src/cpu_trace.c, runner/src/cpu_trace.h
```

### 1. TCP Debug Server
The debug server runs on a background thread (`runner/src/debug_server.c`), accepting line-based text commands (`\n` terminated) over TCP and returning JSON-formatted responses [runner/src/debug_server.c:3-10]. It exposes mechanisms for pausing, stepping, examining registers, setting watchpoints, and pulling frames or trace histories without locking up the game engine.

### 2. Backward-Watcher CPU Trace Rings
`runner/src/cpu_trace.c` and `runner/src/cpu_trace.h` implement heavy ring buffers (`CpuTraceEvent` and `CpuDbpbEvent`) that record basic-block entries, register states, stack operations, and bank register changes (`DB`, `PB`) [runner/src/cpu_trace.c:14-18, runner/src/cpu_trace.h:40-71]. This provides reverse-visibility: when a crash or poison event occurs, debuggers can inspect the exact instruction path leading up to the failure.

### 3. Runtime Tripwires
Always-on runtime tripwires (documented in `docs/TRIPWIRES.md`) validate static recompiler assumptions against live execution. These include:
- **M/X Claim Verifier**: Catches mismatches between the recompiler's static `(m, x)` claims and runtime `cpu->m_flag`/`cpu->x_flag` [docs/TRIPWIRES.md:18-21].
- **Async M/X Flag Write Tripwire**: Detects unexpected flag mutations outside of standard instruction paths (`SEP`, `REP`, `RTI`, etc.) [docs/TRIPWIRES.md:39-44].
- **Stack-Drift and Off-Rails Detectors**: Track pointer imbalances and invalid memory references, freezing buffers upon the first trip to prevent log flooding [docs/TRIPWIRES.md:72-108].

Sources:
- `runner/src/debug_server.c`
- `runner/src/cpu_trace.c`
- `runner/src/cpu_trace.h`
- `docs/TRIPWIRES.md`

---

# Page: Debug Server and CPU Trace Rings

# Debug Server and CPU Trace Rings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRIPWIRES.md](docs/TRIPWIRES.md)
- [runner/src/cpu_trace.c](runner/src/cpu_trace.c)
- [runner/src/cpu_trace.h](runner/src/cpu_trace.h)
- [runner/src/debug_server.c](runner/src/debug_server.c)
- [runner/src/debug_server.h](runner/src/debug_server.h)

</details>



## Purpose and Scope

This section covers the debugging, tracing, and observability infrastructure of `snesrecomp`, implemented primarily in `runner/src/debug_server.c` [runner/src/debug_server.c:1-8784] and `runner/src/cpu_trace.c` [runner/src/cpu_trace.c:1-2680]. The system provides an embedded TCP debug server, high-capacity lockless/mutex-protected CPU trace rings, WRAM/VRAM/OAM/Register write tracing, reverse debugging hooks, and automated runtime tripwires (such as the M/X claim verifier). These facilities are compiled conditionally via `SNESRECOMP_TRACE` and `SNESRECOMP_REVERSE_DEBUG` macros to ensure zero overhead in production binaries.

---

## TCP Debug Server Architecture and Protocol

The debug server listens on an embedded TCP port, processing line-delimited text commands terminated by `\n`, with JSON-like single-line responses [runner/src/debug_server.c:1-4]. To prevent game-thread stalls during blocking network IO, a background worker thread (`debug_server_thread`) handles socket connections, accepts, receives, and sends [runner/src/debug_server.c:6-10]. Shared state (frame history, watchpoints, dispatch traces) is protected by platform-specific synchronization primitives (`CRITICAL_SECTION` on Windows, `pthread_mutex_t` on POSIX) [runner/src/debug_server.c:115-171].

```mermaid
graph TD
    subgraph "Network Space"
        Client["TCP Client"] -->|Command| ListenSock["s_listen_sock"]
    end
    subgraph "Threading Space"
        ListenSock --> BackgroundThread["debug_server_thread"]
        BackgroundThread --> MutexLock["lock_mutex()"]
    end
    subgraph "Game Runtime Space"
        MainThread["Main Game Loop / RtlRunFrame"] -->|Poll / Record| ServerPoll["debug_server_poll()"]
        ServerPoll --> MutexLock
        MutexLock --> SharedState["Shared State: s_watchpoints / s_addr_trace"]
    end
    
    style Client fill:none,stroke:#000,stroke-width:2px
    style BackgroundThread fill:none,stroke:#000,stroke-width:2px
    style MainThread fill:none,stroke:#000,stroke-width:2px
    style SharedState fill:none,stroke:#000,stroke-width:2px
```
*Sources: `runner/src/debug_server.c` [runner/src/debug_server.c:1-171]*

The server supports pausing execution, single-stepping, running to a target frame (`s_run_to_frame_target`), consuming state load/save requests (`debug_server_consume_loadstate`), and routing virtual controller inputs (`debug_server_get_controller_inputs`) [runner/src/debug_server.c:90-100].

Sources: `runner/src/debug_server.c` [runner/src/debug_server.c:1-171], `runner/src/debug_server.h` [runner/src/debug_server.h:1-140]

---

## CPU Trace Rings and History Buffers

The continuous backwards-watcher infrastructure is implemented in `runner/src/cpu_trace.c` [runner/src/cpu_trace.c:1-2680] and declared in `runner/src/cpu_trace.h` [runner/src/cpu_trace.h:1-168]. It maintains two primary heap-allocated ring buffers when `SNESRECOMP_TRACE` is enabled:

1. `g_cpu_trace_ring`: Stores `CpuTraceEvent` structures tracking basic-block entries, targeted state-mutation events, register snapshots (`A`, `X`, `Y`, `S`, `D`, `DB`, `PB`, `P`, `M`, `XF`), and WRAM/stack operations [runner/src/cpu_trace.h:96-123].
2. `g_cpu_dbpb_ring`: A smaller dedicated ring (`CpuDbpbEvent`) recording only `DB` and `PB` bank register mutations (e.g., `PHK`, `PLB`, `PHB`, `RTL`) to survive high-churn intervals in the main ring [runner/src/cpu_trace.h:18-21, 125-133].

The main trace ring defaults to 16 million entries (~512 MB) to capture approximately 4.5 minutes of gameplay at typical attract-demo rates [runner/src/cpu_trace.h:135-144]. This capacity can be overridden via the `SNESRECOMP_CPU_TRACE_RING_ENTRIES` environment variable and is automatically rounded down to the nearest power of 2 to ensure bitwise-and masking correctness (`& (cap - 1)`) [runner/src/cpu_trace.c:27-46].

```mermaid
graph TD
    subgraph "Execution Space"
        Exec["Generated Code / cpu_trace_block"] --> RingAlloc["g_cpu_trace_ring (Heap Pow2)"]
    end
    subgraph "Ring Buffers"
        RingAlloc --> MainRing["CpuTraceEvent Buffer"]
        Exec --> DbpbRing["CpuDbpbEvent Buffer (DB/PB mutations)"]
        Exec --> BoundaryRing["BoundaryEvent Buffer (Function entry/exit)"]
    end
    subgraph "Observability Space"
        MainRing --> DebugServer["debug_server.c Query Handlers"]
        DbpbRing --> DebugServer
        BoundaryRing --> DebugServer
    end

    style Exec fill:none,stroke:#000,stroke-width:2px
    style RingAlloc fill:none,stroke:#000,stroke-width:2px
    style DebugServer fill:none,stroke:#000,stroke-width:2px
```
*Sources: `runner/src/cpu_trace.c` [runner/src/cpu_trace.h:1-168, runner/src/cpu_trace.c:27-75]*

Sources: `runner/src/cpu_trace.c` [runner/src/cpu_trace.c:1-160], `runner/src/cpu_trace.h` [runner/src/cpu_trace.h:1-168]

---

## Tripwires and Divergence Verifiers

Always-on runtime tripwires compare static decoder expectations against actual runtime state, latching on the first divergence to short-circuit debugging cycles [docs/TRIPWIRES.md:1-13].

### M/X Claim Verifier (`mx_claim_check_*`)
Catches discrepancies where the decoder's static `(m, x)` claim at function entry (encoded in function variant names like `_M{m}X{x}`) does not match the runtime `cpu->m_flag` and `cpu->x_flag` [docs/TRIPWIRES.md:15-28]. It fires at every `cpu_trace_func_entry` hook [docs/TRIPWIRES.md:23-24]. Controlled via TCP commands: `mx_claim_check_arm`, `mx_claim_check_get`, and `mx_claim_check_disarm` [docs/TRIPWIRES.md:33-37].

### Async M/X Flag Write Tripwire (`mx_async_check_*`)
Detects asynchronous mutations of `cpu->m_flag` or `cpu->x_flag` that occur between basic blocks *without* passing through an emitted instruction like `SEP`, `REP`, `PHP`, `PLP`, `RTI`, or `XCE` [docs/TRIPWIRES.md:39-46]. Every legitimate emit-side flag modification invokes `cpu_trace_px_record`, incrementing `g_px_mutation_count` [docs/TRIPWIRES.md:46-51]. If flags mutate without a corresponding count change at `cpu_trace_block`, an unexpected writer is flagged [docs/TRIPWIRES.md:51-55].

### Off-Rails Detector
Always active, buckets impossible CPU execution paths (such as `RomPtr` invocations addressing invalid ROM space `< $8000` or `>= $7E0000`) and captures context on first hit while accumulating repetition counts silently [docs/TRIPWIRES.md:94-114]. Queryable via the `offrails_get` TCP command [docs/TRIPWIRES.md:109-111].

Sources: `docs/TRIPWIRES.md` [docs/TRIPWIRES.md:1-173], `runner/src/cpu_trace.c` [runner/src/cpu_trace.c:60-155]

---

## Specialized Memory and Hardware Traces

In addition to CPU traces, the debug server records targeted memory and hardware subsystem mutations to aid in cross-runtime differential analysis:

- **WRAM Watchpoints and Address Traces**: `s_watchpoints` tracks up to 8 active watchpoints [runner/src/debug_server.c:174-179], while `s_addr_trace` records value changes at specified addresses along with the triggering function and call stack depth (`TRACE_STACK_DEPTH = 8`) [runner/src/debug_server.c:183-200].
- **VRAM Byte-Write Trace**: `debug_server_on_vram_write()` monitors mutations to PPU VRAM across `$2118/$2119` writes and direct uploads, matching parallel Oracle-side VRAM traces for lockstep verification (`cmd_vram_write_diff`) [runner/src/debug_server.h:96-104].
- **OAM Observability**: `debug_server_on_oam_write()` and `debug_server_on_oam_render()` stamp a monotonic sequence across OAM writes (`$2104`) and scanline render snapshots [runner/src/debug_server.h:108-113].
- **Register Write Trace**: Enabled via the `trace_reg <lo> <hi>` TCP command, `debug_server_on_reg_write()` captures MMIO register writes within the requested range [runner/src/debug_server.h:86-89].

Sources: `runner/src/debug_server.c` [runner/src/debug_server.c:170-210], `runner/src/debug_server.h` [runner/src/debug_server.h:85-125]

---

# Page: Co-simulation Against a Reference Emulator

# Co-simulation Against a Reference Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosim/CMakeLists.txt](cosim/CMakeLists.txt)
- [cosim/align_diff.py](cosim/align_diff.py)
- [cosim/apu_region_diff.py](cosim/apu_region_diff.py)
- [cosim/dspout_compare.py](cosim/dspout_compare.py)
- [cosim/ref_driver.c](cosim/ref_driver.c)
- [cosim/trace_recomp.py](cosim/trace_recomp.py)
- [cosim/track_addrs.py](cosim/track_addrs.py)
- [docs/LLE_SCHEDULER.md](docs/LLE_SCHEDULER.md)
- [runner/src/cosim.c](runner/src/cosim.c)
- [runner/src/cosim_state.c](runner/src/cosim_state.c)
- [runner/src/cosim_state.h](runner/src/cosim_state.h)
- [runner/src/snes/dsp1.c](runner/src/snes/dsp1.c)
- [runner/src/snes/dsp1.h](runner/src/snes/dsp1.h)
- [tests/dsp1/dsp1_hle_host_test.c](tests/dsp1/dsp1_hle_host_test.c)
- [tools/cyc_watch/.gitignore](tools/cyc_watch/.gitignore)
- [tools/cyc_watch/README.md](tools/cyc_watch/README.md)
- [tools/cyc_watch/_realrom_diff.ps1](tools/cyc_watch/_realrom_diff.ps1)
- [tools/cyc_watch/_realrom_diff_mmx.ps1](tools/cyc_watch/_realrom_diff_mmx.ps1)
- [tools/cyc_watch/_realrom_diff_smw.ps1](tools/cyc_watch/_realrom_diff_smw.ps1)
- [tools/cyc_watch/_sanity.ps1](tools/cyc_watch/_sanity.ps1)
- [tools/cyc_watch/bsnes_cycle_hook.patch](tools/cyc_watch/bsnes_cycle_hook.patch)
- [tools/cyc_watch/bsnes_cycles_probe.c](tools/cyc_watch/bsnes_cycles_probe.c)
- [tools/cyc_watch/build_test_rom.py](tools/cyc_watch/build_test_rom.py)
- [tools/cyc_watch/mmio_align.py](tools/cyc_watch/mmio_align.py)
- [tools/cyc_watch/ring_pick.py](tools/cyc_watch/ring_pick.py)
- [tools/ppu_frame_diff.py](tools/ppu_frame_diff.py)
- [tools/snes_cosim.py](tools/snes_cosim.py)
- [tools/snesref/CMakeLists.txt](tools/snesref/CMakeLists.txt)
- [tools/snesref/README.md](tools/snesref/README.md)
- [tools/snesref/build.sh](tools/snesref/build.sh)
- [tools/snesref/frontend.cpp](tools/snesref/frontend.cpp)

</details>



This page documents the observability, co-simulation, and validation infrastructure used to detect, isolate, and eliminate divergences between recompiled C code and trusted reference emulators or real hardware. The subsystem encompasses `tools/snesref/` (the standalone libretro oracle frontend), `cosim/` (headless checkpoint-lockstep harnesses), and `tools/cyc_watch/` (cycle-accuracy validation and `bsnes` grounding hooks).

Sources: `tools/snesref/README.md:1-48]`, `cosim/CMakeLists.txt:1-83]()`

---

## 1. The `snesref` Oracle Frontend

`snesref` is a standalone SDL2 libretro frontend designed to act as a differential oracle [tools/snesref/README.md:1-15](). It loads a trusted interpreter core (such as `snes9x_libretro` or `bsnes_libretro`) via dynamic loading (`dlopen`/`LoadLibrary`) [tools/snesref/frontend.cpp:38-44]() and executes a ROM with deterministic inputs.

### Instrumentation and WRAM Trace Logging
The frontend monitors low system WRAM (`$0000`-`$1FFF`, covering zero page, stack, and game logic state) [tools/snesref/frontend.cpp:123-125]() and emits changed-byte records in JSONL format to `SNESREF_TRACE_FILE` [tools/snesref/README.md:123](). This matches the schema produced by the recompiled runner's `debug_server` (`wram_writes_at`), enabling direct frame-by-frame diffing against recompiled runs [tools/snesref/README.md:35-37]().

### Deterministic Capture Controls
Controlled via environment variables, `snesref` supports headless execution (`SNESREF_HEADLESS=1`), deterministic input scripting (`SNESREF_INPUT_FILE`), initial WRAM memory filling (`SNESREF_WRAM_FILL`), and fixed-frame termination (`SNESREF_FRAMES=N`) [tools/snesref/README.md:113-131]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External Libretro Core"] --> B["snesref Frontend Oracle"]
        B --> C["WRAM JSONL Trace"]
    end
    subgraph "Code Entity Space"
        D["core_open() tools/snesref/frontend.cpp:38"] --> E["p_retro_run() tools/snesref/frontend.cpp:83"]
        E --> F["g_log tools/snesref/frontend.cpp:131"]
    end
    style A stroke:#000,fill:#fff
    style B stroke:#000,fill:#fff
    style C stroke:#000,fill:#fff
    style D stroke:#000,fill:#fff
    style E stroke:#000,fill:#fff
    style F stroke:#000,fill:#fff
```
*Figure 1: `snesref` architecture bridging libretro runtime to JSONL trace generation.*

Sources: `tools/snesref/frontend.cpp:1-199]`, `tools/snesref/README.md:1-131]()`

---

## 2. Headless Co-Simulation Harnesses (`cosim/`)

The `cosim/` framework provides headless, binary-level checkpoint lockstep between two execution models built from identical runner device code [cosim/CMakeLists.txt:1-127](), [cosim/ref_driver.c:1-16]():
* **A-side (`smw_cosim` / `mmx_cosim`):** The recompiled game runtime compiled without SDL, OpenGL, or host audio systems [cosim/CMakeLists.txt:35-49]().
* **B-side (`smw_cosim_ref`):** A reference interpreter build driven by the vendored `interp816` 65816 interpreter over the runner's self-contained SNES bus structures [cosim/CMakeLists.txt:84-127](), [cosim/ref_driver.c:88-116]().

### Checkpoint-Lockstep Engine (`cosim.c`)
The co-simulation coordinator drives the guest via a TCP loop [runner/src/cosim.c:110-140](). At every checkpoint boundary (defined by `SNES_COSIM_STRIDE` frames), the guest parks and waits for a `step N` command from the coordinator [runner/src/cosim.c:61-68](). State snapshots are hashed using FNV-1a to form a combined hash chain (`s_chain`) [runner/src/cosim.c:48-58](). If a divergence occurs, `SNES_COSIM_SYNC_PC` enables instruction-granular lockstep where both sides checkpoint per interpreted opcode [runner/src/cosim.c:69-79]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["Python Coordinator Script"] -->|TCP "step 1"| H["A-Side Recomp smw_cosim"]
        G -->|TCP "step 1"| I["B-Side Reference smw_cosim_ref"]
        H -->|State Snapshot Hash| J["Hash Comparison Audit"]
        I -->|State Snapshot Hash| J
    end
    subgraph "Code Entity Space"
        K["trace_recomp.py:55"] -->|cosim_init tools/cosim.c:110| L["smw_cosim runner/src/cosim.c:82"]
        K -->|cosim_init tools/cosim.c:110| M["smw_cosim_ref ref_driver.c:35"]
        L -->|cosim_state_snapshot| N["maybe_audit runner/src/cosim.c:151"]
        M -->|cosim_state_snapshot| N
    end
    style G stroke:#000,fill:#fff
    style H stroke:#000,fill:#fff
    style I stroke:#000,fill:#fff
    style J stroke:#000,fill:#fff
    style K stroke:#000,fill:#fff
    style L stroke:#000,fill:#fff
    style M stroke:#000,fill:#fff
    style N stroke:#000,fill:#fff
```
*Figure 2: Co-simulation TCP step protocol and hash auditing flow.*

Sources: `cosim/CMakeLists.txt:1-127]`, `runner/src/cosim.c:1-158]`, `cosim/trace_recomp.py:1-60]()`

---

## 3. Cycle Accuracy & Watch (`tools/cyc_watch/`)

Axis-2 cycle accuracy validation ensures that the shared cycle cost model (`recompiler/snes_cycles.py` and `runner/src/snes/snes_cycles.h`) matches hardware and reference behavior [tools/cyc_watch/README.md:1-5]().

### Cycle Equivalence (`cyc_equiv.c`)
`cyc_equiv.c` compares the shared cost model against the independent LakeSnes `interp816` implementation opcode-by-opcode over directed sequences [tools/cyc_watch/README.md:7-13](). Known discrepancies (e.g., address page-cross handling on specific STA/LDA instructions) are documented against the 65816 datasheet authority [tools/cyc_watch/README.md:36-47]().

### `bsnes` Ground-Truth Hook
To validate cycle counts against an accuracy-grade external emulator, `bsnes_cycle_hook.patch` modifies libretro-bsnes to expose monotonic master-clock counters (`bsnes_total_guest_cycles()`) and CPU-cycle counters (`bsnes_total_cpu_cycles()`) alongside a two-anchor REGION latch (`bsnes_set_cyc_anchor`, `bsnes_get_anchor_cpu_cycles`) [tools/cyc_watch/README.md:83-134](), [tools/cyc_watch/bsnes_cycle_hook.patch:1-155](). `bsnes_cycles_probe.c` exercises these hooks to measure exact instruction execution costs on real ROM execution paths [tools/cyc_watch/README.md:112-120](), [tools/cyc_watch/bsnes_cycles_probe.c:1-137]().

Sources: `tools/cyc_watch/README.md:1-141]`, `tools/cyc_watch/bsnes_cycles_probe.c:1-137]`, `tools/cyc_watch/bsnes_cycle_hook.patch:1-155]()`

---

## 4. LLE Scheduler Co-Simulation & Task Differential

The Low-Level Emulation (LLE) scheduler campaign replaces host C HLE task-PC tables with compiled task bodies running directly under an LLE scheduler framework [docs/LLE_SCHEDULER.md:1-7](). 

### Fiber-Free Yield via NLR Unwind
Under LLE, yield primitives (such as one-frame and vblank yields) cannot rely on OS fibers (`SwitchToFiber`) because scheduler frames execute synchronously [docs/LLE_SCHEDULER.md:30-38](). Instead, `interp_bridge_lle_yield_unwind` issues a non-local return (NLR) sentinel (`RECOMP_RETURN_LLE_UNWIND_BASE`, `0x40000000`) that unwinds nested compiled call frames back to the scheduler bridge [docs/LLE_SCHEDULER.md:62-83](). The interpreter then resumes execution at the primitive's real ROM entry point [docs/LLE_SCHEDULER.md:46-51]().

### Differential Validation
Rich-CFG LLE-bounced execution is validated against LLE-interpreted execution using A-side vs A-side differential comparisons [docs/LLE_SCHEDULER.md:100-107](). Both execution paths execute identical guest instructions under the same scheduler, proving guest-state bit-exactness between interpreted and compiled task bodies [docs/LLE_SCHEDULER.md:100-107]().

Sources: `docs/LLE_SCHEDULER.md:1-107]()`

---

# Page: Diagnostic Scripts and Lua Bridge

# Diagnostic Scripts and Lua Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lua.yml](.github/workflows/lua.yml)
- [docs/BENCHMARKING.md](docs/BENCHMARKING.md)
- [docs/LUA_TCP.md](docs/LUA_TCP.md)
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- [runner/lua.cmake](runner/lua.cmake)
- [runner/src/benchmark.c](runner/src/benchmark.c)
- [runner/src/benchmark.h](runner/src/benchmark.h)
- [runner/src/lua_bridge.c](runner/src/lua_bridge.c)
- [runner/src/lua_bridge.h](runner/src/lua_bridge.h)
- [runner/src/ppu_dma_trace.c](runner/src/ppu_dma_trace.c)
- [tests/lua/CMakeLists.txt](tests/lua/CMakeLists.txt)
- [tests/lua/host.c](tests/lua/host.c)
- [tests/lua/test_bridge.py](tests/lua/test_bridge.py)
- [tools/align_scan.py](tools/align_scan.py)
- [tools/cfg_apply_audit_fixes.py](tools/cfg_apply_audit_fixes.py)
- [tools/cfg_exclude_range_audit.py](tools/cfg_exclude_range_audit.py)
- [tools/diag/cf_debt_asm_context.py](tools/diag/cf_debt_asm_context.py)
- [tools/diag/cf_debt_report.py](tools/diag/cf_debt_report.py)
- [tools/lua_tcp.py](tools/lua_tcp.py)
- [tools/sneslib/commands/screenshot.py](tools/sneslib/commands/screenshot.py)
- [tools/wram_diff.py](tools/wram_diff.py)

</details>



## Purpose and Scope

This page details the diagnostic tooling, automated triage scripts, divergence analysis utilities, and the opt-in Lua TCP bridge provided by the `snesrecomp` project. These facilities enable developers to audit generated control-flow debt, isolate divergence between recompiled binaries and reference emulators (such as `snesref`), inspect runtime WRAM evolution, execute headless Lua automation scripts compatible with a subset of the BizHawk API, and benchmark recompiled performance under controlled workloads.

---

## 1. Diagnostic and Triage Scripts (`tools/diag/` & `tools/sneslib`)

The `tools/diag/` directory houses static analysis and triage scripts designed to inspect generated C code (`src/gen_v2/*.c`) and pin down control-flow gaps where the recompiler emits comment fallbacks instead of full 65816 semantics.

### Control-Flow Debt Reporting (`cf_debt_report.py`)

`tools/diag/cf_debt_report.py` walks every generated source file in `src/gen_v2/` to detect comment-only markers representing unhandled control-flow constructs [tools/diag/cf_debt_report.py:1-34]. 

Key site types tracked in priority order:
- `CALL_INDIRECT`: Indirect subroutine calls (`JSR (abs,X)`) [tools/diag/cf_debt_report.py:12-14].
- `INDIRECT_GOTO`: Computed jumps.
- `UNRESOLVABLE_GOTO`: Cross-function or cross-bank jumps that cannot be resolved statically.
- `UNRESOLVED_STUB`: Invocations of functions defined in `unresolved_stubs_v2.c` [tools/diag/cf_debt_report.py:15-16].
- `BRK` / `COP` / `STP` / `WAI`: Comment-only break or processor halt markers [tools/diag/cf_debt_report.py:17].

The script parses function definitions using `RE_FUNC_DEF` and tracks block entry traces via `RE_BLOCK_TRACE` to attribute each debt site to its enclosing function and 24-bit source PC (`cpu_trace_block`) [tools/diag/cf_debt_report.py:53-60].

### Assembly Context and Bounds Heuristics (`cf_debt_asm_context.py`)

Companion script `tools/diag/cf_debt_asm_context.py` takes raw `CALL_INDIRECT` sites and builds a precise function decode graph using the native recompiler's v2 decoder modules (`recompiler/v2/decoder.py`) [tools/diag/cf_debt_asm_context.py:14-16]. 

It performs the following steps:
1. Loads configuration functions from bank configuration files via `load_cfg_funcs` [tools/diag/cf_debt_asm_context.py:97-121].
2. Decodes target functions via `decode_function` honoring REP/SEP flag propagation and cfg `end:` boundaries [tools/diag/cf_debt_asm_context.py:30-34].
3. Constructs a predecessor map by inverting `.successors` to walk backward from the `JSR` site along the immediate control-flow chain [tools/diag/cf_debt_asm_context.py:143-169].
4. Evaluates bounds-detection patterns (`CMP`, `CPX`, `AND` immediates, branch shape, and `ASL` ladders) to determine table cardinality and confidence scores [tools/diag/cf_debt_asm_context.py:7-11].

```mermaid
graph TD
    A["cf_debt_report.py"] -->|"Scans src/gen_v2/*.c"| B["Site Extraction"]
    B -->|"Extracts CALL_INDIRECT / UNRESOLVED_STUB"| C["cf_debt_asm_context.py"]
    C -->|"Imports recompiler/v2/decoder.py"| D["decode_function()"]
    D -->|"Builds FunctionDecodeGraph"| E["walk_back_chain()"]
    E -->|"Inverts .successors"| F["Predecessor Chain"]
    F -->|"Bounds Detection & Table Dump"| G["Static Confidence Score"]

    subgraph CodeEntitySpace
        D
        E
        E -->|DecodeKey| F
    end
```
*Sources: [tools/diag/cf_debt_report.py:1-168](), [tools/diag/cf_debt_asm_context.py:1-177]()*

### Screenshot and Capture CLI Utilities (`tools/sneslib`)

The `tools/sneslib` package provides task automation subcommands. Specifically, `tools/sneslib/commands/screenshot.py` implements window capture routines targeting either the reference emulator (`snesref` on port `4378`) or recompiled instances (`port 4377`), saving frame PNGs via win32 window handles (`find_smw_window`, `capture_window`) [tools/sneslib/commands/screenshot.py:20-73].

Sources: `tools/diag/cf_debt_report.py:1-544`, `tools/diag/cf_debt_asm_context.py:1-177`, `tools/sneslib/commands/screenshot.py:1-73`.

---

## 2. Divergence Analysis (`wram_diff.py` & `align_scan.py`)

When debugging divergence between recompiled executions and reference runs, trace-comparison scripts isolate the precise execution frame and memory address where state diverges.

### First-Divergence Finder (`wram_diff.py`)

`tools/wram_diff.py` processes JSONL per-frame WRAM change traces (comparing an oracle run against a recompiled run) [tools/wram_diff.py:1-5].
- Reconstructs full `$0000-$1FFF` WRAM state per frame for both data streams [tools/wram_diff.py:3-5].
- Masks power-on fill values (`snes9x=$55`, recompiled zero-init `$00`) on frame 1 to ignore unwritten memory regions [tools/wram_diff.py:32-39].
- Iterates through frames sequentially (`range(2, last + 1)`), flagging the earliest frame and lowest address where both sides have written differing values [tools/wram_diff.py:41-66].

### Alignment Scanner (`align_scan.py`)

`tools/align_scan.py` tests whether a mismatch stems from a frame offset (identical execution states shifted by a few frame ticks) or genuine divergence [tools/align_scan.py:1-7].
- Pinpoints a recompiled frame index $R$ and scans oracle frames $O$ across a range [tools/align_scan.py:27-33].
- Counts how many off-fill bytes written by the recompiled binary agree with the oracle versus those that genuinely disagree (where both wrote, but with different values) [tools/align_scan.py:36-44].
- Reports the optimal offset ($R - O$) maximizing agreement [tools/align_scan.py:43-44].

### Configuration Auditing (`cfg_apply_audit_fixes.py` & `cfg_exclude_range_audit.py`)

- `tools/cfg_apply_audit_fixes.py` scans generated C files for `RECOMP_WARN` annotations indicating control flow treated as returns, and automatically appends missing `end:XXXX` boundaries into bank configuration files (`recomp/bank<N>.cfg`) [tools/cfg_apply_audit_fixes.py:1-85].
- `tools/cfg_exclude_range_audit.py` decodes bytes inside `exclude_range` directives using `decode_insn` and `validate_decoded_insns` to classify whether excluded regions contain executable code or genuine data (`CODE_LOOKING` vs `DATA`) [tools/cfg_exclude_range_audit.py:1-99].

Sources: `tools/wram_diff.py:1-69`, `tools/align_scan.py:1-45`, `tools/cfg_apply_audit_fixes.py:1-173`, `tools/cfg_exclude_range_audit.py:1-142`.

---

## 3. Lua TCP Bridge Architecture (`runner/src/lua_bridge.c`, `tools/lua_tcp.py`)

The runner supports an opt-in Lua 5.4.9 interpreter embedded via `runner/lua.cmake` and activated by compiling with `-DSNESRECOMP_ENABLE_LUA=ON` and executing with `SNESRECOMP_LUA_PORT=<port>` [docs/LUA_TCP.md:1-13].

### Wire Protocol and Lifetime

The TCP server binds exclusively to `127.0.0.1`, accepting a single client connection [docs/LUA_TCP.md:115-116]. 
- **Commands:** One command per LF-terminated ASCII line (`eval HEX`, `run HEX`, `pause`, `resume`, `step N`, `reset`, `status`, `ping`) [docs/LUA_TCP.md:87-98]. Hex-encoding arguments for `eval` and `run` permits multiline Lua scripts without wire ambiguity [docs/LUA_TCP.md:91-93].
- **Responses:** Returned as a single JSON line containing execution status, frame counter, pause state, return values, and trapped errors [docs/LUA_TCP.md:89, 103-113].

```mermaid
graph TD
    A["Python Client tools/lua_tcp.py"] -->|"TCP Socket (Port 4380)"| B["lua_bridge.c (TCP Server)"]
    B -->|"Polls each frame"| C["lua_bridge_poll()"]
    C -->|"Executes VM"| D["Lua 5.4.9 Runtime"]
    D -->|"Read/Write WRAM / Joypad"| E["CpuState & g_ram"]
    C -->|"Wrapped frame hook"| F["lua_bridge_frame_start()"]
    C -->|"Frame completion"| G["lua_bridge_frame_end()"]

    subgraph CodeEntitySpace
        B --> lua_bridge_init
        C --> lua_bridge_poll
        F --> lua_bridge_frame_start
        G --> lua_bridge_frame_end
    end
```
*Sources: [docs/LUA_TCP.md:1-134], [runner/src/lua_bridge.c]()*

### Supported Compatibility Subset

The embedded Lua engine exposes a curated subset of the BizHawk Lua API [docs/LUA_TCP.md:3-4]:
- `memory` / `mainmemory`: Unsigned/signed 8/16/24/32-bit reads and writes (`read_u8`, `write_u8`, `readbyterange`, etc.) restricted to WRAM (`0..0x1ffff`) and low-bank mirrors [docs/LUA_TCP.md:34-46].
- `joypad`: Controller state overriding (`set`, `get`) for controllers 1 and 2 across 12 standard inputs [docs/LUA_TCP.md:39, 52-57].
- `event`: Frame lifecycle callbacks (`onframestart`, `onframeend`, registration management) capped at 64 active callbacks [docs/LUA_TCP.md:39, 70-73].
- `emu` / `client` / `console`: Frame counting, stepping (`frameadvance`), pause control, and logging (`console.log`) [docs/LUA_TCP.md:40-43].

Safety constraints limit VM execution: each evaluation or callback is bounded to 100,000 Lua instructions via an instruction hook, and live allocation is capped at 16 MiB [docs/LUA_TCP.md:82-85].

Sources: `docs/LUA_TCP.md:1-134`, `tools/lua_tcp.py:1-85`, `tests/lua/CMakeLists.txt:1-8`.

---

## 4. Performance Profiling and Benchmarking (`docs/PERFORMANCE.md`)

To track execution headroom across targets (including low-power hosts like the original Xbox), `snesrecomp` includes a benchmarking framework and continuous burn-down documentation [docs/PERFORMANCE.md:1-10].

### Benchmark Measurement Contract

Supported titles (such as Super Mario World and Mega Man X) implement a specialized invocation flag: `--benchmark <frames> <rom>` [docs/PERFORMANCE.md:24-26].
- Disables frame pacing, VSync, audio output, autosave mechanisms, and desktop launchers [docs/PERFORMANCE.md:25-26].
- Emits a machine-readable `SNESRECOMP_BENCHMARK` record upon completion [docs/PERFORMANCE.md:26].
- Enforces strict A/B testing methodology: order-balanced test pairs, fixed frame intervals reaching active gameplay, and independent verification of PPU/WRAM/APURAM hashes [docs/PERFORMANCE.md:57-76].

### Observability Rings and Forensics

To balance zero-overhead production performance with thorough debugging capabilities, forensic subsystems record data into circular buffers:
- **PPU & DMA History:** `runner/src/ppu_dma_trace.c` implements always-on per-frame WRAM word probes (`SNESRECOMP_HEARTBEAT_WRAM`), channel transfer logs, and snapshot rings (`PpuSnap`) to track hardware state without manual breakpoint setting [runner/src/ppu_dma_trace.c:1-58].
- **Audio Tracing:** Records DSP output samples, register writes, and host consumption events [docs/PERFORMANCE.md:38-40].

Sources: `docs/PERFORMANCE.md:1-137`, `runner/src/ppu_dma_trace.c:1-256`.

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/v2/emitter_helpers.py](recompiler/v2/emitter_helpers.py)
- [recompiler/v2/widths.py](recompiler/v2/widths.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/test_emitter_mask_shape.py](tests/test_emitter_mask_shape.py)
- [tools/lint_codegen_widths.py](tools/lint_codegen_widths.py)

</details>



## Purpose and Scope

The `snesrecomp` testing and CI infrastructure validates the static recompilation pipeline, runtime emulation correctness, and integration behavior. The test suite spans multiple validation tiers, ranging from static analysis and Python regression tests to C runtime execution, L3 divergence probes, and automated CI workflows.

This parent page provides a high-level overview of the test pyramid. For detailed breakdowns of specific test harnesses, phase gates, and workflow definitions, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "Test Pyramid & Code Entities"
        PyTests["tests/run_tests.py"]
        WidthLint["tools/lint_codegen_widths.py"]
        ShapeTests["tests/test_emitter_mask_shape.py"]
        EmitterHelpers["recompiler/v2/emitter_helpers.py"]
        WidthsModule["recompiler/v2/widths.py"]
        
        PyTests --> WidthLint
        PyTests --> ShapeTests
        ShapeTests --> EmitterHelpers
        WidthLint --> WidthsModule
    end
```
Sources: `tests/run_tests.py`, `tests/test_emitter_mask_shape.py`, `recompiler/v2/emitter_helpers.py`, `tools/lint_codegen_widths.py`, `recompiler/v2/widths.py`

---

## 7.1 Python and C Test Suites

The Python test suite acts as the primary regression gate for recompiler decoder outputs, IR structural transformations, and codegen emission properties. The test runner `tests/run_tests.py` executes a series of test modules, starting with width-mask linting gates to enforce canonical expression patterns [tests/run_tests.py:41-52](). 

Per-emitter mask shape tests (`tests/test_emitter_mask_shape.py`) assert that generated C code routes width-bound operands through canonical helper functions defined in `recompiler/v2/widths.py` and `recompiler/v2/emitter_helpers.py`.

For details, see [Python and C Test Suites](#7.1).

Sources: `tests/run_tests.py`, `tests/test_emitter_mask_shape.py`, `tools/lint_codegen_widths.py`, `recompiler/v2/widths.py`, `recompiler/v2/emitter_helpers.py`

---

## 7.2 L3 Divergence Probes and Golden Replays

L3 divergence probes provide fine-grained verification by comparing execution traces and state registers between recompiled functions and reference emulation benchmarks. These probes execute attract-demo golden replays and function-level comparisons to catch subtle deviation in processor state or memory access ordering.

For details, see [L3 Divergence Probes and Golden Replays](#7.2).

Sources: `tests/run_tests.py`

---

## 7.3 Accuracy Burndown, CPU Diff and Fuzzing

To track long-term parity against hardware behavior, the project maintains accuracy burndown metrics (`SNES_ACCURACY_BURNDOWN`), differential CPU test harnesses (`cpu_diff`), and automated fuzzers under `fuzz/` to target stale-shadow variables and edge cases in memory translation.

For details, see [Accuracy Burndown, CPU Diff and Fuzzing](#7.3).

Sources: `tests/run_tests.py`

---

## 7.4 CI Workflows and Release Packaging

Continuous integration is managed via GitHub Actions workflow definitions under `.github/workflows/` and generation scripts that assemble runtime libraries, execute test suites across platforms, and construct release packages.

```mermaid
graph TD
    subgraph "CI & Automation Pipeline"
        GenCI["generate_ci scripts"]
        Workflows[".github/workflows"]
        RunnerPy["tests/run_tests.py"]
        CShell["tests/run_c_tests.sh"]
        
        GenCI --> Workflows
        Workflows --> RunnerPy
        Workflows --> CShell
    end
```
Sources: `tests/run_tests.py`

For details, see [CI Workflows and Release Packaging](#7.4).

Sources: `tests/run_tests.py`

---

# Page: Python and C Test Suites

# Python and C Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/v2/emitter_helpers.py](recompiler/v2/emitter_helpers.py)
- [recompiler/v2/widths.py](recompiler/v2/widths.py)
- [runner/src/keybinds.c](runner/src/keybinds.c)
- [runner/src/keybinds.h](runner/src/keybinds.h)
- [runner/src/snes/joypad.c](runner/src/snes/joypad.c)
- [runner/src/snes/joypad.h](runner/src/snes/joypad.h)
- [tests/joypad/auto_joypad_test.c](tests/joypad/auto_joypad_test.c)
- [tests/joypad/keybinds_runner_layout_test.c](tests/joypad/keybinds_runner_layout_test.c)
- [tests/run_c_tests.sh](tests/run_c_tests.sh)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/test_emitter_mask_shape.py](tests/test_emitter_mask_shape.py)
- [tests/v2/test_emit_function_tail_call_past_end.py](tests/v2/test_emit_function_tail_call_past_end.py)
- [tests/v2/test_host_return_pc_guard.py](tests/v2/test_host_return_pc_guard.py)
- [tests/v2/test_prune_unresolved_indirect_goto.py](tests/v2/test_prune_unresolved_indirect_goto.py)
- [tools/lint_codegen_widths.py](tools/lint_codegen_widths.py)

</details>



## Purpose and Scope

Section 7.1 covers the foundational testing layers of `snesrecomp`: the Python regression and validation test suite (`tests/run_tests.py`), the static codegen lint gates (`tools/lint_codegen_widths.py`), the v2 recompiler phase-gate tests (`tests/v2/`), and the POSIX C regression runner (`tests/run_c_tests.sh`) along with its per-subsystem test harnesses. 

These suites form the middle tiers of the testing pyramid, ensuring that recompiler output correctness, width-mask discipline, structural emitter invariants, and runtime subsystem execution (PPU, DMA, interpreter, coprocessors) are verified mechanically before integration tests or L3 golden replays are executed.

---

## 1. Python Regression Test Runner and Codegen Linter

The Python test harness (`tests/run_tests.py`) discovers and runs a curated list of regression modules covering decoder invariants, emitter mask shapes, cycle models, and project setup workflows `[tests/run_tests.py:23-38]()`. 

Before any unit tests execute, the test runner enforces a load-bearing static lint gate: `tools/lint_codegen_widths.py` `[tests/run_tests.py:41-51]()`. This linter inspects `recompiler/v2/*.py` modules to mechanically reject raw width literals (`0xFF`, `0xFFFF`, `0x80`, etc.) and ad-hoc derivations, forcing all width-dependent code generation to flow through `recompiler/v2/widths.py` `[tools/lint_codegen_widths.py:1-121]`.

### Python Execution Flow

```mermaid
graph TD
    A["main()"] --> B["lint_codegen_widths.py"]
    B -->|"Exit != 0"| C["Abort Test Loop"]
    B -->|"Exit == 0"| D["Iterate TEST_MODULES"]
    D --> E["importlib.import_module"]
    E --> F["Execute test_* functions"]
    F -->|"AssertionError / Exception"| G["Record Failure Log"]
    F -->|"Pass"| H["Increment Passed Counter"]
    G --> I["Print Summary & Exit Code"]
    H --> I
```
Sources: `[tests/run_tests.py:41-84]`, `[tools/lint_codegen_widths.py:38-120]()`

---

## 2. V2 Phase Gates and Structural Emitter Tests

The v2 recompiler regression tests under `tests/v2/` and `tests/test_emitter_mask_shape.py` validate structural code emission, stack-op micro-patterns, return PC guards, tail-call generation past function boundaries, and variant pruning semantics.

### Key Structural Test Modules

*   **`test_emitter_mask_shape.py`**: Asserts that individual C emitters (`_emit_alu`, `_emit_shift`, `_emit_bittest`, etc.) correctly incorporate canonical width masks from `widths.py` and helper routines `[tests/test_emitter_mask_shape.py:1-173]()`.
*   **`test_host_return_pc_guard.py`**: Validates guard conditions for guest code that alters return addresses on the stack, ensuring correct routing between AOT execution tiers and interpreter bridges `[tests/v2/test_host_return_pc_guard.py:1-116]()`.
*   **`test_emit_function_tail_call_past_end.py`**: Pins tail-call generation when a function falls through or branches past its CFG boundary into a known sibling function entry `[tests/v2/test_emit_function_tail_call_past_end.py:1-159]()`.
*   **`test_prune_unresolved_indirect_goto.py`**: Ensures that wrong-width variant clones resulting in unhandled trap markers (`unresolved IndirectGoto`, `BRK`, `COP`) are correctly detected as stub markers and pruned by `v2_regen.py` `[tests/v2/test_prune_unresolved_indirect_goto.py:1-151]()`.

### V2 Emitter Validation Map

```mermaid
graph TD
    subgraph PythonCodegen ["Python Codegen Validation Space"]
        W["widths.py"]
        EH["emitter_helpers.py"]
        CG["codegen.py"]
    end

    subgraph ValidationGates ["Test Gate Space"]
        L["lint_codegen_widths.py"]
        TS["test_emitter_mask_shape.py"]
        TG["test_host_return_pc_guard.py"]
        TC["test_emit_function_tail_call_past_end.py"]
    end

    W --> L
    EH --> TS
    CG --> TG
    CG --> TC
```
Sources: `[recompiler/v2/widths.py:1-100]()`, `[recompiler/v2/emitter_helpers.py:1-133]()`, `[tests/test_emitter_mask_shape.py:1-55]()`, `[tests/v2/test_emit_function_tail_call_past_end.py:58-85]()`

---

## 3. C Runtime and ROM-Free Regression Suites (`tests/run_c_tests.sh`)

The POSIX shell script `tests/run_c_tests.sh` compiles and executes a series of isolated, ROM-free C test binaries under `build/c-tests` (`$OUT`) `[tests/run_c_tests.sh:1-173]()`. These harnesses test core runtime components without loading a full SNES ROM image.

### Build and Test Matrix

The script configures `gcc` / `clang` with strict warnings (`-std=c11 -Wall -Wextra -Werror -O1`) and builds test executables for each subsystem:

1.  **Launcher & File Paths**: Validates ini parsing, rom verification (`rom_image_verify.c`), path derivation, and caching (`launcher_test.c`).
2.  **PPU Rendering Limits & Widescreen Bands**: Tests sprite limits, world-mirror bands, and elastic anchor bands (`ppu_sprite_limit_test.c`, `ppu_world_mirror_test.c`, `ppu_elastic_band_test.c`) `[tests/run_c_tests.sh:33-49]()`.
3.  **DMA & HDMA Timing**: Validates DMA register interactions and HDMA timing constraints (`hdma_test.c`, `hdma_timing_test.c`) `[tests/run_c_tests.sh:51-79]()`.
4.  **Fiber Snapshots**: Tests platform-specific context switching (`fiber_compat.c`) for rewindable execution positions (`fiber_snapshot_test.c`) `[tests/run_c_tests.sh:81-89]()`.
5.  **65816 Interpreter & Bridge**: Verifies `interp816.c`, tier-2 capture (`tier2_capture_test.c`), and execution bridging (`bridge_test.c`) `[tests/run_c_tests.sh:91-116]()`.
6.  **Coprocessors & Peripherals**: Runs header, firmware, and HLE tests for DSP-1 (`dsp1.c`, `dsp1_hle.c`), SA-1 (`sa1.c`), and controller keybind mappings `[tests/run_c_tests.sh:118-173]()`.

Sources: `[tests/run_c_tests.sh:1-173]()`

---

## 4. Per-Subsystem C Test Harnesses

Individual subsystem test directories contain targeted regression assets. A prominent example is the joypad and runner layout test suite (`tests/joypad/keybinds_runner_layout_test.c`), which prevents layout translation bugs between the desktop host configuration and the runner execution seat `[tests/joypad/keybinds_runner_layout_test.c:1-58]()`.

### Keybind Runner Layout Verification

As detailed in `runner/src/keybinds.h`, the codebase maintains two distinct 12-bit button masks:
*   `keybinds_read_player()`: Returns a keyboard-local layout for the desktop host remap table (where bit 4 is `Right`) `[runner/src/keybinds.h:18-33]()`.
*   `keybinds_read_player_runner()`: Returns the runner's seat layout passed directly to `RtlRunFrame` (where bit 4 is `Up`, matching the automatic-joypad word format at `$4218`/`$4219`) `[runner/src/keybinds.h:60-74]()`.

The harness `keybinds_runner_layout_test.c` explicitly asserts each button bitmapping and direction pair to prevent silent bit-swap regressions `[tests/joypad/keybinds_runner_layout_test.c:1-58]()`.

### C Runtime Subsystem Test Architecture

```mermaid
graph TD
    subgraph ShellScript ["Execution Script"]
        SH["tests/run_c_tests.sh"]
    end

    subgraph CTestBinaries ["C Test Executables"]
        LT["launcher_test"]
        PT["ppu_sprite_limit_test"]
        DT["hdma_timing_test"]
        FT["fiber_snapshot_test"]
        IT["interp816_test"]
        BT["bridge_test"]
        KT["keybinds_runner_layout_test"]
    end

    subgraph CodebaseModules ["Runtime Code Entities"]
        L["runner/src/launcher.c"]
        P["runner/src/snes/ppu.c"]
        D["runner/src/snes/dma.c"]
        FC["runner/src/desktop/fiber_compat.c"]
        I8["runner/src/snes/interp816.c"]
        IB["runner/src/snes/interp_bridge.c"]
        KB["runner/src/keybinds.c"]
    end

    SH --> LT --> L
    SH --> PT --> P
    SH --> DT --> D
    SH --> FT --> FC
    SH --> IT --> I8
    SH --> BT --> IB
    SH --> KT --> KB
```
Sources: `[tests/run_c_tests.sh:18-116]()`, `[tests/joypad/keybinds_runner_layout_test.c:27-58]()`, `[runner/src/keybinds.h:38-74]()`

---

# Page: L3 Divergence Probes and Golden Replays

# L3 Divergence Probes and Golden Replays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/l3/_probe_1c26_wram.py](tests/l3/_probe_1c26_wram.py)
- [tests/l3/_probe_1c3e_writes.py](tests/l3/_probe_1c3e_writes.py)
- [tests/l3/_probe_28d8_source.py](tests/l3/_probe_28d8_source.py)
- [tests/l3/_probe_first_divergence_post_sync.py](tests/l3/_probe_first_divergence_post_sync.py)
- [tests/l3/_probe_invoke_bufl1.py](tests/l3/_probe_invoke_bufl1.py)
- [tests/l3/_probe_invoke_forced.py](tests/l3/_probe_invoke_forced.py)
- [tests/l3/_probe_koopa_sprite_diff.py](tests/l3/_probe_koopa_sprite_diff.py)
- [tests/l3/_probe_koopa_sprite_mem.py](tests/l3/_probe_koopa_sprite_mem.py)
- [tests/l3/_probe_koopa_status_writes.py](tests/l3/_probe_koopa_status_writes.py)
- [tests/l3/_probe_koopa_x_at_loop.py](tests/l3/_probe_koopa_x_at_loop.py)
- [tests/l3/_probe_levelmode.py](tests/l3/_probe_levelmode.py)
- [tests/l3/_probe_state_sync_phase_pinned.py](tests/l3/_probe_state_sync_phase_pinned.py)
- [tests/l3/_verify_find_first_divergence.py](tests/l3/_verify_find_first_divergence.py)
- [tests/l3/_verify_hdma_in_frame_history.py](tests/l3/_verify_hdma_in_frame_history.py)
- [tests/l3/_verify_interrupt_state.py](tests/l3/_verify_interrupt_state.py)
- [tests/l3/_verify_readram_unclamped.py](tests/l3/_verify_readram_unclamped.py)
- [tests/l3/capture_attract_demo_golden.py](tests/l3/capture_attract_demo_golden.py)
- [tests/l3/capture_fixture.py](tests/l3/capture_fixture.py)
- [tests/l3/demo_sync.py](tests/l3/demo_sync.py)
- [tests/l3/harness.py](tests/l3/harness.py)
- [tests/l3/run_l3.py](tests/l3/run_l3.py)
- [tests/l3/test_attract_demo_golden.py](tests/l3/test_attract_demo_golden.py)
- [tests/l3/test_per_function.py](tests/l3/test_per_function.py)
- [tests/l3/test_sanity.py](tests/l3/test_sanity.py)

</details>



### Purpose and Scope
The `tests/l3` test suite provides high-fidelity, per-function behavioral equivalence testing and integration-level state verification between recompiled SNES binaries (`smw.exe`) and reference emulators (such as the embedded snes9x oracle build). Unlike unit tests that validate isolated compiler passes, L3 tests execute compiled C functions directly against reference interpretation loops to isolate codegen errors, register allocation faults, and hardware-state divergences.

Sources: [tests/l3/harness.py:1-17]()

---

## 1. The L3 Harness Architecture (`tests/l3/harness.py`)

The test harness manages dual process execution of the recompiled target and the oracle reference binary over local TCP sockets. It handles binary launching, port coordination via `DebugClient`, WRAM/VRAM snapshot extraction, and differential analysis.

```mermaid
graph TD
    subgraph "Python Harness Space"
    A["run_stubbed / run_func"] --> B["DebugClient port:4377"]
    A --> C["DebugClient port:4378"]
    end

    subgraph "Process Execution Space"
    B -->|"TCP JSON-RPC"| D["RECOMP_EXE smw.exe"]
    C -->|"TCP JSON-RPC"| E["ORACLE_EXE smw.exe"]
    end

    subgraph "Verification State"
    D --> F["snapshot wram vram"]
    E --> G["snapshot wram vram"]
    F --> H["diff_snapshots"]
    G --> H
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: L3 Harness Dual-Process Execution and Snapshot Flow.*

Sources: [tests/l3/harness.py:32-157]()

### Process Management and TCP Communication
The harness locates both binaries relative to the repository root, ensuring the recompiled binary runs on port `4377` and the oracle binary runs on port `4378` [tests/l3/harness.py:32-38](). The `DebugClient` class establishes a TCP socket connection, strips banners, and serializes commands into line-delimited JSON-RPC requests [tests/l3/harness.py:104-114]().

```python
class DebugClient:
    def __init__(self, port: int):
        self.port = port
        self.sock = socket.create_connection(('127.0.0.1', port), timeout=600)
        self.f = self.sock.makefile('rwb')
        self.f.readline()  # consume banner

    def cmd(self, line: str) -> dict:
        self.sock.sendall((line + '\n').encode())
        return json.loads(self.f.readline())
```
Sources: [tests/l3/harness.py:104-114]()

### Snapshots and Region Differencing
To evaluate equivalence, `snapshot()` extracts the complete 128KB WRAM region via `read_ram` chunking and 64KB VRAM data via `dump_vram` [tests/l3/harness.py:124-152](). `diff_snapshots()` scans these byte arrays and returns a structured list of differing offsets and values, capped at 4096 entries per region [tests/l3/harness.py:160-178]().

Sources: [tests/l3/harness.py:124-178]()

---

## 2. Per-Function Behavioral Equivalence Testing (`tests/l3/test_per_function.py`)

Input-injection tests validate specific recompiled functions by seeding WRAM and CPU registers, invoking the routine directly on both sides, and verifying expected write regions without requiring full savestate replays [tests/l3/test_per_function.py:1-11]().

```mermaid
graph LR
    subgraph "Input Injection"
    I["inputs dict wram setup"] --> R["CPU regs db, dp, pb, p"]
    end

    subgraph "Direct Invocation"
    R --> J["invoke_recomp / emu invoke"]
    end

    subgraph "Assertion Gate"
    J --> K["expected_writes window"]
    K --> L["diffs == empty ? PASS : FAIL"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Per-Function Input-Injection Test Pipeline.*

Sources: [tests/l3/test_per_function.py:1-12]()

### Regression Pinning Examples
Per-function tests act as regression guards for complex codegen bugs:
* **3N Multiplier Pattern (`test_HandleLevelTileAnimations_three_times_pattern`)**: Pins the fix where pointer table stride calculations (`LDA EffFrame ; AND #$07 ; STA _0 ; ASL A ; ADC _0`) correctly computed `3N` instead of improperly folding into a `4N` variable layout [tests/l3/test_per_function.py:21-50]().
* **VRAM Graphics Uploads (`test_UploadPlayerGFX_populates_bg_chr_regions`)**: Verifies count-driven VRAM DMA loops and `DynGfxTilePtr` buffer propagation into VRAM regions `$6000` and `$6100` [tests/l3/test_per_function.py:70-137]().

Sources: [tests/l3/test_per_function.py:21-137]()

---

## 3. Attract Demo Golden Replays and State-Sync

Absolute frame-number comparisons fail because recompilation boots without BIOS emulation overhead, causing the recompiled binary and reference emulator to reach specific game states at different wall-clock frame numbers [tests/l3/capture_attract_demo_golden.py:7-13](). L3 addresses this using state-based synchronization and demo-phase alignment.

```mermaid
graph TD
    subgraph "Capture & Replay Pipeline"
    A["ORACLE_EXE smw.exe"] --> B["capture_attract_demo_golden.py"]
    B --> C["attract_demo_golden.json Schema v2"]
    C --> D["test_attract_demo_golden.py"]
    E["RECOMP_EXE smw.exe"] --> D
    end

    subgraph "State-Sync Logic"
    D --> F["advance_until_mode GameMode == X"]
    F --> G["step dwell_frames N"]
    G --> H["snapshot WATCH_ADDRS"]
    H --> I["Compare Oracle vs Recomp"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Attract Demo Golden Capture and State-Sync Replay Flow.*

Sources: [tests/l3/capture_attract_demo_golden.py:1-50](), [tests/l3/test_attract_demo_golden.py:1-25]()

### Golden Capture and Checkpoints
`capture_attract_demo_golden.py` runs against the Oracle build, advancing until specific `GameMode` targets (such as title screen mode `0x07`) are reached, dwelling for a configured number of frames, and recording key player state addresses into `attract_demo_golden.json` [tests/l3/capture_attract_demo_golden.py:39-78]().

| Checkpoint Name | Target Game Mode (`$0100`) | Dwell Frames | Purpose |
|-----------------|-----------------------------|--------------|---------|
| `title_dwell_30` | `0x07` | 30 | Title screen initialization phase |
| `title_dwell_90` | `0x07` | 90 | Early demo input progression |
| `title_dwell_180` | `0x07` | 180 | Mid demo movement verification |
| `title_dwell_300` | `0x07` | 300 | Complex sprite interaction phase |
| `title_dwell_480` | `0x07` | 480 | Advanced demo script state |

Sources: [tests/l3/capture_attract_demo_golden.py:44-50]()

### Demo-Phase Alignment (`demo_sync.py`)
To prevent drift caused by cold-boot initialization differences, `demo_sync.py` inspects the engine's internal phase tracker registers: `TitleInputIndex` (`$1DF4`) and `VariousPromptTimer` (`$1DF5`) [tests/l3/demo_sync.py:28-32](). The synchronization loop steps the lagging side until both phase registers match precisely, ensuring identical demo input sequences [tests/l3/demo_sync.py:83-125]().

```python
def sync_demo_phase(sock, f, max_extra_steps: int = 3000,
                    verbose: bool = False) -> dict:
    rec_phase = _read_demo_phase(sock, f, 'rec')
    emu_phase = _read_demo_phase(sock, f, 'emu')
    
    extra_rec = extra_emu = 0
    while rec_phase != emu_phase and (extra_rec + extra_emu) < max_extra_steps:
        if _phase_lt(rec_phase, emu_phase):
            _step(sock, f, 'rec'); extra_rec += 1
            rec_phase = _read_demo_phase(sock, f, 'rec')
        else:
            _step(sock, f, 'emu'); extra_emu += 1
            emu_phase = _read_demo_phase(sock, f, 'emu')
            
    return {'rec_phase': rec_phase, 'emu_phase': emu_phase, 'synced': (rec_phase == emu_phase)}
```
Sources: [tests/l3/demo_sync.py:83-125]()

---

## 4. Divergence Investigation Probe Conventions

When state discrepancies occur between recompilation and reference runs, developers write ad-hoc diagnostic probes under `tests/l3/` adhering to standard conventions:
1. **Process Control**: Automatic task killing (`taskkill /F /IM smw.exe`) and dual-binary launching with `--paused` flags [tests/l3/_probe_levelmode.py:10-24]().
2. **Targeted RAM Dumps**: Inspecting localized WRAM windows (e.g., Layer 1 tile buffers, sprite status tables, or palette memory settings) [tests/l3/_probe_levelmode.py:53-74](), [tests/l3/_probe_koopa_sprite_diff.py:40-61]().
3. **Direct Function Invocations**: Using `invoke_recomp` commands over the debug client to execute specific recompiled functions when paused at identical instruction states [tests/l3/_probe_invoke_bufl1.py:77-82]().
4. **Instruction and WRAM Tracing**: Arming `trace_insn` and `trace_wram` ring buffers to capture exact execution traces and writer attribution during divergence frames [tests/l3/_probe_koopa_status_writes.py:47-50](), [tests/l3/_probe_koopa_x_at_loop.py:35-38]().

Sources: [tests/l3/_probe_levelmode.py:10-74](), [tests/l3/_probe_invoke_bufl1.py:77-82](), [tests/l3/_probe_koopa_status_writes.py:47-50]()

---

# Page: Accuracy Burndown, CPU Diff and Fuzzing

# Accuracy Burndown, CPU Diff and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SNES_ACCURACY_BURNDOWN.md](SNES_ACCURACY_BURNDOWN.md)
- [_triage/check_fuzz_status.py](_triage/check_fuzz_status.py)
- [fuzz/_harness_c.py](fuzz/_harness_c.py)
- [fuzz/_msvc.py](fuzz/_msvc.py)
- [fuzz/v2_stale_shadow.py](fuzz/v2_stale_shadow.py)
- [fuzz/v2_stale_shadow_demo_catches_bug.py](fuzz/v2_stale_shadow_demo_catches_bug.py)
- [runner/src/recomp_hw.c](runner/src/recomp_hw.c)
- [runner/src/recomp_hw.h](runner/src/recomp_hw.h)
- [tests/cpu_diff/cpu_diff.c](tests/cpu_diff/cpu_diff.c)
- [tests/cpu_diff/cpu_diff.h](tests/cpu_diff/cpu_diff.h)
- [tests/cpu_diff/gen_ops.py](tests/cpu_diff/gen_ops.py)
- [tests/cpu_diff/run.ps1](tests/cpu_diff/run.ps1)
- [tests/l3/_probe_loop_1928.py](tests/l3/_probe_loop_1928.py)
- [tests/l3/_probe_upload_branch_5b.py](tests/l3/_probe_upload_branch_5b.py)

</details>



## Purpose and Scope

This page documents the verification infrastructure used to ensure semantic and cycle-accurate execution in `snesrecomp`. It covers the living scorecard (`SNES_ACCURACY_BURNDOWN.md`), the instruction-level differential harness (`tests/cpu_diff/`), and multi-instruction fuzzing frameworks (`fuzz/v2_stale_shadow.py`) designed to catch subtle cross-mode transition and stale-shadow bugs.

---

## 1. The Accuracy Burndown Framework

The accuracy burndown model adapts the 7-axis methodology from `psxrecomp` to SNES static recompilation [SNES_ACCURACY_BURNDOWN.md:1-4]. The primary directive is that every axis must achieve faithful hardware behavior, including cycle accuracy, rather than merely being "good enough to run" a specific target game [SNES_ACCURACY_BURNDOWN.md:12-15].

### Core Principles
1. **Reference Shelf, Not Self-Agreement:** An axis is considered accurate only when cross-referenced against external references (such as fullsnes/anomie register documentation, bsnes Accuracy source code, or hardware test ROMs) and runtime-validated against an accuracy-grade oracle [SNES_ACCURACY_BURNDOWN.md:31-39].
2. **First-Divergence on State Surfaces:** Debugging targets WRAM, VRAM, or audio sample divergences rather than final visible symptoms [SNES_ACCURACY_BURNDOWN.md:40-42].
3. **Always-On Ring Buffers:** Probes query persistent ring buffers rather than relying on arm-then-capture workflows [SNES_ACCURACY_BURNDOWN.md:43-45].

### Oracle and Measurement Stack
* **State / Divergence:** `tools/snesref` combined with the **bsnes Accuracy** libretro core (`bsnes_libretro.dll`), providing an accuracy-grade reference implementing byuu's cycle-exact S-DSP [SNES_ACCURACY_BURNDOWN.md:48-51].
* **Cycle Timing:** A patched libretro/bsnes exporting `bsnes_total_guest_cycles()` via a monotonic master-clock counter at the `CPU::stepOnce` chokepoint [SNES_ACCURACY_BURNDOWN.md:52].

Sources: `SNES_ACCURACY_BURNDOWN.md:1-58`

---

## 2. Instruction Semantics and Codegen Differential Harness (`tests/cpu_diff/`)

Static recompiled code cannot easily be tested via a standard test ROM during early bring-up. To validate 65816 instruction semantics across all addressing modes and `(M,X)` width states without running a full game ROM, the project implements a per-opcode differential harness under `tests/cpu_diff/` [SNES_ACCURACY_BURNDOWN.md:74-82].

### Architecture of `cpu_diff`

```mermaid
graph TD
  sub_gen["gen_ops.py"] -->|emits C funcs| src_ops["gen_ops.c"]
  src_ops -->|compiled by| harness_exe["cpu_diff.exe"]
  harness_src["cpu_diff.c"] -->|drives| harness_exe
  interp_ref["interp816.h"] -->|reference step| harness_exe
  harness_exe -->|diffs registers and flags| report["Diff Results"]
```

Sources: `tests/cpu_diff/cpu_diff.c:1-120`, `tests/cpu_diff/gen_ops.py:1-57`, `tests/cpu_diff/run.ps1:1-25`

### Implementation Details
* **Code Generation (`gen_ops.py`):** Uses the v2 recompiler emitter (`v2.emit_function`) to translate individual opcodes followed by an `RTS` instruction at address `$00:8000` into C functions [tests/cpu_diff/gen_ops.py:1-19, 48-52].
* **Harness Execution (`cpu_diff.c`):** Sets an identical randomized CPU state for both the recompiled function and the reference interpreter (`interp816`), executes one step on each, and compares registers and flags [tests/cpu_diff/cpu_diff.c:6-15, 132-146].
* **Bus Separation & Mirror Canonicalization:** Uses separate memory buffers (`RAM` for recompiled code, `RAM2` for `interp816`) restored from a reference template (`REF`) each iteration [tests/cpu_diff/cpu_diff.c:26-38, 135-141]. The `mapa()` function maps SNES low-WRAM mirrors (`$00-$3F/$80-$BF:0000-1FFF` and `$7E:0000-1FFF`) to a single physical location, ensuring consistent memory access behavior between the recompiler and interpreter [tests/cpu_diff/cpu_diff.c:39-48].

Sources: `tests/cpu_diff/cpu_diff.c:1-146`, `tests/cpu_diff/gen_ops.py:1-57`, `tests/cpu_diff/cpu_diff.h:1-25`

---

## 3. Fuzzing Pipelines and Stale-Shadow Detection (`fuzz/`)

While single-instruction harnesses check isolated instruction outputs, multi-instruction sequences can expose state threading and mode-transition bugs (such as stale register shadow values across `REP`/`SEP` instruction width changes) [fuzz/v2_stale_shadow.py:1-15].

### Fuzzing Pipeline Architecture

```mermaid
graph TD
  fuzz_script["v2_stale_shadow.py"] -->|lowers and emits C body| harness_mod["_harness_c.py:V2_PROLOGUE"]
  harness_mod -->|writes source| msvc_pipe["_msvc.py:compile_c_to_exe"]
  msvc_pipe -->|invokes cl.exe via vcvars64| build_exe["fuzz.exe"]
  build_exe -->|runs and outputs JSONL| json_parser["_msvc.py:run_capturing_jsonl"]
  json_parser -->|asserts post-state| results["Test Verdict"]
```

Sources: `fuzz/v2_stale_shadow.py:1-47`, `fuzz/_msvc.py:1-120`, `fuzz/_harness_c.py:76-137`

### Key Components
* **C Harness Boilerplate (`_harness_c.py`):** Defines `BASE_PROLOGUE`, `V1_PROLOGUE`, and `V2_PROLOGUE`. `V2_PROLOGUE` mirrors the layout of `CpuState` from `runner/src/cpu_state.h`, ensuring that any field rename or removal breaks fuzz harness compilation as an immediate warning [fuzz/_harness_c.py:1-20, 76-105]. It also provides inline typed register accessors (`cpu_read_a_m`, `cpu_write_a_m`, etc.) and flag mirror conversion functions (`cpu_p_to_mirrors`, `cpu_mirrors_to_p`) [fuzz/_harness_c.py:116-175].
* **MSVC Compile-Run Pipeline (`_msvc.py`):** Automates writing generated C sources to temporary directories, invoking Microsoft Visual C++ (`cl.exe`) via `vcvars64.bat`, executing the resulting binary, and parsing JSON-line stdout structures containing post-execution states [fuzz/_msvc.py:1-120].
* **Multi-Instruction Stale-Shadow Fuzzing (`v2_stale_shadow.py`):** Evaluates curated multi-instruction snippets (such as `XBA` after `REP` width switches or Stripe Image parsing sequences) against expected post-states to prevent regressions like the SMW stripe-image corruption bug [fuzz/v2_stale_shadow.py:59-161].

Sources: `fuzz/v2_stale_shadow.py:1-161`, `fuzz/_harness_c.py:1-175`, `fuzz/_msvc.py:1-120`

---

# Page: CI Workflows and Release Packaging

# CI Workflows and Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-release.yml](.github/workflows/cli-release.yml)
- [.github/workflows/native-analyzer.yml](.github/workflows/native-analyzer.yml)
- [LICENSE](LICENSE)
- [docs/LOCAL_CODEGEN_SDK.md](docs/LOCAL_CODEGEN_SDK.md)
- [docs/ci/README.md](docs/ci/README.md)
- [host/snesrecomp_codegen_host.c](host/snesrecomp_codegen_host.c)
- [host/snesrecomp_codegen_host.h](host/snesrecomp_codegen_host.h)
- [recompiler-rs/.cargo/config.toml](recompiler-rs/.cargo/config.toml)
- [recompiler-rs/Cargo.toml](recompiler-rs/Cargo.toml)
- [runner/src/setup_host_dispatch.c](runner/src/setup_host_dispatch.c)
- [snesrecomp_cli.py](snesrecomp_cli.py)
- [tests/test_generate_ci.py](tests/test_generate_ci.py)
- [tests/v2/test_cli_imports.py](tests/v2/test_cli_imports.py)
- [tests/v2/test_variant_mirror_naming.py](tests/v2/test_variant_mirror_naming.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/build_cli.py](tools/build_cli.py)
- [tools/ci/bundle_runtime_libs.sh](tools/ci/bundle_runtime_libs.sh)
- [tools/ci/record_pins.sh](tools/ci/record_pins.sh)
- [tools/ci/stage_setup_host.sh](tools/ci/stage_setup_host.sh)
- [tools/generate_ci.ps1](tools/generate_ci.ps1)
- [tools/generate_ci.py](tools/generate_ci.py)
- [tools/generate_ci.sh](tools/generate_ci.sh)
- [tools/new_project/templates/package_release.sh.in](tools/new_project/templates/package_release.sh.in)
- [tools/new_project/templates/release.yml.in](tools/new_project/templates/release.yml.in)
- [tools/smoke_cli_package.py](tools/smoke_cli_package.py)

</details>



## Purpose and Scope

This section details the continuous integration (CI) pipelines, automation scripts, and release packaging mechanics for `snesrecomp`. Because recompiled C code (`src/gen/*.c`) is derived directly from copyrighted ROM bytes, it is never committed to version control, stored in CI artifacts, or distributed in standard release archives. Instead, release pipelines construct **setup packs**—lean distribution archives containing a headless setup host (`-DSNESRECOMP_SETUP_HOST=ON`), integration tools, and the game's source repository [docs/ci/README.md:14-48](). On the player's machine, the local host runtime verifies a user-provided ROM, invokes the recompiler, compiles the generated source code via CMake, and relaunches into the fully playable game [docs/LOCAL_CODEGEN_SDK.md:56-74]().

---

## 1. GitHub Actions Workflows and CI Automation

The project relies on GitHub Actions for multi-platform compilation, validation of the native Rust analyzer (`recompiler-rs`), and manual release publishing [.github/workflows/native-analyzer.yml:1-32](), [tools/new_project/templates/release.yml.in:34-64]().

### Native Analyzer and Compatibility Workflows

The `.github/workflows/native-analyzer.yml` workflow compiles the native Rust analyzer (`snesrecomp-analyze`) across Linux, Windows, and macOS, and verifies it against the Python translation pipeline [.github/workflows/native-analyzer.yml:13-58]().

* **Triggers**: Pull requests, pushes to `main`, and manual dispatch [.github/workflows/native-analyzer.yml:3-8]().
* **Matrix Strategy**: Builds for `ubuntu-latest`, `windows-latest`, and `macos-latest` [.github/workflows/native-analyzer.yml:15-31]().
* **Validation Steps**: Runs `rustup`, executes cargo formatting/clippy checks, compiles via `tools/build_native_analyzer.py --test`, executes Python unit tests (`tests/run_tests.py`), and runs C runtime tests (`tests/run_c_tests.sh`) [.github/workflows/native-analyzer.yml:39-58]().

### Manual Release Workflow

Releases are strictly human-triggered to prevent automated runs from consuming excessive build minutes or conflicting with bulk packaging operations [tools/new_project/templates/release.yml.in:5-9](). The workflow template `tools/new_project/templates/release.yml.in` defines the official release process:

1. **Preflight Stage**: Validates framework submodules against `framework_pins.txt` (when `--verify-pins` is enabled) and determines the semantic version (`X.Y.Z`) from git tags or the `VERSION` file [tools/new_project/templates/release.yml.in:77-159]().
2. **Build Matrix**: Compiles the setup host across `ubuntu-24.04`, `windows-2022`, and `macos-15` runners [tools/new_project/templates/release.yml.in:161-173]().
3. **Publication**: Automatically tags the commit and publishes a GitHub Release containing platform-specific setup zip archives and checksums (`SHA256SUMS`) [tools/new_project/templates/release.yml.in:11-18]().

Sources: [.github/workflows/native-analyzer.yml:1-73](), [tools/new_project/templates/release.yml.in:1-173](), [docs/ci/README.md:1-123]()

---

## 2. CI Generation and Scaffolding Scripts

Project configurations and CI scripts can be generated or updated using tooling located under `tools/` and `tools/ci/`. 

* **`tools/generate_ci.py` (and associated shell/PowerShell stubs)**: Automates the creation and synchronization of project CI workflows and build templates from upstream framework definitions.
* **`tools/ci/record_pins.sh`**: Enumerates and records git submodule revisions, ensuring reproducibility across builds or failing when drift is detected against `framework_pins.txt` [docs/ci/README.md:106]().
* **`tools/ci/fetch_toolchain.sh`**: Downloads and unpacks the pinned `cmake-clang-v1` toolchain package from `TechnicallyComputers/retcomm-toolchains`, caching artifacts via GitHub Actions cache to accelerate subsequent builds [docs/ci/README.md:107]().

Sources: [tools/generate_ci.py](), [docs/ci/README.md:100-112]()

---

## 3. Setup Packs and Release Packaging Architecture

Release packaging is orchestrated via `tools/ci/stage_setup_host.sh` and wrapped per-project by `tools/new_project/templates/package_release.sh.in` [tools/ci/stage_setup_host.sh:1-30](), [tools/new_project/templates/package_release.sh.in:1-20]().

### Mechanics of `stage_setup_host.sh`

The staging script validates that the provided build directory was configured with `-DSNESRECOMP_SETUP_HOST=ON`, ensuring that generated code is absent and dispatch tables are stubbed out via `runner/src/setup_host_dispatch.c` [tools/ci/stage_setup_host.sh:109-117](), [docs/ci/README.md:14-29]().

```mermaid
graph TD
    A[StartStage] --> B[CheckBuildDir: SNESRECOMP_SETUP_HOST=ON]
    B --> C[CopyExecutable: EXE_NAME]
    C --> D[StageAssets: assets/fonts]
    D --> E[StageRuntimeDirs: mods/, translations/]
    E --> F[CopyGitSourceTree: git ls-files]
    F --> G[WriteSourceRevisions: SOURCE_REVISIONS]
    G --> H[ValidateMissingGen: Ensure No src/gen]
    H --> I[ZipStageArchive: dist/ZIP_PREFIX-VERSION-ARTIFACT.zip]
```
*Figure 1: Setup pack generation flow implemented in `tools/ci/stage_setup_host.sh`.*

#### Staged Asset Rules
* **Included**: The setup executable, launcher font/boxart assets, runtime directories (`mods/`, `translations/`), the complete tracked source tree (including submodules), `README.txt`, `VERSION`, and `SOURCE_REVISIONS` [docs/ci/README.md:33-41]().
* **Excluded**: The proprietary ROM file, `src/gen/*.c`, and generated header files like `recomp/funcs.h` [docs/ci/README.md:42-47]().

Sources: [tools/ci/stage_setup_host.sh:1-167](), [tools/new_project/templates/package_release.sh.in:1-71](), [docs/ci/README.md:1-123]()

---

## 4. Runtime Library Bundling

To prevent runtime errors caused by missing dynamic libraries on player machines, release staging uses `tools/ci/bundle_runtime_libs.sh` [tools/ci/bundle_runtime_libs.sh:1-22]().

### Platform Import Resolution

* **Windows (PE Parser)**: Because standard utilities like `objdump` may be absent or inconsistent across Windows runners, `bundle_runtime_libs.sh` embeds a robust Python parser that extracts Import Directory RVA tables directly from Portable Executable (PE) headers [tools/ci/bundle_runtime_libs.sh:75-124](). It cross-references imported DLL names against a whitelist of OS system libraries (`SYSTEM_RE`) and recursively bundles missing dependencies (such as MinGW runtimes or SDL3 DLLs) from toolchain search paths [tools/ci/bundle_runtime_libs.sh:137-166]().
* **Linux / macOS**: Resolves shared library dependencies and copies them into the staging directory alongside the executable.

```mermaid
graph TD
    A[BundleRuntimeLibs] --> B{Platform Check}
    B -->|Windows| C[ParsePEHeaders: Python Struct Extraction]
    B -->|Linux/macOS| D[ScanELF/Mach-O Dependencies]
    C --> E[ExtractImportsTable: imports_of]
    E --> F[FilterSystemDLLs: SYSTEM_RE Whitelist]
    F --> G[LocateAndCopyMissingDLLs: MINGW_PREFIX / Toolchain]
    G --> H[StageCompleted]
    D --> H
```
*Figure 2: Runtime dependency traversal and bundling in `tools/ci/bundle_runtime_libs.sh`.*

Sources: [tools/ci/bundle_runtime_libs.sh:1-269]()

---

## 5. SDK and CLI Tooling Packaging

The self-contained command-line interface (`snesrecomp_cli.py`) and underlying analysis toolchains are packaged using PyInstaller via `tools/build_cli.py` [tools/build_cli.py:1-43]().

### PyInstaller Build Layout

`tools/build_cli.py` automates the compilation of the native Rust analyzer (`recompiler-rs`), bundles necessary Python modules (`v2_emit.py`, `v2_analyze.py`, `sdk_generate.py`), and embeds framework runner files into a cohesive distribution bundle [tools/build_cli.py:68-125]().

### Smoke Testing Packaged CLI

The packaged CLI is verified using the integration test `tools/smoke_cli_package.py`, which constructs a synthetic, redistributable SNES ROM fixture and exercises headless build commands, JSONL progress reporting, and project generation contracts [tools/smoke_cli_package.py:1-112]().

Sources: [tools/build_cli.py:1-143](), [tools/smoke_cli_package.py:1-112](), [docs/LOCAL_CODEGEN_SDK.md:1-130]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRIPWIRES.md](docs/TRIPWIRES.md)
- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/cpu_state.c](runner/src/cpu_state.c)
- [runner/src/cpu_state.h](runner/src/cpu_state.h)
- [runner/src/cpu_trace.c](runner/src/cpu_trace.c)
- [runner/src/cpu_trace.h](runner/src/cpu_trace.h)
- [runner/src/debug_server.c](runner/src/debug_server.c)
- [runner/src/debug_server.h](runner/src/debug_server.h)
- [runner/src/snes/dsp_regs.h](runner/src/snes/dsp_regs.h)
- [runner/src/snes/interp_bridge.c](runner/src/snes/interp_bridge.c)
- [runner/src/snes/interp_bridge.h](runner/src/snes/interp_bridge.h)
- [runner/src/snes/snes_regs.h](runner/src/snes/snes_regs.h)
- [runner/src/types.h](runner/src/types.h)
- [runner/src/util.c](runner/src/util.c)
- [runner/src/util.h](runner/src/util.h)
- [tests/interp816/bridge_test.c](tests/interp816/bridge_test.c)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tools/v2_regen.py](tools/v2_regen.py)

</details>



## Purpose and Scope

This page defines the core codebase jargon, architectural terms, subsystem acronyms, and runtime concepts used across the `snesrecomp` project. It serves as a definitive technical reference linking high-level conceptual names to their concrete code entities, files, and functions within the Python recompiler pipeline and the C runtime under `runner/`.

---

## Recompilation & Code Generation Jargon

### AOT (Ahead-of-Time Compilation)
The primary code generation strategy of `snesrecomp`. Rather than interpreting 65816 bytecode instructions instruction-by-instruction at runtime, the Python recompiler pipeline translates SNES ROM code into native C source files (`_v2.c` translation units) which are then compiled statically by the host toolchain into machine code.
* Sources: `tools/v2_regen.py:1-21]`, `recompiler/v2/codegen.py:1-24]()`

### HLE (High-Level Emulation)
An emulation approach where complex subsystems, coprocessors, or firmware routines (such as SPC700 audio uploads, custom math chips, or library routines) are intercepted and reimplemented directly in native C host code rather than executing their raw guest machine instructions.
* Sources: `tests/v2/run_tests.py:43-43]`, `runner/src/cpu_common_infra.c:165-170]()`

### LLE (Low-Level Emulation)
Emulation of hardware or processors at the cycle- and register-accurate level (e.g., executing raw SPC700 bytecode via the APU module or running untranslated 65816 code via the `interp816` interpreter fallback tier).
* Sources: `runner/src/snes/interp_bridge.c:1-4]`, `tests/v2/run_tests.py:67-67]()`

### DecodeKey
A structural composite key used by the v2 decoder, represented as `DecodeKey(pc, m, x)`, which uniquely identifies a basic block or function entry point by its 24-bit program counter (`pc`) combined with the live 65816 status flags `M` (accumulator width) and `X` (index register width).
* Sources: `recompiler/v2/emit_function.py:32-34]`, `recompiler/v2/emit_function.py:55-58]()`

### M/X Variants
Because the 65816 instruction set changes operand width based on processor status register flags `M` (accumulator size) and `X` (index register size), a single ROM subroutine address can represent distinct instruction streams depending on caller state. The recompiler generates separate C bodies for distinct `(m, x)` configurations.
* Sources: `recompiler/v2/codegen.py:56-62]`, `recompiler/v2/emit_function.py:55-58]()`

### Stub Marker
A string sentinel embedded into generated C code (such as `IndirectGoto: target` or `unresolved IndirectGoto`) when a control-flow edge or instruction cannot be fully resolved by the recompiler. The build-time lint system scans generated translation units for these markers and fails if any stubs are present.
* Sources: `tools/v2_regen.py:87-100]`, `tools/v2_regen.py:103-131]()`

### Variant Pruning
An optimization and correctness pass in `v2_regen` that identifies uncalled or invalid instruction width variants (`(pc, m, x)`) and prunes them from emission or substitutes clean sibling variants, preventing dead-code code bloat and unresolvable stub generation.
* Sources: `tools/v2_regen.py:133-162]`, `tests/v2/run_tests.py:59-59]()`

```mermaid
graph TD
  A["DecodeKey(pc,m,x)"] --> B["decoder.decode_function"]
  B --> C["V2CFG (Control Flow Graph)"]
  C --> D["v2.lowering.lower"]
  D --> E["v2.codegen.emit_block"]
  E --> F["C Translation Unit (*_v2.c)"]
  F --> G["Variant Pruning & Lint (_STUB_MARKERS)"]
```
*Sources: `recompiler/v2/decoder.py:32-34]`, `recompiler/v2/emit_function.py:32-36]`, `recompiler/v2/codegen.py:1-19]`, `tools/v2_regen.py:87-131]()`

---

## Runtime & Execution Architecture Jargon

### CpuState
The central mutable C structure (`CpuState`) that holds all 65816 register and flag states at runtime (`A`, `X`, `Y`, `S`, `D`, `DB`, `PB`, `P`, `m_flag`, `x_flag`, etc.). Every v2-recompiled function accepts a pointer `CpuState *cpu` as its sole parameter and mutates registers directly.
* Sources: `runner/src/cpu_state.h:85-153]`, `recompiler/v2/codegen.py:3-5]()`

### B-bus
The SNES Bus architecture split between the A-bus (ROM, WRAM, SRAM addressing) and the B-bus (memory-mapped hardware I/O registers spanning `$2100`–`$21FF` and `$4200`–`$43FF`). All B-bus writes are channeled through dedicated read/write helpers in the runtime.
* Sources: `runner/src/cpu_state.c:4-10]`, `runner/src/common_rtl.h:16-22]()`

### HDMA (High-Speed Direct Memory Access)
An automated hardware transfer mechanism driven during blanking intervals by DMA channels configured with indirect or direct tables. The runtime models this via `SimpleHdma` structures evaluated per scanline.
* Sources: `runner/src/common_rtl.h:15-22]`, `runner/src/common_rtl.c:53-53]()`

### MSU-1 (Media Streaming Unit-1)
An enhancement chip emulation module providing CD-quality audio streaming, data ROM tracks, and PCM playback. It is initialized via `msu1_init()` and gated by the `SNESRECOMP_MSU1` environment variable.
* Sources: `runner/src/common_cpu_infra.c:66-68]`, `runner/src/snes/msu1.h:1-20]()`

### snesmod
The mod package format (`.snesmod`) and accompanying runtime loader used to inject localized strings, audio replacements, and guarded runtime patches into a running recompiled project.
* Sources: `runner/src/common_rtl.h:28-30]`, `runner/src/debug_server.c:63-65]()`

### ws_shadow
Widescreen rendering extensions and shadow buffers (`ws_shadow.h`) used by the PPU scanline renderer to manage widescreen background extension margins and sprite masking outside standard 256x224 coordinates.
* Sources: `runner/src/debug_server.c:59-59]`, `runner/src/common_rtl.c:27-27]()`

```mermaid
graph TD
  subgraph "Runtime Core"
    A[CpuState] --> B[RtlRunFrame]
    B --> C[WriteReg / ReadReg]
    C --> D[B-Bus Hardware Registers]
  end
  subgraph "Hardware Modules"
    B --> E[SimpleHdma]
    B --> F[msu1_init]
    B --> G[ws_shadow]
  end
```
*Sources: `runner/src/cpu_state.h:85-153]`, `runner/src/common_rtl.h:15-22]`, `runner/src/common_cpu_infra.c:66-68]`, `runner/src/common_rtl.c:27-53]()`

---

## Diagnostics, Tracing & Verification Jargon

### Tripwire
A diagnostic assertion or trap mechanism (`ScopedTripwire`, `PxTripwire`) embedded in the tracing engine that triggers when illegal register states, stack imbalances, or unexpected memory modifications occur, freezing execution rings for post-mortem inspection.
* Sources: `runner/src/cpu_trace.h:61-64]`, `runner/src/cpu_trace.c:76-80]()`

### Boundary Ring
A per-generated-function entry and exit event ring (`BoundaryEvent *g_boundary_ring`) hooked into `RecompStackPush` and `RecompStackPop` to audit call graph balance, nesting depth, and execution sequences automatically.
* Sources: `runner/src/cpu_trace.c:68-80]`, `runner/src/cpu_trace.c:156-160]()`

### L3 Probe
Granular divergence-detection probes (`tests/l3/`) designed to compare execution traces, register states, and memory modifications function-by-function against reference emulation goldens.
* Sources: `tests/v2/run_tests.py:70-70]`, `runner/src/common_cpu_infra.c:45-47]()`

---

## Multiplayer & Netcode Jargon

### MotK (Museum of Timekeeping)
The WebSocket-based lobby and matchmaking protocol used by the netplay subsystem to coordinate rooms, peer connections, and session parameters.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:1-20]()`

### Match Caps
Configuration limits enforced by lobby clients and room hosts restricting player counts, allowed mod packages, and ROM hash matches to ensure synchronization across peers.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:1-20]()`

### Delay-Sync
A netcode synchronization model where input frames are delayed by a fixed packet window to ensure all peers receive inputs simultaneously before advancing simulation steps.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:1-20]()`

### Rollback
Advanced netcode architecture (`retcomm-rbengine`) enabling speculative execution by serializing game state snapshots, rolling back simulation upon receiving late inputs, and reapplying corrected inputs without stalling the host loop.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:115-117]()`

---
*Sources: `runner/src/debug_server.c:1-10]`, `runner/src/common_rtl.c:1-42]`, `recompiler/v2/codegen.py:1-24]`, `runner/src/cpu_state.h:1-23]`, `runner/src/cpu_trace.c:60-90]()`