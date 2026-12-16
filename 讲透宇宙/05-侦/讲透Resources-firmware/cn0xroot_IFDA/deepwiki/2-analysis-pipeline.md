<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 2 Analysis Pipeline · fetched 2026-11-16 -->

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/model.py](ifda/model.py)
- [ifda/pipeline.py](ifda/pipeline.py)

</details>



The IFDA analysis pipeline is a multi-stage orchestration engine defined in `ifda/pipeline.py`. It is designed to transform raw firmware artifacts—ranging from a single ELF binary to a fully extracted filesystem—into a structured `AnalysisReport`. 

The pipeline handles the transition from low-level binary parsing and disassembly to high-level vulnerability correlation and inventory generation. It is built to be resilient; failure in one stage (e.g., a specific binary failing to disassemble) does not halt the overall analysis of the target [ifda/pipeline.py:61-63]().

## Pipeline Orchestration

The entry point for the analysis is the `analyze()` function [ifda/pipeline.py:110-120](). It coordinates the sequence of execution and reports progress back to the Go service layer via a progress callback [ifda/pipeline.py:122-127]().

### System Flow Overview

The following diagram illustrates how data flows from the target input through the internal Python modules to produce the final data model.

**Analysis Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        TARGET["Target (Dir/ELF)"]
    end

    subgraph "ifda/pipeline.py [Orchestrator]"
        ITER["iter_binaries()"]
        UNIT["_analyze_unit()"]
        REPORT["AnalysisReport"]
    end

    subgraph "Core Subsystems"
        LOADER["ifda/loader/elf.py"]
        RE["ifda/re/disasm.py"]
        VULN["ifda/vuln/"]
        INV["ifda/inventory/"]
    end

    TARGET --> ITER
    ITER --> UNIT
    UNIT --> LOADER
    UNIT --> RE
    UNIT --> VULN
    
    UNIT --> REPORT
    INV --> REPORT
    VULN --> REPORT
```
Sources: [ifda/pipeline.py:110-210](), [ifda/model.py:218-241]()

## Execution Stages

The pipeline executes in a specific sequence to ensure that later stages (like cross-binary taint analysis) have the necessary metadata from earlier stages (like individual binary disassembly).

| Sequence | Stage | Description | Code Entity |
| :--- | :--- | :--- | :--- |
| 1 | **Enumeration** | Identifies all ELF files and scripts in the target. | `iter_binaries` [ifda/pipeline.py:86-108]() |
| 2 | **Unit Analysis** | Per-binary loading, mitigation detection, and disassembly. | `_analyze_unit` [ifda/pipeline.py:51-83]() |
| 3 | **Local Vuln** | Detection of dangerous functions and intra-binary taint. | `detect_taint_paths` [ifda/pipeline.py:76]() |
| 4 | **Global Analysis** | Cross-binary taint tracking and CVE correlation. | `detect_cross_binary_taint` [ifda/pipeline.py:151]() |
| 5 | **Inventory** | Secret scanning, BusyBox auditing, and service ID. | `scan_secrets` [ifda/pipeline.py:177]() |
| 6 | **Enrichment** | (Optional) Ghidra-based pseudocode generation. | `enrich_with_decompilation` [ifda/pipeline.py:204]() |

### Stage Linkage and Entity Mapping

The pipeline bridges the gap between raw files on disk and the `AnalysisReport` object by populating specialized dataclasses from `ifda/model.py`.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class AnalysisReport {
        +List~BinaryInfo~ binaries
        +List~Finding~ findings
        +List~FileEntry~ files
    }
    class BinaryInfo {
        +Mitigations mitigations
        +List~Function~ functions
        +List~Symbol~ symbols
    }
    class Finding {
        +String id
        +Severity severity
        +List~Evidence~ evidence
        +String pseudocode
    }
    class Evidence {
        +String binary
        +Int address
        +String snippet
    }

    AnalysisReport *-- BinaryInfo
    AnalysisReport *-- Finding
    BinaryInfo *-- Function
    Finding *-- Evidence
```
Sources: [ifda/model.py:72-140](), [ifda/model.py:218-241]()

## Major Subsystems

Detailed documentation for each phase of the pipeline is available in the following child pages:

### [ELF Loading & Binary Reverse Engineering](#2.1)
Covers the `load_elf` [ifda/loader/elf.py]() and `disassemble` [ifda/re/disasm.py]() logic. It explains how IFDA handles multi-architecture disassembly (Capstone), function boundary recovery, and exploit mitigation detection (NX, Canary, PIE) via `detect_mitigations` [ifda/re/mitigations.py]().

### [Vulnerability Detection](#2.2)
Focuses on the detection logic in `ifda/vuln/`. This includes intra-binary taint analysis, cross-binary call graph linking [ifda/vuln/crossbinary.py](), and CVE correlation using `cve-bin-tool` [ifda/vuln/cve_bin_tool.py]().

### [Inventory & Firmware Metadata](#2.3)
Describes the `FR-INV` phase. It details how IFDA extracts firmware metadata, including secret scanning [ifda/inventory/secrets.py](), BusyBox applet auditing [ifda/inventory/busybox_audit.py](), and network service identification.

### [Script & Filesystem Analysis](#2.4)
Explains the analysis of non-compiled files. This includes shell script command injection detection [ifda/scripts/shell.py]() and filesystem-level security checks (setuid bits, weak permissions) in `ifda/fs/hardening.py`.

### [Ghidra Decompile Enrichment](#2.5)
An optional post-processing stage. If enabled via the `--decompile` flag [ifda/pipeline.py:118](), the pipeline invokes Ghidra in headless mode to populate the `pseudocode` field of `Finding` objects [ifda/model.py:118]().

Sources: [ifda/pipeline.py:1-210](), [ifda/model.py:1-241]()

---

