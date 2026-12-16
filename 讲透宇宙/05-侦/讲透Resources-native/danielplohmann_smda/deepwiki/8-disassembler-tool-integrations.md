<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 8 Disassembler Tool Integrations · fetched 2026-11-16 -->

# Disassembler Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [export.py](export.py)
- [src/smda/export/BackendInterface.py](src/smda/export/BackendInterface.py)
- [src/smda/export/Exporter.py](src/smda/export/Exporter.py)
- [src/smda/export/__init__.py](src/smda/export/__init__.py)
- [src/smda/ida/BackendInterface.py](src/smda/ida/BackendInterface.py)
- [tests/testExporter.py](tests/testExporter.py)

</details>



This page provides an overview of how SMDA integrates with interactive disassemblers, specifically IDA Pro and Binary Ninja. These integrations allow SMDA to either consume analysis results from these tools to generate `DisassemblyResult` (`SmdaReport`) objects or to feed SMDA's own analysis back into them. The core of this functionality relies on a generic `Exporter` and `BackendInterface` abstraction, which provides a standardized way to interact with different disassembler environments [src/smda/export/Exporter.py:22-35](), [src/smda/export/BackendInterface.py:1-45]().

This document serves as a high-level parent page. For in-depth technical details, please refer to the dedicated child pages:
*   [IdaExporter and Report Construction](#8.1) — Covers `IdaExporter`'s functionality, including `analyzeBuffer` from IDA databases, AArch64 macro-head splitting, reference anchoring, computed import slots, and timeout callbacks, as well as exporter reuse.
*   [IdaInterface Compatibility and CLI Scripts](#8.2) — Discusses `IdaInterface` SDK compatibility (`idapython` vs. `ida_domain`), `segment_mapping`, and the `export.py`, `ida_analyze.py`, and `ida_domain_export.py` workflows.
*   [Binary Ninja Integration](#8.3) — Details `BinjaExporter` and `BinjaInterface`, focusing on exporting Binary Ninja analysis to SMDA reports and feeding SMDA-recovered functions back into Binary Ninja, along with the `binja_export.py` and `binja_analyze.py` scripts and their tests.

Sources: [src/smda/export/Exporter.py:22-35](), [src/smda/export/BackendInterface.py:1-45]()

## Generic Exporter and BackendInterface Abstraction

SMDA employs a generic `Exporter` class [src/smda/export/Exporter.py:22-35]() and a `BackendInterface` abstract base class [src/smda/export/BackendInterface.py:1-45]() to decouple core SMDA analysis logic from specific disassembler environments. This abstraction allows SMDA to interact with various interactive disassemblers by implementing the `BackendInterface` contract for each target tool.

The `Exporter` class takes a `SmdaConfig` instance and an implementation of `BackendInterface` during initialization [src/smda/export/Exporter.py:25-34](). This design ensures that the conversion of external disassembler state into an `SmdaReport` remains consistent, while tool-specific data retrieval is handled entirely by backend implementations [src/smda/export/BackendInterface.py:7-45]().

Title: Exporter and BackendInterface Architecture
```mermaid
graph TD
    BackendInterface["BackendInterface (src/smda/export/BackendInterface.py)"] --> Exporter["Exporter (src/smda/export/Exporter.py)"]
    Exporter --> DisassemblyResult["DisassemblyResult (src/smda/DisassemblyResult.py)"]
    DisassemblyResult --> SMDACore["Disassembler (src/smda/Disassembler.py)"]

    style BackendInterface fill:#fff,stroke:#333,stroke-width:2px
    style Exporter fill:#fff,stroke:#333,stroke-width:2px
    style DisassemblyResult fill:#fff,stroke:#333,stroke-width:2px
    style SMDACore fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/smda/export/Exporter.py:22-35](), [src/smda/export/BackendInterface.py:1-45]()

## IDA Pro Integration

The IDA Pro integration enables SMDA to leverage IDA Pro's analysis results to generate standard `SmdaReport` objects. This bridge is essential for workflows requiring SMDA's structured output format while utilizing IDA's manual analysis or proprietary architecture support.

The integration consists of an SDK compatibility layer (`IdaInterface`) that abstracts different IDA versions [tests/testIdaInterface.py:12-21](), an exporter (`IdaExporter`) that translates database structures into SMDA data models [src/smda/export/Exporter.py:22-35](), and scripts for interactive and headless workflows. The `IdaInterface` facade selects the appropriate backend (`Ida84Interface`, `Ida85Interface`, or `IdaDomainInterface`) based on the detected runtime SDK version [src/smda/export/Exporter.py:25-30](), [tests/testIdaInterface.py:12-39]().

Title: IDA Integration and Code Entity Relationships
```mermaid
graph TD
    IDB["IDA Database"] --> Ida84Interface["Ida84Interface (src/smda/ida/IdaIdapythonInterface.py)"]
    IDB --> Ida85Interface["Ida85Interface (src/smda/ida/IdaIdapythonInterface.py)"]
    IDB --> IdaDomainInterface["IdaDomainInterface (src/smda/ida/IdaDomainInterface.py)"]

    Ida84Interface --> IdaInterface["IdaInterface (src/smda/ida/IdaInterface.py)"]
    Ida85Interface --> IdaInterface
    IdaDomainInterface --> IdaInterface

    IdaInterface --> IdaExporter["IdaExporter (src/smda/ida/IdaExporter.py)"]
    IdaExporter --> DisassemblyResult["DisassemblyResult (src/smda/DisassemblyResult.py)"]

    style Ida84Interface fill:#fff,stroke:#333,stroke-width:2px
    style Ida85Interface fill:#fff,stroke:#333,stroke-width:2px
    style IdaDomainInterface fill:#fff,stroke:#333,stroke-width:2px
    style IdaInterface fill:#fff,stroke:#333,stroke-width:2px
    style IdaExporter fill:#fff,stroke:#333,stroke-width:2px
    style DisassemblyResult fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/smda/export/Exporter.py:22-35](), [src/smda/ida/IdaIdapythonInterface.py:1-1](), [src/smda/ida/IdaDomainInterface.py:1-1]()

### IdaExporter Overview

The `IdaExporter` class iterates through an open IDA database to collect functions, basic blocks, and instructions. Rather than running recursive disassembly, it wraps IDA's analysis results into SMDA's internal representation [src/smda/export/Exporter.py:120-137]().

Key architectural components handled by the exporter include:
*   **Macro-Head Splitting**: Splitting combined AArch64 instructions into discrete 4-byte instructions [src/smda/export/Exporter.py:55-96]().
*   **Reference Anchoring**: Correctly anchoring code references to the specific instruction within a split macro-head from which the reference originates [src/smda/export/Exporter.py:55-96]().
*   **Computed Import Slots**: Identifying and recording import slots loaded into registers but not directly called [src/smda/export/Exporter.py:120-137]().
*   **Timeout & Interruption**: Polling analysis timeouts during buffer translation via `cb_analysis_timeout` [src/smda/export/Exporter.py:120-137]().
*   **Exporter Reuse**: Ensuring a single `IdaExporter` instance can process multiple databases sequentially without leaking state [src/smda/export/Exporter.py:120-137]().

For detailed implementation logic, see [IdaExporter and Report Construction](#8.1).
Sources: [src/smda/export/Exporter.py:55-137]()

### IdaInterface and Scripting Overview

`IdaInterface` operates as a singleton facade that resolves the correct backend depending on the detected runtime SDK version [src/smda/export/Exporter.py:25-34](). The IDAPython interfaces provide implementations for older versions, while `IdaDomainInterface` supports newer versions via the `ida_domain` API.

Title: IDA Scripting and Execution Flow
```mermaid
graph TD
    CLI_EXPORT["export.py (export.py)"] --> Disassembler["Disassembler (src/smda/Disassembler.py)"]
    Disassembler --> IdaInterface["IdaInterface (src/smda/ida/IdaInterface.py)"]
    IdaInterface --> IdaExporter["IdaExporter (src/smda/ida/IdaExporter.py)"]
    IdaExporter --> SmdaReportJSON["DisassemblyResult (src/smda/DisassemblyResult.py)"]

    style CLI_EXPORT fill:#fff,stroke:#333,stroke-width:2px
    style Disassembler fill:#fff,stroke:#333,stroke-width:2px
    style IdaInterface fill:#fff,stroke:#333,stroke-width:2px
    style IdaExporter fill:#fff,stroke:#333,stroke-width:2px
    style SmdaReportJSON fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [export.py:20-34](), [src/smda/export/Exporter.py:22-35]()

SMDA provides integration scripts to interact with IDA:
*   `export.py`: An interactive script designed to be run within IDA Pro, exporting the current IDB to a JSON `SmdaReport` [export.py:20-34]().
*   `ida_domain_export.py`: A CLI script for headless IDA exports, leveraging programmatic access [export.py:1-4]().
*   `ida_analyze.py`: An interactive script to run SMDA's analysis within IDA Pro and augment the database with recovered functions and names.

For detailed SDK compatibility matrices and headless workflows, see [IdaInterface Compatibility and CLI Scripts](#8.2).
Sources: [export.py:1-34](), [src/smda/export/Exporter.py:22-35]()

## Binary Ninja Integration

SMDA provides integration with Binary Ninja, allowing for the export of Binary Ninja's analysis results into `SmdaReport` format and the ability to feed SMDA's recovered functions back into a Binary Ninja view. This integration is handled by specialized exporter and interface components.

Title: Binary Ninja Integration Flow
```mermaid
graph TD
    BN_BV["BinaryView (Binary Ninja)"] --> BinjaInterface["BinjaInterface"]
    BinjaInterface --> BinjaExporter["BinjaExporter"]
    BinjaExporter --> SmdaReport["DisassemblyResult (src/smda/DisassemblyResult.py)"]
    SmdaReport --> BN_BV_AUGMENT["BinaryView (Augmented by SMDA)"]

    style BN_BV fill:#fff,stroke:#333,stroke-width:2px
    style BinjaInterface fill:#fff,stroke:#333,stroke-width:2px
    style BinjaExporter fill:#fff,stroke:#333,stroke-width:2px
    style SmdaReport fill:#fff,stroke:#333,stroke-width:2px
    style BN_BV_AUGMENT fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/smda/export/Exporter.py:22-35]()

SMDA provides primary scripts for Binary Ninja integration:
*   `binja_export.py`: Exports Binary Ninja's analysis of a given binary or `.bndb` file into a `.smda` report.
*   `binja_analyze.py`: Runs SMDA's disassembly engine on the open Binary Ninja view and pushes recovered functions and names back into the database.

For a detailed explanation of the Binary Ninja integration, including the structure of `BinjaInterface` and the usage of the CLI scripts, see [Binary Ninja Integration](#8.3).
Sources: [src/smda/export/Exporter.py:22-35]()

---

