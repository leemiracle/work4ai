<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/efiXplorer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pics/efiXplorer.png](pics/efiXplorer.png)

</details>



This page introduces the efiXplorer repository: what it is, the problem it solves, its two primary deliverables, and how they compose together. For a detailed walkthrough of the IDA plugin's internals, see [efiXplorer Plugin](#1.1). For the firmware loading component, see [efiXloader](#1.2). For build instructions, see [Build System](#2).

---

## What is efiXplorer?

**efiXplorer** is an open-source toolkit for automated static analysis and reverse engineering of UEFI firmware. It consists of two components that extend IDA Pro:

| Component | Role | IDA Artifact Type |
|---|---|---|
| `efiXplorer` plugin | Automated analysis of a loaded UEFI module | IDA Plugin (`.dll` / `.so` / `.dylib`) |
| `efiXloader` | Parses and ingests raw UEFI firmware images into IDA | IDA Loader (`.dll` / `.so` / `.dylib`) |

The plugin operates on an IDA database after a UEFI binary has been loaded. It uses Hex-Rays decompiler output to drive automated static analysis, recovering UEFI service function calls and detecting firmware vulnerabilities. The loader handles the earlier step of parsing raw firmware volumes and feeding individual modules into IDA Pro for disassembly.

Sources: [README.md:1-21](), [ida-plugin.json:1-33]()

---

## Primary Deliverables

### Top-Level Component Map

```mermaid
graph TD
    Plugin["efiXplorer\n(IDA Plugin)"]
    Loader["efiXloader\n(IDA Loader)"]
    HexAnalysers["Hex-Rays-based\nAnalysers"]
    IDA["IDA Pro\nDisassembler"]
    HexRays["Hex-Rays\nDecompiler"]
    UEFI["Raw UEFI\nFirmware Image"]

    Plugin -->|"registers with"| IDA
    Plugin -->|"contains"| HexAnalysers
    HexAnalysers -->|"consumes output of"| HexRays
    HexRays --- IDA
    Loader -->|"parses firmware into"| IDA
    UEFI -->|"ingested by"| Loader
```

Sources: [README.md:8](), [ida-plugin.json:1-33]()

---

### UEFI Firmware Analysis Pipeline

The full data flow from a raw firmware image to analysis results:

```mermaid
flowchart LR
    FW["UEFI Firmware\nImage"]

    subgraph Loading["Loading Phase"]
        efiXloader["efiXloader\n(firmware volumes,\nFFS modules, PEI/DXE)"]
    end

    subgraph Analysis["Analysis Phase"]
        Disasm["IDA Pro\nDisassembler"]
        HexRA["Hex-Rays-based\nAnalysers"]
        StaticEngine["Automated Static\nAnalysis Engine"]
    end

    subgraph Outputs["Outputs"]
        SvcRecovery["Service Function\nCall Recovery"]
        VulnHunting["Vulnerability\nDetection"]
    end

    FW --> efiXloader
    efiXloader --> Disasm
    Disasm --> HexRA
    HexRA --> StaticEngine
    StaticEngine --> SvcRecovery
    StaticEngine --> VulnHunting
```

Sources: [README.md:18-20]()

---

## Plugin Metadata

The plugin is formally described in [ida-plugin.json:1-33](). Key fields:

| Field | Value |
|---|---|
| Name | `efiXplorer` |
| Entry point | `efiXplorer` |
| Version | `6.2.0` |
| Minimum IDA version | `>= 8.3` |
| License | `GPL-3.0-only` |
| Categories | `file-parsers-and-loaders`, `decompilation`, `vulnerability-research-and-exploit-development` |
| Keywords | `firmware`, `uefi`, `efi` |

**Supported platforms** ([ida-plugin.json:18-23]()):

| OS | Architecture |
|---|---|
| Windows | x86\_64 |
| Linux | x86\_64 |
| macOS | x86\_64 |
| macOS | aarch64 |

Sources: [ida-plugin.json:1-33]()

---

## External Dependencies

Three Git submodules provide the core external dependencies:

| Submodule path | Upstream project | Used by |
|---|---|---|
| `third_party/idasdk` | `HexRaysSA/ida-sdk` (branch: `main`) | Plugin + Loader |
| `third_party/uefitool` | `LongSoft/UEFITool` (branch: `new_engine`) | Loader |
| `guids` | `REhints/guiddb` (branch: `main`) | Plugin |

`UEFITool` provides the firmware volume and FFS parsing logic consumed by `efiXloader`. `guiddb` supplies the GUID lookup database used by the plugin during analysis. The IDA SDK provides the headers and libraries required to build both artifacts.

For full dependency documentation, see [External Dependencies](#3).

Sources: [README.md:32]()

---

## Build System Summary

The build system is composed of a Python CLI (`build.py`), a root `CMakeLists.txt`, and a `cmake/FindIdaSdk.cmake` module. Two build targets are produced:

- `efiXplorer64` — the IDA plugin
- `efiXloader64` — the IDA loader

Both are built for the host platform. Refer to [Build System](#2) for detailed instructions and CLI reference.

---

## Contributors

Key contributor roles ([CONTRIBUTORS.md:1-21]()):

| Contributor | Primary Contribution |
|---|---|
| Yegor Vasilenko (`@yeggor`) | Plugin and loader maintenance, documentation |
| Alex Matrosov (`@matrosov`) | Plugin improvements, documentation |
| Philip Lebedev (`@p41l`) | Initial implementation of the loader |
| Andrey Labunets (`@isciurus`) | Plugin improvements |
| Rolf Rolles (`@RolfRolles`) | Initial implementation of Hex-Rays-based analysers |
| Nikolaj Schlej (`@NikolajSchlej`) | UEFITool integration |

The project is supported by [Hex-Rays](https://hex-rays.com/) through their Contributor Program.

Sources: [CONTRIBUTORS.md:1-21](), [README.md:24-27]()

---

