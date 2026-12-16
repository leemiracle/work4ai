# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [dm/games/README.md](dm/games/README.md)
- [dm/gfx/README.md](dm/gfx/README.md)
- [dm/gfx/tools/shader_split.py](dm/gfx/tools/shader_split.py)
- [dm/host/probe.c](dm/host/probe.c)
- [dm/tools/tests/test_nsp_incremental.py](dm/tools/tests/test_nsp_incremental.py)
- [docs/agents/01-extract.md](docs/agents/01-extract.md)
- [docs/agents/02-survey.md](docs/agents/02-survey.md)
- [docs/agents/03-bringup.md](docs/agents/03-bringup.md)
- [docs/agents/04-graphics.md](docs/agents/04-graphics.md)
- [docs/agents/05-debugging.md](docs/agents/05-debugging.md)
- [docs/agents/README.md](docs/agents/README.md)
- [docs/development.md](docs/development.md)
- [scripts/build_ipa_from_nsp.py](scripts/build_ipa_from_nsp.py)

</details>



`nxnative` enables native execution of Nintendo Switch games on Apple Silicon (macOS and iOS) rather than emulation [README.md:1-7](). The game's own `aarch64` machine code runs directly on the Apple CPU, while operating system services and the NVN graphics API are reimplemented via a host layer running on Metal [docs/agents/README.md:3]().

## High-Level Architecture

The system consists of a binary rewriter pipeline, a host runtime replacing Horizon OS, an NVN-on-Metal graphics layer, and an iOS/macOS packaging pipeline [README.md:5](), [docs/agents/README.md:3]().

### Diagram: High-Level Architecture Flow

```mermaid
graph TD
    subgraph "Extraction_and_Rewriting"
        NSP[".nsp/.nca"] --> EXT["nx_extract"]
        EXT --> NSO["Raw_NSO"]
        NSO --> REW["patch_nso.py"]
        REW --> PATCHD["Patched_Binaries"]
    end

    subgraph "Host_Runtime"
        PATCHD --> LD["loader.c"]
        LD --> HLE["hle_svc.c"]
        LD --> HLEFS["hle_fs.c"]
        LD --> HLEHID["hle_hid.c"]
    end

    subgraph "Graphics_Subsystem"
        HLE --> NVN["hle_nvn.c"]
        NVN --> MTL["nvn_mtl.m"]
        SHD["shader_split.py"] --> MTL
    end

    subgraph "Frontends"
        MTL --> MAC["front_mac.m"]
        MTL --> IOS["front_ios.m"]
    end
```
Sources: [README.md:5](), [docs/agents/README.md:3](), [dm/tools/patch_nso.py:1](), [scripts/build_ipa_from_nsp.py:2-8]()

### Diagram: Component Interaction and Code Entities

```mermaid
graph LR
    subgraph "Rewriter_Pipeline"
        A["patch_nso.py"] --> B["patch_nso.py:CUTS"]
    end
    subgraph "Host_Dispatch"
        C["hle_svc.c:hle_svc"] --> D["hle.c:hle_sdkinit"]
    end
    subgraph "Graphics_Engine"
        E["nvn_mtl.m:prog_get"] --> F["shader_split.py"]
    end
    A --> C
    C --> E
```
Sources: [README.md:9-11](), [docs/agents/04-graphics.md:15]()

## Repository Layout

The codebase is organized into modular directories supporting extraction, host execution, graphics translation, game profiles, and frontends [AGENTS.md:16](), [docs/development.md:14]():

- `dm/tools/`: Extraction utilities, static survey generators, and the instruction rewriter (`patch_nso.py`) [README.md:17](), [docs/agents/03-bringup.md:6]().
- `dm/host/`: Horizon OS emulation host runtime (`dmhost`), SVC dispatch, and system services (`hle_*.c`) [dm/host/Makefile:13]().
- `dm/gfx/`: NVN graphics translation layer, texture deswizzling, and Metal backend (`nvn_mtl.m`) [dm/gfx/README.md:1]().
- `dm/games/`: Data-driven per-title configuration profiles (`game.tsv`, shader tables) [AGENTS.md:4]().
- `dm/ios/`: iOS app frontend, touch controls, and embedding scripts [README.md:13](), [dm/host/Makefile:13]().

Sources: [AGENTS.md:16](), [docs/development.md:14](), [README.md:17]()

## Child Pages

For details on getting started, building, running, and porting new titles, see the following child pages:
- [Getting Started: Build and Run](#1.1) — Prerequisites (keys, .NET, Xcode), running `scripts/build_ipa_from_nsp.py`, building `dmhost` via `make -C dm/host GAME=<id>`, and key environment variables.
- [Porting Workflow for a New Title](#1.2) — The agent-guide lifecycle: extract → survey → profile → rewrite → bring-up → graphics → deploy, as codified in `docs/agents/*.`.

Sources: [README.md:35-66](), [docs/agents/README.md:1-21]()

---

# Page: Getting Started: Build and Run

# Getting Started: Build and Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [dm/games/README.md](dm/games/README.md)
- [dm/games/settings.py](dm/games/settings.py)
- [dm/games/settings.tsv](dm/games/settings.tsv)
- [dm/gfx/tools/shader_split.py](dm/gfx/tools/shader_split.py)
- [dm/host/front.h](dm/host/front.h)
- [dm/host/probe.c](dm/host/probe.c)
- [dm/ios/Sources/Launcher.swift](dm/ios/Sources/Launcher.swift)
- [dm/ios/Sources/LauncherSettings.swift](dm/ios/Sources/LauncherSettings.swift)
- [dm/ios/tests/launcher_storage_check.swift](dm/ios/tests/launcher_storage_check.swift)
- [dm/mac/launcher.c](dm/mac/launcher.c)
- [dm/mac/pack_app.py](dm/mac/pack_app.py)
- [dm/tools/tests/test_launcher_settings.py](dm/tools/tests/test_launcher_settings.py)
- [dm/tools/tests/test_nsp_incremental.py](dm/tools/tests/test_nsp_incremental.py)
- [dm/tools/tests/test_nsp_mac_app.py](dm/tools/tests/test_nsp_mac_app.py)
- [dm/tools/tests/test_nsp_progress.py](dm/tools/tests/test_nsp_progress.py)
- [docs/agents/01-extract.md](docs/agents/01-extract.md)
- [docs/agents/02-survey.md](docs/agents/02-survey.md)
- [docs/agents/03-bringup.md](docs/agents/03-bringup.md)
- [docs/agents/04-graphics.md](docs/agents/04-graphics.md)
- [docs/agents/05-debugging.md](docs/agents/05-debugging.md)
- [docs/agents/README.md](docs/agents/README.md)
- [docs/development.md](docs/development.md)
- [docs/frontends.md](docs/frontends.md)
- [docs/settings.md](docs/settings.md)
- [scripts/build_ipa_from_nsp.py](scripts/build_ipa_from_nsp.py)

</details>



## Purpose and Scope
This document covers the complete workflow for setting up the development environment, configuring prerequisites, running the packaging pipeline via `scripts/build_ipa_from_nsp.py`, compiling and executing the native host runtime (`dmhost`), and utilizing key runtime environment variables. It bridges high-level user workflows with underlying script, rewriter, and host source implementations.

Sources: `README.md:1-123`, `scripts/build_ipa_from_nsp.py:1-106`, `dm/ios/tools/build_ipa.sh:1-77`, `docs/agents/03-bringup.md:1-47`, `dm/host/main.c:1-98`

---

## 1. Prerequisites and Environment Setup
Building native binaries, compiling shaders, and packaging games into IPAs or standalone macOS applications requires specific host toolchains, cryptographic keys, and python dependencies `[README.md:37-64]()`.

- **Xcode & Metal Toolchain**: Requires Xcode 27.2 (`/Applications/Xcode.app` or `Xcode-27.2.app`) selected via `sudo xcode-select -s` and downloading the Metal toolchain component `[README.md:53-55]()`.
- **Python Dependencies**: Python 3.12+ (arm64 native) with required packages `lz4`, `capstone>=5,<6`, `fonttools`, `nsz`, and `zbic` `[README.md:63]()`.
- **System Tools**: `xcodegen`, `zstd`, and `glslang` installed via Homebrew `[README.md:62]()`.
- **Cryptographic Keys**: A valid Nintendo Switch `prod.keys` file containing title and system keys for NSP/XCI decryption `[README.md:74-77]()`.

```bash
xcodebuild -downloadComponentMetalToolchain
git clone https://github.com/seedds/nxnative.git && cd nxnative
brew install xcodegen zstd glslang
python3 -m pip install lz4 "capstone>=5,<6" fonttools nsz zbic "backports.zstd; python_version < '3.14'"
```

Sources: `README.md:37-64`, `scripts/build_ipa_from_nsp.py:31-33`

---

## 2. The IPA Packaging Pipeline (`scripts/build_ipa_from_nsp.py`)
To build an unsigned iOS Application Archive (`.ipa`) or a standalone Mac application from raw Nintendo Switch `.nsp` files, the orchestrator script `scripts/build_ipa_from_nsp.py` executes a staged extraction, binary rewriting, shader compilation, and packaging pipeline `[scripts/build_ipa_from_nsp.py:1-35]()`.

### Pipeline Architecture and Code Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NSPInput[""Raw NSP Folders and prod.keys""]
        IPAOutput[""Unsigned iOS IPA / macOS App""]
    end

    subgraph "CodeEntitySpace"
        ExtractScript[""scripts/build_ipa_from_nsp.py:nx_extract""]
        Rewriter[""dm/tools/patch_nso.py""]
        ShaderSplitter[""dm/gfx/tools/shader_split.py""]
        Compiler[""dm/gfx/tools/own_compilers.py""]
        Packer[""dm/ios/tools/build_ipa.sh""]
    end

    NSPInput --> ExtractScript
    ExtractScript --> Rewriter
    Rewriter --> ShaderSplitter
    ShaderSplitter --> Compiler
    Compiler --> Packer
    Packer --> IPAOutput
```

Sources: `scripts/build_ipa_from_nsp.py:1-35`, `dm/ios/tools/build_ipa.sh:1-77`

### Pipeline Execution Stages
1. **Extraction & Survey**: Reads base NSPs and updates, validating against per-title configurations via `dm/games/game.py` `[scripts/build_ipa_from_nsp.py:1-8]()`. `nx_extract` extracts NSO code modules, RomFS data, and `control.nacp` metadata `[scripts/build_ipa_from_nsp.py:25-26]()`.
2. **NSO Rewriting**: `dm/tools/patch_nso.py` processes raw ARM64 binaries (`main`, `subsdk*`) to patch register usage (`x18`, `tpidr`), SVC instructions, and jump tables `[AGENTS.md:3-19]()`.
3. **Shader Translation & Baking**: Shaders are parsed, validated against profile tables via `shader_split.py`, translated to SPIR-V and Metal shading language, and compiled into Metal libraries `[scripts/build_ipa_from_nsp.py:2-6]()`.
4. **App Packaging**: `dm/ios/tools/build_ipa.sh` (or `dm/mac/pack_app.py` for macOS) structures the asset catalogs, embeds the runtime binaries, and invokes `xcodebuild` `[scripts/build_ipa_from_nsp.py:9-14]()`.

Execution command:
```bash
python3 scripts/build_ipa_from_nsp.py ~/Games/MarioWonder -k ~/keys/prod.keys
```

Sources: `README.md:66-82`, `scripts/build_ipa_from_nsp.py:1-35`, `dm/ios/tools/build_ipa.sh:30-77`

---

## 3. Building and Running `dmhost` on macOS
For local bring-up, debugging, and testing without iOS packaging, developers compile and execute the host runtime directly on macOS via `dmhost` `[docs/agents/03-bringup.md:1-11]()`.

### Host Compilation and Execution Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MakeCall[""Make dmhost for Target ID""]
        BootScript[""Boot Host Script execution""]
    end

    subgraph "CodeEntitySpace"
        HostMain[""dm/host/main.c:main""]
        Preload[""dm/host/main.c:host_preload""]
        LoadModules[""dm/host/main.c:load_modules""]
        GuestEntry[""dm/host/main.c:guest_main""]
    end

    MakeCall --> BootScript
    BootScript --> HostMain
    HostMain --> Preload
    Preload --> LoadModules
    LoadModules --> GuestEntry
```

Sources: `docs/agents/03-bringup.md:1-11`, `dm/host/main.c:1-98`, `dm/games/README.md:25-30`

### Compilation and Boot Sequence
The host compiles against the patched binaries and game profiles using `make` and executes via the test runner harness `[docs/agents/03-bringup.md:5-11]()`:
```bash
make -C dm/host GAME=<title ID> dmhost
$W/run/boot.sh <log name> [seconds] [VAR=value ...]
```
Within `dm/host/main.c`, initialization routines parse environment overrides, configure heap spans, set up thread contexts, load rewritten NSO modules, and transition control into standard Horizon OS entry points (`nnosInitialize`, `nnMain`) `[docs/agents/03-bringup.md:15-25]()`.

Sources: `docs/agents/03-bringup.md:1-11`, `dm/host/main.c:1-98`, `dm/games/README.md:25-30`

---

## 4. Key Runtime Environment Variables
Behavior across both frontend builds and `dmhost` executions can be configured via runtime environment variables:

| Variable | Scope / Role | Description |
| :--- | :--- | :--- |
| `DM_ROMFS` | Filesystem | Path override for the game's RomFS directory or image file. |
| `DM_SAVE` | Filesystem | Path override for transactional game save data storage. |
| `DM_GAME` | Configuration | Base game title ID corresponding to profiles under `dm/games/`. |
| `DM_GAMES_DIR` | Configuration | Search directory override for custom or provisional game profiles `[scripts/build_ipa_from_nsp.py:8-14]()`. |
| `DM_FS` | Diagnostics | Enables verbose logging of file opens and not-found probes `[docs/agents/03-bringup.md:26]()`. |
| `DM_SVC` | Diagnostics | Traces memory mapping system calls and SVC dispatches `[docs/agents/03-bringup.md:26]()`. |
| `DM_THR` | Diagnostics | Traces guest thread creation, core masks, and synchronization primitives `[docs/agents/03-bringup.md:26]()`. |
| `DM_NVN_COUNT` | Graphics | Prints per-frame NVN command recording and replay statistics `[docs/agents/03-bringup.md:20]()`. |

Sources: `README.md:84-88`, `scripts/build_ipa_from_nsp.py:8-14`, `docs/agents/03-bringup.md:26`, `dm/host/main.c:42-69`

---

# Page: Porting Workflow for a New Title

# Porting Workflow for a New Title

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [dm/games/0100CD801CE5E000/README.md](dm/games/0100CD801CE5E000/README.md)
- [dm/games/0100CE4010AAC000/README.md](dm/games/0100CE4010AAC000/README.md)
- [dm/games/README.md](dm/games/README.md)
- [dm/gfx/tools/shader_split.py](dm/gfx/tools/shader_split.py)
- [dm/host/probe.c](dm/host/probe.c)
- [dm/tools/tests/test_docs.py](dm/tools/tests/test_docs.py)
- [dm/tools/tests/test_nsp_incremental.py](dm/tools/tests/test_nsp_incremental.py)
- [dm/tools/tests/test_regress.py](dm/tools/tests/test_regress.py)
- [docs/agents/01-extract.md](docs/agents/01-extract.md)
- [docs/agents/02-survey.md](docs/agents/02-survey.md)
- [docs/agents/03-bringup.md](docs/agents/03-bringup.md)
- [docs/agents/04-graphics.md](docs/agents/04-graphics.md)
- [docs/agents/05-debugging.md](docs/agents/05-debugging.md)
- [docs/agents/06-dev-loop.md](docs/agents/06-dev-loop.md)
- [docs/agents/README.md](docs/agents/README.md)
- [docs/development.md](docs/development.md)
- [scripts/build_ipa_from_nsp.py](scripts/build_ipa_from_nsp.py)
- [scripts/regress.py](scripts/regress.py)

</details>



## Purpose and Scope
This document codifies the end-to-end technical workflow for porting a new Nintendo Switch title to `nxnative`. The workflow transitions a title through a rigorous 7-stage agent-guide lifecycle: extraction, static survey, game profiling, binary rewriting, host bring-up, graphics integration, and deployment packaging. All steps rely on tooling hosted under `scripts/`, `dm/tools/`, and agent specifications under `docs/agents/`.

Sources: [docs/agents/README.md:1-39](), [AGENTS.md:1-18]()

---

## 1. Lifecycle Overview & Phase Map

The porting lifecycle progresses from raw encrypted NSP containers to a fully native, sideloaded application package. The following diagram bridges natural language lifecycle phases to the concrete code entities and scripts responsible for executing each stage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Extract"]
        B["Survey"]
        C["Profile"]
        D["Rewrite"]
        E["Bring-up"]
        F["Graphics"]
        G["Deploy"]
    end

    subgraph "Code Entity Space"
        H["scripts/build_ipa_from_nsp.py<br/>dm/tools/nx_extract"]
        I["dm/tools/insn_census.py<br/>dm/tools/nso_syms.py"]
        J["dm/games/game.py<br/>dm/games/game_profile.h"]
        K["dm/tools/patch_nso.py<br/>loader.c"]
        L["dm/host/hle_svc.c<br/>dm/host/dmhost"]
        M["dm/gfx/nvn/<br/>shader_split.py"]
        N["dm/ios/<br/>build_ipa.sh"]
    end

    A --> H
    B --> I
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
```
Sources: [README.md:40-65](), [docs/agents/README.md:23-39]()

---

## 2. Phase 1 & 2: Extraction and Static Survey

The porting pipeline initiates by parsing encrypted Nintendo Submission Package (NSP) archives and extracting NCA content partitions into executable binaries (`ExeFS`) and file system images (`RomFS`).

### Extraction Pipeline
1. **Keys Configuration:** The user provides `prod.keys` alongside the title key extracted from the NSP ticket (`<rights id>.tik`) [docs/agents/01-extract.md:5-14]().
2. **Batch Extraction:** `nx_extract` (C# implementation utilizing `LibHac 0.19`) parses base NSPs and update NCAs, handling compressed BKTR layouts and building APFS clones for base/update layers [docs/agents/01-extract.md:26]().
3. **Decompression:** Code modules (`main`, `sdk`) are unpacked and decompressed using `dm/tools/nso.py` and converted to ELF format via `dm/tools/nso2elf.py` for static analysis [docs/agents/01-extract.md:28]().

### Static Survey Generation
Executing `scripts/build_ipa_from_nsp.py` on an unprofiled NSP folder automatically generates a comprehensive static survey in `<NSP folder>/<title ID>_survey/survey.md` [docs/agents/02-survey.md:5-17](). The survey script evaluates:
- **Identity & SDK Version:** NACP parsing, program ID extraction, and SDK string matching (e.g., `SDK MW+Nintendo+NintendoSDK_nnSdk-16_2_1-Release`) [docs/agents/02-survey.md:26-34]().
- **Dynamic Imports:** `dm/tools/nso_syms.py` compares imports against reference titles to identify missing host hooks [docs/agents/02-survey.md:35-41]().
- **Instruction Census:** `dm/tools/insn_census.py` counts instructions requiring rewriter intervention (`svc`, system registers, `tpidr`, `ldxr`/`stxr`) [docs/agents/02-survey.md:42-46]().
- **NVN Surface & Data Containers:** Scans NVN entry point fetching patterns and locates shader container files (`.bfsha`, BAHS `sharcb`, BNSH archives) [docs/agents/02-survey.md:48-64]().

Sources: [docs/agents/01-extract.md:1-54](), [docs/agents/02-survey.md:1-77]()

---

## 3. Phase 3 & 4: Game Profiling and Binary Rewriting

Once surveyed, title-specific parameters are codified into a game profile, and the guest NSO binaries are rewritten to execute safely under Apple Silicon's memory and execution model.

### Game Profiling
Per-title configurations reside under `dm/games/<title ID>/` [AGENTS.md:4](). Each profile consists of:
- `game.tsv`: Validated key-value configurations (e.g., `present_interval`, `core_preempt`, `shared_font`, `alpha_from_red`) [dm/games/README.md:5]().
- `shader_map.tsv`, `shader_facts.tsv`: Shader translation mappings and metadata [dm/games/README.md:6]().
- `dmsh_chain.h`: Header generated by the shader translation chain script [dm/games/README.md:19]().

### Binary Rewriting (`patch_nso.py`)
The rewriter `dm/tools/patch_nso.py` processes raw NSO sections under `DM_RULESET=native` [docs/agents/03-bringup.md:6]() to adapt guest ARMv8 code:
- **Jump Tables:** Handles complex Unity/IL2CPP jump tables (`site_br_tab`), indirect calls (`site_blr`), and stack adjustments (`site_sp`) [docs/development.md:9]().
- **Exclusive Access Windows:** Corrects instruction ordering in `ldxr`/`stxr` synchronization loops to prevent task-queue hangs [docs/agents/03-bringup.md:32]().
- **System Registers:** Rewrites unsupported system register reads (such as `CTR_EL0` in newer SDKs) to safe constants [docs/agents/03-bringup.md:32]().
- **Relocations (`DT_RELR`):** Modern SDKs (e.g., SDK 20 in Zelda: BotW) utilize `DT_RELR` packed relative relocations, parsed by `relr_apply` in `loader.c` [docs/agents/03-bringup.md:32]().

Sources: [docs/agents/03-bringup.md:32](), [AGENTS.md:4-15]()

---

## 4. Phase 5 & 6: Host Bring-Up and Graphics Integration

Host bring-up validates kernel SVC dispatch, memory layout, thread synchronization, and NVN-on-Metal graphics replay.

### Bring-Up Execution & Diagnostics
The host (`dmhost`) is invoked via runner scripts under the target environment [docs/agents/03-bringup.md:5-11](). Diagnostic logging highlights boot milestones and unhandled behaviors:
- **Log Markers:** `>>> nnosInitialize`, `>>> nnMain` track boot progression [docs/agents/03-bringup.md:17]().
- **Stubs & Warnings:** `[RED]` prefixes log unimplemented or erroneous branches; `UNIMPL <name>` flags unhandled NVN/SDK stubs [docs/agents/03-bringup.md:18-19]().
- **Memory Watchdogs:** Tracks Resident Set Size (RSS) growth, Metal allocations, and memory pool residency to detect leaks [docs/agents/03-bringup.md:22]().

```mermaid
graph TD
    subgraph "Host Execution Flow"
        A["dmhost <patched_dir>"] --> B["loader.c: Load & apply DT_RELR"]
        B --> C["hle_svc.c: SVC Dispatch & Memory Mapping"]
        C --> D["hle_thread.c: Guest Thread Scheduler & Preemption"]
        D --> E["nvnBootstrapLoader / nvn_mtl.m: Metal Command Replay"]
    end
```
Sources: [docs/agents/03-bringup.md:1-27](), [docs/agents/04-graphics.md:1-48]()

---

## 5. Phase 7: Deployment, Testing and Validation

The final phase packages the successfully brought-up title into an unsigned iOS Application Archive (`.ipa`) suitable for sideloading and hardware validation.

### Packaging and Testing Mechanics
- **IPA Pipeline:** `scripts/build_ipa_from_nsp.py` and `dm/ios/tools/ios_metal.py` orchestrate resource bundling, APFS container staging, and Metal shader compilation into `metallib` archives [README.md:60-65](), [AGENTS.md:10-15]().
- **Scripted Input (`DM_KEYS`):** Automated validation relies on `DM_KEYS="<seconds>:<button>+..."` in `Documents/env.txt` to execute reproducible gameplay sequences and regression runs [docs/agents/05-debugging.md:78-81]().
- **Crash Analysis:** On-device diagnostics are captured via `Documents/log.txt`, parsing frame-pointer backtraces, register states, and thread status dumps [docs/agents/05-debugging.md:3-17]().

Sources: [README.md:60-88](), [docs/agents/05-debugging.md:3-85]()

---

## 6. Code Entity Mapping Reference

The following diagram associates the key operational files with their corresponding porting workflow phase, establishing direct traceability between system concepts and codebase entities.

```mermaid
graph LR
    subgraph "WorkflowPhase"
        P1["Extraction"]
        P2["Survey"]
        P3["Profiling"]
        P4["Rewriting"]
        P5["BringUp"]
        P6["Graphics"]
        P7["Deployment"]
    end

    subgraph "CodeEntity"
        E1["dm/tools/nx_extract"]
        E2["dm/tools/insn_census.py"]
        E3["dm/games/game.tsv"]
        E4["dm/tools/patch_nso.py"]
        E5["dm/host/hle_svc.c"]
        E6["dm/gfx/nvn/nvn_mtl.m"]
        E7["scripts/build_ipa_from_nsp.py"]
    end

    P1 --> E1
    P2 --> E2
    P3 --> E3
    P4 --> E4
    P5 --> E5
    P6 --> E6
    P7 --> E7
```
Sources: [docs/agents/README.md:23-39](), [AGENTS.md:1-18]()

---

# Page: Binary Pipeline: Extraction and Rewriting

# Binary Pipeline: Extraction and Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100A00019DE0000/README.md](dm/games/0100A00019DE0000/README.md)
- [dm/games/0100A00019DE0000/game.tsv](dm/games/0100A00019DE0000/game.tsv)
- [dm/games/0100A00019DE0000/patches.py](dm/games/0100A00019DE0000/patches.py)
- [dm/games/0100BA4026E94000/README.md](dm/games/0100BA4026E94000/README.md)
- [dm/ios/tests/test_cpu_target.py](dm/ios/tests/test_cpu_target.py)
- [dm/ios/tools/compile_check.py](dm/ios/tools/compile_check.py)
- [dm/tools/docs_patches.py](dm/tools/docs_patches.py)
- [dm/tools/nso_match.py](dm/tools/nso_match.py)
- [dm/tools/nx_extract/Program.cs](dm/tools/nx_extract/Program.cs)
- [dm/tools/patch_nso.py](dm/tools/patch_nso.py)
- [dm/tools/romfs_image.py](dm/tools/romfs_image.py)
- [dm/tools/sdk_patches.py](dm/tools/sdk_patches.py)
- [dm/tools/tests/test_jump_copies.py](dm/tools/tests/test_jump_copies.py)
- [dm/tools/tests/test_nso_match.py](dm/tools/tests/test_nso_match.py)
- [dm/tools/tests/test_nsp_dump.py](dm/tools/tests/test_nsp_dump.py)
- [dm/tools/tests/test_nsp_external_drive.py](dm/tools/tests/test_nsp_external_drive.py)
- [dm/tools/tests/test_nsp_nsz.py](dm/tools/tests/test_nsp_nsz.py)
- [dm/tools/tests/test_nsp_nup.py](dm/tools/tests/test_nsp_nup.py)
- [dm/tools/tests/test_nsp_scan.py](dm/tools/tests/test_nsp_scan.py)
- [dm/tools/tests/test_patches.py](dm/tools/tests/test_patches.py)
- [dm/tools/tests/test_romfs_image.py](dm/tools/tests/test_romfs_image.py)
- [docs/agents/game-patches.md](docs/agents/game-patches.md)
- [docs/reference/memory.md](docs/reference/memory.md)
- [docs/reference/packing.md](docs/reference/packing.md)
- [docs/reference/rewriter.md](docs/reference/rewriter.md)
- [scripts/pack_dump.py](scripts/pack_dump.py)
- [scripts/pack_nup.py](scripts/pack_nup.py)
- [scripts/push_romfs.sh](scripts/push_romfs.sh)

</details>



## Purpose and Scope

The binary pipeline is the foundational ingestion and transformation mechanism of `nxnative`. It bridges the gap between commercial Nintendo Switch distribution formats (NSP containers, NCA archives, and compressed NSO ELF modules) and a native execution environment on Apple Silicon (macOS and iOS). Because Nintendo Switch titles target Horizon OS and ARM64-v8a with specific system register assumptions, SVC conventions, and memory layouts, raw binaries cannot execute directly on Apple platforms. 

The binary pipeline solves this through a three-stage process:
1. **Extraction & Survey**: Unpacking cryptographic containers via `nx_extract`, extracting code and data, and performing static analyses to profile imports and instruction profiles [dm/tools/nx_extract/Program.cs:1-15]().
2. **Rewriting (`patch_nso.py`)**: Transforming guest instruction streams to replace Horizon-specific traps, system registers, and SVCs with host-compatible alternatives [dm/tools/patch_nso.py:1-15]().
3. **Loading & Relocation (`loader.c`)**: Managing virtual memory layout, resolving ELF relocations (such as `DT_RELR`), and establishing the guest-host boundary.

For deep technical details, see the child pages:
- [NSP/NCA Extraction and Static Survey](#2.1)
- [The NSO Rewriter (patch_nso.py)](#2.2)
- [Module Loading and Memory Layout](#2.3)

Sources: [dm/tools/nx_extract/Program.cs:1-15](), [dm/tools/patch_nso.py:1-15]()

---

## Pipeline Architecture

The following diagram maps the natural language pipeline stages to the concrete code entities responsible for executing them:

Title: Binary Pipeline Execution Flow from NSP to Host Runtime

```mermaid
graph TD
  NSP[""NSP Container / Ticket""] -->|Extraction| Extractor[""Program.cs / nx_extract""]
  Extractor --> NCA[""Program NCA (ExeFS & RomFS)""]
  NCA --> Decompress[""nso.py / nso2elf.py""]
  Decompress --> NSO[""Raw NSO / ELF Modules""]
  NSO --> Census[""insn_census.py & nso_syms.py""]
  NSO --> Rewriter[""patch_nso.py""]
  Census --> Rewriter
  Rewriter --> Patched[""*.patched.bin & Fixup Tables""]
  Patched --> Loader[""loader.c (Memory & DT_RELR)""]
  Loader --> Host[""Native Host Runtime""]

  subgraph "Code Entity Space"
    Extractor
    Decompress
    Census
    Rewriter
    Loader
  end
```
Sources: [dm/tools/nx_extract/Program.cs:1-15](), [dm/tools/patch_nso.py:1-15]()

---

## 2.1. NSP/NCA Extraction and Static Survey

Before any code can be rewritten or executed, game archives must be safely decrypted and unpacked. Commercial Switch titles are distributed as Nintendo Submission Packages (NSP) containing Program NCAs, control data (NACP), tickets, and cryptographic certificates. The extraction pipeline uses custom C# utilities (`nx_extract` implemented in `Program.cs`) built on LibHac alongside underlying `hactool` flows to process encrypted contents using user-supplied keys (`prod.keys` and title keys) [dm/tools/nx_extract/Program.cs:1-48]().

Once extracted, static survey tools (`insn_census.py`, `nso_syms.py`, and `nso2elf.py`) inspect the decompressed NSO modules. They generate static surveys that catalog dynamic imports, count instructions requiring rewriting (such as `svc` calls or exclusive load/store monitors), and identify NVN graphics entry points via Global Offset Table (GOT) analysis. RomFS images can be packed or unpacked efficiently using `romfs_image.py` and queried through `romfs.py` [dm/tools/romfs.py:1-25]().

For detailed workflows, tools, and output descriptions, see [NSP/NCA Extraction and Static Survey](#2.1).

Sources: [dm/tools/nx_extract/Program.cs:1-48](), [dm/tools/romfs.py:1-25]()

---

## 2.2. The NSO Rewriter (`patch_nso.py`)

The core binary transformation step is performed by `dm/tools/patch_nso.py`. Horizon OS binaries make heavy use of platform-specific features that violate Apple Silicon's application binary interface (ABI) or lack host equivalents. The rewriter processes raw NSO sections and modifies instruction sequences in-place:
- **System Registers & Thread Slots**: Rewrites references to `x18`, `mrs tpidr_el0`, `mrs tpidrro_el0`, and timer reads (`cntpct_el0`) to route through thread-local storage key pages [dm/tools/patch_nso.py:3-10]().
- **SVC Interception**: Converts `svc #n` instructions into host gates that vector control into the `dmhost` runtime [dm/tools/patch_nso.py:7]().
- **Safety & Verification**: Applies strict build-ID-restricted instruction assertions ("cuts") and observation hooks ("obs") to patch out networking checks, adjust heap constraints, and enable host-native execution routines [dm/tools/patch_nso.py:8-13](). Update-resilient function matching is handled via `nso_match.py` [docs/reference/rewriter.md:16-27]().

Title: NSO Rewriter Pipeline Steps in patch_nso.py

```mermaid
graph TD
  RawNSO[""Raw NSO Image""] --> Parse[""Header & Segment Parsing""]
  Parse --> Scan[""Instruction Scanning (Capstone)""]
  Scan --> Rewrite[""Instruction Rewriting (x18, tpidr, svc)""]
  Rewrite --> Tables[""Generate Cuts / Gates / Sites / Obs Tables""]
  Tables --> Output[""*.patched.bin & Fixup TSVs""]

  subgraph "patch_nso.py Operations"
    Scan
    Rewrite
    Tables
  end
```
Sources: [dm/tools/patch_nso.py:1-44](), [docs/reference/rewriter.md:16-27]()

For complete documentation on instruction translation, branch range constraints, key page layouts, and helper modules, see [The NSO Rewriter (patch_nso.py)](#2.2).

Sources: [dm/tools/patch_nso.py:1-44](), [docs/reference/rewriter.md:1-27]()

---

## 2.3. Module Loading and Memory Layout

The output of the rewriter—consisting of patched code segments and metadata tables—is prepared for runtime execution by the loader (`loader.c`). The loader establishes the virtual memory topology required by the guest application on macOS and iOS, taking into account large static heaps (such as NSO BSS segments spanning gigabytes) and specialized address regions [dm/tools/patch_nso.py:36-39]().

Key responsibilities of the loader subsystem include:
- **Relocation Processing**: Handling modern ELF relocation formats, specifically `DT_RELR`, to efficiently rebase pointers within patched images.
- **Address Space Partitioning**: Reserving address space regions for code, data, alias mapping, and big-stack configurations.
- **Fault Reporting**: Integrating with host signal handlers to deliver detailed guest backtraces, register states, and stack scans during crashes.

For detailed memory maps, relocation logic, core data structures (`dm.h`), and crash handler integration, see [Module Loading and Memory Layout](#2.3).

Sources: [dm/tools/patch_nso.py:36-39]()

---

# Page: NSP/NCA Extraction and Static Survey

# NSP/NCA Extraction and Static Survey

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100A83022A22000/README.md](dm/games/0100A83022A22000/README.md)
- [dm/games/0100A83022A22000/game.tsv](dm/games/0100A83022A22000/game.tsv)
- [dm/games/0100BA4026E94000/README.md](dm/games/0100BA4026E94000/README.md)
- [dm/games/0100ECD018EBE000/README.md](dm/games/0100ECD018EBE000/README.md)
- [dm/games/0100ECD018EBE000/patches.py](dm/games/0100ECD018EBE000/patches.py)
- [dm/games/game.py](dm/games/game.py)
- [dm/games/profile_guess.py](dm/games/profile_guess.py)
- [dm/ios/tests/test_cpu_target.py](dm/ios/tests/test_cpu_target.py)
- [dm/ios/tools/compile_check.py](dm/ios/tools/compile_check.py)
- [dm/tools/nso_code.py](dm/tools/nso_code.py)
- [dm/tools/nso_syms.py](dm/tools/nso_syms.py)
- [dm/tools/nx_extract/Program.cs](dm/tools/nx_extract/Program.cs)
- [dm/tools/romfs_image.py](dm/tools/romfs_image.py)
- [dm/tools/tests/test_bracketed_paths.py](dm/tools/tests/test_bracketed_paths.py)
- [dm/tools/tests/test_nsp_dump.py](dm/tools/tests/test_nsp_dump.py)
- [dm/tools/tests/test_nsp_external_drive.py](dm/tools/tests/test_nsp_external_drive.py)
- [dm/tools/tests/test_nsp_nsz.py](dm/tools/tests/test_nsp_nsz.py)
- [dm/tools/tests/test_nsp_nup.py](dm/tools/tests/test_nsp_nup.py)
- [dm/tools/tests/test_nsp_scan.py](dm/tools/tests/test_nsp_scan.py)
- [dm/tools/tests/test_profile_guess.py](dm/tools/tests/test_profile_guess.py)
- [dm/tools/tests/test_romfs_image.py](dm/tools/tests/test_romfs_image.py)
- [docs/reference/packing.md](docs/reference/packing.md)
- [scripts/pack_dump.py](scripts/pack_dump.py)
- [scripts/pack_nup.py](scripts/pack_nup.py)
- [scripts/push_romfs.sh](scripts/push_romfs.sh)

</details>



This page covers the technical implementation of extracting Nintendo Switch game packages (`.nsp`, `.nca`, `.xci`), handling modern container formats like NUP (`scripts/pack_nup.py`) and loose dump folders (`scripts/pack_dump.py`), decompressing and converting NSO modules to ELF format, packaging and mounting read-only RomFS images (`romfs.py`/`romfs_image.py`), and performing automated static surveys using census and symbol comparison scripts (`insn_census.py`, `nso_syms.py`, `profile_guess.py`).

---

## 1. NSP/NCA Extraction, NUP/Dump Packaging and LibHac Flow (`nx_extract`, `pack_nup.py`, `pack_dump.py`)

Nintendo Switch software distributions rely on PFS0 container formats (`.nsp`), XCI cartridge images, NUP containers, or loose dump folders enclosing Nintendo Control Archives (`.nca`), metadata (`.cnmt`), tickets (`.tik`), and certificates (`.cert`). Extraction requires parsing title keys from tickets via a user-supplied `prod.keys` file.

### Legacy vs. Modern Extractor (`nx_extract`)
While traditional workflows utilized `hactool` wrappers [docs/agents/01-extract.md:8] to unpack `.nca` files [docs/agents/01-extract.md:18], modern patch layouts (such as key generation 17+ or complex BKTR layouts) cause `hactool` to fail with `Invalid BKTR layout!` [docs/agents/01-extract.md:26]. 

To overcome this, `nx_extract` is implemented in C# using LibHac 0.19 [dm/tools/nx_extract/nx_extract.csproj:1-14] (`dm/tools/nx_extract/Program.cs`). It reads cryptographic keys using `ExternalKeyReader.ReadKeyFile` [dm/tools/nx_extract/Program.cs:47], parses PFS0 tickets, and resolves updates by layering patch NCAs directly over base NCAs using `OpenFileSystemWithPatch` [dm/tools/nx_extract/Program.cs:46, 51-54]. It also handles missing final NUL bytes in older NSZ/PFS0 string tables by supplying a virtual header [docs/reference/packing.md:5-9].

```mermaid
graph TD
    NSP["NSC/NSP Container"] -->|PFS0| Extract["Program.Main (nx_extract)"]
    Keys["prod.keys"] -->|ExternalKeyReader.ReadKeyFile| Extract
    Extract -->|Base NCA| BaseProg["Program NCA"]
    Extract -->|Update NCA| UpdProg["Patch NCA"]
    BaseProg -->|OpenFileSystemWithPatch| LayeredFS["Unified ExeFS / RomFS"]
    UpdProg -->|OpenFileSystemWithPatch| LayeredFS
    LayeredFS -->|APFS clonefile| OutputDir["Output Directory (ExeFS / RomFS)"]
    Extract -->|--manifest| Manifest["romfs_manifest.tsv"]
    
    subgraph CodeSpace["Code Entity Space"]
        Extract
        BaseProg
        UpdProg
        LayeredFS
    end
```
*Sources: [dm/tools/nx_extract/Program.cs:33-72](), [dm/tools/nx_extract/nx_extract.csproj:1-14](), [docs/agents/01-extract.md:1-29]()*

### Alternative Containers: NUP and Dump Folders (`pack_nup.py`, `pack_dump.py`)
- **NUP Containers (`pack_nup.py`)**: Unencrypted `.nup` packages (SPEC v1) contain direct file trees, individual zstd-compressed streams, and file SHA-256 hashes [scripts/pack_nup.py:1-48]. The `pack_nup.Nup` class validates superblocks and TOC integrity [scripts/pack_nup.py:67-94], extracting modules and building single RomFS images without requiring keys. Standalone updates and DLC are mapped into the work directories.
- **Dump Folders (`pack_dump.py`)**: Loose filesystem dumps (`base/`, `updates/`, `dlc/`) are scanned via `pack_dump.scan` to construct build hierarchies, validating NPDM headers and program IDs [scripts/pack_dump.py:1-137, dm/tools/tests/test_nsp_dump.py:52-97].

Sources: [docs/reference/packing.md:1-34](), [scripts/pack_nup.py:1-94](), [scripts/pack_dump.py:1-137](), [dm/tools/nx_extract/Program.cs:1-92]()

---

## 2. NSO Decompression and ELF Conversion (`nso.py`, `nso2elf.py`)

Executable modules extracted from ExeFS (`main`, `sdk`, `rtld`, `subsdk*`) are packaged in the NSO format. NSO binaries consist of an uncompressed header followed by three contiguous segments (`text`, `data`, `bss`), where portions can be compressed using LZ4 or zstd.

### Decompression Pipeline (`nso.py`)
The `nso.py` parser inspects NSO header flags (`struct.unpack_from('<I', d, 0xc)`) and iterates over segment descriptions [dm/tools/nso_syms.py:7-18]. When a segment indicates compression, decompression algorithms reconstruct the flat, runnable memory image.

### ELF Generation for Static Analysis (`nso2elf.py`)
Decompressed NSO memory layouts are converted to standard ELF binaries via `nso2elf.py` to support disassembly tools like Ghidra or REA [docs/agents/02-survey.md:67]. 
- Ghidra assigns a standard image base of `0x100000` to these generated ELFs [docs/agents/02-survey.md:67].
- Module instruction addresses in crash reports map directly to decompressed NSO offsets adjusted by the Ghidra base [docs/agents/05-debugging.md:14].

Sources: [docs/agents/01-extract.md:28](), [docs/agents/02-survey.md:65-76](), [dm/tools/nso_syms.py:7-18]()

---

## 3. RomFS Packaging, Manifests, and Image Management (`romfs.py`, `romfs_image.py`)

To optimize transfer performance and storage on iOS and macOS frontends, large RomFS directory trees can be packed into a single container (`RomFS.img`) using `romfs_image.py` [docs/reference/packing.md:34].

### RomFS Image Format (`DMROMFS1`)
The `DMROMFS1` format defines a robust, read-only archive structure [dm/tools/romfs.py:23]:
1. **Header (`HEAD`)**: A 32-byte structure storing magic bytes (`DMROMFS1`), offset to the index table, index size, and total entry count [dm/tools/romfs.py:21].
2. **File Bytes**: Raw data blocks for all archived assets stored sequentially.
3. **Index and Name Pool (`ENT`)**: Contiguous arrays of fixed-size entry records and null-terminated name strings [dm/tools/romfs.py:34-38]. Each directory features a sorted, contiguous run of child entries enabling binary search lookup on path components [dm/tools/romfs.py:50, 55].

### Mounting, Access, and Format Verification (`romfs.py`)
The `romfs.py` module mounts `RomFS.img` files transparently without extracting files to disk [dm/tools/romfs.py:1-6]. 
- It validates archive structures, directory trees, and entry bounds during initialization [dm/tools/romfs.py:32-57].
- File reads use `pread` through a single file descriptor per mount (`_File`), supporting concurrent thread reads, `mmap` views, and zip/zstd stream integrations [dm/tools/romfs.py:116-138].
- Format checking (`check_formats`) scans file headers (such as `.zs` zstd streams or image headers) to detect corrupt or zeroed assets before host execution [docs/reference/packing.md:27-31].

```mermaid
graph TD
    RomImg["RomFS.img / Container"] -->|romfs_image.py| RomFSMod["romfs.py (RomFS class)"]
    RomFSMod -->|Mount and Validation| FileObj["_File (pread / mmap)"]
    FileObj -->|Streaming Assets| HostRuntime["dmhost Runtime / Mounts"]
    SurveyInput["Extracted ExeFS / RomFS"] --> FactsOf["profile_guess.facts_of"]
    FactsOf --> Guess["profile_guess.guess"]
    Guess --> GameTsv["game.tsv / game_profile.h"]

    subgraph CodeSpaceTwo["Code Entity Space"]
        RomFSMod
        FileObj
        FactsOf
        Guess
    end
```
*Sources: [dm/tools/romfs.py:1-161](), [dm/games/profile_guess.py:3-9](), [docs/reference/packing.md:27-38]()*,

Sources: [docs/reference/packing.md:28-38](), [dm/tools/romfs.py:1-161](), [dm/tools/tests/test_romfs_read.py:1-113](), [dm/games/profile_guess.py:1-87]()

---

## 4. Static Survey and Census Generation (`insn_census.py`, `nso_syms.py`, `profile_guess.py`)

Prior to binary rewriting or host bring-up, automated static survey tooling inspects extracted modules to determine SDK requirements, memory layouts, and engine features [docs/agents/02-survey.md:3].

```mermaid
graph TD
    SurveyInput["Extracted ExeFS / RomFS"] --> Census["insn_census.py"]
    SurveyInput --> Syms["nso_syms.py"]
    SurveyInput --> Guess["profile_guess.facts_of"]
    
    Census -->|Instruction Patterns| Report["survey.md Report"]
    Syms -->|MOD0 Dynamic Symbols| Report
    Guess -->|SDK & Engine Signatures| GuessRules["profile_guess.guess"]
    GuessRules --> ProvisionalProfile["Provisional game.tsv"]
```
*Sources: [docs/agents/02-survey.md:1-78](), [dm/tools/nso_syms.py:1-69](), [dm/games/profile_guess.py:3-87]()*,

### Instruction Census (`insn_census.py`)
`insn_census.py` scans NSO module binaries to locate architecture-specific instruction patterns requiring host intervention or rewriter transformation [docs/agents/02-survey.md:44]:
- System Call (`svc`) instructions.
- Thread-Local Storage pointer accesses (`mrs`/`msr tpidr*`).
- Uses of architectural register `x18`.
- Exclusive load/store synchronization windows (`ldxr`/`stxr`).
- Hardware performance timer queries (`cntpct`, `cntfrq`) [docs/agents/02-survey.md:44-45].

### Symbol Comparison (`nso_syms.py`) and Profile Guessing (`profile_guess.py`)
`nso_syms.py` parses dynamic symbol tables (`dynsyms`) from MOD0 headers to compare imported symbols against supported HLE hooks [dm/tools/nso_syms.py:11-35]:
- Categorizes unresolved imports into namespaces (`nn::`, `nvn`, C++ runtime, libc) [dm/tools/nso_syms.py:51-57].
- Identifies missing host hooks that would cause initialization aborts in `nn::sm::Initialize` or service IPC bindings [docs/agents/02-survey.md:41].
- `profile_guess.py` uses `facts_of` and `guess` routines to derive memory heap allocations, SDK version strings, and engine markers (Unity, Unreal, NVN) when a hand-made game profile is absent [dm/games/profile_guess.py:3-40].

Sources: [docs/agents/02-survey.md:1-78](), [dm/tools/nso_syms.py:1-69](), [dm/games/profile_guess.py:1-87]()

---

# Page: The NSO Rewriter (patch_nso.py)

# The NSO Rewriter (patch_nso.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01002B00111A2000/README.md](dm/games/01002B00111A2000/README.md)
- [dm/games/01002B00111A2000/patches.py](dm/games/01002B00111A2000/patches.py)
- [dm/games/01007300020FA000/patches.py](dm/games/01007300020FA000/patches.py)
- [dm/games/01007EF00011E000/duo_anchor.c](dm/games/01007EF00011E000/duo_anchor.c)
- [dm/games/01007EF00011E000/game.tsv](dm/games/01007EF00011E000/game.tsv)
- [dm/games/01007EF00011E000/patches.py](dm/games/01007EF00011E000/patches.py)
- [dm/games/0100A00019DE0000/README.md](dm/games/0100A00019DE0000/README.md)
- [dm/games/0100A00019DE0000/game.tsv](dm/games/0100A00019DE0000/game.tsv)
- [dm/games/0100A00019DE0000/patches.py](dm/games/0100A00019DE0000/patches.py)
- [dm/games/0100F2C0115B6000/patches.py](dm/games/0100F2C0115B6000/patches.py)
- [dm/tools/docs_patches.py](dm/tools/docs_patches.py)
- [dm/tools/nso_match.py](dm/tools/nso_match.py)
- [dm/tools/patch_nso.py](dm/tools/patch_nso.py)
- [dm/tools/sdk_patches.py](dm/tools/sdk_patches.py)
- [dm/tools/tests/test_jump_copies.py](dm/tools/tests/test_jump_copies.py)
- [dm/tools/tests/test_nso_match.py](dm/tools/tests/test_nso_match.py)
- [dm/tools/tests/test_patches.py](dm/tools/tests/test_patches.py)
- [docs/agents/game-patches.md](docs/agents/game-patches.md)
- [docs/reference/memory.md](docs/reference/memory.md)
- [docs/reference/rewriter.md](docs/reference/rewriter.md)

</details>



The NSO Rewriter (`dm/tools/patch_nso.py`) is a core binary-translation and patching utility in `nxnative`. Its purpose is to transform a standard Nintendo Switch AArch64 NSO module (such as a game's `main` binary) into an image that can execute natively on Apple Silicon (macOS/iOS) systems without hardware emulation [dm/tools/patch_nso.py:1-11](). Because Apple operating systems manage thread pointers (`x18`, `tpidr_el0`), system calls (`svc`), and timer registers (`cntpct_el0`) differently from Horizon OS, the rewriter statically modifies instructions, establishes a key page mechanism, and embeds validation cuts, observation gates, and system hook sites [dm/tools/patch_nso.py:3-11]().

Sources: `[dm/tools/patch_nso.py:1-11]()`

---

## Memory Layout and Branch Range Constraints

AArch64 branch instructions (`B`, `BL`) use a ±128 MB relative range constraint. When an NSO module contains a very large `bss` segment (such as *Metroid Dread*'s static heap which spans ~1.8 GB) [dm/tools/patch_nso.py:37](), appending a patch area directly after the code and data segments causes the offset to exceed 112 MB, making direct branching between the patch area and code impossible [dm/tools/patch_nso.py:37]().

`patch_nso.py` calculates whether a "far" patch layout is required by evaluating `NEAR_PATCH_OFF` against a 112 MB threshold (`0x7000000`) [dm/tools/patch_nso.py:40-41]():

```mermaid
title "NSO Rewriter Memory Layout Selection Flow"
flowchart TD
    Start["ParseNSOHeader"] --> Calc["Compute NEAR_PATCH_OFF & BSS Size"]
    Calc --> Check{"NEAR_PATCH_OFF > 0x7000000"}
    Check -- Yes --> FarLayout["FAR = True: PATCH_OFF = -0x2000000"]
    Check -- No --> NearLayout["FAR = False: Appended After Image"]
    FarLayout --> OutBin["Generate .patched.bin & TSV Tables"]
    NearLayout --> OutBin
```
Sources: `[dm/tools/patch_nso.py:40-44]()`

- **Near Patch Layout (`FAR = false`)**: The patch area is appended immediately after the image and `bss` section. The key page is positioned after `bss`, and the patch area reaches it via `ADRP` (±4 GB range) [dm/tools/patch_nso.py:39]().
- **Far Patch Layout (`FAR = true`)**: The patch area is placed `FRONT` (`0x2000000` bytes) *before* the module base (`PATCH_OFF` is negative), while the key page stays after `bss`. This ensures relative branches remain within ±128 MB [dm/tools/patch_nso.py:38, 41]().

Sources: `[dm/tools/patch_nso.py:37-68]()`

---

## Instruction Rewriting Engine

The rewriter scans and translates guest instructions to bridge Horizon OS kernel semantics to Apple Silicon host primitives [dm/tools/patch_nso.py:3-7]().

```mermaid
title "Instruction Rewriting Pipeline Code Mapping"
graph TD
    Sub["original_nso_binary"] --> Capstone["patch_nso.py: capstone.Cs"]
    Capstone --> Match{"Instruction Inspection"}
    Match -- "x18 r/w" --> R1["site_slot_copy -> tpidrro_el0 slot K18"]
    Match -- "mrs/msr tpidr_el0" --> R2["KTLS slot access"]
    Match -- "mrs tpidrro_el0" --> R3["KTLR Horizon ThreadLocalRegion"]
    Match -- "svc #n / cntpct_el0" --> R4["KGATE host gate lookup in gates.tsv"]
    R1 --> Out["MOD.patched.bin"]
    R2 --> Out
    R3 --> Out
    R4 --> Out
```
Sources: `[dm/tools/patch_nso.py:3-10]()`

1. **`x18` Register**: Apple kernels reserve `x18`. Guest reads/writes to `x18` are redirected to thread slot `K18` via `tpidrro_el0` [dm/tools/patch_nso.py:4]().
2. **Thread ID Registers (`tpidr_el0` / `tpidrro_el0`)**: `mrs tpidr_el0` and `msr tpidr_el0` are mapped to thread slot `KTLS`, while `mrs tpidrro_el0` maps to `KTLR` (the Horizon `ThreadLocalRegion` pointer) [dm/tools/patch_nso.py:5-6]().
3. **System Calls (`svc`) and Timers (`cntpct_el0`)**: Instructions invoking `svc #n` or reading `cntpct_el0` are rewritten into host gates where the gate address is loaded from thread slot `KGATE`. Once execution traps into C host code, `gates.tsv` is consulted based on the return address [dm/tools/patch_nso.py:7]().
4. **Key Page**: The key page stores "actual key number × 8" at the end of the data segment. Patch code fetches thread slots indirectly through this key page, allowing the loader to allocate any arbitrary key number [dm/tools/patch_nso.py:14]().

Sources: `[dm/tools/patch_nso.py:3-14]()`

---

## Registered Modification and Diagnostic Tables (Cuts, Gates, Sites, Obs)

`patch_nso.py` generates several diagnostic and fixup artifact files alongside the patched binary [dm/tools/patch_nso.py:15](). These tables are indexed by the NSO module's build ID [dm/tools/patch_nso.py:11-13]().

| Table / Output File | Description | Code / Data Entity |
| :--- | :--- | :--- |
| `<name>.cuts.tsv` | Registered binary overrides (asserts original bytes before patching; aborts on mismatch) [dm/tools/patch_nso.py:11]. | `CUTS` dictionary [dm/tools/tests/test_patches.py:45] |
| `<name>.gates.tsv` | Host gateway jump points for translated `svc` and timer instructions [dm/tools/patch_nso.py:7]. | Gate lookup table |
| `<name>.sites.tsv` | Instruction sites modified during rewriting [dm/tools/patch_nso.py:15]. | Rewritten instruction offsets |
| `<name>.obs.tsv` | Observation gates replacing entry instructions with callback hooks for diagnostics without runtime overhead [dm/tools/patch_nso.py:13]. | `OBS` dictionary [dm/tools/tests/test_patches.py:45] |
| `<name>.fixups.tsv` | Layout specifications and key page index header [dm/tools/patch_nso.py:15]. | Relocation & key metadata |

Sources: `[dm/tools/patch_nso.py:7-15](), [dm/tools/tests/test_patches.py:45-58]()`

---

## Update-Resilient Matching (`nso_match.py`) and SDK Patches (`sdk_patches.py`)

When dealing with game updates where binary build IDs change but code logic remains identical, fixed-address `CUTS` fail unless mapped. `dm/tools/nso_match.py` provides update-resilient function matching via complete unwind function extraction and fingerprinting [docs/reference/rewriter.md:16-20]().

```mermaid
title "nso_match.py and sdk_patches.py Pipeline"
flowchart TD
    NewModule["UnregisteredNSOModule"] --> ImgClass["nso_match.Image(image, text_end)"]
    ImgClass --> FDE["nso_code.fde_ranges"]
    FDE --> BodyNorm["Normalize Relocations & Callees"]
    BodyNorm --> Sha["Compute SHA-256 Digest"]
    Sha --> MatchCheck{"Unique Function Match?"}
    MatchCheck -- Yes --> ApplyPatch["Apply MATCH_CUTS / sdk_patches.py"]
    MatchCheck -- No --> FailClosed["Raise MatchError / Write match.tsv"]
```
Sources: `[docs/reference/rewriter.md:18-24](), [dm/tools/nso_match.py:46-95]()`

- **`nso_match.py`**: Extracts function boundaries from `.eh_frame_hdr` using `nso_code.fde_ranges`, normalizes relocation addresses, PC-relative branches, and checks direct callees (or system call wrappers like `svc #n; ret`) [dm/tools/nso_match.py:46-131](). Multi-function rules ensure that patches spanning several functions apply completely or not at all [docs/reference/rewriter.md:21]().
- **`sdk_patches.py`**: Applies SDK-wide `MATCH_CUTS` across titles sharing common Nintendo SDK library versions, avoiding duplicate manual entries per title [docs/reference/rewriter.md:23]().
- **Per-Game `patches.py`**: Supplies specific overrides (e.g., allocator modifications or address space adaptations for titles like *Xenoblade Chronicles 3*) [dm/games/010074F013262000/patches.py:3-23]() bound by strict validation tests (`dm/tools/tests/test_patches.py`) [dm/tools/tests/test_patches.py:44-70]().

Sources: `[docs/reference/rewriter.md:16-26](), [dm/tools/nso_match.py:46-138](), [dm/tools/tests/test_patches.py:44-70]()`

---

# Page: Module Loading and Memory Layout

# Module Loading and Memory Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/gfx/tests/t_present_alloc.m](dm/gfx/tests/t_present_alloc.m)
- [dm/gfx/tests/t_pso_pending.m](dm/gfx/tests/t_pso_pending.m)
- [dm/gfx/tools/smash_arc.py](dm/gfx/tools/smash_arc.py)
- [dm/host/dm.h](dm/host/dm.h)
- [dm/host/hle_guestthread.c](dm/host/hle_guestthread.c)
- [dm/host/hle_ro.c](dm/host/hle_ro.c)
- [dm/host/hle_svc.c](dm/host/hle_svc.c)
- [dm/host/hle_thread.c](dm/host/hle_thread.c)
- [dm/host/loader.c](dm/host/loader.c)
- [dm/host/tests/memory_profile/game_profile.h](dm/host/tests/memory_profile/game_profile.h)
- [dm/host/tests/t_heap_size.c](dm/host/tests/t_heap_size.c)
- [dm/host/tests/t_nro.c](dm/host/tests/t_nro.c)
- [dm/host/tests/t_preempt.c](dm/host/tests/t_preempt.c)
- [dm/host/tests/t_svc_memory.c](dm/host/tests/t_svc_memory.c)
- [dm/host/tests/t_symbols.c](dm/host/tests/t_symbols.c)
- [dm/host/tests/test_memory_profile.py](dm/host/tests/test_memory_profile.py)
- [dm/tools/nro_collect.py](dm/tools/nro_collect.py)
- [docs/reference/threads.md](docs/reference/threads.md)

</details>



## Purpose and Scope
This document covers the implementation details of module loading, dynamic relocation processing, core memory layout design, thread-local storage key binding, the big-stack safety mechanism, NRO module activation, and crash reporting systems within the `nxnative` host runtime (`dmhost`). These subsystems collectively replace the Horizon OS dynamic linker (`rtld`) and kernel memory management layer, enabling Nintendo Switch NSO and NRO binaries to execute natively on Apple Silicon.

Sources: [dm/host/loader.c:1-130](), [dm/host/dm.h:1-94](), [dm/host/hle_svc.c:1-75](), [dm/host/hle_ro.c:1-81]()

---

## 1. Core Structures and `module_t`

The runtime manages loaded NSO and NRO binaries via the `module_t` structure defined in `dm.h`. Each module encapsulates its mapped host memory region, symbol tables, dynamic linking pointers, and metadata (such as Build IDs and SHA-256 hashes for NRO matching).

```c
typedef struct {
    char name[16];
    uint8_t *base;             // Start address of the image (including the patch area) in the host address space
    size_t size;
    uint64_t text_end, ro_off, data_off, key_page_off, key_page_size;   // From the rewriter fixups header
    uint64_t ue_malloc_vt;     // Unreal's FMallocBinned3 vtable, found by the rewriter; 0 = none
    unsigned ue_malloc_slot;   // the slot of its name getter
    struct { char name[32]; uint64_t off; } ue_cvar[8];   
    int n_ue_cvar;
    uint64_t fps_target_ptr;   
    uint32_t fps_target_field;
    uint64_t ue_fixed_ptr;     
    uint32_t ue_fixed_field;
    uint32_t ue_fixed_flag;    
    uint64_t unity_target_fps; 
    uint64_t unity_qs_ptr;     
    uint32_t unity_qs_idx, unity_qs_arr, unity_qs_size, unity_qs_vsync;   
    uint64_t fps_state_off;    
    uint32_t render_scale_max; 
    int64_t patch_off;         // patch area relative to the base
    uint64_t image_size, file_image_len, patch_len;   
    uint64_t back_off, back_len;   
    char build_id[33];         // First 16 bytes of the NSO build ID (hex)
    unsigned key_idx[4];       // key page index of each thread slot (K18, KTLS, KTLR, KGATE)
    const Elf64_Dyn *dyn;
    const Elf64_Sym *symtab;
    const char *strtab;
    unsigned nsym;
    uint32_t *symh; unsigned symh_mask;   
    uint64_t init, init_array, init_arraysz;   
    uint64_t fini;             
    int nro;
    _Atomic int loaded;        
    uint8_t sha256[32];        
    uint32_t nro_size;         
    uint8_t *pristine; size_t pristine_len;   
    unsigned loads;            
} module_t;
```

To bridge high-level system concepts to concrete codebase entities, the module resolution and structure layout are organized as follows:

### Diagram: Module Structure to Code Entities
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Loaded Module Descriptor"] --> B["Symbol Resolution Map"]
        B --> C["Open-Addressing Hash Table"]
    end
    subgraph "Code_Entity_Space"
        D["module_t (dm/host/dm.h)"] --> E["module_sym (dm/host/loader.c)"]
        E --> F["build_symhash (dm/host/loader.c)"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [dm/host/dm.h:47-85](), [dm/host/loader.c:68-103]()

---

## 2. Module Loading and Relocation (`loader.c`)

The loader (`loader.c`) acts as the Horizon OS runtime linker (`rtld`) counterpart. It handles mapping executable files, establishing thread-local storage (TLS) slot indices, parsing dynamic tags, and resolving cross-module relocations.

### Dynamic Segment Parsing and Symbol Hashing
When a module is loaded, `parse_dynamic()` scans the `MOD0` header to locate dynamic section entries (`DT_SYMTAB`, `DT_STRTAB`, `DT_INIT`, `DT_INIT_ARRAY`) [dm/host/loader.c:52-63](). To avoid linear scan bottlenecks during symbol lookup across modules, `build_symhash()` constructs an open-addressing hash table (`symh`) using FNV-1a hashing (`sym_hash()`) [dm/host/loader.c:75-89]().

### Relocation Handling
Modules use standard ELF relocation types (such as `R_AARCH64_ABS64`, `R_AARCH64_GLOB_DAT`, `R_AARCH64_JUMP_SLOT`, and `R_AARCH64_RELATIVE`) defined in `dm.h` [dm/host/dm.h:41](). The loader traverses dynamic relocation arrays to adjust internal pointers relative to the host load base (`base`).

### Thread-Local Storage and Parameter Keys
The loader allocates pthread keys for guest architecture registers and parameters via `create_keys()` and validates thread-specific data structures using `tsd_check()` [dm/host/loader.c:36-49](). Four thread-local slots are maintained:
- `g_key18`: Switch register `x18` shadow slot.
- `g_keytls`: Thread Local Region (`tpidr_el0`).
- `g_keytlr`: Thread Local Read-Only Region (`tpidrro_el0`).
- `g_keygate`: Host gate entry tracking [dm/host/dm.h:91-92]().

### Diagram: Loader Relocation and Binding
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["NSO Binary Image"] --> B["MOD0 Parsing"]
        B --> C["Relocation Resolution"]
        C --> D["TSD & Key Verification"]
    end
    subgraph "Code_Entity_Space"
        E["load_modules (dm/host/loader.c)"] --> F["parse_dynamic (dm/host/loader.c)"]
        F --> G["relocate (dm/host/loader.c)"]
        G --> H["tsd_check (dm/host/loader.c)"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: [dm/host/loader.c:36-89](), [dm/host/dm.h:41-92]()

---

## 3. Address Space Layout, Aliasing, and Stacks

`nxnative` reserves a contiguous block of virtual address space (`DM_GAME_MEM_RESERVE`) partitioned to mirror the Horizon OS memory layout [dm/host/hle_svc.c:22-31](). 

- **Address Space Reserve**: A virtual address region (`g_as`) is reserved using `mmap` to contain guest heaps, stacks, and alias regions [dm/host/hle_svc.c:30-31]().
- **Alias Region**: Mapped for virtual address memory operations and resource mirroring (`g_alias`) [dm/host/hle_svc.c:44]().
- **Stack Region**: Dedicated space allocated for guest thread stacks (`g_stack`) [dm/host/hle_svc.c:48]().
- **Heap Region**: The remaining portion of the reserved block acting as the application memory pool (`g_heap`), managed via `SetHeapSize` and queried through `dm_guest_heap_readable()` and `dm_guest_heap_range()` [dm/host/hle_svc.c:32-43]().

### Big-Stack Entry Mechanism
Guest threads on Horizon OS frequently operate with constrained stacks. Host HLE take-overs often exceed this budget due to path buffers and deep call stacks. The runtime implements a big-stack transition mechanism that inspects whether the stack pointer lies within the guest address block (`dm_guest_as_contains()`) [dm/host/hle_svc.c:51]() and switches execution to a dedicated host stack when necessary.

Sources: [dm/host/hle_svc.c:22-52]()

---

## 4. NRO Loading and Crash Reporting

### NRO Loading (`hle_ro.c`)
Unlike static NSO modules, NRO modules (such as downloadable content or game-specific dynamic libraries) are loaded at runtime through `nn::ro` interfaces. Since the host replaces Horizon's `ldr:ro` service, `h_ro_LoadModule` intercepts module loading requests, computes the SHA-256 hash of the incoming NRO image, locates the pre-rewritten module via `nro_find()`, relocates it against currently loaded modules, and executes its `DT_INIT` routine [dm/host/hle_ro.c:66-81]().

### Crash Reporting and Diagnostics
The runtime intercepts fatal signals and hardware exceptions to produce detailed crash diagnostics. It translates faulting addresses to module-relative offsets using `module_of()` [dm/host/loader.c:113-120](), walks frame pointers to generate backtraces, and logs thread activity state to diagnose execution stalls or memory violations.

Sources: [dm/host/hle_ro.c:66-81](), [dm/host/loader.c:113-120]()

---

# Page: Host Runtime (dmhost)

# Host Runtime (dmhost)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100000000010000/README.md](dm/games/0100000000010000/README.md)
- [dm/host/Makefile](dm/host/Makefile)
- [dm/host/dm.h](dm/host/dm.h)
- [dm/host/dm_input.h](dm/host/dm_input.h)
- [dm/host/front_mac.m](dm/host/front_mac.m)
- [dm/host/hle_guestthread.c](dm/host/hle_guestthread.c)
- [dm/host/hle_hid.c](dm/host/hle_hid.c)
- [dm/host/hle_svc.c](dm/host/hle_svc.c)
- [dm/host/hle_thread.c](dm/host/hle_thread.c)
- [dm/host/loader.c](dm/host/loader.c)
- [dm/host/pad_switch2_apple.h](dm/host/pad_switch2_apple.h)
- [dm/host/pad_switch2_apple.m](dm/host/pad_switch2_apple.m)
- [dm/host/switch2_proto.h](dm/host/switch2_proto.h)
- [dm/host/tests/Makefile](dm/host/tests/Makefile)
- [dm/host/tests/memory_profile/game_profile.h](dm/host/tests/memory_profile/game_profile.h)
- [dm/host/tests/t_heap_size.c](dm/host/tests/t_heap_size.c)
- [dm/host/tests/t_hid.c](dm/host/tests/t_hid.c)
- [dm/host/tests/t_preempt.c](dm/host/tests/t_preempt.c)
- [dm/host/tests/t_svc_memory.c](dm/host/tests/t_svc_memory.c)
- [dm/host/tests/t_switch2.c](dm/host/tests/t_switch2.c)
- [dm/host/tests/test_memory_profile.py](dm/host/tests/test_memory_profile.py)
- [docs/playing.md](docs/playing.md)
- [docs/reference/services.md](docs/reference/services.md)
- [docs/reference/threads.md](docs/reference/threads.md)

</details>



The host runtime (`dmhost`) replaces Horizon OS kernel and system services with native implementations running directly on Apple Silicon (macOS and iOS). Rather than emulating hardware instruction sets or OS kernels, `dmhost` intercepts Nintendo Switch system calls (`svc`), redirects dynamic library imports (`swhle` and `swforce` tables), and routes high-level service requests (`nn::fs`, `nn::audren`, `nn::hid`, `nn::oe`) directly to host OS facilities (POSIX APIs, CoreAudio, Metal, and the Apple file system) `[dm/host/hle_svc.c:1-81]` `[dm/host/hle_fs.c:1-6]`. 

This parent page provides a high-level overview of the host runtime subsystems. For detailed technical specifications, consult the respective child pages linked below.

Title: Host Runtime Architecture
```mermaid
graph TD
    subgraph "Guest Space"
      N["Rewritten NSO"] --> S["svc #imm / swforce"]
    end
    subgraph "Host Runtime (dmhost)"
      S --> SVC["hle_svc.c Dispatcher"]
      SVC --> FS["hle_fs.c Mounts"]
      SVC --> TH["hle_thread.c Threading"]
      SVC --> AUD["hle_audren.c Audio"]
      SVC --> HID["hle_hid.c npad/touch"]
      SVC --> OE["hle_oe.c Applets"]
      SVC --> FPS["hle_fpslock.c Frame Pacing"]
    end
    subgraph "Host OS / Frameworks"
      FS --> APFS["APFS clonefile"]
      AUD --> CA["CoreAudio"]
      HID --> MAC["macOS/iOS Input"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[dm/host/hle_svc.c:1-81]`, `[dm/host/hle_fs.c:1-50]`, `[dm/host/hle_thread.c:1-11]`

---

## 3.1 Kernel Services and SVC Dispatch

The kernel services layer intercepts Horizon OS system calls via `hle_svc.c` and hooks symbol imports via `hle_table.c` and `hle.c` `[dm/host/hle_svc.c:1-81]` `[dm/host/hle.h:1-47]`. Memory mapping system calls manage guest address space reserves, application memory pool (`APP_POOL`) limits, and heap growth spans `[dm/host/hle_svc.c:12-50]`. 

For detailed information on memory mapping syscalls, `GetInfo` queries, app pool sizing, and symbol hooking wiring via `hle_sdkinit.c`, see [Kernel Services and SVC Dispatch](#3.1).

Sources: `[dm/host/hle_svc.c:1-81]`, `[dm/host/hle.h:1-47]`

---

## 3.2 Threading and Synchronization

Guest thread creation, core affinity masks (`hle_thread.c`), and thread synchronization primitives are managed to approximate Horizon OS multithreading semantics on POSIX threads `[dm/host/hle_thread.c:1-11]`. This includes preemption approximations, condition variables, address arbiters (`WaitForAddress`/`SignalToAddress`), precise sleep functions, and GC-safe thread context APIs supporting garbage collectors like Boehm/IL2CPP `[dm/host/hle_thread.c:44-55]`.

For detailed implementation mechanics on thread creation, synchronization state machines, and concurrency handling, see [Threading and Synchronization](#3.2).

Sources: `[dm/host/hle_thread.c:1-84]`, `[docs/reference/threads.md:1-55]`

---

## 3.3 Filesystem and Save Data

The filesystem layer (`hle_fs.c`) maps Horizon OS service mounts (`rom`, `save`, `temp`, `aoc`) directly to host directories on APFS `[dm/host/hle_fs.c:1-6]`. It handles case-sensitivity mapping via extended attributes (`xattrs`), transactional save states using APFS `clonefile` and `renamex_np`, save poisoning on write failures, and sparse/hole maps for zero-stripped archives `[dm/host/hle_fs.c:33-56]`.

Title: Filesystem Transaction Pipeline
```mermaid
graph TD
    subgraph "Filesystem Subsystem"
      M["h_fs_MountSave()"] --> T["hle_fs.c mount_t"]
      T --> W["Working Dir (.work)"]
      W --> CF["clonefile() & xattrs"]
      W --> CM["h_fs_Commit()"]
      CM --> RN["renamex_np(RENAME_SWAP)"]
    end
    subgraph "Failure Handling"
      W --> P["save_poison_txn()"]
      P --> FF["front_save_failed()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[dm/host/hle_fs.c:33-56]`, `[dm/host/tests/t_fs.c:1-36]`

For detailed documentation on mount tables, xattr case preservation, atomic commits, and test injection hooks (`DM_TEST_FS_FAILAT`), see [Filesystem and Save Data](#3.3).

Sources: `[dm/host/hle_fs.c:1-100]`, `[dm/host/tests/t_fs_case.c:1-30]`

---

## 3.4 Audio Subsystem

The audio subsystem processes audio renderer command-lists via `hle_audren.c` and feeds the host output ring buffer through `hle_audio.c`. It manages sample rate conversions, codec and Vorbis decoding, haptics, and audio unit synchronization with the host platform audio graph.

For details on command-list parsing, SPSC audio ring buffers, and decoding pipelines, see [Audio Subsystem](#3.4).

Sources: `[dm/host/dm.h:1-20]`, `[dm/host/Makefile:1-30]`

---

## 3.5 Input, Applets and Lifecycle Services

Input handling (`hle_hid.c`) processes `npad`, touch, and motion controller states, mapping virtual gamepads and system software keyboards (`swkbd`) to host UI events `[dm/host/hle_hid.c:1-10]`. Operation and focus modes (`hle_oe.c`) manage lifecycle transitions, while auxiliary stubs handle account, friends, time, pctl, NFC, and dynamic library loading (`ro`) `[dm/host/tests/t_hid.c:1-20]`.

For detailed breakdowns of HID receipt generation, software keyboard state machines, and operation mode notifications, see [Input, Applets and Lifecycle Services](#3.5).

Sources: `[dm/host/hle_hid.c:1-40]`, `[dm/host/tests/t_hid.c:1-30]`

---

## 3.6 Movie and Media Decoding

Movie and cutscene playback relies on the `movie::Decoder` HLE implementation built on top of vendored `libvpx`, `dav1d`, and `stb_vorbis` libraries `[dm/host/Makefile:27-49]`. It supports native-texture output modes and asynchronous worker threads to decode video frames directly into host-accessible pixel buffers.

For architectural details on video stream demuxing, frame scheduling, and native texture upload integration, see [Movie and Media Decoding](#3.6).

Sources: `[dm/host/Makefile:25-50]`

---

## 3.7 Frame Pacing, Cheats and Engine Tweaks

Frame pacing and game speed control are handled via `hle_fpslock.c` and `nvn_fstep` frame-stepping logic, supporting thermal-aware pacing and target frame rates `[dm/host/dm.h:56-65]`. Additionally, an Atmosphère-compatible cheats virtual machine allows dynamic memory patches during runtime `[dm/host/tests/Makefile:115-120]`, while Unreal Engine cvar overrides adjust engine parameters.

For details on frame-stepping state machines, cheat scripting, and cvar overrides, see [Frame Pacing, Cheats and Engine Tweaks](#3.7).

Sources: `[dm/host/dm.h:56-65]`, `[dm/host/tests/Makefile:115-120]`

---

# Page: Kernel Services and SVC Dispatch

# Kernel Services and SVC Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010055D009F78000/README.md](dm/games/010055D009F78000/README.md)
- [dm/games/010055D009F78000/patches.py](dm/games/010055D009F78000/patches.py)
- [dm/host/dm.h](dm/host/dm.h)
- [dm/host/hle.c](dm/host/hle.c)
- [dm/host/hle_guestthread.c](dm/host/hle_guestthread.c)
- [dm/host/hle_os.c](dm/host/hle_os.c)
- [dm/host/hle_svc.c](dm/host/hle_svc.c)
- [dm/host/hle_thread.c](dm/host/hle_thread.c)
- [dm/host/loader.c](dm/host/loader.c)
- [dm/host/tests/memory_profile/game_profile.h](dm/host/tests/memory_profile/game_profile.h)
- [dm/host/tests/t_clockwait.c](dm/host/tests/t_clockwait.c)
- [dm/host/tests/t_heap_size.c](dm/host/tests/t_heap_size.c)
- [dm/host/tests/t_preempt.c](dm/host/tests/t_preempt.c)
- [dm/host/tests/t_svc_memory.c](dm/host/tests/t_svc_memory.c)
- [dm/host/tests/test_memory_profile.py](dm/host/tests/test_memory_profile.py)
- [dm/tools/tests/test_x18_sysreg.py](dm/tools/tests/test_x18_sysreg.py)
- [docs/reference/threads.md](docs/reference/threads.md)

</details>



## Purpose and Scope

This page details the implementation of the Horizon OS kernel layer within the host runtime, focusing on system call (SVC) dispatch, guest address space partitioning, memory management syscalls, system information queries (`GetInfo`), application memory pool limits, symbol hooking, and the wiring mechanics across `hle_svc.c`, `hle.c`, `hle_os.c`, and related host translation modules.

Sources: `[dm/host/hle_svc.c:1-3](), [dm/host/hle.c:1-5](), [dm/host/hle_os.c:1-3]()`

---

## 1. SVC Dispatch and Gate Routing Architecture

When the rewriter processes a Nintendo Switch binary, instructions such as `svc #imm`, `mrs xN, cntpct_el0`, and observation sites are replaced with branch targets pointing to host gate routines `gate_register` and `gate_dispatch` [dm/host/hle.c:47-51](), [dm/host/hle.c:100-108](). 

The host handles these through a fast open-addressing hash table lookup (`gate_t g_gate`) keyed by the absolute return/call address (`ret_abs`) [dm/host/hle.c:94-98]().

```mermaid
graph TD
    subgraph "Guest Execution Space"
        A["Guest Instruction svc / mrs" [dm/host/hle.c:86-89]] --> B["gate_dispatch hle.c" [dm/host/hle.c:86-108]]
    end
    subgraph "Host Routing Layer hle.c"
        B --> C["gate_h ret_abs" [dm/host/hle.c:94-98]]
        C -->|G_CNTPCT / G_CNTVCT| D["guest_ticks / guest_ns hle_os.c" [dm/host/hle_os.c:39-66]]
        C -->|G_OBS| E["g_obs_fn Callback hle.c" [dm/host/hle.c:90-93]]
        C -->|G_SVC| F["thr_svc_enter & svc_dispatch hle_svc.c" [dm/host/hle_svc.c:1-3]]
    end
    subgraph "Kernel Service hle_svc.c"
        F --> G["Execute Syscall Handler" [dm/host/hle_svc.c:1-12]]
        G --> H["thr_svc_leave" [docs/reference/threads.md:51-55]]
    end
    
    Sources: "[dm/host/hle.c:86-108](), [dm/host/hle_svc.c:1-12]()"
```

When a guest invokes an SVC:
1. `gate_dispatch` looks up the instruction return address in `g_gate` [dm/host/hle.c:94-108]().
2. For `G_SVC`, it registers the active register state via `thr_svc_enter` for debugging and thread context preservation.
3. It delegates control to the corresponding subsystem dispatcher.
4. Syscall numbers below `0x80` map to Horizon OS kernel functions (memory, threads, synchronization), while numbers `>= 0x80` handle custom host extensions (`svc_host_call` for zlib decoding, Tact, and Granny decompression).

Sources: `[dm/host/hle.c:86-108](), [dm/host/hle_svc.c:1-12]()`

---

## 2. Memory Management and Address Space Layout (`hle_svc.c`)

The host runtime reserves a single large contiguous block of guest virtual address space (`g_as`) to mirror the Nintendo Switch's memory layout without allocating physical backing memory upfront [dm/host/hle_svc.c:13-32]().

```mermaid
graph TD
    subgraph "Guest Address Space RESERVE: 5GB dm/host/hle_svc.c"
        AS["g_as mmap PROT_NONE" [dm/host/hle_svc.c:13-32]] --> Alias["Alias Region g_alias" [dm/host/hle_svc.c:44-49]]
        AS --> Stack["Stack Region g_stack" [dm/host/hle_svc.c:48-51]]
        AS --> Heap["Heap Region g_heap" [dm/host/hle_svc.c:32-43]]
    end
    subgraph "Host Tracking Layer"
        Alias --> AliasBits["alias_pages g_alias_bits" [dm/host/hle_svc.c:45-47]]
        Heap --> HeapQuery["SetHeapSize & QueryMemory" [dm/host/hle_svc.c:32-43]]
    end

    Sources: "[dm/host/hle_svc.c:13-78]()"
```

### Initialization and Partitions
`mem_init()` allocates a 5 GB (or game-profile specified `DM_GAME_MEM_RESERVE`) virtual block (`g_as`) using `mmap` with `PROT_NONE` and `MAP_ANON` [dm/host/hle_svc.c:13-32](). This region is divided into fixed segments:
- **Alias Region (`g_alias`)**: Used for virtual address memory pools, node areas, and resource loading via `MapPhysicalMemory` [dm/host/hle_svc.c:44-49]().
- **Stack Region (`g_stack`)**: Allocates guest thread stacks [dm/host/hle_svc.c:48-51]().
- **Heap Region (`g_heap`)**: Serves application memory requests via `SetHeapSize` and `QueryMemory` [dm/host/hle_svc.c:32-43]().

### Mapping and Querying Syscalls
- **`SetHeapSize`**: Adjusts the size of the application heap within `g_heap_cap` [dm/host/hle_svc.c:32-43]().
- **`QueryMemory`**: Reports memory attributes using internal mapping state and bitmap trackers (`g_alias_bits`, `g_alias_exposed`) [dm/host/hle_svc.c:44-49]().
- **`MapPhysicalMemory` / `UnmapPhysicalMemory`**: Binds physical memory pages to the alias region using the alias page bitmap [dm/host/hle_svc.c:44-49]().

Sources: `[dm/host/hle_svc.c:13-78]()`

---

## 3. System Information (`GetInfo`) and App Pool Limits

The `GetInfo` SVC retrieves system configuration, core availability, and memory pool statistics [dm/host/hle_svc.c:1-3](). 

### Key `GetInfo` Selectors
`hle_svc.c` implements handling for identifiers such as core masks, priority masks, alias bounds, heap bounds, total/used memory metrics, and program identifiers.

### Application Pool Limits (`APP_POOL`)
The Switch operating system provides an application memory pool (typically 3285 MB on 4 GB hardware models) [dm/host/hle_svc.c:22-31](). `hle_svc.c` and game profiles define memory pool boundaries. The available heap size is dynamically calculated by subtracting image footprints and large `.bss` sections from the total application pool size [dm/host/hle_svc.c:32-43]().

Sources: `[dm/host/hle_svc.c:1-78]()`

---

## 4. Symbol Hooking, Wiring, and HLE Dispatch (`hle.c`, `hle_table.c`, `hle_sdkinit.c`)

Service-layer calls (such as `nn::fs`, `nn::oe`, `nn::pctl`) and system initializations are wired through Mach-O custom sections (`swhle` and `swforce`) defined in `hle.h` [dm/host/hle.c:8-49]().

```mermaid
graph TD
    subgraph "Guest Symbol Space"
        A["Import Resolution resolve_import" [dm/host/hle.c:51-79]] --> B["hle_find swhle section" [dm/host/hle.c:32-49]]
    end
    subgraph "Host Routing hle.c"
        B -->|Found| C["hlecount_wrap & Host Function" [dm/host/hle.c:51-56]]
        B -->|Not Found| D["unimpl_c & unimpl_stubs entry.S" [dm/host/hle.c:8-21]]
    end
    subgraph "Gate Handling hle.c"
        E["gate_register" [dm/host/hle.c:100-108]] --> F["g_gate Hash Table" [dm/host/hle.c:94-98]]
    end

    Sources: "[dm/host/hle.c:30-108]()"
```

- **`resolve_import`**: Scans the `__DATA,swhle` section at runtime using a name hash (`name_h`) to resolve imported symbols to host implementations or counter wrappers (`hlecount_wrap`) [dm/host/hle.c:30-56]().
- **Unimplemented Stubs**: Unresolved symbols fall back to dynamically allocated stub entries (`unimpl_stubs`) in `entry.S` which log unhandled guest imports via `unimpl_c` [dm/host/hle.c:8-21]().
- **`gate_register`**: Registers absolute return addresses for system calls and counter reads into the open-addressing hash table `g_gate` [dm/host/hle.c:86-108]().

Sources: `[dm/host/hle.c:1-108]()`

---

## 5. Host OS Miscellaneous and Side Tables (`hle_os.c`)

`hle_os.c` provides common host utilities, guest object tracking, and monotonic timing [dm/host/hle_os.c:1-43]().

- **Guest Object Side Table (`objmap_*`)**: Implements an open-addressing hash table (`g_om`) mapping guest pointers to host runtime objects, protected by `g_om_lock` [dm/host/hle_os.c:8-38]().
- **Monotonic Clocks and Tick Conversion**: Implements `now_ns()`, `guest_ns()`, and `guest_ticks()` using Mach absolute timebases (`mach_absolute_time()`) [dm/host/hle_os.c:39-66](). It handles deterministic clock stepping (`DM_DETCLOCK`) and freeze states for background transitions [dm/host/hle_os.c:49-97]().

Sources: `[dm/host/hle_os.c:1-99]()`

---

## 6. Unreal Memory Allocator and Heap Spans (`hle_uemalloc.c`)

Unreal Engine's `FMallocBinned3` reserves massive address spaces that mobile hosts cannot accommodate [dm/host/hle_uemalloc.c:1-5](). The host implements host-side integration modules to bridge Unreal memory requests to host allocation zones.

- **Virtual Span Alignment**: Wwise and other middleware mask interior pointers returned by Unreal's heap to find span headers. The runtime aligns allocations to span boundaries and hooks into vtable slot layouts (`UE5`, `UE4_27`, `UE5_6`, `UE3`) to route `Malloc`, `Realloc`, and `Free` directly to host allocation zones (`malloc_zone_malloc`, `malloc_zone_free`).

Sources: `[dm/host/hle_uemalloc.c:1-68]()`

---

# Page: Threading and Synchronization

# Threading and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010005501E68C000/README.md](dm/games/010005501E68C000/README.md)
- [dm/games/010013C00E930000/README.md](dm/games/010013C00E930000/README.md)
- [dm/games/010014E00DB56000/README.md](dm/games/010014E00DB56000/README.md)
- [dm/games/0100E44016C22000/README.md](dm/games/0100E44016C22000/README.md)
- [dm/games/0100F5D01DA3A000/README.md](dm/games/0100F5D01DA3A000/README.md)
- [dm/host/dm.h](dm/host/dm.h)
- [dm/host/hle_guestthread.c](dm/host/hle_guestthread.c)
- [dm/host/hle_svc.c](dm/host/hle_svc.c)
- [dm/host/hle_thread.c](dm/host/hle_thread.c)
- [dm/host/loader.c](dm/host/loader.c)
- [dm/host/tests/memory_profile/game_profile.h](dm/host/tests/memory_profile/game_profile.h)
- [dm/host/tests/t_heap_size.c](dm/host/tests/t_heap_size.c)
- [dm/host/tests/t_pollwait.c](dm/host/tests/t_pollwait.c)
- [dm/host/tests/t_preempt.c](dm/host/tests/t_preempt.c)
- [dm/host/tests/t_svc_memory.c](dm/host/tests/t_svc_memory.c)
- [dm/host/tests/test_memory_profile.py](dm/host/tests/test_memory_profile.py)
- [docs/reference/threads.md](docs/reference/threads.md)

</details>



### Purpose and Scope
This document details the native implementation of Nintendo Switch (Horizon OS) thread management and synchronization primitives within `nxnative`'s host runtime layer (`dmhost`). Rather than emulating the guest kernel, `nxnative` intercepts Horizon system calls (`SVC`) and maps each guest thread directly to a host POSIX thread (`pthread_t`). The Software Development Kit's (`nn::os`) user-space threading primitives run unmodified on top of host-backed synchronization layers, ensuring high compatibility with games built using the Nintendo SDK.

---

### 1. Guest Thread Lifecycle and Host Mapping

Guest threads are managed via `thr_t` control blocks defined in `dm/host/hle_thread.c`. Each guest thread corresponds to a unique host `pthread` and is assigned a guest handle managed by a global handle table (`g_h`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Guest Thread Spawn"] --> B["Horizon SVC CreateThread"]
      B --> C["Host pthread Creation"]
      C --> D["Handle Allocation"]
    end
    subgraph "Code Entity Space"
      E["svc_dispatch (hle_svc.c)"] --> F["h_new (hle_thread.c)"]
      F --> G["thr_t struct (hle_thread.c)"]
      G --> H["pthread_create (hle_thread.c)"]
    end
    A --> E
    B --> F
    C --> H
    D --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Guest Thread Lifecycle Mapping to Host Entities*

Key data structures and handle mechanisms in `[dm/host/hle_thread.c]()`:
*   `thr_t`: Represents the thread control block tracking state, execution arguments, entry points, stack pointers, and synchronization wait states `[dm/host/hle_thread.c:54-85]()`.
*   `h_new()` / `h_get()`: Allocates and retrieves kernel object handles from the fixed-size handle table `[dm/host/hle_thread.c:40-70]()`.
*   `H_CUR_THREAD`: Special handle reference (`0xFFFF8000u`) resolving to the current thread via thread-local storage key `g_keythr` `[dm/host/hle_thread.c:31-76]()`.

Sources: `[dm/host/hle_thread.c:1-85](), [dm/host/dm.h:70]()`

---

### 2. Core Masks and Preemption Approximation

Horizon schedules threads per core based on core masks and priorities. Because host threads execute natively on Apple Silicon without a true guest scheduler, `nxnative` approximates preemption to prevent starvation and satisfy tight inter-thread timing dependencies required by games.

*   **Preemption Yields (`dm_yield_to_core_peers`)**: When an SVC wakes a higher-priority thread pinned to the same core, the current thread yields control until target peers are waiting or sleeping, bounded by a timeout `[dm/host/hle_thread.c:58-76]()`.
*   **Core Mask Enforcement**: Setting thread core masks moves the ideal core into the new mask if required, ensuring `GetCurrentProcessorNumber` never returns a core the thread cannot run on `[docs/reference/threads.md:30-35]()`.
*   **Ideal Core Resolution**: Negative ideal core indices (such as `-2` for process default) correctly resolve to core `0` `[docs/reference/threads.md:36-41]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Set Thread Core Mask"] --> B["Adjust Ideal Core"]
      B --> C["Validate Processor Number"]
    end
    subgraph "Code Entity Space"
      D["svc_thread (hle_thread.c)"] --> E["SetThreadCoreMask (hle_thread.c)"]
      E --> F["thr_t.core (hle_thread.c)"]
      F --> G["GetCurrentProcessorNumber (hle_thread.c)"]
    end
    A --> D
    B --> E
    C --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Core Mask and Processor Number Resolution*

Sources: `[dm/host/hle_thread.c:50-76](), [docs/reference/threads.md:5-42]()`

---

### 3. Synchronization Primitives: Locks, Condvars, and Address Arbiters

Synchronization services mirror Mesosphere (Atmosphère's kernel) behaviors, utilizing a global host mutex `G` alongside per-thread condition variables (`pthread_cond_t cv`) `[dm/host/hle_thread.c:11-64]`:

*   **ArbitrateLock / ArbitrateUnlock (`0x1A`, `0x1B`)**: Implements user-space atomic locking with waiter bit tracking (`WAITERS_BIT` at `0x40000000u`) `[dm/host/hle_thread.c:6]()`.
*   **Process-Wide Keys (`WaitProcessWideKeyAtomic`, `SignalProcessWideKey`)**: Used for atomic condition variable signaling across shared memory regions `[dm/host/hle_thread.c:7]()`.
*   **Address Arbiters (`WaitForAddress`, `SignalToAddress`)**: Low-level synchronization primitives mapped directly to host condition waiting queues `[dm/host/hle_thread.c:8]()`.

Sources: `[dm/host/hle_thread.c:1-11]()`

---

### 4. Precise Sleep and Timing

*   **SleepThread (`0x0B`)**: Implements precise thread suspension. Timed waits interface with host monotonic clocks, handling interruptions and timeout error codes (`R_TIMEOUT` at `0xEA01u`, `R_CANCELLED` at `0xEC01u`) `[dm/host/hle_thread.c:4, 24-29]()`.
*   **System Counters (`cntpct` / `cntvct`)**: Intercepted via gate dispatch to translate host nanoseconds into the guest's 19.2 MHz system counter format.

Sources: `[dm/host/hle_thread.c:4](), [dm/host/hle.h:70]()`

---

### 5. GC-Safe Thread Context APIs and Stop-the-World

Garbage collection frameworks (such as IL2CPP used in Unity-based Switch titles) require "Stop-the-World" pauses. `nxnative` implements thread suspension and resumption using atomic request flags and conditional signaling `[docs/reference/threads.md:51-55]()`.

*   **Pause State Fields (`thr_t`)**: Tracks pending suspension requests. SVC gate frames (`thr_svc_enter` / `thr_svc_leave`) and signal handlers capture full register states when interrupted inside guest code or entering an SVC `[docs/reference/threads.md:55]()`.
*   **Context API (`GetThreadContext3`)**: Fetches Horizon's `ThreadContext` structures for garbage collection root scanning `[docs/reference/threads.md:51-55]()`.

Sources: `[dm/host/hle_thread.c:50-85](), [docs/reference/threads.md:51-55]()`

---

### 6. Host-Initiated Guest Threads

Certain engine tasks (such as pre-decoding routines or helper workers) require execution contexts capable of invoking the game's native allocators and SDK locks.

*   **`dm_guest_thread_spawn`**: Allocates an SDK `ThreadType` structure and a stack, invoking `CreateThread` and `StartThread` directly through symbol resolution (`guest_sym`).
*   **Host-Owned Flags**: Background threads spawned by the host are marked as host-owned (`host_owned`), exempting them from core peer scheduling stalls `[dm/host/hle_thread.c:69]()`.

Sources: `[dm/host/hle_thread.c:50-70]()`

---

# Page: Filesystem and Save Data

# Filesystem and Save Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010015100B514000/README.md](dm/games/010015100B514000/README.md)
- [dm/games/010015100B514000/game.tsv](dm/games/010015100B514000/game.tsv)
- [dm/host/hle_fs.c](dm/host/hle_fs.c)
- [dm/host/romfs_image.h](dm/host/romfs_image.h)
- [dm/host/save_sync.c](dm/host/save_sync.c)
- [dm/host/save_sync.h](dm/host/save_sync.h)
- [dm/host/tests/t_fs.c](dm/host/tests/t_fs.c)
- [dm/host/tests/t_fs_case.c](dm/host/tests/t_fs_case.c)
- [dm/host/tests/t_fs_stub.c](dm/host/tests/t_fs_stub.c)
- [dm/host/tests/t_save_sync.c](dm/host/tests/t_save_sync.c)
- [dm/host/tests/t_save_sync_metadata.c](dm/host/tests/t_save_sync_metadata.c)
- [dm/tools/fuzz/corpus/nacp/title-bomb.bin](dm/tools/fuzz/corpus/nacp/title-bomb.bin)
- [dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin](dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin)
- [dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak](dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak)
- [dm/tools/fuzz/fuzz_nacp.py](dm/tools/fuzz/fuzz_nacp.py)
- [dm/tools/fuzz/fuzzlib.py](dm/tools/fuzz/fuzzlib.py)
- [dm/tools/fuzz/known.tsv](dm/tools/fuzz/known.tsv)
- [dm/tools/nacp.py](dm/tools/nacp.py)
- [dm/tools/romfs.py](dm/tools/romfs.py)
- [dm/tools/tests/test_nsp_space.py](dm/tools/tests/test_nsp_space.py)
- [dm/tools/tests/test_romfs_read.py](dm/tools/tests/test_romfs_read.py)

</details>



## Purpose and Scope
This section details the Host Runtime filesystem implementation (`dm/host/hle_fs.c`), which replaces Horizon OS's `fsp-srv` system service by directly routing guest file operations (`nn::fs`) to the host operating system (macOS/iOS APFS) [dm/host/hle_fs.c:1-6](). It covers mount point management for `rom`, `save`, `temp`, and add-on content (`aoc`) [dm/host/hle_fs.c:1-4](), case-sensitivity mapping via extended attributes (`xattrs`) [dm/host/hle_fs.c:18](), transactional saves utilizing APFS copy-on-write primitives (`clonefile` and `renamex_np`) [dm/host/hle_fs.c:17-38](), RomFS image support (`romfs_image.h`) [dm/host/hle_fs.c:19](), save poisoning [dm/host/hle_fs.c:59-61](), and cloud save synchronization (`save_sync.h`) [dm/host/hle_fs.c:20]().

Sources: `[dm/host/hle_fs.c:1-21]()`, `[dm/host/tests/t_fs.c:1-9]()`

---

## 1. Mount Points and Path Resolution

The host filesystem engine maintains up to `MAX_MOUNT` (512) active mount entries (`mount_t`) in `g_mnt` to translate guest virtual paths (such as `rom:/`, `save:/`, `temp:/`, and `aoc:/`) into physical host directories [dm/host/hle_fs.c:35-63]().

*   `rom` -> Mapped to `$DM_ROMFS` (defaulting to `$DM_ROOT/romfs`, read-only; can alternatively point to a packed RomFS image file parsed via `romfs_img`) [dm/host/hle_fs.c:2-3,40-42]().
*   `save` -> Mapped to `$DM_SAVE` (must point to this run's copy of the standard save reference; missing configurations trigger an abort) [dm/host/hle_fs.c:3]().
*   `temp` -> Mapped to `$DM_TEMP` (defaulting to `$DM_ROOT/run/platform/temp`) [dm/host/hle_fs.c:4]().

Guest paths adhere to Horizon conventions (`rom:/data/x`). `FileHandle` and `DirectoryHandle` are 8-byte values shifted left by 4 (`FH_OUT` / `FH_IN`) to maintain 16-byte alignment while safely embedding host file descriptors or RomFS image indices (`IMG_HANDLE`) [dm/host/hle_fs.c:5,43-51]().

Title mount scaling (such as in *Monster Hunter Rise*, which mounts 252 add-on content licenses sequentially) requires a large mount table limit (`MAX_MOUNT = 512`) to prevent "mount table full" aborts [dm/host/hle_fs.c:35]().

```mermaid
graph TD
    GuestAPI["nn::fs Guest Call"] -->|Path "rom:/data/x"| Dispatcher["hle_fs.c Dispatcher"]
    Dispatcher -->|Lookup| MountTable["mount_t g_mnt[]"]
    MountTable -->|rom| RomBack["$DM_ROMFS or romfs_img"]
    MountTable -->|save| SaveBack["$DM_SAVE Transactional mount_t.commit"]
    MountTable -->|temp| TempBack["$DM_TEMP Host Directory"]
```
*Sources: `[dm/host/hle_fs.c:1-63]()`*

---

## 2. Case-Sensitivity Mapping via Extended Attributes

Nintendo Switch titles require a case-sensitive filesystem, whereas host filesystems like APFS often operate in case-insensitive modes. To support this without altering global host configurations, `hle_fs.c` uses host extended attributes (`setxattr` / `getxattr`) to store exact case mappings for filenames and directories [dm/host/hle_fs.c:18]()`. Names differing only in case (e.g., `Legacy` and `legacy`) coexist correctly while preserving directory listings for the guest environment [dm/host/tests/t_fs_case.c:1-90]().

```mermaid
graph TD
    Query["h_fs_OpenFile / h_fs_CreateFile"] -->|Check xattr| APFS["APFS Host Filesystem"]
    APFS -->|Read metadata xattr| XAttr["xattr Case Registry"]
    XAttr -->|Validate Name Match| Result["Case-Sensitive Guest Mapping"]
```
*Sources: `[dm/host/hle_fs.c:18]()`, `[dm/host/tests/t_fs_case.c:1-120]()`*

---

## 3. Transactional Saves via APFS `clonefile` and `renamex_np`

To replicate Horizon OS save transaction guarantees (where modifications can be discarded or committed atomically), the host utilizes APFS copy-on-write primitives (`clonefile` and `renamex_np` with `RENAME_SWAP`) [dm/host/hle_fs.c:36-39]().

1.  **Mount Initialization**: The committed directory (`$DM_SAVE`) is cloned as a whole tree into a working directory `<commit>.work` via `clonefile` (near-zero cost copy-on-write) [dm/host/hle_fs.c:37]().
2.  **Runtime Modification**: All guest reads and writes execute entirely within the `<commit>.work` directory [dm/host/hle_fs.c:38]().
3.  **Commit Phase (`h_fs_Commit`)**: 
    *   `clonefile` duplicates the working directory to `<commit>.new` [dm/host/hle_fs.c:38]().
    *   `renamex_np(..., RENAME_SWAP)` atomically swaps `<commit>.new` with the committed directory [dm/host/hle_fs.c:38]().
    *   The old committed version is unlinked [dm/host/hle_fs.c:38]().

```mermaid
sequenceDiagram
    participant Guest as Guest Application
    participant HLE as hle_fs.c (h_fs_Commit)
    participant APFS as APFS Storage (clonefile / renamex_np)

    Guest->>HLE: h_fs_MountSave("save", ...)
    HLE->>APFS: clonefile($DM_SAVE -> .work)
    Note over Guest,APFS: All file mutations occur in .work
    Guest->>HLE: h_fs_Commit("save")
    HLE->>APFS: clonefile(.work -> .new)
    HLE->>APFS: renamex_np(RENAME_SWAP)
    APFS-->>HLE: Atomic Swap Complete
    HLE->>APFS: Unlink old committed tree
```
*Sources: `[dm/host/hle_fs.c:36-39]()`, `[dm/host/tests/t_fs_case.c:80-83]()`*

---

## 4. Save Poisoning, Error Recovery, and Fault Injection

Real hardware guarantees save space upon creation, meaning overwrites cannot fail due to disk full errors, and games frequently omit return-code checks on `WriteFile` or `SetFileSize` [dm/host/hle_fs.c:85-86]().

*   **Save Poisoning (`save_poison_txn`)**: If a host write fails (e.g., `ENOSPC`), the transaction is marked as poisoned (`g_mnt[txn].poison`) [dm/host/hle_fs.c:59-61]().
*   **Refusal Logic**: When a poisoned transaction attempts a `Commit`, the commit is rejected, the committed version remains untouched, and the working directory is discarded and re-cloned from the last valid committed state [dm/host/hle_fs.c:86-92]().
*   **Frontend Notifications**: `front_save_failed()` is invoked to alert the platform frontend [dm/host/tests/t_fs_stub.c:1-3]().
*   **Fault Injection**: Testing harnesses simulate storage failures via `DM_TEST_FS_FAIL`, forcing specific write operations to return `ENOSPC` for testing error recovery paths [dm/host/hle_fs.c:74-80]().

Sources: `[dm/host/hle_fs.c:59-92]`, `[dm/host/tests/t_fs.c:1-85]`

---

## 5. RomFS Images and Cloud Save Synchronization

To avoid flooding target devices with hundreds of thousands of individual loose files (which exhausts open file descriptors and storage APIs, as encountered with *The Legend of Zelda: Tears of the Kingdom*'s 304,000 files), RomFS directory trees can be packed into a single read-only container file (`RomFS.img`) via `dm/tools/romfs_image.py` [dm/host/hle_fs.c:40-42]().

*   **RomFS Image Structure**: The file index is read at mount time, and individual entries are addressed via `IMG_HANDLE` (with bit 58 set) [dm/host/hle_fs.c:40-46](). File reads use `pread` directly against the single open image descriptor [dm/host/hle_fs.c:40-42]().
*   **Cloud Save Sync (`save_sync.h`)**: Packed saves (`.dmsync` format containing `DMSYNC1` headers, file/folder entries, and SHA hashes) handle synchronization across host environments such as iCloud Drive, managing transfer boundaries and quiet periods (`QUIET_MS`, `FETCH_MS`) [dm/host/save_sync.c:1-123]().

Sources: `[dm/host/hle_fs.c:40-46]`, `[dm/host/save_sync.c:1-123]`, `[dm/tools/tests/test_romfs_read.py:1-65]`

---

## 6. Diagnostics, Tracing, and Unit Testing

*   **Host Unit Tests**: Filesystem semantics, case mapping, and transaction recovery are validated via dedicated test suites (`t_fs.c`, `t_fs_case.c`) compiled through `dm/host/tests/` [dm/host/tests/t_fs.c:1-10](), [dm/host/tests/t_fs_case.c:1-15]()].
*   **Cloud Save Synchronization**: Managed via `save_sync.h` hooks integrated into the mount and commit lifecycle [dm/host/hle_fs.c:20]().

Sources: `[dm/host/hle_fs.c:19-20]`, `[dm/host/tests/t_fs.c:1-10]`, `[dm/host/tests/t_fs_case.c:1-15]`

---

# Page: Audio Subsystem

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01006D0017F7A000/README.md](dm/games/01006D0017F7A000/README.md)
- [dm/gfx/nvn/nvn_primitive.h](dm/gfx/nvn/nvn_primitive.h)
- [dm/gfx/tests/t_clear_ds.m](dm/gfx/tests/t_clear_ds.m)
- [dm/gfx/tests/t_integer_blend.m](dm/gfx/tests/t_integer_blend.m)
- [dm/gfx/tests/t_primitive_restart.m](dm/gfx/tests/t_primitive_restart.m)
- [dm/gfx/tests/t_upgrade_alias.m](dm/gfx/tests/t_upgrade_alias.m)
- [dm/host/haptics_apple.h](dm/host/haptics_apple.h)
- [dm/host/haptics_apple.m](dm/host/haptics_apple.m)
- [dm/host/hle_audio.c](dm/host/hle_audio.c)
- [dm/host/hle_audren.c](dm/host/hle_audren.c)
- [dm/host/hle_bigstack.c](dm/host/hle_bigstack.c)
- [dm/host/tests/t_audio.c](dm/host/tests/t_audio.c)
- [dm/host/tests/t_audio_device.c](dm/host/tests/t_audio_device.c)
- [dm/host/tests/t_audio_spsc.c](dm/host/tests/t_audio_spsc.c)
- [dm/host/tests/t_audren_layout.c](dm/host/tests/t_audren_layout.c)
- [dm/host/tests/t_audren_work.c](dm/host/tests/t_audren_work.c)
- [dm/host/tests/t_bigstack.c](dm/host/tests/t_bigstack.c)
- [dm/host/tests/t_haptics_apple.m](dm/host/tests/t_haptics_apple.m)
- [docs/reference/audio.md](docs/reference/audio.md)

</details>



The audio subsystem in `nxnative` implements high-level emulation (HLE) of Nintendo Switch audio services (`nn::audio`), bypassing Horizon OS IPC abstraction layers by running the SDK's built-in audio renderer directly in-process and interfacing with host audio facilities (CoreAudio on macOS/iOS or a real-time silent pacing sink). This page details command-list processing in `dm/host/hle_audren.c`, host output ring buffer management in `dm/host/hle_audio.c`, codec and Vorbis decoding integration, the Core Haptics bridge (`dm/host/haptics_apple.m`), and comprehensive audio verification test suites.

Sources: [dm/host/hle_audren.c:1-15](), [dm/host/hle_audio.c:1-4](), [docs/reference/audio.md:1-5]()

---

## 1. Audio Renderer and Command-List Processing (`hle_audren.c`)

Newer Nintendo Switch SDKs link audio renderer server-side components and the CPU version of the Digital Signal Processor (DSP) command processing (`nn::audio::dsp::CommandListProcessor`) directly into application binaries. This enables "CPU rendering + manual execution" mode where `AudioRendererParameter` specifies rendering device `1` (CPU) and execution mode `1` (manual) [dm/host/hle_audren.c:1-5]().

The host intercepts audio renderer initialization functions to enforce CPU-manual execution parameters and drive rendering from a dedicated host-managed guest thread [dm/host/hle_audren.c:6-11]():
- `h_ar_WorkSize` (`_ZN2nn5audio30GetAudioRendererWorkBufferSizeERKNS0_22AudioRendererParameterE`): Intercepts work buffer size queries and rewrites parameters via `cpu_manual` [dm/host/hle_audren.c:30-34,76-84]().
- `h_ar_Open0` / `h_ar_Open` (`_ZN2nn5audio17OpenAudioRendererEPNS0_19AudioRendererHandleERKNS0_22AudioRendererParameterEPvm`): Intercepts renderer handles, updates parameters to CPU/manual mode, opens the renderer, and spawns the background render thread `render_main` [dm/host/hle_audren.c:36-40,77-90]().

```mermaid
graph TD
    title "Audio Renderer Interception and Thread Flow"
    GameSDK["Game Binary SDK"] -->|"GetAudioRendererWorkBufferSize"| h_ar_WorkSize["h_ar_WorkSize (hle_audren.c)"]
    GameSDK -->|"OpenAudioRenderer"| h_ar_Open["h_ar_Open (hle_audren.c)"]
    h_ar_Open -->|"cpu_manual"| ModifyParam["Force CPU + Manual Mode"]
    ModifyParam -->|"OpenAudioRendererHandle"| OriginalSDK["SDK In-Process Renderer"]
    OriginalSDK -->|"Spawn"| render_main["render_main (hle_audren.c)"]
    render_main -->|"ExecuteAudioRendererRendering"| CommandProcessor["CommandListProcessor"]
    CommandProcessor -->|"DeviceSink MixBuffers"| HostAudio["hle_audio.c Output Ring"]

    subgraph "Code Entity Space"
        h_ar_WorkSize
        h_ar_Open
        render_main
    end
```
*Diagram 1: Audio Renderer Interception and Thread Flow bridging natural language requests to `hle_audren.c` functions.*

Sources: [dm/host/hle_audren.c:1-90](), [docs/reference/audio.md:5-15]()

### SDK Parameter Revisions and Event Lifetimes
- **SDK 8 Parameter Layout**: SDK 8's `AudioRendererParameter` structure includes an extra word with its revision sitting at `+0x38`, whereas SDK 9+ uses `+0x34`. Copying only `0x38` bytes left the revision uninitialized and caused rejection errors (Result `0x499`). The host now copies `0x40` bytes to correctly accommodate SDK 8 variants [dm/host/hle_audren.c:29-44](), [docs/reference/audio.md:18-24]().
- **Renderer Event Management**: When utilizing CPU rendering and manual execution, the renderer creates a local auto-clear system event (`CreateSystemEvent`). To prevent thread starvation when multiple threads wait on the event (such as sound threads and pool-detaching main threads), the host binds an inter-process auto-clear event and supplies the game with a duplicate read end (`hle_dup_readable_handle`), keeping the event owned by the renderer rather than the game [docs/reference/audio.md:39-50]().

Sources: [dm/host/hle_audren.c:29-74](), [docs/reference/audio.md:18-50]()

---

## 2. Host Output Ring and Audio Device Backend (`hle_audio.c`)

Audio output management is handled by `hle_audio.c`, mapping `nn::audio::AudioOut` buffers to CoreAudio mechanisms on Apple platforms or a real-time silent pacing sink [dm/host/hle_audio.c:1-4]().

### Key Structures and Data Flow
- `aout`: The central state structure tracking output configuration, synchronization mutexes, pending queues (`q`), released queues (`rel`), and underlying CoreAudio `AudioUnit` or null/silent thread drivers [dm/host/hle_audio.c:15-42]().
- `pull()`: Takes bytes from the pending circular queue, feeding the CoreAudio rendering callback (`au_render`) or silent sink [dm/host/hle_audio.c:90-99](). When an entire guest buffer (`gbuf`) is exhausted, it moves from `q` to the released queue `rel` and signals the guest `SystemEvent` via `notify_release` [dm/host/hle_audio.c:64-68,90-98]().

```mermaid
graph TD
    title "Audio Buffer Lifecycle and Queue Data Flow"
    GameApp["Game Audio Layer (FMOD / Wwise)"] -->|"h_au_Append"| PendingQueue["aout.q Pending Ring (hle_audio.c)"]
    PendingQueue -->|"pull()"| AudioCallback["au_render (CoreAudio / Silent Sink)"]
    AudioCallback -->|"Buffer Exhausted"| ReleasedQueue["aout.rel Released Ring"]
    ReleasedQueue -->|"notify_release()"| SystemEvent["hle_signal_system_event()"]
    SystemEvent -->|"Wake"| GuestThread["Guest Application Thread"]

    subgraph "Code Entity Space"
        PendingQueue
        ReleasedQueue
        AudioCallback
        notify_release
    end
```
*Diagram 2: Audio Buffer Lifecycle and Queue Data Flow through `hle_audio.c` structures.*

Sources: [dm/host/hle_audio.c:1-111]()

---

## 3. Codec and Vorbis Decoding

For media playback (such as video cutscenes and associated audio tracks in titles like *Link's Awakening* or *Fire Emblem Engage*), the host takes over the `movie::Decoder` HLE layer [dm/host/hle_movie.c:1-4]().
- **VP9 Video Decoding**: Uses vendored `libvpx` to decode video packets arriving through the input buffer queue [dm/host/hle_movie.c:36-40]().
- **Vorbis Audio Decoding**: Integrates `stb_vorbis` (compiled via `dm/third_party/stb_vorbis/stb_vorbis.c`) using its push-data API to decode Vorbis audio streams from movie containers into interleaved PCM16 blocks [dm/host/hle_movie.c:10-21]().

Sources: [dm/host/hle_movie.c:1-72](), [dm/third_party/stb_vorbis/stb_vorbis.c:1-140]()

---

## 4. Haptics Subsystem (`haptics_apple.m` / `haptics_apple.h`)

The haptics integration maps Nintendo Switch HD Rumble commands to Apple's CoreHaptics framework across macOS and iOS frontends [dm/host/haptics_apple.h:1-4](). Because Core Haptics cannot reproduce exact Switch resonant waveforms, the host serializes rumble events onto a dedicated dispatch queue [dm/host/haptics_apple.m:1-4]().

### Key Functions and Components
- `DmRumbleChannel`: Objective-C class managing `CHHapticEngine`, pattern players, fallback handlers, motor mapping (left `0`, right `1`, or mixed), silence generations, and pulse schedules [dm/host/haptics_apple.m:18-37]().
- **Plain Player Pulsing**: Plain players cannot loop and can leave controller motors running if interrupted. The host manages this by playing finite-duration pulses (`PULSE = 0.5s`), scheduling subsequent pulses before the current one ends (`PULSE_LEAD = 0.15s`) [dm/host/haptics_apple.m:52-66]().
- **Rumble Scaling & Thresholds**: `rumble_min` and `controller_level()` filter out quiet textures or scale inputs to fit device actuators without constant low-frequency humming [dm/host/haptics_apple.m:72-76]().
- **Exception & Engine Protection**: Core Haptics raises `NSException` if player calls reach a stopped engine. `guarded:work:` wraps calls to catch exceptions and automatically mark engines as failed for backoff and recreation [dm/host/haptics_apple.m:88-107]().

Sources: [dm/host/haptics_apple.h:1-10](), [dm/host/haptics_apple.m:1-107]()

---

## 5. Audio Testing and Verification Test Suites

The host audio implementation is validated by dedicated unit tests located under `dm/host/tests/`:

| Test Suite File | Purpose & Validation Scope |
|-----------------|----------------------------|
| `t_audio.c` | Validates the audio output silent sink and real output behaviors, checking block release ordering, event trigger counts, and suspension/resumption sequences [dm/host/tests/t_audio.c:1-80](). |
| `t_audren_layout.c` | Validates command header layout parsing across different SDK versions (SDK 4, 5, 6, 16, 21) and incomplete startup lists [dm/host/tests/t_audren_layout.c:1-74](). |
| `t_audren_work.c` | Exercises public work buffer size queries, caller allocations, open routes, and memory boundary closures across SDK revisions [dm/host/tests/t_audren_work.c:1-30](). |
| `t_audio_device.c` | Drives Core Audio property notifications, synchronous format updates from buffer writes, and device removal handling [dm/host/tests/t_audio_device.c:1-111](). |
| `t_audio_spsc.c` | Acts as a lock-free Single-Producer Single-Consumer (SPSC) and multi-threaded stress test for ring buffer synchronization under heavy load [dm/host/tests/t_audio_spsc.c:1-123](). |
| `t_haptics_apple.m` | Runs the serial-queue haptics adapter with mock CoreHaptics engines and timers to verify robust recovery and state transitions [dm/host/tests/t_haptics_apple.m:1-70](). |

Sources: [dm/host/tests/t_audio.c:1-80](), [dm/host/tests/t_audren_layout.c:1-74](), [dm/host/tests/t_audren_work.c:1-30](), [dm/host/tests/t_audio_device.c:1-111](), [dm/host/tests/t_audio_spsc.c:1-123](), [dm/host/tests/t_haptics_apple.m:1-70]()

---

# Page: Input, Applets and Lifecycle Services

# Input, Applets and Lifecycle Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100000000010000/README.md](dm/games/0100000000010000/README.md)
- [dm/host/Makefile](dm/host/Makefile)
- [dm/host/dm_input.h](dm/host/dm_input.h)
- [dm/host/front_mac.m](dm/host/front_mac.m)
- [dm/host/hle.h](dm/host/hle.h)
- [dm/host/hle_account.c](dm/host/hle_account.c)
- [dm/host/hle_hid.c](dm/host/hle_hid.c)
- [dm/host/hle_misc.c](dm/host/hle_misc.c)
- [dm/host/hle_net.c](dm/host/hle_net.c)
- [dm/host/hle_oe.c](dm/host/hle_oe.c)
- [dm/host/hle_offline.c](dm/host/hle_offline.c)
- [dm/host/hle_sdk16.c](dm/host/hle_sdk16.c)
- [dm/host/hle_swkbd.c](dm/host/hle_swkbd.c)
- [dm/host/hle_time.c](dm/host/hle_time.c)
- [dm/host/pad_hid.h](dm/host/pad_hid.h)
- [dm/host/pad_hid_mac.h](dm/host/pad_hid_mac.h)
- [dm/host/pad_pro.h](dm/host/pad_pro.h)
- [dm/host/pad_switch2_apple.h](dm/host/pad_switch2_apple.h)
- [dm/host/pad_switch2_apple.m](dm/host/pad_switch2_apple.m)
- [dm/host/switch2_proto.h](dm/host/switch2_proto.h)
- [dm/host/tests/Makefile](dm/host/tests/Makefile)
- [dm/host/tests/t_condvar_stub.c](dm/host/tests/t_condvar_stub.c)
- [dm/host/tests/t_hid.c](dm/host/tests/t_hid.c)
- [dm/host/tests/t_language.c](dm/host/tests/t_language.c)
- [dm/host/tests/t_net_eventfd.c](dm/host/tests/t_net_eventfd.c)
- [dm/host/tests/t_oe.c](dm/host/tests/t_oe.c)
- [dm/host/tests/t_pad_hid.c](dm/host/tests/t_pad_hid.c)
- [dm/host/tests/t_pad_pro.c](dm/host/tests/t_pad_pro.c)
- [dm/host/tests/t_pause.c](dm/host/tests/t_pause.c)
- [dm/host/tests/t_pause_stress.c](dm/host/tests/t_pause_stress.c)
- [dm/host/tests/t_pctl.c](dm/host/tests/t_pctl.c)
- [dm/host/tests/t_shared_font.c](dm/host/tests/t_shared_font.c)
- [dm/host/tests/t_switch2.c](dm/host/tests/t_switch2.c)
- [dm/host/tests/t_swkbd.c](dm/host/tests/t_swkbd.c)
- [dm/host/tests/t_system_event.c](dm/host/tests/t_system_event.c)
- [dm/host/tests/t_time.c](dm/host/tests/t_time.c)
- [docs/playing.md](docs/playing.md)
- [docs/reference/services.md](docs/reference/services.md)

</details>



This page documents the host-side Host Level Execution (HLE) implementations for Nintendo Switch system services governing input devices (`nn::hid`), touch and motion, software keyboard (`nn::swkbd`), operation and focus modes (`nn::oe`), account management (`nn::account`), offline connectivity placeholders (`nn::offline`, `nn::friends`, `nn::prepo`, `nn::ldn`, `nn::socket`), system time (`nn::time`), parental controls (`nn::pctl`), and NFC peripherals (`nn::nfc`) [docs/reference/services.md:1-3](). Instead of communicating with real Horizon OS kernel IPC ports or dedicated service processes, `nxnative` intercepts these calls and fulfills them directly within the host application space [dm/host/hle_hid.c:1-6](), [dm/host/hle_oe.c:1-3](), [dm/host/hle_sdk16.c:1-2]().

---

## 1. HID Input, Touch and Motion (`hle_hid.c`)

The input subsystem manages `nn::hid` npad controllers, touch input, and motion sensors [dm/host/hle_hid.c:1-6](). Because the host environment (macOS/iOS) provides native windowing and gamepads, `hle_hid.c` maps host input events into Horizon npad shared memory structures.

* **Player Mappings**: Player 1 is always connected as a handheld controller (Npad id `0x20`) under handheld mode or a full-key controller (`0`) when docked [dm/host/hle_hid.c:2-4](). Players 2 through 8 are mapped dynamically via host front-end controllers (`pad_slots.h`), respecting the game's supported npad ID types (`SetSupportedNpadIdType`) [dm/host/hle_hid.c:3-4](), [dm/host/tests/t_hid.c:64-84]().
* **Input Merging**: Inputs from keyboard/touch (`dm_input_set`), scripted tests (`DM_KEYS` / `DM_CTL`), and physical gamepads (`dm_pad_set`, `dm_pad_set_player`) are combined via atomic bitwise operations, with press edges latched until the guest reads them [dm/host/hle_hid.c:34-40](), [dm/host/hle_hid.c:58-79]().
* **Motion & Shake**: Six-axis sensor data is derived from connected host controllers or device gyros [dm/host/hle_hid.c:5](). Shaking actions (`DM_BTN_SHAKE`) synthesize whole side-to-side oscillation cycles on the guest clock [dm/host/hle_hid.c:47-57]().

```mermaid
graph TD
  A["HostFrontEnd"] -->|Call dm_input_set / dm_pad_set_player| B["hle_hid.c"]
  C["ScriptedInput_DM_KEYS"] -->|Call script_set| B
  B -->|Atomic OR & Latch| D["NpadState"]
  D -->|Guest Read via dm_input_peek| E["GuestApplication"]
```
*Sources: [dm/host/hle_hid.c:1-85](), [dm/host/tests/t_hid.c:1-92]()*

---

## 2. Software Keyboard (`hle_swkbd.c`)

The software keyboard implementation (`hle_swkbd.c`) parses configuration blocks (`KeyboardConfig`) passed by the guest application. It extracts titles, subtitles, guides, and initial text using UTF-16 to UTF-8 translation helpers. When a keyboard request is triggered, it invokes host UI callbacks or mock inputs.

```mermaid
graph TD
  A["GuestApp"] -->|Calls nn::swkbd::ShowKeyboard| B["hle_swkbd.c"]
  B -->|Reads Config| C["KeyboardConfig"]
  C -->|Translates Text| D["UTF-16/UTF-8 Converters"]
  D -->|Invokes Host UI| E["Host Input Prompt"]
  E -->|Returns Text| F["Guest Memory Buffer"]
```
*Sources: [dm/host/hle_swkbd.c:1-50]()*

---

## 3. Applets and Lifecycle Services (`nn::oe` and `hle_sdk16.c`)

Operation environment services (`nn::oe`) manage application focus, display versions, CPU boost modes, and exit requests [dm/host/hle_sdk16.c:1-29]().

* **CPU Boost**: `SetCpuBoostMode` is intercepted as a no-op since the host environment manages CPU scaling directly [dm/host/hle_sdk16.c:14]().
* **Display Version**: `GetDisplayVersion` extracts the application display version from control data (NACP) matched against build IDs [dm/host/hle_sdk16.c:15-22]().
* **Active Time**: `GetProgramTotalActiveTime` returns the monotonic time elapsed since startup using host monotonic counters [dm/host/hle_sdk16.c:25-26]().
* **Exit Requests**: Critical sections for exit handling (`EnterExitRequestHandlingSection` / `LeaveExitRequestHandlingSection`) hook into host lifecycle termination signals (`SIGTERM`) [dm/host/hle_sdk16.c:27-28]().

```mermaid
graph TD
  A["GuestApplication"] -->|Calls h_oe_DispVer| B["hle_sdk16.c"]
  B -->|Matches Build ID| C["NACP Control Data"]
  A -->|Calls h_oe_ActiveTime| D["now_ns() - g_t0_ns"]
  A -->|Calls h_oe_EnterExit| E["SIGTERM / Host Lifecycle"]
```
*Sources: [dm/host/hle_sdk16.c:1-29](), [dm/host/hle_oe.c:1-82]()*

---

## 4. Account, Friends, Offline Services, Network and Miscellaneous Stubs (`hle_account.c`, `hle_friends.c`, `hle_offline.c`, `hle_misc.c`)

Because titles execute in a single-player offline environment, networking, telemetry, local wireless (`ldn`), and social features are stubbed out [dm/host/hle_offline.c:1-3](), [dm/host/hle_misc.c:1-2]().

* **`hle_account.c`**: Maintains a single fixed local user with a predefined UUID and nicknames read from the host environment.
* **`hle_friends.c`**: Friend lists, presence commitments, notifications, and invitations return `RES_FAIL` or empty datasets, binding event objects to dummy kernel event queues that never fire.
* **`hle_offline.c`**: 
  * `prepo` (telemetry play reports): Save and transmission functions report success (`RES_OK`) without transmitting network data [dm/host/hle_offline.c:8-20]().
  * `ldn` (local wireless): Initialization fails, returning state `0` (`none`) [dm/host/hle_offline.c:22-50]().
* **`hle_misc.c`**: Implements add-on content (`aoc`) index loading from `DM_AOC_DIR` while cutting eShop applet entry points (`ec`) to empty no-op operations [dm/host/hle_misc.c:6-67]().

```mermaid
graph TD
  N1["nn::friends APIs"] -->|Returns RES_FAIL| H_FR["hle_friends.c"]
  N2["nn::prepo Telemetry"] -->|Reports Success RES_OK| H_OFF["hle_offline.c"]
  N3["nn::socket BSD Sockets"] -->|Returns ENETDOWN| H_OFF
  N4["nn::aoc Add-on Content"] -->|Reports Owned DLC| H_MISC["hle_misc.c"]
  N5["nn::ec Shop Applets"] -->|No-Op Stubs| H_MISC
```
*Sources: [dm/host/hle_offline.c:1-50](), [dm/host/hle_misc.c:1-67]()*

---

## 5. System Time Services (`hle_time.c`)

The `nn::time` service implementation replaces network-calibrated user clocks with direct queries against the host system clock [dm/host/hle_sdk16.c:30-41]().

* **Calendar Time**: `ToCalendarTimeInUtc` converts posix absolute seconds into UTC calendar format using `gmtime_r` [dm/host/hle_sdk16.c:32-36]().
* **Location Name**: `GetDeviceLocationName` derives the device time zone name from the host time zone configuration [dm/host/hle_sdk16.c:37-40]().
* **Network Clock Task**: Async tasks for network clock availability return offline status and immediate failure results [dm/host/hle_sdk16.c:43-51]().

```mermaid
graph TD
  T1["nn::time::ToCalendarTimeInUtc"] -->|Calls| A["gmtime_r"]
  T2["nn::time::GetDeviceLocationName"] -->|Reads| B["tzname[0]"]
  T3["AsyncEnsureNetworkClockAvailabilityTask"] -->|Returns| C["RES_FAIL / Offline"]
```
*Sources: [dm/host/hle_sdk16.c:30-51]()*

---

## 6. Parental Controls and NFC Stubs

Parental controls (`nn::pctl`) and NFC peripherals (`nn::nfc`) are stubbed out to allow games to bypass permission checks and amiibo/card polling routines without crashing. Parental control initialization reports unrestricted access, and NFC polling routines return immediate timeout or unattached states.

```mermaid
graph TD
  A["GuestApp"] -->|nn::pctl::Initialize| B["PctlStub"]
  B -->|Returns Success| C["Unrestricted Access"]
  D["GuestApp"] -->|nn::nfc::Initialize| E["NfcStub"]
  E -->|Returns Not Connected| F["Bypass Amiibo Polling"]
```
*Sources: [dm/host/tests/t_pctl.c:1-30]() (test suite harness)*

---

# Page: Movie and Media Decoding

# Movie and Media Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01007E3006DDA000/README.md](dm/games/01007E3006DDA000/README.md)
- [dm/games/0100BF00112C0000/README.md](dm/games/0100BF00112C0000/README.md)
- [dm/games/0100BF00112C0000/smoke.tsv](dm/games/0100BF00112C0000/smoke.tsv)
- [dm/host/hle_codec_video.c](dm/host/hle_codec_video.c)
- [dm/host/hle_movie.c](dm/host/hle_movie.c)
- [dm/host/hle_movie_av1.c](dm/host/hle_movie_av1.c)
- [dm/host/hle_movie_av1.h](dm/host/hle_movie_av1.h)
- [dm/host/hle_movie_avc.c](dm/host/hle_movie_avc.c)
- [dm/host/hle_movie_avc.h](dm/host/hle_movie_avc.h)
- [dm/host/tests/t_codec_video.c](dm/host/tests/t_codec_video.c)
- [dm/host/tests/t_movie_avc.c](dm/host/tests/t_movie_avc.c)
- [dm/host/tests/t_movie_vpx.c](dm/host/tests/t_movie_vpx.c)
- [docs/reference/movies.md](docs/reference/movies.md)

</details>



This page details the implementation of the `movie::Decoder` and `nn::codec` Host-Level Emulation (HLE) layers in `nxnative`. The Nintendo Switch and Switch 2 SDK movie libraries (found in `subsdk0` or `subsdk2`, e.g., in *Fire Emblem Engage*, *Super Mario Odyssey*, and *Fire Emblem Fortune's Weave*) normally rely on NVIDIA hardware acceleration (`nvdrv` / `NVOMX` / `android::MediaCodec` / remote memory pools). Because Apple Silicon hosts lack Nintendo hardware video decoders, `nxnative` implements comprehensive in-process software and hardware-accelerated decoding pipelines using vendored `libvpx`, `dav1d`, `stb_vorbis`, and macOS `VideoToolbox`, complete with native-texture output modes and worker threads.

Sources: [`dm/host/hle_movie.c:1-45](), [`dm/host/hle_codec_video.c:1-16](), [`docs/reference/movies.md:1-15]()`

---

## 1. Architecture and Protocol

The SDK's `movie::Decoder` acts as a thin wrapper over Android's `MediaCodec` interface. The client registers four `nn::os` events (`DecoderEvents`: input available, output ready, format changed, and error), which are copied during initialization to guard against guest structure lifetime issues.

The data flow operates via input/output queues managed by `mdec_t` and `cv_dec`:
- **Input Management**: Client code acquires an input buffer index via `AcquireInputBufferIndex` (returning `MD_NO_INPUT` (`0x1011`) if none are free), populates the buffer using `GetInputBuffer`, and submits it via `SendInputBufferForDecode` with a timestamp and flags.
- **Output Management**: Client code acquires a decoded output frame index via `AcquireOutputBufferIndex` (returning `MD_NO_OUTPUT` (`0x100e`) if no frame is ready).
- **Threading Model**: Decoding runs asynchronously on dedicated host worker threads, while guest threads invoke SDK methods to submit packets or retrieve decoded frames. Synchronization is maintained using mutexes and condition variables.

Sources: [`dm/host/hle_movie.c:35-78](), [`dm/host/hle_codec_video.c:40-52]()`

```mermaid
graph TD
    subcode["Code Entity Space: hle_movie.c"]
        A["mdec_t"] --> B["h_movie_AcqIn"]
        A --> C["h_movie_SendIn"]
        A --> D["decoder_worker_thread"]
        D --> E["vpx_codec_decode"]
        D --> F["stb_vorbis_decode_push_data"]
        A --> G["h_movie_AcqOut"]
        A --> H["MD_MODE_TEX"]
    end
```
*Figure 1: Decoder Protocol and Host Threading Architecture bridging natural language concepts to `hle_movie.c` functions.*

Sources: [`dm/host/hle_movie.c:35-78]()`

---

## 2. VP9 Video Decoding and Switch 2 Codec Services (`libvpx` & `hle_codec_video.c`)

For VP9 video streams (such as the 103 VP9 WebM files under `RomFS/Data/StreamingAssets/Movie` in *Fire Emblem Engage*), `nxnative` integrates `libvpx`. Switch 2 titles using `nn::codec::video` routes utilize `hle_codec_video.c` to manage image pools and sync handles.

- **Packet Arrival & Queuing**: Input packets are queued in arrival order. When an output slot is available, the host worker thread pulls the head packet, feeds it to `vpx_codec_decode`, and retrieves decoded frames via `vpx_codec_get_frame`.
- **Switch 2 Pool Protocol**: `cv_dec` and `cv_pool` structures manage image pools (`MakeDecodeImagePreference`, `CalculateDecoderImagePoolBuffer`, `InitializeDecoderImagePool`), registering buffers under specific indices with associated `nn::gs::NativeSyncHandle` synchronization tokens.

Sources: [`dm/host/hle_movie.c:41-44](), [`dm/host/hle_codec_video.c:1-50]()`

```mermaid
graph TD
    subcode["Code Entity Space: hle_codec_video.c / hle_movie.c"]
        I["cv_dec"] --> J["cv_pool"]
        J --> K["h_cv_vp9submit"]
        K --> L["vpx_codec_decode"]
        L --> M["spt_fire"]
        M --> N["hle_signal_system_event"]
    end
```
*Figure 2: Switch 2 Video Decoder and Sync Pipeline (`hle_codec_video.c`).*

Sources: [`dm/host/hle_codec_video.c:40-82]()`

---

## 3. AVC (H.264) and AV1 Decoding Paths (`hle_movie_avc.c` & `hle_movie_av1.c`)

Hardware-accelerated and fallback decoders handle non-VP9 formats, such as H.264 (AVC) in *Super Mario Odyssey* and AV1 in *Fire Emblem Fortune's Weave*.

- **AVC / VideoToolbox (`hle_movie_avc.c`)**: H.264 streams utilize Apple's `VideoToolbox` framework (`VTDecompressionSessionRef`). Because MediaCodec yields frames in presentation order while VideoToolbox yields them in decode order, `nxnative` implements a reordering queue (`mavc`) sorted by coded sequence and presentation time. Parameter sets (`SPS` / `PPS`) are parsed from `csd-0` / `csd-1` or Annex B stream prefixes.
- **AV1 Dual-Backend (`hle_movie_av1.c`)**: AV1 streams are processed either via hardware VideoToolbox (supported on M3 and A17 Pro chips or later) or via the vendored `dav1d` software decoder (`dm/third_party/dav1d`) on older Apple Silicon hardware or when forced via `DM_AV1_DAV1D=1`. Sequence headers are parsed via `mav1_av1c` to construct ISO-BMFF `av1C` records.

Sources: [`dm/host/hle_movie_avc.c:1-23](), [`dm/host/hle_movie_av1.c:1-35](), [`docs/reference/movies.md:21-40]()`

---

## 4. Native-Texture Output Mode (`MD_MODE_TEX`)

To eliminate redundant CPU-to-GPU memory copies and format conversions (such as NV12-to-RGBA blitting), `nxnative` supports a native-texture output mode (`MD_MODE_TEX`, format `MD_FMT_ABGR` / `3`).

- In this mode, the decoder writes decoded frames directly into the client's NVN texture target rather than staging them in a host CPU buffer.
- Synchronization with the graphics backend is handled via texture synchronization callbacks resolved from guest symbols, ensuring frames are fully rendered before the NVN command stream consumes them.

Sources: [`dm/host/hle_movie.c:48-60](), [`dm/host/hle_codec_video.c:14-17]()`

---

## 5. Vorbis Audio Decoding (`stb_vorbis`)

Movie audio tracks (such as those in *Link's Awakening* and *Catherine: Full Body*) use Ogg Vorbis streams packaged within media containers.

- **Push-Data API Integration**: `nxnative` vendors `stb_vorbis` (`v1.22`), compiled with `#define STB_VORBIS_NO_STDIO`, `#define STB_VORBIS_NO_PULLDATA_API`, and `#define STB_VORBIS_NO_INTEGER_CONVERSION`. It relies entirely on the push-data decoding API (`stb_vorbis` floating-point output).
- **Header Parsing**: Identification and setup headers (`csd-0`, `csd-1`) from `MediaData` configure the decoder instance upon processing the first packet.
- **PCM Output**: Decoded audio blocks are converted into interleaved PCM16 streams matching the SDK's expected buffer layouts (`MD_FMT_PCM16`), feeding downstream audio mixing and output subsystems.

Sources: [`dm/host/hle_movie.c:15-22](), [`dm/host/hle_movie.c:66-68](), [`dm/third_party/README.md:10-11]()`

---

# Page: Frame Pacing, Cheats and Engine Tweaks

# Frame Pacing, Cheats and Engine Tweaks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010057D006492000/README.md](dm/games/010057D006492000/README.md)
- [dm/games/010057D006492000/bf_want.tsv](dm/games/010057D006492000/bf_want.tsv)
- [dm/games/010057D006492000/game.tsv](dm/games/010057D006492000/game.tsv)
- [dm/games/010057D006492000/pso_manifest.tsv](dm/games/010057D006492000/pso_manifest.tsv)
- [dm/games/010057D006492000/shader_facts.tsv](dm/games/010057D006492000/shader_facts.tsv)
- [dm/games/010057D006492000/shader_map.tsv](dm/games/010057D006492000/shader_map.tsv)
- [dm/games/010057D006492000/shader_map.tsv.conflicts.tsv](dm/games/010057D006492000/shader_map.tsv.conflicts.tsv)
- [dm/games/010057D006492000/shader_pairs.tsv](dm/games/010057D006492000/shader_pairs.tsv)
- [dm/gfx/nvn/nvn_fstep.h](dm/gfx/nvn/nvn_fstep.h)
- [dm/gfx/tests/t_fstep.c](dm/gfx/tests/t_fstep.c)
- [dm/host/hle_cheats.c](dm/host/hle_cheats.c)
- [dm/host/hle_fpslock.c](dm/host/hle_fpslock.c)
- [dm/host/tests/t_cheats.c](dm/host/tests/t_cheats.c)
- [dm/host/tests/t_fpslock.c](dm/host/tests/t_fpslock.c)
- [dm/tools/tests/test_ue_cvar.py](dm/tools/tests/test_ue_cvar.py)
- [dm/tools/ue_cvar.py](dm/tools/ue_cvar.py)
- [docs/reference/cheats.md](docs/reference/cheats.md)

</details>



## Purpose and Scope

This page details the implementation of frame pacing algorithms, thermal-aware frame-step controllers, game engine frame limiters, console variable overrides for Unreal Engine, and the Atmosphère-compatible cheats virtual machine within `nxnative`. These components replace Horizon OS presentation scheduling and engine-internal timers with host-integrated pacing and runtime tuning facilities tailored for Apple Silicon.

Sources: [dm/gfx/nvn/nvn_fstep.h:1-21](), [dm/host/hle_fpslock.c:1-8](), [dm/tools/ue_cvar.py:1-9]()

---

## 1. Vsync Frame Stepping and Pacing (`nvn_fstep.h`)

The frame-pacing architecture uses a pure function state machine defined in `nvn_fstep.h` and tested in `t_fstep.c` [dm/gfx/tests/t_fstep.c:1-3](). It synchronizes guest execution steps with host vsync intervals, absorbing performance variations without introducing audio desynchronization or flapping.

### The `nvn_fstep` State Machine

The core state struct `nvn_fstep` tracks vsync counts, debt, recent frame costs, and trial states to dynamically shift the game between 60 fps (`k=1`), 30 fps (`k=2`), or 20 fps (`k=3`) holds [dm/gfx/nvn/nvn_fstep.h:35-51](). 

* `s->k`: The number of vsyncs each frame stays on screen [dm/gfx/nvn/nvn_fstep.h:36]().
* `s->debt`: Accumulated real-time lag in vsync units, repaid at a rate of one extra vsync per frame [dm/gfx/nvn/nvn_fstep.h:38]().
* `s->trial`: Counts frames remaining in a trial run to test if the engine can sustain a tighter hold (`k - 1`) [dm/gfx/nvn/nvn_fstep.h:39]().

Diagram: Code Entity Space for Vsync Frame Stepping
```mermaid
graph TD
    subgraph "Code Entity Space: nvn_fstep"
      A["StartFrame"] --> B{"CheckShownAndCost"}
      B -->|"CostFitsKMinusOne"| C["IncrementFitRun"]
      B -->|"FrameLate"| D["IncrementLateRunOrDebt"]
      C -->|"FitRun >= FSTEP_RUN"| E["StartTrialToFewerVsyncs"]
      D -->|"LateRuns >= 3"| F["StepUpVsyncHold"]
      E --> G["EvaluateProbeOrTrial"]
      F --> H["PayBackDebtGradually"]
    end
```
Sources: [dm/gfx/nvn/nvn_fstep.h:35-63](), [dm/gfx/tests/t_fstep.c:1-20]()

### Probes and Thermal Adjustments

When hardware performance controllers throttle the CPU or GPU due to thermal pressure, the frame pacing engine handles recovery via probes. A probe tests whether performance recovery is real or temporary by enforcing grace periods (`FSTEP_GRACE`) where temporary frame lateness does not trigger immediate step-downs [dm/gfx/nvn/nvn_fstep.h:8-11]().

Sources: [dm/gfx/nvn/nvn_fstep.h:1-20]()

---

## 2. Engine Frame Limiters (`hle_fpslock.c`)

Certain game engines enforce internal frame rate caps via configurable variables or memory addresses. `hle_fpslock.c` inspects game memory to locate and override these limits based on user profiles (`fps_target`) [dm/host/hle_fpslock.c:1-7]().

### Supported Engines and Offsets

The host maintains a static registry table `k_locks[]` mapping specific game build IDs to memory offsets, field types, and target scaling factors [dm/host/hle_fpslock.c:24-52]():

* **Unity**: Overwrites `Application.targetFrameRate` via fixed bss/data offsets [dm/host/hle_fpslock.c:25-27]().
* **RE Engine**: Overwrites global frame rate float limits [dm/host/hle_fpslock.c:28-32]().
* **Next Level Games (NLG)**: Modifies frame limiter target values in milliseconds [dm/host/hle_fpslock.c:33-36]().
* **Criterion / Frostbite**: Patches tick rates, mode bits, and 2D/3D step intervals [dm/host/hle_fpslock.c:37-51]().

Diagram: Code Entity Space for Engine Frame Lockers
```mermaid
graph TD
    subgraph "Code Entity Space: hle_fpslock.c"
      L1["dm_fps_lock_tick"] --> L2{"CheckModuleBuildID"}
      L2 -->|"Match Found"| L3["ReadGuestMemoryLockStruct"]
      L3 -->|"CompareTarget"| L4["WriteOverriddenLimitViaVmWrite"]
      L4 --> L5["UpdateGameThreadAndRenderThreadCopies"]
    end
```
Sources: [dm/host/hle_fpslock.c:1-55](), [dm/host/tests/t_fpslock.c:1-25]()

---

## 3. Unreal Engine Console Variable Overrides (`ue_cvar.py`, `hle_uecvar.c`)

Unreal Engine games register console variables (`TAutoConsoleVariable`) during static initialization. `ue_cvar.py` scans NSO binaries for registration patterns to expose these symbols to the rewriter and host [dm/tools/ue_cvar.py:1-9]().

### Discovery Mechanism

The rewriter locates variables by examining instructions preceding console variable string references:
1. Locates UTF-16 or UTF-32 name strings in read-only data sections [dm/tools/ue_cvar.py:66-68]().
2. Traces `adrp`/`add` sequences to find register loading parameters [dm/tools/ue_cvar.py:71-80]().
3. Identifies the constructor or `IConsoleManager` registration call (`bl` or `blr`) to isolate the target object pointer [dm/tools/ue_cvar.py:36-42]().
4. Extracts the value pointer storage instruction (`str x0, [xN, #0x10]`) [dm/tools/ue_cvar.py:46]().

### Target Variables

The host updates variables listed in `ue_cvar.NAMES`:
* `t.MaxFPS`: Engine frame rate cap [dm/tools/ue_cvar.py:14]().
* `rhi.SyncInterval` / `nvn.SyncInterval`: Presentation vsync intervals [dm/tools/ue_cvar.py:14]().
* `r.Streaming.PoolSize`: Texture streaming memory pool allocation bounds [dm/tools/ue_cvar.py:14]().
* `Project.FrameRateLimit`: Game-specific frame rate configurations [dm/tools/ue_cvar.py:13-14]().

Diagram: Code Entity Space for Unreal Cvar Resolution
```mermaid
graph TD
    subgraph "Code Entity Space: ue_cvar.py"
      U1["ue_cvar.find"] --> U2["ScanRODataForNameStrings"]
      U2 --> U3["MatchAdrpAddInstructions"]
      U3 --> U4["TraceConstructorOrBlrCall"]
      U4 --> U5["ExtractValuePointerOffsetPlus0x10"]
      U5 --> U6["WriteHostTargetViaHleUecvar"]
    end
```
Sources: [dm/tools/ue_cvar.py:1-61](), [dm/host/hle_uecvar.c:1-44]()

---

## 4. Atmosphère-Compatible Cheats VM (`hle_cheats.c`)

`hle_cheats.c` implements a complete virtual machine capable of parsing and executing Atmosphère-compatible cheat script formats (`.txt` files using 4-byte and 8-byte opcodes) [dm/host/tests/t_cheats.c:1-16]().

### Execution Model and Safety

* **Pass Execution**: Cheats execute in discrete evaluation passes, running master definitions first and resetting temporary register stores between frames [dm/host/tests/t_cheats.c:8-10]().
* **Memory Protection**: Accesses are validated against module layouts, heaps, and the reserved guest address space (`g_as`). Failed memory reads or writes are safely caught and counted without crashing the host or disabling the cheat [dm/host/tests/t_cheats.c:8-15]().
* **Conditionals and Loops**: Supports key-press evaluation (`dm_cheats_keys`), nested control blocks, conditional skipping, and arithmetic operations across 9 distinct register types [dm/host/tests/t_cheats.c:1-10]().

Sources: [dm/host/tests/t_cheats.c:1-43]()

---

# Page: Graphics: NVN on Metal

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

# Page: NVN HLE Interface Layer

# NVN HLE Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [dm/games/0100A7C01B792000/README.md](dm/games/0100A7C01B792000/README.md)
- [dm/games/0400486024DEC000/README.md](dm/games/0400486024DEC000/README.md)
- [dm/games/0400E88025B1A000/README.md](dm/games/0400E88025B1A000/README.md)
- [dm/gfx/hle_vi.c](dm/gfx/hle_vi.c)
- [dm/gfx/msl/deswz.metal](dm/gfx/msl/deswz.metal)
- [dm/gfx/nvn/dmsh_abi.h](dm/gfx/nvn/dmsh_abi.h)
- [dm/gfx/nvn/dmsh_chain.h](dm/gfx/nvn/dmsh_chain.h)
- [dm/gfx/nvn/hle_nvn.c](dm/gfx/nvn/hle_nvn.c)
- [dm/gfx/nvn/nvn_dirty.c](dm/gfx/nvn/nvn_dirty.c)
- [dm/gfx/nvn/nvn_dirty.h](dm/gfx/nvn/nvn_dirty.h)
- [dm/gfx/nvn/nvn_geometry.inc](dm/gfx/nvn/nvn_geometry.inc)
- [dm/gfx/nvn/nvn_mtl.m](dm/gfx/nvn/nvn_mtl.m)
- [dm/gfx/nvn/nvn_obj.h](dm/gfx/nvn/nvn_obj.h)
- [dm/gfx/nvn/nvn_queue.h](dm/gfx/nvn/nvn_queue.h)
- [dm/gfx/nvn/nvn_queue.inc](dm/gfx/nvn/nvn_queue.inc)
- [dm/gfx/nvn/nvn_rec.h](dm/gfx/nvn/nvn_rec.h)
- [dm/gfx/nvn/nvn_refl.h](dm/gfx/nvn/nvn_refl.h)
- [dm/gfx/nvn/nvn_refl.m](dm/gfx/nvn/nvn_refl.m)
- [dm/gfx/tests/.gitignore](dm/gfx/tests/.gitignore)
- [dm/gfx/tests/Makefile](dm/gfx/tests/Makefile)
- [dm/gfx/tests/t_cpu_storage.m](dm/gfx/tests/t_cpu_storage.m)
- [dm/gfx/tests/t_dirty_slots.c](dm/gfx/tests/t_dirty_slots.c)
- [dm/gfx/tests/t_feedback.m](dm/gfx/tests/t_feedback.m)
- [dm/gfx/tests/t_gfx_suspend.c](dm/gfx/tests/t_gfx_suspend.c)
- [dm/gfx/tests/t_host_stubs.c](dm/gfx/tests/t_host_stubs.c)
- [dm/gfx/tests/t_nvn.c](dm/gfx/tests/t_nvn.c)
- [dm/gfx/tests/t_pool_chunks.m](dm/gfx/tests/t_pool_chunks.m)
- [dm/gfx/tests/t_pool_notes.m](dm/gfx/tests/t_pool_notes.m)
- [dm/gfx/tests/t_pool_standin.m](dm/gfx/tests/t_pool_standin.m)
- [dm/gfx/tests/t_present_crop.m](dm/gfx/tests/t_present_crop.m)
- [dm/gfx/tests/t_pso_archive.m](dm/gfx/tests/t_pso_archive.m)
- [dm/gfx/tests/t_pso_stall.m](dm/gfx/tests/t_pso_stall.m)
- [dm/gfx/tests/t_readback.m](dm/gfx/tests/t_readback.m)
- [dm/gfx/tests/t_ubc_wait.m](dm/gfx/tests/t_ubc_wait.m)
- [dm/gfx/tests/t_wait_event.m](dm/gfx/tests/t_wait_event.m)
- [dm/gfx/tests/test_dmsh_ampere_mem.py](dm/gfx/tests/test_dmsh_ampere_mem.py)
- [dm/gfx/tests/test_dmsh_fetch.py](dm/gfx/tests/test_dmsh_fetch.py)
- [dm/gfx/tests/test_pso_archive.py](dm/gfx/tests/test_pso_archive.py)
- [dm/gfx/tex/nvn_deswizzle.c](dm/gfx/tex/nvn_deswizzle.c)
- [dm/gfx/tex/nvn_deswizzle.h](dm/gfx/tex/nvn_deswizzle.h)
- [dm/gfx/tex/tests/t_tex.c](dm/gfx/tex/tests/t_tex.c)
- [dm/gfx/tools/dmsh_build.py](dm/gfx/tools/dmsh_build.py)
- [dm/gfx/tools/dmsh_chain.lock](dm/gfx/tools/dmsh_chain.lock)
- [dm/gfx/tools/dmsh_chain.py](dm/gfx/tools/dmsh_chain.py)
- [dm/gfx/tools/dmsh_fetch.py](dm/gfx/tools/dmsh_fetch.py)
- [docs/agents/symptoms.md](docs/agents/symptoms.md)
- [docs/env_switches.tsv](docs/env_switches.tsv)
- [docs/reference/frame-rate.md](docs/reference/frame-rate.md)
- [docs/reference/nvn-objects.md](docs/reference/nvn-objects.md)
- [docs/reference/rendering.md](docs/reference/rendering.md)
- [docs/reference/shaders.md](docs/reference/shaders.md)

</details>



## Purpose and Scope
This document details the NVN High-Level Emulation (HLE) interface layer of `nxnative`, located under `dm/gfx/nvn/`. This layer intercepts the Nintendo Switch SDK's graphics initialization path, completely bypassing the original hardware driver. It implements the NVN API function dispatch table, manages host-side object representations, records and replays command streams into Metal backend calls, tracks memory pool dirty states via virtual memory protection, handles shader reflection, manages queues and window presentation (VI), supports geometry and transform feedback paths, and utilizes dedicated big-stack execution wrappers.

Sources: `dm/gfx/nvn/hle_nvn.c:1-122`, `dm/gfx/nvn/nvn_obj.h:1-79`, `dm/gfx/nvn/nvn_mtl.m:1-128`

---

## 1. Bootstrap Interception and Thunk Dispatch

The NVN layer takes over initialization by exporting a replacement for `nvnBootstrapLoader` [dm/gfx/nvn/hle_nvn.c:111-113](). Instead of loading the hardware vendor driver, `h_nvnBootstrapLoader` resolves requested function names against a registered static symbol table `nvn_slot` [dm/gfx/nvn/hle_nvn.c:45-101](). 

Functions are cataloged into semantic implementations (device, memory pools, textures and samplers, queues, windows, sync objects, and command buffers), command-recording stubs, and unimplemented entry points [dm/gfx/nvn/hle_nvn.c:1-8](). Unimplemented functions map to `_nvn_unimpl_entry`, which invokes `nvn_unimpl_c` to log a diagnostic warning and return zero [dm/gfx/nvn/hle_nvn.c:58-65]().

Title: NVN Bootstrap Interception and Function Routing Architecture
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Game["Game Initialization"]
    end
    subgraph CodeSpace["Code Entity Space"]
        Game --> h_nvnBootstrapLoader["h_nvnBootstrapLoader() [dm/gfx/nvn/hle_nvn.c:113]"]
        h_nvnBootstrapLoader --> nvn_lookup["nvn_lookup() [dm/gfx/nvn/hle_nvn.c:103]"]
        nvn_lookup --> nvn_init_slots["nvn_init_slots() [dm/gfx/nvn/hle_nvn.c:87]"]
        nvn_init_slots --> nvn_slot["nvn_slot[] [dm/gfx/nvn/hle_nvn.c:46]"]
        nvn_slot --> nvn_thunk["nvn_thunk[] [dm/gfx/nvn/nvn_thunks.S]"]
        nvn_thunk --> DispatchChoice{Function Registered?}
        DispatchChoice -->|Yes| SemanticFn["Semantic Implementation [dm/gfx/nvn/hle_nvn.c]"]
        DispatchChoice -->|No| nvn_unimpl_entry["_nvn_unimpl_entry [dm/gfx/nvn/nvn_entry.S:5]"]
        nvn_unimpl_entry --> nvn_unimpl_c["nvn_unimpl_c() [dm/gfx/nvn/hle_nvn.c:58]"]
    end
```

Sources: `dm/gfx/nvn/hle_nvn.c:45-114`, `dm/gfx/nvn/nvn_thunks.S:1-50`, `dm/gfx/nvn/nvn_entry.S:1-16`

---

## 2. NVN Object Model

State and resource objects are stored directly within guest-allocated NVN memory blocks [dm/gfx/nvn/nvn_obj.h:1-3](). Their C struct layouts are validated at compile time against official SDK sizing constraints using `_Static_assert` macros [dm/gfx/nvn/nvn_obj.h:10-15]().

Key object types defined in `nvn_obj.h` matching `nvn.h` sizes include:
*   `dev_t_`: Device state structure holding flags, window origin mode, and depth mode [dm/gfx/nvn/nvn_obj.h:14]() (`NVNdevice` [dm/gfx/nvn/include/nvn.h:48-50]()).
*   `pool_t`: Memory pool wrapper tracking underlying base pointers and sizes [dm/gfx/nvn/nvn_obj.h:20-21]() (`NVNmemoryPool` [dm/gfx/nvn/include/nvn.h:153-155]()).
*   `tex_t`: Texture object containing descriptors, layout information, and an initialization `serial` used by the replay engine to locate host `MTLTexture` instances [dm/gfx/nvn/nvn_obj.h:34-38]() (`NVNtexture` [dm/gfx/nvn/include/nvn.h:121-123]()).
*   `view_t`: Compacted 16-byte texture view structure matching newer SDK expectations [dm/gfx/nvn/nvn_obj.h:40-44]() (`NVNtextureView` [dm/gfx/nvn/include/nvn.h:125-127]()).
*   `win_t`: Window (swapchain) state tracking native handles, presentation intervals, pacing, and present availability timestamps [dm/gfx/nvn/nvn_obj.h:59-63]() (`NVNwindow` [dm/gfx/nvn/include/nvn.h:117-119]()).
*   `cmd_t`: Command buffer tracking pointers (`cur`, `end`, `begin`) into guest-provided command memory segments [dm/gfx/nvn/nvn_obj.h:66-77]() (`NVNcommandBuffer` [dm/gfx/nvn/include/nvn.h:129-131]()).

Sources: `dm/gfx/nvn/nvn_obj.h:1-79`, `dm/gfx/nvn/include/nvn.h:1-254`

---

## 3. Command Recording and Host Execution

Methods that alter GPU state without immediate CPU-visible returns are recorded into command buffer memory blocks (`cmd_t`) [dm/gfx/nvn/hle_nvn.c:1-6](), [dm/gfx/nvn/nvn_obj.h:66-77](). When `nvnQueueSubmitCommands` is invoked, these commands are replayed into Metal command buffers via the `nvn_mtl.m` execution backend [dm/gfx/nvn/nvn_mtl.m:1-3]().

Memory pools map guest virtual addresses directly to zero-copy host `MTLBuffer` allocations [dm/gfx/nvn/hle_nvn.c:6](), [dm/gfx/nvn/nvn_mtl.h:1-15](). Buffer copies, uniform updates, and synchronization primitives are translated into Metal command encoders, blit operations, and `MTLSharedEvent` wait/signal actions [dm/gfx/nvn/hle_nvn.c:6-8](), [dm/gfx/nvn/nvn_mtl.m:1-100]().

Sources: `dm/gfx/nvn/hle_nvn.c:1-8`, `dm/gfx/nvn/nvn_obj.h:66-77`, `dm/gfx/nvn/nvn_mtl.h:1-42`, `dm/gfx/nvn/nvn_mtl.m:1-128`

---

## 4. Dirty-State Tracking and Write-Protection

To handle packaged textures where the guest CPU streams asset updates into memory regions actively read by the GPU, `nvn_dirty.c` implements write-protect page tracking [dm/gfx/nvn/nvn_dirty.c:1-10](). 

Memory pool regions registered via `MemoryPoolInitialize` are monitored [dm/gfx/nvn/nvn_dirty.c:22-30](). When a texture range is protected, the corresponding host pages are marked read-only via `mprotect` (`PROT_READ`) [dm/gfx/nvn/nvn_dirty.c:39-45](). A page fault triggers the signal handler (`on_fault`) to unprotect the page, increment generation counters, and mark the data dirty for re-upload [dm/gfx/nvn/nvn_dirty.c:66-90]().

Title: Dirty-Page Protection and Fault Resolution Lifecycle
```mermaid
graph TD
    subgraph CodeSpace["Code Entity Space"]
        PG_NONE["PG_NONE Writable [dm/gfx/nvn/nvn_dirty.c]"] -->|nvn_dirty_protect| PG_BUSY1["PG_BUSY Transition"]
        PG_BUSY1 -->|mprotect PROT_READ| PG_PROT["PG_PROT Read-Only [dm/gfx/nvn/nvn_dirty.c]"]
        PG_PROT -->|Guest CPU Write Fault| on_fault["on_fault() handler [dm/gfx/nvn/nvn_dirty.c]"]
        on_fault --> release_page["release_page() [dm/gfx/nvn/nvn_dirty.c]"]
        release_page --> PG_BUSY2["PG_BUSY Transition"]
        PG_BUSY2 -->|mprotect PROT_READ| Unprotect["Unprotect Page & Increment Generation"]
        Unprotect --> PG_NONE
    end
```

Sources: `dm/gfx/nvn/nvn_dirty.c:1-180`, `dm/gfx/tests/t_dirty_slots.c:1-90`

---

## 5. Shader Reflection

The translation pipeline produces shader reflection data, which is parsed into fixed-length C structures (`nvn_refl`) by `nvn_refl.m` to eliminate runtime dictionary overhead during draws [dm/gfx/nvn/nvn_refl.m:1-30](), [dm/gfx/nvn/nvn_refl.h:1-10]().

Reflection structures describe binding types (`nvn_rbind`) mapped to Metal argument buffers and descriptor slots [dm/gfx/nvn/nvn_refl.h:17-25](). Supported binding kinds (`NVN_RB_*`) include:
*   `NVN_RB_CBUF`: Uniform buffer bindings [dm/gfx/nvn/nvn_refl.h:9]().
*   `NVN_RB_TEX` / `NVN_RB_SAMP`: Texture and sampler bindings [dm/gfx/nvn/nvn_refl.h:9]().
*   `NVN_RB_SBUFP`: Storage buffer device pointers [dm/gfx/nvn/nvn_refl.h:3](), [dm/gfx/nvn/nvn_refl.h:10]().
*   `NVN_RB_DRV0` / `NVN_RB_DRV2`: NVN driver constant segments (`c[0]` address tables and `c[2]` handle tables) [dm/gfx/nvn/nvn_refl.h:3](), [dm/gfx/nvn/nvn_refl.h:10]().
*   `NVN_RB_C1`: Shader-specific constant segments (`c[1]`) [dm/gfx/nvn/nvn_refl.h:3](), [dm/gfx/nvn/nvn_refl.h:10]().

Sources: `dm/gfx/nvn/nvn_refl.h:1-47`, `dm/gfx/nvn/nvn_refl.m:1-86`

---

## 6. Queues, Windows (VI), and Presentation Pacing

The NVN queue interface (`nvn_queue.h`) manages command submission ordering and synchronization across CPU and GPU boundaries. Window objects (`win_t`) integrate with the host's VI (Video Interface) subsystem (`hle_vi.c`) to handle swapchain acquisition, presentation intervals, and syncpoints. Frame pacing logic (`nvn_pace.h`, `nvn_fstep.h`) regulates vsync intervals, matching game logic step rates to host display refresh capabilities [dm/gfx/nvn/hle_nvn.c:17-18](), [dm/gfx/tests/t_present_crop.m:1-30]().

Sources: `dm/gfx/nvn/hle_nvn.c:17-20`, `dm/gfx/nvn/nvn_queue.h:1-50`, `dm/gfx/hle_vi.c:1-100`

---

## 7. Geometry and Feedback Paths

Geometry processing handles complex primitive assemblies, task/mesh shaders, and transform feedback (`t_transform_feedback.m`) [dm/gfx/tests/t_transform_feedback.m:1-50](). Guest primitive modes and stream output configurations are mapped into Metal render pipelines and compute-based stream buffers, ensuring correct attribute routing and feedback buffer capturing.

Title: Geometry and Feedback Mapping Architecture
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        GuestDraw["Guest Draw Command"]
    end
    subgraph CodeSpace["Code Entity Space"]
        GuestDraw --> nvnCommandBufferDraw["nvnCommandBufferDraw() [dm/gfx/nvn/hle_nvn.c]"]
        nvnCommandBufferDraw --> GeomRecord["Command Record Generation"]
        GeomRecord --> MTLReplay["Metal Replay Engine [dm/gfx/nvn/nvn_mtl.m]"]
        MTLReplay --> TransformFeedback["Transform Feedback Buffer / Mesh Stage [dm/gfx/tests/t_transform_feedback.m]"]
    end
```

Sources: `dm/gfx/nvn/nvn_primitive.h:1-40`, `dm/gfx/tests/t_transform_feedback.m:1-50`

---

## 8. Big Stack and Timing Wrappers

Assembly routines in `nvn_entry.S` provide specialized entry points for NVN function dispatch:
*   `_nvn_unimpl_entry`: Handles unhandled function stubs by routing arguments to `nvn_unimpl_c` [dm/gfx/nvn/nvn_entry.S:5-16]().
*   `_nvn_prof_entry`: Acts as a timing wrapper when `DM_NVN_PROF=1`, saving register states, measuring execution duration via `mach_absolute_time`, and accumulating ticks into `nvn_prof_ticks` [dm/gfx/nvn/nvn_entry.S:18-76]().
*   `_nvn_big_entry`: Switches execution from the guest thread stack to a dedicated big host stack (`_dm_bigstack_enter`) [dm/gfx/nvn/nvn_entry.S:78-91](). This prevents stack overflows (such as `SIGBUS` in the AGX compiler) when Metal compiles complex internal pipelines during object creation, submission, or texture initialization on constrained guest thread stacks [dm/gfx/nvn/nvn_entry.S:78-85]().

Sources: `dm/gfx/nvn/nvn_entry.S:1-92`

---

# Page: Metal 4 Execution Backend

# Metal 4 Execution Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [dm/games/0100A7C01B792000/README.md](dm/games/0100A7C01B792000/README.md)
- [dm/games/0400486024DEC000/README.md](dm/games/0400486024DEC000/README.md)
- [dm/gfx/msl/deswz.metal](dm/gfx/msl/deswz.metal)
- [dm/gfx/nvn/dmsh_chain.h](dm/gfx/nvn/dmsh_chain.h)
- [dm/gfx/nvn/hle_nvn.c](dm/gfx/nvn/hle_nvn.c)
- [dm/gfx/nvn/nvn_geometry.inc](dm/gfx/nvn/nvn_geometry.inc)
- [dm/gfx/nvn/nvn_mtl.h](dm/gfx/nvn/nvn_mtl.h)
- [dm/gfx/nvn/nvn_mtl.m](dm/gfx/nvn/nvn_mtl.m)
- [dm/gfx/nvn/nvn_obj.h](dm/gfx/nvn/nvn_obj.h)
- [dm/gfx/nvn/nvn_rec.h](dm/gfx/nvn/nvn_rec.h)
- [dm/gfx/tests/.gitignore](dm/gfx/tests/.gitignore)
- [dm/gfx/tests/Makefile](dm/gfx/tests/Makefile)
- [dm/gfx/tests/t_cpu_storage.m](dm/gfx/tests/t_cpu_storage.m)
- [dm/gfx/tests/t_defer_chain.m](dm/gfx/tests/t_defer_chain.m)
- [dm/gfx/tests/t_fuse_check.m](dm/gfx/tests/t_fuse_check.m)
- [dm/gfx/tests/t_nvn.c](dm/gfx/tests/t_nvn.c)
- [dm/gfx/tests/t_pfv.m](dm/gfx/tests/t_pfv.m)
- [dm/gfx/tests/t_present_rescue.m](dm/gfx/tests/t_present_rescue.m)
- [dm/gfx/tests/t_present_rescue_focus.c](dm/gfx/tests/t_present_rescue_focus.c)
- [dm/gfx/tests/t_pso_archive.m](dm/gfx/tests/t_pso_archive.m)
- [dm/gfx/tests/t_pso_stall.m](dm/gfx/tests/t_pso_stall.m)
- [dm/gfx/tests/t_queue_lifetime.m](dm/gfx/tests/t_queue_lifetime.m)
- [dm/gfx/tests/t_readback.m](dm/gfx/tests/t_readback.m)
- [dm/gfx/tests/t_render_counter_overlap.m](dm/gfx/tests/t_render_counter_overlap.m)
- [dm/gfx/tests/t_render_enable_queue.m](dm/gfx/tests/t_render_enable_queue.m)
- [dm/gfx/tests/t_reorder_chain.m](dm/gfx/tests/t_reorder_chain.m)
- [dm/gfx/tests/t_rt_depth_ro.m](dm/gfx/tests/t_rt_depth_ro.m)
- [dm/gfx/tests/t_rt_range.m](dm/gfx/tests/t_rt_range.m)
- [dm/gfx/tests/t_rt_range_ro.m](dm/gfx/tests/t_rt_range_ro.m)
- [dm/gfx/tests/t_rt_range_shape.m](dm/gfx/tests/t_rt_range_shape.m)
- [dm/gfx/tests/t_ub.m](dm/gfx/tests/t_ub.m)
- [dm/gfx/tests/t_ubc_wait.m](dm/gfx/tests/t_ubc_wait.m)
- [dm/gfx/tests/t_xv.m](dm/gfx/tests/t_xv.m)
- [dm/gfx/tests/t_zskip.m](dm/gfx/tests/t_zskip.m)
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

This page documents the implementation of the Metal 4 execution backend located in `dm/gfx/nvn/nvn_mtl.m` [dm/gfx/nvn/nvn_mtl.m:1-109]() and `dm/gfx/nvn/nvn_mtl.h` [dm/gfx/nvn/nvn_mtl.h:1-42](). The Metal execution layer serves as the backend for the NVN null device (`hle_nvn.c`) [dm/gfx/nvn/hle_nvn.c:1-117](), translating recorded NVN command buffers, state objects, and resource pools into native Metal 4 API calls, residency sets, argument tables, zero-copy memory buffers, and swapchain presentations on Apple Silicon.

---

## 1. Command Allocators and Submission Mechanics

The backend manages submission concurrency and command memory overhead through a pool of Metal 4 command allocators (`MTL4CommandAllocator`) and explicit fence tracking. 

Command allocators are pooled in `g_alloc4` up to `ALLOC_MAX` (8) [dm/gfx/nvn/nvn_mtl.m:104-105](). On each submit cycle, the engine selects an allocator that the GPU has finished processing or instantiates a new one if limits permit. Submissions are committed via command queues and managed through synchronized command encoders.

Diagram: Submission Pipeline to Code Entities
```mermaid
graph TD
    NVNSubmitCommandBatch["NVNSubmitCommandBatch"] --> mtl_sub_begin["mtl_sub_begin"]
    mtl_sub_begin --> g_alloc4["g_alloc4 Pool Selection"]
    g_alloc4 --> MTL4CommandAllocator["MTL4CommandAllocator Record"]
    MTL4CommandAllocator --> mtl_sub_commit["mtl_sub_commit"]
    mtl_sub_commit --> MTL4CommandBuffer["MTL4CommandBuffer Commit"]
    MTL4CommandBuffer --> MTLSharedEvent["MTLSharedEvent g_ev Signal"]

    subD["Sources"]
    subD --- S1["[dm/gfx/nvn/nvn_mtl.m:104-105]()"]
    subD --- S2["[dm/gfx/nvn/nvn_mtl.h:29-35]()"]
```
Sources: `[dm/gfx/nvn/nvn_mtl.m:104-105]()`, `[dm/gfx/nvn/nvn_mtl.h:29-35]()`

---

## 2. Zero-Copy Pool Mirroring and Memory Management

NVN memory pools allocated by guest titles are mapped directly to host address spaces and mirrored as zero-copy `MTLBuffer` objects. 

When a memory pool is initialized or expanded, memory regions are aligned to page boundaries to create zero-copy Metal buffers. The runtime maps GPU addresses directly to CPU addresses, allowing buffer lookups where returned buffers correspond to underlying `id<MTLBuffer>` instances.

Sources: `[dm/gfx/nvn/nvn_mtl.h:12-18]()`, `[dm/gfx/nvn/nvn_obj.h:20-22]()`

---

## 3. Residency Sets and Resource Tracking

To optimize memory management and avoid eviction faults under Metal 4, resources accessed by shaders and command buffers are registered into a global residency set (`MTLResidencySet`).

The residency tracking layer safely adds allocations under dedicated mutex locks and tracks objects in reference hash tables. Diagnostic checks verify that buffers and textures accessed via argument blocks are present in active residency sets.

Sources: `[dm/gfx/nvn/nvn_mtl.m:91-128]()`

---

## 4. Argument Tables and Shader Binding

Shader resource bindings (textures, samplers, constant buffers) are organized using Metal 4 argument tables (`MTL4ArgumentTable`). 

The backend maintains separate argument tables for vertex (`g_vt`), fragment (`g_ft`), compute (`g_ct`), upload passes (`g_up_ct`), and object stages (`g_ot`) [dm/gfx/nvn/nvn_mtl.m:109](). Static assertions ensure that profile handle tables do not exceed driver segment buffer limits [dm/gfx/nvn/nvn_mtl.m:41-47]().

Diagram: Argument Tables Mapping to Code Entities
```mermaid
graph TD
    ShaderBindRequest["Shader Bind Request"] --> g_vt["g_vt Vertex Argument Table"]
    ShaderBindRequest --> g_ft["g_ft Fragment Argument Table"]
    ShaderBindRequest --> g_ct["g_ct Compute Argument Table"]
    ShaderBindRequest --> g_up_ct["g_up_ct Upload Argument Table"]
    ShaderBindRequest --> g_ot["g_ot Object Argument Table"]
    g_vt --> MTL4ArgumentTable["MTL4ArgumentTable Binding"]
    g_ft --> MTL4ArgumentTable
    g_ct --> MTL4ArgumentTable
    g_up_ct --> MTL4ArgumentTable
    g_ot --> MTL4ArgumentTable

    subArgs["Sources"]
    subArgs --- SA1["[dm/gfx/nvn/nvn_mtl.m:41-47]()"]
    subArgs --- SA2["[dm/gfx/nvn/nvn_mtl.m:109-109]()"]
```
Sources: `[dm/gfx/nvn/nvn_mtl.m:41-47]`, `[dm/gfx/nvn/nvn_mtl.m:109-109]()`

---

## 5. Pipeline Caches, Depth-Stencil Management, and PSO Archives/Skeys

Pipeline state objects (PSOs), depth-stencil states, and pipeline skeys are cached dynamically to minimize runtime compilation overhead during gameplay. The module hooks into offline shader translation chains (`dmsh_chain.h`) [dm/gfx/nvn/nvn_mtl.m:38]() and uses constant segment bases defined in game profiles (`game_profile.h`) [dm/gfx/nvn/nvn_mtl.m:39](). Cached pipeline states map directly to translated Metal shading libraries (`.metallib`).

Sources: `[dm/gfx/nvn/nvn_mtl.m:38-39]()`, `[dm/gfx/nvn/nvn_pso_skey.h:1-1]()`

---

## 6. Present Path and Vsync Pacing

The presentation subsystem interfaces with `CAMetalLayer` and display links to manage frame pacing and swapchain acquisition. 

Present commands utilize dedicated presentation command allocators (`g_present_alloc4`) [dm/gfx/nvn/nvn_mtl.m:107](), presentation command buffers (`g_present_cb`) [dm/gfx/nvn/nvn_mtl.m:108](), and pacing state variables. Pacing modes are controlled via display link synchronization, supporting direct drawable acquisition and vsync pacing.

Sources: `[dm/gfx/nvn/nvn_mtl.m:107-108]()`, `[dm/gfx/nvn/hle_nvn.c:1-20]()`

---

## 7. Occlusion Queries, Counters, and Deferred Release

GPU synchronization and queries are handled via Metal shared events and counter recording functions. 

To prevent premature deallocation of resources currently in flight on the GPU, object lifecycles are managed through deferred release mechanisms (`defer_obj_release`), ensuring that host-side memory and Metal allocations are reclaimed only after the associated GPU command buffer fence has completed.

Sources: `[dm/gfx/nvn/nvn_mtl.m:33-44]()`, `[dm/gfx/nvn/nvn_mtl.h:1-3]()`

---

# Page: Textures, Formats and Deswizzling

# Textures, Formats and Deswizzling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100BC0018138000/README.md](dm/games/0100BC0018138000/README.md)
- [dm/games/0100BC0018138000/smoke.tsv](dm/games/0100BC0018138000/smoke.tsv)
- [dm/games/0100BC300CB48000/README.md](dm/games/0100BC300CB48000/README.md)
- [dm/games/0100BC300CB48000/bf_want.tsv](dm/games/0100BC300CB48000/bf_want.tsv)
- [dm/games/0100BC300CB48000/game.tsv](dm/games/0100BC300CB48000/game.tsv)
- [dm/games/0100BC300CB48000/pso_manifest.tsv](dm/games/0100BC300CB48000/pso_manifest.tsv)
- [dm/games/0100BC300CB48000/pso_pairs.tsv](dm/games/0100BC300CB48000/pso_pairs.tsv)
- [dm/games/0100BC300CB48000/shader_facts.tsv](dm/games/0100BC300CB48000/shader_facts.tsv)
- [dm/games/0100BC300CB48000/shader_map.tsv](dm/games/0100BC300CB48000/shader_map.tsv)
- [dm/games/0100BC300CB48000/shader_map.tsv.conflicts.tsv](dm/games/0100BC300CB48000/shader_map.tsv.conflicts.tsv)
- [dm/games/0100BC300CB48000/shader_pairs.tsv](dm/games/0100BC300CB48000/shader_pairs.tsv)
- [dm/games/0100BC300CB48000/smoke.tsv](dm/games/0100BC300CB48000/smoke.tsv)
- [dm/gfx/msl/rb_swap.metal](dm/gfx/msl/rb_swap.metal)
- [dm/gfx/nvn/nvn_hmap.h](dm/gfx/nvn/nvn_hmap.h)
- [dm/gfx/nvn/nvn_tex.c](dm/gfx/nvn/nvn_tex.c)
- [dm/gfx/nvn/nvn_tex.h](dm/gfx/nvn/nvn_tex.h)
- [dm/gfx/tests/t_cpu_tex.m](dm/gfx/tests/t_cpu_tex.m)
- [dm/gfx/tests/t_deswz_gpu.m](dm/gfx/tests/t_deswz_gpu.m)
- [dm/gfx/tests/t_image_alias.m](dm/gfx/tests/t_image_alias.m)
- [dm/gfx/tests/t_linear_readback.m](dm/gfx/tests/t_linear_readback.m)
- [dm/gfx/tests/t_mip_extent.m](dm/gfx/tests/t_mip_extent.m)
- [dm/gfx/tests/t_queue_origin.m](dm/gfx/tests/t_queue_origin.m)
- [dm/gfx/tests/t_stencil_view.m](dm/gfx/tests/t_stencil_view.m)
- [dm/gfx/tests/t_tex_layout.c](dm/gfx/tests/t_tex_layout.c)
- [dm/gfx/tests/t_view_levels.m](dm/gfx/tests/t_view_levels.m)
- [dm/gfx/tests/t_view_swizzle.m](dm/gfx/tests/t_view_swizzle.m)
- [dm/gfx/tests/t_vk_desc.m](dm/gfx/tests/t_vk_desc.m)
- [dm/gfx/tests/t_vk_dontcare.m](dm/gfx/tests/t_vk_dontcare.m)
- [dm/gfx/tex/README.md](dm/gfx/tex/README.md)
- [dm/gfx/tex/nvn_fmt_mtl.c](dm/gfx/tex/nvn_fmt_mtl.c)
- [dm/gfx/vk/hle_vk.m](dm/gfx/vk/hle_vk.m)

</details>



## Purpose and Scope

The `dm/gfx/tex` subsystem handles the ingestion, layout conversion, and format translation of textures packaged by Nintendo Switch titles. Because the NVIDIA Tegra X1 GPU utilizes a proprietary block-linear memory arrangement (swizzling) optimized for spatial locality on hardware tile caches, textures cannot be directly bound to Apple Silicon's Metal APIs. The subsystem provides both CPU-side routines [dm/gfx/tex/README.md:16]() and GPU compute shaders [dm/gfx/tex/README.md:17]() to deswizzle block-linear surfaces into linear Metal textures, maps Tegra/NVN pixel formats to Metal equivalents [dm/gfx/tex/README.md:15](), manages block compression (BC) and ASTC decompression/handling [dm/gfx/tex/README.md:24](), and controls readback paths [dm/gfx/tests/t_linear_readback.m:1-5]() and view swizzles [dm/gfx/tests/t_view_swizzle.m:1-3]().

Sources: [dm/gfx/tex/README.md:1-18](), [dm/gfx/tests/t_linear_readback.m:1-5](), [dm/gfx/tests/t_view_swizzle.m:1-3]()

---

## 1. Tegra Block-Linear Layout and Deswizzling (CPU & GPU)

Nintendo Switch textures are arranged in "gobs" (groups of bytes) forming block-linear pages [dm/gfx/tex/README.md:9](). The Tegra architecture defines block heights ($2^b$ blocks where $b \in [0, 5]$) and block widths to optimize memory accesses. 

The host graphics layer supports two primary paths for converting block-linear swizzled textures into standard linear buffers suitable for `MTLTexture` creation:
1. **CPU Deswizzling**: Implemented via `nvn_deswizzle()` and `nvn_swizzle()` in `nvn_deswizzle.c` [dm/gfx/tex/README.md:16](), utilized during initialization or when uploading packaged texture data where compute dispatch overhead is unnecessary.
2. **GPU Compute Deswizzling**: Implemented via Metal compute pipelines in `nvn_deswizzle_gpu.m` [dm/gfx/tex/README.md:17]() and invoked through upload wrappers to offload heavy texture transformations onto the Apple Silicon GPU.

The block dimensions and level offsets are derived using the port from deko3d found in `nvn_tex.c` [dm/gfx/nvn/nvn_tex.c:1-30](), supporting packaged layout parameters that override automatic heuristics [dm/gfx/nvn/nvn_tex.c:3-5]().

Title to Code Entity Map for Deswizzle Pipeline:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PackagedTexturePayload"]
        B["CPUDeswizzlePath"]
        C["GPUComputePipeline"]
    end
    subgraph "CodeEntitySpace"
        D["nvn_swizzle() / nvn_deswizzle() <br/> dm/gfx/tex/nvn_deswizzle.c"]
        E["nvn_deswz_gpu_direct_supported() <br/> dm/gfx/tests/t_deswz_gpu.m"]
        F["nvn_tex_layout() <br/> dm/gfx/nvn/nvn_tex.c"]
    end
    A --> F
    F --> B
    F --> C
    B --> D
    C --> E
```
*Diagram 1: Bridging architectural texture deswizzling concepts to their implementation routines in `dm/gfx/tex` and `dm/gfx/nvn`.*

Sources: [dm/gfx/tex/README.md:9-17](), [dm/gfx/nvn/nvn_tex.c:1-30]()

---

## 2. NVN to Metal Format Mapping and View Swizzles

NVN texture formats (representing compressed, sRGB, unorm, snorm, and floating-point color spaces) do not map 1:1 to Metal pixel formats due to hardware architectural differences. 

The format translation layer (`nvn_fmt_mtl.c`) bridges this gap by translating format numbers into native `MTLPixelFormat` enums and component remappings [dm/gfx/tex/README.md:15](). Swizzle configurations (`set_swz` and `swz`) [dm/gfx/tests/t_view_swizzle.m:38-39]() are evaluated to construct Metal channel remappings, matching views dynamically via `mtl_reg_tex` and `tex_by_id` [dm/gfx/tests/t_view_swizzle.m:50-57]().

```mermaid
graph TD
    NVNDesc["nvn_texdesc"] -->|nvn_fmt_to_mtl| FormatMap["nvn_fmt_mtl.c"]
    ViewDesc["view_t"] --> ViewMap["tex_by_id / img_fit <br/> dm/gfx/tests/t_view_swizzle.m"]
    FormatMap --> MTLTextureBuilder["MTLTextureDescriptor"]
    ViewMap --> MTLTextureBuilder
    MTLTextureBuilder --> RegisteredView["Registered MTLTexture View"]
```
*Diagram 2: Format translation and view swizzling architecture.*

Sources: [dm/gfx/tex/README.md:15](), [dm/gfx/tests/t_view_swizzle.m:38-57]()

---

## 3. Texture Storage, Linear Layouts, and Direct Upload Paths

Linear storage targets (such as `NVN_TEXTURE_FLAGS_LINEAR` or `NVN_TEXTURE_FLAGS_LINEAR_RENDER_TARGET`) skip block-linear swizzling and require precise row pitch calculations and padding [dm/gfx/tests/t_linear_readback.m:1-68](). 

Additionally, block-compressed formats and ASTC textures handle initial mip data directly within memory pools. Direct upload optimizations bypass staging buffers when hardware and layout constraints permit [dm/gfx/tex/README.md:16-17]().

Title to Code Entity Map for Linear & Direct Upload Paths:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LinearRenderTarget"]
        B["LinearReadbackValidation"]
        C["GPUComputePipeline"]
    end
    subgraph "CodeEntitySpace"
        D["render_target_stride_case() <br/> dm/gfx/tests/t_linear_readback.m"]
        E["run_case() <br/> dm/gfx/tests/t_linear_readback.m"]
        F["nvn_deswizzle() <br/> dm/gfx/tex/nvn_deswizzle.c"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram 3: Mapping texture storage layouts and direct upload features to test harness implementations.*

Sources: [dm/gfx/tests/t_linear_readback.m:1-68](), [dm/gfx/tex/README.md:16-17]()

---

## 4. Readback Paths, Sparse Virtual Pools, and Aliasing

Readback operations guarantee synchronization between GPU executions and CPU memory accesses. Functions like `h_nvnTextureReadTexels` handle data extraction from textures, cooperating with synchronization primitives [dm/gfx/tests/t_mip_extent.m:55-62](). 

For sparse virtual textures, unmapped pages resolve safely to zero. Dynamic-resolution descriptors leverage aliased pool storage to prevent memory inflation [dm/gfx/tests/t_image_alias.m:1-15]().

Sources: [dm/gfx/tests/t_mip_extent.m:55-62](), [dm/gfx/tests/t_image_alias.m:1-15]()

---

# Page: Offline Shader Translation Chain

# Offline Shader Translation Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [dm/games/0100A7C01B792000/README.md](dm/games/0100A7C01B792000/README.md)
- [dm/games/0400486024DEC000/README.md](dm/games/0400486024DEC000/README.md)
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
- [dm/gfx/tests/test_dmsh_border.py](dm/gfx/tests/test_dmsh_border.py)
- [dm/gfx/tests/test_dmsh_meshstage.py](dm/gfx/tests/test_dmsh_meshstage.py)
- [dm/gfx/tests/test_dmsh_pairs.py](dm/gfx/tests/test_dmsh_pairs.py)
- [dm/gfx/tests/test_pso_archive.py](dm/gfx/tests/test_pso_archive.py)
- [dm/gfx/tests/test_unity_2019.py](dm/gfx/tests/test_unity_2019.py)
- [dm/gfx/tests/test_unity_2021.py](dm/gfx/tests/test_unity_2021.py)
- [dm/gfx/tests/test_unity_compute.py](dm/gfx/tests/test_unity_compute.py)
- [dm/gfx/tests/test_unity_known_trees.py](dm/gfx/tests/test_unity_known_trees.py)
- [dm/gfx/tools/dmsh_build.py](dm/gfx/tools/dmsh_build.py)
- [dm/gfx/tools/dmsh_chain.lock](dm/gfx/tools/dmsh_chain.lock)
- [dm/gfx/tools/dmsh_chain.py](dm/gfx/tools/dmsh_chain.py)
- [dm/gfx/tools/dmsh_meshstage.py](dm/gfx/tools/dmsh_meshstage.py)
- [dm/gfx/tools/dmsh_side.py](dm/gfx/tools/dmsh_side.py)
- [dm/gfx/tools/dmsh_xlate/Program.cs](dm/gfx/tools/dmsh_xlate/Program.cs)
- [dm/gfx/tools/own_compilers.py](dm/gfx/tools/own_compilers.py)
- [dm/gfx/tools/uepak.py](dm/gfx/tools/uepak.py)
- [dm/gfx/tools/unityfs.py](dm/gfx/tools/unityfs.py)
- [dm/third_party/ryujinx/README.md](dm/third_party/ryujinx/README.md)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs)
- [dm/tools/tests/test_own_compilers.py](dm/tools/tests/test_own_compilers.py)
- [dm/tools/tests/test_shader_rewrites.py](dm/tools/tests/test_shader_rewrites.py)
- [dm/tools/tests/test_size_prefixed_frames.py](dm/tools/tests/test_size_prefixed_frames.py)
- [dm/tools/tests/test_split_unreadable.py](dm/tools/tests/test_split_unreadable.py)
- [dm/tools/tests/test_uepak_iostore.py](dm/tools/tests/test_uepak_iostore.py)
- [dm/tools/tests/test_uepak_key.py](dm/tools/tests/test_uepak_key.py)
- [dm/tools/tests/test_uepak_legacy_key.py](dm/tools/tests/test_uepak_legacy_key.py)
- [dm/tools/tests/test_unity_legacy_layout.py](dm/tools/tests/test_unity_legacy_layout.py)
- [dm/tools/tests/test_unity_text_glslc.py](dm/tools/tests/test_unity_text_glslc.py)
- [docs/agents/symptoms.md](docs/agents/symptoms.md)
- [docs/env_switches.tsv](docs/env_switches.tsv)
- [docs/reference/frame-rate.md](docs/reference/frame-rate.md)
- [docs/reference/nvn-objects.md](docs/reference/nvn-objects.md)
- [docs/reference/rendering.md](docs/reference/rendering.md)
- [docs/reference/shaders.md](docs/reference/shaders.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the offline shader translation chain (Route B) used by `nxnative` to convert Nintendo Switch Maxwell and Ampere shader binaries into Metal Shading Language (MSL) and compiled `metallib` libraries for Apple Silicon (macOS/iOS). Because target environments restrict runtime Just-In-Time (JIT) compilation, all shader translation, parsing, and SPIR-V compilation occur ahead-of-time (AOT) during the packaging and build pipeline.

As a parent page, this section outlines the overarching pipeline architecture. For detailed technical specifications, refer to the child pages:
- For PSO archive generation and stutter avoidance, see [Pipeline State Objects and Offline PSO Baking](#4.4.1).
- For non-NVN guest backends and GLSLC containers, see [Vulkan and OpenGL Guest Backends](#4.4.2).

Sources: [dm/gfx/tools/dmsh_build.py:1-12](), [dm/gfx/tools/dmsh_chain.py:1-8]()

---

## 1. Container Parsing and Extraction (`shader_split.py`, `uepak.py`, `unityfs.py`)

The pipeline begins by scanning extracted Nintendo Switch ROM contents, update archives (`ExeFS`, `RomFS`), and game binaries (`main`) using container-specific parsing modules. `shader_split.py` delegates unpacking to specialized handlers depending on the engine and container format:

- **BNSH / BAHS**: Found inside `bfsha` archives, particle effects (`esetb`), UI layouts, and `main`. Contains variation tables and program descriptors mapping to pipeline stages.
- **UnityFS Bundles (`unityfs.py`)**: Handles asset bundles, serialized files, and shader asset subprograms, extracting control and code blobs [dm/gfx/tools/unityfs.py:1-12]().
- **Unreal Engine Paks (`uepak.py`)**: Parses UE archive structures containing proprietary shader bytecode formats.
- **MSHD**: Used by engines like MercurySteam (*Metroid Dread*), featuring interleaved vertex and pixel stage definitions.
- **GLSLC Outputs & Own Compilers (`own_compilers.py`)**: Manages pre-compiled GLSLC blobs or custom compiler integrations found in title data segments.

```mermaid
graph TD
    subgraph Container_Space ["Nintendo Switch Containers"]
        RomFS["RomFS / ExeFS"]
        MainNSO["main (NSO)"]
        UnityBundles["UnityFS (.bundle / .unity3d)"]
        UEPaks["Unreal .pak Files"]
    end

    subgraph Parsers ["Parsing Modules"]
        Split["shader_split.py"]
        Unity["unityfs.py"]
        UE["uepak.py"]
        Comp["own_compilers.py"]
    end

    subgraph Code_Entities ["Extracted Streams"]
        Ctl["Control Sections"]
        Code["Code Sections"]
        Pairs["shader_pairs.tsv"]
    end

    RomFS --> Split
    MainNSO --> Split
    UnityBundles --> Unity
    UEPaks --> UE
    Split --> Comp
    Unity --> Ctl & Code
    UE --> Ctl & Code
    Split --> Ctl & Code
    Ctl --> Pairs
    Code --> Pairs
```
Sources: [dm/gfx/tools/shader_split.py](), [dm/gfx/tools/unityfs.py:1-12](), [dm/gfx/tools/uepak.py](), [dm/gfx/tools/own_compilers.py]()

---

## 2. Translation Engine, Facts, and Compilers (`dmsh_xlate` & `dmsh_facts.py`)

Once shaders are split into control and code blocks, `dmsh_build.py` invokes the C# translator (`dmsh_xlate`) backed by Ryujinx shader libraries (`Ryujinx.Graphics.Shader.dll`) [dm/gfx/tools/dmsh_build.py:2-25]().

### Maxwell & Ampere Support
The translation layer supports both Maxwell architecture primitives and Ampere-specific SASS instructions—such as tensor operations handled via `InstEmitAmpereTensor.cs` and `dmsh_ampere.py` [dm/gfx/tools/dmsh_chain.py:17-25]().

### The Query and Answer Model (`shader_facts.tsv`)
Because hardware metadata (such as texture types, vertex attribute component types, and compute thread-group layouts) cannot always be inferred directly from bare Switch machine code, `dmsh_facts.py` utilizes an answer table (`shader_facts.tsv`) [dm/gfx/tools/dmsh_facts.py:10-15]().

```mermaid
graph TD
    subgraph Translation_Pipeline ["Translation & Fact Resolution"]
        ShaderKey["Switch Control Segment Key"] --> Xlate["dmsh_xlate (C# Translator)"]
        Facts["shader_facts.tsv (dmsh_facts.py)"] --> Xlate
        Xlate --> SpirV["SPIR-V Intermediate"]
        SpirV --> SpirvCross["spirv-cross (--msl-argument-buffers)"]
        SpirvCross --> MSL["Metal Shading Language (.metal)"]
        MSL --> Metallib["Apple metal compiler -> .metallib"]
    end
```
Sources: [dm/gfx/tools/dmsh_build.py:2-25](), [dm/gfx/tools/dmsh_facts.py:10-15](), [dm/gfx/tools/dmsh_chain.py:17-25]()

---

## 3. Versioning, Lock Files, and Build Orchestration (`dmsh_chain.py` & `dmsh_chain.lock`)

To ensure deterministic builds, the translation chain relies on strict locking and version hashing managed by `dmsh_chain.py` and `dmsh_chain.lock` [dm/gfx/tools/dmsh_chain.py:1-12]().

- **Chain Version (`DMSH_CHAIN`)**: A 12-character SHA-256 hash computed from translation scripts, ABI definitions, translator sources, and tool fingerprints stored in `dmsh_chain.lock` [dm/gfx/tools/dmsh_chain.py:13-44](), [dm/gfx/tools/dmsh_chain.lock:1-6]().
- **Header Synchronization**: The calculated hash is stamped into `dmsh_chain.h` as `#define DMSH_CHAIN`, ensuring the host runtime loads only matching pre-compiled asset bundles (`b-<V>/`) [dm/gfx/nvn/dmsh_chain.h:1-3](), [dm/gfx/tools/dmsh_chain.py:8-11]().

Sources: [dm/gfx/tools/dmsh_chain.py:1-44](), [dm/gfx/tools/dmsh_chain.lock:1-6](), [dm/gfx/nvn/dmsh_chain.h:1-3]()

---

## 4. PSO Manifests and Compiled Artifacts (`c1_full`)

The build output generates content-addressed metallib libraries and reflection metadata [dm/gfx/tools/dmsh_build.py:1-12](). 

- **`c1_full.tsv`**: Full pipeline state object (PSO) manifests generated during a clean build stamp the valid extent and constant buffer layouts [dm/gfx/tools/dmsh_build.py:6]().
- **Replay Reflection (`_b.json`)**: Records runtime read offsets (`drv_reads`) for driver segments (`c0`, `c2`) used by the Metal replay backend [dm/gfx/tools/dmsh_build.py:8]().

Sources: [dm/gfx/tools/dmsh_build.py:1-10]()

---

## 5. Sub-Topics and Child Pages

For more granular technical information regarding offline graphics pipelines, consult the child pages:
- **Pipeline State Objects and Offline PSO Baking**: See [Pipeline State Objects and Offline PSO Baking](#4.4.1) for details on `pso_offline.py`, `c1_guard`, `dmsh_mtlcache`, and stutter avoidance.
- **Vulkan and OpenGL Guest Backends**: See [Vulkan and OpenGL Guest Backends](#4.4.2) for non-NVN titles, `vk_shaders.py`, `gl_shaders.py`, and API selection flows.

Sources: [docs/agents/04-graphics.md:1-28]()

---

# Page: Pipeline State Objects and Offline PSO Baking

# Pipeline State Objects and Offline PSO Baking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100E95004038000/README.md](dm/games/0100E95004038000/README.md)
- [dm/games/0400486024DEC000/bench.tsv](dm/games/0400486024DEC000/bench.tsv)
- [dm/games/0400486024DEC000/pso_manifest.tsv](dm/games/0400486024DEC000/pso_manifest.tsv)
- [dm/gfx/nvn/nvn_pso_skey.h](dm/gfx/nvn/nvn_pso_skey.h)
- [dm/gfx/tests/t_geometry_hazards.m](dm/gfx/tests/t_geometry_hazards.m)
- [dm/gfx/tests/t_logic.m](dm/gfx/tests/t_logic.m)
- [dm/gfx/tests/t_pso_bundle.m](dm/gfx/tests/t_pso_bundle.m)
- [dm/gfx/tests/t_pso_skey.m](dm/gfx/tests/t_pso_skey.m)
- [dm/gfx/tests/t_pso_warm.m](dm/gfx/tests/t_pso_warm.m)
- [dm/gfx/tests/test_dmsh_logic.py](dm/gfx/tests/test_dmsh_logic.py)
- [dm/gfx/tools/dmsh_dryrun.py](dm/gfx/tools/dmsh_dryrun.py)
- [dm/gfx/tools/dmsh_logic.py](dm/gfx/tools/dmsh_logic.py)
- [dm/gfx/tools/dmsh_mtlcache.py](dm/gfx/tools/dmsh_mtlcache.py)
- [dm/gfx/tools/pso_offline.py](dm/gfx/tools/pso_offline.py)
- [dm/tools/tests/test_dmsh_layer_out.py](dm/tools/tests/test_dmsh_layer_out.py)
- [dm/tools/tests/test_pso_offline.py](dm/tools/tests/test_pso_offline.py)
- [dm/tools/tests/test_shader_package_keys.py](dm/tools/tests/test_shader_package_keys.py)
- [dm/tools/tests/test_shader_toolchain_cache.py](dm/tools/tests/test_shader_toolchain_cache.py)

</details>



This page details the offline Pipeline State Object (PSO) baking subsystem, centered around `dm/gfx/tools/pso_offline.py`, which pre-compiles pipeline base templates into Metal 4 pipeline archives (`.mtl4a`) using `metal-tt` [dm/gfx/tools/pso_offline.py:1-20](). This pre-baking mechanism bypasses costly runtime shader compilation stutters on Apple Silicon devices during first launch.

---

## 1. Offline Archive Generation (`pso_offline.py`)

The script `dm/gfx/tools/pso_offline.py` constructs Metal 4 pipeline archives offline on a host Mac [dm/gfx/tools/pso_offline.py:1-4](). It reads shader pairs, validates chain versions, inspects compiled library headers, and drives `metal-tt` to bundle pipeline bases into architecture-specific archives [dm/gfx/tools/pso_offline.py:14-20]().

### Core Functions and Data Flow

- `pair_text(paths)`: Reads and concatenates byte contents from `shader_pairs.tsv` and `pso_pairs.tsv` [dm/gfx/tools/pso_offline.py:56-58]().
- `read_pairs(text)`: Parses byte streams into ordered lists of `(vertex key, pixel key)` tuples while filtering out empty lines, comments, and duplicates [dm/gfx/tools/pso_offline.py:61-68]().
- `stamp(chain, zero, text)`: Generates the host prebuild stamp containing the chain version, depth mode (`near=0` vs `near=-w`), and a truncated SHA-256 digest of the pair list [dm/gfx/tools/pso_offline.py:51-55] (tested in `dm/tools/tests/test_pso_offline.py:53-56]()).
- `functions(path)`: Parses `.metallib` headers to extract entry names and check for declared function constants via `NAME` and `CNST` tags [dm/gfx/tools/pso_offline.py:42-43] (exercised in `dm/tools/tests/test_pso_offline.py:69-87]()).
- `plan(lib_dir, chain, pairs, zero)`: Evaluates shader reflection files (`_b.json`) to determine which pairs qualify for base extraction, leaving unspecializable or edge-case shaders to be compiled dynamically at runtime [dm/gfx/tools/pso_offline.py:87-118]() (tested in `dm/tools/tests/test_pso_offline.py:89-114]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shader Pair Files"]
        B["Reflection Files"]
        C["Metal Archival"]
    end

    subgraph "Code Entity Space"
        D["pair_text(paths)"]
        E["read_pairs(text)"]
        F["functions(path)"]
        G["plan(lib_dir, chain, pairs, zero)"]
        H["stamp(chain, zero, text)"]
    end

    A --> D
    D --> E
    E --> G
    B --> F
    F --> G
    G --> H
    H --> I["Metal 4 Archive (.mtl4a)"]

    Sources: dm/gfx/tools/pso_offline.py:42-118, dm/tools/tests/test_pso_offline.py:49-114
```

Sources: [dm/gfx/tools/pso_offline.py:42-118](), [dm/tools/tests/test_pso_offline.py:49-114]()

---

## 2. Shader Pairs, Manifests, and Base Planning

Profiles declare shader pairings via `shader_pairs.tsv` and `pso_pairs.tsv` alongside prewarm seed lists (`pso_manifest.tsv`) [dm/gfx/tools/pso_offline.py:5-7](), [dm/games/0400486024DEC000/pso_manifest.tsv:1-6](). The offline planning phase evaluates these pairs against strict inclusion rules.

### Exclusions and Hybrid Pipelines
A pipeline pair is excluded from offline base generation and deferred to runtime device compilation (`rest_pairs.tsv`) if:
- The reflection corresponds to a mismatched chain version or lacks required metadata [dm/gfx/tools/pso_offline.py:8-10]().
- The vertex shader expects stage inputs but lacks a corresponding vertex pulling library (`_bp`) [dm/gfx/tools/pso_offline.py:8-9]().
- The vertex library writes the render target layer (`render_target_array_index`) [dm/gfx/tools/pso_offline.py:9]().
- The pixel shader reads `primitive_id`, requiring whole-pipeline assembly [dm/gfx/tools/pso_offline.py:9-10]().
- The functions declare function constants, which cannot be statically resolved without device specialization [dm/gfx/tools/pso_offline.py:11-12]().

### Pipeline Key Normalization
Pipeline keys are normalized using `pso_key_norm` [dm/gfx/nvn/nvn_pso_skey.h:27-33]() from `dm/gfx/nvn/nvn_pso_skey.h`, which strips unused blend factors, color masks for unattached targets, and aligns depth-stencil formats [dm/gfx/nvn/nvn_pso_skey.h:23-33]().

Sources: [dm/gfx/tools/pso_offline.py:5-12](), [dm/gfx/nvn/nvn_pso_skey.h:23-33](), [dm/games/0400486024DEC000/pso_manifest.tsv:1-6]()

---

## 3. Serializable Pipeline Keys (`pso_skey`)

Runtime and offline systems coordinate using serialized pipeline keys (`pso_skey`), defined in `dm/gfx/nvn/nvn_pso_skey.h` [dm/gfx/nvn/nvn_pso_skey.h:17-23](). These keys provide stable hexadecimal representations for state objects, prewarm manifests, and cache lookups.

### Key Operations and Validation
- `pso_skey_from()`: Populates a serializable key struct from raw `pso_key` structures and shader stage objects [dm/gfx/nvn/nvn_pso_skey.h:35-44]().
- `pso_skey_hex()`: Serializes a `pso_skey` structure into a fixed-width hexadecimal string [dm/gfx/nvn/nvn_pso_skey.h:46-51]().
- `pso_skey_parse()`: Validates and parses hex strings back into `pso_skey` instances, supporting backward compatibility with older prewarm row formats lacking alpha-test or high-attribute fields [dm/gfx/nvn/nvn_pso_skey.h:53-66]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pipeline State Object"]
        B["Prewarm Manifest Row"]
    end

    subgraph "Code Entity Space"
        C["pso_key struct"]
        D["pso_skey_from()"]
        E["pso_skey_hex()"]
        F["pso_skey_parse()"]
    end

    A --> C
    C --> D
    B --> F
    D --> E
    E --> F
    F --> G["Validated pso_skey"]

    Sources: dm/gfx/nvn/nvn_pso_skey.h:1-77, dm/gfx/tests/t_pso_skey.m:1-98
```

Sources: [dm/gfx/nvn/nvn_pso_skey.h:1-77](), [dm/gfx/tests/t_pso_skey.m:1-98]()

---

## 4. Shader Toolchain Caching and Invalidation (`dmsh_mtlcache.py`)

To prevent stale compilation artifacts from polluting pipeline state object archives, `dm/gfx/tools/dmsh_mtlcache.py` and associated test harnesses (`dm/tools/tests/test_shader_toolchain_cache.py`) manage cache invalidation whenever compiler versions, tool fingerprints, or source flags change [dm/gfx/tools/dmsh_mtlcache.py:1-12](), [dm/tools/tests/test_shader_toolchain_cache.py:1-3]().

### Cache Restoration Guardrails
The build system computes tool fingerprints (`tool_fingerprint`) [dm/tools/tests/test_shader_toolchain_cache.py:46-62]() and shader keys (`shader_key`) [dm/tools/tests/test_shader_toolchain_cache.py:63]() to verify cached `.metallib` outputs before restoration [dm/tools/tests/test_shader_toolchain_cache.py:59-81](). If compiler flags or SDK fingerprints diverge, cached override libraries are rejected, forcing regeneration and ensuring synchronization with the offline PSO baking pipeline [dm/tools/tests/test_shader_toolchain_cache.py:59-81]().

Sources: [dm/gfx/tools/dmsh_mtlcache.py:1-45](), [dm/tools/tests/test_shader_toolchain_cache.py:1-81]()

---

# Page: Vulkan and OpenGL Guest Backends

# Vulkan and OpenGL Guest Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/gfx/gl/hle_gl.m](dm/gfx/gl/hle_gl.m)
- [dm/gfx/nvn/nvn_hmap.h](dm/gfx/nvn/nvn_hmap.h)
- [dm/gfx/tests/t_gl_imports.m](dm/gfx/tests/t_gl_imports.m)
- [dm/gfx/tests/t_stencil_view.m](dm/gfx/tests/t_stencil_view.m)
- [dm/gfx/tests/t_view_levels.m](dm/gfx/tests/t_view_levels.m)
- [dm/gfx/tests/t_view_swizzle.m](dm/gfx/tests/t_view_swizzle.m)
- [dm/gfx/tests/t_vk_desc.m](dm/gfx/tests/t_vk_desc.m)
- [dm/gfx/tests/t_vk_dontcare.m](dm/gfx/tests/t_vk_dontcare.m)
- [dm/gfx/tests/test_dmsh_wrapv.py](dm/gfx/tests/test_dmsh_wrapv.py)
- [dm/gfx/tools/gl_shaders.py](dm/gfx/tools/gl_shaders.py)
- [dm/gfx/tools/vk_shaders.py](dm/gfx/tools/vk_shaders.py)
- [dm/gfx/vk/hle_vk.m](dm/gfx/vk/hle_vk.m)
- [dm/ios/tools/ios_metal.py](dm/ios/tools/ios_metal.py)
- [dm/tools/tests/test_shader_pch.py](dm/tools/tests/test_shader_pch.py)

</details>



## Purpose and Scope
While the majority of high-performance Nintendo Switch titles target the NVN graphics API (mapped to Metal 4 via the host runtime), certain games utilize standard cross-platform graphics APIs such as Vulkan, OpenGL, or EGL. The `nxnative` runtime provides a dedicated translation and hosting layer located under `dm/gfx/vk/` and `dm/gfx/gl/` to support non-NVN guest modules. This page documents the architecture of `dm/gfx/vk/hle_vk.m` and `dm/gfx/gl/hle_gl.m`, the parsing pipelines for Vulkan and OpenGL shaders (`vk_shaders.py` and `gl_shaders.py`), the handling of binary GLSLC compiler containers, and how graphics API selection flows through the build configuration system.

---

## 1. Vulkan and EGL Translation Layer (`hle_vk.m`)

Non-NVN titles link against standard Khronos loader symbols provided by the NintendoSDK. The host intercepts these dynamic imports at runtime via `dm/gfx/vk/hle_vk.m` and `nso_syms.py` [dm/gfx/vk/hle_vk.m:1-3](). 

The symbol hooking mechanism scans host definition files and maps guest Vulkan/EGL function pointers to host-implemented wrappers. Functions such as `vkCreateInstance` and `eglGetProcAddress` are detected in guest NSOs using dynamic symbol tables parsed by `dm/tools/nso_syms.py`.

To handle thread stack constraints when calling into Metal from guest threads, `hle_vk.m` defines macro helpers like `VK` for standard wrappers and `VKB` for functions that transition onto the host's large stack (`_dm_bigstack_enter`) [dm/gfx/vk/hle_vk.m:40-53]().

```mermaid
graph TD
    subgraph Guest["Guest NSO ExeFS"]
    guestSyms["nso_syms.py"] -->|Import Lookup| hostHooks["hle_ent swhle"]
    end
    subgraph Host["Host Runtime"]
    hostHooks -->|VKB / VK Macros| hleVk["dm/gfx/vk/hle_vk.m"]
    hleVk -->|Device & Queue Interception| mtlDevice["MTLDevice / mtl_device()"]
    end

    Sources["Sources: dm/tools/nso_syms.py:58-69, dm/gfx/vk/hle_vk.m:40-54"]
```

When a guest initializes Vulkan, `hle_vk.m` intercepts the driver entry points and bridges physical/logical device creation with the underlying Apple Silicon Metal device acquired through the host runtime (`dm/gfx/nvn/nvn_mtl.h`) [dm/gfx/vk/hle_vk.m:1-15](). Swapchain presentations are similarly piped into the Metal windowing infrastructure via registered extension textures (`mtl_ext_tex`) [dm/gfx/vk/hle_vk.m:1-14]().

Sources: `dm/tools/nso_syms.py:58-69`, `dm/gfx/nvn/nvn_mtl.h:48-52`, `dm/gfx/vk/hle_vk.m:1-54`

---

## 2. OpenGL and EGL Translation Layer (`hle_gl.m`)

Similarly, titles using OpenGL ES or desktop OpenGL through EGL (such as *Digimon Story Cyber Sleuth: Complete Edition* or *Balatro*) link via `dm/gfx/gl/hle_gl.m` [dm/gfx/gl/hle_gl.m:1-8](). EGL and GL functions are registered into the host symbol table (`swhle`) using `GL`, `GLB`, and `EGL` macros, which wrap calls onto the big-stack infrastructure where necessary [dm/gfx/gl/hle_gl.m:47-64]().

- **Context and Synchronization**: Manages a single active context model where GL commands are translated directly into Metal command buffers per frame, committed at `eglSwapBuffers` [dm/gfx/gl/hle_gl.m:8-10]().
- **State and Orientation**: Preserves GL coordinate orientation by flipping viewports, reversing winding orders, and applying lower-left origin settings (`mtl_set_origin_lower_left`) [dm/gfx/gl/hle_gl.m:10-13]().

Sources: `dm/gfx/gl/hle_gl.m:1-64`, `dm/gfx/tests/t_gl_imports.m:1-45`

---

## 3. Shader Processing Pipelines (`vk_shaders.py` and `gl_shaders.py`)

Titles using OpenGL or Vulkan embed shader text or compiled SPIR-V binaries within RomFS archives or dynamic modules (`main`). The host build and analysis framework uses `dm/gfx/tools/gl_shaders.py` and `vk_shaders.py` to discover, parse, and translate these assets into Metal-compatible libraries (`.metallib`) and symbol tables (`.tsv`).

- **OpenGL Path (`gl_shaders.py`)**: Scans RomFS archives, `.mvgl` packages, and embedded NSO strings for `#version` headers [dm/gfx/tools/gl_shaders.py:1-55](). It performs GLSL fixups and runs `glslang` combined with `spirv-cross` to produce MSL code [dm/gfx/tools/gl_shaders.py:70-110]().
- **Vulkan Path (`vk_shaders.py`)**: Extracts SPIR-V binary modules (identified by magic bytes `0x07230203`) from RomFS and cache directories, hashing the words to generate unique function keys (`vk_<key>`) [dm/gfx/tools/vk_shaders.py:1-88](). It remaps descriptor bindings and handles vertex-Y flipping (`--flip-vert-y`) to align Vulkan clip space with Metal [dm/gfx/tools/vk_shaders.py:1-15]().

```mermaid
graph TD
    romfsScan["RomFS / NSO Scan"] -->|File Extension Filter| checkType{"Shader Source Type?"}
    checkType -->|GLSL / .mvgl / .vert| glShader["gl_shaders.py"]
    checkType -->|SPIR-V Binary| vkShader["vk_shaders.py"]
    glShader -->|glslang & spirv-cross| transChain["MSL Generation"]
    vkShader -->|spirv-cross --reflect| transChain
    transChain --> mslOutput["Metallib & TSV Output"]

    Sources["Sources: dm/games/profile_guess.py:27-45, dm/gfx/tools/gl_shaders.py:1-70, dm/gfx/tools/vk_shaders.py:1-90"]
```

Sources: `dm/games/profile_guess.py:27-45`, `dm/gfx/tools/gl_shaders.py:1-110`, `dm/gfx/tools/vk_shaders.py:1-90`

---

## 4. GLSLC Containers

NintendoSDK tooling frequently compiles shaders using NVIDIA's GLSLC compiler into proprietary binary containers. These containers are recognized in the codebase by container header signatures and parsed via tools under `dm/gfx/tools/`.

During extraction and profiling (`profile_guess.py`), container scanners check for embedded GLSLC payloads:
- `shader_split.py` handles the unpacking of multi-shader binary blobs, separating vertex, fragment, and compute programs.
- The provisional profiler identifies GLSLC imports and shader block signatures within `main` or sub-SDK modules to determine whether a game requires specialized compiler translation passes.

Sources: `dm/games/profile_guess.py:27-29`, `dm/tools/profile_guess.py`

---

## 5. GFXAPI Selection Flow Through the Build

The selection of whether a game runs via NVN-on-Metal or through the Vulkan/OpenGL translation backends is data-driven, flowing from automated asset profiling down to the build configuration.

1. **Discovery (`profile_guess.py`)**: During NSP extraction and static survey, `facts_of()` scans dynamic symbols and markers. The presence of `vkCreateInstance` or `eglGetProcAddress` markers directs the provisional profile generator to flag non-NVN requirements.
2. **Configuration (`game.tsv`)**: The resolved backend parameters, memory limits, and shader profile requirements are written into `game.tsv`.
3. **Build Integration (`build_ipa_from_nsp.py`)**: The build script reads the profile configuration to determine which shader translation backends and host libraries (`hle_vk.m`, `hle_gl.m`, vs `nvn_mtl.m`) must be linked into the final application package or macOS bundle.

```mermaid
graph TD
    nspExtract["nx_extract / NSP Input"] --> factsOf["profile_guess.py:facts_of()"]
    factsOf --> markerScan{"MARKERS Scan"}
    markerScan -->|nvnBootstrapLoader| nvnFlow["NVN-on-Metal Backend"]
    markerScan -->|vkCreateInstance / egl| vkFlow["Vulkan/GL HLE Backend (hle_vk.m / hle_gl.m)"]
    nvnFlow --> gameTsv["game.tsv Configuration"]
    vkFlow --> gameTsv
    gameTsv --> buildScript["scripts/build_ipa_from_nsp.py"]
    buildScript --> finalBundle["Target Application Package"]

    Sources["Sources: dm/games/profile_guess.py:24-26, scripts/build_ipa_from_nsp.py, dm/gfx/vk/hle_vk.m"]
```

Sources: `dm/games/profile_guess.py:24-26`, `scripts/build_ipa_from_nsp.py`, `dm/gfx/vk/hle_vk.m`, `dm/gfx/gl/hle_gl.m`

---

# Page: Graphics Diagnostics and Tests

# Graphics Diagnostics and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100A3D008C5C000/README.md](dm/games/0100A3D008C5C000/README.md)
- [dm/gfx/msl/ndve_engine.metal](dm/gfx/msl/ndve_engine.metal)
- [dm/gfx/nvn/nvn_capture.c](dm/gfx/nvn/nvn_capture.c)
- [dm/gfx/nvn/nvn_capture.h](dm/gfx/nvn/nvn_capture.h)
- [dm/gfx/nvn/nvn_capture.inc](dm/gfx/nvn/nvn_capture.inc)
- [dm/gfx/nvn/nvn_ndve.inc](dm/gfx/nvn/nvn_ndve.inc)
- [dm/gfx/tests/nvn_replay.m](dm/gfx/tests/nvn_replay.m)
- [dm/gfx/tests/t_capture.c](dm/gfx/tests/t_capture.c)
- [dm/gfx/tests/t_capture_live.m](dm/gfx/tests/t_capture_live.m)
- [dm/gfx/tests/t_dlss_mfx.m](dm/gfx/tests/t_dlss_mfx.m)
- [dm/gfx/tests/t_dlss_scaler.m](dm/gfx/tests/t_dlss_scaler.m)
- [dm/gfx/tests/t_link_ticks.m](dm/gfx/tests/t_link_ticks.m)
- [dm/gfx/tests/t_upscaler_mfx.m](dm/gfx/tests/t_upscaler_mfx.m)
- [dm/gfx/tests/test_dmsh_hmma.py](dm/gfx/tests/test_dmsh_hmma.py)
- [dm/gfx/tests/test_dmsh_shared_store.py](dm/gfx/tests/test_dmsh_shared_store.py)
- [dm/gfx/tests/test_ndve_engine.py](dm/gfx/tests/test_ndve_engine.py)
- [dm/tools/lint_c_baseline.tsv](dm/tools/lint_c_baseline.tsv)

</details>



This page covers the diagnostic environment variables (`DM_NVN_*`), capture and replay engines (`nvn_capture`, `nvn_replay`), upscalers and MetalFX evaluation tests (`t_upscaler_mfx`, `t_dlss_mfx`), tile-based deferred rendering (TBDR) bandwidth budgeting tools, and the comprehensive Metal-based unit test suite located under `dm/gfx/tests/`. These utilities provide visibility into command recording, resource layout, memory consumption, synchronization races, and API correctness without relying on full game execution.

---

## 1. Diagnostic and Debug Switches (`DM_NVN_*`)

The host graphics runtime exposes environment variables to inspect internal state, trace rendering passes, and capture unhandled or missing assets.

*   `DM_NVN_SHDUMP=<dir>`: Instructs the host runtime to dump the control section and binary code of any NVN shader program that cannot be resolved in the pre-translated shader map [dm/gfx/README.md:41-43](). This permits offline inspection and extraction of missed containers.
*   `DM_NVN_PASSDUMP`: Dumps a structured log of render pass attachments, load/store actions, clear operations, and draw calls per frame. This stream feeds offline budgeting scripts to evaluate tile-memory pressure.
*   `DM_NVN_HILITE`: Highlights specific draw calls, primitive types, or shader stages during replay for visual debugging.
*   `DM_NVN_CAPTURE=<frame>:1:<path>`: Captures one specific frame at the replay boundary into a compressed archive for deterministic replaying via `nvn_replay` [dm/gfx/nvn/nvn_capture.inc:1-8]().
*   `DM_UPSCALER=metalfx`: Switches game upscaler dispatches to use Apple's MetalFX spatial or temporal scalers [dm/gfx/tests/t_upscaler_mfx.m:1-5]().
*   `DM_THERMAL_CAP`: Controls thermal-aware frame-rate capping behavior in the pacing engine [docs/reference/frame-rate.md:31-35]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Shader Lookup Miss"]
        B["Render Pass Analysis"]
        C["Visual Debugging"]
        D["Frame Capture"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        E["prog_get in nvn_mtl.m"]
        F["DM_NVN_SHDUMP dump logic"]
        G["DM_NVN_PASSDUMP log emitter"]
        H["tbdr_budget.py parser"]
        I["hle_nvn.c hilite hooks"]
        J["nvn_cap_submit in nvn_capture.inc"]
    end

    A --> E
    E --> F
    B --> G
    G --> H
    C --> I
    D --> J

    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
Sources: [dm/gfx/README.md:41-43](), [dm/gfx/nvn/nvn_capture.inc:1-8](), [dm/gfx/tests/Makefile:1-10](), [docs/reference/frame-rate.md:31-35]()

---

## 2. Capture and Replay Engine (`nvn_capture`, `nvn_replay`)

The graphics pipeline supports capturing live NVN command streams and replaying them deterministically via standalone harness tools and test fixtures.

*   `nvn_capture.c` and associated headers record live command buffer submissions, memory pool configurations, and descriptor states [dm/gfx/nvn/nvn_capture.c:1-50](). It uses strict static layout assertions (`CAP_SIZE`, `CAP_OFF`) to ensure pointer fields and payload sizes remain stable across builds [dm/gfx/nvn/nvn_capture.c:10-37]().
*   `nvn_replay.m` consumes capture archives to exercise Metal pipeline execution independently of guest application runtimes [dm/gfx/tests/nvn_replay.m:1-9](). It maps captured regions into fresh memory allocations and decodes command records through `cap_rec_fields` [dm/gfx/tests/nvn_replay.m:28-85]().
*   Unit tests such as `t_capture` and `t_capture_live.m` validate serialization roundtrips, pool byte modifications between sub-submissions, and ensure captured texture IDs and resource serials remain consistent across capture-replay boundaries [dm/gfx/tests/t_capture_live.m:1-10]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Live Frame Recording"]
        B["Region Hash & Diffing"]
        C["Deterministic Replay"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        D["nvn_cap_submit in nvn_capture.inc"]
        E["cap_hash_block in nvn_capture.inc"]
        F["nvn_replay.m main"]
        G["dec_addr in nvn_replay.m"]
    end

    A --> D
    D --> E
    B --> E
    C --> F
    F --> G

    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
Sources: [dm/gfx/nvn/nvn_capture.c:1-50](), [dm/gfx/nvn/nvn_capture.inc:1-15](), [dm/gfx/tests/nvn_replay.m:1-40](), [dm/gfx/tests/t_capture_live.m:1-15]()

---

## 3. Spatial and Temporal Scaler Testing (`t_upscaler_mfx`, `t_dlss_mfx`)

Titles utilizing upscalers or deep learning super sampling (DLSS) are tested and benchmarked via dedicated Metal unit test suites.

*   **`t_upscaler_mfx.m`**: Validates MetalFX spatial scaler replacement (`up_mfx_encode`). It parses binary shader constants via `up_mfx_color` to detect curve characteristics (e.g., sRGB decode vs. linear input) and ensures un-named or unsupported shader variants bypass substitution safely [dm/gfx/tests/t_upscaler_mfx.m:1-70]().
*   **`t_dlss_mfx.m`**: Exercises MetalFX temporal scaler evaluations (`dlss_eval`). It manages scaler lifecycle transitions across differing input and output resolutions within the same command submission without triggering deallocation crashes under Metal validation [dm/gfx/tests/t_dlss_mfx.m:1-65]().

Sources: [dm/gfx/tests/t_upscaler_mfx.m:1-70](), [dm/gfx/tests/t_dlss_mfx.m:1-65]()

---

## 4. TBDR Bandwidth Budgeting (`tbdr_budget.py`)

Mobile and Apple Silicon GPUs rely heavily on Tile-Based Deferred Rendering (TBDR). Excessive attachment load and store operations across render passes degrade performance. The budgeting tools parse `DM_NVN_PASSDUMP` logs to compute per-frame attachment bandwidth budgets against target frame rates [dm/gfx/tests/Makefile:43-44]().

### Budget Calculation Mechanics
1.  **Attachment Loads and Stores**: Loads are counted from pass rows (`P`) indicating explicit loads (clears and `dontcare` targets are excluded). Stores calculate attachment sizes minus targets that evaluation passes judge as `dontcare`.
2.  **Format Splitting**: Combined depth-stencil formats (such as NVN format 260: `Depth32Float_Stencil8`) are split into depth (4 bytes) and stencil (1 byte) planes explicitly.
3.  **Texture Sampling Estimation**: Computes rough sampling read volumes based on pass classification:
    *   *Fullscreen-class passes* (draw vertex count $\le$ 6 and $\le$ 3 draws): calculates min(whole bound view bytes, target pixel count $\times$ bytes per texel).
    *   *Geometry-class passes*: calculates target pixel count $\times$ shader slot counts $\times$ average bytes per texel.

Sources: [dm/gfx/tests/Makefile:43-44]()

---

## 5. Graphics Unit-Test Suite (`dm/gfx/tests/`)

The `dm/gfx/tests/` directory contains isolated unit tests validating NVN HLE behaviors, command scheduling, resource deswizzling, cropping, and pixel format views against closed-form mathematical expectations without running full game binaries [dm/gfx/tests/Makefile:1-40](), [.github/workflows/tests.yml:54-70]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Thermal Pacing & Concurrency"]
        B["GPU Deswizzle & Layouts"]
        C["Display Link Tick Pacing"]
        D["MetalFX Spatial & Temporal Scalers"]
        E["Transform Feedback Pipes"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        F["t_thermal.c"]
        G["t_deswz_gpu.m"]
        H["t_link_ticks.m"]
        I["t_upscaler_mfx.m"]
        J["t_transform_feedback.m"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J

    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
Sources: [dm/gfx/tests/Makefile:54-98](), [.github/workflows/tests.yml:54-70](), [dm/gfx/tests/t_link_ticks.m:1-40]()

### Key Test Modules

*   **`t_nvn.c`**: Implements comprehensive NVN API null-device validation, bootstrapping procedure lookups (`nvnBootstrapLoader` / `nvnDeviceGetProcAddress`), and memory pool initialization [dm/gfx/tests/Makefile:52-53]().
*   **`t_thermal.c`**: Validates thermal throttling state transitions (`DM_THERMAL_CAP`) and ThreadSanitizer safety under concurrent frame-cap readers [dm/gfx/tests/Makefile:88-98]().
*   **`t_link_ticks.m`**: Verifies display link pacing calculations, comparing `mtl_link_wait_tick` vs `mtl_link_wait_ticks` across 60Hz, 90Hz, 120Hz, and fractional refresh rates [dm/gfx/tests/t_link_ticks.m:1-60]().
*   **`t_present_rescue.m`**: Tests the production display link watchdog, backoff delays, and silent frame recovery [dm/gfx/tests/t_present_rescue.m:1-80]().
*   **`t_dirty_slots.c` / `t_dirty_race.c`**: Validates state tracking and race conditions in descriptor and uniform binding dirty slots [dm/gfx/tests/Makefile:54-59]().
*   **`t_deswz_gpu.m`**: Tests Tegra block-linear deswzzling logic on GPU compute and CPU paths [dm/gfx/tests/Makefile:72-73]().
*   **`t_transform_feedback.m`**: Exercises transform feedback buffer bindings and capture integration [dm/gfx/tests/Makefile:45-49]().

Sources: [dm/gfx/tests/Makefile:45-98](), [.github/workflows/tests.yml:54-70](), [dm/gfx/tests/t_link_ticks.m:1-100]()

---

# Page: Game Profiles

# Game Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01007EF00011E000/README.md](dm/games/01007EF00011E000/README.md)
- [dm/games/0100A83022A22000/README.md](dm/games/0100A83022A22000/README.md)
- [dm/games/0100A83022A22000/game.tsv](dm/games/0100A83022A22000/game.tsv)
- [dm/games/0100ECD018EBE000/README.md](dm/games/0100ECD018EBE000/README.md)
- [dm/games/0100ECD018EBE000/patches.py](dm/games/0100ECD018EBE000/patches.py)
- [dm/games/0100F2C0115B6000/README.md](dm/games/0100F2C0115B6000/README.md)
- [dm/games/game.py](dm/games/game.py)
- [dm/games/profile_guess.py](dm/games/profile_guess.py)
- [dm/tools/nso_code.py](dm/tools/nso_code.py)
- [dm/tools/nso_syms.py](dm/tools/nso_syms.py)
- [dm/tools/tests/test_bracketed_paths.py](dm/tools/tests/test_bracketed_paths.py)
- [dm/tools/tests/test_profile_guess.py](dm/tools/tests/test_profile_guess.py)

</details>



## Purpose and Scope

The `dm/games/` subsystem provides a data-driven, per-title configuration architecture for `nxnative` [dm/games/profile_guess.py:1-4](). Rather than hard-coding game-specific constants, adjustments, or layout parameters into the C/C++ host runtime or Python rewriting tools, each target Nintendo Switch title is isolated within its own dedicated directory named after its base title ID [dm/games/01007EF00011E000/README.md:1-3]().

This page provides a high-level overview of how per-title configuration assets are organized, consumed, and mapped across the toolchain and host runtime. For specific low-level details regarding configuration schemas, macro generation, shader table structures, manifest formats, automated profile guessing, and porting walkthroughs, refer to the child pages:
- [game.tsv Schema and game_profile.h Generation](#5.1) — Details `game.py` API/CLI, validated keys, and memory reserve macros.
- [Per-Title Shader Tables and Manifests](#5.2) — Covers shader maps, facts, pairs, conflicts, and PSO manifests.
- [Automatic Profile Guessing](#5.3) — Explains `profile_guess.py` derivation of provisional profiles from ExeFS and RomFS [dm/games/profile_guess.py:1-9]().
- [Case Studies: Notable Titles](#5.4) — Explores walkthroughs for complex titles like BOTW/TOTK, Smash, Pokémon, and Unity/Unreal ports [dm/games/01007EF00011E000/README.md:1-5](), [dm/games/0100F2C0115B6000/README.md:1-5](), [dm/games/0100A83022A22000/README.md:1-5]().

Sources: `[dm/games/profile_guess.py:1-4]()`, `[dm/games/01007EF00011E000/README.md:1-3]()`

---

## Profile Directory Structure and Consumers

Each title known to the environment maintains a folder under `dm/games/<id>/` (for example, Absolum's profile resides under `0100A83022A22000/`) [dm/games/0100A83022A22000/game.tsv:1-8](). The folder encapsulates identity constants, execution parameters, shader metadata tables, and prewarm manifests [dm/games/0100A83022A22000/game.tsv:1-47]().

The configuration system is queried by the shader toolchain, host builds, IPA packaging scripts, and the NSP extraction pipeline [dm/games/profile_guess.py:1-10](). The following diagram maps the high-level system concepts to the underlying code entities in the codebase:

```mermaid
graph TD
    Env["EnvVar DM_GAME"] --> Load["Function game.load in dm/games/game.py"]
    ProfileDir["Directory dm/games/id/game.tsv"] --> Load
    Load --> PyAPI["Class Game in dm/games/game.py"]
    PyAPI --> HeaderGen["Function game.header in dm/games/game.py"]
    HeaderGen --> GenHeader["OutputFile game_profile.h"]
    GenHeader --> HostRuntime["HostRuntime hle_svc.c"]
```
*Figure 1: Profile Loading and Header Generation Pipeline mapping system components to code entities (`game.py`, `game_profile.h`, `hle_svc.c`).*

Sources: `[dm/games/0100A83022A22000/game.tsv:1-47]`, `[dm/games/profile_guess.py:1-10]()`

---

## Profile Consumers and Code Entities

The profile data flows across multiple system boundaries, informing host compilation, asset packaging, and offline shader compilation tools without embedding conditional title checks directly into source files [dm/games/0100A83022A22000/game.tsv:1-10]().

```mermaid
graph TD
    ShaderTools["Script shader_split.py"] --> GameModule["Module game.py"]
    HostBuild["Makefile dm/host/Makefile"] --> ProfileHeader["Header game_profile.h"]
    IPAscript["Script build_ipa.sh"] --> GameModule
    GameModule --> TSV["File game.tsv"]
```
*Figure 2: Mapping System Tools to Code Entities in the Profile Subsystem (`shader_split.py`, `game.py`, `game_profile.h`, `build_ipa.sh`).*

Sources: `[dm/games/0100A83022A22000/game.tsv:1-15]`, `[dm/games/profile_guess.py:1-15]()`

---

## Child Pages

For further technical depth on specific components of the game profile subsystem, consult the following child pages:

- **[game.tsv Schema and game_profile.h Generation](#5.1)** — Details the `game.py` API and CLI interface, validated configuration keys (`present_interval`, `core_preempt`, `shared_font`, `feedback_snap`, `alpha_from_red`), memory reserve macros, build rows, and build IDs [dm/games/0100A83022A22000/game.tsv:1-47]().
- **[Per-Title Shader Tables and Manifests](#5.2)** — Covers `shader_map`, `shader_facts`, `shader_pairs`, conflict resolution tables, `bf_want`, `c1_full`, `pso_manifest`, and `dmsh_chain.h` generation and validation [dm/games/01007EF00011E000/README.md:1-10]().
- **[Automatic Profile Guessing](#5.3)** — Covers `profile_guess.py` methods (`facts_of`, `guess`, `shader_sources`) for deriving memory limits, execution backends, SDK versions, and service requirements directly from ExeFS and RomFS when no hand-made profile exists [dm/games/profile_guess.py:1-15]().
- **[Case Studies: Notable Titles](#5.4)** — Provides walkthroughs of per-title `README.md` files for complex ports such as *The Legend of Zelda*, *Paper Mario: The Thousand-Year Door*, and *Absolum*, highlighting specific patches, step pacing, and memory workarounds [dm/games/01007EF00011E000/README.md:1-30](), [dm/games/0100ECD018EBE000/README.md:1-39](), [dm/games/0100A83022A22000/README.md:1-33]().

Sources: `[dm/games/profile_guess.py:1-15]`, `[dm/games/0100A83022A22000/game.tsv:1-47]`, `[dm/games/01007EF00011E000/README.md:1-30]()`

---

# Page: game.tsv Schema and game_profile.h Generation

# game.tsv Schema and game_profile.h Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010061D00DB74000/README.md](dm/games/010061D00DB74000/README.md)
- [dm/games/010061D00DB74000/bf_want.tsv](dm/games/010061D00DB74000/bf_want.tsv)
- [dm/games/010061D00DB74000/game.tsv](dm/games/010061D00DB74000/game.tsv)
- [dm/games/010061D00DB74000/pso_manifest.tsv](dm/games/010061D00DB74000/pso_manifest.tsv)
- [dm/games/010061D00DB74000/pso_pairs.tsv](dm/games/010061D00DB74000/pso_pairs.tsv)
- [dm/games/010061D00DB74000/shader_facts.tsv](dm/games/010061D00DB74000/shader_facts.tsv)
- [dm/games/010061D00DB74000/shader_map.tsv](dm/games/010061D00DB74000/shader_map.tsv)
- [dm/games/010061D00DB74000/shader_map.tsv.conflicts.tsv](dm/games/010061D00DB74000/shader_map.tsv.conflicts.tsv)
- [dm/games/010061D00DB74000/shader_pairs.tsv](dm/games/010061D00DB74000/shader_pairs.tsv)
- [dm/games/0100A83022A22000/README.md](dm/games/0100A83022A22000/README.md)
- [dm/games/0100A83022A22000/game.tsv](dm/games/0100A83022A22000/game.tsv)
- [dm/games/0100ECD018EBE000/README.md](dm/games/0100ECD018EBE000/README.md)
- [dm/games/0100ECD018EBE000/patches.py](dm/games/0100ECD018EBE000/patches.py)
- [dm/games/game.py](dm/games/game.py)
- [dm/games/profile_guess.py](dm/games/profile_guess.py)
- [dm/tools/nso_code.py](dm/tools/nso_code.py)
- [dm/tools/nso_syms.py](dm/tools/nso_syms.py)
- [dm/tools/tests/test_bracketed_paths.py](dm/tools/tests/test_bracketed_paths.py)
- [dm/tools/tests/test_profile_guess.py](dm/tools/tests/test_profile_guess.py)

</details>



## Purpose and Scope
This page documents section 5.1 of the `nxnative` wiki, detailing the data-driven per-title configuration system centered around `game.tsv` and its processing via `dm/games/game.py` [dm/games/game.py:1-128](). The configuration schema manages identity parameters, executable build rows, memory layouts, NVN driver constant segments, shader versioning, and runtime feature toggles (such as `present_interval`, `core_preempt`, `shared_font`, `feedback_snap`, and `alpha_from_red`). It covers how `game.py` exposes both a command-line interface and a Python API to generate the host's `game_profile.h` macros used during compilation [dm/games/game.py:3-6]().

Sources: `dm/games/game.py:1-128`, `dm/games/README.md:1-35`

---

## 1. Game Profile Layout and `game.tsv` Schema
Each supported title has a dedicated directory under `dm/games/<base-title-id>/` (e.g., `0100A83022A22000` for *Absolum* or `010061D00DB74000` for *Ori and the Blind Forest*) [dm/games/0100A83022A22000/game.tsv:1-47](), [dm/games/010061D00DB74000/game.tsv:1-42](). The configuration core is `game.tsv`, structured as tab-separated `key<TAB>value` rows where lines starting with `#` act as comments [dm/games/game.py:19-21]().

The schema covers several functional categories:
* **Identity & Application Metadata**: `title_id`, `program_id`, `name`, `ipa`, and `app_category` [dm/games/0100A83022A22000/game.tsv:7-15]().
* **Versioning & Build Mappings**: `build` rows mapping semantic versions to build IDs for specific binaries (`main`, `subsdk*`, `sdk`), plus `package` and `shader_versions` [dm/games/0100A83022A22000/game.tsv:16-21]().
* **File System & Layouts**: `modules`, `romfs_marker`, and `zip_store` [dm/games/0100A83022A22000/game.tsv:22-28]().
* **Memory Partitioning**: `mem_reserve`, `mem_alias`, `mem_stack`, `app_pool`, `sys_resource`, and optional `stdalloc_cap` [dm/games/0100A83022A22000/game.tsv:29-47](), [dm/games/010061D00DB74000/game.tsv:26-34]().
* **NVN Driver and Graphics Configuration**: `depth_mode`, shader groups, and runtime feature flags [dm/games/010061D00DB74000/game.tsv:35-42]().

### Configuration Schema Mapping
```mermaid
graph TD
    subgraph "Filesystem Space"
        GT["dm/games/base_id/game.tsv"]
    end
    subgraph "Code Entity Space: game.py"
        GP["dm/games/game.py"]
        CLS["Game Class"]
        HD["game.py header()"]
    end
    subgraph "C Header Output"
        GH["game_profile.h"]
    end
    subgraph "Host Consumers"
        HS["dm/host (make -C dm/host)"]
        MT["nvn_mtl.m"]
        SV["hle_svc.c"]
    end

    GT -->|Read text & split tabs| CLS
    CLS -->|Exposes API: get, words, int, builds| HD
    HD -->|Emits macros| GH
    GH -->|Included by compilation| HS
    GH -->|Defines memory & driver slots| SV
    GH -->|Defines feedback/alpha flags| MT

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class GT,GH default;
```
Sources: `dm/games/game.py:1-128`, `dm/games/0100A83022A22000/game.tsv:1-47`

---

## 2. Validated Keys and Runtime Parameters
The validation logic and API accessors inside `game.py` handle extraction and normalization of operational keys when generating headers or loading configurations [dm/games/game.py:23-60]().

### Key Descriptions and Validation Rules

| Key | Valid Values / Syntax | Action in Host / Rewriter / Driver |
| :--- | :--- | :--- |
| `present_interval` | `game` (default), `display` | Controls frame pacing. `game` honors Switch present intervals; `display` locks pacing to host VSync [dm/games/README.md:1-35](). |
| `core_preempt` | `on`, `off` (default) | Approximates Horizon OS per-core thread preemption in `hle_thread.c` [dm/games/README.md:1-35](). |
| `shared_font` | `bfttf` (default), `ttf` | Configures shared font structure pointer initialization in SDK layers (`hle_sdkinit.c`), supplying either the 8-byte BFTTF header + TTF or raw TTF [dm/games/README.md:1-35](). |
| `game_env` | Key-value environment variables (e.g. `DOTNET_GCRegionRange=60000000`) | Injected via `hle_os.c` during process startup to configure runtimes such as .NET NativeAOT [dm/games/0100A83022A22000/game.tsv:42-43](). |
| `stdalloc_cap` | Hex address limit (e.g., `0xa0000000`) | Overrides the host's `StandardAllocator` address space cap in `hle_svc.c` for titles requiring restricted allocator bounds [dm/games/0100A83022A22000/game.tsv:46-46](). |

Sources: `dm/games/game.py:23-60`, `dm/games/0100A83022A22000/game.tsv:42-46`, `dm/games/README.md:1-35`

---

## 3. Memory Reserve Macros and Partitioning
Memory configuration entries dictate the guest virtual address space layout managed by `hle_svc.c` and loaded binaries [dm/games/0100A83022A22000/game.tsv:29-47](). Values parsed from `game.tsv` are exported directly as preprocessor macros via `game.py header()` [dm/games/game.py:119-122]().

* `mem_reserve`: Total size reserved for the guest address space block (e.g., `0x140000000` for a 5 GB block) [dm/games/0100A83022A22000/game.tsv:38-38]().
* `mem_alias`: Alias region size for memory mapping operations [dm/games/0100A83022A22000/game.tsv:39-39]().
* `mem_stack`: Initial stack region allocation size [dm/games/0100A83022A22000/game.tsv:40-40]().
* `app_pool`: Application pool limit reference (`hle_svc.c`) [dm/games/0100A83022A22000/game.tsv:41-41]().

Sources: `dm/games/game.py:1-128`, `dm/games/0100A83022A22000/game.tsv:29-47`

---

## 4. Build Rows, Versioning, and Build IDs
Titles often receive multiple updates, each altering module binaries (`main`, `subsdk0`, `sdk`). The profile tracks these via `build` rows [dm/games/game.py:39-44]().

### Build Row Format in `game.tsv`
```text
build    v458752    1.1.2    main=f2d7d0e177d1e60c33678a9a57ba2056    subsdk2=ca1378cdd05a63438ef12ee7fbd5ca9c    sdk=f118ae1c2e7728471aaf1a0d58484968
```

The `Game.builds()` method parses these lines into structured dictionaries [dm/games/game.py:39-44]():
```python
{
    "v458752": {
        "display": "1.1.2",
        "main": "f2d7d0e177d1e60c33678a9a57ba2056",
        "subsdk2": "ca1378cdd05a63438ef12ee7fbd5ca9c",
        "sdk": "f118ae1c2e7728471aaf1a0d58484968"
    }
}
```
The packaging script and the NSO patcher validate extracted module build IDs against these entries to ensure that rule sets and cuts are applied to correct binary revisions [dm/games/game.py:39-56]().

Sources: `dm/games/game.py:39-56`, `dm/games/0100A83022A22000/game.tsv:16-21`

---

## 5. `game.py` API/CLI and Header Generation Flow
`game.py` acts as both a command-line utility and a programmatic module [dm/games/game.py:3-6](). It supports environment overrides such as `DM_GAME`, `DM_GAMES_DIR`, and `DM_GAMES_FIRST` to locate profiles both inside and outside the repository [dm/games/game.py:62-84]().

### CLI Usage Patterns
* List all registered profiles:
  ```bash
  python3 dm/games/game.py list
  ```
* Query a specific property for shell usage:
  ```bash
  python3 dm/games/game.py <title_id> <key>
  ```
* Generate host header file (`game_profile.h`):
  ```bash
  python3 dm/games/game.py header <title_id> gen/<title_id>/game_profile.h
  ```

### Header Generation Sequence
```mermaid
sequenceDiagram
    participant CLI as "game.py CLI / Make"
    participant GamePy as "game.load()"
    participant tsv as "game.tsv"
    participant HeaderGen as "game.header()"
    participant OutH as "game_profile.h"

    CLI->>GamePy: load(DM_GAME)
    GamePy->>tsv: Read lines & parse key-tabs
    tsv--return Raw rows
    CLI->>HeaderGen: header(g)
    HeaderGen->>HeaderGen: Validate keys & configuration
    HeaderGen->>HeaderGen: Format C preprocessor macros
    HeaderGen->>OutH: Write generated definitions
    OutH--return Ready for host compilation
```
Sources: `dm/games/game.py:1-128`, `dm/games/README.md:1-35`

---

## Sources
* `dm/games/game.py` [dm/games/game.py:1-128]()
* `dm/games/README.md` [dm/games/README.md:1-35]()
* `dm/games/0100A83022A22000/game.tsv` [dm/games/0100A83022A22000/game.tsv:1-47]()
* `dm/games/010061D00DB74000/game.tsv` [dm/games/010061D00DB74000/game.tsv:1-42]()
* `dm/games/profile_guess.py` [dm/games/profile_guess.py:1-87]()

---

# Page: Per-Title Shader Tables and Manifests

# Per-Title Shader Tables and Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01007820196A6000/README.md](dm/games/01007820196A6000/README.md)
- [dm/games/01007820196A6000/bf_want.tsv](dm/games/01007820196A6000/bf_want.tsv)
- [dm/games/01007820196A6000/game.tsv](dm/games/01007820196A6000/game.tsv)
- [dm/games/01007820196A6000/pso_manifest.tsv](dm/games/01007820196A6000/pso_manifest.tsv)
- [dm/games/01007820196A6000/pso_pairs.tsv](dm/games/01007820196A6000/pso_pairs.tsv)
- [dm/games/01007820196A6000/shader_facts.tsv](dm/games/01007820196A6000/shader_facts.tsv)
- [dm/games/01007820196A6000/shader_map.tsv](dm/games/01007820196A6000/shader_map.tsv)
- [dm/games/01007820196A6000/shader_map.tsv.conflicts.tsv](dm/games/01007820196A6000/shader_map.tsv.conflicts.tsv)
- [dm/games/01007820196A6000/shader_pairs.tsv](dm/games/01007820196A6000/shader_pairs.tsv)
- [dm/games/0100DA801624E000/README.md](dm/games/0100DA801624E000/README.md)
- [dm/games/0100DA801624E000/bf_want.tsv](dm/games/0100DA801624E000/bf_want.tsv)
- [dm/games/0100DA801624E000/game.tsv](dm/games/0100DA801624E000/game.tsv)
- [dm/games/0100DA801624E000/pso_manifest.tsv](dm/games/0100DA801624E000/pso_manifest.tsv)
- [dm/games/0100DA801624E000/pso_pairs.tsv](dm/games/0100DA801624E000/pso_pairs.tsv)
- [dm/games/0100DA801624E000/shader_facts.tsv](dm/games/0100DA801624E000/shader_facts.tsv)
- [dm/games/0100DA801624E000/shader_map.tsv](dm/games/0100DA801624E000/shader_map.tsv)
- [dm/games/0100DA801624E000/shader_map.tsv.conflicts.tsv](dm/games/0100DA801624E000/shader_map.tsv.conflicts.tsv)
- [dm/games/0100DA801624E000/shader_pairs.tsv](dm/games/0100DA801624E000/shader_pairs.tsv)
- [dm/games/0400380020056000/README.md](dm/games/0400380020056000/README.md)
- [dm/games/0400380020056000/bf_want.tsv](dm/games/0400380020056000/bf_want.tsv)
- [dm/games/0400380020056000/game.tsv](dm/games/0400380020056000/game.tsv)
- [dm/games/0400380020056000/pso_manifest.tsv](dm/games/0400380020056000/pso_manifest.tsv)
- [dm/games/0400380020056000/pso_pairs.tsv](dm/games/0400380020056000/pso_pairs.tsv)
- [dm/games/0400380020056000/shader_facts.tsv](dm/games/0400380020056000/shader_facts.tsv)
- [dm/games/0400380020056000/shader_map.tsv](dm/games/0400380020056000/shader_map.tsv)
- [dm/games/0400380020056000/shader_map.tsv.conflicts.tsv](dm/games/0400380020056000/shader_map.tsv.conflicts.tsv)
- [dm/games/0400380020056000/shader_pairs.tsv](dm/games/0400380020056000/shader_pairs.tsv)
- [dm/games/040074A01BF12000/README.md](dm/games/040074A01BF12000/README.md)
- [dm/gfx/tools/rpf6.py](dm/gfx/tools/rpf6.py)
- [dm/tools/tests/test_nsp_chain.py](dm/tools/tests/test_nsp_chain.py)

</details>



## Purpose and Scope
This page details the per-title shader configuration assets located under `dm/games/<game_id>/`. These files—including mapping tables (`shader_map.tsv`), relationship pairs (`shader_pairs.tsv`), workgroup execution facts (`shader_facts.tsv`), conflict resolutions (`shader_map.tsv.conflicts.tsv`), binary feature requests (`bf_want.tsv`, `dual_want.tsv`), full compilation lists (`c1_full.tsv`), translation chain versions (`dmsh_chain.h`), and Pipeline State Object (PSO) prewarm manifests (`pso_manifest.tsv`)—control how offline-translated Nintendo Switch shaders (BNSH/BAHS containers) are indexed, validated, versioned, and pre-warmed by the host runtime (`dmhost`) and the NVN-on-Metal graphics backend.

Sources: `dm/games/01007820196A6000/pso_manifest.tsv:1-2` (), `dm/games/01007820196A6000/game.tsv:1-3` ()

---

## 1. Shader Mapping and Segmentation (`shader_map.tsv` & Conflicts)

The `shader_map.tsv` file acts as the primary registry mapping embedded shader binaries found within RomFS and main executable BNSH/BAHS containers to canonical control segment hashes and code section keys. 

### File Structure & Semantics
Each row in `shader_map.tsv` follows a tab-separated schema:
- `package`: The source binary container or effect file name (e.g., `ps_effect.bin`, `vs_effect.bin`) [dm/games/0400380020056000/shader_map.tsv:3-4]().
- `index`: Sequential index within the container [dm/games/0400380020056000/shader_map.tsv:3-4]().
- `stage`: Shader execution stage (`vertex`, `pixel`, `compute`, etc.) [dm/games/0400380020056000/shader_map.tsv:3-4]().
- `dm_ctl_sha16`: The 16-character hexadecimal control-section hash key (`dm_ctl_sha16`) [dm/games/0400380020056000/shader_map.tsv:3-4]().
- `source`: Internal asset path and variant specifier (e.g., `/Effect/AerialRing.Nin_Ounce_NVN2.esetb.byml.zs#BNSH@0x27000#var0`) [dm/games/0400380020056000/shader_map.tsv:4-5]().

When control-section key collisions occur across different asset containers, `shader_map.tsv.conflicts.tsv` records the explicit conflict ruling, specifying the chosen program counter class, candidate keys, and historical records [dm/games/01007820196A6000/shader_map.tsv.conflicts.tsv:1-2]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NSP["NintendoSwitchNSPPackage"] -->|Extract Containers| Assets["RomFSAndMainBinaries"]
    end
    subgraph "CodeEntitySpace"
        Assets -->|Parsed by| Splitter["shader_split.py"]
        Splitter -->|Generates| Map["shader_map.tsv"]
        Map -->|Detects Collisions| Conflicts["shader_map.tsv.conflicts.tsv"]
    end

    Sources: dm/games/0400380020056000/shader_map.tsv:1-5 (), dm/games/01007820196A6000/shader_map.tsv.conflicts.tsv:1-3 ()
```

Sources: `dm/games/0400380020056000/shader_map.tsv:1-5` (), `dm/games/01007820196A6000/shader_map.tsv.conflicts.tsv:1-3` ()

---

## 2. Shader Relationships and Facts (`shader_pairs.tsv` & `shader_facts.tsv`)

To bridge hardware-specific translation differences and assist the offline translation pipeline, per-title directories store relationship matrices and execution parameter facts.

### `shader_pairs.tsv`
Defines vertex and pixel shader pairings within BNSH variations. Each row maps a vertex shader key to a compatible pixel shader key (`vertex key <TAB> pixel key`) [dm/games/01007820196A6000/shader_pairs.tsv:1-3](). This prevents mismatch faults during pipeline state object creation in the Metal backend.

### `shader_facts.tsv`
Acts as a translation query answer table storing JSON-encoded metadata for compute and complex shaders [dm/games/01007820196A6000/shader_facts.tsv:1](). For compute shaders, it records local workgroup dimensions and shared memory sizes parsed from control sections.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SP["shader_pairs.tsv"] -->|Vertex/Pixel Binding| NvnMtl["nvn_mtl.m"]
        SF["shader_facts.tsv"] -->|Workgroup/Shared Memory JSON| DmShXlate["dmsh_xlate"]
    end

    Sources: dm/games/01007820196A6000/shader_pairs.tsv:1-3 (), dm/games/01007820196A6000/shader_facts.tsv:1-2 ()
```

Sources: `dm/games/01007820196A6000/shader_pairs.tsv:1-3` (), `dm/games/01007820196A6000/shader_facts.tsv:1-2` ()

---

## 3. Translation Chain Versioning (`dmsh_chain.h` & `c1_full.tsv`)

Shader translation pipelines evolve independently of the core host codebase. Version pinning ensures binary compatibility between precompiled metallibs and runtime loader expectations.

### `dmsh_chain.h`
Defines the `DMSH_CHAIN` preprocessor macro, which embeds the target shader library translation chain version string expected by the source tree [dm/tools/tests/test_nsp_chain.py:1-50]().

### `c1_full.tsv`
Records full compilation keys and timestamp metadata corresponding to the active `DMSH_CHAIN` version [dm/tools/tests/test_nsp_chain.py:82-86]().

Sources: `dm/tools/tests/test_nsp_chain.py:1-50` (), `dm/tools/tests/test_nsp_chain.py:82-86` ()

---

## 4. Pipeline State Object Prewarming (`pso_manifest.tsv`, `bf_want.tsv`, `dual_want.tsv`)

Compiling Metal pipeline state objects synchronously during early boot or cutscenes introduces frame stutter. The app mitigates this using prewarm manifests.

### `pso_manifest.tsv`
Ships alongside `shader_map.tsv` inside the application bundle [dm/games/01007820196A6000/pso_manifest.tsv:1-2](). It contains three row types:
- `S <TAB> shader key <TAB> stage`: Individual shader registration [dm/games/01007820196A6000/pso_manifest.tsv:1-2]().
- `R <TAB> pso_skey (hex)`: Render pipeline state key representing a matched vertex/pixel/geometry configuration [dm/games/01007820196A6000/pso_manifest.tsv:1-2]().
- `C <TAB> compute shader key`: Compute pipeline configuration [dm/games/01007820196A6000/pso_manifest.tsv:1-2]().

Row order represents the exact first-use order encountered during profiling sessions. **Do not sort this file [dm/games/01007820196A6000/pso_manifest.tsv:1-2]().** During early initialization, the runtime iterates through these entries to compile pipelines asynchronously in background threads.

### `bf_want.tsv` and `dual_want.tsv`
Track the desired binary feature and dual-source blending variant sets required for compilation passes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Gameplay["ProfilingGameSession"] -->|Record Execution Order| RawDump["ProfilerDump"]
    end
    subgraph "CodeEntitySpace"
        RawDump -->|Packaged As| PM["pso_manifest.tsv"]
        PM -->|Consumed By| HostLoader["dmhost Initialization"]
        HostLoader -->|Dispatches| MetalCompiler["nvn_mtl.m PSO Prewarm"]
    end

    Sources: dm/games/01007820196A6000/pso_manifest.tsv:1-2 (), dm/games/01007820196A6000/bf_want.tsv:1-2 ()
```

Sources: `dm/games/01007820196A6000/pso_manifest.tsv:1-2` (), `dm/games/01007820196A6000/bf_want.tsv:1-2` ()

---

## 5. Regeneration Workflow and Tooling

These manifest files are not maintained by hand. They are regenerated via upstream tooling in the `dm/gfx/tools/` directory during the game profile packaging phase [dm/tools/tests/test_nsp_chain.py:1-10]().

```mermaid
graph LR
    subgraph "Tooling Pipeline"
        NSP["RomFS/Main Containers"] -->|shader_split.py| TSV["shader_map.tsv & shader_pairs.tsv"]
        TSV -->|dmsh_xlate| MetalLib["metallib / c1_full.tsv"]
        MetalLib -->|dmsh_chain.py --header| Header["dmsh_chain.h"]
    end

    Sources: dm/tools/tests/test_nsp_chain.py:1-50 (), dm/games/01007820196A6000/game.tsv:1-20 ()
```

Sources: `dm/tools/tests/test_nsp_chain.py:1-50` (), `dm/games/01007820196A6000/game.tsv:1-20` ()

---

# Page: Automatic Profile Guessing

# Automatic Profile Guessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010014C011146000/README.md](dm/games/010014C011146000/README.md)
- [dm/games/010014C011146000/game.tsv](dm/games/010014C011146000/game.tsv)
- [dm/games/010020400E1C2000/README.md](dm/games/010020400E1C2000/README.md)
- [dm/games/010020400E1C2000/game.tsv](dm/games/010020400E1C2000/game.tsv)
- [dm/games/01003E601E324000/README.md](dm/games/01003E601E324000/README.md)
- [dm/games/01003E601E324000/game.tsv](dm/games/01003E601E324000/game.tsv)
- [dm/games/0100429011144000/README.md](dm/games/0100429011144000/README.md)
- [dm/games/0100429011144000/game.tsv](dm/games/0100429011144000/game.tsv)
- [dm/games/01007BB017812000/README.md](dm/games/01007BB017812000/README.md)
- [dm/games/01007BB017812000/game.tsv](dm/games/01007BB017812000/game.tsv)
- [dm/games/0100A83022A22000/README.md](dm/games/0100A83022A22000/README.md)
- [dm/games/0100A83022A22000/game.tsv](dm/games/0100A83022A22000/game.tsv)
- [dm/games/0100ECD018EBE000/README.md](dm/games/0100ECD018EBE000/README.md)
- [dm/games/0100ECD018EBE000/patches.py](dm/games/0100ECD018EBE000/patches.py)
- [dm/games/game.py](dm/games/game.py)
- [dm/games/profile_guess.py](dm/games/profile_guess.py)
- [dm/tools/engine_patches.py](dm/tools/engine_patches.py)
- [dm/tools/nso_code.py](dm/tools/nso_code.py)
- [dm/tools/nso_syms.py](dm/tools/nso_syms.py)
- [dm/tools/tests/test_bracketed_paths.py](dm/tools/tests/test_bracketed_paths.py)
- [dm/tools/tests/test_profile_guess.py](dm/tools/tests/test_profile_guess.py)
- [dm/tools/tests/test_unity_bucket.py](dm/tools/tests/test_unity_bucket.py)
- [dm/tools/unity_bucket.py](dm/tools/unity_bucket.py)

</details>



## Purpose and Scope

When a new Nintendo Switch title is extracted via the binary pipeline (`nx_extract`), it requires a game profile (`game.tsv`) to configure memory reserves, SDK requirements, backend graphics options, and service needs [dm/games/profile_guess.py:1-4](). Hand-crafting profiles for every ingested title is impractical. 

The automatic profile guessing subsystem, implemented in `dm/games/profile_guess.py` [dm/games/profile_guess.py:1-87]() and supported by `dm/tools/nso_syms.py` [dm/tools/nso_syms.py:1-85](), inspects raw ExeFS code modules and RomFS file headers to derive a provisional configuration automatically [dm/games/profile_guess.py:3-4](). This page documents the static fact extraction routines, heuristic guessing logic, and the validation harness used to ensure correctness against hand-made profiles.

Sources: [dm/games/profile_guess.py:1-4](), [dm/tools/nso_syms.py:1-4]()

---

## Core Architecture and Data Flow

The profiling process transforms raw Switch container fragments into structured configuration entries through a two-phase pipeline:
1. **Fact Extraction (`facts_of`)**: Parses ExeFS NSO binaries, symbol export/import tables, NPDM security flags, and RomFS headers or manifest snapshots [dm/games/profile_guess.py:3-86]().
2. **Heuristic Evaluation (`guess`)**: Translates extracted code markers, component signatures, and file system footprints into configuration keys written to provisional `game.tsv` profiles [dm/games/profile_guess.py:4]().

Title: Profile Guessing Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        GameFiles["Switch NSP / ExeFS / RomFS"]
    end

    subgraph "Code Entity Space"
        FactFunc["profile_guess.py:facts_of()"]
        SymFunc["nso_syms.py:dynsyms()"]
        GuessFunc["profile_guess.py:guess()"]
        TargetGameTsv["game.tsv"]
    end

    GameFiles --> FactFunc
    FactFunc --> SymFunc
    SymFunc --> GuessFunc
    GuessFunc --> TargetGameTsv
```
Sources: [dm/games/profile_guess.py:3-86](), [dm/tools/nso_syms.py:11-28]()

---

## Static Fact Extraction (`facts_of`)

The `facts_of(exefs, romfs)` function serves as the entry point for static analysis [dm/games/profile_guess.py:3-9](). It inspects code modules and assets to populate a dictionary of structural facts about the title [dm/games/profile_guess.py:3-86]().

### Module Inspection and Dynamic Symbols
Each module (`main`, `sdk`, `subsdk*`) is loaded via `nso.load()` [dm/games/profile_guess.py:48-52](). The extractor queries dynamic symbol tables (`dynsyms`) using helper functions defined in `dm/tools/nso_syms.py` to identify imports, exports, and component namespaces (`nn::`, `nvn`, `agl`, etc.) [dm/tools/nso_syms.py:11-57]().

Title: Fact Extraction and Symbol Analysis Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        LoadNSO["nso.load()"] --> ReadDynSyms["nso_syms.py:dynsyms()"]
        ReadDynSyms --> GetImports["Imports Set"]
        ReadDynSyms --> GetExports["Exports Set"]
        GetExports --> ClassifyArea["nso_syms.py:area()"]
    end
    ClassifyArea --> ComponentKind["Component Namespace"]
```
Sources: [dm/games/profile_guess.py:46-58](), [dm/tools/nso_syms.py:11-57]()

### NPDM and Platform Flags
- **System Resources**: `npdm(path)` parses `main.npdm` to extract the system resource size and program ID [dm/games/profile_guess.py:76-79](). A non-zero system resource size indicates virtual address memory requirements (e.g., Engage's 16 MB allocation) [dm/games/profile_guess.py:76]().
- **Instruction Width**: `aarch64(path)` checks the `Is64BitInstruction` flag in the NPDM header [dm/games/profile_guess.py:82-85](). If clear, the title targets 32-bit ARM (e.g., *Pikmin 3 Deluxe*), which cannot be executed natively on Apple Silicon [dm/games/profile_guess.py:82]().

Sources: [dm/games/profile_guess.py:76-85]()

### RomFS Scanning
`romfs_files(romfs)` processes either a pre-extracted RomFS manifest file (`nx_extract --manifest`) or iterates recursively through a live RomFS directory [dm/games/profile_guess.py:62-74](). It yields tuple structures containing relative paths, file sizes, and the first 32 bytes of headers [dm/games/profile_guess.py:62-73](). These headers are matched against known magic byte sequences (`MAGICS`) to identify embedded engines and compressed asset containers (e.g., UnityFS, Yaz0, zstd, BNSH, BNTX, Wwise pck) [dm/games/profile_guess.py:18-22]().

Sources: [dm/games/profile_guess.py:18-22](), [dm/games/profile_guess.py:62-74]()

---

## Heuristic Guessing Logic (`guess`)

The `guess(facts)` function applies rule-based heuristics to the extracted facts dictionary to produce configuration keys [dm/games/profile_guess.py:4]().

### Marker Detection
The scanner checks code symbols and section strings against known markers (`MARKERS`) such as `nvnBootstrapLoader`, `vkCreateInstance`, `global-metadata.dat`, `UnityEngine`, `Unreal`, `Havok`, and `Wwise` [dm/games/profile_guess.py:24-26](). These presence checks steer profile generation toward specific engine profiles:
- **Unity Identification**: The presence of `global-metadata.dat` or `UnityEngine` triggers Unity-specific memory layouts and zip-store extensions [dm/games/profile_guess.py:24-25]().
- **Graphics API**: The presence of `nvnBootstrapLoader` configures the NVN-on-Metal subsystem [dm/games/profile_guess.py:24]().

Sources: [dm/games/profile_guess.py:24-26]()

### Memory Layout Derivation
Memory requirements are deduced from NPDM system resources and module import signatures:
- **Application Pool (`app_pool`)**: Defaults to `0xCD500000` (the application pool of a 4 GB Switch, or 3285 MiB) [dm/games/profile_guess.py:30]().
- **Virtual Address Heaps**: Titles utilizing complex custom allocators or engines (such as Unreal Engine or Unity IL2CPP) receive appropriately scaled `mem_reserve`, `mem_alias`, and `mem_stack` bounds based on the presence of heap creation APIs and system resource sizes [dm/games/profile_guess.py:76-79](), [dm/tools/tests/test_profile_guess.py:121-135]().

Sources: [dm/games/profile_guess.py:30-32](), [dm/tools/tests/test_profile_guess.py:121-135]()

---

## Validation, Testing, and `--check`

To prevent regressions and ensure accuracy, `profile_guess.py` includes a comparison mode invoked via `profile_guess.py --check` [dm/games/profile_guess.py:10](). This command evaluates every hand-made profile stored in `dm/games/` against its extracted counterpart to highlight divergences between guessed and hand-tuned values [dm/games/profile_guess.py:10]().

Unit tests under `dm/tools/tests/test_profile_guess.py` validate specific heuristics:
- **Depth Signal Parsing**: `DepthSignal` tests verify that runtime log signals regarding near-plane settings (`depth mode near=0`) correctly update profile expectations without confusing host resets with game configuration calls [dm/tools/tests/test_profile_guess.py:14-46]().
- **GLSL Source Detection**: `GlslSources` tests validate language preambles against complete embedded GLSL shader sources [dm/tools/tests/test_profile_guess.py:83-100]().
- **NPDM 32/64-bit Flags**: `Npdm` tests ensure correct handling of 32-bit legacy titles and 64-bit address space flags [dm/tools/tests/test_profile_guess.py:102-119]().

Title: Validation and Regression Harness Workflow
```mermaid
graph TD
    subgraph "Code Entity Space"
        CheckCLI["profile_guess.py --check"] --> ScanProfiles["game.all_games()"]
        ScanProfiles --> RunFacts["profile_guess.py:facts_of()"]
        RunFacts --> CompareGuess["profile_guess.py:guess()"]
        CompareGuess --> AssertDiff["Assert against Hand-Made Profiles"]
    end
```
Sources: [dm/games/profile_guess.py:10](), [dm/games/game.py:87-93](), [dm/tools/tests/test_profile_guess.py:13-137]()

---

# Page: Case Studies: Notable Titles

# Case Studies: Notable Titles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100152000022000/README.md](dm/games/0100152000022000/README.md)
- [dm/games/01001F5010DFA000/README.md](dm/games/01001F5010DFA000/README.md)
- [dm/games/010038B015560000/README.md](dm/games/010038B015560000/README.md)
- [dm/games/010038B015560000/patches.py](dm/games/010038B015560000/patches.py)
- [dm/games/01004AB00A260000/patches.py](dm/games/01004AB00A260000/patches.py)
- [dm/games/010051701FB46000/README.md](dm/games/010051701FB46000/README.md)
- [dm/games/01006A800016E000/README.md](dm/games/01006A800016E000/README.md)
- [dm/games/01006BB00C6F0000/README.md](dm/games/01006BB00C6F0000/README.md)
- [dm/games/01006BB00C6F0000/patches.py](dm/games/01006BB00C6F0000/patches.py)
- [dm/games/01006C300E9F0000/README.md](dm/games/01006C300E9F0000/README.md)
- [dm/games/01007EF00011E000/README.md](dm/games/01007EF00011E000/README.md)
- [dm/games/010099C022B96000/README.md](dm/games/010099C022B96000/README.md)
- [dm/games/01009D901BC56000/README.md](dm/games/01009D901BC56000/README.md)
- [dm/games/0100B7C00933A000/README.md](dm/games/0100B7C00933A000/README.md)
- [dm/games/0100B7C00933A000/game.tsv](dm/games/0100B7C00933A000/game.tsv)
- [dm/games/0100F2C0115B6000/README.md](dm/games/0100F2C0115B6000/README.md)
- [dm/games/0100FD8022DAA000/README.md](dm/games/0100FD8022DAA000/README.md)
- [dm/games/04007EF01F8AE000/README.md](dm/games/04007EF01F8AE000/README.md)
- [dm/games/04007EF01F8AE000/game.tsv](dm/games/04007EF01F8AE000/game.tsv)
- [dm/games/0400C3F00006E000/README.md](dm/games/0400C3F00006E000/README.md)
- [dm/gfx/tests/t_missing_src1.m](dm/gfx/tests/t_missing_src1.m)
- [dm/tools/check_thread_cuts.py](dm/tools/check_thread_cuts.py)
- [dm/tools/tests/test_ue_fixed_rate.py](dm/tools/tests/test_ue_fixed_rate.py)
- [dm/tools/ue_fixed_rate.py](dm/tools/ue_fixed_rate.py)

</details>



## Purpose and Scope
This section presents walkthroughs of per-title configurations, binary patches, frame-pacing implementations, memory layouts, and shader workarounds for complex Nintendo Switch and Switch 2 titles running natively under `nxnative`. Because games utilize distinct engines (`sead`, `agl`, Unreal Engine 3/4/5, NERD Hagi, custom C++ frameworks) and custom memory managers, the host relies on data-driven game profiles (`dm/games/<id>/game.tsv`), build-specific rewriter patches (`patches.py`), and SDK-wide heuristics (`dm/tools/sdk_patches.py`) to bridge Horizon OS services to Apple Silicon [dm/games/01007EF00011E000/README.md](), [dm/games/0100F2C0115B6000/README.md](), [dm/games/0400C3F00006E000/README.md](), [dm/games/01006A800016E000/README.md]().

Sources: [dm/games/01007EF00011E000/README.md](), [dm/games/0100F2C0115B6000/README.md](), [dm/games/0400C3F00006E000/README.md](), [dm/games/01006A800016E000/README.md]()

---

## 1. Zelda Series: Breath of the Wild and Tears of the Kingdom

The Nintendo EPD engine implementation spanning *The Legend of Zelda: Breath of the Wild* (`01007EF00011E000`) and *Tears of the Kingdom* (`0100F2C0115B6000`) utilizes NintendoWare components (`sead`, `agl`, `gsys`, `ksys`) built on top of NVN. These titles demand sophisticated frame stepping, custom heap partition sizing, and mitigation for aggressive virtual address consumption [dm/games/01007EF00011E000/README.md](), [dm/games/0100F2C0115B6000/README.md]().

### Frame Pacing and VFR Interception
Both titles use a dynamic present interval managed by `ksys::VFR` and `sead::GameFrameworkNx` main loops to scale simulation delta time alongside display vsyncs [dm/games/01007EF00011E000/README.md](). 
* **The Frame Step (`FRAME_STEP`)**: Intercepts `setWaitVsyncInterval` (`main+0x11269b8` in BotW, `main+0x2db174` in TotK) to enforce a host-controlled frame target (e.g., 60 fps instead of the hardware default of 30 fps) in whole vsync steps (`hle_nvn.c` `fstep_tick`, `nvn_fstep.h`) [dm/games/01007EF00011E000/README.md](), [dm/games/0100F2C0115B6000/README.md]().
* **Interval Floor and GPU Paths**: Rewriter cuts in `patches.py` lower the candidate floor of the framework's dynamic interval controller from 2 to 1 and route timing calculations through GPU-time evaluation paths [dm/games/01007EF00011E000/README.md]().
* **Render Scale Control**: `DM_RENDER_SCALE` multiplies the size of 3D views directly in the view size function (`main+0xd5c24` in TotK) while leaving UI elements crisp at native resolution [dm/games/0100F2C0115B6000/README.md]().

### Memory Constraints and Node Area Reductions
Tears of the Kingdom and Breath of the Wild initialize large virtual address heaps (`SetHeapSize`). On Apple Silicon, virtual address reservation bounds differ from the Switch's 64 GB alias region.
* **Node Area Shrinkage**: Nintendo SDK builds allocate an internal metadata node area (defaulting to 1 GB) at the start of the address region manager (`AddressRegionManager`) [dm/tools/sdk_patches.py]()]. This leaves insufficient contiguous space for large heap allocations under iOS virtual memory limits. SDK-wide patches (`sdk_patches.py`) rewrite the constructor limit and registered length from `0x3fe00000` (1 GB) down to `0x3e00000` (62 MB) [dm/games/0100F2C0115B6000/README.md](), [dm/tools/sdk_patches.py]()].
* **Layout Sizing**: BOTW requires a 4 GB guest layout (`mem_reserve 0x100000000`), whereas TOTK requires a 5 GB layout (`mem_reserve 0x140000000`, `mem_alias 0x98000000`, `app_pool 0xCD500000`) to accommodate heavier resource streaming and avoid the resource heap exhaustion that triggers in-game blood moon memory panic checks (`MSF`) [dm/games/01007EF00011E000/README.md](), [dm/games/0100F2C0115B6000/README.md]().

```mermaid
graph TD
    A["NSP/NCA Extraction"] --> B["patch_nso.py (FRAME_STEP & CUTS)"]
    B --> C["hle_svc.c (Memory Sizing & App Pool)"]
    C --> D["hle_nvn.c (fstep_tick & nvn_fstep.h)"]
    D --> E["CAMetalLayer Presentation"]
    
    subgraph "SDK Level Patches"
    F["sdk_patches.py"] --> G["AddressRegionManager (1GB -> 62MB)"]
    end
    
    G --> C

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Sources: [dm/games/01007EF00011E000/README.md](), [dm/games/0100F2C0115B6000/README.md](), [dm/tools/sdk_patches.py]()*

---

## 2. Super Smash Bros. Ultimate: Runtime NRO Loading and Engine Regions

*Super Smash Bros. Ultimate* (`01006A800016E000`) runs on Bandai Namco and Sora's engine (`app`, `lib`, `phx`, `nu`) using SDK 8.2.1 [dm/games/01006A800016E000/README.md](). 

### Memory Region Cuts (`MATCH_CUTS`)
The engine's allocator (`nu::VirtualAllocHook`) attempts to reserve 62 GB via `nn::os::AllocateAddressRegion(0xf80000000)` during static initialization (`main+0x37c9a20`) [dm/games/01006A800016E000/README.md](). 
* **Rewriter Interception**: `patches.py` applies 11 instruction cuts across the constructor and region-end bound check functions (`MATCH_CUTS`) to scale the engine region down to 4 GB, matching the host's 4.375 GB alias region (`mem_alias 0x118000000`) [dm/games/01006A800016E000/README.md]().
* **SDK 8 Node Alignment**: SDK-wide rules in `sdk_patches.py` align regions of 4 MB and greater to 2 MB boundaries, preventing the node pool from overrunning valid memory spaces [dm/games/01006A800016E000/README.md]().

### Dynamic Fighter Code Collection (`lua2cpp`)
The game imports 1,045 global `lua2cpp::create_agent_*` functions bound to stubs at boot. Fighter, item, and common scripts exist as 98 separate NRO modules inside `data.arc` (`prebuilt:/nro/release/lua2cpp_<name>.nro`), registered via `.nrr` files [dm/games/01006A800016E000/README.md]().
* **Extraction and Packaging**: `dm/tools/nro_collect.py` extracts these modules at pack time. `gen_embed.py` embeds them into distinct Mach-O sections (`__dm_nro_x0`, `__DM_NRO_W`, `__dm_nro_x1`, and `__dm_nro_tab`), linking `main`'s stubs to dynamically loaded code as fighters spawn in matches [dm/games/01006A800016E000/README.md]().

```mermaid
graph TD
    A["data.arc NRR Registration"] --> B["dm/tools/nro_collect.py"]
    B --> C["patch_nso.py (NSO Rewriting)"]
    C --> D["gen_embed.py (Mach-O Sections)"]
    D --> E["loader.c (Runtime NRO Loading & Binding)"]
    E --> F["main (lua2cpp_create_agent Stubs)"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Sources: [dm/games/01006A800016E000/README.md](), [dm/tools/nro_collect.py]()*

---

## 3. Mario Kart 8 Deluxe: Mii Services and Add-on Content Sizing

*Mario Kart 8 Deluxe* (`0100152000022000`) utilizes Nintendo's `sead`/`agl` engine on SDK 4.4.0 [dm/games/0100152000022000/README.md]().

### Mii Database and MiiModel Stand-ins
Because Horizon firmware system archives cannot be shipped, the host provides standalone stubs in `hle_mii.c` and `hle_fs.c`:
* **Mii Database (`nn::mii::Database`)**: Initialized with default console profiles to satisfy `CharInfoAccessor` checks during boot-time racer generation (`main+0x8f15b0`) [dm/games/0100152000022000/README.md]().
* **MiiResource Stand-in**: When the game mounts system data `0100000000000802` (`MiiModel`) via `MountSystemData`, `hle_fs.c` serves a synthetic archive containing zeroed zlib blocks and placeholder headers, allowing Mii head models to initialize safely without aborting on missing texture structures [dm/games/0100152000022000/README.md]().

### Add-on Content Cache Sizing (`AocHeap`)
Decryption of add-on content via `crypto::detail::CbcModeAes128Helper::DecryptBlocks` requires adequate working memory [dm/games/0100152000022000/README.md]().
* **RomFS Working Size**: `romfs_work_size` in `hle_fs.c` calculates required cache space from directory hash tables and file entries rather than returning a flat minimum, preventing buffer overflows during `QueryMountAddOnContentCacheSize` [dm/games/0100152000022000/README.md]().
* **Save Splitting**: Games mounting both `CommonSave` and `UserSave` (such as MK8D) maintain separate transaction directories (`<DM_SAVE>_device`) to prevent shared-directory overwrites [dm/games/0100152000022000/README.md]().

```mermaid
graph TD
    A["MK8D Startup"] --> B["hle_fs.c (MountSystemData MiiResource)"]
    B --> C["hle_mii.c (Default Mii Database & Stand-in)"]
    C --> D["hle_fs.c (romfs_work_size AocHeap Calculation)"]
    D --> E["hle_fs.c (UserSave & Device Save Separation)"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Sources: [dm/games/0100152000022000/README.md]()*

---

## 4. Super Mario Galaxy 1 & 2: NERD Hagi Vulkan Layer

*Super Mario Galaxy* (`010099C022B96000`) and *Galaxy 2* (`0100FD8022DAA000`) execute via NERD's Hagi layer, where PowerPC code is statically recompiled into `main` (`Cpu Jit false`, `Statifier true`) and GX graphics commands are translated to Vulkan at runtime [dm/games/010099C022B96000/README.md](), [dm/games/0100FD8022DAA000/README.md]().

### Vulkan Translation and Shader Capture
* **SPIR-V Generation**: Hagi generates thousands of SPIR-V modules at boot from pipeline databases (`pipelineDB.pip`) [dm/games/010099C022B96000/README.md]().
* **`vk_capture.tsv`**: The NSP build script uses profile-driven key lists to capture generated SPIR-V binaries via `hle_vk.m`, which `vk_shaders.py` then translates into Metal-compatible pipelines [dm/games/010099C022B96000/README.md](), [dm/games/0100FD8022DAA000/README.md]().
* **Precision Fixes**: `vk_shaders.py` and `dmsh_build.py` emit `precise::` qualifier functions for instructions like `FMin`/`FMax`/`FClamp` to prevent NaN propagation from uninitialized lighting vectors (e.g., character half-face lighting artifacts) [dm/games/0100FD8022DAA000/README.md]().

```mermaid
graph TD
    A["Hagi Emulated PowerPC (`main`)"] --> B["hle_vk.m (Vulkan Layer & vkCmd*)"]
    B --> C["vk_capture.tsv (SPIR-V Capture)"]
    C --> D["vk_shaders.py (Translator & precise:: Functions)"]
    D --> E["nvn_mtl.m (Metal Execution Backend)"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Sources: [dm/games/010099C022B96000/README.md](), [dm/games/0100FD8022DAA000/README.md]()*

---

## 5. Summary of Notable Title Workarounds

| Title / Engine | Primary Challenge | Root Cause | Host / Rewriter Mitigation |
|---|---|---|---|
| **Tears of the Kingdom** (Nintendo EPD) | High memory usage and resource heap exhaustion | 1 GB default SDK node area exhausts alias space | Node area cut to 62 MB (`sdk_patches.py`), 5 GB layout (`game.tsv`) [dm/games/0100F2C0115B6000/README.md]() |
| **Super Smash Bros. Ultimate** (Sora) | Static initializer aborts & missing fighter code | 62 GB virtual address space request; external `lua2cpp` NROs | `MATCH_CUTS` rewriter patches, `nro_collect.py` embedding [dm/games/01006A800016E000/README.md]() |
| **Mario Kart 8 Deluxe** (Nintendo) | Mii crash and AOC decryption buffer failures | Missing firmware system archives and small work buffers | Mii database/stand-ins (`hle_mii.c`), dynamic `romfs_work_size` [dm/games/0100152000022000/README.md]() |
| **Super Mario Galaxy 2** (NERD Hagi) | Storybook vertical squeeze & display drift | Incorrect crop handling and independent vsync clocks | Layer crop shape fixing (`hle_vi.c`), unified tick synchronization (`hle_vk.m`) [dm/games/0100FD8022DAA000/README.md]() |

Sources: [dm/games/0100F2C0115B6000/README.md](), [dm/games/01006A800016E000/README.md](), [dm/games/0100152000022000/README.md](), [dm/games/0100FD8022DAA000/README.md]()

---

# Page: Platform Frontends and Packaging

# Platform Frontends and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01008CF01BAAC000/README.md](dm/games/01008CF01BAAC000/README.md)
- [dm/games/settings.py](dm/games/settings.py)
- [dm/games/settings.tsv](dm/games/settings.tsv)
- [dm/host/front.h](dm/host/front.h)
- [dm/ios/Sources/DmGamepad.m](dm/ios/Sources/DmGamepad.m)
- [dm/ios/Sources/Launcher.swift](dm/ios/Sources/Launcher.swift)
- [dm/ios/Sources/LauncherSettings.swift](dm/ios/Sources/LauncherSettings.swift)
- [dm/ios/Sources/front_ios.m](dm/ios/Sources/front_ios.m)
- [dm/ios/Sources/main.m](dm/ios/Sources/main.m)
- [dm/ios/project.yml](dm/ios/project.yml)
- [dm/ios/tests/launcher_storage_check.swift](dm/ios/tests/launcher_storage_check.swift)
- [dm/ios/tests/test_pack_ipa.py](dm/ios/tests/test_pack_ipa.py)
- [dm/ios/tests/test_profile_pack.py](dm/ios/tests/test_profile_pack.py)
- [dm/ios/tools/build_ipa.sh](dm/ios/tools/build_ipa.sh)
- [dm/ios/tools/pack_ipa.py](dm/ios/tools/pack_ipa.py)
- [dm/mac/launcher.c](dm/mac/launcher.c)
- [dm/mac/pack_app.py](dm/mac/pack_app.py)
- [dm/tools/tests/test_launcher_settings.py](dm/tools/tests/test_launcher_settings.py)
- [dm/tools/tests/test_nsp_mac_app.py](dm/tools/tests/test_nsp_mac_app.py)
- [dm/tools/tests/test_nsp_progress.py](dm/tools/tests/test_nsp_progress.py)
- [docs/frontends.md](docs/frontends.md)
- [docs/settings.md](docs/settings.md)

</details>



The platform frontends and packaging layer bridges the host runtime environment with Apple Silicon target platforms (macOS and iOS). It handles native window creation, UI event routing, Metal layer presentation, resource embedding, settings compilation, and automated packaging of Nintendo Switch titles into standalone executable bundles, Mac application apps, and unsigned iOS IPAs (`.ipa`). 

For complete technical details, see the respective child pages:
- [iOS App and Frontend](#6.1)
- [macOS Frontend and Host Entry](#6.2)
- [IPA Build Pipeline](#6.3)
- [Launchers and User Settings](#6.4)

```mermaid
graph TD
    NSP[""NSP Container / RomFS""] -->|"scripts/build_ipa_from_nsp.py"| Extr[""nx_extract & patch_nso.py""]
    Extr -->|"build_ipa.sh"| Pack[""Asset & Shader Assembly""]
    Pack -->|"project.yml"| XCG[""XcodeGen Configuration""]
    XCG --> IOSApp[""DmIOS.app Bundle""]
    IOSApp -->|"front_ios.m / DmGamepad.m"| iOSMetal[""iOS Metal 4 Pipeline""]
    MacEntry[""macOS Host Main Entry""] -->|"front_mac.m"| MacLayer[""CAMetalLayer Window & Input""]
    Settings[""settings.tsv""] -->|"settings.py"| LauncherJson[""launcher.json""]
    LauncherJson --> IOSApp
    LauncherJson --> MacApp[""pack_app.py / launcher.c""]
```
Sources: `dm/ios/tools/build_ipa.sh:1-77` [dm/ios/tools/build_ipa.sh](), `scripts/build_ipa_from_nsp.py:1-10`, `dm/ios/project.yml:1-69` [dm/ios/project.yml](), `dm/mac/pack_app.py:1-15` [dm/mac/pack_app.py](), `dm/games/settings.tsv:1-16` [dm/games/settings.tsv]().

---

## 6.1. iOS App and Frontend

The iOS frontend compiles the rewritten guest modules, host runtime, and game assets into a native application package (`DmIOS.app`). Entry point wiring (`main.m`), lifecycle management (`front_ios.m`), game controller input mapping (`DmGamepad.m`), and Metal rendering integration are managed under `dm/ios/Sources/` [dm/ios/Sources/front_ios.m:1-10](), [dm/ios/Sources/main.m:1-5](), [dm/ios/Sources/DmGamepad.m:1-16](). 

The build infrastructure relies on `project.yml` [dm/ios/project.yml:1-68]() processed via `xcodegen`, embedding rewriter output via `gen_embed.S` and compiling required host C sources linked through `gen_build.py`. On-device logging and file sharing are exposed via application property list configurations (`UIFileSharingEnabled`, `log.txt`) [dm/ios/project.yml:27-42]() to facilitate debugging on physical Apple Silicon devices.

For details, see [iOS App and Frontend](#6.1).
Sources: `dm/ios/project.yml:1-69` [dm/ios/project.yml](), `dm/ios/tools/build_ipa.sh:30-77` [dm/ios/tools/build_ipa.sh](), `dm/ios/Sources/front_ios.m:1-62` [dm/ios/Sources/front_ios.m](), `dm/ios/Sources/main.m:1-5` [dm/ios/Sources/main.m](), `dm/ios/Sources/DmGamepad.m:1-16` [dm/ios/Sources/DmGamepad.m]().

---

## 6.2. macOS Frontend and Host Entry

The macOS frontend provides an interactive desktop host environment. When invoked with windowing enabled (`DM_WINDOW=1`), `front_mac.m` instantiates an AppKit window hosting a `CAMetalLayer` and maps keyboard/mouse events to Nintendo Switch controller inputs (`dm_input_set`) [dm/host/front_mac.m:4-32](). 

The `front.h` abstraction layer defines standard callbacks for window dimensions, touch interaction, lifecycle focus changes (`dm_focus_set`), and audio/graphics suspension [dm/host/front.h:1-20](). The guest execution runs on a dedicated high-stack thread while the main application thread services AppKit loops [dm/host/front_mac.m:1-4, 100-102](). Memory usage and footprint reporting are coordinated during host startup.

For details, see [macOS Frontend and Host Entry](#6.2).
Sources: `dm/host/front_mac.m:1-102` [dm/host/front_mac.m](), `dm/host/front.h:1-20` [dm/host/front.h]().

---

## 6.3. IPA Build Pipeline

The packaging pipeline automates the transformation of raw Nintendo Switch NSP packages into deployable iOS IPAs. Orchestrated by `scripts/build_ipa_from_nsp.py` and finalized via `dm/ios/tools/build_ipa.sh`, the staged pipeline executes:
1. Extraction of NSP/NCA contents using `nx_extract` [scripts/build_ipa_from_nsp.py:84-92]().
2. Static survey generation and module code rewriting via `patch_nso.py` [scripts/build_ipa_from_nsp.py:2-3]().
3. Shader container parsing, cross-compilation to Metal Shading Language (MSL), and metallib archiving [dm/ios/tools/build_ipa.sh:26-27]().
4. Metadata extraction from `control.nacp` (using `nacp.py`) for display names and application categories, alongside automated asset catalog generation for app icons [dm/ios/tools/build_ipa.sh:21-54](), `nacp.py:1-29` [dm/tools/nacp.py]().
5. Inclusion of RomFS, optional add-on content (AOC), and optimized ZIP compression layout (`out.ipa`) [dm/ios/tools/build_ipa.sh:66-77]().

For details, see [IPA Build Pipeline](#6.3).
Sources: `dm/ios/tools/build_ipa.sh:1-77` [dm/ios/tools/build_ipa.sh](), `scripts/build_ipa_from_nsp.py:1-106` [scripts/build_ipa_from_nsp.py](), `dm/tools/nacp.py:1-29` [dm/tools/nacp.py]().

---

## 6.4. Launchers and User Settings

The launchers and user settings subsystem coordinates player configuration preferences and environment overrides before the guest runtime initializes. Driven by `dm/games/settings.tsv`, the schema compiler (`dm/games/settings.py`) translates game-specific configuration rules and tested defaults into `launcher.json`, which is bundled into iOS and macOS application packages (`dm/ios/tools/build_ipa.sh:14-16` [dm/ios/tools/build_ipa.sh](), `dm/mac/pack_app.py:2-7` [dm/mac/pack_app.py]()). 

SwiftUI-based components (`Launcher.swift`, `LauncherSettings.swift`) render the native user configuration screen, managing toggle states, performance sliders, language selection, and iCloud Drive cloud save synchronization (`CloudSavesSection`) [docs/settings.md:1-12](), [dm/games/settings.tsv:1-16](). Environment files (`env.txt`) and preference domains allow runtime overrides and persistence across app launches [docs/frontends.md:1-25]().

For details, see [Launchers and User Settings](#6.4).
Sources: `dm/games/settings.tsv:1-16` [dm/games/settings.tsv](), `docs/settings.md:1-12` [docs/settings.md](), `docs/frontends.md:1-25` [docs/frontends.md](), `dm/ios/tools/build_ipa.sh:14-16` [dm/ios/tools/build_ipa.sh](), `dm/mac/pack_app.py:2-7` [dm/mac/pack_app.py]().

---

# Page: iOS App and Frontend

# iOS App and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01008CF01BAAC000/README.md](dm/games/01008CF01BAAC000/README.md)
- [dm/ios/Sources/DmGamepad.m](dm/ios/Sources/DmGamepad.m)
- [dm/ios/Sources/front_ios.m](dm/ios/Sources/front_ios.m)
- [dm/ios/Sources/main.m](dm/ios/Sources/main.m)
- [dm/ios/project.yml](dm/ios/project.yml)
- [dm/ios/tests/test_pack_ipa.py](dm/ios/tests/test_pack_ipa.py)
- [dm/ios/tests/test_profile_pack.py](dm/ios/tests/test_profile_pack.py)
- [dm/ios/tests/test_xcode_workflow.py](dm/ios/tests/test_xcode_workflow.py)
- [dm/ios/tools/build_ipa.sh](dm/ios/tools/build_ipa.sh)
- [dm/ios/tools/pack_ipa.py](dm/ios/tools/pack_ipa.py)

</details>



## Purpose and Scope
This section covers the iOS application packaging, runtime front-end orchestration in `dm/ios/Sources/front_ios.m`, virtual gamepad integration in `dm/ios/Sources/DmGamepad.m`, environment bootstrapping in `dm/ios/Sources/main.m`, Xcode project generation via `project.yml` and `xcodegen`, resource staging, thermal/audio session handling, and build scripting via `dm/ios/tools/build_ipa.sh` and `dm/ios/tools/pack_ipa.py` for running native Nintendo Switch titles on Apple Silicon iOS devices.

---

## App Entry and Environment Bootstrapping (`main.m`)
The iOS app entry point initializes storage mounts, environment variables, diagnostic logging, and spawns the host execution environment on a dedicated thread before `UIApplicationMain` takes over.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["App Startup Sequence"]
      B["RomFS Image Verification"]
      C["Add-on Content Discovery"]
    end
    subgraph "Code Entity Space"
      A --> D["main(int argc, char **argv) [dm/ios/Sources/main.m:1-22]()"]
      D --> E["romfs_locate() [dm/ios/Sources/main.m:56-84]()"]
      E --> F["romfs_image_complete() [dm/ios/Sources/main.m:29-36]()"]
      E --> G["romfs_identity_accepts() [dm/ios/Sources/main.m:38-43]()"]
      D --> H["aoc_locate() [dm/ios/Sources/main.m:88-99]()"]
    end
```
*Sources: [dm/ios/Sources/main.m:1-101]()*

### Key Bootstrapper Functions
- **`romfs_locate()`**: Scans `Documents/` for completed `romfs.img` files or falls back to bundled resources and directory check markers using `romfs_image_complete()` and `romfs_identity_accepts()` [dm/ios/Sources/main.m:29-84]().
- **`aoc_locate()`**: Resolves add-on content (DLC) directories from `Documents/aoc` or application resources, setting the `DM_AOC_DIR` environment variable [dm/ios/Sources/main.m:88-99]().
- **Device & Build Checks**: Verifies host support through `front_ios_device_check()` and records initialization warnings via `front_ios_boot_message()` [dm/ios/Sources/front_ios.m:22-25]().

Sources: [dm/ios/Sources/main.m:1-101](), [dm/ios/Sources/front_ios.m:22-25]()

---

## Frontend Window Management and UI (`front_ios.m`)
The iOS front-end implements `front.h` using UIKit and Metal, establishing a window container that hosts a 16:9 letterboxed Metal view alongside an overlay virtual gamepad.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Metal Game View"]
      B["Root View Controller"]
    end
    subgraph "Code Entity Space"
      A --> C["DmGameView [dm/ios/Sources/front_ios.m:35-62]()"]
      C --> D["layerClass() [dm/ios/Sources/front_ios.m:39]()"]
      C --> E["layoutSubviews() [dm/ios/Sources/front_ios.m:53-61]()"]
      B --> F["DmRootVC [dm/ios/Sources/front_ios.m:81-100]()"]
      F --> G["loadView() [dm/ios/Sources/front_ios.m:101]()"]
      F --> H["viewDidLoad() [dm/ios/Sources/front_ios.m:108-133]()"]
    end
```
*Sources: [dm/ios/Sources/front_ios.m:35-133]()*

- **`DmGameView`**: A custom `UIView` subclass returning `CAMetalLayer.class` as its layer class. Configures the default Metal device, pixel format (`MTLPixelFormatBGRA8Unorm`), and content scales [dm/ios/Sources/front_ios.m:35-51]().
- **Layout & Subviews (`layoutSubviews`)**: Dynamically scales the `CAMetalLayer` drawable size based on screen native scale and optional maximum pixel widths [dm/ios/Sources/front_ios.m:53-61]().
- **`DmRootVC`**: Manages root view controller orchestration, game view attachments, hinge interactions on foldable/dual-screen devices, power and audio observation setups, and external display delegation for connected TVs [dm/ios/Sources/front_ios.m:81-133]().

Sources: [dm/ios/Sources/front_ios.m:35-133]()

---

## Virtual Gamepad and Motion Inputs (`DmGamepad.m`)
The virtual gamepad overlays Nintendo-style button positions and integrates physical controllers via `GameController`, forwarding inputs to the host runtime.

- **Layout Modes**: Supports multiple virtual layouts (such as simplified 2D and full 3D Pro Controller style) alongside touch screen forwarding when running in handheld mode [dm/ios/Sources/DmGamepad.m:1-14]().
- **Input Publishing (`publish`)**: Synchronizes touch inputs, button states, and stick deflections under mutex protection via `dm_input_set()` [dm/ios/Sources/DmGamepad.m:39-46]().
- **Device Motion & Shaking**: Utilizes `CMMotionManager` to monitor device acceleration for shake gestures (`DM_BTN_SHAKE`) and fuses phone orientation sensors to drive player one's six-axis motion sensor [dm/ios/Sources/DmGamepad.m:48-80]().

Sources: [dm/ios/Sources/DmGamepad.m:1-80]()

---

## Build Pipeline, Packaging, and Xcode Integration (`build_ipa.sh`, `project.yml`, `pack_ipa.py`)
The build pipeline packages rewritten binaries, configuration profiles, shaders, and game assets into deployable applications or unsigned IPAs.

```mermaid
graph TD
    subgraph "Build Pipeline Space"
      A["build_ipa.sh [dm/ios/tools/build_ipa.sh:1-24]()"] --> B["game.py dir GAME [dm/ios/tools/build_ipa.sh:28-29]()"]
      B --> C["xcodegen (project.yml) [dm/ios/project.yml:1-99]()"]
      C --> D["stage_resources.sh [dm/ios/project.yml:25-28]()"]
      D --> E["pack_ipa.py [dm/ios/tools/pack_ipa.py:1-15]()"]
    end
```
*Sources: [dm/ios/tools/build_ipa.sh:1-24](), [dm/ios/project.yml:1-99](), [dm/ios/tools/pack_ipa.py:1-15]()*

### Packaging Configurations
- **`build_ipa.sh`**: Validates game profiles, inspects metadata from control NACP files (`control.nacp`), resolves graphics backends (`nvn`, `vulkan`, `gl`), and prepares Xcode projects when invoked with `--prepare-xcode` [dm/ios/tools/build_ipa.sh:1-45]().
- **`project.yml`**: Defines the `DmIOS` Xcode project structure via `xcodegen`, setting deployment targets to iOS 26.0 (for Metal 4 command queues), bundle identifiers, embedded assets, link flags, and post-build resource staging scripts (`stage_resources.sh`) [dm/ios/project.yml:1-89]().
- **`pack_ipa.py`**: Packs zip archives directly from source folders with APFS clone support, multi-threaded deflation, and specialized shader library packaging [dm/ios/tools/pack_ipa.py:1-17]().

Sources: [dm/ios/tools/build_ipa.sh:1-61](), [dm/ios/project.yml:1-99](), [dm/ios/tools/pack_ipa.py:1-17]()

---

## Testing and Verification (`test_xcode_workflow.py`, `test_pack_ipa.py`)
Automated test suites validate workflow configuration, provisional profile handling, and graphics pipeline target mapping.

- **`XcodePipelineTests`**: Exercises preparation pipelines across `nvn`, `vulkan`, and `gl` backends, verifying environment variable injection (`DM_LANG`, `DM_SHOW_FPS`, `GFXAPI`, `DM_BUNDLE_ID`), argument generation, and warnings [dm/ios/tests/test_xcode_workflow.py:25-112]().
- **`PackIpa`**: Tests repeated IPA packaging consistency, clone operations, compressed fallback copies, and shader file staging modes [dm/ios/tests/test_pack_ipa.py:25-131]().

Sources: [dm/ios/tests/test_xcode_workflow.py:1-122](), [dm/ios/tests/test_pack_ipa.py:1-131]()

---

# Page: macOS Frontend and Host Entry

# macOS Frontend and Host Entry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/settings.py](dm/games/settings.py)
- [dm/games/settings.tsv](dm/games/settings.tsv)
- [dm/host/ctrl_prompt.h](dm/host/ctrl_prompt.h)
- [dm/host/front.h](dm/host/front.h)
- [dm/host/home_quit_mac.h](dm/host/home_quit_mac.h)
- [dm/host/tests/t_ctrl_prompt.c](dm/host/tests/t_ctrl_prompt.c)
- [dm/host/tests/t_home_quit_mac.m](dm/host/tests/t_home_quit_mac.m)
- [dm/ios/Sources/Launcher.swift](dm/ios/Sources/Launcher.swift)
- [dm/ios/Sources/LauncherSettings.swift](dm/ios/Sources/LauncherSettings.swift)
- [dm/ios/tests/launcher_storage_check.swift](dm/ios/tests/launcher_storage_check.swift)
- [dm/mac/launcher.c](dm/mac/launcher.c)
- [dm/mac/pack_app.py](dm/mac/pack_app.py)
- [dm/tools/tests/test_launcher_settings.py](dm/tools/tests/test_launcher_settings.py)
- [dm/tools/tests/test_nsp_mac.py](dm/tools/tests/test_nsp_mac.py)
- [dm/tools/tests/test_nsp_mac_app.py](dm/tools/tests/test_nsp_mac_app.py)
- [dm/tools/tests/test_nsp_progress.py](dm/tools/tests/test_nsp_progress.py)
- [dm/tools/tests/test_tree_tar.py](dm/tools/tests/test_tree_tar.py)
- [dm/tools/tree_tar.py](dm/tools/tree_tar.py)
- [docs/frontends.md](docs/frontends.md)
- [docs/settings.md](docs/settings.md)

</details>



## Purpose and Scope

This page details the macOS frontend implementation, window management, AppKit integration, the host boot and initialization path, frontend abstractions (`front.h`), memory footprint reporting, the macOS cheats panel, and the Mac app packaging pipeline (`dm/mac/launcher.c` and `dm/mac/pack_app.py`). The core components covered include `dm/host/front_mac.m` for AppKit window and `CAMetalLayer` lifecycle management, `dm/host/main.c` for the host boot sequence and SDK initialization, and the Mac application packaging workflow.

Sources: [dm/host/front_mac.m:1-130](), [dm/host/main.c:1-98](), [dm/host/front.h:1-69]()

---

## Host Boot Path and Initialization (`main.c`)

The host entry point located in `dm/host/main.c` manages process bootstrap, timeline synchronization, flag configurations, module loading, and the guest thread initialization sequence.

### Boot Sequence and Timeline Synchronization

The host bootstrap begins in `host_preload` [dm/host/main.c:63-98](), which records the process creation timestamp via `proc_start_mono_ns()` [dm/host/main.c:49-55]() using `sysctl` (`KERN_PROC_PID`) to anchor the monotonic time base. It parses arguments, configures time zones (`DM_FIXED_TIME` [dm/host/main.c:70]()), installs crash handlers [dm/host/main.c:71](), and loads requested NSO modules.

```mermaid
title "Host Boot Data Flow"
graph TD
    A["main(int argc, char** argv)"] --> B["host_preload(int argc, char** argv)"]
    B --> C["proc_start_mono_ns()"]
    B --> D["flags_init()"]
    B --> E["load_modules()"]
    B --> F["probe_install() & ticks_install()"]
    E --> G["guest_main()"]
    G --> H["guest_thread_init()"]
    H --> I["nnosInitialize()"]
    I --> J["nninitStartup()"]
    J --> K["run_module_inits()"]
    K --> L["nnMain()"]
    
    classDef default font-family:monospace;
```
Sources: [dm/host/main.c:40-98]()

### SDK Initialization Order

Once the guest thread starts in `guest_main()` [dm/host/main.c:16-38](), the runtime mirrors the real initialization order of `nn::init::Start` from the Nintendo SDK:
1. `_init_libc0` [dm/host/main.c:23]()
2. `nnosInitialize` (passing main thread handle `hmain`) [dm/host/main.c:24]()
3. `_init_libc1` (`__nnmusl_init_locks` initialization) [dm/host/main.c:25]()
4. `nninitInitializeSdkModule` [dm/host/main.c:26]()
5. `nninitStartup` [dm/host/main.c:27]()
6. `_init_libc2` [dm/host/main.c:28]()
7. `run_module_inits()` (executing each module's `DT_INIT` global constructors) [dm/host/main.c:30]()
8. `SetHostArgc` / `SetHostArgv` [dm/host/main.c:32-33]()
9. `nnMain()` [dm/host/main.c:36]()

Sources: [dm/host/main.c:16-38]()

---

## Frontend Abstraction (`front.h`) and Window Management (`front_mac.m`)

The frontend abstraction layer (`front.h`) defines standard entry points shared across macOS and iOS targets [dm/host/front.h:1-69](). The macOS frontend (`dm/host/front_mac.m`) manages the host application window, Metal rendering layer, input translation, and window lifecycle notifications when `DM_WINDOW=1` is specified. When `DM_WINDOW` is absent, the guest runs directly on the calling thread without a window (suitable for windowless tests) [dm/host/main.c:1-2(), dm/host/front_mac.m:58-59]().

### Window Creation and CAMetalLayer Setup

When initialized, the frontend configures an `@autoreleasepool`, initializes `NSApplication` with an activation policy of `NSApplicationActivationPolicyRegular`, and constructs an `NSWindow` with content rectangles [dm/host/front_mac.m:58-76](). It provisions a `CAMetalLayer` backed by the system default Metal device (`MTLCreateSystemDefaultDevice()`), setting the pixel format to `MTLPixelFormatBGRA8Unorm` and content scaling based on the window backing scale factor.

```mermaid
title "AppKit and CAMetalLayer Initialization"
graph TD
    A["front_run(void (*guest)(void))"] --> B["NSApplication.sharedApplication"]
    B --> C["NSWindow initialization"]
    C --> D["CAMetalLayer creation"]
    D --> E["MTLCreateSystemDefaultDevice()"]
    D --> F["v.layer = g_layer"]
    C --> G["NSWindow key & order front"]
    
    classDef default font-family:monospace;
```
Sources: [dm/host/front_mac.m:58-76](), [dm/host/front.h:12-15]()

### Input Handling and Lifecycle Events

The frontend monitors local keyboard and mouse events using `NSEvent addLocalMonitorForEventsMatchingMask` [dm/host/front_mac.m:78-91]().
- **Keyboard (Nintendo Switch Layout)**: WASD maps to the left stick, arrow keys map to the D-pad, `J`/`K`/`U`/`I` map to `A`/`B`/`X`/`Y`, `Q`/`E` to `L`/`R`, and `Z`/`C` to `ZL`/`ZR` [dm/host/front_mac.m:3-42]().
- **Touchscreen Emulation**: Left mouse down/drag events are translated via `dm_touch_set` to emulate single-point touch inputs on the host view coordinates [dm/host/front_mac.m:83-91](), corresponding to `dm_touch` structures defined in `front.h` [dm/host/front.h:57-61]().
- **Lifecycle Observers**: Registered `NSNotificationCenter` observers handle window state changes, propagating focus updates (`dm_focus_set`), audio suspension (`dm_audio_suspend`), and graphics suspension (`dm_gfx_suspend`) when minimized or losing/gaining key status [dm/host/front_mac.m:92-99]().

Sources: [dm/host/front_mac.m:3-42](), [dm/host/front_mac.m:78-99](), [dm/host/front.h:57-61]()

---

## macOS Cheats Panel and User Interface Integration

The macOS frontend includes integrated support for the Atmosphère-compatible cheat engine (`hle_cheats.c`). The Cheats menu provides rows to toggle individual cheats, reload cheat files (`⌘R`), and open the designated cheats folder [dm/host/front_mac.m:4-6](). 

- **Cheats Window**: The "Show Cheats Window" menu item (`⌘⇧C`, or `DM_CHEATS_WINDOW=1` at launch) opens a dedicated cheats panel alongside the game window [dm/host/front_mac.m:4-6]().
- **Panel Features**: Includes search filtering, master switches, safe mode toggles, value adjustments, detail inspection, and external cheat file importing.

Sources: [dm/host/front_mac.m:4-6]()

---

## Mac App Packaging (`launcher.c` and `pack_app.py`)

Mac application packaging involves compiling settings schemas, wrapping binaries, staging assets, and integrating the Swift/SwiftUI launcher settings window (`dm/mac/Launcher.swift`) with `dm/mac/pack_app.py` [dm/mac/pack_app.py:1-98]().

### Launcher Integration

The native Mac app launcher (`dm/mac/launcher.c`) sets up the host's environment from bundle assets, checks preferences (`launcher.<VAR>`), and executes the inner host binary (`Contents/MacOS/dmhost`) as a child process [dm/mac/launcher.c:1-12](). This avoids `exec` so that macOS TCC privacy checks correctly attribute file access to the app bundle. The launcher forwards signals (`SIGTERM`, `SIGINT`, `SIGHUP`) to the child host and propagates its exit code [dm/mac/launcher.c:3-41]().

Settings are driven by `launcher.json` (compiled via `dm/games/settings.py` from `dm/games/settings.tsv`) and stored in application preferences, matching the behavior described in `docs/frontends.md` and `docs/settings.md` [docs/frontends.md:1-50](), [docs/settings.md:1-20](), [dm/games/settings.tsv:1-39]().

```mermaid
title "Mac Launcher and Host Execution Flow"
graph TD
    A["dm_mac_launcher() / launcher.c"] --> B["Check show window preference & .no-launcher"]
    B -->|Show Window| C["Launch SwiftUI LauncherWindow"]
    C -->|User clicks Play| D["Save preferences & populate environment"]
    B -->|Skip Window| D["Apply stored preferences & env files"]
    D --> E["Spawn Host Process dmhost"]
    E --> F["front_run() / front_mac.m"]
    
    classDef default font-family:monospace;
```
Sources: [dm/mac/launcher.c:1-12](), [dm/mac/pack_app.py:1-14](), [dm/games/settings.py:1-20]()

### Packaging Scripts (`pack_app.py`)

The packaging script `dm/mac/pack_app.py` bundles the compiled host binary (`dmhost`), resources, generated Metal shader libraries (`*.metallib`), icon sets (`AppIcon.icns`), control data (`NACP`), and game profiles into a structured `.app` bundle [dm/mac/pack_app.py:1-14](). Large folders and RomFS images are staged as APFS file clones (`cp -c`) when on the same volume to conserve disk space, falling back to regular copies otherwise [dm/mac/pack_app.py:9-62](). Inner binaries and bundle signatures are applied via `codesign` without the hardened runtime, ensuring the host can dynamically map game code executables without requiring explicit entitlements [dm/mac/pack_app.py:10-13]().

Sources: [dm/mac/pack_app.py:1-98](), [dm/tools/tests/test_nsp_mac_app.py:1-50]()

---

# Page: IPA Build Pipeline

# IPA Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [dm/games/01008CF01BAAC000/README.md](dm/games/01008CF01BAAC000/README.md)
- [dm/games/README.md](dm/games/README.md)
- [dm/gfx/tools/shader_split.py](dm/gfx/tools/shader_split.py)
- [dm/gfx/tools/tool_lock.py](dm/gfx/tools/tool_lock.py)
- [dm/host/probe.c](dm/host/probe.c)
- [dm/ios/Sources/DmGamepad.m](dm/ios/Sources/DmGamepad.m)
- [dm/ios/Sources/front_ios.m](dm/ios/Sources/front_ios.m)
- [dm/ios/Sources/main.m](dm/ios/Sources/main.m)
- [dm/ios/project.yml](dm/ios/project.yml)
- [dm/ios/tests/test_pack_ipa.py](dm/ios/tests/test_pack_ipa.py)
- [dm/ios/tests/test_profile_pack.py](dm/ios/tests/test_profile_pack.py)
- [dm/ios/tools/build_ipa.sh](dm/ios/tools/build_ipa.sh)
- [dm/ios/tools/pack_ipa.py](dm/ios/tools/pack_ipa.py)
- [dm/tools/tests/test_nsp_env_checks.py](dm/tools/tests/test_nsp_env_checks.py)
- [dm/tools/tests/test_nsp_incremental.py](dm/tools/tests/test_nsp_incremental.py)
- [docs/agents/01-extract.md](docs/agents/01-extract.md)
- [docs/agents/02-survey.md](docs/agents/02-survey.md)
- [docs/agents/03-bringup.md](docs/agents/03-bringup.md)
- [docs/agents/04-graphics.md](docs/agents/04-graphics.md)
- [docs/agents/05-debugging.md](docs/agents/05-debugging.md)
- [docs/agents/README.md](docs/agents/README.md)
- [docs/development.md](docs/development.md)
- [scripts/build_ipa_from_nsp.py](scripts/build_ipa_from_nsp.py)

</details>



## Purpose and Scope
This page details the implementation of the automated IPA build pipeline within `nxnative`, responsible for transforming raw Nintendo Switch NSP packages or dump folders into an unsigned, all-in-one iOS application archive (`.ipa`) or a native Mac application bundle (`.app`). The pipeline bridges static extraction, APFS-backed cloning, module instruction rewriting, shader translation and offline library baking, NACP control parsing, icon generation, add-on content (AOC) staging, incremental artifact reuse, and progress reporting.

The pipeline is primarily orchestrated by `scripts/build_ipa_from_nsp.py` and executed via the low-level packaging script `dm/ios/tools/build_ipa.sh`.

Sources: [scripts/build_ipa_from_nsp.py:1-10](), [dm/ios/tools/build_ipa.sh:1-7]().

---

## 1. Pipeline Orchestration & Entry (`scripts/build_ipa_from_nsp.py`)

The entry point for generating an IPA or Mac app from a set of NSPs is `scripts/build_ipa_from_nsp.py` [scripts/build_ipa_from_nsp.py:1-6](). It accepts a directory containing game files, validates the title ID against game profiles located under `dm/games/`, manages intermediate staging directories, and drives the multi-stage conversion process.

```mermaid
graph TD
    A["User Entry Point: scripts/build_ipa_from_nsp.py"] --> B["NSP Identification & Title ID Resolution"]
    B --> C["Game Profile Lookup: dm/games/<GAME>/game.tsv"]
    C --> D["Extraction Engine: build_nx_extract"]
    D --> E["NSO Module Rewriting: patch_nso.py"]
    E --> F["Shader Splitting & Verification: shader_split.py"]
    F --> G["iOS Shader Build: dmsh_build.py"]
    G --> H["Final Packaging: build_ipa.sh"]

    subgraph "Code Entity Space"
        A["scripts/build_ipa_from_nsp.py"]
        D["nx_extract / build_nx_extract"]
        H["dm/ios/tools/build_ipa.sh"]
    end
```
Sources: [scripts/build_ipa_from_nsp.py:1-10](), [dm/ios/tools/build_ipa.sh:1-10]()

### Key Orchestration Functions
* `run(cmd, log, env, cwd, quiet)`: Manages subprocess execution, piping outputs to log files [scripts/build_ipa_from_nsp.py:48-72]() with support for periodic progress heartbeats during long-running tasks like shader compilation (`BEAT = 60`) [scripts/build_ipa_from_nsp.py:24,53-57]().
* `build_nx_extract(repo, work, logs, env)`: Compiles the C# extraction tool `nx_extract` via `dotnet build` inside a temporary directory to handle paths containing spaces or special characters safely, then copies the executable into the work directory structure [scripts/build_ipa_from_nsp.py:84-92]().

Sources: [scripts/build_ipa_from_nsp.py:24-92]().

---

## 2. Staged Extraction & Work Directory Layout

During execution, intermediate artifacts are organized in a designated work directory (`<NSP folder>/<title ID>_build` by default, or overridden via `--work-dir`) [scripts/build_ipa_from_nsp.py:22](). The layout maintains strict separation between extraction outputs, APFS clones, patched binaries, shader caches, and temporary build products.

```mermaid
graph TB
    subgraph "Work Directory Layout (<title ID>_build)"
        W1["extract/ -- Unpacked Game Files & RomFS"]
        W2["aoc/ -- Add-On Content RomFS by Index"]
        W3["tools/nx_extract/ -- Compiled C# Extraction Utility"]
        W4["patched_<PKG>/ -- Rewritten NSO Binaries & Fixup TSVs"]
        W5["shader/ -- Shader Package, Caches & Manifests"]
        W6["logs/ -- Execution Logs per Subprocess"]
        W7["build/ios/pkg/ -- Packaging & Derived Data Area"]
    end
```
Sources: [scripts/build_ipa_from_nsp.py:22](), [dm/ios/tools/build_ipa.sh:4-18]()

* **Extraction (`extract/`)**: Holds raw unpacked NCAs, ExeFS, and RomFS contents.
* **Add-On Content (`aoc/`)**: DLC RomFS subdirectories indexed for host mount points [dm/ios/tools/build_ipa.sh:5,70]().
* **Patched Binaries (`patched_<PKG>/`)**: Contains `.patched.bin` files and rewriter table files (`.fixups.tsv`, `.gates.tsv`, `.params.tsv`, `.cuts.tsv`, `.obs.tsv`) [dm/ios/tools/build_ipa.sh:18,35]().

Sources: [scripts/build_ipa_from_nsp.py:22](), [dm/ios/tools/build_ipa.sh:4-18]().

---

## 3. Incremental Reuse & Progress JSON

To minimize build times on repeat iterations, the pipeline employs fingerprint-based reuse and structured progress emission.

### Artifact Fingerprinting
The DLC, NSO rewrites, shader split, and iOS (or Vulkan) shader compilation steps are skipped and their cached results reused when all inputs match those of the last successful run [scripts/build_ipa_from_nsp.py:23-24](). Fingerprints (`fingerprint()`) combine input file hashes, profile configurations, tool versions, and repository state [scripts/build_ipa_from_nsp.py:23](). 

* **Chain Header & Tables**: The global chain version header `dm/gfx/nvn/dmsh_chain.h` is regenerated when chain changes occur [scripts/build_ipa_from_nsp.py:25-26](). Uniform extent and `c1` tables (`c1_full.tsv`, `cb_extent.tsv`) are rebuilt in the profile folder if library stamps drift [scripts/build_ipa_from_nsp.py:26-27]().

### Progress JSON Reporting
When invoked with `--progress json`, the pipeline writes newline-delimited JSON events to `stdout` [scripts/build_ipa_from_nsp.py:32](). This allows external frontends (such as GUI launchers and wrapper apps) to parse stage transitions, completion percentages, elapsed time, and ETAs programmatically without scraping terminal text.

Sources: [scripts/build_ipa_from_nsp.py:23-32]().

---

## 4. Binary Extraction, APFS Clones, and Rewriting

The extraction phase consumes NSP, NSZ, XCI, or XCZ packages (automatically decompressing NSZ/XCZ via `nsz` when required) [scripts/build_ipa_from_nsp.py:22](). 

### APFS Clone Optimization
When staging files for host execution or packaging (such as populating the RomFS or asset folders), the pipeline leverages macOS APFS copy-on-write clone capabilities (`cp -cR`) [README.md:66](). This avoids duplicating multi-gigabyte game assets on disk, reducing staging time to fractions of a second and saving local storage space.

### NSO Rewriting Integration
Before packaging, `build_ipa.sh` gathers rewritten modules and configuration tables generated by `patch_nso.py`:
1. **Module Verification**: Checks that each required module specified by the game profile (`MODS=$(gp modules)`) has corresponding `.patched.bin` and `.fixups.tsv` outputs [dm/ios/tools/build_ipa.sh:20,24]().
2. **Table Staging**: Copies rewriter metadata tables into `Gen/dm/` for host consumption at runtime [dm/ios/tools/build_ipa.sh:35]().
3. **Embed Generation**: Uses `gen_embed.py` to package rewriter symbols and assembly hooks into `Gen/embed.S` [dm/ios/tools/build_ipa.sh:33]().

Sources: [scripts/build_ipa_from_nsp.py:22](), [dm/ios/tools/build_ipa.sh:20-36]().

---

## 5. Shader Pipeline, Metadata (NACP/Icons), and AOC Packaging (`build_ipa.sh`)

Shader translation relies on pre-compiled or cached binaries whose versions are tracked via `dmsh_chain.h` [dm/ios/tools/build_ipa.sh:26]().

* **Validation**: The script extracts the active version string from `#define DMSH_CHAIN` in `dm/games/<GAME>/dmsh_chain.h` and ensures corresponding iOS Metal shader libraries (`_b.metallib`) exist in the output path [dm/ios/tools/build_ipa.sh:26-27]().
* **Cloning**: Shader bundles are efficiently cloned using APFS clone mechanics into `Gen/msl/` [dm/ios/tools/build_ipa.sh:39]().

### Control Data and NACP Processing
Game metadata (display name, bundle ID, and category) is parsed from the control structure file (`control.nacp`) using `tools/nacp.py` [dm/ios/tools/build_ipa.sh:21-23](). 

```python
# Environment variables exported for Xcode build context
export LC_ALL=C \
  DM_BUNDLE_ID=${DM_BUNDLE_ID:-org.nxnative.$(echo "$GAME" | tr 'A-Z' 'a-z')} \
  DM_DISPLAY_NAME \
  DM_APP_CATEGORY=$(gp app_category) \
  DM_TEAM_ID=${DM_TEAM_ID:-0000000000}
```
Sources: [dm/ios/tools/build_ipa.sh:23]()

### Font Generation (`make_ext_font.py`)
To prevent missing glyph errors (`?`) when rendering Nintendo controller button icons (e.g., A/B/X/Y, D-pad, and stick indicators mapped to private-use code points like `U+E0E0`), the pipeline generates a stand-in "Nintendo extension" shared font (`nintendo_ext.ttf`) [dm/tools/make_ext_font.py:1-4]() using `fontTools`:

* **Standard Font**: Copies macOS's `Arial Unicode.ttf` (or a user-supplied `STD_FONT`) as `standard.ttf` [dm/ios/tools/build_ipa.sh:41]().
* **Extension Font**: Executes `make_ext_font.py` to programmatically construct vector button glyphs and glyph metrics [dm/tools/make_ext_font.py:70-116]() inside `Gen/dm/font/nintendo_ext.ttf` [dm/ios/tools/build_ipa.sh:42]().

### Add-On Content (AOC) Packaging
DLC NSPs located in the source folder are extracted into individual RomFS directories under the `aoc/` work path, indexed by title ID and content record [scripts/build_ipa_from_nsp.py:22](). During final packaging, these are bundled into the app payload so that the host can mount them dynamically.

Sources: [scripts/build_ipa_from_nsp.py:22](), [dm/ios/tools/build_ipa.sh:21-42](), [dm/tools/make_ext_font.py:1-116]().

---

## 6. Packaging & Archive Layout (`build_ipa.sh`)

Once the staging directory (`Gen/`) and Xcode configurations are generated via `xcodegen` [dm/ios/tools/build_ipa.sh:55](), `xcodebuild` compiles the unsigned bundle for iOS devices [dm/ios/tools/build_ipa.sh:57-61]().

```mermaid
graph TD
    A["xcodebuild Release Build"] --> B["Locate DmIOS.app Product"]
    B --> C["Assemble Payload Directory"]
    C --> D["Strip Existing Signatures & Provisions"]
    D --> E["Inject RomFS, AOC & Shader Libraries"]
    E --> F["Zip Archive with Store/Deflate Rules"]
    F --> G["Final Output .ipa Archive"]

    subgraph "Code Entity Space"
        A["xcodebuild"]
        B["DmIOS.app"]
        F["Zip Archive / build_ipa.sh"]
    end
```
Sources: [dm/ios/tools/build_ipa.sh:57-76]().

### Archive Structure & Compression Strategy
After compilation, the IPA archive layout is assembled inside `Payload/DmIOS.app`:
* **RomFS (`DmIOS.app/romfs`)**: Copied via APFS clone [dm/ios/tools/build_ipa.sh:69]().
* **Add-On Content (`DmIOS.app/aoc`)**: Bundled if present in work directories [dm/ios/tools/build_ipa.sh:71]().
* **Compression Strategy**: When packing the final `.ipa` archive, already-compressed assets (such as zstd-compressed textures or containers) are stored without re-compression while other files are deflated, using parameters defined in the game profile (`zip_store`) [dm/ios/tools/build_ipa.sh:73-75]().

Sources: [dm/ios/tools/build_ipa.sh:57-77]().

---

# Page: Launchers and User Settings

# Launchers and User Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/settings.py](dm/games/settings.py)
- [dm/games/settings.tsv](dm/games/settings.tsv)
- [dm/host/front.h](dm/host/front.h)
- [dm/ios/Sources/Launcher.swift](dm/ios/Sources/Launcher.swift)
- [dm/ios/Sources/LauncherSettings.swift](dm/ios/Sources/LauncherSettings.swift)
- [dm/ios/tests/launcher_storage_check.swift](dm/ios/tests/launcher_storage_check.swift)
- [dm/mac/launcher.c](dm/mac/launcher.c)
- [dm/mac/pack_app.py](dm/mac/pack_app.py)
- [dm/tools/tests/test_launcher_settings.py](dm/tools/tests/test_launcher_settings.py)
- [dm/tools/tests/test_nsp_mac_app.py](dm/tools/tests/test_nsp_mac_app.py)
- [dm/tools/tests/test_nsp_progress.py](dm/tools/tests/test_nsp_progress.py)
- [docs/frontends.md](docs/frontends.md)
- [docs/settings.md](docs/settings.md)

</details>



### Purpose and Scope
This page details the implementation of user settings and launcher architectures in `nxnative`, covering the compilation pipeline from declarative source data (`dm/games/settings.tsv`) to runtime schemas (`dm/launcher.json`), the SwiftUI-based frontends (`dm/ios/Sources/Launcher.swift` and `dm/mac/Launcher.swift`), and the native runtime launchers (`dm/mac/launcher.c`). It explains tested defaults, platform-specific setting bindings, cloud save integration, and preference domain resolution.

Sources: [docs/frontends.md:1-50](), [dm/games/settings.tsv:1-15](), [dm/games/settings.py:1-21]()

---

## 1. The `settings.tsv` to `launcher.json` Compiler (`dm/games/settings.py`)

The build pipeline compiles player-facing configuration options for each game using `dm/games/settings.py`. This script reads the tabular source file `dm/games/settings.tsv`, parses condition expressions against the target game profile (`game.py`), loaded binary fixups (`main.fixups.tsv`), and the compilation graphics API (`GFXAPI`), emitting a structured JSON file (`dm/launcher.json`) bundled within the target app [docs/frontends.md:30-47](), [dm/games/settings.py:45-117]().

### Data Flow and Compilation Architecture

```mermaid
flowchart TD
    TSV[""settings.tsv<br/>(Declarative Rows)""] -->|read_text| PY[""dm/games/settings.py<br/>build(gid, patched, control)""]
    GP[""game.load(gid)<br/>(Profile Macros)""] --> PY
    FX[""main.fixups.tsv<br/>(Feature Stubs)""] --> PY
    NAC[""control.nacp<br/>(Game Languages)""] --> PY
    PY -->|eval shown() & value()| FILTER[""Conditional Filtering""]
    FILTER -->|JSON schema version 1| JSON[""dm/launcher.json<br/>(Bundled App Settings)""]
    JSON --> SWIFT[""Launcher.swift<br/>(SwiftUI Frontend)""]
    JSON --> MAC[""launcher.c / Launcher.swift<br/>(macOS App)""]
```
*Sources: [docs/frontends.md:30-47](), [dm/games/settings.py:45-117]()*, [dm/mac/launcher.c:1-12]()

### Column Specification in `settings.tsv`
Each row in `dm/games/settings.tsv` defines a single setting based on tab-separated columns [dm/games/settings.tsv:4-16]():

| Column Index | Field Name | Description & Processing (`dm/games/settings.py`) |
|---|---|---|
| 0 | `variable` | The host environment variable set (e.g., `DM_FPS_TARGET`) [dm/games/settings.tsv:5]() |
| 1 | `kind` | Type of control: `choice`, `range`, or `toggle` [dm/games/settings.tsv:6-7]() |
| 2 | `default` | Default value specification; supports macro resolution (`DM_GAME_*`) or build flags (`build:*`) [dm/games/settings.tsv:8-9]() |
| 3 | `shown` | Conditional visibility rule (`always`, `languages>1`, `fixups:*`, `gfxapi:*`, `platform:*`) [dm/games/settings.tsv:10-11]() |
| 4 | `section` | Grouping UI header: `Game`, `Controls`, or `Performance` [dm/games/settings.tsv:12-13]() |
| 5-6 | `label`, `note` | Human-readable UI labels and explanatory notes [dm/games/settings.tsv:14]() |
| 7 | `meta` | Semicolon-delimited key-value pair attributes (`level=basic`, `needs=VAR=VAL`) [dm/games/settings.tsv:15-16]() |

Sources: [dm/games/settings.tsv:1-34](), [dm/games/settings.py:45-117]()

---

## 2. Schema Structure and Field Specifications

The output schema conforms to `docs/launcher.schema.json` at version `1`. Optional extensions are strictly controlled through the `META` dictionary in `dm/games/settings.py` [docs/frontends.md:49](), [dm/games/settings.py:17-21]().

### Supported Control Kinds
* **`choice`**: Enumerates discrete options. The options list format is parsed as `value=label,...` or populated dynamically from the game's supported control languages (`languages`) via `nacp.languages(control)` [docs/frontends.md:41](), [dm/games/settings.py:108-112]().
* **`range`**: Continuous numerical scale defined by a `min:max:step` string (e.g., `0.5:1.0:0.05`) mapped to floating point slider widgets [docs/frontends.md:41](), [dm/games/settings.py:113-115]().
* **`toggle`**: Boolean switch representing `0`/`1` values or explicit text alternatives (`on`/`off`) [docs/frontends.md:41](), [dm/games/settings.py:116-117]().

### Conditional Dependencies (`needs` and `level`)
* **`level=basic`**: Instructs frontends to prioritize drawing the setting on the primary display tier [docs/frontends.md:45](), [dm/games/settings.py:18]()
* **`needs=<VAR>=<value>`**: Imposes a sub-setting relationship. The UI hides the row unless the prerequisite variable `<VAR>` is actively set to `<value>` [docs/frontends.md:46](), [dm/games/settings.py:19]()

Sources: [docs/frontends.md:32-50](), [dm/games/settings.py:17-32]()

---

## 3. Platform Frontends and Runtime Settings Integration

### iOS Frontend (`dm/ios/Sources/Launcher.swift`)
The iOS launcher presents a SwiftUI interface (`LauncherView`) reading configuration nodes directly from `dm/launcher.json` [dm/ios/Sources/Launcher.swift:1-138](). User customizations persist across launches in `NSUserDefaults`. 

### macOS Launcher Architecture (`dm/mac/launcher.c` & `pack_app.py`)
On macOS, self-contained game bundles utilize `dm/mac/launcher.c` as their `CFBundleExecutable` entry point [dm/mac/pack_app.py:1-8](), [dm/mac/launcher.c:1-12](). 

```mermaid
flowchart TD
    EXEC[""launcher.c (CFBundleExecutable)""] -->|1. Load environment files| ENV[""~/Library/Application Support/nxnative/env.txt<br/>+ Resources/dm/env.txt""]
    ENV -->|2. Read user preferences| PREFS[""macOS Preferences Domain<br/>(launcher.<VAR> keys)""]
    PREFS -->|3. Invoke embedded settings window| WIN[""Launcher.swift (dm_mac_launcher)""]
    WIN -->|4. Apply variables to environment| HOST[""dmhost (Child Process)""]
    HOST -->|5. Forward signals (SIGTERM/SIGINT)| EXIT[""Clean Termination""]
```
*Sources: [dm/mac/launcher.c:1-12](), [dm/mac/pack_app.py:1-8]()*, [dm/mac/Launcher.swift:1-50]()

Sources: [dm/mac/launcher.c:1-30](), [dm/mac/pack_app.py:1-15](), [dm/ios/Sources/Launcher.swift:1-10]()

---

## 4. Cloud Saves and Storage Integration

The iOS launcher includes a dedicated cloud synchronization section (`CloudSavesSection`) providing iCloud Drive folder selection via `UIDocumentPickerViewController` [dm/ios/Sources/Launcher.swift:16-62]().

```mermaid
sequenceDiagram
    participant UI as CloudSavesSection (Launcher.swift)
    participant Picker as DocumentPicker (UIDocumentPicker)
    participant Host as dmhost (save_sync.c)
    participant iCloud as iCloud Drive Directory

    UI->>Picker: "Choose folder in iCloud Drive (.folder)"
    Picker-->>UI: Selected URL callback
    UI->>UI: "dm_store_cloud_saves(url)"
    Note over UI,iCloud: Security-scoped bookmark stored in UserDefaults
    Host->>iCloud: "Bring save in on game start"
    Note over Host: Game execution & transactional local saves
    Host->>iCloud: "Send save out after commit"
```
*Sources: [dm/ios/Sources/Launcher.swift:16-62](), [dm/host/save_sync.h:1-20]()*, [dm/ios/Sources/Launcher.swift:64-93]()

Sources: [dm/ios/Sources/Launcher.swift:16-62](), [dm/host/front.h:1-15]()

---

## 5. Testing and Validation

Correctness of launcher metadata, schema compilation, and platform-specific rules are verified by the automated test suite in `dm/tools/tests/test_launcher_settings.py` [dm/tools/tests/test_launcher_settings.py:1-15]().

### Validated Test Rules
* **API Invariants**: Asserts that features like upscaling (`DM_PRESENT_UPSCALE`) and graphics pipeline archives (`DM_PSO_MTL4`) adjust appropriately based on `GFXAPI` selection (`nvn`, `vulkan`, `gl`) [dm/tools/tests/test_launcher_settings.py:29-55]().
* **Platform Segregation**: Confirms that mobile-specific keys (`DM_SHOW_FPS`, `DM_TOUCH_HAPTICS`) or desktop-specific keys (`DM_FULLSCREEN`) compile exclusively for their respective platforms [dm/tools/tests/test_launcher_settings.py:62-70]().
* **Schema Strictness**: Validates that any changes to `dm/games/settings.py` and `settings.tsv` strictly synchronize with `docs/launcher.schema.json` definitions without malformed meta keys [dm/tools/tests/test_launcher_settings.py:102-106]().

Sources: [dm/tools/tests/test_launcher_settings.py:1-50]()

---

# Page: Testing, Debugging and Third Party

# Testing, Debugging and Third Party

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [dm/games/0100CD801CE5E000/README.md](dm/games/0100CD801CE5E000/README.md)
- [dm/games/0100CE4010AAC000/README.md](dm/games/0100CE4010AAC000/README.md)
- [dm/third_party/ryujinx/README.md](dm/third_party/ryujinx/README.md)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs)
- [dm/tools/tests/test_docs.py](dm/tools/tests/test_docs.py)
- [dm/tools/tests/test_regress.py](dm/tools/tests/test_regress.py)
- [docs/agents/06-dev-loop.md](docs/agents/06-dev-loop.md)
- [scripts/regress.py](scripts/regress.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the validation frameworks, regression automation, runtime debugging aids, fuzzing harnesses, and third-party dependencies that support the `nxnative` host runtime and translation pipeline on Apple Silicon. Ensuring stability across custom Horizon OS system service replacements and native Metal rendering requires comprehensive test suites, automated regression checks, and carefully curated third-party libraries.

For details, see [Host Test Suite](#7.1), [Runtime Debugging Tools](#7.2), [Third-Party Dependencies](#7.3), [Regression Harness, Benchmarks and CI](#7.4), and [Fuzzing and Parser Robustness](#7.5).

---

## 7.1 Host Test Suite

The host layer includes an automated testing framework managed via the `dm/host/tests` Makefile [dm/host/tests/Makefile:1-134](). These tests validate individual host subsystems—such as filesystem operations, case-sensitivity mapping, audio rendering, operational environment modes, and thread leak detection—in an isolated environment without needing a complete game module [docs/agents/06-dev-loop.md:1-48]().

To verify robustness under failure conditions, the test harness supports fault injection via environment variables like `DM_TEST_FS_FAILAT`, which simulates I/O errors at specific filesystem operation counts.

For details, see [Host Test Suite](#7.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Host Unit Tests"] --> B["Fault Injection"]
    end
    subgraph "Code Entity Space"
        A --> C["dm/host/tests/Makefile"]
        B --> D["dm/host/hle_fs.c"]
    end
```
*Figure 7.1: Mapping host test concepts to underlying code entities.*

Sources: `dm/host/tests/Makefile:1-134`, `docs/agents/06-dev-loop.md:1-48`

---

## 7.2 Runtime Debugging Tools

When diagnosing issues directly inside guest modules or the host runtime, `nxnative` provides zero-debugger and debugger-backed instrumentation tools. Light-weight trace points are handled by `DM_PROBE` via `probe.c`, while fatal exceptions generate detailed register dumps and backtraces via `crash.c` [CONTRIBUTING.md:1-46](). 

For advanced script-driven input and regression testing, `DM_KEYS` processes timed button macros directly in `hle_hid.c` [dm/host/hle_hid.c:1-77](). Additionally, automated diagnostics gathering is supported via `scripts/bug_report.py` [CONTRIBUTING.md:1-46]().

For details, see [Runtime Debugging Tools](#7.2).

Sources: `CONTRIBUTING.md:1-47`, `dm/host/hle_hid.c:1-77`

---

## 7.3 Third-Party Dependencies

To handle tasks like video decoding, compression, texture block decompression, and shader translation, the repository includes several vendored third-party components under `dm/third_party/`, such as the Ryujinx shader translator subset [dm/third_party/ryujinx/README.md:1-21](), libvpx, dav1d, flip, stb_vorbis, and vulkan-headers. Each component retains its original licensing terms and minimal integration patches.

For details, see [Third-Party Dependencies](#7.3).

Sources: `dm/third_party/ryujinx/README.md:1-22`, `CONTRIBUTING.md:1-47`

---

## 7.4 Regression Harness, Benchmarks and CI

Regression validation across revisions is managed by `scripts/regress.py`, which compares baseline and candidate builds across static shader checks (`smoke.tsv`, `validated.tsv`), smoke runs, and frame replays [scripts/regress.py:1-48](). Performance tracking is handled by `scripts/bench.py`, and continuous integration runs via GitHub Actions workflows [docs/agents/06-dev-loop.md:1-48]().

For details, see [Regression Harness, Benchmarks and CI](#7.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        E["Regression Harness"] --> F["Benchmarking Tool"]
    end
    subgraph "Code Entity Space"
        E --> G["scripts/regress.py"]
        F --> H["scripts/bench.py"]
    end
```
*Figure 7.2: Mapping regression and benchmarking concepts to runner scripts.*

Sources: `scripts/regress.py:1-48`, `docs/agents/06-dev-loop.md:1-48`

---

## 7.5 Fuzzing and Parser Robustness

Container parsers and data deserializers under `dm/tools/fuzz` include dedicated fuzzing corpora and harnesses (such as for `nacp`, `shader_split`, and `uepak`) to harden the codebase against malformed input files and invalid NSO/NCA metadata [CONTRIBUTING.md:1-46]().

For details, see [Fuzzing and Parser Robustness](#7.5).

Sources: `CONTRIBUTING.md:1-47`

---

# Page: Host Test Suite

# Host Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010015100B514000/README.md](dm/games/010015100B514000/README.md)
- [dm/games/010015100B514000/game.tsv](dm/games/010015100B514000/game.tsv)
- [dm/host/dm.h](dm/host/dm.h)
- [dm/host/hle.h](dm/host/hle.h)
- [dm/host/hle_fs.c](dm/host/hle_fs.c)
- [dm/host/hle_guestthread.c](dm/host/hle_guestthread.c)
- [dm/host/hle_misc.c](dm/host/hle_misc.c)
- [dm/host/hle_oe.c](dm/host/hle_oe.c)
- [dm/host/hle_offline.c](dm/host/hle_offline.c)
- [dm/host/hle_sdk16.c](dm/host/hle_sdk16.c)
- [dm/host/hle_svc.c](dm/host/hle_svc.c)
- [dm/host/hle_thread.c](dm/host/hle_thread.c)
- [dm/host/loader.c](dm/host/loader.c)
- [dm/host/romfs_image.h](dm/host/romfs_image.h)
- [dm/host/tests/memory_profile/game_profile.h](dm/host/tests/memory_profile/game_profile.h)
- [dm/host/tests/t_condvar_stub.c](dm/host/tests/t_condvar_stub.c)
- [dm/host/tests/t_fs.c](dm/host/tests/t_fs.c)
- [dm/host/tests/t_fs_case.c](dm/host/tests/t_fs_case.c)
- [dm/host/tests/t_fs_stub.c](dm/host/tests/t_fs_stub.c)
- [dm/host/tests/t_heap_size.c](dm/host/tests/t_heap_size.c)
- [dm/host/tests/t_language.c](dm/host/tests/t_language.c)
- [dm/host/tests/t_oe.c](dm/host/tests/t_oe.c)
- [dm/host/tests/t_pause.c](dm/host/tests/t_pause.c)
- [dm/host/tests/t_pause_stress.c](dm/host/tests/t_pause_stress.c)
- [dm/host/tests/t_pctl.c](dm/host/tests/t_pctl.c)
- [dm/host/tests/t_preempt.c](dm/host/tests/t_preempt.c)
- [dm/host/tests/t_shared_font.c](dm/host/tests/t_shared_font.c)
- [dm/host/tests/t_svc_memory.c](dm/host/tests/t_svc_memory.c)
- [dm/host/tests/t_system_event.c](dm/host/tests/t_system_event.c)
- [dm/host/tests/test_memory_profile.py](dm/host/tests/test_memory_profile.py)
- [dm/tools/fuzz/corpus/nacp/title-bomb.bin](dm/tools/fuzz/corpus/nacp/title-bomb.bin)
- [dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin](dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin)
- [dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak](dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak)
- [dm/tools/fuzz/fuzz_nacp.py](dm/tools/fuzz/fuzz_nacp.py)
- [dm/tools/fuzz/fuzzlib.py](dm/tools/fuzz/fuzzlib.py)
- [dm/tools/fuzz/known.tsv](dm/tools/fuzz/known.tsv)
- [dm/tools/nacp.py](dm/tools/nacp.py)
- [dm/tools/romfs.py](dm/tools/romfs.py)
- [dm/tools/tests/test_nsp_space.py](dm/tools/tests/test_nsp_space.py)
- [dm/tools/tests/test_romfs_read.py](dm/tools/tests/test_romfs_read.py)
- [docs/reference/threads.md](docs/reference/threads.md)

</details>



## Purpose and Scope
The Host Test Suite (`dm/host/tests`) provides a comprehensive unit test framework for validating individual host runtime layers under `dm/host/`, including Horizon OS high-level emulation (HLE) subsystems, memory management and SVC dispatch (`hle_svc.c`), threading and synchronization (`hle_thread.c`), filesystem transactions (`hle_fs.c`), audio, application operating environment (`hle_oe.c`), memory profile validation, and fault injection mechanics.

---

## 1. Test Suite Architecture and Build Pipeline

The test harness is orchestrated via `dm/host/tests/Makefile`, which builds unit test binaries in a local `build/` directory [dm/host/tests/Makefile:1-9](). Tests relying on game profile constants reference `game_profile.h` generated from per-title metadata [dm/host/tests/Makefile:10-12]().

```mermaid
graph TD
subcode["Code Entity Space"]
MF["dm/host/tests/Makefile"] -->|Compiles| Binaries["build/t_fs, build/t_oe, build/t_svc_memory"]
Binaries -->|Executes| Runner["make -C dm/host/tests run"]
Runner -->|Tests| HLEFs["hle_fs.c"]
Runner -->|Tests| HLESvc["hle_svc.c"]
Runner -->|Tests| HLEOe["hle_oe.c"]

classDef default stroke:#000,fill:none;
```
*Figure 1: Test execution pipeline mapping Makefile targets to core runtime implementations.*

Sources: [dm/host/tests/Makefile:1-67]()

---

## 2. Filesystem and Case-Mapping Test Suites

The filesystem emulation layer (`hle_fs.c`) manages mounts, copy-on-write APFS cloning for transactional saves, and RomFS images [dm/host/hle_fs.c:1-62](). 

### Overlay Mounts and Transactions (`t_fs.c`)
`t_fs.c` verifies mount hierarchies, transactional rollback safety, and file descriptor mapping. It ensures that uncommitted work directories do not corrupt the base commit state [dm/host/hle_fs.c:36-39]().

### Case Sensitivity Validation (`t_fs_case.c`)
Because macOS APFS is case-insensitive by default while the Nintendo Switch enforces strict case sensitivity, `t_fs_case.c` exercises path lookup routines against mixed-case structures to guarantee correct game asset resolution.

Sources: [dm/host/hle_fs.c:1-62](), [dm/host/tests/t_fs.c:1-86](), [dm/host/tests/t_fs_case.c:1-120]()

---

## 3. Fault Injection Framework (`DM_TEST_FS_FAIL`)

To verify resilience against storage exhaustion and write errors, `hle_fs.c` includes a scriptable fault injection harness configured via environment variables such as `DM_TEST_FS_FAIL` and `DM_TEST_KILL_AT` [dm/host/hle_fs.c:69-80]().

```mermaid
graph TD
subcode["Code Entity Space"]
Env["getenv(\"DM_TEST_FS_FAIL\")"] -->|Parsed by| Init["save_test_init()"]
Init -->|Sets counters| FailState["g_save_fail_n / g_save_fail_e"]
FailState -->|Injected on write| Poison["save_poison_txn()"]
Poison -->|Refuses commit| Revert["Discard Working Directory & Re-clone"]

classDef default stroke:#000,fill:none;
```
*Figure 2: Control flow for filesystem fault injection and transaction poisoning.*

### Fault Injection Mechanics
`save_test_init()` parses failure criteria [dm/host/hle_fs.c:76-80](). When storage operations fail:
1. Operations return configured errors (`ENOSPC`, etc.) [dm/host/hle_fs.c:79]().
2. `save_poison_txn()` marks the transaction invalid [dm/host/hle_fs.c:86-91]().
3. Upon commit, tainted transactions are discarded and re-cloned from the last valid commit state [dm/host/hle_fs.c:80-83]().

Sources: [dm/host/hle_fs.c:69-92](), [dm/host/tests/t_fs.c:1-54]()

---

## 4. SVC and Memory Management Testing (`t_svc_memory.c`)

The SVC and memory subsystem tests (`t_svc_memory.c`) validate the production system call dispatcher (`hle_svc.c`) under real backing, checking memory mapping, protection transitions, and allocator bounds [dm/host/tests/t_svc_memory.c:1-46]().

### Memory Protection and Allocator Verification
`t_svc_memory.c` directly exercises `svc_dispatch()` for memory mapping (`mmap`), protection (`mprotect`), alias region bitmaps, and heap resizing [dm/host/tests/t_svc_memory.c:111-120](). It asserts strict adherence to Horizon memory attributes and catches invalid pointer or protection state violations.

Sources: [dm/host/hle_svc.c:1-75](), [dm/host/tests/t_svc_memory.c:1-158]()

---

## 5. Lifecycle, Operation Mode, and Thread Validation

### Application Operating Environment (`t_oe.c`)
`t_oe.c` exercises `hle_oe.c` to validate notification queues (`MSG_FOCUS`, `MSG_OPMODE`, `MSG_PERFMODE`), operation modes (handheld vs. console), and event signaling without queue overflow [dm/host/hle_oe.c:18-54]().

### Thread Synchronization and Leak Detection
Thread tests validate guest thread scheduling, core affinity, preemption handoffs (`hle_thread.c`), and resource reclamation to prevent runtime thread or handle leaks [dm/host/hle_thread.c:1-75](), [docs/reference/threads.md:1-55]().

Sources: [dm/host/hle_oe.c:1-82](), [dm/host/hle_thread.c:1-85](), [docs/reference/threads.md:1-55]()

---

# Page: Runtime Debugging Tools

# Runtime Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/game_request.yml](.github/ISSUE_TEMPLATE/game_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [dm/games/README.md](dm/games/README.md)
- [dm/gfx/tools/shader_split.py](dm/gfx/tools/shader_split.py)
- [dm/host/probe.c](dm/host/probe.c)
- [dm/tools/tests/test_bug_report.py](dm/tools/tests/test_bug_report.py)
- [dm/tools/tests/test_nsp_incremental.py](dm/tools/tests/test_nsp_incremental.py)
- [docs/agents/01-extract.md](docs/agents/01-extract.md)
- [docs/agents/02-survey.md](docs/agents/02-survey.md)
- [docs/agents/03-bringup.md](docs/agents/03-bringup.md)
- [docs/agents/04-graphics.md](docs/agents/04-graphics.md)
- [docs/agents/05-debugging.md](docs/agents/05-debugging.md)
- [docs/agents/README.md](docs/agents/README.md)
- [docs/development.md](docs/development.md)
- [scripts/build_ipa_from_nsp.py](scripts/build_ipa_from_nsp.py)

</details>



This page details the technical implementation and operational usage of runtime debugging, telemetry, probe instrumentation, heap allocation profiling, bug report generation, and headless binary analysis tools in `nxnative`. Because the host relies on signals like `SIGSEGV` for host-managed page tracking and memory virtualization, standard interactive debuggers require special handling. This subsystem provides custom crash reporting [dm/host/crash.c:1-108](), instruction-patching probes (`DM_PROBE`) [dm/host/probe.c:1-99](), automated issue data collection (`scripts/bug_report.py`) [scripts/bug_report.py:1-132](), and headless decompilation pipelines.

---

## 1. Crash Diagnostics and Telemetry

When a guest thread faults or triggers an unhandled trap, the host captures a crash report detailing register states, module-relative program counters (`pc`), link registers (`lr`), stack pointers (`sp`), frame-pointer backtraces, and stack scans [dm/host/crash.c:71-94]().

```
[dm] CRASH sig=11 addr=0 pc=main+0x373e04 lr=main+0x373dd8 sp=0x7066dd6370
```

- **Module-Relative Offsets**: Program counters and link registers are normalized against module base addresses via `crash_off()` [dm/host/crash.c:71-79](). These match decompressed NSO and ELF offsets directly.
- **Frame-Pointer Backtraces**: `dm_backtrace()` walks the `x29` frame pointer chain using `vm_read_overwrite()` to safely inspect previous instruction pointers without faulting on corrupted or stripped stacks [dm/host/crash.c:83-94]().
- **Watchdog Stalls**: The background thread `watchdog_main()` monitors execution progress ticks (`crash_watch_progress()`) and triggers a diagnostic dump or process abort if the runtime stalls for longer than `DM_WATCH_STALL` thresholds [dm/host/crash.c:25-70]().

Diagram: Crash Diagnostics Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Crash Monitoring Concepts"]
        Watchdog["WatchdogTimer"] --> StallDetect["ProgressStallDetection"]
        CrashHandler["SignalHandler"] --> StackWalk["FramePointerWalk"]
    end

    subgraph CodeEntitySpace ["Code Implementation"]
        StallDetect -->|Invokes| WatchdogMain["watchdog_main dm/host/crash.c"]
        StackWalk -->|Executes| Backtrace["dm_backtrace dm/host/crash.c"]
        CrashHandler -->|ResolvesSymbols| CrashOff["crash_off dm/host/crash.c"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: [dm/host/crash.c:1-108]()

---

## 2. Probe Instrumentation Without a Debugger (`DM_PROBE`)

When macOS security policies restrict `lldb` or interactive debugging sessions hang waiting for GUI authorization prompts, `DM_PROBE` provides inline telemetry directly inside `dm/host/probe.c` [dm/host/probe.c:1-99]().

Diagram: Probe Configuration Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Probe Configuration Concepts"]
        EnvVar["DM_PROBEEnvironmentVariable"] --> TrapPlacement["InstructionTrapReplacement"]
        HeapFlags["DM_PROBE_HEAPFlags"] --> HeapWalker["ExpHeapBlockWalking"]
    end

    subgraph CodeEntitySpace ["Code Implementation"]
        EnvVar -->|ParsedBy| ProbeInit["probe_dump_once dm/host/probe.c"]
        HeapWalker -->|WalksLists| ProbeHeapWalk["probe_heapwalk dm/host/probe.c"]
        HeapWalker -->|InspectsNames| ProbeHeapName["probe_heapname dm/host/probe.c"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

### Implementation Details

`DM_PROBE=module:offset` parses entries, locating target instructions within loaded module spaces [dm/host/probe.c:1-25](). 

- **Trampoline Execution**: The host replaces the target instruction with a breakpoint trap and allocates a trampoline slot. When hit, register contexts are extracted, general-purpose registers and pointed strings are logged via `probe_str()`, and execution resumes [dm/host/probe.c:20-97]().
- **Memory Dumps**: `DM_PROBE_DUMP` automatically dumps specified ranges of guest memory to disk upon the first trigger of any probe [dm/host/probe.c:98-99]().

Sources: [dm/host/probe.c:1-99]()

---

## 3. Allocation Profiling and Heap Walking (`DM_PROBE_HEAP`)

To analyze guest memory fragmentation and track dynamic allocations in game engines, `nxnative` includes built-in traversal routines targeting `sead::ExpHeap` and frame heap structures [dm/host/probe.c:27-78]().

- **Heap Configuration**: Controlled via environment variables (`DM_PROBE_HEAP`, `DM_PROBE_HEAPFRAME`, `DM_PROBE_HEAPWORDS`, `DM_PROBE_HEAPRAW`), the profiler adapts to different SDK layout versions (e.g., Super Mario Bros. Wonder vs. Breath of the Wild) [dm/host/probe.c:27-37]().
- **List Traversal**: `probe_heapwalk()` reads heap node metadata via `vm_read_overwrite()`, walking free and used block doubly linked lists (`+0x14` node offset) to calculate total allocated sizes, alignment padding, and block addresses [dm/host/probe.c:47-77]().

Sources: [dm/host/probe.c:27-78]()

---

## 4. Headless Binary Analysis with Ghidra

To reverse-engineer unexported functions, virtual method tables (vtables), and SDK calls, the codebase integrates headless Ghidra automation through `dm/tools/ghidra/Decompile.java`.

Diagram: Headless Decompilation Sequence
```mermaid
sequenceDiagram
    participant CLI as "ShellScript"
    participant Headless as "analyzeHeadlessGhidra"
    participant Script as "Decompile.java"
    participant Prog as "GhidraProgramListing"

    CLI->>Headless: "Invoke analyzeHeadless with -postScript Decompile.java"
    Headless->>Script: "Initialize run()"
    Script->>Prog: "Clear erroneous non-returning flags on nn::os imports"
    Script->>Prog: "Fix disassembly flow via fixFlow()"
    Script->>Prog: "Resolve target addresses / create functions via @off"
    Script->>Headless: "Decompile Function via DecompInterface"
    Headless->>CLI: "Print C pseudocode output to stdout"
```

### Script Mechanics

The `Decompile.java` automation script resolves common analysis artifacts:
- **Non-Returning Flag Corrections**: Clears incorrect non-returning attributes assigned by default to system imports to preserve control flow graphs.
- **Flow Reconstruction (`fixFlow`)**: Iterates through instructions following target addresses, clearing incorrect fall-through overrides and forcing disassembly past call boundaries.
- **Vtable Function Creation**: Forces function entry point generation at target addresses, bypassing missing symbol definitions in C++ titles.

Sources: [docs/agents/05-debugging.md:18-32](), [dm/tools/ghidra/Decompile.java:1-60]()

---

## 5. Interactive Native Debugging via `lldb`

Because the runtime infrastructure uses `SIGSEGV` signals for memory tracking and write-protection intercepts, standard debuggers catch and halt on these signals unless explicitly configured [docs/agents/05-debugging.md:52]().

### LLDB Configuration Template

Automation scripts under `dbg/` configure `lldb` to ignore memory management signals and set up module-relative breakpoints [docs/agents/05-debugging.md:52-74]():

```python
# Pass through signals used by the host runtime
for sig in ('SIGSEGV', 'SIGBUS', 'SIGUSR1', 'SIGUSR2', 'SIGPIPE'):
    ci.HandleCommand('process handle %s -n false -p true -s false' % sig, res)
```

- **Address Randomization**: Disabled under `lldb` control to maintain stable guest memory addresses across debug runs [docs/agents/05-debugging.md:52]().
- **Dynamic Base Resolution**: Scripts intercept initialization routines to read runtime module bases, enabling static offset breakpoint resolution [docs/agents/05-debugging.md:67-70]().

Sources: [docs/agents/05-debugging.md:50-77]()

---

## 6. Scripted Inputs and Automation (`DM_KEYS`)

To ensure deterministic reproduction of game states and to bypass manual title-screen navigation, the input and scheduling layers support environment-driven automation.

- **Frame-Accurate Timing**: Inputs can be scheduled by exact frame counts (`f2500:A`) using `DM_KEYS` to prevent drift caused by host load fluctuations during shader compilation [docs/agents/05-debugging.md:79-81]().
- **Thread Preemption Control**: Controlled via `hle_thread.c`, `DM_PREEMPT=1` enables preemption approximation, dumping execution yields and starvation statistics upon exit [docs/agents/05-debugging.md:82]().

Sources: [docs/agents/05-debugging.md:78-83]()

---

## 7. Bug Report Collection (`scripts/bug_report.py`)

When reporting issues or capturing diagnostic telemetry, developers use `scripts/bug_report.py` to bundle configuration files, logs, and metadata into a secure archive without leaking proprietary game binaries or keys [scripts/bug_report.py:1-132]().

- **Allow-List Filtering**: The script reads exclusively from an allow-list (`ALLOWED`), ignoring raw ROMs, NSOs, NCA files, compiled Metal libraries (`.metallib`), and save states [scripts/bug_report.py:25-36]().
- **Redaction**: `redact()` automatically replaces absolute user home directory paths with `~` and drops any text lines matching encryption key patterns (`KEY_LINE`, `KEY_LINE2`) [scripts/bug_report.py:45-55]().
- **Size Capping**: Large log files exceeding `FILE_CAP` (4 MB) are truncated, preserving the first and last segments with an insertion marker [scripts/bug_report.py:58-77]().

Sources: [scripts/bug_report.py:1-132](), [dm/tools/tests/test_bug_report.py:1-114]()

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/gfx/tests/test_dmsh_ampere_alu.py](dm/gfx/tests/test_dmsh_ampere_alu.py)
- [dm/third_party/ryujinx/README.md](dm/third_party/ryujinx/README.md)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereAlu.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereAlu.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereMem.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereMem.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs)

</details>



## Purpose and Scope

The `nxnative` repository vendors several third-party libraries and tool binaries under `dm/third_party/` [dm/third_party/README.md:1-3]() to maintain a self-contained build environment without external package manager dependencies during compilation. Each vendored component retains its original license and resides in a dedicated subdirectory [dm/third_party/README.md:1-3](). This page documents the specific roles, implementation integrations, usage pathways, and licensing terms for each dependency: `bcdec`, `libdeflate`, `libvpx`, `dav1d`, `stb_vorbis`, the Ryujinx shader translation components (`Ryujinx.Graphics.Shader`, `Ryujinx.Common`, `Spv.Generator`), `flip`, and `vulkan-headers`.

Sources: [dm/third_party/README.md:1-3]()

---

## 1. Texture Decompression (`bcdec`)

### Role and Implementation
`bcdec` is a single-header library (`bcdec.h`) providing low-overhead CPU-based decompression for block-compressed (BC) texture formats [dm/third_party/README.md:7](). In `nxnative`, it is integrated into the graphics pipeline via `dm/gfx/tex/nvn_bcdec.c` [dm/third_party/README.md:7](). When host graphics hardware or the Metal backend lacks native support for certain compressed texture formats requested by the guest application, `bcdec` unpacks the texel blocks on the CPU into a compatible layout.

### Licensing
- **Version**: `0.985` (upstream commit `80859ed`), unmodified [dm/third_party/README.md:7]()
- **License**: MIT or Unlicense (found at `dm/third_party/bcdec/LICENSE`) [dm/third_party/README.md:7]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["TextureDecompressionFallback"] --> B["CPUBasedBlockUnpacking"]
    end
    subgraph CodeEntitySpace
        B --> C["nvn_bcdec_c[\"dm/gfx/tex/nvn_bcdec.c\"]"]
        C --> D["bcdecHeader[\"dm/third_party/bcdec/bcdec.h\"]"]
    end
```
Sources: [dm/third_party/README.md:5-7]()

---

## 2. Resource Decompression (`libdeflate`)

### Role and Implementation
`libdeflate` is a high-performance library for DEFLATE, zlib, and gzip compression and decompression. Within `nxnative`, only the five decompression-related source files are compiled and linked [dm/third_party/README.md:9]() via `dm/host/Makefile` [dm/third_party/README.md:9](). It is invoked by `dm/host/hle_tact.c` [dm/third_party/README.md:9]() to decode compressed resource blocks and asset archives packaged within game ROMs.

### Licensing
- **Version**: Upstream commit `92e6a0d`, unmodified [dm/third_party/README.md:9]()
- **License**: MIT (found at `dm/third_party/libdeflate/COPYING`) [dm/third_party/README.md:9]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["GameResourceBlockDecoding"] --> B["ZlibDeflateDecompression"]
    end
    subgraph CodeEntitySpace
        B --> C["hleTactC[\"dm/host/hle_tact.c\"]"]
        C --> D["libdeflateSource[\"dm/third_party/libdeflate/\"]"]
    end
```
Sources: [dm/third_party/README.md:9]()

---

## 3. Video and Audio Decoders (`libvpx`, `dav1d`, & `stb_vorbis`)

### Role and Implementation
Game titles frequently package cutscenes and movies using WebM or MP4 containers containing VP8/VP9/AV1 video streams and Ogg Vorbis or AAC audio tracks. `nxnative` handles these streams through dedicated third-party decoders:
- **`libvpx`**: Provides the VP8 and VP9 decoder implementations (`dm/host/hle_movie.c`, `dm/host/hle_codec_video.c`) [dm/third_party/README.md:10](). A custom build configuration compiles source files required for decoder-only operation into static libraries via `dm/host/Makefile` [dm/third_party/README.md:10]() for both macOS and iOS targets.
- **`dav1d`**: Provides the AV1 decoding path (`hle_movie_av1.c`, `dm/host/hle_codec_video.c`) for platforms or hardware configurations where native hardware decoders (such as Apple VideoToolbox) are bypassed or unavailable [dm/host/hle_codec_video.c:40-43]().
- **`stb_vorbis`**: A single-file Ogg Vorbis decoder (`stb_vorbis.c`) [dm/third_party/README.md:11, dm/third_party/stb_vorbis/README.md:1-3](). Included directly in `dm/host/hle_movie.c` [dm/third_party/README.md:11, dm/third_party/stb_vorbis/README.md:1-3]() with push-data API configurations (`STB_VORBIS_NO_STDIO`, `STB_VORBIS_NO_PULLDATA_API`, and `STB_VORBIS_NO_INTEGER_CONVERSION`) to parse raw audio packets from movie streams [dm/third_party/stb_vorbis/README.md:1-2]().

### Licensing
- **`libvpx`**: v1.17.0 (upstream commit `6df3ec3`), unmodified [dm/third_party/README.md:10](). Licensed under BSD 3-Clause with explicit patent grant in `libvpx/PATENTS` [dm/third_party/README.md:10]().
- **`dav1d`**: Vendored upstream sources under `dm/third_party/dav1d/`. Licensed under BSD 2-Clause.
- **`stb_vorbis`**: Version 1.22 (upstream commit `1ee679c`), unmodified [dm/third_party/README.md:11, dm/third_party/stb_vorbis/README.md:1-3](). Licensed under MIT or Public Domain [dm/third_party/README.md:11, dm/third_party/stb_vorbis/README.md:1-3]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["CinematicPlayback"] --> B["VP9VideoDecoding"]
        A --> C["AV1VideoDecoding"]
        A --> D["OggVorbisAudioDecoding"]
    end
    subgraph CodeEntitySpace
        B --> E["hleMovieC[\"dm/host/hle_movie.c\"]"]
        C --> F["hleMovieAv1C[\"dm/host/hle_movie_av1.c\"]"]
        D --> E
        E --> G["libvpxArchive[\"dm/third_party/libvpx/\"]"]
        F --> H["dav1dArchive[\"dm/third_party/dav1d/\"]"]
        E --> I["stbVorbisSrc[\"dm/third_party/stb_vorbis/stb_vorbis.c\"]"]
    end
```
Sources: [dm/third_party/README.md:10-11](), [dm/third_party/stb_vorbis/README.md:1-2](), [dm/host/hle_codec_video.c:40-43]()

---

## 4. Shader Translator Binaries (`Ryujinx`)

### Role and Implementation
To convert original Nintendo Switch shaders (Maxwell/Ampere SASS and proprietary containers) into standard intermediate representations and compile them for Apple Silicon via Metal Shading Language (MSL), `nxnative` incorporates a specialized vendored subset of the Ryujinx graphics shader toolchain (`Ryujinx.Graphics.Shader`, `Ryujinx.Common`, and `Spv.Generator`) under `dm/third_party/ryujinx/` [dm/third_party/ryujinx/README.md:1-3]().

The translator tool `dmsh_xlate` relies on these assemblies to parse shader microcode, handle bindless eliminations, support Ampere architecture instructions (`InstEmitAmpereAlu.cs`, `InstEmitAmpereMem.cs`), manage resource bindings (`ResourceManager.cs`, `ShaderProperties.cs`), and emit optimized SPIR-V [dm/third_party/ryujinx/README.md:20](). Key technical adaptations (`nxnative`) include:
- **Ampere & Texture Fixes**: Non-constant texture offsets translated via `OpCompositeConstruct`, robust bindless handle phi traversal in `BindlessElimination.cs`, and 1D texture buffer remapping [dm/third_party/ryujinx/README.md:5-12]().
- **Metal Uniform Bounds**: `TranslationFlags.MetalUniformBounds` enforced via `ShaderProperties.cs` and `Instructions.cs` to ensure reads past uniform binding sizes return zero on Metal [dm/third_party/ryujinx/README.md:18, dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs:18-22]().
- **Image Atomics**: `TranslationFlags.MetalImageAtomics` bound checking for native Metal 3.1 texture image atomics [dm/third_party/ryujinx/README.md:16, dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs:13-14]().

### Licensing
- **Version**: Ryujinx 1.3.2 subset with local `nxnative` patches [dm/third_party/ryujinx/README.md:1-21]()
- **License**: MIT (found in `dm/third_party/ryujinx/LICENSE.txt`) [dm/third_party/ryujinx/README.md:21]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["ShaderTranslationPipeline"] --> B["AmpereAndMaxwellInstructionEmitting"]
        B --> C["MetalUniformAndAtomicBoundEnforcement"]
    end
    subgraph CodeEntitySpace
        B --> D["InstEmitAmpereAluCs[\"dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereAlu.cs\"]"]
        B --> E["InstEmitAmpereMemCs[\"dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereMem.cs\"]"]
        C --> F["ResourceManagerCs[\"dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs\"]"]
        C --> G["ShaderPropertiesCs[\"dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs\"]"]
        C --> H["TranslationFlagsCs[\"dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs\"]"]
    end
```
Sources: [dm/third_party/ryujinx/README.md:1-21](), [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs:1-23]()

---

## 5. Image Quality Metric (`flip`)

### Role and Implementation
NVIDIA FLIP (`flip`) is an image difference metric modeling human visual perception, utilized within the `nxnative` verification and test harness (`dm/verify/gfxq/`) to measure graphical rendering fidelity against reference captures [dm/third_party/README.md:8](). The directory contains `FLIP.h` and command-line utility source under `tool/` [dm/third_party/README.md:8](). Additionally, it incorporates single-header helper libraries (`stb_image.h`, `stb_image_write.h`, and `tinyexr.h`) [dm/third_party/README.md:16]().

### Licensing
- **License**: BSD 3-Clause (found at `dm/third_party/flip/LICENSE`) [dm/third_party/README.md:8]()

Sources: [dm/third_party/README.md:8, 16]()

---

## 6. Vulkan Headers (`vulkan-headers`)

### Role and Implementation
For non-NVN titles or auxiliary Vulkan guest backends (`dm/gfx/vk/hle_vk.m`, `vk_shaders.py`), `nxnative` vendors standard Khronos Vulkan header definitions under `dm/third_party/vulkan-headers/`. These headers provide constants, structures, and function prototypes required for interoperability and translation tooling without relying on host SDK installations.

### Licensing
- **License**: Apache 2.0 (found in `dm/third_party/vulkan-headers/LICENSE.txt`)

Sources: [dm/third_party/README.md:1-13]()

---

## 7. Licensing Summary Table

| Directory / Component | Role / Usage | Version | License |
|---|---|---|---|
| `bcdec/` | CPU texture block decompression (`dm/gfx/tex/nvn_bcdec.c`) [dm/third_party/README.md:7]() | 0.985 (`80859ed`) [dm/third_party/README.md:7]() | MIT / Unlicense [dm/third_party/README.md:7]() |
| `dav1d/` | AV1 video decoding fallback (`dm/host/hle_movie_av1.c`) [dm/host/hle_codec_video.c:40-43]() | Upstream vendored | BSD 2-Clause |
| `flip/` | Image difference metric for visual verification (`dm/verify/gfxq/`) [dm/third_party/README.md:8]() | Unrecorded [dm/third_party/README.md:8]() | BSD 3-Clause [dm/third_party/README.md:8]() |
| `libdeflate/` | Zlib/resource block decompression (`dm/host/hle_tact.c`) [dm/third_party/README.md:9]() | `92e6a0d` [dm/third_party/README.md:9]() | MIT [dm/third_party/README.md:9]() |
| `libvpx/` | VP8/VP9 video movie decoding (`dm/host/hle_movie.c`) [dm/third_party/README.md:10]() | v1.17.0 (`6df3ec3`) [dm/third_party/README.md:10]() | BSD 3-Clause + Patents [dm/third_party/README.md:10]() |
| `stb_vorbis/` | Ogg Vorbis audio decoding (`dm/host/hle_movie.c`) [dm/third_party/README.md:11]() | 1.22 (`1ee679c`) [dm/third_party/README.md:11]() | MIT / Public Domain [dm/third_party/README.md:11]() |
| `ryujinx/` | Shader translation toolchain (`dm/gfx/tools/dmsh_xlate`) [dm/third_party/README.md:12]() | 1.3.2 subset [dm/third_party/ryujinx/README.md:1-3]() | MIT [dm/third_party/ryujinx/README.md:21]() |
| `vulkan-headers/` | Vulkan API type definitions for guest backends (`dm/gfx/vk/`) | Khronos upstream | Apache 2.0 |

Sources: [dm/third_party/README.md:5-13](), [dm/host/hle_codec_video.c:40-43](), [dm/third_party/ryujinx/README.md:1-21]()

---

# Page: Regression Harness, Benchmarks and CI

# Regression Harness, Benchmarks and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [dm/games/0100535012974000/smoke.tsv](dm/games/0100535012974000/smoke.tsv)
- [dm/games/01007EF00011E000/bench.tsv](dm/games/01007EF00011E000/bench.tsv)
- [dm/games/01007EF00011E000/smoke.tsv](dm/games/01007EF00011E000/smoke.tsv)
- [dm/games/0100CD801CE5E000/README.md](dm/games/0100CD801CE5E000/README.md)
- [dm/games/0100CE4010AAC000/README.md](dm/games/0100CE4010AAC000/README.md)
- [dm/games/0100F2C0115B6000/smoke.tsv](dm/games/0100F2C0115B6000/smoke.tsv)
- [dm/gfx/tests/t_dlss_mfx.m](dm/gfx/tests/t_dlss_mfx.m)
- [dm/gfx/tests/t_dlss_scaler.m](dm/gfx/tests/t_dlss_scaler.m)
- [dm/gfx/tests/t_upscaler_mfx.m](dm/gfx/tests/t_upscaler_mfx.m)
- [dm/gfx/tools/shader_regressions.py](dm/gfx/tools/shader_regressions.py)
- [dm/tools/impact_map.tsv](dm/tools/impact_map.tsv)
- [dm/tools/lint_c_baseline.tsv](dm/tools/lint_c_baseline.tsv)
- [dm/tools/lint_python_baseline.tsv](dm/tools/lint_python_baseline.tsv)
- [dm/tools/tests/test_bench.py](dm/tools/tests/test_bench.py)
- [dm/tools/tests/test_docs.py](dm/tools/tests/test_docs.py)
- [dm/tools/tests/test_regress.py](dm/tools/tests/test_regress.py)
- [dm/tools/tests/test_shader_regressions.py](dm/tools/tests/test_shader_regressions.py)
- [docs/agents/06-dev-loop.md](docs/agents/06-dev-loop.md)
- [scripts/bench.py](scripts/bench.py)
- [scripts/regress.py](scripts/regress.py)

</details>



This page documents the technical architecture and operation of the regression testing harness (`scripts/regress.py`), the benchmarking suite (`scripts/bench.py`), change impact mapping (`dm/tools/impact_map.tsv`), code quality enforcement (linting baselines), cache utilities, and GitHub Actions continuous integration workflows. These components ensure cross-title stability, performance parity, and build reliability across the `nxnative` codebase [scripts/regress.py:1-4]().

---

## 1. Regression Harness (`scripts/regress.py`)

The regression harness (`scripts/regress.py`) compares a `BASELINE` revision against a `CANDIDATE` revision (which can be a git revision or the active worktree) across every game build available on the test machine [scripts/regress.py:1-24](). It operates without game data or proprietary keys on CI, restricting its outputs to numerical reports, hashes, shader keys, normalized `[RED]` diagnostic messages, and frame timings [scripts/regress.py:2-4]().

### Subcommands and Execution Flow

The script accepts several subcommands invoked via `python3 scripts/regress.py <command>` [scripts/regress.py:6-13]():
- `check`: Runs static shader chain verification and full or quick runtime smoke tests.
- `baseline`: Generates or updates the recorded baseline reports and validates files.
- `chain`: Executes static shader translation checks without launching games [scripts/regress.py:8]().
- `usage`: Extracts a game's usage manifest (`dm/games/<id>/usage.tsv` via `dm/tools/usage.py`) [scripts/regress.py:9]().
- `impact`: Determines which game profiles are affected by a git range (`<base>..<head>` or `<commit>`) using `dm/tools/impact_map.tsv` [scripts/regress.py:10]().
- `list`: Reports discovered games, active routes, stored baselines, and the last green chain [scripts/regress.py:11]().
- `capture`: Records a route's target frame capture and quantifies replay noise [scripts/regress.py:12]().
- `replay`: Replays captured frames across two revisions using `dm/gfx/tests/nvn_replay` [scripts/regress.py:13]().

Revisions are checked out independently into isolated git worktrees located at `<root>/trees/<id>`, ensuring that candidate and baseline host binaries, rewriters, and translation chains do not contaminate each other [scripts/regress.py:21-23]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Developer Request: check regress"] --> B["Command: scripts/regress.py check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["regress.py:main()"]
        C --> D["regress.py:git_worktree()"]
        D --> E["regress.py:run_chain()"]
        D --> F["regress.py:run_smoke()"]
        E --> G["dm/gfx/tools/dmsh_build.py"]
        F --> H["tools/dmhost"]
    end

    style NaturalLanguageSpace fill:none
    style CodeEntitySpace fill:none
```
*Figure 1: Bridging natural language regression requests to `scripts/regress.py` execution functions.*

Sources: `scripts/regress.py:1-48`, `dm/tools/tests/test_regress.py:1-52`

---

## 2. Harness Routes and Manifests (`smoke.tsv`, `validated.tsv`, `usage.tsv`, `impact_map.tsv`)

Game-specific validation relies on tab-separated value (TSV) manifests stored within each game's profile directory (`dm/games/<id>/`).

### Smoke Routes (`smoke.tsv`)
A smoke route file (`dm/games/<id>/smoke.tsv`) defines runtime test parameters [scripts/regress.py:42-44]():
- `save`: Directory relative to the NSP folder (`run` points to `<id>_build/run/save`, `new` provides an empty directory) [scripts/regress.py:44]().
- `keys`: Scripted button presses (`DM_KEYS`) [scripts/regress.py:44]().
- `secs`: Total runtime duration for the full test run [scripts/regress.py:44]().
- `quick`: Duration for quick boot runs (default 60 seconds) [scripts/regress.py:44]().
- `reach`: Target frame number and maximum allowable seconds (`<frame>@<seconds>`) [scripts/regress.py:44]().
- `window`: Frame-time verification window (`<start> <length>`) [scripts/regress.py:44]().
- `shots`: Comma-separated list of screenshot timestamps [scripts/regress.py:44]().
- `hang`: Seconds without frame progression before triggering a hang watchdog (default 20 seconds) [scripts/regress.py:44]().
- `prebuild`: Pipeline prebuild setting (`on` or `off`) [scripts/regress.py:44]().
- `capture`: Frame index targeted by `scripts/regress.py capture` [scripts/regress.py:44]().

### Validated Baselines (`validated.tsv`)
Successful test runs record validation records into `dm/games/<id>/validated.tsv` [scripts/regress.py:14-15](). Each row logs test modes (`quick`, `full`), the active shader chain hash (`chain`), git commit SHA (`commit`), run date, machine model, and macOS version [scripts/regress.py:15-16]().

### Impact Mapping (`dm/tools/impact_map.tsv`)
The impact map (`dm/tools/impact_map.tsv`) links source code file globs and function patterns to game usage patterns, powering `scripts/regress.py impact` [dm/tools/impact_map.tsv:1-10]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        I["Source File Modification"] --> J["Impact Analysis Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        J --> K["scripts/regress.py:cmd_impact()"]
        K --> L["dm/tools/usage.py:load_impact_map()"]
        L --> M["dm/tools/impact_map.tsv"]
        M --> N["Match File Glob / Function Regex"]
        N --> O["Output Affected Game Manifests"]
    end

    style NaturalLanguageSpace fill:none
    style CodeEntitySpace fill:none
```
*Figure 2: Data flow for change impact analysis via `impact_map.tsv` and `usage.py`.*

Sources: `scripts/regress.py:1-48`, `dm/tools/impact_map.tsv:1-35`, `dm/tools/tests/test_regress.py:53-87`

---

## 3. Benchmarking Suite (`scripts/bench.py`)

The benchmark script (`scripts/bench.py`) performs repeatable performance profiling of title builds on macOS hosts [scripts/bench.py:1-15](). It isolates game state by copying a reference save directory and feeding deterministic input sequences (`DM_KEYS`) [scripts/bench.py:86-90]().

### Execution Structure and Variants
It parses per-route configurations from `dm/games/<id>/bench.tsv`, specifying route names, input keys, window start times, and measurement durations [scripts/bench.py:33-43]().

Variants (`--variant 'label:KEY=VALUE,...'`) allow comparative evaluation under identical workloads [scripts/bench.py:8-11](). Key variants include:
- `host=<path>`: Tests alternative host binaries [scripts/bench.py:9]().
- `msl=<folder>`: Tests alternate Metal Shading Language shader libraries [scripts/bench.py:9]().
- `shmap=<file>`: Uses alternative shader translation maps [scripts/bench.py:9]().
- `patched=<folder>`: Evaluates alternate rewriter module outputs [scripts/bench.py:9]().
- `pso=<folder>`: Substitutes pipeline state object (PSO) archives [scripts/bench.py:9]().

### Frame Timing Analysis and Percentiles
The host emits per-frame metrics (`DM_NVN_TSV`), tracking frame intervals, presentation status, and GPU execution times [scripts/bench.py:50-65](). The benchmarking engine computes nearest-rank percentiles (`p50`, `p95`, `p99`, `max`) and detects frame delivery spikes (`over_budget`, capturing frames exceeding 1.5× target frame time budgets) [scripts/bench.py:45-73]().

Sources: `scripts/bench.py:1-100`, `dm/tools/tests/test_bench.py:1-97`

---

## 4. Code Quality: Lint Baselines and Checks

To maintain strict code standards across the codebase, automated linters enforce compliance against versioned baselines.

### C/C++ Linting (`dm/tools/lint_c.py`)
Integrates `clang-tidy` checks against a ratcheted baseline stored in `dm/tools/lint_c_baseline.tsv` [dm/tools/lint_c_baseline.tsv:1-4](). Pull requests are held to the baseline threshold and cannot introduce new linter findings [dm/tools/lint_c_baseline.tsv:1-3](). Findings can be updated via `python3 dm/tools/lint_c.py tidy --update` or explicitly silenced on individual lines using `// NOLINT(<check>)` with a justification [dm/tools/lint_c_baseline.tsv:1-3]().

### Python Linting (`dm/tools/lint_python.py`)
Enforces static type correctness and style across all Python automation scripts, referencing `dm/tools/lint_python_baseline.tsv` [dm/tools/lint_python_baseline.tsv:1-2](). Type checking through pyright and related linters ensures script reliability across rewriter and shader translation pipelines [dm/tools/lint_python_baseline.tsv:1-37]().

Sources: `dm/tools/lint_c_baseline.tsv:1-106`, `dm/tools/lint_python_baseline.tsv:1-37`, `CONTRIBUTING.md:29-30`

---

## 5. GitHub Actions Workflows and Cache Management

### Cache Maintenance
During intensive translation and regression testing, compiled Metal pipelines and metallib caches can accumulate stale artifacts. Scripts such as `scripts/clean_metal_cache.py` purge expired or invalidated device shader caches.

### GitHub Actions Continuous Integration
Continuous integration pipelines on GitHub Actions validate host unit tests, CPU-only graphics tests, and tool correctness suites on standard runners [CONTRIBUTING.md:29-30](). Because standard GitHub Actions runners lack Metal 4 hardware acceleration, GPU-dependent integration tests and regression harness smoke tests are executed locally on Apple Silicon development hardware using `make -C dm/gfx/tests GAME=<id> run` and `scripts/regress.py` [CONTRIBUTING.md:29-30]().

Sources: `scripts/clean_metal_cache.py:1-30`, `CONTRIBUTING.md:28-30`

---

# Page: Fuzzing and Parser Robustness

# Fuzzing and Parser Robustness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/010015100B514000/README.md](dm/games/010015100B514000/README.md)
- [dm/games/010015100B514000/game.tsv](dm/games/010015100B514000/game.tsv)
- [dm/gfx/tools/uepak.py](dm/gfx/tools/uepak.py)
- [dm/host/hle_fs.c](dm/host/hle_fs.c)
- [dm/host/romfs_image.h](dm/host/romfs_image.h)
- [dm/host/tests/t_fs.c](dm/host/tests/t_fs.c)
- [dm/host/tests/t_fs_case.c](dm/host/tests/t_fs_case.c)
- [dm/host/tests/t_fs_stub.c](dm/host/tests/t_fs_stub.c)
- [dm/tools/fuzz/corpus/nacp/title-bomb.bin](dm/tools/fuzz/corpus/nacp/title-bomb.bin)
- [dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin](dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin)
- [dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak](dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak)
- [dm/tools/fuzz/fuzz_nacp.py](dm/tools/fuzz/fuzz_nacp.py)
- [dm/tools/fuzz/fuzzlib.py](dm/tools/fuzz/fuzzlib.py)
- [dm/tools/fuzz/known.tsv](dm/tools/fuzz/known.tsv)
- [dm/tools/nacp.py](dm/tools/nacp.py)
- [dm/tools/romfs.py](dm/tools/romfs.py)
- [dm/tools/tests/test_nsp_space.py](dm/tools/tests/test_nsp_space.py)
- [dm/tools/tests/test_romfs_read.py](dm/tools/tests/test_romfs_read.py)
- [dm/tools/tests/test_split_unreadable.py](dm/tools/tests/test_split_unreadable.py)
- [dm/tools/tests/test_uepak_iostore.py](dm/tools/tests/test_uepak_iostore.py)
- [dm/tools/tests/test_uepak_key.py](dm/tools/tests/test_uepak_key.py)
- [dm/tools/tests/test_uepak_legacy_key.py](dm/tools/tests/test_uepak_legacy_key.py)

</details>



## Purpose and Scope
This page details the fuzzing infrastructure, parser hardening strategies, and regression testing frameworks located under `dm/tools/fuzz/` and related tool directories. Because `nxnative` relies on Python-based parsers to ingest untrusted Nintendo Switch container formats and game archives (such as NSPs, NCAs, NACP control files, SARC archives, Criterion Bundle 2 files, and Unreal/Sumo package assets), container parsers are explicitly hardened against malformed input, recursion depth exhaustion, buffer over-reads, and memory allocation bombs.

---

## 1. Fuzzing Architecture and Harness Runner (`fuzzlib.py`)

The core execution engine for file-parser fuzz harnesses is defined in `[dm/tools/fuzz/fuzzlib.py]`. It manages input mutation engines (supporting both `atheris` via libFuzzer and a built-in blind random engine), enforces strict execution timeouts via `TIMEOUT`, and computes structured exception signatures to track distinct parser failures.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    A["FuzzingRunner"] -->|"Invokes Check"| B["fuzzlib.main"]
    B -->|"Writes Temp Input"| C["fuzzlib.InputFile"]
    C -->|"Feeds Bytes"| D["ParserModule"]
    D -->|"Catches Exception"| E["fuzzlib.signature"]
    E -->|"Matches Pattern"| F["known.tsv"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space mapping to code entities in the fuzzing runner framework (`fuzzlib.py`).*

Sources: `[dm/tools/fuzz/fuzzlib.py:1-130]()`

---

## 2. Allocation Guards and Memory Bomb Prevention

To prevent malformed length declarations or recursive archive nesting from causing denial-of-service via excessive RAM usage, `fuzzlib.guard()` monkey-patches critical allocation primitives across target modules before execution.

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]
    A["UntrustedInputBytes"] -->|"Parsed by"| B["_guarded_bytearray"]
    A -->|"Decompressed via"| C["lz4.block.decompress"]
    A -->|"Inflated via"| D["zlib.decompress"]
    B -->|"Checked against"| E["fuzzlib.allowed"]
    C -->|"Checked uncompressed_size"| E
    D -->|"Checked inflated size"| E
    E -->|"Exceeds limit"| F["Oversized"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 2: Memory allocation boundary enforcement pipeline preventing vector-based memory exhaustion.*

The guard checks that no single allocation or decompression target exceeds `allowed(n)`, defined as the maximum of 16 MiB or 256 bytes per input byte:

```python
def allowed(n):
    return max(16 << 20, 256 * n)
```
Sources: `[dm/tools/fuzz/fuzzlib.py:56-94]()`

---

## 3. Specific Harnesses and Target Parsers

### NACP Control Data Parser (`nacp.py`)
The NACP parser reads application metadata, display versions, and supported languages from `control.nacp`. Newer SDKs compress the title area using a `u16` size followed by a raw deflate stream. The fuzz harness `[dm/tools/fuzz/fuzz_nacp.py]` ensures that malformed deflate payloads, invalid size headers, or truncated inputs result in clean rejections (`''` for strings, `[]` for lists) rather than unhandled exceptions or infinite decompression loops.

Sources: `[dm/tools/nacp.py:14-30]`, `[dm/tools/fuzz/fuzz_nacp.py:1-42]()`

### Shader Splitter and Archive Containers (`shader_split.py`)
Parser robustness in `shader_split.py` and its test suites (`[dm/tools/tests/test_split_bnd2.py]`, `[dm/tools/tests/test_split_nesting.py]`, and `[dm/gfx/tests/test_sumo.py]`) covers several complex archive formats:
- **Criterion Bundle 2 (`bnd2`)**: Validates block compression flags, zlib stream integrity, resource table offsets, and strict bounds checking to prevent table entries from overlapping header regions or pointing outside the file.
- **SARC and Yaz0 Nested Archives**: Implements cumulative expansion budgets (stopping recursion if archive members expand to more than 16 times the original file size) to thwart recursive ZIP/Yaz0 decompression bombs.
- **Sumo Descriptors**: Validates offset alignment, version bounds, and shader stage markers in loose and compressed stream layouts.

Sources: `[dm/tools/tests/test_split_bnd2.py:37-123]`, `[dm/tools/tests/test_split_nesting.py:40-76]`, `[dm/gfx/tests/test_sumo.py:67-134]()`

---

## 4. Regression Corpora and Known Issues (`known.tsv`)

Discovered parser findings and regression test cases are archived under `dm/tools/fuzz/corpus/`. The registry file `[dm/tools/fuzz/known.tsv]` tracks open findings, associating harness names, signature glob patterns, input corpus files, and corresponding issue descriptions. Fuzzing engines skip inputs matching known signature patterns to focus on novel vulnerabilities, while the test suite runner replays them to ensure fixed parsers do not regress.

Sources: `[dm/tools/fuzz/known.tsv:1]`, `[dm/tools/fuzz/corpus/nacp/title-bomb.bin]`, `[dm/tools/fuzz/corpus/shader_split/sarc-fanout.bin]`, `[dm/tools/fuzz/corpus/uepak/negative-entry-offset.pak]()`

---

# Page: Glossary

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