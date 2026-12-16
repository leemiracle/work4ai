<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · page 1 Overview · fetched 2026-11-16 -->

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

