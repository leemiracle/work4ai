<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



AOTopsy is a static Dart/Flutter AOT snapshot analyzer and decompiler that processes `libapp.so`—the compiled Dart code contained within a Flutter release APK or bundle—without requiring a running Dart VM, SDK compilation, or runtime execution fallbacks [README.md:7](). 

The system treats the Dart AOT snapshot as a deterministic binary grammar, parsing container ELF headers, snapshot regions, and cluster object graphs to recover function names, class layouts, call graphs, behavioral signals, and readable pseudocode [README.md:7](), [README.md:57-59]().

## High-Level Architecture and Package Responsibilities

The codebase is organized into modular packages separating front-half snapshot ingestion, core analysis pipelines, architecture-specific disassembly, type tracking, behavioral signaling, and decompilation [ARCHITECTURE.md:5-38](). 

### Architecture and Package Flow
```mermaid
flowchart TD
    CLI["cmd/aotopsy"] --> ANALYSIS["internal/analysis"]
    ANALYSIS --> ELFX["internal/elfx"]
    ANALYSIS --> SNAP["internal/snapshot"]
    ANALYSIS --> CLUST["internal/cluster"]
    ANALYSIS --> DISASM["internal/disasm"]
    ANALYSIS --> TT["internal/typetrack"]
    ANALYSIS --> SIG["internal/signal"]
    ANALYSIS --> OUT["internal/output"]
    ANALYSIS --> DEC["internal/decompiler"]
    DISASM --> ARCHARM["internal/arch/arm64"]
    DISASM --> ARCHX86["internal/arch/x86"]
    DISASM --> SDK["internal/sdk"]
    DISASM --> VMT["internal/vmtables"]
```
Sources: [ARCHITECTURE.md:9-31]()

- **Front Half**: `internal/elfx` handles ELF validation and symbol extraction, `internal/snapshot` manages version profiles and region offsets, and `internal/cluster` executes two-phase cluster deserialization (`cluster_alloc` and `cluster_fill`) [ARCHITECTURE.md:34]().
- **Analysis Engine**: `internal/analysis` orchestrates pipeline execution. It delegates disassembly to `internal/disasm`, whole-program type inference to `internal/typetrack`, behavioral classification to `internal/signal`, and stub resolution to `internal/naming` [ARCHITECTURE.md:35]().
- **Decompiler Backend**: `internal/decompiler` lifts native machine code into SSA-based AST structures, producing architecture-neutral Dart pseudocode and full-project source trees [ARCHITECTURE.md:36]().
- **Outputs & Integrations**: `internal/output` and `internal/render` generate JSONL schemas, SARIF 2.1.0 records, and HTML/DOT visual graphs [ARCHITECTURE.md:37]().

Sources: [README.md:57-104](), [ARCHITECTURE.md:1-38]()

## Supported Dart Versions and Architectures

AOTopsy provides explicit format modeling and version-specific parsing across a wide release spectrum:

- **Architectures**: Full support for **ARM64** (`internal/arch/arm64`) and **x86_64** (`internal/arch/x86`) instruction sets [README.md:23](), [ARCHITECTURE.md:22-23]().
- **Dart Versions**: Covers **Dart 2.10 through 3.13** (with 3.13.2 as the stable frontier), validated across a regression test corpus of 93 distinct sample builds [README.md:23]().

Sources: [README.md:23](), [ARCHITECTURE.md:69]()

## Core Capabilities and Accuracy Metrics

AOTopsy recovers structured metadata directly from binary artifacts while maintaining strict verification gates:

| Capability / Metric | Value / Description |
|---------------------|---------------------|
| **Function Names** | Original Dart function names mapped via snapshot tables and ELF symbol tables [README.md:15]() |
| **Class Structures** | Field names, byte offsets, and inheritance chains [README.md:16]() |
| **Call Graphs** | Direct (`BL`) and indirect (`BLR`/dispatch) call edges with provenance [README.md:17]() |
| **String References** | Object pool string literal mappings per function [README.md:18]() |
| **Behavioral Signals** | Keyword and heuristic classifiers for security-relevant patterns (crypto, networking, webview) [README.md:19]() |
| **Pseudocode Generation** | Architecture-neutral decompiled output from ARM64 or x86_64 machine code [README.md:20]() |
| **Name-Recovery Agreement** | **90.2%** overall agreement against external ELF `.symtab` ground truth across 44 reference builds [README.md:32]() |
| **Decompiler Validity** | **100%** valid Dart syntax compliance on test quality corpuses (`TestDecompileQualityCorpus`) [README.md:33]() |
| **Fabrication Rate** | **0%** (strict anti-guessing rules: unknown symbols and types render explicitly as `indirectCall`, `<unknown>`, or `dynamic`) [README.md:34]() |

Sources: [README.md:11-44]()

## Pipeline Execution Overview

```mermaid
flowchart LR
    subgraph FrontHalf["Shared Front Half"]
        A["internal/elfx"] --> B["internal/snapshot"]
        B --> C["internal/cluster"]
    end
    subgraph Backends["Backends"]
        C --> D1["internal/disasm (ARM64)"]
        C --> D2["internal/disasm (x86_64)"]
        D1 --> E1["internal/signal"]
        D2 --> E2["internal/signal"]
    end
    subgraph Decompiler["Decompiler Engine"]
        C --> G["internal/decompiler"]
        G --> H["Pseudocode Emission"]
    end
```
Sources: [README.md:83-103]()

## Child Pages

For more detailed technical documentation, consult the child pages:
- **1.1 Getting Started and Installation**: Building via the `Makefile`, binary installation paths (`~/.aotopsy`), Ghidra/IDA asset layouts, and GoReleaser artifacts [CHANGELOG.md:19-38]().
- **1.2 Analysis Pipeline Walkthrough**: End-to-end flow from ELF ingestion through the 10-step `LoadSnapshot` loader and processing stages in `internal/analysis` [ARCHITECTURE.md:43-54]().
- **1.3 Project History and Roadmap**: Version progression, the `1.3-1.6` modularization refactoring cycle, known hard AOT limitations, and contributor conventions [CHANGELOG.md:8-112]().

Sources: [CHANGELOG.md:8-112](), [README.md:45-56](), [ARCHITECTURE.md:41-101]()

---

