<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 1 Overview · fetched 2026-11-16 -->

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

