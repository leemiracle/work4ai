<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 1 SMDA Overview · fetched 2026-11-16 -->

# SMDA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/smda/Disassembler.py](src/smda/Disassembler.py)
- [src/smda/SmdaConfig.py](src/smda/SmdaConfig.py)
- [src/smda/__init__.py](src/smda/__init__.py)
- [tests/testDisassemblerReuse.py](tests/testDisassemblerReuse.py)
- [tests/testPartialObjectFormatting.py](tests/testPartialObjectFormatting.py)

</details>



SMDA is a minimalist recursive disassembler library optimized for accurate **Control Flow Graph (CFG)** recovery from memory dumps and binary files [README.md:9-10](). It is built on top of the [Capstone](https://www.capstone-engine.org/) engine and focuses on high-precision function boundary detection and reference resolution, even in the presence of obfuscation or partial memory captures [README.md:9-10](), [README.md:36-37](). The current package version is `5.0.2` [src/smda/__init__.py:3]().

The project supports multiple input formats (PE, ELF, Mach-O, DEX) and provides native backends for various architectures, including x86/x64, AArch64, ARM (32-bit), CIL (.NET), and Dalvik (Android) [README.md:10-12](), [CHANGELOG.md:90-117]().

Sources: [README.md:9-12](), [README.md:36-37](), [src/smda/__init__.py:3](), [CHANGELOG.md:90-117]()

## Primary Use Cases

*   **Memory Dump Analysis**: Recovering CFGs from arbitrary memory dumps where standard file headers might be missing or corrupted [README.md:9-10]().
*   **Malware Analysis**: High-precision disassembly that handles common anti-analysis techniques like tail-calls and gap functions [README.md:22-26]().
*   **Batch Processing**: Efficiently processing large corpora of binaries using parallel execution and memory budgeting [README.md:127-139](), [src/smda/SmdaConfig.py:31-33]().
*   **Binary Synthesis**: Reconstructing valid executable files (PE, ELF, Mach-O) from disassembled reports.

Sources: [README.md:9-10](), [README.md:22-26](), [README.md:127-139](), [src/smda/SmdaConfig.py:31-33]()

## System Architecture

The following diagram bridges natural language concepts ("Input", "Configuration", "Output") to specific code entities within the SMDA codebase.

### Component Relationship Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["BinaryFileOrMemoryDump"]
        Output["CFGReport"]
        Config["UserSettings"]
    end

    subgraph "Code Entity Space"
        Disassembler["Disassembler (src/smda/Disassembler.py)"]
        SmdaConfig["SmdaConfig (src/smda/SmdaConfig.py)"]
        FileLoader["FileLoader (src/smda/utility/FileLoader.py)"]
        IntelDisassembler["IntelDisassembler (src/smda/intel/IntelDisassembler.py)"]
        AArch64Disassembler["AArch64Disassembler (src/smda/aarch64/AArch64Disassembler.py)"]
        ArmDisassembler["ArmDisassembler (src/smda/arm/ArmDisassembler.py)"]
        CilDisassembler["CilDisassembler (src/smda/cil/CilDisassembler.py)"]
        DalvikDisassembler["DalvikDisassembler (src/smda/dalvik/DalvikDisassembler.py)"]
        SmdaReport["SmdaReport (src/smda/common/SmdaReport.py)"]
    end

    Input --> FileLoader
    Config --> SmdaConfig
    SmdaConfig --> Disassembler
    FileLoader --> Disassembler
    Disassembler --> IntelDisassembler
    Disassembler --> AArch64Disassembler
    Disassembler --> ArmDisassembler
    Disassembler --> CilDisassembler
    Disassembler --> DalvikDisassembler
    IntelDisassembler --> SmdaReport
    AArch64Disassembler --> SmdaReport
    ArmDisassembler --> SmdaReport
    CilDisassembler --> SmdaReport
    DalvikDisassembler --> SmdaReport
    SmdaReport --> Output
```
Sources: [src/smda/Disassembler.py:8-28](), [src/smda/Disassembler.py:72-94](), [src/smda/SmdaConfig.py:7-17]()

## Key Design Principles

1.  **Completeness over precision**: Function entry point discovery is aggressive and followed by a linear gap scan, accepting false positives for higher recall [README.md:22-23]().
2.  **Strict, IDA-style CFG model**: A function contains only its own instructions, and instructions do not overlap [README.md:24-26]().
3.  **Resource Constraints**: Includes built-in mechanisms for `TIMEOUT` enforcement and memory budgeting to prevent runaway analysis on pathological samples [src/smda/SmdaConfig.py:31-33](), [src/smda/Disassembler.py:136-148]().
4.  **Extensibility**: A plugin-based architecture for label providers (symbols, API resolvers) allows for easy integration of new language-specific or format-specific metadata [README.md:15-18](), [src/smda/Disassembler.py:16-17]().
5.  **Format Agnostic Core**: While it understands file formats via `FileLoader`, the core disassembly logic operates on `BinaryInfo` objects representing a virtual memory layout [src/smda/Disassembler.py:13-28]().

Sources: [README.md:15-18](), [README.md:22-26](), [src/smda/SmdaConfig.py:31-33](), [src/smda/Disassembler.py:13-28](), [src/smda/Disassembler.py:136-148]()

## Supported Formats and Architectures

SMDA handles a wide variety of combinations across its supported backends and containers:

| Category | Supported Entities |
| :--- | :--- |
| **Architectures** | Intel x86/x64, AArch64 (ARM64), ARM (32-bit), CIL (.NET), Dalvik (DEX) [README.md:10-12](), [CHANGELOG.md:90-117]() |
| **File Formats** | PE, ELF, Mach-O (including Fat/Universal), DEX, Delphi KB [README.md:10-12]() |
| **Analysis Features** | CFG recovery, API resolution (via ApiScout), String extraction, Symbol recovery (PDB, Go, Rust, Delphi) [README.md:15-18](), [src/smda/SmdaConfig.py:36-37]() |

Sources: [README.md:10-12](), [README.md:15-18](), [src/smda/SmdaConfig.py:36-37](), [CHANGELOG.md:90-117]()

## Core Subsystems

The disassembly process is orchestrated by the `Disassembler` class, which manages the lifecycle of a single analysis task across the backend architecture modules [src/smda/Disassembler.py:72-132]().

### Disassembly Pipeline Diagram
```mermaid
sequenceDiagram
    autonumber
    participant User as "User / CLI"
    participant D as "Disassembler (src/smda/Disassembler.py)"
    participant FL as "FileLoader (src/smda/utility/FileLoader.py)"
    participant AB as "ArchBackend (e.g., IntelDisassembler)"
    participant R as "SmdaReport (src/smda/common/SmdaReport.py)"

    User->>D: disassembleFile(file_path)
    D->>FL: _loadFile(file_path)
    FL-->>D: BinaryInfo (src/smda/common/BinaryInfo.py)
    D->>D: initDisassembler(architecture)
    D->>AB: _disassemble(BinaryInfo)
    activate AB
    Note over AB: Recursive Disassembly<br/>(Heuristics, Gap Scan, Tail-call analysis)
    AB-->>D: DisassemblyResult (src/smda/DisassemblyResult.py)
    deactivate AB
    D->>R: create(DisassemblyResult)
    R-->>User: SmdaReport
```
Sources: [src/smda/Disassembler.py:72-132]()

### Subsystem Overviews and Child Page Navigation

*   **Getting Started**: Installation, configuration via `SmdaConfig`, and basic usage patterns such as `disassembleFile`, `disassembleBuffer`, and `disassembleUnmappedBuffer`. Covers dependencies (`capstone`, `lief`), development workflows, and CLI tools [README.md:31-80](), [README.md:112-135](). For details, see [Getting Started](#1.1).
*   **SmdaConfig Reference**: Detailed reference for every configuration parameter, including `TIMEOUT`, `MAX_IMAGE_SIZE`, `STORE_BUFFER`, `CANDIDATE_QUEUE`, `USE_ALIGNMENT`, `USE_SYMBOLS_AS_CANDIDATES`, `USE_PE_ARM64_PDATA_CANDIDATES`, `USE_ARM_EXIDX_CANDIDATES`, `USE_PE_ARM_PDATA_CANDIDATES`, `USE_AARCH64_BTI_TARGET_TYPE`, and `ESCAPER_DOWNWARD_COMPATIBILITY` [src/smda/SmdaConfig.py:8-104](). For details, see [SmdaConfig Reference](#1.2).
*   **Core Disassembly Engine**: Multi-pass recursive disassembly pipeline (`RecursiveDisassembler`), state management (`FunctionAnalysisState`), candidate management, and CFG metrics.
*   **Architecture Backends**: Intel x86/x64, AArch64, ARM (32-bit), CIL (.NET), and Dalvik backends providing instruction decoding, jump table analysis, and instruction escaping [README.md:10-12](), [CHANGELOG.md:90-117]().
*   **Data Model & Binary Loading**: Hierarchical structures (`SmdaReport`, `SmdaFunction`, `SmdaBasicBlock`, `SmdaInstruction`) and format loaders (`PeFileLoader`, `ElfFileLoader`, `MachoFileLoader`, `DexFileLoader`, `DelphiKbFileLoader`) [README.md:73-81]().

Sources: [README.md:10-12](), [README.md:31-80](), [README.md:73-81](), [README.md:112-135](), [src/smda/SmdaConfig.py:8-104](), [CHANGELOG.md:90-117]()

---

