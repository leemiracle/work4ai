<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/efiXplorer · extra page Analysis Pipeline · fetched 2026-11-16 -->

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

