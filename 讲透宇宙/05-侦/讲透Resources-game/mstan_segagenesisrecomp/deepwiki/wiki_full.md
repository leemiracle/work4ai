# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE.md](LICENSE.md)
- [PRINCIPLES.md](PRINCIPLES.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/src/main_genesis.c](recompiler/src/main_genesis.c)
- [sonicthehedgehog/boot_smoke_baseline.json](sonicthehedgehog/boot_smoke_baseline.json)
- [tools/audit_runner_purity.py](tools/audit_runner_purity.py)
- [tools/boot_smoke.py](tools/boot_smoke.py)
- [tools/package_release.py](tools/package_release.py)

</details>



`segagenesisrecomp` is a static ahead-of-time (AOT) M68K recompiler paired with a clean-room native runtime designed to execute Sega Genesis, Mega Drive, and Sega CD titles. By translating 68000 assembly into optimized native C code and combining it with a standalone hardware-emulated runtime (including a custom VDP, YM2612 FM synthesis via `ymfm`, Z80 emulation via `superzazu/z80`, and cooperative fiber scheduling), the framework enables modern platform features—such as adaptive widescreen rendering, state snapshots, rewind, netplay, and high-performance execution without relying on closed-source emulator cores [README.md:11-25] [THIRD-PARTY-LICENSES.md:8-21] [THIRD-PARTY-LICENSES.md:35-36].

Sources: `README.md:11-25`, `THIRD-PARTY-LICENSES.md:8-36`, `CLAUDE.md:7-35`.

---

## 1.1 Architecture & Core Components

The framework is partitioned into two primary phases: an ahead-of-time static translation tool (`GenesisRecomp`) and a real-time execution engine (`runner/`) [README.md:11-15] [recompiler/src/main_genesis.c:3-8]. 

The static recompiler (`recompiler/`) ingests a cartridge ROM (`.bin`/`.md`) along with game configuration files (`game.toml`) and annotation tables to discover function graphs, parse instructions using `m68k-recomp-core`, and emit multi-file C source chunks (`_part00.c` through `_part{N-1}.c`), dispatch tables, and symbol metadata [recompiler/src/main_genesis.c:3-164]. The native runtime (`runner/`) links these generated modules, implementing the host frontend (`SDL2`), system memory buses, the 315-5313 VDP, audio mixing, input mappings, and an always-on telemetry/snapshot ring system [README.md:11-15] [CLAUDE.md:72-78] [THIRD-PARTY-LICENSES.md:10-21].

### Architecture & Code Mapping

Title: "Genesis Recomp Architecture Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ROM["Cartridge ROM image"]
        GameConfig["Game TOML Configuration"]
        StaticTranslator["Static M68K Translator"]
        GeneratedCode["Generated Native C Code"]
        NativeRuntime["Native Clean-Room Runtime"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MainGenesis["recompiler/src/main_genesis.c"]
        RomParser["recompiler/src/rom_parser.c"]
        GameConfigC["recompiler/src/game_config.c"]
        RunnerMain["runner/main.c"]
        RuntimeABI["runner/include/genesis_runtime.h"]
        GlueABI["runner/glue.c"]
    end

    ROM --> MainGenesis
    GameConfig --> GameConfigC
    MainGenesis --> RomParser
    MainGenesis --> GeneratedCode
    GeneratedCode --> NativeRuntime
    
    MainGenesis -.->|"invokes entry"| MainGenesis
    RunnerMain -.->|"links contract"| RuntimeABI
    GlueABI -.->|"implements ABI"| RuntimeABI
```
Sources: `recompiler/src/main_genesis.c:3-164`, `recompiler/CMakeLists.txt:17-23`, `CLAUDE.md:72-78`.

---

## 1.2 Supported Platforms & Titles

The shared engine powers several public title projects, providing tailored integration wrappers while sharing the underlying runtime architecture [README.md:30-41]. Target platforms include standard Sega Genesis cartridges (such as the *Sonic the Hedgehog* trilogy and *Rocket Knight Adventures*) as well as advanced Sega CD / Mega-CD titles (such as *Sonic CD*) which utilize a dual-68000 coordinator and guarded native program catalogs [README.md:11-20] [README.md:37-41].

For setup guides, prerequisites, compilation workflows, and Sega CD BIOS/disc mounting procedures, refer to the child page: **Getting Started** [README.md:25] [README.md:39].

Sources: `README.md:11-41`, `CLAUDE.md:19-35`.

---

## 1.3 Project Layout & Repository Topology

The repository structure isolates the offline recompiler tool from the shared game runner and helper libraries [CLAUDE.md:37-84]. 

### Repository Topology Layout

Title: "Repository File Topology"
```mermaid
graph TD
    subgraph RepoRoot["segagenesisrecomp/"]
        RecompilerDir["recompiler/"]
        RunnerDir["runner/"]
        ToolsDir["tools/"]
        RootDocs["docs/"]
    end

    subgraph RecompilerFiles["Recompiler Implementation"]
        MainGenesis["src/main_genesis.c"]
        RomParser["src/rom_parser.c"]
        GameConfig["src/game_config.c"]
    end

    subgraph RunnerFiles["Shared Native Runner"]
        MainC["main.c"]
        GlueC["glue.c"]
        RuntimeH["include/genesis_runtime.h"]
        ExternalDeps["external/"]
    end

    RecompilerDir --> MainGenesis
    RecompilerDir --> RomParser
    RecompilerDir --> GameConfig
    RunnerDir --> MainC
    RunnerDir --> GlueC
    RunnerDir --> RuntimeH
    RunnerDir --> ExternalDeps
```
Sources: `CLAUDE.md:37-84`, `recompiler/CMakeLists.txt:17-23`.

---

## 1.4 Child Pages and Detailed Sections

For comprehensive guidance on setting up, building, and operating the tooling, or for understanding the project's legal posture and clean-room requirements, navigate to the child pages:

- **[Getting Started](#1.1)** — Setup instructions, prerequisite toolchains, building `GenesisRecomp` and game runners, configuring Sega CD environments, and visual showcases [README.md:25].
- **[Project Principles and Licensing](#1.2)** — Clean-room purity rules (`PRINCIPLES.md`, `audit_runner_purity.py`), PolyForm Noncommercial licensing, third-party component inventories (`THIRD-PARTY-LICENSES.md`), and automated release packaging allowlists (`package_release.py`) [README.md:8-9] [THIRD-PARTY-LICENSES.md:1-5] [tools/package_release.py:3-16].

Sources: `README.md:8-26`, `THIRD-PARTY-LICENSES.md:1-61`, `tools/package_release.py:3-16`.

---

# Page: Getting Started

# Getting Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/SEGA_CD_SETUP.md](docs/SEGA_CD_SETUP.md)
- [docs/SHOWCASE_SOURCES.md](docs/SHOWCASE_SOURCES.md)
- [docs/assets/games/rocket-knight-wide.png](docs/assets/games/rocket-knight-wide.png)
- [docs/assets/games/sonic-1-ultrawide.png](docs/assets/games/sonic-1-ultrawide.png)
- [docs/assets/games/sonic-2-six-player.png](docs/assets/games/sonic-2-six-player.png)
- [docs/assets/games/sonic-3-ultrawide.png](docs/assets/games/sonic-3-ultrawide.png)
- [docs/assets/games/sonic-cd-wide.png](docs/assets/games/sonic-cd-wide.png)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/src/main_genesis.c](recompiler/src/main_genesis.c)
- [tools/package_release.py](tools/package_release.py)

</details>



## Purpose and Scope

This page covers the prerequisites, setup instructions, compilation flows for the recompiler tools and game runners, configuration procedures for Sega CD / Mega-CD titles, and provenance details for framework showcase assets. It serves as the primary technical entry point for developers integrating a new cartridge or setting up a Sega CD recomp workspace.

Sources: [`README.md:1-109](), [`docs/GETTING_STARTED.md:1-88](), [`docs/SEGA_CD_SETUP.md:1-133]()

---

## 1. Prerequisites and Environment Setup

Building the static recompiler and native runners requires a modern C11/C++17 compiler toolchain, CMake, Git, and Python 3.10+. For Windows x64 development, Visual Studio 2022 with the **Desktop development with C++** workload and its integrated CMake tools is standard.

To initialize the workspace and build the recompiler tool core, execute the following configuration and build pipeline inside a developer shell:

```powershell
New-Item -ItemType Directory -Force D:\GenesisDev\Temp | Out-Null
$env:TEMP = 'D:\GenesisDev\Temp'
$env:TMP = $env:TEMP
Set-Location D:\GenesisDev
git clone --recurse-submodules https://github.com/mstan/segagenesisrecomp.git
Set-Location segagenesisrecomp
cmake -S recompiler -B build/recompiler -G 'Visual Studio 17 2022' -A x64
cmake --build build/recompiler --config Release --parallel
```

Sources: [`docs/GETTING_STARTED.md:14-35](), [`recompiler/CMakeLists.txt:1-53]()

---

## 2. Building the Recompiler and Runners

The recompiler pipeline (`GenesisRecomp`) translates Motorola 68000 binary instructions into structured native C translation units. The build system defines specific targets within `recompiler/CMakeLists.txt`:

* `GenesisRecomp`: The primary static recompiler executable (`[recompiler/src/main_genesis.c:84-112]()`), linking the `m68k-recomp-core` timing and decoding model (`[recompiler/CMakeLists.txt:17-23]()`).
* `M68kStepRecomp`: An alternative step-module ABI target utilized by Sega CD native programs and RAM overlays (`[recompiler/CMakeLists.txt:34-37]()`).

### Recompiler Data Flow

```mermaid
graph TD
    subgraph "Execution Space"
    A["ROM File (.md / .bin)"] --> B["rom_parse (rom_parser.c)"]
    C["Game Config (game.toml)"] --> D["game_config_load (game_config.c)"]
    E["Annotations (CSV)"] --> F["annotations_load (annotations.c)"]
    end

    subgraph "Code Entity Space"
    B --> G["GenesisRecomp (main_genesis.c)"]
    D --> G
    F --> G
    G --> H["function_finder.c"]
    H --> I["code_generator.c"]
    I --> J["Emitted TUs (_part*.c, _dispatch.c, _decls.h)"]
    end

    style G fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Recompiler pipeline data flow linking CLI inputs to generated translation units.*

Sources: [`recompiler/CMakeLists.txt:1-52](), [`recompiler/src/main_genesis.c:84-189]()

---

## 3. Sega CD Setup and Toolchain

Sega CD / Mega-CD support is hosted on the `feature/segacd-backend` branch (`[docs/SEGA_CD_SETUP.md:1-10]()`). The reference consumer project is `SonicCDRecomp`, which executes original US Main/Sub 68000 and Z80 programs as strict native code without an interpreter fallback (`[docs/SEGA_CD_SETUP.md:11-20]()`).

### Sega CD Toolchain & Inputs
Users must supply their own qualified US Sonic CD disc image and Model 1 v1.10 BIOS (`[docs/SEGA_CD_SETUP.md:35-47]()`):
* **BIOS**: 131,072 bytes; SHA-256 `807384678ef259494d943eddb6954dfc7069693d0dde0c424e2028488d88e81a`.
* **Disc**: Mixed-mode track layout (`.cue` + `.bin` tracks or `.sgcd` container).

### Sega CD Build Architecture

```mermaid
graph TD
    subgraph "External Media"
    A["US Model 1 BIOS (.bin)"] --> C["tools/build.py"]
    B["Sonic CD Disc (.cue / .bin)"] --> C
    end

    subgraph "Code Entity Space"
    C --> D["catalog-manifest.json"]
    C --> E["SegaCDCoordinator (coordinator.c)"]
    C --> F["SegaCDMachine (machine.c)"]
    E --> G["Main/Sub 68000 & Z80 Native Catalogs"]
    F --> H["rf5c164.c / cdd.c / cdc.c"]
    end

    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Sega CD build orchestration and hardware subsystem mapping.*

Sources: [`docs/SEGA_CD_SETUP.md:1-133](), [`THIRD-PARTY-LICENSES.md:1-37]()

---

## 4. Showcase Screenshots and Asset Provenance

The framework repository and its game ports include verified visual captures demonstrating adaptive ultrawide rendering, multi-character party systems, and native Sega CD execution.

| Asset Filename | Capture Provenance & Validation Context | Source Reference |
|---|---|---|
| `sonic-1-ultrawide.png` | Green Hill Zone rendered at 32:9 with expanded terrain and enemy visibility. | `[docs/SHOWCASE_SOURCES.md:8]()` |
| `sonic-2-six-player.png` | Development validation showing six simultaneous actors (Sonic, Tails, Knuckles, Amy, Mighty, Shadow) in Emerald Hill. | `[docs/SHOWCASE_SOURCES.md:9]()` |
| `sonic-3-ultrawide.png` | Angel Island Zone rendered at 32:9 using custom combined S3K renderer. | `[docs/SHOWCASE_SOURCES.md:10]()` |
| `rocket-knight-wide.png` | Sparkster bridge battle against the tank boss in adaptive widescreen. | `[docs/SHOWCASE_SOURCES.md:11]()` |
| `sonic-cd-wide.png` | Palmtree Panic Stage 1 on the Sega CD backend with original HUD and expanded scenery. | `[docs/SHOWCASE_SOURCES.md:12-13]()` |

Sources: [`README.md:43-108](), [`docs/SHOWCASE_SOURCES.md:1-49]()

---

# Page: Project Principles and Licensing

# Project Principles and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE.md](LICENSE.md)
- [PRINCIPLES.md](PRINCIPLES.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/src/main_genesis.c](recompiler/src/main_genesis.c)
- [sonicthehedgehog/boot_smoke_baseline.json](sonicthehedgehog/boot_smoke_baseline.json)
- [tools/audit_runner_purity.py](tools/audit_runner_purity.py)
- [tools/boot_smoke.py](tools/boot_smoke.py)
- [tools/package_release.py](tools/package_release.py)

</details>



## Purpose and Scope

This section establishes the engineering rules, code purity boundaries, licensing posture, and release packaging controls that govern `segagenesisrecomp`. The project enforces strict clean-room recompiler rules (`PRINCIPLES.md`), automated runner purity audits (`tools/audit_runner_purity.py`), a PolyForm Noncommercial licensing model for release binaries, and programmatic release packaging allowlists (`tools/package_release.py`, `RELEASING.md`). 

---

## 1. Clean-Room and Debugging Principles (`PRINCIPLES.md`)

The operational philosophy of the project is defined in `PRINCIPLES.md` [PRINCIPLES.md:1-272] and is structured around absolute determinism, empirical state comparisons, and zero tolerance for speculative fixes or stubbing.

### Core Philosophy and State-Driven Debugging
* **State Over Theory**: When host and target behaviors diverge, system states diverge. Debugging must always reduce to capturing, comparing, and locating the first divergence in time [PRINCIPLES.md:28-36].
* **No Stubs (Absolute Rule)**: If execution encounters unknown or ungenerated code, execution must halt immediately rather than simulating behavior or inserting stubs. Code generation or function discovery must be corrected [PRINCIPLES.md:139-149].
* **Disassembly as Ground Truth**: Function boundaries, jump tables, and entry points must be sourced from canonical disassembly trees (`s1disasm`, `s2disasm`, `skdisasm`) via dedicated tools under `tests/tools/`, rather than relying solely on runtime feedback [PRINCIPLES.md:213-228].

### The Dispatch-Miss Loop
A dispatch miss occurs when the M68K program counter jumps to an address lacking a generated native function C translation. To prevent silent game-breaking failures where subroutines are skipped, the runtime emits unresolved targets to `dispatch_misses.toml` next to the executable.

```
+-------------------------------------------------------------------+
|                        Execution Workload                         |
|             (Runner executes generated C routines)                |
+-------------------------------------------------------------------+
                                  |
                                  v
                        [Unresolved Jump Target?]
                                  |
                        Yes       |       No
               +------------------+------------------+
               v                                     v
    [Log to dispatch_misses.toml]          [Continue Native Execution]
               |
               v
    [Cross-check against Disassembly]
               |
               v
    [Regenerate via GenesisRecomp]
               |
               v
    [Rebuild & Re-run until Empty]
```

Every execution session must conclude with an empty `dispatch_misses.toml` file under the mandatory verification workflow [PRINCIPLES.md:164-184].

Sources: `PRINCIPLES.md:1-272`, `recompiler/src/main_genesis.c:84-190`

---

## 2. Runner Purity Audit (`tools/audit_runner_purity.py`)

The shared engine runner (`runner/`) is required to remain entirely game-agnostic. All game-specific identity, register layouts, and callback hooks must flow exclusively through the configuration contracts defined by `g_game_spec` (`runner/game_spec.h`) and `g_game_layout` (`runner/game_layout.h`).

### Audit Mechanics
The purity auditing script `tools/audit_runner_purity.py` scans all source files in `runner/` (excluding vendored directories in `external/`) for policy violations:
* **Literal WRAM Addresses**: Hardcoded Genesis RAM ranges (`0xFF0000`–`0xFFFFFF`, `$FFxxxx`) outside layout definitions.
* **Vetted Decimal Constants**: Known decimal representations of game-specific WRAM offsets (e.g., `16774144` for `$FFF600 Game_Mode`) [tools/audit_runner_purity.py:60-70].
* **Per-Game Identifiers**: Forbidden string substrings referencing proprietary compression or asset formats (`nemesis`, `kosinski`, `enigma`, `saxman`, `dynamic_object_ram`) [tools/audit_runner_purity.py:74-81].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Purity Policy & Specifications"]
        P1[""Game-Agnostic Engine Rule""] --> P2[""No Hardcoded WRAM Literals""]
        P2 --> P3[""No Compression Substrings""]
    end

    subgraph CodeEntitySpace ["Static Analysis Pipeline"]
        PY[""tools/audit_runner_purity.py""] --> SCAN[""scan_file()""]
        SCAN --> RE_H[""RE_HEX_4 / RE_DOLLAR""]
        SCAN --> RE_I[""PER_GAME_IDENT_SUBSTRINGS""]
        GL[""runner/game_layout.h""] --> EXCLUDE[""g_game_layout allowances""]
        GS[""runner/game_spec.h""] --> EXCLUDE
    end

    P1 -.-> PY
    RE_H -.-> |"Flags WRAM leakage"| ALERT[""Report non-purity hits""]
    RE_I -.-> |"Flags asset formats"| ALERT

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

Sources: `tools/audit_runner_purity.py:1-168`

---

## 3. Licensing Posture: PolyForm Noncommercial (`LICENSE.md`)

Release binaries and recompiler tools are distributed under the **PolyForm Noncommercial License 1.0.0** (`LICENSE.md`) [RELEASING.md:19-21].

### Evolution and Architecture
* **AGPL-3.0 Separation**: Historical releases statically linked `clownmdemu` and `clownz80` emulator cores, classifying them as AGPL-3.0 combined works [RELEASING.md:99-106]. As of July 2026, all emulator oracle components have been purged. 
* **AGPL-Free Native Runtime**: Current release binaries operate entirely on the project's clean-room native backend (recompiled M68K C modules, native bus scheduler, VDP, `ymfm` FM audio, `superzazu` Z80 core, and `SDL2` windowing). Because no GPL or AGPL emulator code remains in the dependency tree, native release binaries ship under PolyForm Noncommercial terms [RELEASING.md:10-17].
* **Permitted Uses**: Noncommercial purposes including personal research, testing, education, hobby projects, and private entertainment are fully permitted under `LICENSE.md` [LICENSE.md:31-42].

Sources: `LICENSE.md:1-74`, `RELEASING.md:1-110`

---

## 4. Third-Party Component Inventory (`THIRD-PARTY-LICENSES.md`)

The framework relies on several vendored permissive and BSD/MIT-licensed libraries located under `runner/external/` and `external/` [THIRD-PARTY-LICENSES.md:8-22]:

| Component | Role | License | Source / Path |
|---|---|---|---|
| **ymfm** | YM2612 FM synthesis in native releases | BSD-3-Clause | `runner/external/ymfm/` [THIRD-PARTY-LICENSES.md:12] |
| **superzazu/z80** | Z80 sound-CPU core in native execution | MIT | `runner/external/superzazu/` [THIRD-PARTY-LICENSES.md:13] |
| **clowncommon** | Integer types and small C helpers | ISC | `runner/external/clowncommon/` [THIRD-PARTY-LICENSES.md:14] |
| **minicoro** | Game-fiber context switching on stack | Unlicense / MIT-0 | `runner/external/minicoro/` [THIRD-PARTY-LICENSES.md:15] |
| **SDL2** | Windowing, input, rendering, audio delivery | zlib | `runner/external/SDL2/` [THIRD-PARTY-LICENSES.md:16] |
| **tomlc99** | TOML parsing for game configuration | MIT | `recompiler/src/toml.c` [THIRD-PARTY-LICENSES.md:18] |
| **recomp-net** | Optional netplay transport and lobby support | MIT | `external/recomp-net/` [THIRD-PARTY-LICENSES.md:19] |
| **xxHash v0.8.3** | Rollback-state section checksums (XXH64) | BSD-2-Clause | `runner/external/xxhash/` [THIRD-PARTY-LICENSES.md:20] |
| **ShadowVerifier** | Verified audio/video enhancement core | MIT / Apache-2.0 | `runner/audio/audio_shadow.c` [THIRD-PARTY-LICENSES.md:21] |

Game repositories incorporating the shared `recomp-ui` pre-boot launcher also bundle Dear ImGui (MIT), `stb_image` (Public Domain), `tinyfiledialogs` (zlib), and the Lato font (OFL-1.1) [THIRD-PARTY-LICENSES.md:45-50].

Sources: `THIRD-PARTY-LICENSES.md:1-92`

---

## 5. Release Packaging and Allowlists (`tools/package_release.py`, `RELEASING.md`)

Manual packaging of release binaries is strictly prohibited to prevent accidental inclusion of copyrighted ROM images, debug symbols, or build artifacts [RELEASING.md:49-55]. All releases must be built and validated via the release packager utility `tools/package_release.py` [tools/package_release.py:1-151].

### Allowlists and Forbidden Patterns
The packager enforces a strict explicit allowlist combined with a `FORBIDDEN` filename blocklist. Any file matching forbidden wildcards is automatically rejected, causing immediate abort and deletion of the output archive [tools/package_release.py:27-33, 137-144]:

* **ROM Images**: `*.bin`, `*.gen`, `*.smd`
* **Dumps and Saves**: `ramdump*`, `*_save_*.bin`, `savestate*`, `*.srm`
* **Build Artifacts & Logs**: `*.log`, `*.map`, `*.obj`, `*.pdb`, `*.ilk`, `dispatch_misses*.toml`, `floor_coverage*.toml`

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Compliance & Packaging Rules"]
        R1[""AGPL-Free Release Mandate""] --> R2[""PolyForm License Check""]
        R2 --> R3[""Zero ROM / Dump Leakage""]
    end

    subgraph CodeEntitySpace ["Packaging Toolchain"]
        PR[""tools/package_release.py""] --> ARG[""parse_args()""]
        ARG --> ALLOW[""Allowlist Validation (exe, SDL2.dll, assets/)""]
        ALLOW --> FORB[""is_forbidden() Pattern Check""]
        FORB --> |"Passes"| ZIP[""zipfile.ZipFile Compression""]
        FORB --> |"Fails / Leak Detected"| ERR[""os.remove() + sys.exit(1)""]
        RELS[""RELEASING.md""] -.-> PR
    end

    R3 -.-> FORB
    R2 -.-> |"Reads LICENSE text"| LIC[""Verify PolyForm Noncommercial""]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

Sources: `tools/package_release.py:1-151`, `RELEASING.md:1-110`

---

# Page: Recompiler (GenesisRecomp)

# Recompiler (GenesisRecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/src/code_generator.c](recompiler/src/code_generator.c)
- [recompiler/src/main_genesis.c](recompiler/src/main_genesis.c)
- [runner/include/genesis_runtime.h](runner/include/genesis_runtime.h)
- [tools/package_release.py](tools/package_release.py)

</details>



## Purpose and Scope

The `GenesisRecomp` tool is a static ahead-of-time (AOT) translator designed to convert Sega Genesis, Mega Drive, and Sega CD 68000-series machine code into clean, native C translation units [README.md:11-14, recompiler/CMakeLists.txt:17-23]. Operating as a command-line utility defined in `recompiler/src/main_genesis.c`, the recompiler processes ROM binaries, applies game-specific configurations and function annotations, and emits modular C source files (`_decls.h`, `_partN.c`, and `_dispatch.c`) that integrate directly with the native runner environment [recompiler/src/main_genesis.c:2-8].

This parent page provides a high-level overview of the static recompilation pipeline. Detailed technical specifications are organized into the child pages linked below.

```mermaid
graph TD
    subgraph "Natural Language Space: Static Translation Pipeline"
        A["ROM Input and Parsing"] --> B["Game Configuration and Annotations"]
        B --> C["Control-Flow Discovery"]
        C --> D["Instruction Decoding and Validation"]
        D --> E["C Code Generation and Runtime Binding"]
    end
    subgraph "Code Entity Space: Recompiler Implementation"
        F["rom_parser.c"] --> G["game_config.c"]
        G --> H["function_finder.h"]
        H --> I["m68k-recomp-core"]
        I --> J["code_generator.c & main_genesis.c"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: `README.md:11-20`, `recompiler/CMakeLists.txt:17-23`, `recompiler/src/main_genesis.c:2-8`

---

## 2.1 ROM Parsing, Game Config and Function Discovery

The initialization phase of the static recompiler reads raw cartridge images and structures their metadata. The module `rom_parser.c` validates ROM sizing, extracts header identifiers, and captures initial vector tables (`initial_sp`, `initial_pc`) [recompiler/src/main_genesis.c:121-133]. Concurrently, `game_config.c` loads targeted TOML configurations (`game.toml`) specifying output prefixes, jump tables, and RAM layout specifications [recompiler/src/main_genesis.c:135-147]. Control-flow function discovery (`function_finder.h`) utilizes these configurations alongside CSV annotations (`annotations.h`) to identify subroutine boundaries and cross-reference branch targets across the guest address space [recompiler/src/main_genesis.c:18-23, 167-186].

For details, see [ROM Parsing, Game Config and Function Discovery](#2.1).

Sources: `recompiler/src/main_genesis.c:18-23, 121-186`, `recompiler/CMakeLists.txt:17-23`

---

## 2.2 M68K Decoder and Validation

Once function boundaries and instruction streams are delineated, the decoding engine processes individual Motorola 68000 instructions. Leveraging the vendored `m68k-recomp-core` submodule, the decoder handles complex addressing modes—such as register indirect with displacement and brief/long index extensions—while translating opcodes into intermediate representations [recompiler/CMakeLists.txt:6-10]. Diagnostic utilities (`codegen_diag.h`) and test harnesses monitor translation safety, reporting unsupported instruction patterns or diagnostic coverage metrics during the build phase [recompiler/src/main_genesis.c:21].

For details, see [M68K Decoder and Validation](#2.2).

Sources: `recompiler/CMakeLists.txt:6-10`, `recompiler/src/main_genesis.c:21`

---

## 2.3 Code Generation and the Runtime ABI

The downstream phase of the translator transforms intermediate instruction graphs into standard C translation units. Managed via `code_generator.c` (which forwards to the `m68k-recomp-core` profile implementation), the generator produces partitioned source files (`_part0.c` through `_partN-1.c`), a centralized dispatcher (`_dispatch.c`), and header declarations [recompiler/src/main_genesis.c:2-8, recompiler/src/code_generator.c:1-3]. Generated native code relies strictly on the runtime contract defined in `runner/include/genesis_runtime.h`, interacting with CPU state structures (`M68KState`), memory access primitives (`m68k_read*`, `m68k_write*`), and tail-call dispatchers [runner/include/genesis_runtime.h:15-23, 72-90].

For details, see [Code Generation and the Runtime ABI](#2.3).

Sources: `recompiler/src/main_genesis.c:2-8`, `recompiler/src/code_generator.c:1-3`, `runner/include/genesis_runtime.h:1-91`

---

## 2.4 M68kStepRecomp: Explicit-PC Step Modules

In addition to the standard cartridge pipeline, the recompiler framework includes an alternative target: `M68kStepRecomp` (`src/main_step.c`) [recompiler/CMakeLists.txt:34-37]. This module builds explicit-PC, context-bound translation units specifically tailored for auxiliary execution contexts, such as original programs and RAM overlays utilized by Sega CD native components [recompiler/CMakeLists.txt:33-37].

For details, see [M68kStepRecomp: Explicit-PC Step Modules](#2.4).

Sources: `recompiler/CMakeLists.txt:33-37`

---

## 2.5 Z80 Static Recompilation

To support secondary sound and co-processor hardware present in the Sega Genesis architecture, the compilation pipeline integrates Z80 static recompilation cores. Working in tandem with the runner's `z80_recomp` shims and the `superzazu/z80` execution environment, this subsystem translates sound-CPU code into native instructions [THIRD-PARTY-LICENSES.md:12-13, 35-36].

For details, see [Z80 Static Recompilation](#2.5).

Sources: `THIRD-PARTY-LICENSES.md:12-13, 35-36`

---

```mermaid
graph TD
    subgraph "Execution Flow: GenesisRecomp to Runner"
        A["rom_parse(rom_path)"] --> B["game_config_load(game_path)"]
        B --> C["annotations_load(ann_path)"]
        C --> D["function_finder_run()"]
        D --> E["code_generator_emit()"]
        E --> F["Emits _decls.h, _partN.c, _dispatch.c"]
        F --> G["runner/ links generated C with genesis_runtime.h"]
    end
```
Sources: `recompiler/src/main_genesis.c:121-189`, `recompiler/src/code_generator.c:1-3`, `runner/include/genesis_runtime.h:1-5`

---

# Page: ROM Parsing, Game Config and Function Discovery

# ROM Parsing, Game Config and Function Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/src/annotations.c](recompiler/src/annotations.c)
- [recompiler/src/annotations.h](recompiler/src/annotations.h)
- [recompiler/src/code_generator.h](recompiler/src/code_generator.h)
- [recompiler/src/function_finder.c](recompiler/src/function_finder.c)
- [recompiler/src/function_finder.h](recompiler/src/function_finder.h)
- [recompiler/src/game_config.c](recompiler/src/game_config.c)
- [recompiler/src/game_config.h](recompiler/src/game_config.h)
- [recompiler/src/rom_parser.c](recompiler/src/rom_parser.c)
- [recompiler/src/rom_parser.h](recompiler/src/rom_parser.h)
- [runner/game_cycles.h](runner/game_cycles.h)
- [runner/m68k_interp.c](runner/m68k_interp.c)
- [runner/m68k_interp.h](runner/m68k_interp.h)
- [tests/harness/rom_parser_test.c](tests/harness/rom_parser_test.c)
- [tests/segacd/floor_divide_test.c](tests/segacd/floor_divide_test.c)
- [tests/segacd/step_emit_test.c](tests/segacd/step_emit_test.c)

</details>



This section details the initial processing stages of the `GenesisRecomp` static recompiler pipeline. The subsystem ingests raw Sega Genesis/Mega Drive ROM images, validates system headers, parses TOML-based game configurations and auto-generated discovery files, processes annotations, and executes control-flow function discovery to establish the function boundary map for code generation.

---

## 1. ROM Parsing and System Header Validation (`rom_parser`)

The ROM parser initializes the ingestion pipeline by loading the cartridge binary into memory, validating the 512-byte Genesis system header, extracting the initial supervisor stack pointer (`SSP`) and program counter (`PC`), computing checksums, and initializing bus reading overrides.

### Implementation Details
- **File Ingestion**: `rom_parse()` allocates and reads the ROM file into a heap buffer, enforcing file size limits between `GENESIS_HEADER_SIZE` (512 bytes) and `GENESIS_ROM_MAX_SIZE` (4MB standard limit) [recompiler/src/rom_parser.c:31-68]().
- **Header Magic Validation**: The parser verifies the ASCII `"SEGA"` magic string at offset `HDR_SYSTEM_TYPE` (`0x100`). If absent, the parser rejects the file, preventing common errors such as parsing downloaded HTML error pages saved with a `.bin` extension [recompiler/src/rom_parser.c:70-84]().
- **Vector Table Extraction**: Big-endian 32-bit values at offset `0x000000` populate `initial_sp` and `initial_pc` [recompiler/src/rom_parser.c:85-90]().
- **Checksum Verification**: The parser computes a 16-bit checksum over ROM bytes from `0x0200` to the end of the file, storing the result in `computed_checksum` alongside the header-defined `header_checksum` [recompiler/src/rom_parser.c:91-100]().
- **Bus Overrides**: Read helper functions (`rom_read8`, `rom_read16`, `rom_read32`) support optional `read8_override` callbacks to route fetches through custom address space views (such as live work RAM or step-module bus wrappers) [recompiler/src/rom_parser.c:126-148]().

```mermaid
graph TD
    A["RawRomFile"] --> B["rom_parse()"]
    B --> C["FileSizeCheck"]
    C -->|Valid Size| D["MallocRomData"]
    C -->|Invalid Size| Z["RejectParse"]
    D --> E["SegaMagicCheck"]
    E -->|Found 'SEGA' at 0x100| F["ExtractVectorTable"]
    E -->|Missing 'SEGA'| Z
    F --> G["ComputeChecksum"]
    G --> H["ExtractMetadataStrings"]
    H --> I["GenesisRomStruct"]

    style A fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style Z fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: ROM Ingestion and Validation Pipeline (`rom_parser`)*

Sources: [recompiler/src/rom_parser.c:31-148](), [tests/harness/rom_parser_test.c:43-75]()

---

## 2. Game Configuration and TOML Schema (`game_config`)

Game-specific compilation settings, jump tables, protected memory ranges, function overrides, and widescreen injection sites are governed by `game.toml`. The legacy whitespace-separated `.cfg` format has been fully deprecated.

### TOML Schema and Data Structures
- **Game Table**: Defines output prefixes, annotation files, VBLANK yield addresses, branch constraints, and discovery file paths [recompiler/src/game_config.c:8-15]().
- **Discovery Merging**: Files listed under `discovery_files` (auto-generated by disassembly analysis scripts) are recursively parsed and merged into the active configuration structure. Their `[game]` tables are ignored, merging only `[functions].extra`, `[functions].blacklist`, `[[jump_table]]`, and `[[protected_range]]` arrays [recompiler/src/game_config.c:30-34]().
- **Jump Tables**: Jump table entries define range boundaries, strides (typically 2 or 4 bytes), and encoding formats via `JumpTableFormat` [recompiler/src/game_config.h:12-37]():
  - `JT_FMT_ABS_L`: 32-bit absolute target per entry.
  - `JT_FMT_PCREL_W`: 16-bit signed offset added to base address (`JMP <table>(PC,Dn.W)` pattern).
  - `JT_FMT_BRA_W`: 4-byte `bra.w` trampolines.
  - `JT_FMT_BRA_S`: 2-byte `bra.s` trampolines.
- **Widescreen Injection (`WsSite`)**: Specifies instructions in the unmodified ROM whose generated C representation is widened by a runtime margin (`g_ws_margin`). Supported site kinds include immediate masking, register addition/subtraction, left-edge culling, immediate widening, call retargeting, left-window clamping, and memory read adjustments [recompiler/src/game_config.h:41-114]().

```mermaid
graph TD
    A["game.toml"] --> B["game_config_load()"]
    B --> C["ParseGameTable"]
    B --> D["ParseFunctionsExtra"]
    B --> E["ParseJumpTables"]
    B --> F["ParseProtectedRanges"]
    B --> G["ParseDiscoveryFiles"]
    G --> H["MergeTOMLArrays"]
    C --> I["GameConfigStruct"]
    D --> I
    E --> I
    F --> I
    H --> I

    style A fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: TOML Configuration Loading and Discovery Merging (`game_config`)*

Sources: [recompiler/src/game_config.c:1-151](), [recompiler/src/game_config.h:12-114]()

---

## 3. Annotations and Metadata

External symbol files and disassembly annotations provide human-readable names, data type hints, and function signatures that guide the recompiler's static analysis phase.

- **Annotation Sources**: Annotation files (such as CSV exports from Ghidra or disassembler label lists) map raw ROM addresses to function names and data boundaries.
- **Integration**: The recompiler consumes these mappings during control-flow analysis to label entry points and prevent code/data confusion.

Sources: [recompiler/src/annotations.h:1-2]()

---

## 4. Control-Flow Function Discovery (`function_finder`)

The function discovery subsystem determines the set of valid executable functions within the ROM image prior to code generation.

### Discovery Mechanism
- **Compatibility Forwarding**: The genesis profile implementation resides in `external/m68k-recomp-core/profiles/genesis/function_finder.c`, bridged via the local header and source wrappers [recompiler/src/function_finder.c:1-2](), [recompiler/src/function_finder.h:1-2]().
- **Control-Flow Graph (CFG) Traversal**: Starting from initial entry vectors (reset vector, interrupt vectors), extra seeds defined in `game.toml`, and discovered jump table targets, the finder recursively traces branch instructions (`BSR`, `JSR`, `JMP`) to identify subroutine boundaries.
- **Filtering**: Blacklisted addresses and protected data ranges configured in `game.toml` suppress false-positive function discoveries in embedded data tables.

Sources: [recompiler/src/function_finder.c:1-2](), [recompiler/src/function_finder.h:1-2]()

---

# Page: M68K Decoder and Validation

# M68K Decoder and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/src/codegen_diag.c](recompiler/src/codegen_diag.c)
- [recompiler/src/codegen_diag.h](recompiler/src/codegen_diag.h)
- [recompiler/src/m68k_decoder.c](recompiler/src/m68k_decoder.c)
- [recompiler/src/m68k_decoder.h](recompiler/src/m68k_decoder.h)
- [recompiler/src/m68k_validator.c](recompiler/src/m68k_validator.c)
- [recompiler/src/m68k_validator.h](recompiler/src/m68k_validator.h)
- [tests/fixtures/sonic1/l1/code_addresses.txt](tests/fixtures/sonic1/l1/code_addresses.txt)
- [tests/fixtures/sonic1/l1/instructions.txt](tests/fixtures/sonic1/l1/instructions.txt)
- [tests/harness/codegen_diag_test.c](tests/harness/codegen_diag_test.c)
- [tests/harness/l1_decoder_test.c](tests/harness/l1_decoder_test.c)
- [tests/harness/m68k_decoder_synth_test.c](tests/harness/m68k_decoder_synth_test.c)
- [tests/harness/m68k_effective_address_test.c](tests/harness/m68k_effective_address_test.c)
- [tests/harness/m68k_validator_test.c](tests/harness/m68k_validator_test.c)
- [tests/harness/return_capture_test.c](tests/harness/return_capture_test.c)
- [tests/tools/gen_l1_fixtures.py](tests/tools/gen_l1_fixtures.py)

</details>



## Purpose and Scope
This section details the static M68K instruction decoding pipeline, effective-address (`EA`) parsing strategies, validation rules, code-generation diagnostics (`codegen_diag`), and their associated test harnesses. The core parsing routines reside in the `m68k-recomp-core` submodule and are accessed via forwarding headers in `recompiler/src/` [recompiler/src/m68k_decoder.h:1-2]().

Sources: `recompiler/src/m68k_decoder.h`, `recompiler/src/m68k_validator.h`, `recompiler/src/codegen_diag.h` [recompiler/src/m68k_decoder.h:1-2](), [recompiler/src/m68k_validator.h:1-2](), [recompiler/src/codegen_diag.h:1-2]()

---

## 1. Instruction Decoder Architecture
The M68K decoder translates raw big-endian byte streams from a loaded `GenesisRom` into structured `M68KInstr` internal representations. Rather than relying on a monolithic instruction table, the decoder evaluates bitfields incrementally, handling addressing modes, extension words, and immediate values based on opcode masks.

```mermaid
graph TD
    subgraph CodeEntitySpace["Decoder Pipeline"]
        A["GenesisRom"] -->|rom_data, pc| B["m68k_decode"]
        B -->|opcode extraction| C["m68k_decoder.c"]
        C -->|effective address parse| D["M68KInstr struct"]
        D -->|validation check| E["m68k_validator"]
    end
```
*Diagram 1: Data flow from raw ROM bytes to structured M68K instruction representation.*

Sources: `recompiler/src/m68k_decoder.c`, `recompiler/src/m68k_decoder.h` [recompiler/src/m68k_decoder.c:1-2](), [recompiler/src/m68k_decoder.h:1-2]()

---

## 2. Effective-Address Handling and Complex Encodings
Advanced M68K decoding phases handle instructions with specialized constraints, such as CCR/SR transfers, immediate-to-status register operations, and dual post-increment registers.

### Key Decoding Phases Covered in Tests
* **Phase 3A (`MOVE CCR / SR`)**: Manages load vs. store directions for CCR and SR registers, setting `dst_is_ea` and `src_ea` accordingly [tests/harness/m68k_decoder_synth_test.c:47-95]().
* **Phase 3B (`Immediate to CCR / SR`)**: Ensures 4-byte total length (opcode word + immediate word) for `ORI`, `ANDI`, and `EORI` targeting CCR/SR without over-consuming bytes via pseudo-EA handling [tests/harness/m68k_decoder_synth_test.c:100-150]().
* **Phase 3C (`CMPM (Ay)+,(Ax)+`)**: Decodes memory-to-memory comparisons using illegal `An`-direct mode bits (`001`) with implicit post-increment [tests/harness/m68k_decoder_synth_test.c:155-169]().

```mermaid
graph TD
    subgraph SyntheticTests["m68k_decoder_synth_test.c"]
        T1["test_move_ccr_directions"] -->|validates| EA1["MOVE D6,CCR & MOVE CCR,D6"]
        T2["test_imm_to_ccr_sr"] -->|validates| EA2["ORI/ANDI/EORI to CCR/SR size & length"]
        T3["test_cmpm"] -->|validates| EA3["CMPM (Ay)+,(Ax)+ encodings"]
    end
```
*Diagram 2: Synthetic test fixtures mapping decoding phases to instruction forms.*

Sources: `tests/harness/m68k_decoder_synth_test.c` [tests/harness/m68k_decoder_synth_test.c:1-169]()

---

## 3. Validator Subsystem and Validity States
The validator (`m68k_validator`) evaluates decoded instructions to detect invalid operand combinations, illegal sizes, or unsupported 68020+ architecture extensions before code generation.

### Validity States
| State Enum | Description |
| :--- | :--- |
| `M68K_LEGAL` | Instruction and addressing modes are fully supported on MC68000. |
| `M68K_ILLEGAL_SIZE` | Unsupported size specifier for opcode (e.g., `MOVEA.B`) [tests/harness/m68k_validator_test.c:50-57](). |
| `M68K_ILLEGAL_DST_EA` | Invalid destination addressing mode (e.g., immediate value as destination) [tests/harness/m68k_validator_test.c:111-123](). |
| `M68K_ILLEGAL_NON_MC68000` | 68020+ extension used (e.g., 32-bit branch displacement `BRA.L` when 68020 branches are disabled) [tests/harness/m68k_validator_test.c:68-75](). |

Sources: `recompiler/src/m68k_validator.h`, `tests/harness/m68k_validator_test.c` [recompiler/src/m68k_validator.h:1-2](), [tests/harness/m68k_validator_test.c:1-131]()

---

## 4. Codegen Diagnostics (`codegen_diag`)
Codegen diagnostics track translation-time warnings, unsupported instruction forms, or anomalous control-flow structures encountered during ahead-of-time recompilation.

### Diagnostic Event Tracking Functions
* `codegen_diag_reset()`: Clears all recorded diagnostic counters and events [tests/harness/codegen_diag_test.c:33-35]().
* `codegen_diag_record(...)`: Logs an event of type `CodegenDiagKind` with PC address, opcode, mnemonic, function name, and function address [tests/harness/codegen_diag_test.c:38-39]().
* `codegen_diag_total()`: Returns the sum of all recorded diagnostic events across all kinds [tests/harness/codegen_diag_test.c:34]().
* `codegen_diag_print_summary(FILE *stream)`: Dumps formatted diagnostic statistics and event tables [tests/harness/codegen_diag_test.c:98]().

```mermaid
graph TD
    subgraph CodegenDiagModule["codegen_diag.c"]
        R["codegen_diag_record"] -->|appends| Log["Event Log Buffer"]
        Log -->|queries| Count["codegen_diag_count"]
        Log -->|summarizes| Summary["codegen_diag_print_summary"]
    end
```
*Diagram 3: Diagnostic event recording and summary generation.*

Sources: `recompiler/src/codegen_diag.h`, `tests/harness/codegen_diag_test.c` [recompiler/src/codegen_diag.h:1-2](), [tests/harness/codegen_diag_test.c:1-125]()

---

## 5. Testing Harnesses and Fixture Pipelines
The decoder validation suite relies on automated fixture generation and multi-tier verification harnesses.

### L1 Decoder Verification Tiers (`l1_decoder_test.c`)
1. **L1a (ROM Integrity)**: Verifies that ROM bytes at a given address match the disassembler listing (`tests/fixtures/sonic1/l1/instructions.txt`) [tests/harness/l1_decoder_test.c:11-13](), [tests/fixtures/sonic1/l1/instructions.txt:1-174]().
2. **L1b (Instruction Length)**: Confirms that `decoder.byte_length` matches the expected byte count [tests/harness/l1_decoder_test.c:14-15]().
3. **L1c (Mnemonic Class)**: Normalizes instruction mnemonics and condition codes (e.g., `beq.s` -> `bcc`, `move.l` -> `move`) to confirm classification parity [tests/harness/l1_decoder_test.c:16-18], [155-184]().

`gen_l1_fixtures.py` automatically parses assembler listings (`_s1disasm/sonic.lst`) to regenerate these test fixtures [tests/tools/gen_l1_fixtures.py:3-21]().

Sources: `tests/harness/l1_decoder_test.c`, `tests/tools/gen_l1_fixtures.py`, `tests/fixtures/sonic1/l1/instructions.txt` [tests/harness/l1_decoder_test.c:1-185](), [tests/tools/gen_l1_fixtures.py:1-168](), [tests/fixtures/sonic1/l1/instructions.txt:1-174]()

---

# Page: Code Generation and the Runtime ABI

# Code Generation and the Runtime ABI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GenesisRecompGenerated.cmake](cmake/GenesisRecompGenerated.cmake)
- [recompiler/src/code_generator.c](recompiler/src/code_generator.c)
- [runner/game_layout.h](runner/game_layout.h)
- [runner/host_state.h](runner/host_state.h)
- [runner/include/genesis_runtime.h](runner/include/genesis_runtime.h)

</details>



## Purpose and Scope

This page documents the static ahead-of-time (AOT) translation output produced by the M68K recompiler and the contract definitions defined in `genesis_runtime.h` and `game_layout.h` [runner/include/genesis_runtime.h:1-5](), [runner/game_layout.h:1-27](). Generated C code relies directly on this runtime ABI to perform memory access, function dispatch, instruction cycle accounting, and state management.

---

## 1. Recompiler Output Artifacts and Sharding

The recompiler pipeline translates M68K machine code into C translation units. To prevent monolithic compiler bottlenecks and maximize parallel compilation, the recompiler splits generated function bodies across a fixed number of balanced-size translation units [cmake/GenesisRecompGenerated.cmake:41-46].

As defined in `GenesisRecompGenerated.cmake`, the output file set for a given ROM prefix consists of [cmake/GenesisRecompGenerated.cmake:58-65]:
- **Declarations Header (`<prefix>_decls.h`)**: Shared function prototypes and symbol declarations across parts.
- **Translation Parts (`<prefix>_part00.c` through `<prefix>_part31.c`)**: Parallelizable C files containing the translated M68K basic blocks (controlled by `GENESIS_SPLIT_PART_COUNT = 32`) [cmake/GenesisRecompGenerated.cmake:47-62].
- **Dispatch Table (`<prefix>_dispatch.c`)**: Maps guest addresses to recompiled C function pointers, handling jump tables and dynamic fallback logic [cmake/GenesisRecompGenerated.cmake:63].
- **Layout Mapping (`<prefix>_layout.c`)**: Encodes per-game RAM structures derived from `game.toml` configuration [cmake/GenesisRecompGenerated.cmake:64].
- **Cycles Cost Table (`<prefix>_cycles.c`)**: Block cycle counts used for fine-grained machine scheduler synchronization [cmake/GenesisRecompGenerated.cmake:65].

```mermaid
graph TD
    sub5[""ROM Binaries and game.toml""] -->|GenesisRecomp| sub6[""recompiler/src/code_generator.c""]
    sub6 --> sub7[""cmake/GenesisRecompGenerated.cmake""]
    sub7 --> sub8[""<prefix>_decls.h""]
    sub7 --> sub9[""<prefix>_part00.c to _part31.c""]
    sub7 --> sub10[""<prefix>_dispatch.c""]
    sub7 --> sub11[""<prefix>_layout.c""]
    sub7 --> sub12[""<prefix>_cycles.c""]
```
*Figure 1: Recompiler output artifact generation pipeline.*

Sources: [cmake/GenesisRecompGenerated.cmake:41-67](), [recompiler/src/code_generator.c:1-2]()

---

## 2. The `genesis_runtime.h` Contract and CPU State

Generated C code interacts with the runner through the interface defined in `runner/include/genesis_runtime.h` [runner/include/genesis_runtime.h:1-5]. The central structure modeling the Motorola 68000 processor state is `M68KState` [runner/include/genesis_runtime.h:15-21].

```c
typedef struct M68KState {
    uint32_t D[8];   /* D0-D7 data registers */
    uint32_t A[8];   /* A0-A6 address registers, A7 = SSP (supervisor stack) */
    uint16_t SR;     /* Status register: T,S,I2,I1,I0,X,N,Z,V,C */
    uint32_t PC;     /* Program counter (for dynamic dispatch / debug) */
    uint32_t USP;    /* User Stack Pointer (shadow register, separate from A7) */
} M68KState;
```
*Citation: [runner/include/genesis_runtime.h:15-21]*

Globals exported by the runtime and accessed directly by generated code include `g_cpu` (the active CPU state), `g_rom` (the 4MB ROM map), `g_rom_ext` (optional expansion ROM), and `g_ram` (64KB main RAM) [runner/include/genesis_runtime.h:23-27].

Sources: [runner/include/genesis_runtime.h:1-28]()

---

## 3. Memory Map, CPU Registers, and Addressing Helpers

The execution environment defines standard Sega Genesis memory map base addresses [runner/include/genesis_runtime.h:51-57]:
- `ROM_BASE` (`0x000000u`)
- `RAM_BASE` (`0xFF0000u`)
- `VDP_BASE` (`0xC00000u`)
- `Z80_BASE` (`0xA00000u`)
- `IO_BASE` (`0xA10000u`)

Status register flag bits are defined as bitwise masks (e.g., `SR_C`, `SR_V`, `SR_Z`, `SR_N`, `SR_X`, `SR_S`, `SR_T`) [runner/include/genesis_runtime.h:59-70]. 

To handle complex M68K addressing modes safely without divergence between native code and the Tier-3 interpreter, runtime inline helpers are provided, such as `m68k_brief_index_value`:

```c
static inline uint32_t m68k_brief_index_value(uint16_t extension,
                                              uint32_t dreg,
                                              uint32_t areg)
{
    uint32_t value = (extension & 0x8000u) ? areg : dreg;
    return (extension & 0x0800u)
        ? value
        : (uint32_t)(int32_t)(int16_1)value;
}
```
*Citation: [runner/include/genesis_runtime.h:33-41]*

Sources: [runner/include/genesis_runtime.h:29-79]()

---

## 4. Dispatch Mechanism and Tail-Call Tracing

Branching edges and jumps crossing generated function splits are handled via tail jumps rather than host C function calls to prevent host stack exhaustion [runner/include/genesis_runtime.h:85-87].

Key dispatch and trampoline primitives exposed by `genesis_runtime.h`:
- `call_by_address(uint32_t addr)`: Dispatches execution to a recompiled function target via lookup [runner/include/genesis_runtime.h:83].
- `recomp_tail_call(uint32_t addr)`: Executes a tail-chain jump to a target address [runner/include/genesis_runtime.h:89].
- `recomp_call_addr(uint32_t addr)` / `recomp_call_func(RecompFuncPtr fn)`: Manages direct jumps and preserves return state [runner/include/genesis_runtime.h:90-91].
- `recomp_tail_frame_get()` / `recomp_tail_frame_set()`: Manages tail-dispatch frame lists residing on the cooperative game fiber stack [runner/include/genesis_runtime.h:92-99].
- `genesis_log_dispatch_miss(uint32_t addr)`: Logs unmapped instruction jumps for evidence collection and interpreter fallback [runner/include/genesis_runtime.h:110-114].

```mermaid
graph TD
    sub13[""GeneratedCode""] -->|recomp_tail_call| sub14[""recomp_tail_frame_get""]
    sub13 -->|call_by_address| sub15[""hybrid_call_interpret""]
    sub13 -->|m68k_trap_vector| sub16[""m68k_illegal_trap""]
    sub14 --> sub17[""GameFiber""]
    sub15 --> sub17
```
*Figure 2: Runtime ABI interaction and dispatch fallback routing.*

Sources: [runner/include/genesis_runtime.h:81-121]()

---

## 5. Per-Game RAM Layout and Configuration

While `genesis_runtime.h` provides system-wide execution contracts, per-game structural constants (such as RAM addresses for game modes, player slots, and stack pointers) are decoupled into `GameRamLayout` via `runner/game_layout.h` [runner/game_layout.h:1-27].

```c
typedef struct {
    uint32_t game_mode_addr;
    uint32_t vint_runcount_addr;
    uint32_t vint_routine_addr;
    uint32_t plc_pending_addr;
    uint32_t initial_ssp;
    uint32_t vbla_stack;
    uint32_t intr_stack;
    uint32_t player_object_addr;
    uint8_t  level_modes[GAME_LAYOUT_LEVEL_MODES_MAX];
    int      level_mode_count;
    uint8_t  ws_capable;
    uint32_t ws_extra_ram_addr;
    int      ws_max_extra_cells;
    uint8_t  ws_eligible_modes[GAME_LAYOUT_LEVEL_MODES_MAX];
    int      ws_eligible_mode_count;
    uint32_t ws_level_started_addr;
    uint32_t ws_two_player_addr;
    uint32_t ws_redraw_flag_addr;
} GameRamLayout;
```
*Citation: [runner/game_layout.h:34-127]*

The generated `<prefix>_layout.c` instantiates `const GameRamLayout g_game_layout` from `game.toml`, allowing shared runner subsystems (`glue.c`, `cmd_server.c`) to query game-specific states without compiling per-title conditional logic [runner/game_layout.h:11-18, 130].

Sources: [runner/game_layout.h:1-130]()

---

# Page: M68kStepRecomp: Explicit-PC Step Modules

# M68kStepRecomp: Explicit-PC Step Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/M68K_STEP_MODULES.md](docs/M68K_STEP_MODULES.md)
- [recompiler/src/main_step.c](recompiler/src/main_step.c)
- [runner/cd/cdda.c](runner/cd/cdda.c)
- [runner/cd/cdda.h](runner/cd/cdda.h)
- [tests/segacd/bios_probe.c](tests/segacd/bios_probe.c)
- [tests/segacd/cdda_bus_test.c](tests/segacd/cdda_bus_test.c)
- [tests/segacd/covered_entry_file_test.py](tests/segacd/covered_entry_file_test.py)
- [tests/segacd/entry_file_test.py](tests/segacd/entry_file_test.py)
- [tests/segacd/module_fixture.c](tests/segacd/module_fixture.c)
- [tests/segacd/module_test.c](tests/segacd/module_test.c)
- [tools/segacd/m68k_catalog.py](tools/segacd/m68k_catalog.py)
- [tools/segacd/test_m68k_catalog.py](tools/segacd/test_m68k_catalog.py)

</details>



The `M68kStepRecomp` tool provides an alternative ahead-of-time (AOT) static recompiler ABI designed for original-program binaries and RAM overlays, notably utilized by Sega CD native programs (such as the BIOS or native execution contexts) [docs/M68K_STEP_MODULES.md:1-7](). Unlike the primary Genesis recompilation pipeline which translates large blocks into chained functions, `M68kStepRecomp` generates instruction-sized native C fragments where every operation explicitly returns control to the system scheduler with its guest Program Counter (PC) and stack state intact [docs/M68K_STEP_MODULES.md:1-6]().

---

## 1. Tool Architecture and Invocation

The recompiler core resides in `recompiler/src/main_step.c`. It takes an unembedded input binary image, an output directory, a C identifier prefix, a 24-bit load base address, and a set of entry points (either positional command-line addresses or supplied via batch files) [docs/M68K_STEP_MODULES.md:9-17]().

### Command-Line ABI
`M68kStepRecomp` supports two primary entry configurations:
1. **Positional / Entry-File Traversal:** Traces static branches, subroutine calls, and fallthrough execution starting from explicit root addresses [docs/M68K_STEP_MODULES.md:18-20]().
2. **Exhaustive `--all` Mode:** Considers every aligned 16-bit word in the binary as a potential execution root [docs/M68K_STEP_MODULES.md:14-21]().

Additional flags include `--entries-file PATH` for loading large entry point lists and `--covered-entries-file PATH` for omitting precompiled/covered instruction blocks [recompiler/src/main_step.c:140]().

```mermaid
graph TD
    A["Input Binary Image"] --> B["recompiler/src/main_step.c main()"]
    B --> C["entries_file() / covered_entries_file()"]
    C --> D["decode_operation()"]
    D --> E["code_generator.h codegen"]
    E --> F["32 C Operation Shards fixture_part*.c"]
    E --> G["Module Descriptor & Entry Table"]
    E --> H["fixture_coverage.csv"]

    subgraph "Sources"
    B
    C
    D
    E
    end
```
*Sources: [recompiler/src/main_step.c:1-143](), [docs/M68K_STEP_MODULES.md:1-29]()*

---

## 2. Entry File and Covered Entry Processing

To handle thousands of entry points or modular builds without exceeding command-line length limits, `M68kStepRecomp` parses whitespace-separated address lists [tests/segacd/entry_file_test.py:62-70]().

### Covered Entries Contract
When building delta modules or optimized images, developers can supply precompiled instruction records via `--covered-entries-file` [tests/segacd/covered_entry_file_test.py:28](). Each record follows the exact format:
```text
PC WORD_COUNT NOMINAL_CYCLES WORD...
```
The recompiler strictly validates these records against the raw input bytes, expected instruction lengths, and nominal cycle counts before omitting code generation for those addresses [recompiler/src/main_step.c:56-84](). If any byte mismatch, structural corruption, or stale cycle count is detected, generation halts immediately without writing outputs [tests/segacd/covered_entry_file_test.py:102-123]().

Sources: [recompiler/src/main_step.c:56-84](), [tests/segacd/entry_file_test.py:1-136](), [tests/segacd/covered_entry_file_test.py:1-140]()

---

## 3. Runtime Module Contract and Execution

Generated step modules conform to a strict runtime contract verified by `m68k_step_module_valid()` and executed via `m68k_step_module_execute()` [tests/segacd/module_test.c:39-40]().

### Execution Flow and Miss Semantics
When the CPU scheduler invokes a step module, the runtime performs a PC lookup followed by an immediate verification of **all current opcode and extension bytes** through the CPU fetch callback [docs/M68K_STEP_MODULES.md:31-35](). 

```mermaid
graph TD
    A["CPU Scheduler"] --> B["m68k_step_module_execute()"]
    B --> C["Lookup PC in M68kStepModule entries[]"]
    C --> D{"Match found?"}
    D -- "No match" --> E["Return M68K_STEP_MISS"]
    D -- "Match found" --> F["Fetch & Verify Opcode + Extension Bytes"]
    F --> G{"Bytes match?"}
    G -- "Mismatch" --> E
    G -- "Match" --> H["Execute generated native function pointer"]
    H --> I["Update M68kStepContext state & cycles"]

    subgraph "Sources"
    B
    C
    E
    F
    H
    I
    end
```
*Sources: [tests/segacd/module_test.c:16-36](), [docs/M68K_STEP_MODULES.md:31-37]()*

If the underlying memory contents have changed (such as during a RAM overlay mutation or self-modifying code transition), the instruction validation fails and returns `M68K_STEP_MISS` *before* mutating any registers, PC, or cycle counters [tests/segacd/module_test.c:25-31](). This guarantees observational inertness, allowing fallback interpreters or alternative modules to take over safely [tests/segacd/module_test.c:25-31]().

Sources: [tests/segacd/module_test.c:1-79](), [docs/M68K_STEP_MODULES.md:30-50]()

---

## 4. Test Fixtures and Validation Harnesses

The test suite validates explicit-pc step modules using synthetic and integration fixtures:
* **`tests/segacd/module_fixture.c`**: Generates synthetic binaries containing diverse MC68000 instructions (MOVEQ, BSR, STOP, RTS, division, etc.) and custom main/sub program control flows to exercise edge cases [tests/segacd/module_fixture.c:16-49]().
* **`tests/segacd/module_test.c`**: Loads compiled module fixtures (`fixture_a`, `fixture_b`, `fixture_delta`), tests delta module chaining alongside full covered modules, verifies CPU register isolation, and checks replacement/extension guards [tests/segacd/module_test.c:37-79]().
* **`tests/segacd/entry_file_test.py`**: Black-box test suite verifying positional vs entry-file byte identity, duplicate root handling, emission buffer reuse, and error rejection on malformed inputs [tests/segacd/entry_file_test.py:1-136]().

Sources: [tests/segacd/module_fixture.c:1-49](), [tests/segacd/module_test.c:1-79](), [tests/segacd/entry_file_test.py:1-136]()

---

# Page: Z80 Static Recompilation

# Z80 Static Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Z80_STATIC_RECOMP.md](docs/Z80_STATIC_RECOMP.md)
- [runner/z80_recomp.c](runner/z80_recomp.c)
- [runner/z80_recomp.h](runner/z80_recomp.h)
- [tests/segacd/z80_native_generate_test.py](tests/segacd/z80_native_generate_test.py)
- [tools/segacd/z80_native_generate.py](tools/segacd/z80_native_generate.py)

</details>



## Purpose and Scope

The native Genesis backend can optionally execute a cartridge's uploaded sound driver through statically generated Z80 C instead of interpreting every opcode in the SuperZazu core at runtime [docs/Z80_STATIC_RECOMP.md:1-7](). The Genesis machine scheduler remains authoritative for Z80 resets, `BUSREQ`, interrupt delivery, per-scanline cycle slices, save states, and the YM2612/PSG bus [docs/Z80_STATIC_RECOMP.md:5-7](). This page details the Z80 recompilation core integration, the runtime adapter shim (`runner/z80_recomp.c`), interpreter fallback mechanisms, and generation verification tooling.

Sources: [docs/Z80_STATIC_RECOMP.md:1-7](), [runner/z80_recomp.c:1-16]()

---

## Generation Pipeline and Tooling

The static generator lives externally in `smsggrecomp` and reuses its Z80 decoder and emitter [docs/Z80_STATIC_RECOMP.md:9-10](). The packed state, generated host ABI, and verified instruction semantics reside in the pinned `z80-recomp-core` submodule [docs/Z80_STATIC_RECOMP.md:10-12](). 

Executing `SmsRecomp --flat-step` produces a single `_step()` entry point that executes one instruction and returns control to the Genesis scheduler [docs/Z80_STATIC_RECOMP.md:13-14](). For Sega CD native programs and stricter validation catalogs, `tools/segacd/z80_native_generate.py` builds a strict flat-step Z80 catalog from caller-qualified RAM snapshots (`0x2000` or `0x4000` mirrored bytes), auditing generated files for strict PC coverage and native byte-guards [tools/segacd/z80_native_generate.py:1-152]().

```mermaid
graph TD
    subgraph "Generation Pipeline"
        A["z80_ram.bin Snapshot"] --> B["smsggrecomp / SmsRecomp"]
        B --> C["z80_native_generate.py"]
        C --> D["Generated C Source Code"]
    end
    subgraph "Compilation Integration"
        D --> E["GenesisRecomp Build System"]
        E --> F["GENESIS_Z80_RECOMP=ON"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Z80 static generation and integration pipeline.*

Sources: [docs/Z80_STATIC_RECOMP.md:9-14](), [tools/segacd/z80_native_generate.py:1-68]()

---

## Runtime Shim and State ABI (`runner/z80_recomp.c`)

The runtime adapter [`runner/z80_recomp.c`]() bridges the statically generated Z80 functions to the Genesis bus architecture and provides state synchronization with the fallback SuperZazu interpreter [runner/z80_recomp.c:1-16]() [runner/z80_recomp.h:23-28]().

### State Management and Flag Packing
The recompiled code operates on a packed-flag `Z80State` struct (`g_z80`) [runner/z80_recomp.c:17-28](). Helpers `pack_flags()` and `unpack_flags()` convert between SuperZazu's unpacked flag fields (`sf`, `zf`, `yf`, `hf`, `xf`, `pf`, `nf`, `cf`) and the packed byte representation required by `z80-recomp-core` [runner/z80_recomp.c:23-34]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Z["Z80State g_z80"] --> P["pack_flags(const z80 *z)"]
        P --> F["Packed f Byte"]
        F --> U["unpack_flags(z80 *z, uint8_t f)"]
        U --> S["z *z (SuperZazu Struct)"]
        
        MIR["z80_recomp_mirror_to_interpreter"] -->|Updates| S
        RES["z80_recomp_restore_from_interpreter"] -->|Updates| Z
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: State synchronization between `g_z80` and the interpreter instance.*

### Bus and Port Bindings
Memory and I/O accesses are routed through the Genesis bus infrastructure via `sms_read8()`, `sms_write8()`, `sms_io_in()`, and `sms_io_out()` [runner/z80_recomp.c:65-85](). These map directly to `gbus_z80_read()` and `gbus_z80_write()` targeting `g_machine.bus` [runner/z80_recomp.c:65-85]().

Sources: [runner/z80_recomp.c:1-85](), [runner/z80_recomp.h:1-28]()

---

## Interpreter Fallback and Dispatch Misses

When execution hits a program counter address not present in the generated driver image, or during early boot upload phases before code matches a compiled shape, execution delegates to `sms_dispatch_miss()` [docs/Z80_STATIC_RECOMP.md:41-49]() [runner/z80_recomp.c:104-127]().

### Fallback Mechanics
1. `z80_recomp_mirror_to_interpreter()` synchronizes `g_z80` state into the SuperZazu interpreter instance (`&g_machine.z80`) [runner/z80_recomp.c:106-107]().
2. Pending interrupts are temporarily suppressed during the single-instruction capsule step to avoid duplicate processing [runner/z80_recomp.c:108-115]().
3. `z80_step(fallback)` executes the instruction via the interpreter [runner/z80_recomp.c:116]().
4. `z80_recomp_restore_from_interpreter()` updates `g_z80` with the resulting state [runner/z80_recomp.c:117]().
5. Fallback statistics (`s_fallback_steps` and `s_fallback_unique_pcs`) are updated for diagnostic tracking [runner/z80_recomp.c:120-126]().

```mermaid
graph TD
    subgraph "Execution Flow"
        STEP["z80_recomp_step_one"] --> CHK{"PC in Generated Image?"}
        CHK -->|Yes| GEN["Execute Generated Code"]
        CHK -->|No| MISS["sms_dispatch_miss(addr)"]
        MISS --> MIR["z80_recomp_mirror_to_interpreter"]
        MIR --> INT["z80_step (SuperZazu)"]
        INT --> RST["z80_recomp_restore_from_interpreter"]
        RST --> ACC["accept_interrupts"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Fallback dispatch flow when encountering uncompiled PCs.*

Sources: [docs/Z80_STATIC_RECOMP.md:41-50](), [runner/z80_recomp.c:104-187]()

---

# Page: Genesis Runtime (runner/)

# Genesis Runtime (runner/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/audio/mixer.h](runner/audio/mixer.h)
- [runner/cmd_server.c](runner/cmd_server.c)
- [runner/frame_record.h](runner/frame_record.h)
- [runner/frame_snapshots.c](runner/frame_snapshots.c)
- [runner/glue.c](runner/glue.c)
- [runner/glue.h](runner/glue.h)
- [runner/include/backend_decls.h](runner/include/backend_decls.h)
- [runner/main.c](runner/main.c)
- [runner/reverse_debug.c](runner/reverse_debug.c)
- [runner/reverse_debug.h](runner/reverse_debug.h)
- [runner/video/genesis_machine.h](runner/video/genesis_machine.h)

</details>



The `runner/` directory contains the SDL2 frontend and native execution runtime for `segagenesisrecomp`. It acts as the host environment that loads game specs, manages the window and audio devices, runs the execution scheduler, handles input, and hosts developer tools like the TCP command server and reverse debuggers [runner/main.c:1-7](). 

The runtime bridges static recompiled C code (generated by GenesisRecomp) with real-time hardware emulation components (such as the VDP, YM2612/PSG audio, and Z80 co-processors).

```mermaid
graph TD
    subgraph "Host Environment"
        A["main.c"] --> B["app_config.c"]
        A --> C["game_spec.h"]
    end
    subgraph "Execution & State"
        A --> D["glue.c"]
        D --> E["genesis_machine.h"]
    end
    subgraph "Subsystems"
        E --> F["genesis_vdp.h"]
        E --> G["mixer.h"]
        E --> H["gamepad.h"]
    end
    subgraph "Tooling"
        A --> I["cmd_server.c"]
        I --> J["reverse_debug.h"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [runner/main.c:1-7](), [runner/glue.c:1-8](), [runner/video/genesis_machine.h:1-27](), [runner/cmd_server.c:1-8]()*

---

## 3.1. Frontend, Configuration and Game Spec

The frontend lifecycle is anchored by `main.c`, which handles executable directory resolution (`init_exe_dir`), platform-specific entry points (including Android files-directory scanning), and SDL2 window creation [runner/main.c:46-124](). It loads game configuration and ROM verification headers to validate execution specs against the provided binary.

For details, see [Frontend, Configuration and Game Spec](#3.1).

*Sources: [runner/main.c:46-124]()*

---

## 3.2. Glue Layer, Fibers and Dispatch

Execution between the host harness and the recompiled 68K code is coordinated by `glue.c`. It implements the `genesis_runtime.h` contract, utilizing cooperative fibers (`fiber_compat.h`) to yield control between the scheduler and game logic [runner/glue.c:1-23](). It manages cycle accounting, interrupt delivery (`glue_handle_interrupt`), and fallback handling for dispatch misses [runner/glue.c:77-138]().

For details, see [Glue Layer, Fibers and Dispatch](#3.2).

*Sources: [runner/glue.c:1-23](), [runner/glue.c:77-138]()*, [runner/glue.h:1-66]()

---

## 3.3. Video: VDP and Machine Scheduler

The video subsystem is driven by `GenesisMachine` (`genesis_machine.h`), which ties together the clean-room `GVDP` implementation, the system bus, and the embedded `z80` core [runner/video/genesis_machine.h:20-27](). The machine scheduler runs per-scanline execution chunks, synchronizing the recompiled 68K fiber with video raster milestones.

```mermaid
graph TD
    subgraph "Scheduler & Machine"
        MS["machine_run_frame()"] --> MR["glue_run_game_chunk()"]
        MS --> Z80["z80_step()"]
        MS --> VDP["GVDP (genesis_vdp.h)"]
    end
    subgraph "Presentation"
        VDP --> SINK["GenesisScanlineSink"]
        SINK --> SDL["SDL2 Framebuffer"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [runner/video/genesis_machine.h:20-27](), [runner/video/genesis_machine.h:64-68]()*

For details, see [Video: VDP and Machine Scheduler](#3.3).

*Sources: [runner/video/genesis_machine.h:1-70]()*

---

## 3.4. Audio Subsystem

Audio mixing and synthesis are managed via a cycle-stamped event queue (`event_queue.h`) that captures register writes from the 68K execution stream [runner/glue.c:37-39](). The audio mixer (`mixer.h`) drains these events at sub-sample cycle granularity, feeding the YM2612 FM wrapper and SN76489 PSG implementations to eliminate buffer collapse artifacts [runner/audio/mixer.h:1-25]().

For details, see [Audio Subsystem](#3.4).

*Sources: [runner/glue.c:37-39](), [runner/audio/mixer.h:1-25]()*

---

## 3.5. Input: Gamepads, Mapping and Input Scripts

Input handling processes multi-player controller states through `gamepad.h` and `input_map.h`, supporting standard 3-button and 6-button controller configurations. The subsystem also provides deterministic input script playback hooks to automate regression testing and demos.

For details, see [Input: Gamepads, Mapping and Input Scripts](#3.5).

*Sources: [runner/main.c:183-184]()*, [runner/video/genesis_machine.h:45-46]()

---

## 3.6. Save States, Rewind and Reverse Debug

Run-state persistence and rollback capabilities rely on structured snapshotting. `frame_record.h` and `frame_snapshots.c` capture the discrete states of the 68K register file (`M68KRegSnap`), Z80 state (`Z80RegSnap`), VDP memory and registers (`VdpSnap`), and work RAM into a rolling history buffer [runner/frame_snapshots.c:42-151](), [runner/frame_record.h:154-174]().

For details, see [Save States, Rewind and Reverse Debug](#3.6).

*Sources: [runner/frame_snapshots.c:42-151](), [runner/frame_record.h:154-174]()*

---

## 3.7. Command Server and Debug Tooling

Developer tooling is exposed via a non-blocking JSON-line TCP debug server (`cmd_server.c`) listening on port 4378 [runner/cmd_server.c:1-8](). It allows external debuggers and scripts to query subsystem states, set watchpoints, dump VRAM/CRAM, and control the Tier-1/Tier-2 reverse debuggers implemented in `reverse_debug.c` [runner/cmd_server.c:42-44](), [runner/reverse_debug.h:1-21]().

For details, see [Command Server and Debug Tooling](#3.7).

*Sources: [runner/cmd_server.c:1-8](), [runner/reverse_debug.h:1-21]()*

---

## 3.8. Netplay and Rollback

When enabled (`GENESIS_HAS_RECOMP_NET`), the runtime integrates with `recomp-net` modules (`genesis_netplay.h`, `genesis_netplay_rb.h`) to provide lobby management, state rollback synchronization, and loopback scripts for deterministic netplay testing [runner/main.c:194-198]().

For details, see [Netplay and Rollback](#3.8).

*Sources: [runner/main.c:194-198]()*

---

# Page: Frontend, Configuration and Game Spec

# Frontend, Configuration and Game Spec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/app_config.c](runner/app_config.c)
- [runner/app_config.h](runner/app_config.h)
- [runner/cmd_server.c](runner/cmd_server.c)
- [runner/game_spec.h](runner/game_spec.h)
- [runner/glue.c](runner/glue.c)
- [runner/local_states.c](runner/local_states.c)
- [runner/local_states.h](runner/local_states.h)
- [runner/main.c](runner/main.c)
- [runner/overlay_draw.c](runner/overlay_draw.c)
- [tests/runtime/video_mod_test.c](tests/runtime/video_mod_test.c)

</details>



This page documents the initialization lifecycle, persistent configuration management, ROM identity validation, game specification integration, and local state/overlay subsystems managed by the shared SDL2 frontend (`runner/main.c`) and its supporting modules.

---

## 1. Main Lifecycle and Execution Architecture (`main.c`)

The frontend owns the SDL2 initialization sequence, execution loop pacing, platform-specific path resolution, and developer instrumentation integration. Execution begins by initializing the executable's root directory (`s_exe_dir`) via platform APIs (`GetModuleFileNameA` on Windows, `/proc/self/exe` or `APPIMAGE` environments on Linux, and external storage paths on Android) [runner/main.c:46-124](). This guarantees that persistent assets, configuration files (`settings.ini`, `rom.cfg`), and outputs (such as `dispatch_misses.toml`) anchor next to the executable regardless of the current working directory [runner/main.c:41-44]().

Platform-specific ROM loading handles direct file arguments or fallback file-picker subprocesses (`run_picker_cmd`) on non-Windows/non-Android hosts, alongside extension-vetted directory scans on Android that enforce header validation (`rom_has_sega_header`) to reject non-ROM binaries like save states [runner/main.c:134-172]().

### Diagram: Frontend Lifecycle and Module Integration

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Platform Init & Exe Path Resolution"] --> B["ROM Selection & Header Validation"]
        B --> C["Game Initialization & Loop Pacing"]
        C --> D["SDL2 Audio, Video & Input Tick"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["init_exe_dir(argv[0])"] --> F["rom_has_sega_header(path)"]
        F --> G["g_game_spec.call_entry_point()"]
        G --> H["glue_end_of_wall_frame()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: [runner/main.c:79-150](), [runner/glue.c:73-115]()*

---

## 2. ROM Identity, Verification and Game Spec (`game_spec.h`)

The runner remains completely game-agnostic through the `GameSpec` structure defined in `runner/game_spec.h` [runner/game_spec.h:1-21](). Each recompiled title compiles a single translation unit defining `const GameSpec g_game_spec` [runner/game_spec.h:5-8](). 

### ROM Identity Checks
Before executing generated entry points, the launcher validates identity fields stored in `GameSpec`:
* `expected_rom_crc32`: Expected CRC32 hash of the raw ROM binary (0 skips validation) [runner/game_spec.h:76-79]().
* `expected_rom_size`: Expected file size in bytes (e.g., `0x80000` for Sonic 1, `0x100000` for Sonic 2) [runner/game_spec.h:81-83]().

### GameSpec Structure & Callbacks
The struct coordinates execution hooks, rendering configurations, save-state serialization, and battery SRAM geometries:
* `call_entry_point`: Main thread entry point wrapping recompiled C functions [runner/game_spec.h:130-135]().
* `tier3_floor_default`: Opt-in interpreter floor default (`m68k_interp`) for computed-dispatch misses [runner/game_spec.h:89-93]().
* `sram_start` / `sram_end`: Inclusive byte ranges for cartridges (such as *Sonic 3 & Knuckles*) whose standard headers do not declare SRAM geometry [runner/game_spec.h:103-118]().
* `state_save` / `state_load`: Optional host-native snapshot callbacks providing game-specific serialization beyond the raw machine state [runner/game_spec.h:58-61]().

Sources: [runner/game_spec.h:40-136]()

---

## 3. Persistent Configuration and Runtime Settings (`app_config.c`, `app_config.h`)

Persistent state is managed by `AppConfig` and stored in `settings.ini` located next to the executable [runner/app_config.h:1-10](). The configuration file uses an INI format with sections for `[video]`, `[audio]`, `[launcher]`, `[mods.widescreen]`, `[rewind]`, and per-player bindings (`[input.p1]` through `[input.p6]`) [runner/app_config.c:98-118]().

### Configuration Schema
The `AppConfig` structure tracks core user preferences:
```c
typedef struct AppConfig {
    int window_scale;
    int fullscreen;
    int linear_filter;
    int widescreen;
    int widescreen_cells;
    int custom_widescreen;
    int custom_aspect;
    int volume;
    int skip_launcher;
    int rewind_enabled;
    int rewind_depth;
    int rewind_interval;
} AppConfig;
```
*(Source: [runner/app_config.h:20-37]())*

### Parsing & Default Fallbacks
* `app_config_defaults()` initializes fallback values [runner/app_config.c:29-43]().
* `app_config_load()` processes line-by-line using custom string trimming and section tracking, loading both `AppConfig` parameters and player input maps (`g_input_map`) [runner/app_config.c:91-169]().
* `rom_cfg_read()` and `rom_cfg_write()` manage `rom.cfg`, a single-line file storing the absolute path of the last launched ROM to support `skip_launcher` workflows [runner/app_config.h:67-70]().

### Diagram: Configuration Loading Data Flow

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        A["app_config_defaults()"] --> B["app_config_load(path)"]
        B --> C["settings.ini"]
        C --> D["AppConfig g_app_config"]
        C --> E["InputMap g_input_map"]
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        F["Initialize Defaults"] --> G["Parse INI Sections"]
        G --> H["Apply Video and Input Settings"]
    end

    F -.-> A
    G -.-> B
    H -.-> D
    H -.-> E
```
*Sources: [runner/app_config.c:12-168](), [runner/app_config.h:41-56]()*

Sources: [runner/app_config.c:1-177](), [runner/app_config.h:1-76]()

---

## 4. Local Rewind, State Browser and Overlays (`local_states.c`, `overlay_draw.c`)

The local rewind and save state browser subsystems (`runner/local_states.c`) provide whole-machine rewind buffers and a graphical slot manager (`native_save_N.bin`) [runner/local_states.c:1-4]().

### Snapshot Ring and Rewind Cadence
* `genesis_local_states_configure()` initializes the `RbeSnapRing` instance with configurable depth (clamped between 4 and 240) and snapshot intervals [runner/local_states.c:63-87]().
* `genesis_local_states_note_frame()` downsamples the active video frame into a 128×90 ARGB thumbnail (`s_live_thumb`) and stores serialized state blobs into the ring buffer at regular guest-frame cadences [runner/local_states.c:133-161]().

### Overlay Rendering primitives (`overlay_draw.c`)
Visual elements and HUD text are rendered via bitmapped font primitives (`FONT8`, ASCII 32–90) [runner/overlay_draw.c:9-40]():
* `gen_ovl_fill_rect()`: Draws solid color rectangles onto target frame buffers [runner/overlay_draw.c:42-53]().
* `gen_ovl_stroke_rect()`: Draws rectangular outlines [runner/overlay_draw.c:55-62]().
* `gen_ovl_draw_char()` and `gen_ovl_draw_text()`: Render scaled text strings over native frame outputs [runner/overlay_draw.c:64-95]().

Sources: [runner/local_states.c:1-208](), [runner/overlay_draw.c:1-95]()

---

# Page: Glue Layer, Fibers and Dispatch

# Glue Layer, Fibers and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/audio/mixer.h](runner/audio/mixer.h)
- [runner/cmd_server.c](runner/cmd_server.c)
- [runner/cmd_server_stub.c](runner/cmd_server_stub.c)
- [runner/fiber_compat.c](runner/fiber_compat.c)
- [runner/fiber_compat.h](runner/fiber_compat.h)
- [runner/frame_record.h](runner/frame_record.h)
- [runner/frame_snapshots.c](runner/frame_snapshots.c)
- [runner/glue.c](runner/glue.c)
- [runner/glue.h](runner/glue.h)
- [runner/include/backend_decls.h](runner/include/backend_decls.h)
- [runner/main.c](runner/main.c)
- [runner/reverse_debug.c](runner/reverse_debug.c)
- [runner/reverse_debug.h](runner/reverse_debug.h)
- [runner/video/genesis_machine.h](runner/video/genesis_machine.h)
- [sonicthehedgehog/sonic1_spec.c](sonicthehedgehog/sonic1_spec.c)
- [tests/runtime/fiber_snapshot_test.c](tests/runtime/fiber_snapshot_test.c)

</details>



## Purpose and Scope
This section covers the glue layer implementation (`runner/glue.c`), the cooperative game fiber scheduler (`runner/fiber_compat.c`), bus memory wrappers, cycle accounting mechanisms, and dispatch miss handling [runner/glue.c:1-7](). The glue layer acts as the bridge between the statically recompiled M68K C code (emitted by GenesisRecomp) and the native SDL2 runtime frontend (`runner/main.c`) [runner/main.c:1-7](). 

For details on the fallback execution model, cycle cost tables, and interpreter floor used during dispatch misses, see [Tier-3 Interpreter Floor](#3.2.1).

Sources: `runner/glue.c:1-7`, `runner/main.c:1-7`, `runner/fiber_compat.c:1-8`

---

## 1. Glue Layer ABI and Runtime Contract (`glue.c`)
The glue layer provides the global state and function interfaces required by the `genesis_runtime.h` contract [runner/glue.c:60-70](). It owns the CPU state structure (`M68KState g_cpu`), the 4 MB ROM shadow buffer (`g_rom`), optional expansion ROM buffers (`g_rom_ext`), and the 68K 64 KB work RAM shadow (`g_ram`) [runner/glue.c:64-70](). 

Additionally, it tracks global execution metrics such as `g_frame_count`, controller inputs (`g_controller1_buttons`), and instruction telemetry (`g_native_insn_count`) [runner/glue.c:73-108](). The runtime architecture guarantees that recompiled functions interact with these buffers using standard ABI conventions defined by the ahead-of-time code generator.

Sources: `runner/glue.c:60-110`, `runner/glue.h:1-20`

---

## 2. Cooperative Game Fibers (`fiber_compat.c`)
To allow the recompiled M68K code to yield mid-execution back to the main runner loop for VBlank and raster operations, the runtime uses a cooperative fiber implementation built on top of vendored `minicoro` assembly routines [runner/fiber_compat.h:1-21]() [runner/fiber_compat.c:30-36](). 

The engine allocates dedicated stack mappings equipped with no-access guard pages (`FIBER_GUARD_BYTES`) to catch stack overflows before they corrupt adjacent scheduler structures [runner/fiber_compat.c:12-22]() [runner/fiber_compat.h:76-77]().

### Fiber Runtime Architecture
```mermaid
graph TD
    subgraph "Scheduler Domain"
      A["main.c (SDL2 Event Loop)"] -->|fiber_switch| B["fiber_convert_thread()"]
    end
    subgraph "Game Fiber Domain"
      B -->|fiber_switch| C["fiber_create() / fiber_entry"]
      C -->|glue_yield_for_vblank| A
      C -->|check_cycle_budget| A
    end
    subgraph "Guard Protection"
      D["FIBER_GUARD_BYTES (64KB)"] -.->|faults on overflow| C
    end
```
*Sources: `runner/fiber_compat.h:22-46`, `runner/fiber_compat.c:70-98`*

Sources: `runner/fiber_compat.h:1-46`, `runner/fiber_compat.c:1-98`

---

## 3. Bus Wrappers and Memory Interface
Memory access from recompiled code and the native runtime is mediated by host memory wrappers [runner/include/genesis_host_mem.h:1-5]() [runner/glue.h:5](). These interfaces handle byte-swapping, unaligned accesses, and memory-mapped input/output (MMIO) routing for the VDP, PSG, and YM2612 chips without relying on external emulation core dependencies in native builds [runner/include/backend_decls.h:1-12]().

Sources: `runner/include/genesis_host_mem.h:1-5`, `runner/include/backend_decls.h:1-12`, `runner/glue.h:4-5`

---

## 4. Cycle Accounting and Pacing Modes
The glue layer maintains a cycle accumulator (`g_cycle_accumulator`) and audio cycle tracking (`g_audio_cycle_counter`) to synchronize recompiled M68K execution with hardware timing [runner/glue.c:77-90](). 

Execution pacing can operate under two distinct modes controlled by `g_pacing_mode` [runner/glue.c:147]():
- `GLUE_PACING_FIBER_FULL`: The game fiber runs at full host speed until it reaches a VBlank yield point [runner/glue.h:68-70]().
- `GLUE_PACING_CYCLE_ACCURATE`: The game fiber is strictly capped against the NTSC wall-frame cycle budget (`NTSC_CYCLES_PER_WALL_FRAME`, 127,856 cycles), enforcing an exact 1-VBla-per-wall-frame invariant [runner/glue.c:93]() [runner/glue.h:71-75]().

Sources: `runner/glue.c:77-101`, `runner/glue.h:67-91`

---

## 5. Dispatch Misses and Interpreter Fallback
When a recompiled block encounters an un-translated execution target or a missing dispatch table entry, it registers a dispatch miss (`g_miss_count_any`) [runner/glue.c:149](). Rather than failing silently, the runtime invokes fallback mechanisms [runner/glue.c:24-28]().

### Dispatch and Fallback Control Flow
```mermaid
graph TD
    subgraph "Execution Pipeline"
      A["Recompiled M68K Block"] -->|Target Found| B["Native C Execution"]
      A -->|Target Missing| C["Dispatch Miss (g_miss_count_any)"]
      C -->|Fallback Trigger| D["m68k_interp.h (Tier-3 Interpreter)"]
      D -->|Execute Instruction| E["State Update & Cosim Check"]
    end
```
*Sources: `runner/glue.c:24-28`, `runner/glue.c:149-157`*

For details on the fallback execution floor, cycle cost tables, and interpreter state integration, see [Tier-3 Interpreter Floor](#3.2.1).

Sources: `runner/glue.c:24-28`, `runner/glue.c:149-157`

---

# Page: Tier-3 Interpreter Floor

# Tier-3 Interpreter Floor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SEGA_CD_REUSE.md](docs/SEGA_CD_REUSE.md)
- [recompiler/src/rom_parser.c](recompiler/src/rom_parser.c)
- [recompiler/src/rom_parser.h](recompiler/src/rom_parser.h)
- [runner/cd/cdd.c](runner/cd/cdd.c)
- [runner/cd/cdd.h](runner/cd/cdd.h)
- [runner/cd/m68k_floor.c](runner/cd/m68k_floor.c)
- [runner/game_cycles.h](runner/game_cycles.h)
- [runner/m68k_interp.c](runner/m68k_interp.c)
- [runner/m68k_interp.h](runner/m68k_interp.h)
- [tests/harness/rom_parser_test.c](tests/harness/rom_parser_test.c)
- [tests/segacd/bios_dual_probe.c](tests/segacd/bios_dual_probe.c)
- [tests/segacd/cdd_test.c](tests/segacd/cdd_test.c)
- [tests/segacd/execution_floor_test.c](tests/segacd/execution_floor_test.c)
- [tests/segacd/floor_divide_test.c](tests/segacd/floor_divide_test.c)
- [tests/segacd/probe_pc_roots_test.py](tests/segacd/probe_pc_roots_test.py)
- [tests/segacd/step_emit_test.c](tests/segacd/step_emit_test.c)

</details>



## Purpose and Scope

The Tier-3 Interpreter Floor (`m68k_interp`) serves as the core fallback execution model for the static ahead-of-time M68K recompiler in `segagenesisrecomp`. When an indirect dispatch reaches an address that was not statically discovered during ROM parsing and control-flow analysis (a "dispatch miss"), the execution engine routes control to this interpreter. It executes the target instruction stream cleanly on the canonical runtime state, records coverage metrics, and returns control to the recompiled execution graph. This section covers the interpreter's decoder reuse, semantic parity with the C code generator, capsule execution modes, cycle cost management, and the Sega CD `m68k_floor` diagnostic variant.

Sources: `runner/m68k_interp.h:1-26` [runner/m68k_interp.h:1-26](), `runner/m68k_interp.c:1-14` [runner/m68k_interp.c:1-14]()

---

## 1. Core Architecture and Decoder Integration

The Tier-3 interpreter is designed around precision over recall: any instruction or effective address (EA) mode that is not explicitly implemented halts loudly with `M68KI_HALT_UNIMPL` rather than silently mis-executing. 

To maintain strict behavioral parity with statically emitted C code, `m68k_interp.c` reuses the recompiler's instruction decoder (`m68k_decoder.c`) and mirrors the flag formulas, size masking, and EA arithmetic defined in `code_generator.c`.

```mermaid
graph TD
    A["Dispatch Miss / Fallback"] -->|Invokes| B["m68k_interp_run_framed"]
    B -->|Fetches Instructions| C["busview_fetch8"]
    C -->|Decodes via| D["m68k_decode"]
    D -->|Resolves EA via| E["read_ea_ex / write_ea_ex"]
    E -->|Updates State| F["g_cpu (M68KState)"]
    E -->|Accesses Bus| G["m68k_read / m68k_write"]
```

*Figure 1: Data flow connecting dispatch misses to the shared decoder and runtime ABI in `m68k_interp.c`.*

Sources: `runner/m68k_interp.c:1-80` [runner/m68k_interp.c:1-80](), `runner/m68k_interp.h:27-30` [runner/m68k_interp.h:27-30]()

---

## 2. Fallback Execution and Capsule API

The interpreter provides multiple entry points depending on whether execution requires a simple block run, an edge-aware framed capsule, or a live work-RAM handler.

### Key Functions
* `m68k_interp_run(uint32_t entry_pc, uint32_t stop_pc)`: Executes instructions starting at `entry_pc` until `PC == stop_pc`. Subroutines called via `BSR`/`JSR` run recursively through the interpreter stack. [runner/m68k_interp.h:38-48]()
* `m68k_interp_run_framed(uint32_t entry_pc, uint32_t *out_exit_pc)`: An edge-aware fallback primitive that tracks net call depth and stops at the depth-0 return, peeking the return target without popping `A7` (A7-neutral). This ensures that native loose-A7 callers perform the single stack pop. [runner/m68k_interp.h:50-61]()
* `m68k_interp_run_ram_handler(uint32_t entry_pc, uint32_t *out_exit_pc)`: Executes RAM-resident code by fetching every instruction from live work RAM (`g_ram`). This preserves correctness for self-modifying copied handlers (e.g., raster handlers that patch their own source operands). [runner/m68k_interp.c:57-79](), [runner/m68k_interp.h:63-70]()
* `m68k_interp_step(void)`: Executes exactly one instruction at `g_cpu.PC` and advances the program counter. [runner/m68k_interp.h:71-77]()

Sources: `runner/m68k_interp.h:31-83` [runner/m68k_interp.h:31-83](), `runner/m68k_interp.c:57-79` [runner/m68k_interp.c:57-79]()

---

## 3. Cycle Cost Tables and Accounting

When operating under co-simulation or cycle-accurate diagnostic modes, the interpreter integrates instruction cycle costs. Baked instruction costs are defined in `game_cycles.h` via `game_insn_cost`. 

During execution, the interpreter accumulates cycle charges per instruction to maintain synchronization with the VDP scheduler and machine timing loops. Unimplemented opcodes trigger an immediate halt, logging the offending PC (`g_m68ki_bad_pc`) and opcode (`g_m68ki_bad_op`) alongside retired instruction counts (`g_m68ki_insn_count`).

Sources: `runner/m68k_interp.c:18-29` [runner/m68k_interp.c:18-29](), `runner/m68k_interp.h:94-98` [runner/m68k_interp.h:94-98]()

---

## 4. Sega CD `m68k_floor` Variant

For Sega CD execution and BIOS bring-up diagnostics, a specialized floor variant (`m68k_floor.h`) handles dual-68000 (Main and Sub CPU) coordination. 

The harness test `bios_dual_probe.c` initializes the Sega CD coordinator, main RAM, sub-CPU interfaces, and the interpreter floor to validate system vector tables and bus interactions.

```mermaid
graph TD
    A["SegaCDCoordinator"] -->|Drives Timelines| B["bios_dual_probe.c"]
    B -->|Initializes| C["Main CPU Context"]
    B -->|Initializes| D["Sub CPU Context"]
    C -->|Executes via| E["m68k_floor (Interpreter)"]
    D -->|Executes via| F["m68k_floor (Interpreter)"]
    E -->|Captures Root PCs| G["floor-pc-roots-epoch-main.txt"]
    F -->|Logs Vector Changes| H["sub-vector-changes.jsonl"]
```

*Figure 2: Control flow of Sega CD dual-CPU execution and probing via `bios_dual_probe.c`.*

The test harness logs vector modification events and PC root exports, which are validated by automated test scripts such as `probe_pc_roots_test.py`.

Sources: `tests/segacd/bios_dual_probe.c:1-40` [tests/segacd/bios_dual_probe.c:1-40](), `tests/segacd/probe_pc_roots_test.py:1-50` [tests/segacd/probe_pc_roots_test.py:1-50]()

---

# Page: Video: VDP and Machine Scheduler

# Video: VDP and Machine Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/external/superzazu/VENDORED.txt](runner/external/superzazu/VENDORED.txt)
- [runner/external/superzazu/z80.c](runner/external/superzazu/z80.c)
- [runner/video/genesis_bus.c](runner/video/genesis_bus.c)
- [runner/video/genesis_bus.h](runner/video/genesis_bus.h)
- [runner/video/genesis_machine.c](runner/video/genesis_machine.c)
- [runner/video/genesis_vdp.c](runner/video/genesis_vdp.c)
- [runner/video/genesis_vdp.h](runner/video/genesis_vdp.h)
- [tests/runtime/vdp_host_sprite_test.c](tests/runtime/vdp_host_sprite_test.c)

</details>



## Purpose and Scope
This page provides an architectural overview of the clean-room Sega Genesis Video Display Processor (VDP 315-5313), the system bus layer (`GenesisBus`), and the per-scanline machine scheduler (`GenesisMachine`). Together, these subsystems coordinate the execution of recompiled 68K machine code, the Z80 audio processor, hardware interrupts, and raster-based rendering without relying on AGPL or restricted legacy codebases.

For detailed technical dives into specific rendering internals, refer to the child pages:
- [Scanline Composition and Tile Rows](#3.3.1) — Scalar vs batched plane composition, tile-row fetch, color LUT/DAC, sprite limits.
- [Widescreen, Host Sprites and Expansion ROM](#3.3.2) — Presentation-only extensions: widescreen canvas, host sprite/palette layers, expansion ROM support, known issues.

Sources: `runner/video/genesis_vdp.h:1-20`, `runner/video/genesis_bus.c:1-10`, `runner/video/genesis_machine.c:1-6`.

## VDP Core and Register Architecture
The VDP (`GVDP`) manages 64 KB of byte-addressed VRAM (`vram`), 64 CRAM entries storing 9-bit BGR palette data (`cram`), 40 vertical scroll words (`vsram`), and a 24-byte register file (`reg`) covering registers `$00` through `$17` [runner/video/genesis_vdp.h:28-74, runner/video/genesis_vdp.c:45-65]. Control port accesses operate via a two-write address/code state machine that decodes commands for VRAM, CRAM, and VSRAM reads and writes alongside DMA operations (`gvdp_reset`) [runner/video/genesis_vdp.c:105-123].

An always-on VDP event ring (`g_gvdp_events`) tracks register writes, completed control commands, DMA executions, and direct data-port writes to assist with port-level flight recording and debugging [runner/video/genesis_vdp.c:128-151].

Title: VDP Subsystem Architecture and State Components

```mermaid
graph TD
    CR["Control Port Writes"] --> FSM["Address and Code FSM\n(gvdp_reset / gvdp_init)"]
    FSM --> T["Memory Target Dispatch"]
    T --> VR["VRAM 64KB\n(runner/video/genesis_vdp.h)"]
    T --> CRMP["CRAM 64 Entries\n(runner/video/genesis_vdp.h)"]
    T --> VS["VSRAM 40 Words\n(runner/video/genesis_vdp.h)"]
    R["Register File $00-$17\n(runner/video/genesis_vdp.c)"] --> MODE["Mode and Display Flags"]
```
Sources: `runner/video/genesis_vdp.h:28-74`, `runner/video/genesis_vdp.c:45-123`, `runner/video/genesis_vdp.c:128-151`.

## System Bus and Memory Mapping
The bus layer (`GenesisBus`) routes memory transactions across the 68K address space, interfacing work RAM, ROM (`g_rom`), battery-backed cartridge SRAM (`sram`), VDP ports, I/O controllers, and audio components (`GenesisBus`) [runner/video/genesis_bus.c:14-18, runner/video/genesis_bus.h:27-76]. It handles Z80 bus requests (`z80_busreq`), reset lines (`z80_reset_off`), and YM2612 timer B synchronization (`ym_timer_update`) to ensure CPU-visible status flags match hardware behavior [runner/video/genesis_bus.h:35-51, runner/video/genesis_bus.c:81-95].

Sources: `runner/video/genesis_bus.h:27-76`, `runner/video/genesis_bus.c:14-131`.

## Machine Scheduler and Timing Coordination
The machine scheduler (`GenesisMachine`) coordinates the per-scanline frame loop, driving the recompiled 68K fiber chunks (`glue_run_game_chunk`), the superzazu Z80 integration, and VDP interrupt generation [runner/video/genesis_machine.c:1-6, runner/video/genesis_machine.c:148-150]. It manages master cycle accounting per frame and scanline, tracking audio events and synchronization milestones across chips (`chip_trace.c`) [runner/video/genesis_machine.c:15-27].

Title: Machine Scheduler and Execution Flow

```mermaid
graph TD
    M["GenesisMachine Scheduler\n(runner/video/genesis_machine.c)"] -->|steps per-scanline| B["GenesisBus\n(runner/video/genesis_bus.c)"]
    B -->|controls/accesses| V["GVDP VDP State\n(runner/video/genesis_vdp.h)"]
    V -->|emits scanline rows| F["Frontend / Display Callbacks"]
    M -->|runs fiber chunk| CPU["Recompiled 68K CPU"]
    M -->|steps core| Z80["Superzazu Z80\n(runner/external/superzazu/z80.c)"]
```
Sources: `runner/video/genesis_machine.c:1-27`, `runner/video/genesis_machine.c:148-150`, `runner/video/genesis_bus.h:27-76`.

## Child Pages Overview
- **[Scanline Composition and Tile Rows](#3.3.1)**: Covers scalar vs batched plane composition algorithms, tile-row fetching mechanics, color LUT and DAC output scaling, and hardware sprite limit enforcement.
- **[Widescreen, Host Sprites and Expansion ROM](#3.3.2)**: Explores presentation-only extensions, including expanded horizontal canvas dimensions, custom host sprite/palette injection layers, and expansion ROM binding.

Sources: `runner/video/genesis_vdp.h:32-55`, `tests/runtime/vdp_host_sprite_test.c:1-40`.

---

# Page: Scanline Composition and Tile Rows

# Scanline Composition and Tile Rows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SHADOW_ENHANCEMENTS.md](docs/SHADOW_ENHANCEMENTS.md)
- [runner/audio/audio_shadow.c](runner/audio/audio_shadow.c)
- [runner/audio/audio_shadow.h](runner/audio/audio_shadow.h)
- [runner/audio/fm_shadow.cpp](runner/audio/fm_shadow.cpp)
- [runner/audio/fm_shadow.h](runner/audio/fm_shadow.h)
- [runner/video/color_lut.c](runner/video/color_lut.c)
- [runner/video/color_lut.h](runner/video/color_lut.h)
- [runner/video/genesis_dac.h](runner/video/genesis_dac.h)
- [runner/video/genesis_tile_row.h](runner/video/genesis_tile_row.h)
- [runner/video/genesis_vdp_compose.h](runner/video/genesis_vdp_compose.h)
- [tests/runtime/tile_row_test.c](tests/runtime/tile_row_test.c)
- [tests/runtime/vdp_compose_test.c](tests/runtime/vdp_compose_test.c)

</details>



This page details the implementation of scanline composition, pattern tile-row fetching, non-linear DAC color ladders, and present-time color lookup tables within the clean-room Sega Genesis/Mega Drive VDP runtime (`runner/video/`). These components handle the per-pixel rendering pipeline, translating VRAM tile patterns, plane attributes, and CRAM color data into final composited scanlines.

---

## 1. Tile-Row Fetch and Pattern Decoding

The VDP rasterizer renders background and window planes by fetching individual tile rows from VRAM. The `GenesisTileRow` structure and associated inline helpers in `runner/video/genesis_tile_row.h` manage immutable eight-pixel VRAM pattern rows, supporting horizontal and vertical flipping, palette selection, and sub-tile coordinate alignments [runner/video/genesis_tile_row.h:32-61]().

### Data Structures and Functions
- `GenesisTileRow`: Holds packed 32-bit pattern bits, attribute metadata, coordinate shift state, stepping directions, and active palette indices [runner/video/genesis_tile_row.h:32-37]().
- `gtile_row_begin()`: Initializes a row from VRAM given a tile attribute word, coordinate `x`, and scanline `y`, accounting for vertical and horizontal flip flags (`0x1000` and `0x0800`) [runner/video/genesis_tile_row.h:39-53]().
- `gtile_row_pixel()`: Extracts and advances the next pixel nibble from the active pattern row [runner/video/genesis_tile_row.h:55-61]().
- `gtile_packed_row()`: Expands a complete 4-byte pattern row into 8 native packed pixels using portable unsigned arithmetic without imposing ISA or alignment constraints [runner/video/genesis_tile_row.h:10-28]().

```mermaid
graph TD
    A["gtile_row_begin"] --> B["VRAM Pattern Address Lookup"]
    B --> C["GenesisTileRow State Initialization"]
    C --> D["gtile_row_pixel / gtile_packed_row"]
    D --> E["Palette and Priority Insertion"]
    
    subgraph "Code Entities"
    A
    B
    C
    D
    E
    end
```
*Sources: `runner/video/genesis_tile_row.h` [runner/video/genesis_tile_row.h:1-62](), `tests/runtime/tile_row_test.c` [tests/runtime/tile_row_test.c:1-53]()*

---

## 2. Scalar vs Batched Plane Composition

The VDP composition engine merges Plane A, Plane B, backdrop colors, and sprite layers into a unified scanline buffer. The header `runner/video/genesis_vdp_compose.h` provides both scalar fallback loops and optimized batched 8-pixel lane composition routines via `gvdp_compose_span()` [runner/video/genesis_vdp_compose.h:16-61]().

### Composition Mechanics
- `gvdp_compose_load()`: Loads 8 independent byte lanes using `memcpy` to preserve lane ordering across host architectures [runner/video/genesis_vdp_compose.h:10-11]().
- `gvdp_compose_select()`: Performs portable bitwise multiplexing between background planes and foreground sprite pixels based on opacity and priority flags [runner/video/genesis_vdp_compose.h:13-14]().
- **Shadow/Highlight Mode**: When enabled (`shadow_mode`), the compositor evaluates high-priority flags, shadow operators, and highlight operators to modify pixel indices (adding `+64` for shadow or `+128` for highlight) [runner/video/genesis_vdp_compose.h:36-42]().

```mermaid
graph TD
    PA["plane_a Stream"] --> CS["gvdp_compose_span"]
    PB["plane_b Stream"] --> CS
    SP["sprite Stream"] --> CS
    OP["opaque / high Stream"] --> CS
    CS --> BLK["Backdrop Selection"]
    BLK --> SEL["gvdp_compose_select Multiplexing"]
    SEL --> SHD["Shadow / Highlight Adjustment"]
    SHD --> OUT["Composited Scanline Span Out"]

    subgraph "Code Entities"
    CS["gvdp_compose_span"]
    SEL["gvdp_compose_select"]
    end
```
*Sources: `runner/video/genesis_vdp_compose.h` [runner/video/genesis_vdp_compose.h:1-62](), `tests/runtime/vdp_compose_test.c` [tests/runtime/vdp_compose_test.c:1-50]()*

---

## 3. Color DAC Ladder and Present-Time LUT

The Genesis VDP outputs 3-bit-per-channel color through a non-linear DAC ladder rather than a linear approximation, matching real hardware and oracle emulators [runner/video/genesis_dac.h:1-15]().

### DAC Levels and CRAM Mapping
The ladder defines distinct output levels for normal, shadow, and highlight states:
- **Normal**: `{0, 49, 87, 119, 146, 174, 206, 255}` [runner/video/genesis_dac.h:27]()
- **Shadow**: `{0, 27, 49, 71, 87, 103, 119, 130}` [runner/video/genesis_dac.h:28]()
- **Highlight**: `{130, 146, 157, 174, 190, 206, 228, 255}` [runner/video/genesis_dac.h:29]()

The `genesis_dac_cram_to_argb()` function converts 9-bit CRAM words (`0x0EEE` format) into `0xFFRRGGBB` ARGB8888 values [runner/video/genesis_dac.h:36-41]().

### Present-Time Color Lookup Tables (`ColorLut`)
Present-time screen color simulation is handled by `runner/video/color_lut.h` and `runner/video/color_lut.c`. This layer maps 9-bit Genesis colors to simulated CRT, Trinitron, composite, or linear display models using CIE colorimetry and Bradford adaptation [runner/video/color_lut.h:1-63](), [runner/video/color_lut.c:1-187]():
- `SCREEN_RAW`: Preserves the exact `×36` expansion bit-identically (default passthrough) [runner/video/color_lut.h:47]()
- `SCREEN_CRT`, `SCREEN_TRINITRON`, `SCREEN_COMPOSITE`: Apply console-appropriate phosphors, gamma curves, and black floors without synthesizing spatial composite artifacts (such as dot-crawl or NTSC blur) [runner/video/color_lut.h:48-52](), [docs/SHADOW_ENHANCEMENTS.md:45-66]()

*Sources: `runner/video/genesis_dac.h` [runner/video/genesis_dac.h:1-56](), `runner/video/color_lut.h` [runner/video/color_lut.h:1-104](), `runner/video/color_lut.c` [runner/video/color_lut.c:1-187](), `docs/SHADOW_ENHANCEMENTS.md` [docs/SHADOW_ENHANCESSIONS.md:1-105]() (or `docs/SHADOW_ENHANCEMENTS.md:1-105`)*

---

## 4. Sprite Limits and Evaluation Flow

The VDP sprite evaluator processes attribute tables per scanline, enforcing hardware limitations:
- **Sprite Limits per Scanline**: Restricts total visible sprites and tile-pixel widths per scanline depending on display mode (H32/H40). Exceeding limits triggers internal VDP overflow flags.
- **Priority Sorting**: Sprites are rendered according to their link indices and priority bit (`attr & 0x8000`), intersecting with Plane A and Plane B priority bits to determine final pixel visibility in `gvdp_compose_span()` [runner/video/genesis_vdp_compose.h:16-61]().

*Sources: `runner/video/genesis_vdp_compose.h` [runner/video/genesis_vdp_compose.h:1-62](), `runner/video/genesis_tile_row.h` [runner/video/genesis_tile_row.h:1-62]() *

---

# Page: Widescreen, Host Sprites and Expansion ROM

# Widescreen, Host Sprites and Expansion ROM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WIDESCREEN_ISSUES.md](WIDESCREEN_ISSUES.md)
- [docs/EXPANSION_ROM.md](docs/EXPANSION_ROM.md)
- [runner/video/genesis_expansion.h](runner/video/genesis_expansion.h)
- [runner/video/genesis_machine.c](runner/video/genesis_machine.c)
- [runner/video/genesis_vdp.c](runner/video/genesis_vdp.c)
- [runner/video/genesis_vdp.h](runner/video/genesis_vdp.h)
- [tests/runtime/vdp_host_sprite_test.c](tests/runtime/vdp_host_sprite_test.c)

</details>



## Purpose and Scope
This section covers presentation-only extensions to the Sega Genesis VDP (`315-5313`) and system bus architecture implemented in `segagenesisrecomp`. These features extend the native hardware capabilities without breaking the clean-room VDP execution model or simulation determinism. Topics include the widescreen rendering canvas and injection model, additive host sprite and host palette layers, optional expansion ROM mapping (`$400000-$7FFFFF`), and documented widescreen edge cases or known issues.

Sources:
- `runner/video/genesis_vdp.h:1-20`
- `runner/video/genesis_expansion.h:1-17`
- `docs/EXPANSION_ROM.md:1-32`
- `WIDESCREEN_ISSUES.md:1-17`

---

## 1. Widescreen Canvas and Post-Patch Injection Architecture
The widescreen subsystem employs a PSX-style **post-patch injection** refactor where the original, unmodified ROM is recompiled, and widescreen expansion is handled via recompiler `[[widescreen_site]]` injections that read a runtime margin variable (`g_ws_margin`). The rendering canvas accommodates H40 extended widths up to `GVDP_MAX_WIDTH` (512 pixels, allowing 320 active pixels plus up to 96 pixels of widescreen margin/side padding) [runner/video/genesis_vdp.h:28-35]().

Non-gameplay screens or letterboxing regions make use of the widescreen pillarbox bar sentinel (`GVDP_WS_BAR_INDEX`), a synthetic palette index mapped to opaque black by the display path [runner/video/genesis_vdp.h:44-50]().

```mermaid
graph TD
    subgraph "Recompiler / Code Generation"
        R["ROM Image"] -->|Injects| W["[[widescreen_site]]"]
        W -->|Reads| M["g_ws_margin"]
    end
    subgraph "Runtime Video Pipeline"
        M -->|Configures width| V["GVDP Scanline Renderer"]
        V -->|Emits Indices| B["GVDP_WS_BAR_INDEX (Pillarbox)"]
        V -->|Emits CRAM Indices| P["GVDP_TOTAL_PALETTE"]
        V -->|Composites| O["Output ARGB Frame Buffer"]
    end
```
*Figure 1: Widescreen Injection and Canvas Data Flow.*

Sources:
- `runner/video/genesis_vdp.h:28-55`
- `WIDESCREEN_ISSUES.md:1-17`

---

## 2. Host Sprites and Host Palette Layering
Host sprites are additive actors that a game or runtime extension draws from custom pattern data into the sprite layer immediately *after* every standard hardware SAT sprite. This preserves native sprite precedence, plane priorities, mid-frame palette swaps, and hardware shadow/highlight effects [runner/video/genesis_vdp.h:115-122]().

The host sprite contract relies on the `GVDPSpriteLayer` structure and `GVDPHostSprites` callback, registered via `gvdp_set_host_sprites` [runner/video/genesis_vdp.h:123-131](). For independent color definitions, host palettes are managed via `gvdp_set_host_palette` using a dedicated index block starting at `GVDP_HOST_PALETTE_BASE` [runner/video/genesis_vdp.h:51-55]().

```mermaid
graph TD
    subgraph "Host Sprite Integration"
        S["gvdp_render_scanline"] -->|Renders Native SAT Sprites| L["GVDPSpriteLayer"]
        CB["GVDPHostSprites Callback"] -->|Evaluates opaque[x] == 0| L
        L -->|Applies Priority| H["High/Low Priority Bit"]
        H -->|Assigns Index| CP["GVDP_HOST_PALETTE_BASE"]
    end
```
*Figure 2: Host Sprite Composition Pipeline.*

Sources:
- `runner/video/genesis_vdp.h:115-135`
- `tests/runtime/vdp_host_sprite_test.c:1-40`

---

## 3. Expansion ROM Support and Memory Mapping
Games can map an immutable, game-owned buffer at the address range `$400000-$7FFFFF` by initializing `g_rom_ext` and `g_rom_ext_size` [runner/video/genesis_expansion.h:3-5](), [docs/EXPANSION_ROM.md:1-5](). 

The bus lookup is handled via the inline helper `gbus_expansion_word`, which validates boundaries, fetches word-aligned data from the extension buffer, and handles odd byte bounds safely [runner/video/genesis_expansion.h:8-17]().

```mermaid
graph TD
    subgraph "Bus Layer"
        CPU["68K Execution / Bus Read"] -->|Address $400000-$7FFFFF| GE["gbus_expansion_word"]
    end
    subgraph "Expansion Memory"
        GE -->|Validates Offset| RO["g_rom_ext Buffer"]
        RO -->|Returns uint16_t Word| CPU
    end
```
*Figure 3: Expansion ROM Bus Interception.*

Sources:
- `runner/video/genesis_expansion.h:1-17`
- `docs/EXPANSION_ROM.md:1-10`

---

## 4. Known Issues, Widescreen Edge Cases and Fixes
Widescreen expansions for titles such as *Sonic the Hedgehog* and *Sonic the Hedgehog 2* involve addressing specific raster and memory wrap-around challenges [WIDESCREEN_ISSUES.md:10-48]().

- **Chemical Plant Zone (CPZ) Diagonal Corruption:** Resolved by removing `level_started_addr` restrictions, arming widescreen margins earlier during level load sequences, and widening background vertical-scroll row draws via configuration [WIDESCREEN_ISSUES.md:20-48]().
- **Discontinuous Left Margins / Floating Sprites:** Addressed by anchoring progressive screen fill operations (`loc_15758`) to `camera-16-margin` rather than static full-width offsets, preventing edge wrap artifacts, and widening `Sonic_LevelBound` calculations [WIDESCREEN_ISSUES.md:78-105]().

Sources:
- `WIDESCREEN_ISSUES.md:1-105`

---

# Page: Audio Subsystem

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/audio.c](runner/audio.c)
- [runner/audio.h](runner/audio.h)
- [runner/audio/event_order.h](runner/audio/event_order.h)
- [runner/audio/mixer.c](runner/audio/mixer.c)
- [tests/runtime/audio_event_order_test.c](tests/runtime/audio_event_order_test.c)
- [tests/runtime/audio_extra_test.c](tests/runtime/audio_extra_test.c)

</details>



## Purpose and Scope

The audio subsystem in `segagenesisrecomp` is responsible for cycle-accurate synthesis, event ordering, mixing, and host delivery of the Sega Genesis/Mega Drive sound hardware: the **Yamaha YM2612** FM synthesis chip and the **Texas Instruments SN76489** Programmable Sound Generator (PSG). 

Because the static recompiler runs ahead-of-time translated machine code while decoupled from a rigid raster clock, audio events (such as register writes from the M68K or Z80 CPUs) are queued with cycle stamps. The audio subsystem drains these queues at the end of each wall frame, advances chip state proportionally between writes to eliminate timing artifacts (like squelches and boops), mixes FM and PSG streams, applies clock-domain resampling via dynamic range control (DRC), and delivers the output to SDL2 audio devices or WAV capture files.

This is a parent page. For detailed technical information, refer to the child pages:
- **Chips: YM2612 and SN76489**: See [Chips: YM2612 and SN76489](#3.4.1) for the ymfm-backed FM wrapper, PSG implementation, event queues, and clock domains.
- **Mixing, DRC, Pacing and Observability**: See [Mixing, DRC, Pacing and Observability](#3.4.2) for the mixer logic, dynamic range compression (DRC), frame pacing, audio shadow/observability rings, and chip tracing tools.

---

## Architecture and Event Flow

The audio pipeline bridges the emulation thread (which produces timestamped writes) with the SDL audio callback thread (which consumes mixed host-rate PCM samples). 

```mermaid
graph TD
  subgraph "Emulation Thread"
    A["M68K / Z80 Execution"] -->|Timestamped Writes| B["event_queue.c"]
  end

  subgraph "Frame End / Mixer ([runner/audio/mixer.c]())"
    B -->|audio_event_pop| C["audio_event_order ([runner/audio/event_order.h]())"]
    C -->|Pair Guard & Spread| D["YM2612 & PSG Chip Steps"]
    D -->|Buffer Output| E["audio_flush ([runner/audio.c]())"]
  end

  subgraph "Host Delivery & DRC"
    E -->|rab_push| F["DRC Bridge & Resampler ([runner/recomp_audio_drc.h]())"]
    F -->|rab_pull| G["SDL Audio Callback ([runner/audio.c]())"]
  end

  Sources: runner/audio.c, runner/audio/mixer.c, runner/audio/event_order.h
```

### Key Components

1. **Event Queue and Ordering (`runner/audio/event_order.h`, `runner/audio/mixer.c`)**:
   As the emulated code runs, register writes are pushed to an event queue with cycle stamps. At the end of each frame, `audio_mixer_drain` (`[runner/audio/mixer.c:63-65]()`) pops these events, applies pair-guarding to prevent FM address/data splits from clobbering, sorts them stably by timestamp (`[runner/audio/event_order.h:10-50]()`), and spreads excessive bursts across frames.

2. **Synthesis and Mixing (`runner/audio/mixer.c`)**:
   The mixer advances the YM2612 and SN76489 chips incrementally between write events. This architectural design ensures envelope generators and LFOs progress at their precise cycle offsets rather than collapsing onto a single sample boundary. Volume balancing uses configurable divisors (`FM_VOL_DIV` = 1, `s_psg_vol_div` default = 8) (`[runner/audio/mixer.c:21-23]()`).

3. **Clock-Domain Bridge and DRC (`runner/audio.c`)**:
   The internal mix rate (matching the PSG base rate of ~223,721 Hz) is resampled to the host audio device rate (e.g., 48,000 Hz) using a persistent band-limited polyphase resampler combined with a P-only normalized-fill controller (`[runner/audio.c:6-13](), [runner/audio.c:137-146]()`).

4. **Observability and Capture (`runner/audio.h`)**:
   The runtime maintains always-on delivery depth rings and event rings to diagnose underruns or buffer drops (`[runner/audio.c:74-112]()`). Independent of speaker playback, users can initiate bit-exact WAV capture via `audio_wav_start` (`[runner/audio.h:57-63]()`).

---

## Subsystem APIs

The primary interface exposed by the audio subsystem is defined in `[runner/audio.h]()`:

| Function / Type | Role | Source Citation |
| :--- | :--- | :--- |
| `audio_init(int psg_sample_rate)` | Initializes the audio device, DRC bridge, and sample rate. | `[runner/audio.h:12]()` |
| `audio_flush(...)` | Mixes one video frame of FM and PSG data and pushes to the DRC bridge. | `[runner/audio.h:52-54]()` |
| `audio_set_master_volume(int pct)` | Adjusts speaker output gain (0–256 fixed-point) leaving WAV capture bit-exact. | `[runner/audio.h:17]()` |
| `audio_set_extra_source(AudioExtraSource)`| Registers an optional game-owned custom audio source mixer callback. | `[runner/audio.h:35]()` |
| `audio_wav_start(const char *path)` | Begins recording mixed stereo output to a WAV file. | `[runner/audio.h:61]()` |
| `audio_delivery_dump(const char *path)` | Dumps the depth and event delivery rings for debugging. | `[runner/audio.h:119]()` |

Sources: `runner/audio.h`, `runner/audio.c`, `runner/audio/mixer.c`, `runner/audio/event_order.h`

---

## Child Pages

For further implementation details, check the respective child pages:
- [Chips: YM2612 and SN76489](#3.4.1)
- [Mixing, DRC, Pacing and Observability](#3.4.2)

---

# Page: Chips: YM2612 and SN76489

# Chips: YM2612 and SN76489

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COSIM.md](COSIM.md)
- [runner/audio/event_queue.c](runner/audio/event_queue.c)
- [runner/audio/event_queue.h](runner/audio/event_queue.h)
- [runner/audio/sn76489.c](runner/audio/sn76489.c)
- [runner/audio/ym2612_ymfm.cpp](runner/audio/ym2612_ymfm.cpp)
- [runner/cosim.c](runner/cosim.c)
- [runner/cosim.h](runner/cosim.h)
- [runner/cosim_cycles.c](runner/cosim_cycles.c)
- [runner/cosim_state.c](runner/cosim_state.c)
- [runner/cosim_visible.c](runner/cosim_visible.c)
- [runner/include/genesis_clocks.h](runner/include/genesis_clocks.h)
- [tests/runtime/psg_span_test.c](tests/runtime/psg_span_test.c)
- [tools/divergence_report.py](tools/divergence_report.py)
- [tools/genesis_cosim.py](tools/genesis_cosim.py)

</details>



## Purpose and Scope
This page details the implementation of the audio subsystem chips in `segagenesisrecomp`, specifically the YM2612 FM synthesizer wrapper (`ym2612_ymfm.cpp`) and the clean-room SN76489 Programmable Sound Generator (`sn76489.c`). It covers clock domains, master timing derivations, the cycle-stamped audio event queue (`event_queue.c`), and differential co-simulation stream tracing.

Sources: `runner/audio/sn76489.c`, `runner/audio/ym2612_ymfm.cpp`, `runner/audio/event_queue.h`

---

## 1. Clock Domains and Master Timing
The Genesis hardware runs on a primary NTSC master clock crystal defined as `GENESIS_MASTER_CLOCK_NTSC` (`53693175` Hz) [runner/include/genesis_clocks.h:11-11](). All internal sub-systems derive their operating frequencies from this master rate:

- **PSG / Z80 Clock Domain**: The PSG and Z80 run at master divided by 15 (`~3.58` MHz), and the PSG sample divisor combines the Z80 divider and PSG sample divider to yield a sample rate tick per `240` master cycles (`~223.7` kHz) [runner/audio/sn76489.c:14-22]().
- **YM2612 FM Clock Domain**: The YM2612 chip runs at the 68K clock rate, which is master divided by 7 (`7,670,453` Hz) [runner/audio/ym2612_ymfm.cpp:42-43](). It emits one stereo sample every `144` chip clocks, translating to exactly `1008` master cycles per sample (`144 * 7`) [runner/audio/ym2612_ymfm.cpp:44-45]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Clock Domain Hierarchy"]
        A["Master Crystal NTSC"] --> B["Z80 / PSG Clock (Master / 15)"]
        A --> C["68K / YM2612 Clock (Master / 7)"]
        B --> D["PSG Sample Tick (Master / 240)"]
        C --> E["YM2612 Sample Tick (Master / 1008)"]
    end

    subgraph CodeEntitySpace ["Code Implementation Entities"]
        AA["GENESIS_MASTER_CLOCK_NTSC\ngenesis_clocks.h"] --> BB["PSG_SAMPLE_DIVISOR_MASTER\nsn76489.c"]
        AA --> CC["YM_CLOCK\nym2612_ymfm.cpp"]
        BB --> DD["sn76489.c: sn_advance()"]
        CC --> EE["ym2612_ymfm.cpp: ym2612_advance()"]
    end

    A --- AA
    B --- BB
    C --- CC
    D --- DD
    E --- EE
```
Sources: `runner/include/genesis_clocks.h:8-15]`, `runner/audio/sn76489.c:14-25]`, `runner/audio/ym2612_ymfm.cpp:40-47]()`

---

## 2. Audio Event Queue and Synchronization
To maintain synchronization between the recompiled M68K game fiber and the audio synthesizers, all register writes to FM ports (`$A04000-$A04006`) and PSG ports (`$C00011`) are intercepted and pushed into a single-producer, single-consumer event ring buffer (`AudioEvent`) [runner/audio/event_queue.h:1-12]().

Each event records a monotonic cycle stamp (`cycle_stamp`), a target port (`port`), and a data value (`value`) [runner/audio/event_queue.h:27-31](). The queue is dimensioned with `QUEUE_CAP` (`262144` entries) to handle large burst frames, such as the Sonic 1 PCM "Sega" scream processed inside a single V-int handler [runner/audio/event_queue.c:16-17]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Audio Event Flow"]
        F1["M68K Game Fiber / Z80 Write"] --> F2["audio_event_push()"]
        F2 --> F3["AudioEvent Ring Buffer s_ring"]
        F3 --> F4["Main Fiber Frame End Drain"]
        F4 --> F5["YM2612 & SN76489 Advance & Render"]
    end

    subgraph CodeEntitySpace ["Code Entity Binding"]
        P1["audio_event_push()\nevent_queue.c:124"] --> P2["s_ring[QUEUE_CAP]\nevent_queue.c:19"]
        P2 --> P3["audio_event_pop()\nevent_queue.h:38"]
        P3 --> P4["ym2612_advance()\nsn76489.c"]
    end

    F1 --- P1
    F2 --- P2
    F3 --- P3
    F4 --- P4
```
Sources: `runner/audio/event_queue.h:1-62]`, `runner/audio/event_queue.c:16-125]()`

---

## 3. YM2612 FM Synthesis Wrapper (`ym2612_ymfm.cpp`)
The YM2612 FM synthesis is handled by an AGPL-free wrapper backed by Aaron Giles' `ymfm` library (BSD-3-Clause, vendored under `runner/external/ymfm/`) [runner/audio/ym2612_ymfm.cpp:1-7](). 

- **Initialization**: `ym2612_init()` instantiates the `ymfm::ym2612` object using a minimal default interface struct (`YmfmIface`) and resets internal state [runner/audio/ym2612_ymfm.cpp:58-63]().
- **Advancement and Accumulation**: `ym2612_advance(uint32_t cycles_master)` accumulates master cycles in `s_master_accum`. When the accumulator reaches `MASTER_PER_SAMPLE` (`1008`), it generates sample blocks via `emit_samples()` [runner/audio/ym2612_ymfm.cpp:150-159]().
- **Gain & Low-Pass Filtering**: To match reference render levels and tame excess high-frequency energy from raw `ymfm` output, an attenuation factor (`YM_GAIN_NUM` / `YM_GAIN_DEN` = `195 / 256`) and a first-order hardware low-pass filter (`fm_lpf()`) are applied prior to storing samples in `s_scratch` [runner/audio/ym2612_ymfm.cpp:47-56, 80-98]().

Sources: `runner/audio/ym2612_ymfm.cpp:1-163]()`

---

## 4. SN76489 PSG Implementation (`sn76489.c`)
The SN76489 PSG model is implemented independently in clean-room C to avoid third-party copyleft code [runner/audio/sn76489.c:1-7](). 

- **Channels and Attenuation**: It models 3 square-tone channels and 1 LFSR noise channel with 4-bit logarithmic volume steps (`SN_VOL`, 2 dB/step, `0xF` = silence) [runner/audio/sn76489.c:9-12, 61-64]().
- **LFSR Noise Generation**: Implements the SMS/Genesis 16-bit noise LFSR with white-noise taps at bits 0 and 3, clocked via an internal divide-by-2 flip-flop (`noise_ff`) [runner/audio/sn76489.c:9-13, 123-130]().
- **Filtering**: A first-order low-pass filter defined by `SN_LPF_SAMPLE_MAGIC` (`2517`) and `SN_LPF_OUTPUT_MAGIC` (`60504`) rounds step edges and matches hardware output characteristics [runner/audio/sn76489.c:48-54, 134-142]().

Sources: `runner/audio/sn76489.c:1-158]()`

---

## 5. Co-Simulation and Stream Hashing
When compiled under `GENESIS_COSIM`, audio events pushed into `event_queue.c` are recorded in an always-on history ring (`s_hist`) [runner/audio/event_queue.c:77-87](). 

- **Stream Hash**: A stamp-independent cumulative FNV-1a hash (`s_stream_hash`) of all FM/PSG write port-value pairs is updated on every push (`audio_event_cosim_stream_hash()`) [runner/audio/event_queue.c:90-105](). This allows differential co-simulation harnesses to verify that both execution backends issue identical audio register sequences regardless of minor timing variations [runner/cosim_visible.c:32-34, 108-109]().

Sources: `runner/audio/event_queue.c:77-122]`, `runner/cosim_visible.c:32-35]()`

---

# Page: Mixing, DRC, Pacing and Observability

# Mixing, DRC, Pacing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GENESIS_AUDIO_FIDELITY.md](GENESIS_AUDIO_FIDELITY.md)
- [runner/audio/observability.c](runner/audio/observability.c)
- [runner/audio/observability.h](runner/audio/observability.h)
- [runner/frame_pacer.h](runner/frame_pacer.h)
- [runner/host_timing.h](runner/host_timing.h)
- [runner/recomp_audio_drc.h](runner/recomp_audio_drc.h)
- [tests/runtime/audio_drc_test.c](tests/runtime/audio_drc_test.c)
- [tests/runtime/frame_pacer_test.c](tests/runtime/frame_pacer_test.c)
- [tools/frame_wram_diff.py](tools/frame_wram_diff.py)
- [tools/host-stall-observer/CMakeLists.txt](tools/host-stall-observer/CMakeLists.txt)
- [tools/host-stall-observer/README.md](tools/host-stall-observer/README.md)
- [tools/host-stall-observer/fixture.c](tools/host-stall-observer/fixture.c)
- [tools/host-stall-observer/observe.c](tools/host-stall-observer/observe.c)
- [tools/ring_window_dump.py](tools/ring_window_dump.py)

</details>



## Purpose and Scope

This section covers the subsystems responsible for bridging guest emulation rates to host hardware: the clock-domain audio bridge with Dynamic Range Compression (DRC), host presentation frame pacing, audio observability ("boop" detection), and chip-level tracing tools. Because the runner operates as video-master and audio-slaved, audio samples produced at guest clock rates must be resampled and paced smoothly to match the host audio callback without crackling or dropping frames.

---

## 1. Audio Clock-Domain Bridge and DRC

The audio clock-domain bridge is implemented in `runner/recomp_audio_drc.h` [runner/recomp_audio_drc.h:1-128](). It provides a persistent band-limited polyphase windowed-sinc fractional resampler driven by a proportional (P-only) normalized-fill controller. It solves clock drift between the emulation thread (producer) and the host audio callback thread (consumer) without dropping samples or causing audible clicks.

```mermaid
graph TD
    subgraph "Producer Thread (Emulator)"
        A["rab_push"] --> B["SPSC Ring Buffer"]
    end
    subgraph "Bridge Controller & Resampler"
        B --> C["rab_pull"]
        C --> D["Polyphase Windowed-Sinc Resampler"]
        D --> E["P-Only Fill Controller"]
        E -->|"-= +/-0.5% Ratio Nudge"| D
    end
    subgraph "Consumer Thread (Host Audio)"
        C --> F["Host Audio Callback Output"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Audio clock-domain bridge data flow mapping Natural Language Space concepts to `rab_bridge` and `rab_push`/`rab_pull` functions.*

Sources: `runner/recomp_audio_drc.h` [runner/recomp_audio_drc.h:1-128]()

The configuration and control parameters are held in `rab_config` [runner/recomp_audio_drc.h:36-61](), while operational metrics and stats (such as `underrun_events` and `overflow_drops`) are tracked via `rab_stats` [runner/recomp_audio_drc.h:63-72](). The core bridge state structure `rab_bridge` manages the ring buffers, coefficients, and tracking cursors [runner/recomp_audio_drc.h:74-103]().

Sources: `runner/recomp_audio_drc.h` [runner/recomp_audio_drc.h:36-103]()

---

## 2. Frame Pacing Mechanics

Host presentation deadlines are managed independently of guest cycles using `FramePacer` in `runner/frame_pacer.h` [runner/frame_pacer.h:1-52](). It uses fractional accumulator steps to ensure NTSC timing (e.g., $60 / 1.001$ FPS) does not accumulate truncation error over millions of frames [tests/runtime/frame_pacer_test.c:8-22]().

```mermaid
graph TD
    subgraph "Host Presentation Pacing"
        FP["FramePacer struct"] -->|frame_pacer_init| NI["Initialize period & fraction"]
        NI --> DL["frame_pacer_deadline"]
        DL -->|Check active & drift| TC["Calculate Next Target Tick"]
        TC -->|Accumulate remainder| RA["Update Fractional Remainder"]
        RA -->|Return deadline| HP["Host Presentation"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Frame pacing workflow demonstrating deadline computation and fractional remainder adjustments.*

Sources: `runner/frame_pacer.h` [runner/frame_pacer.h:8-50](), `tests/runtime/frame_pacer_test.c` [tests/runtime/frame_pacer_test.c:8-22]()

The pacer resets cleanly upon entering or leaving turbo mode, preventing bursts of overdue frames after a stall [tests/runtime/frame_pacer_test.c:29-37]().

Sources: `runner/frame_pacer.h` [runner/frame_pacer.h:26-50](), `tests/runtime/frame_pacer_test.c` [tests/runtime/frame_pacer_test.c:29-37]()

---

## 3. Audio Observability and Transient Detector

Audio output inspection and transient detection are handled by `runner/audio/observability.h` [runner/audio/observability.h:1-45]() and `runner/audio/observability.c` [runner/audio/observability.c:1-175](). This subsystem tracks sample-to-sample derivative statistics (`|d/dt|`) per wall frame to flag potential clicks, pops, or audio "boops".

```mermaid
graph TD
    subgraph "Audio Observability Pipeline"
        FM["audio_obs_ingest_fm"] --> AC["Accumulate Peak & Sum Sq Delta"]
        PSG["audio_obs_ingest_psg"] --> AC
        AC --> TF["audio_obs_tick_frame"]
        TF --> RM["Compute Rolling Median (OBS_BASELINE_WIN)"]
        RM --> Eval{"Exceeds Threshold or Hard Peak?"}
        Eval -->|Yes| Log["Print [BOOP] Diagnostic to stderr"]
        Eval -->|No| Roll["Roll Baseline & Reset Accumulators"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Ingestion and anomaly detection flow for FM and PSG audio output.*

Sources: `runner/audio/observability.h` [runner/audio/observability.h:24-37](), `runner/audio/observability.c` [runner/audio/observability.c:67-175]()

Mono PSG and stereo FM streams are ingested separately due to differing clock rates and amplitude ranges [runner/audio/observability.c:11-16](). A rolling baseline window (`OBS_BASELINE_WIN = 120` frames) tracks quiet frames to dynamically flag sudden spikes without triggering on normal musical attacks [runner/audio/observability.c:37-42]().

Sources: `runner/audio/observability.c` [runner/audio/observability.c:11-16](), `runner/audio/observability.c` [runner/audio/observability.c:37-51]()

---

## 4. Chip Tracing, Tooling, and Fidelity Validation

Audio fidelity and chip behavior are validated against reference emulators using the Genesis Audio Fidelity Scorecard framework and inspection scripts.

- **`GENESIS_AUDIO_FIDELITY.md`**: Records deterministic validation passes, regression investigations (such as Sonic 1 jump-tail corrections), and spectral distance comparisons against oracle builds [GENESIS_AUDIO_FIDELITY.md:1-74]().
- **`tools/ring_window_dump.py`**: Pulls wall-frame windows from paged always-on Tier-1 `rdb_dump` or Tier-3 `t3_dump` rings into JSONL files [tools/ring_window_dump.py:1-81]().
- **`tools/frame_wram_diff.py`**: Performs wall-aligned WRAM comparisons between native and oracle builds using always-on frame rings to pinpoint exact divergence frames [tools/frame_wram_diff.py:1-73]().
- **`runner/host_timing.h`**: Captures bounded host hitch history and phase timings (input, simulation, audio, present) at session exit without impacting simulation clocks [runner/host_timing.h:1-61]().

Sources: `GENESIS_AUDIO_FIDELITY.md` [GENESIS_AUDIO_FIDELITY.md:1-80](), `tools/ring_window_dump.py` [tools/ring_window_dump.py:1-81](), `tools/frame_wram_diff.py` [tools/frame_wram_diff.py:1-73](), `runner/host_timing.h` [runner/host_timing.h:1-61]()

---

# Page: Input: Gamepads, Mapping and Input Scripts

# Input: Gamepads, Mapping and Input Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/cmd_server.h](runner/cmd_server.h)
- [runner/gamepad.c](runner/gamepad.c)
- [runner/gamepad.h](runner/gamepad.h)
- [runner/input_map.c](runner/input_map.c)
- [runner/input_map.h](runner/input_map.h)
- [runner/input_script.c](runner/input_script.c)
- [runner/input_script.h](runner/input_script.h)
- [tests/runtime/input_script_party.input](tests/runtime/input_script_party.input)
- [tests/runtime/input_script_party_test.c](tests/runtime/input_script_party_test.c)
- [tests/runtime/party_input_test.c](tests/runtime/party_input_test.c)

</details>



This section details the input subsystem of the `segagenesisrecomp` runner, covering physical gamepad abstraction via SDL2, the per-player rebindable input mapping architecture supporting up to six players, and the deterministic input scripting engine used for automated testing, regression suites, and scripted playthroughs.

---

## 1. Controller Hardware Integration (`gamepad.c` / `gamepad.h`)

The runner uses `SDL_GameController` to interface with physical controllers (`[runner/gamepad.h:1-25]()`). This abstraction provides unified support for Xbox-family controllers via XInput on Windows, PlayStation, Switch Pro controllers, and generic HID devices via SDL's controller mapping database (`[runner/gamepad.c:1-14]()`).

Key runtime responsibilities of the gamepad module include:
* **Hotplug Management**: Automatically detects device additions (`SDL_CONTROLLERDEVICEADDED`) and removals (`SDL_CONTROLLERDEVICEREMOVED`), assigning devices to the first available logical player slot (`[runner/gamepad.c:30-66]()`).
* **Deadzone Scaling**: Applies per-player analog deadzones (`deadzone_pct`) to analog axes when mapped to digital inputs (`[runner/gamepad.c:125-143]()`).
* **Special Shortcuts**: When player 1 is configured in 3-button mode, shoulder buttons and backing triggers serve edge-triggered host commands such as quicksave (`gamepad_consume_quicksave`), quickload (`gamepad_consume_quickload`), and turbo (`gamepad_turbo_held`) (`[runner/gamepad.h:16-25]`, `[runner/gamepad.c:107-118]()`).

Sources: `[runner/gamepad.h:1-63]()`, `[runner/gamepad.c:1-187]()`

---

## 2. Mapping Architecture & Multi-Player Party Input (`input_map.c` / `input_map.h`)

The input mapping layer (`[runner/input_map.h:1-102]()`) decouples physical inputs (keyboard scancodes and gamepad buttons/axes) from the 12 logical Genesis buttons (`GenesisButton`). 

### Logical Buttons and Devices
The `GenesisButton` enum covers standard 3-button controls and the 6-button arcade pad extension (`[runner/input_map.h:25-30]()`):
* **3-Button Pad**: `GB_UP`, `GB_DOWN`, `GB_LEFT`, `GB_RIGHT`, `GB_A`, `GB_B`, `GB_C`, `GB_START`
* **6-Button Extension**: `GB_X`, `GB_Y`, `GB_Z`, `GB_MODE`

The `InputDevice` bitmask (`[runner/input_map.h:34-39]()`) dictates which host sources contribute to a player's state:
* `INPUT_DEV_NONE` (0)
* `INPUT_DEV_KEYBOARD` (1)
* `INPUT_DEV_GAMEPAD` (2)
* `INPUT_DEV_BOTH` (3) — Combines keyboard and gamepad via a logical OR operation (the default for Player 1).

```mermaid
graph TD
    subgraph HostInputSources
        KB["SDL_GetKeyboardState"]
        GP["gamepad_player_mask"]
    end

    subgraph InputMappingLayer
        IM["InputMap g_input_map"]
        CM["input_current_mask(int player)"]
    end

    subgraph EmulatorBus
        EM["machine_set_pad / input_requested_cb"]
    end

    KB -->|input_map_key_mask| CM
    GP -->|gamepad_player_mask| CM
    IM --> CM
    CM -->|GPAD_* bitmask| EM

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `[runner/input_map.h:1-102](), [runner/input_map.c:1-133]()`*

### Multi-Player Support
Up to six logical players (`INPUT_MAX_PLAYERS = 6`) are supported independently `[runner/input_map.h:63-67]()`. Defaults establish Player 1 with keyboard arrows and primary action keys plus the first connected gamepad, while players 2 through 6 remain configurable via the settings interface or launcher (`[runner/input_map.c:38-94]()`).

Sources: `[runner/input_map.h:1-102]`, `[runner/input_map.c:1-134]`

---

## 3. Deterministic Input Scripts (`input_script.c` / `input_script.h`)

The input scripting engine executes plain-text timelines of button holds, releases, RAM assertions, and emulator commands once per wall frame (`[runner/input_script.h:1-35]()`). It enables headless test execution, regression suites, and automated demo playback.

### Directive Language Reference
Scripts consist of one directive per line (with `#` comments and blank lines permitted):
* `WAIT N` — Wait `N` frames before advancing the script pointer.
* `PLAYER N` — Target logical player `1..6` for subsequent button commands (`[runner/input_script.h:9-10]()`).
* `HOLD <BUTTON>` — Hold the specified button until explicitly released or script termination (`[runner/input_script.h:11]()`).
* `RELEASE [BUTTON]` — Release a specific button, or release all held buttons for the active player if no argument is given (`[runner/input_script.h:12]()`).
* `PRESS <BUTTON> N` — Hold a button for `N` frames, then automatically release it (`[runner/input_script.h:13]()`).
* `ASSERT_RAM8 / ASSERT_RAM16 <addr> <value>` — Fail-fast check verifying work RAM contents (`[runner/input_script.h:14-17]()`).
* `WAIT_RAM8 / WAIT_RAM16 <addr> <value>` — Block execution frame-by-frame until the specified RAM condition evaluates true (`[runner/input_script.h:14-17]()`).
* `WRITE_RAM8 / WRITE_RAM16 / WRITE_RAM32 <addr> <value>` — Modify 68K work RAM (`[runner/input_script.h:18-20]()`).
* `SCREENSHOT`, `SAVE_STATE`, `LOAD_STATE`, `DUMP_RAM`, `DUMP_VRAM` — Diagnostic file-system actions (`[runner/input_script.h:21-25]()`).
* `EXIT [code]` — Terminate execution with an optional status code (`[runner/input_script.h:26]()`).

```mermaid
graph TD
    subgraph InputScriptEngine
        SL["input_script_load(path)"]
        SK["input_script_tick(frame, r8, r16, w8, w16, w32)"]
        SM["input_script_mutates_state()"]
    end

    subgraph ScriptExecution
        OP["Parse Directives"]
        AW["Evaluate WAIT / WAIT_RAM*"]
        HM["Update s_held_mask[player]"]
    end

    SL --> OP
    SK --> AW
    AW --> HM
    SM -->|Refuses stateful scripts in netplay| NET["Netplay Guard"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `[runner/input_script.h:1-95](), [runner/input_script.c:1-183]()`*

### State Mutability and Netplay Safety
Scripts that modify machine state via `WRITE_RAM*`, `SAVE_STATE`, or `LOAD_STATE` are flagged by `input_script_mutates_state()` (`[runner/input_script.h:46-50]()`). Such scripts are rejected during netplay sessions, restricting multiplayer netplay to input-only timelines.

Sources: `[runner/input_script.h:1-96]`, `[runner/input_script.c:1-183]`

---

## 4. Testing and Validation Harnesses

The input subsystem is backed by comprehensive integration tests verifying multi-player bindings, virtual device attachment, and script timeline execution:
* **Party Input Test (`party_input_test.c`)**: Initializes virtual SDL joysticks using `SDL_JoystickAttachVirtual`, checks hotplug detachment isolation, and validates 6-player mask resolution across both launcher settings and runtime APIs (`[tests/runtime/party_input_test.c:1-89]()`).
* **Input Script Party Test (`input_script_party_test.c`)**: Parses multi-player script fixtures (`input_script_party.input`) to ensure independent multi-player button hold timings and auto-release counters (`[tests/runtime/input_script_party_test.c:1-28]`, `[tests/runtime/input_script_party.input:1-14]()`).

Sources: `[tests/runtime/party_input_test.c:1-90]`, `[tests/runtime/input_script_party_test.c:1-28]`, `[tests/runtime/input_script_party.input:1-14]()`

---

# Page: Save States, Rewind and Reverse Debug

# Save States, Rewind and Reverse Debug

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/audio/mixer.h](runner/audio/mixer.h)
- [runner/frame_record.h](runner/frame_record.h)
- [runner/frame_snapshots.c](runner/frame_snapshots.c)
- [runner/glue.h](runner/glue.h)
- [runner/include/backend_decls.h](runner/include/backend_decls.h)
- [runner/rb_probe.c](runner/rb_probe.c)
- [runner/reverse_debug.c](runner/reverse_debug.c)
- [runner/reverse_debug.h](runner/reverse_debug.h)
- [runner/sim_step.c](runner/sim_step.c)
- [runner/sim_step.h](runner/sim_step.h)
- [runner/video/genesis_machine.h](runner/video/genesis_machine.h)
- [tools/rb_probe.sh](tools/rb_probe.sh)
- [tools/state_smoke.py](tools/state_smoke.py)

</details>



## Purpose and Scope
This page documents the implementation of deterministic simulation ticks, state persistence (save/load states and SRAM), rollback snapshots, frame history recording, single-process rollback determinism probes (`rb_probe`), and Tier-1/Tier-2 reverse debugging in `segagenesisrecomp`. These systems form the foundation for offline replay, netplay rollback, visual regression gating, and deep execution introspection.

Sources: `[runner/sim_step.h:1-27]`, `[runner/glue.h:34-42]`, `[runner/rb_probe.c:1-37]`, `[runner/reverse_debug.c:1-15]`

---

## 1. Simulation Ticks and Sealed Inputs (`sim_step`)
The core driver of execution is `genesis_sim_step`, which defines a single simulation tick corresponding to one NTSC wall frame (`895780` master cycles) [runner/sim_step.c:11-14]. Every consumer—offline frame loops, netplay admission, rollback replays, and determinism probes—invokes this exact pipeline to guarantee bit-accurate parity [runner/sim_step.h:4-10].

### Pipeline of a Simulation Tick
1. **Input Sealing**: Applies sealed pad states and port controller configurations (`GENESIS_SIM_MAX_PLAYERS = 6`) [runner/sim_step.h:38-52, runner/sim_step.c:48-55].
2. **Pre-Raster & Frame Begin**: Runs host pre-raster hooks and resets busy-wait/Z80 polling streaks via `glue_sched_frame_begin()` [runner/sim_step.h:11-13, runner/sim_step.c:56-57].
3. **Machine Frame Execution**: Steps the 68K game fiber, Z80 core, and VDP across 262 scanlines via `machine_run_frame_ex()` [runner/sim_step.h:14, runner/sim_step.c:58].
4. **Audio Simulation Drain**: Advances the YM2612 and PSG models through cycle-stamped event queues via `audio_mixer_drain()`, consuming master cycles (`GENESIS_SIM_WALL_FRAME_MASTER_CYCLES`) [runner/sim_step.h:15, runner/sim_step.c:60-70].
5. **V-Blank Bookkeeping**: Finalizes frame bookkeeping with `glue_service_vblank()` and `glue_end_of_wall_frame()` [runner/sim_step.h:17, runner/sim_step.c:74-75].

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
      A["Input Sealing"] --> B["genesis_sim_step"]
      B --> C["glue_sched_frame_begin"]
      C --> D["machine_run_frame_ex"]
      D --> E["audio_mixer_drain"]
      E --> F["glue_service_vblank"]
      F --> G["glue_end_of_wall_frame"]
    end
```
*Figure 1: Simulation tick data flow bridging natural language concepts to code entrypoints.*

Sources: `[runner/sim_step.h:4-80]`, `[runner/sim_step.c:11-78]`

---

## 2. Save States, Machine Snapshots and Rollback
State persistence splits into player-facing save/load state files and high-frequency rollback snapshots used by netplay and determinism probes.

### File-Based Save States
User-initiated save states use `glue_save_state()` and `glue_load_state()` to serialize recompiled or hybrid execution state living outside emulator core modules [runner/glue.h:34-37]. Game fibers are restarted in place using `glue_restart_game_fiber()` with a specified resume PC [runner/glue.h:40-41].

### Rollback Snapshots
Rollback relies on fast-path memory serialization implemented in `machine_rb_save()` and `machine_rb_load()` [runner/video/genesis_machine.h:60-62]. 
* **Zeroed Host Pointers**: Host-specific pointers are zeroed during serialization so the raw byte layout forms a clean digest domain `[runner/video/genesis_machine.h:55-59]`.
* **Subsystem State**: Captures the complete `GenesisMachine` structure (VDP, Bus, Z80 core state, YM timer clock `g_snd_frame`, and DMA stall counters) `[runner/video/genesis_machine.h:20-27, 55-59]`.
* **Pointer Re-wiring**: Loading a rollback snapshot reconstructs internal pointers and rebuilds derived ARGB palette caches `[runner/video/genesis_machine.h:55-59]`.

```mermaid
graph TD
    subgraph "Snapshot & Rollback Code Space"
      S["GenesisMachine"] -->|machine_rb_save| R["Zeroed Host Pointers & State Bytes"]
      R -->|machine_rb_load| W["Pointer Re-wiring & CRAM Cache Rebuild"]
      W -->|genesis_sim_input_restore| I["Sealed Input State Restoration"]
    end
```
*Figure 2: Rollback snapshot serialization and restoration pathways.*

Sources: `[runner/glue.h:34-41]`, `[runner/video/genesis_machine.h:20-62]`, `[runner/sim_step.h:88-90]`

---

## 3. Rollback Determinism Probe (`rb_probe`)
To verify that rollback invariants hold (saving a snapshot, running $N$ ticks, restoring, and replaying inputs yields identical results), `segagenesisrecomp` provides the single-process determinism probe (`GENESIS_RB_PROBE`) [runner/rb_probe.c:1-38].

### Key Mechanics
* **Probe Execution Loop**: Every configured period, snapshot $S_0$ is saved. The live timeline runs for $\text{depth}$ ticks, recording sealed inputs and partitioned digests. The engine then restores $S_0$ and replays identical inputs with presentation suppressed, checking for bit-for-bit symmetry [runner/rb_probe.c:9-18].
* **Carrier Finders (`GENESIS_RB_PROBE_STATICS`)**: Images the executable's writable data (`.data` + `.bss`) at $S_0$ and post-restore to detect un-restored static variables by resolving modified memory ranges with `nm` `[runner/rb_probe.c:26-30, 118-150]`.
* **Stack Scanning (`GENESIS_RB_PROBE_STACKSCAN`)**: Scans the live game fiber stack post-restore for dangling heap pointers that outlive reallocations [runner/rb_probe.c:28-30].
* **Automation (`tools/rb_probe.sh`)**: Runs scripted workloads (attract mode, gameplay, 4-player party sessions) under environment controls (`GENESIS_RB_NEGCTL_SKIP`) and validates verdict success [tools/rb_probe.sh:1-103].

Sources: `[runner/rb_probe.c:1-150]`, `[tools/rb_probe.sh:1-103]`

---

## 4. Per-Frame History and Snapshots (`frame_record.h`)
The debug server maintains a per-frame ring buffer (`FrameRecord`) sized at `FRAME_HISTORY_CAP = 600` frames (~10 seconds at 60 fps, consuming ~84 MB) to inspect execution history over TCP [runner/frame_record.h:1-14, 176-178].

### Subsystem Snapshots
Implemented in `runner/frame_snapshots.c`, zero-allocation snapshot functions capture state without blocking:
* `m68k_snapshot()`: Captures D0-D7, A0-A7, USP, PC, SR, exploded flag bits (`flag_C`, `flag_V`, `flag_Z`, `flag_N`, `flag_X`, `flag_S`), and interrupt mask `imask` [runner/frame_snapshots.c:42-60, runner/frame_record.h:21-31].
* `z80_snapshot()`: Captures main/alternate register files, index register halves, I/R registers, SP, PC, flags, Z80 RAM mirror (`$A00000-$A01FFF`), and bus request states [runner/frame_snapshots.c:64-94, runner/frame_record.h:35-54].
* `vdp_snapshot()`: Extracts discrete VDP registers, address/code/increment counters, VRAM (64 KB), CRAM, and VSRAM images [runner/frame_snapshots.c:98-151, runner/frame_record.h:58-87].
* `PaceSnap`: Records cycle-pacing telemetry (`insns_delta`, `bus_delta`, `audio_cyc`, `vblanks_fired`) to track recomp-vs-oracle pacing skew [runner/frame_record.h:115-126].

### Pacing-Invariant Regression Gating (`state_smoke.py`)
Traditional frame-hash regression tests drift when codegen timing changes shift frame counts. `tools/state_smoke.py` anchors regression tests to **Game Mode transitions** (`[MODEHASH] seq=N mode=0xMM frame=F ... hash=0x..`), comparing execution state independent of wall-frame timing drift [tools/state_smoke.py:1-106].

Sources: `[runner/frame_record.h:1-190]`, `[runner/frame_snapshots.c:1-151]`, `[tools/state_smoke.py:1-147]`

---

## 5. Reverse Debugging (`reverse_debug.c`)
Compiled conditionally when `SONIC_REVERSE_DEBUG=1`, the Tier-1 reverse debugger tracks memory modifications across execution [runner/reverse_debug.c:1-16].

### Implementation Details
* **Function Tracking**: Recompiled functions emit `g_rdb_current_func = 0xXXXXXXu;` assignments at entry [runner/reverse_debug.c:4-9].
* **Bus Tapping (`rdb_bus_tap`)**: Installs a hook into `g_mem_write_trace_fn` to log every bus write with frame number, Vint counter (`Vint_runcount` at `$FFFFFE0C`), target address, value, executing function, and caller stack address [runner/reverse_debug.c:8-14, 48-107].
* **Ring Buffers & Range Filters**: Maintains a 1M-entry circular log (`RDB_LOG_SIZE = 1u << 20`) filtered by address ranges (`RDB_MAX_RANGES = 8`) to prevent log overflow during heavy bus activity [runner/reverse_debug.c:41-82].
* **Tier-2 Breakpoints**: Coordinates cooperative fiber yields (`glue_yield_for_break()`, `glue_resume_from_break()`) when breakpoints are hit, allowing single-threaded inspection over the JSON-line TCP debug server without locks or deadlock risks [runner/glue.h:95-118].

Sources: `[runner/reverse_debug.c:1-207]`, `[runner/glue.h:95-118]`

---

# Page: Command Server and Debug Tooling

# Command Server and Debug Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEBUG.md](DEBUG.md)
- [rka/rka_boot_smoke_baseline.json](rka/rka_boot_smoke_baseline.json)
- [runner/chip_trace.c](runner/chip_trace.c)
- [runner/cmd_server.c](runner/cmd_server.c)
- [runner/glue.c](runner/glue.c)
- [runner/main.c](runner/main.c)
- [tools/zone_smoke.py](tools/zone_smoke.py)

</details>



The command server and debug tooling subsystem provides always-on observability, a non-blocking TCP debug interface for external inspection, and automated regression verification suites. It coordinates live execution monitoring via ring buffers, records telemetry, traces sound chip registers, and powers headless visual regression validation.

Sources: `runner/cmd_server.c:1-10`, `tools/zone_smoke.py:1-15`, `DEBUG.md:1-10`

---

## TCP Command Server Architecture

The core of the interactive diagnostic tooling is a non-blocking TCP command server implemented in `runner/cmd_server.c`. It listens on port 4378 (native) or 4379 (oracle builds) using line-delimited JSON objects over TCP, processing one request per incoming line from a single active client connection.

The server operates within the main game loop, polling sockets and checking pause states without stalling emulation when no client is attached.

```mermaid
graph TD
    subgraph "TCP Server & Command Processing"
        A["TCP Client"] -->|Send JSON Line| B["s_listen / s_client runner/cmd_server.c:82"]
        B -->|Non-blocking recv| C["s_recv_buf runner/cmd_server.c:86"]
        C -->|Parse Command| D{"Command Type"}
        D -->|Pause / Continue| E["cmd_server_is_paused() runner/cmd_server.c:97"]
        D -->|State Queries| F["get_registers / read_memory runner/cmd_server.c:48"]
        D -->|Tracing| G["cmd_server_fm_trace_tick() runner/cmd_server.c:168"]
        D -->|State Management| H["runner_save_state_file() runner/cmd_server.c:65"]
    end
```

Sources: `runner/cmd_server.c:1-105`, `DEBUG.md:33-46`

---

## Always-On Observability Rings and Telemetry

The runner relies on always-on memory ring buffers rather than arm-then-record workflows. These rings continuously capture instruction traces, bus activity, VBlank occurrences, frame performance metrics, and audio delivery health.

| Ring Buffer / Telemetry | Source File & Line | Capacity / Scope | Purpose |
| :--- | :--- | :--- | :--- |
| **bus_ring** | `runner/glue.c:182` | 64 entries | Tracks the last 64 M68K bus accesses; dumped by watchdogs on stalls. |
| **frame_record** | `runner/frame_record.h:177`, `runner/cmd_server.c:288` | 600 frames (~84 MB) | Full M68K, Z80, VDP, FM, PSG, and WRAM state snapshots per frame. |
| **reverse_debug (rdb)** | `runner/reverse_debug.c:44` | 1,048,576 entries | Captures every WRAM bus write, function context, and caller address. |
| **rdb fire ring (vbla)** | `runner/reverse_debug.c:457` | 65,536 entries | Records VBlank execution events and suppression reasons. |
| **crash_report ring** | `runner/crash_report.c:30` | 64 entries | Tracks recent function entries; dumped on traps or watchdog timeouts. |
| **audio delivery ring** | `runner/audio.c` | 4096 entries | Logs real-time SDL queue depths, drops, and underruns. |

Sources: `DEBUG.md:11-32`

---

## FM Write Tracing and Chip Diagnostics

The debug tooling includes a cycle-stamped YM2612 register write tracer (`fm_trace`) that captures every FM chip interaction alongside the master clock cycle position and 68K call stack.

```mermaid
graph TD
    subgraph "Chip Trace and FM Logging"
        A["YM2612 Register Write"] -->|Bus Callback| B["fm_trace_callback runner/cmd_server.c:145"]
        B -->|Read Stack Pointer| C["fm_trace_current_a7() runner/cmd_server.c:128"]
        C -->|Walk Return Addresses| D["fm_trace_stack_read32() runner/cmd_server.c:137"]
        D -->|Write Log Entry| E["s_fm_trace_file runner/cmd_server.c:113"]
        F["GEN_DEV_TRACE Enabled"] -->|Capture Chip Events| G["snd_trace_chip runner/chip_trace.c:48"]
        G -->|Ring Buffer Fill| H["chip_trace_dump runner/chip_trace.c:69"]
    end
```

The `chip_trace.c` module provides a secondary developer-only trace ring (`g_chip_ring`) activated via the `GEN_DEV_TRACE` CMake flag. It records hardware sound chip accesses with microsecond-level master cycle precision (`g_snd_mc`) and cross-backend synchronization stamps (`g_snd_vint`).

Sources: `runner/cmd_server.c:108-175`, `runner/chip_trace.c:1-91`

---

## Zone Smoke and Visual Regression Tools

Visual and state regressions are validated using headless scripting tools such as `tools/zone_smoke.py`. This script executes recompiled binaries with predefined input scripts (`.input`) and hash-frame intervals, parsing standard error outputs for framebuffer hash (`[FBHASH]`) entries.

```mermaid
graph TD
    subgraph "Zone Smoke Pipeline"
        A["CLI Arguments / Config"] -->|Launch Exe & Input Script| B["run_smoke() tools/zone_smoke.py:105"]
        B -->|Execute Subprocess| C["Runner Execution with --hash-frames"]
        C -->|Parse Stderr Stream| D["FBHASH_RE Regex tools/zone_smoke.py:96"]
        D -->|Extract Hashes| E["Compare vs Baseline JSON tools/zone_smoke.py:159"]
        E -->|Divergence Check| F{"Match Baseline?"}
        F -->|Yes| G["Exit 0 (Success) tools/zone_smoke.py:44"]
        F -->|No| H["Exit 1 (Divergence) tools/zone_smoke.py:46"]
    end
```

The resulting hash sequence is compared against versioned baselines (such as `rka/rka_boot_smoke_baseline.json`) to detect rendering divergences, unhandled CPU traps, or execution path deviations without requiring manual visual inspection.

Sources: `tools/zone_smoke.py:1-184`, `rka/rka_boot_smoke_baseline.json:1-65`

---

# Page: Netplay and Rollback

# Netplay and Rollback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NETPLAY.md](docs/NETPLAY.md)
- [runner/game_video.h](runner/game_video.h)
- [runner/netplay/genesis_host_lobby.c](runner/netplay/genesis_host_lobby.c)
- [runner/netplay/genesis_host_lobby.h](runner/netplay/genesis_host_lobby.h)
- [runner/netplay/genesis_netplay.c](runner/netplay/genesis_netplay.c)
- [runner/netplay/genesis_netplay.h](runner/netplay/genesis_netplay.h)
- [runner/netplay/genesis_netplay_rb.c](runner/netplay/genesis_netplay_rb.c)
- [runner/netplay/genesis_netplay_rb.h](runner/netplay/genesis_netplay_rb.h)
- [runner/rb_state.c](runner/rb_state.c)
- [tools/netplay_regression.py](tools/netplay_regression.py)
- [tools/rb_lobby.sh](tools/rb_lobby.sh)
- [tools/rb_loopback.sh](tools/rb_loopback.sh)
- [tools/rb_statics_allow.txt](tools/rb_statics_allow.txt)

</details>



This page covers the netplay and rollback subsystem (`runner/netplay/`), detailing the integration with `recomp-net`, session management, rollback snapshotting, state serialization, lobby interoperability, and validation frameworks like loopback soak scripts and regression gates.

---

### 3.8.1 recomp-net Integration and Facade

The netplay facade (`runner/netplay/genesis_netplay.h`) provides an N-seat netplay abstraction layer over the `recomp-net` network library. Seats are mapped to logical Genesis controller ports or multi-player adapters through `slot_port[]` configuration arrays, following a host-first policy where the lobby host is session slot 0 [runner/netplay/genesis_netplay.h:4-10]().

Input payloads are structured as 4-byte pad blobs (`GENESIS_NETPLAY_PAD_BYTES`) per seat, containing 12-bit active-high gamepad buttons (`GPAD_*`) and optional game-specific sync markers [runner/netplay/genesis_netplay.h:11-16](). Transports include local area network (`lan`), hub relays (`hub`), online peer-to-peer via ICE (`ice`), and server-mediated UDP relays (`relay`) [runner/netplay/genesis_netplay.h:20-27]().

Configuration is managed via `GenesisNetplayConfig`, which supports initialization from command-line environment variables through `genesis_netplay_apply_env()` [runner/netplay/genesis_netplay.h:52-73]().

```c
typedef struct GenesisNetplayConfig {
    int      enabled;
    int      local_slot;       /* session slot, 0..slot_count-1 */
    int      slot_count;       /* seats in the match, 2..4 (1 = solo test) */
    int      spectator;        /* watch only: no seat, no input */
    int      spectator_wire_slot; /* relay namespace slot (>= slot_count) */
    int      input_player;     /* local device (logical player map) to sample */
    int      input_delay;      /* D, ticks */
    int      input_prediction; /* P, 0 = engine default */
    int      rollback;         /* 1 = rollback (default), 0 = delay-sync */
    uint32_t session_id;
    char     bind_hostport[64];
    char     peer_hostport[64];
    int      transport;        /* GenesisNetTransport */
    int      force_turn;
    uint32_t occupied_mask;    /* session slots with a player (0 = all) */
    uint8_t  slot_port[GENESIS_NETPLAY_MAX_SLOTS]; /* session slot -> player */
    int      slot_port_valid;
} GenesisNetplayConfig;
```
*(Cited from [runner/netplay/genesis_netplay.h:52-70]())*

Sources: `runner/netplay/genesis_netplay.h` [runner/netplay/genesis_netplay.h:1-147](), `runner/netplay/genesis_netplay.c` [runner/netplay/genesis_netplay.c:24-52]()

---

### 3.8.2 Rollback Netplay State & Serialization (`rb_state.c`)

Rollback netplay depends on capturing and restoring complete machine states across arbitrary simulation ticks. The module `runner/rb_state.c` defines a unified section table containing execution fibers, CPU registers, work RAM, schedulers, VDP parameters, bus states, sound chips (YM2612 and PSG), event queues, and game-specific states [runner/rb_state.c:1-163]().

To safeguard against structural drift, layout assertions (`_Static_assert`) pin the exact memory footprints of core structures:
```c
_Static_assert(sizeof(M68KState) == 76, "M68KState changed: review rb_state cpu section");
_Static_assert(sizeof(GenesisSimInput) == 20, "GenesisSimInput changed: review rb_state input section");
_Static_assert(sizeof(AudioEvent) == 8, "AudioEvent changed: review audio_event_rb_*");
_Static_assert(sizeof(g_ram) == 0x10000, "work RAM size changed");
_Static_assert(sizeof(GVDP) == 65824, "GVDP changed: review machine_rb_save (pointers) and rb_state");
_Static_assert(sizeof(GenesisBus) == 24664, "GenesisBus changed: review machine_rb_save and rb_state");
_Static_assert(sizeof(GenesisMachine) == 90576, "GenesisMachine changed: review machine_rb_save and rb_state");
```
*(Cited from [runner/rb_state.c:30-41]())*

Each section maps to serialization hooks and partition digests computed via FNV-1a hashing [runner/rb_state.c:118-163]().

```mermaid
title "Rollback State Partition Architecture"
graph TD
  A["GenesisSimulationRoot"] --> B["sec_cpu_save"]
  A --> C["sec_ram_save"]
  A --> D["glue_rb_exec_save"]
  A --> E["machine_rb_save"]
  A --> F["ym2612_rb_save"]
  A --> G["psg_rb_save"]
  A --> H["audio_event_rb_save"]
  
  B --> I["GenesisRbDigest CPU"]
  C --> J["GenesisRbDigest RAM"]
  D --> K["GenesisRbDigest EXEC"]
  E --> L["GenesisRbDigest VDP / BUS / Z80"]
  F --> M["GenesisRbDigest FM"]
  G --> N["GenesisRbDigest PSG"]
  H --> O["GenesisRbDigest EVQ"]
```
*(Sources: [runner/rb_state.c:1-163]())*

Sources: `runner/rb_state.c` [runner/rb_state.c:1-163]()

---

### 3.8.3 Inline Replay Strategy and Host Driver (`genesis_netplay_rb.c`)

The runner uses an **INLINE** replay shape via `runner/netplay/genesis_netplay_rb.c`. When a misprediction occurs, the rollback driver loads a baseline snapshot from `RbeSnapRing` and processes all intervening replayed ticks within a single invocation of `poll_admit` [docs/NETPLAY.md:46-57]().

```mermaid
title "Rollback Polling and Inline Replay Flow"
graph TD
  A["main.c Game Loop"] -->|Calls| B["genesis_netplay_poll_admit"]
  B -->|Polls Episode Driver| C["rnet_rb_driver_poll_admit"]
  C -->|Misprediction Detected| D["h_snap_load: rbe_snap_ring_load"]
  D -->|Restores Snapshot| E["Resimulation Loop"]
  E -->|Executes Ticks In-line| F["genesis_sim_step"]
  F -->|Updates Timelines & Digests| G["h_publish"]
  C -->|No Misprediction| H["Live Tick Admission"]
  H -->|Advances Normal Frame| F
```
*(Sources: [docs/NETPLAY.md:46-57](), [runner/netplay/genesis_netplay_rb.c:92-158]())*

During a replay, `genesis_sim_step()` executes without a live scanline presentation sink, routing YM/PSG sound output into scratch buffers to avoid corrupting the audio device stream [runner/netplay/genesis_netplay_rb.c:20-26]().

Sources: `docs/NETPLAY.md` [docs/NETPLAY.md:1-109](), `runner/netplay/genesis_netplay_rb.c` [runner/netplay/genesis_netplay_rb.c:1-175]()

---

### 3.8.4 Lobby Integration (`genesis_host_lobby.c`)

Lobby functionality is implemented as a Genesis-specific adapter over `recomp-ui`'s shared netplay host (`recomp_netplay_host.h`) inside `runner/netplay/genesis_host_lobby.c` [runner/netplay/genesis_host_lobby.h:1-10]().

Match settings are sealed and transmitted across peers via match capabilities structures (`GenesisCapsExt`), serializing pad types, widescreen states, custom video modes, and game-owned settings strings [runner/netplay/genesis_host_lobby.c:31-79]().

```c
typedef struct GenesisHostLobbyIdentity {
    const char *game_name;        /* server scoping key */
    const char *release_version;  /* e.g. "0.7.0"; the lobby version adds the exe hash */
    const char *rom_sha256_hex;   /* 64 hex chars */
    const char *lan_registry_path;
    int         max_players;      /* 2..GENESIS_SIM_MAX_PLAYERS */
    /* Capture local preferences at CREATE/START, before the machine boots.
     * settings is NULL for the headless room helper. */
    void (*capture_local_config)(const RecompLauncherCSettings *settings,
                                 GenesisSessionConfig *out);
} GenesisHostLobbyIdentity;
```
*(Cited from [runner/netplay/genesis_host_lobby.h:24-34]())*

Sources: `runner/netplay/genesis_host_lobby.h` [runner/netplay/genesis_host_lobby.h:1-65](), `runner/netplay/genesis_host_lobby.c` [runner/netplay/genesis_host_lobby.c:1-164]()

---

### 3.8.5 Loopback Scripts and Regression Tooling

To ensure determinism and rollback correctness across changes, several automation and testing scripts are provided:
* **`tools/rb_loopback.sh`**: Runs multi-process rollback soak tests over UDP loopback (2–4 seats), injecting faults (`GENESIS_RB_FORCE_MISPREDICT`) on designated initiator processes and cross-checking epoch ledgers [tools/rb_loopback.sh:1-74]().
* **`tools/rb_lobby.sh`**: Exercises headless room creation, client joining, round matching, soft-return flows, and rematch procedures through `recomp-net` [tools/rb_lobby.sh:1-63]().
* **`tools/netplay_regression.py`**: A 7-target deterministic fingerprint gate (`s1`, `s2`, `s3`, `s3k`, `sk`, `rka`, `puyo`) that validates execution parity, state hashes, audio checksums, and dispatch miss registers across refactors [tools/netplay_regression.py:1-31]().
* **`tools/rb_statics_allow.txt`**: Whitelists un-restored static variables (diagnostic rings, timers, presentation buffers) during rollback consistency checks [tools/rb_statics_allow.txt:1-89]().

Sources: `tools/rb_loopback.sh` [tools/rb_loopback.sh:1-122](), `tools/rb_lobby.sh` [tools/rb_lobby.sh:1-129](), `tools/netplay_regression.py` [tools/netplay_regression.py:1-151](), `tools/rb_statics_allow.txt` [tools/rb_statics_allow.txt:1-89]()

---

# Page: Sega CD Backend

# Sega CD Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SEGA_CD_BACKEND.md](docs/SEGA_CD_BACKEND.md)
- [runner/cd/catalog_lookup.h](runner/cd/catalog_lookup.h)
- [runner/cd/machine.c](runner/cd/machine.c)
- [runner/cd/z80_native.c](runner/cd/z80_native.c)
- [runner/cd/z80_native.h](runner/cd/z80_native.h)
- [tests/segacd/CMakeLists.txt](tests/segacd/CMakeLists.txt)
- [tests/segacd/machine_test.c](tests/segacd/machine_test.c)

</details>



The Sega CD backend provides Mega-CD emulation and native execution support within the `segagenesisrecomp` ecosystem. It coordinates dual 68000 processors (Main and Sub), integrates hardware ASIC devices (CDD, CDC, RF5c164 PCM, graphics stamp/fader), processes disc image media, and runs statically recompiled native programs such as *Sonic CD* (`docs/SEGA_CD_BACKEND.md:1-15`). 

As a parent page, this document outlines the high-level subsystems of the Sega CD architecture. For detailed technical implementations, refer to the child pages linked throughout this overview.

---

## 4.1 Dual-68000 Coordinator and Machine

The core of the Sega CD architecture is the concurrent execution of two 68000 microprocessors: the Genesis Main 68000 and the Sega CD Sub 68000. These processors run on distinct time domains and synchronize through `SegaCDCoordinator` [`runner/cd/segacd_coordinator.c:1-50`] and `SegaCDMachine` [`runner/cd/machine.c:1-76`]. 

The coordinator manages inter-processor communication, bus arbitration, shared RAM access contention, and wait states when the Sub CPU accesses Main resources or vice versa. The machine scheduler coordinates per-scanline timing, VDP interrupts, and deferred raster rendering to optimize performance without violating hardware clock phasing [`runner/cd/machine.c:77-162`].

```mermaid
graph TD
    subgraph "Execution Machine"
        M["SegaCDMachine" "runner/cd/machine.c"]
        C["SegaCDCoordinator" "runner/cd/segacd_coordinator.c"]
        Z["SegaCDZ80" "runner/cd/z80_native.c"]
    end
    subgraph "Timelines"
        T0["Main68000Time"]
        T1["Sub68000Time"]
        T2["Z80Time"]
    end
    M --> C
    C --> T0
    C --> T1
    C --> T2
```
*Figure 4.1: Coordinator and Machine Architecture.*

**Sources:** `runner/cd/machine.c:48-162`, `runner/cd/z80_native.c:32-50`, `docs/SEGA_CD_BACKEND.md:104-110`

For detailed timing, clock ratios, IRQ arbitration, and bus bindings, see [Dual-68000 Coordinator and Machine](#4.1).

---

## 4.2 Sega CD Devices

Sega CD peripheral hardware is modeled as an array of discrete device modules integrated into the system bus. These include the CD Drive Processor (CDD), CD Controller (CDC), Ricoh RF5c164 PCM sound chip, CDDA audio streaming, hardware fader, graphics stamp ASIC, and internal DMA engines (`tests/segacd/CMakeLists.txt:15-15`).

Each device runs unit tests verifying register compliance, DMA block transfers, and memory mapping correctness under both scalar execution and recompiled native drivers (`tests/segacd/CMakeLists.txt:24-101`).

```mermaid
graph LR
    Bus["SystemBus" "runner/cd/segacd.c"] --> CDD["CDD" "runner/cd/cdd.c"]
    Bus --> CDC["CDC" "runner/cd/cdc.c"]
    Bus --> PCM["RF5c164" "runner/cd/rf5c164.c"]
    Bus --> Stamp["StampASIC" "runner/cd/stamp.c"]
    Bus --> Fader["Fader" "runner/cd/fader.c"]
    Bus --> DMA["DMA" "runner/cd/dma.c"]
```
*Figure 4.2: Sega CD Hardware Device Topography.*

**Sources:** `tests/segacd/CMakeLists.txt:15-102`

For register behaviors, sample buffers, and unit test harnesses, see [Sega CD Devices](#4.2).

---

## 4.3 Disc Media and Image Handling

Disc input handling supports proprietary SGCD formats, ISO/BIN/CUE track layouts, raw sector parsing, and disc image mounting/validation (`tests/segacd/CMakeLists.txt:102-129`). The media layer verifies track sectors, manages subcode data, and extracts owned media assets during build and packaging stages.

**Sources:** `tests/segacd/CMakeLists.txt:102-129`

For sector layouts, validation hashes, and media extraction tooling, see [Disc Media and Image Handling](#4.3).

---

## 4.4 Native Catalogs and Standalone Programs

Native execution relies on step-module catalogs (`catalog_lookup.h`) that map guest program counters to recompiled native C functions. The lookup cache accelerates immutable descriptor discovery while preserving live execution guards (`runner/cd/catalog_lookup.h:1-83`). Standalone program wiring manages BIOS identification, disc acceptance, and entry point routing for target titles like *Sonic CD*.

```mermaid
graph TD
    PC["GuestPC" "runner/cd/catalog_lookup.h"] --> Lookup["segacd_catalog_execute" "runner/cd/catalog_lookup.h"]
    Lookup --> Cache{"CacheHit?"}
    Cache -- Yes --> Fast["ExecuteCachedEntry"]
    Cache -- No --> Slow["segacd_catalog_execute_slow" "runner/cd/catalog_lookup.h"]
    Slow --> Mod["M68kStepModule" "runner/cd/catalog_lookup.h"]
```
*Figure 4.4: Catalog Lookup and Native Dispatch Flow.*

**Sources:** `runner/cd/catalog_lookup.h:1-83`

For catalog compaction, cache slot indexing, and standalone BIOS wiring, see [Native Catalogs and Standalone Programs](#4.4).

---

## 4.5 Sega CD Presentation, Audio Mix and Sonic CD Renderer

Audio and visual presentation layer modules handle raw internal audio mixing (`audio_mix.c`, `audio_native.c`), backup RAM persistence, and game-specific rendering pipelines (`tests/segacd/CMakeLists.txt:74-84`). For *Sonic CD*, specialized scene, culling, and view modules manage widescreen projection extensions and background plane composition on top of the base VDP output (`tests/segacd/CMakeLists.txt:35-37`, `runner/cd/machine.c:31-76`).

```mermaid
graph TD
    Subsys["SegaCDPresentation" "runner/cd/machine.c"] --> Render["sonic_cd_render" "runner/cd/sonic_cd_render.c"]
    Subsys --> Scene["sonic_cd_scene" "runner/cd/sonic_cd_scene.c"]
    Subsys --> AudioMix["audio_mix" "runner/cd/audio_mix.c"]
    Subsys --> AudioNative["audio_native" "runner/cd/audio_native.c"]
    Render --> Canvas["PixelCanvas" "runner/cd/machine.c"]
    AudioMix --> Output["HostAudioBuffer"]
```
*Figure 4.5: Presentation and Audio Mix Pipeline.*

**Sources:** `runner/cd/machine.c:31-76`, `tests/segacd/CMakeLists.txt:35-84`

For presentation UI, backup RAM interfaces, audio mixing, and Sonic CD widescreen rendering modules, see [Sega CD Presentation, Audio Mix and Sonic CD Renderer](#4.5).

---

## 4.6 Sega CD Debugging and Packaging

Debugging infrastructure includes instrumentation hooks (`cd/debug.c`), coordinator verification suites, and adversarial review capture logs (`docs/SEGA_CD_BACKEND.md:38-40`). Packaging pipelines automate Windows portable build distribution and asset verification for native *Sonic CD* configurations (`docs/SEGA_CD_BACKEND.md:12-14`).

**Sources:** `docs/SEGA_CD_BACKEND.md:12-40`

For debugging instrumentation, test assertions, and packaging scripts, see [Sega CD Debugging and Packaging](#4.6).

---

# Page: Dual-68000 Coordinator and Machine

# Dual-68000 Coordinator and Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/cd/catalog_lookup.h](runner/cd/catalog_lookup.h)
- [runner/cd/machine.c](runner/cd/machine.c)
- [runner/cd/segacd.c](runner/cd/segacd.c)
- [runner/cd/segacd.h](runner/cd/segacd.h)
- [runner/cd/segacd_coordinator.c](runner/cd/segacd_coordinator.c)
- [runner/cd/segacd_coordinator.h](runner/cd/segacd_coordinator.h)
- [runner/cd/z80_native.c](runner/cd/z80_native.c)
- [runner/cd/z80_native.h](runner/cd/z80_native.h)
- [tests/segacd/machine_test.c](tests/segacd/machine_test.c)
- [tests/segacd/memory_test.c](tests/segacd/memory_test.c)

</details>



## Purpose and Scope
This page details the dual-68000 execution model, timing coordination, bus bindings, and machine scheduling implemented in the Sega CD emulation backend. It covers `SegaCDCoordinator` [runner/cd/segacd_coordinator.h:25-70](), which manages independent execution timelines and cross-processor synchronization for the Main and Sub 68000 processors, and `SegaCDMachine` [runner/cd/machine.c](), which integrates host VDP rasterization, Z80 sound emulation, and deferred video capture.

---

## 1. SegaCDCoordinator Timelines and Clocks

The `SegaCDCoordinator` structure owns two independent CPU step contexts (`cpu[0]` for Main, `cpu[1]` for Sub) along with host bus bindings and device time trackers [runner/cd/segacd_coordinator.h:25-70](). 

Clock coordination resolves differences between the NTSC master clock (53,693,175 Hz), the Main 68000 master/7 frequency, and the Sub 68000 clock (12,500,000 Hz) [runner/cd/segacd_coordinator.c:8-10](). Elapsed time for the Main processor is scaled using rational fixed-point conversion factors defined by `MAIN_NUMER` (87,500,000) and `MAIN_DENOM` (53,693,175) to translate instruction cycles into sub-CPU coordinate ticks [runner/cd/segacd_coordinator.c:61-74]().

```mermaid
graph TD
    subgraph "Clock Domains and Code Entities"
        SegaCDCoordinator["SegaCDCoordinator\nrunner/cd/segacd_coordinator.h"]
        account["account\nrunner/cd/segacd_coordinator.c"]
        advance_devices["advance_devices\nrunner/cd/segacd_coordinator.c"]
        next_event_time["next_event_time\nrunner/cd/segacd_coordinator.c"]
    end
    SegaCDCoordinator -->|invokes| account
    SegaCDCoordinator -->|invokes| advance_devices
    advance_devices -->|queries| next_event_time
```

The coordinator advances internal device states up to the current minimum elapsed CPU timeline using `advance_devices()`, which honors device limits like external Z80 clocks via `c->device_limit` [runner/cd/segacd_coordinator.c:19-36](). Event scheduling is calculated through `next_event_time()`, factoring in timers, CDD drive states, CDC decoder interrupts, stamp ASIC operations, and VDP DMA phases [runner/cd/segacd_coordinator.c:37-60]().

Sources: [runner/cd/segacd_coordinator.h:25-70](), [runner/cd/segacd_coordinator.c:8-74]()

---

## 2. Bus Bindings and Access Mediation

Each CPU interacts with the shared Sega CD hardware via `SegaCDBusBinding` [runner/cd/segacd_coordinator.h:10](). Read, write, and instruction fetch operations (`bus_read8`, `bus_read16`, `bus_write8`, `bus_write16`, `bus_fetch`) delegate address mapping to `segacd_read8`, `segacd_read16`, `segacd_write8`, and `segacd_write16` [runner/cd/segacd_coordinator.c:78-143]().

Result codes returned by device handlers—such as `SEGACD_WAIT`—are translated to `M68K_BUS_WAIT` to pause execution and yield control to the scheduler until memory ownership is transferred [runner/cd/segacd_coordinator.c:75-76](). 

```mermaid
graph TD
    subgraph "Bus Mediation Space"
        bus_read16["bus_read16\nrunner/cd/segacd_coordinator.c"]
        bus_write16["bus_write16\nrunner/cd/segacd_coordinator.c"]
        translate["translate\nrunner/cd/segacd_coordinator.c"]
        observe_cdd_submission["observe_cdd_submission\nrunner/cd/segacd_coordinator.c"]
    end
    bus_read16 -->|translates SegaCDResult| translate
    bus_write16 -->|records command| observe_cdd_submission
    bus_write16 -->|translates SegaCDResult| translate
```

To assist with debugging and hardware compliance, `observe_cdd_submission()` inspects writes to CDD registers (such as command packet ports) and records historical submissions into `cdd_submissions` up to `SEGACD_CDD_TRACE_CAPACITY` [runner/cd/segacd_coordinator.c:94-111]().

Sources: [runner/cd/segacd_coordinator.h:10-70](), [runner/cd/segacd_coordinator.c:75-143]()

---

## 3. Interrupts and Coordination State

The coordinator tracks active execution metrics, including retired native step counts (`native_steps`), floor execution step counts (`floor_steps`), and accepted exception counts (`interrupts`) [runner/cd/segacd_coordinator.h:43-48](). 

To optimize instruction decoding and module dispatch across large binaries, `SegaCDCatalogLookup` provides a fast lookup cache (`segacd_catalog_execute`) using PC-derived hash slots (`SEGACD_LOOKUP_SLOTS`) that fall back to universal catalog iteration only on cache misses [runner/cd/catalog_lookup.h:16-82]().

Sources: [runner/cd/segacd_coordinator.h:43-55](), [runner/cd/catalog_lookup.h:16-82]()

---

## 4. SegaCDMachine Stepping and Lifecycle

`SegaCDMachine` integrates the coordinator with Genesis hardware components, VDP scanline rendering, gamepads, and the independent Z80 sound processor (`SegaCDZ80`) [runner/cd/machine.h]().

Master clock conversions and scanline timings are computed via `segacd_machine_line_clock()`, which maps absolute raster lines to NTSC clock thresholds [runner/cd/machine.c:77-84](). The Z80 sound limit callback (`sound_limit`) synchronizes the Z80 execution ceiling with the main bus clock state [runner/cd/machine.c:147-152]().

```mermaid
graph TD
    subgraph "Machine Scheduling Space"
        segacd_machine_run_frame["segacd_machine_run_frame\ntests/segacd/machine_test.c"]
        segacd_coordinator_run_until["segacd_coordinator_run_until\nrunner/cd/segacd_coordinator.c"]
        host_advance["host_advance\nrunner/cd/machine.c"]
        line_deadline["line_deadline\nrunner/cd/machine.c"]
    end
    segacd_machine_run_frame -->|calls| segacd_coordinator_run_until
    segacd_coordinator_run_until -->|advances time to| line_deadline
    line_deadline -->|triggers| host_advance
```

The scanline scheduler processes vertical blanks and line interrupts inside `host_advance()`, coordinating frame boundaries and invoking audio observation callbacks [runner/cd/machine.c:153-162]().

Sources: [runner/cd/machine.c:77-162](), [tests/segacd/machine_test.c:86-121]()

---

## 5. Deferred Raster and Video Capture

To optimize rendering overhead during high-speed replay or non-interactive benchmarking, `SegaCDMachine` supports deferred raster composition via `segacd_machine_defer_video()` [runner/cd/machine.c:62-76]().

When deferred video is enabled, scanline row compositions are stored in `CapturedVideo` structures rather than immediately converting CRAM entries into host ARGB pixels [runner/cd/machine.c:21-30](). Row resolution and color LUT lookups via `genesis_dac_cram_to_argb()` are deferred until `segacd_machine_pixels()` or statistics queries are explicitly requested [runner/cd/machine.c:31-61]().

Sources: [runner/cd/machine.c:21-76]()

---

# Page: Sega CD Devices

# Sega CD Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SEGA_CD_REUSE.md](docs/SEGA_CD_REUSE.md)
- [runner/cd/cdd.c](runner/cd/cdd.c)
- [runner/cd/cdd.h](runner/cd/cdd.h)
- [runner/cd/dma.c](runner/cd/dma.c)
- [runner/cd/dma.h](runner/cd/dma.h)
- [runner/cd/fader.c](runner/cd/fader.c)
- [runner/cd/fader.h](runner/cd/fader.h)
- [runner/cd/m68k_floor.c](runner/cd/m68k_floor.c)
- [runner/cd/rf5c164.c](runner/cd/rf5c164.c)
- [runner/cd/rf5c164.h](runner/cd/rf5c164.h)
- [tests/segacd/bios_dual_probe.c](tests/segacd/bios_dual_probe.c)
- [tests/segacd/cdc_test.c](tests/segacd/cdc_test.c)
- [tests/segacd/cdd_test.c](tests/segacd/cdd_test.c)
- [tests/segacd/cdda_test.c](tests/segacd/cdda_test.c)
- [tests/segacd/execution_floor_test.c](tests/segacd/execution_floor_test.c)
- [tests/segacd/fader_test.c](tests/segacd/fader_test.c)
- [tests/segacd/probe_pc_roots_test.py](tests/segacd/probe_pc_roots_test.py)

</details>



## Purpose and Scope
This page details the implementation of the Sega CD (Mega-CD) hardware devices in `segagenesisrecomp`. This includes the CD Drive Processor (`SegaCDDrive`), the LC8951 CD Controller (`SegaCDCdc`), the Ricoh RF5c164 PCM sound chip, CDDA audio streaming, the volume fader, the Stamp ASIC graphics processor, CDC DMA transfers, and their corresponding unit test suites.

Sources: `runner/cd/cdd.h`, `runner/cd/rf5c164.h`, `docs/SEGA_CD_REUSE.md` [runner/cd/cdd.h:1-33](), [runner/cd/rf5c164.h:1-33](), [docs/SEGA_CD_REUSE.md:1-107]()

---

## 1. CD Drive Processor (CDD)
The CDD controls motor speed, table of contents (TOC) progression, seeks, tracking, and sector streaming. The state is encapsulated in the `SegaCDDrive` structure.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CDDriveMotorControl"]
        B["TOCAcquisition"]
        C["TrackSeekAndSkip"]
    end
    subgraph "CodeEntitySpace"
        D["SegaCDDrive"]
        E["segacd_cdd_advance"]
        F["segacd_cdd_mount"]
        G["track_skip_step"]
    end
    A --> D
    B --> F
    C --> G
    E --> D
```
Sources: [runner/cd/cdd.h:9-21](), [runner/cd/cdd.c:1-40]()

The `SegaCDDrive` structure [runner/cd/cdd.h:9-21]() tracks commands, packet buffers (`tx`, `rx`, `pending`), mechanical status, LBA pointers, and track-skip state variables. The function `segacd_cdd_advance` [runner/cd/cdd.h:31]() updates the 12.5 MHz clock timeline and generates status IRQ4 requests upon packet readiness. Radial positioning and track skips use an integrated spiral model derived from ECMA-130 track pitch [runner/cd/cdd.c:22-35]().

Sources: [runner/cd/cdd.h:9-33](), [runner/cd/cdd.c:22-140]()

---

## 2. LC8951 CD Controller (CDC)
The CDC manages sector data decoding, error flags, buffer RAM (16KB), and host data transfers through a FIFO pipeline.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SectorBufferRAM"]
        B["HostFIFOFetch"]
        C["DecoderIRQGeneration"]
    end
    subgraph "CodeEntitySpace"
        D["SegaCDCdc"]
        E["segacd_cdc_host_read"]
        F["segacd_cdc_sector"]
        G["segacd_cdc_irq"]
    end
    A --> D
    B --> E
    C --> F
    G --> D
```
Sources: [tests/segacd/cdc_test.c:8-12](), [tests/segacd/cdc_test.c:80-118]()

The controller maintains address registers (`ar`), interface control (`ifctrl`), status (`ifstat`), data byte count (`dbc`), and destination address pointers (`dac`). Host reads trigger prefetch updates in the internal FIFO queue, asserting `DTEI` (Data Transfer End Interrupt) when the remaining byte counter hits zero [tests/segacd/cdc_test.c:26-47]().

Sources: [tests/segacd/cdc_test.c:1-141]()

---

## 3. Ricoh RF5c164 PCM Sound Chip
The RF5c164 provides 8 independent PCM playback channels sharing 64 KB of external wave RAM [runner/cd/rf5c164.h:6-17]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["Rf5c164"]
        B["Rf5c164Channel"]
        C["rf5c164_sample"]
        D["rf5c164_advance"]
        E["rf5c164_advance_timed"]
    end
    A --> B
    D --> C
    E --> C
```
Sources: [runner/cd/rf5c164.h:6-33](), [runner/cd/rf5c164.c:47-84]()

Each channel [runner/cd/rf5c164.h:6-9]() maintains envelope (`env`), panning (`pan`), frequency delta (`fdl`, `fdh`), loop addresses (`lsl`, `lsh`), and active state flags. The `rf5c164_sample` function iterates through active channels, reads wave RAM with fixed-point address progression, applies panning and envelope multiplication, and saturates the resulting 16-bit stereo output [runner/cd/rf5c164.c:47-65]().

Sources: [runner/cd/rf5c164.h:6-33](), [runner/cd/rf5c164.c:1-84]()

---

## 4. CDDA Subsystem and Volume Fader
Compact Disc Digital Audio (CDDA) streaming handles real-time audio sample queues, pacing across the 44.1 kHz rate, and volume attenuation via the hardware fader.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["SegaCDCdda"]
        B["SegaCDFader"]
        C["segacd_cdda_push_raw_sector"]
        D["segacd_cdda_advance_to"]
        E["segacd_fader_current_raw"]
    end
    A --> C
    A --> D
    A --> B
    B --> E
```
Sources: [tests/segacd/cdda_test.c:1-85](), [runner/cd/cdd.h:1-33]()

CDDA frames are parsed from raw sectors (`2352` bytes) and fed into the audio queue. The fader component interpolates volume levels toward target values set by the sub CPU, modulating output amplitudes during fades and transitions [tests/segacd/cdda_test.c:36-46]().

Sources: [tests/segacd/cdda_test.c:1-107](), [runner/cd/cdd.h:1-33]()

---

## 5. Stamp ASIC and CDC DMA
The Stamp ASIC (GPU) and DMA engines manage rapid graphics tile composition and high-speed data transfers between the LC8951 FIFO, Word RAM, and PCM memory banks [docs/SEGA_CD_REUSE.md:10-64]().

- **Stamp ASIC (`runner/cd/stamp.c`)**: Adapted from `ares`, handles graphics sampling, coordinate transformations, map alignment, priority profiles, and the five-clock-per-dot line profile [docs/SEGA_CD_REUSE.md:10-20]().
- **CDC DMA (`runner/cd/dma.c`)**: Manages word-cadence transfers from the LC8951 FIFO to Word RAM or PCM memory using the current RF5c164 bank or sub-CPU address maps [docs/SEGA_CD_REUSE.md:40-58]().

Sources: [docs/SEGA_CD_REUSE.md:10-107]()

---

## 6. Unit Tests and Verification Framework
Sega CD device functionality is verified through isolated and integration unit tests under `tests/segacd/`.

| Test Script / Binary | Target Subsystem | Description |
| :--- | :--- | :--- |
| `tests/segacd/cdd_test.c` | CDD | Validates motor states, TOC mounting, MSF calculations, and track skips [tests/segacd/cdd_test.c:24-91]() |
| `tests/segacd/cdc_test.c` | CDC | Verifies register access, FIFO host transfers, sector flags, and DTEI interrupts [tests/segacd/cdc_test.c:88-120]() |
| `tests/segacd/cdda_test.c` | CDDA / Fader | Checks sample stream pacing, queue underflow/overflow behaviors, and fader volume interpolation [tests/segacd/cdda_test.c:23-85]() |
| `tests/segacd/probe_pc_roots_test.py` | Dual-68000 / Execution Floor | Python harness testing PC-root exports and vector-change tracking [tests/segacd/probe_pc_roots_test.py:28-92]() |

Sources: [tests/segacd/cdd_test.c:1-174](), [tests/segacd/cdc_test.c:1-141](), [tests/segacd/cdda_test.c:1-107](), [tests/segacd/probe_pc_roots_test.py:1-96]()

---

# Page: Disc Media and Image Handling

# Disc Media and Image Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SEGA_CD_MEDIA.md](docs/SEGA_CD_MEDIA.md)
- [runner/cd/disc_image.c](runner/cd/disc_image.c)
- [runner/cd/disc_image.h](runner/cd/disc_image.h)
- [runner/cd/standalone.c](runner/cd/standalone.c)
- [runner/cd/standalone_services.c](runner/cd/standalone_services.c)
- [runner/cd/standalone_services.h](runner/cd/standalone_services.h)
- [tests/segacd/disc_image_mapping_failure_test.c](tests/segacd/disc_image_mapping_failure_test.c)
- [tests/segacd/disc_image_provider_failure_test.c](tests/segacd/disc_image_provider_failure_test.c)
- [tests/segacd/disc_image_reader_test.c](tests/segacd/disc_image_reader_test.c)
- [tests/segacd/disc_image_test.py](tests/segacd/disc_image_test.py)
- [tests/segacd/media_test.c](tests/segacd/media_test.c)
- [tools/segacd/README-media.md](tools/segacd/README-media.md)
- [tools/segacd/disc_image.py](tools/segacd/disc_image.py)
- [tools/segacd/owned_media.py](tools/segacd/owned_media.py)
- [tools/segacd/sgcd_owned_extract.py](tools/segacd/sgcd_owned_extract.py)
- [tools/segacd/test_owned_media.py](tools/segacd/test_owned_media.py)
- [tools/segacd/test_sgcd_owned_extract.py](tools/segacd/test_sgcd_owned_extract.py)

</details>



This page details the Sega CD backend's disc media subsystem, covering the `SGCDIMG1` file format, runtime mounting and cryptographic validation (`runner/cd/disc_image.c`), sector parsing with ECMA-130 compliance, virtual gap encoding, and Python-based owned media extraction and normalization tooling (`tools/segacd/disc_image.py`, `tools/segacd/sgcd_owned_extract.py`).

---

## 1. SGCD File Format Specification

The backend uses normalized binary image containers (`.sgcd`) that encapsulate raw 2352-byte sectors (`docs/SEGA_CD_MEDIA.md:1-5`). Conversion from raw BIN/CUE preserves sector integrity while synthesizing virtual pre-gaps and post-gaps (`docs/SEGA_CD_MEDIA.md:13-21`). 

An SGCD file (`SGCDIMG1`) consists of three primary regions:
1. A **96-byte header** containing magic bytes, version metadata, structural offsets, track counts, LBA bounds, and a SHA-256 digest of the entire raw payload (`docs/SEGA_CD_MEDIA.md:27-44`).
2. A **track table** comprising 32-byte entries for tracks 1 through 99 (`docs/SEGA_CD_MEDIA.md:27-29`, `docs/SEGA_CD_MEDIA.md:45-49`).
3. The **raw payload**, containing 2352-byte sectors starting from LBA `-150` up to the leadout boundary (`docs/SEGA_CD_MEDIA.md:27-29`).

| Header Offset | Type | Field / Value | Description |
|---|---|---|---|
| 0 | 8 bytes | `SGCDIMG\0` | Magic signature bytes [docs/SEGA_CD_MEDIA.md:31-33]() |
| 8 | u32 | Version | Format version (`1`) [docs/SEGA_CD_MEDIA.md:31-34]() |
| 12 | u32 | Table Offset | Size of header plus track table [docs/SEGA_CD_MEDIA.md:31-35]() |
| 16 | u32 | Sector Size | Fixed at `2352` bytes [docs/SEGA_CD_MEDIA.md:31-36]() |
| 20 | u32 | Track Count | Number of tracks (`1`–`99`) [docs/SEGA_CD_MEDIA.md:31-37]() |
| 24 | i32 | First LBA | Start LBA (typically `-150`) [docs/SEGA_CD_MEDIA.md:31-38]() |
| 28 | i32 | Leadout LBA | Leadout boundary (`1`–`449849`) [docs/SEGA_CD_MEDIA.md:31-39]() |
| 32 | u64 | Payload Offset | Byte offset to payload data [docs/SEGA_CD_MEDIA.md:31-40]() |
| 40 | u64 | Payload Bytes | Total size of raw payload sectors [docs/SEGA_CD_MEDIA.md:31-41]() |
| 48 | 32 bytes | SHA-256 Digest | Cryptographic hash of raw payload bytes [docs/SEGA_CD_MEDIA.md:31-42]() |
| 80 | 16 bytes | Reserved | Zero-filled padding [docs/SEGA_CD_MEDIA.md:31-43]() |

Sources: `docs/SEGA_CD_MEDIA.md:1-50`

---

## 2. Disc Image Mounting and Validation Runtime

The C runtime provides robust image mounting and validation through `segacd_image_open()` (`runner/cd/disc_image.h:12-14`, `runner/cd/disc_image.c:489`). 

### Key Runtime Data Structures and Functions
* `SegaCDImage`: Opaque structure holding the host file handle, parsed TOC (`SegaCDTOC`), payload offsets, SHA-256 digests, and optional memory-mapped residency (`runner/cd/disc_image.c:34-45`).
* `segacd_image_open()`: Verifies magic bytes, file sizing, track table continuity, and computes/compares the whole-payload SHA-256 digest (`docs/SEGA_CD_MEDIA.md:51-55`, `tools/segacd/sgcd_owned_extract.py:63-122`).
* Hash Providers: Cryptographic verification utilizes Windows CNG, OpenSSL EVP (`OpenSSL::Crypto`), or a portable fallback SHA-256 implementation (`Sha256`, `sha_transform`) built directly into `disc_image.c` (`docs/SEGA_CD_MEDIA.md:57-66`, `runner/cd/disc_image.c:77-178`).
* Memory Residency: Bounded data track residency uses read-only file mapping (`MapViewOfFile` on Windows, `mmap` on POSIX systems) via `map_resident()` when available, falling back to dynamic allocation if mapping fails or is disabled (`docs/SEGA_CD_MEDIA.md:68-72`, `runner/cd/disc_image.c:47-75`).

```mermaid
graph TD
    A[Call segacd_image_open] --> B[Read Header and Verify Magic/Version]
    B --> C[Validate Track Table and LBA Contiguity]
    C --> D[Initialize Cryptographic SHA-256 Context]
    D --> E{Provider Available?}
    E -->|OpenSSL/CNG| F[Verify Payload via Hardware/Crypto Lib]
    E -->|Fallback| G[Compute Sha256 via sha_transform]
    F --> H{Hash Matches?}
    G --> H
    H -->|No| I[Return NULL and Set Error]
    H -->|Yes| J[Attempt map_resident Memory Mapping]
    J --> K[Return Populated SegaCDImage Pointer]

    subclass A,B,C,D,E,F,G,H,I,J,K code_node
```
*Sources:* `runner/cd/disc_image.c:34-184`, `docs/SEGA_CD_MEDIA.md:51-78`

---

## 3. Sector Parsing, Gaps, and ECMA-130 Validation

Raw sectors read through `segacd_image_read()` or accessed via residency pointers undergo strict verification against [ECMA-130](https://ecma-international.org/wp-content/uploads/ECMA-130_2nd_edition_june_1996.pdf) specifications (`docs/SEGA_CD_MEDIA.md:79-82`, `runner/cd/disc_image.h:18`).

* **Virtual Gap Synthesis**: Track 1 INDEX 01 starts at LBA `0`, while its pregap extends from LBA `-150` to `-1` (`docs/SEGA_CD_MEDIA.md:17-19`). The Python converter (`tools/segacd/disc_image.py`) synthesizes these uncaptured regions using `encode_zero_mode1_sector()`, generating valid sync headers, binary-coded decimal (BCD) MSF timestamps, error detection code (EDC), and P/Q parity symbols (`tools/segacd/disc_image.py:94-115`, `docs/SEGA_CD_MEDIA.md:17-21`).
* **EDC Validation**: Mode 1 data sectors are validated for correct sync markers, mode bytes, and Error Detection Code (EDC) checksums calculated using the reflected polynomial `0xD8018001` (`docs/SEGA_CD_MEDIA.md:79-82`, `tools/segacd/disc_image.py:26-55`).

```mermaid
graph TD
    A[Request LBA Sector segacd_image_read] --> B{Is LBA Resident?}
    B -->|Yes| C[Return Pointer to resident buffer]
    B -->|No| D[Seek and Read from FILE stream]
    D --> E[Validate MODE1 Sync and Header MSF]
    E --> F[Check EDC via le32/edc polynomial]
    F -->|Checksum Error| G[Report Sector Integrity Failure]
    F -->|Success| H[Deliver Raw Sector Buffer]

    subclass A,B,C,D,E,F,G,H code_node
```
*Sources:* `runner/cd/disc_image.c:1-489`, `tools/segacd/disc_image.py:20-115`, `docs/SEGA_CD_MEDIA.md:79-86`

---

## 4. Owned Media Extraction and Tooling

Python utilities provided under `tools/segacd/` handle inspection, validation, and safe program extraction from `.sgcd` images without executing game logic or violating clean-room requirements (`tools/segacd/sgcd_owned_extract.py:1-7`, `docs/SEGA_CD_MEDIA.md:1-5`).

### Key Tooling Modules
* `SGCD`: Python class validating image magic, header integrity, track extent boundaries, and whole-payload SHA-256 hashes (`tools/segacd/sgcd_owned_extract.py:63-142`).
* `extract_programs()`: Mounts an SGCD image, parses the ISO9660 Primary Volume Descriptor (PVD) and directory records, and safely extracts executable program files ending in `.MMD` or `.BIN` (`tools/segacd/sgcd_owned_extract.py:1-7`, `tools/segacd/test_sgcd_owned_extract.py:95-116`).
* `_safe_component()`: Sanitizes ISO filenames to prevent path traversal, control byte injection, and reserved Windows device naming collisions (`tools/segacd/sgcd_owned_extract.py:46-60`).
* `owned-program-manifest.json`: Generated JSON report tracking extracted files, ISO-relative LBAs, and individual SHA-256 hashes (`tools/segacd/test_sgcd_owned_extract.py:102-114`).

```mermaid
graph TD
    A[CLI Invocation sgcd_owned_extract.py] --> B[Initialize SGCD Image Reader]
    B --> C[Verify Header and Payload SHA-256]
    C --> D[Locate ISO9660 PVD at LBA 16]
    D --> E[Traverse Root Directory Records]
    E --> F{File Extension .MMD or .BIN?}
    F -->|Yes| G[Sanitize Filename via _safe_component]
    F -->|No| E
    G --> H[Extract File Payload to Output Directory]
    H --> I[Generate owned-program-manifest.json]

    subclass A,B,C,D,E,F,G,H,I code_node
```
*Sources:* `tools/segacd/sgcd_owned_extract.py:1-393`, `tools/segacd/test_sgcd_owned_extract.py:1-187`

---

# Page: Native Catalogs and Standalone Programs

# Native Catalogs and Standalone Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ENGINE_OPTIMIZATION_BURNDOWN.md](docs/ENGINE_OPTIMIZATION_BURNDOWN.md)
- [docs/NATIVE_CATALOG_COMPACTION.md](docs/NATIVE_CATALOG_COMPACTION.md)
- [docs/SEGA_CD_RECOMP_HANDOFF.md](docs/SEGA_CD_RECOMP_HANDOFF.md)
- [docs/SONIC_CD_NATIVE_ACCEPTANCE.md](docs/SONIC_CD_NATIVE_ACCEPTANCE.md)
- [docs/SONIC_CD_NATIVE_BUILD.md](docs/SONIC_CD_NATIVE_BUILD.md)
- [docs/TITLE_OPTIMIZATION_BACKLOG.md](docs/TITLE_OPTIMIZATION_BACKLOG.md)
- [docs/engine-optimization-results.json](docs/engine-optimization-results.json)
- [runner/cd/catalog_index.h](runner/cd/catalog_index.h)
- [runner/cd/standalone_program.c](runner/cd/standalone_program.c)
- [tests/segacd/catalog_index_test.c](tests/segacd/catalog_index_test.c)
- [tests/segacd/native_catalog_compact_test.py](tests/segacd/native_catalog_compact_test.py)
- [tests/segacd/owned_native_generate_test.py](tests/segacd/owned_native_generate_test.py)
- [tools/native_catalog_compact.py](tools/native_catalog_compact.py)
- [tools/segacd/native_catalog_build.py](tools/segacd/native_catalog_build.py)
- [tools/segacd/owned_native_generate.py](tools/segacd/owned_native_generate.py)
- [tools/segacd/sonic_cd_us_recipe.json.gz](tools/segacd/sonic_cd_us_recipe.json.gz)
- [tools/segacd/test_native_catalog_build.py](tools/segacd/test_native_catalog_build.py)

</details>



## Purpose and Scope

This page details the implementation of native step-module catalogs, lookup caching and sparse PC indexing, guarded native catalog compaction, standalone program wiring, and BIOS/disc acceptance criteria within the Sega CD backend. These subsystems bridgeahead-of-time (AOT) translated M68K and Z80 binary representations with the runtime execution environment of Sega CD titles such as *Sonic CD*.

Sources: `docs/SONIC_CD_NATIVE_BUILD.md:1-117` [docs/SONIC_CD_NATIVE_BUILD.md](), `docs/NATIVE_CATALOG_COMPACTION.md:1-34` [docs/NATIVE_CATALOG_COMPACTION.md]()

---

## 1. Step-Module Catalogs and CPU Roles

Generated native execution relies on *Step Modules* (`M68kStepModule` and `M68kStepEntry`), which encapsulate translated basic blocks, opcode and extension-word guards, cycle counts, and function pointers for specific instruction sequences [tools/native_catalog_compact.py:1-107](). For the Sega CD architecture, catalogs are partitioned across three distinct execution units:

*   **Main CPU**: Executes the main system 68000 routines, BIOS initialization, and game logic.
*   **Sub CPU**: Executes the co-processor 68000 routines residing in Word RAM or BIOS extensions.
*   **Z80 CPU**: Executes audio and peripheral control programs translated via the Z80 recompilation pipeline.

Each catalog consists of a primary module declaration file (`*_module.c`), a header (`*.h`), and a set of part shards (`*_part00.c` through `*_part31.c`) containing exported native functions (`m68k_step_at_*`) [tools/segacd/native_catalog_build.py:103-108]().

```mermaid
graph TD
    subgraph "Catalog Artifact Structure"
        A["*_module.c"] -->|Defines| B["M68kStepModule"]
        B -->|References| C["M68kStepEntry Array"]
        C -->|Points to| D["*_part00.c to *_part31.c"]
        D -->|Contains| E["void m68k_step_at_XXXXXX(M68kStepContext *ctx)"]
    end
    subgraph "Execution Binding"
        F["SegaCDCoordinator"] -->|Dispatches| B
        E -->|Modifies| G["M68kStepContext State"]
    end
    
    Sources: [tools/segacd/native_catalog_build.py:103-108](), [tools/native_catalog_compact.py:1-107]()
```

Sources: `tools/segacd/native_catalog_build.py:103-108` [tools/segacd/native_catalog_build.py](), `tools/native_catalog_compact.py:1-107` [tools/native_catalog_compact.py]()

---

## 2. Lookup Caches and Sparse PC Indexes

To maintain high execution speeds without incurring linear search overhead over thousands of instruction descriptors, the runtime utilizes a dual-tier lookup system defined in `runner/cd/catalog_index.h` [runner/cd/catalog_index.h:1-89]().

### Fast Front-Cache (`SegaCDCatalogLookup`)
The primary lookup uses a direct-mapped front cache (`SegaCDLookupSlot`) indexed via a bit-mixer function over the guest Program Counter (`PC`):
```c
unsigned i = ((pc >> 1) ^ (pc >> 9) ^ (pc >> 17)) & (SEGACD_LOOKUP_SLOTS - 1);
```
This front cache resolves standard sequential instruction fetches with zero dependent pointer allocations [runner/cd/catalog_index.h:67-83]().

### Sparse PC Page Index (`SegaCDCatalogIndex`)
When a cache eviction occurs due to collisions or jumps across disparate memory regions, `SegaCDCatalogIndex` saves and restores immutable descriptor discoveries using a multi-level sparse page layout (`SEGACD_INDEX_PAGE_BITS=10`, `SEGACD_INDEX_PAGE_SLOTS=1024`, `SEGACD_INDEX_PAGES=8192`) [runner/cd/catalog_index.h:10-62](). This design ensures that visited PCs remain resident in memory without hash-table eviction or re-walk penalties, while strictly enforcing memory budgets (`SEGACD_INDEX_DEFAULT_LIMIT`, default 8 MiB) [runner/cd/catalog_index.h:12-45]().

```mermaid
graph TD
    A["CPU PC Register"] -->|Extracts Hash Index| B["SegaCDCatalogLookup Front Cache"]
    B -->|Hit| C["Return Cached M68kStepEntry"]
    B -->|Miss / Eviction| D["SegaCDCatalogIndex Sparse Page Table"]
    D -->|Page Lookup| E["SegaCDIndexSlot Array"]
    E -->|Found| F["Restore Immutable Descriptor"]
    E -->|Not Found| G["Fallback Descriptor Searcher"]
    G -->|Discovers & Caches| E
    
    Sources: [runner/cd/catalog_index.h:1-89](), [tests/segacd/catalog_index_test.c:1-71]()
```

Sources: `runner/cd/catalog_index.h:1-89` [runner/cd/catalog_index.h](), `tests/segacd/catalog_index_test.c:1-72` [tests/segacd/catalog_index_test.c]()

---

## 3. Guarded Native Catalog Compaction

Catalog compaction reduces binary size and instruction cache footprint by identifying and merging identically functioning native operation bodies across generated translation units [tools/native_catalog_compact.py:1-140]().

### Compaction Mechanics
The compaction tool (`tools/native_catalog_compact.py`) operates under strict safety invariants:
1.  **Strict Text Equality**: Function bodies must match textually (after comment stripping). Functions utilizing source-location builtins (`__FILE__`, `__LINE__`), local static storage, or assembly directives are excluded from deduplication [tools/native_catalog_compact.py:25-57]().
2.  **Preservation of Guards**: All PC addresses, opcode/extension word guards, cycle numbers, and distinct variants retain their original priority and verification requirements [docs/NATIVE_CATALOG_COMPACTION.md:1-15]().
3.  **Alias Generation**: Deduplicated functions share a canonical symbol name, recorded in a compressed audit log (`native_catalog_aliases.jsonl.gz`) [tools/native_catalog_compact.py:125-138]().

Measured against the qualified Sega CD source corpus, compaction shrinks the Windows executable by **23.13%** (from 142.4 MiB to 109.5 MiB) and unstripped Linux binaries by **9.98%**, while preserving exact bit-level execution state, pixel buffers, and audio output [docs/NATIVE_CATALOG_COMPACTION.md:24-29]().

Sources: `tools/native_catalog_compact.py:1-140` [tools/native_catalog_compact.py](), `docs/NATIVE_CATALOG_COMPACTION.md:1-34` [docs/NATIVE_CATALOG_COMPACTION.md]()

---

## 4. Standalone Program Wiring and BIOS/Disc Acceptance

Standalone native execution requires strict validation of host inputs, recipe compilation, and harness bootstrapping before execution can proceed [docs/SONIC_CD_NATIVE_BUILD.md:1-116]().

### Input Validation and Acceptance
The native runner enforces exact cryptographic hashes for required media:
*   **BIOS**: US Model 1 v1.10 BIOS (128 KiB, SHA-256 `807384678ef259494d943eddb6954dfc7069693d0dde0c424e2028488d88e81a`, CRC32 `0xC6D10268`) [tools/segacd/native_catalog_build.py:21-24]().
*   **Disc Image**: Qualified Sonic CD US disc payload SHA-256 `4e822010e42092681b238ddc7cbff41802c0cfc006c9b1510dcebd6b9dd452b1` [tools/segacd/native_catalog_build.py:24]().

### Build and Recipe Pipeline
`tools/segacd/owned_native_generate.py` orchestrates recipe-driven generation, processing transient program states, formatting private empty Backup RAM (BRAM) via the original BIOS, and bootstrapping native Z80 and M68K execution phases [docs/SONIC_CD_NATIVE_BUILD.md:46-74]().

```mermaid
graph TD
    subgraph "External Input Space"
        A["segacd-us-1.10.bin"] -->|SHA-256 Check| C["owned_native_generate.py"]
        B["sonic-cd-us.sgcd"] -->|SHA-256 Check| C
    end
    subgraph "Generation Pipeline"
        C -->|Invokes| D["segacd_module_recompiler"]
        C -->|Invokes| E["segacd_bios_floor_probe"]
        C -->|Invokes| F["SmsRecomp (Z80)"]
        D -->|Emits Shards| G["catalog-manifest.json"]
        F -->|Emits Z80 Steps| G
    end
    subgraph "Compilation & Packaging"
        G -->|Validated by| H["native_catalog_build.py"]
        H -->|Generates Cache| I["CMake Initial Cache SEGACD_COMPACT_CATALOG_DIR"]
        I -->|Builds Target| J["SonicCD Standalone Executable"]
    end
    
    Sources: [tools/segacd/native_catalog_build.py:1-157](), [tools/segacd/owned_native_generate.py:1-164](), [docs/SONIC_CD_NATIVE_BUILD.md:1-116]()
```

Sources: `tools/segacd/native_catalog_build.py:1-157` [tools/segacd/native_catalog_build.py](), `tools/segacd/owned_native_generate.py:1-164` [tools/segacd/owned_native_generate.py](), `docs/SONIC_CD_NATIVE_BUILD.md:1-117` [docs/SONIC_CD_NATIVE_BUILD.md]()

---

# Page: Sega CD Presentation, Audio Mix and Sonic CD Renderer

# Sega CD Presentation, Audio Mix and Sonic CD Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/cd/audio_mix.c](runner/cd/audio_mix.c)
- [runner/cd/audio_mix.h](runner/cd/audio_mix.h)
- [runner/cd/audio_native.c](runner/cd/audio_native.c)
- [runner/cd/audio_native.h](runner/cd/audio_native.h)
- [runner/cd/backup.c](runner/cd/backup.c)
- [runner/cd/backup.h](runner/cd/backup.h)
- [runner/cd/debug.h](runner/cd/debug.h)
- [runner/cd/presentation.c](runner/cd/presentation.c)
- [runner/cd/presentation.h](runner/cd/presentation.h)
- [runner/cd/presentation_ui.c](runner/cd/presentation_ui.c)
- [runner/cd/presentation_ui.h](runner/cd/presentation_ui.h)
- [runner/cd/recomp_ui.cmake](runner/cd/recomp_ui.cmake)
- [runner/cd/sonic_cd_culls.c](runner/cd/sonic_cd_culls.c)
- [runner/cd/sonic_cd_culls.h](runner/cd/sonic_cd_culls.h)
- [runner/cd/sonic_cd_limits.h](runner/cd/sonic_cd_limits.h)
- [runner/cd/sonic_cd_render.c](runner/cd/sonic_cd_render.c)
- [runner/cd/sonic_cd_render.h](runner/cd/sonic_cd_render.h)
- [runner/cd/sonic_cd_scene.c](runner/cd/sonic_cd_scene.c)
- [runner/cd/sonic_cd_scene.h](runner/cd/sonic_cd_scene.h)
- [runner/cd/sonic_cd_view.c](runner/cd/sonic_cd_view.c)

</details>



## Purpose and Scope

This page documents the Sega CD presentation subsystem (`presentation.c`, `presentation_ui.c`), durable backup RAM storage (`backup.c`), native audio mixing (`audio_mix.c`, `audio_native.c`), and the specialized Sonic CD widescreen scene capture, cull discovery, view management, and scanline rendering modules (`sonic_cd_scene.c`, `sonic_cd_culls.c`, `sonic_cd_view.c`, `sonic_cd_render.c`). These components bridge the guest emulation state to host SDL2 windows, manage persistent user configurations and save data, and implement advanced widescreen rendering transformations specifically tailored for *Sonic CD*.

---

## 1. Presentation Subsystem and UI Integration

The presentation layer owns the SDL streaming texture, manages presentation settings (fullscreen, window scaling, linear filtering, audio volume, and view modes), and embeds the `recomp-ui` runtime overlay.

### `SegaCDPresentation` Structure and Lifecycle

The `SegaCDPresentation` structure encapsulates the host `SDL_Window`, `SDL_Renderer`, `SDL_Texture`, and the embedded `SegaCDPresentationUI` controller `[runner/cd/presentation.c:19-36]().`

```c
struct SegaCDPresentation {
    SDL_Window *window;
    SDL_Renderer *renderer;
    SDL_Texture *texture;
    SegaCDPresentationUI *ui;
    SegaCDPresentationSettings settings;
    char *settings_path;
    uint32_t *frame_copy;
    size_t frame_capacity;
    uint32_t controller_buttons;
    int game_keys[SEGACD_GAME_KEY_COUNT];
    int16_t controller_left_x;
    int16_t controller_left_y;
    int width;
    int height;
    int force_mute;
    int block_until_release;
};
```

* **Creation and Destruction**: `segacd_presentation_create()` instantiates the presentation controller, loads persistent settings from disk, and prepares the streaming texture `[runner/cd/presentation.h:12-16]()`. `segacd_presentation_destroy()` frees all allocated buffers and releases the UI subsystem `[runner/cd/presentation.c:1-365]()`.
* **Event Handling**: `segacd_presentation_handle_event()` processes SDL input events, routing them through `segacd_presentation_ui_handle_input()` when the menu is open `[runner/cd/presentation.h:20-21]()`.
* **Presenting Frames**: `segacd_presentation_present()` copies and overlays the host frame onto the rendering target without mutating guest source pixels `[runner/cd/presentation.h:31-33]()`.

### Settings and `recomp-ui` Integration

Settings are parsed from an initialization file using robust line-by-line validation and clamped to safe ranges `[runner/cd/presentation.c:55-115]()`. Persistence is handled atomically via `segacd_atomic_file_store()` `[runner/cd/presentation.c:117-136]()`.

The UI bridge (`presentation_ui.c`) maps standard UI keys (`RECOMP_RUNTIME_UI_KEY_FULLSCREEN`, `RECOMP_RUNTIME_UI_KEY_WINDOW_SCALE`, `RECOMP_RUNTIME_UI_KEY_LINEAR_FILTER`, `RECOMP_RUNTIME_UI_KEY_AUDIO`, `RECOMP_RUNTIME_UI_KEY_VOLUME`, `RECOMP_RUNTIME_UI_KEY_VIEW_MODE`) to `SegaCDPresentationSettings` fields through callback structures (`SegaCDPresentationUICallbacks`) `[runner/cd/presentation_ui.h:16-50]().`

```mermaid
graph TD
    A["SDL_Event"] -->|segacd_presentation_handle_event| B["SegaCDPresentation"]
    B -->|Open Menu| C["SegaCDPresentationUI"]
    C -->|recomp_runtime_ui_handle_input| D["recomp_runtime_ui.c"]
    D -->|apply_setting| E["SegaCDPresentationSettings"]
    E -->|save_settings| F["segacd_atomic_file_store"]
    B -->|segacd_presentation_present| G["SDL_Renderer"]
```

Sources: `[runner/cd/presentation.h:1-35]()`, `[runner/cd/presentation.c:1-365]()`, `[runner/cd/presentation_ui.h:1-85]()`, `[runner/cd/presentation_ui.c:1-250]()`, `[runner/cd/recomp_ui.cmake:1-61]()`.

---

## 2. Backup RAM and Durable File Storage

Sega CD backup RAM (BRAM) and frontend configuration files require reliable, crash-safe storage to prevent corruption during unexpected shutdowns or power failures.

### Functions in `backup.c`

* `segacd_backup_load()`: Loads the fixed-size BRAM image (`SEGACD_BACKUP_BYTES`) from a UTF-8 host path. Missing files return `SEGACD_BACKUP_NEW`, while truncated or invalid files return `SEGACD_BACKUP_ERROR` without mutating guest RAM `[runner/cd/backup.h:4-7]`, `[runner/cd/backup.c:37-47]()`.
* `segacd_backup_store()`: Persists BRAM data atomically using `segacd_atomic_file_store()` `[runner/cd/backup.h:10]`, `[runner/cd/backup.c:48-52]()`.
* `segacd_atomic_file_store()`: Writes data to a unique temporary file in the target directory, flushes buffers using `fsync()` (POSIX) or `_commit()` (Win32), and performs an atomic replacement rename (`rename()` or `MoveFileExW()`) `[runner/cd/backup.c:53-83]()`.

Sources: `[runner/cd/backup.h:1-14]()`, `[runner/cd/backup.c:1-83]()`.

---

## 3. Audio Mixing and Native Audio

The audio subsystem coordinates sample generation from the YM2612 FM synth, SN76489 PSG, RF5c164 PCM chip, and CDDA tracks.

* **Master Volume Control**: The presentation layer adjusts master volume dynamically via `audio_set_master_volume()`, respecting user mute settings, UI volume sliders, and command-line overrides (`force_mute`) `[runner/cd/presentation.c:138-145]()`.
* **Native Mixers**: `audio_mix.c` and `audio_native.c` aggregate multi-channel audio streams into a unified buffer, applying sample-rate conversion and pacing to maintain synchronization with the dual-68000 machine coordinator.

Sources: `[runner/cd/presentation.c:1-365]()`, `[runner/cd/audio_mix.h]`, `[runner/cd/audio_native.h]`.

---

## 4. Sonic CD Widescreen Renderer Stack

To support widescreen displays without distorting native assets, the engine includes a specialized analysis and rendering pipeline for *Sonic CD*. This stack consists of four distinct modules: scene capture (`sonic_cd_scene`), cull discovery (`sonic_cd_culls`), view management (`sonic_cd_view`), and scanline rasterization (`sonic_cd_render`).

### Scene Capture (`sonic_cd_scene.c`)

Captures an immutable, read-only snapshot of Sonic CD's queued-object sprite scene from Word RAM and Main RAM without modifying CPU state or memory `[runner/cd/sonic_cd_scene.h:1-116]()`.

* **Queue Analysis**: Parses object queues located at `SEGACD_SCENE_QUEUE_BASE` ($AC00) across multiple level priorities (`SEGACD_SCENE_QUEUE_LEVELS`) `[runner/cd/sonic_cd_scene.h:13-22]()`.
* **Piece Extraction**: Resolves mapping addresses into structured `SegaCDScenePiece` records, retaining signed 16-bit guest coordinates, SAT attributes, and slot kinds (`SegaCDSceneSlotKind`) `[runner/cd/sonic_cd_scene.h:56-83]()`.

### Cull Discovery (`sonic_cd_culls.c`)

Identifies object culling routines and bounding-box rules by inspecting instruction windows within loaded object handlers (`RunObjects`, `DrawObjects`, `CheckObjDespawn`) `[runner/cd/sonic_cd_culls.h]`, `[runner/cd/sonic_cd_culls.c:1-607]()`.

* **Family Classification**: Categorizes culling logic into specific families (badniks, floating blocks, moving springs, Sonic 1 compatibility culls) to correctly compute object visibility outside the standard 320-pixel horizontal window.

### View Management (`sonic_cd_view.c`)

Maintains spatial projection matrices and camera bounds for widescreen rendering.

* **Layout Proofs**: Validates object layout anchors and pointer tables against known US R11A assembly listings to ensure memory integrity before applying widescreen modifications `[runner/cd/sonic_cd_view.c:108-154]()`.
* **Dynamic Refresh**: Tracks camera shifts and updates visible sprite tables dynamically across horizontal scrolling boundaries.

### Scanline Renderer (`sonic_cd_render.c`)

Renders widescreen scanlines using captured world maps, scene data, and the live VDP raster state `[runner/cd/sonic_cd_render.h:1-27]()`.

```c
typedef struct {
    const SegaCDWorldMap *world;
    const SegaCDScene *scene;
    unsigned width;
    uint8_t *sprite_line; /* caller-owned scratch: width bytes */
    size_t sprite_line_bytes;
} SegaCDRender;

int segacd_render_scanline(const SegaCDRender *render, const GVDP *vdp,
                           unsigned line, uint32_t *argb, size_t pixels);
```

* **Validation**: `segacd_render_scanline()` returns zero if the current display mode has not been qualified for widescreen reconstruction, aborting rendering for the frame to prevent visual corruption `[runner/cd/sonic_cd_render.h:20-27]()`.

```mermaid
graph TD
    A["SegaCDSceneSnapshot"] -->|segacd_scene_capture| B["SegaCDScene"]
    C["SegaCDViewSnapshot"] -->|segacd_cull_discover| D["SegaCDCullDiscovery"]
    B --> E["SegaCDRender"]
    D --> E
    VDP["GVDP Live Raster"] --> E
    E -->|segacd_render_scanline| F["Widescreen ARGB Pixels"]
```

Sources: `[runner/cd/sonic_cd_render.h:1-27]()`, `[runner/cd/sonic_cd_scene.h:1-116]()`, `[runner/cd/sonic_cd_culls.c:1-607]()`, `[runner/cd/sonic_cd_view.c:1-747]()`.

---

# Page: Sega CD Debugging and Packaging

# Sega CD Debugging and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/cd/debug.c](runner/cd/debug.c)
- [tests/segacd/coordinator_test.c](tests/segacd/coordinator_test.c)
- [tests/segacd/debug_test.c](tests/segacd/debug_test.c)
- [tools/segacd/README-portable-windows.md](tools/segacd/README-portable-windows.md)
- [tools/segacd/SonicCD.cmd](tools/segacd/SonicCD.cmd)
- [tools/segacd/SonicCD.ps1](tools/segacd/SonicCD.ps1)
- [tools/segacd/package_windows.py](tools/segacd/package_windows.py)
- [tools/segacd/test_package_windows.py](tools/segacd/test_package_windows.py)

</details>



## Purpose and Scope
This page documents the auxiliary tooling, debugging infrastructure, and release packaging framework for the Sega CD emulation backend in `segagenesisrecomp`. It covers the TCP-based debug server instrumentation in `runner/cd/debug.c`, the verification suites for dual-68000 coordination in `tests/segacd/coordinator_test.c`, and the Windows portable packaging scripts centered around `tools/segacd/package_windows.py` and `SonicCD.ps1`.

---

## 1. Sega CD Debug Server Architecture (`runner/cd/debug.c`)

The Sega CD runtime embeds a non-blocking TCP server (`SegaCDDebugServer`) that exposes machine state, registers, memory spaces, and device queues to external inspection clients. 

### Core Structures and Data Flow
The server operates on a non-blocking socket loop (`nonblocking()`) managed by `segacd_debug_poll()` and `segacd_debug_start()` defined in `runner/cd/debug.c`. It maintains read and write buffers (`input` and `output`) and interacts directly with `SegaCDMachine` structs.

```mermaid
graph TD
    Client["TCPClient"] -->|"Sends Request"| Listener["SegaCDDebugServer.listener"]
    Listener -->|"Accepts Client"| ClientConn["SegaCDDebugServer.client"]
    ClientConn -->|"Non-blocking Read/Write"| Poll["segacd_debug_poll"]
    Poll -->|"Inspects CPU & Devices"| Machine["SegaCDMachine"]
    Machine -->|"Formats JSON Output"| Queue["SegaCDDebugServer.output"]
    Queue -->|"Sends Response"| ClientConn

    sub5["Sources: runner/cd/debug.c:38-53, runner/cd/debug.c:105-141"]
```
Sources: `runner/cd/debug.c:38-53`(), `runner/cd/debug.c:105-141`()

### Key Functions and Inspection Subsystems
* `SegaCDDebugServer`: Core context holding listener/client sockets, machine pointers, callback hooks, step credits, and execution flags (`runner/cd/debug.c:38-53]`).
* `inspect_machine()`: Serializes comprehensive machine status into JSON, including main and sub CPU registers, interrupt mask vectors, host IRQs, VDP state, scheduler waits, Gate Array registers, and CDD submission trace buffers (`runner/cd/debug.c:105-141`).
* `inspect_cpu()`: Dumps individual CPU context (`PC`, `SR`, `D0-D7`, `A0-A7`, stoppage flags, instruction counts, and fault vectors) (`runner/cd/debug.c:93-104`).
* `memory()`: Resolves memory space requests such as `ram`, `prg` (PRG RAM), `word` (Word RAM), and `z80` (Z80 RAM) (`runner/cd/debug.c:80-88`).

Test coverage for the debug server is implemented in `tests/segacd/debug_test.c`, where a local TCP socket connects to the runner's debug port, issues `inspect` commands, and asserts exact JSON responses for register states, interrupt vectors, and device latches (`tests/segacd/debug_test.c:73-122`).

Sources: `runner/cd/debug.c:38-141`(), `tests/segacd/debug_test.c:73-122`()

---

## 2. Coordinator Verification Suite (`tests/segacd/coordinator_test.c`)

The coordinator test harness (`tests/segacd/coordinator_test.c`) validates the synchronization, IRQ dispatch, bus arbitration, and timer mechanics of the dual-68000 Sega CD architecture.

### Execution Flow and Step Validation

```mermaid
graph TD
    Init["initialize()"] -->|Loads BIOS & Modules| Setup["M68kStepBus & SegaCDCoordinator"]
    Setup --> StepLoop["segacd_coordinator_step()"]
    StepLoop -->|Checks Sub/Main CPUs| RunUntil["segacd_coordinator_run_until()"]
    RunUntil -->|Triggers Real Timer| IrqGen["Interrupt Generation & RTE"]
    IrqGen --> AssertChecks["Register & Memory Assertions"]

    sub6["Sources: tests/segacd/coordinator_test.c:16-90"]
```
Sources: `tests/segacd/coordinator_test.c:16-90`()

### Key Verification Scenarios
* **Dual-CPU Stepping:** Initializes BIOS and PRG modules for both Main and Sub CPUs, advancing execution via `segacd_coordinator_step()` and verifying stopping states and instruction counts (`tests/segacd/coordinator_test.c:34-43`).
* **Timer Interrupts and Autovectors:** Programs the sub-CPU timer registers (`SEGACD_SUB`, `0xFF8033`, `0xFF8031`), advances time via `segacd_coordinator_run_until()`, and confirms correct autovector exception delivery (`tests/segacd/coordinator_test.c:50-60`).
* **Reset Pulse Behavior:** Asserts that writing to the reset register (`0xA12001`) preserves PRG memory while clearing CPU registers and reloading vector tables (`tests/segacd/coordinator_test.c:61-66`).
* **Word RAM Latches:** Tests VDP Word RAM reads and ensures CPU reads correctly retrieve prior latch values without stalling or disrupting the bus (`tests/segacd/coordinator_test.c:86-90`).

Sources: `tests/segacd/coordinator_test.c:1-90`()

---

## 3. Windows Portable Packaging and Deployment (`tools/segacd/package_windows.py`)

For standalone distribution (such as Sonic CD), the repository includes automated packaging and validation scripts that build a self-contained, portable Windows directory structure without copying proprietary owner media (BIOS or game disc images).

### Package Layout and Manifest Generation
The packaging tool `tools/segacd/package_windows.py` bundles the compiled executable, SDL2 runtime, launcher scripts, and required licenses, while storing user BIOS and disc references exclusively as configuration paths.

* **Schema Identifier:** `SegaCDWindowsPortablePackage1` (`tools/segacd/package_windows.py:18`).
* **Mandatory Runtime Files:** `SonicCD.exe`, `SDL2.dll`, `SonicCD.ps1`, `SonicCD.cmd`, `README-portable-windows.md`, and `tools/segacd/disc_image.py` (`tools/segacd/package_windows.py:32-41`).
* **License Allowlists:** Automatically copies third-party licenses (SDL2, ymfm, ares, m68k-recomp-core, z80-recomp-core) alongside project terms (`tools/segacd/package_windows.py:23-31`).

```mermaid
graph TD
    CLI["package_windows.py"] -->|Validates Executable & SDL2| CheckPath["require_file()"]
    CheckPath -->|Copies Runtimes & Scripts| DestDir["Destination Directory"]
    DestDir -->|Generates Config| PortableJson["userdata/portable-config.json"]
    DestDir -->|Copies Seed| SeedBRM["seed/sonic-cd.brm"]
    DestDir -->|Builds Manifest| Manifest["package-manifest.json"]

    sub7["Sources: tools/segacd/package_windows.py:97-164"]
```
Sources: `tools/segacd/package_windows.py:18-164`()

### PowerShell Launcher and Validation (`SonicCD.ps1`)
The runner environment is controlled via `tools/segacd/SonicCD.ps1`. It enforces sandboxing rules, rejects configurations placed on the `C:` drive to prevent pollution of system directories, and verifies package integrity against `package-manifest.json` when invoked with `-ValidateOnly` (`tools/segacd/SonicCD.ps1:14-97`).

* **Drive Protection:** Refuses user data paths on `C:\` and requires `F:` or `G:` drives (`tools/segacd/SonicCD.ps1:14-16`).
* **Environment Sandboxing:** Redirects `TEMP`, `TMP`, `LOCALAPPDATA`, `APPDATA`, and `XDG_*` environment variables into the local `userdata` directory structure (`tools/segacd/SonicCD.ps1:99-122`).
* **Manifest Validation:** Iterates over all recorded files, verifies SHA-256 hashes, checks file lengths, and ensures paths do not escape the package root (`tools/segacd/SonicCD.ps1:30-82`).

Unit tests for packaging rules are provided in `tools/segacd/test_package_windows.py`, which exercises package creation, hash mismatches, backup seed size constraints (exactly `8,192` bytes), and CUE/BIN identity tracking without requiring actual copyrighted media (`tools/segacd/test_package_windows.py:14-132`).

Sources: `tools/segacd/package_windows.py:1-164`(), `tools/segacd/test_package_windows.py:1-132`(), `tools/segacd/SonicCD.ps1:1-148`()

---

# Page: Game Ports and Title Projects

# Game Ports and Title Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puyo/game.toml](puyo/game.toml)
- [puyo/puyo_spec.c](puyo/puyo_spec.c)
- [puyo/puyo_tcp_fuzz.ps1](puyo/puyo_tcp_fuzz.ps1)
- [recompiler/src/tomlc99.VENDORED.txt](recompiler/src/tomlc99.VENDORED.txt)
- [rka/game.toml](rka/game.toml)
- [rka/rka_executed_pcs_12000.txt](rka/rka_executed_pcs_12000.txt)
- [rka/rka_funcs.txt](rka/rka_funcs.txt)
- [rka/rka_spec.c](rka/rka_spec.c)
- [sonicthehedgehog/game.toml](sonicthehedgehog/game.toml)
- [sonicthehedgehog/sonic1.disasm_jumptables.toml](sonicthehedgehog/sonic1.disasm_jumptables.toml)
- [tests/tools/gen_disasm_jumptables.py](tests/tools/gen_disasm_jumptables.py)
- [tests/tools/rederive_extras.py](tests/tools/rederive_extras.py)

</details>



## Purpose and Scope

The `segagenesisrecomp` codebase organizes game-specific metadata, discovery seeds, RAM layouts, and runtime bindings into dedicated per-title directories: `sonicthehedgehog`, `rka` (Rocket Knight Adventures), and `puyo` (Puyo Puyo). Each title project supplies a `game.toml` configuration file, a `GameSpec` C implementation (`_spec.c`), and title-specific assets or tooling scripts that bridge static recompiler requirements with native runtime execution.

```mermaid
graph TD
    sub5[""TitleProjects""] -->|"Sonic"| s1[""sonicthehedgehog/game.toml""]
    sub5 -->|"RKA"| rka[""rka/game.toml""]
    sub5 -->|"Puyo"| puyo[""puyo/game.toml""]
    
    s1 -->|"Metadata & Seeds"| gen[""GenesisRecomp""]
    rka -->|"Heuristics & Floor"| gen
    puyo -->|"Auto-Walk & Extras"| gen
    
    rka -->|"Spec"| rkasp[""rka/rka_spec.c""]
    puyo -->|"Spec"| puyosp[""puyo/puyo_spec.c""]
    
    rkasp -->|"GameSpec"| run[""runner/game_spec.h""]
    puyosp -->|"GameSpec"| run
```
*Sources: [`sonicthehedgehog/game.toml:1-21`](), [`rka/game.toml:1-24`](), [`puyo/game.toml:1-17`](), [`rka/rka_spec.c:35-53`](), [`puyo/puyo_spec.c:33-46`]()*

---

## 5.1 Sonic the Hedgehog Port

For detailed coverage of the Sonic 1 specification, symbol annotations, jump tables, disassembly provenance, and Ghidra integration, see [Sonic the Hedgehog Port](#5.1).

The Sonic the Hedgehog port serves as the primary reference implementation for community-disassembled titles. It leverages a strict disassembly provenance (`s1disasm`) mapped via `annotations = "annotations_from_disasm.csv"` and explicit discovery files like `sonic1.disasm_jumptables.toml` [`sonicthehedgehog/game.toml:8-21`](). It also includes robust widescreen support via post-patch instruction sites (`[[widescreen_site]]`) defined directly in `game.toml` [`sonicthehedgehog/game.toml:45-61`]().

```mermaid
graph TD
    disasm[""_s1disasm/sonic.lst""] -->|"gen_disasm_jumptables.py"| jt[""sonic1.disasm_jumptables.toml""]
    jt -->|"discovery_files"| cfg[""sonicthehedgehog/game.toml""]
    cfg -->|"Annotations & RAM"| recomp[""GenesisRecomp""]
```
*Sources: [`sonicthehedgehog/game.toml:8-21`](), [`tests/tools/gen_disasm_jumptables.py:1-37`](), [`sonicthehedgehog/sonic1.disasm_jumptables.toml:1-20`]()*

*Sources: [`sonicthehedgehog/game.toml:1-53`](), [`sonicthehedgehog/sonic1.disasm_jumptables.toml:1-20`]()*

---

## 5.2 Rocket Knight Adventures (rka)

For detailed coverage of the RKA specification, discovery audits, probe scripts, and boot smoke baselines, see [Rocket Knight Adventures (rka)](#5.2).

Rocket Knight Adventures represents the first non-Sonic bring-up project lacking an in-tree community disassembly [`rka/game.toml:1-17`](). Discovery relies on heuristic vector-table scans, automatic PC-relative jump-table walking (`jump_table_autodiscovery = true`) [`rka/game.toml:18-24`](), and the Tier-3 interpreter fallback floor enabled by default (`tier3_floor_default = 1`) [`rka/rka_spec.c:35-53`]().

*Sources: [`rka/game.toml:1-62`](), [`rka/rka_spec.c:35-53`](), [`rka/rka_executed_pcs_12000.txt:1-15`]()*

---

## 5.3 Puyo Puyo

For detailed coverage of the Puyo Puyo configuration, specifications, input fixtures, and TCP fuzz scripts, see [Puyo Puyo](#5.3).

Puyo Puyo is an identity-mapped 512 KB ROM project utilizing pure heuristic discovery seeded from its reset vector table and interrupt handlers [`puyo/game.toml:1-17`](). Because it lacks a community disassembly, it relies on `jump_table_autodiscovery = true` [`puyo/game.toml:19-31`](), customized vblank yield gating [`puyo/game.toml:30`](), and automated TCP command server fuzzing scripts (`puyo_tcp_fuzz.ps1`) [`puyo/puyo_tcp_fuzz.ps1:1-50`]().

*Sources: [`puyo/game.toml:1-32`](), [`puyo/puyo_spec.c:33-46`](), [`puyo/puyo_tcp_fuzz.ps1:1-50`]()*

---

## Shared Port Tooling and Configuration Infrastructure

Title projects share common Python utility scripts in the test and tooling suites to manage listing extractions and address remapping across disassembler re-runs:
- `gen_disasm_jumptables.py`: Walks `.lst` assembler outputs to emit parseable TOML jump-table definitions [`tests/tools/gen_disasm_jumptables.py:1-37`]().
- `rederive_extras.py`: Anchors interior code addresses to global symbol labels and byte offsets, enabling safe remapping of `[functions].extra` lists across disassembler modifications [`tests/tools/rederive_extras.py:1-18`]().

*Sources: [`tests/tools/gen_disasm_jumptables.py:1-37`](), [`tests/tools/rederive_extras.py:1-18`]()*

---

# Page: Sonic the Hedgehog Port

# Sonic the Hedgehog Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DISASSEMBLIES.md](docs/DISASSEMBLIES.md)
- [ghidra/annotations/provenance.json](ghidra/annotations/provenance.json)
- [ghidra/annotations/sonic1.annotations.json](ghidra/annotations/sonic1.annotations.json)
- [release/v0.1.1.md](release/v0.1.1.md)
- [sonicthehedgehog/game.toml](sonicthehedgehog/game.toml)
- [sonicthehedgehog/sonic1.disasm_jumptables.toml](sonicthehedgehog/sonic1.disasm_jumptables.toml)
- [sonicthehedgehog/sonic1.syms.toml](sonicthehedgehog/sonic1.syms.toml)
- [sonicthehedgehog/sonic_extras.c](sonicthehedgehog/sonic_extras.c)
- [tests/tools/gen_disasm_jumptables.py](tests/tools/gen_disasm_jumptables.py)
- [tests/tools/rederive_extras.py](tests/tools/rederive_extras.py)
- [tests/tools/test_disasm_inline_tables.py](tests/tools/test_disasm_inline_tables.py)
- [tests/tools/test_sonic_disassembly.py](tests/tools/test_sonic_disassembly.py)
- [tests/tools/test_stack_skip.py](tests/tools/test_stack_skip.py)
- [tools/sonic_disassembly.py](tools/sonic_disassembly.py)

</details>



The Sonic the Hedgehog (SGI/Mega Drive, 1991) port configuration, disassembly provenance, Ghidra symbol annotations, static jump table discovery, and runtime debug extensions within `segagenesisrecomp` are centered around the unmapped 512KB JUE REV00 ROM variant (`GM 00001009-00`) [sonicthehedgehog/game.toml:1-6](). 

---

## 1. Disassembly Provenance and Build Pipeline

The port relies on a pinned stock disassembly source tree (`sonicthehedgehog/s1disasm`) locked to a specific commit (`d343882f75b13646ba50ae06b1486f4bd05cb738`) [ghidra/annotations/provenance.json:1-12](). 

The build pipeline verifies the stock ROM checksum and outputs human annotations, symbol tables, and assembly listings using `tools/sonic_disassembly.py` [tools/sonic_disassembly.py:1-136](). The upstream default revision is modified from REV01 to REV00 via an automated text patch on `sonic.asm` during the export phase [tools/sonic_disassembly.py:127-132]().

```mermaid
graph TD
    A["s1disasm_Submodule"] -->|GitArchive| B["tools_sonic_disassembly.py"]
    B -->|PatchRevision0| C["sonic.asm"]
    C -->|BuildLua_as| D["s1built.bin"]
    D -->|Sha256Match| E["Reference_ROM_sonic.bin"]
    D -->|ExtractSymbols| F["sonic1.annotations.csv"]
    D -->|ExtractProvenance| G["sonic1.annotations.json"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Disassembly Provenance and Build Pipeline bridging verification steps to emitted Ghidra and recompiler assets.*  
Sources: [tools/sonic_disassembly.py:101-136](), [ghidra/annotations/provenance.json:1-12]()

---

## 2. Game Configuration (`game.toml`) and RAM Layout

The engine behavior for Sonic 1 is governed by `sonicthehedgehog/game.toml` [sonicthehedgehog/game.toml:1-65](). It specifies output prefixes, active discovery files, and critical RAM layout definitions consumed by the runtime glue layer (`runner/game_layout.h`) [sonicthehedgehog/game.toml:23-39]().

### RAM Layout Constants
Key RAM addresses mapped for Sonic 1 include:
* `game_mode`: `0xFFF600` (`v_gamemode`) [sonicthehedgehog/game.toml:30]()
* `vint_runcount`: `0xFFFE0C` (`v_vblank_count`, longword incremented per VBL) [sonicthehedgehog/game.toml:31]()
* `vint_routine`: `0xFFF62A` (`v_vbla_routine`, byte dispatch index) [sonicthehedgehog/game.toml:32]()
* `plc_pending`: `0xFFF6F8` (`v_plc_buffer_count`) [sonicthehedgehog/game.toml:33]()
* `initial_ssp`: `0xFFFE00` (from reset vector) [sonicthehedgehog/game.toml:34]()
* `player_object`: `0xFFD000` (Sonic's primary object slot) [sonicthehedgehog/game.toml:37]()

### Widescreen Injection Sites
Widescreen mode (`16:9`) is enabled via `[widescreen]` configuration targeting gameplay modes `0x08` (`GM_Demo`) and `0x0C` (`GM_Level`) [sonicthehedgehog/game.toml:45-53](). Because the build recompiles the unmodified canonical ROM where `0xFFFF38` is live state, widening is achieved through instruction-level patches (`[[widescreen_site]]`) that adjust sprite masks (`mask10`), object cull margins (`cull_left`, `subreg`), and tile-load FG/BG column seeds (`subimm`, `addimm`) [sonicthehedgehog/game.toml:55-188]().

```mermaid
graph TD
    A["game.toml"] -->|LoadRAMLayout| B["Glue_Layer_g_game_layout"]
    A -->|EnableWidescreen| C["Runtime_g_ws_margin"]
    C -->|InjectSites| D["widescreen_site_Mask10"]
    C -->|InjectSites| E["widescreen_site_CullLeft"]
    C -->|InjectSites| F["widescreen_site_TileLoadFG"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Widescreen and RAM Configuration Binding Flow from configuration metadata to execution sites.*  
Sources: [sonicthehedgehog/game.toml:23-53](), [sonicthehedgehog/game.toml:63-188]()

Sources: [sonicthehedgehog/game.toml:1-188]()

---

## 3. Discovery, Jump Tables, and Symbol Generation

Static control-flow analysis requires explicit enumeration of PC-indexed jump tables and subroutines that cannot be resolved solely via linear disassembly instruction streams.

### Jump Table Extraction
`tests/tools/gen_disasm_jumptables.py` walks the listing file (`sonic.lst`) to detect PC-relative (`pcrel16`), absolute (`abs_l`), and branch-trampoline (`bra.w`/`bra.s`) jump tables [tests/tools/gen_disasm_jumptables.py:1-130](). Tables are validated against the L1 code-address fixture to filter out art pointers, sprite mappings, and level data [tests/tools/gen_disasm_jumptables.py:27-37](). The emitted records are stored in `sonicthehedgehog/sonic1.disasm_jumptables.toml` [sonicthehedgehog/sonic1.disasm_jumptables.toml:1-50]().

### Symbol Management and Remapping
Subroutine boundaries and table targets are consolidated into `sonicthehedgehog/sonic1.syms.toml` [sonicthehedgehog/sonic1.syms.toml:1-15](). When disassembly edits or widescreen re-assemblies shift instruction addresses, `tests/tools/rederive_extras.py` anchors interior hardcoded addresses to the nearest global code label and byte offset to automatically remap them to their new locations [tests/tools/rederive_extras.py:1-136]().

Sources: [tests/tools/gen_disasm_jumptables.py:1-158](), [sonicthehedgehog/sonic1.disasm_jumptables.toml:1-50](), [sonicthehedgehog/sonic1.syms.toml:1-142](), [tests/tools/rederive_extras.py:1-136]()

---

## 4. Runtime Telemetry and Debug Extras

Game-specific telemetry, save state packaging, and TCP debug commands are implemented in `sonicthehedgehog/sonic_extras.c` [sonicthehedgehog/sonic_extras.c:1-117]().

### Frame Telemetry (`s1_fill_frame_record`)
Every frame, the runtime invokes `s1_fill_frame_record()` to pack Sonic-specific RAM states into the trailing buffer of the `FrameRecord` struct [sonicthehedgehog/sonic_extras.c:96-117](). This captures:
* Game mode and VBlank flags [sonicthehedgehog/sonic_extras.c:102-103]()
* Joypad held and press inputs [sonicthehedgehog/sonic_extras.c:104-105]()
* Horizontal scroll position (`ADDR_SCROLL_X`) [sonicthehedgehog/sonic_extras.c:106]()
* Sonic's coordinates, velocities, inertia, routine state, and collision status (`ADDR_SONIC_X_POS`, `ADDR_SONIC_X_VEL`, etc.) [sonicthehedgehog/sonic_extras.c:107-115]()
* Internal frame counter (`ADDR_VINT_CTR` at `0xFE0C`) [sonicthehedgehog/sonic_extras.c:82](), [sonicthehedgehog/sonic_extras.c:116]()

### Command Server Handlers
`handle_sonic_state()` and `handle_object_table()` process JSON-line TCP requests for live debugging, extracting object slot attributes directly from working RAM (`0xD000`-upwards) [sonicthehedgehog/sonic_extras.c:120-188]().

Sources: [sonicthehedgehog/sonic_extras.c:1-188]()

---

# Page: Rocket Knight Adventures (rka)

# Rocket Knight Adventures (rka)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rka/DEVELOPMENT.md](rka/DEVELOPMENT.md)
- [rka/audit_discovery.py](rka/audit_discovery.py)
- [rka/boot_probe.py](rka/boot_probe.py)
- [rka/disasm_probe.py](rka/disasm_probe.py)
- [rka/game.toml](rka/game.toml)
- [rka/miss_probe.py](rka/miss_probe.py)
- [rka/producer_probe.py](rka/producer_probe.py)
- [rka/rka_discovery_attempt.patch](rka/rka_discovery_attempt.patch)
- [rka/rka_executed_pcs_12000.txt](rka/rka_executed_pcs_12000.txt)
- [rka/rka_funcs.txt](rka/rka_funcs.txt)
- [rka/rka_funcs_auto.txt](rka/rka_funcs_auto.txt)
- [rka/rka_probe.py](rka/rka_probe.py)
- [rka/rka_spec.c](rka/rka_spec.c)
- [rka/scan_dispatch.py](rka/scan_dispatch.py)
- [rka/scroll_sampler.py](rka/scroll_sampler.py)
- [rka/triage_misses.py](rka/triage_misses.py)

</details>



## Purpose and Scope
This page details the bring-up, configuration, heuristic discovery pipeline, and runtime architecture for **Rocket Knight Adventures (Konami, 1993)**. As the first non-Sonic title brought up in `segagenesisrecomp`, RKA serves as a rigorous test case for the static recompiler's heuristic function finder, the Tier-3 interpretation floor fallback, and custom runtime specs (`[rka/game.toml]()`).

---

## 5.2.1 ROM Spec, Identity and `game.toml` Configuration

Rocket Knight Adventures runs as a 1 MB flat ROM (USA/NTSC build `rka.bin`, MD5 `ce0fde21d2c418b24c3d904e57df466e`, CRC32 `A6EFEC47`, serial `GM T-95046-00`) [`[rka/DEVELOPMENT.md:4-5]`, `[rka/game.toml:1-12]()`]. Because RKA lacks a community-maintained disassembly in-tree, static function discovery relies entirely on the recompiler's heuristic vector-table scan and control-flow walks rather than hardcoded symbol files [`[rka/game.toml:4-8]()`].

The `[ram_layout]` section defines essential system stacks and metadata. Crucially, RKA's reset SSP is located at `$FFFFFF00`, which the entry point uses directly [`[rka/game.toml:35-49]()`].

```toml
[game]
output_prefix = "rka"
jump_table_autodiscovery = true
runtime_exec_file = "rka_executed_pcs_12000.txt"

[ram_layout]
initial_ssp    = 0xFFFFFF00
vbla_stack     = 0xFFFFFF00
intr_stack     = 0xFFFFFF00
```

Sources: `[rka/game.toml:1-52]()`, `[rka/DEVELOPMENT.md:1-6]()`.

---

## 5.2.2 GameSpec Integration (`rka_spec.c`)

The runtime behavior and interrupt vectors are wired via `[rka/rka_spec.c]()`. The file implements the minimal `GameSpec` contract:

- **Entry Point**: `$000208` (`rka_call_entry_point`) [`[rka/rka_spec.c:28]()`].
- **VBlank Interrupt (V-int)**: `$0003D4` (`rka_call_vblank`) [`[rka/rka_spec.c:29]()`].
- **HBlank Interrupt (H-int)**: `$FFFFE010` (RAM-installed trampoline resolved dynamically via `recomp_call_addr`) [`[rka/rka_spec.c:30-33]()`].
- **Tier-3 Floor Default**: Enabled (`.tier3_floor_default = 1`) to ensure un-discovered jump table targets safely fall back to the interpreter capsule [`[rka/rka_spec.c:51-52]()`].

```mermaid
graph TD
    subcode["Code Entity Space"]
        GS["GameSpec g_game_spec\n[rka/rka_spec.c:35]"]
        EP["rka_call_entry_point\n[rka/rka_spec.c:28]"]
        VB["rka_call_vblank\n[rka/rka_spec.c:29]"]
        HB["rka_call_hblank\n[rka/rka_spec.c:33]"]
        T3["tier3_floor_default = 1\n[rka/rka_spec.c:52]"]
    end

    GS --> EP
    GS --> VB
    GS --> HB
    GS --> T3
    EP -->|"recomp_call_addr(0x000208)"| Dispatch["Recompiled Dispatcher"]
    VB -->|"recomp_call_addr(0x0003D4)"| Dispatch
    HB -->|"recomp_call_addr(0xFFFFE010)"| RAMTrampoline["RAM JMP Trampoline"]
    T3 -->|"Miss Fallback"| Interpreter["Interpreter Capsule"]

    Title["Diagram 5.2.1: GameSpec Execution Routing"]
```
Sources: `[rka/rka_spec.c:18-79]()`.

---

## 5.2.3 Discovery Audits, Miss Triage, and Oracle Gap

Early brings exhibited a "renders but no gameplay" symptom: background graphics drew correctly, but object logic froze because computed dispatches landed on addresses that were never registered as function entries [`[rka/DEVELOPMENT.md:9-14]()`].

```mermaid
graph TD
    submiss["Miss Triage and Oracle Pipeline"]
        Run["Headless Turbo Run"] --> Misses["interior_label_misses.toml"]
        Misses --> Triage["triage_misses.py"]
        Rom["rka.bin ROM"] --> Triage
        Triage --> Classify["Classify Shape:\nPCIDX_WORD / PCIDX_DUFF / AREG_IND"]
        Classify --> Oracle["Runtime Oracle Tracing\nrunner/oracle_trace.c"]
        Oracle --> Audit["audit_discovery.py"]
        Audit --> TargetList["Validated late_extra Functions\nrka/game.toml"]
    end

    Title["Diagram 5.2.2: Discovery Audit & Oracle Workflow"]
```

The script `[rka/triage_misses.py]()` ingests `interior_label_misses.toml` and scans the ROM to attribute interior-label misses to their producing dispatch sites [`[rka/triage_misses.py:22-36]()`]. To avoid over-discovery regressions (where speculative heuristic expansion promotes data bytes or mid-instruction addresses to function entries and corrupts title screens), RKA employs a runtime oracle (`[runner/oracle_trace.c]()`) to record executed instruction PCs [`[rka/DEVELOPMENT.md:55-88]()`]. The script `[rka/audit_discovery.py]()` audits candidate detectors against this runtime execution evidence [`[rka/audit_discovery.py:1-27]()`].

Sources: `[rka/DEVELOPMENT.md:7-129]`, `[rka/triage_misses.py:1-50]`, `[rka/audit_discovery.py:1-111]()`.

---

## 5.2.4 Heuristic Discovery Heuristics and Patching

Konami's object dispatch model heavily utilizes self-relative word-offset tables accessed via computed `jsr` or `jmp` instructions (`move.w tbl(pc,Dn.w),Dn; jsr tbl(pc,Dn.w)`) [`[rka/DEVELOPMENT.md:40-47]`, `[rka/rka_discovery_attempt.patch:36-42]()`]. 

The patch `[rka/rka_discovery_attempt.patch]()` implements:
1. **`jt_enumerate_jsr_word_table()`**: Enumerates `jsr (d8,PC,Xn.W)` self-relative word-offset call tables within a strict window (`JT_PCRELW_WINDOW = 0x800`) [`[rka/rka_discovery_attempt.patch:41-93]()`].
2. **Long-pointer cap expansion**: Evaluates increasing `JT_LONG_MAX_ENTRIES` from `64` to `1024` to accommodate the 391-entry master object table at `$0023D8` [`[rka/rka_discovery_attempt.patch:21-28]()`].

Detector audits proved that while `JSR_PC_INDEX_WORD` candidates are 100% runtime-observed real code, blanket expansion of `JMP_PC_INDEX_WORD` promotes internal switch targets into functions and breaks compilation [`[rka/DEVELOPMENT.md:123-129]()`]. Thus, confirmed table targets are explicitly declared in `[rka/game.toml]()` under `late_extra` [`[rka/game.toml:62-119]()`].

Sources: `[rka/DEVELOPMENT.md:38-129]`, `[rka/rka_discovery_attempt.patch:1-126]()`.

---

## 5.2.5 Probe and Telemetry Infrastructure

Live inspection and verification of RKA state are driven by dedicated Python control scripts connecting to the emulator's JSON-line TCP debug server (`[rka/rka_probe.py]()`, `[rka/scroll_sampler.py]()`) [`[rka/rka_probe.py:1-16]`, `[rka/scroll_sampler.py:1-12]()`].

- **`rka_probe.py`**: Provides remote memory reads (`rd16`), input injection (`tap`), and automated navigation through title and mode selections without mutating WRAM blindly [`[rka/rka_probe.py:5-40]()`].
- **`scroll_sampler.py`**: Periodically queries VDP state, vertical scroll RAM (`vsram`), H-interrupt counters, and name table VRAM blocks, dumping synchronized frame telemetry to `scroll_sample_log.txt` [`[rka/scroll_sampler.py:14-35]()`].

Sources: `[rka/rka_probe.py:1-74]`, `[rka/scroll_sampler.py:1-36]()`.

---

# Page: Puyo Puyo

# Puyo Puyo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puyo/game.toml](puyo/game.toml)
- [puyo/puyo_attract_visual.input](puyo/puyo_attract_visual.input)
- [puyo/puyo_gameplay_fuzz.input](puyo/puyo_gameplay_fuzz.input)
- [puyo/puyo_menu_probe.input](puyo/puyo_menu_probe.input)
- [puyo/puyo_spec.c](puyo/puyo_spec.c)
- [puyo/puyo_tcp_fuzz.ps1](puyo/puyo_tcp_fuzz.ps1)
- [recompiler/src/tomlc99.VENDORED.txt](recompiler/src/tomlc99.VENDORED.txt)

</details>



### Purpose and Scope
This page documents the integration and port configuration for *Puyo Puyo* (Compile / SEGA, 1992) within the `segagenesisrecomp` framework. It covers the static recompilation metadata configuration (`puyo/game.toml`), the runtime specification binding (`puyo/puyo_spec.c`), input scripting fixtures (`*.input`), and automated TCP-based fuzzing infrastructure (`puyo/puyo_tcp_fuzz.ps1`).

---

## 1. ROM Configuration and Discovery (`game.toml`)

The configuration file `puyo/game.toml` defines the static properties, RAM layout, and discovery seeds for the 512 KB Japan NTSC cartridge (`PUYOPUYO`, serial `GM G-4082 -00`, CRC32 `7F26614E`) [puyo/game.toml:1-12](). 

Because *Puyo Puyo* lacks an in-tree community disassembly, recompilation relies on heuristic function discovery seeded from the vector table and refined via dispatch-miss and Tier-3 floor logs [puyo/game.toml:4-9]().

### Configuration Breakdown
* **Global Options**: Sets `output_prefix = "puyo"` and enables `jump_table_autodiscovery = true` to handle table-driven control flow without pre-existing symbol files [puyo/game.toml:19-25]().
* **VBlank Yield Gate**: Overrides the non-standard frame gate at `$00032C` with `vblank_yield_addr = 0x00032C`, replacing the custom loop with the standard scheduler yield stub [puyo/game.toml:26-30]().
* **RAM Layout**: Maps load-bearing stack pointers (`initial_ssp = 0x00FFFC00`, `vbla_stack`, `intr_stack`) derived from the reset vector table [puyo/game.toml:39-46](). Cosmetic tracking fields like `game_mode` and `player_object` are initialized to zero [puyo/game.toml:39-48]().
* **Discovery Roots (`functions`)**: 
  * `extra`: Seeds initial entry points, interrupt handlers, and mode dispatchers such as the mode dispatcher table at `$00F90C` [puyo/game.toml:56-60]().
  * `function_pointer_helpers`: Registers allocation helpers at `$002A54` and `$002AB0` that store handlers passed in `A1`, enabling heuristic discovery to follow dynamic `LEA Handler, A1; BSR helper` edges [puyo/game.toml:61-64]().
  * `late_extra`: Lists decode-validated object handlers, initialization sequences, and stage-1 menu paths (e.g., `$00A4AA`, `$00B160`, `$002EBA`) exercised during attract and gameplay runs [puyo/game.toml:94-126]().

```mermaid
graph TD
    subgraph "Vector Table"
        VT_Reset[""Reset SSP: $00FFFC00""]
        VT_Entry[""Entry Point: $000200""]
        VT_VInt[""V-Int (IRQ6): $000524""]
        VT_HInt[""H-Int (IRQ4): $0006AC""]
    end

    subgraph "game.toml Configuration"
        GT_Jump[""jump_table_autodiscovery = true""]
        GT_Yield[""vblank_yield_addr = 0x00032C""]
        GT_Extra[""functions.extra: [$000200, $000524, $0006AC, $00F90C]""]
        GT_Helpers[""function_pointer_helpers: [$002A54, $002AB0]""]
        GT_Late[""functions.late_extra: [Object & Menu Roots]""]
    end

    VT_Reset --> GT_Yield
    VT_Entry --> GT_Extra
    VT_VInt --> GT_Extra
    GT_Helpers --> GT_Late
    GT_Jump --> GT_Late

    style VT_Reset fill:none,stroke:#000,stroke-width:2px
    style GT_Extra fill:none,stroke:#000,stroke-width:2px
```
*Sources: [puyo/game.toml:1-126]()*

---

## 2. Game Specification (`puyo_spec.c`)

The runtime binding is implemented in `puyo/puyo_spec.c`, defining the global `g_game_spec` structure consumed by the Genesis runner [puyo/puyo_spec.c:33-72]().

### Key Runtime Hooks
* **ROM Verification**: Expects CRC32 `0x7F26614Eu` and size `0x80000u` (512 KB) [puyo/puyo_spec.c:37-39]().
* **Tier-3 Floor**: Sets `tier3_floor_default = 1` to ensure un-recompiled or missing dispatch targets fall back to the interpreter capsule without aborting [puyo/puyo_spec.c:45]().
* **Dispatchers**: Registers entry points using `recomp_call_addr()` [puyo/puyo_spec.c:27-31]():
  * `puyo_call_entry_point`: Invokes address `0x000200u` [puyo/puyo_spec.c:28]().
  * `puyo_call_vblank`: Invokes address `0x000524u` [puyo/puyo_spec.c:29]().
  * `puyo_call_hblank`: Invokes address `0x0006ACu` [puyo/puyo_spec.c:30]().

```mermaid
graph TD
    subgraph "Code Entity Space: puyo_spec.c"
        Spec[""g_game_spec""]
        EntryPoint[""puyo_call_entry_point()""]
        VBlank[""puyo_call_vblank()""]
        HBlank[""puyo_call_hblank()""]
        CallAddr[""recomp_call_addr(uint32_t addr)""]
    end

    Spec --> EntryPoint
    Spec --> VBlank
    Spec --> HBlank
    EntryPoint --> CallAddr
    VBlank --> CallAddr
    HBlank --> CallAddr

    style Spec fill:none,stroke:#000,stroke-width:2px
    style CallAddr fill:none,stroke:#000,stroke-width:2px
```
*Sources: [puyo/puyo_spec.c:1-72]()*

---

## 3. Input Fixtures and Scripting

Puyo Puyo uses text-based input scripts (`*.input`) for automated smoke testing, menu navigation probes, and deterministic gameplay fuzzing.

### Fixture Overview
| Fixture File | Purpose | Key Actions | Sources |
|---|---|---|---|
| `puyo_menu_probe.input` | Validates title-to-menu navigation | Holds `START`, waits, presses `A` recursively to reach mode select | [puyo/puyo_menu_probe.input:1-18]() |
| `puyo_attract_visual.input` | Long-duration coverage & visual regression | Waits 12,000 frames, taking periodic snapshots | [puyo/puyo_attract_visual.input:1-23]() |
| `puyo_gameplay_fuzz.input` | Stage-1 deterministic input sequence | Pulses movement (`LEFT`, `RIGHT`, `DOWN`) and rotations (`A`, `B`, `C`) with frame delays | [puyo/puyo_gameplay_fuzz.input:1-210]() |

```mermaid
graph TD
    subgraph "Input Automation Pipeline"
        MenuProbe[""puyo_menu_probe.input""]
        Attract[""puyo_attract_visual.input""]
        Fuzz[""puyo_gameplay_fuzz.input""]
        Runner[""Genesis Runtime Runner""]
    end

    MenuProbe -->|"HOLD START / PRESS A"| Runner
    Attract -->|"WAIT / SCREENSHOT"| Runner
    Fuzz -->|"PRESS DIRECTION / BUTTON"| Runner

    style Runner fill:none,stroke:#000,stroke-width:2px
    style Fuzz fill:none,stroke:#000,stroke-width:2px
```
*Sources: [puyo/puyo_attract_visual.input:1-23](), [puyo/puyo_menu_probe.input:1-18](), [puyo/puyo_gameplay_fuzz.input:1-211]*

---

## 4. TCP Fuzzing Automation (`puyo_tcp_fuzz.ps1`)

The PowerShell script `puyo/puyo_tcp_fuzz.ps1` provides an external harness that communicates with the recompiled executable over the JSON-line TCP command server interface [puyo/puyo_tcp_fuzz.ps1:1-149]().

### Script Workflow
1. **Launch**: Starts `PuyoRecomp.exe` with `puyo.bin`, optionally forcing interpreter mode (`GENESIS_FORCE_INTERP`) [puyo/puyo_tcp_fuzz.ps1:78-90]().
2. **TCP Connection**: Connects to `127.0.0.1` on port `4378` (default) [puyo/puyo_tcp_fuzz.ps1:15-25]().
3. **Title Navigation**: Sends periodic start inputs (`0x80`) to advance past the title screen [puyo/puyo_tcp_fuzz.ps1:105-112]().
4. **Gameplay Iteration Loop**: Iterates through a corpus of input bitmasks (`0x04`, `0x08`, `0x40`, etc.) combined with variable hold and settle frames, periodically requesting screenshots and frame pings [puyo/puyo_tcp_fuzz.ps1:114-135]().
5. **Teardown**: Queries `audio_stats`, captures final frames, and issues a `quit` command [puyo/puyo_tcp_fuzz.ps1:137-145]().

```mermaid
graph TD
    subgraph "Code Entity Space: puyo_tcp_fuzz.ps1"
        Launcher[""Start-Process PuyoRecomp.exe""]
        Connect[""Connect-Puyo (TCP 4378)""]
        SendCommand[""Send-PuyoCommand (JSON-line)""]
        GetFrame[""Get-PuyoFrame""]
        SetInput[""Set-PuyoInput""]
        Screenshot[""Save-PuyoScreenshot""]
    end

    Launcher --> Connect
    Connect --> GetFrame
    GetFrame --> SendCommand
    SendCommand --> SetInput
    SetInput --> Screenshot

    style Launcher fill:none,stroke:#000,stroke-width:2px
    style SendCommand fill:none,stroke:#000,stroke-width:2px
```
*Sources: [puyo/puyo_tcp_fuzz.ps1:1-149]()*

---

# Page: Build, Test and Validation Infrastructure

# Build, Test and Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/GenesisBuildInfo.cmake](cmake/GenesisBuildInfo.cmake)
- [cmake/GenesisRecompNetplay.cmake](cmake/GenesisRecompNetplay.cmake)
- [cmake/GenesisRecompRunner.cmake](cmake/GenesisRecompRunner.cmake)
- [docs/RECOMP_NET.md](docs/RECOMP_NET.md)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/tools/test_build_info.py](tests/tools/test_build_info.py)

</details>



The purpose of this page is to provide a high-level overview of the build configuration modules, automated test suites, performance benchmarking mechanisms, and differential correctness validation workflows used across `segagenesisrecomp`. 

As a parent page, this document summarizes the subsystem interactions and directs developers to specialized child pages for detailed technical instructions.

```mermaid
graph TD
    subgraph "Infrastructure Architecture"
        A["CMake Configuration" --> B["GenesisRecompRunner.cmake"]
        A --> C["GenesisBuildInfo.cmake"]
        A --> D["GenesisRecompNetplay.cmake"]
        B --> E["Test Suites (tests/CMakeLists.txt)"]
        E --> F["Co-Simulation & Validation"]
        E --> G["Performance Gates"]
    end
```
Sources: [cmake/GenesisRecompRunner.cmake:1-160](), [tests/CMakeLists.txt:1-131](), [cmake/GenesisBuildInfo.cmake:1-67]()

---

## 6.1. CMake Build System and Vendored Dependencies

The build infrastructure relies on modular CMake scripts to orchestrate the static recompiler, native runtime targets, and external submodules. Central management of runner translation units is handled via `cmake/GenesisRecompRunner.cmake`, which exposes functions like `genesisrecomp_runner_sources()` and `genesisrecomp_runner_target()` [cmake/GenesisRecompRunner.cmake:7-10](). 

Build provenance and version metadata are managed via `cmake/GenesisBuildInfo.cmake`, which generates human-readable build headers (`genesis_build_info.h`) capturing Git commit hashes and dirty working tree status [cmake/GenesisBuildInfo.cmake:1-67](). Optional extensions such as netplay capabilities are conditionally compiled using `cmake/GenesisRecompNetplay.cmake` and the `recomp-net` submodule [cmake/GenesisRecompNetplay.cmake:22-25]().

```mermaid
graph LR
    subgraph "Build System Entities"
        H["GenesisRecompRunner.cmake"] -->|defines| I["genesisrecomp_runner_sources"]
        H -->|defines| J["genesisrecomp_runner_target"]
        K["GenesisBuildInfo.cmake"] -->|writes| L["genesis_build_info.h"]
        M["GenesisRecompNetplay.cmake"] -->|integrates| N["recomp_net"]
    end
```
Sources: [cmake/GenesisRecompRunner.cmake:7-10](), [cmake/GenesisBuildInfo.cmake:1-67](), [cmake/GenesisRecompNetplay.cmake:22-25]()

For details, see [CMake Build System and Vendored Dependencies](#6.1).

---

## 6.2. Test Suites

The test infrastructure is rooted in `tests/CMakeLists.txt` and provides frameworks for verifying decoder correctness, audio subsystem behavior (including `psg_span` and `audio_event_order`), local state persistence, and build info integrity [tests/CMakeLists.txt:1-131](). 

Tests are integrated with CTest, allowing developers to execute unit harnesses using standard CMake test commands. Specialized test scripts, such as `tests/tools/test_build_info.py`, validate build identity preservation under clean, dirty, and detached Git states [tests/tools/test_build_info.py:1-57]().

```mermaid
graph TD
    subgraph "Test Harness Organization"
        O["tests/CMakeLists.txt"] --> P["psg_span_test"]
        O --> Q["audio_event_order_test"]
        O --> R["local_states_test"]
        O --> S["test_build_info.py"]
    end
```
Sources: [tests/CMakeLists.txt:34-127](), [tests/tools/test_build_info.py:1-57]()

For details, see [Test Suites](#6.2).

---

## 6.3. Performance Measurement and Optimization Burndown

Performance validation infrastructure ensures that static recompilation targets execute within strict timing budgets relative to hardware. This includes the `paired_benchmark_gate` test registered in `tests/CMakeLists.txt` [tests/CMakeLists.txt:116-117](), which measures execution contracts and detects regressions across engine revisions. Optimization backlogs and performance reports are maintained to track scalar vs. batched VDP rendering performance.

```mermaid
graph TD
    subgraph "Performance Verification"
        T["tests/CMakeLists.txt"] -->|registers| U["paired_benchmark_gate"]
        U -->|executes| V["test_paired_benchmark.py"]
    end
```
Sources: [tests/CMakeLists.txt:116-117]()

For details, see [Performance Measurement and Optimization Burndown](#6.3).

---

## 6.4. Co-simulation and Coverage Validation

To ensure clean-room correctness of recompiled M68K instructions and peripheral execution, the engine incorporates differential co-simulation harnesses (`GENESIS_BUILD_COSIM`) and boot smoke test gates. These frameworks compare recompiled execution states against reference interpreters to isolate divergence bugs and track instruction coverage.

```mermaid
graph TD
    subgraph "Validation Pipeline"
        W["Recompiled Code"] --> X["GENESIS_BUILD_COSIM"]
        Y["Reference Interpreter"] --> X
        X --> Z["Divergence Reports"]
    end
```
Sources: [tests/CMakeLists.txt:8-10]()

For details, see [Co-simulation and Coverage Validation](#6.4).

---

## 6.5. Release Packaging

Release pipelines automate the packaging of standalone ports and bundles. Using release scripts (such as `package_release.py`), the infrastructure verifies allowlists, manages RELEASING documentation flows, handles asset staging, and packages build artifacts for distribution.

```mermaid
graph TD
    subgraph "Release Workflow"
        AA["RELEASING.md Flow"] --> AB["package_release.py"]
        AB --> AC["Allowlist Verification"]
        AC --> AD["Asset Packaging"]
    end
```
Sources: [.gitmodules:1-15]()

For details, see [Release Packaging](#6.5).

---

# Page: CMake Build System and Vendored Dependencies

# CMake Build System and Vendored Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/GenesisBuildInfo.cmake](cmake/GenesisBuildInfo.cmake)
- [cmake/GenesisRecompNetplay.cmake](cmake/GenesisRecompNetplay.cmake)
- [cmake/GenesisRecompRunner.cmake](cmake/GenesisRecompRunner.cmake)
- [docs/RECOMP_NET.md](docs/RECOMP_NET.md)
- [runner/external/clowncommon/LICENCE.txt](runner/external/clowncommon/LICENCE.txt)
- [runner/external/clowncommon/VENDORED.txt](runner/external/clowncommon/VENDORED.txt)
- [runner/external/clowncommon/clowncommon.h](runner/external/clowncommon/clowncommon.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/tools/test_build_info.py](tests/tools/test_build_info.py)

</details>



## Purpose and Scope
This section covers the CMake build orchestration and dependency management for `segagenesisrecomp`. The engine relies on a modular CMake architecture that separates core runtime compilation, build-time provenance tracking, optional netplay transport layers, and external submodules or vendored libraries. The build infrastructure ensures consistent compilation options across platforms, enforces stack-protection and security policies required by cooperative fiber execution, and manages third-party DSP and CPU emulation cores.

Sources: [cmake/GenesisRecompRunner.cmake:1-28](), [cmake/GenesisRecompNetplay.cmake:1-24]()

---

## Core Runner Configuration Module (`GenesisRecompRunner.cmake`)

The engine provides `cmake/GenesisRecompRunner.cmake` as the primary integration contract for game executables [cmake/GenesisRecompRunner.cmake:1-12]. It defines two core macro functions:
1. `genesisrecomp_runner_sources(<out-var> [TRACE <bool>] [REVERSE_DEBUG <bool>])`: Assembles the exact list of runner translation units, including core subsystems, VDP rendering, audio backlogs, recompiler support files, and conditional debugging utilities [cmake/GenesisRecompRunner.cmake:99-121].
2. `genesisrecomp_runner_target(<target>)`: Applies link libraries, compilation definitions (`GENESIS_FM_BLOCK_SAMPLES`, `GENESIS_FAST_RB_DIGEST`, `GENESIS_BATCHED_PLANES`), and platform-specific security flags to the target [cmake/GenesisRecompRunner.cmake:124-160].

To support cooperative game fibers managed by `minicoro`, the module strips hardware shadow stack protections that would otherwise trigger segmentation faults during stack pointer manipulation:
* On MSVC, it passes `/CETCOMPAT:NO` via `target_link_options()` [cmake/GenesisRecompRunner.cmake:140-141].
* On Linux (x86_64) with GCC/Clang, it disables control flow protection using `-fcf-protection=none` [cmake/GenesisRecompRunner.cmake:142-148].

```mermaid
graph TD
    subgraph "CMakeSpace"
        CMakeLists["Game CMakeLists.txt"]
        RunnerModule["GenesisRecompRunner.cmake"]
        NetplayModule["GenesisRecompNetplay.cmake"]
        BuildInfoModule["GenesisBuildInfo.cmake"]
    end

    subgraph "TargetSpace"
        GameTarget["GameExecutableTarget"]
    end

    CMakeLists -->|"include()"| RunnerModule
    CMakeLists -->|"genesisrecomp_runner_sources()"| GameTarget
    CMakeLists -->|"genesisrecomp_runner_target()"| GameTarget
    CMakeLists -->|"genesisrecomp_enable_netplay()"| NetplayModule
    RunnerModule -->|"_genesisrecomp_build_info()"| BuildInfoModule
```
*Sources: [cmake/GenesisRecompRunner.cmake:1-160](), [cmake/GenesisRecompNetplay.cmake:1-25]()*

---

## Build Identity and Versioning (`GenesisBuildInfo.cmake`)

Build reproducibility and version auditing are handled by `cmake/GenesisBuildInfo.cmake` [cmake/GenesisBuildInfo.cmake:1-12]. Executed in CMake script mode during configuration and prior to compilation targets, this module queries Git to extract short commit hashes and dirtiness flags for both the engine checkout and the specific game repository [cmake/GenesisBuildInfo.cmake:19-48].

The script writes `genesis_build_info.h`, defining:
* `GENESIS_BUILD_ENGINE_GIT`
* `GENESIS_BUILD_GAME_GIT`
* `GENESIS_BUILD_GAME_VERSION` [cmake/GenesisBuildInfo.cmake:54-59]

To avoid unnecessary recompilation cascades, the file is only overwritten if its generated contents differ from the existing header on disk [cmake/GenesisBuildInfo.cmake:61-67]. Test coverage for dirty states, unreadable submodules, and fallback behavior is implemented in `tests/tools/test_build_info.py` [tests/tools/test_build_info.py:1-58].

Sources: [cmake/GenesisBuildInfo.cmake:1-67](), [tests/tools/test_build_info.py:1-57]()

---

## Optional Netplay Integration (`GenesisRecompNetplay.cmake`)

Network play is fully opt-in and handled by `cmake/GenesisRecompNetplay.cmake` [cmake/GenesisRecompNetplay.cmake:1-25]. Game targets declare netplay support by invoking `genesisrecomp_enable_netplay(<target>)` [cmake/GenesisRecompNetplay.cmake:25-28].

```mermaid
graph TD
    subgraph "NetplayIntegration"
        EnableCall["genesisrecomp_enable_netplay"]
        CheckSubmodule{"recomp-net submodule exists?"}
        AddSubdir["add_subdirectory(recomp-net)"]
        LinkLibs["target_link_libraries(recomp_net)"]
        DefineFlags["target_compile_definitions(GENESIS_HAS_RECOMP_NET)"]
    end

    EnableCall --> CheckSubmodule
    CheckSubmodule -->|No| FatalError["message(FATAL_ERROR)"]
    CheckSubmodule -->|Yes| AddSubdir
    AddSubdir --> LinkLibs
    LinkLibs --> DefineFlags
```
*Sources: [cmake/GenesisRecompNetplay.cmake:25-120](), [docs/RECOMP_NET.md:1-11]*

The helper verifies the presence of the `external/recomp-net` submodule [cmake/GenesisRecompNetplay.cmake:44-53], configures rollback state storage via `external/rbengine` [cmake/GenesisRecompNetplay.cmake:66-76], and links necessary translation units from `runner/netplay/` (`genesis_netplay.c`, `genesis_netplay_rb.c`, `genesis_netplay_identity.c`) [cmake/GenesisRecompNetplay.cmake:78-84]. It also binds the shared lobby backend if available (`recomp_target_launcher_netplay`) [cmake/GenesisRecompNetplay.cmake:89-102].

Sources: [cmake/GenesisRecompNetplay.cmake:1-120](), [docs/RECOMP_NET.md:1-48]()

---

## Submodules and External Dependencies

The project relies on external Git submodules and vendored libraries located under `external/` and `runner/external/` [.gitmodules:1-16]. These components provide specialized recompiler cores, audio synthesis, network layers, and data structures.

| Dependency Path | Role / Purpose | Integration Method |
|----------------|----------------|---------------------|
| `external/m68k-recomp-core` | Static Motorola 68000 recompiler core | Submodule / C interface |
| `external/z80-recomp-core` | Static Z80 recompiler core | Submodule / C interface |
| `external/recomp-net` | Delay-synchronized netplay stack and transport | `GenesisRecompNetplay.cmake` |
| `external/rbengine` | Rollback tick-keyed snapshot ring and state diffing | `add_subdirectory()` |
| `runner/external/ymfm` | FM synthesis engine (YM2612 emulation) | Direct source compilation in `GenesisRecompRunner.cmake` [cmake/GenesisRecompRunner.cmake:69-72] |
| `runner/external/superzazu` | Z80 interpreter/emulation fallback | `external/superzazu/z80.c` [cmake/GenesisRecompRunner.cmake:82] |
| `runner/external/clowncommon` | C integer types, macros, and utility wrappers | Vendored header inclusion [runner/external/clowncommon/clowncommon.h:1-130] |

Sources: [.gitmodules:1-15](), [cmake/GenesisRecompRunner.cmake:39-46, 67-83](), [runner/external/clowncommon/clowncommon.h:1-130]()

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GenesisBuildInfo.cmake](cmake/GenesisBuildInfo.cmake)
- [cmake/GenesisRecompRunner.cmake](cmake/GenesisRecompRunner.cmake)
- [scratch/perf_reports/diag_calibration_sonic1_native_6000_cpu11.txt](scratch/perf_reports/diag_calibration_sonic1_native_6000_cpu11.txt)
- [scratch/perf_reports/diag_calibration_sonic1_native_6000_cpu15.txt](scratch/perf_reports/diag_calibration_sonic1_native_6000_cpu15.txt)
- [scratch/perf_reports/diag_sonic1_exe_sha256_and_builds.txt](scratch/perf_reports/diag_sonic1_exe_sha256_and_builds.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/regression/sonic1_benchmark_gameplay.input](tests/regression/sonic1_benchmark_gameplay.input)
- [tests/runtime/README.md](tests/runtime/README.md)
- [tests/runtime/run_sonic1_cross_state.py](tests/runtime/run_sonic1_cross_state.py)
- [tests/runtime/sdl_texture_rect_test.c](tests/runtime/sdl_texture_rect_test.c)
- [tests/tools/gen_code_addrs.py](tests/tools/gen_code_addrs.py)
- [tests/tools/heuristic_coverage.py](tests/tools/heuristic_coverage.py)
- [tests/tools/test_build_info.py](tests/tools/test_build_info.py)

</details>



### Purpose and Scope
This section details the organization, implementation, and execution mechanics of the test suites within `segagenesisrecomp`. The testing infrastructure is partitioned into framework-level CTest harnesses, audio/video unit test models, runtime compatibility verification scripts, tooling heuristic verifications, and performance regression gates. All framework tests are anchored by `tests/CMakeLists.txt` [tests/CMakeLists.txt:1-25]() and executed via standard CMake/CTest integration.

---

## 1. Test Organization and Execution Framework

The test framework is structured as a subordinate testing directory (`tests/`) included by downstream game repositories or configured independently [tests/CMakeLists.txt:16-23](). It enables CTest and registers both compiled C/C++ executables and Python-driven validation scripts.

```mermaid
graph TD
    subgraph "CTest Framework Space"
    A["ctest"] --> B["tests/CMakeLists.txt"]
    end
    subgraph "Compiled Test Executables"
    B --> C["psg_span_test"]
    B --> D["audio_event_order_test"]
    B --> E["fm_block_test"]
    B --> F["local_states_test"]
    B --> G["frame_pacer_test"]
    B --> H["audio_drc_test"]
    end
    subgraph "Python Validation Gates"
    B --> I["paired_benchmark_gate"]
    B --> J["segacd_owned_extract"]
    B --> K["test_build_info.py"]
    end
    
    Sources: tests/CMakeLists.txt:1-131
```

Sources: `tests/CMakeLists.txt:1-131`

---

## 2. Harness and Unit Test Suites

The core audio and runtime subsystems feature isolated harness targets to verify register behavior, audio mixing accuracy, and emulation fidelity against reference models.

### Audio and Synthesis Tests
- **PSG Span Tests**: `psg_span_test` compiles the SN76489 scalar wrapper (`runner/audio/sn76489.c`) under `GENESIS_PSG_SILENT_SPANS=1` to test silent span handling and state serialization [tests/CMakeLists.txt:27-37]().
- **Audio Event Ordering**: `audio_event_order_test` validates event queue sequencing across tick boundaries (`runner/audio/event_queue.c`) [tests/CMakeLists.txt:39-42]().
- **FM Block Tests**: `fm_block_test` links the `ymfm`-backed YM2612 implementation (`runner/audio/ym2612_ymfm.cpp`) alongside opn, ssg, adpcm, and pcm modules to verify register batching and state preservation (`GENESIS_FM_BLOCK_SAMPLES=1`) [tests/CMakeLists.txt:43-61]().

### Runtime State and Pacing Tests
- **Local States**: `local_states_test` exercises state serialization (`runner/local_states.c`) and overlay rendering (`runner/overlay_draw.c`) utilizing `retcomm_rbengine` [tests/CMakeLists.txt:87-94]().
- **Frame Pacer & DRC**: `frame_pacer_test` and `audio_drc_test` validate frame timing synchronization and dynamic range compression logic under non-debug compiler configurations [tests/CMakeLists.txt:95-112]().

```mermaid
graph TD
    subgraph "Unit Test Models"
    L1["tests/CMakeLists.txt"] --> M1["psg_scalar_test_model"]
    L1 --> M2["fm_scalar_test_model"]
    end
    subgraph "Test Executables"
    M1 --> E1["psg_span_test"]
    M2 --> E2["fm_block_test"]
    L1 --> E3["audio_event_order_test"]
    L1 --> E4["local_states_test"]
    L1 --> E5["frame_pacer_test"]
    L1 --> E6["audio_drc_test"]
    end
    
    Sources: tests/CMakeLists.txt:27-112
```

Sources: `tests/CMakeLists.txt:27-112`

---

## 3. Runtime State & Compatibility Regression Suites

Cross-state matrix validation and rendering accuracy tests ensure binary stability across modifications.

### Sonic 1 Cross-State Compatibility Matrix
`tests/runtime/run_sonic1_cross_state.py` executes multi-generation save and load compatibility matrices [tests/runtime/run_sonic1_cross_state.py:1-45](). It copies binaries, creates isolated configurations (`settings.ini`), runs scripted game sessions via `--input-script`, and parses stdout logs for error markers (such as `dispatch miss`, `jsr stack mismatch`, or `game fiber stack runaway`) [tests/runtime/run_sonic1_cross_state.py:25-138]().

### SDL Texture Rectangle Validation
`tests/runtime/sdl_texture_rect_test.c` verifies SDL rendering paths, source cropping rectangles, and pixel scaling fidelity across multiple backends and scale qualities (`SDL_HINT_RENDER_SCALE_QUALITY`) [tests/runtime/sdl_texture_rect_test.c:100-187]().

```mermaid
graph TD
    subgraph "Runtime Regression Architecture"
    S1["run_sonic1_cross_state.py"] --> E["SonicTheHedgehogRecomp.exe"]
    E --> SCR["--input-script"]
    E --> LOG["logs/ and saves/"]
    LOG --> VAL["Marker Validation & FNV Hash"]
    SDL["sdl_texture_rect_test.c"] --> WIN["SDL_CreateWindow"]
    WIN --> REN["SDL_CreateRenderer"]
    REN --> TEX["SDL_CreateTexture"]
    TEX --> PIX["SDL_RenderReadPixels"]
    end
    
    Sources: tests/runtime/run_sonic1_cross_state.py:1-138, tests/runtime/sdl_texture_rect_test.c:100-187
```

Sources: `tests/runtime/run_sonic1_cross_state.py:1-138`, `tests/runtime/sdl_texture_rect_test.c:100-187`

---

## 4. Tooling and Heuristic Validation Suites

Static analysis scripts and build evidence generators are tested via automated tool targets.

- **Build Info Evidence Test**: `tests/tools/test_build_info.py` validates `cmake/GenesisBuildInfo.cmake` behavior across clean, dirty (staged/unstaged), reverted, and unavailable or pinned submodule alias conditions [tests/tools/test_build_info.py:1-53]().
- **Heuristic Function Coverage**: `tests/tools/heuristic_coverage.py` compares pure heuristic function discovery against disassembly ground truth (`.lst` files), calculating false positives (`H \ T_code`) and missed entries (`T_func \ H`) [tests/tools/heuristic_coverage.py:1-139]().
- **Code Address Oracle**: `tests/tools/gen_code_addrs.py` parses assembly listing files to extract instruction-start addresses, gating recompiler boundary splits against data structures [tests/tools/gen_code_addrs.py:1-51]().

Sources: `tests/tools/test_build_info.py:1-58`, `tests/tools/heuristic_coverage.py:1-143`, `tests/tools/gen_code_addrs.py:1-55`

---

## 5. Benchmark and Performance Regression Gates

Performance regressions are caught using paired benchmark evaluation scripts and fixed gameplay workloads.

- **Paired Benchmark Gate**: `tests/runtime/test_paired_benchmark.py` runs comparative performance tests between candidate and baseline binaries, enforcing strict variance limits (`pair_spread_pct_points`) [tests/CMakeLists.txt:115-117](), [scratch/perf_reports/diag_calibration_sonic1_native_6000_cpu11.txt:1-18]().
- **Gameplay Workloads**: `tests/regression/sonic1_benchmark_gameplay.input` defines a deterministic 6,000-frame workload entering Green Hill Zone with timed jumps and movement inputs to stress emulation performance [tests/regression/sonic1_benchmark_gameplay.input:1-74]().

Sources: `tests/CMakeLists.txt:115-117`, `tests/regression/sonic1_benchmark_gameplay.input:1-75`, `scratch/perf_reports/diag_calibration_sonic1_native_6000_cpu11.txt:1-18`

---

# Page: Performance Measurement and Optimization Burndown

# Performance Measurement and Optimization Burndown

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ENGINE_OPTIMIZATION_BURNDOWN.md](docs/ENGINE_OPTIMIZATION_BURNDOWN.md)
- [docs/ENGINE_VDP_BATCHING.md](docs/ENGINE_VDP_BATCHING.md)
- [docs/NATIVE_CATALOG_COMPACTION.md](docs/NATIVE_CATALOG_COMPACTION.md)
- [docs/NATIVE_OPTIMIZATION_BURNDOWN.md](docs/NATIVE_OPTIMIZATION_BURNDOWN.md)
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- [docs/TITLE_OPTIMIZATION_BACKLOG.md](docs/TITLE_OPTIMIZATION_BACKLOG.md)
- [docs/engine-optimization-results.json](docs/engine-optimization-results.json)
- [docs/native-optimization-opportunities.json](docs/native-optimization-opportunities.json)
- [runner/cd/machine.h](runner/cd/machine.h)
- [runner/cd/sonic_cd_widescreen.c](runner/cd/sonic_cd_widescreen.c)
- [runner/cd/standalone_program.c](runner/cd/standalone_program.c)
- [tests/runtime/run_legacy_state_failure.py](tests/runtime/run_legacy_state_failure.py)
- [tests/runtime/run_vdp_render_diff.py](tests/runtime/run_vdp_render_diff.py)
- [tests/runtime/vdp_render_diff_test.c](tests/runtime/vdp_render_diff_test.c)
- [tests/runtime/vdp_sprite_limit_test.c](tests/runtime/vdp_sprite_limit_test.c)
- [tests/segacd/native_catalog_compact_test.py](tests/segacd/native_catalog_compact_test.py)
- [tools/attribute_cpu_samples.py](tools/attribute_cpu_samples.py)
- [tools/native_catalog_compact.py](tools/native_catalog_compact.py)
- [tools/paired_benchmark.py](tools/paired_benchmark.py)
- [tools/segacd/native_catalog_build.py](tools/segacd/native_catalog_build.py)
- [tools/segacd/test_native_catalog_build.py](tools/segacd/test_native_catalog_build.py)

</details>



## Purpose and Scope
This page details the performance measurement methodology, differential regression harnesses, optimization tracking backlogs, and binary compaction tooling utilized across the `segagenesisrecomp` codebase. It covers the controlled benchmarking contracts enforced by `tools/paired_benchmark.py` [tools/paired_benchmark.py:1-6](), the differential VDP rendering validation harness implemented in `tests/runtime/run_vdp_render_diff.py` [tests/runtime/run_vdp_render_diff.py:1-6](), the engine versus title optimization burn-down trackers (`docs/ENGINE_OPTIMIZATION_BURNDOWN.md` [docs/ENGINE_OPTIMIZATION_BURNDOWN.md:1-12]()), and guarded native catalog compaction (`docs/NATIVE_CATALOG_COMPACTION.md` [docs/NATIVE_CATALOG_COMPACTION.md:1-15]()).

Sources: `tools/paired_benchmark.py`, `tests/runtime/run_vdp_render_diff.py`, `docs/ENGINE_OPTIMIZATION_BURNDOWN.md`, `docs/NATIVE_CATALOG_COMPACTION.md`

---

## 1. Paired Benchmark Measurement Contract
Performance evaluation requires isolating architectural changes from thermal, scheduling, and time-order bias. The measurement contract is specified in `docs/PERFORMANCE.md` [docs/PERFORMANCE.md:8-40]() and automated via `tools/paired_benchmark.py` [tools/paired_benchmark.py:1-6](). 

### Execution Protocol
- **Build Configuration**: Uses Release binaries compiled with BelowNormal priority and controlled concurrency (`docs/PERFORMANCE.md` [docs/PERFORMANCE.md:10-11]()).
- **Workload Modes**: `tools/paired_benchmark.py` invokes consumers with `--measure-runtime N --runtime-uncapped` to maintain audio synthesis, bus logic, VDP pushing, and state rollback while removing VSync pacing. In contrast, core benchmarking (`--benchmark N ROM`) strips out presentation and audio device delivery to measure raw core execution overhead [docs/PERFORMANCE.md:12-19]().
- **Affinity and Pinning**: `set_process_affinity()` binds target subprocesses to a single fixed logical CPU, and `set_process_priority()` raises scheduling priority classes (`tools/paired_benchmark.py` [tools/paired_benchmark.py:25-96]()).
- **A/B Balancing and Variance Gate**: Runs alternate between B/A and A/B execution orders to eliminate time-order bias. Paired deltas exceeding a 3 percentage-point spread or failing identical-binary A/A noise controls are automatically rejected [docs/PERFORMANCE.md:20-31]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Measurement Policy & Host Environment"]
        A["Paired Benchmark Contract"] --> B["Affinity & Priority Assignment"]
        B --> C["Order-Balanced A/B Execution Pairs"]
    end

    subgraph Code_Entity_Space ["Code Entity Implementation"]
        C --> D["tools/paired_benchmark.py:run_once"]
        D --> E["tools/paired_benchmark.py:set_process_affinity"]
        D --> F["tools/paired_benchmark.py:set_process_priority"]
        D --> G["tools/paired_benchmark.py:parse_benchmark"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Bridging benchmark measurement contracts to `tools/paired_benchmark.py` routines.*

Sources: `docs/PERFORMANCE.md`, `tools/paired_benchmark.py`

---

## 2. VDP Render Differential Harness
To verify performance optimizations in `runner/video/genesis_vdp.c` without visual regression, the test suite provides a differential VDP render harness [tests/runtime/run_vdp_render_diff.py:1-6](). 

### Harness Architecture
The Python driver `tests/runtime/run_vdp_render_diff.py` fetches a baseline Git revision of `genesis_vdp.c`, compiles both baseline and candidate source files into independent object files (`genesis_vdp_head.o` and `genesis_vdp_cand.o`) using symbol-prefixing preprocessor definitions (`-Dgvdp_...=head_gvdp_...` and `-Dgvdp_...=cand_gvdp_...`), and links them against `tests/runtime/vdp_render_diff_test.c` [tests/runtime/run_vdp_render_diff.py:56-97]().

The test binary initializes randomized VDP register states, VRAM, CRAM, and VSRAM, executing scanline rendering, sprite evaluation, line capture (`gvdp_capture_scanline`), and deferred row composition (`gvdp_compose_captured`) side-by-side [tests/runtime/vdp_render_diff_test.c:38-167](). Any pixel divergence, buffer overflow, or device state mutation mismatch terminates with an error.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Differential VDP Validation"]
        H["Baseline Git Revision genesis_vdp.c"] --> J["Pre-processor Symbol Renaming"]
        I["Candidate genesis_vdp.c"] --> J
        J --> K["Object Linkage & Execution"]
    end

    subgraph Code_Entity_Space ["Harness Code Entities"]
        J --> L["tests/runtime/run_vdp_render_diff.py:defs"]
        K --> M["tests/runtime/vdp_render_diff_test.c:compare_case"]
        M --> N["runner/video/genesis_vdp.c:gvdp_render_scanline"]
        M --> O["runner/video/genesis_vdp.c:gvdp_capture_scanline"]
    end

    style H fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Differential compilation and verification workflow via `run_vdp_render_diff.py` and `vdp_render_diff_test.c`.*

Sources: `tests/runtime/run_vdp_render_diff.py`, `tests/runtime/vdp_render_diff_test.c`, `runner/video/genesis_vdp.c`

---

## 3. Engine vs. Title Optimization Backlogs
Optimization campaigns are bifurcated into reusable engine-level work and game-specific title work to maintain strict separation of concerns (`docs/ENGINE_OPTIMIZATION_BURNDOWN.md` [docs/ENGINE_OPTIMIZATION_BURNDOWN.md:7-12]()).

### Engine Optimization Candidates (`beads-2wy8.1`)
Engine items target execution, memory, device buses, state handling, and render subsystems across all consumers. Tracked items in `docs/engine-optimization-results.json` include:
- **E01 (Native CD Execution Regions)**: Evaluated and rejected; localized fault-scope layouts passed correctness gates but increased instruction counts and CPU overhead [docs/engine-optimization-results.json:9-20]().
- **E02 (Code Identity and Invalidation)**: Implemented via generic catalog compaction, reducing Main and Sub descriptor counts while preserving execution behavior [docs/engine-optimization-results.json:21-34]().
- **E03 (Owned Memory Access)**: Implemented and game-qualified for guarded code spans in `runner/video/genesis_bus.c` and `runner/cd/segacd.c` [docs/engine-optimization-results.json:35-47]().
- **E07 (Event-Driven Waits and Scheduling)**: Implemented in `runner/cd/machine.c`, deriving scanline deadlines once per changed actual line counter [docs/engine-optimization-results.json:82-91]().

Sources: `docs/ENGINE_OPTIMIZATION_BURNDOWN.md`, `docs/TITLE_OPTIMIZATION_BACKLOG.md`, `docs/engine-optimization-results.json`

---

## 4. Native Catalog Compaction and Memory Footprint
Generated native M68K step modules for Sega CD consumers result in extremely large translation units. `tools/native_catalog_compact.py` provides semantic compaction without altering the underlying `M68kStepModule` ABI [tools/native_catalog_compact.py:1-13]().

### Compaction Pipeline
1. **Catalog Parsing**: Reads ordered group, directory, and prefix definitions from catalog lists [tools/native_catalog_compact.py:107-124]().
2. **Operation Hashing**: Scans per-part C source files for exported operation functions (`prefix_at_PC`), digests their function body strings, and maps duplicate function bodies to a single canonical symbol [tools/native_catalog_compact.py:127-138]().
3. **Module Regeneration**: Outputs compacted metadata referencing the original uncompacted operation objects, reducing executable binary footprint substantially (e.g., Sonic CD Windows executable size reduced by 23.13%) [docs/NATIVE_CATALOG_COMPACTION.md:1-30]().

Sources: `tools/native_catalog_compact.py`, `tools/segacd/native_catalog_build.py`, `docs/NATIVE_CATALOG_COMPACTION.md`

---

# Page: Co-simulation and Coverage Validation

# Co-simulation and Coverage Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [COSIM.md](COSIM.md)
- [COVERAGE.md](COVERAGE.md)
- [PRINCIPLES.md](PRINCIPLES.md)
- [docs/archive/PUYO_HANDOFF-2026-07.md](docs/archive/PUYO_HANDOFF-2026-07.md)
- [docs/archive/README.md](docs/archive/README.md)
- [docs/archive/RKA_HANDOFF-2026-07.md](docs/archive/RKA_HANDOFF-2026-07.md)
- [docs/archive/RKA_ORACLE_PARITY_PLAN-2026-06.md](docs/archive/RKA_ORACLE_PARITY_PLAN-2026-06.md)
- [runner/audio/ym2612_ymfm.cpp](runner/audio/ym2612_ymfm.cpp)
- [runner/cosim.c](runner/cosim.c)
- [runner/cosim.h](runner/cosim.h)
- [runner/cosim_cycles.c](runner/cosim_cycles.c)
- [runner/cosim_state.c](runner/cosim_state.c)
- [runner/cosim_visible.c](runner/cosim_visible.c)
- [sonicthehedgehog/boot_smoke_baseline.json](sonicthehedgehog/boot_smoke_baseline.json)
- [tools/audit_runner_purity.py](tools/audit_runner_purity.py)
- [tools/boot_smoke.py](tools/boot_smoke.py)
- [tools/divergence_report.py](tools/divergence_report.py)
- [tools/genesis_cosim.py](tools/genesis_cosim.py)

</details>



This page documents the differential co-simulation infrastructure, divergence profiling tools, coverage tracking policies, and boot smoke validation gates used in `segagenesisrecomp`. These mechanisms form the rigorous verification pipeline that guarantees semantic equivalence between recompiled binaries, clean-room reference interpreters, and reference hardware behaviors.

---

## 1. Differential Co-Simulation Architecture (`GENESIS_COSIM`)

Differential co-simulation in `segagenesisrecomp` is compiled exclusively under the `#ifdef GENESIS_COSIM` preprocessor flag into dev-only targets (such as `_cosim` and `_oracle_cosim`) [COSIM.md:1-17](). Shipping native releases link none of this instrumentation, ensuring zero overhead or behavior alteration in production builds.

The co-simulation engine coordinates two deterministic execution instances via a local TCP lockstep protocol [runner/cosim.c:1-12]() [COSIM.md:13-16](). The primary components consist of a background TCP command server thread running concurrently with the main game thread (or game fiber), enforcing single-writer synchronization discipline [runner/cosim.c:1-12(), runner/cosim.c:86-99]().

```mermaid
graph TD
    subgraph "Coordinator Process"
        A[tools/genesis_cosim.py] -->|TCP Command| B[runner/cosim.c TCP Server]
    end
    subgraph "Instance Process"
        B -->|Controls Budget| C[runner/cosim.c do_checkpoint]
        C -->|Hashes State| D[runner/cosim_state.c cosim_state_hash]
        C -->|Parks Guest Thread| E[Main Thread / Game Fiber]
        F[GEN_COSIM_TICK] -->|Advances Axis| G[g_cosim_cycle]
        G -->|Crosses Threshold| C
    end
```
**Figure 1**: Co-simulation control and checkpoint execution flow.

### Clocks and Alignment Axes
Co-simulation supports two distinct checkpoint alignment clocks governed by `CosimClock` [runner/cosim.c:69-79]():
1. **`COSIM_CLK_FRAME`**: Keyed on `g_machine.master_cycle` (VDP raster position, advanced by the scanline loop rather than CPU execution) [runner/cosim.c:57-63]() [COSIM.md:38-41](). Because this clock is independent of CPU execution paths, it provides an invariant ruler across different execution backends [COSIM.md:38-41]().
2. **`COSIM_CLK_INSN`**: Keyed on a monotonic per-instruction cycle cost axis (`g_cosim_cycle`) updated via `GEN_COSIM_TICK` [runner/cosim.c:64-67]() [COSIM.md:41-45](). This mode is exact for same-backend determinism verification and intra-frame analysis [runner/cosim.c:64-67]() [COSIM.md:41-45]().

Sources: [runner/cosim.c:1-135](), [runner/cosim.h:1-120](), [COSIM.md:1-60]()

---

## 2. Full-State and Visible Hash Subsystems

To localize divergence without transferring entire memory dumps over the wire on every instruction, instances compute structural cryptographic and FNV-1a hashes partitioned by guest subsystem [runner/cosim.h:1-79]().

### Subsystem Hash Structure (`CosimSubHashes`)
The `CosimSubHashes` structure encapsulates 10 independent architectural zones [runner/cosim.h:54-66]() [runner/cosim_state.c:60-152]():
- `cpu68k`: Data registers (`D[8]`), address registers (`A[8]`), status register (`SR`), and user stack pointer (`USP`). Program counter (`PC`) is excluded due to block-granular currency variations [runner/cosim.h:55]().
- `timing`: Audio cycle counter, interrupt stamp base, VBL interrupt latch, master cycle, and Z80 debt [runner/cosim.h:56-57]().
- `ram`: 64 KB 68K working RAM (`g_ram`) [runner/cosim.h:58]() [runner/cosim_state.c:82-84]().
- `z80`: Superzazu Z80 register file, flags, and interrupt modes [runner/cosim.h:59]() [runner/cosim_state.c:86-114]().
- `z80ram`: 8 KB dedicated Z80 sound RAM (`g_machine.bus.z80_ram`) [runner/cosim.h:60]() [runner/cosim_state.c:116-118]().
- `handshake`: Bus request/reset latches, pad states, I/O control ports, and SRAM overlay geometry [runner/cosim.h:61]() [runner/cosim_state.c:120-145]().
- `vdp`: VRAM, CRAM, VSRAM, registers, and display controller state [runner/cosim.h:62]() [runner/cosim_state.c:147-152]().
- `fm`: ymfm YM2612 synthesizer internal state [runner/cosim.h:63]().
- `psg`: SN76489 Programmable Sound Generator internal counters and LFSR state [runner/cosim.h:64]().
- `evq`: Pending timestamped audio write event stream [runner/cosim.h:65]().

```mermaid
graph TD
    subgraph "cosim_state.c"
        A[cosim_state_hash] --> B[hash_cpu68k]
        A --> C[hash_timing]
        A --> D[hash_ram]
        A --> E[hash_z80]
        A --> F[hash_z80ram]
        A --> G[hash_handshake]
        A --> H[hash_vdp]
        A --> I[ym2612_cosim_hash]
        A --> J[psg_cosim_hash]
        A --> K[audio_event_cosim_hash]
    end
```
**Figure 2**: Subsystem hashing breakdown for full-state verification.

### Fault Injection
Gate-3 validation requires testing divergence detection by mutating state mid-execution [tools/genesis_cosim.py:18-19]() [COSIM.md:75](). The runtime provides explicit injection hooks (`cosim_inject_ram` and `cosim_inject_reg`) which apply pending XOR mutations to live architectural state immediately prior to the next checkpoint hash calculation [runner/cosim_state.c:30-56]() [runner/cosim.h:81-84]().

Sources: [runner/cosim.h:1-120](), [runner/cosim_state.c:1-152](), [runner/cosim_visible.c:1-139]()

---

## 3. Divergence Profiling and The Decision Procedure

The co-simulation coordinator (`tools/genesis_cosim.py`) and holistic profiler (`tools/divergence_report.py`) automate lockstep advancement and divergence reporting [tools/divergence_report.py:1-32]() [tools/genesis_cosim.py:1-24]().

### Validation Gates
Before trusting performance or functional metrics, test runners execute three strict validation gates [tools/divergence_report.py:9-13]() [tools/genesis_cosim.py:15-20]():
- **Gate 1**: Recomp-vs-recomp determinism (`--a recomp --b recomp`) must yield zero divergence across instructions.
- **Gate 2**: Interp-vs-interp determinism (`--a interp --b interp`) must yield zero divergence.
- **Gate 3**: Injected fault validation (`--inject-at K`) forces a state mutation at checkpoint `K`, verifying that the coordinator halts immediately and correctly attributes the split to `cpu68k` or `ram`.

### Must-Match vs. Volatile Surface Categories
When evaluating runner correctness or cross-backend parity, metrics are separated into strict categories to filter out non-functional noise (such as RNG or H/V counter scratchpad variations in WRAM) [tools/divergence_report.py:39-62]().

| Category | Subsystems / Surfaces | Description |
|---|---|---|
| **MUST-MATCH** | `vdp`, `z80ram`, `evq` | Deterministic guest-visible state that must be bit-exact if runner components (VDP raster, Z80 scheduler, audio stream) are correct [tools/divergence_report.py:52-56](). |
| **VOLATILE** | `ram`, `cpu68k`, `z80` | Legitimately differs across independent execution paths due to scratchpad timers or register currency at frame bounds [tools/divergence_report.py:57-61](). |
| **NOT-HASHED** | `timing`, `handshake`, `fm`, `psg` | Omitted from cross-backend comparisons due to distinct underlying synthesizer implementations [tools/divergence_report.py:62](). |

```mermaid
graph TD
    subgraph "Divergence Scorecard Pipeline"
        A[tools/divergence_report.py] -->|Gate 1 & 2| B{Determinism Check}
        B -->|Pass| C[Gate 3 Fault Injection]
        C -->|Pass| D[Pairing #1 Full State Audit]
        D -->|Pass| E[Pairing #2 Visible Surface Audit]
        E --> F[Generate Sparse Chunk Report]
    end
```
**Figure 3**: Divergence scorecard execution pipeline.

Sources: [tools/genesis_cosim.py:1-150](), [tools/divergence_report.py:1-141](), [COSIM.md:1-100]()

---

## 4. Coverage Tracking and Validation Gates

M68K recompiler coverage and instruction legality are verified by automated static and dynamic harnesses outlined in `COVERAGE.md` [COVERAGE.md:1-44]().

### Recompiler Coverage Policy
- **Validator Checks**: `common/m68k_decoder.c` and `common/m68k_validator.c` filter illegal opcodes prior to translation [COVERAGE.md:11-13]() [COVERAGE.md:29-30]().
- **Diagnostic Recording**: The compiler records unsupported dynamic control transfers, missing branch targets, and malformed effective addresses via `codegen_diag` [COVERAGE.md:31-33]().
- **Failure Flags**: Passing `--fail-on-unsupported` converts warning paths into fatal recompile errors [COVERAGE.md:34-35]().
- **Interpreter Floor**: At runtime, Tier-3 interpretation (`m68k_interp`) acts as a correctness floor for dynamic edge cases, while unhandled faults trap loudly [COVERAGE.md:36-38]().

### Automated Test Suites
CTest manages ROM-independent correctness suites covering core instruction groups [COVERAGE.md:43-58]():
- `m68k_validator`: Synthetic legal and illegal encoding checks [COVERAGE.md:49]().
- `m68k_decoder_synth`: Decoder edge cases across architecture variants [COVERAGE.md:50]().
- `codegen_diag`: Diagnostic counters, generation ordering, and summary reports [COVERAGE.md:51]().
- `return_capture`: Subroutine return-slot rewriting validations [COVERAGE.md:52]().
- `m68k_effective_address`: Index and address addressing mode semantics [COVERAGE.md:53]().

Sources: [COVERAGE.md:1-82]()

---

## 5. Boot Smoke Gates

Boot smoke testing ensures that code changes do not break foundational initialization routines, title screens, or early attract modes across supported game ports.

### Boot Smoke Verification Flow
Boot smoke validation scripts (such as `tools/boot_smoke.py`) execute built runner targets against predefined game baselines [sonicthehedgehog/boot_smoke_baseline.json](). 
- **Execution**: The game runs for a fixed number of frames (e.g., reaching the SEGA logo or title screen).
- **Snapshot Validation**: Frame state hash checksums are verified against version-controlled baselines (e.g., `boot_smoke_baseline.json`).
- **Dispatch Miss Audits**: Following Principle 13a, runner output directories are inspected for `dispatch_misses.toml`. Any unresolved function jumps or extra targets halt the CI/test pipeline until matched against disassembly ground truth [PRINCIPLES.md:164-184]().

```mermaid
graph TD
    subgraph "Boot Smoke Gate"
        A[tools/boot_smoke.py] -->|Launch Target| B[GenesisRecomp Runner]
        B -->|Execute Prologue| C[Render Frames]
        C -->|Extract State Hash| D{Compare with Baseline}
        D -->|Match| E[Smoke Gate Passed]
        D -->|Mismatch| F[Halt & Report Divergence]
    end
```
**Figure 4**: Boot smoke validation sequence.

Sources: [tools/boot_smoke.py](), [sonicthehedgehog/boot_smoke_baseline.json](), [PRINCIPLES.md:164-184]()

---

# Page: Release Packaging

# Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md)
- [logo.png](logo.png)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/src/main_genesis.c](recompiler/src/main_genesis.c)
- [tools/package_release.py](tools/package_release.py)
- [tools/segacd/README-portable-windows.md](tools/segacd/README-portable-windows.md)
- [tools/segacd/SonicCD.cmd](tools/segacd/SonicCD.cmd)
- [tools/segacd/SonicCD.ps1](tools/segacd/SonicCD.ps1)
- [tools/segacd/package_windows.py](tools/segacd/package_windows.py)
- [tools/segacd/test_package_windows.py](tools/segacd/test_package_windows.py)

</details>



This page details the release packaging subsystem, compliance validation rules, and automation scripts used to produce distribution-ready archives for game titles, the standalone recompiler (`GenesisRecomp`), and Sega CD portable targets. The release pipeline enforces strict AGPL-free boundaries, allowlist-based asset staging, and forbids bundling copyrighted ROM images or developer diagnostics [tools/package_release.py:1-18](), [RELEASING.md:1-25]().

## 1. Compliance Model and License Posture

Release binaries for native targets run on the project's own clean-room backend (recompiled 68K code, custom VDP/bus/machine scheduler, ymfm FM synthesizer, superzazu Z80, clean-room SN76489, and SDL2 frontend) [RELEASING.md:1-17](). Because all historical oracle and emulator dependencies (such as `clownmdemu`) have been fully excised, release binaries are entirely AGPL-free and are distributed under the **PolyForm Noncommercial 1.0.0** license (`LICENSE.md`) alongside permissive third-party notices [RELEASING.md:1-21](), [THIRD-PARTY-LICENSES.md:1-6].

Third-party dependencies bundled or statically linked in release builds are cataloged in `THIRD-PARTY-LICENSES.md`, encompassing:
- **ymfm** (`runner/external/ymfm/`) under BSD-3-Clause [THIRD-PARTY-LICENSES.md:10-12]().
- **superzazu/z80** (`runner/external/superzazu/`) under MIT [THIRD-PARTY-LICENSES.md:10,13]().
- **minicoro** (`runner/external/minicoro/`) under Unlicense / MIT-0 with embedded LuaCoco assembly notices [THIRD-PARTY-LICENSES.md:10,15]().
- **SDL2** (`runner/external/SDL2/`) under zlib [THIRD-PARTY-LICENSES.md:10,16]().
- **Launcher components** (Dear ImGui, stb image/truetype/write, tinyfiledialogs, Lato font) under MIT, public domain, zlib, and OFL-1.1 [THIRD-PARTY-LICENSES.md:38-51]().

Sources: `RELEASING.md:1-26]`, `THIRD-PARTY-LICENSES.md:1-62]()`.

---

## 2. The Allowlist Packager (`package_release.py`)

Manual directory zipping is strictly prohibited due to the risk of leaking build artifacts or copyrighted ROM images [RELEASING.md:49-54](). The canonical release packager `tools/package_release.py` constructs archives exclusively from explicit allowlists and screens against a robust set of forbidden file patterns [tools/package_release.py:27-33](), [tools/package_release.py:125-136]().

### Forbidden Patterns and Security Checks

The packager enforces the following safety invariants:
1. **No ROMs or Hashes**: `*.bin`, `*.gen`, `*.smd`, `*.md5`, `*.sha256` are strictly rejected [tools/package_release.py:27-28]().
2. **No Dumps or Saves**: `ramdump*`, `*_save_*.bin`, `savestate*`, `*.srm` are forbidden [tools/package_release.py:29]().
3. **No Build Junk or Diagnostics**: Object files, pdbs, map files, logs, and runtime evidence files (`dispatch_misses*.toml`, `floor_coverage*.toml`) are blocked [tools/package_release.py:30-33]().
4. **Validation Target Refusal**: Executables containing `_oracle` or `_cosim` are rejected from release packages [tools/package_release.py:98-100]().
5. **License Validation**: The provided license file must explicitly contain `POLYFORM NONCOMMERCIAL` and must not contain `AFFERO GENERAL PUBLIC LICENSE` [tools/package_release.py:110-114]().

```mermaid
graph TD
    A["cli_args [--exe --out --license --notices --readme --extra --asset-dir]"] --> B[parser_validation]
    B --> C{check_allowlist_files_exist}
    C -->|Missing| D[fail_error_exit]
    C -->|Pass| E{screen_forbidden_patterns}
    E -->|Found| D
    E -->|Pass| F{verify_license_polyform_noncommercial}
    F -->|Invalid/AGPL| D
    F -->|Pass| G{check_exe_target_type}
    G -->|Oracle/Cosim| D
    G -->|Native Release| H[zipfile_writer_deflated]
    H --> I{post_write_zip_audit}
    I -->|Leak Detected| J[remove_zip_and_fail]
    I -->|Clean| K[success_output_zip]

    subgraph "Code Entities"
    B["tools/package_release.py:main()"]
    E["tools/package_release.py:is_forbidden()"]
    F["tools/package_release.py:main()"]
    H["tools/package_release.py:main()"]
    I["tools/package_release.py:main()"]
    end
```

Sources: `tools/package_release.py:19-148]`, `RELEASING.md:49-65]()`.

### Asset Staging

The `--asset-dir` argument recursively stages runtime assets (such as `recomp-ui` launcher fonts and background textures) into the archive while preserving their top-level directory structure (e.g., `assets/fonts/`, `assets/img/`) [tools/package_release.py:58-62](), [tools/package_release.py:75-84](). These staged files undergo the same forbidden-pattern screening as the core allowlist [tools/package_release.py:85-89]().

Sources: `tools/package_release.py:58-90]`, `RELEASING.md:67-73]()`.

---

## 3. Sega CD Portable Packaging Flow

Sega CD titles (such as *Sonic CD*) utilize a dedicated packaging and validation toolset under `tools/segacd/` that constructs portable Windows distributions containing the native runner, SDL DLL, launcher scripts, and compliance manifests [tools/segacd/package_windows.py:1-41](), [tools/segacd/SonicCD.ps1:1-35]().

### Manifest Generation and Validation

The packager builds a cryptographic manifest (`package-manifest.json`) recording the exact relative paths, file sizes, and SHA-256 hashes of every packaged file [tools/segacd/package_windows.py:152-170](), [tools/segacd/SonicCD.ps1:30-35](). 

Key design rules for Sega CD portable packages include:
- **Owner Media Isolation**: Original BIOS binary files and disc images (`.sgcd`, `.cue`, `.bin`) are **never** copied into the package [tools/segacd/package_windows.py:69-76](), [tools/segacd/package_windows.py:109-111](). The package stores only external file paths within `userdata/portable-config.json` [tools/segacd/package_windows.py:152-158]().
- **Drive Restrictions**: Output package destinations on the `C:` drive are explicitly refused to prevent permission and system directory contamination [tools/segacd/package_windows.py:52-56](), [tools/segacd/package_windows.py:105-106]().
- **Integrity Enforcement**: The runner startup script (`SonicCD.ps1`) performs full manifest verification, checking hashes and file sizes against `package-manifest.json` prior to execution [tools/segacd/SonicCD.ps1:29-82]().

```mermaid
graph TD
    A["package_windows.py:create_package"] --> B[validate_executables_and_dll]
    B --> C[verify_non_c_drive_destination]
    C --> D[copy_runtime_binaries_and_scripts]
    D --> E[stage_source_notices_and_licenses]
    E --> F[write_portable_config_json]
    F --> G[generate_package_manifest_with_sha256]
    G --> H["SonicCD.ps1 [-ValidateOnly]"]
    H --> I[verify_manifest_integrity_and_hashes]
    I -->|Mismatch| J[throw_validation_error]
    I -->|Match| K[launch_native_runner]

    subgraph "Code Entities"
    A["tools/segacd/package_windows.py:create_package()"]
    D["tools/segacd/package_windows.py:create_package()"]
    G["tools/segacd/package_windows.py:create_package()"]
    H["tools/segacd/SonicCD.ps1"]
    I["tools/segacd/SonicCD.ps1"]
    end
```

Sources: `tools/segacd/package_windows.py:44-170]`, `tools/segacd/SonicCD.ps1:28-97]()`.

---

## 4. Standalone Recompiler Tool Packaging

The static recompiler tool (`GenesisRecomp.exe`, defined in `recompiler/CMakeLists.txt`) follows a separate distribution path from game-specific runners [RELEASING.md:86-97](). 

- **Target Build**: Built from `recompiler/CMakeLists.txt` in Release configuration using the pinned `m68k-recomp-core` submodule [recompiler/CMakeLists.txt:1-42](), [RELEASING.md:90-91]().
- **Packaging Command**: Packaged independently via `tools/package_release.py --kind recompiler` [RELEASING.md:91-92]().
- **Contents**: The tool archive contains `GenesisRecomp.exe`, its non-OS DLL closure, `LICENSE` (PolyForm Noncommercial), `THIRD-PARTY-LICENSES.md`, a tool-specific README, and build metadata [RELEASING.md:92-95](). Game ROMs, generated C code, and launcher assets are strictly excluded [RELEASING.md:95-96]().

Sources: `recompiler/CMakeLists.txt:1-52]`, `RELEASING.md:86-98]()`.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ENGINE_VDP_BATCHING.md](docs/ENGINE_VDP_BATCHING.md)
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- [recompiler/src/code_generator.c](recompiler/src/code_generator.c)
- [runner/cd/machine.h](runner/cd/machine.h)
- [runner/cd/segacd_coordinator.c](runner/cd/segacd_coordinator.c)
- [runner/cd/segacd_coordinator.h](runner/cd/segacd_coordinator.h)
- [runner/cd/sonic_cd_widescreen.c](runner/cd/sonic_cd_widescreen.c)
- [runner/cmd_server.c](runner/cmd_server.c)
- [runner/glue.c](runner/glue.c)
- [runner/include/genesis_runtime.h](runner/include/genesis_runtime.h)
- [runner/main.c](runner/main.c)
- [tests/runtime/run_legacy_state_failure.py](tests/runtime/run_legacy_state_failure.py)
- [tests/runtime/run_vdp_render_diff.py](tests/runtime/run_vdp_render_diff.py)
- [tests/runtime/vdp_render_diff_test.c](tests/runtime/vdp_render_diff_test.c)
- [tests/runtime/vdp_sprite_limit_test.c](tests/runtime/vdp_sprite_limit_test.c)
- [tools/paired_benchmark.py](tools/paired_benchmark.py)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, architectural concepts, runtime primitives, and toolchain configurations used throughout `segagenesisrecomp`. Each entry provides a technical definition, explains its implementation role and data flow, and lists the primary code entities and file pointers associated with it.

---

## Core Runtime and Recompiler Terms

### Dispatch Miss
* **Definition**: Occurs when execution in recompiled native code attempts to jump to a guest PC address that lacks a generated native translation function. 
* **Implementation**: When an indirect jump or unmapped call occurs, the engine falls back to the Tier-3 interpreter or logs the event via `genesis_log_dispatch_miss` [runner/include/genesis_runtime.h:110-110](). Miss addresses are tracked in unique buffers (`g_miss_unique_addrs`) [runner/glue.c:153-153]() and can be written out to evidence files via `genesis_write_dispatch_miss_evidence` [runner/include/genesis_runtime.h:114-114]().
* **Sources**: [runner/glue.c:149-155](), [runner/include/genesis_runtime.h:110-114]()

### Tail Dispatch
* **Definition**: An optimization strategy for function-to-function jumps and branches that cross recompiled split-function boundaries, bypassing the host C stack.
* **Implementation**: Instead of nested C `call` instructions, tail jumps are managed via generated binary-search dispatchers or trampoline helpers like `recomp_tail_call` and `recomp_call_func` [runner/include/genesis_runtime.h:89-91](). Tail dispatch frames are tracked on the game fiber stack through `recomp_tail_frame_get` and `recomp_tail_frame_set` [runner/include/genesis_runtime.h:98-99]().
* **Sources**: [docs/PERFORMANCE.md:97-125](), [runner/include/genesis_runtime.h:85-101]()

### Game Fiber
* **Definition**: A lightweight cooperative execution thread (`minicoro` or platform fiber) that encapsulates the guest M68K CPU context, stack, and recompiler state independently of the host's OS thread.
* **Implementation**: Allows the runner to suspend execution cleanly at VBlank boundaries (`glue_yield_for_vblank`) [runner/include/genesis_runtime.h:123-123]() or interrupt polls without losing the guest register or tail-dispatch state.
* **Sources**: [runner/glue.c:17-19](), [runner/include/genesis_runtime.h:123-125]()

### Execution Floor (Tier-3 Interpreter)
* **Definition**: The clean-room M68K interpreter (`m68k_interp`) that serves as the runtime correctness fallback.
* **Implementation**: When native execution hits an uncompiled stub, trap vector, or dispatch miss, the floor executes the instructions interpreting guest semantics precisely. It is cross-checked against generated native code via differential co-simulation (`cosim.h`) [runner/main.c:35-35]().
* **Sources**: [runner/glue.c:24-28](), [runner/include/genesis_runtime.h:116-120]()

### Widescreen Arming
* **Definition**: The runtime configuration state that enables 16:9 widescreen presentation extensions by adjusting object culling, tile loading, and plane scroll limits.
* **Implementation**: Managed by the runner frontend (`main.c`) and read by generated C code via `g_ws_margin` [runner/include/genesis_runtime.h:46-48](). User requests are toggled via runner commands (`runner_ws_set_user`) [runner/cmd_server.c:68-68]().
* **Sources**: [runner/main.c:71-71](), [runner/include/genesis_runtime.h:46-48](), [runner/cmd_server.c:68-68]()

```mermaid
Title: "RuntimeExecutionAndFloorFallback"
graph TD
    A["NativeRecompiledCode"] -->|JumpOrCall| B{"AddressValid?"}
    B -->|Yes| C["DirectExecutionOrTailDispatch"]
    B -->|No| D["DispatchMiss"]
    D --> E["genesis_log_dispatch_miss"]
    D --> F["Tier3InterpreterFloor"]
    F --> G["m68k_interp_step"]
    G --> H["CosimValidationCheck"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/glue.c:24-28](), [runner/include/genesis_runtime.h:83-120]()

---

## Sega CD and Explicit-PC Architecture Terms

### Step Module
* **Definition**: An explicit-PC compilation unit used by Sega CD native programs (`M68kStepModule`) where functions are structured as discrete steps rather than monolithic translations.
* **Implementation**: Supplied as arrays of modules (`main_modules`, `sub_modules`) to the Sega CD native machine specification (`SegaCDNativeProgram`) [runner/cd/machine.h:10-13]().
* **Sources**: [runner/cd/segacd_coordinator.h:40-41](), [runner/cd/machine.h:10-13]()

### Native Catalog
* **Definition**: An indexed lookup structure (`SegaCDCatalogLookup` / `SegaCDCatalogIndex`) that maps guest PC addresses to compiled step modules across the dual-68000 Sega CD execution space.
* **Implementation**: Accelerates address resolution for Main and Sub CPUs in `SegaCDCoordinator` without requiring linear scans over all compiled functions.
* **Sources**: [runner/cd/segacd_coordinator.h:66-68]()

### Coordinator
* **Definition**: The deterministic, explicit-PC dual-68000 timing and bus coordinator (`SegaCDCoordinator`) [runner/cd/segacd_coordinator.h:9-25]().
* **Implementation**: Manages timeline synchronization between the Main 68000, Sub 68000, and hardware devices (CDD, CDC, RF5c164 PCM, and graphics ASICs) without relying on host OS clocks [runner/cd/segacd_coordinator.h:25-70]().
* **Sources**: [runner/cd/segacd_coordinator.h:1-70](), [runner/cd/segacd_coordinator.c:8-36]()

### Deferred Raster
* **Definition**: A video rendering optimization mode (`segacd_machine_defer_video`) [runner/cd/machine.h:53-53]() where scanline pixels are captured into lightweight packets (`GVDPRasterRow`) during execution and composed later.
* **Implementation**: Separates VDP state capture from pixel generation, ensuring that raster palette and scroll changes are resolved accurately during final presentation without advancing device clocks prematurely.
* **Sources**: [runner/cd/machine.h:47-60](), [tests/runtime/vdp_render_diff_test.c:150-168]()

### SGCD
* **Definition**: The internal Sega CD container and disc image descriptor format used for mounting disc tracks, sectors, and CDDA streams.
* **Implementation**: Parsed and validated by media-handling routines before being passed to `segacd_coordinator_media` [runner/cd/segacd_coordinator.h:101-103]().
* **Sources**: [runner/cd/segacd_coordinator.h:101-103]()

```mermaid
Title: "SegaCDCoordinatorAndMachineDataFlow"
graph TD
    A["SegaCDMachine"] --> B["SegaCDCoordinator"]
    B -->|MainCPU| C["M68kStepContextMain"]
    B -->|SubCPU| D["M68kStepContextSub"]
    B --> E["SegaCDDevices"]
    E --> F["CDDController"]
    E --> G["CDCDataController"]
    E --> H["RF5c164PCM"]
    A --> I["GVDPVideoDevice"]
    I -->|DeferredRaster| J["GVDPRasterRowPacket"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/cd/segacd_coordinator.h:25-70](), [runner/cd/machine.h:15-30]()

---

## Tooling, Testing and Validation Terms

### Paired Benchmark
* **Definition**: A rigorous performance measurement protocol and script (`tools/paired_benchmark.py`) that executes balanced A/B binary runs under CPU affinity pinning and strict variance gates [tools/paired_benchmark.py:2-6]().
* **Implementation**: Enforces core assignment, priority classes, and order-reversed pair comparisons to eliminate timing noise during engine optimization burn-downs [tools/paired_benchmark.py:25-185]().
* **Sources**: [docs/PERFORMANCE.md:8-40](), [tools/paired_benchmark.py:1-191]()

### Cosim Checkpoint
* **Definition**: A differential co-simulation verification point where native recompiled execution state is directly compared against an oracle simulator (`GENESIS_COSIM`) to detect register or memory divergence.
* **Implementation**: Configured via runner hooks (`cosim.h`) [runner/main.c:35-35]() to dump state hashes (`state_fnv1a64`) and validate execution streams.
* **Sources**: [runner/main.c:35-35](), [tools/paired_benchmark.py:22-22]()

### Quickstate
* **Definition**: The serialization and deserialization mechanism for runner state snapshots (`runner_save_state_file` / `runner_load_state_file`) [runner/cmd_server.c:65-66]() supporting instantaneous saving, loading, and rewind buffer management.
* **Implementation**: Captures CPU registers, RAM, VRAM, and device state into versioned state files or ring buffers.
* **Sources**: [runner/cmd_server.c:65-66]()