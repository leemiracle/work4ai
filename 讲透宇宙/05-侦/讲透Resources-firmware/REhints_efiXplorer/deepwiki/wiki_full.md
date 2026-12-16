# Page: Overview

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

# Page: efiXplorer Plugin

# efiXplorer Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pics/efiXplorer.png](pics/efiXplorer.png)

</details>



## Purpose and Scope

This page describes the **efiXplorer IDA plugin** — what it does, how its sub-systems are structured, and who contributed each part. It covers the plugin's role in UEFI firmware analysis, the Hex-Rays-based analyser sub-system, and the two primary analysis outputs: service function call recovery and vulnerability detection.

- For the internal analysis pipeline (how data flows through the engine), see [Analysis Pipeline](#1.1.1).
- For formal plugin metadata, version constraints, and supported platforms, see [Plugin Compatibility and Metadata](#1.1.2).
- For the firmware ingestion layer that prepares images before the plugin runs, see [efiXloader](#1.2).

---

## Role in UEFI Firmware Analysis

The efiXplorer plugin extends IDA Pro to automate the reverse engineering of UEFI firmware modules. Without the plugin, analysts must manually identify UEFI protocol and service interfaces, trace pointer tables, and hunt for common vulnerability patterns — all of which is laborious and error-prone at scale.

The plugin automates two core workflows:

| Workflow | Description | Reference Publication |
|---|---|---|
| **Service function call recovery** | Identifies calls to UEFI boot/runtime services by tracing protocol and service table pointer accesses | *Static analysis-based recovery of service function calls in UEFI firmware* (EKO 2020) |
| **Vulnerability detection** | Detects classes of UEFI firmware vulnerabilities via automated static analysis | *efiXplorer: Hunting for UEFI Firmware Vulnerabilities at Scale with Automated Static Analysis* (Black Hat EU 2020) |

The plugin is registered in IDA Pro under the entry point name `efiXplorer`, as declared in [ida-plugin.json:5-6]().

---

## Component Structure

The plugin is composed of two major sub-systems layered on top of IDA Pro:

**Plugin and Analysis Pipeline**

```mermaid
graph TD
    subgraph "IDA Pro Platform"
        IDA["IDA Pro\nDisassembler"]
        HexRays["Hex-Rays\nDecompiler"]
        IDA --- HexRays
    end

    subgraph "efiXplorer Plugin (efiXplorer/)"
        EP["Entry Point\n(efiXplorer)"]
        Static["Automated Static\nAnalysis Engine"]
        HRA["Hex-Rays-based\nAnalysers"]

        EP --> Static
        EP --> HRA
        HRA -->|"consumes decompiled output"| Static
    end

    subgraph "Outputs"
        SVC["Service Function\nCall Recovery"]
        VULN["Vulnerability\nDetection"]
    end

    subgraph "Data"
        GUIDS["GUID Lookup Database\n(guids/ submodule)"]
    end

    IDA -->|"disassembly"| EP
    HexRays -->|"decompiled pseudocode"| HRA
    GUIDS -->|"protocol identification"| Static
    Static --> SVC
    Static --> VULN
```

Sources: [README.md:1-40](), [ida-plugin.json:1-33]()

---

## Hex-Rays-based Analyser Sub-system

The Hex-Rays-based analysers are a distinct sub-system within the plugin that operate on pseudocode output from the Hex-Rays decompiler, rather than on raw disassembly. This allows the analysis engine to reason about higher-level control flow and data structures that are difficult or ambiguous to extract purely from assembly.

The initial implementation of this sub-system was contributed by **Rolf Rolles** ([CONTRIBUTORS.md:9]()). It feeds results into the main static analysis engine.

**Sub-system relationship to the IDA SDK:**

```mermaid
graph LR
    subgraph "IDA SDK (third_party/idasdk/)"
        IDASDK_H["IDA Pro\nHeaders & Libs"]
        HR_SDK["Hex-Rays\nDecompiler API"]
    end

    subgraph "efiXplorer Plugin"
        HRA["HexRays-based\nAnalysers"]
        StaticEngine["Static Analysis\nEngine"]
    end

    IDASDK_H -->|"plugin API"| StaticEngine
    HR_SDK -->|"decompiler API\n(ctree / microcode)"| HRA
    HRA -->|"enriched IR"| StaticEngine
```

Sources: [README.md:1-40](), [CONTRIBUTORS.md:1-22]()

---

## Analysis Capabilities

### Service Function Call Recovery

UEFI firmware accesses boot services and runtime services through pointer tables (`EFI_BOOT_SERVICES`, `EFI_RUNTIME_SERVICES`) rather than direct symbol imports. The static analysis engine traces these pointer table accesses to label service call sites accurately in the IDA database.

The GUID lookup database (tracked at `guids/`, sourced from `github.com/REhints/guiddb`) is used to identify UEFI protocols by their GUIDs, enabling the engine to annotate protocol handles and interface pointers.

### Vulnerability Detection

The vulnerability detection capability applies pattern-based and data-flow checks to identify common classes of UEFI security weaknesses. This was a central topic of the Black Hat EU 2020 presentation by Andrey Labunets ([CONTRIBUTORS.md:8]()) and Alex Matrosov ([CONTRIBUTORS.md:6]()).

---

## Contributor Attribution

The following table maps sub-components to their primary contributors, as recorded in [CONTRIBUTORS.md:1-22]().

| Sub-component | Contributor | GitHub Handle |
|---|---|---|
| Plugin maintenance and improvements | Yegor Vasilenko | [@yeggor](https://github.com/yeggor) |
| Plugin improvements, community | Alex Matrosov | [@matrosov](https://github.com/matrosov) |
| Plugin improvements, community | Andrey Labunets | [@isciurus](https://github.com/isciurus) |
| Initial Hex-Rays-based analysers | Rolf Rolles | [@RolfRolles](https://github.com/RolfRolles) |
| Initial loader implementation | Philip Lebedev | [@p41l](https://github.com/p41l) |
| Additional contributions | Alex Ermolov, Sam L. Thomas, Fabio Pagani, Takahiro Haruyama, Nikolaj Schlej, Assaf Carlsbad, cc-crack, Zichuan Li, Martin Smolar, Dmytro Oleksiuk | (see CONTRIBUTORS.md) |

Sources: [CONTRIBUTORS.md:1-22]()

---

## Plugin Identity Summary

The plugin's formal identity as declared in [ida-plugin.json:1-33]():

| Field | Value |
|---|---|
| `name` | `efiXplorer` |
| `entryPoint` | `efiXplorer` |
| `version` | `6.2.0` |
| `idaVersions` | `>=8.3` |
| `license` | `GPL-3.0-only` |
| `keywords` | `firmware`, `uefi`, `efi` |

**Supported platforms:** `windows-x86_64`, `linux-x86_64`, `macos-x86_64`, `macos-aarch64`

**IDA plugin categories:** `file-parsers-and-loaders`, `decompilation`, `vulnerability-research-and-exploit-development`

For full details on compatibility and metadata, see [Plugin Compatibility and Metadata](#1.1.2).

Sources: [ida-plugin.json:1-33]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)

</details>



This page documents the internal analysis pipeline of the efiXplorer IDA plugin: how Hex-Rays decompiled output feeds into the static analysis engine and how that engine produces its two primary output classes — service function call recovery and vulnerability detection. For an overview of the plugin component and its place within the larger system, see [efiXplorer Plugin](#1.1). For information about how raw firmware images are ingested before reaching the plugin, see [efiXloader](#1.2).

---

## Purpose and Scope

The efiXplorer plugin automates reverse engineering tasks that are otherwise manual and time-consuming when working with UEFI firmware binaries. The pipeline described here operates inside IDA Pro after a binary has been loaded, and it produces structured findings rather than raw disassembly. The pipeline has two distinguishable stages: **decompilation** (handled by Hex-Rays) and **automated static analysis** (handled by the efiXplorer analysis engine built on top of the decompiler's output).

---

## Pipeline Overview

**Figure 1: efiXplorer Plugin Analysis Pipeline**

```mermaid
flowchart TD
    IDA["IDA Pro Disassembler"]
    HR["Hex-Rays Decompiler"]
    HRA["Hex-Rays-based Analysers"]
    ASA["Automated Static Analysis Engine"]
    SVC["Service Function Call Recovery"]
    VULN["Vulnerability Detection"]

    IDA -->|"disassembly"| HR
    HR -->|"decompiled pseudocode / AST"| HRA
    HRA -->|"annotated IR"| ASA
    ASA --> SVC
    ASA --> VULN
```

Sources: [README.md:18-19]()

The disassembler resolves instruction boundaries and constructs the CFG. Hex-Rays then lifts those instructions to a C-like intermediate representation (IR). The **Hex-Rays-based Analysers** sub-system — whose initial implementation is credited to Rolf Rolles ([CONTRIBUTORS.md:9]()) — operates on this IR, extracting structured information about how UEFI protocols and services are accessed. The static analysis engine then uses that structured information to drive the two analysis passes described below.

---

## Stage 1 — Hex-Rays-based Analysers

The Hex-Rays-based Analysers sub-system sits between the raw decompiler output and the higher-level analysis engine. Its role is to consume the pseudocode AST that Hex-Rays produces and perform pattern recognition over it: identifying how boot-services and runtime-services tables are referenced, how protocol interfaces are located via `LocateProtocol`, `HandleProtocol`, and related calls, and how function pointers stored in those structures are subsequently invoked.

**Figure 2: Hex-Rays Analyser Responsibilities (code-space view)**

```mermaid
flowchart LR
    HexraysDecomp["Hex-Rays Decompiler\n(hexrays.hpp API)"]

    subgraph HRA["Hex-Rays-based Analysers"]
        VarRec["Variable / argument\ntype recovery"]
        PtrTrack["Protocol pointer tracking\n(LocateProtocol, HandleProtocol)"]
        SvcIdent["Service table dereference\nidentification\n(gBS, gRT)"]
    end

    HexraysDecomp --> VarRec
    HexraysDecomp --> PtrTrack
    HexraysDecomp --> SvcIdent
```

Sources: [README.md:18-19](), [CONTRIBUTORS.md:9]()

| Analyser responsibility | What it detects |
|---|---|
| Variable/argument type recovery | Recovers UEFI-typed variables from generic pointer types |
| Protocol pointer tracking | Traces protocol GUIDs through `LocateProtocol` / `HandleProtocol` call sites |
| Service table dereference | Identifies calls routed through `gBS` (Boot Services) and `gRT` (Runtime Services) tables |

---

## Stage 2 — Automated Static Analysis Engine

The static analysis engine consumes the annotated output from the Hex-Rays-based Analysers and applies higher-level reasoning to produce findings. This engine is the subject of the conference publications referenced in the repository:

- *"efiXplorer: Hunting for UEFI Firmware Vulnerabilities at Scale with Automated Static Analysis"* ([README.md:18]())
- *"Static analysis-based recovery of service function calls in UEFI firmware"* ([README.md:19]())

The engine produces two distinct classes of output.

### Output Class A — Service Function Call Recovery

This pass reconstructs which UEFI boot-service and runtime-service functions are called at each call site, even when the call appears as an indirect function-pointer dereference rather than a named symbol. By tracking the data flow from the service table pointer through intermediate variables and down to the call site, the engine can annotate each call with the correct service name and cross-reference it.

### Output Class B — Vulnerability Detection

This pass applies security-focused heuristics over the recovered call graph. It identifies patterns associated with known vulnerability classes in UEFI firmware, such as SMM callout conditions, unsafe use of runtime services from SMM, and improper handling of protocol interfaces.

**Figure 3: Static Analysis Engine Output Paths**

```mermaid
flowchart LR
    ASA["Automated Static Analysis Engine"]

    subgraph ServiceRecovery["Service Function Call Recovery"]
        BSCalls["Boot Services calls\n(gBS->...)"]
        RTCalls["Runtime Services calls\n(gRT->...)"]
        SMCalls["SMM-specific service calls"]
    end

    subgraph VulnDetection["Vulnerability Detection"]
        SMMCallout["SMM callout detection"]
        SwSMI["SwSMI handler analysis"]
        ProtocolMisuse["Protocol interface misuse"]
    end

    ASA --> BSCalls
    ASA --> RTCalls
    ASA --> SMCalls
    ASA --> SMMCallout
    ASA --> SwSMI
    ASA --> ProtocolMisuse
```

Sources: [README.md:18-19]()

---

## End-to-End Data Flow Summary

**Figure 4: Full pipeline from raw firmware to findings (file/component-space)**

```mermaid
flowchart TD
    FW["Raw UEFI Firmware Image"]

    subgraph Loader["efiXloader"]
        FVParse["Firmware Volume / FFS parsing\n(UEFITool engine)"]
    end

    subgraph Plugin["efiXplorer Plugin"]
        IDA["IDA Pro Disassembler"]
        HR["Hex-Rays Decompiler"]
        HRA["Hex-Rays-based Analysers\n(initial impl: Rolf Rolles)"]
        ASA["Automated Static Analysis Engine"]
    end

    subgraph Findings["Findings"]
        SVC["Service Call Annotations"]
        VULN["Vulnerability Reports"]
    end

    FW --> FVParse
    FVParse -->|"individual PE modules"| IDA
    IDA --> HR
    HR --> HRA
    HRA --> ASA
    ASA --> SVC
    ASA --> VULN
```

Sources: [README.md:8-19](), [CONTRIBUTORS.md:9]()

---

## Key Design Principle

The pipeline is designed around Hex-Rays as the primary source of semantic information. The disassembler alone cannot reliably identify which function-table slot is being called through an indirect pointer; the decompiler's type propagation and data-flow analysis makes this tractable. The Hex-Rays-based Analysers layer is therefore the central dependency of the entire analysis pipeline — without it, neither the service call recovery nor the vulnerability detection outputs are possible.

This also means the plugin requires the Hex-Rays decompiler license in addition to a base IDA Pro installation. This requirement is reflected in the build system, which accepts a separate `--hexrays-sdk` argument. For build-system details, see [Build System](#2).

Sources: [README.md:8](), [CONTRIBUTORS.md:9]()

---

# Page: Plugin Compatibility and Metadata

# Plugin Compatibility and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [pics/efiXplorer.png](pics/efiXplorer.png)

</details>



This page documents the formal metadata declared for the efiXplorer IDA plugin in [ida-plugin.json:1-33](). This metadata is consumed by IDA Pro's plugin management system to identify, load, and categorise the plugin.

For information about what the plugin does once loaded — specifically its analysis pipeline — see [Analysis Pipeline](#1.1.1). For build system requirements and SDK version constraints, see [Build System](#2).

---

## Metadata Descriptor File

The single source of truth for plugin compatibility and metadata is [ida-plugin.json:1-33](). It conforms to IDA Pro's plugin descriptor schema, identified by the top-level field `IDAMetadataDescriptorVersion`.

[ida-plugin.json:1-2]()

The descriptor schema version is `1`. All plugin metadata is nested under the `"plugin"` key.

Sources: [ida-plugin.json:1-33]()

---

## Core Identity Fields

| Field | Value | Notes |
|---|---|---|
| `name` | `efiXplorer` | Display name shown in IDA Pro's plugin list |
| `entryPoint` | `efiXplorer` | Exported symbol IDA Pro calls to initialise the plugin |
| `version` | `6.2.0` | Semantic version of the plugin release |
| `license` | `GPL-3.0-only` | SPDX license identifier |
| `logoPath` | `pics/efiXplorer.png` | Path to the plugin logo, relative to the repo root |

[ida-plugin.json:4-10](), [ida-plugin.json:25-25]()

The `entryPoint` value `"efiXplorer"` is the symbol name that IDA Pro resolves from the compiled shared library (`.dll` / `.so` / `.dylib`) at load time. This must match the exported entry point name in the compiled plugin binary.

Sources: [ida-plugin.json:1-33]()

---

## IDA Version Requirement

```
idaVersions: ">=8.3"
```

[ida-plugin.json:7-7]()

The plugin requires **IDA Pro 8.3 or later**. This constraint is enforced by IDA Pro's plugin loader before the `entryPoint` symbol is called. Attempting to load the plugin in an older IDA installation will result in a version mismatch error from the IDA plugin manager.

Sources: [ida-plugin.json:7-7]()

---

## Platform Support

The plugin is distributed as a platform-specific shared library. Four target platforms are declared:

[ida-plugin.json:18-23]()

| Platform String | OS | Architecture |
|---|---|---|
| `windows-x86_64` | Windows | x86-64 |
| `linux-x86_64` | Linux | x86-64 |
| `macos-x86_64` | macOS | x86-64 (Intel) |
| `macos-aarch64` | macOS | AArch64 (Apple Silicon) |

**Note:** Linux AArch64 is not listed as a supported platform in [ida-plugin.json:18-23]().

The following diagram maps the declared platform strings to their corresponding build artifacts and operating systems.

**Diagram: Platform Strings to Build Artifacts**

```mermaid
graph TD
    JSON["ida-plugin.json\n(platforms array)"]

    JSON --> W["windows-x86_64"]
    JSON --> L["linux-x86_64"]
    JSON --> MX["macos-x86_64"]
    JSON --> MA["macos-aarch64"]

    W --> WA["efiXplorer64.dll"]
    L --> LA["efiXplorer64.so"]
    MX --> MXA["efiXplorer64.dylib\n(Intel)"]
    MA --> MAA["efiXplorer64.dylib\n(Apple Silicon)"]
```

Sources: [ida-plugin.json:18-23]()

---

## Classification: Categories and Keywords

IDA Pro's plugin marketplace and discovery system uses `categories` and `keywords` for indexing and search.

**Categories** ([ida-plugin.json:26-30]()):

| Category String | Meaning |
|---|---|
| `file-parsers-and-loaders` | The plugin includes firmware image parsing (via efiXloader) |
| `decompilation` | The plugin consumes Hex-Rays decompiler output |
| `vulnerability-research-and-exploit-development` | The plugin performs automated vulnerability detection |

**Keywords** ([ida-plugin.json:31-31]()):

- `firmware`
- `uefi`
- `efi`

Sources: [ida-plugin.json:26-31]()

---

## Metadata Structure Overview

The following diagram maps the logical sections of `ida-plugin.json` to the fields they contain, using the exact JSON key names from the file.

**Diagram: ida-plugin.json Field Map**

```mermaid
graph LR
    Root["ida-plugin.json"]
    Root --> IMDV["IDAMetadataDescriptorVersion\n= 1"]
    Root --> Plugin["plugin {}"]

    Plugin --> Name["name\n= efiXplorer"]
    Plugin --> EP["entryPoint\n= efiXplorer"]
    Plugin --> Ver["version\n= 6.2.0"]
    Plugin --> IDAVer["idaVersions\n= >=8.3"]
    Plugin --> Desc["description"]
    Plugin --> License["license\n= GPL-3.0-only"]
    Plugin --> Logo["logoPath\n= pics/efiXplorer.png"]

    Plugin --> URLs["urls {}"]
    URLs --> Repo["repository"]

    Plugin --> Authors["authors []"]
    Authors --> Author1["name: yeggor\nemail: yv@yegor.cc"]

    Plugin --> Platforms["platforms []"]
    Platforms --> P1["windows-x86_64"]
    Platforms --> P2["linux-x86_64"]
    Platforms --> P3["macos-x86_64"]
    Platforms --> P4["macos-aarch64"]

    Plugin --> Categories["categories []"]
    Categories --> C1["file-parsers-and-loaders"]
    Categories --> C2["decompilation"]
    Categories --> C3["vulnerability-research-and-exploit-development"]

    Plugin --> Keywords["keywords []"]
    Keywords --> K1["firmware"]
    Keywords --> K2["uefi"]
    Keywords --> K3["efi"]
```

Sources: [ida-plugin.json:1-33]()

---

## Author Attribution

[ida-plugin.json:11-16]()

| Field | Value |
|---|---|
| `name` | `yeggor` |
| `email` | `yv@yegor.cc` |

The `authors` array in [ida-plugin.json:11-16]() records a single author entry. This is metadata for the plugin registry; contributor attribution for individual sub-components of the analysis engine is covered in [efiXplorer Plugin](#1.1).

Sources: [ida-plugin.json:11-16]()

---

# Page: efiXloader

# efiXloader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyse.yml](.github/workflows/analyse.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [loader/.clang-format](loader/.clang-format)

</details>



**Purpose and scope:** This page describes the `efiXloader` component — the IDA Pro loader responsible for ingesting raw UEFI firmware images and preparing them for disassembly inside IDA Pro. It covers the loader's role in the overall pipeline, the UEFI structures it parses, its dependency on UEFITool, and how it hands off data to the IDA disassembler.

For documentation on the analysis that runs *after* the loader has prepared an image, see the efiXplorer Plugin page ([1.1](#1.1)) and its Analysis Pipeline ([1.1.1](#1.1.1)). For build instructions specific to the loader, see the Build System page ([2](#2)).

---

## Role in the Analysis Pipeline

`efiXloader` is an **IDA loader**, not an IDA plugin. In IDA Pro's architecture, a loader is responsible for reading a file format and populating IDA's internal database with segments, bytes, and metadata before the disassembler starts work. The efiXplorer plugin then operates on the database that the loader has already populated.

**Figure 1: efiXloader position in the UEFI analysis pipeline**

```mermaid
flowchart LR
    FW["Raw UEFI\nFirmware Image"]

    subgraph efiXloader["efiXloader (IDA Loader)"]
        FVParse["Firmware Volume\nParser"]
        FFSParse["FFS Module\nExtractor"]
        ModLoad["PE/TE Module\nLoader"]
    end

    subgraph IDA_Pro["IDA Pro"]
        DB["IDA Database\n(segments, bytes, names)"]
        Disasm["Disassembler"]
    end

    Plugin["efiXplorer Plugin\n(static analysis)"]

    FW --> FVParse
    FVParse --> FFSParse
    FFSParse --> ModLoad
    ModLoad -->|"populates"| DB
    DB --> Disasm
    Disasm --> Plugin
```

Sources: [README.md:8](), [.github/workflows/build.yml:1-63]()

---

## UEFI Firmware Structures Handled

UEFI firmware images follow a nested container format. The loader must unwrap several layers before it reaches executable code.

| Layer | Description |
|---|---|
| **Firmware Image** | Top-level binary blob (e.g., a full SPI flash dump or a capsule) |
| **Firmware Volume (FV)** | A self-describing volume containing a file system of firmware files; identified by the `EFI_FIRMWARE_VOLUME_HEADER` signature |
| **Firmware File System (FFS)** | The file system inside a Firmware Volume; each file is an `EFI_FFS_FILE_HEADER` entry |
| **FFS Section / Module** | A section within an FFS file, which may be a compressed payload containing a PE or TE executable |
| **PEI / DXE modules** | The PE/TE executables themselves — PEI modules run in Pre-EFI Initialization, DXE modules run in the Driver Execution Environment |

The loader iterates volumes, enumerates FFS entries, decompresses sections as needed, and loads each discovered PE/TE image as a segment in the IDA database.

Sources: Diagram 2 in high-level system diagrams, [README.md:8-13]()

---

## Dependency: UEFITool

The firmware parsing logic is not implemented from scratch. `efiXloader` delegates the low-level firmware volume and FFS parsing to **UEFITool**, a well-established open-source UEFI firmware analysis library.

UEFITool is included as a Git submodule:

| Property | Value |
|---|---|
| Submodule path | `third_party/uefitool` |
| Upstream repository | `github.com/LongSoft/UEFITool` |
| Tracked branch | `new_engine` |

The `new_engine` branch of UEFITool provides a rewritten, library-friendly API compared to the legacy engine, which makes it suitable for embedding in another tool's build system.

**Figure 2: efiXloader source-level dependency map**

```mermaid
graph TD
    subgraph efiXloader_build["efiXloader/CMakeLists.txt"]
        Loader["efiXloader64\n(.dll / .so / .dylib)"]
    end

    subgraph uefitool_submodule["third_party/uefitool  (new_engine branch)"]
        UEFIToolLib["UEFITool library\n(firmware volume + FFS parsing)"]
    end

    subgraph idasdk_submodule["third_party/idasdk/src"]
        IdaSdk["IDA SDK headers + libs\n(add_ida_loader CMake target)"]
    end

    UEFIToolLib -->|"firmware parsing logic"| Loader
    IdaSdk -->|"loader API"| Loader
```

Sources: [.gitmodules:1-12](), [.github/workflows/build.yml:14-16]()

---

## IDA Loader Integration

`efiXloader` is registered with IDA Pro via the `add_ida_loader` CMake function defined in `cmake/FindIdaSdk.cmake`. The built shared library is deployed to IDA's `loaders/` directory alongside other format loaders.

When a user opens a UEFI firmware image in IDA Pro, IDA queries all available loaders by calling their **accept** function. `efiXloader` inspects the file header and signals whether it recognizes the format. If accepted, IDA calls the loader's **load** function, which:

1. Delegates raw image parsing to the embedded UEFITool engine.
2. Iterates the discovered FFS modules.
3. Creates IDA segments for each PE/TE executable found.
4. Applies names and type information where possible.
5. Returns control to IDA, which then runs the disassembler on the populated database.

The efiXplorer plugin (see [1.1](#1.1)) operates in a subsequent phase, consuming the database that the loader has prepared.

**Figure 3: IDA loader protocol implemented by efiXloader64**

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Loader as "efiXloader64"
    participant UEFITool as "third_party/uefitool"

    User->>IDA: "Open firmware image"
    IDA->>Loader: "accept_file()"
    Loader-->>IDA: "Format recognized"
    IDA->>Loader: "load_file()"
    Loader->>UEFITool: "Parse firmware volumes + FFS"
    UEFITool-->>Loader: "FFS module list (PE/TE images)"
    Loader->>IDA: "add_segm() / put_bytes() per module"
    IDA-->>User: "IDA database ready for disassembly"
```

Sources: [README.md:8](), [.gitmodules:5-8](), Diagram 2 in high-level system diagrams

---

## Build Artifact

The loader is built as a single platform-native shared library. The output filename and path produced by the CMake build are:

| Platform | Artifact path |
|---|---|
| Windows | `build/loader/Release/efiXloader64.dll` |
| Linux | `build/loader/efiXloader64.so` |
| macOS | `build/loader/efiXloader64.dylib` |

The `64` suffix indicates that the loader targets 64-bit IDA Pro. The CMake definition lives at [efiXloader/CMakeLists.txt]() and uses the `add_ida_loader` helper from `cmake/FindIdaSdk.cmake` (see [2.1](#2.1) for details on that CMake integration).

Sources: [.github/workflows/build.yml:17-24](), [.github/workflows/build.yml:38-44](), [.github/workflows/build.yml:57-63]()

---

## Attribution

The initial implementation of `efiXloader` was authored by Philip Lebedev ([@p41l](https://github.com/p41l)). Subsequent maintenance, improvements, and documentation were contributed by Yegor Vasilenko ([@yeggor](https://github.com/yeggor)) and others listed in [CONTRIBUTORS.md:1-20]().

Sources: [CONTRIBUTORS.md:5-8]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.py](build.py)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)

</details>



This page covers the mechanics of configuring and compiling the two efiXplorer deliverables: the IDA plugin and the efiXloader. The build system has three layers — a Python CLI (`build.py`), a root `CMakeLists.txt`, and a custom CMake module (`cmake/FindIdaSdk.cmake`). For details on what each deliverable does at runtime, see the Overview ([#1](#1)) page.

---

## Architecture

**Build System Component Map**

```mermaid
graph TD
    Dev["Developer"]

    subgraph CLI["build.py (Python CLI)"]
        bp["build_plugin()"]
        bl["build_loader()"]
        ba["build_all()"]
    end

    subgraph CMakeRoot["CMakeLists.txt (root)"]
        proj["PROJECT: efiXplorer_all"]
        sub_plugin["ADD_SUBDIRECTORY: plugin/"]
        sub_loader["ADD_SUBDIRECTORY: loader/"]
    end

    subgraph FindSdk["cmake/FindIdaSdk.cmake"]
        find["find_path: IdaSdk_DIR"]
        platform["Platform detection"]
        pub_api["Public API functions"]
    end

    subgraph Artifacts["Build Artifacts"]
        P64["efiXplorer64(.dll/.so/.dylib)"]
        L64["efiXloader64(.dll/.so/.dylib)"]
    end

    Dev --> bp & bl & ba
    bp -->|"-DIdaSdk_ROOT_DIR\n-DHexRaysSdk_ROOT_DIR"| sub_plugin
    bl -->|"-DIdaSdk_ROOT_DIR"| sub_loader
    ba -->|"-DIdaSdk_ROOT_DIR\n-DHexRaysSdk_ROOT_DIR"| proj
    proj --> sub_plugin & sub_loader
    sub_plugin --> FindSdk
    sub_loader --> FindSdk
    find --> platform --> pub_api
    pub_api --> P64 & L64
```

Sources: [build.py:1-93](), [CMakeLists.txt:1-10](), [cmake/FindIdaSdk.cmake:1-272]()

---

## Python CLI (`build.py`)

`build.py` is the primary developer entry point. It is built with [Click](https://click.palletsprojects.com/) and exposes three subcommands under a `cli` group.

### Subcommands

| Subcommand | Working Directory | CMake Variables Set | Notes |
|---|---|---|---|
| `build_plugin` | `plugin/build/` | `IdaSdk_ROOT_DIR`, optionally `HexRaysSdk_ROOT_DIR` | Hex-Rays analysis enabled only when `--hexrays_sdk` is provided |
| `build_loader` | `loader/build/` | `IdaSdk_ROOT_DIR` | No Hex-Rays dependency |
| `build_all` | `build/` (repo root) | `IdaSdk_ROOT_DIR`, optionally `HexRaysSdk_ROOT_DIR` | Invokes the root `CMakeLists.txt`, builds both targets |

### Argument Summary

| Argument / Option | Type | Applies To | Maps To CMake Variable |
|---|---|---|---|
| `idasdk` (positional) | `str` | all three commands | `-DIdaSdk_ROOT_DIR=<value>` |
| `--hexrays_sdk` | `str` (optional) | `build_plugin`, `build_all` | `-DHexRaysSdk_ROOT_DIR=<value>` |

### Command Mechanics

Each command follows the same pattern [build.py:26-83]():

1. Change into the appropriate working directory.
2. Create a `build/` subdirectory if it does not already exist.
3. Run `cmake ..` with the relevant `-D` flags.
4. Run `cmake --build . --config Release --parallel`.

The `--hexrays_sdk` flag is optional. When omitted, the cmake command is issued without `-DHexRaysSdk_ROOT_DIR`, and Hex-Rays analysis features are not compiled in.

Sources: [build.py:1-93]()

---

## Root `CMakeLists.txt`

[CMakeLists.txt:1-10]() is intentionally minimal. It declares the umbrella project `efiXplorer_all` and delegates to the two subdirectory builds:

```
PROJECT(efiXplorer_all)
ADD_SUBDIRECTORY(plugin)
ADD_SUBDIRECTORY(loader)
```

This file is used only by `build_all`. The `build_plugin` and `build_loader` commands call cmake directly from within the `plugin/` or `loader/` directories, which have their own `CMakeLists.txt` files.

Sources: [CMakeLists.txt:1-10]()

---

## CMake IDA SDK Module (`cmake/FindIdaSdk.cmake`)

`FindIdaSdk.cmake` is the core of the build system. It handles SDK discovery, platform configuration, and provides the public API functions used by both `plugin/CMakeLists.txt` and `loader/CMakeLists.txt`.

For full documentation of this module, see [CMake IDA SDK Integration (#2.1)](#2.1).

### SDK Discovery

[cmake/FindIdaSdk.cmake:21-35]() uses `find_path` to locate the SDK by searching for `include/pro.h`:

| Discovery Method | Value |
|---|---|
| CMake variable | `IdaSdk_ROOT_DIR` |
| Environment variable | `IDASDK_ROOT` |
| Default path (submodule) | `third_party/idasdk/src/` |

Once found, `IdaSdk_INCLUDE_DIRS` is set to `${IdaSdk_DIR}/include`.

### Platform Detection

[cmake/FindIdaSdk.cmake:38-49]() maps the CMake-detected host OS to the IDA SDK preprocessor macro:

| OS | `IdaSdk_PLATFORM` |
|---|---|
| macOS | `__MAC__` |
| Linux | `__LINUX__` |
| Windows | `__NT__` |

Additional definitions applied to all targets: `__X64__`, `__IDP__`, `USE_DANGEROUS_FUNCTIONS`, `USE_STANDARD_FILE_FUNCTIONS`. When building for 64-bit addresses, `__EA64__` is also added.

### Public API Functions

**Function-to-Target Mapping**

```mermaid
graph LR
    subgraph "Public API (FindIdaSdk.cmake)"
        add_ida_plugin["add_ida_plugin(name)"]
        add_ida_loader["add_ida_loader(name)"]
        add_ida_library["add_ida_library(name)"]
        ida_target_link_libraries["ida_target_link_libraries(name)"]
        ida_target_include_directories["ida_target_include_directories(name)"]
        set_ida_target_properties["set_ida_target_properties(name)"]
        ida_install["ida_install()"]
    end

    subgraph "Internal functions"
        _ida_plugin["_ida_plugin(name, ea64, link_script)"]
        _ida_loader["_ida_loader(name, ea64, link_script)"]
        _ida_library["_ida_library(name, ea64)"]
        _ida_common["_ida_common_target_settings(t, ea64)"]
    end

    subgraph "CMake Targets Produced"
        t_plugin32["name.so (ea32 plugin)"]
        t_plugin64["name64.so (ea64 plugin)"]
        t_loader32["name.so (ea32 loader)"]
        t_loader64["name64.so (ea64 loader)"]
        t_lib32["name_ea32 (library)"]
        t_lib64["name_ea64 (library)"]
    end

    add_ida_plugin --> _ida_plugin
    add_ida_loader --> _ida_loader
    add_ida_library --> _ida_library

    _ida_plugin --> _ida_common
    _ida_loader --> _ida_common
    _ida_library --> _ida_common

    _ida_plugin --> t_plugin32 & t_plugin64
    _ida_loader --> t_loader32 & t_loader64
    _ida_library --> t_lib32 & t_lib64
```

Sources: [cmake/FindIdaSdk.cmake:167-271]()

| Function | Purpose | Lines |
|---|---|---|
| `add_ida_plugin(name [NOEA32] [NOEA64])` | Declares a plugin MODULE target; uses `plugins/exports.def` | [cmake/FindIdaSdk.cmake:179-189]() |
| `add_ida_loader(name [NOEA32] [NOEA64])` | Declares a loader MODULE target; uses `ldr/exports.def` | [cmake/FindIdaSdk.cmake:191-201]() |
| `add_ida_library(name [NOEA32] [NOEA64])` | Declares a static library target | [cmake/FindIdaSdk.cmake:167-177]() |
| `ida_target_link_libraries(name ...)` | Links libraries to the appropriate ea32/ea64 variants | [cmake/FindIdaSdk.cmake:203-231]() |
| `ida_target_include_directories(name ...)` | Adds include paths to all ea32/ea64 variants of a target | [cmake/FindIdaSdk.cmake:233-243]() |
| `set_ida_target_properties(name ...)` | Sets CMake target properties on all ea32/ea64 variants | [cmake/FindIdaSdk.cmake:245-255]() |
| `ida_install()` | Installs all ea32/ea64 variants of listed targets | [cmake/FindIdaSdk.cmake:257-271]() |

The `NOEA32` and `NOEA64` flags can suppress generation of a specific address-width variant. Both flags cannot be set simultaneously; `_ida_check_bitness` enforces this at configure time [cmake/FindIdaSdk.cmake:149-153]().

### Target Naming Convention

The `_so` and `_so64` variables [cmake/FindIdaSdk.cmake:38-39]() control how target names are formed:

| Variable | Value (Linux example) | Purpose |
|---|---|---|
| `_so` | `.so` | Suffix for 32-bit address targets |
| `_so64` | `64.so` | Suffix for 64-bit address targets |

A plugin named `efiXplorer` produces targets `efiXplorer.so` (ea32) and `efiXplorer64.so` (ea64) on Linux. On Windows these become `efiXplorer.dll` and `efiXplorer64.dll`.

### Windows Linker Library Resolution

[cmake/FindIdaSdk.cmake:63-76]() contains version-aware logic to locate `ida.lib`. The ea64 function checks for two possible paths to support both IDA SDK 8.4 and 9.0:

| Path | SDK Version |
|---|---|
| `lib/x64_win_vc_64_pro/ida.lib` | idasdk84 |
| `lib/x64_win_vc_64/ida.lib` | idasdk90 |

Sources: [cmake/FindIdaSdk.cmake:51-165]()

---

## Build Flow Summary

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "build.py"
    participant CMake as "cmake"
    participant FindSdk as "FindIdaSdk.cmake"
    participant Compiler as "C++ Compiler"

    Dev->>CLI: "python build.py build_all <idasdk_path>"
    CLI->>CMake: "cmake .. -DIdaSdk_ROOT_DIR=<path>"
    CMake->>FindSdk: "find_package(IdaSdk)"
    FindSdk->>FindSdk: "find_path(IdaSdk_DIR) via IDASDK_ROOT / IdaSdk_ROOT_DIR"
    FindSdk->>CMake: "IdaSdk_DIR, IdaSdk_INCLUDE_DIRS"
    CMake->>CMake: "ADD_SUBDIRECTORY(plugin) + ADD_SUBDIRECTORY(loader)"
    CMake->>FindSdk: "add_ida_plugin(efiXplorer ...)"
    CMake->>FindSdk: "add_ida_loader(efiXloader ...)"
    FindSdk->>Compiler: "MODULE target with platform defs + include dirs"
    Compiler->>Dev: "efiXplorer64.dll/.so/.dylib, efiXloader64.dll/.so/.dylib"
```

Sources: [build.py:61-83](), [CMakeLists.txt:1-10](), [cmake/FindIdaSdk.cmake:21-49]()

---

# Page: CMake IDA SDK Integration

# CMake IDA SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)

</details>



This page documents `cmake/FindIdaSdk.cmake` — the CMake find-module that locates the IDA SDK and exposes the utility functions used to define IDA plugin, loader, and library targets. It covers SDK discovery, platform detection, the dual-architecture target naming convention, and all public CMake functions.

For information about how this module is invoked from the root build system and the Python CLI wrapper, see the [Build System](#2) and [Build CLI Reference](#2.2) pages.

---

## SDK Discovery

`FindIdaSdk.cmake` uses CMake's `find_path` command to locate the SDK root directory. The search is ordered as follows:

[cmake/FindIdaSdk.cmake:21-28]()

| Priority | Mechanism | Details |
|---|---|---|
| 1 | CMake variable | `IdaSdk_ROOT_DIR` passed via `-D` on the configure command |
| 2 | Environment variable | `IDASDK_ROOT` set in the shell environment |
| 3 | Default submodule path | `cmake/../third_party/idasdk/src/` relative to the module file |

The probe file is `include/pro.h`. If it is not found at any of the above locations, CMake halts with the message `"IDA SDK not found, try setting IdaSdk_ROOT_DIR"`.

After a successful find:

- `IdaSdk_DIR` — absolute path to the SDK root (the directory containing `include/pro.h`)
- `IdaSdk_FOUND` — set to `TRUE`
- `IdaSdk_INCLUDE_DIRS` — set to `${IdaSdk_DIR}/include`

[cmake/FindIdaSdk.cmake:29-35]()

---

## Platform Detection

After the SDK is located, the module detects the host OS and sets `IdaSdk_PLATFORM` to the preprocessor symbol IDA expects:

[cmake/FindIdaSdk.cmake:41-49]()

| CMake Condition | `IdaSdk_PLATFORM` Value |
|---|---|
| `APPLE` | `__MAC__` |
| `UNIX` (non-Apple) | `__LINUX__` |
| `WIN32` | `__NT__` |
| anything else | fatal error |

Two shared-library suffix variables are also derived from `CMAKE_SHARED_LIBRARY_SUFFIX`:

[cmake/FindIdaSdk.cmake:38-39]()

- `_so` — the plain platform suffix (`.dll`, `.so`, `.dylib`)
- `_so64` — the ea64 variant, prefixed with `64` (e.g., `64.dll`, `64.so`, `64.dylib`)

These are used when constructing target names for the ea32 and ea64 variants of each module.

---

## Dual-Architecture Target System

IDA plugins and loaders are built in two variants:

- **ea32** — supports 32-bit effective addresses; `__EA64__` is **not** defined
- **ea64** — supports 64-bit effective addresses; `__EA64__` **is** defined

The filename suffix encodes the variant:

**Target naming diagram:**

```mermaid
graph TD
    PublicName["Public logical name\n(e.g. efiXplorer)"]
    ea32Target["CMake target: efiXplorer_so\nOutput filename: efiXplorer.dll/.so/.dylib"]
    ea64Target["CMake target: efiXplorer64_so\nOutput filename: efiXplorer64.dll/.so/.dylib"]
    PublicName --> ea32Target
    PublicName --> ea64Target
```

For libraries defined with `add_ida_library`, the convention is slightly different:

```mermaid
graph TD
    LibName["Public logical name\n(e.g. mylib)"]
    ea32Lib["CMake target: mylib_ea32"]
    ea64Lib["CMake target: mylib_ea64"]
    LibName --> ea32Lib
    LibName --> ea64Lib
```

[cmake/FindIdaSdk.cmake:51-61]()

The `_ida_common_target_settings` internal function applies to every target regardless of variant:

- Adds `${IdaSdk_PLATFORM}`, `__X64__`, `__IDP__`, `USE_DANGEROUS_FUNCTIONS`, `USE_STANDARD_FILE_FUNCTIONS` compile definitions
- Adds `__EA64__` if building the ea64 variant
- Adds `${IdaSdk_INCLUDE_DIRS}` to the include path

---

## Public API

### `add_ida_plugin`

[cmake/FindIdaSdk.cmake:179-189]()

Defines one or both of the ea32 and ea64 plugin module targets.

```
add_ida_plugin(<name> [NOEA32] [NOEA64] <sources...>)
```

| Argument | Effect |
|---|---|
| `NOEA32` | Skip creation of the ea32 variant |
| `NOEA64` | Skip creation of the ea64 variant |
| `<sources...>` | Source files passed to `add_library(MODULE ...)` |

Both `NOEA32` and `NOEA64` together is a fatal error.

Internally calls `_ida_plugin` with the linker export script `plugins/exports.def`.

---

### `add_ida_loader`

[cmake/FindIdaSdk.cmake:191-201]()

Identical structure to `add_ida_plugin` but for loaders. Calls `_ida_loader` with linker export script `ldr/exports.def`.

```
add_ida_loader(<name> [NOEA32] [NOEA64] <sources...>)
```

On Windows, also passes `/EXPORT:LDSC` as a linker option to export the mandatory loader descriptor symbol.

---

### `add_ida_library`

[cmake/FindIdaSdk.cmake:167-177]()

Defines a static or shared helper library as `_ea32` / `_ea64` suffixed targets. Used for code shared between plugin or loader source files.

```
add_ida_library(<name> [NOEA32] [NOEA64] <STATIC|SHARED|...> <sources...>)
```

---

### `ida_target_link_libraries`

[cmake/FindIdaSdk.cmake:203-231]()

Links libraries to both the ea32 and ea64 variants of a named target. Automatically resolves `_ea32` / `_ea64` suffixed targets when an IDA library name is given.

```
ida_target_link_libraries(<name> <libraries...>)
```

If a library item has a `_ea32` or `_ea64` target registered, each variant is wired to the matching architecture's target. Plain (non-IDA) libraries are linked to both.

---

### `ida_target_include_directories`

[cmake/FindIdaSdk.cmake:233-243]()

Adds include directories to all existing variants of a named target (`_so`, `_so64`, `_ea32`, `_ea64`).

```
ida_target_include_directories(<name> [SYSTEM] [BEFORE] <INTERFACE|PUBLIC|PRIVATE> <dirs...>)
```

---

### `set_ida_target_properties`

[cmake/FindIdaSdk.cmake:245-255]()

Sets CMake target properties on all existing variants of a named target.

```
set_ida_target_properties(<name> PROPERTIES <key> <value> ...)
```

---

### `ida_install`

[cmake/FindIdaSdk.cmake:257-271]()

An `install()` wrapper that automatically expands a logical target name into its `_so` and `_so64` concrete targets before calling `install`.

```
ida_install(TARGETS <name> [DESTINATION <dir>] ...)
```

---

## Internal Helper Functions

These functions are prefixed with `_` and are not part of the public API.

| Function | Purpose |
|---|---|
| `_ida_common_target_settings(t ea64)` | Applies compile definitions and include dirs |
| `_ida_plugin(name ea64 link_script ...)` | Creates a MODULE library for a plugin |
| `_ida_loader(name ea64 link_script ...)` | Creates a MODULE library for a loader |
| `_ida_library(name ea64 ...)` | Creates a library with `_ea32`/`_ea64` suffix |
| `_ida_check_bitness()` | Asserts `NOEA32` and `NOEA64` are not both set |
| `_target_link_libraries_win_ea64(t)` | Links `ida.lib` for the ea64 Windows target |
| `_target_link_libraries_win_ea32(t)` | Links `ida.lib` for the ea32 Windows target (idasdk84 only) |

[cmake/FindIdaSdk.cmake:51-165]()

---

## Windows Library Resolution

On Windows, `ida.lib` must be linked explicitly. The path varies by SDK version:

[cmake/FindIdaSdk.cmake:63-71]()

```mermaid
flowchart TD
    A["_target_link_libraries_win_ea64(t)"]
    B{"lib/x64_win_vc_64_pro/ida.lib\nexists?"}
    C["Link x64_win_vc_64_pro/ida.lib\n(idasdk84 layout)"]
    D{"lib/x64_win_vc_64/ida.lib\nexists?"}
    E["Link x64_win_vc_64/ida.lib\n(idasdk90 layout)"]
    F["FATAL_ERROR: ida.lib not found"]
    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
```

The ea32 path (`_target_link_libraries_win_ea32`) unconditionally uses `lib/x64_win_vc_32_pro/ida.lib` and is documented as not applicable for idasdk90 and later.

[cmake/FindIdaSdk.cmake:73-76]()

---

## Unix / macOS Linker Settings

On Unix-like systems, platform-specific linker flags enforce correct symbol visibility.

[cmake/FindIdaSdk.cmake:90-110]()

| Platform | Plugin export symbol | Flags |
|---|---|---|
| macOS | `_PLUGIN` | `-Wl,-flat_namespace -Wl,-undefined,dynamic_lookup -Wl,-exported_symbol,_PLUGIN` |
| Linux | (version script) | `-Wl,--version-script ${IdaSdk_DIR}/plugins/exports.def` |

For loaders on macOS the exported symbol is `_LDSC` instead of `_PLUGIN`.

[cmake/FindIdaSdk.cmake:128-134]()

On all Unix targets, the following warning suppressions are applied: `-Wno-non-virtual-dtor -Wno-varargs`.

---

## Full Variable and Function Reference

### Exported Variables

| Variable | Set by | Description |
|---|---|---|
| `IdaSdk_DIR` | `find_path` | Absolute path to the SDK root |
| `IdaSdk_FOUND` | `find_package_handle_standard_args` | `TRUE` when SDK is located |
| `IdaSdk_INCLUDE_DIRS` | Module | `${IdaSdk_DIR}/include` |
| `IdaSdk_PLATFORM` | Module | One of `__MAC__`, `__LINUX__`, `__NT__` |

### Public Functions

| Function | Produces targets |
|---|---|
| `add_ida_plugin(name ...)` | `name${_so}`, `name${_so64}` |
| `add_ida_loader(name ...)` | `name${_so}`, `name${_so64}` |
| `add_ida_library(name ...)` | `name_ea32`, `name_ea64` |
| `ida_target_link_libraries(name ...)` | modifies existing targets |
| `ida_target_include_directories(name ...)` | modifies existing targets |
| `set_ida_target_properties(name ...)` | modifies existing targets |
| `ida_install(...)` | delegates to `install()` |

Sources: [cmake/FindIdaSdk.cmake:1-272]()

---

# Page: Build CLI Reference

# Build CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.py](build.py)

</details>



This page documents the `build.py` command-line interface: its three subcommands, their arguments, the CMake variables they set, and the working-directory side effects each one produces. For background on how the CMake layer consumes these variables (IDA SDK discovery, platform detection, `add_ida_plugin`/`add_ida_loader` helpers), see [CMake IDA SDK Integration](#2.1). For a description of what each built artifact does at runtime, see [Overview](#1).

---

## Overview

`build.py` is a thin Python wrapper around CMake. It is implemented with the `click` library and exposes a single top-level group (`cli`) containing three subcommands.

[build.py:1-93]()

**Dependency:** the `click` package must be installed in the Python environment before invoking `build.py`.

**Invocation pattern:**

```
python build.py <subcommand> [OPTIONS] IDASDK
```

All three subcommands accept `IDASDK` as a required positional argument. Two of the three also accept an optional `--hexrays_sdk` flag.

---

## Subcommand Summary

| Subcommand | Builds | `IDASDK` required | `--hexrays_sdk` | CMake root |
|---|---|---|---|---|
| `build_plugin` | efiXplorer plugin only | Yes | Optional | `plugin/` |
| `build_loader` | efiXloader only | Yes | No | `loader/` |
| `build_all` | Plugin + Loader | Yes | Optional | repo root |

Sources: [build.py:86-88]()

---

## Argument and Option Reference

### `IDASDK` (positional, required — all subcommands)

The filesystem path to the IDA SDK root directory.

- **CMake variable set:** `-DIdaSdk_ROOT_DIR=<value>`
- **Used by:** all three subcommands

### `--hexrays_sdk` (optional — `build_plugin`, `build_all`)

The filesystem path to the Hex-Rays decompiler SDK root. When supplied, Hex-Rays-based analysis is enabled in the plugin build.

- **CMake variable set:** `-DHexRaysSdk_ROOT_DIR=<value>`
- **Side effect:** prints `[INFO] HexRays analysis will be enabled` to stdout
- **Default:** empty string (Hex-Rays analysis is omitted from the build)

Sources: [build.py:18-41](), [build.py:61-83]()

---

## Subcommand Details

### `build_plugin`

**Purpose:** Build the efiXplorer IDA plugin.

**Signature:**

```
python build.py build_plugin [--hexrays_sdk PATH] IDASDK
```

**Behavior:**

1. Changes working directory to `plugin/`.
2. Creates `plugin/build/` if it does not exist.
3. Changes working directory to `plugin/build/`.
4. Runs CMake configure: `cmake .. -DIdaSdk_ROOT_DIR=<idasdk> [-DHexRaysSdk_ROOT_DIR=<hexrays_sdk>]`
5. Runs CMake build: `cmake --build . --config Release --parallel`

Sources: [build.py:17-41]()

---

### `build_loader`

**Purpose:** Build the efiXloader IDA loader.

**Signature:**

```
python build.py build_loader IDASDK
```

**Behavior:**

1. Changes working directory to `loader/`.
2. Creates `loader/build/` if it does not exist.
3. Changes working directory to `loader/build/`.
4. Runs CMake configure: `cmake .. -DIdaSdk_ROOT_DIR=<idasdk>`
5. Runs CMake build: `cmake --build . --config Release --parallel`

The loader does not support `--hexrays_sdk` because it does not use the Hex-Rays decompiler API.

Sources: [build.py:44-58]()

---

### `build_all`

**Purpose:** Build both the plugin and the loader from the repo root in a single CMake invocation.

**Signature:**

```
python build.py build_all [--hexrays_sdk PATH] IDASDK
```

**Behavior:**

1. Creates `build/` in the repo root if it does not exist.
2. Changes working directory to `build/`.
3. Runs CMake configure against the root `CMakeLists.txt` (which includes both `plugin/` and `loader/` as subdirectories): `cmake .. -DIdaSdk_ROOT_DIR=<idasdk> [-DHexRaysSdk_ROOT_DIR=<hexrays_sdk>]`
4. Runs CMake build: `cmake --build . --config Release --parallel`

The root `CMakeLists.txt` adds both subdirectories, so this is equivalent to running `build_plugin` and `build_loader` against a single combined build tree.

Sources: [build.py:61-83](), [CMakeLists.txt:1-9]()

---

## Argument-to-CMake Variable Mapping

**Diagram: CLI Arguments → CMake Variables**

```mermaid
flowchart TD
    subgraph "build.py CLI"
        A["IDASDK\n(positional argument)"]
        B["--hexrays_sdk\n(optional flag)"]
    end

    subgraph "CMake Configure Command"
        C["\"-DIdaSdk_ROOT_DIR=&lt;value&gt;\""]
        D["\"-DHexRaysSdk_ROOT_DIR=&lt;value&gt;\""]
    end

    subgraph "cmake/FindIdaSdk.cmake"
        E["\"IdaSdk_ROOT_DIR\"\nSDK header resolution"]
        F["\"HexRaysSdk_ROOT_DIR\"\nHex-Rays decompiler headers"]
    end

    A --> C
    B -->|"if non-empty"| D
    C --> E
    D --> F
```

Sources: [build.py:36-40](), [build.py:56-57](), [build.py:78-82]()

---

## Subcommand Working Directory and Build Tree

**Diagram: Subcommand → Working Directory → Build Output**

```mermaid
flowchart LR
    subgraph "build_plugin"
        bp_cwd["cwd: plugin/build/"]
        bp_cmake["cmake .. -DIdaSdk_ROOT_DIR=...\ncmake --build . --config Release --parallel"]
        bp_out["efiXplorer64\n(.dll / .so / .dylib)"]
        bp_cwd --> bp_cmake --> bp_out
    end

    subgraph "build_loader"
        bl_cwd["cwd: loader/build/"]
        bl_cmake["cmake .. -DIdaSdk_ROOT_DIR=...\ncmake --build . --config Release --parallel"]
        bl_out["efiXloader64\n(.dll / .so / .dylib)"]
        bl_cwd --> bl_cmake --> bl_out
    end

    subgraph "build_all"
        ba_cwd["cwd: build/\n(repo root)"]
        ba_cmake["cmake .. -DIdaSdk_ROOT_DIR=...\ncmake --build . --config Release --parallel"]
        ba_out1["efiXplorer64\n(.dll / .so / .dylib)"]
        ba_out2["efiXloader64\n(.dll / .so / .dylib)"]
        ba_cwd --> ba_cmake --> ba_out1
        ba_cmake --> ba_out2
    end
```

Sources: [build.py:29-41](), [build.py:49-58](), [build.py:73-83](), [CMakeLists.txt:8-9]()

---

## Practical Usage Examples

**Build the plugin with Hex-Rays support:**

```sh
python build.py build_plugin --hexrays_sdk /path/to/hexrays_sdk /path/to/idasdk
```

**Build the plugin without Hex-Rays support:**

```sh
python build.py build_plugin /path/to/idasdk
```

**Build the loader only:**

```sh
python build.py build_loader /path/to/idasdk
```

**Build everything (plugin + loader) with Hex-Rays support:**

```sh
python build.py build_all --hexrays_sdk /path/to/hexrays_sdk /path/to/idasdk
```

**Using the bundled submodule as the SDK source (as done in CI):**

```sh
python build.py build_all \
    --hexrays_sdk third_party/idasdk/src \
    third_party/idasdk/src
```

Sources: [build.py:26-41](), [build.py:44-58](), [build.py:70-83]()

---

## Notes on `--hexrays_sdk` Absence

When `--hexrays_sdk` is not supplied, `hexrays_sdk` defaults to an empty string [build.py:22]() and the conditional block [build.py:37-39]() / [build.py:79-81]() is skipped entirely. The CMake configure command will not include `-DHexRaysSdk_ROOT_DIR`, and the Hex-Rays analyser components will be excluded from the plugin build. The loader (`build_loader`) never accepts this flag regardless.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyse.yml](.github/workflows/analyse.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [loader/.clang-format](loader/.clang-format)

</details>



This page documents all third-party dependencies used by the efiXplorer repository. All dependencies are managed as Git submodules and are checked out automatically as part of the standard build and CI workflows. This page covers what each dependency provides, which branch is tracked, its local path, and which component consumes it.

For information on how the IDA SDK is located and wired into CMake targets, see [CMake IDA SDK Integration](#2.1). For how submodules are initialized in CI builds, see [CI/CD Pipeline](#4).

---

## Overview

efiXplorer has three Git submodule dependencies, all declared in [.gitmodules:1-12]().

**Dependency Summary**

| Local Path | Upstream Repository | Branch Tracked | Consumed By |
|---|---|---|---|
| `third_party/idasdk` | `github.com/HexRaysSA/ida-sdk` | `main` | Plugin + Loader |
| `third_party/uefitool` | `github.com/LongSoft/UEFITool` | `new_engine` | Loader only |
| `guids` | `github.com/REhints/guiddb` | `main` | Plugin only |

---

## Dependency Graph

**Figure: Submodule dependencies and their consumers**

```mermaid
graph LR
    subgraph "Git Submodules"
        idasdk["third_party/idasdk\n(HexRaysSA/ida-sdk @ main)"]
        uefitool["third_party/uefitool\n(LongSoft/UEFITool @ new_engine)"]
        guiddb["guids\n(REhints/guiddb @ main)"]
    end

    subgraph "Build Targets"
        plugin["efiXplorer64\n(IDA Plugin)"]
        loader["efiXloader64\n(IDA Loader)"]
    end

    idasdk -->|"IdaSdk_DIR=third_party/idasdk/src\nHeaders + link libraries"| plugin
    idasdk -->|"IdaSdk_DIR=third_party/idasdk/src\nHeaders + link libraries"| loader
    uefitool -->|"Firmware volume / FFS parsing"| loader
    guiddb -->|"GUID lookup database"| plugin
```

Sources: [.gitmodules:1-12](), [.github/workflows/build.yml:15]()

---

## `third_party/idasdk` — IDA Pro SDK

**Upstream:** `github.com/HexRaysSA/ida-sdk`  
**Branch:** `main`  
**Local path:** `third_party/idasdk`

This submodule contains the official IDA Pro SDK distributed by Hex-Rays. It provides the C++ headers and link libraries needed to build both the plugin and the loader as valid IDA binary extensions.

The CMake build system references this submodule via the variable `IdaSdk_DIR`, which is pointed at `third_party/idasdk/src` in all build configurations — in CI [.github/workflows/build.yml:15](), in the analyse workflow [.github/workflows/analyse.yml:29](), and in the CMake integration layer (see [CMake IDA SDK Integration](#2.1)).

The same directory is also passed as `HexRaysSdk_ROOT_DIR`, which enables the Hex-Rays decompiler headers (used by the Hex-Rays-based analyser subsystem of the plugin).

**CMake variables set from this submodule:**

| CMake Variable | Value | Purpose |
|---|---|---|
| `IdaSdk_DIR` | `third_party/idasdk/src` | Locates SDK headers and libraries |
| `HexRaysSdk_ROOT_DIR` | `third_party/idasdk/src` | Enables Hex-Rays decompiler API |

Sources: [.gitmodules:9-12](), [.github/workflows/build.yml:15](), [.github/workflows/analyse.yml:29]()

---

## `third_party/uefitool` — UEFITool

**Upstream:** `github.com/LongSoft/UEFITool`  
**Branch:** `new_engine`  
**Local path:** `third_party/uefitool`

UEFITool is an open-source UEFI firmware image parsing library. The `new_engine` branch provides the parsing engine (as distinct from the Qt-based GUI application found on other branches), which exposes a C++ API for reading and iterating over UEFI firmware volumes, FFS file systems, and individual PE modules.

The efiXloader component (`efiXloader64`) links against this library to extract PE images from raw firmware blobs before handing them off to IDA Pro for disassembly. See [efiXloader](#1.2) for details on how parsed images flow into the analysis pipeline.

Sources: [.gitmodules:5-8](), [README.md:32]()

---

## `guids` — GUID Database

**Upstream:** `github.com/REhints/guiddb`  
**Branch:** `main`  
**Local path:** `guids`

This submodule is a database of UEFI GUIDs maintained by REhints. GUIDs are used extensively throughout UEFI firmware to identify protocols, services, and drivers. The plugin uses this database to resolve raw GUID values encountered during analysis to human-readable names, which is critical for meaningful service function call recovery.

Unlike the other two submodules, `guids` is not a compilable C++ library — it is a data dependency consumed at analysis time by the plugin, not at compile time.

Sources: [.gitmodules:1-4]()

---

## Submodule Initialization

**Figure: Submodule initialization flow during builds**

```mermaid
flowchart TD
    checkout["actions/checkout\n(submodules: true)"]
    manual["git submodule update\n--init --recursive"]

    subgraph "Initialized Submodules"
        s1["third_party/idasdk"]
        s2["third_party/uefitool"]
        s3["guids"]
    end

    cmake["cmake -S . -B build\n-DIdaSdk_DIR=third_party/idasdk/src\n-DHexRaysSdk_ROOT_DIR=third_party/idasdk/src"]

    checkout -->|"build.yml"| s1 & s2 & s3
    manual -->|"analyse.yml"| s1 & s2 & s3
    s1 & s2 & s3 --> cmake
```

Sources: [.github/workflows/build.yml:10-15](), [.github/workflows/analyse.yml:21-30]()

In the build workflow ([.github/workflows/build.yml:10-15]()), submodules are fetched automatically by the `actions/checkout` step via `submodules: true`. In the analyse workflow ([.github/workflows/analyse.yml:27-30]()), submodules are fetched manually with `git submodule update --init --recursive` before the CMake configure step.

---

## Dependency-to-Component Matrix

The table below maps each submodule to the specific role it plays for each efiXplorer component.

| Submodule | efiXplorer Plugin | efiXloader |
|---|---|---|
| `third_party/idasdk` | IDA SDK headers for plugin API; Hex-Rays SDK headers for decompiler API | IDA SDK headers for loader API |
| `third_party/uefitool` | Not used | Firmware volume / FFS parsing engine |
| `guids` | GUID name resolution during analysis | Not used |

Sources: [.gitmodules:1-12](), [.github/workflows/build.yml:1-62]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyse.yml](.github/workflows/analyse.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [loader/.clang-format](loader/.clang-format)

</details>



This page documents the two GitHub Actions workflows that automate building and static analysis for the efiXplorer repository. It covers trigger conditions, runner environments, build commands, uploaded artifacts, and the CodeQL analysis configuration.

For details on the CMake build system these workflows invoke, see [Build System](#2). For information on the Git submodules that are checked out as part of the pipeline, see [External Dependencies](#3).

---

## Overview

The repository contains two workflows under `.github/workflows/`:

| File | Name | Trigger | Purpose |
|---|---|---|---|
| `.github/workflows/build.yml` | `build` | Any push to any branch | Compile plugin and loader on all three platforms; upload artifacts |
| `.github/workflows/analyse.yml` | `analyse` | Push to `master` branch only | Run CodeQL static analysis on C++ sources |

---

## Build Workflow (`build.yml`)

**Trigger:** `on: push` — fires on every push, regardless of branch.

The workflow defines three independent jobs, one per platform. Each job runs the same two CMake commands but on a different runner, producing a different shared library extension.

[.github/workflows/build.yml:1-63]()

### Per-Job Structure

Every job follows identical steps:

1. **Checkout** — `actions/checkout` with `submodules: true`, which recursively initializes all entries in `.gitmodules`.
2. **Configure and build** — invokes CMake with the bundled IDA SDK submodule as both `IdaSdk_DIR` and `HexRaysSdk_ROOT_DIR`.
3. **Upload artifacts** — uploads both the plugin and the loader as separate named artifacts.

The CMake invocation used in all three jobs is:

```
cmake -S . -B build -DIdaSdk_DIR=third_party/idasdk/src -DHexRaysSdk_ROOT_DIR=third_party/idasdk/src
cmake --build build --config Release --parallel
```

[.github/workflows/build.yml:14-16]()

### Platform Matrix

**Figure 1 — Build Workflow: Jobs and Artifacts**

```mermaid
flowchart TD
    push["git push (any branch)"]
    push --> W["build.yml"]

    W --> J1["build-windows\nruns-on: windows-latest"]
    W --> J2["build-linux\nruns-on: ubuntu-latest"]
    W --> J3["build-macos\nruns-on: macos-latest"]

    J1 --> C1["cmake configure + build"]
    J2 --> C2["cmake configure + build"]
    J3 --> C3["cmake configure + build"]

    C1 --> A1a["efiXplorer64.dll\nbuild/plugin/Release/efiXplorer64.dll"]
    C1 --> A1b["efiXloader64.dll\nbuild/loader/Release/efiXloader64.dll"]

    C2 --> A2a["efiXplorer64.so\nbuild/plugin/efiXplorer64.so"]
    C2 --> A2b["efiXloader64.so\nbuild/loader/efiXloader64.so"]

    C3 --> A3a["efiXplorer64.dylib\nbuild/plugin/efiXplorer64.dylib"]
    C3 --> A3b["efiXloader64.dylib\nbuild/loader/efiXloader64.dylib"]
```

Sources: [.github/workflows/build.yml:6-62]()

### Artifact Reference Table

| Job | Runner | Plugin Artifact | Plugin Path | Loader Artifact | Loader Path |
|---|---|---|---|---|---|
| `build-windows` | `windows-latest` | `efiXplorer64.dll` | `build/plugin/Release/efiXplorer64.dll` | `efiXloader64.dll` | `build/loader/Release/efiXloader64.dll` |
| `build-linux` | `ubuntu-latest` | `efiXplorer64.so` | `build/plugin/efiXplorer64.so` | `efiXloader64.so` | `build/loader/efiXloader64.so` |
| `build-macos` | `macos-latest` | `efiXplorer64.dylib` | `build/plugin/efiXplorer64.dylib` | `efiXloader64.dylib` | `build/loader/efiXloader64.dylib` |

Note that Windows places build outputs under a `Release/` subdirectory (due to MSVC multi-config generator behavior), while Linux and macOS emit artifacts directly into the build directory.

[.github/workflows/build.yml:17-62]()

---

## Analyse Workflow (`analyse.yml`)

**Trigger:** `on: push` filtered to `branches: [master]` — fires only when commits land on `master`.

[.github/workflows/analyse.yml:1-5]()

This workflow contains a single job, `analyse-all`, running on `ubuntu-latest`. It uses a matrix with a single entry (`language: ["cpp"]`), which means CodeQL analyzes the C++ codebase.

### Permissions

The job requests elevated GitHub token scopes:

| Permission | Level |
|---|---|
| `actions` | `read` |
| `contents` | `read` |
| `security-events` | `write` |

The `security-events: write` permission is required for CodeQL to publish results to the GitHub Security tab.

[.github/workflows/analyse.yml:11-14]()

### Job Steps

**Figure 2 — Analyse Workflow: Step Sequence**

```mermaid
flowchart TD
    push_master["git push to master"]
    push_master --> AW["analyse.yml\njob: analyse-all\nruns-on: ubuntu-latest"]

    AW --> S1["checkout repository\nactions/checkout@08c6903"]
    S1 --> S2["initialise CodeQL\ngithub/codeql-action/init\nlanguages: cpp"]
    S2 --> S3["autobuild\ngit submodule update --init --recursive\ncmake -S . -B build ...\ncmake --build build --config Release --parallel"]
    S3 --> S4["analyse with CodeQL\ngithub/codeql-action/analyze"]
    S4 --> Result["Security findings\npublished to GitHub\nSecurity tab"]
```

Sources: [.github/workflows/analyse.yml:19-32]()

### Key Differences from the Build Workflow

The autobuild step in `analyse.yml` differs from the build workflow's checkout-based submodule initialization in one important way: it explicitly runs `git submodule update --init --recursive` in the shell rather than relying on the `submodules: true` parameter of `actions/checkout`. This is the pattern required by the CodeQL autobuild action.

[.github/workflows/analyse.yml:27-30]()

The CMake invocation is otherwise identical to the build workflow:

```
cmake -S . -B build -DIdaSdk_DIR=third_party/idasdk/src -DHexRaysSdk_ROOT_DIR=third_party/idasdk/src
cmake --build build --config Release --parallel
```

---

## Workflow Comparison

**Figure 3 — Trigger Conditions and Scope**

```mermaid
flowchart LR
    any_push["Push to any branch"]
    master_push["Push to master"]

    any_push --> BW["build.yml\nbuild-windows\nbuild-linux\nbuild-macos"]
    master_push --> AW["analyse.yml\nanalyse-all (cpp)"]

    BW --> artifacts["6 artifacts uploaded\n(.dll / .so / .dylib\nfor plugin and loader)"]
    AW --> codeql["CodeQL SARIF results\ngithub/codeql-action/analyze"]
```

Sources: [.github/workflows/build.yml:3-5](), [.github/workflows/analyse.yml:3-5]()

| Attribute | `build.yml` | `analyse.yml` |
|---|---|---|
| Trigger | Any push | Push to `master` only |
| Runners | Windows, Linux, macOS | Linux only |
| Submodule init | `submodules: true` in checkout | `git submodule update --init --recursive` |
| Build command | `cmake` configure + build | `cmake` configure + build (inside autobuild) |
| Outputs | Uploaded `.dll`/`.so`/`.dylib` artifacts | CodeQL security findings |
| `fail-fast` | N/A (no matrix) | `false` |

---

## Pinned Action Versions

All actions in both workflows reference pinned commit SHAs rather than mutable version tags. This is a supply-chain security practice that prevents unintended changes from upstream action updates.

| Action | Pinned SHA |
|---|---|
| `actions/checkout` | `08c6903cd8c0fde910a37f88322edcfb5dd907a8` |
| `actions/upload-artifact` | `ea165f8d65b6e75b540449e92b4886f43607fa02` |
| `github/codeql-action/init` | `d3678e237b9c32a6c9bffb3315c335f976f3549f` |
| `github/codeql-action/analyze` | `d3678e237b9c32a6c9bffb3315c335f976f3549f` |

Sources: [.github/workflows/build.yml:10-11](), [.github/workflows/build.yml:17-18](), [.github/workflows/analyse.yml:21-22](), [.github/workflows/analyse.yml:24-25](), [.github/workflows/analyse.yml:32]()